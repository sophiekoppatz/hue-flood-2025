"""Reproducible threshold/change screening of newly inundated open surfaces."""
from common import ROOT,gdal,ogr,osr,srs
import numpy as np
from scipy.ndimage import uniform_filter,label
import json,csv,argparse,warnings
from datetime import datetime,timedelta

grid=json.loads((ROOT/'data/processed/grid.json').read_text())
manifest=json.loads((ROOT/'data/catalogues/selected_acquisitions.json').read_text())
OUT=ROOT/'outputs';WORK=ROOT/'data/processed';NODATA=-32768

def read(path):
    ds=gdal.Open(str(path));arr=ds.ReadAsArray();ds=None;return arr

def write(path,arr,nodata=NODATA,description='',dtype=None):
    path=__import__('pathlib').Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    if dtype is None:dtype=gdal.GDT_Byte if arr.dtype==np.uint8 else gdal.GDT_Int16 if arr.dtype==np.int16 else gdal.GDT_Float32
    ds=gdal.GetDriverByName('GTiff').Create(str(path),grid['width'],grid['height'],1,dtype,
        options=['TILED=YES','COMPRESS=DEFLATE','NUM_THREADS=2','BIGTIFF=IF_SAFER'])
    ds.SetGeoTransform(grid['transform']);ds.SetProjection(srs(32648).ExportToWkt())
    b=ds.GetRasterBand(1);b.SetNoDataValue(float(nodata));b.SetDescription(description);b.WriteArray(arr)
    if path.name.endswith('_classes.tif') or path.name=='observed_inundation_union.tif':
        palette=gdal.ColorTable()
        if path.name.endswith('_classes.tif'):
            colors=[(255,255,255,0),(246,247,242,255),(0,129,138,255),(119,177,213,255),(182,188,185,255),(189,158,198,255),(229,194,149,255)]
            categories=['Outside study area','Evaluated: no detection','Inundation detected','Historical or baseline water','Steep terrain','Insufficient baseline/ancillary','No event observation']
        else:
            colors=[(255,255,255,0),(246,247,242,255),(0,129,138,255),(182,188,185,255)]
            categories=['Outside study area','Ever evaluated: no detection','Detected at least once','Never eligible']
        for code,color in enumerate(colors):palette.SetColorEntry(code,color)
        b.SetRasterColorTable(palette);b.SetRasterColorInterpretation(gdal.GCI_PaletteIndex);b.SetCategoryNames(categories)
    ds.SetMetadata({'METHOD':'Sentinel-1 RTC open-surface inundation screening; see analysis_report.md','GRID':'20m, UTM48N'})
    ds=None

def db_path(key,pol):return WORK/'backscatter_db'/f'{key}_{pol}_db100.tif'

def make_db(record,pol):
    out=db_path(record['key'],pol)
    if out.exists():return
    power=read(WORK/'sentinel1'/f"{record['key']}_{pol}_gamma0_20m.tif")
    valid=np.isfinite(power)&(power>0)
    weight=uniform_filter(valid.astype('float32'),size=3,mode='constant')
    power[~valid]=0
    mean=uniform_filter(power,size=3,mode='constant')/np.maximum(weight,1e-6)
    good=valid&(weight>=.999)
    result=np.full(power.shape,NODATA,dtype='int16')
    result[good]=np.round(1000*np.log10(np.maximum(mean[good],1e-10))).astype('int16')
    write(out,result,description='gamma0 dB x100; 3x3 mean in power, complete neighbourhood required')
    print('Filtered',record['key'],pol,flush=True)

def db(key,pol):
    arr=read(db_path(key,pol)).astype('float32');arr[arr==NODATA]=np.nan;arr/=100;return arr

def clean(mask):
    labels,n=label(mask,structure=np.ones((3,3),dtype='uint8'))
    sizes=np.bincount(labels.ravel());keep=sizes>=9;keep[0]=False
    return keep[labels]

