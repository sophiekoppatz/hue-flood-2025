"""Download and audit public CEMS / Sentinel Asia flood reference products.

These products corroborate satellite interpretation; they are not field truth.
Run with the ArcGIS Pro Python runtime, which supplies GDAL.
"""
from pathlib import Path
import concurrent.futures
import datetime as dt
import hashlib
import json
import os
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'data' / 'reference'
OUT.mkdir(parents=True, exist_ok=True)
(OUT / 'gdal_cache').mkdir(exist_ok=True)
os.environ['GDAL_PAM_PROXY_DIR'] = str(OUT / 'gdal_cache')
from osgeo import gdal, ogr, osr
gdal.UseExceptions()
ogr.UseExceptions()

API = 'https://mapping.emergency.copernicus.eu/backend/dashboard-api/public-activations/?code=EMSR848'
PRODUCTS = [
    ('EMSR848_AOI07_DEL_PRODUCT_v1', 'https://rapidmapping.emergency.copernicus.eu/backend/EMSR848/AOI07/DEL_PRODUCT/EMSR848_AOI07_DEL_PRODUCT_v1.zip'),
    ('EMSR848_AOI04_DEL_MONIT01_v1', 'https://rapidmapping.emergency.copernicus.eu/backend/EMSR848/AOI04/DEL_MONIT01/EMSR848_AOI04_DEL_MONIT01_v1.zip'),
    ('EMSR848_AOI04_DEL_MONIT02_v1', 'https://rapidmapping.emergency.copernicus.eu/backend/EMSR848/AOI04/DEL_MONIT02/EMSR848_AOI04_DEL_MONIT02_v1.zip'),
    ('AIT-VAP001-VNM', 'https://sentinel-asia.org/EO/2025/article20251026VN/AIT/AIT-VAP001-VNM.zip'),
]


def srs(epsg):
    value = osr.SpatialReference()
    value.ImportFromEPSG(epsg)
    value.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    return value


def download(name, url):
    path = OUT / (name + '.zip')
    if not path.exists():
        req = urllib.request.Request(url, headers={'User-Agent': 'HueFloodAnalysis/1.0'})
        with urllib.request.urlopen(req, timeout=90) as response:
            payload = response.read()
        with zipfile.ZipFile(__import__('io').BytesIO(payload)) as z:
            z.testzip()
        path.write_bytes(payload)
    dest = OUT / name
    dest.mkdir(exist_ok=True)
    with zipfile.ZipFile(path) as z:
        for item in z.infolist():
            resolved = (dest / item.filename).resolve()
            if not resolved.is_relative_to(dest.resolve()):
                raise ValueError('Unsafe archive path')
        z.extractall(dest)
    return name, url, path, dest


def aoi_union():
    ds = ogr.Open(str(ROOT / 'Hue_Commune_2025.shp'))
    layer = ds.GetLayer()
    source = layer.GetSpatialRef().Clone()
    source.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    tr = osr.CoordinateTransformation(source, srs(32648))
    multi = ogr.Geometry(ogr.wkbMultiPolygon)
    for feature in layer:
        geom = feature.GetGeometryRef().Clone()
        geom.Transform(tr)
        if not geom.IsValid():
            geom = geom.MakeValid()
        if geom.GetGeometryName() == 'POLYGON':
            multi.AddGeometry(geom)
        else:
            for polygon in geom:
                multi.AddGeometry(polygon)
    return multi.UnionCascaded()


def inspect_shape(path, study):
    ds = ogr.Open(str(path))
    layer = ds.GetLayer()
    source = layer.GetSpatialRef().Clone()
    source.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    to_wgs = osr.CoordinateTransformation(source, srs(4326))
    to_utm = osr.CoordinateTransformation(source, srs(32648))
    attributes = []
    names = [f.GetName() for f in layer.schema]
    bounds = [float('inf'), float('inf'), -float('inf'), -float('inf')]
    original_area = 0.0
    clipped_area = 0.0
    invalid = 0
    for f in layer:
        if len(attributes) < 5:
            attributes.append({k: f.GetField(k) for k in names})
        geom = f.GetGeometryRef()
        if geom is None or geom.IsEmpty():
            continue
        geographic = geom.Clone()
        geographic.Transform(to_wgs)
        xmin, xmax, ymin, ymax = geographic.GetEnvelope()
        bounds = [min(bounds[0], xmin), min(bounds[1], ymin), max(bounds[2], xmax), max(bounds[3], ymax)]
        projected = geom.Clone()
        projected.Transform(to_utm)
        if not projected.IsValid():
            invalid += 1
            projected = projected.MakeValid()
        original_area += projected.Area()
        if projected.Intersects(study):
            clipped_area += projected.Intersection(study).Area()
    return {
        'path': str(path.relative_to(ROOT)).replace('\\', '/'),
        'features': layer.GetFeatureCount(), 'fields': names,
        'bbox_wgs84': bounds if bounds[0] != float('inf') else None,
        'source_crs_wkt': source.ExportToWkt(),
        'sum_feature_area_km2': original_area / 1e6,
        'sum_feature_area_clipped_to_study_km2': clipped_area / 1e6,
        'invalid_geometries_repaired_for_area': invalid,
        'attribute_examples': attributes,
    }


def source_rows(path):
    ds = ogr.Open(str(path))
    layer = ds.GetLayer()
    return [{f.GetName(): row.GetField(f.GetName()) for f in layer.schema} for row in layer]


