#!/usr/bin/env python3
"""r57-C AVG120 generator (rules_r57 C57-AVG, C57-C1..C3), prefix \\Zm, run 5730.
Inputs: results/C/hyd/{c57.json, c57_c2.json, c57_N_windows.csv.gz, c57_N2_rungs.csv} (hyd r57/c, code/C/hyd/c57_hyd.py + c57_c2.py),
record tables (read-only), r56-C corrected coarse tables.
Outputs: results/C/{survey_numbers_round5730.tex, macros_C.json, limitwin_N_r57.csv, coarse_window_limits_{record,c55}_r57.csv.gz,
coarse_window_limits_{record,c55}_r57_optionB.csv.gz, coarse_corr_factors_r57.json}."""
import json, os, re
import numpy as np
import pandas as pd

S = '<work>/SETI'
R57 = S + '/review_r57'
RC = R57 + '/results/C'
CH = S + '/r56build/i56/chain/'
H = json.load(open(RC + '/hyd/c57.json'))
H2 = json.load(open(RC + '/hyd/c57_c2.json'))['C2']
M = {}


def m(name, val, meaning, source):
    assert re.fullmatch(r'Zm[A-Za-z]+', name), name
    M['\\' + name] = dict(value=str(val), meaning=meaning, source=source)


f2 = lambda x: '%.2f' % x
# ---------------- C1: N of every window, limit-setting windows
NW = pd.read_csv(RC + '/hyd/c57_N_windows.csv.gz')
WL = pd.read_csv(CH + 'r43inputs/RAWA/R2/window_limits.csv')
FU = pd.read_csv(CH + 'r44inputs/R44/results/L/s14/further_window_limits.csv')
SL = pd.read_csv(S + '/review_r48/results/L/system_limits_L.csv')
EPS = {k.split('|')[1]: v for k, v in json.load(open(CH + 'r43inputs/RAWA/eps/eps_inj_6.json')).items()}
rows = []
for _, r in SL.iterrows():
    k = re.sub(r'\s*\(.*\)$', '', r.best_window); eb = k.split('|')[1]; nu = float(k.split('|')[2])
    w = WL[WL.key == k]
    if len(w):
        N, src, cw, mw = int(w.N.iloc[0]), 'record R2 window config', w.chan_width_Hz.iloc[0], w.m6.iloc[0]
    elif eb in EPS:
        N, src, cw, mw = int(EPS[eb]['N']), 'r43 eps Eri injection record (N field)', 976562.5, EPS[eb]['m6']
    else:
        f = FU[(FU.eb == eb) & ((FU.nu_lo - nu).abs() < 2e-3)]
        assert len(f) == 1, k
        N, src, cw, mw = int(f.N.iloc[0]), 'r44 further-window record (N field)', f.chan_width_Hz.iloc[0], f.m_w.iloc[0]
    rows.append(dict(system=r.system, key=k, N=N, N_source=src, chan_width_kHz=cw / 1e3, m6_record=mw, ul_nom_W=r.ul_nom_W))
LW = pd.DataFrame(rows).sort_values('ul_nom_W')
LW.to_csv(RC + '/limitwin_N_r57.csv', index=False)
nN = LW.N.value_counts().to_dict()
assert len(LW) == 60
m('ZmNLimWinNOne', nN.get(1, 0), 'fine-channel systems whose limit window has N=1 (no online averaging)', 'limitwin_N_r57.csv')
m('ZmNLimWinNTwo', nN.get(2, 0), 'fine-channel systems whose limit window has N=2', 'limitwin_N_r57.csv')
m('ZmNLimWinNFour', nN.get(4, 0), 'fine-channel systems whose limit window has N=4 (51 Eri)', 'limitwin_N_r57.csv')
m('ZmNLimWinAvg', int((LW.N >= 2).sum()), 'fine-channel systems whose limit window was averaged online (N>=2), eps Eri included', 'limitwin_N_r57.csv')
assert int(LW[LW.system == 'eps Eri'].N.iloc[0]) == 2
m('ZmMwNOneMed', f2(LW[LW.N == 1].m6_record.median()), 'median record multiple m_w of N=1 limit windows', 'limitwin_N_r57.csv')
m('ZmMwNTwoMed', f2(LW[LW.N == 2].m6_record.median()), 'median record multiple m_w of N=2 limit windows', 'limitwin_N_r57.csv')
m('ZmMwNTwoLo', f2(LW[LW.N >= 2].m6_record.min()), 'smallest m_w of the averaged (N>=2) limit windows', 'limitwin_N_r57.csv')
m('ZmMwNTwoHi', f2(LW[LW.N >= 2].m6_record.max()), 'largest m_w of the averaged (N>=2) limit windows', 'limitwin_N_r57.csv')
K1 = json.load(open(CH + 'r41inputs/K1/cvis_by_N.json'))
m('ZmRhoNTwo', f2(K1['own_response_by_N']['rhodyn_2_6']['ratio']),
  'record ratio of the 90%% point with the true N=2 channel response to that with the unaveraged profile (spectrum domain, T>=6; r41 K1)', 'cvis_by_N.json')
