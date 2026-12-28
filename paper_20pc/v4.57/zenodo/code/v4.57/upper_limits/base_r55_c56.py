#!/usr/bin/env python3
r"""r54-L BASE (copy of r53 l_r53.py, paths -> review_r54/results/L/base; \\Pl macros NOT for the paper). Original: r53-L generator (prefix \Pl, run 5330; rules_r53 L53-1..4). ONE command:
Runs cover_r53.py (unchanged r52 COVER machinery) and adds: COVER-a (per-system Band 6 width and integral of q, search verification),
kappa CrB / window-combination check, COVER-b supplementary (coarse-only systems, APPROXIMATE, L.md only), COH and SMALL facts.
Writes results/L/{survey_numbers_round5330.tex, macros_L.json, cover_systems_L54.csv, coarse_only_L54.csv, cover_L54.json,
cover_systems_raw_L54.csv, kapcrb_L54.json, search_check_L54.csv}.
"""
import collections, csv, json, math, os, re, runpy, statistics as st, sys
import numpy as np

R53 = '<work>/SETI/review_r57'
OUT = os.path.join(R53, 'results', 'L', 'base')
CHAIN = '<work>/SETI/r51build/i51/chain'
R48L = '<work>/SETI/review_r48/results/L'
R52 = '<work>/SETI/review_r52'
MAC, FAIL = {}, []


def m(k, v, meaning, source):
    assert re.fullmatch(r'Pl[A-Z][A-Za-z]*', k), k
    assert k not in MAC, k
    MAC[k] = dict(value=str(v), meaning=meaning, source=source)


def ck(label, ok, detail=''):
    print('  [%s] %s %s' % ('ok' if ok else 'FAIL', label, detail))
    if not ok:
        FAIL.append(label)


def rows(p):
    return list(csv.DictReader(open(p, encoding='utf-8-sig')))


def sci(x, nd=1):
    e = int(math.floor(math.log10(abs(x))))
    mnt = round(x / 10 ** e, nd)
    if mnt >= 10:
        mnt /= 10; e += 1
    return '%.*f\\times10^{%d}' % (nd, mnt, e)


WORD = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten']

# ================================================================ COVER reproduction (L53-1) -- unchanged r52 machinery
g = runpy.run_path(os.path.join(R53, 'code', 'L', 'cover_r55_c56.py'), run_name='cover')
C = json.load(open(os.path.join(OUT, 'cover_L54.json')))
ck('COVER machinery checks all pass', not C['checks_failed'], C['checks_failed'])
ck('L53-1 reproduces r52 exactly (lam6, P6, sum, n95, median width, n B6)',
   abs(C['lam6_union'] - 0.5513515625) < 1e-9 and abs(C['P6_union'] - 0.5710019291327654) < 1e-9 and abs(C['sum_intq_union_GHz'] - 53.8839) < 1e-6
   and abs(C['n95_per_GHz_union'] - 0.05559605510280418) < 1e-12 and abs(C['median_width_union_GHz'] - 1.7205) < 1e-9 and int(C['n_sys_B6_union']) == 38)
GU = g['system_union'].__globals__
MAINSYS, BYS, FUR, FWL, FOLD = GU['MAINSYS'], GU['BYS'], GU['FUR'], GU['FWL'], GU['FOLD']
F, is_fine, best_window, ul, L5EB = GU['F'], GU['is_fine'], GU['best_window'], GU['ul'], GU['L5EB']
RAW = {r['system']: r for r in rows(os.path.join(OUT, 'cover_systems_raw_L54.csv'))}
SLN = {r['system']: r for r in rows(os.path.join(R48L, 'system_limits_L.csv'))}   # Table 7 limits (record)

# ================================================================ COVER-a (L53-2): per-system Band 6 width and integral of q
PRETTY = {}
for r in rows('<work>/SETI/review_r50/results/P/slices_P.csv'):
    PRETTY[r['system']] = r.get('name') or r['system']
crow = []
for s in MAINSYS:
    r = RAW[s]
    W, I = float(r['width_union_GHz']), float(r['intq_union_GHz'])
    crow.append(dict(system=s, ul_table_W='%.4g' % float(SLN[s]['ul_nom_W']), width_all_GHz='%.3f' % W, intq_all_GHz='%.4f' % I,
                     q_mean='%.4f' % (I / W if W else 0), width_B6_GHz='%.3f' % float(r['width_union_B6_GHz']),
                     intq_B6_GHz='%.4f' % float(r['intq_union_B6_GHz']), n_fine_main=r['n_fine_main_windows'], n_other_obs=r['n_other_obs_windows']))
