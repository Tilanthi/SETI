#!/usr/bin/env python3
"""r57-L T55 (rules C57-T55, L57-T1) on server, READ-ONLY on the record fine injection npz (r43/rawa/R2/out/inj/main_*.npz,
mode star, not ladder/allchan). For each limit window: refit the record curve (r2_fit fit/m90, verbatim copy as in r56 freq_cls_hyd)
with recovery = rec6 (gate vs record m6) and with recovery at 5.5 := rec6 OR (gT >= 5.5 AND NOT gattr); also agreement of
(gT >= 6 AND NOT gattr) with rec6. Usage: t55_hyd.py KEYS.json OUT.json"""
import glob, json, math, os, sys
for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_v, '1')
import numpy as np
from scipy.optimize import minimize
from scipy.stats import norm

S = '<data>/SETI'
# ---- record fit code (r2_fit.py nll / iso90 / fit, copied verbatim)
def iso90(f, y, q=0.9):
    o = np.argsort(f)
    fs, ys = f[o], y[o].astype(float)
    vals, wts, ends = [], [], []
    for v in ys:
        vals.append(v); wts.append(1.0); ends.append(len(ends))
        while len(vals) > 1 and vals[-2] > vals[-1]:
            v2, w2 = vals.pop(), wts.pop(); ends.pop()
            vals[-1] = (vals[-1] * wts[-1] + v2 * w2) / (wts[-1] + w2); wts[-1] += w2
    fit_ = np.repeat(vals, np.array(wts, int))
    k = np.flatnonzero(fit_ >= q)
    return float(fs[k[0]]) if k.size else float('inf')


def nll(th, lf, y):
    mu, s, A = th
    p = np.clip(A * norm.cdf((lf - mu) / s), 1e-9, 1 - 1e-9)
    return -np.sum(y * np.log(p) + (1 - y) * np.log(1 - p))


def fit(f, y, th0=None):
    lf = np.log(f)
    y = y.astype(float)
    starts = [] if th0 is None else [tuple(th0)]
    if y.any() and not y.all():
        m50 = iso90(f, y, 0.5)
        mu0 = math.log(m50) if np.isfinite(m50) else float(np.median(lf))
    else:
        mu0 = float(np.median(lf))
    for s0 in (0.08, 0.15, 0.3, 0.6):
        starts.append((mu0, s0, 0.999))
    best = None
    for st in starts:
        r = minimize(nll, st, args=(lf, y), method='L-BFGS-B', bounds=[(-3, 5), (0.02, 2.0), (0.3, 1.0)])
        if best is None or r.fun < best.fun:
            best = r
    return best.x




def m90(th, q=0.9):
    mu, s, A = th
    return float(math.exp(mu + s * norm.ppf(q / A))) if A > q + 1e-9 else float('inf')


import csv
TK = json.load(open(sys.argv[1]))
FW = {r['key']: r for r in csv.DictReader(open(S + '/r44/L/s14/out/fit_windows.csv'))}
want = {}
for v in TK.values():
    if v.get('fold_key'):
        want[v['fold_key']] = dict(v, m6_r2c4=float(FW[v['fold_key']]['m6']) if v['fold_key'] in FW else None)
    else:
        want[v['key']] = v
IDX = {}
for p in sorted(glob.glob(S + '/r43/rawa/R2/out/inj/main_*.npz')) + sorted(glob.glob(S + '/r44/L/s14/out/inj/fw_*.npz')):
    try:
        mt = json.loads(str(np.load(p)['meta']))
    except Exception:
        continue
    if mt['key'] in want and not mt.get('ladder') and not mt.get('allchan') and mt.get('mode', 'star') == 'star':
        IDX.setdefault(mt['key'], []).append(p)
OUTR = {}
for k, v in want.items():
    r = dict(cands=IDX.get(k, []), ok=False)
    best = None
    for p in IDX.get(k, []):
        z = np.load(p)
        f, rec6, gT, gattr = z['f'], z['rec6'].astype(bool), z['gT'], z['gattr'].astype(bool)
        m6 = m90(fit(f, rec6))
        g = abs(m6 / v['m6_r2c4'] - 1) if v.get('m6_r2c4') else float('nan')
        if best is None or g < best[0]:
            best = (g, p, f, rec6, gT, gattr, m6)
    if best:
        g, p, f, rec6, gT, gattr, m6 = best
        r55 = rec6 | ((gT >= 5.5) & ~gattr)
        alt6 = (gT >= 6) & ~gattr
        r.update(ok=True, npz=p, n=int(f.size), m90_rec6=m6, m6_record=v.get('m6_r2c4'), gate=g, m90_55=m90(fit(f, r55)),
                 agree_gT6=float(np.mean(alt6 == rec6)), n_rec6=int(rec6.sum()), n_rec55=int(r55.sum()),
                 n_55_attr_hidden=int(((gT >= 5.5) & gattr).sum()))
    OUTR[k] = r
    print(k, r.get('gate'), r.get('m90_rec6'), r.get('m90_55'), flush=True)
json.dump(OUTR, open(sys.argv[2], 'w'), indent=1)
print('done', len(OUTR))
