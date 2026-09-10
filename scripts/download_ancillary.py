"""Fetch AOI windows of public elevation and 2021 land cover onto the analysis grid.

Uses only in-memory signed source URLs; saved catalogues contain unsigned provenance.
Run with the ArcGIS Pro Python runtime used by the rest of this project.
"""
from common import ROOT, gdal, srs, osr
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
import hashlib
import json
import sys
import numpy as np
import requests


OUT = ROOT / 'data/processed/ancillary'
CAT = ROOT / 'data/catalogues'
OUT.mkdir(parents=True, exist_ok=True)
GRID = json.loads((ROOT / 'data/processed/grid.json').read_text())
API = 'https://planetarycomputer.microsoft.com/api/stac/v1'
SESSION = requests.Session()
SESSION.headers['User-Agent'] = 'HueFlood-2025-local-research/1.0'
TOKENS = {}
CO = ['TILED=YES', 'COMPRESS=DEFLATE', 'BIGTIFF=IF_SAFER', 'NUM_THREADS=2']
gdal.SetConfigOption('GDAL_DISABLE_READDIR_ON_OPEN', 'EMPTY_DIR')
gdal.SetConfigOption('CPL_VSIL_CURL_ALLOWED_EXTENSIONS', '.tif,.tiff')
gdal.SetConfigOption('GDAL_HTTP_MAX_RETRY', '4')
gdal.SetConfigOption('GDAL_HTTP_RETRY_DELAY', '2')
gdal.SetConfigOption('GDAL_HTTP_CONNECTTIMEOUT', '30')
gdal.SetConfigOption('GDAL_HTTP_TIMEOUT', '180')
gdal.SetCacheMax(128 * 1024 * 1024)


def save_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False), encoding='utf-8')


def grid_bbox():
    transform = osr.CoordinateTransformation(srs(32648), srs(4326))
    left, bottom, right, top = GRID['bounds']
    # Include the complete rectangular output grid, not merely the polygon bbox.
    corners = [transform.TransformPoint(x, y) for x in (left, right) for y in (bottom, top)]
    return [min(p[0] for p in corners), min(p[1] for p in corners),
            max(p[0] for p in corners), max(p[1] for p in corners)]


def catalogue(collection, period=None):
    params = {'collections': collection, 'bbox': ','.join(map(str, grid_bbox())), 'limit': 100}
    if period:
        params['datetime'] = period
    response = SESSION.get(API + '/search', params=params, timeout=60)
    response.raise_for_status()
    value = response.json()
    if any(link.get('rel') == 'next' for link in value.get('links', [])):
        raise RuntimeError('Unexpected catalogue pagination; refusing incomplete tile set.')
    if not value.get('features'):
        raise RuntimeError('No ancillary tiles found for ' + collection)
    save_json(CAT / ('ancillary_' + collection + '.json'), value)
    return value['features']


def signed_vsi(href):
    parts = urlsplit(href)
    account = parts.netloc.split('.')[0]
    container = parts.path.strip('/').split('/')[0]
    key = account, container
    if key not in TOKENS:
        response = SESSION.get(
            'https://planetarycomputer.microsoft.com/api/sas/v1/token/' + account + '/' + container,
            timeout=60)
        response.raise_for_status()
        TOKENS[key] = response.json()['token']
    return '/vsicurl/' + href + '?' + TOKENS[key]


def warp_tiles(items, asset, filename, resampling, dtype, nodata):
    target = OUT / filename
    if target.exists():
        try:
            with gdal.Open(str(target)) as existing:
                if ((existing.RasterXSize, existing.RasterYSize) == (GRID['width'], GRID['height'])
                        and existing.GetMetadataItem('SOURCE_COLLECTION') == items[0]['collection']):
                    print('Using existing ' + filename, flush=True)
                    return target
        except RuntimeError:
            pass
    hrefs = [item['assets'][asset]['href'] for item in sorted(items, key=lambda i: i['id'])]
    print('Reading ' + str(len(hrefs)) + ' COG windows for ' + filename, flush=True)
    sources = [gdal.Open(signed_vsi(href)) for href in hrefs]
    mosaic = gdal.BuildVRT('', sources)
    result = gdal.Warp(str(target), mosaic, format='GTiff',
                       dstSRS=GRID['crs'], outputBounds=GRID['bounds'],
                       width=GRID['width'], height=GRID['height'],
                       resampleAlg=resampling, outputType=dtype,
                       dstNodata=nodata, multithread=True, warpMemoryLimit=128,
                       creationOptions=CO + (['PREDICTOR=3'] if dtype == gdal.GDT_Float32 else []),
                       overviewLevel='NONE')
    result.SetMetadata({'SOURCE_COLLECTION': items[0]['collection'],
                        'SOURCE_ITEMS': ','.join(item['id'] for item in items),
                        'RESAMPLING': resampling,
                        'ANALYSIS_GRID': '20 metre UTM48N aligned grid'})
    result.FlushCache()
    result = None
    mosaic = None
    sources.clear()
    return target


