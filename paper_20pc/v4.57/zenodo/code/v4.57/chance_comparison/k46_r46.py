# Macros \Kn (the m() wrapper maps any 'Rn' name to 'Kn'; new names are written as Kn directly).
import collections as _col
import csv as _csv
import json as _json
import math as _math
import os as _os

import numpy as _np
from scipy.special import gammainc as _gi
from scipy.stats import binom as _binom

K46 = _col.OrderedDict()
LABL = {'pre': 'original', 'full': 'expanded'}
_NS = NSURV
_BONE = 1.0 - 0.05 ** (1.0 / _NS)


def _thou(n):
    return '{:,}'.format(int(n)).replace(',', '\\,')


# ---------------------------------------------------------------- N46-1 / N46-2 tail of the T >= 5.5 count, both lists
LV = KIN['lad']['adopted_level']
for mk, LL in (('pre', 'Short'), ('full', 'Full')):
    r = lad[(5.5, LABL[mk], 'both')]
    obs = int(r['obs'])
    o = LV[mk]
    kk = min(obs, 15)
    K = int(o['ge']['5.50'][kk]); N = int(o['ntrial'])
    D = int(o['idx_any']['5.50'][kk]); MS = float(o['idx_maxshare']['5.50'][kk])
    frac = K / float(N)
    keff = frac * _NS
    bound_only = (D < 5) or (keff < 1)
    lo_, hi_ = wilson(frac, _NS)
    txt = ('$<$%.2f' % _BONE) if bound_only else '%s (%s--%s)' % (pfm(frac), pfm(lo_), pfm(hi_))
    K46['tail_' + mk] = dict(obs=obs, exp=r['exp_lobo'], p=r['p_lobo'], K=K, N=N, distinct=D, maxshare=MS, frac=frac, keff=keff,
                             bound_only=bound_only, bound=_BONE, wilson=[lo_, hi_])
    m('KnTail%sObs' % LL, '%d' % obs, 'peaks found by a drift search: features with T >= 5.5 away from the %s list (largest per window)' % LL.lower())
    m('KnTail%sExp' % LL, '%.1f' % r['exp_lobo'], '... expected from noise (adopted estimate, threshold-level line shares)')
    m('KnTail%sP' % LL, pfm(r['p_lobo']), '... analytic P = Poisson tail averaged over the EB-resampled expectation (headline; post hoc)')
    m('KnTail%sK' % LL, _thou(K), '... noise-only survey trials (512 positions x 20 line draws) with at least as many')
    m('KnTail%sN' % LL, _thou(N), '... trials in all')
    m('KnTail%sDistinct' % LL, '%d' % D, '... distinct off-star position indices behind those trials')
    m('KnTail%sMaxShare' % LL, '%.2f' % MS, '... largest share of the 20 line draws of one position index reaching the count')
    m('KnTail%sFrac' % LL, pfm(frac) if K else '0', '... fraction of trials (same tail as the analytic P, measured a second way)')
    m('KnTail%sFracText' % LL, txt, '... as quoted: one-sided 95 %% bound with ~%d independent surveys, or Wilson interval' % round(_NS))
    print('    N46-1 (%s): T>=5.5 %d vs %.2f P %.4f; surveys >= %d in %d of %d (%.5f) from %d distinct position indices (max share %.2f); '
          'k_eff %.2f -> %s' % (mk, obs, r['exp_lobo'], r['p_lobo'], obs, K, N, frac, D, MS, keff, txt))
m('KnSurvBound', '%.2f' % _BONE, 'one-sided 95 % upper bound for a fraction never resolved in ~N_s independent surveys: 1 - 0.05^(1/N_s)')
m('KnNsurv', '%.0f' % _NS, 'effective number of independent noise-only surveys (median independent positions of a 7 m window)')
# the T >= 5.5 group: which features, inside/outside the full list (from the per-feature rows behind the count)
G = {}
for c in KIN['cands']:
    if c['T'] >= 5.5 - 1e-9:
        w = win_of(c['eb'], c['f_topo'])
        k_ = (c['eb'], w['lo']) if w else (c['eb'], round(c['f_topo'], 2))
        if k_ not in G or c['T'] > G[k_]['T']:
            G[k_] = c
GR = sorted(G.values(), key=lambda c: -c['T'])
nin = [c['star'] for c in GR if not c.get('out_full', True)]
ck('N46-2a the T >= 5.5 group (per-window largest away from the short list) has the ladder count',
   len(GR) == K46['tail_pre']['obs'], '%d vs %d' % (len(GR), K46['tail_pre']['obs']))
ck('N46-2b the group outside the full list has the full-list ladder count', len(GR) - len(nin) == K46['tail_full']['obs'],
   '%d - %d vs %d' % (len(GR), len(nin), K46['tail_full']['obs']))
