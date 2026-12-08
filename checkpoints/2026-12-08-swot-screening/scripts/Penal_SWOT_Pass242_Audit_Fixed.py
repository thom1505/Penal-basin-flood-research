"""SWOT-02: one Version D 100 m raster granule, native-cell observation screening.
Run from QGIS Python editor. No extra packages beyond QGIS GDAL and NumPy.
No terrain modification, flood-depth inference or assimilation.
"""
from pathlib import Path
from datetime import datetime
import csv, hashlib, json, math, re
import numpy as np
from osgeo import gdal, ogr, osr

gdal.UseExceptions()
D = Path.home() / 'Downloads'
V5 = D / 'Penal_V5_Convergence' / '20261207_223242_732889'
NC = D / ('SWOT_L2_HR_Raster_100m_UTM20P_N_x_x_x_001_423_086F_'
          '20230805T075252_20230805T075313_PGD0_01.nc')
WBM = D / 'Penal_V5_Water_Body_Mask.tif'
DOI = 'https://doi.org/10.5067/SWOT-RASTER-D'
MOVES = {1:(-1,1),2:(-1,0),3:(-1,-1),4:(0,-1),5:(1,-1),6:(1,0),7:(1,1),8:(0,1)}

def require(ok, message):
    if not ok: raise RuntimeError(message)

def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024), b''): h.update(chunk)
    return h.hexdigest()

def sr(wkt):
    s = osr.SpatialReference(); require(bool(wkt), 'Missing CRS')
    require(s.ImportFromWkt(wkt)==0, 'Invalid CRS')
    s.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    return s

def read_band(ds):
    b = ds.GetRasterBand(1)
    raw = b.ReadAsArray().astype(np.float64)
    valid = np.isfinite(raw) & (b.GetMaskBand().ReadAsArray()!=0)
    nd = b.GetNoDataValue()
    if nd is not None and np.isfinite(nd): valid &= raw != nd
    # GDAL exposes packed values; apply scale/offset once, after excluding fill.
    scale, off = b.GetScale(), b.GetOffset()
    raw = raw * (1.0 if scale is None else scale) + (0.0 if off is None else off)
    raw[~valid] = np.nan
    return raw

def distances(x,y,xy):
    """Minimum planar distance to the polyline (not to vertices alone)."""
    d2=np.full(x.shape,np.inf)
    for (ax,ay),(bx,by) in zip(xy[:-1],xy[1:]):
        dx,dy=bx-ax,by-ay
        denom=dx*dx+dy*dy
        if denom==0: continue
        t=np.clip(((x-ax)*dx+(y-ay)*dy)/denom,0,1)
        d2=np.minimum(d2,(x-ax-t*dx)**2+(y-ay-t*dy)**2)
    return np.sqrt(d2)

def stats(a):
    a=np.asarray(a); a=a[np.isfinite(a)]
    if not len(a): return {'count':0}
    return {'count':int(len(a)), 'min':float(a.min()), 'median':float(np.median(a)), 'max':float(a.max()), 'mean':float(a.mean())}

def acquisition_window(path):
    matches = re.findall(r"(?<!\d)\d{8}T\d{6}(?!\d)", path.name)
    require(len(matches)==2, f"Cannot parse acquisition times: {path.name}")
    return " to ".join(datetime.strptime(x, "%Y%m%dT%H%M%S").strftime("%Y-%m-%dT%H:%M:%SZ") for x in matches)

