# r58-L stage R: REPEATCOMB (C58-REPEATCOMB; rule L58-R1). Exec'd by l_r58.py after l_r57_r3 (namespace: COALL3, coarse_bins, fur_bins_searched,
# GU, MAINSYS, BYS, FUR, best_window, ul, L5EB, is_fine, sys_all, RES3, Pa3, Pf3, Pfc3, f95, WORD).
# Per window q_w(bin, E) by the record functions (q_main_bins, q_window_mean on fur_bins_searched, coarse_bins). VISIT = EB: max within an EB,
# product of misses across EBs. Best-only = max over all windows (record all_union) -> gate.
import collections, math, os
import numpy as np
import pandas as pd
print('[L58-R1] REPEATCOMB', flush=True)
BYSYS_C = collections.defaultdict(list)
for k, d in COALL3.items():
    BYSYS_C[d['system']].append(k)


def eb_of_coarse(k):
    return k.split('|')[1] if '|' in k else k


def sys_windows(s_, E, coarse=True):
    out = []
    if s_ in MAINSYS:
        for w in BYS[s_]:
            if is_fine(w):
                ids, q = GU['q_main_bins'](w, E)
                out.append((w['eb'], np.asarray(ids, np.int64), np.asarray(q, float), 'f'))
        bw = best_window(s_, 'nom'); ubm = ul(bw, 'nom')
        for f in FUR:
            if f['system'] != s_:
                continue
            qf = GU['q_window_mean'](bw, E * ubm * L5EB.get(bw['eb'], 1.0) / f['ul'])
            ids, _ = fur_bins_searched(f)
            out.append((f['eb'], np.asarray(ids, np.int64), np.full(len(ids), qf), 'o'))
    if coarse:
        for k in BYSYS_C.get(s_, []):
            ids, q = coarse_bins(COALL3[k]['c'], COALL3[k]['U'], E)
            out.append((eb_of_coarse(k), np.asarray(ids, np.int64), np.asarray(q, float), 'c'))
    return out


def sys_eval(s_, E, coarse=True, detail=False):
    W_ = sys_windows(s_, E, coarse)
    if not W_:
        return dict(W=0.0, I_b=0.0, I_c=0.0, I6_b=0.0, I6_c=0.0, W6=0.0)
    ebs = {e: i for i, e in enumerate(sorted({w[0] for w in W_}))}
    ids = np.concatenate([w[1] for w in W_]); q = np.concatenate([w[2] for w in W_])
    ebc = np.concatenate([np.full(w[1].size, ebs[w[0]]) for w in W_])
    df = pd.DataFrame(dict(b=ids, e=ebc, q=q))
    v = df.groupby(['b', 'e'], sort=False).q.max().reset_index()          # one visit = one EB: max over its windows at a bin
    with np.errstate(divide='ignore'):
        v['lm'] = np.log1p(-np.clip(v.q.values, 0, 1))
    g_ = v.groupby('b').agg(qb=('q', 'max'), lm=('lm', 'sum'), nv=('e', 'size'))
    b = g_.index.values; nu = (b + 0.5) * 0.001
    in6 = (nu >= 211) & (nu <= 275)
    qc = 1 - np.exp(g_.lm.values); qb = g_.qb.values
    r = dict(W=b.size * 0.001, I_b=qb.sum() * 0.001, I_c=qc.sum() * 0.001, I6_b=qb[in6].sum() * 0.001, I6_c=qc[in6].sum() * 0.001, W6=in6.sum() * 0.001)
    if detail:
        nv = g_.nv.values
        r.update(n_visits_B6=len({e for e in v.e[np.isin(v.b, b[in6])]}), W6_multi=float((in6 & (nv >= 2)).sum() * 0.001),
                 W6_max_visits=int(nv[in6].max()) if in6.any() else 0)
    return r


