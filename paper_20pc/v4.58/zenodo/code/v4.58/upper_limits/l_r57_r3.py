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
G272K = []
for r in N7A:
    if r['star'] == 'G 272-61A' and r['eb'] == 'A002_X877e41_X14c1':
        for col in ('ul6_W', 'ul6_any_W', 'ul6_lo_W', 'ul6_hi_W', 'ul6_nodecor_W', 'eirp90_W'):
            r[col] = repr(float(r[col]) / G272LOSS)
        G272K.append(r['key'])
J57['g272'] = dict(loss=G272LOSS, keys=G272K)
CB7, AL7 = run_rule(N7A)
CB75, AL75 = run_rule(N7['c55'] + N7['vma'])
AL7.update(AL75)
# r56 reference = ALn with α Cen A rows from ALa (L56-R5)
REF56 = dict(ALn); REF56.update({k: v for k, v in ALa.items() if k in AC})
g7 = max(abs(AL7[k]['ul'] / REF56[k]['ul'] / F7[k] / (1 / G272LOSS if k in G272K else 1.0) - 1) for k in AL7)
ck('L57-G: four G 272-61 A windows rescaled', len(G272K) == 4, G272K)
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
RES3 = all_union(1e15, COALL3, list(MAINSYS), fur_bins_searched)
Pf3 = pop_summary(all_union(1e15, {}, list(MAINSYS), fur_bins_searched), sys_fine)
Pfc3 = pop_summary(RES3, sys_fine)
Pa3 = pop_summary(RES3, sys_all)
ck('L57-R3 fine-60 (fine windows only) identical to v4.56', all(abs(Pf3[k] - Pf2[k]) < 1e-12 for k in ('lam6', 'P6', 'f95', 'medW')), '%.4f %.4f' % (Pf3['lam6'], Pf3['P6']))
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
AW3.to_csv(os.path.join(OUT57, 'tab5_allwin_L57.csv'), index=False)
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
TROW7 = {r['key']: r for r in N7A + N7['c55'] + N7['vma']}
T7R = []
for rr in T6:
    s_ = rr['system']
    b7 = CBALL7[s_]
    w7 = TROW7[b7['key']]
    mw7 = float(w7['m6']) * float(w7['c6'])
    Ab = float(rr['A_beam']) * (G272LOSS if b7['key'] in G272K else 1.0)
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
T7D.to_csv(os.path.join(OUT57, 'tab_coarse_rows_L57.csv'), index=False)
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
