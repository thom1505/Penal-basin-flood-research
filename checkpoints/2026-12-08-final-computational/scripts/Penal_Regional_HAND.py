"""Regional HAND screening on V6B00. Run in the QGIS Python editor.
No source modifications, no GRASS rerun, no hydraulic depth inference.
"""
from pathlib import Path
from datetime import datetime
import numpy as np
import json, csv, math, hashlib

OFFSETS={1:(-1,1),2:(-1,0),3:(-1,-1),4:(0,-1),5:(1,-1),6:(1,0),7:(1,1),8:(0,1)}
THRESHOLDS=(100,500,1000)
LEVELS=(0.5,1.,2.,3.,5.)

def graph_order(to, ids):
    """Independent unweighted counts and upstream-to-downstream ordering."""
    indeg=np.bincount(to[to>=0],minlength=to.size).astype(np.int32)
    counts=np.zeros(to.size,dtype=np.int64); counts[ids]=1
    active=ids[indeg[ids]==0]; order=[]
    while active.size:
        order.append(active)
        src=active[to[active]>=0]; dest=to[src]
        np.add.at(counts,dest,counts[src]); np.add.at(indeg,dest,-1)
        u=np.unique(dest); active=u[indeg[u]==0]
    assert sum(len(x) for x in order)==len(ids),'Cycle or unresolved graph'
    return counts,order

def hand_reference(to, ids, order, drainage, z):
    """First drainage cell reached downstream, including cell itself."""
    ref=np.full(to.size,-1,dtype=np.int32)
    ref[drainage]=np.flatnonzero(drainage)
    for wave in reversed(order):
        u=wave[~drainage[wave]]
        assert np.all(to[u]>=0),'Non-drainage terminal'
        ref[u]=ref[to[u]]
    assert np.all(ref[ids]>=0),'Unassigned HAND cells'
    assert np.all(drainage[ref[ids]])
    other=ids[~drainage[ids]]
    assert np.array_equal(ref[other],ref[to[other]])
    raw=np.full(to.size,np.nan,dtype=np.float64)
    raw[ids]=z[ids]-z[ref[ids]]
    assert np.all(raw[drainage]==0)
    return ref,raw

def self_test():
    # Tributaries 0 and 1 join 2, then 3. Node 4 enters 3.
    to=np.array([2,2,3,-1,3]); ids=np.arange(5)
    counts,order=graph_order(to,ids)
    assert counts.tolist()==[1,1,3,5,1]
    z=np.array([4.,1.,2.,0.,3.])
    ref,raw=hand_reference(to,ids,order,counts>=3,z)
    assert ref.tolist()==[2,2,2,3,3]
    assert raw.tolist()==[2.,-1.,0.,0.,3.]
    ref,raw=hand_reference(to,ids,order,counts>=5,z)
    assert ref.tolist()==[3,3,3,3,3]
    assert raw.tolist()==[4.,1.,2.,0.,3.]
    try: graph_order(np.array([1,0]),np.arange(2))
    except AssertionError: pass
    else: raise AssertionError('Cycle test failed')


