#!/usr/bin/env python3
r"""r2b_r40.py -- round 4021 (macro prefix \VbCo).  r40 WP R2 follow-up: per-window injection-recovery for the
COARSE-window limits the paper quotes, replacing the coarse class factor: the main-sample systems that have only
coarse windows read at the star (Proxima Centauri, Barnard's Star, Wolf 359, TRAPPIST-1, Luyten's Star, Wolf 28 and
the others) and the bright stars of the separate data set (alpha Cen A and B, Sirius A, Vega, Fomalhaut; sign-
corrected extraction).  Same machinery and rule as round 4020 (r2_r40.py): carriers injected into the stored
dynamic spectrum at the star (real noise, own channel response), start uniform over unmasked channels, drift uniform,
sub-channel phase uniform; scored by the survey's search, grouping and star-frame mask.  Two powers per window:
  trigger  T >= 5 within 4 channels of the start, any drift (the per-window counterpart of the coarse EIRP_90)
  limit    an unattributed group with T >= 6 holding a channel within 2 of the start (the upper-limit rule); not
           quoted for a window whose star spectrum already holds an unattributed group at T >= 6
Coarse windows are tied to the visibility domain by the channel-response campaign's coarse windows (own response,
13 rungs): c = vis/dyn at T >= 5 (trigger) and at T >= 6 (limit), separately for windows without (N = 1) and with
(N = 2) online averaging, since the ratio differs (the dynamic-spectrum channel model of a coarse N = 1 channel is too
narrow); the fine Vega windows use round 4020's c_vis.
Inputs r40inputs/R2/: coarse_system_limits.csv, coarse_window_limits.csv, coarse_summary.json (hyd-astra,
referee_r40/code/R2: r2b_jobs.py, rb_launch.sh, r2b_fit.py; run_all.sh COARSE=1).
Writes numbers/survey_numbers_round4021.tex and tab_r2b_coarse_r40.tex (one row per star: best coarse window, trigger
power, limit and range, old class-factor power).
Checks (each driven, --drive N): K1 the calibrated coarse trigger multiple (median) equals the coarse class factor to 10 per cent; K2 every quoted limit is
the smallest over the star's windows where the rule applies; K3 every named star has a value; K4 the per-window
trigger power of each star is within a factor 3 of its old class-factor power (a gross-error guard).
"""
import csv, json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else 0
SUF = '' if not DRIVE else '_drive%d' % DRIVE
IN = os.path.join(HERE, 'r40inputs', 'R2')
OUT_TEX = os.path.join(HERE, 'numbers/survey_numbers_round4021%s.tex' % SUF)
OUT_TAB = os.path.join(HERE, 'tab_r2b_coarse_r40%s.tex' % SUF)
MAC, FAIL = {}, []


def m(k, v, meaning=''):
    assert k.startswith('VbCo') and k.isalpha() and k not in MAC, k
    MAC[k] = (str(v), meaning)


def ck(label, ok, detail=''):
    print('  %-74s %s  %s' % (label[:74], 'PASS' if ok else 'FAIL', detail))
    if not ok:
        FAIL.append(label.split()[0])


def sci(x, nd=1):
    e = int(math.floor(math.log10(x))); mnt = x / 10.0 ** e
    if round(mnt, nd) >= 10:
        mnt, e = mnt / 10.0, e + 1
    return '%.*f\\times10^{%d}' % (nd, mnt, e)