def pop(E, systems, coarse=True, detail=False):
    R_ = {s_: sys_eval(s_, E, coarse and True, detail) if (coarse or s_ in MAINSYS) else dict(W=0.0, I_b=0.0, I_c=0.0, I6_b=0.0, I6_c=0.0, W6=0.0)
          for s_ in systems}
    out = {}
    for tag in ('b', 'c'):
        ms = [1 - R_[s_]['I6_' + tag] / 64 for s_ in systems]
        qbar = [R_[s_]['I_' + tag] / R_[s_]['W'] for s_ in systems if R_[s_]['W'] > 0]
        out[tag] = dict(lam=sum(1 - x for x in ms), P0=float(np.prod(ms)), f95=f95(qbar))
    return out, R_


# ---- gate at 1e15 W: best-only = record all_union (RES3, Pa3, Pf3, Pfc3)
E0 = 1e15
P83, R83 = pop(E0, sys_all, True, detail=True)
P60f, R60f = pop(E0, list(MAINSYS), False)
P60c, R60c = pop(E0, list(MAINSYS), True)
P83nc, _ = pop(E0, sys_all, False)
gI = max(abs(R83[s_]['I6_b'] - RES3[s_]['I6']) + abs(R83[s_]['I_b'] - RES3[s_]['I']) + abs(R83[s_]['W'] - RES3[s_]['W']) for s_ in sys_all)
ck('L58-R1 GATE best-only per system I6, I, W = record all_union (RES3)', gI < 1e-6, '%.2e' % gI)
ck('L58-R1 GATE best-only all 83 = r57 (2.1296 / 0.1054 / f95 0.1115)', abs(P83['b']['lam'] - Pa3['lam6']) < 1e-6 and abs(P83['b']['P0'] - Pa3['P6']) < 1e-6
   and abs(P83['b']['f95'] - Pa3['f95']) < 1e-6, '%.4f %.4f %.4f' % (P83['b']['lam'], P83['b']['P0'], P83['b']['f95']))
ck('L58-R1 GATE best-only 60 fine windows only = r57 (0.5514 / 0.5710)', abs(P60f['b']['lam'] - Pf3['lam6']) < 1e-6 and abs(P60f['b']['P0'] - Pf3['P6']) < 1e-6,
   '%.4f %.4f' % (P60f['b']['lam'], P60f['b']['P0']))
ck('L58-R1 GATE best-only 60 with coarse = r57 (1.0723 / 0.3217)', abs(P60c['b']['lam'] - Pfc3['lam6']) < 1e-6 and abs(P60c['b']['P0'] - Pfc3['P6']) < 1e-6,
   '%.4f %.4f' % (P60c['b']['lam'], P60c['b']['P0']))
ck('L58-R1 combined >= best-only for every system', all(R83[s_]['I_c'] >= R83[s_]['I_b'] - 1e-12 for s_ in sys_all))
print('   1e15 W  all 83: best lam %.4f P0 %.4f f95 %.4f | combined lam %.4f P0 %.4f f95 %.4f' % (P83['b']['lam'], P83['b']['P0'], P83['b']['f95'], P83['c']['lam'], P83['c']['P0'], P83['c']['f95']), flush=True)
print('   1e15 W  60 fine-only: best %.4f / %.4f | comb %.4f / %.4f ; 60 with coarse: best %.4f / %.4f | comb %.4f / %.4f'
      % (P60f['b']['lam'], P60f['b']['P0'], P60f['c']['lam'], P60f['c']['P0'], P60c['b']['lam'], P60c['b']['P0'], P60c['c']['lam'], P60c['c']['P0']), flush=True)
