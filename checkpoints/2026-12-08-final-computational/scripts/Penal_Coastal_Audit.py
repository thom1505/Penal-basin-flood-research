"""Read-only V5 coastal diagnostic. Run in QGIS Python editor.
Water classes follow Copernicus WBM; 255 denotes unknown in aligned export.
No physical river-mouth identification or terrain correction is performed.
"""
from pathlib import Path
from datetime import datetime
import csv, json, math, hashlib
import numpy as np
from osgeo import gdal, ogr, osr

gdal.UseExceptions()
MOVES = {1:(-1,1),2:(-1,0),3:(-1,-1),4:(0,-1),5:(1,-1),6:(1,0),7:(1,1),8:(0,1)}
CLASSES = {0:'no_water_classified',1:'ocean',2:'lake',3:'river',255:'unknown'}

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def trace(direction, dem, mask, gt, start):
    r,c = start
    h,w = direction.shape
    rows=[]; seen=set(); distance=0.0
    while 0 <= r < h and 0 <= c < w:
        require((r,c) not in seen, 'Cycle in downstream route')
        seen.add((r,c))
        x,y=gdal.ApplyGeoTransform(gt,c+.5,r+.5)
        value=int(mask[r,c]); code=int(direction[r,c])
        rows.append(dict(index=len(rows),row=r,col=c,easting=x,northing=y,
                         distance_m=distance,elevation_m=float(dem[r,c]),
                         water_class=value,classification=CLASSES[value],direction=code))
        if code not in MOVES:
            return rows,code
        dr,dc=MOVES[code]
        distance+=30*math.hypot(dr,dc); r+=dr; c+=dc
    raise RuntimeError('Unexpected positive direction leaving raster')

def summarize_route(rows):
    counts={name:sum(p['water_class']==v for p in rows) for v,name in CLASSES.items()}
    ocean=[p['index'] for p in rows if p['water_class']==1]
    first=ocean[0] if ocean else None
    transitions=[dict(index=p['index'],distance_m=p['distance_m'],from_class=prev['classification'],to_class=p['classification'])
                 for prev,p in zip(rows,rows[1:]) if prev['water_class']!=p['water_class']]
    # Centre-to-centre link lengths allocated half to each endpoint class.
    # This is an approximate raster-based length attribution, not a surveyed shoreline.
    lengths={name:0.0 for name in CLASSES.values()}
    for a,b in zip(rows,rows[1:]):
        half=(b['distance_m']-a['distance_m'])/2
        lengths[a['classification']]+=half; lengths[b['classification']]+=half
    total=rows[-1]['distance_m']
    return dict(route_cells=len(rows),route_length_m=total,route_cell_counts=counts,
        route_length_by_class_m=lengths,route_length_by_class_percent={k:100*v/total if total else 0 for k,v in lengths.items()},
        first_ocean_cell=rows[first] if first is not None else None,
        preceding_non_ocean_candidate=rows[first-1] if first is not None and first>0 and rows[first-1]['water_class'] in (0,2,3) else None,
        route_distance_after_first_ocean_m=total-rows[first]['distance_m'] if first is not None else None,
        non_ocean_cells_after_first_entry=sum(p['water_class'] in (0,2,3) for p in rows[first+1:]) if first is not None else None,
        unknown_cells_after_first_entry=sum(p['water_class']==255 for p in rows[first+1:]) if first is not None else None,
        class_transitions=transitions,terminal_cell=rows[-1])

