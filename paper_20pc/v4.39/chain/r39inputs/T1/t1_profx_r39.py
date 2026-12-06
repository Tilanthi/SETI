#!/usr/bin/env python3
"""r39-T1: freeze, from the RETAINED per-channel profiles (star + 8 control positions; the files anycell_r36.json
was frozen from, sha256-checked), what A1/A2/A3 need:
  per position: every channel with T >= 4.0 (channel, T [, drift for the star]); the T statistics over the window's
  channels excluding +-5 channels around every group at T >= 5 (n, sum, sum of squares, n in 4 <= T < 5);
  per window: nch, the frequency of every listed channel.
    python3 t1_profx_r39.py jobs.json out.json [path_from path_to]
"""
import hashlib
import json
import sys

import numpy as np

jobs = json.load(open(sys.argv[1]))
sub = (sys.argv[3], sys.argv[4]) if len(sys.argv) > 4 else None
LOW, TRIG, EXCL = 4.0, 5.0, 5


def stats(row):
    above = np.flatnonzero(row >= TRIG)
    keep = np.ones(row.size, bool)
    for c in above:
        keep[max(0, c - EXCL):c + EXCL + 1] = False
    x = row[keep].astype(np.float64)
    return dict(n=int(x.size), s=float(x.sum()), ss=float((x * x).sum()),
                n45=int(((x >= 4.0) & (x < 5.0)).sum()), n35=int(((x >= 3.5) & (x < 5.0)).sum()),
                n3=int(((x >= 3.0) & (x < 5.0)).sum()))


out, miss = [], []
for j in jobs:
    p = j['path']
    if sub and p.startswith(sub[0]):
        p = sub[1] + p[len(sub[0]):]
    try:
        raw = open(p, 'rb').read()
    except OSError:
        miss.append(j['key'])
        continue
    ok = hashlib.sha256(raw).hexdigest() == j['sha']
    z = np.load(p, allow_pickle=True)
    star = np.asarray(z['star'], float)
    ctrl = np.asarray(z['ctrl'], float)
    sdr = np.asarray(z['star_drift'], float)
    fr = np.asarray(z['freqs'], float) / 1e9
    sel = sorted(set(np.flatnonzero(star >= LOW).tolist()) | set(np.flatnonzero((ctrl >= LOW).any(axis=0)).tolist()))
    rec = dict(key=j['key'], sha_ok=bool(ok), nch=int(star.size), nint=int(z['nint']) if 'nint' in z.files else None,
               chanw=float(z['chanw']) if 'chanw' in z.files else None,
               n_drift=int(z['n_drift']) if 'n_drift' in z.files else None,
               f0=float(fr[0]), f1=float(fr[-1]),
               freq={int(c): float(fr[c]) for c in sel},
               star=dict(hi=[[int(c), float(star[c]), float(sdr[c])] for c in np.flatnonzero(star >= LOW)],
                         st=stats(star), peak=float(star.max()), peak_chan=int(star.argmax())),
               ctrl=[dict(hi=[[int(c), float(r[c])] for c in np.flatnonzero(r >= LOW)], st=stats(r),
                          peak=float(r.max()), peak_chan=int(r.argmax())) for r in ctrl])
    out.append(rec)
json.dump(dict(n=len(out), missing=miss, low=LOW, excl=EXCL, windows=out), open(sys.argv[2], 'w'))
print(len(out), 'windows;', len(miss), 'missing;', sum(not r['sha_ok'] for r in out), 'sha mismatches')