def transformed_union(path, filter_field=None, allowed=None):
    ds = ogr.Open(str(path))
    layer = ds.GetLayer()
    source = layer.GetSpatialRef().Clone()
    source.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    transform = osr.CoordinateTransformation(source, srs(32648))
    combined = None
    for feature in layer:
        if filter_field and str(feature.GetField(filter_field)) not in allowed:
            continue
        geometry = feature.GetGeometryRef().Clone()
        geometry.Transform(transform)
        if not geometry.IsValid():
            geometry = geometry.MakeValid()
        combined = geometry if combined is None else combined.Union(geometry)
    return combined


def cems_coverage(directory, rows, study):
    post_ids = {str(r['src_id']) for r in rows if str(r.get('eventphase', '')).lower() == 'post-event'}
    footprint_path = next(directory.glob('*imageFootprintA_v1.shp'))
    coverage = transformed_union(footprint_path, 'or_src_id', post_ids)
    aoi = transformed_union(next(directory.glob('*areaOfInterestA_v1.shp')))
    within_study = coverage.Intersection(aoi).Intersection(study)
    geo = within_study.Clone()
    geo.Transform(osr.CoordinateTransformation(srs(32648), srs(4326)))
    output = directory / 'post_event_analysis_coverage.geojson'
    output.write_text(json.dumps({'type': 'FeatureCollection', 'features': [
        {'type': 'Feature', 'properties': {'post_event_source_ids': ','.join(sorted(post_ids)),
                                         'description': 'Post-event image footprint intersected with CEMS area of interest and user study boundary'},
         'geometry': json.loads(geo.ExportToJson())}]}), encoding='utf-8')
    return {'post_event_source_ids': sorted(post_ids),
            'post_event_image_intersection_study_km2': coverage.Intersection(study).Area() / 1e6,
            'cems_analysis_intersection_study_km2': within_study.Area() / 1e6,
            'study_coverage_percent': 100 * within_study.Area() / study.Area(),
            'coverage_geojson': str(output.relative_to(ROOT)).replace('\\', '/')}


def main():
    with urllib.request.urlopen(API, timeout=60) as response:
        metadata = json.load(response)
    (OUT / 'EMSR848_activation.json').write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding='utf-8')
    study = aoi_union()
    result = {
        'downloaded_at_utc': dt.datetime.now(dt.timezone.utc).isoformat(),
        'cems_metadata_api': API,
        'study_area_km2': study.Area() / 1e6,
        'purpose': 'Independent-analyst corroboration; satellite-derived products are not field truth.',
        'products': [],
        'issues': [
            'CEMS AOI07 API gives 2025-10-26T23:43; its source DBF gives 2025-10-26T22:43Z. Confirm against native Sentinel catalogue.',
            'CEMS AOI04 MONIT01 API gives 2025-11-01T22:43; its source DBF and raster filename give 22:44. Confirm against native Sentinel catalogue.',
            'CEMS AOI07 source XML contains copied AOI04 identifiers and other-area bounds; prefer source DBF and imagery catalogue.',
            'Observed, modelled, maximum flood extent, and flood-depth layers have different semantics; compare observedEventA only.',
            'CEMS products based on Sentinel-1 may share source observations with this analysis; this is corroboration, not independent truth.',
            'Image footprints can include pre-event images; join or_src_id with source table and use post-event only.',
            'Area summaries are sums of features, so overlapping image footprints must be unioned before coverage calculations.',
            'AIT product is ALOS-2 observed 2 November 2025, a different sensor; its footprint is not supplied by its vector ZIP.',
            'AIT source polygons include self-intersections. MakeValid was applied only in memory for reported areas; original downloads are preserved.',
        ],
        'primary_sources': [
            'https://mapping.emergency.copernicus.eu/activations/EMSR848/',
            'https://sentinel-asia.org/EO/2025/article20251026VN.html',
            'https://sentinel-asia.org/EO/2025/article20251119VN.html',
        ],
    }
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        downloaded = list(pool.map(lambda args: download(*args), PRODUCTS))
    for name, url, archive, directory in downloaded:
        product = {'id': name, 'url': url, 'archive_bytes': archive.stat().st_size,
                   'sha256': hashlib.sha256(archive.read_bytes()).hexdigest(), 'layers': [], 'source_rows': []}
        for path in sorted(directory.rglob('*.shp')):
            if any(x in path.name for x in ['observedEventA', 'imageFootprintA', 'areaOfInterestA']) or name.startswith('AIT'):
                product['layers'].append(inspect_shape(path, study))
        for path in directory.rglob('*source_v1.dbf'):
            product['source_rows'] = source_rows(path)
        if name.startswith('EMSR'):
            product['coverage'] = cems_coverage(directory, product['source_rows'], study)
        else:
            product['satellite'] = 'ALOS-2'
            product['acquisition_date'] = '2025-11-02'
            product['baseline_date'] = '2025-05-04'
            product['provider'] = 'Asian Institute of Technology (AIT), distributed through Sentinel Asia'
        result['products'].append(product)
        print(json.dumps({'id': name, 'bytes': product['archive_bytes'], 'layers': [
            {k: l[k] for k in ['path', 'features', 'bbox_wgs84', 'sum_feature_area_clipped_to_study_km2']} for l in product['layers']]}), flush=True)
    (OUT / 'reference_inventory.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
