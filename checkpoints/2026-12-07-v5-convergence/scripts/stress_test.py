"""Penal pilot model audit, Trial 06 diagnostic. Run in QGIS Python editor.
No existing input is modified. Requires numpy and GDAL (bundled in QGIS).
"""
from collections import deque
from datetime import datetime
from pathlib import Path
import json
import math
import numpy as np

MOVES = {1: (-1, 1), 2: (-1, 0), 3: (-1, -1), 4: (0, -1),
         5: (1, -1), 6: (1, 0), 7: (1, 1), 8: (0, 1)}


def upstream(direction, valid, outlet):
    """Return basin and downstream-first order; only positive D8 links."""
    h, w = direction.shape
    if not (0 <= outlet[0] < h and 0 <= outlet[1] < w and valid[outlet]):
        raise ValueError('Invalid outlet')
    seen = np.zeros((h, w), dtype=bool)
    seen[outlet] = True
    order = [outlet]
    for r, c in order:
        for code, (dr, dc) in MOVES.items():
            rr, cc = r-dr, c-dc
            if (0 <= rr < h and 0 <= cc < w and not seen[rr, cc]
                    and valid[rr, cc] and direction[rr, cc] == code):
                seen[rr, cc] = True
                order.append((rr, cc))
    return seen, order


def trace(direction, valid, start):
    h, w = direction.shape
    r, c = start
    path, seen = [], set()
    while 0 <= r < h and 0 <= c < w and valid[r, c]:
        if (r, c) in seen:
            return path, 'cycle'
        seen.add((r, c))
        path.append((r, c))
        code = int(direction[r, c])
        if code not in MOVES:
            return path, 'terminal code ' + str(code)
        dr, dc = MOVES[code]
        r, c = r+dr, c+dc
    return path, 'outside grid or invalid data'


def hand_reference(dem, direction, acc, order, threshold):
    """Independent downstream-first reference propagation inside one basin."""
    ref = np.full(dem.shape, np.nan, dtype=np.float64)
    for i, (r, c) in enumerate(order):
        if acc[r, c] >= threshold:
            ref[r, c] = dem[r, c]
        elif i:
            dr, dc = MOVES[int(direction[r, c])]
            ref[r, c] = ref[r+dr, c+dc]
    return dem.astype(np.float64) - ref


def neighbor_invalid(valid):
    p = np.pad(valid, 1, constant_values=True)
    h, w = valid.shape
    result = np.zeros_like(valid)
    for dr, dc in MOVES.values():
        result |= ~p[1+dr:1+dr+h, 1+dc:1+dc+w]
    return result


