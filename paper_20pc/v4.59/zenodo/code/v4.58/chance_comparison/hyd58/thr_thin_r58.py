#!/usr/bin/env python3
"""r58-N N58-4 repeat-threshold check (server, 1 process, READ-ONLY). T_fw by the record o52_sum rule (prod_e F_e(T) = 0.95,
F_e = plotting-position CDF of observation e's blank-sky interval maxima, reference A if present else B), computed (i) from all
references (must reproduce the record sum_o53 / Vega sum) and (ii) with reference A thinned to positions >= 2 synthesised beams apart
(greedy in probe-index order; positions and beam from the observation's own <stem>.lobo.json). Reference B (16 controls) unchanged.
Usage: thr_thin_r58.py OUT.json"""
import glob
import json
import math
import sys

import numpy as np

S = '<data>/SETI'
SETS = [('r53', S + '/r53/V/out', ['61 Vir', 'HD 23484', 'HD 14055', 'HD 172555', 'HD 10647', 'HD 161868'], S + '/r53/V/sum_o53.json'),
        ('vega', S + '/r56/v/vega/out', ['Vega'], None)]


def cdf_fn(ref):                      # verbatim o52_sum.py
    x = np.sort(np.asarray(ref, float))
    n = x.size
    Fx = (np.arange(1, n + 1) - 0.5) / n
    top = 1.0 - 1.0 / (2 * (n + 1))
    xs = np.concatenate([x, [x[-1] + 0.5]])
    Fs = np.concatenate([np.minimum(Fx, top), [1.0]])
    Fs[-2] = top

    def F(t):
        if t < xs[0]:
            return 0.0
        return float(np.interp(t, xs, Fs))
    return F


def tfw(refs):
    Fs = [cdf_fn(r) for r in refs]
    lo, hi = 3.0, 12.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        p = math.prod(F(mid) for F in Fs)
        lo, hi = (mid, hi) if p < 0.95 else (lo, mid)
    return hi


def thin(stem, n):
    d = json.load(open(stem + '.lobo.json'))
    nm = d['names']
    idx = [i for i, x in enumerate(nm) if x.startswith('probe')]
    assert len(idx) == n, (stem, len(idx), n)
    xy = np.c_[np.asarray(d['dl'], float)[idx], np.asarray(d['dm'], float)[idx]] / d['syn_arcsec']
    kept = []
    for k in range(n):
        if all(math.hypot(*(xy[k] - xy[j])) >= 2.0 for j in kept):
            kept.append(k)
    return np.array(kept, int), float(d['syn_arcsec'])


res = {}
for tag, od, stars, sumf in SETS:
    rec = json.load(open(sumf)) if sumf else None
    for s in stars:
        fs = sorted(glob.glob('%s/%s_*_o.json' % (od, s.replace(' ', ''))))
        D = [json.load(open(f)) for f in fs]
        ok = [d for d in D if d['status'] == 'ok']
        full, thn, info = [], [], []
        for d in ok:
            if d['refA'] is not None:
                ra = np.asarray(d['refA'], float)
                k, syn = thin(d['stem'], ra.size)
                full.append(ra)
                thn.append(ra[k])
                info.append(dict(eb=d['eb'], ref='A', n=int(ra.size), kept=int(k.size), syn=syn))
            else:
                rb = np.asarray(d['refB'], float)
                full.append(rb)
                thn.append(rb)
                info.append(dict(eb=d['eb'], ref='B', n=int(rb.size), kept=int(rb.size)))
        a, b = tfw(full), tfw(thn)
        res[s] = dict(T_fw_all=a, T_fw_thin=b, delta=b - a, record=(rec[s]['T_fw'] if rec else None), n_ok=len(ok), per=info)
        print('%-10s T_fw all %.3f (record %s) thinned %.3f  delta %+.3f  obs %d' % (s, a, '%.3f' % rec[s]['T_fw'] if rec else '-', b, b - a, len(ok)),
              flush=True)
json.dump(res, open(sys.argv[1], 'w'), indent=1)
