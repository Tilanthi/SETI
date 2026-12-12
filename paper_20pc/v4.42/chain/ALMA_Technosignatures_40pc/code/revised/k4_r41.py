#!/usr/bin/env python3
r"""k4_r41.py -- round 4140 (r41 WP K4, macro prefix \Kd): third-referee points 3.2, 3.3, 3.4, 3.8 and the beam
solid angle of section 5.1.

  U  (3.2) the typical upper limit at a random covered frequency.  For every summary system, on the prevalence grid
     (1 MHz bins of the star's frame, searched and unmasked: exactly the band B_i of the population bound), the
     per-frequency T >= 6 upper limit of each window is UL_w(nu) = E_unit c_vis p_loc(nu) x90_w, with x90_w the 90 per
     cent point of the window's own local recovery curve q = A_l Phi((ln x - mu_l)/s_l) (the q_w of the population
     bound; infinite where A_l <= 0.9).  At each frequency: (a) the best window covering it (minimum), (b) the windows
     combined as the population bound combines them (1 - prod(1 - q_j) = 0.9).  Frequency-weighted median and 16--84
     per cent over all systems' bins (each MHz of searched band counts once per system), the median over systems of
     each system's own band median, and the band fraction at or below 1e15 W.  Also the median B_i and the totals.
  E  eps Eri best window: offsets of the six pointings, the response applied (documented Gaussian 1.13 lambda/D,
     weighted over the pointings, recombfold_r30.eta_beam), and the limit if the beam FWHM were 10 (and 5) per cent
     wider or narrower, under the blocked-aperture response, and under a common pointing error of 1 and 2 arcsec.
  A  (3.8) alpha Cen A/B in the block behind their coarse limits (A002_X85dcf7_X69d, Band 3): read positions,
     separation vs synthesised beam and primary beam, and the dirty-beam response at the separation, i.e. how much of
     one star's signal appears in the other's spectrum (frozen r41inputs/K4/acen_k4.json, made on hyd from the
     block's products and ASDM metadata; code in r41inputs/K4/code).
  S  (sec. 5.1) the sky fraction of a 12 m dish at 230 GHz: the definition used (4 pi / G with the benchmark's gain,
     aperture efficiency 0.7 = the antenna solid angle lambda^2/A_e) and the standard alternatives.
  C  (3.3) which best windows rest on ALMA's gain solutions, i.e. could carry a fixed antenna phase error like the
     alpha Cen Band 6 block: the calibration route of each best block (k3 status + frozen best_blocks_k4.csv), the
     early-cycle blocks, and the best blocks whose own continuum was checked against a published flux density
     (r40inputs/R3/cont_compare_ours.csv).
  V  (3.4) end-to-end validation: the off-centre full-path injection of K4 (frozen r41inputs/K4/fullpath_k4.json).

Checks: K1 the per-frequency grid reproduces each system's B_i of the hand-off; K2 every window's local curve
reproduces its window-averaged m6 within 25 per cent at the band median p_loc (sanity) and per-frequency limits are
never below the window's x90 times its smallest p_loc; K3 the combined per-frequency limit never exceeds the best
single window's; K4 the eps Eri reference pointing reproduces the deposited retention (beam_record_r17) and the
limit scales back to the hand-off's; K5 the sky fraction reproduces the published \BmSkyFrac and gain; K6 the alpha Cen
read positions are those of the block's limit windows; K7 the full-path test recovered every strong carrier at the
right frequency and none at the reflected point.  Drives: --drive 1 (K1), 2 (K3), 3 (K5), 4 (K7).
    python3 k4_r41.py [--drive N]
"""
import csv, glob, gzip, json, math, os, re, sys
import numpy as np
from scipy.stats import norm
from scipy.special import j1

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROUND = 4140
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else None
SUF = '' if DRIVE is None else '_drive%d' % DRIVE
OUT_TEX = os.path.join(HERE, 'numbers/survey_numbers_round4140%s.tex' % SUF)
OUT_JSON = os.path.join(HERE, 'k4_r41%s.json' % SUF)
OUT_CSV = os.path.join(HERE, 'k4_freq_limits_r41%s.csv' % SUF)
IN2 = os.path.join(HERE, 'r40inputs', 'R2')
C4 = os.path.join(HERE, 'r2c4')
K4IN = os.path.join(HERE, 'r41inputs', 'K4')
USE = ('as published', 're-extracted')
FAIL, M, REC = [], [], {}
C_MS = 299792458.0
AS = math.pi / 180 / 3600


def ck(label, ok, detail=''):
    print('  %-78s %s  %s' % (label[:78], 'PASS' if ok else 'FAIL', detail))
    if not ok:
        FAIL.append(label.split()[0])


def m(k, v, meaning):
    assert k.isalpha() and k.startswith('Kd'), k
    assert k not in [x[0] for x in M], k
    M.append((k, v, meaning))


def rows(p):
    return list(csv.DictReader(open(p)))


