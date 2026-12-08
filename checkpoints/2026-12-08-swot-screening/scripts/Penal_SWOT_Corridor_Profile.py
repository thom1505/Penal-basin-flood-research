"""SWOT corridor audit: native footprint overlap and nearest-route chainage.
Run in QGIS Python. No elevation correction, assimilation or flood-depth estimate.
"""
from pathlib import Path
from datetime import datetime
import csv, json, math, hashlib
import numpy as np
from osgeo import gdal, ogr, osr

gdal.UseExceptions()
D = Path.home() / 'Downloads'
A = D / 'Penal_SWOT_Observation_Audit' / '20261208_090319_903457'
V = D / 'Penal_V5_Convergence' / '20261207_223242_732889'
W = D / 'Penal_V5_Water_Body_Mask.tif'
MOVES = {1:(-1,1),2:(-1,0),3:(-1,-1),4:(0,-1),5:(1,-1),6:(1,0),7:(1,1),8:(0,1)}

def check(ok, msg):
    if not ok: raise RuntimeError(msg)

def sha(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda: f.read(1048576), b''): h.update(b)
    return h.hexdigest()

def footprint(x, y, gt, arr):
    """Exact planar intersection of a 100 m square and axis-aligned 30 m cells."""
    x0,y0=gt[0],gt[3]; h,w=arr.shape
    xmin,xmax=x-50,x+50; ymin,ymax=y-50,y+50
    areas={k:0.0 for k in (0,1,2,3)}
    for r in range(max(0,math.floor((y0-ymax)/30)),min(h,math.ceil((y0-ymin)/30))):
        top=y0-r*30; bot=top-30
        dy=max(0,min(ymax,top)-max(ymin,bot))
        for c in range(max(0,math.floor((xmin-x0)/30)),min(w,math.ceil((xmax-x0)/30))):
            left=x0+c*30; right=left+30
            dx=max(0,min(xmax,right)-max(xmin,left))
            areas[int(arr[r,c])]+=dx*dy
    return {**{k:v/10000 for k,v in areas.items()},'outside':max(0,1-sum(areas.values())/10000)}

def project(x,y,route):
    a=route[:-1]; d=np.diff(route,axis=0); lengths=np.linalg.norm(d,axis=1)
    p=np.array([x,y]); t=np.clip(np.sum((p-a)*d,axis=1)/lengths**2,0,1)
    offsets=np.linalg.norm(p-(a+t[:,None]*d),axis=1)
    k=int(np.argmin(offsets))
    return float(lengths[:k].sum()+t[k]*lengths[k]),float(offsets[k])

