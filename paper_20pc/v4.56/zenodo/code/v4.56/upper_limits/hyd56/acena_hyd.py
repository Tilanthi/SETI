#!/usr/bin/env python3
"""r56-L L56-R5: α Cen A windows re-injected on α Cen A's OWN product (record r2_inj.py unchanged; same N, seed, fmin/fmax as the record
A key, which read α Cen B's stem). Record fit (r2_fit nll/iso90/fit/m90 copied below) -> m6 new; gate: record npz refit = record m6.
Usage: acena_hyd.py OUTDIR WORKER NWORKERS"""
import glob, json, math, os, subprocess, sys
import numpy as np
S = '<data>/SETI'
OUT, WK, NW = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
os.makedirs(OUT, exist_ok=True)
CFG = json.load(open(S + '/r43/rawa/R2/rb/out/windows_config_t5.json'))
keys = sorted(k for k, w in CFG['windows'].items() if 'alpha Cen A' in k and 'aCenB_' in w['stem'])
mine = [k for j, k in enumerate(keys) if j % NW == WK]
# record fit functions (verbatim copy of r2_fit nll/iso90/fit/m90)
from scipy.optimize import minimize
from scipy.stats import norm


def iso90(f, y, q=0.9):
    o = np.argsort(f); fs, ys = f[o], y[o].astype(float)
    vals, wts = [], []
    for v in ys:
        vals.append(v); wts.append(1.0)
        while len(vals) > 1 and vals[-2] > vals[-1]:
            v2, w2 = vals.pop(), wts.pop()
            vals[-1] = (vals[-1] * wts[-1] + v2 * w2) / (wts[-1] + w2); wts[-1] += w2
    fit_ = np.repeat(vals, np.array(wts, int)); k = np.flatnonzero(fit_ >= q)
    return float(fs[k[0]]) if k.size else float('inf')


def nll(th, lf, y):
    mu, s, A = th
    p = np.clip(A * norm.cdf((lf - mu) / s), 1e-9, 1 - 1e-9)
    return -np.sum(y * np.log(p) + (1 - y) * np.log(1 - p))


def fit(f, y):
    lf = np.log(f); y = y.astype(float); starts = []
    if y.any() and not y.all():
        m50 = iso90(f, y, 0.5); mu0 = math.log(m50) if np.isfinite(m50) else float(np.median(lf))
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


IDX = {}
for p in glob.glob(S + '/r43/rawa/R2/rb/out/inj/t5_*.npz'):
    m = json.loads(str(np.load(p)['meta']))
    IDX[m['key']] = (p, m)
res = {}
for k in mine:
    w = dict(CFG['windows'][k]); w['stem'] = w['stem'].replace('aCenB_', 'aCenA_')
    cfgp = os.path.join(OUT, 'cfg_%d.json' % WK)
    json.dump(dict(windows={k: w}, mask_intervals=CFG['mask_intervals']), open(cfgp, 'w'))
    p0, m0 = IDX[k]
    z0 = np.load(p0)
    outp = os.path.join(OUT, 'acena_%s.npz' % k.split('|')[-1])
    subprocess.run([sys.executable, S + '/r43/rawa/R2/code/r2_inj.py', 'run', cfgp, k, str(z0['f'].size), str(m0['seed']), outp,
                    '--profile', m0['profile'], '--fmin', str(m0['fmin']), '--fmax', str(m0['fmax']), '--L', str(m0['L'])], check=True,
                   stdout=subprocess.DEVNULL)
    z1 = np.load(outp); m1 = json.loads(str(z1['meta']))
    th0 = fit(z0['f'], z0['rec6']); th1 = fit(z1['f'], z1['rec6'])
    res[k] = dict(n=int(z1['f'].size), seed=m0['seed'], m6_record_refit=m90(th0), m6_A=m90(th1), ptrig_B=m0['ptrig'], ptrig_A=m1['ptrig'],
                  M0_B=m0['M0_max_unmasked'], M0_A=m1['M0_max_unmasked'], rec_B=float(z0['rec6'].mean()), rec_A=float(z1['rec6'].mean()))
    print(k, res[k], flush=True)
json.dump(res, open(os.path.join(OUT, 'acena_res_%d.json' % WK), 'w'), indent=1)
print('END', flush=True)