m('ZmRhoNOne', f2(K1['own_response_by_N']['rhodyn_1_6']['ratio']), 'same for N=1', 'cvis_by_N.json')
fc = NW[NW.set == 'fine'].N.value_counts().to_dict(); cc = NW[NW.set == 'coarse_record'].N.value_counts().to_dict()
m('ZmNFineWin', len(NW[NW.set == 'fine']), 'fine windows in the record window configuration', 'c57_N_windows.csv.gz')
m('ZmNFineWinNTwo', fc.get(2, 0), 'of which N=2', 'c57_N_windows.csv.gz')
m('ZmNFineWinNFour', fc.get(4, 0), 'of which N=4', 'c57_N_windows.csv.gz')
m('ZmNCoarseWin', len(NW[NW.set == 'coarse_record']), 'coarse windows in the record coarse configuration', 'c57_N_windows.csv.gz')
m('ZmNCoarseWinNTwo', cc.get(2, 0), 'of which N=2 (all TRAPPIST-1)', 'c57_N_windows.csv.gz')
assert set(NW[(NW.set == 'coarse_record') & (NW.N >= 2)].system) == {'TRAPPIST-1'}
assert (NW[NW.set == 'bright_T5'].N == 1).all()
CR = pd.read_csv(S + '/review_r56/results/C/coarse_window_limits_record_r56.csv.gz')
C55 = pd.read_csv(S + '/review_r56/results/C/coarse_window_limits_c55_r56.csv.gz')
VMA = pd.read_csv(S + '/review_r56/results/C/coarse_window_limits_vma_r56.csv.gz')
n2rows = int((CR.N >= 2).sum() + (C55.N >= 2).sum() + (VMA.N >= 2).sum())
assert set(CR[CR.N >= 2].system) | set(C55[C55.N >= 2].system) == {'TRAPPIST-1'}
m('ZmNCoarseRowsNTwo', n2rows, 'coarse limit rows with N>=2 (record + coarse windows of fine systems + VMA), all TRAPPIST-1', 'r56 C tables')
m('ZmNCoarseRowsAll', len(CR) + len(C55) + len(VMA), 'coarse limit rows in the r56 corrected tables', 'r56 C tables')
m('ZmNCoarseEbNTwo', CR[CR.N >= 2].eb.nunique(), 'TRAPPIST-1 observations (EBs) with averaged coarse windows', 'r56 C tables')

# ---------------- C2: fine split
assert H2['gate_reproduces_record']
for nm, key in (('NOne', 'at_star_N1'), ('NTwo', 'at_star_N2')):
    d = H2[key]
    m('ZmFine' + nm, f2(d['ratio6']), 'fine visibility/spectrum factor at the 90%% point (T>=6), %s at-star campaign windows' % key[-2:], 'c57_c2.json')
    m('ZmFine' + nm + 'Lo', f2(d['lo']), '5%% window bootstrap', 'c57_c2.json')
    m('ZmFine' + nm + 'Hi', f2(d['hi']), '95%% window bootstrap', 'c57_c2.json')
    m('ZmFine' + nm + 'NWin', d['n_windows'], 'campaign windows in this group (at star)', 'c57_c2.json')
