#!/usr/bin/env python3
"""r51-N independent recompute (rules_r51 N51-4). Fresh code: does NOT import n49lib / n48_core / n50lib / n_r50.
p_pre_5.00_sib / p_pre_5.50_sib, rows with stored channels and no line emission at the star) and the per-window strongest off-line
T at the star exported by n_r51.py (results/N/perwindow_n51.csv).
Computes: sample size, observed counts, expected counts, exact Poisson-binomial P(>=obs) (no bootstrap), an own bootstrap over
observations (seed 5130, 4000 draws: 2.5/97.5 percentiles of the expectation and the bootstrap-averaged P, each window's count in a
draw being Binomial(multiplicity, p)). Compares with n_r51.json. Writes results/N/reimpl_n51.json.
Run: python3 reimpl_n51.py"""
import csv
import json
import math

import numpy as np

R50X = '<work>/SETI/review_r50/results/X/linefreq_rates_r50.csv'
OUT = '<work>/SETI/review_r51/results/N'


def truthy(s):
    return s.strip().lower() in ('true', '1', 'yes')


rows = [r for r in csv.DictReader(open(R50X)) if truthy(r['has_channels']) and not truthy(r['excluded_E1'])]
obsT = {}
for r in csv.DictReader(open(OUT + '/perwindow_n51.csv')):
    obsT[(r['eb'], round(float(r['lo']), 3), r['star'])] = float(r['T_star_offline']) if r['T_star_offline'] else None
keys = [(r['eb'], round(float(r['lo']), 3), r['star']) for r in rows]   # TWA 3A has two positions in one EB
assert len(set(keys)) == len(keys)
assert set(keys) == set(obsT), (len(set(keys) - set(obsT)), len(set(obsT) - set(keys)))
ebs = sorted({k[0] for k in keys})
ebi = np.array([ebs.index(k[0]) for k in keys])


def pmf_pb(ps):
    """exact distribution of a sum of independent Bernoulli(p) by sequential convolution."""
    d = np.array([1.0])
    for p in ps:
        d = np.convolve(d, [1 - p, p])
    return d


rng = np.random.default_rng(5130)
NB = 4000
draw = rng.integers(0, len(ebs), (NB, len(ebs)))
mult_eb = np.stack([np.bincount(d, minlength=len(ebs)) for d in draw])       # (NB, nEB)
mult = mult_eb[:, ebi]                                                        # (NB, nwin)
RES = dict(n_windows=len(rows), n_obs=len(ebs))
CAP = 200
for th, col in ((5.0, 'p_pre_5.00_sib'), (5.5, 'p_pre_5.50_sib')):
    p = np.array([float(r[col]) for r in rows])
    o = sum(1 for k in keys if obsT[k] is not None and obsT[k] >= th - 1e-9)
    exact = float(pmf_pb(p)[o:].sum())
    e_draw = (mult * p).sum(1)
    # bootstrap-averaged P: per draw, window count ~ Binomial(m, p); build the distribution by convolution of binomial pmfs
    S = np.zeros((NB, CAP + 1))
    S[:, 0] = 1.0
    mmax = int(mult.max())
    for j, pj in enumerate(p):
        m = mult[:, j]
        new = np.zeros_like(S)
        for mm in np.unique(m):
            sel = m == mm
            pm = np.array([math.comb(int(mm), x) * pj ** x * (1 - pj) ** (int(mm) - x) for x in range(int(mm) + 1)])
            blk = S[sel]
            acc = np.zeros_like(blk)
            for x, w in enumerate(pm):
                acc[:, x:] += w * blk[:, :CAP + 1 - x]
            new[sel] = acc
        S = new
    p_boot = float((1 - S[:, :o].sum(1)).mean())
    RES['%.2f' % th] = dict(obs=o, exp=float(p.sum()), lo=float(np.percentile(e_draw, 2.5)), hi=float(np.percentile(e_draw, 97.5)),
                            P_exact=exact, P_boot=p_boot, mmax=mmax)
    print('REIMPL T>=%.2f: %d windows, found %d, expected %.3f (bootstrap %.2f-%.2f), P exact %.4f, P bootstrap-averaged %.4f'
          % (th, len(rows), o, p.sum(), RES['%.2f' % th]['lo'], RES['%.2f' % th]['hi'], exact, p_boot))

G = json.load(open(OUT + '/n_r51.json'))['statsample']
CMP = {}
ok = G['windows'] == RES['n_windows']
for th, g in (('5.00', G['feat']), ('5.50', G['peak'])):
    r = RES[th]
    c = dict(obs=(r['obs'], g['found']), exp=(r['exp'], g['exp']), lo=(r['lo'], g['lo']), hi=(r['hi'], g['hi']), P=(r['P_boot'], g['P']))
    good = r['obs'] == g['found'] and abs(r['exp'] - g['exp']) < 0.05 and abs(r['P_boot'] - g['P']) < 0.01
    c['pass'] = bool(good)
    ok = ok and good
    CMP[th] = c
    print('compare T>=%s:' % th, {k: (round(a, 4), round(b, 4)) if isinstance(a, float) else (a, b) for k, (a, b) in
                                  ((k, v) for k, v in c.items() if k != 'pass')}, 'PASS' if good else 'FAIL')
RES['compare'] = CMP
RES['pass'] = bool(ok)
json.dump(RES, open(OUT + '/reimpl_n51.json', 'w'), indent=1)
print('REIMPL overall:', 'PASS' if ok else 'FAIL')
