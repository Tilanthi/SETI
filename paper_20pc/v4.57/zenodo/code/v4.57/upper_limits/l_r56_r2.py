# through the record coarse rule, Table 6 rows, Table 5 coarse columns, all-83 coverage, NEAREST ratios. Exec'd by l_r56.py (NS of l_r55).
import csv, gzip, json, math, os, re, collections
import numpy as np
import pandas as pd
from scipy.optimize import brentq

RC = '<work>/SETI/review_r56/results/C'
OLD_REC = '<work>/SETI/r55build/i55/chain/r43inputs/RAWB/R2/coarse_window_limits.csv'
MAC2 = {}


def m2(k, v, meaning, source):
    assert re.fullmatch(r'Yl[A-Z][A-Za-z]*', k), k
    assert k not in MAC2 and k not in MAC56, k
    MAC2[k] = dict(value=str(v), meaning=meaning, source=source)


def rgz(p):
    return list(csv.DictReader(gzip.open(p, 'rt') if p.endswith('.gz') else open(p)))


R48SRC = open('<work>/SETI/review_r48/code/L/l_r48.py').read().split('\n')
SRC = '\n'.join(R48SRC[1130:1178])
SRC = SRC.replace("    CWL = [w for w in rows(os.path.join(R2C, 'coarse_window_limits.csv')) if", "    CWL = [w for w in CWLIN if")
SRC = SRC.replace("        if sk not in CB or u < CB[sk]['ul']:", "        ALLREC.append(rec)\n        if sk not in CB or u < CB[sk]['ul']:")
SRC = SRC.replace("    ck('coarse: every record coarse system/star has a best window', len(CB) == len(CSL), '%d/%d' % (len(CB), len(CSL)))", "    pass")
assert 'CWLIN' in SRC and 'ALLREC.append' in SRC and '    pass' in SRC


def run_rule(cwl):
    ns = dict(B['HG']); ns['CWLIN'] = cwl; ns['ALLREC'] = []
    exec(compile(SRC, 'l_r48.py[1131:1178] (L56-R2)', 'exec'), ns)
    return ns['CB'], {r['key']: r for r in ns['ALLREC']}


OLD = {'record': rgz(OLD_REC), 'c55': rgz('<work>/SETI/review_r55/results/C/hyd/coarse_window_limits_c55.csv.gz'),
       'vma': rgz('<work>/SETI/review_r55/results/C/hyd/vma_window_limits_c55.csv')}
NEWT = {t: rgz(os.path.join(RC, 'coarse_window_limits_%s_r56.csv.gz' % t)) for t in ('record', 'c55', 'vma')}
FACT = {}
for t in NEWT:
    for r in NEWT[t]:
        FACT[r['key']] = float(r['c6_r56_factor'])
CBo, ALo = run_rule(OLD['record']); CBn, ALn = run_rule(NEWT['record'])
CBo5, ALo5 = run_rule(OLD['c55'] + OLD['vma']); CBn5, ALn5 = run_rule(NEWT['c55'] + NEWT['vma'])
ALo.update(ALo5); ALn.update(ALn5)
# gates
g_old = max(abs(ALo[k]['ul'] / RECW[k]['ul'] - 1) for k in RECW)
ck('L56-R2 gate: old record table reproduces every v4.55 coarse-only window limit', g_old < 1e-9, '%.1e' % g_old)
g_old5 = max(abs(ALo[k]['ul'] / NEW[k]['ul'] - 1) for k in NEW)
ck('L56-R2 gate: old c55/vma tables reproduce every v4.55 window limit of the fine systems / van Maanen', g_old5 < 1e-9, '%.1e' % g_old5)
rat = [abs(ALn[k]['ul'] / ALo[k]['ul'] / FACT[k] - 1) for k in ALn if k in ALo]
ck('L56-R2 gate: every corrected window limit = old x c6_r56_factor', len(rat) == len(ALn) and max(rat) < 1e-9, '%d windows, %.1e' % (len(rat), max(rat)))
SW = []
for CBx, CBy in ((CBo, CBn), (CBo5, CBn5)):
    for s_ in CBx:
        if CBx[s_]['key'] != CBy[s_]['key']:
            SW.append((s_, CBx[s_]['key'], CBy[s_]['key']))
