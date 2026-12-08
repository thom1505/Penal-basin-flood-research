"""Diagnose fixed-outlet sensitivity; never modifies or accepts a conditioned DEM."""
from pathlib import Path
from datetime import datetime
from osgeo import gdal, osr
import numpy as np
import csv, json, math, hashlib

gdal.UseExceptions()
base = Path.home() / 'Downloads'
run = base / 'Penal_V6B_Channel_Sensitivity' / '20261208_095003_124059'
wbm_path = base / 'Penal_V5_Water_Body_Mask.tif'
scenarios = ['V6B00','V6B05','V6B10','V6B20','V6B30']
regions = ['Regional','Debe','Penal']
coords = [(665043.2329324678,1128448.2912847572), (667113.2329324678,1127608.2912847572), (669363.2329324678,1124728.2912847572)]
expected_areas = [447210,24079,2403]
assert run.is_dir(), run
reference = gdal.Open(str(wbm_path))
gt = reference.GetGeoTransform(); inv = gdal.InvGeoTransform(gt)
ny,nx = reference.RasterYSize,reference.RasterXSize
shape = (ny,nx); size = ny*nx
assert (gt[1],gt[2],gt[4],gt[5]) == (30.,0.,0.,-30.)
expected = osr.SpatialReference(); expected.ImportFromEPSG(32620)
expected.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
def read(path):
    assert path.is_file(), f'Missing {path}'
    ds = gdal.Open(str(path)); t = ds.GetGeoTransform()
    s = osr.SpatialReference(wkt=ds.GetProjection()); s.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    assert s.IsSame(expected), f'CRS mismatch {path}'
    assert (ds.RasterYSize,ds.RasterXSize)==shape, f'Shape mismatch {path}'
    assert math.hypot(t[0]-gt[0],t[3]-gt[3])<=.001, f'Origin mismatch {path}'
    assert np.allclose([t[i] for i in (1,2,4,5)],[gt[i] for i in (1,2,4,5)],atol=1e-10,rtol=0), f'Grid mismatch {path}'
    b=ds.GetRasterBand(1); a=b.ReadAsArray(); valid=np.isfinite(a); nd=b.GetNoDataValue()
    if nd is not None: valid &= a!=nd
    return a,valid

def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()

w,wv=read(wbm_path); assert wv.all() and np.isin(w,[0,1,2,3]).all()
z,zv=read(run/'V6B00'/'Terrain.tif'); land=zv
assert land.sum()==1277065 and not np.any(land & (w==1))
flat_land=land.ravel(); ids=np.flatnonzero(flat_land)
control=[]
for n, count in zip(regions,expected_areas):
    a,v=read(run/'V6B00'/f'{n}_Catchment.tif')
    m=(a==1)&v
    assert not np.any(m&~land) and int(m.sum())==count
    control.append(m.ravel())
seeds=[]
for x,y in coords:
    c,r=gdal.ApplyGeoTransform(inv,x,y); r,c=math.floor(r),math.floor(c)
    assert land[r,c]; seeds.append(r*nx+c)

offsets={1:(-1,1),2:(-1,0),3:(-1,-1),4:(0,-1),5:(1,-1),6:(1,0),7:(1,1),8:(0,1)}
output=base/'Penal_V6B_Outlet_Sensitivity'/datetime.now().strftime('%Y%m%d_%H%M%S_%f')
output.mkdir(parents=True)
rows=[]; report={'method':'Exact unweighted graph accumulation of total cells and original basin membership; independently maximize Jaccard within 30/60/120 m, positive and exact accumulation candidates only. Exploratory alternative outlet locations, not accepted replacements.', 'working_baseline':'V6B00','conditioned_scenario_accepted':False,'physical_validation_completed':False,'scenarios':[], 'input_sha256':{str(wbm_path):digest(wbm_path)}}

def xy(i):
    r,c=divmod(int(i),nx); return gdal.ApplyGeoTransform(gt,c+.5,r+.5)

def trace(to,i):
    visited=set(); route=[]
    while i>=0:
        assert i not in visited,'Cycle while tracing'
        visited.add(i);route.append(i);i=int(to[i])
    return route

