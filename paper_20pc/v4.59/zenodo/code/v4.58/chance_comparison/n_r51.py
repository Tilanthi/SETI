#!/usr/bin/env python3
r"""r51-N generator (prefix \Hn, run 5130) — rules_r51 N51-0..3 (REIMPL N51-4 is the separate reimpl_n51.py).
asserts that every one of the 163 v4.50 \Wn values is reproduced, then writes the r51 facts:
  STATSAMPLE  the 287 windows with stored blank-sky frequencies are the only statistical sample (features T>=5, peaks T>=5.5)
  CONTROLS    two control sets, survey + controls, survey vs controls, star-free fields, the scaled-prediction sensitivity sentence
  R2.1        what was fixed before / chosen after (text facts, from the record; no numbers computed)
Outputs results/N/{survey_numbers_round5130.tex, macros_N.json, n_r51.json, n_r51.log (stdout), n50lib.log, perwindow_n51.csv}.
Run: cd code/N && python3 n51_ctl6.py && python3 n51_ctl6b.py && python3 n51_ctl6c.py && PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 python3 n_r51.py > ../../results/N/n_r51.log   (~1 min)"""
import collections
import contextlib
import csv
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
R51 = '<work>/SETI/review_r51'
OUT = R51 + '/results/N'
TMP = R51 + '/tmpN'
os.makedirs(OUT, exist_ok=True)
os.environ['N50_OUT'] = TMP + '/n50out'
os.environ['N50LIB_TMP'] = TMP + '/n49lib_out'

import numpy as np                       # noqa: E402
from scipy.stats import poisson, binom, chi2   # noqa: E402

_buf = io.StringIO()
with contextlib.redirect_stdout(_buf):
    import n50lib as N                   # noqa: E402  (the whole r50 analysis, unchanged)
open(os.path.join(OUT, 'n50lib.log'), 'w').write(_buf.getvalue())
L = N.L

# ---------------------------------------------------------------- N51-0 reproduction of every v4.50 \Wn value
old = json.load(open('<work>/SETI/review_r50/results/N/macros_N.json'))
new = json.load(open(TMP + '/n50out/macros_N.json'))
bad = {k: (v['value'], new.get(k, {}).get('value')) for k, v in old.items() if new.get(k, {}).get('value') != v['value']}
print('N51-0: %d v4.50 \\Wn values, %d differ' % (len(old), len(bad)), bad)
assert not bad, 'v4.50 numbers not reproduced -> STOP (URGENT)'
REC = collections.OrderedDict(reproduced_v450=len(old))

# ---------------------------------------------------------------- N51-1 STATSAMPLE (the 287 windows)
f5, p55 = N.TAB['sub|pre|5.00'], N.TAB['sub|pre|5.50']
assert f5['n_windows'] == p55['n_windows'] == len(N.SUB)
tail = N.TAIL['sub']
# the tail scope, from the code: survey_counts('sub') adds only windows with stored channels (w['T'] not None)
n_tail_windows = sum(1 for w in N.CNT if w['T'] is not None)
alt5 = N.NR['sub|5.00']['rows']['A']
alt55 = N.NR['sub|5.50']['rows']['A']
# peaks outside the sample (counted windows without stored blank-sky frequencies)
NOCHK = {w['k'] for w in N.NOCH}
outside = sorted([(k, o) for k, o in L.OBSW.items() if o['T'] >= 5.5 - 1e-9 and k in NOCHK], key=lambda x: -x[1]['T'])
outside_feat = [(k, o) for k, o in L.OBSW.items() if o['T'] >= 5.0 - 1e-9 and k in NOCHK]
print('STATSAMPLE: %d windows; features %d vs %.3f (%.2f-%.2f) P %.4f; peaks %d vs %.3f (%.2f-%.2f) P %.4f'
      % (f5['n_windows'], f5['found'], f5['exp'], f5['lo'], f5['hi'], f5['P'], p55['found'], p55['exp'], p55['lo'], p55['hi'], p55['P']))
print('TAIL scope sub: windows contributing %d; %d of 512 blank-sky surveys with >= %d peaks (share %.4f, 1 in %.1f); 95%% %.0f-%.0f'
      % (n_tail_windows, tail['K'], tail['obs'], tail['share'], 1 / tail['share'], tail['lo512'], tail['hi512']))
