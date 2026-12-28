#!/usr/bin/env python3
r"""r55-L generator (prefix \Bl, run 5540; rules_r55 L55-*). ONE command (container; hyd products copied into results/L/hyd):
L55-0 reproduces v4.54 (base_r55.py = r54 base machinery, C54-12 rawa coarse channels). Then COVERCHK, MW, VISINJ, BL, COVERAGE (after C).
"""
import collections, contextlib, csv, gzip, io, json, math, os, re, runpy, statistics as st, sys
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.stats import norm, binom, chi2

R54 = '<work>/SETI/review_r57'
OUT = os.path.join(R54, 'results', 'L', 'r55repro')
CHAIN = '<work>/SETI/r53build/i53/chain'          # read-only record (v4.53 tree)
MAC, FAIL, J = {}, [], {}


def m(k, v, meaning, source):
    assert re.fullmatch(r'Bl[A-Z][A-Za-z]*', k), k
    assert k not in MAC, k
    MAC[k] = dict(value=str(v), meaning=meaning, source=source)


def ck(label, ok, detail=''):
    print('  [%s] %s %s' % ('ok' if ok else 'FAIL', label, detail), flush=True)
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


WORD = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve']

# ================================================================ L55-0: v4.53 reproduction (r53 machinery, unchanged)
print('[L55-0] base_r54.py (r53 machinery) ...', flush=True)
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    B = runpy.run_path(os.path.join(R54, 'code', 'L', 'base_r55_c56.py'), run_name='base')
open(os.path.join(OUT, 'base', 'base.log'), 'w').write(buf.getvalue())
GU, C, COMB = B['GU'], B['C'], B['COMB']
ck('L55-0 base machinery checks all pass', not B['FAIL'], B['FAIL'])
ck('L55-0 fine lam6 0.5514 / P6 0.5710 exact', abs(COMB['a']['lam6'] - 0.5513515625) < 1e-9 and abs(COMB['a']['P6'] - 0.5710019291327654) < 1e-9)
ck('L55-0 combined lam 1.48 / P 0.215 / f95 0.12, 0.08 (printed precision)',
   round(COMB['b']['lam6'], 2) == 1.48 and round(COMB['b']['P6'], 3) == 0.215 and round(COMB['a']['f95'], 2) == 0.12 and round(COMB['b']['f95'], 2) == 0.08,
   '%.4f %.4f %.4f %.4f' % (COMB['b']['lam6'], COMB['b']['P6'], COMB['a']['f95'], COMB['b']['f95']))
MAINSYS, BYS, FUR, CHN, F = GU['MAINSYS'], GU['BYS'], GU['FUR'], GU['CHN'], GU['F']
is_fine, best_window, ul, unit, L5EB, masked, BIN = GU['is_fine'], GU['best_window'], GU['ul'], GU['unit'], GU['L5EB'], GU['masked'], GU['BIN']
f95 = GU['g']['f95']
RAW = B['RAW']
LOWONLY, LR, CLR, RECW, CWB, CC, CBr = B['LOWONLY'], B['LR'], B['CLR'], B['RECW'], B['CWB'], B['CC'], B['CBr']
SLN = B['SLN']
J['L54_0'] = dict(fine=COMB['a'], combined={k: v for k, v in COMB['b'].items()})
# r53 coarse_chan_rawb_r53 took HD 33793's channels and curves from the rawb run (another extraction of 74 of its 85 windows); the Table 2
# limits (chain coarse_window_limits.csv) come from rawa. Recomputed with hyd coarse_chan_rawa_r54 (same code, RB -> rawa); only HD 33793 differs.
CCA = json.load(gzip.open(os.path.join(OUT, 'hyd', 'coarse_chan_rawa_r54.json.gz')))['windows']
ndiff = collections.Counter(CCA[k]['system'] for k in CCA if CCA[k]['mu_l'] != CC[k]['mu_l'] or CCA[k]['pl'] != CC[k]['pl'])
ck('C54-12 rawa vs rawb channel data differ only for HD 33793', set(ndiff) <= {'HD 33793'}, dict(ndiff))
LR_old = {s_: dict(v) for s_, v in LR.items()}
cu = B['coarse_union']
cu.__globals__['CC'].clear(); cu.__globals__['CC'].update(CCA)
g2a = float(np.median([float(np.mean(B['q_coarse'](k, RECW[k]['ul'])[2])) for k in RECW if B['q_coarse'](k, RECW[k]['ul'])[2].size]))
ck('C54-12 gate: median mean q at the window limit 0.90 +- 0.03 (rawa)', abs(g2a - 0.90) <= 0.03, '%.3f' % g2a)
for s_ in LOWONLY:
    LR[s_] = cu(s_, 1e15)
_I6a = [float(RAW[s_]['intq_union_B6_GHz']) for s_ in MAINSYS]; _Ia = [float(RAW[s_]['intq_union_GHz']) for s_ in MAINSYS]; _Wa = [float(RAW[s_]['width_union_GHz']) for s_ in MAINSYS]
_I6b = _I6a + [LR[s_]['I6'] for s_ in LOWONLY]; _Ib = _Ia + [LR[s_]['I'] for s_ in LOWONLY]; _Wb = _Wa + [LR[s_]['W'] for s_ in LOWONLY]
COMB_old = dict(COMB['b'])
COMB['b'].update(lam6=sum(_I6b) / 64, P6=float(np.prod([1 - x / 64 for x in _I6b])), n95=-math.log(0.05) / sum(_Ib),
                 f95=f95([i / w for i, w in zip(_Ib, _Wb) if w > 0]), sumI=sum(_Ib), sumI6=sum(_I6b), lowonly_sumI6=sum(LR[s_]['I6'] for s_ in LOWONLY))
