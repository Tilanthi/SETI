# r58-L stage R3b (rule L58-R2): copy of l_r57_r3.py with input changes (a) G 272-61 A re-formed (no loss), (b) G 272-61 B credited,
# (c) E's coverage loss factors (variant ALL adopted; variant R kept in LOSSV), (e) topocentric-binning check. Outputs *_L58.csv.
# N=1 1.0352, N=2 0.9756) through the record coarse rule; all-83 coverage, Table 5 coarse columns, Table 6 rows, nearest-star ratios.
# Exec'd by l_r57.py after the r56 stages (namespace holds r56 OLD/NEWT/ALn/CBn/CBALL_n/NEWA/AC/T6/RES2/Pa2/Pfc2/Pf2/...).
import csv, gzip, json, math, os, re
import numpy as np
import pandas as pd

RC7 = '<work>/SETI/review_r57/results/C'
N7 = {t: rgz(os.path.join(RC7, 'coarse_window_limits_%s_r57_optionB.csv.gz' % t)) for t in ('record', 'c55', 'vma')}
F7 = {r['key']: float(r['c6_r57_factor']) for t in N7 for r in N7[t]}
FC7 = json.load(open(os.path.join(RC7, 'coarse_corr_factors_r57.json')))
# α Cen A own-product rescale (L56-R5) on top of the r57 table
N7A = []
for r in N7['record']:
    r = dict(r)
    if r['key'] in AC:
        sc = AC[r['key']]['m6_A'] / float(r['m6'])
        for col in ('ul6_W', 'ul6_any_W', 'ul6_lo_W', 'ul6_hi_W', 'ul6_nodecor_W', 'eirp90_W'):
            r[col] = repr(float(r[col]) * sc)
        r['m6'] = repr(AC[r['key']]['m6_A'])
    N7A.append(r)
# L57-G (ruling C57-G272): G 272-61 A position loss carried by its product, never applied -> limit / 0.51743 on all its windows
G272LOSS = json.load(open('<work>/SETI/review_r57/results/E/e57_out.json'))['g272']['A_plx_loss']
_PB = json.load(open('<work>/SETI/review_r58/results/E/posaud_b_E58.json'))
_EO = json.load(open('<work>/SETI/review_r58/results/E/e58_out.json'))['posaud']
_GK = sorted([r['key'] for r in N7A if r['star'] == 'G 272-61A' and r['eb'] == 'A002_X877e41_X14c1'], key=lambda k: float(k.rsplit('|', 1)[1]))
_GKB = sorted([r['key'] for r in N7A if r['star'] == 'G 272-61B' and r['eb'] == 'A002_X877e41_X14c1'], key=lambda k: float(k.rsplit('|', 1)[1]))
RATIO_A = {k: _PB['ratios']['spw%d' % i]['A_bary_over_A_app_r40'] for i, k in enumerate(_GK)}
RATIO_B = {k: _PB['B_bary_new']['spw%d' % i]['EIRP_min_W'] / _PB['B_app_new']['spw%d' % i]['EIRP_min_W'] for i, k in enumerate(_GKB)}
ck('L58-R2 G 272-61 windows: 4 A + 4 B in frequency order', len(RATIO_A) == 4 and len(RATIO_B) == 4, (RATIO_A, RATIO_B))
G272K = []
for r in N7A:
    if r['key'] in RATIO_A:
        for col in ('ul6_W', 'ul6_any_W', 'ul6_lo_W', 'ul6_hi_W', 'ul6_nodecor_W', 'eirp90_W'):
            r[col] = repr(float(r[col]) * RATIO_A[r['key']])
        G272K.append(r['key'])
    if r['key'] in RATIO_B:
        for col in ('ul6_W', 'ul6_any_W', 'ul6_lo_W', 'ul6_hi_W', 'ul6_nodecor_W', 'eirp90_W'):
            r[col] = repr(float(r[col]) * RATIO_B[r['key']])
J57['g272'] = dict(loss=G272LOSS, keys=G272K)
# (c) E coverage loss factors
_PW = pd.read_csv('<work>/SETI/review_r58/results/E/posaud_windows_E58.csv')
_PW = _PW[(_PW.offset_beams >= 0.1) & ~_PW.key.str.startswith('G 272-61')]
LOSSV = {'R': {}, 'ALL': {}}
for _, r in _PW.iterrows():
    f_ = float(r['loss']) / float(r['record_eta_px'])
    LOSSV['ALL'][(r['cfg'], r['key'])] = f_
    if str(r['sample']).startswith('plx>=100'):
        LOSSV['R'][(r['cfg'], r['key'])] = f_
