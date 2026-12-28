#!/usr/bin/env python3
"""r56-C generator (\\Yf, run 5630): COARSE124 (CL-1.1, rule C56-C124 / C56-C-A,B,T1) and COARSEDRIFT (CG-3.2, C56-C-DRIFT).
Inputs (all from hyd r56/c, produced once by code/C/hyd/c56_multi.py + c56_anal.py; copies in results/C/hyd/):
  c56_anal.json, c56_windows.csv, c56_drift_windows.csv.gz
  coarse window limit tables used by v4.55: record RAWB/R2/coarse_window_limits.csv (v4.55 tree), r55-C coarse_window_limits_c55.csv.gz,
  vma_window_limits_c55.csv
Outputs: results/C/survey_numbers_round5630.tex, macros_C.json, coarse_window_limits_*_r56.csv(.gz) (corrected: ul6_* x factor(N)),
"""
import gzip, json, os, sys
import numpy as np
import pandas as pd

HERE = '<work>/SETI/review_r56'
RC = os.path.join(HERE, 'results', 'C')
H = os.path.join(RC, 'hyd')
A = json.load(open(os.path.join(H, 'c56_anal.json')))
P = pd.read_csv(os.path.join(H, 'c56_windows.csv'))
D = pd.read_csv(os.path.join(H, 'c56_drift_windows.csv.gz'))
SRC = {'record': '<work>/SETI/r55build/i55/chain/r43inputs/RAWB/R2/coarse_window_limits.csv',
       'c55': '<work>/SETI/review_r55/results/C/hyd/coarse_window_limits_c55.csv.gz',
       'vma': '<work>/SETI/review_r55/results/C/hyd/vma_window_limits_c55.csv'}
FAILS = []


def ck(name, ok, info=''):
    print(('OK   ' if ok else 'FAIL ') + name, info)
    if not ok:
        FAILS.append(name)


M = {}


def m(name, val, meaning, source):
    assert name.startswith('Yf') and name.isalpha(), name
    M[name] = dict(value=str(val), meaning=meaning, source=source)


ck('gate: record pooled c6/c5 reproduced (all, N1, N2)', A['gate_ok'])
T1 = A['T1']
c6 = T1['N1']['record']['c']; c6m = T1['N1']['multi']['c']
ck('T1 FOUND by rule C56-C-T1', A['T1_FOUND'], 'c6_multi N1 %.4f, explained %.3f' % (c6m, A['T1_found_rule']['explained_frac']))
fac = {1: A['corr_factor']['N1'], 2: A['corr_factor']['N2']}
ck('factor N1 = max(1,c6_multi)/c6_record', abs(fac[1] - max(1.0, c6m) / c6) < 1e-12)

# ---- corrected window tables (coarse rows only; fine-channel rows untouched)
COLS = ['ul6_W', 'ul6_any_W', 'ul6_lo_W', 'ul6_hi_W', 'ul6_nodecor_W']
summ = {}
for tag, path in SRC.items():
    t = pd.read_csv(path)
    co = t.chan_width_Hz > 2.5e6
    f = np.where(co, np.where(t.N.clip(upper=2) == 2, fac[2], fac[1]), 1.0)
    old = t.copy()
    for c in COLS:
        t[c] = t[c] * f
    t['c6'] = np.where(co, t.c6 * f, t.c6)
    t['c6_r56_factor'] = f
    ck('%s: coarse rows carried c6 = record N-class value' % tag,
       np.allclose(old.c6[co & (old.N == 1)], A['gate']['N1']['record']) and
       np.allclose(old.c6[co & (old.N >= 2)], A['gate']['N2']['record']))
    rat = (t.ul6_nodecor_W[co] / old.ul6_nodecor_W[co]).dropna()
    summ[tag] = dict(n=int(len(t)), n_coarse=int(co.sum()), n_N2=int((co & (t.N >= 2)).sum()),
                     ratio_min=float(rat.min()), ratio_max=float(rat.max()))
    out = os.path.join(RC, 'coarse_window_limits_%s_r56.csv.gz' % tag)
    t.to_csv(out, index=False, compression='gzip')
