"""V6-A: controlled ocean exclusion, fixed-grid D8 comparison.
Run in QGIS Python editor. V5 remains untouched. No physical outlet certification.
"""
from pathlib import Path
from datetime import datetime
from collections import deque
import hashlib, json, math, shutil
import numpy as np

MOVES={1:(-1,1),2:(-1,0),3:(-1,-1),4:(0,-1),5:(1,-1),6:(1,0),7:(1,1),8:(0,1)}
OUTLETS={'Regional':(665043.2329,1128448.2913),'Debe':(667113.2329,1127608.2913),'Penal':(669363.2329,1124728.2913)}

def require(ok,msg):
    if not ok: raise RuntimeError(msg)

def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()

def upstream(d,valid,start):
    h,w=d.shape; require(bool(valid[start]),'Outlet is masked')
    b=np.zeros(d.shape,bool); b[start]=True; q=deque([start])
    while q:
        r,c=q.popleft()
        for k,(dr,dc) in MOVES.items():
            y,x=r-dr,c-dc
            if 0<=y<h and 0<=x<w and valid[y,x] and not b[y,x] and d[y,x]==k:
                b[y,x]=True; q.append((y,x))
    return b

def trace(d,valid,start):
    h,w=d.shape; r,c=start; seen=set(); path=[]
    while 0<=r<h and 0<=c<w and valid[r,c]:
        if (r,c) in seen: return path,'cycle',None
        seen.add((r,c)); path.append((r,c)); k=int(d[r,c])
        if k not in MOVES:
            return path,'terminal_code',k
        dr,dc=MOVES[k]; r+=dr; c+=dc
    return path,'positive_link_to_mask_or_outside',None

def adjacent(mask):
    h,w=mask.shape; result=np.zeros_like(mask)
    padded=np.pad(mask,1,constant_values=False)
    for dr,dc in MOVES.values(): result |= padded[1+dr:1+dr+h,1+dc:1+dc+w]
    return result

def length(path):
    return sum(30*math.hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(path,path[1:]))

def compare(a,b):
    n=int(a.sum()); m=int(b.sum()); i=int((a&b).sum()); u=int((a|b).sum())
    return {'V5_cells':n,'V6A_cells':m,'V5_area_km2':n*.0009,'V6A_area_km2':m*.0009,
            'area_change_percent':100*(m-n)/n,'Jaccard_percent':100*i/u,
            'added_cells':int((b&~a).sum()),'removed_cells':int((a&~b).sum())}