_LC = {k: f_ for (c, k), f_ in LOSSV['ALL'].items() if c == 'coarseB'}
for r in N7A:
    if r['key'] in _LC:
        for col in ('ul6_W', 'ul6_any_W', 'ul6_lo_W', 'ul6_hi_W', 'ul6_nodecor_W', 'eirp90_W'):
            r[col] = repr(float(r[col]) / _LC[r['key']])
CB7, AL7 = run_rule(N7A)
# (b) G 272-61 B through the record coarse rule with its own star key (the record filter excludes star B)
_SRCB = SRC.replace(" and w['star'] != 'G 272-61B'", "").replace("sk = w['star'] if w['set'] == 'T5' else w['system']", "sk = w['star']")
assert _SRCB != SRC
_nsb = dict(B['HG']); _nsb['CWLIN'] = [r for r in N7A if r['key'] in RATIO_B]; _nsb['ALLREC'] = []
exec(compile(_SRCB, 'l_r48 rule (G 272-61 B)', 'exec'), _nsb)
CBB = _nsb['CB']; ALB = {r['key']: r for r in _nsb['ALLREC']}
ck('L58-R2 G 272-61 B: 4 windows with record-rule limits', len(ALB) == 4 and list(CBB) == ['G 272-61B'], list(CBB))
print('   L58-R2 G 272-61 B best limit %.4e W (%s), windows %s' % (CBB['G 272-61B']['ul'], CBB['G 272-61B']['key'], {k: '%.4e' % v['ul'] for k, v in ALB.items()}), flush=True)
_N75 = []
for r in N7['c55'] + N7['vma']:
    if r['key'] in _LC:
        r = dict(r)
        for col in ('ul6_W', 'ul6_any_W', 'ul6_lo_W', 'ul6_hi_W', 'ul6_nodecor_W', 'eirp90_W'):
            r[col] = repr(float(r[col]) / _LC[r['key']])
    _N75.append(r)
ck('L58-R2 every coarse loss factor applied to exactly one limit row', sum(r['key'] in _LC for r in N7A + _N75) == len(_LC), '%d/%d' % (sum(r['key'] in _LC for r in N7A + _N75), len(_LC)))
CB75, AL75 = run_rule(_N75)
AL7.update(AL75)
# r56 reference = ALn with α Cen A rows from ALa (L56-R5)
REF56 = dict(ALn); REF56.update({k: v for k, v in ALa.items() if k in AC})
g7 = max(abs(AL7[k]['ul'] / REF56[k]['ul'] / F7[k] / (RATIO_A[k] if k in G272K else 1.0) * _LC.get(k, 1.0) - 1) for k in AL7)
ck('L58-R2: four G 272-61 A windows re-formed', len(G272K) == 4, G272K)
_g7l = sorted(((abs(AL7[k]['ul'] / REF56[k]['ul'] / F7[k] / (RATIO_A[k] if k in G272K else 1.0) * _LC.get(k, 1.0) - 1), k) for k in AL7), reverse=True)[:6]
print('   L58-R2 gate worst:', _g7l, flush=True)
ck('L57-R3 gate: every window limit = r56 window limit x c6_r57_factor', len(AL7) == len(REF56) and g7 < 1e-9, '%d windows, %.1e' % (len(AL7), g7))
CBALL7 = dict(CB7)
for s_ in CB75:
    if s_ not in CBALL7 or CB75[s_]['ul'] < CBALL7[s_]['ul']:
        CBALL7[s_] = CB75[s_]
CB56A = dict(CBALL_n); CB56A['alpha Cen A'] = CBa['alpha Cen A']
SW7 = [(s_, CB56A[s_]['key'], CBALL7[s_]['key']) for s_ in CBALL7 if s_ in CB56A and CB56A[s_]['key'] != CBALL7[s_]['key']]
print('   L57-R3 best-window switches:', SW7, flush=True)
J57['r3_switches'] = SW7
# coverage
COALL3 = {}
for k, d in COALL2.items():
    r_ = AL7[k]['ul'] / ALn[k]['ul']
    d3 = dict(d); d3['U'] = d['U'] * r_
    if 'ul' in d:
        d3['ul'] = d['ul'] * r_
    COALL3[k] = d3