share = {t: (P83[t]['lam'] - P83nc[t]['lam']) / P83[t]['lam'] for t in 'bc'}
print('   coarse share at 1e15: best %.3f comb %.3f' % (share['b'], share['c']), flush=True)
SYSR = pd.DataFrame([dict(system=s_, sample='fine' if s_ in MAINSYS else 'coarse-only', W_GHz=round(R83[s_]['W'], 4), W6_GHz=round(R83[s_]['W6'], 4),
                          I6_best=round(R83[s_]['I6_b'], 5), I6_comb=round(R83[s_]['I6_c'], 5), m_best=round(1 - R83[s_]['I6_b'] / 64, 6), m_comb=round(1 - R83[s_]['I6_c'] / 64, 6),
                          qbar_best=round(R83[s_]['I_b'] / R83[s_]['W'], 5) if R83[s_]['W'] else 0, qbar_comb=round(R83[s_]['I_c'] / R83[s_]['W'], 5) if R83[s_]['W'] else 0,
                          n_EB_B6=R83[s_].get('n_visits_B6'), W6_two_or_more_visits_GHz=round(R83[s_].get('W6_multi', 0), 4), max_visits_B6=R83[s_].get('W6_max_visits'))
                     for s_ in sys_all])
SYSR['gain_I6'] = SYSR.I6_comb - SYSR.I6_best
SYSR.sort_values('gain_I6', ascending=False).to_csv(os.path.join(OUT58, 'repeatcomb_systems_L58.csv'), index=False)
print(SYSR.sort_values('gain_I6', ascending=False).head(10).to_string(), flush=True)
# ---- power scan
LGE = 14 + 0.05 * np.arange(61)


def _level(lg):
    E_ = 10 ** lg
    a, _ = pop(E_, sys_all, True); f_, _ = pop(E_, list(MAINSYS), False)      # without coarse windows = the 60 fine systems, fine windows only
    return dict(logE=round(lg, 2), lam_b=a['b']['lam'], P0_b=a['b']['P0'], lam_c=a['c']['lam'], P0_c=a['c']['P0'],
                share_b=(a['b']['lam'] - f_['b']['lam']) / a['b']['lam'] if a['b']['lam'] else np.nan,
                share_c=(a['c']['lam'] - f_['c']['lam']) / a['c']['lam'] if a['c']['lam'] else np.nan,
                f95_b=a['b']['f95'], f95_c=a['c']['f95'], lam60_b=f_['b']['lam'], P060_b=f_['b']['P0'], lam60_c=f_['c']['lam'], P060_c=f_['c']['P0'])


import pickle as _pk
_NP = int(os.environ.get('L58NPROC', '4'))
_TD = os.environ.get('TMPDIR', '/tmp')
_pids = []
for _j in range(_NP):
    _pid = os.fork()
    if _pid == 0:                       # child: levels j, j+NP, ... -> pickle file; exit without cleanup
        try:
            _res = [_level(lg) for lg in list(LGE)[_j::_NP]]
            _pk.dump(_res, open(os.path.join(_TD, 'l58scan_%d.pkl' % _j), 'wb'))
        finally:
            os._exit(0)
    _pids.append(_pid)
for _pid in _pids:
    os.waitpid(_pid, 0)
SCAN = []
for _j in range(_NP):
    SCAN += _pk.load(open(os.path.join(_TD, 'l58scan_%d.pkl' % _j), 'rb'))
    os.remove(os.path.join(_TD, 'l58scan_%d.pkl' % _j))
SCAN.sort(key=lambda d: d['logE'])
ck('L58-R1 scan complete (61 levels)', len(SCAN) == 61)
SC_ = pd.DataFrame(SCAN)
SC_.to_csv(os.path.join(OUT58, 'repeatcomb_scan_L58.csv'), index=False)
ck('L58-R1 scan at 1e15 W = gate values', abs(SC_.loc[SC_.logE == 15.0, 'P0_c'].iloc[0] - P83['c']['P0']) < 1e-12)


def p95(col):
    x = SC_.logE.values; y = SC_[col].values
    ok = np.flatnonzero(y <= 0.05)
    if not ok.size:
        return None, None
    i = ok[0]
    if i == 0:
        return x[0], x[0]
    y0, y1 = math.log(y[i - 1]), math.log(y[i])
    return x[i], x[i - 1] + (math.log(0.05) - y0) / (y1 - y0) * (x[i] - x[i - 1])


