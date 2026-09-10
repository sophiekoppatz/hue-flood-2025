"""Process completed image downloads incrementally, then calculate flood products."""
import time
from analyze_flood import ROOT,WORK,manifest,make_db,build_baseline,process,db_path

start=time.time(); pending={(r['key'],p) for r in manifest for p in ('vv','vh')}
records={r['key']:r for r in manifest}
while pending:
    progressed=False
    for key,pol in sorted(pending.copy()):
        if db_path(key,pol).exists():pending.remove((key,pol));continue
        if not (WORK/'sentinel1'/f'{key}_{pol}_gamma0_20m.tif').exists():continue
        make_db(records[key],pol);pending.remove((key,pol));progressed=True
    if pending and not progressed:
        if time.time()-start>3600:raise TimeoutError(f'Missing {len(pending)} downloaded rasters after one hour')
        time.sleep(5)
for platform,orbit in sorted(set((r['platform'],r['relative_orbit']) for r in manifest)):
    build_baseline(platform,orbit)
process()