print('ALT noise estimate (287): features exp %.2f P %.3f; peaks exp %.2f P %.3f' % (alt5['exp'], alt5['P'], alt55['exp'], alt55['P']))
print('peaks outside the sample:', [(k, o['star'], o['T']) for k, o in outside], '; features outside:', len(outside_feat))
assert len(outside) == 1 and outside[0][1]['star'].upper().replace(' ', '') in ('HD172555',), outside
REC['statsample'] = dict(windows=f5['n_windows'], feat=dict(f5), peak=dict(p55), tail=dict(tail), tail_windows=n_tail_windows,
                         alt=dict(feat=alt5, peak=alt55), outside_peaks=[dict(window=list(k), star=o['star'], T=o['T']) for k, o in outside],
                         outside_features=len(outside_feat))

# ---------------------------------------------------------------- N51-2 CONTROLS
lo, hi = N.CTL['lo'], N.CTL['hi']
c_obs = lo['ctl_feat_obs']
c_exp = 0.5 * (lo['ctl_feat_exp'] + hi['ctl_feat_exp'])
c_P = float(poisson.cdf(c_obs, c_exp))                                     # (a)
c_pk_obs = lo['ctl_peak_obs']
c_pk_exp = 0.5 * (lo['ctl_peak_exp'] + hi['ctl_peak_exp'])
t_obs, t_exp = f5['found'] + c_obs, f5['exp'] + c_exp                      # (b)
t_P = float(poisson.cdf(t_obs, t_exp))
share = f5['exp'] / t_exp                                                  # (c) survey vs controls, conditional on the total
k = f5['found']
p_up = float(binom.sf(k - 1, t_obs, share))
p_dn = float(binom.cdf(k, t_obs, share))
split_p = min(1.0, 2 * min(p_up, p_dn))
sf = N.TOT['starfree']                                                     # (d) one reading per window at the phase centre
sf_obs, sf_exp, sf_pk_obs, sf_pk_exp = int(sf[0]), float(sf[1]), int(sf[2]), float(sf[3])
g_lo = chi2.ppf(0.025, 2 * sf_obs) / 2 if sf_obs > 0 else 0.0
g_hi = chi2.ppf(0.975, 2 * (sf_obs + 1)) / 2
sf_r, sf_rlo, sf_rhi = sf_obs / sf_exp, g_lo / sf_exp, g_hi / sf_exp
ratio = c_obs / c_exp                                                      # (e) sensitivity sentence: point ratio, headline estimator
assert abs(ratio - N.r_ctl) < 1e-12
sc55 = N.ev_scaled(5.5, 'sub', ratio)
sc5 = N.ev_scaled(5.0, 'sub', ratio)
print('CONTROLS (a) two sets %d vs %.2f P(<=) %.4f (1 in %.1f); peaks %d vs %.2f' % (c_obs, c_exp, c_P, 1 / c_P, c_pk_obs, c_pk_exp))
print('CONTROLS (b) survey+controls %d vs %.2f P(<=) %.4f' % (t_obs, t_exp, t_P))
print('CONTROLS (c) survey vs controls given %d: survey %d, expected share %.4f (%.2f), P(>=) %.4f P(<=) %.4f two-sided %.4f'
      % (t_obs, k, share, share * t_obs, p_up, p_dn, split_p))
print('CONTROLS (d) star-free %d vs %.2f ratio %.2f (Garwood 95%% %.2f-%.2f); peaks %d vs %.2f' % (sf_obs, sf_exp, sf_r, sf_rlo, sf_rhi,
                                                                                               sf_pk_obs, sf_pk_exp))
print('CONTROLS (e) scale %.4f: peaks exp %.3f P(>=%d) %.4f; features exp %.2f P(>=%d) %.4f'
      % (ratio, sc55['exp'], sc55['found'], sc55['P'], sc5['exp'], sc5['found'], sc5['P']))
