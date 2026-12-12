#!/usr/bin/env python3
r"""s1_r42.py -- round 4230 (r42 WP S1, macro prefix \Sq): occurrence limit (WP-B1), decorrelation range and numerical
consistency (WP-B3), bookkeeping (WP-A4).  Rules: FREEZE_r42.md (commit f176eae).

INPUTS (defaults = the v4.41 record hand-off, i.e. the chain at ce24019)
  r2c4/window_limits.csv, r2c4/system_limits.csv, r2c4/prevalence.json   per-window T>=6 curves after the early-block
                                                                          factor (c4_r40.py), system table, R2 bound
  r40inputs/R2/frozen/window_channels.csv.gz   per-channel star-frame frequency, mask flag, local power p_loc
  unmask_r26.json (mask_intervals)              full-mask intervals in the star's frame (freeze: FULL MASK for limits)
  r40inputs/R2/decor_range.json                 the record's decorrelation row (x0.61; x1.33; x1.79 Band 6; x5 >600 GHz)
  + the bookkeeping inputs listed in section A/C below.
RERUN on the round-42 products (P1 windows, P2 coherence), ONE command (see S1.md):
    python3 s1_r42.py --handoff DIR [--coherence CSV]
  DIR holds window_limits.csv, system_limits.csv (optional, rebuilt if absent), window_channels.csv.gz in the R2
  formats (P1 hand-off); CSV (P2, WP-A1) has columns eb, C (amplitude coherence at the best window's frequency, <=1),
  status (validated|unverified).  Validated EBs: window UL = UL_nodecor / C (C REPLACES eta_dec, freeze sec. 7);
  unverified: nominal eta_dec kept, adverse factor x1.79 (<600 GHz) / x5 (>=600 GHz), favourable x0.61.

MODEL (WP-B1).  q_w(P, nu) = A_l Phi((ln(P / (U_w p_loc(nu))) - mu_l) / s_l), U_w = UL_w / m6_w (= E_unit c_vis /
  eta, the window's unit power), fitted to injections with drift uniform on +-nu_dot_max and start frequency uniform
  over the window's unmasked channels (r2_inj.py).  For system i:
    PRIMARY   q_i(P) = <q_b(P, nu)>, b = the system's best window (lowest UL), averaged over b's unmasked channels
              (1 MHz grid, star frame): a transmitter seen at its instantaneous received frequency in one epoch.
    SECONDARY q_i(P) = <1 - prod_w (1 - q_w(P, nu))> over the union B_i of the system's searched unmasked bands:
              epochs combined at a FIXED stellar-frame frequency (= the v4.41 nominal bound, r2_prev.py).
    (also: per-frequency best window max_w q_w over B_i = the v4.41 'lower bracket', k3_r41.py, reproduced only)
  Common occurrence probability f, independent Bernoulli across systems: L0(f, P) = prod_i [1 - f q_i(P)].
  Nominal 95 per cent bound: L0(f95) = 0.05 (no root for f <= 1 -> f not constrained at that P).
  Bayesian: uniform prior on [0, 1], posterior proportional to L0; f95B = its 95 per cent quantile.
  Floor: q_i = 1 for all N systems -> f95 = 1 - 0.05^(1/N) (0.0688 for N = 42).

CHECKS (exit 1 on failure): S1 the secondary bound reproduces R2's f95 at 1e15/1e16 W (record hand-off only); S2 the
per-frequency best-window bound reproduces k3_r41 (record only); S3 floor = 1-0.05^(1/N) and every bound >= floor;
S4 primary <= secondary completeness per system (one window can never beat all windows combined on its own band
average... not a theorem: reported, not asserted); S5 decorrelation row of the record reproduced (median 2.28e15,
16/23 systems) (record only); S6 the 71 not-at-star windows enter no statistic.
Drives: --drive 1 (S1), --drive 3 (S3), --drive 6 (S6).
"""
import argparse, csv, gzip, json, math, os, sys
import numpy as np
from scipy.stats import norm

HERE = os.environ.get('CHAIN_DIR') or os.path.dirname(os.path.abspath(__file__))
OUTD = os.environ.get('S1_OUT') or os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ap = argparse.ArgumentParser()
ap.add_argument('--handoff', default=None)
ap.add_argument('--coherence', default=None)
ap.add_argument('--drive', type=int, default=None)
ap.add_argument('--nofig', action='store_true')
ap.add_argument('--cvis-record', action='store_true')
ap.add_argument('--rescale-cvis', action='store_true', help='with --handoff: apply c_vis(at star)/c_vis(all) to a hand-off made with the record c_vis')
ARGS = ap.parse_args()
DRIVE = ARGS.drive
SUF = '' if DRIVE is None else '_drive%d' % DRIVE
RECORD = ARGS.handoff is None and ARGS.coherence is None
ROUND = 4230
OUT_TEX = os.path.join(OUTD, 'numbers/survey_numbers_round4230%s.tex' % SUF)
OUT_JSON = os.path.join(OUTD, 's1_r42%s.json' % SUF)
OUT_Q = os.path.join(OUTD, 's1_system_q_r42%s.csv' % SUF)
OUT_CURVE = os.path.join(OUTD, 's1_occurrence_curve_r42%s.csv' % SUF)
IN2 = os.path.join(HERE, 'r40inputs', 'R2')
HAND = ARGS.handoff or os.path.join(HERE, 'r2c4')
USE = ('as published', 're-extracted')
FAIL, MAC, REC = [], {}, {}


def ck(label, ok, detail=''):
    print('  %-80s %s  %s' % (label[:80], 'PASS' if ok else 'FAIL', detail))
    if not ok:
        FAIL.append(label.split()[0])


def m(k, v, meaning):
    assert k.isalpha() and k.startswith('Sq'), k
    assert k not in MAC, k
    MAC[k] = (str(v), meaning)


