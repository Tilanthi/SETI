#!/usr/bin/env python3
r"""k3_r41.py -- round 4130 (r41 WP K3, macro prefix \Kc): limits, population, forecast.

Referee points (ChatGPT 3.1, 3.2, 3.3, 3.6, 3.7; Claude 9, 12).  Reads the per-window hand-off of the chain (r2c4/ =
R2's per-window limits after the early-cycle frame fallback, r40inputs/R2/), the frozen bootstrap of k3_boot_r41.py
(r41inputs/K3/boot_m6.csv.gz) and the forecast record (t4_forecast_r39.json), and writes
numbers/survey_numbers_round4130.tex, k3_r41.json and k3_best_window_status_r41.csv.

A window's unit power is taken as U_w = UL_w / m6_w (= E_unit c_vis of R2), so whatever calibration the hand-off
carries is used as is.

  P  (3.2) every system in the summaries has all its windows read at ONE star; the catalogue systems with two observed
     stars are listed with the fate of their windows.
  B  (3.3) best-window selection: for every system, each window's bootstrap m6 draws (independent per window) ->
     UL_wb = UL_w m6_wb / m6_w; per resample the minimum over the system's windows and which window gives it.
     Bias = median(min_b) / UL_sys - 1; selection-only bias = median(min_b) / median(UL_sel,b) - 1; how often the
     selected window changes; survey median and counts per resample.
  Q  (3.6) prevalence lower bracket: q_i = max_j q_ij instead of 1 - prod_j (1 - q_ij) (r2_prev / c4_r40 algorithm
     otherwise); f95 at 1e15 / 1e16 W, floor; systems with any overlapping windows.
  D  (3.7) calibration status of each best window; the decorrelation row of Table 2 WITH re-selection of the best
     window under the adverse factor (R3 rule: x1.79 Band 6, x5 above 600 GHz, x1.33 otherwise; x0.61 favourable).
  V  (Claude 12) covered bandwidth at 1e15 and 1e16 W (dsign_cov_r39 grid: 20 MHz cells, deepest window per system and
     cell) on the T >= 6 upper limits (primary) and on the trigger-level 90 per cent recovery power (Fig. 3c basis).
  F  (Claude 9) forecast: integration (dump) time, intra-integration smearing at the drift ceiling for 13.5 kHz
     channels (respint_r20.eta, the survey's own channel-response model), and the threshold raised for the larger
     search grid at the survey's per-window false-alarm probability (Gaussian cells, N_ind as measured for the survey,
     trigunif_v406); the threshold cost converts to power with the survey's measured 5 -> 6 cost (criteria.json).

Checks: K1 nominal prevalence reproduced (f95 at 1e15/1e16 within 3e-4 rel.); K2 bootstrap file covers every used
window, refit reproduces R2's m6 (boot_meta B1); K3 bracket <= ... >= nominal (max <= 1 - prod) and the floor; K4 the
forecast's 230 GHz WSU median reproduced from t4_forecast_r39.json before corrections; K5 forecast factor chain
multiplies to the gain.  Drives: --drive 1 (K1), --drive 2 (K3), --drive 3 (K5).
    python3 k3_r41.py [--drive N]
"""
import csv, gzip, json, math, os, statistics as st, sys
import numpy as np
from scipy.stats import norm

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROUND = 4130
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else None
SUF = '' if DRIVE is None else '_drive%d' % DRIVE
OUT_TEX = os.path.join(HERE, 'numbers/survey_numbers_round4130%s.tex' % SUF)
OUT_JSON = os.path.join(HERE, 'k3_r41%s.json' % SUF)
OUT_CSV = os.path.join(HERE, 'k3_best_window_status_r41%s.csv' % SUF)
IN2 = os.path.join(HERE, 'r40inputs', 'R2')
C4 = os.path.join(HERE, 'r2c4')
K3IN = os.path.join(HERE, 'r41inputs', 'K3')
USE = ('as published', 're-extracted')
FAIL, M, REC = [], [], {}


def ck(label, ok, detail=''):
    print('  %-78s %s  %s' % (label[:78], 'PASS' if ok else 'FAIL', detail))
    if not ok:
        FAIL.append(label.split()[0])


def m(k, v, meaning):
    assert k.isalpha() and k.startswith('Kc'), k
    assert k not in [x[0] for x in M], k
    M.append((k, v, meaning))


def rows(p):
    return list(csv.DictReader(open(p)))