m('KnTailInFull', ', '.join(nin) if nin else 'none', 'T >= 5.5 features (short-list count) that lie inside the full line list')
m('KnTailInFullN', '%d' % len(nin), '... their number')
K46['tail_group'] = [dict(star=c['star'], eb=c['eb'], T=c['T'], f_topo=c['f_topo'], out_full=c.get('out_full')) for c in GR]
print('    N46-2 T>=5.5 group: %s' % '; '.join('%s %.2f %s' % (c['star'][:14], c['T'], 'out' if c.get('out_full') else 'IN full') for c in GR))
# T >= 5 with the full list (expectation and P on the same basis: main reading, full list)
for mk, LL in (('full', 'Full'),):
    r = n2[mk]
    print('    N46-2 T>=5 full list: %d vs %.2f (%.2f-%.2f) P %.3f' % (r['obs'], r['exp_pt'], r['exp_lo'], r['exp_hi'], r['p_pt']))

# ---------------------------------------------------------------- N46-3 U1: the noise estimate, decided by the data
g = _np.random.default_rng(4631)
SIM = {}
for a in ARR:
    X = _np.asarray(KIN['nsim'][a]['A5'], float)
    n = X.shape[0]

    def _rat(Y):
        rc = Y[..., 0].sum(-1) / Y[..., 5].sum(-1)
        rl = Y[..., 1].sum(-1) / Y[..., 5].sum(-1)
        rs = Y[..., 2].sum(-1) / Y[..., 6].sum(-1)
        return rc / rs, rl / rs
    pa, pl = _rat(X)
    pk = g.integers(0, n, (4000, n))
    ba, bl = _rat(X[pk])
    SIM[a] = dict(n=n, all=float(pa), ad=float(pl), all_d=ba, ad_d=bl,
                  all_ci=[float(_np.percentile(ba, 2.5)), float(_np.percentile(ba, 97.5))],
                  ad_ci=[float(_np.percentile(bl, 2.5)), float(_np.percentile(bl, 97.5))],
                  ratio=float(pl / pa), ratio_ci=[float(_np.percentile(bl / ba, 2.5)), float(_np.percentile(bl / ba, 97.5))])
    ck('N46-3a (%s) the joint bootstrap reproduces the r45 null-simulation point ratios' % a,
       abs(pa - KIN['nsim'][a]['5.00']['R_record']['point']) < 1e-9 and abs(pl - KIN['nsim'][a]['5.00']['R_lobo']['point']) < 1e-9,
       '%.4f %.4f' % (pa, pl))
E_all = {a: lad[(5.0, 'original', a)]['exp_rec'] for a in ARR}
E_ad = {a: lad[(5.0, 'original', a)]['exp_lobo'] for a in ARR}
RHO_ = {a: (KIN['rho']['%s|point' % a], KIN['rho']['%s|lo' % a], KIN['rho']['%s|hi' % a]) for a in ARR}
g2 = _np.random.default_rng(4632)
NMC = 20000
A_ = _np.zeros(NMC); B_ = _np.zeros(NMC)
for a in ARR:
    i_ = g2.integers(0, 4000, NMC)
    rp, rlo, rhi = RHO_[a]
    sl = _math.log(rhi / rlo) / 3.92 if rhi > rlo > 0 else 0.0
    rr = _np.exp(g2.normal(0.0, sl, NMC))                   # rho*/rho
    A_ += E_all[a] / SIM[a]['all_d'][i_]
    B_ += E_ad[a] * rr / SIM[a]['ad_d'][i_]
D_ = A_ / B_
Dq = [float(_np.percentile(D_, q)) for q in (2.5, 50, 97.5)]
Aq = [float(_np.percentile(A_, q)) for q in (2.5, 50, 97.5)]
Bq = [float(_np.percentile(B_, q)) for q in (2.5, 50, 97.5)]
A_pt = sum(E_all[a] / SIM[a]['all'] for a in ARR)
B_pt = sum(E_ad[a] / SIM[a]['ad'] for a in ARR)
AGREE = Dq[0] <= 1.0 <= Dq[2]
# per array D (information)
Dar = {}
for a in ARR:
    i_ = g2.integers(0, 4000, NMC)
    rp, rlo, rhi = RHO_[a]
    sl = _math.log(rhi / rlo) / 3.92 if rhi > rlo > 0 else 0.0
    d_ = (SIM[a]['ad_d'][i_] / SIM[a]['all_d'][i_]) / (rp * _np.exp(g2.normal(0.0, sl, NMC)))
    Dar[a] = [float(_np.percentile(d_, q)) for q in (2.5, 50, 97.5)]
obs = OBS['pre']
lam = _np.asarray(n2['pre']['lam_pt'])
Eadp = n2['pre']['exp_pt']


def _p_at(E):
    return float(_gi(obs, lam * (E / Eadp)).mean()) if obs > 0 else 1.0


K46['u1'] = dict(rule='N46-3', E_all=E_all, E_ad=E_ad, rho=RHO_, sim={a: {k: v for k, v in SIM[a].items() if not k.endswith('_d')} for a in ARR},
                 A_point=A_pt, B_point=B_pt, A_q=Aq, B_q=Bq, D_q=Dq, D_array=Dar, agree=AGREE,
                 P_B_lo=_p_at(Bq[0]), P_B_hi=_p_at(Bq[2]), P_A=_p_at(A_pt))