H = 'HD 33793'
J['C54_12'] = dict(n_windows_differing=dict(ndiff), gate_median_q=g2a, HD33793_old=LR_old[H], HD33793_new=LR[H], combined_old=COMB_old, combined_new=dict(COMB['b']),
                   changed_systems={s_: (LR_old[s_]['I6'], LR[s_]['I6']) for s_ in LOWONLY if abs(LR_old[s_]['I6'] - LR[s_]['I6']) > 1e-9 or abs(LR_old[s_]['I'] - LR[s_]['I']) > 1e-9},
                   printed_old=('%.2f' % LR_old[H]['I6'], '%.1f' % COMB_old['lam6'], '%.0f' % (100 * COMB_old['P6']), '%.0f' % (100 * COMB_old['f95']), '%.1f' % COMB_old['lowonly_sumI6']),
                   printed_new=('%.2f' % LR[H]['I6'], '%.1f' % COMB['b']['lam6'], '%.0f' % (100 * COMB['b']['P6']), '%.0f' % (100 * COMB['b']['f95']), '%.1f' % COMB['b']['lowonly_sumI6']))
print('[C54-12] HD 33793 B6 width %.4f -> %.4f GHz (all %.4f -> %.4f); combined lam %.4f -> %.4f, P %.4f -> %.4f, f95 %.4f -> %.4f; printed %s -> %s'
      % (LR_old[H]['I6'], LR[H]['I6'], LR_old[H]['I'], LR[H]['I'], COMB_old['lam6'], COMB['b']['lam6'], COMB_old['P6'], COMB['b']['P6'], COMB_old['f95'], COMB['b']['f95'],
         J['C54_12']['printed_old'], J['C54_12']['printed_new']), flush=True)



PHASE = os.environ.get('L55PHASE', 'all')
if PHASE == 'repro':
    print('REPRO ONLY; failed:', FAIL or 'none'); sys.exit(0)

print('[L55-COV] COVERCHK', flush=True)
FOLD = GU['FOLD']
CK = json.load(gzip.open(os.path.join(OUT, 'hyd', 'coverchk_r55.json.gz'), 'rt'))   # hyd code/L/hyd55/coverchk_hyd.py
CKM = {v['key']: v for v in CK.values() if v['cfg'] == 'main'}
CKF = collections.defaultdict(list)
for v in CK.values():
    if v['cfg'] == 'further':
        CKF[v['eb']].append(v)
CKB = {v['key']: v for v in CK.values() if v['cfg'] == 'coarseB'}
CKT = {v['key']: v for v in CK.values() if v['cfg'] == 't5'}
ck('COV: every stored search product of the four record configurations was read', all(v['ok'] for v in CK.values()), sum(not v['ok'] for v in CK.values()))
ck('COV: no stored search has non-finite T in a searched channel', all(v['n_nonfinite'] == 0 for v in CK.values()))
MASKCFG = json.load(open(os.path.join(CHAIN, 'r40inputs', 'R2', 'code', 'windows_config_t5.json')))['mask_intervals']
import hashlib
_mh = hashlib.md5(json.dumps([[round(a, 6), round(b, 6)] for a, b in GU['MASK']]).encode()).hexdigest()[:10]
ck('COV: coverage mask (unmask_r26, 49 intervals) = attribution mask of the main, further and coarse search configs (hyd md5 ebd8540b45; bright T5 config 43 intervals)', _mh == 'ebd8540b45', _mh)
SCKB = {(x['eb'], x['nu_lo']): x for x in B['SCK']}
COVROWS = []
FURSRCH = {}
# (1) fine main windows of the 60 (credited bins = main_bins of the coverage)
NCOMP = {(x['eb'], x['nu_lo']): x['in_comparison_list'] for x in B['SCK'] if x['set'] == 'main'}
LIMWIN = {SLN[s]['best_window'] for s in MAINSYS}
for s in MAINSYS:
    for w in BYS[s]:
        if not is_fine(w):
            continue
        v = CKM[w['key']]
        ids, pl = GU['main_bins'](w)
        nu = (ids + 0.5) * BIN
        cw = abs(F(w['chan_width_Hz'])) / 1e9
        inside = (nu >= v['nu_star_lo'] - 0.5 * cw - 2e-3) & (nu <= v['nu_star_hi'] + 0.5 * cw + 2e-3)
        lo = round(min(F(w['nu_lo_GHz']), F(w['nu_hi_GHz'])), 3)
        role = 'main' if NCOMP.get((w['eb'], lo), 1) else 'line-dominated (k2)'
        COVROWS.append(dict(system=s, role=role, set='main', eb=w['eb'], key=w['key'], window_use=w['window_use'], response=v['response_at_star'],
                            credited_GHz=round(ids.size * BIN, 4), credited_outside_search_GHz=round((~inside).sum() * BIN, 4),
                            search_T_max=round(v['Tmax_unmasked'], 3), record_T_max=round(F(w['M0_max_unmasked']), 3),
                            n_ge55=v['n_ge55'], n_ge6=v['n_ge6'], sets_limit=int(w['key'] in LIMWIN), drift_max=v.get('drift_max_Hz_s'),
                            n_drift=v.get('n_drift_trials'), search_product=os.path.basename(v['stem'])))
