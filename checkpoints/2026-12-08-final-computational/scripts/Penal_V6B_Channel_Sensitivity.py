from pathlib import Path
from datetime import datetime
from collections import deque
from osgeo import gdal, ogr, osr
from qgis.core import QgsProject, QgsGeometry, QgsPointXY, QgsVectorLayer, QgsFeature, QgsField, QgsApplication, QgsVectorFileWriter
from qgis.PyQt.QtCore import QVariant
import processing
import numpy as np
import json, csv, math, hashlib

gdal.UseExceptions()
ogr.UseExceptions()
base = Path.home() / 'Downloads'
v5 = base / 'Penal_V5_Convergence' / '20261207_223242_732889'
dem_path = v5 / 'Penal_Expanded_V5_DEM_UTM20N.tif'
wbm_path = base / 'Penal_V5_Water_Body_Mask.tif'
hydro = base / 'Penal_Independent_Hydrography' / '20261208_093504' / 'Penal_OSM_Hydrography.gpkg'
for p in (dem_path, wbm_path, hydro):
    assert p.is_file(), f'Missing: {p}'
out = base / 'Penal_V6B_Channel_Sensitivity' / datetime.now().strftime('%Y%m%d_%H%M%S_%f')
out.mkdir(parents=True)

def digest(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda: f.read(1024*1024), b''):
            h.update(block)
    return h.hexdigest()

mask_ds = gdal.Open(str(wbm_path))
gt = mask_ds.GetGeoTransform()
projection = mask_ds.GetProjection()
ny, nx = mask_ds.RasterYSize, mask_ds.RasterXSize
shape = (ny, nx)
assert gt[1:] == (30.0, 0.0, gt[3], 0.0, -30.0)

def srs(wkt):
    s = osr.SpatialReference(wkt=wkt)
    s.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    return s

expected = osr.SpatialReference(); expected.ImportFromEPSG(32620)
expected.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
assert srs(projection).IsSame(expected)

def read_grid(path):
    ds = gdal.Open(str(path)); t = ds.GetGeoTransform()
    assert (ds.RasterYSize, ds.RasterXSize) == shape, f'Shape mismatch: {path}'
    assert srs(ds.GetProjection()).IsSame(expected), f'CRS mismatch: {path}'
    assert math.hypot(t[0]-gt[0], t[3]-gt[3]) <= .001, f'Origin mismatch: {path}'
    assert np.allclose([t[i] for i in (1,2,4,5)], [gt[i] for i in (1,2,4,5)], rtol=0, atol=1e-10)
    b = ds.GetRasterBand(1); a = b.ReadAsArray(); nd = b.GetNoDataValue()
    valid = np.isfinite(a)
    if nd is not None: valid &= a != nd
    return a, valid

def write_grid(path, arr, typ, nodata):
    ds = gdal.GetDriverByName('GTiff').Create(str(path), nx, ny, 1, typ, options=['COMPRESS=LZW','TILED=YES'])
    ds.SetGeoTransform(gt); ds.SetProjection(projection)
    b = ds.GetRasterBand(1); b.SetNoDataValue(nodata); b.WriteArray(arr); b.FlushCache(); ds = None

z, zv = read_grid(dem_path)
w, wv = read_grid(wbm_path)
assert wv.all() and np.isin(w, [0,1,2,3]).all(), 'Unknown WBM cells'
land = zv & (w != 1)
assert int(land.sum()) == 1277065, 'Unexpected V6-A mask extent'
# Burn river centreline cells only; GDAL default line rasterization.
osm = ogr.Open(str(hydro)); layer = osm.GetLayerByName('waterways')
assert layer.SetAttributeFilter("category = 'river'") == 0
assert layer.GetFeatureCount() == 52
assert srs(layer.GetSpatialRef().ExportToWkt()).IsSame(expected)
mem = gdal.GetDriverByName('MEM').Create('', nx, ny, 1, gdal.GDT_Byte)
mem.SetGeoTransform(gt); mem.SetProjection(projection); mem.GetRasterBand(1).Fill(0)
assert gdal.RasterizeLayer(mem, [1], layer, burn_values=[1]) == 0
burn = (mem.ReadAsArray() == 1) & land
assert burn.any() and not np.any(burn & (w == 1))
write_grid(out/'River_Burn_Mask.tif', np.where(land,burn,255).astype('uint8'), gdal.GDT_Byte,255)
water = QgsVectorLayer(str(hydro)+'|layername=waterways','OSM waterways','ogr')
assert water.isValid()
rivers = [QgsGeometry(f.geometry()) for f in water.getFeatures() if str(f['category']) == 'river']
assert len(rivers)==52 and all(g.isGeosValid() and g.length()>0 for g in rivers)
buffers = {r: QgsGeometry.unaryUnion([g.buffer(r,16) for g in rivers]) for r in (30,60,120)}
assert all(not b.isEmpty() and not b.lastError() for b in buffers.values())

offsets = {1:(-1,1),2:(-1,0),3:(-1,-1),4:(0,-1),5:(1,-1),6:(1,0),7:(1,1),8:(0,1)}
inv = gdal.InvGeoTransform(gt)