# U formula gate on existing coarse windows (U*m6/ul = 1)
_TROW = {r['key']: r for r in N7A + _N75}
_gU = max(abs(COALL3[k]['U'] * float(_TROW[k]['m6']) / AL7[k]['ul'] - 1) for k in COALL3 if k in _TROW and k in AL7)
ck('L58-R2 U = ul/m6 for the existing coarse coverage windows', _gU < 1e-6, '%.1e' % _gU)
for k in RATIO_B:
    COALL3[k] = dict(system='G 272-61A', c=CCA[k], U=ALB[k]['ul'] / float(_TROW[k]['m6']), ul=ALB[k]['ul'], C=ALB[k]['C'], cls=ALB[k]['cls'])
_fmain = {k for c, k in LOSSV['ALL'] if c == 'main'}
_fmain_known = {w['key'] for s_ in MAINSYS for w in BYS[s_] if is_fine(w)}
_fco = {k for c, k in LOSSV['ALL'] if c == 'coarseB'}
_fmain_nc = sorted(_fmain - _fmain_known)
print('   L58-R2 flagged main-config windows that are not credited fine windows (no exposure, no limit; ignored):', _fmain_nc, flush=True)
for k in _fmain_nc:
    for var in LOSSV:
        LOSSV[var].pop(('main', k), None)
J58['r2_flagged_not_credited'] = _fmain_nc
ck('L58-R2 every flagged coarse window is a credited coverage window', _fco <= set(COALL3), sorted(_fco - set(COALL3)))
J58['r2_coarse_limit_windows_flagged'] = [(s_, CBALL7[s_]['key'], _LC[CBALL7[s_]['key']]) for s_ in CBALL7 if CBALL7[s_]['key'] in _LC] if 'CBALL7' in dir() else []
COALL3_NOLOSS = {k: dict(v) for k, v in COALL3.items()}


def coall_variant(var):
    """COALL3 as built carries ALL coarse losses (through the limits); undo those not in the variant"""
    out = {k: dict(v) for k, v in COALL3_NOLOSS.items()}
    for (c, k), f_ in LOSSV['ALL'].items():
        if c == 'coarseB' and (c, k) not in LOSSV[var]:
            out[k]['U'] = out[k]['U'] * f_
            if 'ul' in out[k]:
                out[k]['ul'] = out[k]['ul'] * f_
    return out


LOSS_F = {}
_qmb0 = GU.get('_q_main_bins_orig') or GU['q_main_bins']
GU['_q_main_bins_orig'] = _qmb0
_qwm0 = GU.get('_q_window_mean_orig') or GU['q_window_mean']
GU['_q_window_mean_orig'] = _qwm0
GU['_loss_on'] = True


def _qmb(w, E):
    f_ = LOSS_F.get(w['key'], 1.0) if GU['_loss_on'] else 1.0
    return _qmb0(w, E * f_)


def _qwm(w, E):
    GU['_loss_on'] = False
    try:
        return _qwm0(w, E)
    finally:
        GU['_loss_on'] = True


GU['q_main_bins'] = _qmb
GU['q_window_mean'] = _qwm


def set_variant(var):
    global COALL3
    LOSS_F.clear()
    LOSS_F.update({k: f_ for (c, k), f_ in LOSSV[var].items() if c == 'main'})
    COALL3 = coall_variant(var)
    return COALL3


VARRES = {}
for var in ('none', 'R', 'ALL'):
    if var == 'none':
        LOSSV['none'] = {}
    set_variant(var)
    _r = all_union(1e15, COALL3, list(MAINSYS), fur_bins_searched)
    VARRES[var] = dict(all=pop_summary(_r, sorted(_r)), fine=pop_summary(all_union(1e15, {}, list(MAINSYS), fur_bins_searched), list(MAINSYS)))
    print('   L58-R2 variant %-4s all: lam6 %.4f P6 %.4f f95 %.4f | fine-60: lam6 %.4f P6 %.4f' % (var, VARRES[var]['all']['lam6'], VARRES[var]['all']['P6'],
          VARRES[var]['all']['f95'], VARRES[var]['fine']['lam6'], VARRES[var]['fine']['P6']), flush=True)
