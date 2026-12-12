#!/usr/bin/env python3
"""r42-S1 (WP-A4.2): c_vis without the visibility-campaign windows that were not read at the star.

The stored-spectra -> visibilities factor c_vis (R2 r2_fit.validation(), pooled LOC6 ladder P90 ratio vis/dyn over
the 49 windows of the visibility campaign, window bootstrap seed 40230002, 1000 resamples) is recomputed
  (a) on all 49 windows (must reproduce R2's validation.json), and
  (b) without the windows whose window_use is not 'as published' / 're-extracted' (the windows not read at the
      star; 11 of the 49 in the v4.41 hand-off).
Same estimator, same code (copied from r2_fit.py, lines 148-201), read-only on the R2 products.
Usage: cvis_s1.py CONFIG.json INJDIR TRIALS.csv WINDOW_LIMITS.csv R2_VALIDATION.json OUT.json
"""
import glob, json, os, sys
import numpy as np
import pandas as pd

CFG, INJ, TRIALS, WLIM, VALJ, OUTJ = sys.argv[1:7]
C = json.load(open(CFG))['windows']
WU = dict(pd.read_csv(WLIM)[['key', 'window_use']].values)
USE = ('as published', 're-extracted')


def ladder_p90(f, y):
    rungs = np.unique(f)
    p = np.array([y[f == a].mean() for a in rungs])
    p = np.maximum.accumulate(p)
    if p[-1] < 0.9:
        return float('inf')
    return float(np.exp(np.interp(0.9, p, np.log(rungs))))


t_all = pd.read_csv(TRIALS)
t_all = t_all[t_all.amp_over_trigger < 20]
vk = sorted(glob.glob(os.path.join(INJ, 'valk_*.npz')))
W = []
for p in vk:
    z = np.load(p); m = json.loads(str(z['meta'])); w = C[m['key']]
    tt = t_all[(t_all.eb == w['eb']) & ((t_all.window_nu_lo_GHz - w['nu_lo_GHz']).abs() < 1e-3)]
    W.append(dict(key=m['key'], f=z['f'], l5=z['loc'] >= 5, l6=z['loc'] >= 6, t=tt, use=WU.get(m['key'], '?')))


def cvis(sel, nb=1000, seed=40230002):
    ws = [W[j] for j in sel]
    t = pd.concat([w['t'] for w in ws])
    F = np.concatenate([w['f'] for w in ws]); L5 = np.concatenate([w['l5'] for w in ws]); L6 = np.concatenate([w['l6'] for w in ws])
    vis5 = ladder_p90(t.amp_over_trigger.values, t.reached_trigger.values == 1)
    vis6 = ladder_p90(t.amp_over_trigger.values, t.rec_statistic.values >= 6)
    dyn5 = ladder_p90(F, L5); dyn6 = ladder_p90(F, L6)
    rng = np.random.default_rng(seed)
    b5, b6 = [], []
    for _ in range(nb):
        s = rng.integers(0, len(ws), len(ws))
        tv = pd.concat([ws[k]['t'] for k in s])
        Fb = np.concatenate([ws[k]['f'] for k in s])
        b5.append(ladder_p90(tv.amp_over_trigger.values, tv.reached_trigger.values == 1) /
                  ladder_p90(Fb, np.concatenate([ws[k]['l5'] for k in s])))
        b6.append(ladder_p90(tv.amp_over_trigger.values, tv.rec_statistic.values >= 6) /
                  ladder_p90(Fb, np.concatenate([ws[k]['l6'] for k in s])))
    return dict(n_windows=len(ws), n_trials_vis=int(len(t)), vis_p90_loc6=vis6, dyn_p90_loc6=dyn6, ratio6=vis6 / dyn6,
                ratio6_lo=float(np.percentile(b6, 5)), ratio6_hi=float(np.percentile(b6, 95)), ratio6_sd=float(np.std(b6)),
                vis_p90_loc5=vis5, dyn_p90_loc5=dyn5, ratio5=vis5 / dyn5,
                ratio5_lo=float(np.percentile(b5, 5)), ratio5_hi=float(np.percentile(b5, 95)))


R2V = json.load(open(VALJ))
v = R2V.get('validation', R2V)
allw = cvis(range(len(W)))
keep = [j for j, w in enumerate(W) if w['use'] in USE]
atst = cvis(keep)
res = dict(all=allw, at_star=atst, n_trials_total=int(len(t_all)),
           n_trials_in_windows=int(sum(len(w['t']) for w in W)),
           excluded=[w['key'] for w in W if w['use'] not in USE],
           excluded_use={w['key']: w['use'] for w in W if w['use'] not in USE},
           reproduces_R2=dict(ratio6=[allw['ratio6'], v['ratio6']], ratio6_lo=[allw['ratio6_lo'], v['ratio6_lo']],
                              ratio6_hi=[allw['ratio6_hi'], v['ratio6_hi']]))
json.dump(res, open(OUTJ, 'w'), indent=1, default=float)
print(json.dumps(res['reproduces_R2']), 'at star:', atst['ratio6'], atst['ratio6_lo'], atst['ratio6_hi'], atst['n_windows'])
