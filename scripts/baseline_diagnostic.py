"""Held-out baseline detections measure background instability, not map accuracy."""
from analyze_flood import ROOT,WORK,manifest,db,read,clean,write_csv
import numpy as np
import warnings,json

ids=read(WORK/'commune_id_20m.tif');inside=ids>0
wc=read(WORK/'ancillary/worldcover_2021_20m.tif');slope=read(WORK/'ancillary/slope_degrees_20m.tif')
rows=[]
for platform,orbit in sorted(set((r['platform'],r['relative_orbit']) for r in manifest)):
    records=sorted([r for r in manifest if r['role']=='baseline' and r['platform']==platform and r['relative_orbit']==orbit],key=lambda r:r['datetime_utc'])
    heldout=records[-1];train=records[:-1]
    vvstack=np.stack([db(r['key'],'vv') for r in train]);vhstack=np.stack([db(r['key'],'vh') for r in train])
    good=np.isfinite(vvstack)&np.isfinite(vhstack);count=good.sum(axis=0)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning);base=np.nanmedian(vvstack,axis=0)
    water=(count>=2)&(((vvstack<-17)&(vhstack<-23)&good).sum(axis=0)>=np.ceil(count*2/3))
    vv=db(heldout['key'],'vv');vh=db(heldout['key'],'vh')
    eligible=inside&(count>=2)&(~water)&(wc!=80)&(wc>0)&(slope>=0)&(slope<=5)&np.isfinite(vv)&np.isfinite(vh)
    detected=clean(eligible&(vv<-16)&(vh<-22)&(base-vv>=3))
    rows.append({'platform':platform,'relative_orbit':orbit,'held_out_date_utc':heldout['datetime_utc'],
        'training_dates':';'.join(r['key'][:10] for r in train),'eligible_km2':np.count_nonzero(eligible)*.0004,
        'background_detection_km2':np.count_nonzero(detected)*.0004,
        'background_detection_pct_of_eligible':100*np.count_nonzero(detected)/max(1,np.count_nonzero(eligible)),
        'interpretation':'Background change diagnostic; not known-dry truth, not an accuracy estimate'})
    print(rows[-1],flush=True)
write_csv(ROOT/'outputs/baseline_holdout_diagnostic.csv',rows)