# (2) other-observation windows credited (FUR: status 'limit')
FWLR = rows('<work>/SETI/r51build/i51/chain/r44inputs/R44/results/L/s14/further_window_limits.csv')
FWK = {(r['eb'], round(min(F(r['nu_lo']), F(r['nu_hi'])), 3)): r for r in FWLR}
for f in FUR:
    r = FWK[(f['eb'], round(f['nu_lo'], 3))]
    cand = [v for v in CKF[f['eb']] if abs(min(v['f_lo'], v['f_hi']) - f['nu_lo']) < 0.01]
    ck('COV: other-observation window %s %.3f has exactly one stored search product' % (f['eb'], f['nu_lo']), len(cand) == 1, len(cand))
    v = cand[0]
    ids, _ = GU['fur_bins'](f)
    nu = (ids + 0.5) * BIN
    cw = f['chan'] / 1e9
    inside = (nu >= v['f_lo'] - 0.5 * cw - 1e-6) & (nu <= v['f_hi'] + 0.5 * cw + 1e-6)
    tlist = float(r['T_max_outside_list']) if r['T_max_outside_list'] else float('nan')
    role = {'2.2 reserved': 'held-back (k1)', '3.1.1 later archival': 'later archival', '3.1.2 searched last': 'searched last',
            '3.1.3 eps Eri B6 withheld': 'eps Eri withheld'}[f['set']]
    FURSRCH[(f['eb'], round(f['nu_lo'], 6))] = (v['f_lo'] - 0.5 * cw, v['f_hi'] + 0.5 * cw)
    if f['set'].startswith('3.1.3'):        # eps Eri withheld: limits from the r43 RAW-A re-read at the true position (eps_limits.csv T_max_unmasked)
        r = dict(r); r['A_response'] = '1.0'
    COVROWS.append(dict(system=f['system'], role=role, set=f['set'], eb=f['eb'], key='FUR|%s|%.6f' % (f['eb'], f['nu_lo']), window_use='other observation',
                        response=float(r['A_response']) if r['A_response'] else None, credited_GHz=round(ids.size * BIN, 4),
                        credited_outside_search_GHz=round((~inside).sum() * BIN, 4), search_T_max=round(v['Tmax_unmasked'], 3),
                        record_T_max=round(tlist, 3), n_ge55=v['n_ge55'], n_ge6=v['n_ge6'],
                        sets_limit=int(any(s_ == f['system'] and FOLD[s_]['eb'] == f['eb'] for s_ in FOLD)), drift_max=v.get('drift_max_Hz_s'),
                        n_drift=v.get('n_drift_trials'), search_product=os.path.basename(v['stem'])))
# (3) coarse windows of the 22 low-resolution-only systems (coarse_union: RECW keys, credited = CC channels outside masks)
for k, r in RECW.items():
    v = CKB.get(k)
    c = CCA[k]
    pl_ = np.array([x if x is not None else np.nan for x in c['pl']], float)
    mk = np.array(c['mk'], bool) | ~np.isfinite(pl_)
    nu = np.array(c['nu'], float)
    cw = c['chanw'] / 1e9
    nuk = nu[~mk & ~masked(nu)]
    inside = (nuk >= v['nu_star_lo'] - 0.5 * cw - 2e-3) & (nuk <= v['nu_star_hi'] + 0.5 * cw + 2e-3) if v else np.zeros(nuk.size, bool)
    COVROWS.append(dict(system=r['system'], role='coarse (22 systems)', set='coarse', eb=k.split('|')[1] if '|' in k else '', key=k, window_use=CWB[k]['window_use'],
                        response=v['response_at_star'] if v else None, credited_GHz=round(nuk.size * cw, 4),
                        credited_outside_search_GHz=round((~inside).sum() * cw, 4), search_T_max=round(v['Tmax_unmasked'], 3) if v else None,
                        record_T_max=round(F(CWB[k]['M0_max_unmasked']), 3), n_ge55=v['n_ge55'] if v else None, n_ge6=v['n_ge6'] if v else None,
                        sets_limit=int(CBr[r['system']]['key'] == k), drift_max=v.get('drift_max_Hz_s') if v else None,
                        n_drift=v.get('n_drift_trials') if v else None, search_product=os.path.basename(v['stem']) if v else 'MISSING'))
ck('COV: every coarse credited window has a stored search product', all(r_['search_product'] != 'MISSING' for r_ in COVROWS))
CR = pd.DataFrame(COVROWS)
CR.to_csv(os.path.join(OUT, 'coverchk_windows_L55.csv'), index=False)
dT = (CR.search_T_max - CR.record_T_max).abs()
epsk = CR.set.str.startswith('3.1.3')
ck('COV: eps Eri withheld windows: record T = r43 RAW-A re-read at the true position (stored s14 product is the old reading), both < 6',
   bool((CR[epsk].record_T_max < 6).all() and (CR[epsk].search_T_max < 6).all()), CR[epsk][['search_T_max', 'record_T_max']].values.tolist())