for tag in scenarios:
    print('\nAUDITING',tag,flush=True)
    folder=run/tag
    dr=folder/'Direction.tif'; ac=folder/'Accumulation.tif'
    d,dv=read(dr); acc,av=read(ac)
    assert dv[land].all() and av[land].all()
    assert np.isin(d[land],np.arange(-8,9)).all()
    report['input_sha256'][str(dr)]=digest(dr); report['input_sha256'][str(ac)]=digest(ac)
    # Directed graph: each valid cell has at most one downstream link.
    to=np.full(size,-1,dtype=np.int64)
    for k,(di,dj) in offsets.items():
        rr,cc=np.where(land & (d==k)); tr,tc=rr+di,cc+dj
        assert ((tr>=0)&(tr<ny)&(tc>=0)&(tc<nx)).all()
        assert land[tr,tc].all()
        to[rr*nx+cc]=tr*nx+tc
    indeg=np.bincount(to[to>=0],minlength=size).astype(np.int32)
    counts=np.zeros((size,4),dtype=np.int64); counts[ids,0]=1
    for j,m in enumerate(control): counts[:,j+1]=m
    active=ids[indeg[ids]==0]; visited=0
    while active.size:
        visited+=active.size
        send=active[to[active]>=0]; dest=to[send]
        np.add.at(counts,dest,counts[send])
        np.add.at(indeg,dest,-1)
        unique=np.unique(dest); active=unique[indeg[unique]==0]
    assert visited==len(ids), f'Global graph has {len(ids)-visited} unresolved cells (possible cycle)'
    a=acc.ravel(); exact=np.isclose(np.abs(a),counts[:,0],rtol=0,atol=.001)
    eligible=flat_land & exact & (a>0)
    rec={'scenario':tag,'global_cells_processed':int(visited),'global_cycle_check_passed':True,'regions':{}}
    choices={}
    for j,(name,seed,base_count) in enumerate(zip(regions,seeds,expected_areas)):
        old_path=folder/f'{name}_Catchment.tif'; m,mv=read(old_path); m=(m==1)&mv
        assert int(m.sum())==counts[seed,0]
        assert int(np.count_nonzero(m.ravel()&control[j]))==counts[seed,j+1]
        assert exact[seed]
        sr,sc=divmod(seed,nx)
        def record(i,radius):
            i=int(i); total=int(counts[i,0]); intersection=int(counts[i,j+1]); union=base_count+total-intersection
            x,y=xy(i); x0,y0=xy(seed)
            return {'scenario':tag,'region':name,'search_radius_m':radius,'row':i//nx,'col':i%nx,'easting':x,'northing':y,'displacement_m':math.hypot(x-x0,y-y0),'cells':total,'area_km2':total*.0009,'control_cells_recovered':intersection,'control_recovery_pct':100*intersection/base_count,'jaccard_pct':100*intersection/union,'signed_accumulation':float(a[i]),'is_original_outlet':i==seed}
        original=record(seed,0); rows.append(original)
        rec['regions'][name]={'fixed':original,'alternatives':[]}
        for radius in (30,60,120):
            n=math.ceil(radius/30); candidates=[]
            for rr in range(max(0,sr-n),min(ny,sr+n+1)):
                for cc in range(max(0,sc-n),min(nx,sc+n+1)):
                    i=rr*nx+cc
                    if math.hypot(rr-sr,cc-sc)*30<=radius+1e-8 and eligible[i]: candidates.append(i)
            if not candidates:
                rec['regions'][name]['alternatives'].append({'search_radius_m':radius,'status':'no eligible cells'})
                continue
            options=[record(i,radius) for i in candidates]
            best=max(options,key=lambda v:(v['jaccard_pct'],-v['displacement_m'],-v['row'],-v['col']))
            best['eligible_candidates']=len(options); rows.append(best); rec['regions'][name]['alternatives'].append(best)
            if radius==120: choices[name]=best['row']*nx+best['col']
        print(name,'fixed km2',round(original['area_km2'],4),'fixed Jaccard',round(original['jaccard_pct'],4),'best within 120m', rec['regions'][name]['alternatives'][-1],flush=True)
    # Check joint connectivity of independently chosen alternatives; do not accept them automatically.
    rec['alternative_pilot_connections_to_alternative_regional']={n: choices['Regional'] in trace(to,choices[n]) if n in choices and 'Regional' in choices else None for n in ('Debe','Penal')}
    if all(n in choices for n in regions):
        rec['alternative_pilots_nested_or_overlapping']=(choices['Debe'] in trace(to,choices['Penal']) or choices['Penal'] in trace(to,choices['Debe']))
    report['scenarios'].append(rec)
    (output/'Outlet_Sensitivity.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    with (output/'Outlet_Sensitivity.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        writer.writeheader();writer.writerows(rows)
print('\nOUTPUT FOLDER:',output)
print('OUTLET SENSITIVITY AUDIT COMPLETE — ALTERNATIVE OUTLETS NOT VALIDATED')