json.dump(dict(factor_N1=fac[1], factor_N2=fac[2], c_true=A['c_true'], c6_record=dict(N1=c6, N2=T1['N2']['record']['c']),
               tables=summ, columns_scaled=COLS + ['c6'], rule='coarse rows (chan_width_Hz > 2.5e6): x c_true(N)/c6_record(N)'),
          open(os.path.join(RC, 'coarse_corr_factors_r56.json'), 'w'), indent=1)
print(json.dumps(summ, indent=1))

# ---- macros: COARSE124
fw = '%.2f'
m('YfCvisCoarseOld', fw % c6, 'record coarse visibility/spectrum factor (N=1 pooled, 9 windows), as applied in v4.55', 'record r2b_fit validation_B_N1')
m('YfCvisCoarseOldLo', fw % T1['N1']['record']['lo'], '5 % bootstrap over windows, record factor', 'c56_anal T1.N1.record')
m('YfCvisCoarseOldHi', fw % T1['N1']['record']['hi'], '95 %', 'c56_anal')
m('YfCvisCoarse', fw % c6m, 'coarse visibility/spectrum factor with the same 12-carrier packing in both domains (N=1 pooled)', 'c56_anal T1.N1.multi')
m('YfCvisCoarseLo', fw % T1['N1']['multi']['lo'], '5 % window bootstrap of YfCvisCoarse', 'c56_anal')
m('YfCvisCoarseHi', fw % T1['N1']['multi']['hi'], '95 %', 'c56_anal')
m('YfCvisCoarseAll', fw % T1['all']['multi']['c'], 'same, all 11 windows pooled', 'c56_anal T1.all.multi')
m('YfCvisCoarseNTwo', fw % T1['N2']['multi']['c'], 'same, the 2 windows with online averaging N=2', 'c56_anal T1.N2.multi')
m('YfCvisCoarseNTwoOld', fw % T1['N2']['record']['c'], 'record N=2 factor', 'record')
m('YfCvisFine', fw % 1.026291349178584, 'fine-channel visibility/spectrum factor (record c_vis_A, unchanged)', 'record validation.json')
m('YfCvisHold', fw % T1['N1']['hold']['c'], 'packed carriers with the block-median baseline held fixed (attribution arm)', 'c56_anal T1.N1.hold')
m('YfCvisSingle', fw % T1['N1']['single']['c'], 'single carriers at the campaign slots (attribution arm)', 'c56_anal T1.N1.single')
m('YfExplainedPct', '%.0f' % (100 * A['T1_found_rule']['explained_frac']), 'share of the excess (c6-1) explained by packing (per cent)', 'c56_anal')
m('YfNWin', '11', 'coarse windows of the visibility campaign', 'record')
m('YfNWinNOne', str(int((P.N == 1).sum())), 'of which N=1', 'c56_windows')
m('YfNCarrVis', '{:,}'.format(int(P.n_vis.sum())).replace(',', '\\,'), 'visibility carriers below the positive-control rung (record 1,716)', 'trials csv')
m('YfNTonesPerPass', '12', 'carriers added together per pass in each coarse window (inject_vis_v401 layout)', 'c56_multi meta')
m('YfNChanSep', '8', 'channel spacing of the packed carriers in 128-channel windows', 'c56_multi meta')
m('YfNBlocks', '2', 'block-median baseline blocks in a coarse window (max(2, n//65))', 'record search code')
tl = P[P.N == 1]['Tsingle_over_Tmulti_8']
m('YfTLossPct', '%.0f' % (100 * (1 - 1 / tl.median())), 'loss of T of a carrier when 11 others share its window (rung 8, N=1 median, per cent)', 'c56_windows')
m('YfTLossLoPct', '%.0f' % (100 * (1 - 1 / tl.min())), 'same, smallest window', 'c56_windows')
m('YfTLossHiPct', '%.0f' % (100 * (1 - 1 / tl.max())), 'same, largest window', 'c56_windows')
tv = P[P.N == 1]['Tmulti_over_Tvis_8']
m('YfTMultiOverVis', '%.2f' % tv.median(), 'median T packed spectrum / T visibilities at rung 8 (N=1)', 'c56_windows')
m('YfWinOldLo', fw % A['C_A']['c6_w_min'], 'record comparison: smallest per-window factor (11 windows)', 'c56_anal C_A')
m('YfWinOldHi', fw % A['C_A']['c6_w_max'], 'record comparison: largest per-window factor', 'c56_anal C_A')
m('YfCarrOldLo', fw % A['C_A']['percarrier_p05'], 'record comparison: per-carrier power ratio, 5th percentile', 'c56_anal C_A')
m('YfCarrOldHi', fw % A['C_A']['percarrier_p95'], '95th percentile', 'c56_anal C_A')
P1 = P[P.N == 1]
m('YfWinLo', fw % P1.c6_w_multi.min(), 'packed comparison: smallest per-window factor (N=1)', 'c56_windows')
m('YfWinHi', fw % P1.c6_w_multi.max(), 'packed comparison: largest per-window factor (N=1)', 'c56_windows')
m('YfCorrNOne', '%.3f' % fac[1], 'multiplier on every N=1 coarse limit (c_true/1.24)', 'c56_anal')
m('YfCorrNTwo', '%.3f' % fac[2], 'multiplier on every N>=2 coarse limit', 'c56_anal')
m('YfCorrPct', '%.0f' % (100 * (1 - fac[1])), 'N=1 coarse limits fall by this many per cent', 'c56_anal')
m('YfNCoarseRows', str(sum(s['n_coarse'] for s in summ.values())), 'coarse rows rescaled across the three window tables', 'tables')
m('YfNCoarseRowsNTwo', str(sum(s['n_N2'] for s in summ.values())), 'of which N>=2', 'tables')
mw_new = 3.3 * max(1.0, c6m)
m('YfMwCoarse', '%.1f' % mw_new, 'coarse m_w = median m6 3.3 x new factor (was 3.3 x 1.24 = 4.0)', 'r55 L M1 x c56')

