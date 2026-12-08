"""QGIS 3.44: Trial 09 location map with surface elevation, context and pilot inset.
Run in the QGIS Python editor. Requires the verified V5 run and existing OSM layers.
Optional: load broader context layers named V5_Road_Network, V5_Waterway_Network,
V5_Towns_Villages. These are preferred, but completeness still needs validation.
No input datasets or existing layouts are overwritten.
"""
from pathlib import Path
from datetime import datetime
import json
import numpy as np
from osgeo import gdal, ogr, osr
from qgis.core import (Qgis, QgsProject, QgsCoordinateReferenceSystem,
    QgsCoordinateTransform, QgsRectangle, QgsGeometry, QgsFeature,
    QgsVectorLayer, QgsRasterLayer, QgsSingleSymbolRenderer,
    QgsPalettedRasterRenderer, QgsFillSymbol, QgsLineSymbol, QgsMarkerSymbol,
    QgsPalLayerSettings, QgsVectorLayerSimpleLabeling, QgsTextFormat,
    QgsTextBufferSettings, QgsPrintLayout, QgsLayoutItemPage, QgsLayoutItemMap,
    QgsLayoutItemLabel, QgsLayoutItemShape, QgsLayoutItemScaleBar,
    QgsLayoutPoint, QgsLayoutSize, QgsLayoutExporter)
from qgis.PyQt.QtGui import QColor, QFont
from qgis.utils import iface

gdal.UseExceptions()
D = Path.home() / 'Downloads'
V = D / 'Penal_V5_Convergence' / '20261207_223242_732889'
P = QgsProject.instance()
CRS = QgsCoordinateReferenceSystem('EPSG:32620')
SRS = osr.SpatialReference(); SRS.ImportFromEPSG(32620)
STAMP = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
O = D / 'Penal_Location_Map' / STAMP
R = json.loads((V/'convergence_results.json').read_text(encoding='utf-8'))
assert R['numerical_criteria_passed'] and R['V5']['Regional']['cells']==447210

def read(path):
    ds=gdal.Open(str(path)); assert ds is not None, str(path)
    b=ds.GetRasterBand(1); a=b.ReadAsArray()
    valid=(b.GetMaskBand().ReadAsArray()!=0)&np.isfinite(a)
    assert osr.SpatialReference(wkt=ds.GetProjection()).IsSame(SRS), str(path)
    return ds,a,valid

pd,part,pv=read(V/'Trial09_Regional_Partition.tif')
ed,dem,ev=read(V/'Penal_Expanded_V5_DEM_UTM20N.tif')
gt=pd.GetGeoTransform(); wkt=pd.GetProjection()
assert part.shape==dem.shape==(1026,1557) and ev.all()
assert np.allclose(gt,ed.GetGeoTransform(),rtol=0,atol=.001)
assert np.allclose([gt[1],gt[2],gt[4],gt[5]],[30,0,0,-30],rtol=0,atol=1e-8)
assert [int((pv&(part==i)).sum()) for i in (1,2,3,4)]==[420728,24079,2403,0]
region=pv & np.isin(part,[1,2,3]); debe=pv & (part==2); penal=pv & (part==3)
assert int(region.sum())==447210
print('PASS: V5 grid and all catchment areas verified')

# Resolve actual local vector context before creating the map.
def context(preferred,original):
    for name in (preferred,original):
        for l in P.mapLayersByName(name):
            if isinstance(l,QgsVectorLayer) and l.isValid() and l.crs().isValid():
                return l.clone(),name
    paths=[D/'Penal_Atlas_Context.gpkg',D/'Penal_Research_Atlas'/'Penal_Atlas_Context.gpkg']
    paths += sorted((D/'Penal_Research_Atlas').rglob('Penal_Atlas_Context.gpkg'))
    for p in paths:
        if p.exists():
            l=QgsVectorLayer(str(p)+'|layername='+original,original,'ogr')
            if l.isValid() and l.crs().isValid(): return l,original
    raise RuntimeError('Load missing context layer: '+original)

roads,rname=context('V5_Road_Network','Penal_Road_Network')
water,wname=context('V5_Waterway_Network','Penal_Waterway_Network')
towns,tname=context('V5_Towns_Villages','Penal_Towns_Villages')
assert all(l.featureCount()>0 for l in (roads,water,towns)), 'Empty context layer'
O.mkdir(parents=True,exist_ok=False); (O/'data').mkdir()

