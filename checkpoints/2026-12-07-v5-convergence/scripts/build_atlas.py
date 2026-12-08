"""Run in QGIS 3.44 Python console. Exports eight maps from real GIS data.
Inputs: Downloads (existing rasters/GPKGs), current QGIS context layers.
Outputs: Downloads/Penal_Research_Atlas. Original layers/files are unchanged.
"""
from pathlib import Path
from datetime import datetime
from osgeo import gdal
import numpy as np
import csv
from qgis.core import (
    Qgis, QgsProject, QgsRectangle, QgsCoordinateReferenceSystem,
    QgsCoordinateTransform, QgsRasterLayer, QgsVectorLayer,
    QgsPalettedRasterRenderer, QgsSingleSymbolRenderer,
    QgsLineSymbol, QgsMarkerSymbol, QgsFillSymbol, QgsPalLayerSettings,
    QgsVectorLayerSimpleLabeling, QgsTextFormat, QgsTextBufferSettings,
    QgsPrintLayout, QgsLayoutItemPage, QgsLayoutItemMap, QgsLayoutItemLabel,
    QgsLayoutItemShape, QgsLayoutItemScaleBar, QgsLayoutPoint, QgsLayoutSize,
    QgsLayoutExporter, QgsFeature, QgsGeometry, QgsPointXY, QgsField,
    QgsVectorFileWriter
)
from qgis.PyQt.QtGui import QColor, QFont
from qgis.PyQt.QtCore import QVariant

gdal.UseExceptions()
P = QgsProject.instance()
D = Path.home() / 'Downloads'
O = D / 'Penal_Research_Atlas'
M = O / 'maps'
T = O / 'cartography'
for folder in (M,T): folder.mkdir(parents=True, exist_ok=True)
CRS = QgsCoordinateReferenceSystem('EPSG:32620')
STAMP = datetime.now().strftime('%Y%m%d_%H%M%S')

# Read and validate grids before generating maps.
def read(name):
    path = D / name
    ds = gdal.Open(str(path))
    b = ds.GetRasterBand(1)
    a = b.ReadAsArray()
    valid = (b.GetMaskBand().ReadAsArray() != 0) & np.isfinite(a)
    rcrs=QgsCoordinateReferenceSystem(); assert rcrs.createFromWkt(ds.GetProjection()) and rcrs==CRS, name
    return ds,a,valid

base, dem, valid_dem = read('Penal_Expanded_V2_DEM_UTM20N.tif')
gt = base.GetGeoTransform()
assert dem.shape == (826,757) and abs(gt[1]-30)<1e-6 and abs(gt[5]+30)<1e-6

def aligned(name):
    ds,a,v=read(name)
    assert a.shape==dem.shape and np.allclose(ds.GetGeoTransform(),gt,rtol=0,atol=.001), name
    return a,v

slope,vs = aligned('Penal_Expanded_V2_Slope_Degrees.tif')
a4,v4=aligned('Penal_Catchment_D8_Trial04.tif')
a5,v5=aligned('Penal_Catchment_D8_Trial05.tif')
b4=v4 & (a4==1); b5=v5 & (a5==1); domain=b4|b5
assert (b4.sum(),b5.sum(),(b4&b5).sum())==(24079,2403,0)
h100,v100=aligned('Penal_Debe_HAND_100_Raw.tif')
h500,v500=aligned('Penal_Debe_HAND_500_Raw.tif')
cls,vc=aligned('Penal_Debe_HAND_Sensitivity_2m.tif')
diff,vd=aligned('Penal_Debe_HAND_Difference_500_100.tif')
assert np.array_equal(v100,domain) and np.array_equal(v500,domain) and np.array_equal(vc,domain)
flag=domain & ((h100<0)|(h500<0))
assert np.array_equal(vd,domain & ~flag)
assert np.allclose(diff[vd],h500[vd]-h100[vd],rtol=0,atol=1e-4)
expected=np.full(dem.shape,255,np.uint8)
expected[vd]=0
expected[vd & (h100<=2) & (h500<=2)]=1
expected[vd & (h100<=2) & (h500>2)]=2
expected[vd & (h100>2) & (h500<=2)]=3
expected[flag]=4
assert np.array_equal(cls[domain],expected[domain])
assert [int((domain & (cls==i)).sum()) for i in range(5)]==[17117,7354,1399,29,583]
assert np.all(vs[domain]) and np.all(valid_dem[domain])

