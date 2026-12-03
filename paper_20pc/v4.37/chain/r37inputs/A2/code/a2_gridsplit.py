#!/usr/bin/env python3
"""r37-A2 step 1: where did the deposited Class A injections put their drifts
relative to each window's search grid, and does recovery depend on it?

Reads (no cluster access needed):
  deposit sensitivity/injection_trials.csv  (10,332 trials, 49 windows; the
      trials completeness.py turns into the class factor 2.99)
  results/A2_drift/win49_meta.json           (each window's search product
      _result.json: drift_step_Hz_s, drift_max_Hz_s, time_span_s; pulled from
      hyd-astra /data/work/astra-pa/SETI/targets/*/products)

For every trial: grid offset m = |drift - nearest trial| / step in [0, 0.5]
(0 = exactly on a trial, 0.5 = midway).  The search grid is
arange(-dmax, dmax + step, step) exactly as seti_drift_search_generic.py.

Outputs results/A2_drift/gridsplit.json:
  * distribution of m (uniform => injections drew drift continuously)
  * the class factor (same estimator as completeness.py: pooled fraction
    reaching trigger per rung, first 0.9 crossing, linear interpolation)
    for near-grid (m < 0.25) and far-from-grid (m >= 0.25) halves, and for
    the quartiles m<0.125 / m>=0.375, with a by-window bootstrap of the ratio.
"""
import csv, json, math, os, random, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
R37 = os.path.abspath(os.path.join(HERE, '..', '..'))
DEP = '/workspace/SETI/paper_20pc/v4.36/chain/ALMA_Technosignatures_40pc/sensitivity'
OUT = os.path.join(R37, 'results', 'A2_drift')
meta = json.load(open(os.path.join(OUT, 'win49_meta.json')))
rows = list(csv.DictReader(open(os.path.join(DEP, 'injection_trials.csv'))))
par = {r['parameter']: r['value'] for r in csv.DictReader(open(os.path.join(DEP, 'completeness_parameters.csv')))}
POS = float(par['positive_control_amp']); WANT = float(par['completeness_level'])


def gridoff(d, step, dmax):
    grid = np.arange(-dmax, dmax + step, step)
    j = np.argmin(np.abs(grid - d))
    return abs(d - grid[j]) / step, (d >= -dmax - 1e-6) and (d <= grid[-1] + 1e-6)


T = []
for r in rows:
    w = meta[r['window_tag']]
    m, inside = gridoff(float(r['inj_drift_Hz_s']), w['drift_step_Hz_s'], w['drift_max_Hz_s'])
    T.append(dict(w=r['window_tag'], a=float(r['amp_over_trigger']), hit=r['reached_trigger'] == '1',
                  m=m, inside=inside, span_dep=float(r['span_s']), span_prod=w['time_span_s']))

AMPS = sorted({t['a'] for t in T if t['a'] != POS})


def cross(amps, fr, want=WANT):
    prev = None
    for a, f in zip(amps, fr):
        if f is None:
            continue
        if f >= want:
            if prev is None:
                return a
            pa, pf = prev
            return pa + (want - pf) * (a - pa) / (f - pf) if f > pf else a
        prev = (a, f)
    return None


def p90(trials, wins):
    by = {}
    for t in trials:
        by.setdefault(t['w'], []).append(t)
    out = []
    for a in AMPS:
        tt = [t['hit'] for w in wins for t in by.get(w, []) if t['a'] == a]
        out.append(sum(tt) / len(tt) if tt else None)
    return cross(AMPS, out), out


