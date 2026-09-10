"""Record unsigned public STAC metadata and coverage for suitable Sentinel-1 RTC."""
from common import ROOT, ogr, osr, srs
import requests
import json
import csv
from datetime import datetime, timezone

audit=json.loads((ROOT/'data/processed/aoi_audit.json').read_text(encoding='utf-8'))
query={'collections':'sentinel-1-rtc','bbox':','.join(map(str,audit['bbox_wgs84'])),
       'datetime':'2025-08-01T00:00:00Z/2025-11-30T23:59:59Z','limit':100}
url='https://planetarycomputer.microsoft.com/api/stac/v1/search'
features=[]
while url:
    response=requests.get(url,params=query,timeout=90)
    response.raise_for_status()
    page=response.json()
    features.extend(page['features'])
    links=[x for x in page.get('links',[]) if x['rel']=='next']
    url=links[0]['href'] if links else None
    query=None
output=ROOT/'data/catalogues/sentinel1_rtc_stac.json'
output.write_text(json.dumps({'type':'FeatureCollection','features':features},indent=2),encoding='utf-8')
ds=ogr.Open(str(ROOT/'data/processed/study_area.gpkg'))
area=ds.GetLayer().GetNextFeature().GetGeometryRef().Clone() if False else None
f=ds.GetLayer().GetNextFeature();area=f.GetGeometryRef().Clone()
transform=osr.CoordinateTransformation(srs(4326),srs(32648))
rows=[]
for item in features:
    p=item['properties']
    geom=ogr.CreateGeometryFromJson(json.dumps(item['geometry']));geom.Transform(transform)
    rows.append({'id':item['id'],'datetime':p['datetime'],'platform':p.get('platform'),
                 'orbit_state':p.get('sat:orbit_state'),'relative_orbit':p.get('sat:relative_orbit'),
                 'coverage_pct':round(100*geom.Intersection(area).GetArea()/area.GetArea(),3),
                 'epsg':p.get('proj:epsg'), 'polarizations':','.join(p.get('sar:polarizations',[]))})
rows.sort(key=lambda x:x['datetime'])
with (ROOT/'data/catalogues/sentinel1_acquisitions.csv').open('w',encoding='utf-8-sig',newline='') as stream:
    writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
print('Items:',len(rows))
for r in rows:
    print(r['datetime'],r['platform'],r['orbit_state'],r['relative_orbit'],r['coverage_pct'],r['id'])