# Paletted thematic rasters: display classes only, no change to source data.
def palette_layer(path,name,classes):
    layer=QgsRasterLayer(str(path),name,'gdal')
    assert layer.isValid(), str(path)
    palette=[QgsPalettedRasterRenderer.Class(int(i),QColor(c),s) for i,c,s in classes]
    layer.setRenderer(QgsPalettedRasterRenderer(layer.dataProvider(),1,palette))
    P.addMapLayer(layer,False)
    return layer

def thematic(name,arr,classes):
    path=T/(name+'.tif')
    # unique filenames prevent rewriting a raster referenced by an open layout.
    if path.exists(): path=T/(name+'_'+STAMP+'.tif')
    ds=gdal.GetDriverByName('GTiff').Create(str(path),base.RasterXSize,base.RasterYSize,1,gdal.GDT_Byte,options=['COMPRESS=LZW'])
    ds.SetGeoTransform(gt); ds.SetProjection(base.GetProjection())
    band=ds.GetRasterBand(1); band.SetNoDataValue(255); band.WriteArray(arr); band.FlushCache(); band=None; ds=None
    return palette_layer(path,name,classes)

def bins(a,v,bounds):
    out=np.full(a.shape,255,np.uint8)
    out[v]=np.searchsorted(bounds,a[v],side='left').astype(np.uint8)
    return out

def vector_from(path,name,layername=None):
    uri=str(path)+(('|layername='+layername) if layername else '')
    l=QgsVectorLayer(uri,name,'ogr'); assert l.isValid(),uri
    P.addMapLayer(l,False); return l

def context(name):
    for l in P.mapLayersByName(name):
        if l.isValid(): return l.clone()
    # allows reuse with the optional context GeoPackage after moving it into Downloads
    path=D/'Penal_Atlas_Context.gpkg'
    if path.exists():
        l=QgsVectorLayer(str(path)+'|layername='+name,name,'ogr')
        if l.isValid(): return l
    raise RuntimeError('Missing context layer: '+name+' (load in QGIS first)')

roads=context('Penal_Road_Network'); towns=context('Penal_Towns_Villages'); water=context('Penal_Waterway_Network')
for l in (roads,towns,water):
    l.setName(l.name()+' [Atlas '+STAMP+']'); P.addMapLayer(l,False)
roads.setRenderer(QgsSingleSymbolRenderer(QgsLineSymbol.createSimple({'line_color':'120,125,132,145','line_width':'0.12'})))
roads.setLabelsEnabled(False)
water.setRenderer(QgsSingleSymbolRenderer(QgsLineSymbol.createSimple({'line_color':'35,110,155,210','line_width':'0.28'})))
water.setLabelsEnabled(False)
towns.setRenderer(QgsSingleSymbolRenderer(QgsMarkerSymbol.createSimple({'name':'circle','color':'#a82f55','outline_color':'#ffffff','outline_width':'0.25','size':'1.6'})))
fields={f.name().lower():f.name() for f in towns.fields()}
namefield=fields.get('name')
if namefield:
    quoted='"'+namefield.replace('"','""')+'"'
    st=QgsPalLayerSettings(); st.isExpression=True
    st.fieldName=f"CASE WHEN lower(trim({quoted})) IN ('penal','debe','diamond','wellington','hermitage','philippine','phillipine','esperance','la romain','monkey town','barrackpore','lengua village','basseterre','bassetterre') THEN {quoted} END"
    tf=QgsTextFormat(); tf.setFont(QFont('Arial',10)); tf.setSize(10); tf.setColor(QColor('#172b3b'))
    buf=QgsTextBufferSettings(); buf.setEnabled(True); buf.setSize(.7); buf.setColor(QColor('#ffffff')); tf.setBuffer(buf)
    st.setFormat(tf); towns.setLabeling(QgsVectorLayerSimpleLabeling(st)); towns.setLabelsEnabled(True)
else:
    print('WARNING: no name field; original settlement labeling retained.')

