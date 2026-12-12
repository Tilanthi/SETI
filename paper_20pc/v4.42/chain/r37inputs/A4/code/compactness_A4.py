#!/usr/bin/env python3
"""r37-A4 Part 1: compactness of the visibility-fit passes (Claude C3, ChatGPT R1-4, Glenn A4).

Inputs
  results/A4/census_vis_raw.json  -- dump_census_vis.py: the 51 census crossings with the fit status the v4.36 chain
                                     counts (counts_r15._vfit, incl. the r35 own-drift refits of the Lupus star) and the
                                     adopted Re/sigma, Im/sigma, control maximum.
  results/A4/inj_tones_A4.json    -- inj_tones_A4.py (hyd-astra): every fitted, non-positive-control tone of the
                                     round-7 P90 injection campaign (the source of Re/sigma = 6.58 +- 1.97: Class A
                                     tones with recovered T* in [4.5, 6), n = 283, mean +- sd).
Rule (fixed here, before looking at which crossing falls where -- the rule is the referee's own suggestion):
  compactness ratio rho = (Re/sigma) / T*.  For each crossing, the injected point sources of the same recovered-T*
  bin (the campaign's own bins: [4.5,6), [6,7), [7,8), [8,10), [10,13), [13,17), [17,25); crossings above 25 use the
  [17,25) bin's ratios, since no injection was recovered above T* = 21.7) give the distribution of rho for a point
  source.  A fit-pass is 'compact' if rho >= the 5th percentile of that distribution, otherwise it is a 'positive
  response at the tested coordinate, weaker than a point source' (resolved or partly extended emission, or a noise
  excursion).  By construction 5 per cent of real point sources fall in the second group.
Also reported: the referee-suggested alternative Re/sigma >= mean - 2 sd of the injected Re/sigma in the bin.
"""
import csv, json, os, sys
import numpy as np
R37 = '/workspace/SETI/referee_r37'
OUT = os.path.join(R37, 'results', 'A4')
C = json.load(open(os.path.join(OUT, 'census_vis_raw.json')))
INJ = [r for r in json.load(open(os.path.join(OUT, 'inj_tones_A4.json'))) if r['res_class'] == 'A']
t = np.array([r['tstar'] for r in INJ]); s = np.array([r['snr_re'] for r in INJ]); rho = s / t
EDGES = [(4.5, 6), (6, 7), (7, 8), (8, 10), (10, 13), (13, 17), (17, 25)]
BIN = {}
for lo, hi in EDGES:
    m = (t >= lo) & (t < hi)
    BIN[(lo, hi)] = dict(n=int(m.sum()), re_mean=float(s[m].mean()), re_sd=float(s[m].std(ddof=1)),
                         re_p=[float(x) for x in np.percentile(s[m], [5, 16, 50, 84, 95])],
                         rho_p=[float(x) for x in np.percentile(rho[m], [5, 16, 50, 84, 95])])
b5 = BIN[(4.5, 6)]
assert abs(b5['re_mean'] - 6.580761756759461) < 1e-9 and b5['n'] == 283   # = the published 6.58 +- 1.97
UNIT = {}
for r in INJ:
    UNIT.setdefault(r['eb'], []).append(r['snr_re'] / r['tstar'])


def binof(T):
    for lo, hi in EDGES:
        if lo <= T < hi:
            return (lo, hi), False
    return (17, 25), True


rows = []
for d in C:
    fitted = d['vis_status'] in ('localised', 'not localised')
    row = dict(star=d['star'], eb=d['eb'], f_topo_GHz=round(d['f_topo'], 6), tstar=round(d['tstar'], 3),
               attributed=d['attributed'], line_nearest=d.get('line'), fit_status_v436=d['vis_status'])
    if fitted:
        (lo, hi), extrap = binof(d['tstar'])
        B = BIN[(lo, hi)]
        r_ = d['re'] / d['tstar']
        exp_med = B['rho_p'][2] * d['tstar']
        comp = r_ >= B['rho_p'][0]
        alt = d['re'] >= (d['tstar'] * B['re_mean'] / np.mean([0.5 * (lo + hi)]) if extrap else B['re_mean']) - 2 * (
            B['re_sd'] * d['tstar'] / (0.5 * (lo + hi)) if extrap else B['re_sd'])
        u = UNIT.get(d['eb'])
        row.update(re_sigma=round(d['re'], 2), im_sigma=round(d['im'], 2), ctrl_max=round(d['ctrl'], 2),
                   rho=round(r_, 3), rho_raw=r_, inj_bin='%g-%g' % (lo, hi) + (' (extrapolated)' if extrap else ''), inj_n=B['n'],
                   rho_inj_p05=round(B['rho_p'][0], 3), rho_inj_p50=round(B['rho_p'][2], 3),
                   rho_inj_p95=round(B['rho_p'][4], 3),
                   re_expected_p50=round(exp_med, 2), re_expected_p05=round(B['rho_p'][0] * d['tstar'], 2),
                   re_expected_p95=round(B['rho_p'][4] * d['tstar'], 2),
                   own_block_inj_n=len(u) if u else 0,
                   own_block_rho_p50=round(float(np.median(u)), 3) if u else None,
                   pass_v436=d['vis_status'] == 'localised',
                   compact=bool(d['vis_status'] == 'localised' and comp),
                   alt_rule_mean_minus_2sd=bool(alt))
        row['class_A4'] = ('compact' if row['compact'] else 'weaker than point source') if row['pass_v436'] \
            else 'no positive response (fails criterion)'
    else:
        row['class_A4'] = 'not fitted (%s)' % d['vis_status']
    rows.append(row)
cols = list(dict.fromkeys(k for r in rows for k in r))
with open(os.path.join(OUT, 'compactness_A4.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); [w.writerow(r) for r in rows]
P = [r for r in rows if r.get('pass_v436')]
comp = [r for r in P if r['compact']]; weak = [r for r in P if not r['compact']]
un = lambda L: [r for r in L if not r['attributed']]
summ = dict(n_census=len(rows), n_fitted=sum(1 for r in rows if 'rho' in r), n_pass=len(P),
            n_compact=len(comp), n_weaker=len(weak), n_compact_unattr=len(un(comp)), n_weaker_unattr=len(un(weak)),
            n_pass_unattr=len(un(P)), n_alt_rule_pass=sum(1 for r in P if r['alt_rule_mean_minus_2sd']),
            weaker=[(r['star'], r['f_topo_GHz'], r['tstar'], r['re_sigma'], r['rho']) for r in weak],
            inj_bins={'%g-%g' % k: v for k, v in BIN.items()},
            inj_bin5_mean_sd=(b5['re_mean'], b5['re_sd'], b5['n']),
            rho_all_classA_p=[float(x) for x in np.percentile(rho, [5, 50, 95])])
json.dump(dict(summary=summ, rows=rows), open(os.path.join(OUT, 'compactness_A4.json'), 'w'), indent=1)
print(json.dumps({k: v for k, v in summ.items() if k != 'inj_bins'}, indent=1))
for r in rows:
    if 'rho' in r:
        print('%-26s %9.4f T%6.2f Re%6.2f rho %.3f p05 %.3f exp %.1f [%.1f-%.1f] own %s %s' % (
            r['star'][:26], r['f_topo_GHz'], r['tstar'], r['re_sigma'], r['rho'], r['rho_inj_p05'], r['re_expected_p50'],
            r['re_expected_p05'], r['re_expected_p95'], r['own_block_inj_n'], r['class_A4']))
