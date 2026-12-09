#!/usr/bin/env python3
"""r37-A2: is the near/far-from-grid difference in the DEPOSITED visibility-domain
trials significant?  Two tests on injection_trials.csv (positive control excluded):
 (1) Cochran-Mantel-Haenszel over window x rung strata: far (m>=0.25) vs near hits;
 (2) logistic regression  logit p = a_w + g_w ln(amp) + beta * m  (window-specific
     intercept and slope, one common grid-offset coefficient), IRLS; beta's SE;
     converted to the power factor needed at the 90 % point for m=0.5 vs m=0:
     exp(beta*0.5/g_med), and averaged over continuous m (uniform 0..0.5) vs m=0.
Same for the dynamic-spectrum continuous arm if a trials CSV is given.
Usage: a2_gridlogit.py [dynsim_trials.csv]"""
import csv, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
DEP = os.environ.get('A2_DEP', '/workspace/SETI/paper_20pc/v4.36/chain/ALMA_Technosignatures_40pc/sensitivity')
OUT = os.environ.get('A2_OUT', '/workspace/SETI/referee_r37/results/A2_drift')
meta = json.load(open(os.path.join(OUT, 'win49_meta.json')))


def m_of(w, d):
    st, dm = meta[w]['drift_step_Hz_s'], meta[w]['drift_max_Hz_s']
    g = np.arange(-dm, dm + st, st)
    return float(np.min(np.abs(g - d)) / st)


def analyse(T, label):
    T = [t for t in T if t[1] != 20.0]
    # CMH
    S = {}
    for w, a, m, h in T:
        S.setdefault((w, a), []).append((m >= 0.25, h))
    O = E = V = 0.0
    for v in S.values():
        n = len(v); x = sum(h for _, h in v); nf = sum(f for f, _ in v)
        if n < 2 or x in (0, n) or nf in (0, n):
            continue
        of = sum(h for f, h in v if f)
        O += of; E += nf * x / n; V += nf * (n - nf) * x * (n - x) / (n * n * (n - 1))
    z = (O - E) / math.sqrt(V)
    # logistic with window effects
    wins = sorted({t[0] for t in T}); wi = {w: i for i, w in enumerate(wins)}; nw = len(wins)
    X = np.zeros((len(T), 2 * nw + 1)); y = np.zeros(len(T))
    for j, (w, a, m, h) in enumerate(T):
        X[j, wi[w]] = 1; X[j, nw + wi[w]] = math.log(a); X[j, -1] = m; y[j] = h
    b = np.zeros(X.shape[1])
    for it in range(100):
        eta = np.clip(X @ b, -30, 30); p = 1 / (1 + np.exp(-eta))
        Wt = p * (1 - p) + 1e-9
        H = X.T @ (X * Wt[:, None]) + 1e-6 * np.eye(X.shape[1])
        g = X.T @ (y - p)
        step = np.linalg.solve(H, g)
        b += step
        if np.max(np.abs(step)) < 1e-8:
            break
    cov = np.linalg.inv(H)
    beta, se = b[-1], math.sqrt(cov[-1, -1])
    gam = np.median(b[nw:2 * nw])
    # at fixed p, ln(amp) shift = -beta*m/gamma
    f_mid = math.exp(beta * 0.5 / gam * -1) ** -1 if gam else None
    f_mid = math.exp(-beta * 0.5 / gam)  # amp factor needed at m=0.5 relative to m=0
    f_avg = math.exp(-beta * 0.25 / gam)  # uniform m: mean m = 0.25 (linear in ln amp)
    r = dict(label=label, n=len(T), cmh_O_minus_E=O - E, cmh_z=z, beta=beta, beta_se=se, beta_z=beta / se,
             gamma_median=float(gam), amp_factor_m05_vs_m0=f_mid, amp_factor_continuous_vs_m0=f_avg,
             amp_factor_m05_1sigma=[math.exp(-(beta + se) * 0.5 / gam), math.exp(-(beta - se) * 0.5 / gam)],
             amp_factor_cont_1sigma=[math.exp(-(beta + se) * 0.25 / gam), math.exp(-(beta - se) * 0.25 / gam)])
    print(json.dumps(r, indent=1))
    return r


rows = list(csv.DictReader(open(os.path.join(DEP, 'injection_trials.csv'))))
T = [(r['window_tag'], float(r['amp_over_trigger']), m_of(r['window_tag'], float(r['inj_drift_Hz_s'])),
      r['reached_trigger'] == '1') for r in rows]
res = {'visibility_deposited': analyse(T, 'deposited visibility-domain trials (continuous drift)')}
if len(sys.argv) > 1:
    import gzip
    D = list(csv.DictReader(gzip.open(sys.argv[1], 'rt') if sys.argv[1].endswith('.gz') else open(sys.argv[1])))
    T2 = [(r['window_tag'], float(r['f']), float(r['m']), float(r['cont_k399_T0']) >= 5) for r in D]
    res['dynsim_cont_k399_T0'] = analyse(T2, 'dynamic-spectrum continuous arm, k399, campaign rule')
json.dump(res, open(os.path.join(OUT, 'gridlogit.json'), 'w'), indent=1)