def cell(x,y):
    c,r = gdal.ApplyGeoTransform(inv,x,y); return math.floor(r),math.floor(c)

def xy(r,c):
    return gdal.ApplyGeoTransform(gt,c+.5,r+.5)

seeds = {'Regional':cell(665043.2329324678,1128448.2912847572), 'Debe':cell(667113.2329324678,1127608.2912847572), 'Penal':cell(669363.2329324678,1124728.2912847572)}
assert all(land[s] for s in seeds.values())

def upstream(d, start):
    seen=np.zeros(shape,dtype=bool); seen[start]=True; q=deque([start])
    while q:
        r,c=q.popleft()
        for k,(dr,dc) in offsets.items():
            a,b=r-dr,c-dc
            if 0<=a<ny and 0<=b<nx and land[a,b] and not seen[a,b] and d[a,b]==k:
                seen[a,b]=True; q.append((a,b))
    return seen

def trace(d,start):
    route=[]; seen=set(); r,c=start
    while 0<=r<ny and 0<=c<nx and land[r,c]:
        assert (r,c) not in seen, 'Cycle on traced route'
        seen.add((r,c)); route.append((r,c)); k=int(d[r,c])
        if k not in offsets: return route,k
        dr,dc=offsets[k]; r+=dr;c+=dc
    raise RuntimeError('Positive direction enters masked or outside cell')

def compare(a,b):
    union=int((a|b).sum()); inter=int((a&b).sum())
    return {'added_cells':int((b&~a).sum()),'removed_cells':int((a&~b).sum()),'jaccard_pct':100*inter/union}

