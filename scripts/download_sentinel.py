"""Window-read calibrated Sentinel-1 COGs onto the shared 20 m analysis grid."""
from common import ROOT,gdal
import json,requests,argparse,time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor,as_completed

gdal.SetConfigOption('GDAL_DISABLE_READDIR_ON_OPEN','EMPTY_DIR')
gdal.SetConfigOption('GDAL_HTTP_TIMEOUT','120')
gdal.SetConfigOption('GDAL_HTTP_MAX_RETRY','3')
gdal.SetConfigOption('GDAL_HTTP_RETRY_DELAY','2')
gdal.SetConfigOption('CPL_VSIL_CURL_ALLOWED_EXTENSIONS','.tiff,.tif')
gdal.SetConfigOption('VSI_CACHE','FALSE')
gdal.SetCacheMax(128*1024*1024)
grid=json.loads((ROOT/'data/processed/grid.json').read_text())
items=json.loads((ROOT/'data/catalogues/sentinel1_rtc_stac.json').read_text())['features']
groups=defaultdict(list)
for item in items:
    p=item['properties']; day=p['datetime'][:10]; orbit=p['sat:relative_orbit']
    if orbit not in (18,55):continue
    if not(day<='2025-09-15' or day>='2025-10-01'):continue
    key=f"{day}_{p['platform']}_r{orbit}"
    groups[key].append(item)
manifest=[]
for key,group in sorted(groups.items()):
    manifest.append({'key':key,'datetime_utc':min(x['properties']['datetime'] for x in group),
      'platform':group[0]['properties']['platform'],'relative_orbit':group[0]['properties']['sat:relative_orbit'],
      'role':'baseline' if key[:10]<'2025-10-01' else 'event','item_ids':[x['id'] for x in group]})
(ROOT/'data/catalogues/selected_acquisitions.json').write_text(json.dumps(manifest,indent=2))

def process(key,pol):
    dest=ROOT/'data/processed/sentinel1'/f'{key}_{pol}_gamma0_20m.tif'
    dest.parent.mkdir(exist_ok=True)
    if dest.exists():
        ds=gdal.Open(str(dest))
        if ds and ds.RasterXSize==grid['width'] and ds.RasterYSize==grid['height']:
            return f'Exists {key} {pol}'
    start=time.time()
    token_response=requests.get('https://planetarycomputer.microsoft.com/api/sas/v1/token/sentinel1euwestrtc/sentinel1-grd-rtc',timeout=60)
    token_response.raise_for_status(); token=token_response.json()['token']
    urls=['/vsicurl/'+item['assets'][pol]['href']+'?'+token for item in sorted(groups[key],key=lambda x:x['id'])]
    partial=dest.with_suffix('.partial.tif')
    try:
        ds=gdal.Warp(str(partial),urls,format='GTiff',dstSRS=grid['crs'],
            outputBounds=grid['bounds'],width=grid['width'],height=grid['height'],
            resampleAlg='average',srcNodata=-32768,dstNodata=-9999,outputType=gdal.GDT_Float32,
            warpMemoryLimit=96,multithread=True,
            creationOptions=['TILED=YES','COMPRESS=DEFLATE','PREDICTOR=3','NUM_THREADS=2','BIGTIFF=IF_SAFER'])
        ds=None;partial.replace(dest)
    except Exception as exc:
        # GDAL errors may embed signed URLs; redact the temporary access signature.
        raise RuntimeError(str(exc).replace(token,'REDACTED')) from None
    return f'Downloaded {key} {pol} {dest.stat().st_size/1e6:.1f} MB in {time.time()-start:.0f}s'

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--key');parser.add_argument('--pol',choices=['vv','vh']);parser.add_argument('--workers',type=int,default=2)
    args=parser.parse_args()
    tasks=[(k,p) for k in sorted(groups) if args.key is None or args.key in k for p in ('vv','vh') if args.pol is None or p==args.pol]
    print('Raster tasks:',len(tasks),flush=True)
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures=[executor.submit(process,*task) for task in tasks]
        for future in as_completed(futures):print(future.result(),flush=True)