print('   L56-R2 best-window switches:', SW, flush=True)
J56['r2_switches'] = SW

# ---------------------------------------------------------------- coverage with corrected coarse windows
COALL2 = {}
for k, d in COALL.items():
    r_ = ALn[k]['ul'] / ALo[k]['ul']
    d2 = dict(d); d2['U'] = d['U'] * r_
    if 'ul' in d:
        d2['ul'] = d['ul'] * r_
    COALL2[k] = d2
RES2 = all_union(1e15, COALL2, list(MAINSYS), fur_bins_searched)
Pf2 = pop_summary(all_union(1e15, {}, list(MAINSYS), fur_bins_searched), sys_fine)
Pfc2 = pop_summary(RES2, sys_fine)
Pa2 = pop_summary(RES2, sys_all)
ck('L56-R2 fine-60 (fine windows only) identical to v4.55', all(abs(Pf2[k] - Pf[k]) < 1e-12 for k in ('lam6', 'P6', 'f95', 'medW')), '%.4f %.4f' % (Pf2['lam6'], Pf2['P6']))
for tag, P0_, P1_ in (('60 incl coarse', Pf_c, Pfc2), ('all 83', Pa, Pa2)):
    print('   L56-R2 %-15s lam6 %.4f -> %.4f  P6 %.4f -> %.4f  f95 %.4f -> %.4f  q>0.5 %d -> %d  medW %.3f -> %.3f  coarse share %.3f -> %.3f'
          % (tag, P0_['lam6'], P1_['lam6'], P0_['P6'], P1_['P6'], P0_['f95'], P1_['f95'], P0_['n_qhalf'], P1_['n_qhalf'], P0_['medW'], P1_['medW'],
             P0_['coarse_share_lam6'], P1_['coarse_share_lam6']), flush=True)
J56['r2_pop'] = dict(fine=Pf2, fine_with_coarse_old=Pf_c, fine_with_coarse=Pfc2, all_old=Pa, all=Pa2)
# per-system table (Table 5 coarse columns; Table 6 widths)
F0 = {r['system']: r for r in csv.DictReader(open('<work>/SETI/review_r57/results/L/base/cover_systems_L54.csv'))}
ROWS = []
for s_ in sys_all:
    x, x0 = RES2[s_], RES55[s_]
    q1 = x['I'] / x['W'] if x['W'] else 0.0; q0 = x0['I'] / x0['W'] if x0['W'] else 0.0
    ROWS.append(dict(system=s_, sample=('fine' if s_ in MAINSYS else 'coarse-only'), all_GHz_allwin='%.2f' % x['W'], B6_allwin='%.2f' % x['I6'],
                     q_allwin='%.2f' % q1, B6_allwin_exact=round(x['I6'], 5), q_allwin_exact=round(q1, 5), B6_allwin_v455='%.2f' % x0['I6'],
                     q_allwin_v455='%.2f' % q0, all_GHz_v455='%.2f' % x0['W']))
AWD = pd.DataFrame(ROWS)
AWD.to_csv(os.path.join(OUT56, 'tab5_allwin_L56.csv'), index=False)


def f95_(q):
    q = np.array(q)
    g = lambda f: np.sum(np.log1p(-f * q)) - math.log(0.05)
    return brentq(g, 1e-9, 1 - 1e-12) if g(1 - 1e-12) < 0 else float('nan')


