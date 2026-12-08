"""Penal research: targeted east expansion, fixed-outlet comparison and route audit.
Run using the QGIS Python editor, not PowerShell. Existing data are not overwritten.
Computational convergence is not physical watershed or coastal-outlet validation.
"""
from pathlib import Path
from datetime import datetime
from collections import deque
import json
import math
import shutil
import numpy as np

MOVES = {1:(-1,1),2:(-1,0),3:(-1,-1),4:(0,-1),5:(1,-1),6:(1,0),7:(1,1),8:(0,1)}
OUTLETS = {'Regional':(665043.2329,1128448.2913), 'Debe':(667113.2329,1127608.2913), 'Penal':(669363.2329,1124728.2913)}
EXPECTED = {'Regional':447209,'Debe':24079,'Penal':2403}
PAD = 200

def delineate(d, outlet):
    h,w = d.shape
    b = np.zeros(d.shape,bool)
    b[outlet] = True
    q = deque([outlet])
    while q:
        r,c = q.popleft()
        for code,(dr,dc) in MOVES.items():
            rr,cc = r-dr,c-dc
            if 0<=rr<h and 0<=cc<w and not b[rr,cc] and d[rr,cc]==code:
                b[rr,cc] = True
                q.append((rr,cc))
    return b

def trace(d, outlet):
    h,w = d.shape
    r,c = outlet
    path=[]; seen=set()
    while 0<=r<h and 0<=c<w:
        if (r,c) in seen: return path,'Cycle detected'
        seen.add((r,c)); path.append((r,c))
        code = int(d[r,c])
        if code not in MOVES: return path,f'Terminal code {code}'
        dr,dc=MOVES[code]; r+=dr; c+=dc
    return path,'Grid exit'

def compare(old,new):
    n=int(old.sum()); m=int(new.sum()); i=int((old&new).sum()); u=int((old|new).sum())
    return {'V4_cells':n,'V5_cells':m,'V4_area_km2':round(n*.0009,4),'V5_area_km2':round(m*.0009,4),
            'area_change_percent':(m-n)/n*100,'Jaccard_percent':i/u*100,
            'added_cells':int((new&~old).sum()),'removed_cells':int((old&~new).sum())}

