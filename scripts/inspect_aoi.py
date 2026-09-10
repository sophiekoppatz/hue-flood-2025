"""Validate the supplied commune file and export clean, metric study boundaries."""
from common import ROOT, ogr, osr, srs
import json
import csv
import hashlib

src = ogr.Open(str(ROOT / 'Hue_Commune_2025.shp'))
layer = src.GetLayer()
source_srs = layer.GetSpatialRef().Clone()
source_srs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
transform = osr.CoordinateTransformation(source_srs, srs(32648))
rows, features, union = [], [], None
for f in layer:
    geom = f.GetGeometryRef().Clone()
    valid_before = bool(geom.IsValid())
    if not valid_before:
        geom = geom.MakeValid()
    geographic = geom.Clone()
    geom.Transform(transform)
    rows.append({'commune_id': f.GetField('OBJECTID_1'), 'commune_name': f.GetField('Name_After'),
                 'area_km2': geom.GetArea() / 1e6, 'valid_original': valid_before})
    features.append({'type': 'Feature', 'properties': rows[-1], 'geometry': json.loads(geographic.ExportToJson())})
    union = geom.Clone() if union is None else union.Union(geom)
out = ROOT / 'data/processed'
(out / 'communes_wgs84.geojson').write_text(json.dumps({'type':'FeatureCollection','features':features},ensure_ascii=False), encoding='utf-8')
gdal_driver = ogr.GetDriverByName('GPKG')
path = out / 'study_area.gpkg'
if path.exists():
    gdal_driver.DeleteDataSource(str(path))
dst = gdal_driver.CreateDataSource(str(path))
outlayer = dst.CreateLayer('study_area', srs(32648), ogr.wkbMultiPolygon)
record = ogr.Feature(outlayer.GetLayerDefn())
record.SetGeometry(ogr.ForceToMultiPolygon(union))
outlayer.CreateFeature(record)
dst = None
with (out / 'commune_areas.csv').open('w',encoding='utf-8-sig',newline='') as stream:
    writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
extent = layer.GetExtent()
summary = {'communes':len(rows), 'bbox_wgs84':[extent[0],extent[2],extent[1],extent[3]],
           'projected_crs':'EPSG:32648', 'union_area_km2':union.GetArea()/1e6,
           'sum_commune_area_km2':sum(r['area_km2'] for r in rows),
           'overlap_km2':sum(r['area_km2'] for r in rows)-union.GetArea()/1e6,
           'invalid_original_features':[r for r in rows if not r['valid_original']],
           'source_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in ROOT.glob('Hue_Commune_2025.*') if not p.name.endswith('.lock')},
           'notes':['Original Shape_Area field is in square degrees; areas recalculated in UTM zone 48N.',
                    'Original score, fire and landscape attributes are not used as flood observations.']}
(out / 'aoi_audit.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps(summary,indent=2,ensure_ascii=True))
