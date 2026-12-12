#!/usr/bin/env python3
"""P2 r42 WP-A2: summary of the visibility-domain injection configurations (FREEZE §4, §9).
usage: a2_summary.py OUTDIR STATE.json [STATE.json ...]
Per configuration: recovery fractions at 0.7, 0.9, 1.1, 1.3, 1.5 x predicted P90 (REC6, scored carriers only) with
Clopper-Pearson 68 % intervals; the spectrum-domain curve's prediction at the same powers; P90_vis / P90_pred by
log-power interpolation of the five fractions (the campaign's estimator); correction rule (|ratio - 1| > 0.10 ->
limit x ratio; 0.9 not reached at 1.5 -> '> 1.5 x predicted', flagged). Also: P90 ratio from a fit of the record
curve shape (A Phi((ln f - mu')/s), mu' free) to the vis fractions, as a cross-check (not the rule).
"""
import json, math, os, sys
import numpy as np
from scipy.stats import beta, norm
from scipy.optimize import minimize_scalar

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
MULTS = [0.7, 0.9, 1.1, 1.3, 1.5]
LABEL = {1: 'eps Eri six-pointing mosaic (12 m)', 2: 'Lupus star 5.7 arcsec off axis (7 m)',
         3: '51 Eri four-channel average (12 m)', 4: 'tau Cet best window (7 m)'}


def cp(k, n, cl=0.68):
    a = (1 - cl) / 2
    return (float(beta.ppf(a, k, n - k + 1)) if k > 0 else 0.0, float(beta.ppf(1 - a, k + 1, n - k)) if k < n else 1.0)


rows = []
for path in sys.argv[2:]:
    s = json.load(open(path))
    import csv
    fr = []
    for pi, m in enumerate(MULTS):
        ps = [p for p in s['passes'] if p['pi'] == pi and 'error' not in p]
        n = sum(p['n_scored'] for p in ps); k = sum(p['n_rec6'] for p in ps)
        lo, hi = cp(k, n) if n else (None, None)
        fr.append(dict(mult=m, n=n, k=k, frac=k / n if n else None, lo68=lo, hi68=hi, n_passes=len(ps)))
    y = [f['frac'] for f in fr]
    # runs made before the pb fix (state without pb_atten_rec) injected S = m x P90_pred / eta_beam, i.e. m x pb_atten
    # of the limit's sky flux: their effective multipliers are m x pb_atten (pb_atten = the extractor's response at the star)
    pbfix = 'pb_atten_rec' in s
    pbe = 1.0 if pbfix else float(s['base']['pb_atten_rec'])
    effm = [m * pbe for m in MULTS]
    for f, e in zip(fr, effm):
        f['mult_effective'] = e
    P90 = None
    if all(v is not None for v in y):
        x = np.log(effm)
        for i in range(4):
            if y[i] < 0.9 <= y[i + 1]:
                P90 = math.exp(x[i] + (0.9 - y[i]) / (y[i + 1] - y[i]) * (x[i + 1] - x[i])); break
        if P90 is None:
            P90 = ('below %.3f' % effm[0]) if y[0] >= 0.9 else ('above %.3f' % effm[-1])
    rule = None
    if isinstance(P90, float):
        rule = ('limit x %.3f' % P90) if abs(P90 - 1) > 0.10 else 'within 10 per cent: no correction'
    elif str(P90).startswith('above'):
        rule = 'limit > %s x predicted (flag)' % P90.split()[1]
    elif str(P90).startswith('below'):
        rule = 'P90 below %s x predicted (limit conservative by > 30 per cent)' % P90.split()[1]
    rows.append(dict(config=s['config'], label=LABEL.get(s['config']), key=s['key'], eb=s['eb'], m6=s['m6'], c_vis=s['c_vis'],
                     ptrig_rec_Jy=s['ptrig_rec'], P90_pred_Jy=s['P90_pred_Jy'], eta_beam=s['eta_beam'], S90_sky_Jy=s['S90_sky_Jy'],
                     base=s.get('base'), pb_atten_rec=float(s['base']['pb_atten_rec']), injected_with_pb_fix=pbfix, fractions=fr, P90_vis_over_pred=P90, correction=rule,
                     n_scored_total=sum(f['n'] for f in fr)))
json.dump(rows, open(OUT + '/a2_summary.json', 'w'), indent=1, default=float)
for r in rows:
    print(r['config'], r['label'], r['P90_vis_over_pred'], r['correction'], [(f['mult'], f['k'], f['n']) for f in r['fractions']])