REC['controls'] = dict(two_sets=dict(obs=c_obs, exp=c_exp, P_le=c_P, peaks_obs=c_pk_obs, peaks_exp=c_pk_exp),
                       survey_plus_controls=dict(obs=t_obs, exp=t_exp, P_le=t_P),
                       survey_vs_controls=dict(total=t_obs, survey=k, share=share, P_ge=p_up, P_le=p_dn, p_two=split_p),
                       starfree=dict(obs=sf_obs, exp=sf_exp, ratio=sf_r, lo=sf_rlo, hi=sf_rhi, peaks_obs=sf_pk_obs, peaks_exp=sf_pk_exp,
                                     windows=N.L14['n_windows']['starfree'], ebs=N.L14['n_ebs']['starfree']),
                       scaled=dict(ratio=ratio, peak=sc55, feat=sc5))

# ---------------------------------------------------------------- N51-3 R2.1 facts (record, text only)
REC['r21'] = dict(
    fixed_before='sample, observations used for the counts, extraction, drift range, counting rule, feature threshold T=5',
    chosen_after='noise estimate (leave-one-beam-out), peak threshold T=5.5, limit threshold T=6, longer line list, the 287-window sample, control sets',
    conditional_on='leave-one-beam-out noise estimate and the 287-window sample')

# ---------------------------------------------------------------- per-window export for the independent recompute (N51-4)
INSUB = N.INSUB
with open(os.path.join(OUT, 'perwindow_n51.csv'), 'w', newline='') as fh:
    wr = csv.writer(fh)
    wr.writerow(['eb', 'lo', 'star', 'array', 'T_star_offline'])
    for w in N.SUB:
        o = L.OBSW.get(w['k'])
        wr.writerow([w['eb'], '%.3f' % w['k'][1], w['star'], w['array'], '' if o is None else '%.3f' % o['T']])
REC['export'] = dict(rows=len(N.SUB), with_offline_T=sum(1 for w in N.SUB if w['k'] in L.OBSW))

# ---------------------------------------------------------------- macros (\Hn, letters only)
M = collections.OrderedDict()
WORD = {2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten', 11: 'eleven',
        12: 'twelve', 13: 'thirteen', 14: 'fourteen', 15: 'fifteen', 16: 'sixteen', 17: 'seventeen', 18: 'eighteen', 19: 'nineteen',
        20: 'twenty'}


def m(name, val, meaning, source='n_r51.py'):
    assert name.startswith('Hn') and name.isalpha(), name
    assert name not in M, name
    M[name] = dict(value=val, meaning=meaning, source=source)