I6r = [round(v, 2) for v in AWD.B6_allwin_exact]; qr = [round(v, 2) for v in AWD.q_allwin_exact]
lam_r = sum(I6r) / 64; P_r = float(np.prod([1 - v / 64 for v in I6r])); f_r = f95_([v for v in qr if v > 0])
ck('L56-R2 2-dp table columns reproduce the printed all-83 numbers', '%.1f' % lam_r == '%.1f' % Pa2['lam6'] and round(100 * P_r) == round(100 * Pa2['P6'])
   and round(100 * f_r) == round(100 * Pa2['f95']), '%.3f %.3f %.3f vs %.3f %.3f %.3f' % (lam_r, P_r, f_r, Pa2['lam6'], Pa2['P6'], Pa2['f95']))
chg5 = AWD[(AWD['sample'] == 'fine') & ((AWD.B6_allwin != AWD.B6_allwin_v455) | (AWD.q_allwin != AWD.q_allwin_v455))]
print('   L56-R2 Table 5 coarse columns changed (2 dp):', len(chg5), chg5[['system', 'B6_allwin_v455', 'B6_allwin', 'q_allwin_v455', 'q_allwin']].to_string(), flush=True)

# ---------------------------------------------------------------- Table 6 rows (v4.55 tab_coarse parsed; m_w and UL corrected)
V455T = '<work>/SETI/r55build/push_v455/tab_coarse_v55w.tex'
ROW2SYS = {'G~272-61~A': 'G 272-61A', 'Proxima Centauri': 'Proxima Cen', 'Sirius~B': 'alf CMa B', 'LSR~J1835+3259': 'LSR J18353259',
           "Barnard's Star": 'NAME Barnards star', 'Wolf~359': 'Wolf 359', '$\\gamma$~Lep': 'gam Lep', 'CD$-$23~14742': 'CD-23 14742',
           '$\\chi^1$~Ori': 'chi01 Ori', "van Maanen's Star$^{\\flat}$": 'Wolf 28', "Kapteyn's Star": 'HD 33793', "Luyten's Star": 'BD05 1668',
           'GJ~674': 'GJ 674', '$\\gamma$~Vir': 'gam Vir', 'LP~349-25': 'LP 349-25', 'GJ~581': 'GJ 581', 'CD$-$38~10980': 'CD-38 10980',
           '$\\eta$~Cru': 'eta Cru', 'WD~0346$-$011': 'WD0346-011', 'WD~2039$-$202$^{\\flat}$': 'WD2039-202', 'HR~2562': 'HR 2562',
           '2MASS J0524$-$1601': '2MASS J05241914-1601153 551040', 'HIP~10679': 'HIP10679', '$\\alpha$~Cen~A': 'alpha Cen A',
           '$\\alpha$~Cen~B': 'alpha Cen B', 'Sirius~A': 'Sirius A', 'Fomalhaut': 'Fomalhaut'}
CBALL_o = dict(CBo); CBALL_n = dict(CBn)
for s_ in CBo5:
    if s_ not in CBALL_o or CBo5[s_]['ul'] < CBALL_o[s_]['ul']:
        CBALL_o[s_] = CBo5[s_]
    if s_ not in CBALL_n or CBn5[s_]['ul'] < CBALL_n[s_]['ul']:
        CBALL_n[s_] = CBn5[s_]
