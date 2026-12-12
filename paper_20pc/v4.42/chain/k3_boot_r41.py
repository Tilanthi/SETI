#!/usr/bin/env python3
r"""k3_boot_r41.py -- r41 WP K3 (referee point 3.3): bootstrap of the per-window recovery curves, for the
best-window selection test.  COMPUTE STEP (run once; ~5 min at 12 processes); its frozen output is read by k3_r41.py.

For every window used for a limit (r2c4/window_limits.csv: window_use 'as published' or 're-extracted', finite UL),
the window's own injection records (r40inputs/R2/frozen/injection_records.csv.gz: amplitude f over the window's
trigger power, rec6 = recovered as an unattributed group with T >= 6) are refitted with R2's curve model and
estimator (r40inputs/R2/code/r2_fit.py: p(f) = A Phi((ln f - mu)/s), Bernoulli ML from several starts; the 90 per
cent multiple m6 = exp(mu + s Phi^-1(0.9/A))), then resampled with replacement NBOOT times (seed 41300000 + row),
each resample refitted (warm start at the full-sample fit, as R2's bootstrap) and its m6 recorded.

  B1 the full-sample refit reproduces R2's m6 for every window (median |ratio-1| < 1e-3; max < 2 per cent)
Output: r41inputs/K3/boot_m6.csv.gz (key, row, b, m6) and r41inputs/K3/boot_meta.json.
    python3 k3_boot_r41.py [NPROC]
"""
import gzip, json, math, os, sys
for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_v, '1')
from multiprocessing import Pool
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.stats import norm

HERE = os.path.dirname(os.path.abspath(__file__))
NBOOT = 300
USE = ('as published', 're-extracted')
OUT = os.path.join(HERE, 'r41inputs', 'K3')
BOUNDS = [(-3, 5), (0.02, 2.0), (0.3, 1.0)]


def nll(th, lf, y):
    mu, s, A = th
    p = np.clip(A * norm.cdf((lf - mu) / s), 1e-9, 1 - 1e-9)
    return -np.sum(y * np.log(p) + (1 - y) * np.log(1 - p))


def iso(f, y, q):
    o = np.argsort(f)
    fs, ys = f[o], y[o].astype(float)
    vals, wts = [], []
    for v in ys:
        vals.append(v); wts.append(1.0)
        while len(vals) > 1 and vals[-2] > vals[-1]:
            v2, w2 = vals.pop(), wts.pop()
            vals[-1] = (vals[-1] * wts[-1] + v2 * w2) / (wts[-1] + w2); wts[-1] += w2
    fit_ = np.repeat(vals, np.array(wts, int))
    k = np.flatnonzero(fit_ >= q)
    return float(fs[k[0]]) if k.size else float('inf')


def fit(f, y):
    """r2_fit.fit: ML from several starts"""
    lf = np.log(f); y = y.astype(float)
    if y.any() and not y.all():
        m50 = iso(f, y, 0.5)
        mu0 = math.log(m50) if np.isfinite(m50) else float(np.median(lf))
    else:
        mu0 = float(np.median(lf))
    best = None
    for s0 in (0.08, 0.15, 0.3, 0.6):
        r = minimize(nll, (mu0, s0, 0.999), args=(lf, y), method='L-BFGS-B', bounds=BOUNDS)
        if best is None or r.fun < best.fun:
            best = r
    return best.x


def fit1(f, y, th0):
    r = minimize(nll, th0, args=(np.log(f), y.astype(float)), method='L-BFGS-B', bounds=BOUNDS)
    return r.x


def m90(th, q=0.9):
    mu, s, A = th
    return float(math.exp(mu + s * norm.ppf(q / A))) if A > q + 1e-9 else float('inf')


def one(args):
    key, row, f, y = args
    th = fit(f, y)
    rng = np.random.default_rng(41300000 + int(row))
    n = f.size
    out = []
    for _ in range(NBOOT):
        j = rng.integers(0, n, n)
        out.append(m90(fit1(f[j], y[j], th)))
    return key, int(row), m90(th), list(th), out


if __name__ == '__main__':
    NP = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    WL = pd.read_csv(os.path.join(HERE, 'r2c4', 'window_limits.csv'))
    WL = WL[WL.window_use.isin(USE) & np.isfinite(WL.ul6_W)]
    R = pd.read_csv(os.path.join(HERE, 'r40inputs', 'R2', 'frozen', 'injection_records.csv.gz'),
                    usecols=['window_row', 'f_over_ptrig', 'rec6'])
    G = {k: g for k, g in R.groupby('window_row')}
    jobs = []
    for r in WL.itertuples():
        g = G[int(r.i)]
        jobs.append((r.key, int(r.i), g.f_over_ptrig.values.astype(float), g.rec6.values.astype(int)))
    with Pool(NP) as P:
        res = P.map(one, jobs, chunksize=1)
    os.makedirs(OUT, exist_ok=True)
    M6 = dict(zip(WL.key, WL.m6))
    rat = np.array([r[2] / M6[r[0]] for r in res if np.isfinite(M6[r[0]]) and np.isfinite(r[2])])
    b1 = dict(median_abs_dev=float(np.median(np.abs(rat - 1))), max_abs_dev=float(np.max(np.abs(rat - 1))), n=int(rat.size))
    print('B1 full-sample refit vs R2 m6:', b1, 'PASS' if b1['median_abs_dev'] < 1e-3 and b1['max_abs_dev'] < 0.02 else 'FAIL')
    with gzip.open(os.path.join(OUT, 'boot_m6.csv.gz'), 'wt') as fh:
        fh.write('key,row,b,m6\n')
        for key, row, m_full, th, out in res:
            fh.write('"%s",%d,-1,%.6g\n' % (key, row, m_full))
            for b, v in enumerate(out):
                fh.write('"%s",%d,%d,%.6g\n' % (key, row, b, v))
    json.dump(dict(generated_by='k3_boot_r41.py', nboot=NBOOT, seed_base=41300000, n_windows=len(res), B1=b1,
                   fits={r[0]: r[3] for r in res}), open(os.path.join(OUT, 'boot_meta.json'), 'w'), indent=1)
    print('k3_boot_r41: %d windows x %d resamples -> %s' % (len(res), NBOOT, OUT))