print('    N46-3 U1: simulated all-positions/star 7 m %.2f (%.2f-%.2f), 12 m %.2f (%.2f-%.2f); adopted 7 m %.2f (%.2f-%.2f), 12 m %.2f (%.2f-%.2f)'
      % (SIM['7m']['all'], *SIM['7m']['all_ci'], SIM['12m']['all'], *SIM['12m']['all_ci'], SIM['7m']['ad'], *SIM['7m']['ad_ci'],
         SIM['12m']['ad'], *SIM['12m']['ad_ci']))
print('    N46-3 U1: data adopted/all 7 m %.2f (%.2f-%.2f), 12 m %.2f (%.2f-%.2f); simulated adopted/all 7 m %.2f (%.2f-%.2f), 12 m %.2f (%.2f-%.2f)'
      % (*RHO_['7m'], *RHO_['12m'], SIM['7m']['ratio'], *SIM['7m']['ratio_ci'], SIM['12m']['ratio'], *SIM['12m']['ratio_ci']))
print('    N46-3 U1: E_all %s E_ad %s -> A (all-positions corrected) %.1f (%.1f-%.1f); B (adopted corrected) %.1f (%.1f-%.1f); D = A/B %.3f (%.3f-%.3f) '
      '-> %s; per array D 7 m %s 12 m %s' % ({a: round(v, 2) for a, v in E_all.items()}, {a: round(v, 2) for a, v in E_ad.items()},
                                           A_pt, Aq[0], Aq[2], B_pt, Bq[0], Bq[2], Dq[1], Dq[0], Dq[2], 'AGREE' if AGREE else 'DISAGREE',
                                           [round(x, 3) for x in Dar['7m']], [round(x, 3) for x in Dar['12m']]))
for a in ARR:
    m('KnSimAll%s' % AN[a], '%.2f' % SIM[a]['all'], 'simulated false-alarm rate of the all-positions estimate / rate at the star (%s)' % a)
    m('KnSimAll%sLo' % AN[a], '%.2f' % SIM[a]['all_ci'][0], '... 95 % low (bootstrap over synthetic windows)')
    m('KnSimAll%sHi' % AN[a], '%.2f' % SIM[a]['all_ci'][1], '... 95 % high')
    m('KnSimUnder%s' % AN[a], '%.0f' % (100 * (1 - SIM[a]['all'])), 'per cent by which the all-positions estimate understates the false-alarm rate at the star (%s)' % a)
    m('KnSimUnder%sLo' % AN[a], '%.0f' % (100 * (1 - SIM[a]['all_ci'][1])), '... 95 % low end')
    m('KnSimUnder%sHi' % AN[a], '%.0f' % (100 * (1 - SIM[a]['all_ci'][0])), '... 95 % high end')
    m('KnSimAd%s' % AN[a], '%.2f' % SIM[a]['ad'], 'simulated validation ratio of the adopted estimate (%s)' % a)
    m('KnSimAd%sLo' % AN[a], '%.2f' % SIM[a]['ad_ci'][0], '... 95 % low')
    m('KnSimAd%sHi' % AN[a], '%.2f' % SIM[a]['ad_ci'][1], '... 95 % high')
    m('KnSimShift%s' % AN[a], '%.2f' % SIM[a]['ratio'], 'simulated adopted / all-positions false-alarm rate (%s): the shift the simulation predicts' % a)
    m('KnSimShift%sLo' % AN[a], '%.2f' % SIM[a]['ratio_ci'][0], '... 95 % low')
    m('KnSimShift%sHi' % AN[a], '%.2f' % SIM[a]['ratio_ci'][1], '... 95 % high')
    m('KnDataShift%s' % AN[a], '%.2f' % RHO_[a][0], 'measured adopted / all-positions false-alarm share in the data (%s)' % a)
    m('KnDataShift%sLo' % AN[a], '%.2f' % RHO_[a][1], '... 95 % low (EB bootstrap)')
    m('KnDataShift%sHi' % AN[a], '%.2f' % RHO_[a][2], '... 95 % high')
    m('KnSimN%s' % AN[a], '%d' % SIM[a]['n'], 'synthetic noise-only windows (%s geometry)' % a)
m('KnUoneA', f1(A_pt), 'expected count with the all-positions estimate corrected by its simulated factor')
m('KnUoneALo', f1(Aq[0]), '... 95 % low')
m('KnUoneAHi', f1(Aq[2]), '... 95 % high')
m('KnUoneB', f1(B_pt), 'expected count with the adopted estimate corrected by its simulated validation ratio')
m('KnUoneBLo', f1(Bq[0]), '... 95 % low (validation ratios and measured shift propagated)')
m('KnUoneBHi', f1(Bq[2]), '... 95 % high')
m('KnUoneD', '%.2f' % Dq[1], 'ratio of the two corrected estimates (A/B), median of the Monte Carlo')
m('KnUoneDLo', '%.2f' % Dq[0], '... 95 % low')
m('KnUoneDHi', '%.2f' % Dq[2], '... 95 % high')
m('KnUoneDecision', 'agree' if AGREE else 'disagree', 'pre-registered rule N46-3 decision')
m('KnUoneAP', pfm(_p_at(A_pt)), 'P with the corrected all-positions estimate')