def sha256(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()

def main():
    D=Path.home()/'Downloads'
    run='20261207_223242_732889'; V=D/'Penal_V5_Convergence'/run
    paths={'dem':V/'Penal_Expanded_V5_DEM_UTM20N.tif',
           'direction':V/'Penal_Expanded_V5_Direction_D8_Unweighted.tif',
           'basin':V/'Trial09_Regional_Catchment.tif',
           'partition':V/'Trial09_Regional_Partition.tif',
           'wbm':D/'Penal_V5_Water_Body_Mask.tif'}
    ds={}
    for k,p in paths.items():
        require(p.is_file(),f'Missing {p}'); ds[k]=gdal.Open(str(p)); require(ds[k] is not None,f'Cannot open {p}')
    ref=ds['dem']; gt=ref.GetGeoTransform(); shape=(1026,1557)
    crs=osr.SpatialReference(); crs.ImportFromEPSG(32620)
    require(np.allclose([gt[1],gt[2],gt[4],gt[5]],[30,0,0,-30],rtol=0,atol=1e-8),'Unexpected DEM pixel dimensions')
    for k,d in ds.items():
        require((d.RasterYSize,d.RasterXSize)==shape,f'{k} grid dimensions differ')
        require(np.allclose(d.GetGeoTransform(),gt,rtol=0,atol=.001),f'{k} alignment differs')
        require(d.GetSpatialRef() is not None and bool(d.GetSpatialRef().IsSame(crs)),f'{k} CRS differs')
    dem=ref.ReadAsArray(); direction=ds['direction'].ReadAsArray(); mask=ds['wbm'].ReadAsArray()
    basin=ds['basin'].ReadAsArray()==1; part=ds['partition'].ReadAsArray()
    require(np.isin(mask,list(CLASSES)).all(),'Unexpected WBM classes')
    require(int(basin.sum())==447210,'Regional mask cell count changed')
    require(int((part==2).sum())==24079 and int((part==3).sum())==2403,'Pilot counts changed')
    require(np.array_equal(basin,np.isin(part,[1,2,3])),'Partition and basin differ')
    expected={0:1275884,1:320417,2:699,3:482,255:0}
    require(all(int((mask==v).sum())==n for v,n in expected.items()),'WBM counts differ from supplied log')
    px,py=gdal.ApplyGeoTransform(gdal.InvGeoTransform(gt),665043.2329324678,1128448.2912847572)
    rows,terminal=trace(direction,dem,mask,gt,(math.floor(py),math.floor(px)))
    require(len(rows)==460 and terminal==-4 and abs(rows[-1]['distance_m']-18417.476169826088)<.01,'V5 route differs')
    require(sum(p['elevation_m']<=0 for p in rows)==281,'Elevation audit differs')
    print('PASS: V5 domain, WBM, watershed, pilots and downstream route reproduced')
    areas={}
    for label,region in [('domain',np.ones(shape,dtype=bool)),('regional',basin),('Debe',part==2),('Penal',part==3)]:
        areas[label]={}
        for val,name in CLASSES.items():
            n=int((region & (mask==val)).sum()); areas[label][name]={'cells':n,'area_km2':round(n*.0009,4),'percent':100*n/int(region.sum())}
    report={'scope':'Copernicus WBM diagnostic; same product family as DEM, not independent physical validation',
            'v5_run':run,'source_tile':'Copernicus_DSM_COG_10_N10_00_W062_00_WBM.tif',
            'physical_outlet_validated':False,'terrain_modified':False,
            'water_classes_by_region':areas,'route':summarize_route(rows),
            'length_method':'Half of each centre-to-centre link length assigned to each endpoint class; approximate, not surveyed.',
            'input_sha256':{k:sha256(p) for k,p in paths.items()}}
    out=D/'Penal_Coastal_Audit'/datetime.now().strftime('%Y%m%d_%H%M%S_%f'); out.mkdir(parents=True)
    with (out/'route_water_classes.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    (out/'coastal_audit_results.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    gp=out/'coastal_route.gpkg'; driver=ogr.GetDriverByName('GPKG'); store=driver.CreateDataSource(str(gp))
    require(store is not None,'Cannot create GeoPackage')
    layer=store.CreateLayer('route_points',srs=crs,geom_type=ogr.wkbPoint)
    for name,typ in [('idx',ogr.OFTInteger),('class_id',ogr.OFTInteger),('class_name',ogr.OFTString),('distance_m',ogr.OFTReal),('elevation_m',ogr.OFTReal)]:
        layer.CreateField(ogr.FieldDefn(name,typ))
    for p in rows:
        feat=ogr.Feature(layer.GetLayerDefn())
        for k,v in [('idx',p['index']),('class_id',p['water_class']),('class_name',p['classification']),('distance_m',p['distance_m']),('elevation_m',p['elevation_m'])]: feat.SetField(k,v)
        geom=ogr.Geometry(ogr.wkbPoint); geom.AddPoint_2D(p['easting'],p['northing']); feat.SetGeometry(geom)
        require(layer.CreateFeature(feat)==0,'Cannot write route point')
    layer=None; store=None
    try:
        from qgis.utils import iface
        from qgis.core import QgsVectorLayer,QgsProject,QgsCategorizedSymbolRenderer,QgsRendererCategory,QgsMarkerSymbol
        colors={0:'#548b49',1:'#2869bd',2:'#69bade',3:'#8156a7',255:'#888888'}
        lyr=QgsVectorLayer(str(gp)+'|layername=route_points','V5 coastal route — WBM classification','ogr')
        require(lyr.isValid(),'Invalid QGIS output layer')
        cats=[QgsRendererCategory(v,QgsMarkerSymbol.createSimple({'name':'circle','color':colors[v],'size':'1.6','outline_style':'no'}),name) for v,name in CLASSES.items()]
        lyr.setRenderer(QgsCategorizedSymbolRenderer('class_id',cats)); QgsProject.instance().addMapLayer(lyr)
    except Exception as e:
        print('QGIS display warning:',e)
    print('\nCOASTAL AUDIT RESULTS'); print(json.dumps(report,indent=2)); print('OUTPUT FOLDER:',out); print('COASTAL AUDIT COMPLETE — PHYSICAL OUTLET NOT VALIDATED')

if __name__=='__main__': main()