def main():
    report=json.loads((A/'SWOT_observation_audit.json').read_text(encoding='utf-8'))
    check('_003_242_069F_' in report['dataset'],'Wrong granule')
    check(report['regions']['within_120m_pre_ocean_route_center']['nominal_wse_candidates']==29,'Unexpected baseline count')
    paths={'wbm':W,'dem':V/'Penal_Expanded_V5_DEM_UTM20N.tif','direction':V/'Penal_Expanded_V5_Direction_D8_Unweighted.tif','partition':V/'Trial09_Regional_Partition.tif','swot':D/report['dataset']}
    for key,p in paths.items():
        check(p.is_file(),f'Missing {p}')
        check(sha(p)==report['input_sha256'][key],f'Input hash mismatch: {key}')
    dem=gdal.Open(str(paths['dem'])); gt=dem.GetGeoTransform(); h,w=dem.RasterYSize,dem.RasterXSize
    s=osr.SpatialReference(); s.ImportFromWkt(dem.GetProjection()); expected=osr.SpatialReference(); expected.ImportFromEPSG(32620)
    check(bool(s.IsSame(expected)), 'Expected EPSG:32620')
    check((h,w)==(1026,1557) and np.allclose([gt[1],gt[2],gt[4],gt[5]],[30,0,0,-30]),'Wrong V5 grid')
    def read(key):
        ds=gdal.Open(str(paths[key])); z=osr.SpatialReference(); z.ImportFromWkt(ds.GetProjection())
        check(bool(s.IsSame(z)) and (ds.RasterYSize,ds.RasterXSize)==(h,w) and np.allclose(ds.GetGeoTransform(),gt,rtol=0,atol=.001),f'Grid mismatch: {key}')
        return ds.ReadAsArray()
    wbm=read('wbm'); di=read('direction')
    check(np.isin(wbm,[0,1,2,3]).all() and (wbm==1).sum()==320417,'Unexpected WBM')
    c0,r0=gdal.ApplyGeoTransform(gdal.InvGeoTransform(gt),665043.2329,1128448.2913)
    r,c=math.floor(r0),math.floor(c0); route=[]; seen=set()
    while 0<=r<h and 0<=c<w and wbm[r,c]!=1:
        check((r,c) not in seen,'Cycle'); seen.add((r,c)); route.append(gdal.ApplyGeoTransform(gt,c+.5,r+.5))
        k=int(di[r,c]); check(k in MOVES,'Premature termination'); dr,dc=MOVES[k]; r+=dr;c+=dc
    check(0<=r<h and 0<=c<w and wbm[r,c]==1,'Missing ocean entry')
    route=np.asarray(route); length=float(np.linalg.norm(np.diff(route,axis=0),axis=1).sum())
    check(len(route)==190 and abs(length-6962.346314604057)<.01,'Route mismatch')
    ngt=report['native_geotransform']; check(np.allclose([ngt[1],ngt[2],ngt[4],ngt[5]],[100,0,0,-100]),'Wrong native grid')
    ns=osr.SpatialReference(); ns.ImportFromWkt(report['native_crs_wkt']); check(bool(s.IsSame(ns)),'Native CRS differs')
    source=A/'SWOT_native_observations.csv'; rows=[]; ids=set()
    with source.open(encoding='utf-8-sig',newline='') as f:
        for a in csv.DictReader(f):
            if int(a['nominal_wse'])!=1 or int(a['wbm_center'])==1 or float(a['route_distance_m'])>120: continue
            i,j=int(a['native_row']),int(a['native_col']); check((i,j) not in ids,'Duplicate native cell'); ids.add((i,j))
            x,y=gdal.ApplyGeoTransform(ngt,j+.5,i+.5)
            check(math.hypot(x-float(a['easting']),y-float(a['northing']))<.01,'Native centre mismatch')
            chain,dist=project(x,y,route); check(abs(dist-float(a['route_distance_m']))<.01,'Route distance mismatch')
            f=footprint(x,y,gt,wbm); u=float(a['wse_uncert']); elev=float(a['wse'])
            check(math.isfinite(u) and u>=0 and math.isfinite(elev),'Invalid nominal observation')
            row={'native_row':i,'native_col':j,'easting':x,'northing':y,'chainage_m':chain,'route_distance_m':dist,'wse_m':elev,'uncert_m':u,'water_frac_reported':a['water_frac'],'water_area_qual':a['water_area_qual'],'nominal_water_area':int(a['nominal_water_area']), 'wbm_center':int(a['wbm_center']), 'wbm_ocean_fraction':f[1],'wbm_river_fraction':f[3],'wbm_lake_fraction':f[2],'wbm_no_water_fraction':f[0],'outside_domain_fraction':f['outside']}
            row['strict_exploratory_candidate']=int(f[1]<1e-8 and f['outside']<1e-8 and f[3]>0 and u<=.25)
            rows.append(row)
    check(len(rows)==29,'Expected exactly 29 corridor observations')
    rows.sort(key=lambda a:(a['chainage_m'],a['native_row'],a['native_col']))
    out=D/'Penal_SWOT_Corridor_Profile'/datetime.now().strftime('%Y%m%d_%H%M%S_%f'); out.mkdir(parents=True)
    with (out/'SWOT_corridor_profile.csv').open('w',newline='',encoding='utf-8') as f:
        wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
    dst=ogr.GetDriverByName('GPKG').CreateDataSource(str(out/'SWOT_corridor_profile.gpkg')); layer=dst.CreateLayer('corridor_observations',s,ogr.wkbPoint)
    for name,v in rows[0].items(): layer.CreateField(ogr.FieldDefn(name,ogr.OFTInteger if isinstance(v,int) else ogr.OFTReal if isinstance(v,float) else ogr.OFTString))
    for row in rows:
        feat=ogr.Feature(layer.GetLayerDefn()); p=ogr.Geometry(ogr.wkbPoint);p.AddPoint_2D(row['easting'],row['northing']);feat.SetGeometry(p)
        for k,v in row.items():feat.SetField(k,v)
        check(layer.CreateFeature(feat)==0,'Feature write error')
    layer=None; dst=None
    strict=[a for a in rows if a['strict_exploratory_candidate']]
    result={'dataset':report['dataset'],'route_length_m':length,'nominal_corridor_observations':len(rows),'any_ocean_footprint_overlap':sum(a['wbm_ocean_fraction']>1e-8 for a in rows),'any_river_footprint_overlap':sum(a['wbm_river_fraction']>0 for a in rows),'strict_exploratory_candidates':len(strict),'joint_nominal_wse_and_water_area':sum(a['nominal_water_area'] for a in rows),'strict_screen':'No WBM ocean overlap; full footprint within domain; some WBM river overlap; reported WSE uncertainty <=0.25 m. Not validation. WBM is static and not contemporaneous.','chainage_method':'Nearest point on fixed V6-A route (reproduced from V5 pre-ocean prefix); may misassign nearby branches.','vertical_datum_reconciled':False,'physical_validation_completed':False,'input_sha256':{**report['input_sha256'],'audit_csv':sha(source)}}
    (out/'SWOT_corridor_summary.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    try:
        from qgis.utils import iface
        iface.addVectorLayer(str(out/'SWOT_corridor_profile.gpkg'),'SWOT corridor observations (screening only)','ogr')
    except ImportError: pass
    print(json.dumps(result,indent=2)); print('OUTPUT FOLDER:',out); print('SWOT CORRIDOR PROFILE COMPLETE')

if __name__=='__main__':main()
