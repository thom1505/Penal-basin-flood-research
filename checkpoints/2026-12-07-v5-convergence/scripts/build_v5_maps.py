"""Build three publication maps from verified local V2-V5 outputs, in QGIS.
Fixed-junction numerical diagnostics only. No source datasets are overwritten.
"""
from pathlib import Path
from datetime import datetime
import json, csv, math
import numpy as np
from osgeo import gdal, osr, ogr
from qgis.core import (Qgis, QgsProject, QgsCoordinateReferenceSystem, QgsRectangle,
    QgsRasterLayer, QgsVectorLayer, QgsPalettedRasterRenderer, QgsSingleSymbolRenderer,
    QgsLineSymbol, QgsMarkerSymbol, QgsFillSymbol, QgsPrintLayout, QgsLayoutItemPage,
    QgsLayoutItemMap, QgsLayoutItemLabel, QgsLayoutItemShape, QgsLayoutItemScaleBar,
    QgsLayoutPoint, QgsLayoutSize, QgsLayoutExporter)
from qgis.PyQt.QtGui import QColor, QFont
from qgis.utils import iface

gdal.UseExceptions()
D=Path.home()/'Downloads'
V5=D/'Penal_V5_Convergence'/'20261207_223242_732889'
C23=D/'Penal_V2_V3_Stress_Test'/'20261207_221532'
C34=D/'Penal_V3_V4_Stress_Test'/'20261207_222059'
R=json.loads((V5/'convergence_results.json').read_text(encoding='utf-8'))
assert R['numerical_criteria_passed'] and R['V5']['Regional']['cells']==447210
STAMP=datetime.now().strftime('%Y%m%d_%H%M%S_%f')
O=D/'Penal_V5_Research_Atlas'/STAMP
P=QgsProject.instance(); CRS=QgsCoordinateReferenceSystem('EPSG:32620')
SRS=osr.SpatialReference(); SRS.ImportFromEPSG(32620)

def read(path):
    ds=gdal.Open(str(path)); b=ds.GetRasterBand(1); a=b.ReadAsArray()
    valid=(b.GetMaskBand().ReadAsArray()!=0)&np.isfinite(a)
    assert osr.SpatialReference(wkt=ds.GetProjection()).IsSame(SRS),str(path)
    gt=ds.GetGeoTransform(); assert np.allclose([gt[1],gt[2],gt[4],gt[5]],[30,0,0,-30],rtol=0,atol=1e-8)
    return a,valid,gt,ds.GetProjection()

part,pv,gt,wkt=read(V5/'Trial09_Regional_Partition.tif')
assert part.shape==(1026,1557)
assert [int((pv&(part==i)).sum()) for i in (1,2,3,4)]==[420728,24079,2403,0]
basin=pv & np.isin(part,[1,2,3])
assert int(basin.sum())==447210

def aligned(path):
    a,v,g,_=read(path)
    assert a.shape==part.shape and np.allclose(g,gt,rtol=0,atol=.001),str(path)
    return a,v

dem,dv=aligned(V5/'Penal_Expanded_V5_DEM_UTM20N.tif')
direction,drv=aligned(V5/'Penal_Expanded_V5_Direction_D8_Unweighted.tif')
assert dv.all() and drv.all()
last,lv=aligned(V5/'V4_V5_Watershed_Change.tif')
assert [int((lv&(last==i)).sum()) for i in (1,2,3,4)]==[447209,1,0,0]
assert np.array_equal(lv,basin)

# Reconstruct cumulative change on the V5 grid from pairwise diagnostics.
def embed(path,expected_shape,row,col):
    a,v,g,_=read(path); assert a.shape==expected_shape
    assert np.allclose(g,(gt[0]+col*30,30,0,gt[3]-row*30,0,-30),rtol=0,atol=.001)
    z=np.full(part.shape,255,np.uint8); z[row:row+a.shape[0],col:col+a.shape[1]]=np.where(v,a,255)
    return z
c23=embed(C23/'V2_V3_Watershed_Change.tif',(826,1157),100,100)
c34=embed(C34/'V3_V4_Watershed_Change.tif',(1026,1357),0,0)
b2=c23==1; b3=np.isin(c23,[1,2]); b4=np.isin(c34,[1,2])
assert not (b2&~b3).any() and not (b3&~b4).any() and not (b4&~basin).any()
assert np.array_equal(c34==1,b3) and np.array_equal(last==1,b4)
assert [int(b.sum()) for b in (b2,b3,b4,basin)]==[389856,442264,447209,447210]
cumulative=np.full(part.shape,255,np.uint8)
for i,m in [(1,b2),(2,b3&~b2),(3,b4&~b3),(4,basin&~b4)]: cumulative[m]=i
assert [int((cumulative==i).sum()) for i in (1,2,3,4)]==[389856,52408,4945,1]

