"""Regional road and settlement terrain exposure screening in QGIS.
Lengths allocated by exact straight-segment/grid-boundary intersection in UTM20N.
Not a flood-risk, population, or road closure model.
"""
from pathlib import Path
from datetime import datetime, timezone
from urllib.request import Request, urlopen
from urllib.parse import urlencode
from collections import defaultdict
import math, json, csv, hashlib, time
from urllib.error import HTTPError, URLError
import numpy as np

LABELS={0:'None low',1:'One low',2:'Two low',3:'All three low',4:'Negative in any',255:'Outside regional basin'}
COLORS=['#d9dcdd','#e8b85e','#65a9b3','#145e77','#ae548b']
BBOX='10.02417,-61.61898,10.34455,-61.15130'
# Motor-road categories; service roads included, tracks and pedestrian paths excluded.
ROAD_TYPES='motorway|trunk|primary|secondary|tertiary|unclassified|residential|living_street|service|motorway_link|trunk_link|primary_link|secondary_link|tertiary_link|road'
PLACE_TYPES='city|town|village|hamlet|suburb|neighbourhood|locality|isolated_dwelling'

def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''): h.update(b)
    return h.hexdigest()

def classify(a,x,y):
    r,c=math.floor(y),math.floor(x)
    return int(a[r,c]) if 0<=r<a.shape[0] and 0<=c<a.shape[1] else 255

def split_segment(a,x0,y0,x1,y1,pixel=30.):
    """Pixel coordinates, lengths in metres. Half-open cell convention."""
    dx,dy=x1-x0,y1-y0
    length=math.hypot(dx,dy)*pixel
    if length==0: return []
    ts=[0.,1.]
    for v,d,n in ((x0,dx,a.shape[1]),(y0,dy,a.shape[0])):
        if d==0: continue
        lo=max(0,math.ceil(min(v,v+d))); hi=min(n,math.floor(max(v,v+d)))
        for k in range(lo,hi+1):
            t=(k-v)/d
            if 0<t<1: ts.append(t)
    ts=sorted(set(ts)); parts=[]
    for s,t in zip(ts,ts[1:]):
        if t<=s: continue
        m=(s+t)/2
        code=classify(a,x0+m*dx,y0+m*dy)
        parts.append((code,length*(t-s),(x0+s*dx,y0+s*dy),(x0+t*dx,y0+t*dy)))
    assert math.isclose(sum(p[1] for p in parts),length,rel_tol=1e-10,abs_tol=1e-8)
    return parts

def self_test():
    a=np.array([[0,3],[4,255]])
    p=split_segment(a,-1,.5,3,.5)
    assert [x[0] for x in p]==[255,0,3,255]
    assert all(abs(x[1]-30)<1e-8 for x in p)
    assert [x[0] for x in split_segment(a,.5,.5,1.5,1.5)]==[0,255]
    assert [x[0] for x in split_segment(a,1,0,1,2)]==[3,255]
    assert not split_segment(a,0,0,0,0)

PBF_URL = 'https://download.openstreetmap.fr/extracts/central-america/trinidad_and_tobago-latest.osm.pbf'