alg=QgsApplication.processingRegistry().algorithmById('grass:r.watershed')
assert alg is not None, 'Enable GRASS Processing provider'
keys={p.name() for p in alg.parameterDefinitions()}
required={'elevation','accumulation','drainage','-s','GRASS_REGION_PARAMETER','GRASS_REGION_CELLSIZE_PARAMETER'}
assert required<=keys, f'Missing parameters: {required-keys}'
region=f'{gt[0]},{gt[0]+nx*30},{gt[3]-ny*30},{gt[3]} [EPSG:32620]'
rows=[]; baseline=None; base_route=None; base_end=None
report={'input_sha256':{p.name:digest(p) for p in (dem_path,wbm_path,hydro)},'river_features':52,'burn_cells':int(burn.sum()),'land_cells':int(land.sum()),'mask_source':'V5 WBM','region':region,'scenarios':[],'validation_completed':False,'conditioning_network_reused_for_alignment':True,'depths_are_sensitivity_scenarios_not_bathymetry':True}
route_layer=QgsVectorLayer('LineString?crs=EPSG:32620','V6B scenario routes','memory')
provider=route_layer.dataProvider(); provider.addAttributes([QgsField('scenario',QVariant.String),QgsField('depth_m',QVariant.Double)]); route_layer.updateFields()
print('V6-B CHANNEL SENSITIVITY:',out,flush=True)
print('River cells:',int(burn.sum()),flush=True)
for tag,depth in [('V6B00',0),('V6B05',.5),('V6B10',1),('V6B20',2),('V6B30',3)]:
    print('\nRUNNING',tag,'depth',depth,flush=True)
    folder=out/tag; folder.mkdir()
    surface=np.full(shape,-9999,dtype='float32'); surface[land]=z[land]; surface[burn]-=depth
    assert np.array_equal(surface[land & ~burn],z[land & ~burn].astype('float32'))
    terrain=folder/'Terrain.tif'; acc=folder/'Accumulation.tif'; dr=folder/'Direction.tif'
    write_grid(terrain,surface,gdal.GDT_Float32,-9999)
    p={'elevation':str(terrain),'accumulation':str(acc),'drainage':str(dr),'-s':True,'-a':False,'-4':False,'-b':False,'-m':False,'convergence':5,'memory':300,'GRASS_REGION_PARAMETER':region,'GRASS_REGION_CELLSIZE_PARAMETER':30}
    for k in ('depression','flow','disturbed_land','blocking','retention','threshold','max_slope_length','tci','spi','basin','stream','half_basin','length_slope','slope_steepness'):
        if k in keys: p[k]=None
    p={k:v for k,v in p.items() if k in keys}
    (folder/'GRASS_parameters.json').write_text(json.dumps(p,indent=2),encoding='utf-8')
    processing.run('grass:r.watershed',p)
    raw,dv=read_grid(dr); a,av=read_grid(acc)
    assert dv[land].all() and av[land].all(), 'Missing land directions/accumulation'
    assert np.isin(raw[land],list(range(-8,9))).all(), 'Invalid direction code'
    d=np.where(land,raw,0).astype('int16')
    # Check all positive links globally for valid targets.
    for k,(di,dj) in offsets.items():
        rr,cc=np.where(land & (d==k)); tr=rr+di; tc=cc+dj
        assert ((tr>=0)&(tr<ny)&(tc>=0)&(tc<nx)).all(), 'Positive link outside grid'
        assert land[tr,tc].all(), 'Positive link to masked terrain'
    basins={n:upstream(d,s) for n,s in seeds.items()}
    paths={n:trace(d,s) for n,s in seeds.items()}
    route,terminal=paths['Regional']; end=route[-1]
    assert len(route)>=2
    geom=QgsGeometry.fromPolylineXY([QgsPointXY(*xy(*rc)) for rc in route]); length=geom.length()
    coast_adjacent=any(0<=end[0]+i<ny and 0<=end[1]+j<nx and w[end[0]+i,end[1]+j]==1 for i,j in offsets.values())
    if baseline is None:
        assert len(route)==190 and abs(length-6962.346314604056)<.001, 'Control route not reproduced; stop before conditioning'
        assert math.dist(xy(*end),(661653.2329324678,1131748.2912847572))<.001
        baseline=basins; base_route=set(route); base_end=end
    metrics={}
    for n,b in basins.items():
        ncell=int(b.sum()); v=float(a[seeds[n]])
        assert abs(abs(v)-ncell)<.001, f'{tag} {n}: accumulation count mismatch'
        metrics[n]={'cells':ncell,'area_km2':ncell*.0009,'signed_accumulation':v,'negative_accumulation_cells':int((b&(a<0)).sum()),'grid_edge_cells':int(b[0,:].sum()+b[-1,:].sum()+b[1:-1,0].sum()+b[1:-1,-1].sum()),**compare(baseline[n],b)}
        write_grid(folder/(n+'_Catchment.tif'),np.where(land,b,255).astype('uint8'),gdal.GDT_Byte,255)
    proximity={}
    for radius,buffer in buffers.items():
        g=geom.intersection(buffer); assert not g.lastError(),g.lastError()
        matched=0 if g.isEmpty() else g.length(); assert 0<=matched<=length+.001
        proximity[str(radius)]=100*matched/length
    if depth == 0:
        for radius, expected_pct in [('30',53.31131943960487),('60',57.536153078295165),('120',64.57801487318763)]:
            assert abs(proximity[radius]-expected_pct)<.001, 'Control river proximity not reproduced'
    pilot_overlap=int((basins['Debe']&basins['Penal']).sum())
    pilot_outside={n:int((basins[n]&~basins['Regional']).sum()) for n in ('Debe','Penal')}
    pilot_connect={n:seeds['Regional'] in paths[n][0] for n in ('Debe','Penal')}
    rec={'scenario':tag,'depth_m':depth,'watersheds':metrics,'route_cells':len(route),'route_length_m':length,'terminal_code':terminal,'endpoint_xy':xy(*end),'endpoint_ocean_adjacent':bool(coast_adjacent),'endpoint_displacement_m':math.dist(xy(*end),xy(*base_end)),'route_cell_jaccard_pct':100*len(set(route)&base_route)/len(set(route)|base_route),'river_proximity_pct':proximity,'pilot_overlap_cells':pilot_overlap,'pilot_outside_regional_cells':pilot_outside,'pilot_connects_to_junction':pilot_connect}
    report['scenarios'].append(rec)
    (folder/'Scenario.json').write_text(json.dumps(rec,indent=2),encoding='utf-8')
    (out/'V6B_Comparison.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    rows.append({'scenario':tag,'depth_m':depth,'regional_area_km2':metrics['Regional']['area_km2'],'regional_jaccard_pct':metrics['Regional']['jaccard_pct'],'debe_area_km2':metrics['Debe']['area_km2'],'penal_area_km2':metrics['Penal']['area_km2'],'route_length_m':length,'route_jaccard_pct':rec['route_cell_jaccard_pct'],'endpoint_displacement_m':rec['endpoint_displacement_m'],'ocean_adjacent':coast_adjacent,'terminal_code':terminal,'river_within_30m_pct':proximity['30'],'river_within_60m_pct':proximity['60'],'river_within_120m_pct':proximity['120'],'debe_connected':pilot_connect['Debe'],'penal_connected':pilot_connect['Penal']})
    with (out/'V6B_Comparison.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys());writer.writeheader();writer.writerows(rows)
    feature=QgsFeature(route_layer.fields());feature.setGeometry(geom);feature.setAttributes([tag,float(depth)])
    assert provider.addFeatures([feature])[0]
    print(json.dumps(rec,indent=2),flush=True)
route_layer.updateExtents()
options=QgsVectorFileWriter.SaveVectorOptions(); options.driverName='GPKG'; options.layerName='regional_routes'
route_file=out/'V6B_Regional_Routes.gpkg'
status=QgsVectorFileWriter.writeAsVectorFormatV3(route_layer,str(route_file),QgsProject.instance().transformContext(),options)
assert status[0]==QgsVectorFileWriter.NoError,status
QgsProject.instance().addMapLayer(QgsVectorLayer(str(route_file)+'|layername=regional_routes','V6B regional routes','ogr'))
report['all_five_scenarios_completed']=True
(out/'V6B_Comparison.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('\nOUTPUT FOLDER:',out)
print('V6-B CHANNEL SENSITIVITY COMPLETE — NOT PHYSICAL VALIDATION')