# Independently reconstruct the downstream route from the fixed junction.
MOVES={1:(-1,1),2:(-1,0),3:(-1,-1),4:(0,-1),5:(1,-1),6:(1,0),7:(1,1),8:(0,1)}
def cell(x,y):
    a,b=gdal.ApplyGeoTransform(gdal.InvGeoTransform(gt),x,y); return math.floor(b),math.floor(a)
def center(rc):
    r,c=rc; return gdal.ApplyGeoTransform(gt,c+.5,r+.5)
start=cell(665043.2329,1128448.2913); rc=start; path=[]; seen=set()
while 0<=rc[0]<part.shape[0] and 0<=rc[1]<part.shape[1]:
    assert rc not in seen,'Cycle in regional route'; seen.add(rc); path.append(rc)
    code=int(direction[rc]);
    if code not in MOVES: break
    dr,dc=MOVES[code]; rc=(rc[0]+dr,rc[1]+dc)
assert len(path)==460 and code==-4
assert sum(dem[p]<=0 for p in path)==281
length=sum(math.hypot(b[0]-a[0],b[1]-a[1])*30 for a,b in zip(path,path[1:]))/1000
assert abs(length-18.417476169826127)<1e-6
print('PASS: all map data, cumulative area counts and downstream route reproduced')
O.mkdir(parents=True,exist_ok=False); (O/'maps').mkdir(); (O/'data').mkdir()

def pal(path,name,classes):
    l=QgsRasterLayer(str(path),name,'gdal'); assert l.isValid(),str(path)
    l.setRenderer(QgsPalettedRasterRenderer(l.dataProvider(),1,[QgsPalettedRasterRenderer.Class(i,QColor(c),t) for i,c,t in classes]))
    P.addMapLayer(l,False); return l

def raster(name,a):
    p=O/'data'/(name+'.tif'); ds=gdal.GetDriverByName('GTiff').Create(str(p),a.shape[1],a.shape[0],1,gdal.GDT_Byte,options=['COMPRESS=LZW']); ds.SetGeoTransform(gt); ds.SetProjection(wkt)
    b=ds.GetRasterBand(1); b.SetNoDataValue(255); b.WriteArray(a); b.FlushCache(); b=None; ds=None; return p

PC=[(1,'#b8c5a3','Other contributing terrain'),(2,'#377eb8','Debe pilot'),(3,'#e65544','Penal pilot')]
CC=[(1,'#afc7ad','V2 retained area'),(2,'#4583b5','Added in V3'),(3,'#e6a044','Added in V4'),(4,'#9d2c84','Added in V5 (one cell)')]
pl=pal(V5/'Trial09_Regional_Partition.tif','Trial 09 partition '+STAMP,PC)
cl=pal(raster('V2_V5_Cumulative_Watershed_Change',cumulative),'Cumulative change '+STAMP,CC)
# Terrain classes provide context only; zero or negative elevation is not an ocean mask.
EC=[(0,'#d4e6f1','At or below 0 m'),(1,'#e4ead7','Above 0 to 5 m'),(2,'#c2d1af','Above 5 to 20 m'),(3,'#e8d2a6','Above 20 to 50 m'),(4,'#c3a184','Above 50 m')]
el=pal(raster('V5_Elevation_Context',np.searchsorted([0,5,20,50],dem,side='left').astype(np.uint8)),'V5 elevation context '+STAMP,EC)

# Permanent, georeferenced points: distinguish low-elevation samples from ocean.
gpkg=O/'data'/'V5_Map_Diagnostics.gpkg'; gp=ogr.GetDriverByName('GPKG').CreateDataSource(str(gpkg))
def points(name,records):
    l=gp.CreateLayer(name,SRS,ogr.wkbPoint); l.CreateField(ogr.FieldDefn('label',ogr.OFTString)); l.CreateField(ogr.FieldDefn('elevation_m',ogr.OFTReal))
    for xy,label,z in records:
        g=ogr.Geometry(ogr.wkbPoint); g.AddPoint_2D(*xy); f=ogr.Feature(l.GetLayerDefn()); f.SetGeometry(g); f.SetField('label',label)
        if z is not None: f.SetField('elevation_m',float(z))
        assert l.CreateFeature(f)==0; f=None
    l=None
