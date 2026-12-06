#!/usr/bin/env python3
"""T3 / A5: summarise a5_curvsim.py runs: recovery (campaign rule, T >= 5) on the curved track vs the
paired straight track, pooled over the windows of one planet; P90 by logistic regression in log(f) with a
per-arm fit; paired bootstrap over draws for the ratio.

    python3 a5_curvfit.py OUTJSON run/b_*.json
"""
import json, sys, math
import numpy as np
from scipy.optimize import minimize
out = sys.argv[1]
R = [json.load(open(f)) for f in sys.argv[2:]]
T = []
for r in R:
    for t in r['trials']:
        t = dict(t); t['win'] = r['stem'].split('/')[-1]; T.append(t)
inr = [t for t in T if t['in_range']]
res = dict(n_trials=len(T), n_in_range=len(inr), frac_out_of_range=1 - len(inr) / len(T),
           resid_ch_median=float(np.median([t['resid_ch'] for t in inr])),
           resid_ch_p95=float(np.percentile([t['resid_ch'] for t in inr], 95)),
           resid_ch_max=float(np.max([t['resid_ch'] for t in inr])), windows=sorted({t['win'] for t in T}),
           P_d=R[0]['P_d'], v_kms=R[0]['v_kms'], chanw=R[0]['chanw'], span_s=[r['span'] for r in R])


def fit(f, y):
    x = np.log(f)
    def nll(p):
        z = p[0] + p[1] * x
        q = 1 / (1 + np.exp(-z)); q = np.clip(q, 1e-9, 1 - 1e-9)
        return -np.sum(y * np.log(q) + (1 - y) * np.log(1 - q))
    p = minimize(nll, [0.0, 5.0], method='Nelder-Mead', options=dict(xatol=1e-6, fatol=1e-8, maxiter=4000)).x
    return math.exp((math.log(9) - p[0]) / p[1])


f = np.array([t['f'] for t in inr])
yl = np.array([t['line_T0'] >= 5 for t in inr], float)
yc = np.array([t['curve_T0'] >= 5 for t in inr], float)
p90l, p90c = fit(f, yl), fit(f, yc)
rng = np.random.default_rng(3931)
rat = []
idx = np.arange(len(inr))
for _ in range(400):
    b = rng.choice(idx, idx.size)
    rat.append(fit(f[b], yc[b]) / fit(f[b], yl[b]))
res.update(p90_line=p90l, p90_curve=p90c, ratio=p90c / p90l, ratio_p05=float(np.percentile(rat, 5)),
           ratio_p95=float(np.percentile(rat, 95)))
by = {}
for fv in sorted(set(f)):
    m = f == fv
    by[str(fv)] = dict(n=int(m.sum()), line=float(yl[m].mean()), curve=float(yc[m].mean()),
                       line_only=int(((yl == 1) & (yc == 0) & m).sum()), curve_only=int(((yl == 0) & (yc == 1) & m).sum()))
res['by_rung'] = by
# recovery at the straight-track P90 on the curved track
res['curve_recovery_at_line_p90'] = float(np.interp(p90l, sorted(set(f)), [by[str(v)]['curve'] for v in sorted(set(f))]))
json.dump(res, open(out, 'w'), indent=1)
print(json.dumps({k: v for k, v in res.items() if k != 'by_rung'}, indent=1))
for k, v in by.items():
    print(k, v)