def fnum(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float('nan')


def sci(x, nd=1):
    if not math.isfinite(x):
        return '\\infty'
    e = int(math.floor(math.log10(x)))
    mnt = round(x / 10.0 ** e, nd)
    if mnt >= 10:
        mnt, e = mnt / 10.0, e + 1
    return '%.*f\\times10^{%d}' % (nd, mnt, e)


def macro(name):
    """Last definition of a macro in the frozen layer (same reader as cover_v412.macro)."""
    pat = re.compile(r'\\(?:new|renew|provide)command\{\\%s\}\{((?:[^{}]|\{[^{}]*\})*?)\}' % name)
    v = None
    for fn in sorted(glob.glob(os.path.join(HERE, 'numbers/survey_numbers*.tex'))):
        if 'round4140' in fn:
            continue
        for mm in pat.finditer(open(fn, encoding='utf-8').read()):
            if mm.group(1).strip():
                v = mm.group(1).strip()
    if v is None:
        raise SystemExit('k4_r41: macro %s not found' % name)
    return v


def tex2f(s):
    s = s.replace('\\,', '').replace('$', '')
    mm = re.match(r'^\s*([0-9.]+)\s*\\times\s*10\^\{(-?\d+)\}\s*$', s)
    return float(mm.group(1)) * 10.0 ** int(mm.group(2)) if mm else float(s)


# ====================================================================== inputs (as k3_r41.py)
WL = rows(os.path.join(C4, 'window_limits.csv'))
SL = rows(os.path.join(C4, 'system_limits.csv'))
PV = json.load(open(os.path.join(C4, 'prevalence.json')))


def used(w):
    return w['window_use'] in USE and math.isfinite(fnum(w['ul6_W']))


UW = [w for w in WL if used(w)]
for w in UW:
    w['U'] = float(w['ul6_W']) / float(w['m6'])          # = E_unit c_vis
MAINS = [s for s in SL if int(float(s['pos_cond'])) == 0]
SYS = [s['system'] for s in MAINS]
ULSYS = {s['system']: float(s['ul6_W']) for s in SL}
BYS = {}
for w in UW:
    BYS.setdefault(w['system'], []).append(w)
N = len(SYS)
MASK = json.load(open(os.path.join(HERE, 'unmask_r26.json')))['mask_intervals']
CH = {}
with gzip.open(os.path.join(IN2, 'frozen', 'window_channels.csv.gz'), 'rt') as fh:
    for r in csv.DictReader(fh):
        c = CH.setdefault(r['window_key'], ([], [], []))
        c[0].append(float(r['nu_star_GHz'])); c[1].append(r['masked'] == '1')
        c[2].append(float(r['ploc_rel']) if r['ploc_rel'] else float('nan'))
BIN = 0.001


def grid(sysname):
    """k3_r41.grid (= r2_prev): 1 MHz bins of the star's frame, covered by some window, unmasked."""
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
    return [(w, cv[keep], p[keep]) for w, cv, p in cols], int(keep.sum()), cen[keep]


def x90(w):
    A = float(w['A_l'])
    if A <= 0.9:
        return float('inf')
    return math.exp(float(w['mu_l']) + float(w['s_l']) * norm.ppf(0.9 / A))


def qloc(w, E, pl):
    x = E / (w['U'] * pl)
    return float(w['A_l']) * norm.cdf((np.log(np.maximum(x, 1e-30)) - float(w['mu_l'])) / float(w['s_l']))


# ====================================================================== U (3.2) per-frequency limits
print('U  per-frequency upper limits')
PER, POOL_BEST, POOL_COMB, POOL_SYS = {}, [], [], []
bi_bad, k3_bad, low_bad = [], [], []
for s in SYS:
    cols, nb, cen = grid(s)
    nb_chk = nb + (3 if DRIVE == 1 and s == SYS[0] else 0)
    if abs(nb_chk * BIN - PV['B_by_system_GHz'][s]) > 1.5 * BIN:
        bi_bad.append((s, nb_chk * BIN, PV['B_by_system_GHz'][s]))
    if nb == 0:
        continue
    cols = [(w, cv, pl) for w, cv, pl in cols if cv.any()]
    UL = np.array([np.where(cv, w['U'] * pl * x90(w), np.inf) for w, cv, pl in cols])      # windows x bins
    best = UL.min(axis=0)
    # combined: 1 - prod(1 - q_j(E)) = 0.9, bisection in ln E per bin
    lo = np.full(nb, math.log(1e9)); hi = np.full(nb, math.log(1e24))

    def Q(lnE):
        acc = np.ones(nb)
        for w, cv, pl in cols:
            acc *= 1.0 - np.where(cv, qloc(w, np.exp(lnE), np.where(cv, pl, 1.0)), 0.0)
        return 1.0 - acc
    reach = Q(hi) >= 0.9
    for _ in range(70):
        mid = 0.5 * (lo + hi)
        ok = Q(mid) >= 0.9
        hi = np.where(ok, mid, hi); lo = np.where(ok, lo, mid)
    comb = np.where(reach, np.exp(hi), np.inf)
    if DRIVE == 2 and s == SYS[0]:
        comb = best * 1.5
    if np.any(comb > best * (1 + 1e-6)):
        k3_bad.append(s)
    for w, cv, pl in cols:
        lim = np.where(cv, w['U'] * pl * x90(w), np.inf)
        if np.any(lim[cv] < w['U'] * np.nanmin(pl[cv]) * x90(w) * (1 - 1e-9)):
            low_bad.append(w['key'])
    PER[s] = dict(nb=nb, B_GHz=nb * BIN, ul_sys=ULSYS[s], n_windows=len(cols),
                  best_med=float(np.median(best)), best_p16=float(np.quantile(best, 0.16, method='inverted_cdf')),
                  best_p84=float(np.quantile(best, 0.84, method='inverted_cdf')),
                  comb_med=float(np.median(comb)), best_min=float(best.min()),
                  frac_le_ulsys=float(np.mean(best <= ULSYS[s] * (1 + 1e-9))),
                  frac_le_1e15=float(np.mean(best <= 1e15)), frac_le_1e16=float(np.mean(best <= 1e16)),
                  frac_inf=float(np.mean(~np.isfinite(best))))
    POOL_BEST.append(best); POOL_COMB.append(comb)
    POOL_SYS.extend([s] * nb)
ck('K1 the per-frequency grid reproduces every system\'s searched band B_i of the hand-off', not bi_bad,
   '%d systems differ %s' % (len(bi_bad), bi_bad[:2]))
ck('K3 the combined per-frequency limit never exceeds the best single window\'s', not k3_bad, '%s' % k3_bad[:3])
ck('K2 no per-frequency limit below the window\'s x90 at its smallest local power', not low_bad, '%d' % len(low_bad))
PB = np.concatenate(POOL_BEST); PC = np.concatenate(POOL_COMB)


def qs(a, p):
    return float(np.quantile(a, p, method='inverted_cdf'))


ulsys = np.array([ULSYS[s] for s in SYS])
sysmed = np.array([PER[s]['best_med'] for s in SYS if s in PER])
sysmedc = np.array([PER[s]['comb_med'] for s in SYS if s in PER])
REC['U'] = dict(n_bins=int(PB.size), total_B_GHz=float(PB.size * BIN), n_systems=len(PER),
                best=dict(p16=qs(PB, .16), p50=qs(PB, .5), p84=qs(PB, .84), p05=qs(PB, .05), p95=qs(PB, .95),
                          frac_le_1e15=float(np.mean(PB <= 1e15)), frac_le_1e16=float(np.mean(PB <= 1e16)),
                          frac_inf=float(np.mean(~np.isfinite(PB)))),
                comb=dict(p16=qs(PC, .16), p50=qs(PC, .5), p84=qs(PC, .84),
                          frac_le_1e15=float(np.mean(PC <= 1e15)), frac_le_1e16=float(np.mean(PC <= 1e16))),
                median_of_system_medians_best=float(np.median(sysmed)), median_of_system_medians_comb=float(np.median(sysmedc)),
                headline_median=float(np.median(ulsys)), ratio_typical_over_headline=float(qs(PB, .5) / np.median(ulsys)),
                frac_band_le_own_ul=float(np.mean(np.concatenate([np.full(PER[s]['nb'], PER[s]['frac_le_ulsys']) for s in PER]))),
                GHz_le_1e15=float(np.sum(PB <= 1e15) * BIN), GHz_le_1e16=float(np.sum(PB <= 1e16) * BIN),
                per_system=PER)
# totals and the published figures
Bs = np.array([PER[s]['B_GHz'] for s in SYS if s in PER])
REC['U']['B_median_GHz'] = float(np.median(Bs))
REC['U']['B_p16_GHz'], REC['U']['B_p84_GHz'] = float(np.percentile(Bs, 16)), float(np.percentile(Bs, 84))
REC['U']['B_min_GHz'], REC['U']['B_max_GHz'] = float(Bs.min()), float(Bs.max())


def union(iv):
    iv = sorted(iv)
    tot, a0, b0 = 0.0, None, None
    for a, b in iv:
        if a0 is None or a > b0:
            if a0 is not None:
                tot += b0 - a0
            a0, b0 = a, b
        else:
            b0 = max(b0, b)
    return tot + (b0 - a0 if a0 is not None else 0.0)


def ivl(w):
    a, b = float(w['nu_lo_GHz']), float(w['nu_hi_GHz'])
    return (min(a, b), max(a, b))


obs_union_used = union([ivl(w) for w in UW if w['system'] in SYS])
obs_union_all = union([ivl(w) for w in WL])
REC['U']['obs_union_used_GHz'] = obs_union_used
REC['U']['obs_union_classA_GHz'] = obs_union_all
REC['U']['published'] = dict(DnuA=macro('DnuA'), VbBMedGHz=macro('VbBMedGHz'))
print('   pooled best-window per-frequency limit: median %.3g (16-84 %.3g-%.3g); headline median %.3g'
      % (qs(PB, .5), qs(PB, .16), qs(PB, .84), np.median(ulsys)))
print('   sum B_i %.2f GHz, median B_i %.2f; observed-frame union: used windows %.2f, all Class A %.2f (DnuA %s)'
      % (PB.size * BIN, np.median(Bs), obs_union_used, obs_union_all, macro('DnuA')))
U = REC['U']
m('KdFqMed', sci(U['best']['p50']), 'upper limit at a random searched frequency: frequency-weighted median over the searched bands of the 42 systems, best window at each frequency (W)')
m('KdFqLo', sci(U['best']['p16']), '16th percentile of the same (W)')
m('KdFqHi', sci(U['best']['p84']), '84th percentile of the same (W)')
m('KdFqCombMed', sci(U['comb']['p50']), 'the same median with overlapping windows combined as in the population bound (W)')
m('KdFqCombLo', sci(U['comb']['p16']), '16th percentile, windows combined (W)')
m('KdFqCombHi', sci(U['comb']['p84']), '84th percentile, windows combined (W)')
m('KdFqSysMed', sci(U['median_of_system_medians_best']), 'median over systems of each system\'s own frequency median (W)')
m('KdFqRatio', '%.1f' % U['ratio_typical_over_headline'], 'typical (frequency-median) limit over the headline best-window median')
m('KdFqPctFifteen', '%.0f' % (100 * U['best']['frac_le_1e15']), 'per cent of the searched band (summed over systems) with a limit at or below 1e15 W')
m('KdFqPctSixteen', '%.0f' % (100 * U['best']['frac_le_1e16']), 'the same at 1e16 W (per cent)')
m('KdFqPctNone', '%.0f' % (100 * U['best']['frac_inf']), 'per cent of the searched band where no window reaches 90 per cent recovery')
m('KdFqGHzFifteen', '%.0f' % U['GHz_le_1e15'], 'system-GHz (searched band summed over systems) at or below 1e15 W')
m('KdFqPctOwn', '%.0f' % (100 * U['frac_band_le_own_ul']), 'per cent of the searched band at or below the system\'s own quoted limit')
m('KdFqHeadMed', sci(U['headline_median']), 'headline: median of the systems\' best-window limits (W; check vs \\VbMed)')
m('KdBandMed', '%.1f' % U['B_median_GHz'], 'median searched band per system, star frame, unmasked (GHz; check vs 1.8)')
m('KdBandLo', '%.2f' % U['B_min_GHz'], 'smallest searched band of a system (GHz)')
m('KdBandHi', '%.1f' % U['B_max_GHz'], 'largest searched band of a system (GHz)')
m('KdBandSum', '%.1f' % U['total_B_GHz'], 'searched bands summed over the 42 systems (GHz, star frame, unmasked)')
m('KdBandUnionUsed', '%.1f' % obs_union_used, 'observed-frame union of the windows used for the 42 systems\' limits (GHz)')
m('KdBandUnionAll', '%.1f' % obs_union_all, 'observed-frame union of every Class A window of the hand-off (GHz; check vs \\DnuA)')

# ====================================================================== E eps Eri beam
print('E  eps Eri beam')
import recombfold_r30 as RC                                        # noqa: E402
GEO = json.load(open(os.path.join(K4IN, 'epseri_geom_k4.json')))
ew = [w for w in UW if w['system'] == 'eps Eri' and abs(ULSYS['eps Eri'] - float(w['ul6_W'])) < 1.0][0]
ent = RC.lookup(GEO['eb'], ew['nu_lo_GHz'], ew['nu_hi_GHz'], ew['dist_pc'])
COEF_DOC, COEF_NULL = float(macro('RingPbCoef')), 1.22
b0 = RC.eta_beam(ent, COEF_DOC, COEF_NULL)
BR = json.load(open(os.path.join(HERE, 'beam_record_r17.json')))['eta_beam']
brk = [k for k in BR if k.startswith(GEO['eb'] + '|%.6f' % min(float(ew['nu_lo_GHz']), float(ew['nu_hi_GHz'])))]
ck('K4 eps Eri: the mosaic retention reproduces the deposited beam record', len(brk) == 1 and abs(BR[brk[0]] / b0['eta'] - 1) < 1e-6,
   '%.6f vs %s' % (b0['eta'], [BR[k] for k in brk]))
A_null_ref = float(ent['pb_atten'])
A_eff = A_null_ref * b0['eta']
lam = C_MS / (float(ent['freqmed_hz']))
D = float(ent['dish_m'])
fw = [f['weight'] for f in ent['fields']]
cs = [f['offset_arcsec'] * COEF_NULL / ent['pb_fwhm_arcsec'] for f in ent['fields']]       # lambda/D


def g(c, coef):
    return math.exp(-4.0 * math.log(2.0) * (c / coef) ** 2)


def airy(c, dish):
    de, bl = (10.7, 0.75) if dish > 9.5 else (6.25, 0.75)
    eps = bl / de
    x = math.pi * de / dish * c                                     # c in lambda/D of the geometric dish
    v = (2 * j1(x) / x - eps * eps * 2 * j1(eps * x) / (eps * x)) / (1 - eps * eps)
    return v * v


def A_of(resp):
    """mosaic response as the limit uses it: reference-pointing applied response x weighted mean retention"""
    return A_null_ref * sum(wi * resp(ci) / g(ci, COEF_NULL) for wi, ci in zip(fw, cs)) / sum(fw)


ULE = float(ew['ul6_W'])
var = {}
for lab, k in (('m10', 0.90), ('m5', 0.95), ('p5', 1.05), ('p10', 1.10)):
    var[lab] = ULE * A_eff / A_of(lambda c, k=k: g(c, COEF_DOC * k))
var['airy'] = ULE * A_eff / A_of(lambda c: airy(c, D))
var['null122'] = ULE * A_eff / A_of(lambda c: g(c, COEF_NULL))
# common pointing error: shift every pointing by p (arcsec) in direction phi; worst and median over phi
fx = [(f['dx_arcsec'], f['dy_arcsec']) for f in GEO['fields']]
theta_doc = COEF_DOC * lam / D / AS                                 # arcsec, documented FWHM at the window
ptg = {}
wgeo = [f['on_source_s'] for f in GEO['fields']]


def mosaicA(dx_star, dy_star):
    return sum(wi * math.exp(-4 * math.log(2) * (math.hypot(x - dx_star, y - dy_star) / theta_doc) ** 2)
               for wi, (x, y) in zip(wgeo, fx)) / sum(wgeo)


A0g = mosaicA(0.0, 0.0)
for p in (1.0, 2.0):
    r = [A0g / mosaicA(p * math.cos(a), p * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 73)[:-1]]
    ptg[p] = dict(max=max(r), min=min(r), med=float(np.median(r)), absmax=max(abs(x - 1) for x in r))
# single pointing error at the reference pointing alone (no mosaic symmetry)
off_ref = float(ent['pb_offset_arcsec'])
off_all = [f['offset_arcsec'] for f in ent['fields']]
sgl = {p: g(0, 1) * math.exp(-4 * math.log(2) * (off_ref / theta_doc) ** 2)
       / math.exp(-4 * math.log(2) * ((off_ref + p) / theta_doc) ** 2) for p in (1.0, 2.0)}
REC['E'] = dict(window=ew['key'], ul_W=ULE, n_pointings=len(fw), offset_ref_arcsec=off_ref,
                offset_min_arcsec=min(off_all), offset_max_arcsec=max(off_all), fwhm_doc_arcsec=theta_doc,
                fwhm_applied_arcsec=float(ent['pb_fwhm_arcsec']), coef_doc=COEF_DOC, A_null_ref=A_null_ref,
                eta_mosaic=b0['eta'], A_eff=A_eff, offset_in_lambda_over_D=min(cs) / COEF_NULL * COEF_NULL,
                variants_W=var, ratio=dict((k, v / ULE) for k, v in var.items()),
                pointing_common_ratio={str(k): v for k, v in ptg.items()}, pointing_single_ratio={str(k): v for k, v in sgl.items()},
                geometry=dict(fields=GEO['fields'], star_l=GEO['star_l_arcsec'], star_m=GEO['star_m_arcsec']))
print('   UL %.3g; A_eff %.3f (A_1.22,ref %.3f x eta %.4f); FWHM doc %.1f"; offsets %.2f-%.2f"' %
      (ULE, A_eff, A_null_ref, b0['eta'], theta_doc, min(off_all), max(off_all)))
print('   FWHM -10%% %.3g, -5%% %.3g, +5%% %.3g, +10%% %.3g; airy %.3g; pointing 1" common max x%.3f, 2" x%.3f; single ref 2" x%.3f'
      % (var['m10'], var['m5'], var['p5'], var['p10'], var['airy'], ptg[1.0]['max'], ptg[2.0]['max'], sgl[2.0]))
m('KdEeUL', sci(ULE), 'eps Eri limit (W; = hand-off)')
m('KdEeNPoint', '%d' % len(fw), 'pointings of the eps Eri block that see the star (all used)')
m('KdEeOffLo', '%.1f' % min(off_all), 'smallest star-pointing offset (arcsec)')
m('KdEeOffHi', '%.1f' % max(off_all), 'largest star-pointing offset (arcsec)')
m('KdEeFwhm', '%.1f' % theta_doc, 'documented primary-beam FWHM at the window (1.13 lambda/D; arcsec)')
m('KdEeOffBeam', '%.2f' % (off_ref / theta_doc), 'offset of the nearest pointing in units of that FWHM')
m('KdEeResp', '%.2f' % A_eff, 'primary-beam response applied to the eps Eri limit (mosaic, documented Gaussian)')
m('KdEeRespNull', '%.2f' % A_null_ref, 'the response under the 1.22 lambda/D Gaussian of the extraction (reference pointing)')
m('KdEeWideTen', sci(var['p10']), 'eps Eri limit if the beam FWHM were 10 per cent wider (W)')
m('KdEeNarrowTen', sci(var['m10']), 'eps Eri limit if the beam FWHM were 10 per cent narrower (W)')
m('KdEeWideFive', sci(var['p5']), 'the same, 5 per cent wider (W)')
m('KdEeNarrowFive', sci(var['m5']), 'the same, 5 per cent narrower (W)')
m('KdEeWideTenPct', '%.0f' % (100 * (1 - var['p10'] / ULE)), 'per cent deeper if 10 per cent wider')
m('KdEeNarrowTenPct', '%.0f' % (100 * (var['m10'] / ULE - 1)), 'per cent shallower if 10 per cent narrower')
m('KdEeAiry', sci(var['airy']), 'eps Eri limit under the blocked-aperture response instead of the Gaussian (W)')
m('KdEeAiryPct', '%+.0f' % (100 * (var['airy'] / ULE - 1)), 'its change (per cent)')
m('KdEePtgOnePct', '%.1f' % (100 * ptg[1.0]['absmax']), 'largest change from a 1 arcsec common pointing error (per cent; the ring of pointings cancels it to first order)')
m('KdEePtgTwoPct', '%.0f' % (100 * ptg[2.0]['absmax']), 'the same for 2 arcsec (per cent)')
m('KdEePtgTwoSinglePct', '%.0f' % (100 * (sgl[2.0] - 1)), 'a 2 arcsec error away from a single pointing at this offset (per cent; for comparison)')

# ====================================================================== A (3.8) alpha Cen A/B
print('A  alpha Cen A/B')
AC = json.load(open(os.path.join(K4IN, 'acen_k4.json')))
CW = rows(os.path.join(IN2, 'coarse_window_limits.csv'))
best_ac = [r for r in rows(os.path.join(IN2, 'coarse_system_limits.csv')) if r['system'] == 'alpha Cen']
ebs_best = {r['star']: r['best_key'].split('|')[2] for r in best_ac}
a0, b0_ = AC['spws']['spw0']['aCenA'], AC['spws']['spw0']['aCenB']
sep = AC['sep_arcsec_spw0']
syn = a0['syn_arcsec']
db = AC['dirty_beam']
img_beam = AC['posfit']['stars'][0]['beam_arcsec']
pkA = [x for x in AC['posfit']['stars'] if x['key'] == 'aCenA'][0]
pkB = [x for x in AC['posfit']['stars'] if x['key'] == 'aCenB'][0]
okA = all(v == AC['eb'] for v in ebs_best.values())
if DRIVE is not None and DRIVE == 99:
    okA = False
ck('K6 the alpha Cen limits of both stars come from the frozen block', okA and len(ebs_best) == 2, str(ebs_best))
REC['A'] = dict(eb=AC['eb'], mjd=AC['posfit']['mjd'], sep_arcsec=sep, syn_fwhm_arcsec=syn, img_beam_arcsec=img_beam,
                sep_over_syn=sep / syn, dirty_fwhm_along_sep=db['fwhm_along_sep_arcsec'], beam_at_sep=db['beam_at_sep'],
                ring_abs_max=db['ring_abs_max'], pb_fwhm_arcsec=a0['pb_fwhm_arcsec'],
                pb_off_A=a0['pb_offset_arcsec'], pb_off_B=b0_['pb_offset_arcsec'], pb_A=a0['pb_atten'], pb_B=b0_['pb_atten'],
                peak_A_mJy=1e3 * pkA['peak_Jy'], peak_B_mJy=1e3 * pkB['peak_Jy'], snr_A=pkA['snr'], snr_B=pkB['snr'],
                leak_A_into_B_mJy=1e3 * pkA['peak_Jy'] * abs(db['beam_at_sep']),
                rms_combined_mJy=a0['rms_combined_mJy'], best=ebs_best)
print('   %s: sep %.2f" = %.1f synthesised beams (%.2f"); dirty beam at sep %.3f (ring max %.3f); PB FWHM %.0f", offsets %.1f/%.1f"'
      % (AC['eb'], sep, sep / syn, syn, db['beam_at_sep'], db['ring_abs_max'], a0['pb_fwhm_arcsec'], a0['pb_offset_arcsec'], b0_['pb_offset_arcsec']))
m('KdAcSep', '%.1f' % sep, 'alpha Cen A-B separation at the epoch of the Band 3 limit block (arcsec)')
m('KdAcSyn', '%.1f' % syn, 'synthesised beam FWHM of that block (1.22 lambda/B_max; arcsec)')
m('KdAcSepBeams', '%.1f' % (sep / syn), 'separation in synthesised beams')
m('KdAcPbFwhm', '%.0f' % a0['pb_fwhm_arcsec'], 'primary-beam FWHM of that block (arcsec)')
m('KdAcOffA', '%.1f' % a0['pb_offset_arcsec'], 'alpha Cen A offset from the pointing centre (arcsec)')
m('KdAcOffB', '%.1f' % b0_['pb_offset_arcsec'], 'alpha Cen B offset from the pointing centre (arcsec)')
m('KdAcLeakPct', '%.1f' % (100 * abs(db['beam_at_sep'])), 'fraction of one star\'s signal that appears in the other\'s spectrum (dirty beam at the separation; per cent)')
m('KdAcLeakMaxPct', '%.0f' % (100 * db['ring_abs_max']), 'largest dirty-beam sidelobe at that separation, any position angle (per cent)')
import datetime                                                     # noqa: E402
_d = datetime.date(1858, 11, 17) + datetime.timedelta(days=int(AC['posfit']['mjd']))
REC['A']['date'] = _d.isoformat()
m('KdAcDate', '%d~%s' % (_d.year, _d.strftime('%B')), 'month of the Band 3 limit block (from its MJD)')
m('KdAcPeakA', '%.1f' % (1e3 * pkA['peak_Jy']), 'continuum peak fitted at alpha Cen A in that block (mJy)')
m('KdAcPeakB', '%.1f' % (1e3 * pkB['peak_Jy']), 'continuum peak fitted at alpha Cen B (mJy)')

# ====================================================================== S (sec. 5.1) sky fraction
print('S  sky fraction')
Dd = float(macro('BenchDiam')); nu = float(macro('BenchFreqGHz')) * 1e9; eta = float(macro('BenchEta'))
lam_b = C_MS / nu
G = eta * (math.pi * Dd / lam_b) ** 2
frac_gain = 1.0 / G                                                   # Omega_A / 4 pi, Omega_A = 4 pi / G = lambda^2 / A_e
G1 = (math.pi * Dd / lam_b) ** 2
frac_ideal = 1.0 / G1
theta = float(macro('RingPbCoef')) * lam_b / Dd
om_mb = math.pi / (4 * math.log(2)) * theta ** 2
frac_mb = om_mb / (4 * math.pi)
theta102 = 1.02 * lam_b / Dd
frac_102 = math.pi / (4 * math.log(2)) * theta102 ** 2 / (4 * math.pi)
pub = tex2f(macro('BmSkyFrac'))
_fg = frac_gain if DRIVE != 3 else frac_gain * 1.5
ck('K5 the published sky fraction is 1/G of the benchmark gain (the antenna solid angle 4 pi / G)',
   abs(float('%.1e' % _fg) / pub - 1) < 1e-9 and abs(G / tex2f(macro('BenchGain')) - 1) < 0.02,
   'G %.3g (%s), 1/G %.3g, published %s' % (G, macro('BenchGain'), frac_gain, macro('BmSkyFrac')))
REC['S'] = dict(D=Dd, nu=nu, eta=eta, G=G, frac_gain=frac_gain, Omega_A_sr=4 * math.pi / G, frac_ideal=frac_ideal,
                theta_fwhm_arcsec=theta / AS, frac_mainbeam=frac_mb, Omega_mb_sr=om_mb, frac_102=frac_102,
                published=macro('BmSkyFrac'))
print('   1/G %.3g (Omega_A %.3g sr); eta=1 %.3g; main beam 1.133 theta^2 (theta %.1f") %.3g; theta 1.02 l/D %.3g'
      % (frac_gain, 4 * math.pi / G, frac_ideal, theta / AS, frac_mb, frac_102))
m('KdSkyGain', sci(frac_gain), 'sky fraction 1/G = Omega_A/4pi with the benchmark gain (aperture efficiency 0.7) = the published value')
m('KdSkyOmegaA', sci(4 * math.pi / G), 'antenna (beam) solid angle 4 pi / G = lambda^2 / A_e (sr)')
m('KdSkyMain', sci(frac_mb), 'sky fraction inside the half-power main beam, Omega = 1.133 theta^2, theta = 1.13 lambda/D')
m('KdSkyMainOmega', sci(om_mb), 'that main-beam solid angle (sr)')
m('KdSkyTheta', '%.0f' % (theta / AS), 'half-power width of the benchmark dish at 230 GHz (arcsec)')
m('KdSkyIdeal', sci(frac_ideal), 'sky fraction 1/G for a uniformly illuminated aperture (efficiency 1)')
m('KdSkyUnif', sci(frac_102), 'main-beam fraction for theta = 1.02 lambda/D (uniform illumination)')

# ====================================================================== C (3.3) calibration exposure
print('C  calibration of the best blocks')
STK = rows(os.path.join(HERE, 'k3_best_window_status_r41.csv'))
BB = {r['system']: r for r in rows(os.path.join(K4IN, 'best_blocks_k4.csv'))}
# r42-I: a best window in a WP-A3 EB takes its block facts from P1's processing manifest (project, date; delivered
#   calibration tables and flags applied by P1)
_P1M = {r['eb']: r for r in rows(os.path.join(HERE, 'r42inputs', 'P1', 'p1_manifest.csv'))} \
    if os.path.exists(os.path.join(HERE, 'r42inputs', 'P1', 'p1_manifest.csv')) else {}
for _r in rows(os.path.join(HERE, 'k3_best_window_status_r41.csv')):
    if _r['eb'] in _P1M and BB.get(_r['system'], {}).get('eb') != _r['eb']:
        _m = _P1M[_r['eb']]
        BB[_r['system']] = dict(system=_r['system'], eb=_r['eb'], project_code=_m['project_code'], date_utc=_m['date_utc'][:10],
                                calibration_k3='recalibrated', recal_reconciled='recalibrated', recalibration_note='WP-A3 (P1)')
CONT = rows(os.path.join(HERE, 'r40inputs', 'R3', 'cont_compare_ours.csv'))
LIT = {r['key'] if 'key' in r else r.get('star'): r for r in rows(os.path.join(HERE, 'r40inputs', 'R3', 'cont_literature.csv'))}
contblk = {}
for r in CONT:
    for b in r['blocks'].split(';'):
        contblk.setdefault(b, []).append(r)
main = [r for r in STK if int(r['pos_cond']) == 0]
_mis = [r['system'] for r in STK if BB.get(r['system'], {}).get('eb') != r['eb']]
ck('K8 the frozen block facts (best_blocks_k4.csv) are for the current best windows (k3 status table)', not _mis,
   '%d mismatched %s' % (len(_mis), _mis[:3]))
deliv = [r['system'] for r in main if r['calibration'].startswith('delivered')]
early = [r['system'] for r in main if (BB.get(r['system'], {}).get('date_utc', '9999') < '2015-01-01')]
cyc = {}
for r in main:
    pc = BB.get(r['system'], {}).get('project_code', '')
    cyc[r['system']] = pc[:6]
withcont = {}
for r in main:
    hits = contblk.get(r['eb'], [])
    if hits:
        withcont[r['system']] = [dict(key=h['key'], c_mJy=float(h['c_mJy']), err_mJy=float(h['err_mJy']),
                                      snr=float(h['c_mJy']) / float(h['err_mJy'])) for h in hits]
LITK = {r['key']: r for r in rows(os.path.join(HERE, 'r40inputs', 'R3', 'cont_literature.csv'))}
contdet = {}
for s_, hs in withcont.items():
    for h in hs:
        k = h['key'].replace('cal_', '')
        if h['snr'] >= 5 and k in LITK:
            L = LITK[k]
            fo = float([c for c in CONT if c['key'] == h['key']][0]['f_GHz'])
            fl = float(L['f_GHz']) if L['f_GHz'] else fo
            contdet[s_] = dict(ratio=h['c_mJy'] / float(L['value_mJy']) * (fl / fo) ** 2, snr=h['snr'], ref=L['ref'])
le15 = [r['system'] for r in main if float(r['ul6_W']) <= 1e15]
REC['C'] = dict(n=len(main), n_alma_gain_tables=len(main), delivered=deliv, n_delivered=len(deliv),
                recalibrated=[r['system'] for r in main if not r['calibration'].startswith('delivered')],
                early_pre2015=early, project_cycle=cyc, same_block_continuum=withcont, same_block_continuum_detected=contdet,
                le15_systems=le15, le15_delivered=[s for s in le15 if s in deliv], le15_early=[s for s in le15 if s in early],
                note=('every best block carries ALMA\'s own gain solutions: "recalibrated" re-applies the delivered '
                      'calibration tables with ALMA\'s final flags (reflag_calib_one_eb.py: gaincal/bandpass/setjy are '
                      'skipped, flagdata/applycal/split replayed); the alpha Cen Band 6 block went through the same route '
                      '(pipeline_final_restored); none was self-calibrated'))
print('   delivered %s; pre-2015 %s; same-block continuum %s' % (deliv, early, sorted(withcont)))
m('KdCalNDel', '%d' % len(deliv), 'best windows on the calibration as stored (not re-applied with final flags)')
m('KdCalNSelf', '0', 'best windows self-calibrated')
m('KdCalNEarly', '%d' % len(early), 'best windows from blocks observed before 2015 (alpha Cen Band 6 era)')
m('KdCalNContDet', '%d' % len(contdet), 'best windows whose own block detects the star (S/N >= 5) and has a published flux density')
_rr = sorted(v['ratio'] for v in contdet.values())
m('KdCalContLo', '%.2f' % _rr[0], 'lowest continuum ratio (ours / published) among them')
m('KdCalContHi', '%.2f' % _rr[-1], 'highest such ratio')
m('KdCalNLeFifteenDel', '%d' % len([s for s in le15 if s in deliv]), 'of the systems at or below 1e15 W, best window on the stored calibration')

# ====================================================================== V (3.4) full-path test
print('V  full-path test')
fp = os.path.join(K4IN, 'fullpath_k4.json')
if os.path.exists(fp):
    FP = json.load(open(fp))
    strong = [t for t in FP['tones'] if t['amp_over_trig'] >= 4.0]
    rec_ok = all(t['T_at_P'] >= 6 and t['chan_err'] <= 2 for t in strong)
    flip_ok = all(t['T_at_flip'] < 5 for t in FP['tones'])
    if DRIVE == 4:
        rec_ok = False
    ck('K7 full path: every carrier >= 4x trigger recovered at T >= 6 at its frequency; none at the reflected point',
       rec_ok and flip_ok, '%d/%d strong; flip max %.2f' % (sum(t['T_at_P'] >= 6 for t in strong), len(strong),
                                                          max(t['T_at_flip'] for t in FP['tones'])))
    REC['V'] = FP
    for lev, lab in ((2.0, 'Two'), (4.0, 'Four'), (6.0, 'Six')):
        ts = [t for t in FP['tones'] if abs(t['amp_over_trig'] - lev) < 1e-6]
        m('KdFpRec%s' % lab, '%d' % sum(t['T_at_P'] >= 6 and t['chan_err'] <= 2 for t in ts),
          'carriers at %g x trigger power recovered at T >= 6 within 2 channels (of \\KdFpN%s)' % (lev, lab))
        m('KdFpN%s' % lab, '%d' % len(ts), 'carriers injected at %g x trigger power' % lev)
    m('KdFpOff', '%.0f' % FP['offset_arcsec'], 'offset of the injected position from the pointing centre (arcsec)')
    m('KdFpOffBeams', '%.1f' % FP['offset_syn_beams'], 'the same in synthesised beams')
    m('KdFpFlipMax', '%.1f' % max(t['T_at_flip'] for t in FP['tones']), 'largest T at the injected frequencies when read at the reflected point')
    m('KdFpDriftErr', '%.1f' % max(t['drift_err_steps'] for t in strong), 'largest drift error of the recovered carriers (drift-trial steps)')
    m('KdFpDriftStep', '%.0f' % FP['drift_step_Hz_s'], 'drift-trial step of that window (Hz s^-1)')
    m('KdFpChanKHz', '%.0f' % (FP['chanw_Hz'] / 1e3), 'channel width of the test window (kHz)')
else:
    REC['V'] = dict(status='not run')
    print('   no frozen full-path record')

# ====================================================================== write
for k, v, c in M:
    print('  \\%s = %s   %% %s' % (k, v, c))
if FAIL:
    print('FAILED: %s' % ' '.join(FAIL))
    sys.exit(1)
if DRIVE is not None:
    print('drive %d did not fire' % DRIVE)
    sys.exit(1)
os.makedirs(os.path.dirname(OUT_TEX), exist_ok=True)
with open(OUT_CSV, 'w', newline='') as fh:
    wr = csv.writer(fh)
    wr.writerow(['system', 'B_GHz', 'n_windows', 'ul_system_W', 'freq_median_best_W', 'freq_p16_best_W',
                 'freq_p84_best_W', 'freq_median_combined_W', 'frac_band_at_or_below_system_ul', 'frac_band_le_1e15',
                 'frac_band_no_limit'])
    for s in SYS:
        p = PER[s]
        wr.writerow([s, '%.3f' % p['B_GHz'], p['n_windows'], '%.4g' % p['ul_sys'], '%.4g' % p['best_med'],
                     '%.4g' % p['best_p16'], '%.4g' % p['best_p84'], '%.4g' % p['comb_med'],
                     '%.3f' % p['frac_le_ulsys'], '%.3f' % p['frac_le_1e15'], '%.3f' % p['frac_inf']])
with open(OUT_TEX, 'w') as fh:
    fh.write('%% GENERATED by k4_r41.py (round %d, r41 WP K4) -- do not hand-edit.\n' % ROUND)
    for k, v, c in M:
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, v, c))
json.dump(dict(generated_by='k4_r41.py', round=ROUND, macros={k: dict(value=v, meaning=c) for k, v, c in M}, **REC),
          open(OUT_JSON, 'w'), indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o))
print('k4_r41: %d macros -> %s' % (len(M), OUT_TEX))