points('route_nonpositive',[(center(p),'Route sample <= 0 m',dem[p]) for p in path if dem[p]<=0])
points('route_positive',[(center(p),'Route sample > 0 m',dem[p]) for p in path if dem[p]>0])
points('junction',[(center(start),'Fixed upstream junction',dem[start])])
points('grid_exit',[(center(path[-1]),'Computational grid exit',dem[path[-1]])])
rr,cc=np.where(cumulative==4); added=(int(rr[0]),int(cc[0])); points('v5_added_cell',[(center(added),'One added cell; locator symbol',dem[added])]); gp=None

def vector(path,layername,name,symbol):
    l=QgsVectorLayer(str(path)+'|layername='+layername,name,'ogr'); assert l.isValid(),name; l.setRenderer(QgsSingleSymbolRenderer(symbol)); P.addMapLayer(l,False); return l

def marker(color,size,shape='circle'):
    return QgsMarkerSymbol.createSimple({'name':shape,'color':color,'outline_color':'#ffffff','outline_width':'0.18','size':str(size)})
route=vector(V5/'Downstream_Routes_V4_V5.gpkg','V5_routes','V5 modeled routes '+STAMP,QgsLineSymbol.createSimple({'line_color':'#274a70','line_width':'0.45'}))
low=vector(gpkg,'route_nonpositive','Route cells <= 0 m '+STAMP,marker('#a62f5a',1.7))
positive=vector(gpkg,'route_positive','Route cells > 0 m '+STAMP,marker('#176d9b',1.7))
junction=vector(gpkg,'junction','Fixed junction '+STAMP,marker('#262d33',3.2,'diamond'))
exitpoint=vector(gpkg,'grid_exit','Computational exit '+STAMP,marker('#a62f5a',3.2,'square'))
locator=vector(gpkg,'v5_added_cell','Added cell locator '+STAMP,marker('#9d2c84',3.2,'diamond'))

def extent_mask(mask):
    r,c=np.where(mask); x1=gt[0]+int(c.min())*30; x2=gt[0]+(int(c.max())+1)*30; y1=gt[3]-(int(r.max())+1)*30; y2=gt[3]-int(r.min())*30
    e=QgsRectangle(x1,y1,x2,y2); e.scale(1.12); return e
region_extent=extent_mask(basin)
xy=[center(p) for p in path]; route_extent=QgsRectangle(min(x for x,y in xy),min(y for x,y in xy),max(x for x,y in xy),max(y for x,y in xy)); route_extent.scale(1.20)

def label(L,t,x,y,w,h,size=10,bold=False,color='#263640'):
    l=QgsLayoutItemLabel(L); l.setText(t); f=QFont('Arial',size); f.setBold(bold); l.setFont(f); l.setFontColor(QColor(color)); L.addLayoutItem(l); l.attemptMove(QgsLayoutPoint(x,y)); l.attemptResize(QgsLayoutSize(w,h)); return l

def swatch(L,c,x,y,kind):
    if kind in ('point','circle','square'):
        label(L,{'point':'◆','circle':'●','square':'■'}[kind],x,y-2,10,8,14,True,c); return
    l=QgsLayoutItemShape(L); l.setShapeType(QgsLayoutItemShape.Rectangle); l.setSymbol(QgsFillSymbol.createSimple({'color':c,'outline_color':c,'outline_width':'0.1'})); L.addLayoutItem(l); l.attemptMove(QgsLayoutPoint(x,y+(2 if kind=='line' else 0))); l.attemptResize(QgsLayoutSize(8,1 if kind=='line' else 5))