def file_sha256(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def audit(path, aoi):
    with gdal.Open(str(path)) as ds:
        if (ds.RasterXSize, ds.RasterYSize) != (GRID['width'], GRID['height']):
            raise RuntimeError('Output shape does not match grid: ' + path.name)
        if not np.allclose(ds.GetGeoTransform(), GRID['transform'], atol=1e-7, rtol=0):
            raise RuntimeError('Output transform does not match grid: ' + path.name)
        actual_srs = osr.SpatialReference(wkt=ds.GetProjection())
        if not actual_srs.IsSame(srs(32648)):
            raise RuntimeError('Unexpected output CRS: ' + path.name)
        data = ds.ReadAsArray()
        nodata = ds.GetRasterBand(1).GetNoDataValue()
        valid = np.isfinite(data) & (data != nodata)
        result = {'path': str(path.relative_to(ROOT)).replace('\\', '/'),
                  'sha256': file_sha256(path), 'bytes': path.stat().st_size,
                  'valid_aoi_pixels': int((valid & aoi).sum()),
                  'missing_aoi_pixels': int((~valid & aoi).sum()),
                  'valid_aoi_min': float(data[valid & aoi].min()),
                  'valid_aoi_max': float(data[valid & aoi].max())}
        if 'worldcover' in path.name:
            classes, counts = np.unique(data[aoi], return_counts=True)
            result['aoi_classes_pixels'] = {str(int(c)): int(n) for c, n in zip(classes, counts)}
        return result


def main():
    dem = catalogue('cop-dem-glo-30')
    lc = catalogue('esa-worldcover', '2021-01-01T00:00:00Z/2021-12-31T23:59:59Z')
    if not all('_2021_v200_' in item['id'] for item in lc):
        raise RuntimeError('Unexpected WorldCover edition.')
    elevation = warp_tiles(dem, 'data', 'elevation_20m.tif', 'bilinear', gdal.GDT_Float32, -9999)
    landcover = warp_tiles(lc, 'map', 'worldcover_2021_20m.tif', 'near', gdal.GDT_Byte, 0)
    slope_path = OUT / 'slope_degrees_20m.tif'
    print('Computing slope in degrees from projected elevation', flush=True)
    slope = gdal.DEMProcessing(str(slope_path), str(elevation), 'slope', format='GTiff',
                               slopeFormat='degree', alg='Horn', scale=1.0,
                               computeEdges=True, creationOptions=CO + ['PREDICTOR=3'])
    slope.SetMetadata({'SOURCE': elevation.name, 'METHOD': 'GDAL Horn slope; degree; computeEdges=True',
                       'CAUTION': 'Copernicus GLO30 is a surface model; 20m resampling does not create 20m native detail.'})
    slope.FlushCache()
    slope = None
    with gdal.Open(str(ROOT / 'data/processed/commune_id_20m.tif')) as ds:
        aoi = ds.ReadAsArray() > 0
    if not np.any(aoi):
        raise RuntimeError('Commune mask is empty; rebuild commune_id_20m.tif before ancillary AOI verification.')
    outputs = [audit(path, aoi) for path in [elevation, slope_path, landcover]]
    provenance = {
        'created_utc': datetime.now(timezone.utc).isoformat(),
        'source': 'Microsoft Planetary Computer public STAC / signed COG range reads',
        'query_bbox_wgs84': grid_bbox(), 'grid': GRID,
        'dem_collection': API + '/collections/cop-dem-glo-30',
        'dem_items': [item['id'] for item in dem],
        'worldcover_collection': API + '/collections/esa-worldcover',
        'worldcover_items': [item['id'] for item in lc],
        'outputs': outputs,
        'processing': ['Elevation: GLO30 COG windows mosaicked and bilinearly warped to 20m UTM48N.',
                       'Slope: Horn derivative in degrees of the projected elevation; metre horizontal and vertical units.',
                       'WorldCover 2021 v200 classes: nearest-neighbour warp; class 80 permanent water, 40 cropland, 50 built-up.',
                       'Full rectangular grid retained; commune_id_20m.tif defines the study-area analysis mask.'],
        'limitations': ['Copernicus DEM is a digital surface model, affected by buildings and canopy.',
                        'Native elevation spacing is approximately 30m; output 20m cells are interpolated.',
                        'WorldCover reference year is 2021, four years before the floods; class labels are not 2025 observations.',
                        'A slope threshold is a screening rule, not a complete SAR layover/shadow correction.']}
    save_json(CAT / 'ancillary_provenance.json', provenance)
    print(json.dumps({'outputs': outputs}, indent=2), flush=True)


if __name__ == '__main__':
    main()