def F(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float('nan')


S = list(csv.DictReader(open(os.path.join(IN, 'coarse_system_limits.csv'))))
WL = list(csv.DictReader(open(os.path.join(IN, 'coarse_window_limits.csv'))))
SM = json.load(open(os.path.join(IN, 'coarse_summary.json')))
V = SM['validation_B']
# named stars: (row key in the csv, macro stem, display name)
NAMED = [('alpha Cen A', 'ACenA', '$\\alpha$~Cen~A'), ('alpha Cen B', 'ACenB', '$\\alpha$~Cen~B'),
         ('Sirius A', 'Sirius', 'Sirius~A'), ('Vega', 'Vega', 'Vega'), ('Fomalhaut', 'Fom', 'Fomalhaut'),
         ('Proxima Cen', 'Prox', 'Proxima~Cen'), ('NAME Barnards star', 'Barn', "Barnard's Star"),
         ('Wolf 359', 'Wolf', 'Wolf~359'), ('TRAPPIST-1', 'Trap', 'TRAPPIST-1'),
         ('BD05 1668', 'Luyten', "Luyten's Star"), ('Wolf 28', 'WolfTwoEight', 'Wolf~28')]
BY = {r['star']: r for r in S}

V1, V2 = SM['validation_B_N1'], SM['validation_B_N2']
rr = SM['applied_m5_median_B'] / SM['mult_old_B'] * (1.3 if DRIVE == 1 else 1.0)
ck('K1 calibrated coarse trigger multiple (median) agrees with the coarse class factor to 10 per cent',
   abs(rr - 1) < 0.10, 'median %.3f vs class %.3f (x%.3f); vis/dyn N=1 %.3f, N=2 %.3f'
   % (SM['applied_m5_median_B'], SM['mult_old_B'], rr, V1['c5'], V2['c5']))
bad = []
for r in S:
    ws = [F(w['ul6_W']) for w in WL if (w['star'] == r['star'] if w['set'] == 'T5' else w['system'] == r['system'])
          and w['set'] == r['set'] and math.isfinite(F(w['ul6_W']))]
    if ws and abs(min(ws) / F(r['ul6_W']) - 1) > 1e-9:
        bad.append(r['star'])
if DRIVE == 2:
    bad = ['x']
ck('K2 each quoted limit is the smallest over the star windows where the rule applies', not bad, bad[:3])
miss = [k for k, _, _ in NAMED if k not in BY] + (['x'] if DRIVE == 3 else [])
ck('K3 every named star has a value', not miss, miss)
gross = [r['star'] for r in S if not (1 / 3 < F(r['ratio_eirp90_new_old']) < 3)] + (['x'] if DRIVE == 4 else [])
ck('K4 per-window trigger power within x3 of the old class-factor power', not gross, gross)
if FAIL or DRIVE:
    print('FAILED: ' + ' '.join(FAIL))
    if DRIVE:
        print('drive %d %s' % (DRIVE, 'fired' if FAIL else 'did not fire'))
    sys.exit(1)

m('VbCoValNWin', V['n_windows'], 'coarse windows of the channel-response campaign used for the validation')
m('VbCoVisFive', '%.2f' % V['vis5'], 'campaign (own response) pooled 90 per cent power, coarse windows, T>=5')
m('VbCoDynFive', '%.2f' % V['dyn5'], 'the same from dynamic-spectrum injection')
m('VbCoNWinValOne', V1['n_windows'], 'of them without online averaging')
m('VbCoNWinValTwo', V2['n_windows'], 'of them with two channels averaged online')
m('VbCoCFiveOne', '%.2f' % V1['c5'], 'vis/dyn at T>=5, coarse windows without online averaging (applied)')
m('VbCoCFiveOneLo', '%.2f' % V1['c5_lo'], '5 per cent (window bootstrap)')
m('VbCoCFiveOneHi', '%.2f' % V1['c5_hi'], '95 per cent')
m('VbCoCFiveTwo', '%.2f' % V2['c5'], 'vis/dyn at T>=5, two channels averaged online (applied)')
m('VbCoCSixOne', '%.2f' % V1['c6'], 'vis/dyn at T>=6, N = 1 (applied to the limits)')
m('VbCoCSixTwo', '%.2f' % V2['c6'], 'vis/dyn at T>=6, N = 2')
m('VbCoNWin', SM['n_windows'], 'coarse and bright-star windows injected')
m('VbCoNInj', '{:,}'.format(int(SM['n_inj'])).replace(',', '\\,'), 'carriers injected into them')
m('VbCoNNoPremise', SM['n_premise_fail'], 'windows whose star spectrum already holds an unattributed group at T>=6')
m('VbCoMultFive', '%.2f' % SM['applied_m5_median_B'], 'median per-window trigger multiple of P_trig, coarse windows (calibrated)')
m('VbCoMultFiveLo', '%.2f' % SM['applied_m5_p05_B'], '5th percentile')
m('VbCoMultFiveHi', '%.2f' % SM['applied_m5_p95_B'], '95th percentile')
m('VbCoMultOld', '%.2f' % SM['mult_old_B'], 'the coarse class-factor multiple it replaces')
m('VbCoMultSix', '%.2f' % SM['applied_m6_median_B'], 'median per-window limit multiple, coarse windows (calibrated)')
rows = []
for key, stem, disp in NAMED:
    r = BY[key]
    ul, tr = F(r['ul6_W']), F(r['eirp90_W'])
    m('VbCo%sTrig' % stem, sci(tr), '%s: per-window trigger power of the best window (W; coarse except Vega, whose best is fine)' % key)
    m('VbCo%sUL' % stem, sci(ul) if math.isfinite(ul) else '--', '%s: upper limit T>=6, best window (W)' % key)
    m('VbCo%sOld' % stem, sci(F(r['eirp90_old_W'])), '%s: the old class-factor EIRP_90 (W)' % key)
    tw = [F(w['eirp90_W']) for w in WL if w['set'] == r['set'] and
          (w['star'] == r['star'] if w['set'] == 'T5' else w['system'] == r['system']) and math.isfinite(F(w['eirp90_W']))]
    if len(tw) > 1:
        m('VbCo%sTrigLo' % stem, sci(min(tw)), '%s: trigger power, lowest window (windows with unmasked channels)' % key)
        m('VbCo%sTrigHi' % stem, sci(max(tw)), '%s: trigger power, highest window' % key)
        if math.isfinite(F(r['ul6_range_hi_W'])):
            m('VbCo%sULHi' % stem, sci(F(r['ul6_range_hi_W'])), '%s: upper limit, highest window' % key)
    rows.append((disp, r))
for r in S:                                    # every other coarse-only system: table rows only
    if r['star'] not in [k for k, _, _ in NAMED]:
        rows.append((r['star'].replace('NAME ', '').replace(' ', '~'), r))
os.makedirs(os.path.dirname(OUT_TEX), exist_ok=True)
with open(OUT_TEX, 'w') as fh:
    fh.write('%% survey_numbers_round4021.tex: r40-R2 coarse-window per-window injections -- GENERATED by r2b_r40.py, '
             'do not hand-edit.\n')
    for k, (v, mean) in MAC.items():
        fh.write('\\newcommand{\\%s}{%s}%s\n' % (k, v, ('  % ' + mean) if mean else ''))
with open(OUT_TAB, 'w') as fh:
    fh.write('%% tab_r2b_coarse_r40.tex -- GENERATED by r2b_r40.py (round 4021).  columns: star & windows & best '
             'window nu (GHz) & channel (MHz) & trigger power (W) & upper limit T>=6 (W) [5--95 per cent] & old '
             'class-factor EIRP_90 (W)\n')
    for disp, r in rows:
        ul = F(r['ul6_W'])
        fh.write('%s & %s & %.1f & %.1f & $%s$ & %s & $%s$ \\\\\n' % (
            disp, r['n_windows'], F(r['best_nu_lo_GHz']), F(r['best_chan_Hz']) / 1e6, sci(F(r['eirp90_W'])),
            ('$%s$ [$%s$--$%s$]' % (sci(ul), sci(F(r['ul6_lo_W'])), sci(F(r['ul6_hi_W'])))) if math.isfinite(ul) else '--',
            sci(F(r['eirp90_old_W']))))
print('r2b_r40: %d stars; alpha Cen A trigger %s / limit %s W (old %s); -> %s' % (
    len(S), MAC['VbCoACenATrig'][0], MAC['VbCoACenAUL'][0], MAC['VbCoACenAOld'][0], OUT_TEX))
print('ALL CHECKS PASS')
