#!/usr/bin/env python3
r"""r54-L generator (prefix \Al, run 5430; rules_r54 L54-0, K, W, V, C, P). ONE command (~10 min, container):
  KERNEL (L54-K)  the channel response actually used (record r2_inj.py profile), flux, peak fractions, N per limit window,
                  within-integration motion (hyd tint_r54.py products results/L/hyd/tint_*.json.gz) and the smearing factor;
  WIDTH  (L54-W)  (a) binned check of the window curves on the windows carrying >=80 % of the Band 6 effective width,
                  (b) cross-validated window choice (even/odd trials) over all fine main windows;
  VMA    (L54-V)  van Maanen's Star (record 'Wolf 28') and the scan of the 22 low-resolution-only systems;
  COARSE (L54-C)  Table 2 inputs (tab_coarse_L54.csv) and the drift grid of the low-resolution windows;
  POP    (L54-P)  q-bar > 0.5 / < 0.05 counts and their share; Eq. 3 needed for Eq. 4?
Writes results/L/{survey_numbers_round5430.tex, macros_L.json, l54.json, tab_coarse_L54.csv, width_binned_L54.csv,
width_windows_L54.csv, kernel_L54.json, vma_L54.csv}.
"""
import collections, contextlib, csv, gzip, io, json, math, os, re, runpy, statistics as st, sys
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.stats import norm, binom, chi2

R54 = '<work>/SETI/review_r54'
OUT = os.path.join(R54, 'results', 'L')
CHAIN = '<work>/SETI/r53build/i53/chain'          # read-only record (v4.53 tree)
MAC, FAIL, J = {}, [], {}


def m(k, v, meaning, source):
    assert re.fullmatch(r'Al[A-Z][A-Za-z]*', k), k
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