def acquire_offline(base,out):
    from osgeo import gdal, ogr
    cache=base/'Penal_Infrastructure_Offline_Source'
    cache.mkdir(exist_ok=True)
    pbf=cache/'trinidad_and_tobago-latest.osm.pbf'
    manifest=cache/'source.json'
    if pbf.exists() and manifest.exists():
        meta=json.loads(manifest.read_text(encoding='utf-8'))
        assert digest(pbf)==meta['sha256'], 'Cached PBF hash mismatch'
        print('PASS: Cached PBF integrity verified',flush=True)
    else:
        print('Downloading country PBF (no Overpass requests)...',flush=True)
        tmp=pbf.with_suffix('.part')
        req=Request(PBF_URL,headers={'User-Agent':'PenalFloodResearch/3.0 (academic GIS study)'})
        try:
            with urlopen(req,timeout=120) as response, tmp.open('wb') as f:
                content_length=response.headers.get('Content-Length')
                meta={'url':response.geturl(),'http_last_modified':response.headers.get('Last-Modified'),'retrieved_utc':datetime.now(timezone.utc).isoformat()}
                for chunk in iter(lambda:response.read(1048576),b''):
                    f.write(chunk)
            if content_length is not None:
                assert tmp.stat().st_size==int(content_length),'Incomplete PBF transfer'
            assert tmp.stat().st_size>100000,'Unexpectedly small country extract'
            with tmp.open('rb') as f:
                assert b'OSMHeader' in f.read(64),'Invalid PBF header'
            tmp.replace(pbf)
        except Exception:
            tmp.unlink(missing_ok=True)
            raise
        meta.update(sha256=digest(pbf),bytes=pbf.stat().st_size)
        manifest.write_text(json.dumps(meta,indent=2),encoding='utf-8')
    print('Converting local PBF to GeoPackage...',flush=True)
    assert gdal.GetDriverByName('OSM') is not None,'GDAL OSM driver unavailable'
    ds=gdal.OpenEx(str(pbf),gdal.OF_VECTOR,allowed_drivers=['OSM'],open_options=['TAGS_FORMAT=JSON','INTERLEAVED_READING=YES'])
    assert ds is not None,'Cannot open country extract'
    meta['gdal_source_metadata']=ds.GetMetadata()
    gp=out/'OSM_country_lines_points.gpkg'
    # Full conversion before any spatial filtering prevents lost way vertices.
    converted=gdal.VectorTranslate(str(gp),ds,options=['-f','GPKG','lines','points'])
    assert converted is not None,'PBF conversion failed'
    converted=None; ds=None
    db=ogr.Open(str(gp))
    assert db is not None
    south,west,north,east=map(float,BBOX.split(','))
    elements=[]; counts={}; seen=set()
    def tags(f):
        fields=f.items()
        other=fields.get('other_tags')
        t=json.loads(other) if other else {}
        for key in ('highway','place','name','bridge','tunnel','layer'):
            if fields.get(key) is not None:
                t[key]=fields[key]
        return t
    for lname,kind,key,allowed in [('lines','way','highway',ROAD_TYPES.split('|')),('points','node','place',PLACE_TYPES.split('|'))]:
        layer=db.GetLayerByName(lname)
        assert layer is not None, f'Missing OSM layer {lname}'
        counts[lname]=0
        for f in layer:
            t=tags(f)
            if t.get(key) not in allowed: continue
            g=f.GetGeometryRef()
            assert g is not None and not g.IsEmpty(),'Missing selected OSM geometry'
            xmin,xmax,ymin,ymax=g.GetEnvelope()
            if xmax<west or xmin>east or ymax<south or ymin>north: continue
            eid=int(f.GetField('osm_id')); identity=(kind,eid)
            assert identity not in seen,f'Duplicate OSM feature {identity}'
            seen.add(identity)
            if kind=='way':
                assert ogr.GT_Flatten(g.GetGeometryType())==ogr.wkbLineString, f'Unexpected road geometry {eid}'
                geom=[{'lon':q[0],'lat':q[1]} for q in g.GetPoints()]
                assert len(geom)>=2
                e={'type':kind,'id':eid,'tags':t,'geometry':geom}
            else:
                assert ogr.GT_Flatten(g.GetGeometryType())==ogr.wkbPoint
                e={'type':kind,'id':eid,'tags':t,'lon':g.GetX(),'lat':g.GetY()}
            elements.append(e); counts[lname]+=1
    db=None
    assert all(counts.values()),f'No selected roads or places: {counts}'
    meta.update(selected_counts=counts,selection_bbox=BBOX,source_pbf_name=pbf.name,conversion='GDAL OSM lines and points; no pre-conversion spatial filtering',coverage_verified=False)
    (out/'OSM_source_manifest.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
    print('PASS: Offline selected features:',counts,flush=True)
    return {'elements':elements,'osm3s':{'source':'country PBF extract','source_manifest':meta,'copyright':'OpenStreetMap contributors, ODbL'}}


def main():
    from osgeo import gdal,osr,ogr
    from qgis.core import QgsVectorLayer,QgsProject
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.colors import ListedColormap,BoundaryNorm
    from matplotlib.collections import LineCollection
    from matplotlib.patches import Patch
    gdal.UseExceptions(); ogr.UseExceptions(); self_test()
    print('PASS: Synthetic segment allocation tests',flush=True)
    base=Path.home()/'Downloads'
    src=base/'Penal_HAND_Consensus'/'20261208_100425_626442'
    p=src/'HAND_Consensus_2m.tif'; rp=src/'HAND_Consensus_Report.json'
    report=json.loads(rp.read_text(encoding='utf-8-sig'))
    assert report['baseline']=='V6B00'
    assert digest(p)==report['output_sha256'][p.name], 'Consensus raster hash mismatch'
    ds=gdal.Open(str(p)); gt=ds.GetGeoTransform(); a=ds.ReadAsArray()
    assert a.shape==(1026,1557) and (gt[1],gt[2],gt[4],gt[5])==(30.,0.,0.,-30.)
    assert np.isin(a,list(LABELS)).all()
    expected=[317176,24751,10420,78103,16760]
    assert [int((a==k).sum()) for k in range(5)]==expected
    assert sum(expected)==447210
    s=osr.SpatialReference(wkt=ds.GetProjection()); target=osr.SpatialReference(); target.ImportFromEPSG(32620)
    source=osr.SpatialReference(); source.ImportFromEPSG(4326)
    for crs in (s,target,source): crs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    assert s.IsSame(target)
    ct=osr.CoordinateTransformation(source,target)
    out=base/'Penal_Infrastructure_Exposure_Offline'/datetime.now().strftime('%Y%m%d_%H%M%S_%f'); out.mkdir(parents=True)
    print('Acquiring OSM roads and settlement nodes from offline country extract...',flush=True)
    osm=acquire_offline(base,out)
    (out/'OSM_selected_features.json').write_text(json.dumps(osm,ensure_ascii=False),encoding='utf-8')
    # No geometry is silently omitted: malformed features halt the run.
    roads=[]; places=[]; seen=set(); pieces=defaultdict(list); totals=defaultdict(float); count=defaultdict(int)
    gp=out/'Infrastructure_Screening.gpkg'; db=ogr.GetDriverByName('GPKG').CreateDataSource(str(gp))
    rl=db.CreateLayer('road_segments_in_basin',target,ogr.wkbLineString)
    pl=db.CreateLayer('settlement_nodes_in_basin',target,ogr.wkbPoint)
    for l in (rl,pl):
        for n,t in [('osm_id',ogr.OFTInteger64),('name',ogr.OFTString),('category',ogr.OFTString),('hand_class',ogr.OFTInteger)]: l.CreateField(ogr.FieldDefn(n,t))
    rl.CreateField(ogr.FieldDefn('length_m',ogr.OFTReal))
    def pixel(x,y): return ((x-gt[0])/30.,(gt[3]-y)/30.)
    def world(p): return (gt[0]+30*p[0],gt[3]-30*p[1])
    def feature(layer,eid,name,cat,k,g,length=None):
        f=ogr.Feature(layer.GetLayerDefn()); f.SetField('osm_id',eid); f.SetField('name',name); f.SetField('category',cat); f.SetField('hand_class',k)
        if length is not None: f.SetField('length_m',length)
        f.SetGeometry(g); assert layer.CreateFeature(f)==0
    assert db.StartTransaction()==0
    for e in osm['elements']:
        key=(e['type'],e['id'])
        if key in seen: continue
        seen.add(key); tags=e.get('tags',{}); name=tags.get('name',''); eid=e['id']
        if e['type']=='way':
            cat=tags.get('highway',''); assert cat in ROAD_TYPES.split('|')
            xy=[ct.TransformPoint(p['lon'],p['lat'])[:2] for p in e.get('geometry',[])]; assert len(xy)>=2 and np.isfinite(xy).all(),key
            pix=[pixel(*q) for q in xy]; lens=defaultdict(float)
            for p0,p1 in zip(pix,pix[1:]):
                for k,length,u,v in split_segment(a,*p0,*p1):
                    lens[k]+=length
                    if k==255: continue
                    u,v=world(u),world(v); g=ogr.Geometry(ogr.wkbLineString); g.AddPoint_2D(*u); g.AddPoint_2D(*v)
                    assert abs(g.Length()-length)<1e-5
                    feature(rl,eid,name,cat,k,g,length); pieces[k].append([u,v]); totals[cat,k]+=length
            full=sum(math.hypot(q[0]-p[0],q[1]-p[1]) for p,q in zip(xy,xy[1:]))
            assert math.isclose(sum(lens.values()),full,rel_tol=1e-9,abs_tol=1e-6)
            inside=sum(lens[k] for k in range(5))
            roads.append(dict(osm_id=eid,name=name,category=cat,total_way_length_m=full,inside_basin_m=inside,**{f'class_{k}_m':lens[k] for k in LABELS}))
        elif e['type']=='node':
            cat=tags.get('place',''); assert cat in PLACE_TYPES.split('|')
            x,y,_=ct.TransformPoint(e['lon'],e['lat']); k=classify(a,*pixel(x,y)); places.append(dict(osm_id=eid,name=name,category=cat,easting=x,northing=y,hand_class=k,classification=LABELS[k])); count[cat,k]+=1
            if k!=255:
                g=ogr.Geometry(ogr.wkbPoint); g.AddPoint_2D(x,y); feature(pl,eid,name,cat,k,g)
    assert db.CommitTransaction()==0; rl=None; pl=None; db=None
    assert roads and places, 'Expected roads and settlement nodes'
    total={k:sum(v for (cat,c),v in totals.items() if c==k) for k in range(5)}
    n={k:sum(v for (cat,c),v in count.items() if c==k) for k in LABELS}
    inside=sum(total.values()); assert inside>0
    assert math.isclose(inside,sum(r['inside_basin_m'] for r in roads),rel_tol=1e-10)
    summary=[dict(hand_class=k,classification=LABELS[k],road_km=total[k]/1000,road_pct_inside=100*total[k]/inside,settlement_nodes=n[k]) for k in range(5)]
    def write_csv(name,rows):
        with (out/name).open('w',newline='',encoding='utf-8-sig') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    write_csv('Road_Way_Screening.csv',roads); write_csv('Settlement_Node_Screening.csv',places);write_csv('Exposure_By_HAND_Class.csv',summary)
    bycat=[dict(category=cat,hand_class=k,classification=LABELS[k],road_km=totals[cat,k]/1000) for cat in sorted({r['category'] for r in roads}) for k in range(5)]
    write_csv('Road_Exposure_By_Category.csv',bycat)
    fig=Figure(figsize=(11,8)); FigureCanvasAgg(fig); ax=fig.add_subplot(111)
    rr,cc=np.where(a!=255); extent=(gt[0],gt[0]+30*a.shape[1],gt[3]-30*a.shape[0],gt[3])
    ax.imshow(np.ma.masked_equal(a,255),extent=extent,origin='upper',cmap=ListedColormap(COLORS),norm=BoundaryNorm(np.arange(-.5,5.5),5),interpolation='nearest')
    for k in range(5):
        if pieces[k]: ax.add_collection(LineCollection(pieces[k],colors='#d62238' if k==3 else '#343b43',linewidths=.65 if k==3 else .25,alpha=.9 if k==3 else .55))
    pts=[q for q in places if q['hand_class']!=255]
    if pts: ax.scatter([q['easting'] for q in pts],[q['northing'] for q in pts],s=13,c='white',edgecolors='#151515',linewidths=.45,zorder=4)
    ax.set_xlim(gt[0]+30*cc.min()-600,gt[0]+30*(cc.max()+1)+600);ax.set_ylim(gt[3]-30*(rr.max()+1)-600,gt[3]-30*rr.min()+600)
    ax.set_aspect('equal');ax.set_xlabel('Easting (m), UTM 20N');ax.set_ylabel('Northing (m)');ax.set_title('Mapped roads and settlement nodes: regional HAND screening')
    ax.legend(handles=[Patch(facecolor=COLORS[k],label=LABELS[k]) for k in range(5)]+[Patch(facecolor='#d62238',label='Road segment in class 3')],loc='upper left',fontsize=8,bbox_to_anchor=(1.02,1),frameon=False)
    fig.subplots_adjust(right=.73,bottom=.15);fig.text(.5,.035,'© OpenStreetMap contributors (ODbL); Copernicus DEM; V6B00 HAND. Terrain screening only.',ha='center',fontsize=8)
    fig.savefig(out/'21_Regional_Infrastructure_Screening.png',dpi=300,bbox_inches='tight')
    fig=Figure(figsize=(9,5));FigureCanvasAgg(fig);ax=fig.add_subplot(111);ax.barh([LABELS[k] for k in range(5)],[total[k]/1000 for k in range(5)],color=COLORS);ax.invert_yaxis();ax.set_xlabel('Mapped road centreline length within regional area (km)');ax.set_title('Road length by three-threshold HAND class');ax.grid(axis='x',alpha=.2);fig.tight_layout();fig.savefig(out/'22_Road_HAND_Class_Length.png',dpi=300)
    result=dict(baseline='V6B00',source_consensus_run=src.name,regional_area_km2=402.489,source='OpenStreetMap contributors',license='ODbL',attribution='https://www.openstreetmap.org/copyright',source_extract_url=PBF_URL,osm_metadata=osm.get('osm3s',{}),retrieved_utc=datetime.now(timezone.utc).isoformat(),query_bbox=BBOX,road_categories=ROAD_TYPES.split('|'),settlement_categories=PLACE_TYPES.split('|'),road_ways_acquired=len(roads),settlement_nodes_acquired=len(places),road_ways_intersecting_basin=sum(r['inside_basin_m']>0 for r in roads),road_length_inside_basin_km=inside/1000,settlement_nodes_inside_basin=sum(n[k] for k in range(5)),class_statistics=summary,method='Exact projected straight-segment split at raster grid boundaries; half-open cells; unique OSM way IDs, not geometrically deduplicated centreline network; settlement nodes only',limitations=['Road lengths are mapped way lengths, not lane lengths or unique road capacity; overlapping distinct ways may double count.','Bridge and elevated roads may not share ground elevation; road level not measured.','Settlement nodes are representative map points, not settlement polygons, buildings or population.','Coverage, road condition, flood depths and actual exposure not validated.','Single country extract; OSM snapshot timestamp may be unavailable. Only line-classified highway ways and place nodes are selected; mapped coverage is not proven exhaustive.'],input_sha256={p.name:digest(p),rp.name:digest(rp),'OSM_selected_features.json':digest(out/'OSM_selected_features.json'),'OSM_source_manifest.json':digest(out/'OSM_source_manifest.json')},output_sha256={str(f.relative_to(out)):digest(f) for f in out.rglob('*') if f.is_file()},physical_validation_completed=False,flood_risk_estimated=False)
    (out/'Infrastructure_Screening_Report.json').write_text(json.dumps(result,indent=2,allow_nan=False),encoding='utf-8')
    for name in ('road_segments_in_basin','settlement_nodes_in_basin'):
        l=QgsVectorLayer(str(gp)+'|layername='+name,name,'ogr')
        if l.isValid(): QgsProject.instance().addMapLayer(l)
    print(json.dumps(result,indent=2));print('OUTPUT FOLDER:',out);print('INFRASTRUCTURE TERRAIN SCREENING COMPLETE — NOT FLOOD RISK')

if __name__=='__main__': main()
