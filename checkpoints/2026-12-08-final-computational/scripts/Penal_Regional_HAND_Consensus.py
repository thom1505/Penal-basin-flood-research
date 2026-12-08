"""Three-threshold HAND consensus and reproducibility audit. QGIS Python editor.
Uses raw HAND, never the negative-clamped display layer. No hydraulic inference.
"""
from pathlib import Path
from datetime import datetime
import csv, hashlib, json, math
import numpy as np

THRESHOLDS = (100, 500, 1000)
LEVELS = (0.5, 1, 2, 3, 5)
LABELS = {0:'None low', 1:'One low', 2:'Two low', 3:'All three low', 4:'Negative in any', 255:'Outside basin'}
COLORS = ['#e8e6df','#f0c66c','#65a9b3','#145e77','#ae548b']

def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
    return h.hexdigest()

def classify(h, basin, level):
    assert h.shape == (3,)+basin.shape
    assert np.isfinite(h[:,basin]).all()
    negative = basin & (h<0).any(axis=0)
    votes = ((h>=0)&(h<=level)).sum(axis=0)
    out = np.full(basin.shape,255,np.uint8)
    out[basin] = votes[basin]
    out[negative] = 4
    return out

def self_test():
    a=np.array([[0,3,1,1,-1,0],[0,3,3,1,1,0],[0,3,3,3,1,0]],dtype=float)
    b=np.array([1,1,1,1,1,0],bool)
    assert classify(a,b,2).tolist()==[3,0,1,2,4,255]

