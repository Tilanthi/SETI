#!/usr/bin/env python3
r"""t4_prev_r39.py -- round 3941.  r39 T4 / PLAN N2 (+ extra C2x): PREVALENCE LIMIT, FIGURES OF MERIT, HAYSTACK.

1. PREVALENCE.  What fraction f of the observed systems could host a continuous carrier of power E, aimed at us
   while ALMA watched, outside the line mask?  For system i, c_i(E) is the chance that such a carrier, at a
   frequency drawn uniformly from the stellar-frame band searched toward i (fine windows, mask removed), would
   have reached the clean threshold T >= 6 in at least one window covering that frequency:
       c_i(E) = < 1 - prod_w [1 - F6(E / P_w)] >_nu ,
   F6 the pooled injection curve at T >= 6 (t4_clean_r39.json, the 49 injected windows), P_w the window's
   effective trigger power (its EIRP_90 / k(5), all applied terms included), the product over the windows
   covering nu (different blocks: independent noise).  With f the fraction of systems hosting one, the chance of
   seeing none is prod_i (1 - f c_i); the 95 per cent upper limit f95(E) solves prod_i (1 - f c_i) = 0.05
   (the Poisson form -ln 0.05 / sum c_i is printed beside it).  Definition B, a transmitter anywhere between
   114.0 and 873.1 GHz: the mean number per system n95 = -ln 0.05 / sum_i c_i B_i / W.
2. CWTFM (Enriquez et al. 2017, Eq. 11): zeta_AO EIRP / (N_star nu_rel), zeta_AO = 1000 * 0.5 / 1e13 W
   (CWTFM = 1 at EIRP = 1e13 W, nu_rel = 1/2, N = 1000).  EIRP: the clean-threshold limit (median system, and
   the least sensitive system, the analogue of the farthest-star EIRP Enriquez and Price use); N_star nu_rel:
   the summed per-system fractional bandwidth (as cwtfm_r17.py) and the literature convention (N x union /
   midpoint).  Literature: Enriquez 0.85 (their Table 3), Price 2020 GBT = 0.85 / 6.95 (their Sec. 5.2),
   Margot 2023 as occurrence_v399.json computes it.
3. HAYSTACK (Wright et al. 2018): the analytic 8D search fraction of Wright et al.'s released calculator
   (shbhuk/SETI_haystack v1.0, haystack_fraction_calculator.py, ported verbatim into hay_fraction() below,
   astropy units replaced by SI floats), with THEIR boundaries (EIRP 1e13 W, 10 kpc, 4 pi, 10 MHz-115 GHz,
   20 MHz, 1 yr) and their convention for the sensitivity (threshold x 1 sigma, here the bare 5 sigma trigger)
   and sky coverage (1.22 lambda/D disc per target).  Each spectral window is one search (its own band clipped
   to the haystack's frequency boundary, channel, 5 sigma, on-source time, dish); the survey fraction is the
   sum, as Wright et al. sum surveys.  H1 reproduces their Breakthrough Listen value 3.8e-19.  Beside it, the
   same with the frequency axis extended to 950 GHz (ALMA's upper edge), stated as an extension.

    python3 t4_prev_r39.py [--drive N]     N in 1..5

  P1 c_i -> 1 for every system as E grows, and f95 at the largest E equals the binomial floor for 57 systems (drive 1)
  P2 c_i is non-decreasing in E for every system (drive 2)
  H1 the ported calculator reproduces Wright et al.'s Breakthrough Listen fraction (3.8e-19 to 2 %) (drive 3)
  H2 with Wright's boundaries only windows below 115 GHz contribute (drive 4)
  W1 the CWTFM normalisation gives 1 at (1e13 W, 1/2, 1000) and reproduces cwtfm_r17's uniform product (drive 5)
"""
import collections
import json
import math
import os
import statistics as st
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
# r39-I (macrosyn R2-M2): this program writes numbers/survey_numbers_round3941.tex
ROUND = 3941
C_KMS = 299792.458
DRIVE = None
if '--drive' in sys.argv:
    DRIVE = int(sys.argv[sys.argv.index('--drive') + 1])