# ---------------------------------------------------------------- N46-4 61 Vir and HD 23484: k of 512, independent positions
for nm, key in (('Vir', 'loud'), ('Hdtt', 'hd23484')):
    if key == 'loud':
        rr = vir
    else:
        cs = [r for r in CF if canon(r['star']).startswith('hd23484')]
        rr = max(cs, key=lambda r: r['T']) if cs else None
    if rr is None:
        continue
    m('Kn%sPosK' % nm, '%d' % rr['k'], '%s: off-star positions (of 512) whose maximum reaches its T' % rr['star'])
    m('Kn%sPosNeff' % nm, '%.0f' % rr['n_eff'], '... independent positions in its window')
    m('Kn%sPosT' % nm, '%.2f' % rr['T'], '... its T')
    K46['local_' + nm] = dict(star=rr['star'], T=rr['T'], k=rr['k'], n_eff=rr['n_eff'])
    print('    N46-4 %s T %.2f: %d of 512 positions reach it; n_eff %.0f (local tail unresolved)' % (rr['star'][:20], rr['T'], rr['k'], rr['n_eff']))

# ---------------------------------------------------------------- N46-5 tail vs continuum at the star
CM = _json.load(open(_os.environ.get('N_CONTMEAS', _os.path.join(CHAIN, 'r21inputs/contmeas_r21.json'))))
CMR = CM.get('rows') if isinstance(CM, dict) and 'rows' in CM else (CM if isinstance(CM, list) else next(v for v in CM.values() if isinstance(v, list)))
CMB = _col.defaultdict(list)
for x in CMR:
    try:
        lm = x.get('line_masked') or x.get('all_channels') or {}
        snr = float(lm['mean']) / float(lm['err']) if float(lm.get('err') or 0) > 0 else float('nan')
        CMB[x['eb']].append((min(x['flo_GHz'], x['fhi_GHz']), max(x['flo_GHz'], x['fhi_GHz']), snr))
    except Exception:
        continue


def _cont(eb, lo, hi):
    c = [s for (a, b, s) in CMB.get(eb, []) if a <= hi + 0.02 and b >= lo - 0.02 and s == s]
    if not c:
        return None
    # the stored spectral window that overlaps the comparison window most
    best = max([(min(b, hi) - max(a, lo), s) for (a, b, s) in CMB[eb] if a <= hi + 0.02 and b >= lo - 0.02 and s == s])
    return best[1]


TW = KIN['tailw']['adopted_level']
CW = {}
for r in TW:
    CW[(r['eb'], round(r['lo'], 3))] = r
ncont = nunk = 0
e_tot = {'pre': 0.0, 'full': 0.0}; e_cont = {'pre': 0.0, 'full': 0.0}
wcont = set()
for k_, r in CW.items():
    s = _cont(r['eb'], r['lo'], r['hi'])
    r['cont_snr'] = s
    if s is None:
        nunk += 1
        continue
    det = s >= 5.0
    if det:
        ncont += 1
        wcont.add(k_)
    for mk in ('pre', 'full'):
        e = r['e_%s_5.50' % mk]
        e_tot[mk] += e
        if det:
            e_cont[mk] += e
nknown = len(CW) - nunk
for mk, LL in (('pre', 'Short'), ('full', 'Full')):
    grp = [c for c in GR if (mk == 'pre' or c.get('out_full'))]
    kin_, nk = 0, 0
    for c in grp:
        w = win_of(c['eb'], c['f_topo'])
        if w is None:
            continue
        k_ = (w['eb'], round(w['lo'], 3))
        if k_ in CW and CW[k_].get('cont_snr') is not None:
            nk += 1
            kin_ += int(k_ in wcont)
    pexp = e_cont[mk] / e_tot[mk] if e_tot[mk] > 0 else float('nan')
    pw = ncont / float(nknown) if nknown else float('nan')
    P = float(_binom.sf(kin_ - 1, nk, pexp)) if nk else 1.0
    Pw = float(_binom.sf(kin_ - 1, nk, pw)) if nk else 1.0
    K46['cont_' + mk] = dict(k=kin_, n=nk, p_exp=pexp, p_win=pw, P=P, P_win=Pw, n_cont=ncont, n_known=nknown, n_unknown=nunk)
    m('KnCont%sK' % LL, '%d' % kin_, 'T >= 5.5 features (%s list) in windows with continuum detected at the star (S/N >= 5)' % LL.lower())
    m('KnCont%sN' % LL, '%d' % nk, '... of this many with a continuum measurement')
    m('KnCont%sExpPct' % LL, '%.0f' % (100 * pexp), '... per cent of the noise expectation at T >= 5.5 that lies in those windows')
    m('KnCont%sP' % LL, pfm(P), '... binomial P of at least that many there')
    print('    N46-5 (%s): %d of %d T>=5.5 features in continuum-detected windows; those windows carry %.1f %% of the noise expectation '
          '(%.1f %% of windows, %d of %d known; %d unknown) -> P %.3f (by window share %.3f)'
          % (mk, kin_, nk, 100 * pexp, 100 * pw, ncont, nknown, nunk, P, Pw))