m('ZmFinePooled', f2(H2['at_star']['ratio6']), 'pooled fine factor (record, applied to every fine limit)', 'c57_c2.json')
m('ZmFineNTwoNWinAll', H2['all_N2']['n_windows'], 'N=2 windows among all 49 campaign windows', 'c57_c2.json')
fN2 = H2['at_star_N2']
keep_fine = (fN2['lo'] <= 1.03 <= fN2['hi']) or abs(fN2['ratio6'] - 1.03) <= 0.05
m('ZmFineVerdict', 'keep' if keep_fine else 'change', 'C57-AVG fine verdict (keep pooled 1.03)', 'rule')
m('ZmOwnNTwo', f2(K1['own_response_by_N']['2_6']['ratio']), 'record own-response campaign vis/spectrum factor, N=2 windows (T>=6)', 'cvis_by_N.json')
m('ZmOwnNTwoNWin', K1['own_response_by_N']['2_6']['n_windows'], 'its N=2 windows', 'cvis_by_N.json')
m('ZmOwnNOne', f2(K1['own_response_by_N']['1_6']['ratio']), 'same, N=1 windows', 'cvis_by_N.json')

# ---------------- C3: coarse N=2
A = H['C3']['stepA']['pooled']; B = H['C3']['stepB']
assert H['C3']['stepA']['excluded'] and B['gate_ok'] and B['verdict'] == 'FOUND'
m('ZmCoarseRhoVis', f2(A['rho_vis5']), 'TRAPPIST-1 vis carriers: 90%% point with own N=2 response / with unaveraged profile (T>=5)', 'c57.json')
m('ZmCoarseNTwoTFive', f2(A['vis5_over_dyn5_record']), 'TRAPPIST-1 vis/spectrum factor at the trigger (T>=5), record carriers', 'c57.json')
for g, nm in (('N2', 'NTwo'), ('N1', 'NOne'), ('all', 'All')):
    for arm, an in (('paired_packed', 'SetA'), ('indep_packed', 'SetB'), ('both_packed', 'Both')):
        d = B[g][arm]
        m('ZmCoarse%s%s' % (nm, an), f2(d['c']), 'coarse vis/spectrum factor (T>=6, packing matched), %s windows, carrier set %s' % (g, arm.split('_')[0]), 'c57.json')
        m('ZmCoarse%s%sLo' % (nm, an), f2(d['lo']), '5%% window bootstrap', 'c57.json')
        m('ZmCoarse%s%sHi' % (nm, an), f2(d['hi']), '95%% window bootstrap', 'c57.json')
