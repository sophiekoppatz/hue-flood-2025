"""Package CEMS observed flood polygons with explicit assessment coverage."""
from common import ROOT, ogr, osr, srs
from datetime import datetime, timedelta
from pathlib import Path
import json
import csv

OUT = ROOT / 'outputs'
SPECS = [('2025-10-26', 'EMSR848_AOI07_DEL_PRODUCT_v1'),
         ('2025-11-01', 'EMSR848_AOI04_DEL_MONIT01_v1'),
         ('2025-11-04', 'EMSR848_AOI04_DEL_MONIT02_v1')]


def polygons(geometry):
    if geometry.GetGeometryName() == 'POLYGON':
        yield geometry
    else:
        for part in geometry:
            yield from polygons(part)


def multi(geometry):
    result = ogr.Geometry(ogr.wkbMultiPolygon)
    for p in polygons(geometry):
        result.AddGeometry(p)
    return result


def load_shapes(path):
    dataset = ogr.Open(str(path))
    layer = dataset.GetLayer()
    source = layer.GetSpatialRef().Clone()
    source.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    tr = osr.CoordinateTransformation(source, srs(32648))
    result = []
    for f in layer:
        geometry = f.GetGeometryRef().Clone()
        geometry.Transform(tr)
        if not geometry.IsValid():
            geometry = geometry.MakeValid()
        result.append(geometry)
    return result


def make_layer(ds, name, fields, spatial=True):
    layer = ds.CreateLayer(name, srs(32648) if spatial else None,
                           ogr.wkbMultiPolygon if spatial else ogr.wkbNone)
    for key, kind in fields:
        layer.CreateField(ogr.FieldDefn(key, kind))
    return layer


def add(layer, geometry, values):
    feature = ogr.Feature(layer.GetLayerDefn())
    if geometry is not None:
        feature.SetGeometry(multi(geometry))
    for key, value in values.items():
        if value is not None:
            feature.SetField(key, value)
    layer.CreateFeature(feature)