TROW_O = {r['key']: r for t in OLD for r in OLD[t]}
TROW_N = {r['key']: r for t in NEWT for r in NEWT[t]}
T6 = []
for line in open(V455T):
    if '&' not in line or not line.rstrip().endswith('\\\\') or line.startswith(('Star', ' &')):
        continue
    c = [x.strip() for x in line.rstrip()[:-2].split('&')]
    name = c[0]
    s_ = ROW2SYS[name]
    ulp = float(re.search(r'([\d.]+)\\times10\^\{(\d+)\}', c[9]).group(1)) * 10 ** int(re.search(r'\{(\d+)\}', c[9]).group(1))
    bo, bn = CBALL_o[s_], CBALL_n[s_]
    fac = bn['ul'] / bo['ul']
    ul_new = bn['ul']             # FIG URGENT fix: the RECORD (unrounded) rule value with the corrected table, not printed x factor
    wr_o, wr_n = TROW_O[bo['key']], TROW_N[bn['key']]
    mw_o = float(wr_o['m6']) * float(wr_o['c6']); mw_n = float(wr_n['m6']) * float(wr_n['c6'])
    PC_ = 3.0856775814913673e16
    e2 = 4 * math.pi * (float(c[1]) * PC_) ** 2 * 5 * float(c[3]) * 1e-29 * 15.625e6 * float('%.2f' % mw_n) * float(c[5]) / (float(c[6]) * float(c[7]))
    rr = dict(row=name, system=s_, d_pc=c[1], nu_GHz=c[2], sigma_mJy=c[3], m_w_v455=c[4], m_w_record_old='%.3f' % mw_o, m_w=('%.2f' % mw_n), K=c[5], A_beam=c[6],
              coherence=c[7], coh_class=c[8], ul_v455_W=ulp, ul_W=ul_new, ul_rule_old_W=bo['ul'], ul_rule_new_W=bn['ul'], factor=fac,
              best_key_old=bo['key'], best_key_new=bn['key'], switched=bo['key'] != bn['key'], printed_v455=c[9].strip('$'), printed_new=sci(ul_new),
              printed_changed_vs_naive=sci(ul_new) != sci(ulp * fac), eq2_printed_W=e2, eq2_over_ul=e2 / ul_new, all_GHz_v455=c[10], B6_GHz_v455=c[11], q_v455=c[12])
    if s_ in RES2:
        x = RES2[s_]
        rr.update(all_GHz='%.2f' % x['W'], B6_GHz='%.2f' % x['I6'], q='%.2f' % (x['I'] / x['W'] if x['W'] else 0))
    else:
        rr.update(all_GHz=c[10], B6_GHz=c[11], q=c[12])
    T6.append(rr)
# ---------------------------------------------------------------- L56-R5 (ruling C56-R5): α Cen A from A's OWN product
# record A keys: e_unit already = A's own EIRP_min (verified on hyd for all 40 A windows); injections read B's stem -> re-run on A's stem
# (hyd code/L/hyd56/acena_hyd.py, record r2_inj unchanged, same N/seed) -> m6_A replaces m6 in the corrected record table, rule re-run.
AC = json.load(open(os.path.join(OUT56, 'hyd56', 'acena_res_all.json')))
gA = max(abs(AC[k]['m6_record_refit'] / float(TROW_N[k]['m6']) - 1) for k in AC)
ck('L56-R5 gate: record A npz refit reproduces the record m6 (36 B-stem A windows)', gA < 1e-6, '%.1e' % gA)
NEWA = []
for r in NEWT['record']:
    r = dict(r)
    if r['key'] in AC:
        sc = AC[r['key']]['m6_A'] / float(r['m6'])
        for col in ('ul6_W', 'ul6_any_W', 'ul6_lo_W', 'ul6_hi_W', 'ul6_nodecor_W', 'eirp90_W'):
            r[col] = repr(float(r[col]) * sc)
        r['m6'] = repr(AC[r['key']]['m6_A'])
    NEWA.append(r)
CBa, ALa = run_rule(NEWA)
TROW_A = {r['key']: r for r in NEWA}
bA = CBa['alpha Cen A']
for rr in T6:
    if rr['system'] == 'alpha Cen A':
        wa = TROW_A[bA['key']]
        mwA = float(wa['m6']) * float(wa['c6'])
        rr.update(ul_W=bA['ul'], ul_rule_new_W=bA['ul'], m_w='%.2f' % mwA, best_key_new=bA['key'], switched=bA['key'] != rr['best_key_old'],
                  printed_new=sci(bA['ul']), factor=bA['ul'] / rr['ul_v455_W'], m6_B_stem=float(TROW_N[rr['best_key_old']]['m6']), m6_A_own=float(wa['m6']))
        rr['eq2_printed_W'] = 4 * math.pi * (float(rr['d_pc']) * 3.0856775814913673e16) ** 2 * 5 * float(rr['sigma_mJy']) * 1e-29 * 15.625e6 * \
            float(rr['m_w']) * float(rr['K']) / (float(rr['A_beam']) * float(rr['coherence']))
        rr['eq2_over_ul'] = rr['eq2_printed_W'] / rr['ul_W']
        rr['printed_changed_vs_naive'] = False