dT = dT[~epsk]
ck('COV: re-read search maxima reproduce the record maxima (|dT| < 0.01) for every other credited window', bool((dT < 0.01).all()), CR.loc[dT[dT >= 0.01].index, ['key', 'search_T_max', 'record_T_max']].values.tolist()[:6])
CR['on_star'] = (CR.window_use == 're-extracted') | (pd.to_numeric(CR.response, errors='coerce') >= 0.9)
ck('COV: every credited window is read on the star (re-extracted at the apparent position, or response >= 0.9 at the star)', bool(CR.on_star.all()),
   CR[~CR.on_star][['key', 'window_use', 'response']].values.tolist()[:6])
CR.to_csv(os.path.join(OUT, 'coverchk_windows_L55.csv'), index=False)
SUMR = {}
for role, g_ in CR.groupby('role'):
    SUMR[role] = dict(n_windows=int(len(g_)), n_ebs=int(g_.eb.nunique()), n_systems=int(g_.system.nunique()), credited_GHz=float(g_.credited_GHz.sum()),
                      outside_search_GHz=float(g_.credited_outside_search_GHz.sum()), n_windows_outside=int((g_.credited_outside_search_GHz > 0).sum()),
                      T_max=float(g_.search_T_max.max()), n_win_ge55=int((g_.search_T_max >= 5.5).sum()), n_win_ge6=int((g_.search_T_max >= 6).sum()),
                      n_sets_limit=int(g_.sets_limit.sum()), min_response=float(pd.to_numeric(g_.response, errors='coerce').min()))
J['coverchk'] = dict(per_role=SUMR, n_rows=len(CR))
for role, d_ in SUMR.items():
    print('   %-22s %s' % (role, d_), flush=True)

# ---------------------------------------------------------------- L55-COV-3 (b): credited bins of other-observation windows beyond the searched channels
# (fur_bins spans nu_lo..nu_hi rounded UP to whole 1 MHz bins; a bin centred beyond the last searched channel is not searched) -> removed, recompute
_fur0 = GU['fur_bins']


def fur_bins_searched(f):
    ids, mf = _fur0(f)
    a, b = FURSRCH[(f['eb'], round(f['nu_lo'], 6))]
    nu = (ids + 0.5) * BIN
    return ids[(nu >= a) & (nu <= b)], mf


def fine_union(E):
    res = {}
    for s_ in MAINSYS:
        best, _, _ = GU['system_union'](s_, E)
        ids = np.array(sorted(best), np.int64); q = np.array([best[i] for i in ids]); nu = (ids + 0.5) * BIN
        in6 = (nu >= 211) & (nu <= 275)
        res[s_] = dict(I=q.sum() * BIN, I6=q[in6].sum() * BIN, W=ids.size * BIN)
    return res


def summ(res, lr):
    I6 = [res[s_]['I6'] for s_ in MAINSYS]; I = [res[s_]['I'] for s_ in MAINSYS]; W = [res[s_]['W'] for s_ in MAINSYS]
    I6b = I6 + [lr[s_]['I6'] for s_ in lr]; Ib = I + [lr[s_]['I'] for s_ in lr]; Wb = W + [lr[s_]['W'] for s_ in lr]
    return dict(lam6=sum(I6) / 64, P6=float(np.prod([1 - x / 64 for x in I6])), f95=f95([i / w for i, w in zip(I, W) if w > 0]), sumI=sum(I),
                medW=float(np.median(W)), lam6_all=sum(I6b) / 64, P6_all=float(np.prod([1 - x / 64 for x in I6b])),
                f95_all=f95([i / w for i, w in zip(Ib, Wb) if w > 0]), sumI_all=sum(Ib), medW_all=float(np.median(Wb)), n_all=len(Ib))


RES_A = fine_union(1e15)
SA = summ(RES_A, LR)
ck('COV-3 own union (record fur_bins) reproduces v4.54', abs(SA['lam6'] - COMB['a']['lam6']) < 1e-4 and abs(SA['lam6_all'] - COMB['b']['lam6']) < 1e-4, '%.5f %.5f' % (SA['lam6'], SA['lam6_all']))
GU['fur_bins'] = fur_bins_searched
RES_B = fine_union(1e15)
SBc = summ(RES_B, LR)
GU['fur_bins'] = _fur0
J['coverchk']['edge_fix'] = dict(before=SA, after=SBc, removed_GHz=float(CR.credited_outside_search_GHz.sum()),
                                 printed_before=('%.2f' % SA['lam6'], '%.0f' % (100 * SA['P6']), '%.0f' % (100 * SA['f95']), '%.1f' % SA['lam6_all'], '%.0f' % (100 * SA['P6_all']), '%.0f' % (100 * SA['f95_all'])),
                                 printed_after=('%.2f' % SBc['lam6'], '%.0f' % (100 * SBc['P6']), '%.0f' % (100 * SBc['f95']), '%.1f' % SBc['lam6_all'], '%.0f' % (100 * SBc['P6_all']), '%.0f' % (100 * SBc['f95_all'])))
print('   COV-3(b) edge bins removed %.3f GHz: fine lam6 %.5f -> %.5f, P6 %.5f -> %.5f, f95 %.5f -> %.5f; combined %.5f -> %.5f, P %.5f -> %.5f, f95 %.5f -> %.5f'
      % (J['coverchk']['edge_fix']['removed_GHz'], SA['lam6'], SBc['lam6'], SA['P6'], SBc['P6'], SA['f95'], SBc['f95'], SA['lam6_all'], SBc['lam6_all'], SA['P6_all'], SBc['P6_all'], SA['f95_all'], SBc['f95_all']), flush=True)
