#!/usr/bin/env python3
"""r40-R2 step 0: find, for every Class A window of the window table, the stored search product OF RECORD
(the extraction whose integrations and noise the catalogue row describes).

Inputs: product indexes made by r2_index.py on both machines (hyd-astra: /data/work/astra-pa/SETI and archive;
astra-climate: /data/paper_build and /data/astra-pa-archive), the deposit's window table and spectral_windows.csv,
and optionally R1's manifest (r40 re-extractions) via extra index files.
Rule (in order):
  1. candidates: same EB, same channel width, band overlap >= 95 per cent of the catalogue window;
  2. re-extracted windows (window_use 're-extracted'): only re-extraction products (path under r39/T7, r39/T2,
     r40/R1); newest R1 first;
  3. otherwise products whose n_int equals the catalogue's and whose per-channel noise agrees to < 0.5 per cent;
     among several (copies/mirrors), prefer hyd-astra, then the shortest path.  A window with no such product
     is reported with the best near match and its reason.
Output CSV (one row per Class A window).
Usage: r2_map.py WSR.csv SPECTRAL_WINDOWS.csv OUT.csv IDX.csv [IDX.csv ...]
"""
import os, sys
import numpy as np, pandas as pd

WSR, SW, OUT = sys.argv[1:4]
P = pd.concat([pd.read_csv(f) for f in sys.argv[4:]], ignore_index=True)
P['reext'] = P.stem.str.contains('/r39/T7/|/r39/T2/|/r40/R1/', regex=True) & ~P.stem.str.contains('/repro/|WRONGSTAR')
P = P[~P.stem.str.contains('/repro/|WRONGSTAR', regex=True)]
w = pd.read_csv(WSR)
sw = pd.read_csv(SW)
assert len(w) == len(sw) and (w.eb.values == sw.eb.values).all()
for c in ('target_id', 'smin_mJy', 'rms_mJy', 'pb_atten', 'n_int', 'chan_width_Hz', 'n_drift_trials', 'array',
          'band', 'dist_pc', 'pb_offset_arcsec'):
    w[c] = sw[c].values
CLS = os.environ.get('R2_CLASS', 'A')          # r40-R2 follow-up: 'B' maps the coarse windows
A = w[w.search_class == CLS]
out = []
for i, r in A.iterrows():
    c = P[(P.eb == r.eb) & (np.abs(P.chanw / r.chan_width_Hz - 1) < 1e-3)].copy()
    ov = (np.minimum(c.hi, r.nu_hi_GHz) - np.maximum(c.lo, r.nu_lo_GHz)) / (r.nu_hi_GHz - r.nu_lo_GHz)
    c = c[ov > 0.95].copy()
    rec = dict(i=i, star=r.star, system=r.system, target_id=r.target_id, eb=r.eb, nu_lo_GHz=r.nu_lo_GHz,
               nu_hi_GHz=r.nu_hi_GHz, array=r['array'], band=r.band, window_use=r.window_use, included=r.included,
               cat_n_int=r.n_int, cat_rms_mJy=r.rms_mJy, n_cand=len(c), host='', stem='', prod_n_int=np.nan,
               rms_ratio=np.nan, reason='')
    if r.window_use == 're-extracted':
        cc = c[c.reext].copy()
        if not len(cc):
            rec['reason'] = 'no re-extraction product'
            out.append(rec); continue
        cc['o'] = np.where(cc.stem.str.contains('/r40/R1/'), 0, 1)
        cc = cc.sort_values(['o', 'mtime'], ascending=[True, False])
    else:
        cc = c[~c.reext].copy()
        if not len(cc):
            rec['reason'] = 'no product'
            out.append(rec); continue
        cc['d'] = np.abs(np.log(cc.rms_mJy / r.rms_mJy))
        cc['nint_ok'] = (cc.n_int == r.n_int) | (not np.isfinite(r.n_int))
        cc['h'] = np.where(cc.host == 'hyd', 0, 1)
        cc['L'] = cc.stem.str.len()
        good = cc[cc.nint_ok & (cc.d < 0.005)]
        if len(good):
            cc = good.sort_values(['h', 'd', 'L'])
        else:
            cc = cc.sort_values(['d'])
            b = cc.iloc[0]
            rec['reason'] = 'no exact match (best: n_int %s vs %s, rms ratio %.3f)' % (b.n_int, r.n_int,
                                                                                      b.rms_mJy / r.rms_mJy)
    b = cc.iloc[0]
    rec.update(host=b.host, stem=b.stem, prod_n_int=b.n_int, rms_ratio=b.rms_mJy / r.rms_mJy, size=b['size'])
    out.append(rec)
O = pd.DataFrame(out)
O.to_csv(OUT, index=False)
print(O.groupby(['window_use', O.reason == '']).size())
print(O[O.reason != ''][['star', 'eb', 'nu_lo_GHz', 'window_use', 'reason']].to_string())
print('host of matched:', O[O.reason == ''].host.value_counts().to_dict())
