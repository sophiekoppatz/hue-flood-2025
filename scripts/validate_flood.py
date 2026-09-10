"""Independent output audit and conditional agreement with same-date CEMS maps.

Run after analyze_flood.py has completed. CEMS is satellite-derived corroboration,
not independent ground truth. No accuracy or damage-validation claim is made.
"""
from common import ROOT, gdal, ogr, osr, srs
from pathlib import Path
from datetime import datetime, timezone
import argparse
import csv
import hashlib
import json
import sys
import numpy as np
from scipy.ndimage import label

OUT = ROOT / 'outputs'
WORK = ROOT / 'data/processed'
VARIANTS = ('strict', 'central', 'permissive', 'vv_only')
REFERENCES = {
    '2025-10-26': 'EMSR848_AOI07_DEL_PRODUCT_v1',
    '2025-11-01': 'EMSR848_AOI04_DEL_MONIT01_v1',
    '2025-11-04': 'EMSR848_AOI04_DEL_MONIT02_v1',
}


def load_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def load_csv(path):
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def read(path):
    ds = gdal.Open(str(path))
    array = ds.ReadAsArray()
    ds = None
    return array


def checksum(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


class Audit:
    def __init__(self):
        self.checks = []
        self.warnings = []

    def check(self, name, condition, **evidence):
        self.checks.append({'check': name, 'passed': bool(condition), **evidence})

    def close(self, name, actual, expected, atol=1e-6):
        self.check(name, np.isclose(actual, expected, atol=atol, rtol=1e-9),
                   actual=float(actual), expected=float(expected), absolute_tolerance=atol)


def grid_check(audit, path, grid):
    ds = gdal.Open(str(path))
    actual_srs = ds.GetSpatialRef()
    actual_srs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    ok = (ds.RasterXSize == grid['width'] and ds.RasterYSize == grid['height']
          and np.allclose(ds.GetGeoTransform(), grid['transform'], atol=1e-8, rtol=0)
          and actual_srs.IsSame(srs(32648)))
    audit.check('grid:' + path.name, ok)
    ds = None


def rasterize(path, grid):
    vectors = gdal.VectorTranslate('', str(path), format='MEM', dstSRS='EPSG:32648')
    dataset = gdal.GetDriverByName('MEM').Create('', grid['width'], grid['height'], 1, gdal.GDT_Byte)
    dataset.SetGeoTransform(grid['transform'])
    dataset.SetProjection(srs(32648).ExportToWkt())
    gdal.RasterizeLayer(dataset, [1], vectors.GetLayer(), burn_values=[1])
    arr = dataset.ReadAsArray().astype(bool)
    dataset = vectors = None
    return arr


def filtered_variants(record, eligible):
    """Reconstruct documented scenarios to check their recorded pixel areas."""
    prefix = f"{record['platform']}_r{record['relative_orbit']}"
    vv = read(WORK / 'backscatter_db' / f"{record['key']}_vv_db100.tif").astype(np.float32) / 100
    vh = read(WORK / 'backscatter_db' / f"{record['key']}_vh_db100.tif").astype(np.float32) / 100
    drop = read(WORK / 'baselines' / f'{prefix}_vv.tif') - vv
    params = {'strict': (-17, -23, 4), 'central': (-16, -22, 3),
              'permissive': (-15, -21, 2), 'vv_only': (-16, None, 3)}
    result = {}
    for variant, (vv_cutoff, vh_cutoff, change) in params.items():
        candidates = eligible & (vv < vv_cutoff) & (drop >= change)
        if vh_cutoff is not None:
            candidates &= vh < vh_cutoff
        components, _ = label(candidates, structure=np.ones((3, 3), dtype=np.uint8))
        sizes = np.bincount(components.ravel())
        keep = sizes >= 9
        keep[0] = False
        result[variant] = keep[components]
    return result


def spectral_diagnostics(record, classes, common, reference, central, pixel_area):
    """Describe spectral gates without choosing parameters from reference labels."""
    prefix = f"{record['platform']}_r{record['relative_orbit']}"
    vv = read(WORK / 'backscatter_db' / f"{record['key']}_vv_db100.tif").astype(np.float32) / 100
    vh = read(WORK / 'backscatter_db' / f"{record['key']}_vh_db100.tif").astype(np.float32) / 100
    baseline = read(WORK / 'baselines' / f'{prefix}_vv.tif')
    drop = baseline - vv
    reference_common = reference & common
    n = int(np.count_nonzero(reference_common))
    candidate = common & (vv < -16) & (vh < -22) & (drop >= 3)
    gate_masks = {'VV_not_below_minus16': vv >= -16, 'VH_not_below_minus22': vh >= -22,
                  'VV_drop_less_than3': drop < 3, 'removed_by_patch_filter': candidate & ~central}
    gates = {k: {'reference_pixels': int(np.count_nonzero(reference_common & m)),
                 'reference_fraction': float(np.count_nonzero(reference_common & m) / n) if n else None}
             for k, m in gate_masks.items()}
    wc = read(WORK / 'ancillary/worldcover_2021_20m.tif')
    observed = (classes >= 1) & (classes <= 5)
    populations = {'CEMS_observed_common_eligible': reference_common,
                   'CEMS_absent_common_eligible': common & ~reference,
                   'WorldCover2021_water_event_observed': (wc == 80) & observed}
    distributions = {}
    for name, mask in populations.items():
        n_pixels = int(np.count_nonzero(mask))
        entries = {'pixels': n_pixels, 'area_km2': float(n_pixels * pixel_area), 'quantile_levels': [.05, .25, .5, .75, .95]}
        for variable, array in [('VV_db', vv), ('VH_db', vh), ('VV_drop_db', drop)]:
            valid = mask & (baseline > -100) if variable == 'VV_drop_db' else mask
            values = array[valid]
            step = max(1, len(values) // 1000000)
            entries[variable] = {'quantiles': np.quantile(values[::step], [.05, .25, .5, .75, .95]).tolist() if len(values) else None,
                                 'sampling_step': step, 'valid_pixels': int(len(values))}
        distributions[name] = entries
    return {'acquisition_key': record['key'], 'central_gate_failures_within_eligible_reference': gates,
            'gate_failure_note': 'Gate counts overlap; a pixel can fail several gates. Patch losses shown only among spectral candidates.',
            'distributions': distributions,
            'interpretation': 'Descriptive radiometry check. CEMS absence is not confirmed dry land; historic water is from 2021. No thresholds were fitted to these labels.'}


def cems_comparison(audit, record, classes, grid, expected_row):
    date = record['datetime_utc'][:10]
    folder = ROOT / 'data/reference' / REFERENCES[date]
    eligible = (classes == 1) | (classes == 2)
    coverage = rasterize(folder / 'post_event_analysis_coverage.geojson', grid)
    ref = rasterize(next(folder.glob('*observedEventA_v1.shp')), grid)
    common = eligible & coverage
    reference_common = ref & common
    area = abs(grid['transform'][1] * grid['transform'][5]) / 1e6
    variants = filtered_variants(record, eligible)
    audit.check('central_reconstruction:' + record['key'], np.array_equal(variants['central'], classes == 2))
    audit.check('pixel_sensitivity_nesting:' + record['key'],
                not np.any(variants['strict'] & ~variants['central'])
                and not np.any(variants['central'] & ~variants['permissive'])
                and not np.any(variants['central'] & ~variants['vv_only']))
    rows = []
    for name, detected in variants.items():
        audit.close('reconstructed_area:' + record['key'] + ':' + name,
                    np.count_nonzero(detected) * area, float(expected_row[name + '_km2']))
        prediction = detected & common
        shared = np.count_nonzero(prediction & reference_common)
        prediction_only = np.count_nonzero(prediction & ~reference_common)
        reference_only = np.count_nonzero(reference_common & ~prediction)
        pred_count = shared + prediction_only
        ref_count = shared + reference_only
        union_count = shared + prediction_only + reference_only
        rows.append({
            'acquisition_key': record['key'], 'datetime_utc': record['datetime_utc'],
            'reference_product': REFERENCES[date], 'scenario': name,
            'reference_analysis_coverage_km2': float(np.count_nonzero(coverage) * area),
            'common_eligible_km2': float(np.count_nonzero(common) * area),
            'cems_observed_within_coverage_km2': float(np.count_nonzero(ref & coverage) * area),
            'cems_observed_excluded_by_eligibility_km2': float(np.count_nonzero(ref & coverage & ~eligible) * area),
            'our_detection_common_km2': float(pred_count * area),
            'cems_observed_common_km2': float(ref_count * area),
            'shared_km2': float(shared * area), 'our_only_km2': float(prediction_only * area),
            'reference_only_km2': float(reference_only * area),
            'agreement_precision': shared / pred_count if pred_count else None,
            'agreement_recall': shared / ref_count if ref_count else None,
            'agreement_iou': shared / union_count if union_count else None,
            'interpretation': 'Agreement conditional on our eligible pixels and CEMS analysis coverage; CEMS is not field truth',
        })
    audit.check('cems_common_coverage_positive:' + date, np.any(common) and np.any(reference_common))
    diagnostic = spectral_diagnostics(record, classes, common, ref, variants['central'], area)
    diagnostic['reference_area_by_output_class_km2'] = {str(code): float(np.count_nonzero(ref & coverage & (classes == code)) * area)
                                                       for code in range(7)}
    return rows, diagnostic


def validate_reference_exports(audit):
    reference_rows = load_csv(OUT / 'cems_commune_summary.csv')
    reference_summary = load_json(OUT / 'cems_reference_summary.json')
    dataset = ogr.Open(str(OUT / 'cems_reference_by_date.gpkg'))
    audit.check('CEMS_commune_row_count', len(reference_rows) == 120)
    validity = {}
    for layer_name in ('observed_extent', 'analysed_footprint', 'commune_summary'):
        layer = dataset.GetLayerByName(layer_name)
        invalid = 0
        for feature in layer:
            geometry = feature.GetGeometryRef()
            gdal.PushErrorHandler('CPLQuietErrorHandler')
            try:
                invalid += int(not geometry.IsValid())
            finally:
                gdal.PopErrorHandler()
        validity[layer_name] = invalid
        audit.check('CEMS_export_geometry_valid:' + layer_name, invalid == 0,
                    feature_count=layer.GetFeatureCount(), invalid_count=invalid)
    for date in reference_summary['dates']:
        rows = [r for r in reference_rows if r['acquisition_date_utc'] == date['date_utc']]
        audit.check('CEMS_communes_complete:' + date['date_utc'], sorted(int(r['commune_id']) for r in rows) == list(range(1, 41)))
        audit.close('CEMS_commune_observed_sum:' + date['date_utc'],
                    sum(float(r['cems_observed_km2']) for r in rows if r['cems_observed_km2'] != ''), date['observed_flood_km2'])
        audit.close('CEMS_commune_coverage_sum:' + date['date_utc'],
                    sum(float(r['analysed_area_km2']) for r in rows), date['analysed_study_km2'])
        audit.check('CEMS_unassessed_not_zero_flood:' + date['date_utc'],
                    all(r['cems_observed_km2'] == '' and r['observed_percent_of_analysed'] == ''
                        for r in rows if r['assessment_status'] == 'unassessed'))
        audit.check('CEMS_flood_within_coverage_area:' + date['date_utc'],
                    all(float(r['cems_observed_km2'] or 0) <= float(r['analysed_area_km2']) + 1e-6 for r in rows))
    dataset = None
    return {'invalid_geometries': validity, 'commune_rows': len(reference_rows),
            'unassessed_commune_date_rows': sum(r['assessment_status'] == 'unassessed' for r in reference_rows)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--readiness-only', action='store_true')
    args = parser.parse_args()
    grid = load_json(WORK / 'grid.json')
    manifest = load_json(ROOT / 'data/catalogues/selected_acquisitions.json')
    events = [r for r in manifest if r['role'] == 'event']
    needed = [OUT / name for name in ['analysis_summary.json', 'flood_timeseries.csv',
              'flood_by_commune_and_date.csv', 'commune_flood_summary.csv', 'hue_flood_2025.gpkg']]
    needed += [OUT / 'rasters' / (r['key'] + '_classes.tif') for r in events]
    needed += [OUT / 'rasters' / name for name in ['observed_inundation_union.tif',
               'eligible_observation_count.tif', 'detection_count.tif', 'detection_frequency_pct.tif']]
    missing = [str(p.relative_to(ROOT)) for p in needed if not p.exists()]
    if missing or args.readiness_only:
        print(json.dumps({'ready': not missing, 'missing': missing}, indent=2))
        return 2 if missing else 0
    audit = Audit()
    summary = load_json(OUT / 'analysis_summary.json')
    original = load_json(WORK / 'aoi_audit.json')
    for name, expected in original['source_sha256'].items():
        path = ROOT / name
        actual = checksum(path) if path.exists() else None
        audit.check('original_input_unchanged:' + name, actual == expected, sha256=actual)
    reference_manifest = load_json(ROOT / 'data/reference/reference_inventory.json')
    for product in reference_manifest['products']:
        path = ROOT / 'data/reference' / (product['id'] + '.zip')
        actual = checksum(path) if path.exists() else None
        audit.check('reference_archive_unchanged:' + product['id'], actual == product['sha256'], sha256=actual)
    for path in sorted((OUT / 'rasters').glob('*.tif')):
        grid_check(audit, path, grid)
    for path in [WORK / 'commune_id_20m.tif', WORK / 'ancillary/worldcover_2021_20m.tif',
                 WORK / 'ancillary/slope_degrees_20m.tif']:
        grid_check(audit, path, grid)
    ids = read(WORK / 'commune_id_20m.tif')
    inside = ids > 0
    pixel_area = abs(grid['transform'][1] * grid['transform'][5]) / 1e6
    audit.close('pixel_area_km2', pixel_area, .0004, atol=1e-12)
    cid_list = sorted(int(x) for x in np.unique(ids) if x > 0)
    audit.check('commune_id_domain', cid_list == list(range(1, original['communes'] + 1)), ids=cid_list)
    timeseries = {r['acquisition_key']: r for r in load_csv(OUT / 'flood_timeseries.csv')}
    by_commune = load_csv(OUT / 'flood_by_commune_and_date.csv')
    commune_summary = load_csv(OUT / 'commune_flood_summary.csv')
    audit.check('event_manifest_complete', set(timeseries) == {r['key'] for r in events})
    audit.check('commune_date_row_count', len(by_commune) == len(events) * len(cid_list))
    expected_detection_count = np.zeros(ids.shape, dtype=np.uint16)
    expected_eligible_count = np.zeros(ids.shape, dtype=np.uint16)
    union = np.zeros(ids.shape, dtype=bool)
    monthly_unions = {month: np.zeros(ids.shape, dtype=bool) for month in ('2025-10', '2025-11')}
    agreement_rows = []
    spectral_checks = []
    metrics = ['radar_observed_km2', 'evaluated_km2'] + [v + '_km2' for v in VARIANTS]
    coverage_rows = []
    watercover = read(WORK / 'ancillary/worldcover_2021_20m.tif')
    slope = read(WORK / 'ancillary/slope_degrees_20m.tif')
    static_eligible = inside & np.isfinite(slope) & (slope >= 0) & (slope <= 5) & (watercover > 0) & (watercover != 80)
    for record in events:
        key = record['key']
        row = timeseries[key]
        classes = read(OUT / 'rasters' / (key + '_classes.tif'))
        domain = set(int(x) for x in np.unique(classes))
        audit.check('class_domain:' + key, domain <= set(range(7)), values=sorted(domain))
        audit.check('class_boundary:' + key, np.all(classes[~inside] == 0) and np.all(classes[inside] > 0))
        detected = classes == 2
        eligible = (classes == 1) | detected
        observed = (classes >= 1) & (classes <= 5)
        vv_path = WORK / 'backscatter_db' / (key + '_vv_db100.tif')
        vh_path = WORK / 'backscatter_db' / (key + '_vh_db100.tif')
        grid_check(audit, vv_path, grid)
        grid_check(audit, vh_path, grid)
        input_observed = inside & (read(vv_path) != -32768) & (read(vh_path) != -32768)
        prefix = f"{record['platform']}_r{record['relative_orbit']}"
        input_eligible = input_observed & static_eligible & (read(WORK / 'baselines' / (prefix + '_count.tif')) >= 2)
        input_eligible &= read(WORK / 'baselines' / (prefix + '_water.tif')) == 0
        audit.check('observed_coverage_matches_inputs:' + key, np.array_equal(observed, input_observed))
        audit.check('eligibility_matches_inputs:' + key, np.array_equal(eligible, input_eligible))
        del input_eligible, input_observed
        audit.close('raster_detected_area:' + key, np.count_nonzero(detected) * pixel_area, float(row['central_km2']))
        audit.close('raster_eligible_area:' + key, np.count_nonzero(eligible) * pixel_area, float(row['evaluated_km2']))
        audit.close('raster_observed_area:' + key, np.count_nonzero(observed) * pixel_area, float(row['radar_observed_km2']))
        audit.check('coverage_order:' + key, float(row['central_km2']) <= float(row['evaluated_km2']) + 1e-6
                    <= float(row['radar_observed_km2']) + 2e-6 <= float(summary['raster_aoi_km2']) + 3e-6)
        matching = [x for x in by_commune if x['acquisition_key'] == key]
        audit.check('unique_communes:' + key, sorted(int(x['commune_id']) for x in matching) == cid_list)
        for metric in metrics:
            audit.close('commune_sum:' + key + ':' + metric, sum(float(x[metric]) for x in matching), float(row[metric]))
        raster_by_cid = np.bincount(ids[detected], minlength=max(cid_list) + 1) * pixel_area
        audit.check('commune_raster_areas:' + key,
                    all(np.isclose(raster_by_cid[int(x['commune_id'])], float(x['central_km2']), atol=1e-6, rtol=1e-9) for x in matching))
        for x in matching + [row]:
            audit.check('scenario_order:' + key + ':' + str(x.get('commune_id', 'total')),
                        float(x['strict_km2']) <= float(x['central_km2']) + 1e-6
                        <= float(x['permissive_km2']) + 2e-6
                        and float(x['central_km2']) <= float(x['vv_only_km2']) + 1e-6)
        expected_detection_count += detected
        expected_eligible_count += eligible
        union |= detected
        monthly_unions[key[:7]] |= detected
        coverage_rows.append({'acquisition_key': key,
                              'radar_observed_percent': 100 * np.count_nonzero(observed) / np.count_nonzero(inside),
                              'eligible_percent': 100 * np.count_nonzero(eligible) / np.count_nonzero(inside)})
        if record['datetime_utc'][:10] in REFERENCES:
            comparison, diagnostic = cems_comparison(audit, record, classes, grid, row)
            agreement_rows.extend(comparison)
            spectral_checks.append(diagnostic)
        print('Validated', key, flush=True)
    union_classes = read(OUT / 'rasters/observed_inundation_union.tif')
    audit.check('union_class_domain', set(np.unique(union_classes)) <= {0, 1, 2, 3})
    audit.check('union_equals_any_detection', np.array_equal(union_classes == 2, union))
    audit.check('union_boundary', np.all(union_classes[~inside] == 0) and np.all(union_classes[inside] > 0))
    count = read(OUT / 'rasters/detection_count.tif')
    eligible_count = read(OUT / 'rasters/eligible_observation_count.tif')
    audit.check('detection_count', np.array_equal(count[inside], expected_detection_count[inside]) and np.all(count[~inside] == 255))
    audit.check('eligible_count', np.array_equal(eligible_count[inside], expected_eligible_count[inside]) and np.all(eligible_count[~inside] == 255))
    audit.check('count_order', np.all(expected_detection_count <= expected_eligible_count) and np.max(expected_eligible_count) <= len(events))
    ever = expected_eligible_count > 0
    audit.check('union_eligibility_classes', np.array_equal(union_classes == 3, inside & ~ever))
    frequency = read(OUT / 'rasters/detection_frequency_pct.tif')
    expected_frequency = 100.0 * expected_detection_count[ever] / expected_eligible_count[ever]
    audit.check('frequency_values', np.allclose(frequency[ever], expected_frequency, atol=2e-5, rtol=1e-6)
                and np.all(frequency[~ever] == -9999), definition='Detections divided by eligible observations; not duration')
    union_area = np.count_nonzero(union) * pixel_area
    audit.close('union_raster_vs_summary', union_area, summary['union_areas_km2']['central'])
    audit.close('ever_evaluated_raster_vs_summary', np.count_nonzero(ever) * pixel_area, summary['ever_evaluated_km2'])
    audit.close('raster_aoi_vs_summary', np.count_nonzero(inside) * pixel_area, summary['raster_aoi_km2'])
    for month, expected_mask in monthly_unions.items():
        path = OUT / 'rasters' / (month + '_detected_union.tif')
        month_array = read(path)
        audit.check('monthly_union_class_domain:' + month, set(np.unique(month_array)) <= {0, 1, 255})
        audit.check('monthly_union_matches_dates:' + month, np.array_equal(month_array == 1, expected_mask)
                    and np.all(month_array[~inside] == 255))
        month_area = np.count_nonzero(expected_mask) * pixel_area
        audit.close('monthly_union_vs_summary:' + month, month_area, summary['monthly_union_km2'][month])
        column = 'october_union_km2' if month == '2025-10' else 'november_union_km2'
        audit.close('monthly_commune_sum:' + month, sum(float(r[column]) for r in commune_summary), month_area)
    audit.check('monthly_unions_equal_all_dates', np.array_equal(monthly_unions['2025-10'] | monthly_unions['2025-11'], union))
    for variant in VARIANTS:
        total_union = summary['union_areas_km2'][variant]
        audit.close('commune_union_sum:' + variant, sum(float(r['union_' + variant + '_km2']) for r in commune_summary), total_union)
        audit.check('union_temporal_bounds:' + variant,
                    max(float(r[variant + '_km2']) for r in timeseries.values()) <= total_union + 1e-6
                    <= sum(float(r[variant + '_km2']) for r in timeseries.values()) + 2e-6
                    and total_union <= summary['ever_evaluated_km2'] + 1e-6)
    ua = summary['union_areas_km2']
    audit.check('union_sensitivity_order', ua['strict'] <= ua['central'] <= ua['permissive'] and ua['central'] <= ua['vv_only'])
    union_by_cid = np.bincount(ids[union], minlength=max(cid_list) + 1) * pixel_area
    for row in commune_summary:
        cid = int(row['commune_id'])
        audit.close('commune_union_raster:' + str(cid), union_by_cid[cid], float(row['union_central_km2']))
        audit.check('commune_union_sensitivity:' + str(cid), float(row['union_strict_km2']) <= float(row['union_central_km2']) + 1e-6
                    <= float(row['union_permissive_km2']) + 2e-6)
    polygons = ogr.Open(str(OUT / 'hue_flood_2025.gpkg'))
    layer = polygons.GetLayerByName('detected_union')
    vector_area = 0.0
    invalid = 0
    polygon_class_valid = True
    for feature in layer:
        geometry = feature.GetGeometryRef()
        polygon_class_valid &= feature.GetField('detected') == 1
        vector_area += geometry.Area() / 1e6
        gdal.PushErrorHandler('CPLQuietErrorHandler')
        try:
            invalid += int(not geometry.IsValid())
        finally:
            gdal.PopErrorHandler()
    audit.close('union_raster_vs_polygon_area', vector_area, union_area, atol=pixel_area * .01)
    audit.check('union_polygon_class_domain', polygon_class_valid)
    if invalid:
        audit.warnings.append(f'{invalid} detected_union polygons are invalid, commonly from corner-touching 8-connected regions; repair before downstream vector overlays.')
    feature_rows = {int(r['commune_id']): r for r in commune_summary}
    geometries = load_json(WORK / 'communes_wgs84.geojson')['features']
    source_geometries = {int(f['properties']['commune_id']): f['geometry'] for f in geometries}
    to_utm = osr.CoordinateTransformation(srs(4326), srs(32648))
    for f in polygons.GetLayerByName('commune_summary'):
        cid = f.GetField('commune_id')
        audit.close('gpkg_commune_summary:' + str(cid), f.GetField('union_central_km2'), float(feature_rows[cid]['union_central_km2']))
        expected = ogr.CreateGeometryFromJson(json.dumps(source_geometries[cid]))
        expected.Transform(to_utm)
        audit.close('gpkg_geometry_matches_commune_id:' + str(cid), f.GetGeometryRef().SymDifference(expected).Area(), 0, atol=.01)
    polygons = None
    boundary_difference = float(summary['raster_aoi_km2']) - float(original['union_area_km2'])
    audit.check('aoi_rasterization_area_reasonable', abs(boundary_difference) / original['union_area_km2'] < .005,
                difference_km2=boundary_difference, maximum_relative_difference=.005)
    audit.warnings += [
        'CEMS agreement is conditional on our eligible pixels and reference coverage; excluded historic/baseline water, slopes and missing observations do not enter the denominator.',
        'CEMS uses Sentinel-1 imagery also used here. Agreement is not independent accuracy, field validation or confidence.',
        'Open-surface SAR thresholds may miss water beneath vegetation and buildings. Seasonal cropping, smooth soil and wind can affect backscatter.',
        'Sensitivity variants are heuristic scenarios, not confidence intervals. Union extent is across observations, not simultaneous flood extent.',
    ]
    reference_export_checks = validate_reference_exports(audit)
    with (OUT / 'cems_comparison.csv').open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(agreement_rows[0]))
        writer.writeheader()
        writer.writerows(agreement_rows)
    failed = [x for x in audit.checks if not x['passed']]
    report = {'created_at_utc': datetime.now(timezone.utc).isoformat(),
              'status': 'passed' if not failed else 'failed', 'checks_passed': len(audit.checks) - len(failed),
              'checks_failed': len(failed), 'checks': audit.checks, 'warnings': audit.warnings,
              'coverage': coverage_rows, 'cems_agreement': agreement_rows,
              'spectral_diagnostics': spectral_checks,
              'cems_export_checks': reference_export_checks,
              'union_vector_area_km2': vector_area, 'invalid_union_polygon_count': invalid,
              'scope': 'Computational consistency and same-date CEMS corroboration; not field accuracy validation'}
    (OUT / 'validation_report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps({'status': report['status'], 'checks_passed': report['checks_passed'],
                      'checks_failed': report['checks_failed'], 'failures': failed,
                      'invalid_union_polygons': invalid}, indent=2))
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