# ================================================================ L54-0: v4.53 reproduction (r53 machinery, unchanged)
print('[L54-0] base_r54.py (r53 machinery) ...', flush=True)
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    B = runpy.run_path(os.path.join(R54, 'code', 'L', 'base_r54.py'), run_name='base')
open(os.path.join(OUT, 'base', 'base.log'), 'w').write(buf.getvalue())
GU, C, COMB = B['GU'], B['C'], B['COMB']
ck('L54-0 base machinery checks all pass', not B['FAIL'], B['FAIL'])
ck('L54-0 fine lam6 0.5514 / P6 0.5710 exact', abs(COMB['a']['lam6'] - 0.5513515625) < 1e-9 and abs(COMB['a']['P6'] - 0.5710019291327654) < 1e-9)
ck('L54-0 combined lam 1.48 / P 0.215 / f95 0.12, 0.08 (printed precision)',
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


# ================================================================ L54-K: KERNEL
print('[L54-K] kernel', flush=True)
sys.path.insert(0, os.path.join(CHAIN, 'r40inputs', 'R2', 'code'))
import r2_inj  # noqa: E402  (record injector; profile() = the deposition actually used; asserts G(0)=0.5, G(1)=0.25 on import)
FR = np.linspace(-0.5, 0.5, 201)
S14 = rows('<work>/SETI/r51build/i51/chain/r44inputs/R44/results/L/s14/further_window_limits.csv')
NFINE = collections.Counter(int(float(w['N'])) for s in MAINSYS for w in BYS[s] if is_fine(w))
NFUR = collections.Counter((int(float(r['N'])) if r['N'] not in ('', None) else -1) for r in S14 if r['status'] == 'limit' and r['system'] in MAINSYS)
NCO = collections.Counter(int(float(CWB[k]['N'])) for k in RECW)
NS = sorted({n for n in list(NFINE) + list(NFUR) + list(NCO) if n > 0})
KER = {}
for N in NS:
    ks, base, w = r2_inj.profile('own', FR, N)
    S = w.sum(axis=0); pk = w.max(axis=0)
    _, _, wm = r2_inj.profile('own', (np.arange(2001) + 0.5) / 2001 - 0.5, N)        # midpoint grid = the uniform offset draw
    KER[N] = dict(sum_centre=float(S[100]), sum_half=float(S[0]), max_abs_sum_dev=float(np.abs(S - 1).max()), peak_centre=float(pk[100]),
                  peak_half=float(pk[0]), peak_mean_uniform=float(wm.max(axis=0).mean()), n_chan_deposited=int(ks.size))
    ck('L54-K flux conserved to 1e-3 (deposit +-7 channels), N=%d' % N, KER[N]['max_abs_sum_dev'] <= 1e-3, '%.2e' % KER[N]['max_abs_sum_dev'])
    print('   N=%d sum(centre/half) %.6f/%.6f peak centre %.4f half %.4f mean %.4f' % (N, S[100], S[0], pk[100], pk[0], KER[N]['peak_mean_uniform']))
ker_dev = max(v['max_abs_sum_dev'] for v in KER.values())
XX = np.linspace(-4, 4, 160001)
for N in NS:                         # spectral resolution: FWHM of one delivered channel's response to a tone vs offset (channel spacings)
    r = sum(r2_inj.G(-N * XX - i + (N - 1) / 2.0) for i in range(N))
    a = XX[r >= 0.5 * r.max()]
    KER[N]['fwhm_over_spacing'] = float(a.max() - a.min())
    print('   N=%d response FWHM / channel spacing %.3f' % (N, KER[N]['fwhm_over_spacing']))
J['kernel'] = dict(per_N=KER, N_fine_main=dict(NFINE), N_other_obs=dict(NFUR), N_coarse_lowonly=dict(NCO), offset_distribution='U(-1/2,1/2) channel, r2_inj.py line 284',
                   deposit='r2_inj.py profile(): w_k = sum_{i<N} G(N(k-frac) - i + (N-1)/2), k=-7..7, G = Hann lag window (NLAG 1024) transform; same G as inject_vis_v401.resp',
                   motion='tone placed at x0 + drift*dt/chanw at each retained integration centre (r2_inj.py line 240); within-integration sweep not in the injection, applied as eta_smear (smear_r15.py, 90th percentile of |drift|) in E_unit')
# N of the limit-setting window of each of the 82 systems (l_r52 NOFS logic + coarse best window)
WL = {r['key']: r for r in rows(os.path.join(CHAIN, 'r2c4', 'window_limits.csv'))}
NOFS = {}
for s in MAINSYS:
    k = SLN[s]['best_window']
    if k in WL:
        NOFS[s] = int(float(WL[k]['N']))
    else:
        eb = k.split('|')[1]; nu = float(k.split('|')[2].split()[0])
        x = [f for f in S14 if f['eb'] == eb and abs(min(float(f['nu_lo']), float(f['nu_hi'])) - nu) < 0.01]
        NOFS[s] = int(float(x[0]['N'])) if x and x[0]['N'] else -1
if NOFS.get('eps Eri') == -1:            # r52 POSTHOC rule: MOUS sibling set-up (976.6 kHz) has N = 2
    NOFS['eps Eri'] = int(float(WL['eps Eri|A002_Xe539c7_X12189|229.112260']['N']))
NCOS = {s: int(float(CWB[CBr[s]['key']]['N'])) for s in LOWONLY}
nl = collections.Counter(list(NOFS.values()) + list(NCOS.values()))
gl = [KER[n]['peak_mean_uniform'] for n in list(NOFS.values()) + list(NCOS.values()) if n in KER]
J['kernel'].update(limit_window_N_fine=dict(collections.Counter(NOFS.values())), limit_window_N_coarse=dict(collections.Counter(NCOS.values())),
                   limit_window_N_all=dict(nl), mean_peak_limit_windows=float(np.mean(gl)), median_peak_limit_windows=float(np.median(gl)))
print('   limit windows N:', dict(nl), 'mean peak fraction %.3f' % np.mean(gl))
# Fig. 10 convention (r52 blresp; r53 FIG): ideal threshold / mean peak fraction 0.47 (N=1) or 0.73 (N=2); 51 Eri (N=4) used 0.73
BLR = rows('<work>/SETI/review_r53/results/FIG/blresp_r53.csv')
rr0 = st.median(float(r['ratio_resp']) for r in BLR)
NX = {r['system']: (4 if r['system'] == '51 Eri' else int(r['N'])) for r in BLR}
rr1 = st.median(float(r['ratio_ideal']) / KER[NX[r['system']]]['peak_mean_uniform'] for r in BLR)
J['kernel']['fig10'] = dict(median_ratio_record=rr0, median_ratio_exact_N=rr1, n_stars=len(BLR),
                            note='51 Eri limit window N=4: exact mean peak %.3f vs 0.73 used' % KER[4]['peak_mean_uniform'] if 4 in KER else '')
# within-integration motion (hyd tint_r54.py, read-only; L54-K iv)
TF = json.load(gzip.open(os.path.join(OUT, 'hyd', 'tint_fine.json.gz')))['windows']
TC = json.load(gzip.open(os.path.join(OUT, 'hyd', 'tint_coarse.json.gz')))['windows']
covkeys = [w['key'] for s in MAINSYS for w in BYS[s] if is_fine(w)]
ck('every coverage fine main window has its integration sampling', all(k in TF for k in covkeys), sum(k not in TF for k in covkeys))
dx = {k: TF[k]['dx_dump'] for k in covkeys}
big = sorted([k for k in covkeys if dx[k] > 0.25], key=lambda k: -dx[k])
limkeys = {SLN[s]['best_window'] for s in MAINSYS}
cdx = [TC[k]['dx_dump'] for k in RECW if k in TC]
ck('every low-resolution-only limit window has its integration sampling', all(k in TC for k in RECW), sum(k not in TC for k in RECW))
CFGF = {}   # eta_smear of the large-sweep windows from the record config (copied numbers, hyd windows_config.json)
J['kernel']['within_integration'] = dict(
    fine_max_dx=max(dx.values()), fine_median_dx=float(np.median(list(dx.values()))), fine_n_gt_025=len(big),
    fine_gt_025=[(k, round(dx[k], 3), TF[k]['chanw'], round(TF[k]['t_int'], 2), k in limkeys) for k in big],
    coarse_max_dx=max(cdx), t_int_counts=dict(collections.Counter(round(TF[k]['t_int'], 2) for k in covkeys).most_common(6)))
nbig_lim = sum(k in limkeys for k in big)
ES = json.load(gzip.open(os.path.join(OUT, 'hyd', 'eta_smear_fine.json.gz')))
esm = min(float(ES[k]) for k in covkeys)
J['kernel']['within_integration']['eta_smear_min_coverage'] = esm
print('   within-integration sweep: fine max %.3f ch (%d windows > 0.25, %d limit-setting); coarse max %.4f' % (max(dx.values()), len(big), nbig_lim, max(cdx)))

# ================================================================ L54-W: WIDTH
print('[L54-W] width', flush=True)
src = open(os.path.join(CHAIN, 'r40inputs', 'R2', 'code', 'r2_fit.py')).read()
fsrc = src[src.index('def iso90'):src.index('def boot')]          # record curve model (iso90, nll, fit1, fit, m90), verbatim
FN = dict(np=np, norm=norm, minimize=minimize, math=math)
exec(compile(fsrc, 'r2_fit.py[iso90..m90]', 'exec'), FN)
fit = FN['fit']
REC = pd.read_csv(os.path.join(CHAIN, 'ALMA_Technosignatures_40pc', 'sensitivity', 'injection_records.csv'))
REC['fl'] = REC.f_over_ptrig / REC.ploc_over_ptrig
REC['c0'] = np.floor(REC.start_chan + 0.5).astype(int)
GR = {k: g for k, g in REC.groupby('window_row')}
WIN = {w['key']: w for s in MAINSYS for w in BYS[s]}
FINEK = [w['key'] for s in MAINSYS for w in BYS[s] if is_fine(w)]
E0 = 1e15
B6 = (211.0, 275.0)


def chan_bins(w):
    """cover main_bins() but also returning each 1 MHz bin's channel index in the window's own (trimmed) order"""
    nu, mk, pl = (np.array(x) for x in CHN[w['key']])
    o = np.argsort(nu); nus, mks, pls = nu[o], mk[o], pl[o]
    cw = abs(F(w['chan_width_Hz'])) / 1e9
    lo, hi = nus[0], nus[-1]
    cen = lo + (np.arange(int(math.ceil((hi - lo) / BIN))) + 0.5) * BIN
    j = np.clip(np.searchsorted(nus, cen), 1, nus.size - 1)
    j = np.where(np.abs(nus[j - 1] - cen) < np.abs(nus[j] - cen), j - 1, j)
    keep = (np.abs(nus[j] - cen) <= 0.5 * cw + 1e-12) & ~mks[j] & np.isfinite(pls[j]) & ~masked(cen)
    return np.floor(cen[keep] / BIN).astype(np.int64), pls[j][keep], o[j][keep]


CB_ = {k: chan_bins(w) for k, w in WIN.items()}
REC_CURVE = {k: (F(w['mu_l']), F(w['s_l']), F(w['A_l'])) for k, w in WIN.items()}


def qcurve(th, x):
    mu, s, A = th
    return A * norm.cdf((np.log(np.maximum(x, 1e-300)) - mu) / s)


def q_win(k, E, curve):
    """q per 1 MHz bin of window k; curve(k, chan_idx) -> (mu, s, A) arrays or tuple"""
    w = WIN[k]
    ids, pl, ch = CB_[k]
    x = (E / L5EB.get(w['eb'], 1.0)) / (unit(w, 'nom') * pl)
    return ids, qcurve(curve(k, ch), x)


def rec_curve(k, ch):
    return REC_CURVE[k]


def union_all(E, choose, evalc, track=False):
    """per system: (int q all bands, int q Band 6, width); per 1 MHz bin the window with the largest CHOOSE-curve q is kept and its
    EVAL-curve q is counted (choose = eval -> the record union). Other-observation windows: q of the best window's curve at the
    scaled power over the best window's bins (record rule)."""
    res, contrib = {}, collections.Counter()
    for s in MAINSYS:
        cand = []
        for w in BYS[s]:
            if is_fine(w):
                ids, qa = q_win(w['key'], E, choose)
                _, qb = (ids, qa) if evalc is choose else q_win(w['key'], E, evalc)
                cand.append((w['key'], ids, qa, qb))
        bw = best_window(s, 'nom'); ubm = ul(bw, 'nom')
        for f in [f for f in FUR if f['system'] == s]:
            Ef = E * ubm * L5EB.get(bw['eb'], 1.0) / f['ul']
            qa = float(np.mean(q_win(bw['key'], Ef, choose)[1])) if CB_[bw['key']][0].size else 0.0
            qb = qa if evalc is choose else (float(np.mean(q_win(bw['key'], Ef, evalc)[1])) if CB_[bw['key']][0].size else 0.0)
            ids, _ = GU['fur_bins'](f)
            cand.append(('FUR|' + f['eb'], ids, np.full(ids.size, qa), np.full(ids.size, qb)))
        best = {}
        for key, ids, qa, qb in cand:
            for i, a, b in zip(ids.tolist(), qa.tolist(), qb.tolist()):
                if a > best.get(i, (-1.0,))[0]:
                    best[i] = (a, b, key)
        ids = np.array(sorted(best), np.int64)
        qv = np.array([best[i][1] for i in ids]); nu = (ids + 0.5) * BIN
        in6 = (nu >= B6[0]) & (nu <= B6[1])
        res[s] = dict(I=qv.sum() * BIN, I6=qv[in6].sum() * BIN, W=ids.size * BIN)
        if track:
            for i, x in zip(ids[in6].tolist(), qv[in6].tolist()):
                contrib[best[i][2]] += x * BIN
    return res, contrib


def summarise(res, extra=None):
    I6 = [res[s]['I6'] for s in MAINSYS]; I = [res[s]['I'] for s in MAINSYS]; W = [res[s]['W'] for s in MAINSYS]
    out = dict(lam6=sum(I6) / 64.0, P6=float(np.prod([1 - x / 64.0 for x in I6])), sumI=sum(I), n95=-math.log(0.05) / sum(I),
               f95=f95([i / w for i, w in zip(I, W) if w > 0]))
    # combined with the 22 low-resolution-only systems (their own curves, unchanged)
    I6b = I6 + [LR[s]['I6'] for s in LOWONLY]; Ib = I + [LR[s]['I'] for s in LOWONLY]; Wb = W + [LR[s]['W'] for s in LOWONLY]
    out.update(lam6_all=sum(I6b) / 64.0, P6_all=float(np.prod([1 - x / 64.0 for x in I6b])), f95_all=f95([i / w for i, w in zip(Ib, Wb) if w > 0]))
    return out


RES0, CONTRIB = union_all(E0, rec_curve, rec_curve, track=True)
S0 = summarise(RES0)
ck('L54-W own union reproduces the record lam6 / P6 / sum / f95 (record per-system integrals are rounded to 1e-4 GHz in its CSV)', abs(S0['lam6'] - COMB['a']['lam6']) < 1e-5 and abs(S0['P6'] - COMB['a']['P6']) < 1e-5
   and abs(S0['sumI'] - COMB['a']['sumI']) < 1e-3 and abs(S0['f95'] - COMB['a']['f95']) < 1e-6 and abs(S0['lam6_all'] - COMB['b']['lam6']) < 1e-5,
   '%.6f %.6f %.4f %.5f %.5f' % (S0['lam6'], S0['P6'], S0['sumI'], S0['f95'], S0['lam6_all']))
tot6 = sum(CONTRIB.values())
mainc = sorted([(k, v) for k, v in CONTRIB.items() if not k.startswith('FUR|')], key=lambda kv: -kv[1])
sel, cum = [], 0.0
for k, v in mainc:
    if cum >= 0.8 * tot6:
        break
    sel.append(k); cum += v
furshare = sum(v for k, v in CONTRIB.items() if k.startswith('FUR|')) / tot6
print('   Band 6 effective width %.3f GHz; %d main windows carry %.1f %% (other observations %.1f %%)' % (tot6, len(sel), 100 * cum / tot6, 100 * furshare))
ck('selected windows reach 80 % of the Band 6 effective width', cum >= 0.8 * tot6, '%.3f' % (cum / tot6))

# gate: refit on each selected window's full injection set reproduces the record curve
FIT_FULL, gate = {}, []
for k in sel:
    g = GR[int(float(WIN[k]['i']))]
    th = fit(g.fl.values, g.rec6.values.astype(bool))
    FIT_FULL[k] = tuple(th)
    qa = float(np.mean(q_win(k, E0, rec_curve)[1])); qb = float(np.mean(q_win(k, E0, lambda kk, ch: FIT_FULL[kk])[1]))
    gate.append(abs(qa - qb))
gfrac = float(np.mean(np.array(gate) <= 0.01))
ck('L54-W gate: refit reproduces the record curve (|dq(1e15)| <= 0.01) in >= 95 % of selected windows', gfrac >= 0.95, '%.3f (max %.4f)' % (gfrac, max(gate)))
REFC = REC_CURVE if gfrac >= 0.95 else FIT_FULL     # comparison basis (L54-W gate)

# (a) binned check
BINROWS, BCURVE = [], {}
pvals = []
for k in sel:
    g = GR[int(float(WIN[k]['i']))].sort_values('start_chan')
    th0 = REFC[k] if k in REFC else FIT_FULL[k]
    qs = np.quantile(g.start_chan.values, [0, .25, .5, .75, 1.0])
    edges = qs.copy(); edges[0] = -np.inf; edges[-1] = np.inf
    bidx = np.clip(np.searchsorted(edges, g.start_chan.values, side='right') - 1, 0, 3)
    chi = 0.0; curves = []
    for b in range(4):
        gb = g[bidx == b]
        p = qcurve(th0, gb.fl.values); y = gb.rec6.values.astype(float)
        O, Ex, V = y.sum(), p.sum(), (p * (1 - p)).sum()
        z = (O - Ex) / math.sqrt(V) if V > 0 else 0.0
        chi += z * z
        thb = fit(gb.fl.values, gb.rec6.values.astype(bool))
        curves.append(tuple(thb))
        ids, pl, ch = CB_[k]
        inb = np.clip(np.searchsorted(edges, ch, side='right') - 1, 0, 3) == b
        x = (E0 / L5EB.get(WIN[k]['eb'], 1.0)) / (unit(WIN[k], 'nom') * pl[inb])
        BINROWS.append(dict(window=k, bin=b, chan_lo=float(qs[b]), chan_hi=float(qs[b + 1]), n=int(len(gb)), observed=int(O), expected=round(Ex, 2),
                            z=round(z, 3), q1e15_window=round(float(np.mean(qcurve(th0, x))) if x.size else float('nan'), 4),
                            q1e15_bin=round(float(np.mean(qcurve(thb, x))) if x.size else float('nan'), 4)))
    pv = float(chi2.sf(chi, 4)); pvals.append(pv)
    BCURVE[k] = (edges, curves)
    BINROWS[-1]['window_chi2_p'] = round(pv, 5)


def bin_curve(k, ch):
    if k not in BCURVE:
        return REC_CURVE[k]
    edges, curves = BCURVE[k]
    b = np.clip(np.searchsorted(edges, ch, side='right') - 1, 0, 3)
    mu = np.array([curves[i][0] for i in b]); s_ = np.array([curves[i][1] for i in b]); A = np.array([curves[i][2] for i in b])
    return (mu, s_, A)


RESB, _ = union_all(E0, bin_curve, bin_curve)
SB = summarise(RESB)
zs = np.array([r['z'] for r in BINROWS])
nlow = int(sum(p < 0.01 for p in pvals))
J['width_binned'] = dict(n_windows=len(sel), share_B6=cum / tot6, other_obs_share_B6=furshare, gate_frac=gfrac, gate_max=max(gate), max_abs_z=float(np.abs(zs).max()),
                         n_bins_abs_z_gt3=int((np.abs(zs) > 3).sum()), n_bins=len(zs), n_windows_p_lt_001=nlow, expected_p_lt_001=0.01 * len(sel),
                         base=S0, binned=SB, dlam6_pct=100 * (SB['lam6'] / S0['lam6'] - 1),
                         max_abs_dq_bin=float(np.nanmax(np.abs([r['q1e15_bin'] - r['q1e15_window'] for r in BINROWS]))))
with open(os.path.join(OUT, 'width_binned_L54.csv'), 'w', newline='') as fh:
    keys = list(dict.fromkeys(k for r in BINROWS for k in r))
    w_ = csv.DictWriter(fh, keys); w_.writeheader(); w_.writerows(BINROWS)
print('   (a) binned: max|z| %.2f, %d/%d windows p<0.01 (expect %.1f); lam6 %.4f -> %.4f (%.1f %%), P6 %.3f -> %.3f'
      % (np.abs(zs).max(), nlow, len(sel), 0.01 * len(sel), S0['lam6'], SB['lam6'], J['width_binned']['dlam6_pct'], S0['P6'], SB['P6']), flush=True)

# (b) cross-validated window choice (even / odd trial index within each window, record order)
CA, CBv = {}, {}
for k, w in WIN.items():
    if int(float(w['i'])) not in GR:
        CA[k] = CBv[k] = REC_CURVE[k]; continue
    g = GR[int(float(w['i']))]
    par = np.arange(len(g)) % 2 == 0
    CA[k] = tuple(fit(g.fl.values[par], g.rec6.values[par].astype(bool)))
    CBv[k] = tuple(fit(g.fl.values[~par], g.rec6.values[~par].astype(bool)))
ca = lambda k, ch: CA[k]
cb = lambda k, ch: CBv[k]
R_ab, _ = union_all(E0, ca, cb)
R_ba, _ = union_all(E0, cb, ca)
R_aa, _ = union_all(E0, ca, ca)
R_bb, _ = union_all(E0, cb, cb)
RCV = {s: {x: 0.5 * (R_ab[s][x] + R_ba[s][x]) for x in ('I', 'I6', 'W')} for s in MAINSYS}
RIN = {s: {x: 0.5 * (R_aa[s][x] + R_bb[s][x]) for x in ('I', 'I6', 'W')} for s in MAINSYS}
SCV, SIN = summarise(RCV), summarise(RIN)
J['width_cv'] = dict(n_windows=len(FINEK), cv=SCV, in_sample_halves=SIN, base=S0, dlam6_pct=100 * (SCV['lam6'] / S0['lam6'] - 1),
                     optimism_pct=100 * (SIN['lam6'] / SCV['lam6'] - 1))
print('   (b) CV: lam6 %.4f (in-sample halves %.4f; record %.4f) -> %.1f %%; P6 %.3f; f95 %.3f; combined lam %.3f P %.3f f95 %.3f'
      % (SCV['lam6'], SIN['lam6'], S0['lam6'], J['width_cv']['dlam6_pct'], SCV['P6'], SCV['f95'], SCV['lam6_all'], SCV['P6_all'], SCV['f95_all']), flush=True)


def printed(S):
    return ('%.2f' % S['lam6'], '%.0f' % (100 * S['P6']), '%.0f' % (100 * S['f95']), '%.1f' % S['lam6_all'], '%.0f' % (100 * S['P6_all']), '%.0f' % (100 * S['f95_all']))


P0 = printed(S0)
mat_b = abs(J['width_binned']['dlam6_pct']) > 5 or printed(SB) != P0
mat_c = abs(J['width_cv']['dlam6_pct']) > 5 or printed(SCV) != P0
J['width_material'] = dict(binned=mat_b, cv=mat_c, printed_base=P0, printed_binned=printed(SB), printed_cv=printed(SCV))
print('   printed base %s | binned %s | cv %s | material: binned %s cv %s' % (P0, printed(SB), printed(SCV), mat_b, mat_c))
WW = []
for k in sorted(FINEK, key=lambda k: -CONTRIB.get(k, 0)):
    WW.append(dict(window=k, system=WIN[k]['system'], N=WIN[k]['N'], chan_kHz=round(abs(F(WIN[k]['chan_width_Hz'])) / 1e3, 3), n_inj=len(GR[int(float(WIN[k]['i']))]),
                   B6_contrib_GHz=round(CONTRIB.get(k, 0.0), 4), selected=int(k in sel), dx_integration=round(dx.get(k, float('nan')), 4),
                   mu_l=REC_CURVE[k][0], s_l=REC_CURVE[k][1], A_l=REC_CURVE[k][2], mu_A=CA[k][0], s_A=CA[k][1], A_A=CA[k][2], mu_B=CBv[k][0], s_B=CBv[k][1], A_B=CBv[k][2]))
with open(os.path.join(OUT, 'width_windows_L54.csv'), 'w', newline='') as fh:
    w_ = csv.DictWriter(fh, list(WW[0])); w_.writeheader(); w_.writerows(WW)

# ================================================================ L54-V: van Maanen's Star (record 'Wolf 28') and the scan
print('[L54-V] VMA', flush=True)
AM = json.load(open(os.path.join(CHAIN, 'archive_meta_v381.json')))['ebs']
CWLB = [r for r in rows(os.path.join(CHAIN, 'r43inputs', 'RAWB', 'R2', 'coarse_window_limits.csv')) if r['set'] == 'coarse']
byeb = collections.defaultdict(list)
for r in CWLB:
    if r['system'] in LOWONLY:
        byeb[(r['system'], r['eb'])].append(r)
VROWS = []
for (s, eb), ws in sorted(byeb.items()):
    a = AM.get(eb)
    sup = sorted({(round(f[0], 1), round(f[1], 1), f[2]) for f in a['freq_support']}) if a else []
    sup = [f for i, f in enumerate(sup) if not any(abs(f[0] - g[0]) < 0.05 and abs(f[1] - g[1]) < 0.05 for g in sup[:i])]
    srch = [(min(float(r['nu_lo_GHz']), float(r['nu_hi_GHz'])), max(float(r['nu_lo_GHz']), float(r['nu_hi_GHz']))) for r in ws]
    uns = [f for f in sup if not any(min(hi, f[1]) - max(lo, f[0]) > 0.5 for lo, hi in srch)]
    VROWS.append(dict(system=s, eb=eb, n_archive_windows=len(sup), n_searched=len(ws), n_unsearched=len(uns),
                      unsearched=';'.join('%.2f-%.2f GHz (%.3g MHz)' % (f[0], f[1], f[2] / 1e6) for f in uns)))
with open(os.path.join(OUT, 'vma_L54.csv'), 'w', newline='') as fh:
    w_ = csv.DictWriter(fh, list(VROWS[0])); w_.writeheader(); w_.writerows(VROWS)
gaps = [r for r in VROWS if r['n_unsearched']]
WO = 'Wolf 28'
wo_rows = [r for r in CWLB if r['system'] == WO]
ck("van Maanen's Star (Wolf 28): one searched window, premise True", len(wo_rows) == 1 and wo_rows[0]['premise'] == 'True')
wv = [r for r in VROWS if r['system'] == WO][0]
# effect if its three unextracted Band 6 windows behaved like the searched one (q as the searched window, line masks applied)
cw = wo_rows[0]
qw = LR[WO]['I6'] / LR[WO]['W6'] if LR[WO]['W6'] else 0.0
lo0, hi0 = sorted((float(cw['nu_lo_GHz']), float(cw['nu_hi_GHz'])))
UNS = []
for f in sorted({(round(f[0], 1), round(f[1], 1)) for f in AM[cw['eb']]['freq_support']}):
    if min(f[1], hi0) - max(f[0], lo0) > 0.5 or any(abs(f[0] - g[0]) < 0.15 for g in UNS):
        continue
    UNS.append(f)
extra = 0.0
for f in UNS:                     # same searched span as the extracted window (edge trim), centred; line masks applied (star frame ~ topocentric)
    c0_ = 0.5 * (f[0] + f[1]); cen = np.arange(c0_ - 0.5 * (hi0 - lo0) + 0.0005, c0_ + 0.5 * (hi0 - lo0), BIN)
    extra += (~masked(cen)).sum() * BIN * qw
I6x = [float(RAW[s_]['intq_union_B6_GHz']) for s_ in MAINSYS] + [LR[s_]['I6'] + (extra if s_ == WO else 0.0) for s_ in LOWONLY]
lam_x = sum(I6x) / 64.0; P_x = float(np.prod([1 - x / 64.0 for x in I6x]))
J['vma'] = dict(system=WO, eb=cw['eb'], window='%.3f-%.3f GHz' % (float(cw['nu_lo_GHz']), float(cw['nu_hi_GHz'])), chan_MHz=float(cw['chan_width_Hz']) / 1e6,
                ul_W=float(CLR[WO]['ul_W']), width_B6=LR[WO]['W6'], intq_B6=LR[WO]['I6'], archive_windows=wv['n_archive_windows'], unsearched=wv['unsearched'],
                est_extra_GHz=extra, unsearched_windows=UNS, est_lam6_all=lam_x, est_P6_all=P_x, gaps=[(r['system'], r['eb'], r['n_unsearched'], r['unsearched']) for r in gaps])
print('   Wolf 28: %d of %d archive windows searched; est. +%.2f GHz -> combined lam %.3f P %.3f; EBs with gaps: %s'
      % (wv['n_searched'], wv['n_archive_windows'], extra, lam_x, P_x, [(r['system'], r['n_unsearched']) for r in gaps]))
# outlier scan as pre-registered (L54-V): Band-6 width / (Band-6 windows searched x median unmasked width per window).
# NOTE (L.md): uninformative where windows of several observations overlap in frequency; the EB-by-EB archive scan above (vma_L54.csv) is the informative one.
OUTL = []
for s in LOWONLY:
    w6 = [r for r in RECW.values() if r['system'] == s and 211 <= r['nu'] <= 275]
    if not w6:
        continue
    per = []
    for r in w6:
        c = CC[r['key']]
        per.append((~np.array(c['mk'], bool)).sum() * c['chanw'] / 1e9)
    ratio = LR[s]['W6'] / (len(w6) * float(np.median(per))) if per else float('nan')
    OUTL.append((s, len(w6), round(LR[s]['W6'], 3), round(float(np.median(per)), 3), round(ratio, 3)))
J['vma']['width_ratio_scan'] = OUTL
print('   width-ratio scan (system, B6 windows, B6 width, median window width, ratio):', [o for o in OUTL if o[4] < 0.5])

# ================================================================ L54-C: Table 2 inputs (coarse-only systems)
print('[L54-C] coarse inputs', flush=True)
CWLA = {r['key']: r for r in rows(os.path.join(CHAIN, 'r43inputs', 'RAWB', 'R2', 'coarse_window_limits.csv'))}
SWC = {}
for r in rows(os.path.join(CHAIN, 'ALMA_Technosignatures_40pc', 'catalogues', 'spectral_windows.csv')):
    SWC[(r['eb'], round(min(F(r['nu_lo_GHz']), F(r['nu_hi_GHz'])), 2))] = r
TABC = []
for s in sorted(LOWONLY, key=lambda s: float(CLR[s]['ul_W'])):
    rb = CBr[s]; k = rb['key']; cw_ = CWLA[k]
    sw = SWC.get((cw_['eb'], round(min(F(cw_['nu_lo_GHz']), F(cw_['nu_hi_GHz'])), 2)), {})
    eu = F(cw_['e_unit_W']); m6 = F(cw_['m6']); c6 = F(cw_['c6'])
    ulr = eu * m6 * c6                       # record ul6_W (decorrelation estimate inside E_unit)
    etr = 4 * math.pi * (F(sw.get('dist_pc')) * 3.0856775814913673e16) ** 2 * 5 * F(sw.get('rms_mJy')) * 1e-29 * abs(F(cw_['chan_width_Hz']))   # Eq. (2) E_trig
    TABC.append(dict(system=s, eb=cw_['eb'], band=cw_['band'], array=cw_['array'], nu_GHz=round(rb['nu'], 3), chan_MHz=rb['chan_MHz'], N=cw_['N'],
                     d_pc=sw.get('dist_pc', ''), sigma_mJy=sw.get('rms_mJy', ''), on_source_min=round(F(sw.get('on_source_s')) / 60, 1) if sw else '',
                     A_beam=sw.get('pb_atten', ''), E_unit_W='%.4g' % eu, m6=round(m6, 3), c_vis=round(c6, 3), coherence=round(rb['C'], 3), coh_class=rb['cls'],
                     ul_record_W='%.4g' % F(cw_['ul6_W']), ul_table_W='%.4g' % F(CLR[s]['ul_W']), ul_union_W='%.4g' % rb['ul'], overlay_factor=round(rb['ul'] * rb['C'] / F(cw_['ul6_nodecor_W']), 4),
                     E_trig_W='%.4g' % etr, m_w=round(m6 * c6, 3), K=round(rb['ul'] * F(sw.get('pb_atten') or 'nan') * rb['C'] / (etr * m6 * c6), 3),
                     dx_integration=round(TC[k]['dx_dump'], 4) if k in TC else '', n_shift_paths=TC[k]['n_distinct_shift_paths'] if k in TC else '',
                     max_shift_ch=TC[k]['max_abs_shift'] if k in TC else '', B6_width_GHz=round(LR[s]['W6'], 3), B6_intq_GHz=round(LR[s]['I6'], 3)))
    ck('C gate %s: record product reproduces ul6_W' % s, abs(ulr / F(cw_['ul6_W']) - 1) < 0.01, '%.4g vs %.4g' % (ulr, F(cw_['ul6_W'])))
    ck('C gate %s: K m_w E_trig / (A C) reproduces the Table 2 limit within 1 %%' % s, abs(TABC[-1]['K'] * TABC[-1]['m_w'] * etr / (F(sw.get('pb_atten')) * rb['C']) / F(CLR[s]['ul_W']) - 1) < 0.01,
       '%.4g vs %.4g' % (rb['ul'], F(CLR[s]['ul_W'])))
with open(os.path.join(OUT, 'tab_coarse_L54.csv'), 'w', newline='') as fh:
    w_ = csv.DictWriter(fh, list(TABC[0])); w_.writeheader(); w_.writerows(TABC)
cwin = [TC[k] for k in RECW if k in TC]
J['coarse'] = dict(n_windows=len(cwin), max_abs_shift=collections.Counter(v['max_abs_shift'] for v in cwin), n_zero_shift=sum(v['max_abs_shift'] == 0 for v in cwin),
                   n_one_shift=sum(v['max_abs_shift'] == 1 for v in cwin), max_dmax_span_over_chan=max(v['dmax'] * v['span'] / v['chanw'] for v in cwin),
                   median_dmax_span_over_chan=float(np.median([v['dmax'] * v['span'] / v['chanw'] for v in cwin])))
print('   coarse windows: largest |shift| over the drift grid', dict(J['coarse']['max_abs_shift']), 'max drift*span/chan %.3f' % J['coarse']['max_dmax_span_over_chan'])

# ================================================================ L54-P: population wording facts
print('[L54-P] population', flush=True)
qf = {s: RES0[s]['I'] / RES0[s]['W'] for s in MAINSYS if RES0[s]['W'] > 0}
qc = dict(qf); qc.update({s: LR[s]['I'] / LR[s]['W'] for s in LOWONLY if LR[s]['W'] > 0})


def popfacts(q):
    v = np.array(list(q.values()))
    hi, lo = v > 0.5, v < 0.05
    f = f95(list(v))
    lsh = float(np.sum(-np.log1p(-f * v[hi])) / -math.log(0.05)) if np.isfinite(f) else float('nan')
    return dict(n=len(v), n_hi=int(hi.sum()), n_lo=int(lo.sum()), share_hi=float(v[hi].sum() / v.sum()), f95=f, f95_hi_only=f95(list(v[hi])),
                logshare_hi_at_f95=lsh)


J['pop'] = dict(fine=popfacts(qf), combined=popfacts(qc), eq3_needed_for_eq4=False,
                note='Eq. 4 (occ_r43.f95) solves prod(1 - f q_i) = 0.05 over the per-system mean q_i = int q / width; the per-GHz n95 (Eq. 3) does not enter')
print('   fine', J['pop']['fine']); print('   combined', J['pop']['combined'])

print('[LOOP1] fact checks', flush=True)
# (1) K decomposition: K = UL A C / (E_trig m_w) = (E_unit eta_decor / E_trig) x A x R, R = record re-read / mirror factor (overlay)
KD = []
for r in TABC:
    KD.append(dict(system=r['system'], K=r['K'], overlay_R=r['overlay_factor'], K_without_R=round(r['K'] / r['overlay_factor'], 3)))
# (2) window counts: low-resolution windows of the observations compared with blank sky, by group (record config B via tint_coarse)
MS = set(MAINSYS)
grp = collections.Counter()
for k, v in TC.items():
    grp['low22' if v['system'] in LOWONLY else ('fine60' if v['system'] in MS else 'other:' + v['system'])] += 1
n_g272b = sum(1 for k in TC if TC[k]['system'] == 'G 272-61A' and '|G 272-61B|' in '|' + k.replace('|', '|'))
lim_keys_low = len(RECW)
J['loop1'] = dict(K=KD, coarse_groups=dict(grp), coarse_limit_windows_low22=lim_keys_low,
                  coarse_note='1,256 = %d windows of the 22 low-resolution-only systems + %d low-resolution windows of the 60 fine-channel systems (no injections, no limits, not compared); %d of the 22-system windows set limits and are compared (the other 4 are G 272-61B read at its companion position, response < 0.5)' % (grp['low22'], grp['fine60'], lim_keys_low))
ck('LOOP1 1,256 = 22-system + 60-system low-resolution windows', grp['low22'] + grp['fine60'] == 1256, dict(grp))
# (3) bright stars: Eq. (2) inputs from the record (hyd bright_inputs_r54.json: windows_config_t5 + coarse_window_limits + product result.json)
BI = json.load(open(os.path.join(OUT, 'hyd', 'bright_inputs_r54.json')))
BROWS = []
for k, b in BI.items():
    st_ = b['star']; cb_ = CBr.get(st_)
    ulb = cb_['ul'] if cb_ else float(CLR[st_]['ul_W']) if st_ in CLR else float('nan')
    Cb = cb_['C'] if cb_ else float('nan')
    mw = b['m6'] * b['c6']
    etb = 4 * math.pi * (b['d'] * 3.0856775814913673e16) ** 2 * 5 * b['rms'] * 1e-29 * b['chanw']   # Eq. (2) E_trig from the printed inputs (loop 3:
    Kb = ulb * b['A'] * Cb / (etb * mw)                                                         # product EIRP_min is 2.5 % higher -> not used)
    BROWS.append(dict(star=st_, band=b['band'], array=b['array'], d_pc=round(b['d'], 2), chan_kHz=b['chanw'] / 1e3, N=b['N'], sigma_mJy=round(b['rms'], 3),
                      on_source_min=round(b['ton'] / 60, 1), E_trig_W='%.4g' % etb, E_trig_product_W='%.4g' % b['eirpmin'], m_w=round(mw, 2), K=round(Kb, 3), A=round(b['A'], 3),
                      C=round(Cb, 3), coh_class=cb_['cls'] if cb_ else '', UL_W='%.3g' % ulb, best_key=k))
with open(os.path.join(OUT, 'tab_bright_L54.csv'), 'w', newline='') as fh:
    w_ = csv.DictWriter(fh, list(BROWS[0])); w_.writeheader(); w_.writerows(BROWS)
for r in BROWS:
    ck('LOOP1 bright %s: K m_w E_trig/(A C) = UL' % r['star'], abs(r['K'] * r['m_w'] * float(r['E_trig_W']) / (r['A'] * r['C']) / float(r['UL_W']) - 1) < 0.01)
print('   bright rows:', [(r['star'], r['d_pc'], r['sigma_mJy'], r['m_w'], r['K'], r['A'], r['C'], r['UL_W']) for r in BROWS])
# (4) boundary of the q > 1/2 count
qall = dict(qc)
near = sorted([(s_, round(v, 4)) for s_, v in qall.items() if 0.495 <= v < 0.505])
J['loop1'].update(q_near_half=near, n_gt_half=sum(v > 0.5 for v in qall.values()), n_ge_half_printed=sum(round(v, 2) >= 0.5 for v in qall.values()),
                  n_fine_gt_half=sum(v > 0.5 for v in qf.values()), n_fine_ge_half_printed=sum(round(v, 2) >= 0.5 for v in qf.values()))
print('   q near 1/2:', near, 'count >0.5', J['loop1']['n_gt_half'], 'printed >=0.50', J['loop1']['n_ge_half_printed'])
# ================================================================ macros
K1, K2 = KER[1], KER[2]
m('AlKerSumDevPct', '%.2f' % (100 * ker_dev), 'largest departure of the deposited flux from the total over all offsets and N (per cent; deposit spans +-7 channels)', 'kernel_L54.json')
m('AlPeakCentreOne', '%.2f' % K1['peak_centre'], 'share of a tone in its peak channel at a channel centre, no online averaging (N=1)', 'r2_inj.profile')
m('AlPeakHalfOne', '%.2f' % K1['peak_half'], 'same, tone halfway between two channels, N=1', 'r2_inj.profile')
m('AlPeakMeanOne', '%.2f' % K1['peak_mean_uniform'], 'mean over a uniform channel offset, N=1', 'r2_inj.profile')
m('AlPeakCentreTwo', '%.2f' % K2['peak_centre'], 'peak share at channel centre, two channels averaged online (N=2)', 'r2_inj.profile')
m('AlPeakHalfTwo', '%.2f' % K2['peak_half'], 'peak share halfway, N=2', 'r2_inj.profile')
m('AlPeakMeanTwo', '%.2f' % K2['peak_mean_uniform'], 'mean peak share, N=2', 'r2_inj.profile')
if 4 in KER:
    m('AlPeakMeanFour', '%.2f' % KER[4]['peak_mean_uniform'], 'mean peak share, N=4 (51 Eri limit window)', 'r2_inj.profile')
m('AlResOne', '%.1f' % K1['fwhm_over_spacing'], 'spectral resolution (FWHM of a channel response) in channel spacings, N=1 (archive lists 2.0)', 'r2_inj.G')
m('AlResTwo', '%.2f' % K2['fwhm_over_spacing'], 'same, N=2 (archive lists 1.16 for averaged windows)', 'r2_inj.G')
m('AlLimNOne', nl.get(1, 0), 'limit-setting windows (82 systems) without online channel averaging', 'window N')
m('AlLimNTwo', nl.get(2, 0), 'limit-setting windows with two channels averaged online', 'window N')
m('AlLimNFour', nl.get(4, 0), 'limit-setting windows with four channels averaged', 'window N')
m('AlLimPeakMean', '%.2f' % np.mean(gl), 'mean peak share over the 82 limit-setting windows', 'kernel_L54.json')
m('AlBlRatioExactN', sci(rr1), 'median ratio of our threshold power (with the peak share of each limit window, exact N) to the lowest BL threshold', 'blresp_r53 + kernel')
m('AlBlRatioRecord', sci(rr0), 'the same as plotted in Fig. 10 of v4.53 (0.47/0.73; 51 Eri 0.73)', 'blresp_r53.csv')
m('AlSweepMaxCh', '%.2f' % max(dx.values()), 'largest change of a carrier at the largest drift within one integration, in channels (fine windows in the coverage)', 'tint_fine.json.gz')
m('AlSmearLossPct', '%.1f' % (100 * (1 - esm)), 'largest loss of peak from the within-integration sweep in any coverage window (per cent; applied as eta_smear)', 'eta_smear_fine.json.gz')
m('AlSweepNBig', len(big), 'fine coverage windows where that change exceeds a quarter channel', 'tint_fine.json.gz')
m('AlSweepNBigLim', nbig_lim, 'of those, windows that set a system limit', 'tint_fine.json.gz')
m('AlSweepMedCh', '%.2f' % float(np.median(list(dx.values()))), 'median of that change (channels)', 'tint_fine.json.gz')
m('AlTintShort', '%.0f' % min(TF[k]['t_int'] for k in covkeys), 'shortest integration (s), fine coverage windows', 'tint_fine.json.gz')
m('AlTintLong', '%.0f' % max(TF[k]['t_int'] for k in covkeys), 'longest integration (s)', 'tint_fine.json.gz')
m('AlCovShareSelPct', '%.0f' % (100 * cum / tot6), 'share of the Band 6 effective width carried by the checked windows (per cent)', 'width (a)')
m('AlCovNSel', len(sel), 'fine windows checked in frequency bins', 'width (a)')
m('AlCovBinMaxZ', '%.1f' % float(np.abs(zs).max()), 'largest standardised departure of any frequency quarter from its window curve', 'width (a)')
m('AlCovLamBinned', '%.2f' % SB['lam6'], 'Band 6 expected detections with curves per frequency quarter (checked windows)', 'width (a)')
m('AlCovLamCV', '%.2f' % SCV['lam6'], 'Band 6 expected detections with the window chosen on half the injections and evaluated on the other half', 'width (b)')
m('AlCovNoneCVPct', '%.0f' % (100 * SCV['P6']), 'chance of none, cross-validated (per cent)', 'width (b)')
m('AlCovLamAllCV', '%.1f' % SCV['lam6_all'], 'combined expected detections, cross-validated', 'width (b)')
m('AlCovNoneAllCVPct', '%.0f' % (100 * SCV['P6_all']), 'combined chance of none, cross-validated (per cent)', 'width (b)')
m('AlCovLamCVChgPct', '%.0f' % abs(J['width_cv']['dlam6_pct']), 'size of the change of the Band 6 expectation under cross-validation (per cent)', 'width (b)')
m('AlVmaNArchive', WORD[wv['n_archive_windows']], "low-resolution windows in van Maanen's Star's observation", 'archive_meta_v381')
m('AlVmaNSearched', WORD[wv['n_searched']], 'of which extracted and searched', 'coarse_window_limits')
m('AlVmaWidth', '%.2f' % LR[WO]['W6'], "van Maanen's Star Band 6 width searched (GHz)", 'cover_lowres_systems')
m('AlVmaLamEst', '%.1f' % lam_x, 'combined expectation if its three windows had been searched with the same depth (estimate)', 'vma')
m('AlVmaNoneEstPct', '%.0f' % (100 * P_x), 'chance of none in that case (per cent, estimate)', 'vma')
m('AlCoarseMaxShift', '%d' % max(v['max_abs_shift'] for v in cwin), 'largest channel shift any drift trial applies in a low-resolution window', 'tint_coarse.json.gz')
m('AlCoarseNZeroShift', sum(v['max_abs_shift'] == 0 for v in cwin), 'low-resolution windows where every drift trial reduces to zero drift', 'tint_coarse.json.gz')
m('AlCoarseNWin', len(cwin), 'low-resolution windows of the 22 systems', 'tint_coarse.json.gz')
for tag, d in (('Fine', J['pop']['fine']), ('All', J['pop']['combined'])):
    m('AlPop%sNHi' % tag, d['n_hi'], 'systems with mean recovery above 0.5 at 1e15 W (%s)' % tag, 'pop')
    m('AlPop%sNLo' % tag, d['n_lo'], 'systems with mean recovery below 0.05 at 1e15 W (%s)' % tag, 'pop')
    m('AlPop%sShareHiPct' % tag, '%.0f' % (100 * d['share_hi']), 'their share of the summed recovery (per cent, %s)' % tag, 'pop')
    m('AlPop%sFHiOnlyPct' % tag, '%.0f' % (100 * d['f95_hi_only']), 'f95 from those systems alone (per cent, %s)' % tag, 'pop')
    m('AlPop%sN' % tag, d['n'], 'systems (%s)' % tag, 'pop')
m('AlGamLepQ', '%.3f' % qc['gam Lep'], 'gamma Lep mean recovery at 1e15 W, three decimals (prints 0.50 in Table 6)', 'LOOP1')
m('AlCoarseWinLowOnly', grp['low22'], 'low-resolution windows of the 22 low-resolution-only systems', 'LOOP1')
m('AlCoarseWinFineSys', grp['fine60'], 'low-resolution windows of the 60 fine-channel systems (no limits, not compared)', 'LOOP1')
m('AlKBarnard', '%.2f' % [r['K'] for r in TABC if r['system'] == 'NAME Barnards star'][0], "K for Barnard's Star (re-read spectrum quieter than the catalogue noise)", 'tab_coarse')
_BL = {r['row']: r for r in rows(os.path.join(CHAIN, 'ALMA_Technosignatures_40pc', 'catalogues', 'block_ledger.csv'))}
m('AlFurLaterN', sum(int(_BL[x]['blocks']) for x in ('3.1.1', '3.1.2', '3.1.3')) + 3, 'row-2 EBs not kept back, found by later archive queries (block_ledger 3.1.1-3.1.3 + 3 refresh blocks, HeRefNBlk)', 'block_ledger.csv')
# Table 3 caption counts (loop 3): r52 N52-CTL2 record outputs (stated line test: zero-drift T0 >= 5 on a line) + record Table 1 macro
_CG = json.load(gzip.open('<work>/SETI/review_r52/results/N/ctl_out_n52.json.gz'))
_hit = {x['key'] for x in _CG if x.get('T0max_line') is not None and float(x['T0max_line']) >= 5.0}
_cin = json.load(open('<work>/SETI/review_r52/code/N/gas/ctl_in.json'))['windows']
_oos = int(re.search(r'\\newcommand\{\\OosNFine\}\{(\d+)\}', open(os.path.join(CHAIN, 'numbers', 'survey_numbers_round191.tex')).read()).group(1))
_ncomp = sum(1 for w in _cin if w['set'] == 'comparison')
m('AlCtlOtherLine', sum(1 for k in _hit if k.startswith('other')), 'other-observation windows left out of Table 3 by the line test', 'r52 ctl_out_n52.json.gz')
m('AlCtlCompLine', sum(1 for k in _hit if k.startswith('comp')), 'comparison-star fine windows left out of Table 3 by the line test', 'r52 ctl_out_n52.json.gz')
m('AlCtlCompNoSearch', _oos - _ncomp, 'comparison-star fine windows of Table 1 with no stored search (Table 1 OosNFine - windows with a search product)', 'record OosNFine + r52 gas/ctl_in.json')
m('AlKapBSixWidth', '%.2f' % LR['HD 33793']['I6'], "Kapteyn's Star (HD 33793) Band 6 effective width at 1e15 W, record extraction (GHz; Table 2)", 'C54-12 coarse_chan_rawa_r54')
m('AlCovExpSixAll', '%.2f' % COMB['b']['lam6'], 'combined (82 systems) expected Band 6 detections at 1e15 W, record coarse extraction', 'C54-12')
m('AlCovNonePctAll', '%.0f' % (100 * COMB['b']['P6']), 'combined chance of none (per cent)', 'C54-12')
m('AlFNinetyFiveAll', '%.0f' % (100 * COMB['b']['f95']), 'combined f95 (per cent)', 'C54-12')
m('AlLowOnlyBSixInt', '%.1f' % COMB['b']['lowonly_sumI6'], 'summed Band 6 effective width of the 22 low-resolution-only systems (GHz)', 'C54-12')

json.dump(J, open(os.path.join(OUT, 'l54.json'), 'w'), indent=1, default=lambda x: x if not isinstance(x, (np.integer, np.floating)) else x.item())
json.dump(J['kernel'], open(os.path.join(OUT, 'kernel_L54.json'), 'w'), indent=1, default=float)
with open(os.path.join(OUT, 'survey_numbers_round5430.tex'), 'w') as fh:
    fh.write('%% GENERATED by review_r54/code/L/l_r54.py (run 5430) -- do not hand-edit\n')
    for k, d in MAC.items():
        fh.write('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%% %s\n' % (k, k, d['value'], d['meaning'][:150]))
json.dump(MAC, open(os.path.join(OUT, 'macros_L.json'), 'w'), indent=1)
print('%d macros; checks failed: %s' % (len(MAC), FAIL or 'none'))
for k, d in MAC.items():
    print('  \\%s = %s' % (k, d['value']))