# Export source context once for reproducibility (local only until permission reviewed).
context_path=O/'Penal_Atlas_Context.gpkg'
if not context_path.exists():
    for i,(l,n) in enumerate([(roads,'Penal_Road_Network'),(towns,'Penal_Towns_Villages'),(water,'Penal_Waterway_Network')]):
        opts=QgsVectorFileWriter.SaveVectorOptions(); opts.driverName='GPKG'; opts.layerName=n
        if i: opts.actionOnExistingFile=QgsVectorFileWriter.CreateOrOverwriteLayer
        result=QgsVectorFileWriter.writeAsVectorFormatV3(l,str(context_path),P.transformContext(),opts)
        if result[0]!=QgsVectorFileWriter.NoError: raise RuntimeError(str(result))

G=D/'Penal_Regional_Catchments.gpkg'
debe=vector_from(G,'Debe Trial 04','Debe_Trial04'); penal=vector_from(G,'Penal Trial 05','Penal_Trial05')
for l,c in [(debe,'#143d71'),(penal,'#9c2943')]:
    l.setRenderer(QgsSingleSymbolRenderer(QgsFillSymbol.createSimple({'style':'no','outline_color':c,'outline_width':'0.55'})))
    l.setLabelsEnabled(False)

def line(file,name,colour,width=.6):
    l=vector_from(D/file,name)
    l.setRenderer(QgsSingleSymbolRenderer(QgsLineSymbol.createSimple({'line_color':colour,'line_width':str(width)})))
    return l

u4=line('Debe_Trial04_Longest_Flow_Path.gpkg','Debe upstream','#6f3ba0')
u5=line('Penal_Trial05_Longest_Flow_Path.gpkg','Penal upstream','#6f3ba0')
d4=line('Trial04_Downstream_Flow_Path.gpkg','Trial 04 downstream','#1465a0')
d5=line('Penal_Downstream_Flow_Path.gpkg','Penal reference downstream','#c45037')
# Shared route from exact geometric intersection; use documented confluence point even if line intersection is empty.
common=QgsVectorLayer('MultiLineString?crs=EPSG:32620','Shared modelled route','memory')
g4=QgsGeometry.unaryUnion([f.geometry() for f in d4.getFeatures()]); g5=QgsGeometry.unaryUnion([f.geometry() for f in d5.getFeatures()])
shared=g4.intersection(g5)
if not shared.isEmpty() and shared.type()==Qgis.GeometryType.Line:
    shared.convertToMultiType(); f=QgsFeature(); f.setGeometry(shared); common.dataProvider().addFeatures([f]); common.updateExtents()
    common.setRenderer(QgsSingleSymbolRenderer(QgsLineSymbol.createSimple({'line_color':'#4b255f','line_width':'0.95'})))
    P.addMapLayer(common,False)
    shared_layers=[common]
else:
    shared_layers=[]; print('WARNING: common line overlay unavailable; confluence point retained.')

nodes=QgsVectorLayer('Point?crs=EPSG:32620','Model outlets and confluence','memory')
pr=nodes.dataProvider(); pr.addAttributes([QgsField('name',QVariant.String)]); nodes.updateFields()
for x,y,n in [(667113.2329,1127608.2913,'T04 outlet'),(669363.2329,1124728.2913,'T05 outlet'),(665043.2329,1128448.2913,'Shared cell')]:
    f=QgsFeature(nodes.fields()); f.setAttributes([n]); f.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(x,y))); pr.addFeatures([f])
nodes.updateExtents(); nodes.setRenderer(QgsSingleSymbolRenderer(QgsMarkerSymbol.createSimple({'name':'diamond','color':'#f2b84b','outline_color':'#302c35','outline_width':'0.35','size':'3'})))
st=QgsPalLayerSettings(); st.fieldName='name'; tf=QgsTextFormat(); tf.setFont(QFont('Arial',10)); tf.setSize(10); tf.setBuffer(buf if namefield else QgsTextBufferSettings()); st.setFormat(tf); nodes.setLabeling(QgsVectorLayerSimpleLabeling(st)); nodes.setLabelsEnabled(True); P.addMapLayer(nodes,False)