m('KnContNWin', '%d' % ncont, 'comparison windows with continuum at the star detected at S/N >= 5')
m('KnContNKnown', '%d' % nknown, 'comparison windows with a continuum measurement at the star')
m('KnContWinPct', '%.0f' % (100.0 * ncont / nknown) if nknown else '?', 'per cent of measured windows with continuum detected')

# ---------------------------------------------------------------- N46-6 mosaics: off-star noise vs noise at the star
MF = _os.environ.get('N_MOSAIC', _os.path.join(OUT, 'mosaic_sigma_r46.csv'))
if _os.path.exists(MF):
    MR = [r for r in _csv.DictReader(open(MF))]
    def _f(x):
        try:
            return float(x)
        except Exception:
            return float('nan')
    mos = [r for r in MR if r['mosaic'] == 'True' and _f(r.get('ratio')) == _f(r.get('ratio'))]
    sng = [r for r in MR if r['mosaic'] != 'True' and _f(r.get('ratio')) == _f(r.get('ratio'))]
    nm_all = sum(1 for r in MR if r['mosaic'] == 'True')
    rm = _np.array([_f(r['ratio']) for r in mos]); rs = _np.array([_f(r['ratio']) for r in sng])
    med_m = float(_np.median(rm)) if rm.size else float('nan'); med_s = float(_np.median(rs)) if rs.size else float('nan')
    indep = (0.95 <= med_m <= 1.05) and (0.95 <= med_s <= 1.05)
    ee = [r for r in mos if r['star'] == 'eps Eri' and r['array'] == '12m']
    K46['mosaic'] = dict(n_mosaic_windows=nm_all, n_measured=len(mos), median=med_m, min=float(rm.min()) if rm.size else None,
                         max=float(rm.max()) if rm.size else None, n_single=len(sng), median_single=med_s, independent=indep,
                         eps_eri=[dict(eb=r['eb'], lo=r['lo'], ratio=_f(r['ratio']), lo95=_f(r['ratio_lo']), hi95=_f(r['ratio_hi']),
                                       n_int=r['n_int'], n_kept=r['n_kept']) for r in ee],
                         not_measured=[(r['star'], r['eb'], r['lo'], r['file'][-60:]) for r in MR if r['mosaic'] == 'True' and r not in mos])
    m('KnMosNWin', '%d' % nm_all, 'comparison windows from EBs with more than one pointing')
    m('KnMosNMeas', '%d' % len(mos), '... with a noise measurement at the star and at stored off-star samples')
    m('KnMosRatio', '%.2f' % med_m, 'median ratio of the noise at the star to the noise at off-star positions (mosaic windows)')
    m('KnMosRatioMin', '%.2f' % (rm.min() if rm.size else float('nan')), '... smallest window')
    m('KnMosRatioMax', '%.2f' % (rm.max() if rm.size else float('nan')), '... largest window')
    m('KnMosSingleRatio', '%.2f' % med_s, '... the same for single-pointing comparison windows')
    m('KnMosSingleN', '%d' % len(sng), '... number of single-pointing windows measured')
    m('KnMosIndep', 'yes' if indep else 'no', 'pre-registered rule N46-6: off-star noise independent of position (both medians within 0.95-1.05)')
    if ee:
        e0 = min(ee, key=lambda r: _f(r['lo']))
        e0 = [r for r in ee if abs(_f(r['lo']) - 229.112) < 0.01] or ee
        e0 = e0[0]
        m('KnMosEeRatio', '%.2f' % _f(e0['ratio']), 'eps Eri limit EB (six-pointing ring): noise at the star / off-star noise')
        m('KnMosEeRatioLo', '%.2f' % _f(e0['ratio_lo']), '... 95 % low (bootstrap over blocks of integrations)')
        m('KnMosEeRatioHi', '%.2f' % _f(e0['ratio_hi']), '... 95 % high')
        m('KnMosEeNint', '%d' % int(_f(e0['n_int'])), '... integrations used')
    print('    N46-6 mosaics: %d windows, %d measured: median star/off-star noise %.3f (%.3f-%.3f); single-pointing %d: %.3f -> independent: %s; '
          'eps Eri %s' % (nm_all, len(mos), med_m, rm.min() if rm.size else -1, rm.max() if rm.size else -1, len(sng), med_s, indep,
                          [(r['eb'], r['ratio'][:5], r['ratio_lo'][:5], r['ratio_hi'][:5]) for r in ee]))
else:
    print('    N46-6 mosaics: no hyd result file %s' % MF)