J58['r2_variants'] = VARRES
set_variant('ALL')
# fine limits of flagged windows (limit windows among them)
FLIM = []
for s_ in MAINSYS:
    bw = best_window(s_, 'nom')
    fs = [w for w in BYS[s_] if is_fine(w) and w['key'] in LOSS_F]
    if not fs:
        continue
    u0 = ul(bw, 'nom')
    cand = [(ul(w, 'nom') / LOSS_F.get(w['key'], 1.0), w['key']) for w in BYS[s_] if is_fine(w) and np.isfinite(ul(w, 'nom'))]
    u1, k1 = min(cand)
    FLIM.append(dict(system=s_, best_key=bw['key'], ul_old=u0, ul_new=min(u0 / LOSS_F.get(bw['key'], 1.0), u1), best_key_new=k1 if u1 < u0 / LOSS_F.get(bw['key'], 1.0) else bw['key'],
                     best_flagged=bw['key'] in LOSS_F, in_fold=s_ in FOLD))
J58['r2_fine_limits'] = FLIM
print('   L58-R2 fine limits of systems with flagged fine windows:', [(r['system'], '%.3e -> %.3e' % (r['ul_old'], r['ul_new']), r['best_flagged'], r['in_fold']) for r in FLIM], flush=True)
RES3 = all_union(1e15, COALL3, list(MAINSYS), fur_bins_searched)
Pf3 = pop_summary(all_union(1e15, {}, list(MAINSYS), fur_bins_searched), sys_fine)
Pfc3 = pop_summary(RES3, sys_fine)
Pa3 = pop_summary(RES3, sys_all)
print('   L58-R2 fine-60 (fine windows only) now %.4f / %.4f (v4.57 %.4f / %.4f)' % (Pf3['lam6'], Pf3['P6'], Pf2['lam6'], Pf2['P6']), flush=True)
for tag, P0_, P1_ in (('60 incl coarse', Pfc2, Pfc3), ('all 83', Pa2, Pa3)):
    print('   L57-R3 %-15s lam6 %.4f -> %.4f  P6 %.4f -> %.4f  f95 %.4f -> %.4f  q>0.5 %d -> %d  medW %.3f -> %.3f  coarse share %.3f -> %.3f'
          % (tag, P0_['lam6'], P1_['lam6'], P0_['P6'], P1_['P6'], P0_['f95'], P1_['f95'], P0_['n_qhalf'], P1_['n_qhalf'], P0_['medW'], P1_['medW'],
             P0_['coarse_share_lam6'], P1_['coarse_share_lam6']), flush=True)
J57['r3_pop'] = dict(fine=Pf3, fine_with_coarse_old=Pfc2, fine_with_coarse=Pfc3, all_old=Pa2, all=Pa3)
ROWS3 = []
for s_ in sys_all:
    x, x0 = RES3[s_], RES2[s_]
    q1 = x['I'] / x['W'] if x['W'] else 0.0; q0 = x0['I'] / x0['W'] if x0['W'] else 0.0
    ROWS3.append(dict(system=s_, sample=('fine' if s_ in MAINSYS else 'coarse-only'), all_GHz='%.2f' % x['W'], B6='%.2f' % x['I6'], q='%.2f' % q1,
                      B6_exact=round(x['I6'], 5), q_exact=round(q1, 5), B6_v456='%.2f' % x0['I6'], q_v456='%.2f' % q0, all_GHz_v456='%.2f' % x0['W']))
AW3 = pd.DataFrame(ROWS3)
AW3.to_csv(os.path.join(OUT57, 'tab5_allwin_L58.csv'), index=False)
I6r = [round(v, 2) for v in AW3.B6_exact]; qr = [round(v, 2) for v in AW3.q_exact]
lam_r = sum(I6r) / 64; P_r = float(np.prod([1 - v / 64 for v in I6r])); f_r = f95_([v for v in qr if v > 0])
ck('L57-R3 2-dp table columns reproduce the printed all-83 numbers', '%.1f' % lam_r == '%.1f' % Pa3['lam6'] and round(100 * P_r) == round(100 * Pa3['P6'])
   and round(100 * f_r) == round(100 * Pa3['f95']), '%.3f %.3f %.3f vs %.3f %.3f %.3f' % (lam_r, P_r, f_r, Pa3['lam6'], Pa3['P6'], Pa3['f95']))