SUF = '' if DRIVE is None else '_drive%d' % DRIVE
OUT_TEX = os.path.join(HERE, 'numbers/survey_numbers_round%d%s.tex' % (ROUND, SUF))
OUT_JSON = os.path.join(HERE, 't4_prev_r39%s.json' % SUF)
OUT, FAIL = [], []


def m(k, v):
    assert k.isalpha() and k.startswith('Qg'), k
    assert not any(x.startswith('\\newcommand{\\%s}' % k) for x in OUT), k
    OUT.append('\\newcommand{\\%s}{%s}' % (k, v))


def ck(label, ok, detail=''):
    print('  %-74s %s  %s' % (label[:74], 'PASS' if ok else 'FAIL', detail))
    if not ok:
        FAIL.append(label.split()[0])


def sci(x, nd=1):
    e = int(math.floor(math.log10(x)))
    mnt = x / 10.0 ** e
    if round(mnt, nd) >= 10:
        mnt, e = mnt / 10.0, e + 1
    return '%.*f\\times10^{%d}' % (nd, mnt, e)


def pct(x):
    return ('%.1f' % (100 * x)) if x < 0.1 else ('%.0f' % (100 * x))


CL = json.load(open(os.path.join(HERE, 't4_clean_r39.json')))
AMPS = np.array([0.0] + CL['amps'])
F6 = np.array([0.0] + CL['curve6'])
assert np.all(np.diff(F6) >= -0.02), F6        # recovery rises with power (tone noise only)
F6 = np.maximum.accumulate(F6)                  # monotone envelope of the measured curve (changes < 2 %)


def f6(x):
    return np.interp(x, AMPS, F6, left=0.0, right=F6[-1])


UNION = json.load(open(os.path.join(HERE, 'unmask_r26.json')))['mask_intervals']
# D-SIGN (t4_clean_r39 carries each window's basis): only windows still read at the star (included), of systems with
# a valid carrier-search limit; the limits are the D-SIGN ones (re-extracted x noise ratio, or L/R)
WIN_PRE = [w for w in CL['windows'] if w['cls'] == 'A' and w['eligible'] and not w['position_conditional']]
_VALID = {s for s in CL['systems'].get('valid_list', [])}
WIN = [w for w in WIN_PRE if w['included'] and w['system'] in _VALID]
SYSTEMS = sorted({w['system'] for w in WIN})
BIN_GHZ = 0.001


def stellar(w):
    vb = w['v_bary_kms'] or 0.0
    vs = w['v_sys_kms'] or 0.0
    fac = (1.0 - vb / C_KMS) * (1.0 + vs / C_KMS)
    return w['flo'] * fac, w['fhi'] * fac


# per system: frequency bins (stellar frame) covered outside the mask, and the windows covering each
GRIDS = {}
for s in SYSTEMS:
    ws = [w for w in WIN if w['system'] == s]
    iv = [stellar(w) for w in ws]
    lo = min(a for a, b in iv)
    hi = max(b for a, b in iv)
    nb = int(math.ceil((hi - lo) / BIN_GHZ))
    centres = lo + (np.arange(nb) + 0.5) * BIN_GHZ
    masked = np.zeros(nb, bool)
    for a, b in UNION:
        if b < lo or a > hi:
            continue
        masked |= (centres >= a) & (centres <= b)
    cov = np.zeros((len(ws), nb), bool)
    for j, (a, b) in enumerate(iv):
        cov[j] = (centres >= a) & (centres < b)
    keep = cov.any(axis=0) & ~masked
    GRIDS[s] = dict(cov=cov[:, keep], p=np.array([w['p_trig_eff'] for w in ws]), n_bins=int(keep.sum()))
B_SYS = {s: GRIDS[s]['n_bins'] * BIN_GHZ for s in SYSTEMS}


def c_sys(s, E):
    g = GRIDS[s]
    det = f6(E / g['p'])                              # per window
    miss = np.where(g['cov'], (1.0 - det)[:, None], 1.0).prod(axis=0)
    return float((1.0 - miss).mean()) if g['n_bins'] else 0.0