with open(os.path.join(OUT, 'cover_systems_L54.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, list(crow[0])); w.writeheader(); w.writerows(crow)
S6 = sum(float(r['intq_B6_GHz']) for r in crow)
W6 = sum(float(r['width_B6_GHz']) for r in crow)
ck('identity: sum of Band 6 integrals / 64 GHz = lam6', abs(S6 / 64.0 - C['lam6_union']) < 1e-4, '%.4f vs %.4f' % (S6 / 64, C['lam6_union']))
# as a reader would: printed All (2 dp) x printed q (2 dp)
AQ = sum(round(float(r['width_all_GHz']), 2) * round(float(r['q_mean']), 2) for r in crow)
AQB6 = sum(round(float(r['intq_B6_GHz']), 2) for r in crow)
m('PlBSixIntSum', '%.1f' % S6, 'sum over the 60 systems of the Band 6 effective width (integral of q over Band 6 at 1e15 W), GHz', 'cover_systems_L54.csv')
m('PlBSixWidthSum', '%.1f' % W6, 'sum over the 60 systems of the Band 6 width searched (lines masked), GHz', 'cover_systems_L54.csv')
m('PlBSixGHz', '64', 'width of ALMA Band 6 used (211-275 GHz)', 'L52-4')
m('PlCovExpSix', '%.2f' % C['lam6_union'], 'expected detections: 1e15 W transmitter in every system at a uniform frequency in Band 6, best window per frequency, fine-channel data of 60 systems', 'cover_L54.json')
m('PlCovNonePct', '%.0f' % (100 * C['P6_union']), 'chance of none in that case (per cent)', 'cover_L54.json')
m('PlCovNSysSix', int(C['n_sys_B6_union']), 'systems with fine-channel data searched in Band 6', 'cover_L54.json')
m('PlCovWidthMed', '%.1f' % C['median_width_union_GHz'], 'median width searched per system, fine-channel windows with a limit, lines masked (GHz)', 'cover_L54.json')
m('PlSumQW', '%.1f' % C['sum_intq_union_GHz'], 'sum over systems of the effective width at 1e15 W, all bands (GHz) = sum of Table 7 All x q', 'cover_L54.json')
m('PlPerGHz', '%.3f' % C['n95_per_GHz_union'], '95 per cent upper limit at 1e15 W, transmitters per system per GHz (Eq. 3)', 'cover_L54.json')
m('PlPerBandSixWord', 'about %s' % WORD[int(round(C['n95_B6_per_system_union']))], 'that limit times 64 GHz, per system, in words', 'cover_L54.json')
m('PlFNinetyFive', '%.0f' % (100 * C['f95_union']), 'f95 from Eq. (4), one carrier uniform over each system\'s searched frequencies (per cent)', 'cover_L54.json')
m('PlCovNMainWin', int(C['n_fine_main_windows']), 'fine-channel windows of the observations compared with blank sky in the coverage', 'cover_L54.json')
m('PlCovNOtherWin', int(C['n_other_obs_windows_used']), 'fine-channel windows of other observations of the same stars in the coverage', 'cover_L54.json')
print('  COVER-a: sum B6 integral %.2f GHz, B6 width %.2f GHz; printed All x q (2 dp) %.2f vs %.2f; printed B6 column sum %.2f' % (S6, W6, AQ, C['sum_intq_union_GHz'], AQB6))

# ---------------------------------------------------------------- search verification (L53-2)
NWIN = collections.defaultdict(list)
for r in rows(os.path.join(R52, 'results', 'N', 'perwindow_all386_n52.csv')):
    NWIN[r['eb']].append(r)
SCK = []
for s in MAINSYS:
    for w in BYS[s]:
        if not is_fine(w):
            continue
        lo = min(F(w['nu_lo_GHz']), F(w['nu_hi_GHz']))
        inN = any(abs(float(r['lo']) - lo) < 0.02 for r in NWIN[w['eb']])
        t = w['M0_max_unmasked']
        SCK.append(dict(system=s, set='main', eb=w['eb'], nu_lo=round(lo, 3), search_max_T=t, in_comparison_list=int(inN),
                        window_use=w['window_use']))
FWI = {(r['eb'], round(min(F(r['nu_lo']), F(r['nu_hi'])), 3)): r for r in FWL}
for f in FUR:
    r = FWI[(f['eb'], round(f['nu_lo'], 3))]
    SCK.append(dict(system=f['system'], set=f['set'], eb=f['eb'], nu_lo=round(f['nu_lo'], 3), search_max_T=r['T_max_outside_list'],
                    in_comparison_list='', window_use='other observation'))
with open(os.path.join(OUT, 'search_check_L54.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, list(SCK[0])); w.writeheader(); w.writerows(SCK)
Tm = np.array([float(x['search_max_T']) if x['search_max_T'] not in ('', None) else np.nan for x in SCK])
nmain = sum(x['set'] == 'main' for x in SCK)
notN = [x for x in SCK if x['set'] == 'main' and not x['in_comparison_list']]
ck('every credited window has a record search maximum outside the masks', bool(np.isfinite(Tm).all()), '%d/%d' % (np.isfinite(Tm).sum(), len(SCK)))
ck('no credited window has a search maximum T >= 6', bool((Tm < 6).all()), '%.2f' % np.nanmax(Tm))
print('  search check: %d main + %d other windows; max T %.2f (main %.2f, other %.2f); main not in comparison list: %d (line-emission windows: %s)'
      % (nmain, len(SCK) - nmain, np.nanmax(Tm), np.nanmax(Tm[:nmain]), np.nanmax(Tm[nmain:]), len(notN), sorted({x['system'] for x in notN})))
SETS = collections.Counter(f['set'] for f in FUR)
m('PlSearchMaxMain', '%.1f' % np.nanmax(Tm[:nmain]), 'largest search value at the star outside the line bands over the credited main windows', 'search_check_L54.csv')
m('PlSearchMaxOther', '%.1f' % np.nanmax(Tm[nmain:]), 'same over the credited windows of other observations', 'search_check_L54.csv')
m('PlNReservedWin', SETS['2.2 reserved'], 'credited fine windows from the observations set aside before the search', 'cover FUR sets')
m('PlNLaterWin', SETS['3.1.1 later archival'] + SETS['3.1.2 searched last'] + SETS['3.1.3 eps Eri B6 withheld'], 'credited fine windows from later or withheld observations', 'cover FUR sets')
m('PlNLineWin', len(notN), 'credited main windows that are line-emission windows (not in the stars-vs-blank-sky comparison)', 'search_check_L54.csv')

# ================================================================ kappa CrB and the window-combination check (L53-4)
TAB = {s: float(SLN[s]['ul_nom_W']) for s in MAINSYS}
miss = []
for f in FUR:
    s = f['system']
    if f['ul'] < TAB[s] * (1 - 1e-3) and s not in FOLD:
        miss.append((s, f['eb'], f['set'], f['ul'], TAB[s]))
for s, v in FOLD.items():
    others = [f for f in FUR if f['system'] == s and f['ul'] < TAB[s] * (1 - 1e-3)]
    if others:
        miss.append((s, 'FOLDED-but-better:' + ','.join(f['eb'] for f in others), '', min(f['ul'] for f in others), TAB[s]))
print('  window-combination check (further windows below the Table limit, not folded):', [(a, b, '%.3g' % d, '%.3g' % e) for a, b, c, d, e in miss])
ck('only kap CrB is affected', {x[0] for x in miss} <= {'kap CrB'}, {x[0] for x in miss})
kq = float(RAW['kap CrB']['intq_union_GHz']) / float(RAW['kap CrB']['width_union_GHz'])
KAP = dict(table_ul_W=TAB['kap CrB'], q_union=kq, q_best_window_only=float(RAW['kap CrB']['q_single']), missed=[x[:4] for x in miss])
# (A) record rule applied consistently: system limit = the deeper further window
kbest = min((f for f in FUR if f['system'] == 'kap CrB'), key=lambda f: f['ul'])
TA = dict(TAB); TA['kap CrB'] = min(TAB['kap CrB'], kbest['ul'])
med0, medA = st.median(TAB.values()), st.median(TA.values())
KAP.update(A_ul_W=TA['kap CrB'], A_eb=kbest['eb'], median_old_W=med0, median_A_W=medA,
           n15_old=sum(v <= 1e15 for v in TAB.values()), n15_A=sum(v <= 1e15 for v in TA.values()),
           n59_old=sum(v <= 5.9e14 for v in TAB.values()), n59_A=sum(v <= 5.9e14 for v in TA.values()))
# (B) the two sibling EBs (calibrator estimate) of the EB whose coherence was measured at 0.13 not credited: coverage recomputed
keep = list(FUR)
GU['FUR'][:] = [f for f in keep if not (f['system'] == 'kap CrB' and f['eb'] in ('A002_Xe5808e_X10c85', 'A002_Xe5808e_X115bd'))]
best, _, _ = GU['system_union']('kap CrB', 1e15)
GU['FUR'][:] = keep
ids = np.array(sorted(best), np.int64); qq = np.array([best[i] for i in ids]); nu = (ids + 0.5) * 0.001
kB6, kAll = qq[(nu >= 211) & (nu <= 275)].sum() * 0.001, qq.sum() * 0.001
I6 = {s: float(RAW[s]['intq_union_B6_GHz']) for s in MAINSYS}; I6['kap CrB'] = kB6
lamB = sum(I6.values()) / 64.0; PB = float(np.prod([1 - x / 64.0 for x in I6.values()]))
sumB = C['sum_intq_union_GHz'] - float(RAW['kap CrB']['intq_union_GHz']) + kAll
KAP.update(B_q=kAll / float(RAW['kap CrB']['width_union_GHz']), B_lam6=lamB, B_P6=PB, B_sum=sumB, B_n95=-math.log(0.05) / sumB,
           sibling_measured_coherence=0.1302, estimate_coherence=float(FWI[(kbest['eb'], round(kbest['nu_lo'], 3))]['eta_coh']))
_kr = FWI[(kbest['eb'], round(kbest['nu_lo'], 3))]
KAP['A_row_inputs'] = {k: _kr[k] for k in ('eb', 'nu_lo', 'nu_hi', 'chan_width_Hz', 'd_pc', 'sigma_mJy', 'm_w', 'N', 'A_response', 'eta_coh', 'eta_coh_source', 'ul_W', 'set')}
KAP['A_row_inputs'].update(coh_adopted_C=float(_kr['eta_coh']) * K45_ if (K45_ := GU['K45']) else None, ul_adopted_W=kbest['ul'],
                           note='adopted limit = record ul_W / K45 (calibrator estimate x K rule); C column = eta_coh x K45')
KAP['adopted'] = 'A (C53-11)'
for r in crow:                                    # C53-11: Table 7 limit column carries option A
    r['ul_table_W'] = '%.4g' % TA[r['system']]
with open(os.path.join(OUT, 'cover_systems_L54.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, list(crow[0])); w.writeheader(); w.writerows(crow)
json.dump(KAP, open(os.path.join(OUT, 'kapcrb_L54.json'), 'w'), indent=1, default=float)
print('  kap CrB:', json.dumps(KAP, default=float))
m('PlKapUlOld', '%.0f' % (TAB['kap CrB'] / 1e14), 'kappa CrB Table 7 limit (1e14 W)', 'system_limits_L.csv')
m('PlKapUlNew', '%.0f' % (TA['kap CrB'] / 1e14), 'kappa CrB limit with its deepest other observation (record fold rule applied consistently) (1e14 W)', 'kapcrb_L54.json')
m('PlKapQ', '%.2f' % kq, 'kappa CrB mean detection probability at 1e15 W over its searched frequencies', 'kapcrb_L54.json')
m('PlMedOld', sci(med0), 'median limit of the 60 systems, Table 7 as in v4.52 (W)', 'system_limits_L.csv')
m('PlMedKapFix', sci(medA), 'median limit with kappa CrB corrected (W)', 'kapcrb_L54.json')
m('PlMedLim', sci(medA), 'ADOPTED (C53-11) median 90 per cent EIRP of the 60 systems (W)', 'kapcrb_L54.json')
m('PlMedLimTwo', '%.2f' % (medA / 1e15), 'same, 1e15 W, two decimals', 'kapcrb_L54.json')

# ================================================================ COVER-b supplementary (L53-3): coarse-only systems, APPROXIMATE
CWL = rows(os.path.join(CHAIN, 'r43inputs/RAWA/R2/coarse_window_limits.csv'))
CLS_ALL = {r['system']: r for r in rows(os.path.join(R48L, 'coarse_limits_L.csv')) if r['set'] != 'T5'}
T7C = {r['system']: r for r in rows(os.path.join(R48L, 'table7_coarse_systems_L.csv'))}
# POSTHOC-noticed (L.md): TRAPPIST-1 kept its record coarse-window injections from when it was coarse-only, but it is now one of the 60
# (fine windows). It is reported separately and NOT added (one system; no stored q-curve; L53-3 decision for the 60 stands).
BOTH = sorted(set(CLS_ALL) & set(MAINSYS))
print('  coarse-injected systems that are also among the 60:', BOTH)
CLS = {s: r for s, r in CLS_ALL.items() if s not in MAINSYS}
ck('coarse-only systems = 22 (Table 6 main group)', len(CLS) == 22, len(CLS))
CO = []
I6c, Ic = {}, {}
for s, cr in CLS_ALL.items():
    fac = float(cr['ul_W']) / float(cr['ul_record_W'])
    ws = [r for r in CWL if r['set'] == 'coarse' and r['system'] == s and r['premise'] in ('True', 'true', '1')]
    best = {}
    for r in ws:
        u = float(r['ul6_W']) * fac
        qv = float(r['A']) if u <= 1e15 else 0.0
        mf = float(r['masked_frac'] or 0)
        lo, hi = sorted((float(r['nu_lo_GHz']), float(r['nu_hi_GHz'])))
        for i in range(int(math.floor(lo / 0.001)), int(math.ceil(hi / 0.001))):
            v = qv * (1 - mf)
            if v > best.get(i, -1):
                best[i] = v
    ids = np.array(sorted(best), np.int64); qq = np.array([best[i] for i in ids]); nu = (ids + 0.5) * 0.001
    I6c[s] = qq[(nu >= 211) & (nu <= 275)].sum() * 0.001; Ic[s] = qq.sum() * 0.001
    CO.append(dict(system=s, in_60=int(s in MAINSYS), n_windows=len(ws), coh_factor='%.3f' % fac, ul_table_W='%.3g' % float(cr['ul_W']),
                   width_B6_GHz='%.3f' % (((nu >= 211) & (nu <= 275)).sum() * 0.001), intq_B6_GHz='%.3f' % I6c[s], intq_all_GHz='%.3f' % Ic[s]))
with open(os.path.join(OUT, 'coarse_only_L54.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, list(CO[0])); w.writeheader(); w.writerows(CO)
I6f = [float(RAW[s]['intq_union_B6_GHz']) for s in MAINSYS]
TRB6 = {s: I6c.pop(s) for s in BOTH}; TRA = {s: Ic.pop(s) for s in BOTH}
lam6c = (sum(I6f) + sum(I6c.values())) / 64.0
P6c = float(np.prod([1 - x / 64.0 for x in I6f + list(I6c.values())]))
sumc = C['sum_intq_union_GHz'] + sum(Ic.values())
SUP = dict(n_coarse_only=len(CLS), n_coarse_B6_contrib=sum(v > 0 for v in I6c.values()), lam6_60=C['lam6_union'], P6_60=C['P6_union'],
           lam6_60_plus_coarse_only=lam6c, P6_60_plus_coarse_only=P6c, coarse_only_B6_int_GHz=sum(I6c.values()),
           n95_60_plus_coarse_only=-math.log(0.05) / sumc, in60_coarse_B6_int_GHz=TRB6, in60_coarse_all_int_GHz=TRA,
           sum_intq_60_plus_coarse_only=sumc, note='APPROXIMATE step model (L53-3); L.md only')
C['supplement_coarse_only'] = SUP
C['kapcrb'] = KAP
json.dump(C, open(os.path.join(OUT, 'cover_L54.json'), 'w'), indent=1, default=float)
print('  COVER-b supplementary (APPROX):', json.dumps(SUP, default=float))

# ================================================================ CLEAN 60+22 (L53-6/7; C53-12): low-res-only systems, own drift-inclusive injections
HG = GU['g'] if 'g' in GU else None
R48SRC = open('<work>/SETI/review_r48/code/L/l_r48.py').read().split('\n')
src = '\n'.join(R48SRC[1130:1178])                                   # l_r48.py lines 1131-1178, verbatim except the collector
assert src.startswith('# ====') and "if sk not in CB or u < CB[sk]['ul']:" in src
src = src.replace("        if sk not in CB or u < CB[sk]['ul']:", "        ALLREC.append(rec)\n        if sk not in CB or u < CB[sk]['ul']:")
NS = dict(HG); NS['ALLREC'] = []
exec(compile(src, 'l_r48.py[1131:1178]', 'exec'), NS)
CBr = NS['CB']; ALLREC = NS['ALLREC']
CLR = {r['system']: r for r in rows(os.path.join(R48L, 'coarse_limits_L.csv'))}
g1 = [abs(CBr[s]['ul'] / float(CLR[s]['ul_W']) - 1) for s in CLR]
ck('L53-6 gate (i): r48 coarse rule re-executed reproduces every coarse_limits_L ul_W within 1e-3', max(g1) < 1e-3, '%.2e' % max(g1))
CC = json.load(__import__('gzip').open(os.path.join(R53, 'results', 'L', 'hyd', 'coarse_chan_rawb_r53.json.gz')))['windows']
LOWONLY = sorted(s for s, r in CLR.items() if r['set'] != 'T5' and s not in MAINSYS)
ck('22 low-resolution-only systems', len(LOWONLY) == 22, len(LOWONLY))
from scipy.stats import norm as _norm
RECW = {r['key']: r for r in ALLREC if r['set'] != 'T5' and r['system'] in LOWONLY}
CWB = {r['key']: r for r in rows(os.path.join(CHAIN, 'r43inputs/RAWB/R2/coarse_window_limits.csv'))}
ck('every low-res-only limit window has per-channel record data', all(k in CC for k in RECW), [k for k in RECW if k not in CC][:3])


def q_coarse(key, E):
    c, r = CC[key], RECW[key]
    m6 = float(CWB[key]['m6'])
    U = r['ul'] / m6
    pl = np.array([x if x is not None else np.nan for x in c['pl']], float)
    mk = np.array(c['mk'], bool) | ~np.isfinite(pl)
    x = E / (U * pl[~mk])
    q = c['A_l'] * _norm.cdf((np.log(np.maximum(x, 1e-300)) - c['mu_l']) / c['s_l'])
    nu = np.array(c['nu'], float)
    return nu, mk, q, c['chanw'] / 1e9


g2 = []
for k in RECW:
    nu, mk, q, cw = q_coarse(k, RECW[k]['ul'])
    if q.size:
        g2.append(float(np.mean(q)))
g2m = float(np.median(g2))
ck('L53-6 gate (ii): median over windows of mean q at the window limit = 0.90 +- 0.03', abs(g2m - 0.90) <= 0.03, '%.3f (n %d, 5-95 %% %.3f-%.3f)' % (g2m, len(g2), np.percentile(g2, 5), np.percentile(g2, 95)))


def coarse_union(s, E):
    best = {}
    for k in [k for k, r in RECW.items() if r['system'] == s]:
        nu, mk, q, cw = q_coarse(k, E)
        o = np.argsort(nu); nu_s = nu[o]; mk_s = mk[o]
        qfull = np.full(nu.size, np.nan); qfull[np.flatnonzero(~mk)] = q
        qs = qfull[o]
        lo, hi = nu_s[0], nu_s[-1]
        cen = lo + (np.arange(int(math.ceil((hi - lo) / 0.001))) + 0.5) * 0.001
        j = np.clip(np.searchsorted(nu_s, cen), 1, nu_s.size - 1)
        j = np.where(np.abs(nu_s[j - 1] - cen) < np.abs(nu_s[j] - cen), j - 1, j)
        keep = (np.abs(nu_s[j] - cen) <= 0.5 * cw + 1e-12) & ~mk_s[j] & np.isfinite(qs[j]) & ~GU['masked'](cen)
        for i, x in zip(np.floor(cen[keep] / 0.001).astype(np.int64).tolist(), qs[j][keep].tolist()):
            if x > best.get(i, -1.0):
                best[i] = x
    ids = np.array(sorted(best), np.int64); qq = np.array([best[i] for i in ids]); nu = (ids + 0.5) * 0.001
    inall = np.zeros(nu.size, bool)
    for a, b in GU['BANDS']:
        inall |= (nu >= a) & (nu <= b)
    in6 = (nu >= 211) & (nu <= 275)
    return dict(W=ids.size * 0.001, W6=in6.sum() * 0.001, I=qq.sum() * 0.001, I6=qq[in6].sum() * 0.001, Iout=qq[~inall].sum() * 0.001)


LR = {s: coarse_union(s, 1e15) for s in LOWONLY}
lrrows = [dict(system=s, ul_table_W='%.3g' % float(CLR[s]['ul_W']), n_windows=sum(r['system'] == s for r in RECW.values()),
               width_all_GHz='%.3f' % LR[s]['W'], intq_all_GHz='%.4f' % LR[s]['I'], width_B6_GHz='%.3f' % LR[s]['W6'],
               intq_B6_GHz='%.4f' % LR[s]['I6']) for s in LOWONLY]
with open(os.path.join(OUT, 'cover_lowres_systems_L54.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, list(lrrows[0])); w.writeheader(); w.writerows(lrrows)
I6a = [float(RAW[s]['intq_union_B6_GHz']) for s in MAINSYS]
I6b = I6a + [LR[s]['I6'] for s in LOWONLY]
Ia = [float(RAW[s]['intq_union_GHz']) for s in MAINSYS]
Wa = [float(RAW[s]['width_union_GHz']) for s in MAINSYS]
Ib = Ia + [LR[s]['I'] for s in LOWONLY]
Wb = Wa + [LR[s]['W'] for s in LOWONLY]
f95 = GU['g']['f95']
COMB = dict(
    a=dict(n_sys=60, lam6=sum(I6a) / 64, P6=float(np.prod([1 - x / 64 for x in I6a])), n95=-math.log(0.05) / sum(Ia), f95=f95([i / w for i, w in zip(Ia, Wa) if w > 0]), sumI=sum(Ia), sumI6=sum(I6a)),
    b=dict(n_sys=82, lam6=sum(I6b) / 64, P6=float(np.prod([1 - x / 64 for x in I6b])), n95=-math.log(0.05) / sum(Ib), f95=f95([i / w for i, w in zip(Ib, Wb) if w > 0]), sumI=sum(Ib), sumI6=sum(I6b),
           n_lowonly_B6=sum(LR[s]['I6'] >= 0.05 for s in LOWONLY), lowonly_sumI6=sum(LR[s]['I6'] for s in LOWONLY)),
    gates=dict(g1_max=max(g1), g2_median=g2m))
C['clean_60_22'] = COMB
json.dump(C, open(os.path.join(OUT, 'cover_L54.json'), 'w'), indent=1, default=float)
print('  CLEAN 60+22:', json.dumps(COMB, default=float))
m('PlCovExpSixAll', '%.2f' % COMB['b']['lam6'], 'expected Band 6 detections at 1e15 W, 60 fine-channel + 22 low-resolution-only systems', 'cover_L54.json clean_60_22')
m('PlCovNonePctAll', '%.0f' % (100 * COMB['b']['P6']), 'chance of none in that case (per cent)', 'cover_L54.json')
m('PlPerGHzAll', '%.3f' % COMB['b']['n95'], 'per-GHz 95 per cent limit, 82 systems', 'cover_L54.json')
m('PlFNinetyFiveAll', '%.0f' % (100 * COMB['b']['f95']), 'f95, 82 systems (per cent)', 'cover_L54.json')
m('PlPerBandSixWordAll', 'about %s' % WORD[int(round(COMB['b']['n95'] * 64))], 'per-GHz limit x 64 GHz, 82 systems, in words', 'cover_L54.json')
m('PlNSysAll', '82', 'systems in the all-data coverage (60 + 22)', 'cover_L54.json')
m('PlNLowOnlyBSix', COMB['b']['n_lowonly_B6'], 'low-resolution-only systems contributing at least 0.05 GHz of Band 6 effective width at 1e15 W', 'cover_lowres_systems_L54.csv')
m('PlLowOnlyBSixInt', '%.1f' % COMB['b']['lowonly_sumI6'], 'their summed Band 6 effective width (GHz)', 'cover_lowres_systems_L54.csv')
m('PlBSixIntSumAll', '%.1f' % COMB['b']['sumI6'], 'summed Band 6 effective width, 82 systems (GHz)', 'cover_L54.json')

# ================================================================ COH facts (C53-5) and alpha Cen A Band 6
R50L = json.load(open('<work>/SETI/review_r50/results/L/macros_L.json'))
R51L = json.load(open('<work>/SETI/review_r51/results/L/macros_L.json'))
v = lambda d, k: d[k]['value']
for k, kk, mean in [('PlTrSelfFiftyOneEri', 'WlPairSelfFiftyOneEri', '51 Eri (Band 6): self-calibrated coherence'),
                    ('PlTrTransFiftyOneEri', 'WlPairTransFiftyOneEri', '51 Eri: transferred coherence'),
                    ('PlTrSelfGamLep', 'WlPairSelfGamLep', 'gam Lep (Band 6): self-calibrated coherence'),
                    ('PlTrTransGamLep', 'WlPairTransGamLep', 'gam Lep: transferred coherence'),
                    ('PlTrSelfACenA', 'WlPairSelfACenA', 'alpha Cen A (Band 3): self-calibrated coherence'),
                    ('PlTrTransACenA', 'WlPairTransACenA', 'alpha Cen A: transferred coherence')]:
    m(k, '%.2f' % float(v(R50L, kk)), mean, 'r50 L (rawa_coherence_eb.csv)')
m('PlTrRatioMax', v(R51L, 'HlCohRatioMax'), 'largest self-cal / transferred ratio (51 Eri)', 'r51 L')
m('PlTrRatioMin', v(R50L, 'WlCohRatioACenA'), 'smallest (alpha Cen A)', 'r50 L')
m('PlTrN', v(R51L, 'HlCohNPairs'), 'observations with both transfer and self-calibration', 'r51 L')
m('PlTrNBandSeven', v(R51L, 'HlLimNBandSeven') if 'HlLimNBandSeven' in R51L else '26', 'fine-channel limits set in Band 7 (no transfer test there)', 'r51 L')
CLC = collections.Counter(r['cls'] for r in T7C.values())
grp = collections.defaultdict(collections.Counter)
for r in T7C.values():
    grp[r['group']][r['cls']] += 1
print('  low-res coherence classes:', dict(grp))
m('PlFineTransN', v(R51L, 'HlCohNTrans'), 'fine-channel limits with transferred coherence (t)', 'r51 L')
m('PlFineSelfN', '1', 'fine-channel limits with self-calibrated coherence (s): 51 Eri', 'Table 7')
m('PlLowTransN', CLC['transferred'], 'low-resolution limits (Table 6, incl. bright stars) with transferred coherence', 'table7_coarse_systems_L.csv')
m('PlLowSelfN', CLC['self-calibration'], 'low-resolution limits with self-calibrated coherence', 'table7_coarse_systems_L.csv')
m('PlLowEstN', sum(n for c, n in CLC.items() if c not in ('transferred', 'self-calibration')), 'low-resolution limits with predicted coherence (e)', 'table7_coarse_systems_L.csv')
# alpha Cen A Band 6 (EB A002_X973763_X9c, the coherence check observation)
AC = json.load(open('<work>/SETI/review_r49/results/L/hyd/acen_pt.json'))
acw = [r for r in CWL if r['star'] == 'alpha Cen A' and r['eb'] == AC['eb']]
acb6 = [r for r in CWL if r['star'] == 'alpha Cen A' and r['band'] == '6']
T5C = json.load(open(os.path.join(CHAIN, 'r40inputs/R2/code/windows_config_t5.json')))['windows']
etad = st.median(w['eta_decor'] for k, w in T5C.items() if AC['eb'] in k and w['star'] == 'alpha Cen A')
acmin = min(float(r['ul6_W']) for r in acw)
acself = acmin * etad / float(v(R50L, 'WlAcenBsixSelf'))
acb3 = float(CLS.get('alpha Cen A', {}).get('ul_W', 0) or [r for r in rows(os.path.join(R48L, 'coarse_limits_L.csv')) if r['system'] == 'alpha Cen A'][0]['ul_W'])
T5W = [r for r in rows(os.path.join(CHAIN, 'r39inputs/T5/limits_t5_windows.csv')) if r['eb'] == AC['eb'] and r['star'] == 'alpha Cen A']
m('PlAcSixEb', AC['eb'].replace('_', '\\_'), 'alpha Cen A Band 6 coherence-check EB', 'acen_pt.json')
m('PlAcSixChanMHz', '%.1f' % (float(acw[0]['chan_width_Hz']) / 1e6), 'its channel width (MHz): low resolution', 'coarse_window_limits.csv')
m('PlAcSixNWin', len(acw), 'its windows', 'coarse_window_limits.csv')
m('PlAcSixMin', '%.0f' % (float(T5W[0]['on_source_s']) / 60), 'its on-source time (min)', 'limits_t5_windows.csv')
m('PlAcSixPCScans', AC['n_pc_scans'], 'its phase-calibrator scans (transfer needs a held-out scan between two others)', 'acen_pt.json')
m('PlAcSixSepDeg', '%.1f' % AC['sep_deg'], 'calibrator separation (deg)', 'acen_pt.json')
m('PlAcSixUl', sci(acmin), 'its best limit at the predicted coherence (W)', 'coarse_window_limits.csv')
m('PlAcSixUlSelf', sci(acself), 'same at the self-calibrated coherence 0.59 (W)', 'derived: x eta_decor / 0.59')
m('PlAcSixBestUl', sci(min(float(r['ul6_W']) for r in acb6)), 'best alpha Cen A Band 6 limit, any EB (W)', 'coarse_window_limits.csv')
m('PlAcThreeUl', sci(acb3), 'alpha Cen A limit (Band 3, Table 5/6) (W)', 'coarse_limits_L.csv')
m('PlAcSixOverThree', '%.0f' % (acself / acb3), 'ratio of the Band 6 check-EB limit (self-cal) to the Band 3 limit', 'derived')

# ================================================================ SMALL facts
m('PlTrigT', '5', 'threshold behind E_trig (T)', 'r2_inj.py header: P_trig = 5 x median de-drifted single-channel noise')
m('PlRecT', '6', 'recovery criterion inside m_w (T)', 'r2_inj.py REC6; r2b_fit.py m6')
m('PlBeamFloor', '0.22', 'primary-beam response floor', 'beam_r17.py A_FLOOR')
m('PlBeamTolPct', '10', 'agreement of the Gaussian (1.13 lambda/D) and blocked-aperture beam models required at the floor (per cent)', 'beam_r17.py MODEL_TOL')
m('PlHoldMod', '5', 'set-aside rule: block held out if int(sha256(UID)[:8],16) mod 5 = 0', 'holdout_rule_v371.py')
m('PlCasaVer', '6.7.0.31', 'casatasks version used for the analysis', 'record \\ZqVerCasa')
DR = {b: 12.0 * nu / 1e3 for b, nu in [(3, 90), (4, 145), (6, 226), (7, 338)]}
m('PlLowDriftSixKHz', '%.1f' % DR[6], 'largest drift searched and injected at 226 GHz (kHz/s), low-resolution windows', 'r2_inj.py DRIFT_COEFF_HZ_PER_GHZ = 12')
m('PlLowDriftThreeKHz', '%.1f' % DR[3], 'same at 90 GHz (kHz/s)', 'r2_inj.py')
m('PlLowDriftSevenKHz', '%.1f' % DR[7], 'same at 338 GHz (kHz/s)', 'r2_inj.py')
m('PlLowDriftSixFortyMHz', '%.1f' % (DR[6] * 2400 / 1e3), 'frequency change in 40 min at that drift, 226 GHz (MHz), vs 15.6 MHz channel', 'derived')
m('PlNSysData', '83', 'systems with suitable data', 'record \\YpHierSystems')
m('PlNSysFine', '61', 'systems with fine-channel windows (searched for drifting carriers)', 'record \\KnNSysSearched')
m('PlNSysLim', '60', 'fine-channel systems with an upper limit (medians and coverage)', 'record \\GoNSys')
m('PlNSysLowOnly', '22', 'systems with low-resolution windows only (limits in Table 6, not counted)', 'record \\YpHierLowOnly')

# ================================================================ write
with open(os.path.join(OUT, 'survey_numbers_base_Pl.tex'), 'w') as fh:
    fh.write('%% GENERATED by review_r53/code/L/l_r53.py (run 5330) -- do not hand-edit\n')
    for k, d in MAC.items():
        fh.write('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%% %s\n' % (k, k, d['value'], d['meaning'][:150]))
json.dump(MAC, open(os.path.join(OUT, 'macros_Pl_base.json'), 'w'), indent=1)
print('%d macros; checks failed: %s' % (len(MAC), FAIL or 'none'))
for k, d in MAC.items():
    print('  \\%s = %s' % (k, d['value']))