# ---------------------------------------------------------------- N46-7 Table 1 bracket: ONE definition (count owned by V)
# The bracket and Section 4.1 both mean: windows of the main sample whose LARGEST feature at the star reaches T = 5, whatever its
# line status (V's \ZvNCand-type count, one per window).  The per-window record rows used here carry only the counted (off-list)
# largest feature, so N does not recount it; it checks the part it can: the off-list count equals the main count.
nb_off = sum(w['obs_pre'] for w in W)
ck('N46-7 the off-short-list part of the bracket count equals the main count', nb_off == OBS['pre'], '%d vs %d' % (nb_off, OBS['pre']))
K46['bracket'] = dict(definition='windows whose largest feature at the star reaches T = 5, whatever its line status (one per window); '
                                 'count = V candidate list (ZvNCand-type); candidates = those away from the short list', off_list=nb_off)
print('    N46-7 bracket definition fixed (count from V); off-list part %d' % nb_off)

# ---------------------------------------------------------------- N46-8 inventory
nsc = sum(1 for w in W if not w['adkind'].startswith('measured'))
m('KnNScaledLeft', '%d' % nsc, 'comparison windows whose adopted noise is still the scaled per-array ratio')
m('KnNScaledLeftWord', {0: 'no', 1: 'one', 2: 'two', 3: 'three'}.get(nsc, '%d' % nsc), '... in words')
print('    N46-8 windows still scaled: %d (%s)' % (nsc, dict(_col.Counter(w['array'] for w in W if not w['adkind'].startswith('measured')))))

m('KnRangeLo', '%.0f' % B_pt, 'quoted range of the expected main count, low end: adopted estimate corrected by its validation ratios (rounded)')
m('KnRangeHi', '%.0f' % A_pt, '... high end: all-positions estimate corrected by its simulated factor (rounded)')
m('KnUoneBP', pfm(_p_at(B_pt)), 'P with the corrected adopted estimate B')
m('KnUoneBPLo', pfm(_p_at(Bq[2])), '... at the upper end of B')
m('KnUoneBPHi', pfm(_p_at(Bq[0])), '... at the lower end of B')
m('KnUoneAPLo', pfm(_p_at(Aq[2])), 'P at the upper end of A')
m('KnUoneAPHi', pfm(_p_at(Aq[0])), 'P at the lower end of A')
m('KnRawAll', f1(E_all['7m'] + E_all['12m']), 'uncorrected all-positions expectation (one bias sentence only; its P is not quoted)')
print('    N46-3b range %.0f-%.0f: B %.1f P %s, A %.1f P %s; raw all-positions %.1f' % (B_pt, A_pt, B_pt, pfm(_p_at(B_pt)), A_pt, pfm(_p_at(A_pt)),
                                                                              E_all['7m'] + E_all['12m']))

def _r55(a, nm):
    v = KIN['nsim'][a].get('5.50', {}).get(nm, {}).get('point', float('nan'))
    return v if (v == v and v > 0) else SIM[a]['all' if nm == 'R_record' else 'ad']
for mk, LL in (('pre', 'Short'), ('full', 'Full')):
    B55 = sum(lad[(5.5, LABL[mk], a)]['exp_lobo'] / _r55(a, 'R_lobo') for a in ARR)
    A55 = sum(lad[(5.5, LABL[mk], a)]['exp_rec'] / _r55(a, 'R_record') for a in ARR)
    m('KnTail%sExpB' % LL, '%.1f' % B55, 'T >= 5.5 expected (%s list), adopted estimate corrected by its simulated ratio at T >= 5.5' % LL.lower())
    m('KnTail%sExpA' % LL, '%.1f' % A55, '... all-positions estimate corrected by its simulated factor at T >= 5.5')
    print('    T>=5.5 (%s) expected corrected: B %.2f, A %.2f (ratios 7m %.2f/%.2f, 12m %.2f/%.2f)' % (mk, B55, A55, _r55('7m', 'R_lobo'),
          _r55('7m', 'R_record'), _r55('12m', 'R_lobo'), _r55('12m', 'R_record')))
m('KnScaledFactor', '%.2f' % KIN['rho']['12m|point'], 'measured 12 m scaling factor applied to the 12 m windows without stored off-star spectra')

# ---------------------------------------------------------------- N46-9 drift / Band 7 pattern of the T >= 5.5 peaks
nb7 = 0; nkn = 0
e7 = {'pre': 0.0}; et = {'pre': 0.0}
for k_, r in CW.items():
    et['pre'] += r['e_pre_5.50']
    if r['lo'] > 275.0:
        e7['pre'] += r['e_pre_5.50']
for c in GR:
    nkn += 1
    nb7 += int(c['f_topo'] > 275.0)
p7 = e7['pre'] / et['pre'] if et['pre'] else float('nan')
P7 = float(_binom.sf(nb7 - 1, nkn, p7)) if nkn else 1.0
dr = [abs(c.get('drift', float('nan'))) for c in GR]
dmin = min([d for d in dr if d == d], default=float('nan'))
LD = _os.environ.get('N_LOBO_DIR', '<work>/tmp_n46/lobo_merged')
nex = nbig = 0
import glob as _glob
for f in _glob.glob(_os.path.join(LD, '*.lobo.json')):
    try:
        o = _json.load(open(f))
    except Exception:
        continue
    for v in o['max_lobo'][1:]:
        if v[0] >= 5.5:
            nex += 1
            nbig += int(abs(v[2]) >= dmin)
