"""Figures 15–17 from the audited SWOT 069F granule. Run in QGIS Python.
No terrain modification, datum conversion, calibration or interpolation.
"""
from pathlib import Path
from datetime import datetime
import csv, json, hashlib, math
import numpy as np
from osgeo import gdal
from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle
from matplotlib.ticker import FuncFormatter

D=Path.home()/'Downloads'
V=D/'Penal_V5_Convergence'/'20261207_223242_732889'
A=D/'Penal_SWOT_Observation_Audit'/'20261208_090319_903457'
P=D/'Penal_SWOT_Corridor_Profile'/'20261208_090552_704390'
MOVES={1:(-1,1),2:(-1,0),3:(-1,-1),4:(0,-1),5:(1,-1),6:(1,0),7:(1,1),8:(0,1)}

def check(ok,msg):
    if not ok: raise RuntimeError(msg)

def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()

def load(p):return json.loads(p.read_text(encoding='utf-8'))
def csvrows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))

def main():
    gdal.UseExceptions()
    report=load(P/'SWOT_corridor_summary.json'); audit=load(A/'SWOT_observation_audit.json')
    check(report['dataset']==audit['dataset'] and '_003_242_069F_' in report['dataset'],'Wrong granule')
    paths={'wbm':D/'Penal_V5_Water_Body_Mask.tif','dem':V/'Penal_Expanded_V5_DEM_UTM20N.tif','direction':V/'Penal_Expanded_V5_Direction_D8_Unweighted.tif','partition':V/'Trial09_Regional_Partition.tif','swot':D/report['dataset'],'audit_csv':A/'SWOT_native_observations.csv'}
    hashes={k:sha(p) for k,p in paths.items()}
    check(hashes==report['input_sha256'],'Input hash mismatch; preserve source runs')
    rows=csvrows(P/'SWOT_corridor_profile.csv')
    keys=['easting','northing','chainage_m','route_distance_m','wse_m','uncert_m','wbm_ocean_fraction','wbm_river_fraction','wbm_lake_fraction','wbm_no_water_fraction','outside_domain_fraction']
    a={k:np.array([float(r[k]) for r in rows]) for k in keys}
    strict=np.array([int(r['strict_exploratory_candidate'])==1 for r in rows]); ocean=a['wbm_ocean_fraction']>1e-8; river=a['wbm_river_fraction']>0
    check(len(rows)==29 and strict.sum()==11 and ocean.sum()==2 and river.sum()==15,'Corridor count mismatch')
    check(sum(int(r['nominal_water_area']) for r in rows)==0,'Joint quality mismatch')
    check(len({(r['native_row'],r['native_col']) for r in rows})==29,'Duplicate observations')
    check(all(np.isfinite(v).all() for v in a.values()),'Nonfinite profile data')
    check(np.all(a['uncert_m']>=0) and np.all(a['route_distance_m']<=120.01),'Unexpected uncertainty or distance')
    check(np.array_equal(strict,(~ocean)&(a['outside_domain_fraction']<1e-8)&river&(a['uncert_m']<=.25)),'Strict filter mismatch')
    check(np.allclose(sum(a[k] for k in keys if k.endswith('_fraction')),1,atol=1e-7),'Footprint fractions do not sum to one')
    ref=gdal.Open(str(paths['dem'])); gt=ref.GetGeoTransform(); h,w=ref.RasterYSize,ref.RasterXSize
    def read(k):
        ds=gdal.Open(str(paths[k])); check((ds.RasterYSize,ds.RasterXSize)==(h,w) and np.allclose(ds.GetGeoTransform(),gt,rtol=0,atol=.001),'Grid mismatch '+k);return ds.ReadAsArray()
    mask=read('wbm'); direction=read('direction'); part=read('partition'); basin=np.isin(part,[1,2,3])
    check(basin.sum()==447210 and (mask==1).sum()==320417,'Baseline mismatch')
    col,row=gdal.ApplyGeoTransform(gdal.InvGeoTransform(gt),665043.2329,1128448.2913);r,c=math.floor(row),math.floor(col); route=[];seen=set()
    while 0<=r<h and 0<=c<w and mask[r,c]!=1:
        check((r,c) not in seen,'Cycle');seen.add((r,c));route.append(gdal.ApplyGeoTransform(gt,c+.5,r+.5));dr,dc=MOVES[int(direction[r,c])];r+=dr;c+=dc
    route=np.asarray(route); length=np.linalg.norm(np.diff(route,axis=0),axis=1).sum();check(len(route)==190 and abs(length-report['route_length_m'])<.01,'Route mismatch')
    check(np.all((a['chainage_m']>=0)&(a['chainage_m']<=length+.01)),'Chainage outside route')
    obs=[r for r in csvrows(paths['audit_csv']) if int(r['nominal_wse'])==1 and int(r['wbm_center'])!=1]
    inland=np.array([[float(r['easting']),float(r['northing'])] for r in obs]); upstream=np.array([int(r['V5_partition_center']) in (1,2,3) for r in obs]);check(len(obs)==482 and upstream.sum()==116,'Regional observation count mismatch')
    out=D/'Penal_SWOT_Research_Figures'/datetime.now().strftime('%Y%m%d_%H%M%S_%f');out.mkdir(parents=True)
    extent=(gt[0],gt[0]+w*30,gt[3]-h*30,gt[3]); colors=['#f4f1e7','#b9d9ee','#70a9c9','#367eaa']; cmap=ListedColormap(colors); norm=BoundaryNorm([-.5,.5,1.5,2.5,3.5],4)
    def figure(title,subtitle):
        f=Figure(figsize=(11.7,8.3),facecolor='white');FigureCanvasAgg(f);f.suptitle(title,fontsize=19,fontweight='bold',y=.96);f.text(.5,.91,subtitle,ha='center',fontsize=10,color='#425466');return f
    def basemap(ax,zoom=False):
        ax.imshow(mask,extent=extent,origin='upper',cmap=cmap,norm=norm,interpolation='nearest')
        ax.contour(basin.astype('uint8'),levels=[.5],extent=extent,origin='upper',colors=['#606d48'],linewidths=.8)
        ax.plot(route[:,0],route[:,1],color='#203c37',lw=1.5,zorder=4)
        ax.scatter(*route[0],marker='s',c='#203c37',s=32,zorder=5);ax.scatter(*route[-1],marker='*',c='#203c37',s=85,zorder=5)
        if zoom:
            ax.set_xlim(min(route[:,0].min(),a['easting'].min())-400,max(route[:,0].max(),a['easting'].max())+400);ax.set_ylim(min(route[:,1].min(),a['northing'].min())-400,max(route[:,1].max(),a['northing'].max())+400)
        else:ax.set_xlim(extent[:2]);ax.set_ylim(extent[2:])
        ax.set_aspect('equal');ax.xaxis.set_major_formatter(FuncFormatter(lambda x,_:f'{x/1000:,.0f}'));ax.yaxis.set_major_formatter(FuncFormatter(lambda x,_:f'{x/1000:,.0f}'));ax.set_xlabel('Easting (km)');ax.set_ylabel('Northing (km)');ax.tick_params(labelsize=9);ax.text(.96,.96,'N ↑',transform=ax.transAxes,ha='right',va='top',fontsize=11)
    def finish(f,name,foot):
        f.text(.07,.035,foot,fontsize=8,color='#425466',wrap=True);f.savefig(out/name,dpi=300);print('EXPORTED:',out/name)
    f=figure('15 | SWOT observation distribution','9 September 2023 · Pass 242 / 069F · native 100 m centres · EPSG:32620');ax=f.add_axes([.10,.14,.67,.72]);basemap(ax)
    ax.scatter(inland[~upstream,0],inland[~upstream,1],s=8,c='#71839c',alpha=.8,zorder=3);ax.scatter(inland[upstream,0],inland[upstream,1],s=12,c='#a35c1d',zorder=3);ax.scatter(a['easting'][strict],a['northing'][strict],s=28,c='#15805a',edgecolors='white',linewidth=.5,zorder=6)
    handles=[Patch(color=colors[1],label='WBM ocean'),Line2D([0],[0],color='#606d48',label='V5 upstream boundary'),Line2D([0],[0],color='#203c37',label='V6-A route'),Line2D([0],[0],marker='o',color='none',markerfacecolor='#71839c',label='366 outside upstream'),Line2D([0],[0],marker='o',color='none',markerfacecolor='#a35c1d',label='116 upstream'),Line2D([0],[0],marker='o',color='none',markerfacecolor='#15805a',label='11 strict corridor candidates')]
    ax.legend(handles=handles,loc='upper left',bbox_to_anchor=(1.01,1),fontsize=9,frameon=False);finish(f,'15_SWOT_Observation_Distribution.png','Source: NASA SWOT Raster D; Copernicus WBM; V5/V6-A research. 482 non-ocean nominal WSE centres. Candidate locations are not validated channel observations.')
    f=figure('16 | Longitudinal water surface elevation','29 nominal WSE candidates · 11 pass additional footprint screening · no datum conversion');ax=f.add_axes([.11,.16,.84,.68]);order=np.argsort(a['chainage_m']);
    for sel,color,label,marker in [(~strict,'#7b8794','Other nominal WSE (18)','o'),(strict,'#187d60','Strict exploratory (11)','s')]:
        ax.errorbar(a['chainage_m'][sel]/1000,a['wse_m'][sel],yerr=a['uncert_m'][sel],fmt=marker,ls='none',markersize=5,color=color,ecolor=color,capsize=2,alpha=.85,label=label)
    ax.set_xlim(0,length/1000);ax.set_xlabel('Nearest-route chainage from regional junction (km)');ax.set_ylabel('Product water surface elevation (m)');ax.grid(alpha=.23);ax.legend(loc='best',frameon=False);finish(f,'16_SWOT_Longitudinal_WSE_Profile.png','Error bars: ± reported WSE uncertainty, not confidence intervals. No fitted water-surface slope; chainage is a nearest-route projection. WSE is not flood depth.')
    f=figure('17 | Coastal and river footprint screening','Native 100 m grid squares · static Copernicus WBM · no joint nominal water-area observations');ax=f.add_axes([.10,.15,.67,.70]);basemap(ax,True)
    for i in range(len(rows)):
        col='#c34338' if ocean[i] else '#16815d' if strict[i] else '#c08b32';ax.add_patch(Rectangle((a['easting'][i]-50,a['northing'][i]-50),100,100,edgecolor=col,facecolor='none',lw=1.6,zorder=6))
    handles=[Patch(color=colors[1],label='WBM ocean'),Patch(color=colors[3],label='WBM river'),Line2D([0],[0],color='#203c37',label='V6-A route'),Patch(facecolor='none',edgecolor='#16815d',label='Strict candidates (11)'),Patch(facecolor='none',edgecolor='#c34338',label='Ocean overlap (2)'),Patch(facecolor='none',edgecolor='#c08b32',label='Other candidates (16)')];ax.legend(handles=handles,loc='upper left',bbox_to_anchor=(1.01,1),frameon=False,fontsize=9);finish(f,'17_SWOT_Footprint_Screening.png','Footprint overlap measures static 30 m WBM class area, not the actual radar footprint or contemporaneous inundation. No independent physical validation.')
    files=sorted(out.glob('*.png'));check(len(files)==3,'Expected three figures');(out/'figure_manifest.json').write_text(json.dumps({'dataset':report['dataset'],'source_hashes':hashes,'profile_csv_sha256':sha(P/'SWOT_corridor_profile.csv'),'figures':{p.name:sha(p) for p in files},'strict_candidates':11,'physical_validation_completed':False,'vertical_datum_reconciled':False,'assimilation_performed':False},indent=2),encoding='utf-8')
    print('OUTPUT FOLDER:',out);print('SWOT RESEARCH FIGURES COMPLETE — SCREENING ONLY')

if __name__=='__main__':main()