P95 = {}
for tag, col in (('comb83', 'P0_c'), ('best83', 'P0_b'), ('comb60', 'P060_c'), ('best60', 'P060_b')):
    g0, gi = p95(col)
    P95[tag] = dict(grid_logE=g0, interp_logE=gi)
    print('   P95 %s: grid 10^%s  interp 10^%s W' % (tag, g0, None if gi is None else round(gi, 3)), flush=True)


def at(lg_):
    a, _ = pop(10 ** lg_, sys_all, True); nc, _ = pop(10 ** lg_, list(MAINSYS), False)
    return dict(lam_c=a['c']['lam'], P0_c=a['c']['P0'], lam_b=a['b']['lam'], P0_b=a['b']['P0'],
                share_c=(a['c']['lam'] - nc['c']['lam']) / a['c']['lam'], share_b=(a['b']['lam'] - nc['b']['lam']) / a['b']['lam'], f95_c=a['c']['f95'], f95_b=a['b']['f95'])


ATP95 = {t: at(P95[t]['interp_logE']) for t in ('comb83', 'best83') if P95[t]['interp_logE'] is not None}
for t, d in ATP95.items():
    print('   at P95 %s:' % t, {k: round(v, 4) for k, v in d.items()}, flush=True)
EXCL = P83['c']['P0'] <= 0.05
VERDICT = 'EXCLUDED at 1e15 W' if EXCL else 'NOT excluded at 1e15 W; P95 given'
print('   L58-R1 VERDICT:', VERDICT, flush=True)
J58['repeatcomb'] = dict(at1e15=dict(all83=P83, fine60_fineonly=P60f, fine60_withcoarse=P60c, all83_nocoarse=P83nc, coarse_share=share),
                         P95=P95, at_P95=ATP95, verdict=VERDICT, n_multi_B6=int((SYSR.W6_two_or_more_visits_GHz > 0).sum()),
                         W6_multi_total=float(SYSR.W6_two_or_more_visits_GHz.sum()), W6_total=float(SYSR.W6_GHz.sum()))


def sciW(lg_):
    v = 10 ** lg_; e = int(math.floor(math.log10(v))); mnt = round(v / 10 ** e, 1)
    if mnt >= 10:
        mnt /= 10; e += 1
    return '%.1f\\times10^{%d}' % (mnt, e)


m('UsCombExp', '%.1f' % P83['c']['lam'], 'expected Band 6 detections at 1e15 W, all 83, repeat visits combined', 'L58-R1')
m('UsCombExpTwo', '%.2f' % P83['c']['lam'], 'same, two decimals', 'L58-R1')
m('UsCombNonePct', '%.0f' % (100 * P83['c']['P0']), 'chance of no detection at 1e15 W, all 83, combined (per cent)', 'L58-R1')
m('UsCombNonePctOne', '%.1f' % (100 * P83['c']['P0']), 'same, one decimal', 'L58-R1')
m('UsBestExpTwo', '%.2f' % P83['b']['lam'], 'best-observation expectation at 1e15 W, all 83 (reproduces v4.57)', 'L58-R1')
m('UsBestNonePctOne', '%.1f' % (100 * P83['b']['P0']), 'best-observation chance of none at 1e15 W, all 83 (reproduces v4.57), one decimal', 'L58-R1')
m('UsCombGainPct', '%.0f' % (100 * (P83['c']['lam'] / P83['b']['lam'] - 1)), 'increase of the all-83 expectation from combining visits (per cent)', 'L58-R1')
m('UsCombCoarseSharePct', '%.0f' % (100 * share['c']), 'coarse-channel share of the combined all-83 expectation at 1e15 W (per cent)', 'L58-R1')
m('UsBestCoarseSharePct', '%.0f' % (100 * share['b']), 'coarse-channel share of the best-observation expectation at 1e15 W (per cent)', 'L58-R1')
if P95['comb83']['interp_logE'] is not None:
    m('UsPNinetyFive', sciW(P95['comb83']['interp_logE']), 'EIRP (W) above which universal Band 6 hosting is excluded at 95 per cent, all 83, combined', 'L58-R1')
    m('UsPNinetyFiveExp', '%.1f' % ATP95['comb83']['lam_c'], 'expected detections at that EIRP (combined)', 'L58-R1')
    m('UsPNinetyFiveCoarseSharePct', '%.0f' % (100 * ATP95['comb83']['share_c']), 'coarse share of the combined expectation at that EIRP (per cent)', 'L58-R1')