wins = sorted({t['w'] for t in T})
res = dict(n_trials=len(T), n_windows=len(wins), amps=AMPS)
ms = np.array([t['m'] for t in T if t['a'] != POS])
res['m_quantiles'] = dict(zip(['p10', 'p25', 'p50', 'p75', 'p90'], np.percentile(ms, [10, 25, 50, 75, 90]).round(4).tolist()))
res['m_frac_below_0.05'] = float(np.mean(ms < 0.05))
res['n_outside_grid_range'] = int(sum(not t['inside'] for t in T))
sp = [(t['span_dep'], t['span_prod']) for t in T if t['span_dep'] > 0]
res['span_dep_vs_product_maxrel'] = float(max(abs(a - b) / b for a, b in sp)) if sp else None
res['n_unique_drifts'] = len({round(float(r['inj_drift_Hz_s']), 4) for r in rows})

SUBS = {'all': lambda m: True, 'near_lt0.25': lambda m: m < 0.25, 'far_ge0.25': lambda m: m >= 0.25,
        'q1_lt0.125': lambda m: m < 0.125, 'q4_ge0.375': lambda m: m >= 0.375}
pts = {}
for k, f in SUBS.items():
    sub = [t for t in T if f(t['m'])]
    v, curve = p90(sub, wins)
    pts[k] = v
    res['p90_' + k] = v
    res['curve_' + k] = curve
    res['n_' + k] = len(sub)
res['ratio_far_over_near'] = pts['far_ge0.25'] / pts['near_lt0.25']
res['ratio_q4_over_q1'] = pts['q4_ge0.375'] / pts['q1_lt0.125']
res['ratio_all_over_near'] = pts['all'] / pts['near_lt0.25']
res['ratio_all_over_q1'] = pts['all'] / pts['q1_lt0.125']

# by-window bootstrap of the ratios (window = unit)
rng = random.Random(1800)
NB = 4000
bo = {k: [] for k in ('far_near', 'q4_q1', 'all_near', 'all_q1')}
subs = {k: [t for t in T if SUBS[k](t['m'])] for k in SUBS}
for _ in range(NB):
    s = [wins[rng.randrange(len(wins))] for _ in wins]
    v = {k: p90(subs[k], s)[0] for k in SUBS}
    if None in v.values():
        continue
    bo['far_near'].append(v['far_ge0.25'] / v['near_lt0.25'])
    bo['q4_q1'].append(v['q4_ge0.375'] / v['q1_lt0.125'])
    bo['all_near'].append(v['all'] / v['near_lt0.25'])
    bo['all_q1'].append(v['all'] / v['q1_lt0.125'])
for k, v in bo.items():
    v = np.sort(v)
    res['boot_' + k] = dict(n=len(v), p16=float(np.percentile(v, 16)), p50=float(np.percentile(v, 50)),
                            p84=float(np.percentile(v, 84)), p2_5=float(np.percentile(v, 2.5)),
                            p97_5=float(np.percentile(v, 97.5)))

# recovery fraction vs m at each rung (pooled)
edges = np.linspace(0, 0.5, 6)
tab = []
for a in AMPS:
    row = [a]
    for lo, hi in zip(edges[:-1], edges[1:]):
        tt = [t['hit'] for t in T if t['a'] == a and lo <= t['m'] < hi + (1e-9 if hi == 0.5 else 0)]
        row.append(round(sum(tt) / len(tt), 4) if tt else None)
    tab.append(row)
res['recovery_by_m_bins'] = dict(edges=edges.tolist(), rows=tab)
json.dump(res, open(os.path.join(OUT, 'gridsplit.json'), 'w'), indent=1)
for k in ('n_trials', 'm_quantiles', 'm_frac_below_0.05', 'n_outside_grid_range', 'span_dep_vs_product_maxrel', 'n_unique_drifts',
          'p90_all', 'p90_near_lt0.25', 'p90_far_ge0.25', 'p90_q1_lt0.125', 'p90_q4_ge0.375',
          'ratio_far_over_near', 'ratio_q4_over_q1', 'ratio_all_over_near', 'ratio_all_over_q1'):
    print(k, res[k])
for k in bo:
    print('boot', k, res['boot_' + k])
for r in tab:
    print(r)