print('   printed', J['coverchk']['edge_fix']['printed_before'], '->', J['coverchk']['edge_fix']['printed_after'])

# ================================================================ L55-POP: coverage with every credited window of every system (best window per 1 MHz bin)
print('[L55-POP] coverage machinery', flush=True)
BANDS = GU['BANDS']


def coarse_bins(c, U, E):
    """per-bin q of one coarse window (record q_coarse + coarse_union binning): c = channel record (nu, mk, pl, mu_l, s_l, A_l, chanw), U = ul/m6"""
    pl = np.array([x if x is not None else np.nan for x in c['pl']], float)
    mk = np.array(c['mk'], bool) | ~np.isfinite(pl)
    nu = np.array(c['nu'], float)
    x = E / (U * pl[~mk])
    q = c['A_l'] * norm.cdf((np.log(np.maximum(x, 1e-300)) - c['mu_l']) / c['s_l'])
    cw = c['chanw'] / 1e9
    o = np.argsort(nu); nu_s = nu[o]; mk_s = mk[o]
    qfull = np.full(nu.size, np.nan); qfull[np.flatnonzero(~mk)] = q
    qs = qfull[o]
    lo, hi = nu_s[0], nu_s[-1]
    cen = lo + (np.arange(int(math.ceil((hi - lo) / 0.001))) + 0.5) * 0.001
    j = np.clip(np.searchsorted(nu_s, cen), 1, nu_s.size - 1)
    j = np.where(np.abs(nu_s[j - 1] - cen) < np.abs(nu_s[j] - cen), j - 1, j)
    keep = (np.abs(nu_s[j] - cen) <= 0.5 * cw + 1e-12) & ~mk_s[j] & np.isfinite(qs[j]) & ~masked(cen)
    return np.floor(cen[keep] / 0.001).astype(np.int64), qs[j][keep]


def all_union(E, coarse, fine_sys, fur_fn):
    """coarse: {key: dict(system, c, U)}; fine_sys: systems with fine limits (their fine + other-observation union, record code);
    returns per system dict(I, I6, W, Iout, I6_coarse_share) with q = max over every credited window per 1 MHz star-frame bin"""
    GU['fur_bins'] = fur_fn
    bysys = collections.defaultdict(list)
    for k, d in coarse.items():
        bysys[d['system']].append(k)
    res = {}
    for s_ in sorted(set(fine_sys) | set(bysys)):
        best = {}
        if s_ in fine_sys:
            b0, _, _ = GU['system_union'](s_, E)
            best = {i: (x, 'f') for i, x in b0.items()}
        for k in bysys.get(s_, []):
            ids, q = coarse_bins(coarse[k]['c'], coarse[k]['U'], E)
            for i, x in zip(ids.tolist(), q.tolist()):
                if x > best.get(i, (-1.0, ''))[0]:
                    best[i] = (x, 'c')
        ids = np.array(sorted(best), np.int64); qq = np.array([best[i][0] for i in ids]); src = np.array([best[i][1] for i in ids])
        nu = (ids + 0.5) * 0.001
        inall = np.zeros(nu.size, bool)
        for a, b in BANDS:
            inall |= (nu >= a) & (nu <= b)
        in6 = (nu >= 211) & (nu <= 275)
        res[s_] = dict(I=qq.sum() * 0.001, I6=qq[in6].sum() * 0.001, W=ids.size * 0.001, W6=in6.sum() * 0.001,
                       I6c=qq[in6 & (src == 'c')].sum() * 0.001, Ic=qq[src == 'c'].sum() * 0.001, fine=s_ in fine_sys)
    GU['fur_bins'] = _fur0
    return res


def pop_summary(res, systems):
    I6 = [res[s_]['I6'] for s_ in systems]; I = [res[s_]['I'] for s_ in systems]; W = [res[s_]['W'] for s_ in systems]
    qb = {s_: res[s_]['I'] / res[s_]['W'] for s_ in systems if res[s_]['W'] > 0}
    lam6 = sum(I6) / 64
    return dict(n=len(systems), lam6=lam6, P6=float(np.prod([1 - x / 64 for x in I6])), sumI=sum(I), n95=-math.log(0.05) / sum(I),
                f95=f95(list(qb.values())), medW=float(np.median(W)), medW6=float(np.median([res[s_]['W6'] for s_ in systems])),
                n_qhalf=sum(v > 0.5 for v in qb.values()), n_qlow=sum(v < 0.05 for v in qb.values()),
                coarse_share_lam6=(sum(res[s_]['I6c'] for s_ in systems) / 64 / lam6) if lam6 else float('nan'),
                lowonly_share_lam6=(sum(res[s_]['I6'] for s_ in systems if not res[s_]['fine']) / 64 / lam6) if lam6 else float('nan'))