# The regional backdrop intentionally uses the original D8 run.
orig,ob,ov=read('Penal_Expanded_Basins_D8.tif')
ids=np.unique(ob[ov & (ob>0)]); assert len(ids)>0
regional_classes=[(int(v),QColor.fromHsv((i*137)%360,65,238).name(),str(int(v))) for i,v in enumerate(ids)]
regional=palette_layer(D/'Penal_Expanded_Basins_D8.tif','Original D8 regional sub-basins',regional_classes)
ss,sa,sv=read('Penal_Expanded_Streams_D8.tif')
streamids=np.unique(sa[sv & (sa>0)]); assert len(streamids)>0
streams=palette_layer(D/'Penal_Expanded_Streams_D8.tif','Original D8 drainage',[(int(v),'#1681b6','D8 stream') for v in streamids])

# Extents: common close-up for maps 03, 05-08; regional extent for 01/02, connectivity for 04.
def ext(l):
    r=QgsRectangle(l.extent())
    if l.crs()!=CRS: r=QgsCoordinateTransform(l.crs(),CRS,P).transformBoundingBox(r)
    return r
close=ext(debe); close.combineExtentWith(ext(penal)); close.scale(1.20)
reg=QgsRectangle(gt[0],gt[3]+base.RasterYSize*gt[5],gt[0]+base.RasterXSize*gt[1],gt[3]); reg.scale(1.02)
conn=QgsRectangle(close)
for l in (d4,d5,u4,u5): conn.combineExtentWith(ext(l))
conn.scale(1.10)

E=[(0,'#bed6e8','<= 0 m'),(1,'#e1edc8','0-5 m'),(2,'#a9cc91','5-10 m'),(3,'#78ad80','10-20 m'),(4,'#d2bb86','20-50 m'),(5,'#b99062','50-100 m'),(6,'#785e4d','> 100 m')]
elev=thematic('Elevation_classes',bins(dem,valid_dem,[0,5,10,20,50,100]),E)
S=[(0,'#d3e9f3','<= 2 degrees'),(1,'#b5d5aa','2-5 degrees'),(2,'#edd99c','5-10 degrees'),(3,'#d5a166','10-15 degrees'),(4,'#a75146','> 15 degrees')]
sl=thematic('Slope_classes',bins(slope,vs,[2,5,10,15]),S)
H=[(0,'#123e80','0-0.5 m'),(1,'#276da9','0.5-1 m'),(2,'#79b5d7','1-2 m'),(3,'#b2d7c4','2-3 m'),(4,'#e8d9a4','3-5 m'),(5,'#ba875d','> 5 m'),(6,'#c23883','Negative raw HAND')]
handlayers=[]
for n,a in [(100,h100),(500,h500)]:
    out=bins(a,domain & (a>=0),[.5,1,2,3,5]); out[domain & (a<0)]=6
    handlayers.append(thematic('HAND_'+str(n)+'_classes',out,H))
C=[(0,'#c6cebd','Above 2 m in both'),(1,'#145ca8','Within 2 m in both'),(2,'#75b8e0','Within 2 m: HAND 100 only'),(3,'#e4ac42','Within 2 m: HAND 500 only'),(4,'#c23883','Negative in either scenario')]
sensitivity=palette_layer(D/'Penal_Debe_HAND_Sensitivity_2m.tif','HAND sensitivity',C)
F=[(0,'#e4ebde','0-0.5 m'),(1,'#c5d3a0','0.5-1 m'),(2,'#e5c776','1-2 m'),(3,'#db9861','2-5 m'),(4,'#b45155','> 5 m'),(5,'#c23883','Negative HAND flag')]
fd=bins(np.abs(diff),vd,[.5,1,2,5]); fd[flag]=5
fdlayer=thematic('HAND_absolute_difference_classes',fd,F)

# Layout helpers. Manual legends avoid thousands of regional basin IDs.
def label(L,text,x,y,w,h,size=10,bold=False,colour='#263640'):
    item=QgsLayoutItemLabel(L); item.setText(text); f=QFont('Arial',size); f.setBold(bold); item.setFont(f); item.setFontColor(QColor(colour)); L.addLayoutItem(item); item.attemptMove(QgsLayoutPoint(x,y)); item.attemptResize(QgsLayoutSize(w,h)); return item