def f95_exact(c):
    c = np.asarray([x for x in c if x > 0])
    if c.size == 0:
        return float('inf')
    lo, hi = 0.0, 1.0 / c.max()
    if np.prod(1.0 - hi * c) > 0.05:
        return float('inf')
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if np.prod(1.0 - mid * c) > 0.05:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


EGRID = np.logspace(13, 18, 101)
CURVE = []
CI = {s: [] for s in SYSTEMS}
for E in EGRID:
    c = [c_sys(s, E) for s in SYSTEMS]
    for s, x in zip(SYSTEMS, c):
        CI[s].append(x)
    sc = sum(c)
    scb = sum(x * B_SYS[s] for s, x in zip(SYSTEMS, c))
    CURVE.append(dict(E=float(E), sum_c=sc, f95=f95_exact(c), f95_poisson=(-math.log(0.05) / sc) if sc else None,
                      n95_per_system_wide=(-math.log(0.05) / (scb / (873.1 - 114.0))) if scb else None,
                      sum_cB_GHz=scb))
if DRIVE == 2:
    CI[SYSTEMS[0]][50] = CI[SYSTEMS[0]][49] - 0.1
_nonmono = [s for s in SYSTEMS if any(b < a - 1e-12 for a, b in zip(CI[s], CI[s][1:]))]
ck('P2 every system\'s recovery chance rises with power', not _nonmono, _nonmono[:3])
N = len(SYSTEMS)
FLOOR = 1.0 - 0.05 ** (1.0 / N)
_last = CURVE[-1]['f95'] if DRIVE != 1 else CURVE[-1]['f95'] * 1.2
ck('P1 at the largest power every system is fully covered and f95 is the binomial floor for N systems',
   all(CI[s][-1] > 0.999 for s in SYSTEMS) and abs(_last / FLOOR - 1) < 1e-3,
   '%d systems; f95 %.5f vs floor %.5f; min c %.4f' % (N, _last, FLOOR, min(CI[s][-1] for s in SYSTEMS)))


def at(E, key):
    return float(np.interp(math.log10(E), np.log10(EGRID), [c[key] if c[key] is not None and math.isfinite(c[key])
                                                             else 1e9 for c in CURVE]))


def e_at_f(fwant):
    """smallest E at which f95 <= fwant (log-interpolated)."""
    for a, b in zip(CURVE, CURVE[1:]):
        if a['f95'] > fwant >= b['f95']:
            la, lb = math.log10(a['E']), math.log10(b['E'])
            return 10 ** (la + (fwant - a['f95']) * (lb - la) / (b['f95'] - a['f95']))
    return None


F95_15, F95_16 = at(1e15, 'f95'), at(1e16, 'f95')
E_HALF = e_at_f(0.5)
E_TENTH = e_at_f(0.1)
B_TOT = sum(B_SYS.values())
N95_WIDE_HI = CURVE[-1]['n95_per_system_wide']
print('  f95(1e15) %.3f  f95(1e16) %.3f  floor %.4f; E(f95=0.5) %s, E(f95=0.1) %s; B total %.1f GHz (median %.2f); '
      'wide-band n95 at max power %.1f per system'
      % (F95_15, F95_16, FLOOR, E_HALF, E_TENTH, B_TOT, st.median(B_SYS.values()), N95_WIDE_HI))

# ------------------------------------------------------------------ 2. CWTFM
OCC = json.load(open(os.path.join(HERE, 'occurrence_v399.json')))
ZETA = float(OCC['zeta_AO'])
_zeta_chk = ZETA * 1e13 / (1000 * 0.5) if DRIVE != 5 else 1.1
CW17 = json.load(open(os.path.join(HERE, 'cwtfm_r17.json')))


def union(iv):
    out = 0.0
    lo = hi = None
    for a, b in sorted(iv):
        if lo is None:
            lo, hi = a, b
        elif a <= hi:
            hi = max(hi, b)
        else:
            out += hi - lo
            lo, hi = a, b
    return out + (hi - lo if lo is not None else 0.0)