def main():
    from osgeo import gdal,osr,ogr
    from qgis.core import QgsApplication,QgsProject,QgsRasterLayer,QgsVectorLayer,QgsSingleSymbolRenderer,QgsLineSymbol,QgsPalettedRasterRenderer
    from qgis.PyQt.QtGui import QColor
    import processing
    gdal.UseExceptions()
    D=Path.home()/'Downloads'; v5=D/'Penal_V5_Convergence'/'20261207_223242_732889'
    audit=D/'Penal_Coastal_Audit'/'20261207_233552_047853'/'coastal_audit_results.json'
    require(audit.is_file(),str(audit)); prior=json.loads(audit.read_text(encoding='utf-8'))
    paths={'dem':v5/'Penal_Expanded_V5_DEM_UTM20N.tif','direction':v5/'Penal_Expanded_V5_Direction_D8_Unweighted.tif','acc':v5/'Penal_Expanded_V5_FlowAcc_D8_Unweighted.tif','basin':v5/'Trial09_Regional_Catchment.tif','partition':v5/'Trial09_Regional_Partition.tif','wbm':D/'Penal_V5_Water_Body_Mask.tif'}
    hashes={k:sha(p) for k,p in paths.items()}
    require(all(hashes[k]==v for k,v in prior['input_sha256'].items()),'Input hashes differ from coastal audit')
    ref=gdal.Open(str(paths['dem'])); gt=ref.GetGeoTransform(); wkt=ref.GetProjection(); h,w=1026,1557
    target=osr.SpatialReference(); target.ImportFromEPSG(32620)
    def read(p):
        ds=gdal.Open(str(p)); require(ds is not None,str(p))
        require((ds.RasterYSize,ds.RasterXSize)==(h,w),'Grid shape differs: '+str(p))
        require(np.allclose(ds.GetGeoTransform(),gt,rtol=0,atol=.001),'Grid alignment differs: '+str(p))
        require(bool(ds.GetSpatialRef().IsSame(target)),'CRS differs: '+str(p))
        band=ds.GetRasterBand(1); a=band.ReadAsArray(); valid=(band.GetMaskBand().ReadAsArray()!=0)&np.isfinite(a)
        return a,valid
    dem,valid=read(paths['dem']); d5,dvalid=read(paths['direction']); a5,avalid=read(paths['acc']); wbm,wvalid=read(paths['wbm']); part,_=read(paths['partition']); basin,_=read(paths['basin'])
    require(valid.all() and dvalid.all() and avalid.all() and wvalid.all(),'Baseline has missing values')
    require(np.allclose([gt[1],gt[2],gt[4],gt[5]],[30,0,0,-30],rtol=0,atol=1e-8),'Unexpected pixel geometry')
    require(np.isin(wbm,[0,1,2,3]).all() and int((wbm==1).sum())==320417,'Unexpected water mask')
    land=wbm!=1; ocean=~land; shore=adjacent(ocean)&land
    def cell(xy):
        x,y=gdal.ApplyGeoTransform(gdal.InvGeoTransform(gt),*xy); return math.floor(y),math.floor(x)
    def center(rc): return gdal.ApplyGeoTransform(gt,rc[1]+.5,rc[0]+.5)
    starts={k:cell(v) for k,v in OUTLETS.items()}
    old={k:upstream(d5,valid,p) for k,p in starts.items()}
    require(np.array_equal(old['Regional'],basin==1) and np.array_equal(old['Debe'],part==2) and np.array_equal(old['Penal'],part==3),'Baseline catchments differ')
    require([int(old[k].sum()) for k in starts]==[447210,24079,2403],'Baseline cell counts differ')
    for k,p in starts.items(): require(a5[p]==old[k].sum(),f'Baseline accumulation differs: {k}')
    p5,t5,c5=trace(d5,valid,starts['Regional']); require(len(p5)==460 and c5==-4 and abs(length(p5)-18417.476169826088)<.01,'V5 route differs')
    first=next(i for i,p in enumerate(p5) if ocean[p]); require(first==190 and all(ocean[p] for p in p5[first:]),'Marine entry differs')
    prefix=p5[:first]
    print('PASS: V5 and coastal audit reproduced; first ocean index:',first)
    out=D/'Penal_V6A_Ocean_Mask'/datetime.now().strftime('%Y%m%d_%H%M%S_%f'); out.mkdir(parents=True)
    print('OUTPUT FOLDER:',out)
    def write(name,array,typ,nodata):
        p=out/name; ds=gdal.GetDriverByName('GTiff').Create(str(p),w,h,1,typ,options=['COMPRESS=LZW']); ds.SetGeoTransform(gt); ds.SetProjection(wkt)
        b=ds.GetRasterBand(1); b.SetNoDataValue(nodata); b.WriteArray(array); b.FlushCache(); ds=None; return p
    masked=dem.astype(np.float32).copy(); masked[ocean]=-9999
    require(np.array_equal(masked[land],dem[land]),'Retained terrain changed')
    p_dem=write('V6A_Ocean_Masked_DEM.tif',masked,gdal.GDT_Float32,-9999)
    check,cv=read(p_dem); require(np.array_equal(cv,land) and np.array_equal(check[land],dem[land]),'Written DEM differs')
    p_acc=out/'V6A_FlowAcc_D8.tif'; p_dir=out/'V6A_Direction_D8.tif'
    alg=next((x for x in ('grass:r.watershed','grass7:r.watershed') if QgsApplication.processingRegistry().algorithmById(x)),None)
    require(alg is not None,'GRASS watershed algorithm unavailable')
    extent=f'{gt[0]:.4f},{gt[0]+w*30:.4f},{gt[3]-h*30:.4f},{gt[3]:.4f} [EPSG:32620]'
    params={'elevation':str(p_dem),'flow':None,'depression':None,'blocking':None,'disturbed_land':None,'threshold':None,'convergence':5,'memory':300,'-s':True,'-a':False,'-4':False,'-b':False,'-m':False,'GRASS_REGION_PARAMETER':extent,'GRASS_REGION_CELLSIZE_PARAMETER':30,'GRASS_RASTER_FORMAT_OPT':'','GRASS_RASTER_FORMAT_META':'','accumulation':str(p_acc),'drainage':str(p_dir),'basin':None,'stream':None,'half_basin':None,'length_slope':None,'slope_steepness':None,'tci':None,'spi':None}
    (out/'grass_parameters.json').write_text(json.dumps(params,indent=2),encoding='utf-8')
    processing.run(alg,params)
    d6,dv=read(p_dir); a6,av=read(p_acc)
    require(not (dv&ocean).any() and not (av&ocean).any(),'GRASS produced values over excluded ocean')
    require((dv[land]).all() and (av[land]).all(),'Unexpected missing GRASS results on retained cells')
    require(np.isin(d6[land],list(range(-8,9))).all(),'Unexpected D8 codes')
    # Do not demand positive accumulation at a coast; report it separately.
    new={k:upstream(d6,land,p) for k,p in starts.items()}
    result={'scope':'Controlled ocean exclusion using Copernicus WBM; no channel burning; not independent coastline or physical outlet validation','input_sha256':hashes,'masked_cells':int(ocean.sum()),'masked_area_km2':int(ocean.sum())*.0009,'retained_cells':int(land.sum()),'retained_elevations_exact':True,'physical_outlet_validated':False,'basins':{},'routes':{}}
    routes={}
    for k,p in starts.items():
        b=new[k]; n=int(b.sum()); a=float(a6[p]); rr,cc=np.where(b)
        result['basins'][k]={**compare(old[k],b),'V5_ocean_cells':int((old[k]&ocean).sum()),'V6A_ocean_cells':int((b&ocean).sum()),'signed_accumulation':a,'cell_count_minus_absolute_accumulation':n-abs(a),'negative_accumulation_cells':int((b&(a6<0)).sum()),'outer_edge_cells_unique':int((b&((np.indices(b.shape)[0]==0)|(np.indices(b.shape)[0]==h-1)|(np.indices(b.shape)[1]==0)|(np.indices(b.shape)[1]==w-1))).sum()),'ocean_adjacent_cells':int((b&shore).sum()),'retained_direction_changes':int((old[k]&b&(d5!=d6)).sum())}
        path,term,code=trace(d6,land,p); routes[k]=path; end=path[-1]
        result['routes'][k]={'cells':len(path),'length_m':length(path),'termination':term,'terminal_direction':code,'terminal_coordinates':center(end),'terminal_WBM_class':int(wbm[end]),'terminal_adjacent_to_ocean':bool(shore[end]),'terminal_elevation_m':float(dem[end]),'ocean_vertices':sum(bool(ocean[x]) for x in path)}
    route=routes['Regional']; shared=set(route)&set(prefix)
    result['route_comparison']={'V5_full_length_m':length(p5),'V5_pre_ocean_length_m':length(prefix),'V6A_length_m':length(route),'V5_pre_ocean_cells':len(prefix),'V6A_cells':len(route),'shared_cells_with_V5_pre_ocean':len(shared),'Jaccard_percent':100*len(shared)/len(set(route)|set(prefix)),'V5_last_non_ocean_coordinates':center(prefix[-1]),'V6A_terminal_distance_from_V5_last_non_ocean_m':math.dist(center(route[-1]),center(prefix[-1]))}
    result['connectivity']={'pilot_overlap_cells':int((new['Debe']&new['Penal']).sum()),'pilot_cells_outside_regional':int(((new['Debe']|new['Penal'])&~new['Regional']).sum()),'regional_junction_on_both_pilot_routes':all(starts['Regional'] in routes[k] for k in ('Debe','Penal'))}
    result['diagnostic_checks']={'no_ocean_in_new_catchments':all(not (b&ocean).any() for b in new.values()),'no_ocean_in_new_routes':all(not ocean[p] for path in routes.values() for p in path),'no_detected_route_cycles':all(x['termination']!='cycle' for x in result['routes'].values()),'no_positive_link_to_mask_or_outside':all(x['termination']!='positive_link_to_mask_or_outside' for x in result['routes'].values()),'exact_absolute_accumulation_counts':all(x['cell_count_minus_absolute_accumulation']==0 for x in result['basins'].values()),'regional_ends_next_to_ocean':bool(shore[route[-1]])}
    change=np.zeros((h,w),np.uint8); change[old['Regional']&new['Regional']]=1; change[new['Regional']&~old['Regional']]=2; change[old['Regional']&~new['Regional']]=3
    p_change=write('V5_V6A_Watershed_Change.tif',change,gdal.GDT_Byte,0)
    for k,b in new.items(): write(f'V6A_{k}_Catchment.tif',b.astype(np.uint8),gdal.GDT_Byte,0)
    gp=out/'V5_V6A_Routes.gpkg'; store=ogr.GetDriverByName('GPKG').CreateDataSource(str(gp)); require(store is not None,'Cannot create GPKG')
    for label,path in [('V5_full',p5),('V5_pre_ocean',prefix),('V6A_Regional',route),('V6A_Debe',routes['Debe']),('V6A_Penal',routes['Penal'])]:
        lyr=store.CreateLayer(label,srs=target,geom_type=ogr.wkbLineString); lyr.CreateField(ogr.FieldDefn('length_m',ogr.OFTReal))
        if len(path)>1:
            geom=ogr.Geometry(ogr.wkbLineString)
            for p in path: geom.AddPoint_2D(*center(p))
            f=ogr.Feature(lyr.GetLayerDefn()); f.SetField('length_m',length(path)); f.SetGeometry(geom); require(lyr.CreateFeature(f)==0,'Route write failed'); f=None
        lyr=None
    store=None
    # Compare both routes against the same available waterway network, if loaded.
    # Report pre-ocean and full-route results separately (different denominators).
    try:
        from qgis.core import QgsGeometry,QgsPointXY,QgsCoordinateReferenceSystem,QgsCoordinateTransform,QgsWkbTypes,QgsRectangle,QgsFeatureRequest
        project=QgsProject.instance(); layers=project.mapLayersByName('Penal_Waterway_Network')
        require(len(layers)==1,'Expected exactly one loaded Penal_Waterway_Network layer')
        lyr=layers[0]; crs=QgsCoordinateReferenceSystem('EPSG:32620'); tr=QgsCoordinateTransform(lyr.crs(),crs,project); rev=QgsCoordinateTransform(crs,lyr.crs(),project)
        geoms={k:QgsGeometry.fromPolylineXY([QgsPointXY(*center(p)) for p in x]) for k,x in [('V5_full',p5),('V5_pre_ocean',prefix),('V6A',route)] if len(x)>1}
        bbox=QgsRectangle(geoms['V5_full'].boundingBox()); bbox.combineExtentWith(geoms['V6A'].boundingBox()); bbox.grow(120)
        candidates=[]
        for f in lyr.getFeatures(QgsFeatureRequest().setFilterRect(rev.transformBoundingBox(bbox))):
            g=QgsGeometry(f.geometry()); require(not g.isNull() and not g.isEmpty(),'Empty waterway geometry'); require(g.transform(tr)==0,'Waterway transform failed'); candidates.append(g)
        require(bool(candidates),'No mapped waterways available'); merged=QgsGeometry.unaryUnion(candidates); require(not merged.isEmpty(),'Waterway union failed')
        proximity={k:{} for k in geoms}
        for radius in (30,60,120):
            buf=merged.buffer(radius,16); require(not buf.isEmpty(),'Buffer failed')
            for k,g in geoms.items():
                l=g.intersection(buf).length(); proximity[k][str(radius)]={'length_m':l,'percent':100*l/g.length()}
        result['waterway_proximity']={'context_layer':lyr.name(),'candidate_features':len(candidates),'context_coverage_verified':False,'thresholds_m':[30,60,120],'results':proximity}
    except Exception as e:
        result['waterway_proximity']={'status':'not calculated','reason':str(e)}
    (out/'V5_V6A_Comparison.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    if '__file__' in globals() and Path(__file__).is_file(): shutil.copy2(__file__,out/'Penal_V6A_Ocean_Mask.py')
    project=QgsProject.instance(); layer=QgsRasterLayer(str(p_change),'V5–V6A catchment change'); require(layer.isValid(),'Change layer invalid')
    layer.setRenderer(QgsPalettedRasterRenderer(layer.dataProvider(),1,[QgsPalettedRasterRenderer.Class(i,QColor(c),n) for i,c,n in [(1,'#447d54','Retained'),(2,'#e6ab35','Added'),(3,'#bd3754','Removed')]])); project.addMapLayer(layer)
    for label,color in [('V5_full','#a94d67'),('V5_pre_ocean','#d69a32'),('V6A_Regional','#1767a0')]:
        lyr=QgsVectorLayer(str(gp)+'|layername='+label,label,'ogr'); require(lyr.isValid(),'Invalid route layer'); lyr.setRenderer(QgsSingleSymbolRenderer(QgsLineSymbol.createSimple({'line_color':color,'line_width':'0.65'}))); project.addMapLayer(lyr)
    print('\nV6-A OCEAN MASK COMPARISON'); print(json.dumps(result,indent=2)); print('OUTPUT FOLDER:',out); print('V6-A EXPERIMENT COMPLETE — PHYSICAL OUTLET NOT VALIDATED')

if __name__=='__main__': main()