# test on v4.54 inputs: the 22 low-resolution-only systems' record windows (rawa channels, RAWB m6, r48 union-rule ul)
CO54 = {k: dict(system=r['system'], c=CCA[k], U=r['ul'] / float(CWB[k]['m6'])) for k, r in RECW.items()}
R54u = all_union(1e15, CO54, list(MAINSYS), _fur0)
P54f = pop_summary(R54u, list(MAINSYS)); P54a = pop_summary(R54u, sorted(R54u))
ck('L55-POP code path reproduces v4.54 fine (0.5514 / 0.5710 / f95 0.120)', abs(P54f['lam6'] - COMB['a']['lam6']) < 1e-4 and abs(P54f['P6'] - COMB['a']['P6']) < 1e-4 and abs(P54f['f95'] - COMB['a']['f95']) < 1e-4,
   '%.5f %.5f %.5f' % (P54f['lam6'], P54f['P6'], P54f['f95']))
ck('L55-POP code path reproduces v4.54 combined (1.4782 / 0.2151 / f95 0.0788, 82 systems)', P54a['n'] == 82 and abs(P54a['lam6'] - COMB['b']['lam6']) < 1e-4 and abs(P54a['P6'] - COMB['b']['P6']) < 1e-4 and abs(P54a['f95'] - COMB['b']['f95']) < 1e-4,
   '%d %.5f %.5f %.5f' % (P54a['n'], P54a['lam6'], P54a['P6'], P54a['f95']))
J['pop54_repro'] = dict(fine=P54f, combined=P54a)
print('   v4.54 via new path: fine', {k: round(v, 4) for k, v in P54f.items()}, flush=True)
print('   combined', {k: round(v, 4) for k, v in P54a.items()}, flush=True)

# ================================================================ L55-MW: why m_w ~3.2 (fine) and ~4.0 (coarse)
print('[L55-MW]', flush=True)
CS = json.load(open(os.path.join(CHAIN, 'r43inputs', 'RAWA', 'R2', 'coarse_summary.json')))          # r2b_fit.py output (record)
CV = json.load(open(os.path.join(CHAIN, 'r42inputs', 'S1', 'cvis_s1.json')))                         # fine c_vis (ruling R2: at-star windows)
K1 = json.load(open(os.path.join(CHAIN, 'r41inputs', 'K1', 'cvis_by_N.json')))
IP = {r['parameter']: r['value'] for r in rows(os.path.join(CHAIN, 'ALMA_Technosignatures_40pc', 'sensitivity', 'injection_parameters.csv'))}
WLr = rows(os.path.join(CHAIN, 'r2c4', 'window_limits.csv'))
WL = {r['key']: r for r in WLr}
CWAr = [r for r in rows(os.path.join(CHAIN, 'r43inputs', 'RAWA', 'R2', 'coarse_window_limits.csv')) if r['set'] == 'coarse']
cvisA = float(IP['c_vis'])
ck('MW: fine c_vis (injection_parameters) = S1 at-star ratio', abs(cvisA - CV['at_star']['ratio6']) < 1e-12)
m6f1 = [float(w['m6']) for w in WLr if w['N'] == '1' and w['m6'] not in ('', 'nan')]
m6f1 = [x for x in m6f1 if np.isfinite(x)]
m6c1 = [float(w['m6']) for w in CWAr if w['N'] == '1']
c6c = sorted({round(float(w['c6']), 6) for w in CWAr})
limf = [float(WL[SLN[s]['best_window']]['m6']) * cvisA for s in MAINSYS if SLN[s]['best_window'] in WL and WL[SLN[s]['best_window']]['N'] == '1']
limc = [float(CWB[CBr[s]['key']]['m6']) * float(CWB[CBr[s]['key']]['c6']) for s in LOWONLY if CWB[CBr[s]['key']]['N'] == '1']
MW = dict(fine_m6_N1_median=float(np.median(m6f1)), coarse_m6_N1_median=float(np.median(m6c1)), c_vis_fine=cvisA,
          c_vis_fine_lo=float(IP['c_vis_lo']), c_vis_fine_hi=float(IP['c_vis_hi']), c_vis_fine_nwin=CV['at_star']['n_windows'], c_vis_fine_ntrials=CV['at_star']['n_trials_vis'],
          c_vis_fine_all_nwin=CV['all']['n_windows'], c_vis_fine_all_ntrials=CV['all']['n_trials_vis'],
          c_vis_coarse_N1=CS['validation_B_N1']['c6'], c_vis_coarse_N1_lo=CS['validation_B_N1']['c6_lo'], c_vis_coarse_N1_hi=CS['validation_B_N1']['c6_hi'],
          c_vis_coarse_nwin=CS['validation_B']['n_windows'], c_vis_coarse_N1_nwin=CS['validation_B_N1']['n_windows'], coarse_c6_values=c6c,
          fine_own_response_vis_over_dyn_T6=K1['own_response_by_N']['all_6'],
          table5_mw_N1_median=float(np.median(limf)), table6_mw_N1_median=float(np.median(limc)),
          applied_m6_median_B=CS['applied_m6_median_B'], m6_median_B=CS['m6_median_B'])
VB = rows(os.path.join(CHAIN, 'r43inputs', 'RAWA', 'R2', 'validation_B_windows.csv'))
MW['coarse_vis_ntrials'] = sum(int(r['n_vis']) for r in VB)
J['mw'] = MW
print('   fine m6 (N=1) median %.2f x c_vis %.3f -> %.2f ; coarse m6 (N=1) median %.2f x %.3f -> %.2f; Table 5 / 6 medians %.2f / %.2f'
      % (MW['fine_m6_N1_median'], cvisA, MW['fine_m6_N1_median'] * cvisA, MW['coarse_m6_N1_median'], MW['c_vis_coarse_N1'], MW['coarse_m6_N1_median'] * MW['c_vis_coarse_N1'],
         MW['table5_mw_N1_median'], MW['table6_mw_N1_median']), flush=True)
