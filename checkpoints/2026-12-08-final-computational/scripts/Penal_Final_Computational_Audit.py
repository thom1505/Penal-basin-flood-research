"""Read-only final audit of Penal V6B00, HAND and infrastructure outputs.
Run in QGIS Python. No downloads, GRASS processing or source changes.
"""
from pathlib import Path
from datetime import datetime
from collections import defaultdict
import csv, hashlib, json, math
import numpy as np


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def digest(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda: f.read(1024*1024), b''):
            h.update(chunk)
    return h.hexdigest()


def load(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))


def rows(p):
    with p.open(newline='', encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def equal(a,b,label,atol=1e-5):
    require(math.isclose(float(a),float(b),rel_tol=1e-10,abs_tol=atol),
            f'{label}: {a} != {b}')


def classify(h, mask, level):
    c = np.full(mask.shape,255,dtype=np.uint8)
    c[mask] = np.sum((h[:,mask]>=0)&(h[:,mask]<=level),axis=0)
    c[mask & np.any(h<0,axis=0)] = 4
    return c


def main():
    from osgeo import gdal, ogr, osr
    gdal.UseExceptions(); ogr.UseExceptions()
    base = Path.home()/'Downloads'
    scenario = base/'Penal_V6B_Channel_Sensitivity'/'20261208_095003_124059'
    control = scenario/'V6B00'
    outlet = base/'Penal_V6B_Outlet_Sensitivity'/'20261208_095354_672297'
    hand = base/'Penal_Regional_HAND'/'20261208_095707_426716'
    consensus = base/'Penal_HAND_Consensus'/'20261208_100425_626442'
    infra = base/'Penal_Infrastructure_Exposure_Offline'/'20261208_101810_656767'
    independent = base/'Penal_V6A_Independent_Alignment'/'20261208_094637_915518'
    geoid = base/'Penal_Geoid_Compatibility'/'20261208_092946'
    paths = {k:control/f for k,f in [('terrain','Terrain.tif'),('direction','Direction.tif'),('accumulation','Accumulation.tif'),('Regional','Regional_Catchment.tif'),('Debe','Debe_Catchment.tif'),('Penal','Penal_Catchment.tif')]}
    paths['wbm'] = base/'Penal_V5_Water_Body_Mask.tif'
    out = base/'Penal_Final_Computational_Audit'/datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    out.mkdir(parents=True)
    report={'baseline':'V6B00','status':'in_progress','checks':[], 'verified_sha256':{},'physical_validation_completed':False,'flood_risk_estimated':False}
    def save():
        (out/'Final_Computational_Audit.json').write_text(json.dumps(report,indent=2,allow_nan=False),encoding='utf-8')
    def passed(label):
        report['checks'].append(label); print('PASS:',label,flush=True); save()
    def verify(p,sha):
        actual=digest(p); require(actual==sha, f'SHA256 mismatch: {p}')
        report['verified_sha256'][str(p.relative_to(base))]=actual
    def manifest(folder, obj):
        for name,sha in obj['output_sha256'].items(): verify(folder/name,sha)
    try:
        hr=load(hand/'Regional_HAND_Report.json'); cr=load(consensus/'HAND_Consensus_Report.json'); ir=load(infra/'Infrastructure_Screening_Report.json')
        for r in (hr,cr,ir): require(r['baseline']=='V6B00','Wrong baseline')
        for k,p in paths.items(): verify(p,hr['input_sha256'][k])
        for folder,r in ((hand,hr),(consensus,cr),(infra,ir)): manifest(folder,r)
        for k,sha in cr['input_sha256'].items(): verify(paths[k] if k in paths else hand/k,sha)
        for k,sha in ir['input_sha256'].items(): verify(consensus/k if k.startswith('HAND_') else infra/k,sha)
        pbf=base/'Penal_Infrastructure_Offline_Source'/'trinidad_and_tobago-latest.osm.pbf'
        sm=load(infra/'OSM_source_manifest.json'); verify(pbf,sm['sha256']); require(pbf.stat().st_size==sm['bytes'],'PBF byte count')
        require(sm['sha256']=='62a4f68cf01d0788c4f671633fbaea7e064b9703ddb27f579fb2ac7c7123c0dc','PBF differs from recorded run')
        passed('HAND, consensus, infrastructure and original PBF SHA-256 chains')
        ar=load(independent/'Independent_Alignment.json'); sr=load(scenario/'V6B_Comparison.json'); oo=load(outlet/'Outlet_Sensitivity.json'); gr=load(geoid/'Geoid_Comparison.json')
        v5=base/'Penal_V5_Convergence'/'20261207_223242_732889'
        hydro=base/'Penal_Independent_Hydrography'/'20261208_093504'/'Penal_OSM_Hydrography.gpkg'
        for k,p in [('direction',v5/'Penal_Expanded_V5_Direction_D8_Unweighted.tif'),('wbm',paths['wbm']),('hydrography',hydro)]: verify(p,ar['input_sha256'][k])
        for p in (v5/'Penal_Expanded_V5_DEM_UTM20N.tif',paths['wbm'],hydro): verify(p,sr['input_sha256'][p.name])
        for name,sha in oo['input_sha256'].items(): verify(Path(name),sha)
        require(sr['all_five_scenarios_completed'] and len(sr['scenarios'])==5 and len(oo['scenarios'])==5,'Incomplete scenarios')
        require(oo['working_baseline']=='V6B00' and not oo['conditioned_scenario_accepted'],'Outlet decision differs')
        require(ar['route_cells']==190 and ar['endpoint_waterway_name']=='Godineau River','Alignment record differs')
        equal(ar['route_length_m'],6962.346314604047,'Recorded route length')
        equal(gr['difference_mean_m'],.1129600024063309,'Recorded geoid mean',1e-9)
        require(not gr['vertical_datum_reconciled'],'Vertical datum status differs')
        passed('Alignment and conditioning source hashes; scenario, outlet and geoid report consistency (not independent geoid recomputation)')
        ref=gdal.Open(str(paths['wbm'])); gt=ref.GetGeoTransform(); shape=(ref.RasterYSize,ref.RasterXSize); ref=None
        require(shape==(1026,1557) and (gt[1],gt[2],gt[4],gt[5])==(30.,0.,0.,-30.),'Grid differs')
        ny,nx=shape; size=nx*ny
        target=osr.SpatialReference(); target.ImportFromEPSG(32620); target.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
        def read(p):
            ds=gdal.Open(str(p)); s=osr.SpatialReference(wkt=ds.GetProjection()); s.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
            t=ds.GetGeoTransform(); require(bool(s.IsSame(target)) and (ds.RasterYSize,ds.RasterXSize)==shape and math.hypot(t[0]-gt[0],t[3]-gt[3])<=.001 and np.allclose(np.array(t)[[1,2,4,5]],np.array(gt)[[1,2,4,5]],rtol=0,atol=1e-10),f'Grid mismatch {p}')
            b=ds.GetRasterBand(1); a=b.ReadAsArray(); nd=b.GetNoDataValue(); valid=np.isfinite(a)
            if nd is not None: valid &= a!=nd
            return a,valid
        w,wv=read(paths['wbm']); z,zv=read(paths['terrain']); d,dv=read(paths['direction']); ac,av=read(paths['accumulation'])
        require(wv.all() and np.isin(w,[0,1,2,3]).all() and np.array_equal(zv,w!=1),'Ocean mask mismatch')
        masks={}
        for name,count in [('Regional',447210),('Debe',24079),('Penal',2403)]:
            a,v=read(paths[name]); m=(a==1)&v; require(m.sum()==count and not (m&~zv).any(),name+' mask mismatch'); masks[name]=m
        b=masks['Regional']; require(not (masks['Debe']&masks['Penal']).any() and not ((masks['Debe']|masks['Penal'])&~b).any(),'Pilot partition mismatch')
        for rec in sr['scenarios']:
            for name,m in masks.items():
                a,v=read(scenario/rec['scenario']/f'{name}_Catchment.tif'); current=(a==1)&v; x=rec['watersheds'][name]
                require(int(current.sum())==x['cells'] and int((current&~m).sum())==x['added_cells'] and int((m&~current).sum())==x['removed_cells'],f'Scenario masks differ {rec["scenario"]} {name}')
                equal(100*(current&m).sum()/(current|m).sum(),x['jaccard_pct'],'Scenario Jaccard',1e-8)
        passed('Ocean exclusion, pilot partition, all 15 scenario catchment masks and Jaccard values')
        ids=np.flatnonzero(b.ravel()); seed=439*nx+383; require(b.ravel()[seed],'Missing junction')
        require(dv[b].all() and av[b].all() and np.isin(d[b],np.arange(1,9)).all() and (ac[b]>0).all(),'Invalid regional direction or accumulation')
        to=np.full(size,-1,np.int32)
        offsets={1:(-1,1),2:(-1,0),3:(-1,-1),4:(0,-1),5:(1,-1),6:(1,0),7:(1,1),8:(0,1)}
        for code,(dr,dc) in offsets.items():
            rr,cc=np.where(b&(d==code)); keep=rr*nx+cc!=seed; rr,cc=rr[keep],cc[keep]; tr,tc=rr+dr,cc+dc
            require(((tr>=0)&(tr<ny)&(tc>=0)&(tc<nx)).all(),'Direction exits grid'); require(b[tr,tc].all(),'Direction exits basin'); to[rr*nx+cc]=tr*nx+tc
        upstream=ids[ids!=seed]; dest=to[upstream]; accum=ac.ravel().astype(float)
        require((dest>=0).all() and to[seed]==-1,'Invalid graph terminal')
        require((accum[dest]>accum[upstream]).all(),'Non-increasing accumulation or cycle')
        incoming=np.bincount(dest,weights=accum[upstream],minlength=size)
        error=float(np.max(np.abs(1+incoming[ids]-accum[ids]))); require(error<=.001,'Local accumulation conservation failure'); equal(accum[seed],len(ids),'Outlet accumulation')
        report['maximum_accumulation_residual_cells']=error
        passed('Every regional D8 edge verified; increasing accumulation excludes cycles; local conservation holds')
        h=[]; report['reference_checks']={}
        for t in (100,500,1000):
            raw,rv=read(hand/f'Regional_HAND_{t}_Raw.tif'); refs,fv=read(hand/f'Regional_HAND_{t}_ReferenceID.tif'); drain,drvalid=read(hand/f'Regional_Drainage_{t}.tif'); neg,nv=read(hand/f'Regional_HAND_{t}_NegativeFlag.tif')
            require(all(np.array_equal(v,b) for v in (rv,fv,drvalid,nv)),'HAND coverage mismatch')
            refids=refs.ravel()[ids].astype(np.int64); require(((refids>=0)&(refids<size)).all(),'Reference index out of range')
            drainage=ids[accum[ids]>=t]; non=ids[accum[ids]<t]; require(np.array_equal(drain.ravel()[ids],(accum[ids]>=t).astype(np.uint8)),'Drainage flags differ')
            require(b.ravel()[refids].all() and (accum[refids]>=t).all(),'Reference not drainage')
            require(np.array_equal(refs.ravel()[drainage],drainage),'Drainage cells must reference themselves')
            require((to[non]>=0).all() and np.array_equal(refs.ravel()[non],refs.ravel()[to[non]]),'Not first downstream drainage reference')
            calc=(z.ravel()[ids].astype(np.float64)-z.ravel()[refids].astype(np.float64)).astype(np.float32)
            e=float(np.max(np.abs(calc.astype(float)-raw.ravel()[ids].astype(float)))); require(e<=1e-5,'Raw HAND residual too large')
            require(np.array_equal(neg[b],(raw[b]<0).astype(np.uint8)),'Negative flag mismatch')
            report['reference_checks'][str(t)]={'cells':len(ids),'maximum_raw_hand_residual_m':e}; h.append(raw)
        passed('All 1,341,630 HAND reference assignments and elevations independently checked')
        h=np.stack(h); expected=[317176,24751,10420,78103,16760]; classifications={}
        for level in (.5,1,2,3,5):
            c=classify(h,b,level); saved,v=read(consensus/f'HAND_Consensus_{level:g}m.tif'); require(np.array_equal(c,saved) and np.array_equal(v,b),'Consensus mismatch')
            for name,m in {**masks,'Other_regional':b&~(masks['Debe']|masks['Penal'])}.items():
                n=np.bincount(c[m],minlength=5); entries=[r for r in cr['statistics'] if r['region']==name and r['level_m']==level]; require(len(entries)==5,'Incomplete consensus records')
                for r in entries: require(int(n[r['classification']])==r['cells'],'Consensus report mismatch')
            classifications[level]=c
        c=classifications[2]; require([int((c==k).sum()) for k in range(5)]==expected,'2m consensus mismatch')
        passed('All five consensus rasters reconstructed cell by cell; all regional and pilot counts reconciled')
        # Reconcile exported features with original per-way tables and independently inspect geometry.
        road=rows(infra/'Road_Way_Screening.csv'); settlements=rows(infra/'Settlement_Node_Screening.csv'); cats=rows(infra/'Road_Exposure_By_Category.csv'); cs=rows(infra/'Exposure_By_HAND_Class.csv')
        roadmap={int(r['osm_id']):r for r in road}; smap={int(r['osm_id']):r for r in settlements}
        require(len(roadmap)==len(road)==ir['road_ways_acquired'] and len(smap)==len(settlements)==ir['settlement_nodes_acquired'],'Duplicate/missing CSV IDs')
        for r in road:
            equal(sum(float(r[f'class_{k}_m']) for k in range(5)),r['inside_basin_m'],'Per-way class total')
            equal(float(r['inside_basin_m'])+float(r['class_255_m']),r['total_way_length_m'],'Full-way length')
        db=ogr.Open(str(infra/'Infrastructure_Screening.gpkg'),0); require(db is not None,'Cannot read GeoPackage')
        def cell(x,y):
            col=math.floor((x-gt[0])/30); row=math.floor((gt[3]-y)/30)
            return int(c[row,col]) if 0<=row<ny and 0<=col<nx else 255
        def check_crs(layer):
            require(layer is not None,'Missing output layer'); s=layer.GetSpatialRef(); s.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER); require(bool(s.IsSame(target)),'Vector CRS mismatch')
        rl=db.GetLayerByName('road_segments_in_basin'); check_crs(rl)
        sums=defaultdict(float); bycat=defaultdict(float); nseg=0; maxerr=0.; boundary_cases=0
        for f in rl:
            eid=int(f['osm_id']); k=int(f['hand_class']); g=f.GetGeometryRef(); require(eid in roadmap and k in range(5) and g is not None and g.GetPointCount()==2,'Invalid exported road segment')
            require(f['category']==roadmap[eid]['category'],'Road category mismatch'); length=g.Length(); err=abs(length-float(f['length_m'])); maxerr=max(maxerr,err); require(length>0 and err<=1e-5,'Segment length mismatch')
            x1,y1,_=g.GetPoint(0); x2,y2,_=g.GetPoint(1)
            # Ensure whole straight segment is inside the midpoint cell (within 1 micron).
            x=(x1+x2)/2; y=(y1+y2)/2; px=(x-gt[0])/30; py=(gt[3]-y)/30
            # Floating-point ambiguity exactly on a cell boundary: check adjacent candidate cells, record separately.
            cc={math.floor(px)}; rr={math.floor(py)}
            if abs(px-round(px))<1e-8: cc.update((round(px)-1,round(px)))
            if abs(py-round(py))<1e-8: rr.update((round(py)-1,round(py)))
            valid=False
            for r in rr:
                for j in cc:
                    if not(0<=r<ny and 0<=j<nx) or c[r,j]!=k: continue
                    left=gt[0]+30*j; top=gt[3]-30*r
                    if min(x1,x2)>=left-1e-6 and max(x1,x2)<=left+30+1e-6 and min(y1,y2)>=top-30-1e-6 and max(y1,y2)<=top+1e-6: valid=True
            require(valid,f'Segment not contained in stated class: way {eid}')
            if cell(x,y)!=k: boundary_cases+=1
            sums[eid,k]+=length; bycat[f['category'],k]+=length; nseg+=1
        totals=[0.]*5
        for eid,r in roadmap.items():
            for k in range(5):
                equal(sums[eid,k],r[f'class_{k}_m'],f'Way {eid} class {k}',1e-4); totals[k]+=sums[eid,k]
        pl=db.GetLayerByName('settlement_nodes_in_basin'); check_crs(pl); found=set(); pn=[0]*5
        for f in pl:
            eid=int(f['osm_id']); k=int(f['hand_class']); g=f.GetGeometryRef(); require(eid in smap and eid not in found and k in range(5),'Invalid settlement ID/class'); found.add(eid); r=smap[eid]
            equal(g.GetX(),r['easting'],'Settlement easting',1e-6); equal(g.GetY(),r['northing'],'Settlement northing',1e-6); require(cell(g.GetX(),g.GetY())==k==int(r['hand_class']),'Settlement class mismatch'); pn[k]+=1
        for eid,r in smap.items(): require(cell(float(r['easting']),float(r['northing']))==int(r['hand_class']) and (eid in found)==(int(r['hand_class'])!=255),'Settlement coverage mismatch')
        for r in cats: equal(bycat[r['category'],int(r['hand_class'])]/1000,r['road_km'],'Category CSV total',1e-6)
        for records in (cs,ir['class_statistics']):
            require(len(records)==5,'Incomplete class summary')
            for r in records:
                k=int(r['hand_class']); equal(totals[k]/1000,r['road_km'],'Class length',1e-6); equal(100*totals[k]/sum(totals),r['road_pct_inside'],'Class percentage',1e-6); require(pn[k]==int(r['settlement_nodes']),'Class settlement count')
        equal(sum(totals)/1000,ir['road_length_inside_basin_km'],'Total road km',1e-6); require(sum(float(r['inside_basin_m'])>0 for r in road)==ir['road_ways_intersecting_basin'] and sum(pn)==ir['settlement_nodes_inside_basin'],'Infrastructure counts differ')
        report['infrastructure']={'road_segments_checked':nseg,'boundary_rounding_cases':boundary_cases,'max_segment_length_residual_m':maxerr,'road_km_by_class':[v/1000 for v in totals],'settlements_by_class':pn,'consistent_low_road_km':totals[3]/1000,'consistent_low_road_pct':100*totals[3]/sum(totals),'density_ratio':(totals[3]/sum(totals))/(expected[3]/len(ids))}
        passed('Every exported road segment geometry, per-way/class/category totals and settlement locations reconciled')
        db=None
        report.update(status='passed',regional_cells=len(ids),regional_area_km2=len(ids)*.0009,consensus_2m_cells_by_class=expected,consistent_low_area_km2=expected[3]*.0009,limitations=['No independent survey or flood observations used to validate model.','No fresh GRASS simulation or independent PBF re-extraction; source coverage and completeness unverified.','Road geometry audit reconciles exported pieces, not missing source roads or overlapping distinct OSM ways.','Geoid comparison reviewed as a recorded diagnostic only; no vertical datum reconciliation.','Figure hashes checked, visual cartographic review still required.'])
        save(); print(json.dumps({k:v for k,v in report.items() if k!='verified_sha256'},indent=2)); print('OUTPUT FOLDER:',out); print('FINAL COMPUTATIONAL AUDIT PASSED — NOT PHYSICAL VALIDATION')
    except Exception as exc:
        report.update(status='failed',error=str(exc)); save(); print('AUDIT FAILED; REPORT:',out,flush=True); raise

if __name__=='__main__': main()