def build_baseline(platform,orbit):
    prefix=f'{platform}_r{orbit}';path=WORK/'baselines'/f'{prefix}_vv.tif'
    if all((WORK/'baselines'/f'{prefix}_{p}.tif').exists() for p in ('vv','vh','vv_mad','vh_mad','count','water')):return
    records=[r for r in manifest if r['role']=='baseline' and r['platform']==platform and r['relative_orbit']==orbit]
    stacks={}
    for pol in ('vv','vh'):
        stack=np.stack([db(r['key'],pol) for r in records])
        with warnings.catch_warnings():
            warnings.simplefilter('ignore',RuntimeWarning)
            med=np.nanmedian(stack,axis=0)
            mad=np.nanmedian(np.abs(stack-med),axis=0)
        write(WORK/'baselines'/f'{prefix}_{pol}.tif',np.nan_to_num(med,nan=-9999).astype('float32'),nodata=-9999,description='median pre-event gamma0 dB')
        write(WORK/'baselines'/f'{prefix}_{pol}_mad.tif',np.nan_to_num(mad,nan=-9999).astype('float32'),nodata=-9999,description='median absolute deviation dB')
        stacks[pol]=stack
    valid=np.isfinite(stacks['vv'])&np.isfinite(stacks['vh'])
    count=valid.sum(axis=0).astype('uint8')
    dark=(stacks['vv']<-17)&(stacks['vh']<-23)&valid
    water=(count>=2)&(dark.sum(axis=0)>=np.ceil(count*2/3))
    write(WORK/'baselines'/f'{prefix}_count.tif',count,nodata=255)
    write(WORK/'baselines'/f'{prefix}_water.tif',water.astype('uint8'),nodata=255)
    print('Baseline',prefix,len(records),flush=True)

def write_csv(path,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)