ck('MW: Table 6 m_w = coarse m6 x 1.24 (record c6) for every coarse window', all(abs(c - CS['validation_B_N1']['c6']) < 1e-3 or abs(c - CS['validation_B_N2']['c6']) < 1e-3 for c in c6c), c6c)

# ================================================================ L55-VISINJ (record facts)
VIS = dict(fine_nwin=CV['all']['n_windows'], fine_ntrials=CV['all']['n_trials_vis'], fine_star_nwin=CV['at_star']['n_windows'], fine_star_ntrials=CV['at_star']['n_trials_vis'],
           fine_factor=cvisA, fine_lo=float(IP['c_vis_lo']), fine_hi=float(IP['c_vis_hi']), coarse_nwin=CS['validation_B']['n_windows'], coarse_ntrials=MW['coarse_vis_ntrials'],
           coarse_factor_N1=CS['validation_B_N1']['c6'], coarse_lo=CS['validation_B_N1']['c6_lo'], coarse_hi=CS['validation_B_N1']['c6_hi'],
           rungs=13, measured='power multiple at which nine carriers in ten reach T >= 6, visibility-domain over spectrum-domain, same windows',
           enters='every fine limit x c_vis (Eq. 2 m_w); every coarse limit x c6')
J['visinj'] = VIS

# ================================================================ L55-BL: gain example (CG-3, CL-2.5)
BLG = rows('<work>/SETI/review_r54/results/Z/bl_gain_Z.csv')
blmed = st.median(float(r['ratio_bl_offset_avg']) for r in BLG)
ck('BL: matched-convention median EIRP ratio = r54 Z/REIMPL 2,315', abs(blmed - 2315.389105175353) < 0.01, '%.1f' % blmed)
g230_3 = (230.0 / 3.0) ** 2; g90_3 = (90.0 / 3.0) ** 2
n_own = sum(float(r['gain_ratio_own']) > float(r['ratio_bl_offset_avg']) for r in BLG)
BL = dict(gain_230_3=g230_3, gain_90_3=g90_3, median_eirp_ratio=blmed, n_stars=len(BLG), n_gain_own_above_matched_ratio=n_own,
          min_gain_own_over_ratio=min(float(r['gain_ratio_own']) / float(r['ratio_bl_offset_avg']) for r in BLG))
J['bl'] = BL
print('   BL: (230/3)^2 = %.0f, (90/3)^2 = %.0f, median EIRP ratio %.0f; at the actual frequency pair gain > ratio for %d of %d stars'
      % (g230_3, g90_3, blmed, n_own, len(BLG)), flush=True)

# ================================================================ L55-POP run on C's products (COARSE61 + VMA), when present
CPOP = None
C55CHAN = os.path.join('<work>/SETI/review_r55', 'results', 'C', 'hyd', 'coarse_chan_c55.json.gz')
C55WL = os.path.join('<work>/SETI/review_r55', 'results', 'C', 'hyd', 'coarse_window_limits_c55.csv.gz')
if os.path.exists(C55CHAN) and os.path.exists(C55WL) and PHASE != 'nopop':
    exec(open(os.path.join(R54, 'code', 'L', 'l_r55_pop_c56.py')).read())
else:
    print('[L55-POP] C products not yet present -> coverage recompute skipped', flush=True)