pbig = nbig / float(nex) if nex else float('nan')
Pbig = float(pbig ** len([d for d in dr if d == d])) if nex else float('nan')
K46['drift_band7'] = dict(n=nkn, band7=nb7, p_band7_exp=p7, P_band7=P7, peak_absdrift=dr, dmin=dmin, offstar_ge55=nex,
                          offstar_ge55_big=nbig, share_big=pbig, P_all_big=Pbig)
m('KnBsevK', '%d' % nb7, 'T >= 5.5 peaks (short list) in Band 7 windows')
m('KnBsevN', '%d' % nkn, '... of this many')
m('KnBsevExpPct', '%.0f' % (100 * p7), '... per cent of the noise expectation at T >= 5.5 in Band 7 windows')
m('KnBsevP', pfm(P7), '... binomial P of at least that many in Band 7')
m('KnDriftMin', '%.1f' % (dmin / 1e3), 'smallest |drift| among the T >= 5.5 peaks (kHz/s)')
m('KnDriftOffPct', '%.0f' % (100 * pbig), 'per cent of off-star maxima at T >= 5.5 with at least that |drift|')
m('KnDriftOffN', _thou(nex), 'off-star maxima at T >= 5.5 (windows with per-position values)')
m('KnDriftP', pfm(Pbig), 'chance that all the peaks have so large a |drift| if drawn like the off-star maxima')
print('    N46-9 Band 7: %d of %d peaks vs %.1f %% of the expectation -> P %.3f; |drift| >= %.0f Hz/s for %d of %d off-star maxima >= 5.5 '
      '(%.1f %%) -> all %d peaks P %.3f' % (nb7, nkn, 100 * p7, P7, dmin, nbig, nex, 100 * pbig, len(dr), Pbig))

# ---------------------------------------------------------------- N46-10 windows whose off-star positions are mostly above T = 6
hi6 = []
for w in W:
    v = _np.asarray(w['vad'])
    sh = float((v >= 6.0).mean())
    if sh > 0.5:
        hi6.append(dict(star=w['star'], eb=w['eb'], lo=w['lo'], share=sh, a_pre=w['a_pre'], e_pre=w.get('e_pre')))
K46['offstar_ge6'] = hi6
m('KnHighSixN', '%d' % len(hi6), 'comparison windows in which more than half of the off-star positions reach T = 6')
print('    N46-10 windows with > 50 %% of off-star maxima >= 6: %d %s' % (len(hi6), [(h['star'][:12], h['eb'][-6:], round(h['share'], 2), round(h['a_pre'], 2)) for h in hi6]))

# ---------------------------------------------------------------- N46-11 / N46-12 (AMENDMENT N46c): matched drift test, track profiles
_DM = _os.path.join(OUT, 'drift_match_r46.json')
if _os.environ.get('N_LOBO_DIR') and _os.path.exists(_os.path.join(OUT, 'kin_r46.pkl')):   # this run's pickle (written before K)
    import subprocess as _sp
    _sp.run(['python3', _os.path.join(_os.environ.get('N_CODE', '<work>/SETI/review_r46/code/N'), 'drift_match_n46.py'),
             _os.path.join(OUT, 'kin_r46.pkl'), _os.environ['N_LOBO_DIR'], _DM], check=True,
            stdout=open(_os.path.join(OUT, 'drift_match_r46.log'), 'w'), stderr=_sp.STDOUT)
if _os.path.exists(_DM):
    dmj = _json.load(open(_DM))
    rw = [r for r in dmj['rows'] if r['has_lobo']]
    fw = [r['f_w'] for r in rw]
    m('KnMatchN', '%d' % len(rw), 'T >= 5.5 peaks whose windows have per-position off-star maxima (matched drift test)')
    m('KnMatchP', pfm(dmj['P_all']), 'matched P that all of them drift >= 1.4 kHz/s (product of per-window shares of noise maxima)')
    m('KnMatchFwLo', '%.0f' % (100 * min(fw)), 'per-window share of noise-only maxima with |drift| >= 1.4 kHz/s: smallest (per cent)')
    m('KnMatchFwHi', '%.0f' % (100 * max(fw)), '... largest (per cent)')
    m('KnMatchMissing', ', '.join(dmj['missing']) or 'none', 'peak windows without per-position off-star values')
    m('KnMatchMedFrac', '%.2f' % float(_np.median([r['maxima_frac_q'][2] for r in rw])), 'median |drift| of noise maxima as a fraction of the window drift range')
    nedge = sum(1 for r in rw if r['peak_frac_of_max'] >= 0.95)
    m('KnMatchEdgeN', '%d' % nedge, 'peaks within 5 per cent of the edge of their drift range')
    m('KnMatchEdgeShare', '%.0f' % (100 * float(_np.median([r['maxima_at_edge'] for r in rw]))), 'median per cent of noise maxima in the last drift step')
    K46['drift_matched'] = dmj
    print('    N46-11 matched: P(all %d) = %.3g; f_w %s; missing %s; peaks at range edge %d' % (len(rw), dmj['P_all'], [round(x, 2) for x in fw], dmj['missing'], nedge))