# v4.55 "about ten times higher" = \PlAcSixOverThree = (min ul6 over the Band 6 check EB A002_X973763_X9c) x median eta_decor / 0.59
# (self-calibrated coherence) / Band 3 limit (base_r55 lines 347-367); the eta_decor/0.59 factor cancels in the old/new comparison
_acw_o = min(float(r['ul6_W']) for r in NEWT['record'] if r['star'] == 'alpha Cen A' and r['eb'] == 'A002_X973763_X9c')
_acw_n = min(float(r['ul6_W']) for r in NEWA if r['star'] == 'alpha Cen A' and r['eb'] == 'A002_X973763_X9c')
_b3_o = CBALL_n['alpha Cen A']['ul']
J56['r5_acsix'] = dict(check_eb_min_ul6_old=_acw_o, check_eb_min_ul6_new=_acw_n, band3_old=_b3_o, band3_new=bA['ul'],
                       ratio_scale=(_acw_n / _acw_o) / (bA['ul'] / _b3_o))
B6A_old = min(r['ul'] for k, r in ALn.items() if r['system'] == 'alpha Cen A' and 211 <= r['nu'] <= 275)
B6A_new = min(r['ul'] for k, r in ALa.items() if r['system'] == 'alpha Cen A' and 211 <= r['nu'] <= 275)
B3A_old = min(r['ul'] for k, r in ALn.items() if r['system'] == 'alpha Cen A' and r['nu'] < 116)
J56['r5_acena'] = dict(best_key=bA['key'], ul_B_stem=CBALL_n['alpha Cen A']['ul'], ul_A_own=bA['ul'], m6=[float(TROW_N[bA['key']]['m6']), float(TROW_A[bA['key']]['m6'])],
                       band6_best_old=B6A_old, band6_best_new=B6A_new, band6_over_band3_old=B6A_old / B3A_old, band6_over_band3_new=B6A_new / bA['ul'])
print('   L56-R5 α Cen A:', J56['r5_acena'], flush=True)
T6D = pd.DataFrame(T6)
T6D.to_csv(os.path.join(OUT56, 'tab_coarse_rows_L56.csv'), index=False)
ck('L56-R2 Table 6: printed v4.55 UL = old rule value (2 s.f.) for every row',
   all(abs(r['ul_v455_W'] / r['ul_rule_old_W'] - 1) < 0.05 for r in T6),
   [(r['row'], r['ul_v455_W'], '%.3g' % r['ul_rule_old_W']) for r in T6 if abs(r['ul_v455_W'] / r['ul_rule_old_W'] - 1) >= 0.05])
ck('L56-R2 v4.55 printed m_w = record m6 c6 (old table) for every row', all(abs(float(r['m_w_v455']) - float(r['m_w_record_old'])) < 0.006 for r in T6),
   [(r['row'], r['m_w_v455'], r['m_w_record_old']) for r in T6 if abs(float(r['m_w_v455']) - float(r['m_w_record_old'])) >= 0.006])
ck('L56-R2 Eq. 2 from the printed inputs reproduces each new limit within 6 per cent', all(abs(r['eq2_over_ul'] - 1) <= 0.06 for r in T6),
   [(r['row'], round(r['eq2_over_ul'], 3)) for r in T6 if abs(r['eq2_over_ul'] - 1) > 0.06])