def main(folder=None):
    from osgeo import gdal, osr
    gdal.UseExceptions()
    folder = Path(folder) if folder else Path.home() / 'Downloads'
    def read(name):
        ds = gdal.Open(str(folder / name))
        b = ds.GetRasterBand(1)
        a = b.ReadAsArray()
        v = (b.GetMaskBand().ReadAsArray() != 0) & np.isfinite(a)
        return ds, a, v

    ds, direction, vf = read('Penal_Expanded_V2_Direction_D8_Unweighted.tif')
    gt = ds.GetGeoTransform()
    srs = osr.SpatialReference(); srs.ImportFromEPSG(32620)
    assert ds.GetSpatialRef().IsSame(srs), 'Direction CRS mismatch'
    assert np.allclose([gt[1],gt[2],gt[4],gt[5]], [30,0,0,-30], rtol=0, atol=1e-6)
    cell_area = abs(gt[1]*gt[5] - gt[2]*gt[4])/1e6
    def aligned(name):
        other, a, v = read(name)
        assert a.shape == direction.shape, name + ' shape mismatch'
        assert np.allclose(other.GetGeoTransform(), gt, rtol=0, atol=0.001), name + ' grid mismatch'
        assert other.GetSpatialRef().IsSame(srs), name + ' CRS mismatch'
        return a, v
    acc, va = aligned('Penal_Expanded_V2_FlowAcc_D8_Unweighted.tif')
    dem, ve = aligned('Penal_Expanded_V2_DEM_UTM20N.tif')
    valid = vf & va & ve
    h, w = valid.shape
    def cell(x,y):
        col,row = gdal.ApplyGeoTransform(gdal.InvGeoTransform(gt),x,y)
        return math.floor(row), math.floor(col)
    def xy(p):
        r,c=p
        return [round(float(z),4) for z in gdal.ApplyGeoTransform(gt,c+.5,r+.5)]
    outlets = {'Debe':cell(667113.2329,1127608.2913), 'Penal':cell(669363.2329,1124728.2913)}
    expected_j = cell(665043.2329,1128448.2913)
    report = {'area_per_cell_km2':cell_area,'grid_shape':[h,w], 'tests':{}, 'pilots':{}, 'scenarios':[]}
    tests=report['tests']
    def check(name, condition):
        tests[name]=bool(condition)
        print(('PASS' if condition else 'FAIL')+': '+name)
    masks={}; orders={}; paths={}
    print('\nPENAL REGIONAL STRESS TEST - TRIAL 06')
    for name, trial, count in [('Debe',4,24079),('Penal',5,2403)]:
        a,v=aligned(f'Penal_Catchment_D8_Trial{trial:02d}.tif')
        saved=v & (a==1)
        b,order=upstream(direction,valid,outlets[name])
        masks[name]=b; orders[name]=order
        path,end=trace(direction,valid,outlets[name]); paths[name]=path
        check(name+' basin matches saved raster',np.array_equal(saved,b))
        check(name+' cell count and signed accumulation',len(order)==count and acc[outlets[name]]==count)
        check(name+' no downstream cycle',end!='cycle')
        report['pilots'][name]={'cells':len(order),'outlet_xy':xy(outlets[name]),'end':end,'path_cells':len(path)}
    union=masks['Debe'] | masks['Penal']
    check('Pilot catchments do not overlap',not np.any(masks['Debe'] & masks['Penal']))
    pset=set(paths['Penal'])
    shared=[p for p in paths['Debe'] if p in pset]
    if not shared:
        raise RuntimeError('No shared drainage junction. Do not proceed.')
    junction=shared[0]
    report['junction_xy']=xy(junction)
    report['shared_cells']=len(shared)
    check('Previously reported junction reproduced',junction==expected_j)
    check('Shared path count reproduced',len(shared)==230)
    region, order=upstream(direction,valid,junction)
    rest=region & ~union
    missing=union & ~region
    check('Both pilots fully contained at junction',not np.any(missing))
    check('Regional count equals accumulation magnitude',len(order)==abs(acc[junction]))
    check('Regional accumulation unflagged',acc[junction]>0)
    edges={'north':int(region[0,:].sum()), 'south':int(region[-1,:].sum()),
           'west':int(region[:,0].sum()), 'east':int(region[:,-1].sum())}
    invalid_adj=region & neighbor_invalid(valid)
    check('No outer edge intersections',not any(edges.values()))
    check('No adjacency to internal invalid terrain',not np.any(invalid_adj))
    report['regional']={'cells':len(order),'area_km2':round(len(order)*cell_area,4),
        'signed_accumulation':float(acc[junction]),'negative_accumulation_cells':int((region & (acc<0)).sum()),
        'edge_cells':edges,'internal_invalid_adjacent_cells':int(invalid_adj.sum()),
        'pilot_cells_inside':int((region & union).sum()),'pilot_cells_outside':int(missing.sum()),
        'other_contributing_cells':int(rest.sum()),'other_contributing_area_km2':round(rest.sum()*cell_area,4)}
    print('\nREGIONAL RESULTS\n'+json.dumps(report['regional'],indent=2))
    print('Junction:',xy(junction),'shared cells:',len(shared))
    # Outlet-position sensitivity: 1 and 5 D8 links downstream; 1 link upstream on either branch.
    candidates=[('junction',junction)]
    for n in [1,5]:
        if len(shared)>n: candidates.append((f'downstream_{n}',shared[n]))
    for name,path in paths.items():
        i=path.index(junction)
        if i: candidates.append((name+'_upstream_1',path[i-1]))
    for name,p in candidates:
        b=region if p==junction else upstream(direction,valid,p)[0]
        item={'name':name,'xy':xy(p),'cells':int(b.sum()),'area_km2':round(b.sum()*cell_area,4),
              'signed_accumulation':float(acc[p]),'pilot_cells_excluded':int((union & ~b).sum()),
              'edge_cells':{'north':int(b[0,:].sum()),'south':int(b[-1,:].sum()),'west':int(b[:,0].sum()),'east':int(b[:,-1].sum())}}
        report['scenarios'].append(item)
    print('\nOUTLET SENSITIVITY\n'+json.dumps(report['scenarios'],indent=2))
    # Reproduce raw HAND using downstream-first evaluation, not the earlier multisource queue.
    report['hand']={}
    for threshold in (100,500):
        name=f'Penal_Debe_HAND_{threshold}_Raw.tif'
        if not (folder/name).exists():
            report['hand'][str(threshold)]={'status':'missing raster'}; continue
        raw,vr=aligned(name)
        calculated=np.full(dem.shape,np.nan)
        for key,ordr in orders.items():
            a=hand_reference(dem,direction,acc,ordr,threshold)
            calculated[masks[key]]=a[masks[key]]
        good=union & vr & np.isfinite(calculated)
        delta=np.abs(calculated[good]-raw[good])
        mismatch=int((delta>1e-5).sum())
        check(f'HAND {threshold} raw mask and values reproduced',np.array_equal(vr,union) and good.sum()==union.sum() and mismatch==0)
        report['hand'][str(threshold)]={'comparison_cells':int(good.sum()),'mismatch_cells_1e-5m':mismatch,
            'max_abs_difference_m':float(delta.max()) if delta.size else None,
            'negative_raw_cells':int((good & (raw<0)).sum()),'negative_below_minus_1m':int((good & (raw<-1)).sum())}
    print('\nHAND AUDIT\n'+json.dumps(report['hand'],indent=2))
    # Export diagnostic outputs; never overwrite previous runs.
    out=folder/'Penal_Stress_Test'/datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    out.mkdir(parents=True,exist_ok=False)
    def write(name,a,nodata=255):
        dest=out/name
        raster=gdal.GetDriverByName('GTiff').Create(str(dest),w,h,1,gdal.GDT_Byte,options=['COMPRESS=LZW'])
        raster.SetGeoTransform(gt); raster.SetProjection(ds.GetProjection())
        band=raster.GetRasterBand(1); band.SetNoDataValue(nodata); band.WriteArray(a); band.FlushCache(); raster=None
        return dest
    classes=np.full((h,w),255,np.uint8)
    classes[rest]=3
    classes[region & masks['Debe']]=1
    classes[region & masks['Penal']]=2
    classes[missing]=4
    uncertainty=np.full((h,w),255,np.uint8)
    uncertainty[region]=0; uncertainty[region & (acc<0)]=1
    edge=np.zeros((h,w),bool); edge[0,:]=edge[-1,:]=True; edge[:,0]=edge[:,-1]=True
    uncertainty[region & (edge|invalid_adj)]=2
    outputs=[(write('Trial06_Regional_Partition.tif',classes),[(1,'#377eb8','Debe pilot'),(2,'#e65544','Penal pilot'),(3,'#b8c5a3','Other contributing terrain'),(4,'#e31a9d','Pilot outside Trial 06')]),
        (write('Trial06_Boundary_Flags.tif',uncertainty),[(0,'#d9e5cd','No displayed flag'),(1,'#f0aa42','Negative accumulation'),(2,'#b2182b','Outer edge / internal invalid adjacency')])]
    report['regional_ready_for_calibration']=False
    report['reason']='Physical channel/outlet and observed flood validation remain outstanding; boundary flags must be resolved.'
    (out/'stress_test_results.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    try:
        from qgis.core import QgsProject,QgsRasterLayer,QgsPalettedRasterRenderer
        from qgis.PyQt.QtGui import QColor
        for filename,palette in outputs:
            layer=QgsRasterLayer(str(filename),filename.stem)
            if layer.isValid():
                layer.setRenderer(QgsPalettedRasterRenderer(layer.dataProvider(),1,[QgsPalettedRasterRenderer.Class(i,QColor(c),t) for i,c,t in palette]))
                QgsProject.instance().addMapLayer(layer)
                layer.saveNamedStyle(str(filename.with_suffix('.qml')))
    except ImportError:
        pass
    print('\nOUTPUT FOLDER:',out)
    print('STRESS TEST COMPLETE - review failed checks before expansion')
    return report


if __name__ == '__main__':
    main()