def swatch(L,x,y,w,h,c):
    i=QgsLayoutItemShape(L); i.setShapeType(QgsLayoutItemShape.Rectangle); i.setSymbol(QgsFillSymbol.createSimple({'color':c,'outline_color':c,'outline_width':'0.1'})); L.addLayoutItem(i); i.attemptMove(QgsLayoutPoint(x,y)); i.attemptResize(QgsLayoutSize(w,h)); return i

def legend_entries(classes): return [(c,s,'area') for _,c,s in classes]
context_legend=[('#143d71','Debe candidate boundary','line'),('#9c2943','Penal candidate boundary','line'),('#777d84','Roads','line'),('#236e9b','Mapped waterways','line'),('#a82f55','Settlements','point')]

def make_map(num,title,subtitle,extent,layers,legend,notes,foot):
    name=f'{num:02d} | {title} | {STAMP}'
    L=QgsPrintLayout(P); L.initializeDefaults(); L.setName(name)
    L.pageCollection().pages()[0].setPageSize('A3',QgsLayoutItemPage.Landscape)
    label(L,title,10,5,400,15,23,True)
    label(L,subtitle,10,21,400,9,12)
    mp=QgsLayoutItemMap(L); L.addLayoutItem(mp); mp.attemptMove(QgsLayoutPoint(10,35)); mp.attemptResize(QgsLayoutSize(297,224)); mp.setCrs(CRS); mp.setLayers(layers); mp.setKeepLayerSet(True); mp.zoomToExtent(extent); mp.setFrameEnabled(True); mp.setFrameStrokeColor(QColor('#23313b')); L.setReferenceMap(mp)
    label(L,'N\n↑',355,35,23,28,20,True)
    label(L,'LEGEND',316,64,94,9,13,True)
    y=77
    for c,txt,kind in legend:
        if kind=='multi':
            for j,cc in enumerate(['#c9debd','#dfc5e8','#ead6ae','#bedee7']): swatch(L,318+(j%2)*4,y+(j//2)*2.5,4,2.5,cc)
        elif kind=='point': label(L,'●',317,y-2,10,7,12,True,c)
        elif kind=='line': swatch(L,318,y+2,8,.8,c)
        else: swatch(L,318,y,8,5,c)
        label(L,txt,329,y-1,81,7,10)
        y+=7.6
    y+=3
    label(L,'RESEARCH NOTES',316,y,96,8,12,True)
    label(L,'\n'.join(notes),316,y+10,96,38,10)
    sc=QgsLayoutItemScaleBar(L); sc.setStyle('Single Box'); sc.setLinkedMap(mp); sc.applyDefaultSize(); sc.setUnits(Qgis.DistanceUnit.Kilometers); sc.setUnitLabel('km'); sc.setNumberOfSegments(2); sc.setNumberOfSegmentsLeft(0)
    sc.setUnitsPerSegment(2 if mp.extent().width()>18000 else 1); L.addLayoutItem(sc); sc.attemptMove(QgsLayoutPoint(318,246))
    label(L,'Rheal Thomas | December 2026 | Copernicus DSM 30 m | EPSG:32620 | North: grid north',10,263,400,8,10)
    label(L,'Context: © OpenStreetMap contributors (openstreetmap.org/copyright; source date not recorded).',10,272,400,8,9)
    label(L,foot,10,281,400,8,9)
    P.layoutManager().addLayout(L); L.refresh()
    output=M/f'{num:02d}_{titles[num-1]}.png'
    # Preserve prior exports rather than overwrite.
    if output.exists(): output=M/f'{num:02d}_{titles[num-1]}_{STAMP}.png'
    settings=QgsLayoutExporter.ImageExportSettings(); settings.dpi=300
    result=QgsLayoutExporter(L).exportToImage(str(output),settings)
    if result!=QgsLayoutExporter.Success: raise RuntimeError('Export failed: '+str(output)+' '+str(result))
    print('EXPORTED:',output,flush=True)
    return output,L

titles=['Regional_Watersheds','Terrain_Elevation','Terrain_Slope','Drainage_Connectivity','HAND_100','HAND_500','HAND_Sensitivity_2m','HAND_Absolute_Difference']
base_layers=[towns,debe,penal,roads,water]
warn='Experimental terrain analysis; not a validated flood extent, depth or hazard map.'
results=[]
results.append(make_map(1,'Penal regional watershed analysis','Original regional D8 backdrop with expanded V2 candidate catchments',reg,[towns,debe,penal,roads,streams,regional], [('','Regional sub-basins','multi'),('#1681b6','Original D8 drainage','line')]+[e for e in context_legend if e[1]!='Mapped waterways'],['Debe: 21.6711 km²','Penal: 2.1627 km²','Combined: 23.8338 km²','No catchment overlap'], 'Original regional rasters and V2 outlines use different model extents. Boundaries are candidate delineations.'))
results.append(make_map(2,'Regional terrain elevation','Expanded V2 Copernicus surface elevation | metres',reg,base_layers+[elev],legend_entries(E)+context_legend,['V2 grid: 757 x 826','Grid area: 562.7538 km²','Surface model, not channel bed'], 'Valid raster cells may include water; elevation classes are not flood hazard categories.'))
results.append(make_map(3,'Catchment terrain slope','Horn slope from the expanded V2 surface model | degrees',close,base_layers+[sl],legend_entries(S)+context_legend,['Debe mean: 4.194°','Penal mean: 4.168°','Below 2°: 30.85% / 30.13%'], 'Terrain slope is resolution dependent; low slope does not establish flood hazard.'))
results.append(make_map(4,'Modelled drainage connectivity','Candidate outlets, upstream flow paths and shared downstream routing',conn,[nodes,towns,debe,penal]+shared_layers+[d4,d5,u4,u5,roads,water,elev],[('#6f3ba0','Longest upstream paths','line'),('#1465a0','Trial 04 downstream','line'),('#c45037','Penal reference downstream','line')]+([('#4b255f','Shared modelled route','line')] if shared_layers else [])+[('#f2b84b','Outlets / shared cell','point')]+context_legend,['Upstream: 11.8694 / 3.2922 km','Shared downstream: 230 cells','Confluence accumulation negative'], 'Downstream paths exit the raster; physical alignment and regional contributing area are unverified.'))
for n,l in zip([100,500],handlayers):
    results.append(make_map(5 if n==100 else 6,f'HAND {n} terrain screening',f'First downstream drainage reference | {n} cells ({n*.0009:.2f} km² initiation area)',close,base_layers+[l],legend_entries(H)+context_legend,['Coverage: 26,482 cells','Negative raw values flagged',f'Negative cells: {487 if n==100 else 469}'],warn))
results.append(make_map(7,'HAND sensitivity analysis','Agreement at an experimental 2 m relative-height threshold',close,base_layers+[sensitivity],legend_entries(C)+context_legend,['Consistent low: 6.6186 km²','27.77% of modelled area','Flagged: 0.5247 km²'],warn))
results.append(make_map(8,'HAND model sensitivity magnitude','Absolute difference | HAND 500 minus HAND 100 | metres',close,base_layers+[fdlayer],legend_entries(F)+context_legend,['Mean absolute: 1.7373 m','Maximum: 14.9778 m','> 1 m: 10,076 cells'], 'Negative raw HAND in either scenario is flagged and excluded from difference statistics.'))

# Write audit CSV and map manifest. Paths point to actual outputs of this run.
with (O/'HAND_Sensitivity_Statistics.csv').open('w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['Catchment','Class','Description','Cells','Area_km2','Percentage'])
    for n,b in [('Debe',b4),('Penal',b5),('Combined',domain)]:
        for i,c,s in C:
            count=int((b & (cls==i)).sum()); w.writerow([n,i,s,count,f'{count*.0009:.4f}',f'{count/b.sum()*100:.6f}'])
with (O/'map_manifest.csv').open('w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['map','relative_file','dpi']); w.writerows([(i,str(path.relative_to(O)).replace('\\','/'),300) for i,(path,L) in enumerate(results,1)])
print('ATLAS COMPLETE:',len(results),'maps in',M)
iface.openLayoutDesigner(results[6][1])