J56['r2_eq2_max_dev'] = max(abs(r['eq2_over_ul'] - 1) for r in T6)
print('   L56-R2 Eq.2 max |dev| %.3f; printed values differing from naive printed x factor: %s' % (J56['r2_eq2_max_dev'],
      [(r['row'], r['printed_v455'], sci(r['ul_v455_W'] * r['factor']), r['printed_new']) for r in T6 if r['printed_changed_vs_naive']]), flush=True)
print(T6D[['row', 'ul_v455_W', 'ul_W', 'printed_new', 'eq2_over_ul', 'm_w_v455', 'm_w', 'switched', 'all_GHz_v455', 'all_GHz', 'B6_GHz_v455', 'B6_GHz', 'q_v455', 'q']].to_string(), flush=True)

# ---------------------------------------------------------------- NEAREST with corrected coarse limits
UL2 = {r['row']: r['ul_W'] for r in T6}


def g(row):
    return UL2[row] / ARECIBO


NR = dict(aA=g('$\\alpha$~Cen~A'), aB=g('$\\alpha$~Cen~B'), px=g('Proxima Centauri'), bn=g("Barnard's Star"), wf=g('Wolf~359'),
          ly=g("Luyten's Star"), ee=R_ee, tc=R_tc)
J56['r2_nearest'] = NR
print('   L56-R2 nearest / Arecibo:', {k: round(v, 3) for k, v in NR.items()}, flush=True)
n5 = [r for r in T6 if float(r['d_pc']) <= 5.0]
below = sum(r['ul_W'] / ARECIBO < 1 for r in n5) + 0      # fine-channel systems within 5 pc (ε Eri 1.8, τ Cet 4.7) are above
J56['r2_n_below'] = below

# ---------------------------------------------------------------- (f) HD 48370 CO window
hd = [w for s_ in MAINSYS if 'HD 48370' in s_ for w in BYS[s_]]
crit = [w for w in hd if w['eb'] == 'A002_Xc26103_X155a' and min(float(w['nu_lo_GHz']), float(w['nu_hi_GHz'])) < 230.6]
hdsys = [s_ for s_ in sys_all if 'HD 48370' in s_ or '48370' in s_]
inbins = 0
for s_ in hdsys:
    for k, t, ids, q in PRE[s_]:
        if 'A002_Xc26103_X155a' in k:
            nu = (ids + 0.5) * 0.001
            inbins += int(((nu >= 230.50) & (nu <= 230.96)).sum())
inany = sum(int(((((x[2] + 0.5) * 0.001) >= 230.50) & (((x[2] + 0.5) * 0.001) <= 230.96)).sum()) for s_ in hdsys for x in PRE[s_])
J56['r2_hd48370'] = dict(systems=hdsys, fine_windows_listed=[w['key'] for w in crit], bins_230_50_230_96_from_that_EB=inbins, bins_any_window=inany)
print('   L56-R2 HD 48370:', J56['r2_hd48370'], flush=True)
ck('L56-R2 HD 48370 CO window credits no coverage bin in 230.50-230.96 GHz', inbins == 0, J56['r2_hd48370'])