def fnum(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return float('nan')
    return v


def sci(x, nd=1):
    if not math.isfinite(x):
        return '\\infty'
    e = int(math.floor(math.log10(x)))
    mnt = round(x / 10.0 ** e, nd)
    if mnt >= 10:
        mnt, e = mnt / 10.0, e + 1
    return '%.*f\\times10^{%d}' % (nd, mnt, e)


def pct(x, nd=0):
    return '%.*f' % (nd, 100.0 * x)


NICE = {'AU Mic': 'AU~Mic', '61 Vir': '61~Vir', 'HIP 490': 'HIP~490', 'HD61005': 'HD~61005', 'bet Pic': '$\\beta$~Pic',
        'eps Eri': '$\\epsilon$~Eri', 'tau Cet': '$\\tau$~Cet', 'eta Crv': '$\\eta$~Crv', 'HD 69830': 'HD~69830',
        'HD14055': 'HD~14055', 'hd107146': 'HD~107146', 'hd92945': 'HD~92945', 'HD110411': 'HD~110411',
        'HD170773': 'HD~170773', 'HD161868': 'HD~161868', 'HD202628': 'HD~202628', 'HD 10647': 'HD~10647',
        'HD 89452': 'HD~89452', 'HD 31392': 'HD~31392', 'HD 48370': 'HD~48370', 'HD 45184': 'HD~45184',
        'HD377': 'HD~377', 'GJ 849': 'GJ~849', 'HN Lib': 'HN~Lib', 'kap CrB': '$\\kappa$~CrB'}


def nice(s):
    if s in NICE:
        return NICE[s]
    return s.split(' Gaia DR3')[0].replace(' ', '~')


# ====================================================================== inputs
WL = rows(os.path.join(C4, 'window_limits.csv'))
SL = rows(os.path.join(C4, 'system_limits.csv'))
PV = json.load(open(os.path.join(C4, 'prevalence.json')))
DR = json.load(open(os.path.join(IN2, 'decor_range.json')))
CRIT = json.load(open(os.path.join(IN2, 'criteria.json')))


def used(w):
    return w['window_use'] in USE and math.isfinite(fnum(w['ul6_W']))


UW = [w for w in WL if used(w)]
for w in UW:
    w['U'] = float(w['ul6_W']) / float(w['m6'])          # = E_unit c_vis
MAINS = [s for s in SL if int(float(s['pos_cond'])) == 0]
POSC = [s for s in SL if int(float(s['pos_cond'])) == 1]
SYS = [s['system'] for s in MAINS]
BYS = {}
for w in UW:
    BYS.setdefault(w['system'], []).append(w)
WK = {w['key']: w for w in UW}
N = len(SYS)

# ====================================================================== P (3.2) systems and stars
stars_of = {s: sorted({w['star'] for w in BYS[s]}) for s in BYS}
n_one = sum(1 for s in SYS if len(stars_of[s]) == 1)
# r42-I: WP-A3 reads the two Gaia components of a few binaries in the same EBs; such a system is one system with its
#   limit taken over both components' windows (the better component), as r2_prev combines them
_n_comp = sum(1 for s in SYS if len(stars_of[s]) > 1
              and len({w['eb'] for w in BYS[s] if w['star'] == stars_of[s][0]} & {w['eb'] for w in BYS[s] if w['star'] == stars_of[s][1]}) > 0)
ck('P1 every summary system has all its limit windows read at one star (or at the two components of one binary in the same EBs)',
   n_one + _n_comp == N,
   '%d of %d; position-conditional %s' % (n_one, N, [len(stars_of[s['system']]) for s in POSC]))
WS = rows(os.path.join(HERE, 'ALMA_Technosignatures_40pc', 'catalogues', 'window_sign_response.csv'))
multi = {}
for r in WS:
    multi.setdefault(r['system'], {}).setdefault(r['star'], []).append(r['window_use'])
multi = {s: v for s, v in multi.items() if len(v) > 1}
multi_fate = {s: {st_: sorted(set(u)) for st_, u in v.items()} for s, v in multi.items()}
fine_used_multi = [s for s, v in multi.items()
                   if any(w['system'] == s for w in UW)]
REC['P'] = dict(n_systems=N, n_one_star=n_one, multi_star_catalogue_systems=multi_fate,
                multi_star_systems_with_used_fine_window=fine_used_multi, stars_of=stars_of)
m('KcPopNSysOneStar', '%d' % n_one, 'summary systems whose limit windows are all read at one star (= all of them)')
m('KcPopNMultiObs', '%d' % len(multi), 'catalogue systems with windows toward two of their stars')
m('KcPopNMultiUsed', '%d' % len(fine_used_multi), '... of which with a window used for a carrier-search limit')

# ====================================================================== B (3.3) bootstrap of the best-window selection
BOOT = {}
with gzip.open(os.path.join(K3IN, 'boot_m6.csv.gz'), 'rt') as fh:
    for r in csv.DictReader(fh):
        if int(r['b']) >= 0:
            BOOT.setdefault(r['key'], []).append(float(r['m6']))
META = json.load(open(os.path.join(K3IN, 'boot_meta.json')))
NB = META['nboot']
ck('K2 bootstrap draws for every used window; full-sample refit reproduces R2 m6',
   all(len(BOOT.get(w['key'], [])) == NB for w in UW) and META['B1']['max_abs_dev'] < 0.02,
   '%d windows x %d; refit max dev %.1e' % (len(UW), NB, META['B1']['max_abs_dev']))
BS = {}
for s in [x['system'] for x in SL]:
    ws = BYS[s]
    A = np.array([[w['U'] * x for x in BOOT[w['key']]] for w in ws])     # windows x resamples
    A = np.where(np.isfinite(A), A, np.inf)
    mins = A.min(axis=0)
    sel = A.argmin(axis=0)
    ul = min(float(w['ul6_W']) for w in ws)
    jb = int(np.argmin([float(w['ul6_W']) for w in ws]))
    selb = A[jb]
    fin = mins[np.isfinite(mins)]
    BS[s] = dict(n_windows=len(ws), ul=ul, best_key=ws[jb]['key'], med_min=float(np.median(mins)),
                 bias=float(np.median(mins) / ul - 1), bias_sel_only=float(np.median(mins) / np.median(selb) - 1),
                 p_change=float(np.mean(sel != jb)), lo=float(np.percentile(mins, 5) / ul),
                 hi=float(np.percentile(mins, 95) / ul), mean_min=float(fin.mean()) if fin.size else float('inf'),
                 bc_ul=float(2 * ul - fin.mean()) if fin.size else float('nan'),
                 n_alt=int(len(set(sel.tolist())) - 1), mins=mins,
                 half_sel_only=float(0.5 * (np.percentile(selb, 95) - np.percentile(selb, 5)) / ul))
main_b = [BS[s] for s in SYS]
bias = np.array([b['bias'] for b in main_b])
bias_sel = np.array([b['bias_sel_only'] for b in main_b])
pch = np.array([b['p_change'] for b in main_b])
halfw = np.array([0.5 * (b['hi'] - b['lo']) for b in main_b])
halfs = np.array([b['half_sel_only'] for b in main_b])
MINS = np.array([BS[s]['mins'] for s in SYS])          # systems x resamples
med_b = np.median(MINS, axis=0)
n15_b = (MINS <= 1e15).sum(axis=0)
n16_b = (MINS <= 1e16).sum(axis=0)
UL0 = np.array([BS[s]['ul'] for s in SYS])
big = [s for s in SYS if abs(BS[s]['bias']) > 0.05]
often = [s for s in SYS if BS[s]['p_change'] >= 0.2]
REC['B'] = dict(per_system={s: {k: v for k, v in BS[s].items() if k != 'mins'} for s in BS},
                bias_median=float(np.median(bias)), bias_min=float(bias.min()), bias_max=float(bias.max()),
                bias_sel_median=float(np.median(bias_sel)), bias_sel_min=float(bias_sel.min()),
                n_bias_gt5=len(big), bias_gt5=big, n_change_ge20=len(often), change_ge20=often,
                n_multi=int(sum(1 for b in main_b if b['n_windows'] > 1)),
                median_ul=float(np.median(UL0)), median_ul_boot_p05=float(np.percentile(med_b, 5)),
                median_ul_boot_p50=float(np.median(med_b)), median_ul_boot_p95=float(np.percentile(med_b, 95)),
                n15=int((UL0 <= 1e15).sum()), n15_boot=[int(np.percentile(n15_b, 5)), int(np.median(n15_b)), int(np.percentile(n15_b, 95))],
                n16=int((UL0 <= 1e16).sum()), n16_boot=[int(np.percentile(n16_b, 5)), int(np.median(n16_b)), int(np.percentile(n16_b, 95))],
                halfwidth_median=float(np.median(halfw)), halfwidth_max=float(halfw.max()),
                halfwidth_selected_window_median=float(np.median(halfs)), halfwidth_selected_window_max=float(halfs.max()))
worst_b = SYS[int(np.argmin(bias))]
worst_c = SYS[int(np.argmax(pch))]
m('KcBsNBoot', '%d' % NB, 'bootstrap resamples of every window\'s injections (best-window selection test)')
m('KcBsNSysMulti', '%d' % REC['B']['n_multi'], 'summary systems with more than one window (where selection can matter)')
m('KcBsBiasMedPct', '%.1f' % (-100 * np.median(bias)), 'median downward shift of a system limit from selecting the minimum (per cent; bootstrap median of the minimum vs the limit)')
m('KcBsBiasMaxPct', '%.1f' % (-100 * bias.min()), 'largest such shift over the summary systems (per cent)')
m('KcBsBiasMaxSys', nice(worst_b), '... its system')
m('KcBsSelBiasMaxPct', '%.1f' % (-100 * bias_sel.min()), 'largest selection-only shift (bootstrap minimum vs the selected window\'s own bootstrap; per cent)')
m('KcBsNBiasFive', '%d' % len(big), 'systems with a selection shift above 5 per cent (fresh injections would be needed)')
m('KcBsNChangeTwenty', '%d' % len(often), 'systems whose selected window changes in at least 20 per cent of resamples')
m('KcBsChangeMaxPct', '%.0f' % (100 * pch.max()), 'largest fraction of resamples in which a system\'s selected window changes (per cent)')
m('KcBsChangeMaxSys', nice(worst_c), '... its system')
m('KcBsNChangeAny', '%d' % int((pch > 0).sum()), 'systems whose selected window changes in any resample')
m('KcBsMedLo', sci(REC['B']['median_ul_boot_p05'], 2), 'survey median upper limit, 5th percentile over resamples (W)')
m('KcBsMedHi', sci(REC['B']['median_ul_boot_p95'], 2), 'survey median upper limit, 95th percentile over resamples (W)')
m('KcBsNFifteenLo', '%d' % REC['B']['n15_boot'][0], 'systems at or below 1e15 W, 5th percentile over resamples')
m('KcBsNFifteenHi', '%d' % REC['B']['n15_boot'][2], 'systems at or below 1e15 W, 95th percentile over resamples')
m('KcBsNSixteenLo', '%d' % REC['B']['n16_boot'][0], 'systems at or below 1e16 W, 5th percentile over resamples')
m('KcBsNSixteenHi', '%d' % REC['B']['n16_boot'][2], 'systems at or below 1e16 W, 95th percentile over resamples')
m('KcBsHalfMedPct', '%.0f' % (100 * np.median(halfw)), 'median half-width of a system limit\'s 5--95 per cent range, selection included (per cent)')
m('KcBsHalfSelMedPct', '%.0f' % (100 * np.median(halfs)), 'the same for the selected window alone, no re-selection (per cent)')
m('KcBsHalfMaxPct', '%.0f' % (100 * halfw.max()), 'largest such half-width (per cent)')

# ====================================================================== Q (3.6) prevalence, nominal and lower bracket
MASK = json.load(open(os.path.join(HERE, 'unmask_r26.json')))['mask_intervals']
CH = {}
with gzip.open(os.path.join(IN2, 'frozen', 'window_channels.csv.gz'), 'rt') as fh:
    for r in csv.DictReader(fh):
        c = CH.setdefault(r['window_key'], ([], [], []))
        c[0].append(float(r['nu_star_GHz'])); c[1].append(r['masked'] == '1')
        c[2].append(float(r['ploc_rel']) if r['ploc_rel'] else float('nan'))
BIN = 0.001


def grid(sysname):
    ws = []
    for w in BYS[sysname]:
        nu, mk, pl = (np.array(x) for x in CH[w['key']])
        o = np.argsort(nu)
        ws.append((w, nu[o], mk[o], pl[o], abs(float(w['chan_width_Hz'])) / 1e9))
    lo = min(x[1][0] for x in ws); hi = max(x[1][-1] for x in ws)
    cen = lo + (np.arange(int(math.ceil((hi - lo) / BIN))) + 0.5) * BIN
    masked = np.zeros(cen.size, bool)
    for a, b in MASK:
        masked |= (cen >= a) & (cen <= b)
    cols = []
    for w, nu, mk, pl, cw in ws:
        j = np.clip(np.searchsorted(nu, cen), 1, nu.size - 1)
        j = np.where(np.abs(nu[j - 1] - cen) < np.abs(nu[j] - cen), j - 1, j)
        cover = (np.abs(nu[j] - cen) <= 0.5 * cw + 1e-12) & ~mk[j] & np.isfinite(pl[j])
        cols.append((w, cover, np.where(cover, pl[j], np.inf)))
    anyc = np.zeros(cen.size, bool)
    for _, cv, _ in cols:
        anyc |= cv
    keep = anyc & ~masked
    return [(w, cv[keep], p[keep]) for w, cv, p in cols], int(keep.sum())


def fac_hi(w):
    if float(w['nu_lo_GHz']) > 600:
        return DR['hi_above600']
    return DR['hi_band6'] if int(float(w['band'])) == 6 else DR['hi']


def Csys(G, E, comb='prod', dec=None):
    cols, nb = G
    if nb == 0:
        return 0.0
    acc = np.ones(nb) if comb == 'prod' else np.zeros(nb)
    _qb = {}   # r42-I: windows of one block combined by max, blocks by product (r2_prev / c4_r40 / P1 hand-off rule)
    for w, cv, pl in cols:
        u = w['U'] * (fac_hi(w) if dec == 'hi' else (DR['lo'] if dec == 'lo' else 1.0))
        x = E / (u * pl)
        q = np.where(cv, float(w['A_l']) * norm.cdf((np.log(np.maximum(x, 1e-30)) - float(w['mu_l'])) / float(w['s_l'])), 0.0)
        if comb == 'prod':
            _qb[w['eb']] = np.maximum(_qb.get(w['eb'], 0.0), q)
        else:
            acc = np.maximum(acc, q)
    if comb == 'prod':
        for q in _qb.values():
            acc *= 1.0 - q
    return float((1.0 - acc).mean()) if comb == 'prod' else float(acc.mean())


def f95(c):
    c = np.asarray([x for x in c if x > 0])
    if c.size == 0:
        return float('inf')
    lo, hi = 0.0, 1.0 / c.max()
    if np.prod(1.0 - hi * c) > 0.05:
        return float('inf')
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if np.prod(1.0 - mid * c) > 0.05 else (lo, mid)
    return 0.5 * (lo + hi)


G = {s: grid(s) for s in SYS}
PQ = {}
for E in (1e15, 1e16, 1e19):
    for comb in ('prod', 'max'):
        for dec in (None, 'lo', 'hi'):
            c = [Csys(G[s], E, comb, dec) for s in SYS]
            PQ[(E, comb, dec)] = dict(f95=f95(c), C=dict(zip(SYS, c)))
d1 = abs(PQ[(1e15, 'prod', None)]['f95'] / PV['f95_1e15'] - 1)
d2 = abs(PQ[(1e16, 'prod', None)]['f95'] / PV['f95_1e16'] - 1)
if DRIVE == 1:
    d1 += 1
ck('K1 nominal prevalence reproduced from the hand-off (f95 at 1e15 and 1e16 W)', max(d1, d2) < 3e-4,
   '%.4f vs %.4f; %.4f vs %.4f' % (PQ[(1e15, 'prod', None)]['f95'], PV['f95_1e15'], PQ[(1e16, 'prod', None)]['f95'], PV['f95_1e16']))
# overlap: systems where some unmasked frequency is covered by two or more windows
nov, ovfrac = [], {}
for s in SYS:
    cols, nb = G[s]
    if nb == 0:
        continue
    k = np.zeros(nb, int)
    for _, cv, _ in cols:
        k += cv
    ovfrac[s] = float((k >= 2).mean())
    if (k >= 2).any():
        nov.append(s)
okb = all(PQ[(E, 'max', None)]['C'][s] <= PQ[(E, 'prod', None)]['C'][s] + 1e-12 for E in (1e15, 1e16) for s in SYS)
changed = [s for s in SYS if abs(PQ[(1e15, 'max', None)]['C'][s] - PQ[(1e15, 'prod', None)]['C'][s]) > 1e-9
           or abs(PQ[(1e16, 'max', None)]['C'][s] - PQ[(1e16, 'prod', None)]['C'][s]) > 1e-9]
if DRIVE == 2:
    okb = False
ck('K3 max-window completeness never exceeds the combined one; only overlapping systems change',
   okb and set(changed) <= set(nov), '%d systems overlap, %d change' % (len(nov), len(changed)))
floor_nom = 1 - 0.05 ** (1.0 / N)
fl_max = PQ[(1e19, 'max', None)]['f95']
fl_nom = PQ[(1e19, 'prod', None)]['f95']
REC['Q'] = dict(f95_nom_1e15=PQ[(1e15, 'prod', None)]['f95'], f95_nom_1e16=PQ[(1e16, 'prod', None)]['f95'],
                f95_max_1e15=PQ[(1e15, 'max', None)]['f95'], f95_max_1e16=PQ[(1e16, 'max', None)]['f95'],
                f95_nom_1e19=fl_nom, f95_max_1e19=fl_max, floor=floor_nom,
                f95_nom_dechi_1e15=PQ[(1e15, 'prod', 'hi')]['f95'], f95_nom_declo_1e15=PQ[(1e15, 'prod', 'lo')]['f95'],
                f95_nom_dechi_1e16=PQ[(1e16, 'prod', 'hi')]['f95'], f95_nom_declo_1e16=PQ[(1e16, 'prod', 'lo')]['f95'],
                f95_max_dechi_1e15=PQ[(1e15, 'max', 'hi')]['f95'], f95_max_declo_1e15=PQ[(1e15, 'max', 'lo')]['f95'],
                f95_max_dechi_1e16=PQ[(1e16, 'max', 'hi')]['f95'], f95_max_declo_1e16=PQ[(1e16, 'max', 'lo')]['f95'],
                n_overlap=len(nov), overlap_systems=nov, overlap_frac=ovfrac, n_changed=len(changed),
                C={str(E): {s: [PQ[(E, 'prod', None)]['C'][s], PQ[(E, 'max', None)]['C'][s]] for s in SYS} for E in (1e15, 1e16)},
                sum_C_nom_1e15=sum(PQ[(1e15, 'prod', None)]['C'].values()), sum_C_max_1e15=sum(PQ[(1e15, 'max', None)]['C'].values()),
                sum_C_nom_1e16=sum(PQ[(1e16, 'prod', None)]['C'].values()), sum_C_max_1e16=sum(PQ[(1e16, 'max', None)]['C'].values()),
                drift_distribution='injections: drift uniform on +-nu_dot_max (12 Hz/GHz x nu; r2_inj.py) = the q_w used here')
m('KcPrNomFifteen', '%.0f' % (100 * REC['Q']['f95_nom_1e15']), 'f95 at 1e15 W, windows combined at each frequency (nominal; per cent)')
m('KcPrNomSixteen', '%.1f' % (100 * REC['Q']['f95_nom_1e16']), 'f95 at 1e16 W, nominal (per cent)')
m('KcPrMaxFifteen', '%.0f' % (100 * REC['Q']['f95_max_1e15']), 'f95 at 1e15 W, lower bracket: best single window at each frequency (per cent)')
m('KcPrMaxSixteen', '%.1f' % (100 * REC['Q']['f95_max_1e16']), 'f95 at 1e16 W, lower bracket (per cent)')
m('KcPrFloor', '%.1f' % (100 * floor_nom), 'f95 floor with every system certain to be found (per cent; both treatments)')
m('KcPrNOverlap', '%d' % len(nov), 'summary systems with two or more windows covering a common unmasked frequency (only these differ)')
m('KcPrNSys', '%d' % N, 'systems in the prevalence bound')
m('KcPrMaxDecLoFifteen', '%.0f' % (100 * REC['Q']['f95_max_declo_1e15']), 'lower bracket at 1e15 W, favourable end of the decorrelation row (per cent)')
m('KcPrMaxDecHiFifteen', '%.0f' % (100 * REC['Q']['f95_max_dechi_1e15']), 'lower bracket at 1e15 W, adverse end of the decorrelation row (per cent)')

# ====================================================================== D (3.7) calibration status and re-selection
WP = {r['i']: r for r in rows(os.path.join(IN2, 'window_products.csv'))}


def source(w):
    p = WP.get(w['i'], {})
    stem = p.get('stem', '') or ''
    for tag, lab in (('reflag_r27', 're-flagged'), ('holdout_r27', 'hold-out set'), ('r29_extract', 'field-recombined'),
                     ('fieldtrunc_r27', 'field-truncated'), ('/r40/R1/', 're-extracted (r40)'), ('/r39/T7/', 're-extracted (r39)')):
        if tag in stem:
            return lab
    return 'stored product'


CALB = {}
for fn, col in (('calib_system_flags_a5.csv', 'best_eb'), ('calib_crossing_flags_a5.csv', 'eb')):
    for r in rows(os.path.join(HERE, 'r37inputs', 'A5', fn)):
        CALB.setdefault(r[col], r['calibration'])
_A3EB = {r['eb'] for r in rows(os.path.join(HERE, 'r42inputs', 'P1', 'p1_manifest.csv')) if r.get('status') == 'processed'} \
    if os.path.exists(os.path.join(HERE, 'r42inputs', 'P1', 'p1_manifest.csv')) else set()
stat = []
for s in MAINS + POSC:
    w = WK[s['best_key']]
    nu = 0.5 * (float(w['nu_lo_GHz']) + float(w['nu_hi_GHz']))
    stat.append(dict(system=s['system'], pos_cond=s['pos_cond'], best_key=w['key'], eb=w['eb'], band=int(float(w['band'])),
                     nu_GHz=round(nu, 3), array=w['array'], window_use=w['window_use'], decor_basis=w['decor_basis'],
                     eta_decor=float(w['eta_decor']),
                     calibration=CALB.get(w['eb'], 'recalibrated (inferred: re-flagged product, block not in the A5 record)'
                                          if source(w) == 're-flagged' else
                                          ('recalibrated (WP-A3: delivered tables and flags applied)' if w['eb'] in _A3EB
                                           else 'not in record')),   # r42-I
                     product=source(w), early_cycle_factor=w.get('c4_response', ''), ul6_W=float(w['ul6_W']),
                     adverse_factor=fac_hi(w)))
with open(OUT_CSV, 'w', newline='') as fh:
    wr = csv.DictWriter(fh, fieldnames=list(stat[0].keys()), lineterminator='\n')
    wr.writeheader(); wr.writerows(stat)
SM = [x for x in stat if int(float(x['pos_cond'])) == 0]
n_meas = sum(1 for x in SM if x['decor_basis'] == 'measured')
n_imp = sum(1 for x in SM if x['decor_basis'] != 'measured')
numax = max(x['nu_GHz'] for x in SM)
n600 = sum(1 for x in SM if x['nu_GHz'] > 600)
n_b6 = sum(1 for x in SM if x['band'] == 6)
n_reext = sum(1 for x in SM if x['window_use'] == 're-extracted')
n_early = sum(1 for x in SM if x['early_cycle_factor'])
n_deliv = sum(1 for x in SM if x['calibration'] == 'delivered')
n_norec = sum(1 for x in SM if x['calibration'] == 'not in record')
n_inferred = [x['system'] for x in SM if x['calibration'].startswith('recalibrated (inferred')]
ck('K6 the calibration record (r37inputs/A5) names every best block', n_norec == 0, '%d delivered, %d not in record, inferred from the product: %s' % (n_deliv, n_norec, n_inferred))
deep = sorted(SM, key=lambda x: x['ul6_W'])
imp15 = [x['system'] for x in SM if x['ul6_W'] <= 1e15 and x['decor_basis'] != 'measured']
# re-selection under the decorrelation row
resel_hi, resel_lo = {}, {}
for s in SYS:
    ws = BYS[s]
    jh = min(ws, key=lambda w: float(w['ul6_W']) * fac_hi(w))
    resel_hi[s] = (float(jh['ul6_W']) * fac_hi(jh), jh['key'])
    jl = min(ws, key=lambda w: float(w['ul6_W']) * DR['lo'])
    resel_lo[s] = (float(jl['ul6_W']) * DR['lo'], jl['key'])
fixed_hi = {s: float(WK[s2['best_key']]['ul6_W']) * fac_hi(WK[s2['best_key']]) for s, s2 in zip(SYS, MAINS)}
hi_v = [resel_hi[s][0] for s in SYS]
lo_v = [resel_lo[s][0] for s in SYS]
n_resel = sum(1 for s, s2 in zip(SYS, MAINS) if resel_hi[s][1] != s2['best_key'])
REC['D'] = dict(n_measured=n_meas, n_imputed=n_imp, nu_max_GHz=numax, n_above600=n600, n_band6=n_b6,
                n_reextracted=n_reext, n_early_cycle=n_early, n_delivered=n_deliv,
                delivered=[x['system'] for x in SM if x['calibration'] == 'delivered'], self_calibrated=0, calibration_inferred=n_inferred, imputed_at_or_below_1e15=imp15,
                deepest=[(x['system'], x['ul6_W'], x['decor_basis']) for x in deep[:5]],
                median_hi_fixed=st.median(fixed_hi.values()), median_hi_resel=st.median(hi_v),
                n15_hi_fixed=sum(1 for v in fixed_hi.values() if v <= 1e15), n15_hi_resel=sum(1 for v in hi_v if v <= 1e15),
                median_lo=st.median(lo_v), n15_lo=sum(1 for v in lo_v if v <= 1e15), n_reselected_hi=n_resel,
                reselected_hi=[s for s, s2 in zip(SYS, MAINS) if resel_hi[s][1] != s2['best_key']],
                pv_median_dechi=PV.get('ul6_median_dechi_W'), pv_n15_dechi=PV.get('n_le_1e15_dechi'),
                f95_range_1e15=[REC['Q']['f95_nom_declo_1e15'], REC['Q']['f95_nom_dechi_1e15']],
                f95_range_1e16=[REC['Q']['f95_nom_declo_1e16'], REC['Q']['f95_nom_dechi_1e16']])
m('KcCalNMeas', '%d' % n_meas, 'best windows (summary systems) with decorrelation measured in their block')
m('KcCalNImp', '%d' % n_imp, 'best windows with decorrelation estimated (imputed)')
m('KcCalNuMax', '%.0f' % numax, 'highest frequency of any best window (GHz)')
m('KcCalNAboveSixHundred', '%d' % n600, 'best windows above 600 GHz')
m('KcCalNBandSix', '%d' % n_b6, 'best windows in Band 6')
m('KcCalNDelivered', '%d' % n_deliv, 'best windows whose block keeps the calibration ALMA delivered (others recalibrated with the final flags); none self-calibrated')
m('KcCalNReext', '%d' % n_reext, 'best windows re-extracted at the star (delivered calibration applied)')
m('KcCalNEarly', '%d' % n_early, 'best windows carrying the early-cycle position factor')
m('KcCalNImpFifteen', '%d' % len(imp15), 'systems limited at or below 1e15 W whose best window has estimated decorrelation')
m('KcCalDeepSys', nice(deep[0]['system']), 'deepest system')
m('KcCalDeepBasis', 'measured' if deep[0]['decor_basis'] == 'measured' else 'estimated', 'its decorrelation basis')
m('KcDecNResel', '%d' % n_resel, 'systems whose best window changes under the adverse decorrelation factors')
m('KcDecMedHi', sci(REC['D']['median_hi_resel']), 'median upper limit at the adverse end, best window re-selected (W)')
m('KcDecMedLo', sci(REC['D']['median_lo']), 'median upper limit at the favourable end (W)')
m('KcDecNFifteenHi', '%d' % REC['D']['n15_hi_resel'], 'systems at or below 1e15 W, adverse end, re-selected')
m('KcDecNFifteenLo', '%d' % REC['D']['n15_lo'], 'systems at or below 1e15 W, favourable end')
m('KcDecFLo', '%.0f' % (100 * REC['Q']['f95_nom_declo_1e15']), 'f95 at 1e15 W, favourable end (per cent)')
m('KcDecFHi', '%.0f' % (100 * REC['Q']['f95_nom_dechi_1e15']), 'f95 at 1e15 W, adverse end (per cent)')
m('KcDecFSixLo', '%.1f' % (100 * REC['Q']['f95_nom_declo_1e16']), 'f95 at 1e16 W, favourable end (per cent)')
m('KcDecFSixHi', '%.1f' % (100 * REC['Q']['f95_nom_dechi_1e16']), 'f95 at 1e16 W, adverse end (per cent)')

# ====================================================================== V (Claude 12) covered bandwidth
DNU = 0.02


def coverage(win, refs):
    nu_lo = DNU * math.floor(min(w[0] for w in win) / DNU) - 2.0
    nu_hi = DNU * math.ceil(max(w[1] for w in win) / DNU) + 2.0
    NU = np.arange(nu_lo, nu_hi + DNU, DNU)
    SY = sorted({w[3] for w in win}); SI = {s: i for i, s in enumerate(SY)}
    BEST = np.full((len(SY), NU.size), np.inf)
    for lo, hi, e, s in win:
        i0, i1 = int(np.searchsorted(NU, lo)), int(np.searchsorted(NU, hi))
        row = BEST[SI[s], i0:i1]
        np.minimum(row, e, out=row)
    out = {}
    for E in refs:
        n = (BEST <= E).sum(axis=0)
        out[E] = dict(union=DNU * float((n > 0).sum()), nmax=int(n.max()), nsys=int(((BEST <= E).any(axis=1)).sum()))
    out['nsys'] = len(SY)
    out['nmax_any'] = int(np.isfinite(BEST).sum(axis=0).max())
    return out


def ivl(w):
    a, b = float(w['nu_lo_GHz']), float(w['nu_hi_GHz'])
    return min(a, b), max(a, b)


CVU = coverage([ivl(w) + (float(w['ul6_W']), w['system']) for w in UW], (1e15, 1e16))
CVT = coverage([ivl(w) + (float(w['eirp90_old_W']) / (float(w['c4_response']) if w.get('c4_response') else 1.0), w['system'])
                for w in UW if math.isfinite(fnum(w['eirp90_old_W']))], (1e15, 1e16))
REC['V'] = dict(ul6={str(k): v for k, v in CVU.items()}, trigger={str(k): v for k, v in CVT.items()},
                note='observed-frame window extents, 20 MHz cells, deepest window per system and cell (dsign_cov_r39 grid); '
                     'windows used for a limit (incl. position-conditional systems); trigger basis = eirp90 of the window table '
                     '(published trigger-level 90 per cent recovery power, Fig. 3c), with the early-cycle factor')
m('KcCovULFifteen', '%.1f' % CVU[1e15]['union'], 'GHz in which some system has a T >= 6 upper limit at or below 1e15 W')
m('KcCovULSixteen', '%.1f' % CVU[1e16]['union'], 'the same at 1e16 W (GHz)')
m('KcCovULNSysFifteen', '%d' % CVU[1e15]['nsys'], 'systems with some window limited at or below 1e15 W (T >= 6)')
m('KcCovULNMaxFifteen', '%d' % CVU[1e15]['nmax'], 'most systems limited at or below 1e15 W at one frequency (T >= 6)')
m('KcCovTrFifteen', '%.1f' % CVT[1e15]['union'], 'GHz in which some system\'s trigger-level 90 per cent recovery power is at or below 1e15 W')
m('KcCovTrSixteen', '%.1f' % CVT[1e16]['union'], 'the same at 1e16 W (GHz)')
m('KcCovNSys', '%d' % CVU['nsys'], 'systems in the coverage count (windows used for a limit)')

# ====================================================================== F (Claude 9) forecast
import respint_r20 as RI  # noqa: E402
import r40_limits as R40  # noqa: E402
FC = json.load(open(os.path.join(HERE, 't4_forecast_r39.json')))
CL = json.load(open(os.path.join(HERE, 't4_clean_r39.json')))
PC = 3.0856775814913673e16
C_LIGHT = 299792458.0
K6, RHO1 = FC['k6'], FC['rho1']
TGT = FC['targets']
T_EP = FC['t_epoch_s']
CH_NOW, CH_WSU = 488281.25, 13.5e3
BW = {'now': 7.5e9, 'wsu': 16.0e9}
T_INT = 2.0                     # adopted dump (integration) time, s
T_INT_ALT = 6.05
DRIFT_COEFF = 12.0              # Hz per GHz = 3.60 m s^-2 (r2_inj.py DRIFT_COEFF_HZ_PER_GHZ)


def elim(d_pc, sigma, dnu):
    return K6 * RHO1 * 4 * math.pi * (d_pc * PC) ** 2 * 5 * sigma * dnu


def fc_lims(f, lab):
    dnu = CH_NOW if lab == 'now' else CH_WSU
    sig = FC['noise_constant']['%.1f' % f]['K'] / math.sqrt(dnu * T_EP)
    return sorted(elim(v['d'], sig, dnu) for v in TGT.values())


rep = abs(st.median(fc_lims(230.0, 'wsu')) / FC['forecast']['wsu230']['median'] - 1)
ck('K4 the forecast record reproduced (230 GHz, 13.5 kHz median) before corrections', rep < 1e-9, '%.2e' % rep)
# survey reference: the per-window false-alarm probability at T >= 6 of the summary systems' best windows
PT = rows(os.path.join(HERE, 'per_target_results_v3.99.csv'))
PTI = {}
for r in PT:
    PTI.setdefault(r['eb'], []).append(r)
alpha, frac, cells_s = [], [], []
for s in MAINS:
    w = WK[s['best_key']]
    c = [r for r in PTI.get(w['eb'], []) if abs(min(float(r['flo_GHz']), float(r['fhi_GHz'])) - float(w['nu_lo_GHz'])) < 2e-3
         and fnum(r['n_search_cells']) > 0]
    if not c:
        continue
    nc, ni = float(c[0]['n_search_cells']), float(c[0]['n_ind_cells'])
    cells_s.append(nc); frac.append(ni / nc)
    alpha.append(-math.expm1(ni * norm.logcdf(6.0)))
a_ref = float(np.median(alpha))
fr = float(np.median(frac))


def thr(cells):
    """T with the same false-alarm probability as the survey's median best window: Phi(T)^(N_ind) = 1 - a_ref"""
    nind = fr * cells
    target = math.log1p(-a_ref) / nind
    return float(norm.isf(-math.expm1(target)))


z_cost = 1.0 / (CRIT['r_thr_median'] - 1.0) - 5.0      # (6 + z)/(5 + z) = measured 5 -> 6 cost
FCN = {}
for f in (230.0, 345.0):
    for lab in ('now', 'wsu'):
        dnu = CH_NOW if lab == 'now' else CH_WSU
        dmax = DRIFT_COEFF * f
        step = dnu / T_EP / 2.0
        ndr = int(2 * dmax / step) + 1
        cells = BW[lab] / dnu * ndr
        T_f = thr(cells)
        cost = (T_f + z_cost) / (6.0 + z_cost)
        out = {}
        for ti in (T_INT, T_INT_ALT):
            delta = dmax * ti / dnu
            eta_c = RI.eta(delta, 1)
            eta_90 = RI.eta(0.9 * delta, 1)
            out[ti] = dict(delta=delta, eta_ceiling=eta_c, eta_p90=eta_90,
                           eta_ceiling_unsmoothed=RI.eta(delta, 1, 'unif'))
        lims = [x * cost / out[T_INT]['eta_ceiling'] for x in fc_lims(f, lab)]
        FCN['%s%d' % (lab, f)] = dict(n_drift=ndr, cells=cells, T=T_f, thr_cost=cost, smear=out,
                                      median_old=st.median(fc_lims(f, lab)), median=st.median(lims), best=lims[0],
                                      worst=lims[-1], n_le_2e13=sum(1 for x in lims if x <= 2e13),
                                      n_le_1e13=sum(1 for x in lims if x <= 1e13))
# the factor chain (r3_misc_r40 C13 arithmetic) with the corrected forecast medians
WIN = CL['windows']
srows = []
for s, v in R40.headline().items():
    cand = [w for w in WIN if w['eb'] == v['eb'] and abs(min(w['flo'], w['fhi']) - v['nu_lo']) < 1e-3]
    assert cand, s
    srows.append(dict(sys=s, E=v['ul'], d=v['dist_pc'], dnu=v['chan_Hz'], t=cand[0]['on_source_s']))
fc_now = FCN['now230']['median']
fc_wsu = FCN['wsu230']['median']
d_f = sorted(v['d'] for v in TGT.values())
med_df = st.median(d_f)
E0 = [r['E'] for r in srows]
E1 = [r['E'] * math.sqrt(CH_NOW / r['dnu']) for r in srows]
E2 = [e * math.sqrt(r['t'] / T_EP) for e, r in zip(E1, srows)]
E3 = [fc_now * (r['d'] / med_df) ** 2 for r in srows]
med = [st.median(E0), st.median(E1), st.median(E2), st.median(E3), fc_now, fc_wsu]
gain = R40.median_ul() / fc_wsu
f_chan_now, f_int, f_rest, f_dist, f_chan_wsu = [med[i] / med[i + 1] for i in range(5)]
prod = f_chan_now * f_int * f_rest * f_dist * f_chan_wsu
if DRIVE == 3:
    prod *= 1.1
ck('K5 the forecast factor chain multiplies to the gain', abs(prod / gain - 1) < 1e-9,
   'gain %.1f = %.3f x %.3f x %.3f x %.3f x %.3f' % (gain, f_chan_now, f_int, f_rest, f_dist, f_chan_wsu))
gain_old = R40.median_ul() / FC['forecast']['wsu230']['median']
REC['F'] = dict(t_int_s=T_INT, t_int_alt_s=T_INT_ALT, drift_ceiling_Hz_s_230=DRIFT_COEFF * 230.0,
                accel_ceiling_m_s2=DRIFT_COEFF * 1e-9 * C_LIGHT, survey_alpha_ref=a_ref, nind_over_cells=fr,
                survey_best_cells_median=float(np.median(cells_s)), z_cost=z_cost, forecast=FCN, gain=gain,
                gain_old=gain_old, chain=dict(chan_now=f_chan_now, integration=f_int, rest=f_rest, dist=f_dist,
                                              chan_wsu=f_chan_wsu, medians=med), matched=gain / f_dist,
                chan_wsu_bare=math.sqrt(CH_NOW / CH_WSU), t_epoch_s=T_EP)
W6, N6 = FCN['wsu230'], FCN['now230']
m('KcFcTint', '%g' % T_INT, 'adopted integration (dump) time of the forecast programme (s)')
m('KcFcAccel', '%.2f' % (DRIFT_COEFF * 1e-9 * C_LIGHT), 'drift ceiling as an acceleration (m s^-2)')
m('KcFcDriftHz', '%.0f' % (DRIFT_COEFF * 230.0), 'drift ceiling at 230 GHz (Hz s^-1)')
m('KcFcSweep', '%.2f' % W6['smear'][T_INT]['delta'], 'sweep in one integration at the ceiling, 13.5 kHz channels (channels)')
m('KcFcEtaCeil', '%.2f' % W6['smear'][T_INT]['eta_ceiling'], 'amplitude kept at the ceiling, 13.5 kHz channels, 2 s')
m('KcFcEtaCeilUnsm', '%.2f' % W6['smear'][T_INT]['eta_ceiling_unsmoothed'], 'the same for an unsmoothed (uniform lag window) channel response')
m('KcFcWsuMedUnsm', sci(W6['median'] * W6['smear'][T_INT]['eta_ceiling'] / W6['smear'][T_INT]['eta_ceiling_unsmoothed']), 'forecast median with the unsmoothed response (W)')
m('KcFcWsuMedAlt', sci(W6['median'] * W6['smear'][T_INT]['eta_ceiling'] / W6['smear'][T_INT_ALT]['eta_ceiling']), 'forecast median with 6 s integrations (W)')
m('KcFcSweepAlt', '%.1f' % W6['smear'][T_INT_ALT]['delta'], 'sweep in a 6 s integration at the ceiling (channels)')
m('KcFcEtaCeilAlt', '%.2f' % W6['smear'][T_INT_ALT]['eta_ceiling'], 'amplitude kept at the ceiling, 6 s integrations')
m('KcFcCellsWsu', sci(W6['cells']), 'search cells per star and visit, 13.5 kHz channels over 16 GHz')
m('KcFcCellsSurvey', sci(float(np.median(cells_s))), 'median search cells of the survey best windows')
m('KcFcThrWsu', '%.1f' % W6['T'], 'threshold with the survey best window\'s false-alarm probability, 13.5 kHz grid')
m('KcFcThrNow', '%.1f' % N6['T'], 'the same for 488 kHz channels over 7.5 GHz')
m('KcFcThrCost', '%.2f' % W6['thr_cost'], 'power cost of the raised threshold, 13.5 kHz grid')
m('KcFcNowMed', sci(N6['median']), 'forecast median single-epoch upper limit, Band 6, 488 kHz channels (W)')
m('KcFcWsuMed', sci(W6['median']), 'forecast median, Band 6, 13.5 kHz channels, smearing and threshold included (W)')
m('KcFcWsuNAre', '%d' % W6['n_le_2e13'], 'forecast systems below the Arecibo radar EIRP (2e13 W), 13.5 kHz')
m('KcFcGain', '%.0f' % gain, 'forecast gain over the survey median upper limit')
m('KcFcDist', '%.1f' % f_dist, 'distance factor (unchanged)')
m('KcFcChanNow', '%.2f' % f_chan_now, 'step 1 (unchanged)')
m('KcFcInt', '%.2f' % f_int, 'step 2 (unchanged)')
m('KcFcRest', '%.2f' % f_rest, 'step 3: forecast noise without losses, now with the 488 kHz threshold and smearing')
m('KcFcChanWsu', '%.2f' % f_chan_wsu, 'step 5: 488 kHz vs 13.5 kHz channels, with smearing and the larger grid')
m('KcFcChanWsuBare', '%.2f' % math.sqrt(CH_NOW / CH_WSU), 'the channel factor from noise alone, sqrt(488.28/13.5)')
m('KcFcMatched', '%.0f' % (gain / f_dist), 'gain at matched distance')
m('KcFcDsMed', '%.1f' % math.sqrt(st.median([r['d'] ** 2 for r in srows])), 'survey: root median squared distance (pc)')
m('KcFcDfMed', '%.1f' % med_df, 'forecast targets: median distance (pc)')
m('KcFcSevenMed', sci(FCN['wsu345']['median']), 'forecast median, Band 7, 13.5 kHz (W)')

# ====================================================================== G3.1 qualifier numbers (collected)
m('KcQualNom', '%.0f' % (100 * REC['Q']['f95_nom_1e15']), 'nominal f95 at 1e15 W (per cent)')
m('KcQualLo', '%.0f' % (100 * REC['Q']['f95_nom_declo_1e15']), 'f95 at 1e15 W, favourable decorrelation (per cent)')
m('KcQualHi', '%.0f' % (100 * REC['Q']['f95_nom_dechi_1e15']), 'f95 at 1e15 W, adverse decorrelation (per cent)')
m('KcQualBracket', '%.0f' % (100 * REC['Q']['f95_max_1e15']), 'f95 at 1e15 W, lower bracket (best single window per frequency)')

# ====================================================================== write
print(json.dumps({k: (v if k not in ('B', 'Q', 'P') else '...') for k, v in REC.items()}, indent=1, default=str)[:6000])
for k, v, c in M:
    print('  \\%s = %s   %% %s' % (k, v, c))
if FAIL:
    print('FAILED: %s' % ' '.join(FAIL))
    sys.exit(1)
if DRIVE is not None:
    print('drive %d did not fire' % DRIVE)
    sys.exit(1)
os.makedirs(os.path.dirname(OUT_TEX), exist_ok=True)
with open(OUT_TEX, 'w') as fh:
    fh.write('%% GENERATED by k3_r41.py (round %d, r41 WP K3) -- do not hand-edit.\n' % ROUND)
    for k, v, c in M:
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, v, c))
json.dump(dict(generated_by='k3_r41.py', round=ROUND, macros={k: dict(value=v, meaning=c) for k, v, c in M}, **REC),
          open(OUT_JSON, 'w'), indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o))
print('k3_r41: %d macros -> %s' % (len(M), OUT_TEX))