# Polygonize exact raster masks, preserving the 30 m grid (no smoothing).
gpkg=O/'data'/'Trial09_Location_Boundaries.gpkg'
gp=ogr.GetDriverByName('GPKG').CreateDataSource(str(gpkg))
for name,mask in [('regional',region),('debe',debe),('penal',penal)]:
    mem=gdal.GetDriverByName('MEM').Create('',part.shape[1],part.shape[0],1,gdal.GDT_Byte)
    mem.SetGeoTransform(gt); mem.SetProjection(wkt); b=mem.GetRasterBand(1); b.WriteArray(mask.astype(np.uint8))
    layer=gp.CreateLayer(name,SRS,ogr.wkbPolygon); layer.CreateField(ogr.FieldDefn('value',ogr.OFTInteger))
    assert gdal.Polygonize(b,b,layer,0,[])==0
    area=sum(f.GetGeometryRef().GetArea() for f in layer)
    assert abs(area-int(mask.sum())*900)<.01, (name,area)
    layer=None; b=None; mem=None
gp=None

def reg(l,name):
    assert l.isValid(),name
    l.setName(name+' | '+STAMP); P.addMapLayer(l,False); return l

def boundary(name,color,width):
    l=QgsVectorLayer(str(gpkg)+'|layername='+name,name,'ogr')
    l.setRenderer(QgsSingleSymbolRenderer(QgsFillSymbol.createSimple({'style':'no','outline_color':color,'outline_width':str(width)})))
    return reg(l,name)

regional=boundary('regional','#1c4231',.65)
debe_l=boundary('debe','#1d58a3',.8)
penal_l=boundary('penal','#b53241',.8)

# Discrete elevation classes, not an ocean or flood classification.
EC=[(0,'#d4e3e6','<= 0 m'),(1,'#e9eddd','> 0 - 5 m'),(2,'#c9d9b4','> 5 - 20 m'),(3,'#a9c18e','> 20 - 50 m'),(4,'#d9c69a','> 50 - 100 m'),(5,'#b39776','> 100 m')]
a=np.searchsorted([0,5,20,50,100],dem,side='left').astype(np.uint8)
epath=O/'data'/'V5_Location_Elevation_Classes.tif'
ds=gdal.GetDriverByName('GTiff').Create(str(epath),a.shape[1],a.shape[0],1,gdal.GDT_Byte,options=['COMPRESS=LZW']); ds.SetGeoTransform(gt); ds.SetProjection(wkt)
b=ds.GetRasterBand(1); b.SetNoDataValue(255); b.WriteArray(a); b.FlushCache(); b=None; ds=None
elev=QgsRasterLayer(str(epath),'Surface elevation','gdal'); elev.setRenderer(QgsPalettedRasterRenderer(elev.dataProvider(),1,[QgsPalettedRasterRenderer.Class(i,QColor(c),t) for i,c,t in EC])); reg(elev,'Surface elevation')

# Main-map labels prioritize recognizable settlements; inset includes other named places.
def name_field(l):
    return next((f.name() for f in l.fields() if f.name().lower()=='name'),None)

def labels(l,size,expression=None,color='#243644'):
    field=name_field(l)
    if not field: return False
    q='"'+field.replace('"','""')+'"'
    settings=QgsPalLayerSettings(); settings.isExpression=True; settings.fieldName=expression.replace('@NAME@',q) if expression else q
    fmt=QgsTextFormat(); fmt.setFont(QFont('Arial',size)); fmt.setSize(size); fmt.setColor(QColor(color)); buf=QgsTextBufferSettings(); buf.setEnabled(True); buf.setSize(.65); buf.setColor(QColor('white')); fmt.setBuffer(buf); settings.setFormat(fmt)
    l.setLabeling(QgsVectorLayerSimpleLabeling(settings)); l.setLabelsEnabled(True); return True