BY = collections.defaultdict(list)
for w in WIN:
    BY[w['system']].append((w['flo'], w['fhi']))
SIGMA = sum(union(iv) / (0.5 * (min(a for a, b in iv) + max(b for a, b in iv))) for iv in BY.values())
_BYP = collections.defaultdict(list)
for w in WIN_PRE:
    _BYP[w['system']].append((w['flo'], w['fhi']))
SIGMA_PRE = sum(union(iv) / (0.5 * (min(a for a, b in iv) + max(b for a, b in iv))) for iv in _BYP.values())
_ALLP = [(w['flo'], w['fhi']) for w in WIN_PRE]
UNIFORM_PRE = len(_BYP) * union(_ALLP) / (0.5 * (min(a for a, b in _ALLP) + max(b for a, b in _ALLP)))
ALL = [(w['flo'], w['fhi']) for w in WIN]
NU_MID = 0.5 * (min(a for a, b in ALL) + max(b for a, b in ALL))
UNIFORM = N * union(ALL) / NU_MID
ck('W1 the normalisation gives CWTFM = 1 at (1e13 W, 1/2, 1000) and the band terms reproduce cwtfm_r17',
   abs(_zeta_chk - 1) < 1e-12 and abs(SIGMA_PRE / CW17['sigma_nu_rel'] - 1) < 1e-9
   and abs(UNIFORM_PRE / CW17['uniform_product'] - 1) < 1e-9 and SIGMA <= SIGMA_PRE,
   'zeta %.3g; on the published window set sum nu_rel %.4f (r17 %.4f), uniform %.3f (r17 %.3f); D-SIGN %.4f / %.3f'
   % (ZETA, SIGMA_PRE, CW17['sigma_nu_rel'], UNIFORM_PRE, CW17['uniform_product'], SIGMA, UNIFORM))
SYSLIM = {}
for w in WIN:
    SYSLIM[w['system']] = min(SYSLIM.get(w['system'], 1e99), w['eclean'])
EMED = CL['systems']['median_clean']
EWORST = CL['systems']['worst']
assert abs(st.median(SYSLIM.values()) / EMED - 1) < 0.05, (st.median(SYSLIM.values()), EMED)
# r40-I: the CWTFM on the per-window upper limits of r40 WP R2 (r40_limits.py): median and least sensitive system of
#   R2's summary systems, N nu_rel summed over the fine windows R2 reads at the star for those systems
import r40_limits as _R40  # noqa: E402
EMED, EWORST = _R40.median_ul(), _R40.worst_ul()
_HS = _R40.headline()
_BY40 = collections.defaultdict(list)
for _w in _R40.windows():
    if _w['system'] in _HS:
        _BY40[_w['system']].append((float(_w['nu_lo_GHz']), float(_w['nu_hi_GHz'])))
assert set(_BY40) == set(_HS), ('CW40 systems without a window', sorted(set(_HS) - set(_BY40)))
SIGMA = sum(union(iv) / (0.5 * (min(a for a, b in iv) + max(b for a, b in iv))) for iv in _BY40.values())
_ALL40 = [x for iv in _BY40.values() for x in iv]
UNIFORM = len(_BY40) * union(_ALL40) / (0.5 * (min(a for a, b in _ALL40) + max(b for a, b in _ALL40)))
CW = dict(med_sum=ZETA * EMED / SIGMA, worst_sum=ZETA * EWORST / SIGMA,
          med_uniform=ZETA * EMED / UNIFORM, worst_uniform=ZETA * EWORST / UNIFORM)
LIT = dict(Enriquez2017=0.85, Price2020_GBT=0.85 / 6.95, Margot2023=OCC['Margot2023_CWTFM_computed_here']['CWTFM'])
print('  CWTFM %s; literature %s' % ({k: '%.3g' % v for k, v in CW.items()}, {k: '%.3g' % v for k, v in LIT.items()}))


# ------------------------------------------------------------------ 3. HAYSTACK (Wright et al. 2018 calculator, ported)
JY = 1e-26
LYR = 9.4607304725808e15
YR = 365.25 * 86400.0
CLIGHT = 299792458.0
HAY = dict(dmax=32600 * LYR, P_min=1e13, f_min=10e6, f_max=115e9, tmax=20e6, t_upper=1.0 * YR, omega_max=4 * math.pi)