# ---- macros: COARSEDRIFT (search's own drift range from the result json)
D = D[D.ok == True].copy()
D['moved'] = D.dmax_json * D.span_s / D.chanw
m('YfDriftNWin', '{:,}'.format(len(D)).replace(',', '\\,'), 'coarse windows (record config: coarse-only + coarse windows of fine systems)', 'c56_drift')
m('YfDriftLtOnePct', '%.0f' % (100 * (D.moved < 1).mean()), 'coarse windows where the largest searched drift moves < 1 channel over the observation (per cent)', 'c56_drift')
m('YfDriftChanMed', '%.2f' % D.moved.median(), 'median channels moved by the largest searched drift', 'c56_drift')
m('YfDriftChanMax', '%.1f' % D.moved.max(), 'largest channels moved', 'c56_drift')
m('YfDriftChanNinetyFive', '%.1f' % D.moved.quantile(.95), '95th percentile channels moved', 'c56_drift')
m('YfDriftMaxKHz', '%.1f' % (D.dmax_json.median() / 1e3), 'median largest searched drift (kHz/s)', 'result json')
m('YfDriftSpanMin', '%.0f' % (D.span_s.median() / 60), 'median observation span (minutes)', 'result json')
m('YfDriftNTrialsMed', '%.0f' % D.n_drift.median(), 'median number of drift trials in a coarse window', 'result json')
m('YfDriftNTrialsMin', '%d' % D.n_drift.min(), 'fewest drift trials', 'result json')
m('YfDriftNTrialsMax', '%d' % D.n_drift.max(), 'most drift trials', 'result json')
fr = np.minimum(1.0, D.chanw / (D.dmax_json * D.span_s))   # fraction of U(-dmax,dmax) drifts that move < 1 channel
m('YfDriftCarrLtOnePct', '%.0f' % (100 * fr.mean()), 'injected coarse carriers (uniform drift) that move < 1 channel, averaged over windows (per cent)', 'c56_drift')

ck('macro count', len(M) > 30, str(len(M)))
ck('visibility carriers = record 1,716', int(P.n_vis.sum()) == 1716, str(int(P.n_vis.sum())))
with open(os.path.join(RC, 'survey_numbers_round5630.tex'), 'w') as fh:
    fh.write('% r56-C (\\Yf, run 5630) generated by code/C/c_r56.py; do not edit\n')
    for k, v in M.items():
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, v['value'], v['meaning']))
json.dump(M, open(os.path.join(RC, 'macros_C.json'), 'w'), indent=1)
for k, v in M.items():
    print('%-24s %s' % (k, v['value']))
print('FAILS', len(FAILS), FAILS)
sys.exit(1 if FAILS else 0)