def process():
    ids=read(WORK/'commune_id_20m.tif');inside=ids>0
    wc=read(WORK/'ancillary/worldcover_2021_20m.tif');slope=read(WORK/'ancillary/slope_degrees_20m.tif')
    historical_water=(wc==80)
    steep=slope>5
    ancillary_ok=np.isfinite(slope)&(slope>=0)&(wc>0)
    total=np.bincount(ids.ravel(),minlength=41)*.0004
    counts=np.zeros(ids.shape,dtype='uint8');detections=counts.copy()
    unions={v:np.zeros(ids.shape,dtype=bool) for v in ('strict','central','permissive','vv_only')}
    monthly={month:np.zeros(ids.shape,dtype=bool) for month in ('2025-10','2025-11')}
    any_eligible=np.zeros(ids.shape,dtype=bool)
    rows=[];overall=[];cache={}
    features=json.loads((WORK/'communes_wgs84.geojson').read_text(encoding='utf-8'))['features']
    names={f['properties']['commune_id']:f['properties']['commune_name'] for f in features}
    vector_areas={f['properties']['commune_id']:f['properties']['area_km2'] for f in features}
    for record in [r for r in manifest if r['role']=='event']:
        prefix=f"{record['platform']}_r{record['relative_orbit']}"
        if prefix not in cache:
            # Keep only the current baseline in memory.
            cache={prefix:{p:read(WORK/'baselines'/f'{prefix}_{p}.tif') for p in ('vv','vh','count','water')}}
        base=cache[prefix]
        vv=db(record['key'],'vv');vh=db(record['key'],'vh')
        observed=np.isfinite(vv)&np.isfinite(vh)&inside
        eligible=observed&(base['count']>=2)&(~historical_water)&(~steep)&(base['water']==0)&ancillary_ok
        drop=base['vv']-vv
        masks={
          'strict':clean(eligible&(vv<-17)&(vh<-23)&(drop>=4)),
          'central':clean(eligible&(vv<-16)&(vh<-22)&(drop>=3)),
          'permissive':clean(eligible&(vv<-15)&(vh<-21)&(drop>=2)),
          'vv_only':clean(eligible&(vv<-16)&(drop>=3))}
        # Classes: 0 outside; 1 eligible/no detection; 2 detected; 3 historical/baseline water;
        # 4 steep terrain; 5 insufficient baseline/ancillary; 6 no event observation.
        classes=np.zeros(ids.shape,dtype='uint8');classes[inside]=6
        classes[observed]=5
        classes[observed&ancillary_ok&steep]=4
        classes[observed&ancillary_ok&(historical_water|(base['water']==1))]=3
        classes[eligible]=1;classes[masks['central']]=2
        write(OUT/'rasters'/f"{record['key']}_classes.tif",classes,nodata=0,description='1 evaluated/no detection;2 inundation;3 water;4 slope;5 missing baseline/ancillary;6 missing event')
        counts+=eligible;detections+=masks['central'];any_eligible|=eligible
        monthly[record['key'][:7]]|=masks['central']
        areas={v:np.bincount(ids[m],minlength=41)*.0004 for v,m in masks.items()}
        for v in unions:unions[v]|=masks[v]
        eligible_area=np.bincount(ids[eligible],minlength=41)*.0004
        observed_area=np.bincount(ids[observed],minlength=41)*.0004
        local=(datetime.fromisoformat(record['datetime_utc'].replace('Z','+00:00'))+timedelta(hours=7)).strftime('%Y-%m-%d %H:%M')
        common={'acquisition_key':record['key'],'datetime_utc':record['datetime_utc'],'datetime_vietnam':local,'platform':record['platform'],'relative_orbit':record['relative_orbit']}
        for cid in range(1,41):
            row={**common,'commune_id':cid,'commune_name':names[cid],'commune_area_km2':vector_areas[cid],
                 'radar_observed_km2':observed_area[cid],'evaluated_km2':eligible_area[cid],
                 **{f'{v}_km2':a[cid] for v,a in areas.items()}}
            rows.append(row)
        overall.append({**common,'radar_observed_km2':observed_area[1:].sum(),'evaluated_km2':eligible_area[1:].sum(),
                        **{f'{v}_km2':a[1:].sum() for v,a in areas.items()}})
        print('Mapped',record['key'],'central km2',round(overall[-1]['central_km2'],3),flush=True)
    write_csv(OUT/'flood_by_commune_and_date.csv',rows);write_csv(OUT/'flood_timeseries.csv',overall)
    frequency=np.full(ids.shape,-9999,dtype='float32');valid=counts>0
    frequency[valid]=100*detections[valid].astype('float32')/counts[valid]
    write(OUT/'rasters/detection_frequency_pct.tif',frequency,nodata=-9999,description='Detections / eligible observations x100; not duration')
    write(OUT/'rasters/eligible_observation_count.tif',np.where(inside,counts,255).astype('uint8'),nodata=255)
    write(OUT/'rasters/detection_count.tif',np.where(inside,detections,255).astype('uint8'),nodata=255)
    union_classes=np.zeros(ids.shape,dtype='uint8');union_classes[inside]=3;union_classes[any_eligible]=1;union_classes[unions['central']]=2
    write(OUT/'rasters/observed_inundation_union.tif',union_classes,nodata=0,description='1 evaluated/no detection;2 detected on >=1 date;3 never eligible')
    for month,mask in monthly.items():
        write(OUT/'rasters'/f'{month}_detected_union.tif',np.where(inside,mask.astype('uint8'),255).astype('uint8'),nodata=255,description='1 detected at least once this month;0 not detected (includes excluded pixels)')
    summary=[]
    for cid in range(1,41):
        cr=[r for r in rows if r['commune_id']==cid];peak=max(cr,key=lambda r:r['central_km2']);m=ids==cid
        summary.append({'commune_id':cid,'commune_name':names[cid],'commune_area_km2':vector_areas[cid],
            'raster_area_km2':total[cid],'union_central_km2':np.count_nonzero(unions['central']&m)*.0004,
            'union_strict_km2':np.count_nonzero(unions['strict']&m)*.0004,
            'union_permissive_km2':np.count_nonzero(unions['permissive']&m)*.0004,
            'union_vv_only_km2':np.count_nonzero(unions['vv_only']&m)*.0004,
            'october_union_km2':np.count_nonzero(monthly['2025-10']&m)*.0004,
            'november_union_km2':np.count_nonzero(monthly['2025-11']&m)*.0004,
            'peak_observed_km2':peak['central_km2'],'peak_vietnam_datetime':peak['datetime_vietnam'],
            'ever_evaluated_km2':np.count_nonzero(any_eligible&m)*.0004,
            'historical_water_km2':np.count_nonzero(historical_water&m)*.0004,
            'steep_terrain_km2':np.count_nonzero(steep&m)*.0004,
            'detected_on_wc2021_crop_km2':np.count_nonzero(unions['central']&m&(wc==40))*.0004,
            'detected_on_wc2021_built_km2':np.count_nonzero(unions['central']&m&(wc==50))*.0004})
    write_csv(OUT/'commune_flood_summary.csv',summary)
    report={'status':'provisional remote-sensing screening; not ground-validated','grid':grid,
      'event_acquisitions':len(overall),'baseline_acquisitions':sum(r['role']=='baseline' for r in manifest),
      'largest_observed_acquisition':max(overall,key=lambda r:r['central_km2']),
      'union_areas_km2':{v:float(np.count_nonzero(m)*.0004) for v,m in unions.items()},
      'monthly_union_km2':{v:float(np.count_nonzero(m)*.0004) for v,m in monthly.items()},
      'raster_aoi_km2':float(total[1:].sum()),'ever_evaluated_km2':float(np.count_nonzero(any_eligible)*.0004),
      'historical_water_km2':float(np.count_nonzero(historical_water&inside)*.0004),
      'steep_terrain_km2':float(np.count_nonzero(steep&inside)*.0004),
      'parameters':{'baseline':'2025-08-01 through 2025-09-15, by platform and relative orbit','grid_m':20,'smoothing_power_window':3,
        'min_patch_pixels':9,'min_patch_ha':.36,'min_baseline_count':2,'max_slope_degrees':5,
        'central':{'vv_db_lt':-16,'vh_db_lt':-22,'vv_drop_db_gte':3},
        'strict':{'vv_db_lt':-17,'vh_db_lt':-23,'vv_drop_db_gte':4},
        'permissive':{'vv_db_lt':-15,'vh_db_lt':-21,'vv_drop_db_gte':2},
        'baseline_water':'VV<-17 and VH<-23 in at least two-thirds of valid baseline dates; >=2 dates',
        'historical_water':'ESA WorldCover2021 class80'},
      'notes':['Sensitivity variants are not confidence intervals.','Union is any detection across dates, not simultaneous flood extent.',
               'Detection frequency is not inundation duration.','20m grid with ~60m smoothing support; not 20m independent detail.',
               'Historic land cover overlays are not crop/building damage estimates.']}
    (OUT/'analysis_summary.json').write_text(json.dumps(report,indent=2))
    # One GeoPackage with commune summaries plus detected-union polygons.
    path=OUT/'hue_flood_2025.gpkg';driver=ogr.GetDriverByName('GPKG')
    if path.exists():driver.DeleteDataSource(str(path))
    dst=driver.CreateDataSource(str(path));layer=dst.CreateLayer('commune_summary',srs(32648),ogr.wkbMultiPolygon)
    for field,value in summary[0].items():layer.CreateField(ogr.FieldDefn(field,ogr.OFTString if isinstance(value,str) else ogr.OFTInteger if isinstance(value,int) else ogr.OFTReal))
    transform=osr.CoordinateTransformation(srs(4326),srs(32648))
    rows_by_id={row['commune_id']:row for row in summary}
    for f in features:
        row=rows_by_id[f['properties']['commune_id']]
        geom=ogr.CreateGeometryFromJson(json.dumps(f['geometry']));geom.Transform(transform)
        rec=ogr.Feature(layer.GetLayerDefn());rec.SetGeometry(ogr.ForceToMultiPolygon(geom))
        for k,v in row.items():rec.SetField(k,v)
        layer.CreateFeature(rec)
    layer=dst.CreateLayer('detected_union',srs(32648),ogr.wkbPolygon);layer.CreateField(ogr.FieldDefn('detected',ogr.OFTInteger))
    ds=gdal.GetDriverByName('MEM').Create('',grid['width'],grid['height'],1,gdal.GDT_Byte)
    ds.SetGeoTransform(grid['transform']);ds.SetProjection(srs(32648).ExportToWkt());ds.GetRasterBand(1).WriteArray(unions['central'].astype('uint8'))
    gdal.Polygonize(ds.GetRasterBand(1),ds.GetRasterBand(1),layer,0,['8CONNECTED=8']);dst=None
    from export_union_vector import export_union
    export_union()
    print(json.dumps(report,indent=2),flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--stage',choices=['filter','baseline','map','all'],default='all');args=parser.parse_args()
    if args.stage in ('filter','all'):
        for record in manifest:
            for pol in ('vv','vh'):make_db(record,pol)
    if args.stage in ('baseline','all'):
        for platform,orbit in sorted(set((r['platform'],r['relative_orbit']) for r in manifest)):build_baseline(platform,orbit)
    if args.stage in ('map','all'):process()