_TP = _os.path.join(OUT, 'track_profile_r46.json')
if _os.path.exists(_TP):
    tp = _json.load(open(_TP))
    ok = [r for r in tp if r.get('status') == 'reproduced']
    nrep = [r['star'] for r in tp if r.get('status') != 'reproduced']
    S1p = [r['S1'] for r in ok]; N5p = [r['N50'] for r in ok]
    S1i = [x['S1'] for r in ok for x in r['inj']]; N5i = [x['N50'] for r in ok for x in r['inj']]
    nspike = sum(1 for r in ok if r.get('spike_like')); nspur = sum(1 for r in ok if r.get('spur_like'))
    m('KnProfN', '%d' % len(ok), 'peaks whose catalogued T is reproduced from the stored per-integration spectra')
    m('KnProfNotRep', ', '.join(nrep) or 'none', 'peaks not reproduced from the stored spectra')
    m('KnProfSOneMax', '%.0f' % (100 * max(S1p)), 'largest single-integration share of T among the peaks (per cent)')
    m('KnProfSOneMed', '%.1f' % (100 * float(_np.median(S1p))), 'median single-integration share, peaks (per cent)')
    m('KnProfSOneInjMed', '%.1f' % (100 * float(_np.median(S1i))), '... injected tones of the same T in the same windows (per cent)')
    m('KnProfNfiftyLo', '%d' % min(N5p), 'fewest integrations that carry half of T, peaks: smallest')
    m('KnProfNfiftyHi', '%d' % max(N5p), '... largest')
    m('KnProfNfiftyMed', '%.0f' % float(_np.median(N5p)), '... median, peaks')
    m('KnProfNfiftyInjMed', '%.0f' % float(_np.median(N5i)), '... median, injected tones')
    m('KnProfNInj', '%d' % len(S1i), 'injected tones in all')
    m('KnProfSpike', '%d' % nspike, 'peaks spike-like by the stated rule')
    m('KnProfSpur', '%d' % nspur, 'peaks spur-like (same track at the off-star samples median T >= 3)')
    m('KnProfCtrlMax', '%.1f' % max(r['ctrl_T_median'] for r in ok), 'largest median T of the same track at the off-star samples')
    K46['track_profile'] = [{k: v for k, v in r.items() if k not in ('profile', 'inj')} for r in tp]
    print('    N46-12 profiles: %d reproduced (not: %s); S1 peaks %s vs inj median %.3f; N50 peaks %s vs inj median %.0f; spike %d spur %d'
          % (len(ok), nrep, [round(x, 3) for x in S1p], float(_np.median(S1i)), N5p, float(_np.median(N5i)), nspike, nspur))

# ---------------------------------------------------------------- Table 3 body (r46): one final procedure, adopted estimate
T3 = ['% GENERATED by k46_r46.py (v4.57 N) -- body of Table 3 (Found | Expected from noise | P); macros \\Kn',
      'Largest feature in each window, short list (adopted, corrected) & \\KnMainShortObs & \\KnUoneB\\ (\\KnUoneBLo--\\KnUoneBHi) & \\KnUoneBP \\\\',
      'Largest feature in each window, short list (all positions, corrected) & \\KnMainShortObs & \\KnUoneA\\ (\\KnUoneALo--\\KnUoneAHi) & \\KnUoneAP \\\\',
      'Largest feature in each window, full list & \\KnMainFullObs & \\KnMainFullExp & \\KnMainFullP \\\\',
      'Peaks found by a drift search ($T\\ge5.5$), short list & \\KnTailShortObs & \\KnTailShortExp & \\KnTailShortP \\\\',
      'Peaks found by a drift search ($T\\ge5.5$), full list & \\KnTailFullObs & \\KnTailFullExp & \\KnTailFullP \\\\',
      'Largest feature, HD~14055 left out & \\KnExHdShortObs & \\KnExHdShortExp & \\KnExHdShortP \\\\',
      'Strongest feature (\\KnVirStar, $T=\\KnVirT$) & 1 & -- & \\KnVirSurv \\\\',
      'Smallest $P$ of eight ways of counting (\\KnSmallP) & -- & -- & \\KnTryK/\\KnTryN \\\\']
open(_os.path.join(OUT, 'tab_chance_r46.tex'), 'w').write('\n'.join(T3) + '\n')
import re as _re
_mk = set(MAC) if 'MAC' in globals() else set(MACK) if 'MACK' in globals() else set()
_used = set(_re.findall(r'\\(Kn[A-Za-z]+)', '\n'.join(T3)))
ck('N46-T every Table 3 cell is a \\Kn macro of this run', (not _mk) or _used <= _mk, str(sorted(_used - _mk)) if _mk else 'standalone')
REC['r46_K46'] = K46
