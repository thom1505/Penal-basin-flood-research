"""Reproduce the HAND 100/500 and sensitivity results from existing V2 inputs.
Run in QGIS Python console (GDAL and NumPy). Does not modify originals.
This verifies the HAND algorithm, not the original GRASS D8 preprocessing.
"""
from pathlib import Path
from collections import deque
from osgeo import gdal
import numpy as np

gdal.UseExceptions()
D=Path.home()/'Downloads'
O=D/'Penal_HAND_Reproduced'; O.mkdir(exist_ok=True)

def read(name):
    ds=gdal.Open(str(D/name)); b=ds.GetRasterBand(1); a=b.ReadAsArray()
    return ds,a,(b.GetMaskBand().ReadAsArray()!=0)&np.isfinite(a)
base,dem,v=read('Penal_Expanded_V2_DEM_UTM20N.tif'); gt=base.GetGeoTransform()
def aligned(name):
    ds,a,v=read(name)
    assert a.shape==dem.shape and np.allclose(ds.GetGeoTransform(),gt,rtol=0,atol=.001),name
    return a,v
flow,vf=aligned('Penal_Expanded_V2_Direction_D8_Unweighted.tif')
acc,va=aligned('Penal_Expanded_V2_FlowAcc_D8_Unweighted.tif')
b4,v4=aligned('Penal_Catchment_D8_Trial04.tif'); b5,v5=aligned('Penal_Catchment_D8_Trial05.tif')
a=v4&(b4==1); b=v5&(b5==1); domain=a|b
assert (a.sum(),b.sum(),(a&b).sum())==(24079,2403,0)
assert np.all(v[domain]&vf[domain]&va[domain]&(acc[domain]>0))
h,w=dem.shape
moves={1:(-1,1),2:(-1,0),3:(-1,-1),4:(0,-1),5:(1,-1),6:(1,0),7:(1,1),8:(0,1)}
def write(name,arr,nodata,typ):
    p=O/name
    if p.exists(): raise FileExistsError(p)
    ds=gdal.GetDriverByName('GTiff').Create(str(p),w,h,1,typ,options=['COMPRESS=LZW']); ds.SetGeoTransform(gt); ds.SetProjection(base.GetProjection())
    band=ds.GetRasterBand(1); band.SetNoDataValue(nodata); band.WriteArray(arr); band.FlushCache(); band=None; ds=None

def compare(name,arr,valid,tol):
    saved,mask=aligned(name)
    assert np.array_equal(mask,valid),name+' mask'
    assert np.allclose(saved[valid],arr[valid],rtol=0,atol=tol),name+' values'
    print('Reproduced:',name)

raws=[]
for threshold,expected in [(100,(1710,487)),(500,(939,469))]:
    stream=domain&(acc>=threshold)
    ref=np.full(dem.shape,np.nan,np.float64); ref[stream]=dem[stream]
    q=deque(zip(*np.where(stream)))
    while q:
        r,c=q.popleft()
        for code,(dr,dc) in moves.items():
            rr,cc=r-dr,c-dc
            if 0<=rr<h and 0<=cc<w and domain[rr,cc] and flow[rr,cc]==code and not np.isfinite(ref[rr,cc]):
                ref[rr,cc]=ref[r,c]; q.append((rr,cc))
    assert np.all(np.isfinite(ref[domain]))
    raw=np.full(dem.shape,-9999,np.float32); raw[domain]=dem[domain]-ref[domain]
    assert (stream.sum(),(domain&(raw<0)).sum())==expected
    clipped=raw.copy(); clipped[domain&(raw<0)]=0
    compare(f'Penal_Debe_HAND_{threshold}_Raw.tif',raw,domain,1e-5)
    compare(f'Penal_Debe_HAND_{threshold}.tif',clipped,domain,1e-5)
    write(f'HAND_{threshold}_Raw.tif',raw,-9999,gdal.GDT_Float32)
    write(f'HAND_{threshold}.tif',clipped,-9999,gdal.GDT_Float32)
    raws.append(raw)
x,y=raws; flag=domain&((x<0)|(y<0)); valid=domain&~flag
c=np.full(dem.shape,255,np.uint8); c[valid]=0; c[valid&(x<=2)&(y<=2)]=1; c[valid&(x<=2)&(y>2)]=2; c[valid&(x>2)&(y<=2)]=3; c[flag]=4
assert [(c==i).sum() for i in range(5)]==[17117,7354,1399,29,583]
d=np.full(dem.shape,-9999,np.float32); d[valid]=y[valid]-x[valid]
compare('Penal_Debe_HAND_Sensitivity_2m.tif',c,domain,0)
compare('Penal_Debe_HAND_Difference_500_100.tif',d,valid,1e-4)
write('HAND_Sensitivity_2m.tif',c,255,gdal.GDT_Byte); write('HAND_Difference_500_100.tif',d,-9999,gdal.GDT_Float32)
print('HAND REPRODUCTION PASSED: all six existing rasters matched. Output:',O)