if P95['best83']['interp_logE'] is not None:
    m('UsPNinetyFiveBest', sciW(P95['best83']['interp_logE']), 'same EIRP from the best observation at each frequency only', 'L58-R1')
m('UsFineCombExpTwo', '%.2f' % P60f['c']['lam'], '60 fine systems, fine windows only, combined expectation at 1e15 W', 'L58-R1')
m('UsFineCombNonePct', '%.0f' % (100 * P60f['c']['P0']), '60 fine systems, fine windows only, combined chance of none (per cent)', 'L58-R1')
m('UsFineCCombExpTwo', '%.2f' % P60c['c']['lam'], '60 fine systems incl. their coarse windows, combined expectation at 1e15 W', 'L58-R1')
m('UsFineCCombNonePct', '%.0f' % (100 * P60c['c']['P0']), '60 fine systems incl. coarse windows, combined chance of none (per cent)', 'L58-R1')
m('UsEqThreeCombPct', '%.0f' % (100 * P83['c']['f95']), 'Eq. (3) 95 per cent bound on the hosting fraction, all 83, combined visits (per cent)', 'L58-R1')
m('UsEqThreeBestPct', '%.0f' % (100 * P83['b']['f95']), 'Eq. (3) bound, best observation only (reproduces v4.57; per cent)', 'L58-R1')
m('UsEqThreeCombFinePct', '%.0f' % (100 * P60f['c']['f95']), 'Eq. (3) bound, 60 fine systems, fine windows, combined (per cent)', 'L58-R1')
m('UsNMultiVisitSys', str(J58['repeatcomb']['n_multi_B6']), 'systems with some Band 6 frequencies covered by two or more observations', 'L58-R1')

# ---- L58-R2 additions: variant R at 1e15 W (combined), topocentric-binning check (e), G 272-61 macros, \Zs -> \Us (recomputed Table/nearest values)
set_variant('R')
PR, _ = pop(E0, sys_all, True)
set_variant('ALL')
J58['r2_variant_R_comb'] = PR
print('   L58-R2 variant R (registered rows only) combined 1e15: lam %.4f P0 %.4f f95 %.4f ; ALL: lam %.4f P0 %.4f' % (PR['c']['lam'], PR['c']['P0'], PR['c']['f95'], P83['c']['lam'], P83['c']['P0']), flush=True)
_FAC = {}
for k, p in SC.items():
    if p['cfg'] == 'further' and p.get('ok'):
        _FAC[(p['eb'], round(p['nu_lo_cfg'], 3))] = p['nu_star_lo'] / p['f_lo']


def fur_bins_star(f):
    ids, mf = fur_bins_searched(f)
    fac = _FAC.get((f['eb'], round(f['nu_lo'], 3)))
    if fac is None:
        cands = [v for (e, n), v in _FAC.items() if e == f['eb'] and abs(n - f['nu_lo']) < 0.01]
        fac = cands[0] if cands else 1.0
    return np.unique(np.floor((ids + 0.5) * 0.001 * fac / 0.001).astype(np.int64)), mf


