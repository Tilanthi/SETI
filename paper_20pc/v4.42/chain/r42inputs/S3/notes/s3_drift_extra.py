#!/usr/bin/env python3
"""r42-S3: read the drift of the window peak (= the crossing) from search result jsons whose drift no chain record
holds (HD 61005 x2, CP-72 2713 X502d, HD 14055 refresh X1663b/X17039; AU Mic X319 and HR 1010 X1345 as a check of
r1_windows.csv).  Run on hyd-astra from /data/work/astra-pa/SETI; writes JSON to stdout (-> r42inputs/S3/drift_extra_s3.json)."""
import json,hashlib
P=[('HD 61005','r37/a1/data/data/paper_build/r29_extract/stage/targets_B/GaiaDR3_5592237639209047424_B10_EB_X5257/products/A002_X11d9ce7_X5257_spw0'),
('HD 61005','r37/a1/data/data/paper_build/r29_extract/stage/targets_B/GaiaDR3_5592237639209047424_B10_EB_X5257/products/A002_X11d9ce7_X5257_spw5'),
('CP-72 2713','r37/a1/data/data/paper_build/r29_extract/stage/targets_B/CP-72_2713_EB2_EB_X502d/products/A002_Xff0235_X502d_spw3'),
('HD 14055','targets/HD14055_B7_EB_X1663b/products/A002_X117d38c_X1663b_spw2'),
('HD 14055','targets/HD14055_B7_EB_X17039/products/A002_X117d38c_X17039_spw3'),
('AU Mic','r40/R1/targets/AUMic_A002_Xa42f75_X319/products/A002_Xa42f75_X319_spw0'),
('HR 1010','r40/R1/targets/HR1010_A002_Xc66ce1_X1345/products/A002_Xc66ce1_X1345_spw0')]
out=[]
for s,p in P:
    f=p+'_result.json'; b=open(f,'rb').read(); d=json.loads(b)
    out.append(dict(star=s, eb=p.split('/')[-1].rsplit('_spw',1)[0], product='/data/work/astra-pa/SETI/'+f, sha256=hashlib.sha256(b).hexdigest(),
        f_topo_GHz=d['star_peak_freq_GHz'], T=d['star_peak_snr'], drift_Hz_s=d['star_peak_drift_Hz_s'], drift_step_Hz_s=d.get('drift_step_Hz_s'), drift_max_Hz_s=d.get('drift_max_Hz_s'), chanwidth_Hz=d['chanwidth_Hz']))
print(json.dumps(dict(doc='r42-S3: drift of the window peak (= the crossing) read from the search result json of products whose drift no chain record holds; read on hyd-astra 2026-12-09 by s3 (code/S3/s3_drift_extra.py)', host='hyd-astra', rows=out), indent=1))
