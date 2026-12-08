"""Diagnose first SWOT granule; no changes to terrain or quality acceptance."""
from pathlib import Path
from collections import Counter
import csv, json, math, re
from datetime import datetime
import numpy as np
from osgeo import gdal, osr

gdal.UseExceptions()
D = Path.home() / 'Downloads'
A = D / 'Penal_SWOT_Observation_Audit' / '20261208_085223_632434'

def numeric(row, key):
    try: return float(row[key])
    except (KeyError, ValueError, TypeError): return float('nan')

def metadata_value(meta, variable, attribute):
    # Prefer the exact variable's metadata; never borrow flags from other variables.
    for scope in ('band','dataset'):
        for k,v in meta[variable].get(scope,{}).items():
            if k.lower() in (attribute.lower(), (variable+'#'+attribute).lower()):
                return v
    return None

def parse_numbers(v):
    if v is None: return []
    tokens = re.findall(r'[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?',str(v))
    return [int(float(t)) for t in tokens]

def definitions(meta, variable):
    masks=parse_numbers(metadata_value(meta,variable,'flag_masks'))
    meanings=str(metadata_value(meta,variable,'flag_meanings') or '').split()
    return list(zip(masks,meanings)) if len(masks)==len(meanings) and masks and all(0<m<2**32 for m in masks) else []

def stats(values):
    a=np.array(values,dtype=float); a=a[np.isfinite(a)]
    return {'count':int(a.size), 'min':float(a.min()),'median':float(np.median(a)), 'max':float(a.max())} if a.size else {'count':0}

def main():
    report=json.loads((A/'SWOT_observation_audit.json').read_text(encoding='utf-8'))
    meta=json.loads((A/'SWOT_variable_metadata.json').read_text(encoding='utf-8'))
    with (A/'SWOT_native_observations.csv').open(newline='',encoding='utf-8-sig') as f: rows=list(csv.DictReader(f))
    flags=definitions(meta,'wse_qual_bitwise')
    result={'source_audit':str(A),'source_dataset':report['dataset'],'flag_definitions_from_file':flags,'regions':{},'acceptance_changed':False,'physical_validation_completed':False}
    groups={'domain':lambda r:True,'non_ocean':lambda r:numeric(r,'wbm_center') in (0,2,3),'regional':lambda r:numeric(r,'V5_partition_center') in (1,2,3) and numeric(r,'wbm_center') in (0,2,3),'route_120m':lambda r:numeric(r,'wbm_center') in (0,2,3) and numeric(r,'route_distance_m')<=120}
    for name,select in groups.items():
        group=[r for r in rows if select(r) and math.isfinite(numeric(r,'wse'))]
        counts=Counter(int(numeric(r,'wse_qual')) for r in group if numeric(r,'wse_qual') in (0,1,2,3))
        section={'finite_wse':len(group),'quality_counts':dict(counts),'by_quality':{}}
        for q in (0,1,2,3):
            subset=[r for r in group if numeric(r,'wse_qual')==q]
            raw=[int(numeric(r,'wse_qual_bitwise')) for r in subset if math.isfinite(numeric(r,'wse_qual_bitwise')) and 0<=numeric(r,'wse_qual_bitwise')<2**32]
            freq=Counter(raw)
            section['by_quality'][str(q)]={'count':len(subset),'wse_m':stats([numeric(r,'wse') for r in subset]),'uncertainty_m':stats([numeric(r,'wse_uncert') for r in subset]),'water_fraction':stats([numeric(r,'water_frac') for r in subset]),'contributing_pixels':stats([numeric(r,'n_wse_pix') for r in subset]),'bitwise_top_combinations':[{ 'value':v,'hex':hex(v),'count':c} for v,c in freq.most_common(12)],'decoded_flag_counts':{meaning:sum(c for v,c in freq.items() if v&mask) for mask,meaning in flags},'positive_water_area_and_uncertainty_at_most_0_5m':sum(math.isfinite(numeric(r,'wse_uncert')) and 0<=numeric(r,'wse_uncert')<=.5 and numeric(r,'water_area')>0 and numeric(r,'n_wse_pix')>0 for r in subset)}
        result['regions'][name]=section
    # Independent native grid coordinate consistency check, where GDAL exposes an affine CRS.
    nc=D/report['dataset']; root=gdal.Open(str(nc)); subs={n.rsplit(':',1)[-1]:n for n,_ in root.GetSubDatasets()}
    ds=gdal.Open(subs['wse']); band=ds.GetRasterBand(1)
    gt=ds.GetGeoTransform(can_return_null=True); crs=ds.GetProjection()
    result['native_grid']={'shape':[ds.RasterYSize,ds.RasterXSize],'geotransform':gt,'projection':crs,'nodata':band.GetNoDataValue(),'scale':band.GetScale(),'offset':band.GetOffset(),'unique_csv_row_col':len({(r['native_row'],r['native_col']) for r in rows}),'csv_rows':len(rows)}
    # Re-read raw WSE and quality values on a deterministic sample, checking the prior CSV.
    sample=rows[::max(1,len(rows)//200)][:200]
    qds=gdal.Open(subs['wse_qual']); qa=qds.GetRasterBand(1).ReadAsArray(); wa=band.ReadAsArray()
    scale=band.GetScale(); offset=band.GetOffset(); scale=1 if scale is None else scale; offset=0 if offset is None else offset
    mismatches={'quality':0,'wse':0}; differences=[]
    tx=None
    if gt is not None and crs:
        src=osr.SpatialReference(); src.ImportFromWkt(crs); src.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
        dst=osr.SpatialReference(); dst.ImportFromEPSG(32620); dst.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
        tx=osr.CoordinateTransformation(src,dst)
    for r in sample:
        i,j=int(r['native_row']),int(r['native_col']); q=numeric(r,'wse_qual'); w=numeric(r,'wse')
        if math.isfinite(q) and q!=float(qa[i,j]): mismatches['quality']+=1
        if math.isfinite(w) and not math.isclose(w,float(wa[i,j])*scale+offset,rel_tol=1e-7,abs_tol=1e-6): mismatches['wse']+=1
        if tx is not None:
            x,y=gdal.ApplyGeoTransform(gt,j+.5,i+.5); x,y,_=tx.TransformPoint(x,y)
            differences.append(math.hypot(x-numeric(r,'easting'),y-numeric(r,'northing')))
    result['native_grid']['sample_count']=len(sample); result['native_grid']['raw_value_mismatches']=mismatches
    result['native_grid']['affine_vs_csv_position_distance_m']=stats(differences)
    result['metadata_flag_attributes']={v:{a:metadata_value(meta,v,a) for a in ('flag_masks','flag_meanings','flag_values','valid_min','valid_max','_FillValue')} for v in ('wse_qual','wse_qual_bitwise','water_area_qual')}
    out=D/'Penal_SWOT_Quality_Diagnostic'/datetime.now().strftime('%Y%m%d_%H%M%S_%f'); out.mkdir(parents=True)
    (out/'quality_diagnostic.json').write_text(json.dumps(result,indent=2,allow_nan=False),encoding='utf-8')
    print(json.dumps(result,indent=2,allow_nan=False)); print('OUTPUT FOLDER:',out); print('SWOT QUALITY DIAGNOSTIC COMPLETE — NO CHANGE TO ACCEPTANCE')

if __name__=='__main__': main()