m('HnWin', '%d' % f5['n_windows'], 'windows in the statistical sample (blank-sky feature frequencies stored; no line emission at the star)')
m('HnFeatObs', '%d' % f5['found'], 'features (T>=5) at the stars away from the main lines, sample windows')
m('HnFeatExp', '%.1f' % f5['exp'], 'features expected from blank-sky noise')
m('HnFeatExpLo', '%.1f' % f5['lo'], 'expected features, 2.5 percentile over bootstrap resamples of the observations')
m('HnFeatExpHi', '%.1f' % f5['hi'], 'expected features, 97.5 percentile')
m('HnFeatP', '%.2f' % f5['P'], 'chance of at least the observed features from noise (Poisson-binomial over windows, averaged over the bootstrap)')
m('HnFeatPWord', {0.40: 'four times in ten'}.get(round(f5['P'], 2), '%.2f' % f5['P']), 'the same chance in words')
m('HnPeakObs', '%d' % p55['found'], 'peaks (T>=5.5) at the stars away from the main lines, sample windows')
m('HnPeakObsWord', WORD[p55['found']], 'the same in words')
m('HnPeakExp', '%.1f' % p55['exp'], 'peaks expected from blank-sky noise')
m('HnPeakExpWord', WORD[int(round(p55['exp']))], 'expected peaks rounded, in words')
m('HnPeakExpLo', '%.1f' % p55['lo'], 'expected peaks, 2.5 percentile (bootstrap over observations)')
m('HnPeakExpHi', '%.1f' % p55['hi'], 'expected peaks, 97.5 percentile')
m('HnPeakPModel', '%.2f' % p55['P'], 'model chance of at least the observed peaks (NOT for the paper: the peak chance printed is the blank-sky survey share)')
m('HnTailK', '%d' % tail['K'], 'blank-sky surveys (of 512, sample windows only) with at least as many peaks as found at the stars')
m('HnTailN', '512', 'blank-sky surveys (one blank-sky position stands in for the star in every sample window)')
m('HnTailNeed', '%d' % tail['obs'], 'peaks needed')
m('HnTailOdds', '%d' % round(1 / tail['share']), 'one survey in N')
m('HnTailOddsWord', WORD[int(round(1 / tail['share']))], 'one survey in N, in words')
m('HnTailLo', '%d' % round(tail['lo512']), '95 per cent range of that count allowing for shared positions, lower')
m('HnTailHi', '%d' % round(tail['hi512']), '... upper')
m('HnVirPct', '%d' % round(100 * tail['vir']), 'per cent of blank-sky surveys whose strongest feature away from the lines is at least as strong as the 61 Vir peak')
m('HnAltFeatExp', '%.1f' % alt5['exp'], 'expected features with the alternative noise estimate (all other positions, neighbours included)')
m('HnAltFeatP', '%.2f' % alt5['P'], '... chance of at least the observed features')
m('HnAltPeakExp', '%.1f' % alt55['exp'], 'expected peaks with the alternative noise estimate')
m('HnOutPeakStar', 'HD~172555', 'the one peak in a counted window without stored blank-sky frequencies')
m('HnOutPeakT', '%.2f' % outside[0][1]['T'], '... its T')
m('HnCtlFeatObs', '%d' % c_obs, 'two control sets (other observations read at the star + comparison stars): features T>=5 off the lines')
m('HnCtlFeatExp', '%.1f' % c_exp, '... expected')
m('HnCtlFeatP', '%.2f' % c_P, '... chance of so few or fewer from noise')
m('HnCtlInv', '%d' % round(1 / c_P), '... one time in N')
m('HnCtlInvWord', WORD[int(round(1 / c_P))], '... one time in N, in words')
m('HnCtlPeakObs', '%d' % c_pk_obs, 'two control sets: peaks')
m('HnCtlPeakExp', '%.1f' % c_pk_exp, '... peaks expected')
m('HnThreeFeatObs', '%d' % t_obs, 'survey stars and the two control sets together: features')
m('HnThreeFeatExp', '%.1f' % t_exp, '... expected')
m('HnThreeFeatP', '%.2f' % t_P, '... chance of so few or fewer')
m('HnSplitP', '%.2f' % split_p, 'survey vs control sets given the total (two-sided): chance of a split at least this uneven')
m('HnSfFeatObs', '%d' % sf_obs, 'star-free fields, one reading per window at the phase centre: features')
m('HnSfFeatExp', '%.1f' % sf_exp, '... expected')
m('HnSfRatioLo', '%.1f' % sf_rlo, '... found/expected, 95 per cent lower (exact Poisson)')
m('HnSfRatioHi', '%.1f' % sf_rhi, '... upper')
m('HnSfPeakObs', '%d' % sf_pk_obs, 'star-free fields: peaks')
m('HnSfPeakExp', '%.1f' % sf_pk_exp, '... expected')
m('HnSfWin', '%d' % N.L14['n_windows']['starfree'], 'star-free windows read at the phase centre')
m('HnScRatio', '%.2f' % ratio, 'control ratio (features found/expected in the two control sets)')
m('HnScPeakExp', '%.1f' % sc55['exp'], 'survey peaks expected if the prediction is scaled by the control ratio')
m('HnScPeakP', '%.2f' % sc55['P'], '... chance of at least six peaks (sensitivity test only; not in abstract/conclusions)')
m('HnScPeakPct', '%d' % round(100 * sc55['P']), '... in per cent')
m('HnScFeatP', '%.2f' % sc5['P'], 'survey features: chance at the same scale (for W information; not for the paper)')
# ---------------------------------------------------------------- N51-6 / 6b / 6c POSTHOC (panel loop 4): read from the companion scripts
# (run n51_ctl6.py, n51_ctl6b.py, n51_ctl6c.py first; each imports the same unchanged machinery)
C6 = json.load(open(os.path.join(OUT, 'ctl6_n51.json')))
C6b = json.load(open(os.path.join(OUT, 'ctl6b_n51.json')))
C6c = json.load(open(os.path.join(OUT, 'ctl6c_n51.json')))
a5, a55 = C6['a|5.00'], C6['a|5.50']
assert abs(a5['adopted'] - f5['exp']) < 1e-9 and abs(C6c['5.00']['exp'] - c_exp) < 1e-9
m('HnSimpFeatExp', '%.1f' % a5['ctl_recipe'], 'sample windows: features expected with the simpler (control) estimate from all blank-sky positions', 'n51_ctl6.py')
m('HnSimpBiasPct', '%d' % round(100 * (a5['ratio'] - 1)), '... per cent above the adopted 30.3', 'n51_ctl6.py')
m('HnSimpBiasSevenPct', '%d' % round(100 * (C6c['5.00']['ratio']['7m'] - 1)), '... 7 m windows, per cent too many', 'n51_ctl6c.py')
m('HnSimpBiasTwelvePct', '%d' % round(100 * (C6c['5.00']['ratio']['12m'] - 1)), '... 12 m windows, per cent too many', 'n51_ctl6c.py')
m('HnSimpPeakExp', '%.1f' % a55['ctl_recipe'], 'sample windows: peaks expected with the simpler estimate', 'n51_ctl6.py')
m('HnCtlTwelveWin', '%d' % (sum(r['array'] == '12m' for r in N.OWR) + int(N.cs_['n'])), 'control windows on the 12 m array (other observations + comparison stars)', 'n51_ctl6c.py')
m('HnCtlWin', '%d' % (len(N.OWR) + int(N.cs_['n'])), 'control windows (other observations read at the star + comparison stars)', 'n51_ctl6c.py')
m('HnCtlLikeExp', '%.1f' % C6c['5.00']['exp_like'], 'two control sets: features expected after removing the simpler estimate\'s excess, array by array', 'n51_ctl6c.py')
m('HnCtlLikeP', '%.2f' % C6c['5.00']['P_le_like'], '... chance of 13 or fewer', 'n51_ctl6c.py')
m('HnCtlLikeInv', '%d' % round(1 / C6c['5.00']['P_le_like']), '... one time in N', 'n51_ctl6c.py')
m('HnCtlLikeInvWord', WORD[int(round(1 / C6c['5.00']['P_le_like']))], '... in words', 'n51_ctl6c.py')
m('HnCtlLikePeakExp', '%.1f' % C6c['5.50']['exp_like'], 'two control sets: peaks expected, same correction', 'n51_ctl6c.py')
m('HnCtlLikePeakP', '%.2f' % C6c['5.50']['P_le_like'], '... chance of none', 'n51_ctl6c.py')
B6 = C6['b']
m('HnOutWin', '%d' % B6['n'], 'counted windows outside the sample', 'n51_ctl6.py')
m('HnOutTwelve', '%d' % sum(v for k, v in B6['kinds'].items() if k.endswith('|12m')), '... on the 12 m array', 'n51_ctl6.py')
m('HnOutScaled', '%d' % B6['kinds'].get('scaled|12m', 0), '... whose blank-sky strengths were carried over from other 12 m windows', 'n51_ctl6.py')
m('HnOutObs', '%d' % B6['5.00']['found'], '... features at the stars (main estimate)', 'n51_ctl6.py')
m('HnOutExp', '%.1f' % B6['5.00']['exp_adopted_sib'], '... features expected (main estimate, blank-sky strengths converted)', 'n51_ctl6.py')
m('HnOutRecObs', '%d' % C6b['star_rec_ge5_off'], '... features at the stars when the star is read with the simpler estimate', 'n51_ctl6b.py')
m('HnOutRecExp', '%.1f' % C6b['exp_rec_raw5'], '... features expected from blank sky read the same way', 'n51_ctl6b.py')
m('HnOutRecP', '%.2f' % C6b['P_ge_obs5'], '... chance of at least that many', 'n51_ctl6b.py')
REC['n51_6'] = dict(ctl6=C6, ctl6b={k: v for k, v in C6b.items() if k != 'rows'}, ctl6c=C6c)
REC['macros'] = M
json.dump(REC, open(os.path.join(OUT, 'n_r51.json'), 'w'), indent=1, default=float)
json.dump(M, open(os.path.join(OUT, 'macros_N.json'), 'w'), indent=1)
with open(os.path.join(OUT, 'survey_numbers_round5130.tex'), 'w') as fh:
    fh.write('%% r51-N survey numbers (prefix \\Hn, run 5130); generated by review_r51/code/N/n_r51.py — do not edit\n')
    for k_, v in M.items():
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k_, v['value'], v['meaning']))
print('wrote %d \\Hn macros' % len(M))