roads.setRenderer(QgsSingleSymbolRenderer(QgsLineSymbol.createSimple({'line_color':'107,112,120,170','line_width':'0.16'}))); roads.setLabelsEnabled(False)
water.setRenderer(QgsSingleSymbolRenderer(QgsLineSymbol.createSimple({'line_color':'25,115,165,230','line_width':'0.30'}))); water.setLabelsEnabled(False)
towns.setRenderer(QgsSingleSymbolRenderer(QgsMarkerSymbol.createSimple({'name':'circle','color':'#5e2936','outline_color':'#ffffff','outline_width':'0.25','size':'1.8'})))
keys=['penal','debe','san fernando','la romain','diamond','wellington','hermitage','philippine','phillipine','esperance','monkey town','barrackpore','lengua village','basseterre','bassetterre','princes town','siparia','fyzabad','moruga','tableland','rio claro','gasparillo']
expr='CASE WHEN lower(trim(@NAME@)) IN ('+','.join("'"+x+"'" for x in keys)+') THEN @NAME@ END'
assert labels(towns,10,expr), 'Town layer needs a name field'
for l,n in [(roads,'Streets and roads'),(water,'Mapped rivers and waterways'),(towns,'Settlements')]: reg(l,n)
roads_in=roads.clone(); water_in=water.clone(); towns_in=towns.clone()
# Inset: named rivers and key towns only; street geometry remains visible.
labels(water_in,7,color='#17618a'); labels(towns_in,9,expr)
for l,n in [(roads_in,'Inset roads'),(water_in,'Inset rivers'),(towns_in,'Inset towns')]: reg(l,n)

# Fixed model junction, not a coastal outlet.
j=QgsVectorLayer('Point?crs=EPSG:32620','Fixed junction','memory'); f=QgsFeature(); f.setGeometry(QgsGeometry.fromWkt('POINT(665043.2329 1128448.2913)')); assert j.dataProvider().addFeatures([f])[0]; j.updateExtents(); j.setRenderer(QgsSingleSymbolRenderer(QgsMarkerSymbol.createSimple({'name':'diamond','color':'#20252b','outline_color':'white','outline_width':'.25','size':'3'}))); reg(j,'Fixed junction')

# Full catchment with geographic context; local locator inset around the pilots.
extent=QgsRectangle(regional.extent()); extent.scale(1.16)
close=QgsRectangle(debe_l.extent()); close.combineExtentWith(penal_l.extent()); close.scale(1.26)
L=QgsPrintLayout(P); L.initializeDefaults(); L.setName('00 | Penal-Debe study area location | '+STAMP); L.pageCollection().pages()[0].setPageSize('A3',QgsLayoutItemPage.Landscape)

def label(t,x,y,w,h,size=10,bold=False,color='#23333e'):
    l=QgsLayoutItemLabel(L); l.setText(t); f=QFont('Arial',size); f.setBold(bold); l.setFont(f); l.setFontColor(QColor(color)); L.addLayoutItem(l); l.attemptMove(QgsLayoutPoint(x,y)); l.attemptResize(QgsLayoutSize(w,h)); return l

def mapframe(x,y,w,h,e,layers):
    m=QgsLayoutItemMap(L); L.addLayoutItem(m); m.attemptMove(QgsLayoutPoint(x,y)); m.attemptResize(QgsLayoutSize(w,h)); m.setCrs(CRS); m.setMapRotation(0); m.setLayers(layers); m.setKeepLayerSet(True); m.zoomToExtent(e); m.setFrameEnabled(True); m.setFrameStrokeColor(QColor('#263640')); return m

def swatch(c,x,y,kind='area'):
    if kind=='point': label('◆' if c=='#20252b' else '●',x,y-1,8,7,12,True,c); return
    s=QgsLayoutItemShape(L); s.setShapeType(QgsLayoutItemShape.Rectangle); s.setSymbol(QgsFillSymbol.createSimple({'color':c,'outline_color':c,'outline_width':'.1'})); L.addLayoutItem(s); s.attemptMove(QgsLayoutPoint(x,y+(2 if kind=='line' else 0))); s.attemptResize(QgsLayoutSize(7,.8 if kind=='line' else 4))

def scale(m,x,y,km):
    s=QgsLayoutItemScaleBar(L); s.setStyle('Single Box'); s.setLinkedMap(m); s.applyDefaultSize(); s.setUnits(Qgis.DistanceUnit.Kilometers); s.setUnitLabel('km'); s.setNumberOfSegments(2); s.setNumberOfSegmentsLeft(0); s.setUnitsPerSegment(km); L.addLayoutItem(s); s.attemptMove(QgsLayoutPoint(x,y)); return s

