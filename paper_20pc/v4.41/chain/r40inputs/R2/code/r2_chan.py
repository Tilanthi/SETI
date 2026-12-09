#!/usr/bin/env python3
"""r40-R2: per-channel tables of every Class A window (for q(P, nu) and the prevalence): topocentric and stellar-frame
frequency of each searched channel, attribution mask, local trigger power over the window's P_trig, M0 at the star.
Usage: r2_chan.py CONFIG.json OUT.json   (incremental: entries whose product is unchanged are kept)"""
import json, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2_inj as R

C = json.load(open(sys.argv[1]))
old = json.load(open(sys.argv[2])) if os.path.exists(sys.argv[2]) else {}
out = {}
for k, w in C['windows'].items():
    if k in old and old[k].get('stem') == w['stem']:          # incremental: same product as before
        out[k] = old[k]
        continue
    mode = 'ctrl' if '/r39/T2/record/' in w['stem'] else 'star'
    try:
        D = R.prepare(w, C['mask_intervals'], mode)
    except Exception as e:
        print('FAIL', k, e, flush=True)
        continue
    out[k] = dict(freq_GHz=(D['freqs'] / 1e9).tolist(), nu_star_GHz=D['nu_star'].tolist(),
                  masked=D['masked'].astype(int).tolist(), ploc_rel=(D['ploc'] / D['ptrig']).tolist(),
                  M0=np.round(D['M0'], 4).tolist(), ptrig=D['ptrig'], chanw=D['chanw'], dmax=D['dmax'],
                  span=D['span'], nint=D['nint'], n_drift=len(D['drifts']), t0=float(D['t'][0]),
                  sgn=D['sgn'], mode=mode, stem=w['stem'])
    print(k, 'ok', flush=True)
json.dump(out, open(sys.argv[2], 'w'))