def F(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float('nan')


def rows(p):
    return list(csv.DictReader(open(p)))


def sci(x, nd=1):
    if not np.isfinite(x):
        return r'\infty'
    e = int(math.floor(math.log10(abs(x))))
    mnt = round(x / 10 ** e, nd)
    if mnt >= 10:
        mnt /= 10; e += 1
    return r'%.*f\times10^{%d}' % (nd, mnt, e)


def pct(x, nd=None):
    if not np.isfinite(x):
        return 'none'
    v = 100 * x
    if nd is None:
        nd = 0 if v >= 10 else 1
    return '%.*f' % (nd, v)


# ====================================================================== inputs
WL = rows(os.path.join(HAND, 'window_limits.csv'))
DR = json.load(open(os.path.join(IN2, 'decor_range.json')))
CHF = os.path.join(HAND, 'window_channels.csv.gz')
if not os.path.exists(CHF):
    CHF = os.path.join(IN2, 'frozen', 'window_channels.csv.gz')
MASK = json.load(open(os.path.join(HERE, 'unmask_r26.json')))['mask_intervals']
COH = {}
if ARGS.coherence:
    for r in rows(ARGS.coherence):      # per EB, or per window if a 'key' column is given (C at that window's frequency)
        COH[r.get('key') or r['eb']] = dict(C=F(r['C']), status=r['status'].strip())


def coh_of(w):
    return COH.get(w['key']) or COH.get(w['eb'])


def used(w):
    return w['window_use'] in USE and np.isfinite(F(w['ul6_W']))


UW = [w for w in WL if used(w)]
NOT_AT_STAR = [w for w in WL if w['window_use'] not in USE]
for w in UW:
    w['U'] = F(w['ul6_W']) / F(w['m6'])                     # unit power incl. eta_dec, c_vis, early-block factor
    w['eta'] = F(w['eta_decor'])
    w['U_nodec'] = w['U'] * w['eta']                         # UL proportional to 1/eta
    w['band'] = int(F(w['band']))
    w['nu_lo'] = F(w['nu_lo_GHz'])
    w['pos_cond'] = int(F(w.get('position_conditional') or 0) or 0)
BYS = {}
for w in UW:
    BYS.setdefault(w['system'], []).append(w)
SYS_ALL = sorted(BYS)
MAINSYS = [s for s in SYS_ALL if all(w['pos_cond'] == 0 for w in BYS[s])]
POSSYS = [s for s in SYS_ALL if s not in MAINSYS]
N = len(MAINSYS)

CH = {}
with gzip.open(CHF, 'rt') as fh:
    for r in csv.DictReader(fh):
        c = CH.setdefault(r['window_key'], ([], [], []))
        c[0].append(float(r['nu_star_GHz'])); c[1].append(r['masked'] == '1')
        c[2].append(float(r['ploc_rel']) if r['ploc_rel'] else float('nan'))
BIN = 0.001


def grid(ws):
    """1 MHz star-frame grid over the union of the windows' unmasked channels: per window (w, covered, p_loc)."""
    cols0 = []
    for w in ws:
        nu, mk, pl = (np.array(x) for x in CH[w['key']])
        o = np.argsort(nu)
        cols0.append((w, nu[o], mk[o], pl[o], abs(F(w['chan_width_Hz'])) / 1e9))
    lo = min(x[1][0] for x in cols0); hi = max(x[1][-1] for x in cols0)
    cen = lo + (np.arange(int(math.ceil((hi - lo) / BIN))) + 0.5) * BIN
    masked = np.zeros(cen.size, bool)
    for a, b in MASK:
        masked |= (cen >= a) & (cen <= b)
    cols = []
    for w, nu, mk, pl, cw in cols0:
        j = np.clip(np.searchsorted(nu, cen), 1, nu.size - 1)
        j = np.where(np.abs(nu[j - 1] - cen) < np.abs(nu[j] - cen), j - 1, j)
        cover = (np.abs(nu[j] - cen) <= 0.5 * cw + 1e-12) & ~mk[j] & np.isfinite(pl[j])
        cols.append((w, cover, np.where(cover, pl[j], np.inf)))
    anyc = np.zeros(cen.size, bool)
    for _, cv, _ in cols:
        anyc |= cv
    keep = anyc & ~masked
    return [(w, cv[keep], p[keep]) for w, cv, p in cols], int(keep.sum())


GSYS = {s: grid(BYS[s]) for s in SYS_ALL}
GWIN = {w['key']: grid([w]) for w in UW}


# ---------------------------------------------------------------- per-window factor conventions
def fac_record(w):           # the v4.41 decorrelation row (r2_prev.fac_hi)
    if w['nu_lo'] > 600:
        return DR['hi_above600']
    return DR['hi_band6'] if w['band'] == 6 else DR['hi']


def fac_u133(w):             # x1.33 per window below 600 GHz (Glenn B3.1), x5 above (unchanged)
    return DR['hi_above600'] if w['nu_lo'] > 600 else DR['hi']


def fac_freeze(w):           # freeze sec. 7, unverified blocks: x1.79 below 600 GHz, x5 at or above
    return 5.0 if w['nu_lo'] >= 600 else 1.79


CSCALE = [1.0]          # c_vis(at star) / c_vis(record): applied to every carrier-search limit after the reproduction


def unit(w, conv):
    """Unit power of window w under a convention: conv = (name, side) with side in nom/lo/hi."""
    return CSCALE[0] * _unit(w, conv)


def _unit(w, conv):
    name, side = conv
    if name == 'coh' and coh_of(w) and coh_of(w)['status'] == 'validated':
        u = w['U_nodec'] / min(coh_of(w)['C'], 1.0)
        return u                                       # measured coherence replaces eta; no extra range
    if name == 'nodec':
        return w['U_nodec']
    if name == 'drop600' and w['nu_lo'] > 600:
        return float('inf')
    if name == 'x5above600':
        return w['U'] * (5.0 if w['nu_lo'] > 600 else 1.0)
    if side == 'lo':
        return w['U'] * DR['lo']
    if side == 'hi':
        f = {'record': fac_record, 'u133': fac_u133, 'freeze': fac_freeze, 'coh': fac_freeze}[name](w)
        return w['U'] * f
    return w['U']


def q_cols(cols, E, conv):
    out = []
    for w, cv, pl in cols:
        u = unit(w, conv)
        if not np.isfinite(u):
            out.append(np.zeros(cv.size)); continue
        x = E / (u * pl)
        out.append(np.where(cv, F(w['A_l']) * norm.cdf((np.log(np.maximum(x, 1e-300)) - F(w['mu_l'])) / F(w['s_l'])), 0.0))
    return out


_BW = {}


def best_window(s, conv):
    """System's best window under a convention = lowest UL = lowest unit power x m6 (re-selected)."""
    if (s, conv) in _BW:
        return _BW[(s, conv)]
    ws = [w for w in BYS[s] if np.isfinite(unit(w, conv))]
    _BW[(s, conv)] = min(ws, key=lambda w: unit(w, conv) * F(w['m6'])) if ws else None
    return _BW[(s, conv)]


def q_primary(s, E, conv=('nominal', 'nom')):
    b = best_window(s, conv)
    if b is None:
        return 0.0
    cols, nb = GWIN[b['key']]
    if nb == 0:
        return 0.0
    return float(q_cols(cols, E, conv)[0].mean())


def q_secondary(s, E, conv=('nominal', 'nom'), comb='prod'):
    cols, nb = GSYS[s]
    if nb == 0:
        return 0.0
    qs = q_cols(cols, E, conv)
    if comb == 'prod':
        # r42-I: windows of one block combined by max, blocks by product (r2_prev / P1 hand-off rule), so two Gaia
        #   components sharing a block's windows count as one look; identical to a plain product otherwise
        qb = {}
        for c_, q in zip(cols, qs):
            eb_ = c_[0]['eb'] if isinstance(c_[0], dict) else None
            qb[eb_ if eb_ is not None else id(c_)] = np.maximum(qb.get(eb_ if eb_ is not None else id(c_), 0.0), q)
        miss = np.ones(nb)
        for q in qb.values():
            miss *= 1.0 - q
        return float((1.0 - miss).mean())
    return float(np.max(qs, axis=0).mean())


def f95(c):
    c = np.asarray([x for x in c if x > 0])
    if c.size == 0:
        return float('inf')
    lo, hi = 0.0, min(1.0, 1.0 / c.max())
    if np.prod(1.0 - hi * c) > 0.05:
        return float('inf')                        # no root for f <= 1: f not constrained
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if np.prod(1.0 - mid * c) > 0.05 else (lo, mid)
    return 0.5 * (lo + hi)


FG_ = np.linspace(0.0, 1.0, 20001)


def f95_bayes(c):
    c = np.asarray(c, float)
    lp = np.sum(np.log1p(-np.outer(FG_, c).clip(max=1 - 1e-15)), axis=1)
    p = np.exp(lp - lp.max())
    cdf = np.concatenate([[0.0], np.cumsum(0.5 * (p[1:] + p[:-1]) * np.diff(FG_))])
    cdf /= cdf[-1]
    return float(np.interp(0.95, cdf, FG_))


# ====================================================================== B1 occurrence limit
print('B1 occurrence limit: %d systems (+%d position-conditional, not in the bound); hand-off %s' % (N, len(POSSYS), HAND))
NOM = ('nominal', 'nom')


def bound_set(E, conv=NOM):
    qp = [q_primary(s, E, conv) for s in MAINSYS]
    qs = [q_secondary(s, E, conv) for s in MAINSYS]
    return qp, qs


# ---------------------------------------------------------------- reproduction of the record (c_vis of the record)
REPRO = {}
if RECORD:
    PV = json.load(open(os.path.join(HAND, 'prevalence.json')))
    qs15 = [q_secondary(s, 1e15) for s in MAINSYS]; qs16 = [q_secondary(s, 1e16) for s in MAINSYS]
    REPRO['f_s_1e15'], REPRO['f_s_1e16'] = f95(qs15), f95(qs16)
    d1 = abs(REPRO['f_s_1e15'] / PV['f95_1e15'] - 1) + (1 if DRIVE == 1 else 0)
    d2 = abs(REPRO['f_s_1e16'] / PV['f95_1e16'] - 1)
    ck('S1 secondary (epochs combined at fixed frequency) reproduces the v4.41 bound', max(d1, d2) < 3e-4,
       '%.5f vs %.5f; %.5f vs %.5f' % (REPRO['f_s_1e15'], PV['f95_1e15'], REPRO['f_s_1e16'], PV['f95_1e16']))
    k3 = os.path.join(HERE, 'k3_r41.json')
    if os.path.exists(k3):
        KQ = json.load(open(k3))['Q']
        fm15 = f95([q_secondary(s, 1e15, NOM, comb='max') for s in MAINSYS])
        fm16 = f95([q_secondary(s, 1e16, NOM, comb='max') for s in MAINSYS])
        d = max(abs(fm15 / KQ['f95_max_1e15'] - 1), abs(fm16 / KQ['f95_max_1e16'] - 1))
        ck('S2 per-frequency best window reproduces the k3_r41 lower bracket', d < 3e-4, '%.5f vs %.5f' % (fm15, KQ['f95_max_1e15']))
    cv = ('record', 'hi')
    ulh = np.array([unit(best_window(s, cv), cv) * F(best_window(s, cv)['m6']) for s in MAINSYS])
    ull = np.array([unit(best_window(s, ('record', 'lo')), ('record', 'lo')) * F(best_window(s, ('record', 'lo'))['m6']) for s in MAINSYS])
    fsh = f95([q_secondary(s, 1e15, cv) for s in MAINSYS])
    ok = (abs(np.median(ulh) / PV['ul6_median_dechi_W'] - 1) < 1e-6 and int((ulh <= 1e15).sum()) == PV['n_le_1e15_dechi']
          and int((ull <= 1e15).sum()) == PV['n_le_1e15_declo'] and abs(fsh / PV['f95_1e15_dechi'] - 1) < 3e-4)
    ck('S5 record decorrelation row reproduced (median, counts, secondary f95 at the adverse end)', ok,
       'median %.3e vs %.3e; n %d vs %d; fav n %d vs %d; f %.4f vs %.4f' % (
           np.median(ulh), PV['ul6_median_dechi_W'], int((ulh <= 1e15).sum()), PV['n_le_1e15_dechi'],
           int((ull <= 1e15).sum()), PV['n_le_1e15_declo'], fsh, PV['f95_1e15_dechi']))
    REPRO.update(rec_hi_median=float(np.median(ulh)), rec_hi_n=int((ulh <= 1e15).sum()), rec_lo_n=int((ull <= 1e15).sum()),
                 rec_hi_f_s_1e15=fsh, nominal_median=float(np.median([F(best_window(s, NOM)['ul6_W']) for s in MAINSYS])))
REC['REPRO'] = REPRO
# c_vis from the visibility-campaign windows read at the star (WP-A4.2; r42inputs/S1/cvis_s1.json, made on hyd-astra
# by cvis_s1.py from R2's own products and estimator); --cvis-record keeps the record value
CVJ = os.environ.get('S1_CVIS') or os.path.join(HERE, 'r42inputs', 'S1', 'cvis_s1.json')
CV = json.load(open(CVJ)) if os.path.exists(CVJ) else None
if CV and not ARGS.cvis_record and (RECORD or ARGS.rescale_cvis):
    CSCALE[0] = CV['at_star']['ratio6'] / CV['all']['ratio6']
REC['cvis'] = dict(file=CVJ if CV else None, scale_applied=CSCALE[0], **({} if not CV else dict(
    all=CV['all']['ratio6'], all_lo=CV['all']['ratio6_lo'], all_hi=CV['all']['ratio6_hi'], n_all=CV['all']['n_windows'],
    at_star=CV['at_star']['ratio6'], at_star_lo=CV['at_star']['ratio6_lo'], at_star_hi=CV['at_star']['ratio6_hi'],
    n_at_star=CV['at_star']['n_windows'])))
_BW.clear()
print('  c_vis scale applied to every carrier-search limit: %.4f' % CSCALE[0])

B1 = {}
for E in (1e15, 1e16, 1e19):
    qp, qs = bound_set(E)
    qm = [q_secondary(s, E, NOM, comb='max') for s in MAINSYS]
    B1[E] = dict(qp=qp, qs=qs, qm=qm, f_p=f95(qp), f_s=f95(qs), f_m=f95(qm),
                 fb_p=f95_bayes(qp), fb_s=f95_bayes(qs), sum_p=float(sum(qp)), sum_s=float(sum(qs)))
FLOOR = 1 - 0.05 ** (1.0 / N)
REC['B1'] = {('%.0e' % E): {k: v for k, v in d.items() if not k.startswith('q')} for E, d in B1.items()}
REC['B1']['floor'] = FLOOR
REC['B1']['N'] = N
fl = FLOOR * (1.1 if DRIVE == 3 else 1.0)
ck('S3 floor 1-0.05^(1/N) reached when every q_i = 1, and no bound below it',
   abs(f95([1.0] * N) / fl - 1) < 1e-9 and min(B1[1e15]['f_p'], B1[1e15]['f_s'], B1[1e19]['f_p']) >= FLOOR * (1 - 1e-9),
   'N %d: floor %.4f; f95(q=1) %.4f; primary at 1e19 W %.4f' % (N, FLOOR, f95([1.0] * N), B1[1e19]['f_p']))
REC['B1']['floor_check_42'] = 1 - 0.05 ** (1 / 42.)

# curve over power
EG = np.logspace(13, 18, 101)
CURVE = []
for E in EG:
    row = dict(E=float(E))
    for tag, conv in (('nom', NOM), ('rec_lo', ('record', 'lo')), ('rec_hi', ('record', 'hi')),
                      ('frz_hi', ('freeze', 'hi')), ('u133_hi', ('u133', 'hi'))):
        qp, qs = bound_set(E, conv)
        row['f_p_' + tag] = f95(qp); row['f_s_' + tag] = f95(qs)
        if tag == 'nom':
            row['fb_p_nom'] = f95_bayes(qp); row['fb_s_nom'] = f95_bayes(qs)
            row['sum_qp'] = float(sum(qp)); row['sum_qs'] = float(sum(qs))
    CURVE.append(row)
with open(OUT_CURVE, 'w', newline='') as fh:
    wr = csv.DictWriter(fh, fieldnames=list(CURVE[0]))
    wr.writeheader(); wr.writerows(CURVE)


def e_first(key):
    """Smallest grid power at which the bound exists (f95 <= 1)."""
    for r in CURVE:
        if np.isfinite(r[key]):
            return r['E']
    return float('nan')


def e_at(key, fw):
    for a, b in zip(CURVE, CURVE[1:]):
        fa, fb = (a[key] if np.isfinite(a[key]) else 1e9), (b[key] if np.isfinite(b[key]) else 1e9)
        if fa > fw >= fb:
            la, lb = math.log10(a['E']), math.log10(b['E'])
            return 10 ** (la + (fw - fa) * (lb - la) / (fb - fa))
    return float('nan')


REC['B1'].update(E_first_primary=e_first('f_p_nom'), E_first_secondary=e_first('f_s_nom'),
                 E_f50_primary=e_at('f_p_nom', 0.5), E_f10_primary=e_at('f_p_nom', 0.1),
                 E_f50_secondary=e_at('f_s_nom', 0.5), E_f10_secondary=e_at('f_s_nom', 0.1))

# ====================================================================== B1.6 / B3.1-2 decorrelation and >600 GHz variants
CONVS = [('nominal', ('nominal', 'nom')), ('nodec', ('nodec', 'nom')),
         ('fav', ('record', 'lo')), ('rec_hi', ('record', 'hi')), ('u133_hi', ('u133', 'hi')),
         ('frz_hi', ('freeze', 'hi')), ('drop600', ('drop600', 'nom')), ('x5above600', ('x5above600', 'nom'))]
if COH:
    CONVS += [('coh_nom', ('coh', 'nom')), ('coh_hi', ('coh', 'hi')), ('coh_lo', ('coh', 'lo'))]
VAR = {}
for tag, conv in CONVS:
    bw = {s: best_window(s, conv) for s in MAINSYS}
    ul = np.array([unit(bw[s], conv) * F(bw[s]['m6']) if bw[s] else np.inf for s in MAINSYS])
    nom_b = {s: best_window(s, NOM)['key'] for s in MAINSYS}
    d = dict(median_UL=float(np.median(ul)), n_le_1e15=int((ul <= 1e15).sum()), n_le_1e16=int((ul <= 1e16).sum()),
             n_reselected=int(sum(1 for s in MAINSYS if bw[s] and bw[s]['key'] != nom_b[s])),
             reselected=[s for s in MAINSYS if bw[s] and bw[s]['key'] != nom_b[s]],
             n_no_window=int(sum(1 for s in MAINSYS if bw[s] is None)))
    for E in (1e15, 1e16):
        qp, qs = bound_set(E, conv)
        d['f_p_%.0e' % E] = f95(qp); d['f_s_%.0e' % E] = f95(qs)
    d['n_best_band6'] = int(sum(1 for s in MAINSYS if bw[s] and bw[s]['band'] == 6))
    if conv[0] == 'coh':                # validated / unverified subsets by the status of each system's best block
        val = np.array([bool(bw[s] and coh_of(bw[s]) and coh_of(bw[s])['status'] == 'validated') for s in MAINSYS])
        for lab, sel in (('validated', val), ('unverified', ~val)):
            d['n_' + lab] = int(sel.sum())
            d['median_UL_' + lab] = float(np.median(ul[sel])) if sel.any() else float('nan')
            d['n_le_1e15_' + lab] = int((ul[sel] <= 1e15).sum())
    d['n_best_ge600'] = int(sum(1 for s in MAINSYS if bw[s] and bw[s]['nu_lo'] >= 600))
    VAR[tag] = d
REC['VAR'] = VAR
n600 = [w for w in UW if w['nu_lo'] >= 600]
REC['n_windows_ge600'] = len(n600)
REC['systems_with_ge600'] = sorted({w['system'] for w in n600})
for tag, d in VAR.items():
    print('  %-10s median %.3e  n<=1e15 %2d  reselect %d  f95 prim %5.1f/%4.1f  sec %5.1f/%4.1f %%' % (
        tag, d['median_UL'], d['n_le_1e15'], d['n_reselected'], 100 * d['f_p_1e+15'], 100 * d['f_p_1e+16'],
        100 * d['f_s_1e+15'], 100 * d['f_s_1e+16']))
print('  nominal: primary f95 %.4f / %.4f, secondary %.4f / %.4f, max-bracket %.4f / %.4f; Bayes prim %.4f / %.4f, sec %.4f / %.4f; floor %.5f' % (
    B1[1e15]['f_p'], B1[1e16]['f_p'], B1[1e15]['f_s'], B1[1e16]['f_s'], B1[1e15]['f_m'], B1[1e16]['f_m'],
    B1[1e15]['fb_p'], B1[1e16]['fb_p'], B1[1e15]['fb_s'], B1[1e16]['fb_s'], FLOOR))

# per-system q_i column (WP-B1.7): band-averaged primary q_i at 1e15 and 1e16 W, secondary beside it
QROWS = []
for j, s in enumerate(MAINSYS + POSSYS):
    b = best_window(s, NOM)
    cols, nb = GSYS[s]
    QROWS.append(dict(system=s, pos_cond=int(s in POSSYS), best_key=b['key'], best_eb=b['eb'],
                      best_band_GHz=round(GWIN[b['key']][1] * BIN, 3), searched_band_GHz=round(nb * BIN, 3),
                      UL_W=unit(b, NOM) * F(b['m6']), q_primary_1e15=q_primary(s, 1e15), q_primary_1e16=q_primary(s, 1e16),
                      q_secondary_1e15=q_secondary(s, 1e15), q_secondary_1e16=q_secondary(s, 1e16),
                      q_primary_ceiling=q_primary(s, 1e19)))
with open(OUT_Q, 'w', newline='') as fh:
    wr = csv.DictWriter(fh, fieldnames=list(QROWS[0]))
    wr.writeheader(); wr.writerows(QROWS)
QM = [r for r in QROWS if not r['pos_cond']]
REC['B1']['median_best_band_GHz'] = float(np.median([r['best_band_GHz'] for r in QM]))
REC['B1']['median_searched_band_GHz'] = float(np.median([r['searched_band_GHz'] for r in QM]))
REC['B1']['n_q_ge_half_1e15'] = int(sum(r['q_primary_1e15'] >= 0.5 for r in QM))
REC['B1']['n_q_ge_09_1e15'] = int(sum(r['q_primary_1e15'] >= 0.9 for r in QM))
REC['B1']['n_q_ge_half_1e16'] = int(sum(r['q_primary_1e16'] >= 0.5 for r in QM))
REC['B1']['n_primary_gt_secondary_1e15'] = int(sum(r['q_primary_1e15'] > r['q_secondary_1e15'] + 1e-12 for r in QM))

# ====================================================================== A4 bookkeeping
EBS = rows(os.path.join(HERE, 'ALMA_Technosignatures_40pc', 'catalogues', 'execution_blocks.csv'))
MAIN_EB = {r['eb'] for r in EBS if r['set_name'] == 'main sample'}
A4 = {}
# A4.2 the windows not read at the star
nas = NOT_AT_STAR if DRIVE != 6 else (NOT_AT_STAR[:-1] if NOT_AT_STAR else WL[:1])   # r42-I: no window is left not at the star after WP-A3; the drive then counts one twice
A4['n_fine_windows'] = len(WL)
A4['n_not_at_star'] = len(nas)
A4['not_at_star_by_reason'] = {k: sum(1 for w in nas if w['window_use'] == k) for k in sorted({w['window_use'] for w in nas})}
A4['inj_not_at_star'] = int(sum(F(w['n_inj']) for w in nas))
atstar = [w for w in WL if w['window_use'] in USE]
A4['n_at_star'] = len(atstar)
A4['n_at_star_no_limit'] = len(atstar) - len(UW)
A4['at_star_no_limit'] = sorted({w['system'] for w in atstar if not used(w)})
A4['inj_at_star'] = int(sum(F(w['n_inj']) for w in atstar))
A4['inj_total'] = int(sum(F(w['n_inj']) for w in WL))
A4['n_best4000_at_star'] = int(sum(1 for w in atstar if int(F(w['n_inj'])) == 4000))
A4['n_best4000_not_at_star'] = int(sum(1 for w in nas if int(F(w['n_inj'])) == 4000))
nas_keys = {w['key'] for w in nas}
in_grid = {w['key'] for s in MAINSYS for (w, _, _) in GSYS[s][0]}
VALW = rows(os.path.join(IN2, 'validation_windows.csv'))
A4['validation_windows'] = len(VALW)
A4['validation_not_at_star'] = sum(1 for v in VALW if v['key'] in nas_keys)
SLR = rows(os.path.join(HAND, 'system_limits.csv')) if os.path.exists(os.path.join(HAND, 'system_limits.csv')) else []
A4['system_limit_from_not_at_star'] = sum(1 for r in SLR if r['best_key'] in nas_keys)
A4['grid_windows_not_at_star'] = len(in_grid & nas_keys)
ok6 = A4['system_limit_from_not_at_star'] == 0 and A4['grid_windows_not_at_star'] == 0 and \
    A4['n_not_at_star'] + A4['n_at_star'] == len(WL) and A4['inj_not_at_star'] + A4['inj_at_star'] == A4['inj_total']
A4['cvis_replaced'] = CSCALE[0] != 1.0
ck('S6 no limit or occurrence window is a window not read at the star; c_vis from at-star windows; counts add up',
   ok6 and (A4['validation_not_at_star'] == 0 or CSCALE[0] != 1.0 or not RECORD),
   '%d not at star (%s), %d injections in them; at star %d windows / %d injections; c_vis windows not at star %d'
   % (A4['n_not_at_star'], A4['not_at_star_by_reason'], A4['inj_not_at_star'], A4['n_at_star'], A4['inj_at_star'],
      A4['validation_not_at_star']))
CWL = rows(os.path.join(IN2, 'coarse_window_limits.csv'))
A4['coarse_inj_windows'] = len(CWL)
A4['coarse_inj_window_use'] = {k: sum(1 for w in CWL if w['window_use'] == k) for k in sorted({w['window_use'] for w in CWL})}
A4['coarse_inj_total'] = int(sum(4000 if int(F(w.get('n_inj') or 0)) == 4000 else int(F(w.get('n_inj') or 0)) for w in CWL)) if 'n_inj' in CWL[0] else None

# A4.1 where every limit comes from
A4['carrier_best_eb_outside_main'] = sorted({r['best_eb'] for r in SLR if r['best_eb'] not in MAIN_EB})
TSW = rows(os.path.join(HERE, 'r41inputs', 'K1', 'tstar_windows.csv'))
TSK = {r['key']: r for r in TSW}
CSL = rows(os.path.join(IN2, 'coarse_system_limits.csv'))
lim_rows = []
# the bright-star (T5) record's own largest statistic at the star per window (any group, attributed or not); the K1
# table tstar_windows.csv reads alpha Cen B's product for alpha Cen A in every shared block (stem aCenB_...), so for
# the T5 set the T5 record is used instead (flagged in S1.md)
T5T = {(r['star'], r['stem'].split('/')[-1]): F(r['T_star']) for r in rows(os.path.join(HERE, 'r39inputs', 'T5', 'limits_t5_windows.csv'))}
A4['k1_tstar_acenA_reads_B'] = sum(1 for x in TSW if x['star'] == 'alpha Cen A' and '/aCenB_' in x['stem'])
for r in CSL:
    wk = r['best_key']
    t = TSK.get(wk, {})
    eb = t.get('eb') or wk.split('|')[1]
    allw = [x for x in TSW if x['set'] == r['set'] and (x['star'] == r['star'])]
    if r['set'] == 'T5':
        tw = T5T.get((r['star'], wk.split('|')[-1]), float('nan'))
        ta = max([v for (st_, _), v in T5T.items() if st_ == r['star']] or [float('nan')])
        lim_rows.append(dict(set=r['set'], system=r['system'], star=r['star'], eb=eb, main=eb in MAIN_EB,
                             T_unattr_limit_window=tw, T_unmasked_limit_window=tw, T_unattr_max_any_window=ta, basis='T5 record, any group'))
        continue
    lim_rows.append(dict(set=r['set'], system=r['system'], star=r['star'], eb=eb, main=eb in MAIN_EB,
                         T_unattr_limit_window=F(t.get('T_unattr_max')), T_unmasked_limit_window=F(t.get('T_unmasked_max')),
                         T_unattr_max_any_window=max([F(x['T_unattr_max']) for x in allw if np.isfinite(F(x['T_unattr_max']))] or [float('nan')]),
                         basis='K1 tstar_windows'))
A4['coarse_limits'] = lim_rows
outside = [x for x in lim_rows if not x['main']]
A4['n_limits_outside_main'] = len(outside)
A4['limits_outside_main'] = [(x['star'], x['eb'], x['T_unmasked_limit_window']) for x in outside]
A4['bright_limit_windows'] = [(x['star'], x['eb'], x['main'], x['T_unattr_limit_window']) for x in lim_rows if x['set'] == 'T5']
A4['max_T_unattr_in_limit_windows_outside_main'] = max([x['T_unattr_limit_window'] for x in outside if np.isfinite(x['T_unattr_limit_window'])] or [float('nan')])
bl = [x for x in lim_rows if x['set'] == 'T5']
ck('S7 limits outside the main sample (bright-star data): no group at T>=6 in any window that sets one',
   all(np.isfinite(x['T_unattr_limit_window']) and x['T_unattr_limit_window'] < 6.0 for x in bl + outside) and not A4['carrier_best_eb_outside_main'],
   '%d limits outside main (%s); carrier best blocks outside main %s'
   % (len(outside), ', '.join(sorted({x['star'] for x in outside})), A4['carrier_best_eb_outside_main']))

# A4.3 block counts (block ledger of the deposit)
BL = {r['row']: r for r in rows(os.path.join(HERE, 'ALMA_Technosignatures_40pc', 'catalogues', 'block_ledger.csv'))}
bi = lambda k: int(F(BL[k]['blocks']))
A4['ledger'] = dict(scope=bi('1'), processed_in_scope=bi('1.1'), not_processed=bi('1.2'), processed_total=bi('2'),
                    main=bi('2.1'), reserved=bi('2.2'), later=bi('3.1.1'), last=bi('3.1.2'), epseri_withheld=bi('3.1.3'),
                    no_export=bi('3.1.4'), not_searched=bi('3.2'), controls=bi('4'))
Lg = A4['ledger']
A4['ledger']['outside_scope'] = Lg['processed_total'] - Lg['processed_in_scope']
A4['ledger']['searched_in_scope'] = Lg['scope'] - Lg['not_searched']
A4['ledger']['table1_rows'] = Lg['main'] + Lg['reserved'] + Lg['later'] + Lg['last']
recon = Lg['table1_rows'] + Lg['epseri_withheld'] + Lg['no_export'] - Lg['outside_scope']
ck('S8 656 - 33 = Table 1 data-set rows + withheld + no export - outside the scope query',
   recon == Lg['searched_in_scope'] and Lg['processed_in_scope'] + Lg['not_processed'] == Lg['scope'],
   '%d - %d = %d = %d + %d + %d - %d' % (Lg['scope'], Lg['not_searched'], Lg['searched_in_scope'], Lg['table1_rows'],
                                         Lg['epseri_withheld'], Lg['no_export'], Lg['outside_scope']))

# A4.4 bright stars in the cm/mm comparison (Table of the centimetre comparison: rows flagged b)
mb = open(os.path.join(HERE, 'tab_multiband_r39.tex')).read().split('\\hline')
mrows = [l for blk in mb[2:3] for l in blk.strip().split('\n') if '&' in l]
bflag = [l.split('&')[0].strip() for l in mrows if '^{a,b}' in l or '^{b}' in l]
A4['cm_rows'] = len(mrows)
A4['cm_bright_stars'] = bflag
A4['cm_n_bright'] = len(bflag)
A4['cm_n_bright_systems'] = len({('alpha Cen' if 'Cen' in x and 'alpha' in x else x) for x in bflag})
REC['A4'] = A4
print('A4: not-at-star %d windows (%d injections, enter no statistic); limits outside main %d; cm table %d rows, %d bright stars in %d systems'
      % (A4['n_not_at_star'], A4['inj_not_at_star'], A4['n_limits_outside_main'], A4['cm_rows'], A4['cm_n_bright'], A4['cm_n_bright_systems']))

# ====================================================================== B3 numerical consistency
B3 = {}
# B3.3 early-block (c4) factor applied to each affected star's best window; the minimum over all windows
c4 = [w for w in UW if np.isfinite(F(w.get('c4_response'))) and F(w['c4_response']) < 1.0]
B3['c4_min_any_window'] = min(F(w['c4_response']) for w in c4) if c4 else float('nan')
B3['c4_min_window'] = min(c4, key=lambda w: F(w['c4_response']))['key'] if c4 else ''
B3['c4_best'] = {}
for s in MAINSYS + POSSYS:
    b = best_window(s, NOM)
    if np.isfinite(F(b.get('c4_response'))) and F(b['c4_response']) < 1.0:
        B3['c4_best'][s] = dict(eb=b['eb'], R=F(b['c4_response']), raise_pct=100 * (1 / F(b['c4_response']) - 1))
# B3.4 peak-channel response for N = 1, 2, 4 and the split of the class factor
CR = json.load(open(os.path.join(HERE, 'cresp_v401.json')))
IJ = json.load(open(os.path.join(HERE, 'inject_r29.json')))
phi = np.array(CR['phi'])
B3['peak'] = {}
for n in ('1', '2', '4'):
    r = np.array(CR['rho_by_n'][n])
    rbar = float(np.sum(0.5 * (r[1:] + r[:-1]) * np.diff(phi)) / (phi[-1] - phi[0]))          # sub-channel phase uniform over [0, 1/2] (symmetric)
    Fn = IJ['factor']['A' + n]                                    # kappa * rho_N, multiple of P_trig at 90 per cent
    B3['peak'][n] = dict(rbar=rbar, r_centre=float(r[0]), r_edge=float(r[-1]), factor=Fn, channel_part=1 / rbar,
                         margin_part=Fn * rbar, n_windows=IJ['catalogue_modes']['A' + n])
# B3.5 aperture efficiency of the 12 m benchmark and the tuned EIRP at each system's best-window low edge
BENCH_ETA, BENCH_D, BENCH_P = 0.7, 12.0, 1.0e6
bench = lambda nu_ghz: BENCH_P * BENCH_ETA * (math.pi * BENCH_D * nu_ghz * 1e9 / 299792458.0) ** 2
nus = sorted(min(F(best_window(s, NOM)['nu_lo_GHz']), F(best_window(s, NOM)['nu_hi_GHz'])) for s in MAINSYS)
B3['bench'] = dict(eta=BENCH_ETA, D=BENCH_D, P=BENCH_P, nu_lo=nus[0], nu_hi=nus[-1], eirp_lo=bench(nus[0]),
                   eirp_hi=bench(nus[-1]), eirp_230=bench(230.0))
# B3.6 offsets from the pointing centre (main-sample windows used for limits; bright-star windows), arcsec and FWHM
WSR = rows(os.path.join(HERE, 'ALMA_Technosignatures_40pc', 'catalogues', 'window_sign_response.csv'))
wsr = {(r['eb'], round(F(r['nu_lo_GHz']), 3)): r for r in WSR}
fwhm = lambda nu, D: 1.13 * 299792458.0 / (nu * 1e9) / D * 206264.806
offs = []
for w in UW:
    r = wsr.get((w['eb'], round(w['nu_lo'], 3)))
    if r is None:
        continue
    D = 12.0 if w['array'].startswith('12') else 7.0
    nu = 0.5 * (w['nu_lo'] + F(w['nu_hi_GHz']))
    offs.append(dict(system=w['system'], eb=w['eb'], array=w['array'], off=F(r['pb_offset_arcsec']),
                     frac=F(r['pb_offset_arcsec']) / fwhm(nu, D)))
B3['n_offsets'] = len(offs)
srt = sorted(offs, key=lambda o: -o['off'])
B3['off_top_arcsec'] = [(o['system'], o['array'], round(o['off'], 2), round(o['frac'], 3)) for o in srt[:6]]
B3['off_top_frac'] = [(o['system'], o['array'], round(o['off'], 2), round(o['frac'], 3)) for o in sorted(offs, key=lambda o: -o['frac'])[:6]]
T5W = rows(os.path.join(HERE, 'r39inputs', 'T5', 'limits_t5_windows.csv'))
br = {}
for r in T5W:
    D = 12.0 if r['array'].startswith('12') else 7.0
    nu = 0.5 * (F(r['f_lo_GHz']) + F(r['f_hi_GHz']))
    b = br.setdefault(r['star'], dict(ebs=set(), off=[], frac=[]))
    b['ebs'].add(r['eb']); b['off'].append(F(r['pb_offset_arcsec'])); b['frac'].append(F(r['pb_offset_arcsec']) / fwhm(nu, D))
B3['bright'] = {k: dict(n_eb=len(v['ebs']), off_lo=min(v['off']), off_hi=max(v['off']), frac_hi=max(v['frac'])) for k, v in br.items()}
a_eb, b_eb = br.get('alpha Cen A', {}).get('ebs', set()), br.get('alpha Cen B', {}).get('ebs', set())
B3['acen_A_only'] = sorted(a_eb - b_eb); B3['acen_B_only'] = sorted(b_eb - a_eb)
BT = {r['eb']: r for r in rows(os.path.join(HERE, 'r39inputs', 'T5', 'block_table_r39.csv'))}
B3['acen_A_only_info'] = [dict(eb=e, band=BT[e]['band'], date=BT[e]['date'], targets=BT[e]['targets']) for e in B3['acen_A_only'] if e in BT]
OFFINJ = 5.74
try:
    import figs_r38 as FGm
    OFFINJ = FGm.numval(FGm.tv('OffInjMaxArcsec'))
except Exception:
    pass
B3['off_inj_max_arcsec'] = OFFINJ
B3['n_used_windows_beyond_inj'] = sum(1 for o in offs if o['off'] > OFFINJ + 0.05)
B3['systems_beyond_inj'] = sorted({o['system'] for o in offs if o['off'] > OFFINJ + 0.05})
# B3.7 Proxima stack: largest stacked statistic at the star (census stack, 25 blocks, four intervals)
PX = json.load(open(os.path.join(HERE, 'r41inputs', 'K2', 'stackinj', 'r9stackinj_base_Proxima.json')))
B3['prox_stack'] = dict(n_groups=len(PX), N=[g['N'] for g in PX], z_star=[g['z_star'] for g in PX],
                        z_star_max=max(g['z_star'] for g in PX), z_ctrl_max=max(g['z_ctrl_max'] for g in PX),
                        pass_any=any(g['pass_z'] for g in PX))
# B3.8 flux-scale scatter of the continuum check (main-sample rows of the table)
FX = [r for r in rows(os.path.join(HERE, 'r3_flux_r40.csv')) if r['set'] == 'main' and r['in_median'] == '1']
rr = np.array([F(r['ratio']) for r in FX]); ee = np.array([F(r['ratio_err']) for r in FX])
x, sx = np.log(rr), ee / rr


def nll(si, x=x, sx=sx):
    v = sx ** 2 + si ** 2
    mu = (x / v).sum() / (1 / v).sum()
    return 0.5 * (((x - mu) ** 2 / v) + np.log(v)).sum()


sg = np.linspace(0, 1.0, 10001)
prof = np.array([nll(s) for s in sg])
best = sg[prof.argmin()]
in68 = sg[prof - prof.min() <= 0.5]
from scipy.stats import chi2 as _chi2
B3['flux'] = dict(stars=[r['star'] for r in FX], ratios=rr.tolist(), errs=ee.tolist(), median=float(np.median(rr)),
                  lo=float(rr.min()), hi=float(rr.max()), chi2_vs1=float((((rr - 1) / ee) ** 2).sum()), dof=len(rr),
                  p_chi2=float(_chi2.sf((((rr - 1) / ee) ** 2).sum(), len(rr))),
                  sig_int=float(best), sig_int_lo=float(in68.min()), sig_int_hi=float(in68.max()),
                  fac_lo=float(math.exp(-best)), fac_hi=float(math.exp(best)))
# leave-one-out: which star drives it
B3['flux']['loo'] = {}
for j, r in enumerate(FX):
    k = np.arange(len(rr)) != j
    pr = np.array([nll(s, x[k], sx[k]) for s in sg])
    B3['flux']['loo'][r['star']] = float(sg[pr.argmin()])
REC['B3'] = B3
print('B3: c4 best %s; peak-channel rbar %s; bench %.2e-%.2e W (eta %.1f); offsets top %s; Proxima z_max %.2f; flux sig_int %.2f (%.2f-%.2f), chi2 %.1f/%d'
      % ({k: round(v['R'], 3) for k, v in B3['c4_best'].items()}, {k: round(v['rbar'], 3) for k, v in B3['peak'].items()},
         B3['bench']['eirp_lo'], B3['bench']['eirp_hi'], BENCH_ETA, B3['off_top_arcsec'][:3], B3['prox_stack']['z_star_max'],
         B3['flux']['sig_int'], B3['flux']['sig_int_lo'], B3['flux']['sig_int_hi'], B3['flux']['chi2_vs1'], B3['flux']['dof']))

# ====================================================================== macros
def thou(n):
    return '{:,}'.format(int(n)).replace(',', '\\,')


def p3(x):                      # per cent to 3 significant figures
    return 'none' if not np.isfinite(x) else '%.1f' % (100 * x) if 100 * x >= 10 else '%.2f' % (100 * x)


V = VAR
b15, b16 = B1[1e15], B1[1e16]
# --- B1
m('SqNSys', N, 'systems in the occurrence bound (secure astrometry, valid carrier-search limit)')
m('SqFloor', pct(FLOOR), 'bound with every system certain to be found, 1-0.05^(1/N) (per cent)')
m('SqFloorFrac', '%.4f' % FLOOR, 'the same as a fraction (0.0688 for N = 42)')
m('SqFPrimFifteen', pct(b15['f_p']), 'PRIMARY: 95 per cent upper limit on the occurrence probability at 1e15 W, best window, instantaneous frequency (per cent)')
m('SqFPrimSixteen', pct(b16['f_p']), 'PRIMARY at 1e16 W (per cent)')
m('SqFPrimFifteenThree', p3(b15['f_p']), 'PRIMARY at 1e15 W, three figures (per cent)')
m('SqFSecFifteen', pct(b15['f_s']), 'SECONDARY: epochs combined at a fixed stellar-frame frequency, 1e15 W (per cent)')
m('SqFSecSixteen', pct(b16['f_s']), 'SECONDARY at 1e16 W (per cent)')
m('SqFBayPrimFifteen', pct(b15['fb_p']), 'uniform-prior Bayesian 95 per cent bound, primary model, 1e15 W (per cent)')
m('SqFBayPrimSixteen', pct(b16['fb_p']), 'the same at 1e16 W (per cent)')
m('SqFBaySecFifteen', pct(b15['fb_s']), 'uniform-prior Bayesian bound, secondary model, 1e15 W (per cent)')
m('SqFBaySecSixteen', pct(b16['fb_s']), 'the same at 1e16 W (per cent)')
m('SqEFirstPrim', sci(REC['B1']['E_first_primary']), 'lowest EIRP of the grid (0.05 dex) at which the primary model constrains f at all (W)')
m('SqEHalfPrim', sci(REC['B1']['E_f50_primary']), 'EIRP at which the primary bound is 50 per cent (W)')
m('SqETenthPrim', sci(REC['B1']['E_f10_primary']), 'EIRP at which the primary bound is 10 per cent (W)')
m('SqBandBestMed', '%.2f' % REC['B1']['median_best_band_GHz'], 'median unmasked band of the best window, the primary frequency domain (GHz)')
m('SqBandSearchMed', '%.1f' % REC['B1']['median_searched_band_GHz'], 'median searched unmasked band per system, the secondary domain (GHz)')
m('SqNqHalfFifteen', REC['B1']['n_q_ge_half_1e15'], 'systems whose primary q_i at 1e15 W is at least 0.5')
m('SqNqHalfSixteen', REC['B1']['n_q_ge_half_1e16'], 'systems whose primary q_i at 1e16 W is at least 0.5')
# --- decorrelation range (B3.1/2 and B1.6): adopted = freeze sec. 7 (unverified: x0.61 .. x1.79 below 600 GHz, x5 above)
m('SqDecLo', '%.2f' % DR['lo'], 'favourable power factor (all blocks)')
m('SqDecHiFrz', '1.79', 'adverse power factor for blocks with unverified coherence below 600 GHz (freeze)')
m('SqDecHiTen', '5', 'adverse power factor at or above 600 GHz (freeze)')
m('SqDecHiCheck', '%.2f' % DR['hi'], 'adverse factor from the check sources below 600 GHz')
m('SqULMed', sci(V['nominal']['median_UL']), 'median upper limit (W), nominal, c_vis from windows read at the star')
m('SqNLeFifteen', V['nominal']['n_le_1e15'], 'systems at or below 1e15 W, nominal')
m('SqNLeSixteen', V['nominal']['n_le_1e16'], 'systems at or below 1e16 W, nominal')
for tag, nm_ in (('fav', 'Fav'), ('frz_hi', 'Adv'), ('u133_hi', 'Chk'), ('rec_hi', 'Rec')):
    d = V[tag]
    m('SqULMed' + nm_, sci(d['median_UL']), 'median upper limit (W), decorrelation case %s (best windows re-selected)' % tag)
    m('SqNLeFifteen' + nm_, d['n_le_1e15'], 'systems at or below 1e15 W, case %s' % tag)
    m('SqFPrimFifteen' + nm_, pct(d['f_p_1e+15']), 'primary bound at 1e15 W, case %s (per cent)' % tag)
    m('SqFPrimSixteen' + nm_, pct(d['f_p_1e+16']), 'primary bound at 1e16 W, case %s (per cent)' % tag)
    m('SqFSecFifteen' + nm_, pct(d['f_s_1e+15']), 'secondary bound at 1e15 W, case %s (per cent)' % tag)
    m('SqFSecSixteen' + nm_, pct(d['f_s_1e+16']), 'secondary bound at 1e16 W, case %s (per cent)' % tag)
m('SqRecNBestBandSix', V['nominal']['n_best_band6'], 'best windows in Band 6 (record row applied x1.79 to them)')
m('SqNWinSixHundred', REC['n_windows_ge600'], 'windows used for limits at or above 600 GHz')
m('SqNBestSixHundred', V['nominal']['n_best_ge600'], 'best windows at or above 600 GHz')
d6a, d6b = abs(V['drop600']['f_p_1e+15'] - b15['f_p']), abs(V['x5above600']['f_p_1e+15'] - b15['f_p'])
m('SqSixHundredShift', '%.2g' % (100 * max(d6a, d6b, abs(V['drop600']['f_s_1e+15'] - b15['f_s']), abs(V['x5above600']['f_s_1e+15'] - b15['f_s']))),
  'largest change of either bound at 1e15 W when the >=600 GHz windows are removed or given x5 (percentage points)')
m('SqFPrimFifteenNoSix', pct(V['drop600']['f_p_1e+15']), 'primary bound at 1e15 W without the >=600 GHz windows (per cent)')
m('SqFSecFifteenNoSix', pct(V['drop600']['f_s_1e+15']), 'secondary bound at 1e15 W without them (per cent)')
if COH:
    for tag, nm_ in (('coh_nom', 'CohNom'), ('coh_lo', 'CohFav'), ('coh_hi', 'CohAdv')):
        d = V[tag]
        m('SqULMed' + nm_, sci(d['median_UL']), 'median UL, measured coherence (validated) case %s (W)' % tag)
        m('SqNLeFifteen' + nm_, d['n_le_1e15'], 'systems <= 1e15 W, case %s' % tag)
        m('SqFPrimFifteen' + nm_, pct(d['f_p_1e+15']), 'primary bound at 1e15 W, case %s (per cent)' % tag)
        m('SqFSecFifteen' + nm_, pct(d['f_s_1e+15']), 'secondary bound at 1e15 W, case %s (per cent)' % tag)
    d = V['coh_nom']
    m('SqCohNVal', d['n_validated'], 'systems whose best block has measured coherence')
    m('SqCohNUnv', d['n_unverified'], 'systems whose best block is unverified')
    m('SqCohULMedVal', sci(d['median_UL_validated']), 'median UL, validated subset (W)')
    m('SqCohULMedUnv', sci(d['median_UL_unverified']), 'median UL, unverified subset (W)')
    m('SqCohNLeVal', d['n_le_1e15_validated'], 'validated systems <= 1e15 W')
    m('SqCohNLeUnv', d['n_le_1e15_unverified'], 'unverified systems <= 1e15 W')
# --- c_vis at the star
if CV:
    m('SqCvis', '%.2f' % CV['at_star']['ratio6'], 'c_vis from the visibility-campaign windows read at the star')
    m('SqCvisLo', '%.2f' % CV['at_star']['ratio6_lo'], 'its 5 per cent point (window bootstrap)')
    m('SqCvisHi', '%.2f' % CV['at_star']['ratio6_hi'], 'its 95 per cent point')
    m('SqCvisNWin', CV['at_star']['n_windows'], 'visibility-campaign windows read at the star')
    m('SqCvisAll', '%.2f' % CV['all']['ratio6'], 'c_vis over all campaign windows (record)')
    m('SqCvisNAll', CV['all']['n_windows'], 'all visibility-campaign windows')
    m('SqCvisShiftPct', '%.1f' % (100 * (CV['at_star']['ratio6'] / CV['all']['ratio6'] - 1)), 'change of every carrier-search limit (per cent)')
# --- B3
for s_, nm_ in (('61 Vir', 'SixtyOneVir'), ('AU Mic', 'AuMic'), ('HD61005', 'HDSixOne'), ('HIP 490', 'HIPFourNinety')):
    if s_ in B3['c4_best']:
        m('SqCFour' + nm_, '%.3f' % B3['c4_best'][s_]['R'], 'early-block response factor applied to %s best window' % s_)
        m('SqCFour' + nm_ + 'Pct', '%.1f' % B3['c4_best'][s_]['raise_pct'], '... the rise of its limit (per cent)')
m('SqCFourMin', '%.2f' % B3['c4_min_any_window'], 'smallest early-block factor over all windows (not a best window)')
for n, nm_ in (('1', 'One'), ('2', 'Two'), ('4', 'Four')):
    pk = B3['peak'][n]
    m('SqPeak' + nm_, '%.2f' % pk['rbar'], 'mean peak-channel response to a tone, N = %s (sub-channel phase uniform)' % n)
    m('SqKapChan' + nm_, '%.2f' % pk['channel_part'], 'channel-response part of the class factor, 1/peak, N = %s' % n)
    m('SqKapMarg' + nm_, '%.2f' % pk['margin_part'], 'statistical-margin part, (kappa rho_N) x peak, N = %s' % n)
    m('SqKapTot' + nm_, '%.2f' % pk['factor'], 'kappa rho_N for N = %s (injections)' % n)
m('SqBenchEta', '%.1f' % B3['bench']['eta'], 'aperture efficiency of the 12 m benchmark dish')
m('SqBenchEirpLo', sci(B3['bench']['eirp_lo']), 'benchmark EIRP at the lowest best-window low edge (W)')
m('SqBenchEirpHi', sci(B3['bench']['eirp_hi']), 'benchmark EIRP at the highest best-window low edge (W)')
o2 = [o for o in B3['off_top_arcsec'] if o[0] != 'eps Eri'][0]
m('SqOffMaxArcsec', '%.1f' % o2[2], 'largest offset from the pointing centre of a window used for a limit, epsilon Eri apart (arcsec)')
m('SqOffMaxFrac', '%.2f' % o2[3], '... as a fraction of the primary-beam FWHM')
m('SqOffInjArcsec', '%.2f' % B3['off_inj_max_arcsec'], 'largest offset of the visibility injections (arcsec)')
m('SqNSysBeyondInj', len(B3['systems_beyond_inj']), 'systems with a limit window farther off centre than the injections reached')
bb = B3['bright']
m('SqACenANBlk', bb['alpha Cen A']['n_eb'], 'blocks searched toward alpha Cen A')
m('SqACenBNBlk', bb['alpha Cen B']['n_eb'], 'blocks searched toward alpha Cen B')
m('SqSiriusOffLo', '%.1f' % bb['Sirius A']['off_lo'], 'Sirius A offset from the pointing centre, smallest (arcsec)')
m('SqSiriusOffHi', '%.1f' % bb['Sirius A']['off_hi'], 'Sirius A offset, largest (arcsec)')
m('SqACenOffLo', '%.1f' % min(bb['alpha Cen A']['off_lo'], bb['alpha Cen B']['off_lo']), 'alpha Cen A/B offsets, smallest (arcsec)')
m('SqACenOffHi', '%.1f' % max(bb['alpha Cen A']['off_hi'], bb['alpha Cen B']['off_hi']), 'alpha Cen A/B offsets, largest (arcsec)')
if B3['acen_A_only_info']:
    a0 = B3['acen_A_only_info'][0]
    m('SqACenAOnlyBand', a0['band'], 'band of the alpha Cen block that holds A only')
    m('SqACenAOnlyDate', a0['date'], 'date of that block')
m('SqProxStackZMax', '%.1f' % B3['prox_stack']['z_star_max'], 'largest stacked statistic at Proxima Cen over the stack intervals')
m('SqProxStackNBlk', B3['prox_stack']['N'][0], 'blocks in the Proxima stack')
fx = B3['flux']
m('SqFluxNStar', fx['dof'], 'main-sample stars in the continuum check')
m('SqFluxMed', '%.2f' % fx['median'], 'median ratio ours/published')
m('SqFluxLo', '%.2f' % fx['lo'], 'smallest ratio'); m('SqFluxHi', '%.2f' % fx['hi'], 'largest ratio')
m('SqFluxChi', '%.0f' % fx['chi2_vs1'], 'chi^2 of the ratios about 1 with their errors')
m('SqFluxSigPct', '%.0f' % (100 * fx['sig_int']), 'extra scatter beyond the errors, 1 sigma in ln(ratio) (per cent)')
m('SqFluxSigLoPct', '%.0f' % (100 * fx['sig_int_lo']), '... 68 per cent interval, low'); m('SqFluxSigHiPct', '%.0f' % (100 * fx['sig_int_hi']), '... high')
m('SqFluxFacLo', '%.2f' % fx['fac_lo'], 'flux-scale factor, low (exp(-sigma))'); m('SqFluxFacHi', '%.2f' % fx['fac_hi'], 'high')
# --- A4
m('SqNWinNotStar', A4['n_not_at_star'], 'fine-channel windows not read at the star')
m('SqNWinNotStarResp', A4['not_at_star_by_reason'].get('excluded (response < 0.5)', 0), '... response below 0.5')
m('SqNWinNotStarRead', A4['not_at_star_by_reason'].get('excluded (not re-extracted)', 0), '... read away from the star')
m('SqInjNotStar', thou(A4['inj_not_at_star']), 'carriers injected into them (used by no statistic)')
m('SqNWinAtStar', A4['n_at_star'], 'fine-channel windows read at the star')
m('SqInjAtStar', thou(A4['inj_at_star']), 'carriers injected into the windows read at the star')
m('SqNWinAtStarNoLim', A4['n_at_star_no_limit'], 'windows read at the star whose recovery never reaches 90 per cent (no limit)')
m('SqNValNotStar', A4['validation_not_at_star'], 'visibility-campaign windows not read at the star')
Lg = A4['ledger']
m('SqBlkScope', Lg['scope'], 'blocks the archive query returned'); m('SqBlkNotSearched', Lg['not_searched'], 'never searched')
m('SqBlkSearched', Lg['searched_in_scope'], 'searched (scope minus not searched)')
m('SqBlkTableOne', Lg['table1_rows'], 'blocks in the main-sample and check-data rows of the data-set table')
m('SqBlkWithheld', Lg['epseri_withheld'], 'epsilon Eri Band 6 blocks searched but in no data set')
m('SqBlkNoExport', Lg['no_export'], 'blocks searched in which no window reached an export')
m('SqBlkOutScope', Lg['outside_scope'], 'processed blocks outside the scope query')
m('SqCmNRow', A4['cm_rows'], 'stars in the centimetre comparison table')
m('SqCmNBright', A4['cm_n_bright'], 'of them bright stars without a Gaia parallax')
m('SqCmNBrightSys', A4['cm_n_bright_systems'], '... in this many systems')
m('SqNLimOutMain', A4['n_limits_outside_main'], 'bright-star limits from blocks outside the main sample')
m('SqNLimBright', len(A4['bright_limit_windows']), 'limits from the bright-star data (one Sirius A block is also a main-sample block)')
m('SqBrightLimTMax', '%.2f' % max(x[3] for x in A4['bright_limit_windows']), 'largest statistic at the star in a window that sets a bright-star limit')

# ====================================================================== write
if FAIL:
    print('FAILED: ' + ' '.join(FAIL))
os.makedirs(os.path.dirname(OUT_TEX), exist_ok=True)
with open(OUT_TEX, 'w') as fh:
    fh.write('%% survey_numbers_round4230.tex -- GENERATED by s1_r42.py (r42 WP S1: occurrence limit, decorrelation range, '
             'consistency, bookkeeping). Do not hand-edit.\n')
    for k, (v, mean) in MAC.items():
        fh.write('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%% %s\n' % (k, k, v, mean))
REC['macros'] = {k: v for k, (v, _) in MAC.items()}
REC['inputs'] = dict(handoff=HAND, channels=CHF, coherence=ARGS.coherence, record=RECORD)
json.dump(REC, open(OUT_JSON, 'w'), indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else (sorted(o) if isinstance(o, set) else str(o)))

# ====================================================================== figure (WP-B1.9): replaces r2_limits_r40.pdf
if not ARGS.nofig:
    try:
        import figs_r38 as FG
        import matplotlib.pyplot as plt
        FG.style()
        ARE = FG.numval(FG.tv('AreciboW'))
        LIT = json.load(open(FG.path_in(os.path.join('r39inputs', 'T4', 'literature_T4.json'))))
        E = np.logspace(13, 17.3, 400)
        fig, ax = plt.subplots(1, 2, figsize=(7.0, 2.5))
        a = ax[0]
        ulv = lambda conv: np.sort([unit(best_window(s, conv), conv) * F(best_window(s, conv)['m6']) for s in MAINSYS])
        cnt = lambda v: np.searchsorted(v, E, side='right')
        a.fill_between(E, cnt(ulv(('freeze', 'hi'))), cnt(ulv(('record', 'lo'))), step='post', color=FG.BLUE, alpha=0.18, lw=0,
                       label='decorrelation range')
        a.step(E, cnt(ulv(NOM)), where='post', color=FG.BLUE, label='upper limit (best window)')
        a.axvline(ARE, color=FG.BLACK, ls=':', lw=0.7); a.axvline(1e15, color=FG.BLACK, ls=':', lw=0.7)
        a.text(ARE * 1.15, 0.93 * N, 'Arecibo\nradar', fontsize=6.8, va='top')
        a.set_xscale('log'); a.set_xlim(1e13, 1e17); a.set_ylim(0, N + 2)
        a.set_xlabel('EIRP (W)'); a.set_ylabel('systems at or below this EIRP')
        a.legend(loc='lower right'); a.set_title('(a) upper limits, %d systems' % N, loc='left')
        b = ax[1]
        Ep = np.array([r['E'] for r in CURVE])
        cl = lambda k: np.minimum([r[k] for r in CURVE], 1.0)
        b.fill_between(Ep, cl('f_p_rec_lo'), cl('f_p_frz_hi'), color=FG.BLUE, alpha=0.18, lw=0, label='decorrelation range')
        b.plot(Ep, cl('f_p_nom'), color=FG.BLUE, label='best window, one epoch')
        b.plot(Ep, cl('f_s_nom'), color=FG.BLUE, ls='--', lw=0.9, label='epochs combined at fixed frequency')
        b.axhline(FLOOR, color=FG.GREY, ls=':', lw=0.8)
        b.text(8e16, FLOOR * 1.12, 'floor for %d systems' % N, fontsize=6.8, ha='right', va='bottom')
        for k, (f, e) in LIT['price2020']['prevalence'].items():
            b.plot([e], [f], {'GBT_L': 'o', 'GBT_S': 's', 'Parkes_10cm': '^'}[k], mfc='none', mec=FG.BLACK, ms=4,
                   label='Price+20 %s' % k.replace('_', ' ').replace('10cm', '10 cm'))
        b.set_xscale('log'); b.set_yscale('log'); b.set_xlim(1e12, 1e17); b.set_ylim(3e-4, 1.0)
        b.set_xlabel('EIRP (W)'); b.set_ylabel('occurrence probability (95 per cent upper limit)')
        b.legend(loc='lower right'); b.set_title('(b) upper limit on the occurrence probability', loc='left')
        fig.tight_layout()
        FG.save(fig, 's1_limits_r42%s.pdf' % SUF, width='text')
        if FG.FAIL:
            FAIL.append('figure:' + ' '.join(FG.FAIL))
    except ImportError as e:
        print('  figure skipped:', e)
print('s1_r42: %d macros -> %s' % (len(MAC), OUT_TEX))
if FAIL:
    print('FAILED: ' + ' '.join(FAIL))
    sys.exit(1)
print('ALL CHECKS PASS')
