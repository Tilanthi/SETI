#!/usr/bin/env python3
r"""v4.56 N N4(A) (rules_r48 N48-4, note OK1): phase-centre control from the r43 star-free-field products (pc_window_r43 arithmetic,
leave-one-beam-out noise for the 512 annulus controls; the phase-centre position and the near-centre disc have no control within
the leave-out radius, so their noise is the same estimator).  Counts are EVENTS (maximal runs of channels >= T outside the line list)
per position, the same rule on both sides.  Expectation at the phase centre = sum over windows of (control events / 512).
Near-centre disc (50 positions within one synthesised beam): rate ratio to the controls."""
import json
import os

import numpy as np
from scipy.stats import poisson

D = '<work>/SETI/review_r43/results/NULL'
OUT = os.environ.get('N48_OUT', '<work>/SETI/review_r48/results/N')
SETS = (('7m', 's5_windows.json'), ('12m', 'sf12_windows.json'), ('7m_ext', 'r1f_windows.json'))
B = ('ge5', 'ge5.25', 'ge5.5', 'ge6')
res = {}
for lab, f in SETS:
    W = json.load(open(os.path.join(D, f)))['windows']
    for sel in ('primary', 'all'):
        ws = [w for w in W if (w.get('primary') or sel == 'all')]
        r = dict(n_windows=len(ws), n_ebs=len({w['eb'] for w in ws}))
        for b in B:
            pc = sum(int(w['pc_n_%s' % b]) for w in ws)
            exp = sum(w['ctrl_n_%s' % b] / w['ctrl_n_pos'] for w in ws)
            cen = sum(int(w['cen_n_%s' % b]) for w in ws)
            cen_exp = sum(w['ctrl_n_%s' % b] / w['ctrl_n_pos'] * w['cen_n_pos'] for w in ws)
            r[b] = dict(pc=pc, pc_exp=exp, pc_P_ge=float(poisson.sf(pc - 1, exp)) if pc else 1.0,
                        cen=cen, cen_exp=cen_exp, cen_ratio=cen / cen_exp if cen_exp else float('nan'))
        res['%s|%s' % (lab, sel)] = r
        print('%-7s %-7s %3d windows %2d EBs | T>=5 pc %d vs %.2f, disc ratio %.2f | T>=5.5 pc %d vs %.2f, disc %d vs %.1f (ratio %.2f)'
              % (lab, sel, r['n_windows'], r['n_ebs'], r['ge5']['pc'], r['ge5']['pc_exp'], r['ge5']['cen_ratio'],
                 r['ge5.5']['pc'], r['ge5.5']['pc_exp'], r['ge5.5']['cen'], r['ge5.5']['cen_exp'], r['ge5.5']['cen_ratio']))
# combined primary 7 m + 12 m (the samples RAW-B / NULL defined as primary)
comb = {}
for b in B:
    a = [res['7m|primary'][b], res['12m|primary'][b]]
    pc = sum(x['pc'] for x in a); e = sum(x['pc_exp'] for x in a)
    cen = sum(x['cen'] for x in a); ce = sum(x['cen_exp'] for x in a)
    comb[b] = dict(pc=pc, pc_exp=e, pc_P_ge=float(poisson.sf(pc - 1, e)) if pc else 1.0, pc_P_le=float(poisson.cdf(pc, e)),
                   cen=cen, cen_exp=ce, cen_ratio=cen / ce if ce else float('nan'))
res['combined_primary'] = comb
res['combined_primary']['n_windows'] = res['7m|primary']['n_windows'] + res['12m|primary']['n_windows']
res['combined_primary']['n_ebs'] = res['7m|primary']['n_ebs'] + res['12m|primary']['n_ebs']
print('combined primary: %d windows; T>=5 pc %d vs %.2f; T>=5.5 pc %d vs %.2f; disc T>=5.5 %d vs %.1f (x%.2f)'
      % (res['combined_primary']['n_windows'], comb['ge5']['pc'], comb['ge5']['pc_exp'], comb['ge5.5']['pc'], comb['ge5.5']['pc_exp'],
         comb['ge5.5']['cen'], comb['ge5.5']['cen_exp'], comb['ge5.5']['cen_ratio']))
json.dump(res, open(os.path.join(OUT, 'pc_starfree_r48.json'), 'w'), indent=1)
# EB bootstrap of the near-centre-disc rate ratio (combined primary), 4000 draws, seed 4834
rows = [w for w in json.load(open(os.path.join(D, 's5_windows.json')))['windows'] if w.get('primary')] + \
       [w for w in json.load(open(os.path.join(D, 'sf12_windows.json')))['windows'] if w.get('primary')]
ebs = sorted({w['eb'] for w in rows})
g = np.random.default_rng(4834)
for b in ('ge5', 'ge5.5'):
    cen = {e: 0.0 for e in ebs}; ce = {e: 0.0 for e in ebs}; pc = {e: 0.0 for e in ebs}; pe = {e: 0.0 for e in ebs}
    for w in rows:
        cen[w['eb']] += w['cen_n_%s' % b]; ce[w['eb']] += w['ctrl_n_%s' % b] / w['ctrl_n_pos'] * w['cen_n_pos']
        pc[w['eb']] += w['pc_n_%s' % b]; pe[w['eb']] += w['ctrl_n_%s' % b] / w['ctrl_n_pos']
    C_ = np.array([cen[e] for e in ebs]); E_ = np.array([ce[e] for e in ebs])
    P_ = np.array([pc[e] for e in ebs]); PE = np.array([pe[e] for e in ebs])
    rat = []
    for _ in range(4000):
        k = np.bincount(g.integers(0, len(ebs), len(ebs)), minlength=len(ebs))
        rat.append((k * C_).sum() / max((k * E_).sum(), 1e-12))
    res['combined_primary'][b]['cen_ratio_lo'] = float(np.percentile(rat, 2.5))
    res['combined_primary'][b]['cen_ratio_hi'] = float(np.percentile(rat, 97.5))
    res['combined_primary'][b]['cen_ratio_hi95_one_sided'] = float(np.percentile(rat, 95))
    print('disc ratio %s: %.2f (95 %% %.2f-%.2f)' % (b, res['combined_primary'][b]['cen_ratio'], np.percentile(rat, 2.5), np.percentile(rat, 97.5)))
json.dump(res, open(os.path.join(OUT, 'pc_starfree_r48.json'), 'w'), indent=1)