_nf = sum(1 for f in FUR if (f['eb'], round(f['nu_lo'], 3)) in _FAC or any(e == f['eb'] and abs(n - f['nu_lo']) < 0.01 for (e, n) in _FAC))
ck('L58-R2 (e) every other-observation window has its product frame factor', _nf == len(FUR), '%d/%d' % (_nf, len(FUR)))
_rt = all_union(1e15, COALL3, list(MAINSYS), fur_bins_star)
PT = pop_summary(_rt, sorted(_rt))
dT = PT['lam6'] / Pa3['lam6'] - 1
J58['topo_check'] = dict(lam6_star=PT['lam6'], P6_star=PT['P6'], lam6=Pa3['lam6'], rel=dT, adopted=abs(dT) > 0.01)
print('   L58-R2 (e) other-observation bins in the stellar frame: lam6 %.4f -> %.4f (%.2f %%), P6 %.4f -> %.4f -> %s' % (Pa3['lam6'], PT['lam6'], 100 * dT, Pa3['P6'], PT['P6'],
      'ADOPT' if abs(dT) > 0.01 else 'no change'), flush=True)
m('UsTopoEffectPct', '%.1f' % (0.0 if abs(100 * dT) < 0.05 else 100 * dT), 'change of the all-83 best-observation lambda6 if other-observation windows are binned in the stellar frame (per cent)', 'L58-R2')
m('UsGtwoBUl', sciW(math.log10(CBB['G 272-61B']['ul'])), 'G 272-61 B limit (W), coarse, read at its position without parallax', 'L58-R2')
m('UsGtwoBOverArecibo', '%.1f' % (CBB['G 272-61B']['ul'] / ARECIBO), 'G 272-61 B limit / Arecibo EIRP', 'L58-R2')
m('UsGtwoBTabSeven', '%.1f' % (CBB['G 272-61B']['ul'] / 1e13), 'G 272-61 B limit in 1e13 W (Table 7 format)', 'L58-R2')
m('UsCoarseWinAll', '{:,}'.format(len(COALL3)), 'coarse windows credited in the coverage (incl. G 272-61 B)', 'L58-R2')
m('UsVarRCombNonePctOne', '%.1f' % (100 * PR['c']['P0']), 'combined chance of none at 1e15 W with only the registered position losses (per cent, deposit)', 'L58-R2')
for k, v in list(MAC57.items()):
    nk = 'Us' + k[2:]
    if nk not in MACS:
        m(nk, v['value'], v['meaning'] + ' [L58-R2 recompute]', 'L58-R2 (from l_r58_r3)')

# sample selection check (CL-2.6 / text_L Q4): record rule of v381_calc.py (obscore 'Disks and planet formation', star counted if any of its EBs)
import json as _js
_OB = _js.load(open('<work>/SETI/r57build/i57/chain/obscore_category_v381.json'))['blocks']
_uid = lambda e: 'uid://' + e.replace('_', '/', 1).replace('_', '/')
_EBS = collections.defaultdict(set)
for _v in CRED.values():
    _EBS[_v['system']].add(_v['eb'])
_unk = [s_ for s_, es in _EBS.items() if all(_OB.get(_uid(e)) is None for e in es)]
_disc = [s_ for s_, es in _EBS.items() if any('Disks and planet formation' in str(_OB.get(_uid(e), {}).get('scientific_category', '')) for e in es)]
ck('L58-R2 disc-proposal share: every one of the 83 systems has a categorised observation', len(_EBS) == 83 and not _unk, _unk)
J58['disc_share'] = dict(n=len(_EBS), disc=len(_disc), non_disc=sorted(set(_EBS) - set(_disc)))
print('   L58-R2 disc/planet-formation proposals: %d of %d systems' % (len(_disc), len(_EBS)), flush=True)
m('UsDiscSys', str(len(_disc)), 'of the 83 systems, those observed by a disc or planet-formation proposal (obscore category, record rule)', 'L58-R2')
m('UsDiscPct', '%.0f' % (100 * len(_disc) / len(_EBS)), 'same, per cent', 'L58-R2')