# ================================================================ macros
SR = J['coverchk']['per_role']
oth = [r_ for r_ in ('held-back (k1)', 'later archival', 'searched last', 'eps Eri withheld')]
m('BlCovNProducts', '{:,}'.format(len(CK)), 'stored fixed-rule searches at the star read for the coverage check (all windows of the record configurations)', 'coverchk_r55.json.gz')
m('BlCovNMainWin', SR['main']['n_windows'], 'credited fine windows of the observations searched for features (excluding line-dominated)', 'coverchk_windows_L55.csv')
m('BlCovMainTmax', '%.1f' % SR['main']['T_max'], 'largest unmasked T at the star in those windows (the 61 Vir feature)', 'coverchk')
m('BlCovNLineWin', SR['line-dominated (k2)']['n_windows'], 'credited line-dominated fine windows (left out of the blank-sky comparison)', 'coverchk')
m('BlCovNLineSys', SR['line-dominated (k2)']['n_systems'], 'systems they belong to', 'coverchk')
m('BlCovLineGHz', '%.0f' % SR['line-dominated (k2)']['credited_GHz'], 'their credited width outside the line bands (GHz)', 'coverchk')
m('BlCovLineTmax', '%.1f' % SR['line-dominated (k2)']['T_max'], 'largest unmasked T at the star in them', 'coverchk')
m('BlCovLineNLim', SR['line-dominated (k2)']['n_sets_limit'], 'of them, windows that set a system limit', 'coverchk')
m('BlCovNHeldWin', SR['held-back (k1)']['n_windows'], 'credited fine windows from the EBs kept back', 'coverchk')
m('BlCovNHeldEB', SR['held-back (k1)']['n_ebs'], 'EBs kept back that contribute limits or coverage', 'coverchk')
m('BlCovNHeldSys', SR['held-back (k1)']['n_systems'], 'systems they belong to', 'coverchk')
m('BlCovHeldGHz', '%.0f' % SR['held-back (k1)']['credited_GHz'], 'their credited width (GHz)', 'coverchk')
m('BlCovHeldTmax', '%.1f' % SR['held-back (k1)']['T_max'], 'largest unmasked T at the star in them', 'coverchk')
m('BlCovHeldNLim', SR['held-back (k1)']['n_sets_limit'], 'of them, windows that set a system limit', 'coverchk')
m('BlCovNOtherWin', sum(SR[r_]['n_windows'] for r_ in oth), 'credited fine windows of other observations (kept back + later + eps Eri withheld)', 'coverchk')
m('BlCovOtherTmax', '%.2f' % max(SR[r_]['T_max'] for r_ in oth), 'largest unmasked T at the star in them', 'coverchk')
m('BlCovCoarseTmax', '%.1f' % SR['coarse (22 systems)']['T_max'], 'largest unmasked T at the star in the coarse windows of the 22 coarse-only systems', 'coverchk')
m('BlCovEdgeMHz', '%.0f' % (1000 * J['coverchk']['edge_fix']['removed_GHz']), 'credited 1 MHz bins beyond the last searched channel (removed), MHz in total', 'coverchk edge_fix')
mw = J['mw']
m('BlMwFineMsix', '%.1f' % mw['fine_m6_N1_median'], 'median multiple from carriers added to the spectrum, fine windows without online averaging', 'window_limits m6')
m('BlMwCoarseMsix', '%.1f' % mw['coarse_m6_N1_median'], 'same for coarse windows', 'coarse_window_limits m6')
m('BlCvisFine', '%.2f' % mw['c_vis_fine'], 'visibility-domain over spectrum-domain power for nine in ten recoveries, fine windows read at the star', 'injection_parameters c_vis')
m('BlCvisCoarse', '%.2f' % mw['c_vis_coarse_N1'], 'same for coarse windows (record c6)', 'coarse_summary validation_B_N1')
m('BlCvisCoarseLo', '%.2f' % mw['c_vis_coarse_N1_lo'], '5th percentile of that factor (window bootstrap)', 'coarse_summary')
m('BlCvisCoarseHi', '%.2f' % mw['c_vis_coarse_N1_hi'], '95th percentile', 'coarse_summary')
m('BlCvisCoarseNWin', mw['c_vis_coarse_nwin'], 'coarse windows in the visibility test', 'coarse_summary')
m('BlCvisCoarseNCar', '{:,}'.format(mw['coarse_vis_ntrials']), 'carriers added to their visibilities', 'validation_B_windows.csv')
v_ = J['visinj']
m('BlVisNWin', v_['fine_nwin'], 'fine-channel windows whose calibrated visibilities received synthetic carriers', 'cvis_s1.json')
m('BlVisNCar', '{:,}'.format(v_['fine_ntrials']), 'carriers added to them', 'cvis_s1.json')
m('BlVisStarNWin', v_['fine_star_nwin'], 'of them, windows read at the star (basis of the factor)', 'cvis_s1.json')
m('BlVisStarNCar', '{:,}'.format(v_['fine_star_ntrials']), 'carriers in those windows', 'cvis_s1.json')
m('BlVisFactor', '%.2f' % v_['fine_factor'], 'power needed in the visibilities over that in the spectrum (nine in ten at T >= 6)', 'injection_parameters c_vis')
m('BlVisLo', '%.2f' % v_['fine_lo'], '2.5 per cent point of that factor', 'injection_parameters')
m('BlVisHi', '%.2f' % v_['fine_hi'], '97.5 per cent point', 'injection_parameters')
b_ = J['bl']
m('BlGainTwoThirty', '{:,}'.format(int(round(b_['gain_230_3'], -2))), 'gain ratio (230/3)^2 of a dish of equal aperture efficiency, rounded', 'L55-BL')
m('BlGainNinety', '{:,}'.format(int(round(b_['gain_90_3']))), 'gain ratio (90/3)^2', 'L55-BL')
m('BlBlRatioMed', '{:,}'.format(int(round(b_['median_eirp_ratio'], -2))), 'median EIRP disadvantage vs the lowest BL threshold (19 stars, matched convention)', 'r54 Z bl_gain_Z.csv')
m('BlBlNStars', b_['n_stars'], 'stars in that comparison', 'r54 Z')
if CPOP:
    for k_, (v__, mean_) in CPOP['macros'].items():
        m(k_, v__, mean_, 'L55-POP (C products)')

json.dump(J, open(os.path.join(OUT, 'l55.json'), 'w'), indent=1, default=lambda x: x.item() if isinstance(x, (np.integer, np.floating)) else (x.tolist() if isinstance(x, np.ndarray) else str(x)))
with open(os.path.join(OUT, 'survey_numbers_round5540.tex'), 'w') as fh:
    fh.write('%% GENERATED by review_r55/code/L/l_r55.py (run 5540) -- do not hand-edit\n')
    for k_, d_ in MAC.items():
        fh.write('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%% %s\n' % (k_, k_, d_['value'], d_['meaning'][:150]))
json.dump(MAC, open(os.path.join(OUT, 'macros_L.json'), 'w'), indent=1)
print('%d macros; checks failed: %s' % (len(MAC), FAIL or 'none'))