def main():
    from osgeo import gdal,osr
    from qgis.core import QgsRasterLayer,QgsProject
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.colors import ListedColormap,BoundaryNorm
    from matplotlib.patches import Patch
    gdal.UseExceptions(); self_test()
    base=Path.home()/'Downloads'
    src=base/'Penal_Regional_HAND'/'20261208_095707_426716'
    control=base/'Penal_V6B_Channel_Sensitivity'/'20261208_095003_124059'/'V6B00'
    old=json.loads((src/'Regional_HAND_Report.json').read_text(encoding='utf-8-sig'))
    assert old['baseline']=='V6B00' and old['regional_cells']==447210
    for name,sha in old['output_sha256'].items():
        assert digest(src/name)==sha, f'Previous output hash mismatch: {name}'
    print('PASS: Previous HAND output hashes reproduced',flush=True)
    template=gdal.Open(str(src/'Regional_HAND_100_Raw.tif'))
    gt=template.GetGeoTransform(); proj=template.GetProjection()
    ny,nx=template.RasterYSize,template.RasterXSize
    assert (ny,nx)==(1026,1557) and (gt[1],gt[2],gt[4],gt[5])==(30.,0.,0.,-30.)
    area=abs(gt[1]*gt[5])/1e6
    expected=osr.SpatialReference(); expected.ImportFromEPSG(32620)
    expected.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    def read(p):
        ds=gdal.Open(str(p)); assert ds is not None,str(p)
        s=osr.SpatialReference(wkt=ds.GetProjection()); s.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
        assert s.IsSame(expected),f'CRS mismatch {p}'
        t=ds.GetGeoTransform(); assert (ds.RasterYSize,ds.RasterXSize)==(ny,nx)
        assert math.hypot(t[0]-gt[0],t[3]-gt[3])<=.001,f'Origin mismatch {p}'
        assert np.allclose([t[i] for i in (1,2,4,5)],[gt[i] for i in (1,2,4,5)],rtol=0,atol=1e-10)
        b=ds.GetRasterBand(1); a=b.ReadAsArray(); v=np.isfinite(a); nd=b.GetNoDataValue()
        if nd is not None: v &= a!=nd
        return a,v
    regions={}; inputs={}
    for name,count in [('Regional',447210),('Debe',24079),('Penal',2403)]:
        p=control/f'{name}_Catchment.tif'; inputs[name]=digest(p)
        assert inputs[name]==old['input_sha256'][name],f'Control mask hash mismatch {name}'
        a,v=read(p); assert np.isin(a[v],[0,1]).all()
        regions[name]=(a==1)&v; assert regions[name].sum()==count
    basin=regions['Regional']; assert not (regions['Debe']&regions['Penal']).any()
    assert not ((regions['Debe']|regions['Penal'])&~basin).any()
    regions['Other_regional']=basin&~(regions['Debe']|regions['Penal'])
    h=[]; previous={(s['region'],s['threshold_cells']):s for s in old['statistics']}
    for t in THRESHOLDS:
        p=src/f'Regional_HAND_{t}_Raw.tif'; inputs[p.name]=digest(p)
        a,v=read(p); assert np.array_equal(v,basin),f'Raw HAND coverage {t}'
        f,fv=read(src/f'Regional_HAND_{t}_NegativeFlag.tif'); assert np.array_equal(fv,basin)
        assert np.array_equal(f[basin],(a[basin]<0).astype(np.uint8)),f'Negative flag mismatch {t}'
        h.append(a)
        for name,m in regions.items():
            x=a[m]; s=previous[name,t]
            assert int((x<0).sum())==s['negative_cells'],f'Negative count mismatch {name} {t}'
            for lev in LEVELS:
                assert int(((x>=0)&(x<=lev)).sum())==s[f'nonnegative_le_{lev:g}m_cells'],f'Low HAND mismatch {name} {t} {lev}'
    h=np.stack(h)
    for s in old['sensitivity']:
        m=regions[s['region']]; a,b=[h[THRESHOLDS.index(s[k])][m] for k in ['threshold_1','threshold_2']]
        valid=(a>=0)&(b>=0); aa=a<=2; bb=b<=2
        counts={'neither_low':valid&~aa&~bb,'both_low':valid&aa&bb,'only_first_low':valid&aa&~bb,'only_second_low':valid&~aa&bb,'negative_either':~valid}
        for k,v in counts.items(): assert int(v.sum())==s[k],f'Pairwise mismatch {s["region"]} {k}'
    print('PASS: All reported low-HAND, negative and pairwise class counts reproduced',flush=True)
    out=base/'Penal_HAND_Consensus'/datetime.now().strftime('%Y%m%d_%H%M%S_%f'); out.mkdir(parents=True)
    maps=out/'maps'; maps.mkdir(); results=[]; files=[]; classes={}
    def write(name,a):
        p=out/name; ds=gdal.GetDriverByName('GTiff').Create(str(p),nx,ny,1,gdal.GDT_Byte,options=['COMPRESS=LZW','TILED=YES']); ds.SetGeoTransform(gt); ds.SetProjection(proj)
        b=ds.GetRasterBand(1); b.SetNoDataValue(255); b.WriteArray(a); b.FlushCache(); b=None; ds=None
        check,v=read(p); assert np.array_equal(check,a) and np.array_equal(v,basin)
        files.append(p); return p
    for lev in LEVELS:
        c=classify(h,basin,lev); classes[lev]=c
        write(f'HAND_Consensus_{lev:g}m.tif',c)
        for name,m in regions.items():
            n=np.bincount(c[m],minlength=5); assert len(n)==5 and n.sum()==m.sum()
            for k in range(5):
                results.append(dict(region=name,level_m=lev,classification=k,label=LABELS[k],cells=int(n[k]),area_km2=float(n[k]*area),pct_total=float(100*n[k]/m.sum())))
    # Consensus set must be nested as the screening height increases.
    for a,b in zip(LEVELS,LEVELS[1:]): assert not ((classes[a]==3)&(classes[b]!=3)).any()
    for lev in LEVELS:
        assert np.array_equal(classes[lev]==4,classes[2]==4)
    # Three-way intersection cannot exceed any pairwise intersection.
    total3=int((classes[2]==3).sum())
    assert total3<=min(s['both_low'] for s in old['sensitivity'] if s['region']=='Regional')
    # Two pairwise sets sharing the same low set imply a lower bound.
    regional_pairs=[s['both_low'] for s in old['sensitivity'] if s['region']=='Regional']
    lower=max(0, max(regional_pairs[0]+regional_pairs[2]-previous['Regional',100]['nonnegative_le_2m_cells'],regional_pairs[0]+regional_pairs[1]-previous['Regional',500]['nonnegative_le_2m_cells'],regional_pairs[1]+regional_pairs[2]-previous['Regional',1000]['nonnegative_le_2m_cells']))
    assert lower<=total3
    csvpath=out/'HAND_Consensus_Statistics.csv'
    with csvpath.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(results[0])); w.writeheader(); w.writerows(results)
    files.append(csvpath)
    # Use projected coordinates in km; crop to basin plus 1 km margin.
    rr,cc=np.where(basin); r0=max(0,int(rr.min())-34); r1=min(ny,int(rr.max())+35); c0=max(0,int(cc.min())-34); c1=min(nx,int(cc.max())+35)
    extent=[(gt[0]+30*c0)/1000,(gt[0]+30*c1)/1000,(gt[3]-30*r1)/1000,(gt[3]-30*r0)/1000]
    cut=np.s_[r0:r1,c0:c1]
    def figure(name,size):
        fig=Figure(figsize=size,facecolor='white'); FigureCanvasAgg(fig); return fig,maps/name
    def save(fig,p):
        fig.savefig(p,dpi=300,bbox_inches='tight',facecolor='white'); files.append(p)
    def map_axis(ax,a,cmap,norm=None):
        im=ax.imshow(a[cut],extent=extent,origin='upper',interpolation='nearest',cmap=cmap,norm=norm)
        ax.set_aspect('equal'); ax.set_xlabel('Easting (km)'); ax.set_ylabel('Northing (km)'); ax.tick_params(labelsize=7)
        return im
    foot='V6B00 • Copernicus GLO-30 DSM • EPSG:32620 • terrain screening only; not flood depth or probability'
    fig,p=figure('18_Regional_HAND_Thresholds.png',(13,6.4))
    for i,t in enumerate(THRESHOLDS):
        ax=fig.add_subplot(1,3,i+1); a=np.ma.masked_where(~basin|(h[i]<0),h[i]); im=map_axis(ax,a,'viridis_r',BoundaryNorm([0,.5,1,2,3,5,10,20,200],256)); ax.set_title(f'HAND {t} ({t*area:g} km²)')
        neg=np.ma.masked_where(~(basin&(h[i]<0)),np.ones(basin.shape)); map_axis(ax,neg,ListedColormap([COLORS[4]]))
        ax.set_title(f'HAND {t} ({t*area:g} km²)',fontsize=11)
    fig.subplots_adjust(bottom=.18,top=.86,wspace=.24,right=.90); cb=fig.colorbar(im,ax=fig.axes,shrink=.65,pad=.02,ticks=[0,.5,1,2,3,5,10,20,200]); cb.set_label('Raw HAND (m; last bin 20–200)')
    fig.suptitle('Regional HAND: drainage initiation sensitivity',fontsize=16); fig.text(.5,.08,'Purple: negative HAND (flagged separately)',ha='center',fontsize=9); fig.text(.5,.035,foot,ha='center',fontsize=8); save(fig,p)
    fig,p=figure('19_Regional_HAND_Consensus_2m.png',(10,8))
    ax=fig.add_subplot(111); c=classes[2]; map_axis(ax,np.ma.masked_equal(c,255),ListedColormap(COLORS),BoundaryNorm(np.arange(-.5,5.5),5)); ax.set_title('Three-threshold agreement: HAND 0–2 m',fontsize=15)
    n=np.bincount(c[basin],minlength=5); ax.legend(handles=[Patch(facecolor=COLORS[k],label=f'{LABELS[k]}: {n[k]*area:.2f} km²') for k in range(5)],loc='upper left',bbox_to_anchor=(1.02,1),frameon=False,fontsize=9)
    fig.text(.5,.035,foot,ha='center',fontsize=8); save(fig,p)
    fig,p=figure('20_Regional_HAND_Consensus_Sensitivity.png',(9,5.8)); ax=fig.add_subplot(111)
    for k,label in [(3,'All three low'),(2,'Exactly two low'),(1,'Exactly one low'),(4,'Negative in any')]:
        y=[next(r['area_km2'] for r in results if r['region']=='Regional' and r['level_m']==lev and r['classification']==k) for lev in LEVELS]; ax.plot(LEVELS,y,marker='o',label=label,color=COLORS[k])
    ax.set_xlabel('HAND screening height (m)'); ax.set_ylabel('Area (km²)'); ax.grid(alpha=.25); ax.legend(frameon=False); ax.set_title('Regional HAND: three-threshold sensitivity'); fig.subplots_adjust(bottom=.19); fig.text(.5,.035,foot,ha='center',fontsize=8); save(fig,p)
    report=dict(baseline='V6B00',source_run=src.name,regional_cells=int(basin.sum()),thresholds_cells=list(THRESHOLDS),screening_levels_m=list(LEVELS),class_legend=LABELS,negative_policy='Any negative raw HAND takes precedence over all low-height votes',three_way_2m_bounds_cells=[int(lower),int(min(regional_pairs))],three_way_2m_cells=total3,three_way_2m_area_km2=total3*area,three_way_2m_pct_total=100*total3/int(basin.sum()),previous_output_hashes_verified=True,prior_class_counts_reproduced=True,monotonic_consensus_verified=True,statistics=results,input_sha256=inputs,output_sha256={p.relative_to(out).as_posix():digest(p) for p in files},physical_validation_completed=False,flood_depth_estimated=False)
    (out/'HAND_Consensus_Report.json').write_text(json.dumps(report,indent=2,allow_nan=False),encoding='utf-8')
    layer=QgsRasterLayer(str(out/'HAND_Consensus_2m.tif'),'Regional HAND three-threshold consensus (2 m)')
    if layer.isValid(): QgsProject.instance().addMapLayer(layer)
    print('REGIONAL 2M CONSENSUS',json.dumps([r for r in results if r['region']=='Regional' and r['level_m']==2],indent=2))
    print('ALL THREE LOW:',total3,'cells;',total3*area,'km2')
    print('OUTPUT FOLDER:',out)
    print('HAND CONSENSUS AND REPRODUCIBILITY AUDIT COMPLETE — TERRAIN SCREENING ONLY')

if __name__=='__main__': main()