def main():
    from osgeo import gdal,osr
    from qgis.core import QgsRasterLayer,QgsProject
    gdal.UseExceptions(); self_test()
    print('PASS: Synthetic graph/HAND/negative elevation/cycle tests',flush=True)
    base=Path.home()/'Downloads'
    folder=base/'Penal_V6B_Channel_Sensitivity'/'20261208_095003_124059'/'V6B00'
    paths={k:folder/f for k,f in [('terrain','Terrain.tif'),('direction','Direction.tif'),('accumulation','Accumulation.tif'),('Regional','Regional_Catchment.tif'),('Debe','Debe_Catchment.tif'),('Penal','Penal_Catchment.tif')]}
    paths['wbm']=base/'Penal_V5_Water_Body_Mask.tif'
    for p in paths.values(): assert p.is_file(),f'Missing input: {p}'
    refds=gdal.Open(str(paths['wbm'])); gt=refds.GetGeoTransform(); proj=refds.GetProjection()
    ny,nx=refds.RasterYSize,refds.RasterXSize; shape=(ny,nx); size=ny*nx
    assert shape==(1026,1557) and (gt[1],gt[2],gt[4],gt[5])==(30.,0.,0.,-30.)
    expected=osr.SpatialReference(); expected.ImportFromEPSG(32620); expected.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    def read(p):
        ds=gdal.Open(str(p)); t=ds.GetGeoTransform(); s=osr.SpatialReference(wkt=ds.GetProjection()); s.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
        assert s.IsSame(expected),f'CRS mismatch {p}'
        assert (ds.RasterYSize,ds.RasterXSize)==shape,f'Shape mismatch {p}'
        assert math.hypot(t[0]-gt[0],t[3]-gt[3])<=.001,f'Origin mismatch {p}'
        assert np.allclose([t[i] for i in (1,2,4,5)],[gt[i] for i in (1,2,4,5)],atol=1e-10,rtol=0),f'Pixel geometry mismatch {p}'
        b=ds.GetRasterBand(1); a=b.ReadAsArray(); valid=np.isfinite(a); nd=b.GetNoDataValue()
        if nd is not None: valid &= a!=nd
        return a,valid
    def digest(p):
        h=hashlib.sha256()
        with p.open('rb') as f:
            for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
        return h.hexdigest()
    w,wv=read(paths['wbm']); z,zv=read(paths['terrain']); d,dv=read(paths['direction']); acc,av=read(paths['accumulation'])
    assert wv.all() and np.isin(w,[0,1,2,3]).all()
    assert zv.sum()==1277065 and np.array_equal(zv,w!=1),'Ocean mask differs from control'
    masks={}
    for name,count in [('Regional',447210),('Debe',24079),('Penal',2403)]:
        a,v=read(paths[name]); assert np.isin(a[v],[0,1]).all(); m=(a==1)&v
        assert m.sum()==count and not np.any(m&~zv),f'Unexpected mask: {name}'
        masks[name]=m
    basin=masks['Regional']; assert not np.any(masks['Debe']&masks['Penal'])
    assert not np.any((masks['Debe']|masks['Penal'])&~basin)
    assert dv[basin].all() and av[basin].all() and np.all(acc[basin]>0)
    assert np.isin(d[basin],np.arange(1,9)).all(),'Unexpected direction in basin'
    inv=gdal.InvGeoTransform(gt); px,py=gdal.ApplyGeoTransform(inv,665043.2329324678,1128448.2912847572)
    sr,sc=math.floor(py),math.floor(px); seed=sr*nx+sc; assert basin[sr,sc]
    # Only cut the graph at the fixed regional outlet. Do not change the raster.
    ids=np.flatnonzero(basin.ravel()); to=np.full(size,-1,dtype=np.int32)
    for code,(dr,dc) in OFFSETS.items():
        rr,cc=np.where(basin&(d==code)); keep=rr*nx+cc!=seed; rr,cc=rr[keep],cc[keep]
        tr,tc=rr+dr,cc+dc
        assert ((tr>=0)&(tr<ny)&(tc>=0)&(tc<nx)).all()
        assert basin[tr,tc].all(),'Unexpected exit from regional basin'
        to[rr*nx+cc]=tr*nx+tc
    assert np.count_nonzero(to[ids]<0)==1 and to[seed]==-1
    counts,order=graph_order(to,ids)
    assert counts[seed]==447210
    diff=np.abs(counts[ids]-acc.ravel()[ids]); assert np.all(diff<=.001),f'Accumulation mismatch: {diff.max()}'
    print('PASS: All 447210 regional cells independently accumulated; no cycles',flush=True)
    output=base/'Penal_Regional_HAND'/datetime.now().strftime('%Y%m%d_%H%M%S_%f'); output.mkdir(parents=True)
    def write(name,a,typ,nd):
        p=output/name; ds=gdal.GetDriverByName('GTiff').Create(str(p),nx,ny,1,typ,options=['COMPRESS=LZW','TILED=YES']); ds.SetGeoTransform(gt); ds.SetProjection(proj)
        b=ds.GetRasterBand(1); b.SetNoDataValue(nd); b.WriteArray(a.reshape(shape)); b.FlushCache(); ds=None
        check,valid=read(p); expected_valid=(a.reshape(shape)!=nd); assert np.array_equal(valid,expected_valid),name
        assert np.array_equal(check[valid],a.reshape(shape)[valid]),f'Round trip mismatch {name}'
        return p
    def float_grid(a): return np.where(basin.ravel(),a,-9999).astype(np.float32)
    region_ids={k:np.flatnonzero(v.ravel()) for k,v in masks.items()}
    region_ids['Other_regional']=np.flatnonzero((basin&~(masks['Debe']|masks['Penal'])).ravel())
    raw_values={}; stats=[]; references={}; files=[]; path_checks={}
    rng=np.random.default_rng(20261208); sample=rng.choice(ids,size=200,replace=False)
    for t in THRESHOLDS:
        drainage=basin.ravel()&(counts>=t); assert drainage[seed]
        refs,raw=hand_reference(to,ids,order,drainage,z.ravel().astype(np.float64)); raw_values[t]=raw; references[t]=refs
        # Verify a deterministic sample by explicit forward path tracing.
        for cell in sample:
            j=int(cell); steps=0
            while not drainage[j]:
                j=int(to[j]); steps+=1; assert j>=0 and steps<=len(ids)
            assert j==refs[cell]
        path_checks[str(t)]=len(sample)
        screened=np.maximum(raw,0); negative=basin.ravel()&(raw<0)
        files.append(write(f'Regional_HAND_{t}_Raw.tif',float_grid(raw),gdal.GDT_Float32,-9999))
        files.append(write(f'Regional_HAND_{t}.tif',float_grid(screened),gdal.GDT_Float32,-9999))
        files.append(write(f'Regional_HAND_{t}_NegativeFlag.tif',np.where(basin.ravel(),negative,255).astype(np.uint8),gdal.GDT_Byte,255))
        files.append(write(f'Regional_Drainage_{t}.tif',np.where(basin.ravel(),drainage,255).astype(np.uint8),gdal.GDT_Byte,255))
        files.append(write(f'Regional_HAND_{t}_ReferenceID.tif',refs,gdal.GDT_Int32,-1))
        for name,ix in region_ids.items():
            h=raw[ix]; neg=h<0; good=~neg
            row={'region':name,'threshold_cells':t,'threshold_area_km2':t*.0009,'cells':len(ix),'area_km2':len(ix)*.0009,'assigned_cells':len(ix),'drainage_cells':int(drainage[ix].sum()),'negative_cells':int(neg.sum()),'negative_below_minus_1m_cells':int((h<-1).sum()),'negative_pct':float(100*neg.mean()),'raw_min_m':float(h.min()),'raw_median_m':float(np.median(h)),'raw_max_m':float(h.max()),'nonnegative_cells':int(good.sum())}
            for lev in LEVELS:
                n=int((good&(h<=lev)).sum()); row[f'nonnegative_le_{lev:g}m_cells']=n; row[f'nonnegative_le_{lev:g}m_km2']=n*.0009; row[f'nonnegative_le_{lev:g}m_pct_total']=100*n/len(ix)
            stats.append(row)
        print('THRESHOLD',t,'regional summary',json.dumps(stats[-4]),flush=True)
    comparisons=[]
    for t1,t2 in [(100,500),(500,1000),(100,1000)]:
        a,b=raw_values[t1],raw_values[t2]; valid=basin.ravel()&(a>=0)&(b>=0)
        # Class 0 neither <=2m; 1 both; 2 only lower threshold; 3 only higher threshold; 4 any negative.
        cl=np.full(size,255,dtype=np.uint8); cl[basin.ravel()]=4; cl[valid]=0
        cl[valid&(a<=2)&(b<=2)]=1; cl[valid&(a<=2)&(b>2)]=2; cl[valid&(a>2)&(b<=2)]=3
        files.append(write(f'Regional_HAND_{t1}_{t2}_Sensitivity_2m.tif',cl,gdal.GDT_Byte,255))
        delta=b-a; files.append(write(f'Regional_HAND_{t1}_{t2}_Raw_Difference.tif',float_grid(delta),gdal.GDT_Float32,-9999))
        for name,ix in region_ids.items():
            k=cl[ix]; n=[int((k==c).sum()) for c in range(5)]; assert sum(n)==len(ix)
            v=delta[ix][k!=4]; comparisons.append({'region':name,'threshold_1':t1,'threshold_2':t2,'cells':len(ix),'neither_low':n[0],'both_low':n[1],'only_first_low':n[2],'only_second_low':n[3],'negative_either':n[4],'both_low_km2':n[1]*.0009,'both_low_pct_total':100*n[1]/len(ix),'agreement_pct_nonnegative':100*(n[0]+n[1])/len(v) if len(v) else None,'mean_signed_difference_m':float(v.mean()) if len(v) else None,'mean_abs_difference_m':float(np.abs(v).mean()) if len(v) else None,'max_abs_difference_m':float(np.abs(v).max()) if len(v) else None})
    for name,rows in [('Regional_HAND_Statistics.csv',stats),('Regional_HAND_Sensitivity.csv',comparisons)]:
        p=output/name
        with p.open('w',newline='',encoding='utf-8') as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
        files.append(p)
    report={'baseline':'V6B00','regional_cells':int(len(ids)),'regional_area_km2':len(ids)*.0009,'threshold_cells':list(THRESHOLDS),'graph_accumulation_max_difference_cells':float(diff.max()),'graph_cycle_check_passed':True,'sample_reference_checks_per_threshold':path_checks,'drainage_reference':'first downstream threshold cell including self; graph clipped at fixed regional junction','reference_id_encoding':'zero-based full-grid flattened row*1557+column; -1 nodata','negative_policy':'retain raw values; clamp negative only in display layer, exclude negatives from low-HAND area statistics and flag in sensitivity classifications','class_legend':{'0':'both >2 m','1':'both <=2 m','2':'only first <=2 m','3':'only second <=2 m','4':'negative in either','255':'outside basin'},'statistics':stats,'sensitivity':comparisons,'physical_validation_completed':False,'flood_depth_estimated':False,'input_sha256':{k:digest(p) for k,p in paths.items()},'output_sha256':{p.name:digest(p) for p in files}}
    (output/'Regional_HAND_Report.json').write_text(json.dumps(report,indent=2,allow_nan=False),encoding='utf-8')
    for name in ('Regional_HAND_100.tif','Regional_HAND_500.tif','Regional_HAND_1000.tif','Regional_HAND_100_500_Sensitivity_2m.tif'):
        layer=QgsRasterLayer(str(output/name),Path(name).stem)
        if layer.isValid(): QgsProject.instance().addMapLayer(layer)
        else: print('WARNING: layer could not be loaded:',name)
    print('\nREGIONAL SUMMARY',json.dumps([r for r in stats if r['region']=='Regional'],indent=2))
    print('\nREGIONAL SENSITIVITY',json.dumps([r for r in comparisons if r['region']=='Regional'],indent=2))
    print('\nOUTPUT FOLDER:',output)
    print('REGIONAL HAND COMPLETE — TERRAIN SCREENING ONLY')

if __name__=='__main__': main()