def main():
    paths={'swot':NC,'wbm':WBM,'dem':V5/'Penal_Expanded_V5_DEM_UTM20N.tif',
           'direction':V5/'Penal_Expanded_V5_Direction_D8_Unweighted.tif',
           'partition':V5/'Trial09_Regional_Partition.tif'}
    for p in paths.values(): require(p.is_file(),f'Missing file: {p}')
    root=gdal.Open(str(NC)); subs={n.rsplit(':',1)[-1]:n for n,_ in root.GetSubDatasets()}
    names=['longitude','latitude','wse','wse_qual','wse_qual_bitwise','wse_uncert',
           'water_area','water_area_qual','water_frac','n_wse_pix','illumination_time','geoid']
    # Each granule has its own native grid; dimensions can differ between passes.
    require('wse' in subs, 'Variable missing: wse')
    native=gdal.Open(subs['wse'])
    native_shape=(native.RasterYSize,native.RasterXSize)
    native_gt=native.GetGeoTransform(can_return_null=True)
    require(min(native_shape)>0,'Empty SWOT raster')
    require(native_gt is not None,'Missing native WSE geotransform')
    require(np.allclose([native_gt[1],native_gt[2],native_gt[4],native_gt[5]],
                        [100,0,0,-100],rtol=0,atol=1e-6),
            f'Unexpected native WSE spacing/orientation: {native_gt}')
    native_crs=sr(native.GetProjection())
    require(native_crs.IsProjected() and abs(native_crs.GetLinearUnits()-1)<1e-9,
            'Native WSE grid must be projected in metres')
    print('NATIVE GRID:',native_shape,'spacing: 100 m')
    arrays={}; metadata={}
    for n in names:
        require(n in subs,f'Variable missing: {n}')
        ds=gdal.Open(subs[n]); geom=(ds.RasterYSize,ds.RasterXSize)
        require(geom==native_shape,f'Variable shape mismatch: {n} {geom}; expected {native_shape}')
        var_gt=ds.GetGeoTransform(can_return_null=True)
        if var_gt is not None:
            require(np.allclose(native_gt,var_gt,rtol=0,atol=1e-6),f'Grid mismatch: {n}')
        if ds.GetProjection():
            require(bool(native_crs.IsSame(sr(ds.GetProjection()))),f'Native CRS mismatch: {n}')
        arrays[n]=read_band(ds)
        require(arrays[n].shape==native_shape,f'Array shape mismatch: {n}')
        metadata[n]={'dataset':ds.GetMetadata(),'band':ds.GetRasterBand(1).GetMetadata()}
    native=None
    print('PASS: all scientific variables share the native raster dimensions; available grid metadata agree')
    dem=gdal.Open(str(paths['dem'])); gt=dem.GetGeoTransform(); h,w=dem.RasterYSize,dem.RasterXSize
    require((h,w)==(1026,1557) and np.allclose([gt[1],gt[2],gt[4],gt[5]],[30,0,0,-30]),'Unexpected V5 grid')
    projected=sr(dem.GetProjection()); expected=osr.SpatialReference(); expected.ImportFromEPSG(32620); expected.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    require(bool(projected.IsSame(expected)), 'V5 CRS is not EPSG:32620')
    local={}
    for n in ('wbm','direction','partition'):
        ds=gdal.Open(str(paths[n])); require((ds.RasterYSize,ds.RasterXSize)==(h,w),f'{n}: shape mismatch')
        require(np.allclose(ds.GetGeoTransform(),gt,rtol=0,atol=0.001),f'{n}: grid mismatch')
        require(bool(projected.IsSame(sr(ds.GetProjection()))),f'{n}: CRS mismatch')
        local[n]=ds.ReadAsArray()
    wbm,di,part=local['wbm'],local['direction'],local['partition']
    require(np.isin(wbm,[0,1,2,3]).all() and (wbm==1).sum()==320417,'WBM baseline mismatch')
    require((part==1).sum()==420728 and (part==2).sum()==24079 and (part==3).sum()==2403,'Partition mismatch')
    # Reproduce the V5 prefix up to the first ocean cell (same 190-cell V6-A route).
    inv=gdal.InvGeoTransform(gt); c0,r0=gdal.ApplyGeoTransform(inv,665043.2329,1128448.2913)
    r,c=math.floor(r0),math.floor(c0); route=[]; seen=set()
    while 0<=r<h and 0<=c<w and wbm[r,c]!=1:
        require((r,c) not in seen,'Cycle in V5 route'); seen.add((r,c))
        route.append(gdal.ApplyGeoTransform(gt,c+.5,r+.5))
        require(int(di[r,c]) in MOVES,'Unexpected terminal before ocean')
        dr,dc=MOVES[int(di[r,c])]; r+=dr; c+=dc
    require(0<=r<h and 0<=c<w and wbm[r,c]==1,'Ocean entry not found')
    route=np.asarray(route); length=np.linalg.norm(np.diff(route,axis=0),axis=1).sum()
    require(len(route)==190 and abs(length-6962.346314604057)<.01,'Route prefix mismatch')
    # Geolocation from co-indexed longitude and latitude arrays; transform only nearby cells.
    lon,lat=arrays['longitude'],arrays['latitude']
    geographic=osr.SpatialReference(); geographic.ImportFromEPSG(4326); geographic.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    tx=osr.CoordinateTransformation(geographic,projected)
    back=osr.CoordinateTransformation(projected,geographic)
    corners=[back.TransformPoint(*gdal.ApplyGeoTransform(gt,c,r)) for c in (0,w) for r in (0,h)]
    # 0.05 degree margin then precise projected bounds test.
    ll=np.asarray(corners); pre=np.isfinite(lon)&np.isfinite(lat)&(lon>=ll[:,0].min()-.05)&(lon<=ll[:,0].max()+.05)&(lat>=ll[:,1].min()-.05)&(lat<=ll[:,1].max()+.05)
    rr,cc=np.where(pre)
    if len(rr):
        xy=np.asarray(tx.TransformPoints(list(zip(lon[rr,cc].tolist(),lat[rr,cc].tolist()))))[:,:2]
    else: xy=np.empty((0,2))
    x,y=xy[:,0],xy[:,1]
    inside=np.isfinite(x)&np.isfinite(y)&(x>=gt[0])&(x<gt[0]+30*w)&(y<=gt[3])&(y>gt[3]-30*h)
    rr,cc,x,y=rr[inside],cc[inside],x[inside],y[inside]
    ir=np.floor((gt[3]-y)/30).astype(int); ic=np.floor((x-gt[0])/30).astype(int)
    require(((ir>=0)&(ir<h)&(ic>=0)&(ic<w)).all(),'Projected index outside reference')
    a={n:arr[rr,cc] for n,arr in arrays.items()}
    ocean=wbm[ir,ic]==1; cls=wbm[ir,ic]; basin=part[ir,ic]
    upstream=np.isin(basin,[1,2,3]); dq=distances(x,y,route)
    wse=a['wse']; q=a['wse_qual']; u=a['wse_uncert']; n=a['n_wse_pix']
    valid=np.isfinite(wse)&np.isin(q,[0,1,2,3]); nominal=valid&(q==0)&np.isfinite(u)&(u>=0)&np.isfinite(n)&(n>0)
    good_area=np.isfinite(a['water_area'])&(a['water_area']>=0)&(a['water_area_qual']==0)
    # Centre-cell assignment, not full 100 m footprint classification. Mixed coastal cells remain possible.
    regions={'domain':np.ones(len(rr),bool),'ocean_center':ocean,'non_ocean_center':~ocean,
             'V5_upstream_center':upstream&~ocean,'Debe_center':(basin==2)&~ocean,
             'Penal_center':(basin==3)&~ocean,'within_120m_pre_ocean_route_center':(dq<=120)&~ocean}
    report={'dataset':NC.name,'dataset_doi':DOI,'acquisition_utc':acquisition_window(NC),
            'native_spacing_m':100,'native_shape_rows_cols':list(native_shape),'native_geotransform':list(native_gt),'native_crs_wkt':native_crs.ExportToWkt(),'V5_run':V5.name,'V5_prefix_cells':190,'V5_prefix_length_m':float(length),
            'screening':'Nominal WSE quality=0, finite nonnegative reported uncertainty, n_wse_pix>0. Water area uses separate quality=0. Centre membership only. No resampling of SWOT values.',
            'vertical_reference':'WSE retained as supplied; datum/tidal correction reconciliation pending; no DEM subtraction.',
            'regions':{},'physical_validation_completed':False,'assimilation_performed':False}
    for name,m in regions.items():
        report['regions'][name]={'native_centers':int(m.sum()),'finite_wse':int((m&np.isfinite(wse)).sum()),
           'quality_counts_with_finite_wse':{str(k):int((m&valid&(q==k)).sum()) for k in range(4)},
           'nominal_wse_candidates':int((m&nominal).sum()),'nominal_wse_m':stats(wse[m&nominal]),
           'nominal_uncertainty_m':stats(u[m&nominal]),
           'nominal_uncertainty_at_most_m':{str(t):int((m&nominal&(u<=t)).sum()) for t in (.25,.5,1.)},
           'nominal_water_area_candidates':int((m&good_area).sum())}
    out=D/'Penal_SWOT_Observation_Audit'/datetime.now().strftime('%Y%m%d_%H%M%S_%f'); out.mkdir(parents=True)
    def nullable(v): return float(v) if np.isfinite(v) else None
    columns=['native_row','native_col','longitude','latitude','easting','northing','wbm_center','V5_partition_center','route_distance_m','nominal_wse','nominal_water_area']+names[2:]
    keep=np.isfinite(wse)|np.isfinite(a['water_area'])
    with (out/'SWOT_native_observations.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.writer(f); writer.writerow(columns)
        for i in np.flatnonzero(keep):
            writer.writerow([int(rr[i]),int(cc[i]),float(lon[rr[i],cc[i]]),float(lat[rr[i],cc[i]]),float(x[i]),float(y[i]),int(cls[i]),int(basin[i]),float(dq[i]),int(nominal[i]),int(good_area[i])]+[nullable(a[k][i]) for k in names[2:]])
    gp=out/'SWOT_nominal_WSE.gpkg'; dst=ogr.GetDriverByName('GPKG').CreateDataSource(str(gp)); layer=dst.CreateLayer('nominal_wse',projected,ogr.wkbPoint)
    fields=[('row',ogr.OFTInteger),('col',ogr.OFTInteger),('wse_m',ogr.OFTReal),('uncert_m',ogr.OFTReal),('wbm_center',ogr.OFTInteger),('partition',ogr.OFTInteger),('route_dist_m',ogr.OFTReal),('water_frac',ogr.OFTReal)]
    for name,typ in fields: layer.CreateField(ogr.FieldDefn(name,typ))
    layer.StartTransaction()
    for i in np.flatnonzero(nominal):
        feat=ogr.Feature(layer.GetLayerDefn()); point=ogr.Geometry(ogr.wkbPoint); point.AddPoint_2D(float(x[i]),float(y[i])); feat.SetGeometry(point)
        values=[int(rr[i]),int(cc[i]),float(wse[i]),float(u[i]),int(cls[i]),int(basin[i]),float(dq[i]),nullable(a['water_frac'][i])]
        for (name,_),v in zip(fields,values):
            if v is not None: feat.SetField(name,v)
        require(layer.CreateFeature(feat)==0,'Could not write feature')
    layer.CommitTransaction(); layer=None; dst=None
    report['input_sha256']={k:sha(v) for k,v in paths.items()}
    (out/'SWOT_observation_audit.json').write_text(json.dumps(report,indent=2,allow_nan=False),encoding='utf-8')
    (out/'SWOT_variable_metadata.json').write_text(json.dumps(metadata,indent=2),encoding='utf-8')
    if int(nominal.sum()) and 'iface' in globals(): iface.addVectorLayer(str(gp),'SWOT nominal WSE (candidate observations)','ogr')
    else:
        try:
            from qgis.utils import iface
            if int(nominal.sum()): iface.addVectorLayer(str(gp),'SWOT nominal WSE (candidate observations)','ogr')
        except ImportError: pass
    print(json.dumps(report,indent=2,allow_nan=False))
    print('OUTPUT FOLDER:',out)
    print('SWOT OBSERVATION AUDIT COMPLETE — NOT PHYSICAL VALIDATION')
    return report, out

def batch():
    from urllib.parse import urlparse, unquote
    manifest = D / 'Penal_SWOT_Research' / '20261208_084136' / 'raster_download_manifest.json'
    require(manifest.is_file(), f'Missing download manifest: {manifest}')
    items=json.loads(manifest.read_text(encoding='utf-8'))
    candidates=[]
    for item in items:
        filename=Path(unquote(urlparse(item['url']).path)).name
        if '_003_242_' in filename and '20230909T' in filename and filename.endswith('.nc'):
            candidates.append(D / filename)
    require(len(candidates)==2, f'Expected two pass 242 granules, found {len(candidates)}')
    missing=[p for p in candidates if not p.is_file()]
    require(not missing, 'Download these granules first: '+ '; '.join(str(p) for p in missing))
    global NC
    summary=[]
    for p in candidates:
        NC=p
        print('PROCESSING:', NC.name)
        report,out=main()
        summary.append({'dataset':report['dataset'],'acquisition_utc':report['acquisition_utc'],
                        'audit_folder':str(out),'native_shape_rows_cols':report['native_shape_rows_cols'],'regions':report['regions']})
    out=D/'Penal_SWOT_Pass242_Comparison'/datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    out.mkdir(parents=True)
    (out/'pass242_comparison.json').write_text(json.dumps({'granules':summary,'counts_are_per_granule_not_unique_across_granules':True,'physical_validation_completed':False},indent=2,allow_nan=False),encoding='utf-8')
    print('PASS 242 COMPARISON (per granule; do not sum overlapping observations)')
    for item in summary:
        print(item['dataset'])
        for k in ('domain','non_ocean_center','V5_upstream_center','Debe_center','Penal_center','within_120m_pre_ocean_route_center'):
            r=item['regions'][k]
            print(k, 'finite WSE:',r['finite_wse'],'nominal:',r['nominal_wse_candidates'],'quality:',r['quality_counts_with_finite_wse'])
    print('OUTPUT FOLDER:',out)

if __name__=='__main__': batch()