def legend(classes): return [(c,t,'area') for _,c,t in classes]
manifest=[]
def layout(num,filename,title,subtitle,extent,layers,entries,notes,foot):
    L=QgsPrintLayout(P); L.initializeDefaults(); L.setName(f'{num:02d} | {title} | {STAMP}'); L.pageCollection().pages()[0].setPageSize('A3',QgsLayoutItemPage.Landscape)
    label(L,title,10,5,400,15,22,True); label(L,subtitle,10,21,400,10,12)
    mp=QgsLayoutItemMap(L); L.addLayoutItem(mp); mp.attemptMove(QgsLayoutPoint(10,35)); mp.attemptResize(QgsLayoutSize(291,222)); mp.setCrs(CRS); mp.setLayers(layers); mp.setKeepLayerSet(True); mp.zoomToExtent(extent); mp.setFrameEnabled(True); mp.setFrameStrokeColor(QColor('#263640')); L.setReferenceMap(mp)
    label(L,'N\n↑',354,35,25,28,20,True); label(L,'LEGEND',311,65,100,9,13,True)
    y=78
    for c,t,k in entries:
        swatch(L,c,313,y,k); label(L,t,324,y-1,87,8,10); y+=8.4
    y+=4; label(L,'RESEARCH NOTES',311,y,100,8,12,True); label(L,'\n'.join(notes),311,y+10,100,42,10)
    sc=QgsLayoutItemScaleBar(L); sc.setStyle('Single Box'); sc.setLinkedMap(mp); sc.applyDefaultSize(); sc.setUnits(Qgis.DistanceUnit.Kilometers); sc.setUnitLabel('km'); sc.setNumberOfSegments(2); sc.setNumberOfSegmentsLeft(0); sc.setUnitsPerSegment(2); L.addLayoutItem(sc); sc.attemptMove(QgsLayoutPoint(313,245))
    label(L,'Rheal Thomas | December 2026 | Copernicus DSM 30 m | EPSG:32620 | North: grid north',10,262,400,8,10)
    label(L,foot,10,272,400,8,9); label(L,'Experimental numerical diagnostics; not a validated flood extent, flood depth or operational hazard map.',10,282,400,8,9)
    P.layoutManager().addLayout(L); L.refresh(); path=O/'maps'/filename; settings=QgsLayoutExporter.ImageExportSettings(); settings.dpi=300
    assert QgsLayoutExporter(L).exportToImage(str(path),settings)==QgsLayoutExporter.Success,str(path)
    manifest.append((num,'maps/'+filename,300)); print('EXPORTED:',path); return L

L=layout(9,'09_Trial09_Regional_Partition.png','Trial 09 regional watershed partition','V5 fixed-junction contributing area and pilot drainage connectivity',region_extent,[junction,route,pl],legend(PC)+[('#274a70','Modelled downstream route','line'),('#262d33','Fixed junction','point')],['Regional: 402.4890 km²','Debe: 21.6711 km²','Penal: 2.1627 km²','Other: 378.6552 km²','No pilot overlap'], 'Routes clipped to map view. Physical drainage, watershed identity and coastal outlet remain unverified.')
layout(10,'10_V2_V5_Domain_Convergence.png','Regional watershed convergence','Cumulative change under successive computational domain expansions',region_extent,[locator,cl],legend(CC)+[('#9d2c84','Locator for single V5 cell','point')],['V2: 350.8704 km²','V3: 398.0376 km²','V4: 402.4881 km²','V5: 402.4890 km²','V4-V5 Jaccard: 99.999776%'], 'The enlarged locator symbol identifies a single 30 m cell; symbol size does not represent its area.')
# Filter the route vector to the regional segment so pilot routes are not conflated with this audit.
regional_route=vector(V5/'Downstream_Routes_V4_V5.gpkg','V5_routes','V5 regional route '+STAMP,QgsLineSymbol.createSimple({'line_color':'#274a70','line_width':'0.45'})); assert regional_route.setSubsetString('"route" = \'Regional\'')
layout(11,'11_Coastal_Route_Elevation_Audit.png','Downstream route elevation audit','V5 fixed junction to computational grid exit; surface elevations only',route_extent,[junction,exitpoint,low,positive,regional_route,el],legend(EC)+[('#a62f5a','Route sample <= 0 m','circle'),('#176d9b','Route sample > 0 m','circle'),('#274a70','Modelled downstream route','line'),('#262d33','Fixed junction','point'),('#a62f5a','Computational grid exit','square')],['Route: 18.4175 km','460 cells; 281 at/below 0 m','61.09% low-elevation samples','Physical outlet unverified'], 'Elevation at or below zero is NOT an ocean classification. Independent coastline and hydrography are required.')
with (O/'map_manifest.csv').open('w',encoding='utf-8',newline='') as f:
    wr=csv.writer(f); wr.writerow(['map','relative_file','dpi']); wr.writerows(manifest)
(O/'map_audit.json').write_text(json.dumps({'source_v5_run':V5.name,'numerical_criteria_passed':True,'cumulative_class_cells':[389856,52408,4945,1],'route_cells':460,'route_nonpositive_cells':281,'route_length_km':length,'physical_outlet_validated':False},indent=2),encoding='utf-8')
print('V5 RESEARCH MAPS COMPLETE:',O); iface.openLayoutDesigner(L)