def hay_fraction(time_s, band_lo_Hz, band_hi_Hz, sens_Jy, chan_Hz, fpol, n_targets, diam_m, sky_deg2=0.0, hay=HAY):
    """haystack_fraction_calculator.py v1.0 (Wright et al. 2018), verbatim arithmetic in SI floats."""
    total_scan = time_s
    c = chan_Hz
    band_max, band_min = band_hi_Hz, band_lo_Hz
    P_min, f_max, f_min, tmax = hay['P_min'], hay['f_max'], hay['f_min'], hay['tmax']
    t_upper, dmax, omega_max = hay['t_upper'], hay['dmax'], hay['omega_max']
    mean_band_wavelength = CLIGHT / ((band_max + band_min) / 2)
    i = band_max - band_min
    phi = sens_Jy * JY * c
    s = 1 / phi
    P0 = P_min / (4 * np.pi)
    if sky_deg2 <= 0:
        diff_angle = 1.22 * mean_band_wavelength / diam_m
        omega = 2 * np.pi * (1 - np.cos(diff_angle / 2)) * n_targets
        omega = min(omega, 4 * np.pi)
    else:
        omega = sky_deg2 / ((180 / np.pi) ** 2)
    tcrit_dmax3 = c * P0 * P0 * s * s / dmax ** 4
    tcrit_dmax5 = np.sqrt(c * i) * P0 * s / (dmax * dmax)
    d1upper = min(dmax, np.sqrt(P0 * s))
    t1upper = min(tmax, c)
    d2upper = max(dmax, np.sqrt(P0 * s))
    t2upper = min(tmax, c)
    t3mid = max(c, min(tcrit_dmax3, tmax, i))
    t3upper = max(c, min(i, tmax))
    t4mid, t4upper = t3mid, t3upper
    t5mid = max(i, min(tcrit_dmax5, tmax))
    t5upper = max(tmax, i)
    t6mid, t6upper = t5mid, t5upper
    V1 = - (((d1upper ** 5) * t1upper * (-14 * P0 * i * s + 5 * (d1upper ** 2) * t1upper
                                         - 7 * P0 * s * t1upper)) / (70 * P0 * P0 * s))
    V2 = i * s * t2upper / 3 * ((d2upper ** 3) - (np.sqrt(P0 * s) ** 3))
    V3a = ((dmax ** 5) / (70 * P0 * P0 * s)) * (- 7 * P0 * s * (c * c - t3mid * t3mid) + 14 * P0 * i * s * (t3mid - c)
                                                + 4 * dmax * dmax * (c * c - (t3mid ** (5 / 2) / np.sqrt(c))))
    V3b1 = (4 * c ** (5 / 4) * s * (P0 * s) ** (3 / 2)) / (105 * (t3mid * t3upper) ** (1 / 4))
    V3b2 = 21 * i * (t3upper ** (1 / 4) - t3mid ** (1 / 4)) + 2 * (t3mid * t3upper) ** (1 / 4) * (
        t3upper ** (3 / 4) - t3mid ** (3 / 4))
    V3 = V3a + V3b1 * V3b2
    V4 = ((np.sqrt(c) * i * s) / 3) * ((c ** (3 / 4) * (P0 * s) ** (3 / 2)) * (-4 / (t4mid ** (1 / 4))
                                                                            + 4 / (t4upper ** (1 / 4)))
                                       - 2 * dmax ** 3 * (np.sqrt(t4mid) - np.sqrt(t4upper)))
    V5a = (1 / 210) * ((42 * (dmax ** 5) * i * (t5mid - i)) / P0 + (3 * (5 * (dmax ** 7) * np.sqrt(c * i)
                                                                        - 7 * c * P0 * s * dmax ** 5)
                                                                   * (i * i - t5mid * t5mid)) / (c * P0 * P0 * s))
    V5b = (1 / 210) * 4 * s * (c * i) ** (5 / 4) * (((P0 * s) / (t5mid * t5upper)) ** (3 / 2)) * (
        2 * i * (t5upper ** (3 / 2) - t5mid ** (3 / 2)) + 21 * t5mid * t5upper * (t5upper ** (1 / 2) - t5mid ** (1 / 2)))
    V5 = V5a + V5b
    V6 = ((np.sqrt(c * i) * s) / 3) * ((c * i) ** (3 / 4) * (P0 * s) ** (3 / 2) * ((-2 / np.sqrt(t6mid))
                                                                                  + (2 / np.sqrt(t6upper)))
                                       + dmax ** 3 * (t6upper - t6mid))
    V_scanned_6d = (V1 + V2 + V3 + V4 + V5 + V6) * omega
    V_total_6d = (dmax ** 5 / (5 * P0)) * tmax * abs(f_max - f_min) * omega_max
    if total_scan > t_upper:
        total_scan = t_upper
    return (V_scanned_6d * total_scan * fpol) / (V_total_6d * t_upper)