def main():
    import processing
    from osgeo import gdal, osr, ogr
    from qgis.core import (QgsApplication,QgsProject,QgsRasterLayer,QgsVectorLayer,QgsPalettedRasterRenderer,QgsSingleSymbolRenderer,QgsLineSymbol)
    from qgis.PyQt.QtGui import QColor
    gdal.UseExceptions()
    from qgis.utils import iface
    folder=Path.home()/'Downloads'
    v4dir=folder/'Penal_V4_Convergence'/'20261207_221816'
    source=folder/'Copernicus_DSM_COG_10_N10_00_W062_00_DEM.tif'
    assert source.is_file(),str(source)
    suffixes=('DEM_UTM20N.tif','FlowAcc_D8_Unweighted.tif','Direction_D8_Unweighted.tif')
    def load(version,directory):
        arrays=[]; gt=None; wkt=None
        target=osr.SpatialReference(); target.ImportFromEPSG(32620)
        for suffix in suffixes:
            p=directory/f'Penal_Expanded_V{version}_{suffix}'
            assert p.is_file(),str(p)
            ds=gdal.Open(str(p)); b=ds.GetRasterBand(1); a=b.ReadAsArray()
            assert ((b.GetMaskBand().ReadAsArray()!=0)&np.isfinite(a)).all(), f'Invalid cells: {p}'
            crs=osr.SpatialReference(wkt=ds.GetProjection()); assert crs.IsSame(target),str(p)
            if gt is None: gt=ds.GetGeoTransform(); wkt=ds.GetProjection()
            else:
                assert np.allclose(ds.GetGeoTransform(),gt,rtol=0,atol=.001),str(p)
                assert a.shape==arrays[0].shape,str(p)
            arrays.append(a)
            b=None; ds=None
        assert np.allclose([gt[1],gt[2],gt[4],gt[5]],[30,0,0,-30],rtol=0,atol=1e-8)
        assert np.isin(arrays[2], list(MOVES)+[-8,-7,-6,-5,-4,-3,-2,-1,0]).all()
        return dict(dem=arrays[0],acc=arrays[1],direction=arrays[2],gt=gt,wkt=wkt)
    def cell(model,xy):
        x,y=gdal.ApplyGeoTransform(gdal.InvGeoTransform(model['gt']),*xy)
        r,c=math.floor(y),math.floor(x)
        h,w=model['dem'].shape
        assert 0<=r<h and 0<=c<w
        return r,c
    def center(model,rc):
        r,c=rc
        return gdal.ApplyGeoTransform(model['gt'],c+.5,r+.5)
    def summarize(model,b,xy):
        n=int(b.sum()); a=float(model['acc'][cell(model,xy)])
        rr,cc=np.where(b); h,w=b.shape
        return {'cells':n,'area_km2':round(n*.0009,4),'signed_accumulation':a,'count_discrepancy':n-abs(a),
                'negative_cells':int((b&(model['acc']<0)).sum()),
                'edge_cells':{'north':int(b[0,:].sum()),'south':int(b[-1,:].sum()),'west':int(b[:,0].sum()),'east':int(b[:,-1].sum())},
                'edge_clearance_cell_steps_m':{'north':int(rr.min())*30,'south':int(h-1-rr.max())*30,'west':int(cc.min())*30,'east':int(w-1-cc.max())*30}}
    def route_report(model,path,termination):
        e=np.array([model['dem'][p] for p in path])
        length=sum(30*math.hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(path,path[1:]))
        return {'cells':len(path),'length_km':length/1000,'terminal_coordinates':center(model,path[-1]),'termination':termination,
                'cells_at_or_below_zero':int((e<=0).sum()),'terminal_elevation_m':float(e[-1]),
                'interpretation':'Low or zero surface elevation is not an ocean classification; terminal grid exit is not a verified river mouth.'}
    v4=load(4,v4dir)
    assert v4['dem'].shape==(1026,1357)
    print('V5 TARGETED EASTWARD EXPANSION')
    basins4={name:delineate(v4['direction'],cell(v4,xy)) for name,xy in OUTLETS.items()}
    for name,b in basins4.items(): assert int(b.sum())==EXPECTED[name],f'V4 baseline changed: {name}'
    print('PASS: V4 baseline reproduced')
    output=folder/'Penal_V5_Convergence'/datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    output.mkdir(parents=True,exist_ok=False)
    print('OUTPUT FOLDER:',output)
    if '__file__' in globals() and Path(__file__).is_file(): shutil.copy2(__file__,output/'Penal_V5_Convergence.py')
    h,w=v4['dem'].shape; nw=w+PAD
    gt=v4['gt']; xmin=gt[0]; ymax=gt[3]; xmax=xmin+nw*30; ymin=ymax-h*30
    expanded=gdal.Warp('',str(source),format='MEM',dstSRS=v4['wkt'],outputBounds=(xmin,ymin,xmax,ymax),width=nw,height=h,resampleAlg=gdal.GRA_Bilinear,outputType=gdal.GDT_Float32,dstNodata=-9999)
    assert expanded is not None
    band=expanded.GetRasterBand(1); data=band.ReadAsArray()
    data[:,:w]=v4['dem']
    assert np.array_equal(data[:,:w],v4['dem'])
    valid=np.isfinite(data)&(data!=-9999)
    print('New dimensions:',data.shape,'valid cells:',int(valid.sum()),'missing:',int((~valid).sum()))
    assert valid.all(),'Additional source DEM coverage required; no drainage run performed.'
    band.WriteArray(data); band.FlushCache()
    dem,acc,direction=[output/f'Penal_Expanded_V5_{s}' for s in suffixes]
    saved=gdal.GetDriverByName('GTiff').CreateCopy(str(dem),expanded,options=['COMPRESS=LZW']); saved=None; band=None; expanded=None
    print('PASS: V4 terrain preserved exactly; east extension = 6000 m')
    alg=next((a for a in ['grass:r.watershed','grass7:r.watershed'] if QgsApplication.processingRegistry().algorithmById(a)),None)
    assert alg,'GRASS r.watershed unavailable'
    extent=f'{xmin:.4f},{xmax:.4f},{ymin:.4f},{ymax:.4f} [EPSG:32620]'
    print('GRASS region:',extent)
    parameters={'elevation':str(dem),'flow':None,'depression':None,'blocking':None,'disturbed_land':None,'threshold':None,'convergence':5,'memory':300,'-s':True,'-a':False,'-4':False,'-b':False,'-m':False,'GRASS_REGION_PARAMETER':extent,'GRASS_REGION_CELLSIZE_PARAMETER':30,'GRASS_RASTER_FORMAT_OPT':'','GRASS_RASTER_FORMAT_META':'','accumulation':str(acc),'drainage':str(direction),'basin':None,'stream':None,'half_basin':None,'length_slope':None,'slope_steepness':None,'tci':None,'spi':None}
    (output/'grass_parameters.json').write_text(json.dumps(parameters,indent=2),encoding='utf-8')
    processing.run(alg,parameters)
    v5=load(5,output)
    assert v5['dem'].shape==(h,nw)
    assert np.allclose(v5['gt'],v4['gt'],rtol=0,atol=.001)
    assert np.array_equal(v5['dem'][:,:w],v4['dem'])
    print('PASS: V5 drainage files and grid verified')
    basins5={name:delineate(v5['direction'],cell(v5,xy)) for name,xy in OUTLETS.items()}
    results={'scope':'Fixed upstream junction; unmasked surface terrain, numerical diagnostic only.','V5_domain_cells':h*nw,'V5_domain_area_km2':round(h*nw*.0009,4),'overlap_RMSE_m':0.0,'V4':{},'V5':{},'comparison':{}}
    paths={}
    for ver,model,basins in [('V4',v4,basins4),('V5',v5,basins5)]:
        r=results[ver]
        paths[ver]={}
        for name,xy in OUTLETS.items():
            r[name]=summarize(model,basins[name],xy)
            path,term=trace(model['direction'],cell(model,xy)); paths[ver][name]=path
            r[name]['downstream_route']=route_report(model,path,term)
        a=set(paths[ver]['Debe']); shared=[p for p in paths[ver]['Penal'] if p in a]
        r['connectivity']={'pilot_overlap_cells':int((basins['Debe']&basins['Penal']).sum()),'pilot_cells_outside_regional':int(((basins['Debe']|basins['Penal'])&~basins['Regional']).sum()),'shared_downstream_cells':len(shared),'first_shared_junction':center(model,shared[0]) if shared else None,'original_junction_retained':cell(model,OUTLETS['Regional']) in shared}
    def pad(b):
        arr=np.zeros((h,nw),bool); arr[:,:w]=b; return arr
    for name in OUTLETS: results['comparison'][name]=compare(pad(basins4[name]),basins5[name])
    old=pad(basins4['Regional']); new=basins5['Regional']; added=new&~old; removed=old&~new
    inside=np.zeros(new.shape,bool); inside[:,:w]=True
    changed=np.zeros(new.shape,bool); changed[:,:w]=v4['direction']!=v5['direction'][:,:w]
    results['spatial_diagnostic']={'added_inside_V4_cells':int((added&inside).sum()),'added_outside_V4_cells':int((added&~inside).sum()),'retained_direction_changes':int((old&new&changed).sum())}
    sharedroute=set(paths['V4']['Regional'])&set(paths['V5']['Regional'])
    results['downstream_comparison']={'shared_route_cells':len(sharedroute),'V4_route_cells':len(paths['V4']['Regional']),'V5_route_cells':len(paths['V5']['Regional']),'physical_outlet_validated':False}
    r=results['V5']['Regional']; c=results['comparison']['Regional']; con=results['V5']['connectivity']
    tests={'positive_accumulation':r['signed_accumulation']>0,'exact_accumulation_agreement':r['count_discrepancy']==0,'no_negative_accumulation':r['negative_cells']==0,'no_boundary_intersections':sum(r['edge_cells'].values())==0,'area_convergence':abs(c['area_change_percent'])<1,'geometry_convergence':c['Jaccard_percent']>=99,'pilot_containment':con['pilot_cells_outside_regional']==0,'pilot_nonoverlap':con['pilot_overlap_cells']==0,'junction_retained':con['original_junction_retained'],'no_detected_downstream_cycles':all('Cycle' not in results['V5'][n]['downstream_route']['termination'] for n in OUTLETS),'pilot_geometry_stable':all(results['comparison'][n]['Jaccard_percent']==100 for n in ['Debe','Penal'])}
    results['acceptance']=tests; results['numerical_criteria_passed']=all(tests.values())
    # Scientific results saved before optional QGIS styling/export.
    (output/'convergence_results.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
    print('\nCOMPLETE V4-V5 RESULTS\n'+json.dumps(results,indent=2))
    for k,v in tests.items(): print(('PASS' if v else 'FAIL')+': '+k)
    def raster(name,arr,classes):
        p=output/(name+'.tif'); ds=gdal.GetDriverByName('GTiff').Create(str(p),nw,h,1,gdal.GDT_Byte,options=['COMPRESS=LZW']); ds.SetGeoTransform(v5['gt']); ds.SetProjection(v5['wkt'])
        b=ds.GetRasterBand(1); b.SetNoDataValue(255); b.WriteArray(arr); b.FlushCache(); b=None; ds=None
        layer=QgsRasterLayer(str(p),name,'gdal'); assert layer.isValid(),str(p)
        layer.setRenderer(QgsPalettedRasterRenderer(layer.dataProvider(),1,[QgsPalettedRasterRenderer.Class(i,QColor(col),label) for i,col,label in classes]))
        QgsProject.instance().addMapLayer(layer); layer.saveNamedStyle(str(p.with_suffix('.qml'))); print('SAVED:',p)
        return layer
    change=np.full(new.shape,255,np.uint8); change[old&new]=1; change[added&inside]=2; change[added&~inside]=3; change[removed]=4
    change_layer=raster('V4_V5_Watershed_Change',change,[(1,'#a5c7a2','Retained'),(2,'#4185c5','Added inside V4'),(3,'#e3a344','Added outside V4'),(4,'#c7463d','Removed')])
    partition=np.full(new.shape,255,np.uint8); partition[new]=1; partition[new&basins5['Debe']]=2; partition[new&basins5['Penal']]=3; partition[new&basins5['Debe']&basins5['Penal']]=4
    raster('Trial09_Regional_Partition',partition,[(1,'#b8c5a3','Other contributing terrain'),(2,'#377eb8','Debe pilot'),(3,'#e65544','Penal pilot'),(4,'#e31a9d','Pilot overlap')])
    # Save complete region independently of partition, with 1 as the basin code.
    raster('Trial09_Regional_Catchment',np.where(new,1,255).astype(np.uint8),[(1,'#80a9cc','Fixed-junction contributing area')])
    # Permanent vector paths, one layer for each version. Coordinates in EPSG:32620.
    p=output/'Downstream_Routes_V4_V5.gpkg'; gp=ogr.GetDriverByName('GPKG').CreateDataSource(str(p)); srs=osr.SpatialReference(); srs.ImportFromEPSG(32620)
    for ver,model in [('V4',v4),('V5',v5)]:
        layer=gp.CreateLayer(ver+'_routes',srs,ogr.wkbLineString); layer.CreateField(ogr.FieldDefn('route',ogr.OFTString)); layer.CreateField(ogr.FieldDefn('length_km',ogr.OFTReal))
        for name,path in paths[ver].items():
            if len(path)<2: continue
            geom=ogr.Geometry(ogr.wkbLineString)
            for rc in path: geom.AddPoint_2D(*center(model,rc))
            feat=ogr.Feature(layer.GetLayerDefn()); feat.SetField('route',name); feat.SetField('length_km',results[ver][name]['downstream_route']['length_km']); feat.SetGeometry(geom); assert layer.CreateFeature(feat)==0; feat=None
        layer=None
    gp=None
    route_layers=[]
    for ver,col in [('V4','#7651a0'),('V5','#175f98')]:
        layer=QgsVectorLayer(f'{p}|layername={ver}_routes',ver+' modeled downstream routes','ogr'); assert layer.isValid(); layer.setRenderer(QgsSingleSymbolRenderer(QgsLineSymbol.createSimple({'line_color':col,'line_width':'0.55'}))); QgsProject.instance().addMapLayer(layer); route_layers.append(layer)
    print('SAVED:',p)
    # Display the diagnostic map on the canvas, with the user able to toggle layers.
    iface.setActiveLayer(change_layer)
    print('\n'+('NUMERICAL CRITERIA PASSED FOR THIS COMPARISON' if all(tests.values()) else 'FURTHER NUMERICAL INVESTIGATION REQUIRED'))
    print('Physical coastline, outlet, hydrography and flood validation remain outstanding.')
    print('OUTPUT FOLDER:',output)
    print('V5 CONVERGENCE TEST COMPLETE')

if __name__=='__main__':
    main()