chg5 = AW3[(AW3['sample'] == 'fine') & ((AW3.B6 != AW3.B6_v456) | (AW3.q != AW3.q_v456))]
chg6 = AW3[(AW3['sample'] != 'fine') & ((AW3.B6 != AW3.B6_v456) | (AW3.q != AW3.q_v456) | (AW3.all_GHz != AW3.all_GHz_v456))]
J57['r3_tab5_changed'] = chg5[['system', 'B6_v456', 'B6', 'q_v456', 'q']].values.tolist()
J57['r3_tab6_width_changed'] = chg6[['system', 'B6_v456', 'B6', 'q_v456', 'q']].values.tolist()
print('   L57-R3 Table 5 coarse columns changed (2 dp):', J57['r3_tab5_changed'], flush=True)
print('   L57-R3 coarse-only widths changed (2 dp):', J57['r3_tab6_width_changed'], flush=True)
# Table 6 rows (from the r56 rows: same parse, new rule values)
TROW7 = {r['key']: r for r in N7A + _N75}
T7R = []
for rr in T6:
    s_ = rr['system']
    b7 = CBALL7[s_]
    w7 = TROW7[b7['key']]
    mw7 = float(w7['m6']) * float(w7['c6'])
    Ab = 1.0 if b7['key'] in G272K else float(rr['A_beam']) * _LC.get(b7['key'], 1.0)
    e2 = 4 * math.pi * (float(rr['d_pc']) * 3.0856775814913673e16) ** 2 * 5 * float(rr['sigma_mJy']) * 1e-29 * 15.625e6 * float('%.2f' % mw7) * \
        float(rr['K']) / (float('%.2f' % Ab) * float(rr['coherence']))
    x = RES3.get(s_)
    T7R.append(dict(row=rr['row'], system=s_, d_pc=rr['d_pc'], nu_GHz=rr['nu_GHz'], sigma_mJy=rr['sigma_mJy'], K=rr['K'], A_beam='%.2f' % Ab, A_beam_v456=rr['A_beam'],
                    coherence=rr['coherence'], coh_class=rr['coh_class'], m_w_v456=rr['m_w'], m_w=('%.2f' % mw7), ul_v456_W=rr['ul_W'],
                    printed_v456=rr['printed_new'], ul_W=b7['ul'], printed=sci(b7['ul']), factor=b7['ul'] / rr['ul_W'], best_key=b7['key'],
                    switched=b7['key'] != rr['best_key_new'], N=w7['N'], eq2_over_ul=e2 / b7['ul'],
                    all_GHz=('%.2f' % x['W']) if x else rr['all_GHz'], B6_GHz=('%.2f' % x['I6']) if x else rr['B6_GHz'],
                    q=('%.2f' % (x['I'] / x['W'] if x['W'] else 0)) if x else rr['q'], all_GHz_v456=rr['all_GHz'], B6_GHz_v456=rr['B6_GHz'], q_v456=rr['q']))
T7D = pd.DataFrame(T7R)
T7D.to_csv(os.path.join(OUT57, 'tab_coarse_rows_L58.csv'), index=False)
ck('L57-R3 Eq. 2 from the printed inputs reproduces each Table 6 limit within 6 per cent', all(abs(r['eq2_over_ul'] - 1) <= 0.06 for r in T7R),
   [(r['row'], round(r['eq2_over_ul'], 3)) for r in T7R if abs(r['eq2_over_ul'] - 1) > 0.06])
J57['r3_tab6_printed_changes'] = [(r['row'], r['printed_v456'], r['printed'], r['m_w_v456'], r['m_w']) for r in T7R if r['printed'] != r['printed_v456'] or r['m_w'] != r['m_w_v456']]
print('   L57-R3 Table 6 changes (row, UL v4.56 -> new, m_w v4.56 -> new):', J57['r3_tab6_printed_changes'], flush=True)
UL7 = {r['row']: r['ul_W'] for r in T7R}
NR7 = {k: UL7[row] / ARECIBO for k, row in (('aA', '$\\alpha$~Cen~A'), ('aB', '$\\alpha$~Cen~B'), ('px', 'Proxima Centauri'), ('bn', "Barnard's Star"),
                                             ('wf', 'Wolf~359'), ('ly', "Luyten's Star"))}