# ---------------------------------------------------------------- macros (run 5641)
WORDS = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve']
FC = json.load(open(os.path.join(RC, 'coarse_corr_factors_r56.json')))
m2('YlCoarseCorrOne', '%.2f' % FC['factor_N1'], 'factor applied to every coarse limit with online averaging N=1 (C COARSE124)', 'C coarse_corr_factors_r56.json')
m2('YlCoarseCorrTwo', '%.2f' % FC['factor_N2'], 'same for N=2 windows', 'C')
m2('YlAllExp', '%.1f' % Pa2['lam6'], 'expected Band 6 detections at 1e15 W, all systems with limits (v4.55 \\BlAllExp 2.0)', 'L56-R2')
m2('YlAllExpTwo', '%.2f' % Pa2['lam6'], 'same, two decimals (v4.55 1.99)', 'L56-R2')
m2('YlAllNonePct', '%.0f' % (100 * Pa2['P6']), 'chance of none, all systems, per cent (v4.55 12)', 'L56-R2')
k_ = round(100 / (100 * Pa2['P6']))
m2('YlAllNoneWord', 'one time in %s' % WORDS[k_] if k_ < len(WORDS) else 'one time in %d' % k_, 'chance of none in words (v4.55 one time in eight)', 'L56-R2')
m2('YlAllFNinetyFive', '%.0f' % (100 * Pa2['f95']), 'f95, all systems, per cent (v4.55 12)', 'L56-R2')
m2('YlAllNQHalf', str(Pa2['n_qhalf']), 'systems with mean recovery above 0.5, all systems (v4.55 21)', 'L56-R2')
m2('YlAllWidthMed', '%.1f' % Pa2['medW'], 'median width searched per system, all systems (GHz; v4.55 6.9)', 'L56-R2')
m2('YlAllCoarseSharePct', '%.0f' % (100 * Pa2['coarse_share_lam6']), 'share of the all-83 expectation from coarse windows, per cent (v4.55 72)', 'L56-R2')
cs = Pa2['coarse_share_lam6']
m2('YlAllCoarseShareWord', 'nearly three-quarters' if 0.70 <= cs < 0.75 else ('about three-quarters' if 0.75 <= cs < 0.78 else '%.0f per cent' % (100 * cs)), 'coarse share in words', 'L56-R2')
m2('YlFineCExp', '%.2f' % Pfc2['lam6'], 'expected Band 6 detections of the 60 fine systems incl. their coarse windows (v4.55 0.99)', 'L56-R2')
m2('YlFineCWidthMed', '%.1f' % Pfc2['medW'], 'median width per fine system incl. coarse windows (GHz)', 'L56-R2')
add6 = 64 * (Pfc2['lam6'] - Pf2['lam6'])
m2('YlTabFiveBSixAdded', '%.0f' % add6, 'Band 6 effective width added by the coarse windows of the 60 fine systems (GHz; v4.55 \\BlTabFiveBSixAdded)', 'L56-R2')
m2('YlTabFiveExpAdded', '%.2f' % (add6 / 64), 'expected detections those windows add', 'L56-R2')
for key, nm, mean in (('aA', 'YlAcenAOverAreciboCorr', 'α Cen A'), ('aB', 'YlAcenBOverAreciboCorr', 'α Cen B'), ('px', 'YlProximaOverAreciboCorr', 'Proxima Cen'),
                      ('bn', 'YlBarnardOverAreciboCorr', "Barnard's Star"), ('wf', 'YlWolfOverAreciboCorr', 'Wolf 359'), ('ly', 'YlLuytenOverAreciboCorr', "Luyten's Star")):
    m2(nm, ('%#.2g' % NR[key]) if NR[key] < 3 else fmt_ratio(NR[key]), '%s limit / Arecibo EIRP with corrected coarse limits' % mean, 'L56-R2')
for row, nm in (('$\\alpha$~Cen~A', 'YlAcenAUl'), ('$\\alpha$~Cen~B', 'YlAcenBUl'), ('Proxima Centauri', 'YlProximaUl'), ("Barnard's Star", 'YlBarnardUl'),
                ('Wolf~359', 'YlWolfUl'), ("Luyten's Star", 'YlLuytenUl'), ("van Maanen's Star$^{\\flat}$", 'YlVmaUl'), ('HIP~10679', 'YlHipUl'),
                ('Fomalhaut', 'YlFomalhautUl'), ('Sirius~A', 'YlSiriusAUl')):
    m2(nm, sci(UL2[row]), 'corrected coarse limit (W), Table 6 row %s' % row, 'L56-R2')