BL = hay_fraction(300, 1.1e9, 1.9e9, 17, 2.7, 1, 692, 100, sky_deg2=10.6)
if DRIVE == 3:
    BL *= 1.1
ck('H1 the ported calculator reproduces Wright et al.\'s Breakthrough Listen 8D fraction 3.8e-19',
   abs(BL / 3.8e-19 - 1) < 0.02, '%.4g' % BL)

ALLWIN = [w for w in CL['windows'] if w['included']]   # every window still read at the star (D-SIGN), fine and coarse


def survey_fraction(hay, fine_only=False, sens='bare'):
    tot, nwin, contrib = 0.0, 0, []
    for w in ALLWIN:
        if fine_only and w['cls'] != 'A':
            continue
        lo, hi = max(w['flo'] * 1e9, hay['f_min']), min(w['fhi'] * 1e9, hay['f_max'])
        if hi <= lo:
            continue
        diam = 7.0 if w['array'] == '7m' else 12.0
        sJy = w['smin_mJy'] / 1000.0 * w['dsign_factor']      # L/R windows: the trigger at the star is 1/R higher
        if sens == 'clean':
            if w['cls'] != 'A':
                continue
            sJy = w['eclean'] / (4 * math.pi * (w['dist_pc'] * 3.0856775814913673e16) ** 2) / w['chanw_Hz'] / JY
        fr = hay_fraction(w['on_source_s'], lo, hi, sJy, w['chanw_Hz'], 1.0, 1, diam, hay=hay)
        tot += fr
        nwin += 1
        contrib.append((fr, w['star'], w['eb'], w['flo']))
    return tot, nwin, sorted(contrib, reverse=True)[:5]


H_W, N_W, TOP_W = survey_fraction(HAY)
H_WF, N_WF, _ = survey_fraction(HAY, fine_only=True)
HAY_EXT = dict(HAY, f_max=950e9)
H_X, N_X, TOP_X = survey_fraction(HAY_EXT)
H_XF, N_XF, _ = survey_fraction(HAY_EXT, fine_only=True)
H_XC, _, _ = survey_fraction(HAY_EXT, fine_only=True, sens='clean')
BL_X = hay_fraction(300, 1.1e9, 1.9e9, 17, 2.7, 1, 692, 100, sky_deg2=10.6, hay=HAY_EXT)
_below = [w for w in ALLWIN if w['flo'] * 1e9 < HAY['f_max']]
if DRIVE == 4:
    N_W += 1
ck('H2 with Wright\'s boundaries exactly the windows starting below 115 GHz contribute',
   N_W == len(_below), '%d windows contribute, %d start below 115 GHz' % (N_W, len(_below)))
print('  haystack: Wright boundaries %.3g (%d windows; fine %.3g, %d); extended to 950 GHz %.3g (%d; fine %.3g; '
      'fine at the clean limit %.3g); BL in the extended haystack %.3g; Wright total of all searches 6.0e-18'
      % (H_W, N_W, H_WF, N_WF, H_X, N_X, H_XF, H_XC, BL_X))