J57['r3_nearest'] = NR7
print('   L57-R3 nearest / Arecibo:', {k: round(v, 3) for k, v in NR7.items()}, flush=True)
ratios7 = [CBALL7[s_]['ul'] / ul(best_window(s_, 'nom'), 'nom') for s_ in MAINSYS if s_ in CBALL7]
J57['r3_coarse_over_fine'] = dict(n=len(ratios7), median=float(np.median(ratios7)), min=float(min(ratios7)))
n15f = sum(CBALL7[s_]['ul'] <= 1e15 for s_ in MAINSYS if s_ in CBALL7)
n15c = sum(r['ul_W'] <= 1e15 for r in T7R if r['system'] not in ('alpha Cen A', 'alpha Cen B', 'Sirius A', 'Fomalhaut'))
J57['r3_counts'] = dict(fine_coarse_le_1e15=n15f, tab6_stat_le_1e15=n15c, tau_cet=CBALL7.get('tau Cet', {}).get('ul'), eps_eri=CBALL7.get('eps Eri', {}).get('ul'),
                        trappist_coarse=CBALL7.get('TRAPPIST-1', {}).get('ul'))
print('   L57-R3 counts:', J57['r3_counts'], 'coarse/fine', J57['r3_coarse_over_fine'], flush=True)
# macros (\Zs, run 5740): only quantities this stage recomputes
k_ = round(100 / (100 * Pa3['P6']))
m('ZsCoarseCorrOne', '%.2f' % (FC7['c6_applied_N1'] * FC7['N1_optionB']), 'coarse visibility/spectrum factor, unaveraged windows (both carrier sets)', 'C57-AVG-B')
m('ZsCoarseCorrTwo', '%.2f' % FC7['c_true_N2'], 'same for the averaged (N=2) windows of TRAPPIST-1', 'C57-AVG-B')
m('ZsAllExp', '%.1f' % Pa3['lam6'], 'expected Band 6 detections at 1e15 W, all systems (v4.56 \\YlAllExp)', 'L57-R3')
m('ZsAllExpTwo', '%.2f' % Pa3['lam6'], 'same, two decimals', 'L57-R3')
m('ZsAllNonePct', '%.0f' % (100 * Pa3['P6']), 'chance of none, all systems, per cent', 'L57-R3')
m('ZsAllNoneWord', 'one time in %s' % WORDS[k_] if k_ < len(WORDS) else 'one time in %d' % k_, 'chance of none in words', 'L57-R3')
m('ZsAllFNinetyFive', '%.0f' % (100 * Pa3['f95']), 'f95 all systems, per cent', 'L57-R3')
m('ZsAllNQHalf', str(Pa3['n_qhalf']), 'systems with mean recovery above 0.5, all systems', 'L57-R3')
m('ZsAllWidthMed', '%.1f' % Pa3['medW'], 'median width searched per system, all systems (GHz)', 'L57-R3')
m('ZsAllCoarseSharePct', '%.0f' % (100 * Pa3['coarse_share_lam6']), 'coarse share of the all-83 expectation, per cent', 'L57-R3')
m('ZsFineCExp', '%.2f' % Pfc3['lam6'], 'expected detections, 60 fine systems incl. coarse windows', 'L57-R3')
m('ZsTabFiveBSixAdded', '%.0f' % (64 * (Pfc3['lam6'] - Pf3['lam6'])), 'Band 6 effective width added by coarse windows of the 60 (GHz)', 'L57-R3')
NR7['g2'] = UL7['G~272-61~A'] / ARECIBO
J57['r3_nearest'] = NR7
for key, nm in (('g2', 'ZsGtwoAOverArecibo'), ('aA', 'ZsAcenAOverArecibo'), ('aB', 'ZsAcenBOverArecibo'), ('px', 'ZsProximaOverArecibo'), ('bn', 'ZsBarnardOverArecibo'),
                ('wf', 'ZsWolfOverArecibo'), ('ly', 'ZsLuytenOverArecibo')):
    m(nm, ('%#.2g' % NR7[key]) if NR7[key] < 3 else fmt_ratio(NR7[key]), 'limit / Arecibo EIRP (2e13 W), option-B coarse limits', 'L57-R3')