m('ZmCoarseNTwoSetBTFive', f2(B['N2']['indep_packed_T5']['c']), 'N=2, second carrier set, at the trigger T>=5', 'c57.json')
m('ZmCoarseNTwoSetBRecord', f2(B['N2']['indep_record']['c']), 'N=2, second carrier set vs single-carrier spectrum injections (record)', 'c57.json')
c_true = B['c_true_N2']
c6_app = B['c6_record_N2'] * float(CR[CR.N >= 2].c6_r56_factor.iloc[0])
fN2c = c_true / c6_app
m('ZmCtrueNTwo', f2(c_true), 'adopted N=2 coarse factor (both carrier sets pooled, floor 1.00)', 'c57.json')
m('ZmCappliedNTwo', f2(c6_app), 'N=2 coarse factor applied in v4.56', 'r56 C tables')
m('ZmCorrNTwo', '%.3f' % fN2c, 'multiplier on every N=2 (TRAPPIST-1) coarse limit', 'c57.json')
m('ZmCorrNTwoPct', '%.1f' % (100 * (1 - fN2c)), 'TRAPPIST-1 coarse limits fall by this percentage', 'c57.json')
m('ZmNVisCarrPerSet', '1\\,%03d' % (11 * 13 * 12 - 1000), 'vis carriers per set below the positive-control rung (11 windows x 13 power steps x 12)', 'response_injection_trials.csv')
m('ZmNTrialsRungWin', 12, 'vis carriers per power step per window in each set (one 12-carrier pass)', 'c57_N2_rungs.csv')
c_true1 = max(1.0, B['N1']['both_packed']['c'])
c6_app1 = float(CR[(CR.N == 1) & (CR.chan_width_Hz > 2.5e6)].c6.iloc[0])   # r56 tables already hold the corrected c6 (coarse rows)
assert np.allclose(CR[(CR.N == 1) & (CR.chan_width_Hz > 2.5e6)].c6, c6_app1)
assert abs(float(CR[CR.N >= 2].c6.iloc[0]) - c6_app) < 1e-9
fN1B = c_true1 / c6_app1
m('ZmCappliedNOne', f2(c6_app1), 'N=1 coarse factor applied in v4.56', 'r56 C tables')
m('ZmCtrueNOneOptB', f2(c_true1), 'N=1 coarse factor if both carrier sets are pooled (option B, not adopted by C)', 'c57.json')
m('ZmCorrNOneOptB', '%.3f' % fN1B, 'option B multiplier on every N=1 coarse limit', 'c57.json')
COLS = ['ul6_W', 'ul6_any_W', 'ul6_lo_W', 'ul6_hi_W', 'ul6_nodecor_W']
fac = {}
for nm, t in (('record', CR), ('c55', C55), ('vma', VMA)):
    for opt, f1 in (('', 1.0), ('_optionB', fN1B)):
        u = t.copy()
        coarse1 = (u.N == 1) & (np.abs(u.c6 - c6_app1) < 1e-9)      # option B touches N=1 coarse rows only, never fine-channel rows
        f = np.where(u.N >= 2, fN2c, np.where(coarse1, f1, 1.0))
        for c in COLS + ['c6']:
            u[c] = u[c] * f
        u['c6_r57_factor'] = f
        u.to_csv(RC + '/coarse_window_limits_%s_r57%s.csv.gz' % (nm, opt), index=False, compression='gzip')
tr = CR[CR.N >= 2]
best = tr.loc[tr.ul6_W.idxmin()]
m('ZmTrapCoarseBestOld', '%.2e' % best.ul6_W, 'TRAPPIST-1 best coarse window limit (record set), v4.56 factor', 'r56 C table')
m('ZmTrapCoarseBestNew', '%.2e' % (best.ul6_W * fN2c), 'same with the r57 factor', 'coarse_window_limits_record_r57.csv.gz')
json.dump(dict(N2=fN2c, N1=1.0, N1_optionB=fN1B, c_true_N2=c_true, c6_applied_N2=c6_app, c6_applied_N1=c6_app1,
               note='multiply the r56-corrected coarse tables; N1 option B only if note extends the both-sets rule'),
          open(RC + '/coarse_corr_factors_r57.json', 'w'), indent=1)
# checks
for k, v in M.items():
    assert v['value'] not in ('nan', 'inf'), k
with open(RC + '/survey_numbers_round5730.tex', 'w') as fh:
    fh.write('% r57-C (\\Zm, run 5730) generated by code/C/c_r57.py; do not edit\n')
    for k, v in M.items():
        fh.write('\\newcommand{%s}{%s}%% %s\n' % (k, v['value'], v['meaning'].replace('%%', '%').replace('%', '\\%')))
json.dump({k[1:]: v for k, v in M.items()}, open(RC + '/macros_C.json', 'w'), indent=1)
print(len(M), 'macros'); print(LW[LW.N >= 2][['system', 'N', 'chan_width_kHz', 'm6_record', 'ul_nom_W']].to_string())
for k in ('ZmFineNTwo', 'ZmFineNTwoLo', 'ZmFineNTwoHi', 'ZmFineNOne', 'ZmCoarseNTwoSetA', 'ZmCoarseNTwoSetB', 'ZmCtrueNTwo', 'ZmCorrNTwo',
          'ZmCoarseNOneSetB', 'ZmCoarseNOneBoth', 'ZmCorrNOneOptB', 'ZmTrapCoarseBestOld', 'ZmTrapCoarseBestNew', 'ZmFineVerdict'):
    print(k, M['\\' + k]['value'])