label('Penal–Debe | Study area location',10,5,398,14,24,True)
label('Southern Trinidad, Trinidad and Tobago  •  Trial 09 regional contributing area  •  V5 terrain and mapped infrastructure',10,21,399,10,12)
main=mapframe(10,35,285,218,extent,[towns,j,penal_l,debe_l,regional,roads,water,elev]); L.setReferenceMap(main)
label('PILOT AREA LOCATOR / DETAIL',302,34,109,7,11,True)
inset=mapframe(302,43,108,78,close,[towns_in,penal_l,debe_l,regional,roads_in,water_in,elev])
# Real inset footprint from the inset map, drawn on the main map.
loc=QgsVectorLayer('Polygon?crs=EPSG:32620','Inset footprint','memory'); f=QgsFeature(); f.setGeometry(QgsGeometry.fromRect(inset.extent())); assert loc.dataProvider().addFeatures([f])[0]; loc.updateExtents(); loc.setRenderer(QgsSingleSymbolRenderer(QgsFillSymbol.createSimple({'style':'no','outline_color':'#646464','outline_style':'dash','outline_width':'.35'}))); reg(loc,'Inset footprint'); main.setLayers([towns,j,penal_l,debe_l,regional,loc,roads,water,elev])
scale(inset,303,123,1)
label('N\n↑',386,123,18,22,17,True)
label('MAP LEGEND',302,139,109,8,12,True)
entries=[('#1c4231','Trial 09 boundary','line'),('#1d58a3','Debe pilot boundary','line'),('#b53241','Penal pilot boundary','line'),('#646464','Inset extent','line'),('#1073a5','Mapped waterways','line'),('#777880','Streets / roads','line'),('#5e2936','Settlements','point'),('#20252b','Fixed junction','point')]
for i,(c,t,k) in enumerate(entries):
    x=302+(i//4)*55; y=150+(i%4)*7.3; swatch(c,x,y,k); label(t,x+8,y-1,47,7,8)
label('SURFACE ELEVATION (m)',302,182,108,7,11,True)
for i,(_,c,t) in enumerate(EC):
    x=302+(i//3)*55; y=193+(i%3)*7.3; swatch(c,x,y); label(t,x+8,y-1,47,7,9)
label('REGIONAL AREA: 402.4890 km²',302,217,108,8,11,True)
label('Debe: 21.6711 km² | Penal: 2.1627 km²',302,226,108,8,9)
label('Context coverage not independently verified.',302,235,108,7,9)
scale(main,11,255,5)
label('Rheal Thomas | December 2026 | WGS 84 / UTM 20N (EPSG:32620) | Arrow: grid north',10,268,400,7,9)
label('Terrain: Copernicus DSM, 30 m. Roads, settlements and mapped waterways: © OpenStreetMap contributors (openstreetmap.org/copyright).',10,276,400,7,9)
label('Existing context layers may be clipped/incomplete; low elevation is not an ocean mask. Numerical boundary only; physical outlet and flood validation pending.',10,284,400,7,9)
P.layoutManager().addLayout(L); L.refresh()
path=O/'00_Penal_Debe_Location_Map.png'; settings=QgsLayoutExporter.ImageExportSettings(); settings.dpi=300
assert QgsLayoutExporter(L).exportToImage(str(path),settings)==QgsLayoutExporter.Success, str(path)
assert path.exists() and path.stat().st_size>0

# Record input provenance and layer extents, not a claim of completeness.
def metadata(l,n):
    t=QgsCoordinateTransform(l.crs(),CRS,P); e=t.transformBoundingBox(l.extent())
    return {'selected_layer':n,'feature_count':l.featureCount(),'extent_utm20n':[e.xMinimum(),e.yMinimum(),e.xMaximum(),e.yMaximum()]}
audit={'map':path.name,'dpi':300,'source_v5_run':V.name,'regional_cells':447210,'regional_area_km2':402.489,'debe_area_km2':21.6711,'penal_area_km2':2.1627,'context':{'roads':metadata(roads,rname),'waterways':metadata(water,wname),'settlements':metadata(towns,tname)},'context_completeness_verified':False,'physical_outlet_validated':False,'inset':'Penal–Debe detail, not a national coastline locator'}
(O/'location_map_audit.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
print('LOCATION MAP EXPORTED:',path)
print('AUDIT:',O/'location_map_audit.json')
print('Inspect labels and context coverage before publication.')
iface.openLayoutDesigner(L)