for row, nm in (('$\\alpha$~Cen~A', 'ZsAcenAUl'), ('$\\alpha$~Cen~B', 'ZsAcenBUl'), ('Proxima Centauri', 'ZsProximaUl'), ('G~272-61~A', 'ZsGtwoAUl'), ("Barnard's Star", 'ZsBarnardUl'),
                ('Wolf~359', 'ZsWolfUl'), ("Luyten's Star", 'ZsLuytenUl'), ('Sirius~A', 'ZsSiriusAUl'), ('Fomalhaut', 'ZsFomalhautUl')):
    m(nm, sci(UL7[row]), 'Table 6 limit (W), option-B coarse limits', 'L57-R3')
for row, nm in (('G~272-61~A', 'ZsTabSevenGtwoAUl'), ('Proxima Centauri', 'ZsTabSevenProxUl'), ('$\\alpha$~Cen~A', 'ZsTabSevenAcenAUl'), ('$\\alpha$~Cen~B', 'ZsTabSevenAcenBUl')):
    _v = UL7[row] / 1e13
    m(nm, ('%.1f' % _v) if _v < 10 else ('%.0f' % _v), 'limit in 1e13 W for Table 7 (2 s.f.)', 'L57-R3')
if J57['r3_counts']['tau_cet']:
    m('ZsTauCetCoarseUl', sci(J57['r3_counts']['tau_cet']), 'τ Cet best coarse limit (W)', 'L57-R3')
if J57['r3_counts']['eps_eri']:
    m('ZsEpsEriCoarseUl', sci(J57['r3_counts']['eps_eri']), 'ε Eri best coarse limit (W)', 'L57-R3')
m('ZsCoarseMedRatio', '%.0f' % np.median(ratios7), 'median coarse/fine limit ratio of the fine-channel systems', 'L57-R3')
m('ZsNFineCoarseBelowFifteen', str(n15f), 'fine-channel systems with a coarse limit <= 1e15 W', 'L57-R3')
m('ZsNCoarseOnlyBelowFifteen', str(n15c), 'Table 6 statistical rows with limit <= 1e15 W', 'L57-R3')
J57['r3_fine_coarse_near_1e15'] = [(s_, CBALL_n[s_]['ul'] if s_ in CBALL_n else None, CBALL7[s_]['ul']) for s_ in MAINSYS if s_ in CBALL7 and 5e14 <= CBALL7[s_]['ul'] <= 2e15]
print('   L57-R3 fine systems with coarse limit 0.5-2e15 (r56 -> r57):', J57['r3_fine_coarse_near_1e15'], flush=True)
_g = [s_ for s_ in sys_all if s_.startswith('G 272-61')]
m('ZsGtwoAOverAreciboTwo', '%.1f' % NR7['g2'], 'G 272-61 A limit / Arecibo, 2 s.f. (Table 7 column)', 'L57-G')
J57['g272'].update(system_rows={s_: dict(I6_old=RES2[s_]['I6'], I6=RES3[s_]['I6'], q_old=RES2[s_]['I'] / RES2[s_]['W'], q=RES3[s_]['I'] / RES3[s_]['W'],
                                     W=RES3[s_]['W']) for s_ in _g}, ul_W=UL7['G~272-61~A'], ratio_arecibo=NR7['g2'])
ck('L57-G: G 272-61 A Band 6 coverage unchanged (Band 3 only)', all(abs(v['I6'] - v['I6_old']) < 1e-12 for v in J57['g272']['system_rows'].values()))
print('   L57-G G 272-61 A:', J57['g272'], flush=True)

# NULLEV addition: G 272-61 B windows (now credited)
_bT = {k: SC['coarseB|' + k]['Tmax_unmasked'] for k in RATIO_B if 'coarseB|' + k in SC}
_bT6 = sum(int(SC['coarseB|' + k]['n_ge6_unmasked'] or 0) for k in RATIO_B if 'coarseB|' + k in SC)
J58['nullev_B'] = dict(stored_apparent_Tmax=_bT, n_ge6=_bT6, bary_Tmax=_EO['B_Tmax'])
ck('L58-R2 NULLEV: G 272-61 B windows have no unmasked T >= 6 (stored read and barycentric re-read)', _bT6 == 0 and max(_bT.values()) < 6 and _EO['B_Tmax'] < 6, (_bT, _EO['B_Tmax']))