for row, nm, mean in (('Proxima Centauri', 'YlTabSevenProxUl', 'Proxima Cen'), ('$\\alpha$~Cen~A', 'YlTabSevenAcenAUl', 'α Cen A'),
                       ('$\\alpha$~Cen~B', 'YlTabSevenAcenBUl', 'α Cen B')):
    m2(nm, '%.1f' % (UL2[row] / 1e13), '%s limit in 1e13 W for Table 7 / text (supersedes E \\Yx*UL)' % mean, 'L56-R2 record rule')
_v455six = float(B['MAC']['PlAcSixOverThree']['value']) if 'PlAcSixOverThree' in B.get('MAC', {}) else float('nan')
_acself_o = _acw_o * B['etad'] / float(B['v'](B['R50L'], 'WlAcenBsixSelf'))
_r_o = _acself_o / _b3_o; _r_n = _r_o * J56['r5_acsix']['ratio_scale']
J56['r5_acsix'].update(ratio_old=_r_o, ratio_new=_r_n, v455_macro=_v455six)
print('   L56-R5 α Cen A Band 6 check EB / Band 3: v4.55 macro %s, old %.2f, new %.2f' % (_v455six, _r_o, _r_n), flush=True)
m2('YlAcenABandSixRatio', '%.1f' % _r_n, 'α Cen A Band 6 check-EB limit (self-cal coherence) / Band 3 limit, A own product (v4.55 PlAcSixOverThree, "about ten times")', 'L56-R5')
cbtau = CBALL_n.get('tau Cet'); cbee = CBALL_n.get('eps Eri')
if cbtau:
    m2('YlTauCetCoarseUl', sci(cbtau['ul']), 'τ Cet best coarse-window limit (W; v4.55 1.2e14)', 'L56-R2')
if cbee:
    m2('YlEpsEriCoarseUl', sci(cbee['ul']), 'ε Eri best coarse-window limit (W; v4.55 2.5e14)', 'L56-R2')
# median coarse/fine ratio of the fine systems (v4.55 \BcCoarseMedRatio, owner C) and number of fine systems with coarse limits <= 1e15
ratios, ratios_o = [], []
for s_ in MAINSYS:
    if s_ in CBn5:
        ratios.append(CBn5[s_]['ul'] / ul(best_window(s_, 'nom'), 'nom')); ratios_o.append(CBo5[s_]['ul'] / ul(best_window(s_, 'nom'), 'nom'))
print('   L56-R2 coarse/fine median old %.2f new %.2f (n %d)' % (np.median(ratios_o), np.median(ratios), len(ratios)), flush=True)
J56['r2_coarse_over_fine'] = dict(n=len(ratios), median=float(np.median(ratios)) if ratios else None, min=float(min(ratios)) if ratios else None)
m2('YlCoarseMedRatio', '%.0f' % np.median(ratios), 'median coarse/fine limit ratio of the fine-channel systems (v4.55 \\BcCoarseMedRatio 6; record-unit fine limits)', 'L56-R2')
m2('YlNFineCoarseBelowFifteen', str(sum(CBn5[s_]['ul'] <= 1e15 for s_ in MAINSYS if s_ in CBn5)), 'fine-channel systems with a coarse limit <= 1e15 W (v4.55 five)', 'L56-R2')
m2('YlNCoarseOnlyBelowFifteen', str(sum(r['ul_W'] <= 1e15 for r in T6 if r['system'] not in ('alpha Cen A', 'alpha Cen B', 'Sirius A', 'Fomalhaut'))),
   'Table 6 statistical rows with limit <= 1e15 W', 'L56-R2')
with open(os.path.join(OUT56, 'survey_numbers_round5641.tex'), 'w') as fh:
    fh.write('%% GENERATED by review_r56/code/L/l_r56.py stage l_r56_r2.py (run 5641, ruling C56-R2) -- do not hand-edit\n')
    for k, v in MAC2.items():
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, v['value'], v['meaning']))
json.dump(MAC2, open(os.path.join(OUT56, 'macros_L_r2.json'), 'w'), indent=1)
print('   L56-R2 macros:', {k: v['value'] for k, v in MAC2.items()}, flush=True)