# ------------------------------------------------------------------ write
if FAIL:
    print('FAILED: ' + ' '.join(FAIL))
    raise SystemExit(1)
if DRIVE is not None:
    print('drive %d did not fire' % DRIVE)
    raise SystemExit(1)
m('QgPrevNSys', '%d' % N)
m('QgPrevFloorPct', pct(FLOOR))
m('QgPrevFifteenPct', pct(F95_15))
m('QgPrevSixteenPct', pct(F95_16))
# r39-I (E1 M6): the description of the estimator in numbers -- the summed per-system detection probability c_i at
#   1e15 and 1e16 W (the effective number of systems the bound rests on), and the number of systems with c_i > 0.5
m('QgPrevSumCFifteen', '%.1f' % at(1e15, 'sum_c'))
m('QgPrevSumCSixteen', '%.1f' % at(1e16, 'sum_c'))
m('QgPrevNHalfFifteen', '%d' % sum(1 for s_ in SYSTEMS if c_sys(s_, 1e15) > 0.5))
m('QgPrevEhalf', sci(E_HALF) if E_HALF else '--')
m('QgPrevEtenth', sci(E_TENTH) if E_TENTH else '--')
m('QgPrevBandTotGHz', '%.0f' % B_TOT)
m('QgPrevBandMedGHz', '%.1f' % st.median(B_SYS.values()))
m('QgPrevWideNper', '%.0f' % N95_WIDE_HI)
m('QgCwMed', '%.2g' % CW['med_sum'] if CW['med_sum'] < 1e3 else sci(CW['med_sum']))
m('QgCwWorst', sci(CW['worst_sum']))
m('QgCwMedUniform', sci(CW['med_uniform']) if CW['med_uniform'] >= 1e3 else '%.0f' % CW['med_uniform'])
m('QgCwEnriquez', '%.2f' % LIT['Enriquez2017'])
m('QgCwPrice', '%.2f' % LIT['Price2020_GBT'])
m('QgCwRatioEnriquez', sci(CW['med_sum'] / LIT['Enriquez2017']))
m('QgHayWright', sci(H_W))
m('QgHayWrightNWin', '%d' % N_W)
m('QgHayExt', sci(H_X))
m('QgHayExtFine', sci(H_XF))
m('QgHayBL', sci(BL))
m('QgHayExtFmaxGHz', '%.0f' % (HAY_EXT['f_max'] / 1e9))
os.makedirs(os.path.dirname(OUT_TEX), exist_ok=True)
with open(OUT_TEX, 'w') as fh:
    fh.write('%% generated by t4_prev_r39.py, round %d -- r39 T4 N2 prevalence, CWTFM, haystack\n' % ROUND)
    fh.write('\n'.join(OUT) + '\n')
json.dump(dict(generated_by='t4_prev_r39.py', round=ROUND, n_systems=N, floor=FLOOR, f95_1e15=F95_15,
               f95_1e16=F95_16, e_f95_half=E_HALF, e_f95_tenth=E_TENTH, band_GHz_by_system=B_SYS, band_total_GHz=B_TOT,
               curve=CURVE, c_by_system={s: dict(zip(['%.4g' % e for e in EGRID], CI[s])) for s in SYSTEMS},
               cwtfm=CW, cwtfm_inputs=dict(zeta=ZETA, sum_nu_rel=SIGMA, uniform=UNIFORM, e_med=EMED, e_worst=EWORST),
               cwtfm_literature=LIT,
               haystack=dict(boundaries_wright=HAY, bl_check=BL, wright_all=H_W, wright_all_nwin=N_W,
                             wright_fine=H_WF, ext_fmax_Hz=HAY_EXT['f_max'], ext_all=H_X, ext_all_nwin=N_X,
                             ext_fine=H_XF, ext_fine_clean=H_XC, bl_in_ext=BL_X,
                             top_wright=TOP_W, top_ext=TOP_X,
                             wright_sum_all_searches=6.0e-18, bl_wright=3.8e-19)),
          open(OUT_JSON, 'w'), indent=1, sort_keys=True)
print('t4_prev_r39: -> %s' % OUT_TEX)