def main():
    records = json.loads((ROOT / 'data/catalogues/selected_acquisitions.json').read_text())
    refs = json.loads((ROOT / 'data/reference/reference_inventory.json').read_text())
    by_id = {p['id']: p for p in refs['products']}
    source = json.loads((ROOT / 'data/processed/communes_wgs84.geojson').read_text(encoding='utf-8'))['features']
    tr = osr.CoordinateTransformation(srs(4326), srs(32648))
    communes = []
    study = ogr.Geometry(ogr.wkbMultiPolygon)
    for f in source:
        geom = ogr.CreateGeometryFromJson(json.dumps(f['geometry']))
        geom.Transform(tr)
        for p in polygons(geom):
            study.AddGeometry(p)
        communes.append((f['properties'], geom))
    study = study.UnionCascaded()
    path = OUT / 'cems_reference_by_date.gpkg'
    driver = ogr.GetDriverByName('GPKG')
    if path.exists():
        driver.DeleteDataSource(str(path))
    ds = driver.CreateDataSource(str(path))
    common_fields = [('acquisition_date_utc', ogr.OFTString), ('acquisition_datetime_utc', ogr.OFTString),
                     ('observation_date_vietnam', ogr.OFTString), ('source_product', ogr.OFTString),
                     ('source_url', ogr.OFTString), ('area_km2', ogr.OFTReal)]
    observed_layer = make_layer(ds, 'observed_extent', common_fields)
    coverage_layer = make_layer(ds, 'analysed_footprint', common_fields)
    row_fields = common_fields[:-1] + [('commune_id', ogr.OFTInteger), ('commune_name', ogr.OFTString),
                     ('commune_area_km2', ogr.OFTReal), ('analysed_area_km2', ogr.OFTReal),
                     ('analysed_percent', ogr.OFTReal), ('cems_observed_km2', ogr.OFTReal),
                     ('observed_percent_of_analysed', ogr.OFTReal), ('assessment_status', ogr.OFTString)]
    comparison_layer = make_layer(ds, 'commune_summary', row_fields)
    metadata_layer = make_layer(ds, 'source_metadata', common_fields[:-1] + [('meaning', ogr.OFTString),
                                 ('coverage_note', ogr.OFTString), ('attribution', ogr.OFTString)], spatial=False)
    rows = []
    checks = []
    for day, product in SPECS:
        record = next(r for r in records if r['datetime_utc'].startswith(day))
        local = (datetime.fromisoformat(record['datetime_utc'].replace('Z', '+00:00')) + timedelta(hours=7)).strftime('%Y-%m-%d')
        values = {'acquisition_date_utc': day, 'acquisition_datetime_utc': record['datetime_utc'],
                  'observation_date_vietnam': local, 'source_product': product, 'source_url': by_id[product]['url']}
        folder = ROOT / 'data/reference' / product
        cover = load_shapes(folder / 'post_event_analysis_coverage.geojson')[0].Intersection(study)
        add(coverage_layer, cover, {**values, 'area_km2': cover.Area() / 1e6})
        source_geometries = load_shapes(next(folder.glob('*observedEventA_v1.shp')))
        all_flood = ogr.Geometry(ogr.wkbMultiPolygon)
        for geometry in source_geometries:
            if not geometry.Intersects(study):
                continue
            clipped = geometry.Intersection(study)
            if clipped.IsEmpty() or clipped.Area() == 0:
                continue
            if not clipped.IsValid():
                clipped = clipped.MakeValid()
            for part in polygons(clipped):
                all_flood.AddGeometry(part)
            add(observed_layer, clipped, {**values, 'area_km2': clipped.Area() / 1e6})
        flood_union = all_flood.UnionCascaded()
        total = 0.0
        for properties, geometry in communes:
            coverage_area = geometry.Intersection(cover).Area() / 1e6 if geometry.Intersects(cover) else 0.0
            flood_area = geometry.Intersection(flood_union).Area() / 1e6 if geometry.Intersects(flood_union) else 0.0
            total += flood_area
            fraction = 100 * coverage_area / (geometry.Area() / 1e6)
            row = {**values, 'commune_id': properties['commune_id'], 'commune_name': properties['commune_name'],
                   'commune_area_km2': geometry.Area() / 1e6, 'analysed_area_km2': coverage_area,
                   'analysed_percent': fraction, 'cems_observed_km2': flood_area if coverage_area > 1e-8 else None,
                   'observed_percent_of_analysed': 100 * flood_area / coverage_area if coverage_area > 1e-8 else None,
                   'assessment_status': 'unassessed' if coverage_area < 1e-8 else 'partially assessed' if fraction < 99.99 else 'assessed'}
            add(comparison_layer, geometry, row)
            rows.append(row)
        add(metadata_layer, None, {**values,
            'meaning': 'CEMS observedEventA: notation Flooded area, obj_desc Coastal flood. Modelled flood extent and depth are excluded.',
            'coverage_note': 'Observed source polygons clipped to supplied study boundary. Analysed footprint is post-event source image footprint intersected with CEMS AOI and supplied study. Empty observation outside coverage is not a dry observation.',
            'attribution': 'Copernicus Emergency Management Service Rapid Mapping EMSR848, European Union 2025. Repackaged and clipped for this study.'})
        assert abs(total - flood_union.Area() / 1e6) < 1e-5
        checks.append({'date_utc': day, 'date_vietnam': local, 'observed_flood_km2': flood_union.Area() / 1e6,
                       'commune_sum_km2': total, 'analysed_study_km2': cover.Area() / 1e6})
        print(json.dumps(checks[-1]), flush=True)
    ds = None
    with (OUT / 'cems_commune_summary.csv').open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (OUT / 'cems_reference_summary.json').write_text(json.dumps({'status': 'official reference polygons clipped to supplied study boundary',
          'not_ground_truth': True, 'original_product_urls': {p: by_id[p]['url'] for _, p in SPECS},
          'dates': checks, 'commune_rows': len(rows), 'notes': [
            'Observed flooded area keeps the source classification; it is not a locally inferred threshold map.',
            'All dates cover 78.39 percent of the user study boundary. Outside assessment coverage is unassessed.',
            'CEMS date metadata inconsistencies are documented in data/reference/reference_inventory.json; catalogue times are supplied here.',
            'No combination with modelled extents, maximum extents or flood depth is made.',
          ]}, indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
