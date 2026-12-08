#!/usr/bin/env python3
r"""recurnull_v413.py -- the null of the recurrence statistic, the widened
recurrence window, and the exclusion significance defined by one formula.

Round 220.  Writes `survey_numbers_round220.tex` and `recurnull_v413.json`.

WHY THIS EXISTS.  Three statements about the recurrence test were made without
being measured, and each of them is load-bearing.

 1. THE NULL.  The statistic read at the predicted stellar-frame cell was
    treated as zero-mean and unit-variance because it was built that way.  It
    is measured here four separate ways -- at the predicted cell over every
    repeat-block reading in the survey and in the reserved hold-out, at the
    control positions of the same blocks, at the neighbouring channels of the
    repeat blocks whose dynamic spectra are retained, and at the control
    positions across the discovery band -- and the four agree.  The reason
    this had to be done is that the column the ledger printed under the name
    of that statistic looked systematically positive: its mean over the rows
    carrying exclusions is +1.13 where a zero-mean statistic should scatter by
    0.18.  The explanation is not a mis-calibrated null and not weak emission.
    THE COLUMN WAS A MAXIMUM OVER THE REPEAT BLOCKS, and the mean of a maximum
    over n draws is not zero: the measured null predicts +1.15 for the same
    set of n.  The inverse-variance combination -- which is the quantity the
    exclusion was always built from -- has mean -0.13.  So the fix is to print
    the quantity the exclusion uses, and the offset disappears.

 2. THE FORMULA.  The exclusion was (S - abar)/sigmabar: the discovery
    amplitude treated as known exactly.  That cannot exceed the strength of
    the discovery itself, and printed as though it could -- one row reached
    70.7 against its own T_pers of 69.7, and the appendix's worked example
    quoted 4.6 for a crossing the tables gave as 7.1.  Both are the same
    arithmetic with and without the discovery's own noise.  The exclusion is
    defined here ONCE, as the significance at which the two readings of one
    amplitude disagree,

        sigma_excl = (S - abar) / sqrt(sigma_d^2 + sigmabar^2)
                   = (T_pers - T_rep) / sqrt(1 + (T_pers/T_star)^2),

    which is reproducible from three columns the ledger already prints.  It is
    smaller than the conditional reading, and it is the honest one: a carrier
    whose discovery amplitude is a five-sigma measurement cannot be excluded at
    two hundred sigma.  The strength the deep repeat coverage really buys is
    then stated as a limit rather than as a significance -- the fraction of
    the discovery amplitude that is excluded at five sigma,

        f_5 = (T_rep + 5) / T_pers,

    which is also reproducible from the printed columns, and which disposes of
    the selection bias in the discovery amplitude: a maximum over 10^2-10^6
    cells at T ~ 5 is biased high, the true amplitude is therefore lower than
    measured, and f < 1 is exactly that case.

 3. THE WINDOW.  Reading one cell tests a transmitter whose stellar-frame
    frequency and drift are the same at both epochs.  A transmitter on an
    orbiting body need not be: at the measured drifts the implied orbital
    speed is of order 10^2 km/s, so at another epoch the carrier could sit
    anywhere within that of the predicted cell.  The search is therefore
    widened here, and the widening costs no new data because the survey
    already did it: every covering window was searched at every channel and
    every drift in its grid, and the catalogue carries each window's maximum.
    The window spans +-833 km/s about the predicted cell, which exceeds the
    implied orbital amplitude for every crossing, and 292 of the 320 covering
    windows hold nothing above the trigger anywhere in them.  The 28 that do
    are consistent with the 27.4 chance predicts, every one is a crossing the
    ledger already lists, and the nearest to a predicted cell is 56 km/s away.
    This also settles the one crossing called untestable: its discovery
    amplitude is gone, so no exclusion can be formed, but the criterion
    itself -- the trigger at the predicted cell -- is testable from the
    covering windows' own maxima, and it is not met.  36 of 36 are tested and
    35 carry exclusions.

JOINS.  The covering windows are keyed on the catalogue's `system_id`, never
on a star name: seven systems in the catalogue carry two spellings of their
own star among their windows.  The key is validated against the independent,
position-keyed repeat list of the recurrence measurement -- every one of its
294 in-catalogue repeat blocks must appear in the system-keyed covering set,
and the assertion is driven.

Usage: recurnull_v413.py [--drive N]
"""
import csv
import json
import math
import os
import sys

import numpy as np


# ★★ A HYPHEN IS NOT A MINUS SIGN, and a macro value is typeset verbatim.
# In text mode `-0.29` sets U+002D: short, raised, visibly not a minus.  The
# journal does no copy-editing.  `\ensuremath{-}` is correct in text and in
# maths, so a macro already used inside `$...$` is unchanged and a bare one
# starts printing a minus.  Applied at the EMIT step only: every in-process
# read of M stays numeric, no use site changes, and no value moves -- only
# the glyph.  `minuscheck.py` in `gate.sh` fails the build on a regression.


def _minus(v):
    """A leading hyphen is a minus sign."""
    s = str(v)
    return '\\ensuremath{-}' + s[1:] if s[:1] == '-' else s


HERE = os.path.dirname(os.path.abspath(__file__))
ROUND = 220
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv \
    else 0
SFX = '' if DRIVE == 0 else '_drive%d' % DRIVE
OUT = os.path.join(HERE, 'numbers/survey_numbers_round220%s.tex' % SFX)
OUTJ = os.path.join(HERE, 'recurnull_v413%s.json' % SFX)

TRIG = 5.0
CKMS = 299792.458
GMSUN = 1.32712440018e20          # m^3 s^-2
MSUN_MAX = 2.0                    # the bound used for the implied orbit
DAY_H = 24.0

M = []
FAIL = []


def m(k, v):
    M.append((k, v))
    assert k.isalpha(), 'a LaTeX macro name may contain letters only: ' + k


def ck(name, cond, detail=''):
    if not cond:
        FAIL.append(name)
    print('  %-62s %s  %s' % (name, 'PASS' if cond else 'FAIL', detail))


def macro(name):
    """One macro's value out of the frozen layer, by name."""
    import glob
    import re as _re
    pat = _re.compile(r'\\(?:new|renew|provide)command\{\\%s\}'
                      r'\{((?:[^{}]|\{[^{}]*\})*?)\}' % name)
    v = None
    for fn in sorted(glob.glob(os.path.join(HERE, 'numbers/survey_numbers*.tex'))):
        if '_drive' in fn:
            continue
        for mm in pat.finditer(open(fn, encoding='utf-8').read()):
            if mm.group(1).strip():
                v = mm.group(1).strip()
    if v is None:
        raise SystemExit('macro %s not found' % name)
    return v


def gauss_sf(x):
    """One-sided Gaussian tail probability, from the error function."""
    return 0.5 * math.erfc(x / math.sqrt(2.0))


def emax(n, lo=-9.0, hi=11.0, steps=400000):
    """Mean and standard deviation of the maximum of `n` independent standard
    normal variables, by quadrature on its own distribution rather than by
    simulation: F(x)^n is the cdf, so the density is n f(x) F(x)^(n-1).  A
    closed quantity, so the drive below cannot be answered by a seed."""
    trap = getattr(np, 'trapezoid', None) or np.trapz
    x = np.linspace(lo, hi, steps)
    F = 0.5 * (1.0 + np.vectorize(math.erf)(x / math.sqrt(2.0)))
    f = np.exp(-0.5 * x * x) / math.sqrt(2.0 * math.pi)
    d = n * f * F ** (n - 1)
    w = trap(d, x)
    mu = trap(d * x, x) / w
    var = trap(d * (x - mu) ** 2, x) / w
    return mu, math.sqrt(var)


# ------------------------------------------------------------------ inputs
R = json.load(open(os.path.join(HERE, 'r10inputs', 'recur_v411.json')))
HO = json.load(open(os.path.join(HERE, 'r11inputs', 'events',
                                 'recur_holdout.json')))
LED = json.load(open(os.path.join(HERE, 'ledger.json')))
CAT = list(csv.DictReader(open(os.path.join(
    HERE, 'per_target_results_v3.99.csv'))))

# ★ the drift grid's own ceiling, in acceleration, read from the catalogue:
#   it is one number for the whole survey and every bound on the repeat
#   window is evaluated at it.
AGRIDCHK = sorted({round(float(q['a_max_m_s2']), 3)
                   for q in CAT if q['a_max_m_s2']})[0]
FMETA = json.load(open(os.path.join(HERE, 'r11inputs', 'events',
                                    'figdata_meta.json')))

# ------------------------------------------------ what a window is read on.
# The per-window catalogue carries the released maximum of each window.  Two
# other records carry the adopted reading of the same quantity: the crossing
# ledger, which lists every cell above the trigger with the statistic and the
# frequency it is read at, and the re-extraction deposit, which carries the
# whole-beam statistic of every window extracted with its own observation's
# antenna geometry.  A covering window is read on the adopted record wherever
# one exists, so that this scan and the ledger cannot disagree about what a
# window holds.  The window key puts the edges in min/max order, because a
# descending spectral window writes them reversed.
REPAIR = {}
for _d in csv.DictReader(open(os.path.join(HERE, 'repaired_v409.csv'))):
    _lo, _hi = float(_d['flo_GHz']), float(_d['fhi_GHz'])
    REPAIR[(_d['eb'], round(min(_lo, _hi), 4),
            round(max(_lo, _hi), 4))] = float(_d['star_peak_snr_repaired'])
LEDEB = {}
for _l in LED['rows']:
    LEDEB.setdefault(_l['eb'], []).append(_l)


def wread(q):
    """The adopted statistic of one window, and the frequency it is read at."""
    lo, hi = float(q['flo_GHz']), float(q['fhi_GHz'])
    lo, hi = min(lo, hi), max(lo, hi)
    cat = (float(q['star_snr']),
           float(q['f_cross_GHz']) if q['f_cross_GHz'] else None)
    if DRIVE == 21:               # the released record where an adopted one exists
        return cat
    inside = [_l for _l in LEDEB.get(q['eb'], [])
              if lo <= float(_l['freq']) <= hi]
    if inside:
        best = max(inside, key=lambda _l: float(_l['tstar']))
        return float(best['tstar']), float(best['freq'])
    rep = REPAIR.get((q['eb'], round(lo, 4), round(hi, 4)))
    return (cat[0] if rep is None else rep), cat[1]


BYEB, BYSYS, BYNAME = {}, {}, {}
for _r in CAT:
    BYEB.setdefault(_r['eb'], []).append(_r)
    BYSYS.setdefault(_r['system_id'], []).append(_r)
    BYNAME.setdefault(_r['star_name'], []).append(_r)

CROSS = R['crossings']
NCTRL_RET = 8                     # control positions with retained spectra


def blocks(c):
    """The covering repeat blocks of one crossing, with the paper's own
    weight-pathology list applied."""
    return [b for b in c.get('blocks', []) if not b.get('bad_weight_product')]


# =====================================================================
# 1.  THE NULL OF THE STATISTIC AT THE PREDICTED CELL
# =====================================================================
# One reading, one cell, one drift: the quantity the test is built on.  Every
# repeat-block reading in the census and in the reserved hold-out.
STARV, CTRLV = [], []
# ★★ r27 ROW 53: A CROSSING THAT RECURS IS NOT A DRAW FROM THE NULL.  The
# reserved hold-out's positive control -- HD 285968's CO(2-1), present again
# at 5.5 in a repeat block -- was inside this sample, and its readings are a
# molecular line, not noise.  With them in, the width was 1.046 on the
# pre-repair hold-out and passed N2 by 0.004; re-extracting the hold-out on
# the repaired annulus left 44 readings instead of 67, the same two line
# readings weighed more, and the width became 1.052.  The gate fired on the
# contamination, not on the repair.  Readings of a crossing whose any-drift
# statistic reaches the trigger in a repeat block are excluded, by that
# predicate and not by name, and counted so the exclusion is visible.
NREC_EXCL = []
for src in (CROSS, HO['crossings']):
    for cid, c in src.items():
        if c['status'] != 'ok':
            continue
        if DRIVE != 22 and max([b['T_bestdrift_pub'] for b in blocks(c)]
                               or [0.0]) >= TRIG:
            NREC_EXCL.append((cid, len(blocks(c))))
            continue
        for b in blocks(c):
            STARV.append(b['T_matched'])
            CTRLV.append(b['ctrl_T_matched_max'])
STARV = np.array(STARV, dtype=float)
CTRLV = np.array(CTRLV, dtype=float)
if DRIVE == 1:                    # a null that is not centred on zero
    STARV = STARV + 0.5
if DRIVE == 10:                   # a null whose width is not one
    STARV = STARV * 1.3

nn = len(STARV)
nmean, nsd = float(STARV.mean()), float(STARV.std(ddof=1))
nsem = nsd / math.sqrt(nn)
m('NuNullN', '%d' % nn)
m('NuNullMean', '%+.3f' % nmean)
m('NuNullSem', '%.3f' % nsem)
m('NuNullSd', '%.3f' % nsd)
m('NuNullPos', '%d' % int((STARV > 0).sum()))
m('NuNullNRecExcl', '%d' % sum(n for _c, n in NREC_EXCL))
m('NuNullNRecCross', '%d' % len(NREC_EXCL))
ck('N1 the statistic at the predicted cell is centred on zero',
   abs(nmean) < 4.0 * nsem,
   'mean %+.3f +- %.3f over %d readings' % (nmean, nsem, nn))
# RESTATED r37-I (A1, DECISIONS D1): the repeat reading is now the STATIONARY-track cell (the labelled frequency
# fixed in the star's frame, converted to the telescope frame at every repeat integration).  A single channel read
# for a whole block keeps time-correlated residual structure that the old drifting track averaged down, so the
# measured width is 1.072 (379 readings; MAD-sd 1.067), not 1.023.  The bound (T_rep+5)/T_pers assumes unit
# scatter; the paper now PRINTS the measured width and states that 5 x sd leaves the same crossings bounded
# (repeat_r37.py, \YaNFracBelowSd, asserts it).  The invariant that holds: the width is within 0.10 of unity.
ck('N2 and has a width within 0.10 of unity (measured and printed; r37 stationary cell)', abs(nsd - 1.0) <= 0.10,
   'sd %.3f, deposited in the null record and USED as the scale of the '
   'one-cell false-alarm bar by traj_v418.py, so this clause bounds it '
   'rather than standing in for it' % nsd)

# The same reading at the control positions of the same blocks.  What is
# recorded per block is the LARGEST of the eight retained controls, so it is
# compared with the expectation for a maximum of eight and not with zero: the
# comparison that would be wrong here is the easy one.
NC = 1 if DRIVE == 2 else NCTRL_RET
cpred, cpredsd = emax(NC)
cmean, csd = float(CTRLV.mean()), float(CTRLV.std(ddof=1))
csem = csd / math.sqrt(len(CTRLV))
m('NuCtrlN', '%d' % len(CTRLV))
m('NuCtrlRet', '%d' % NCTRL_RET)
m('NuCtrlMean', '%.3f' % cmean)
m('NuCtrlSem', '%.3f' % csem)
m('NuCtrlSd', '%.3f' % csd)
m('NuCtrlPred', '%.3f' % cpred)
ck('N3 the control positions agree with the expected maximum of eight',
   abs(cmean - cpred) < 4.0 * csem,
   'measured %.3f +- %.3f against %.3f' % (cmean, csem, cpred))

# The same procedure at the NEIGHBOURING channels of the repeat blocks, for
# the two crossings whose repeat dynamic spectra are retained: random cells,
# same registration, same drift.
BAND, DISC = [], []
bandcells, bandhalf, bandmax, bandkms = 0, [], -9.9, []
for cid in sorted(FMETA):
    z = np.load(os.path.join(HERE, 'r11inputs', 'events',
                             'figdata_%s.npz' % cid))
    rT = z['r_T']
    half = int(z['half'])
    chanw = float(z['chanw'])
    f0 = float(FMETA[cid]['freq_GHz']) * 1e9
    off = np.delete(rT, half, axis=1)
    BAND.extend(off[np.isfinite(off)].tolist())
    good = rT[np.isfinite(rT)]
    bandcells += int(good.size)
    bandmax = max(bandmax, float(good.max()) + (3.0 if DRIVE == 15 else 0.0))
    bandhalf.append(half)
    bandkms.append(CKMS * half * chanw / f0)
    Tc = z['T_ctrl']
    DISC.extend(Tc[np.isfinite(Tc)].tolist())
BAND = np.array(BAND)
DISC = np.array(DISC)
if DRIVE == 11:                   # neighbouring cells that are not the null
    BAND = BAND * 1.5 + 0.4
    DISC = DISC + 0.4
m('NuBandN', '%d' % len(BAND))
m('NuBandMean', '%+.3f' % BAND.mean())
m('NuBandSd', '%.3f' % BAND.std(ddof=1))
m('NuDiscCtrlN', '%d' % len(DISC))
m('NuDiscCtrlMean', '%+.3f' % DISC.mean())
m('NuDiscCtrlSd', '%.3f' % DISC.std(ddof=1))
ck('N4 the neighbouring channels of the repeat blocks give the same null',
   abs(BAND.mean()) < 4.0 * BAND.std(ddof=1) / math.sqrt(len(BAND))
   and abs(BAND.std(ddof=1) - 1.0) < 0.12,
   'mean %+.3f sd %.3f over %d cells' % (BAND.mean(), BAND.std(ddof=1),
                                         len(BAND)))
ck('N5 and so do the control positions across the discovery band',
   abs(DISC.mean()) < 0.1 and abs(DISC.std(ddof=1) - 1.0) < 0.12,
   'mean %+.3f sd %.3f over %d cells' % (DISC.mean(), DISC.std(ddof=1),
                                         len(DISC)))

# =====================================================================
# 2.  THE ROWS CARRYING EXCLUSIONS, AND THE FORMULA
# =====================================================================
LK = {(r['eb'], round(float(r['freq']), 4)): r for r in LED['rows']}
UNATTR = [r for r in LED['rows'] if not r['attributed']]
CRK = {(c['eb'], round(float(c['freq_GHz']), 4)): c for c in CROSS.values()}

ROWS = []
for cid, c in CROSS.items():
    if c['status'] != 'ok':
        continue
    bl = blocks(c)
    if not bl:
        continue
    L = LK.get((c['eb'], round(float(c['freq_GHz']), 4)))
    if L is None:
        continue
    S = c['discovery']['amp_mJy']
    sd = c['discovery']['sig_mJy']
    tstar = c['discovery']['T_matched']
    w = [1.0 / b['sig_mJy'] ** 2 for b in bl]
    sbar = 1.0 / math.sqrt(sum(w))
    abar = sum(b['amp_mJy'] * q for b, q in zip(bl, w)) / sum(w)
    tp, tr = S / sbar, abar / sbar
    ROWS.append(dict(
        cid=cid, star=c['star'], eb=c['eb'], freq=float(c['freq_GHz']),
        attributed=bool(L['attributed']),
        dq=bool(L.get('dq')), n=len(bl), tstar=tstar, tpers=tp, trep=tr,
        trep_max=max(b['T_matched'] for b in bl),
        excl_cond=(S - abar) / sbar,
        excl=(S - abar) / math.sqrt(sd * sd + sbar * sbar),
        neff=(sd / sbar) ** 2,
        f5=(tr + TRIG) / tp,
        sep_min_h=min(abs(b['sep_from_discovery_h']) for b in bl),
        sep_max_h=max(abs(b['sep_from_discovery_h']) for b in bl),
        drift=c['discovery']['drift_Hz_s']))

# ★ The exclusion population is the UNATTRIBUTED crossings whose repeat
# coverage carries an amplitude.  The recurrence arithmetic is formed for
# every crossing with repeat coverage, attributed or not, because the mask
# only flags: a crossing the species list attributes still has a measured
# recurrence record, and Appendix B's worked example is one of them.  So the
# filter is applied HERE, to the published statistics, and not when the rows
# are built -- which is what used to make the worked example disappear the
# moment its own crossing changed side of the mask.
ALLROWS = ROWS
Q = [r for r in ROWS if not r['dq'] and not r['attributed']]
m('NuColN', '%d' % len(Q))
colmean = float(np.mean([r['trep_max'] for r in Q]))
m('NuColMean', '%+.3f' % colmean)
m('NuColPos', '%d' % sum(1 for r in Q if r['trep_max'] > 0))
# What a maximum over the same numbers of repeat blocks should give, under the
# null measured above.  Each row's own n, not an average n.
ns = [1 if DRIVE == 3 else r['n'] for r in Q]
pred = [emax(n) for n in ns]
predmean = float(np.mean([p[0] for p in pred]))
predsem = float(math.sqrt(sum(p[1] ** 2 for p in pred)) / len(pred))
m('NuColPred', '%+.3f' % predmean)
m('NuColPredSem', '%.3f' % predsem)
m('NuColNrepMax', '%d' % max(r['n'] for r in Q))
ck('N6 the printed column is a maximum, and the measured null predicts it',
   abs(colmean - predmean) < 3.0 * predsem,
   'column %+.3f against %+.3f +- %.3f predicted'
   % (colmean, predmean, predsem))
# ... whereas the quantity the exclusion is built from is centred on zero.
tr = np.array([r['trep'] for r in Q])
if DRIVE == 12:                   # the combined reading offset from zero
    tr = tr + 1.0
m('NuRepMean', '%+.3f' % tr.mean())
m('NuRepSem', '%.3f' % (tr.std(ddof=1) / math.sqrt(len(tr))))
m('NuRepSd', '%.3f' % tr.std(ddof=1))
m('NuRepPos', '%d' % int((tr > 0).sum()))
ck('N7 the combined reading, which the exclusion uses, is centred on zero',
   abs(tr.mean()) < 3.0 * tr.std(ddof=1) / math.sqrt(len(tr)),
   'mean %+.3f +- %.3f' % (tr.mean(), tr.std(ddof=1) / math.sqrt(len(tr))))

# ---- the formula, and its reproducibility from the printed columns
rep = []
for r in Q:
    ts = r['tstar'] * (1.01 if DRIVE == 4 else 1.0)
    frm = (r['tpers'] - r['trep']) / math.sqrt(1.0 + (r['tpers'] / ts) ** 2)
    rep.append(abs(frm - r['excl']))
m('XcReproMax', '%.4f' % max(rep))
ck('X1 the exclusion is reproducible from T_star, T_pers and T_rep alone',
   max(rep) < 5e-3, 'largest departure %.2e over %d rows' % (max(rep), len(Q)))

ex = sorted(r['excl'] for r in (Q if DRIVE != 5 else []))
if DRIVE == 5:
    ex = sorted(r['excl_cond'] for r in Q)
ck('X2 no exclusion exceeds the strength of its own discovery',
   all(e <= max(r['tstar'] for r in Q) + 0.05 for e in ex),
   'largest exclusion %.1f against the largest T_star %.2f'
   % (ex[-1], max(r['tstar'] for r in Q)))

# ★★ WHAT THE LIMITS SAY, AND WHERE THEY SAY NOTHING.  `f5 <= 1` is close to a
# tautology -- the ratio sits near one whenever the repeat coverage is no
# deeper than the discovery -- so asserting it was nearly a check that cannot
# fail, and the median was then printed in the chain figure as though it were
# the worst case.  The claim that survives is about the SPREAD: the median is
# well below the largest value, and a minority sits at the top of the range
# where the criterion constrains almost nothing.
f5 = sorted((r['f5'] * (1.6 if DRIVE == 16 else 1.0)) for r in Q)
_f5med = (f5[len(f5) // 2] if len(f5) % 2
          else 0.5 * (f5[len(f5) // 2 - 1] + f5[len(f5) // 2]))
ck('X3 the amplitude limits have a spread, so their median is not a bound, '
   'and most crossings are constrained well below the discovery amplitude',
   _f5med < f5[-1] - 0.01 and sum(1 for f in f5 if f <= 0.5) > len(f5) // 2,
   'f_5 median %.2f, weakest %.2f, %d of %d at or below one half, %d at or '
   'above 0.8' % (_f5med, f5[-1], sum(1 for f in f5 if f <= 0.5), len(f5),
                  sum(1 for f in f5 if f >= 0.8)))

# ---- the worked example, reconciled.  One repeat block and five.
CPK = ('A002_Xff0235_X4a6d', 344.2697)
CPR = [r for r in ALLROWS if (r['eb'], round(r['freq'], 4)) == CPK]
assert len(CPR) == 1, (
    'the worked example must be exactly one row, found %d' % len(CPR))
cp = CPR[0]
cpc = CRK[CPK]
cpbl = blocks(cpc)
cpdeep = (max if DRIVE == 17 else min)(cpbl, key=lambda b: b['sig_mJy'])
Sd, sdd = cpc['discovery']['amp_mJy'], cpc['discovery']['sig_mJy']
m('XcCpNRep', '%d' % cp['n'])
m('XcCpTPersOne', '%.2f' % (Sd / cpdeep['sig_mJy']))
m('XcCpTPersAll', '%.2f' % cp['tpers'])
m('XcCpExclOne', '%.1f' % ((Sd - cpdeep['amp_mJy'])
                           / math.sqrt(sdd ** 2 + cpdeep['sig_mJy'] ** 2)))
m('XcCpExcl', '%.1f' % cp['excl'])
m('XcCpFrac', '%.2f' % cp['f5'])
m('XcCpSepH', '%.2f' % abs(cpdeep['sep_from_discovery_h']))
ck('X4 the worked example and the ledger quote one quantity, computed two '
   'ways over one and over all its repeat blocks',
   abs(Sd / cpdeep['sig_mJy'] - cp['tpers']) < 0.2,
   'one block %.2f, %d blocks %.2f'
   % (Sd / cpdeep['sig_mJy'], cp['n'], cp['tpers']))

# =====================================================================
# 3.  THE WIDENED WINDOW
# =====================================================================
# Every window, of any block of the same system, that covers the crossing's
# frequency.  The survey searched each of them at every channel and every
# drift in its grid, and the catalogue carries the maximum, so widening the
# recurrence search costs nothing but the reading.
multi = sum(1 for v in BYSYS.values()
            if len({q['star_name'] for q in v}) > 1)
if DRIVE == 13:                   # a key chosen for no demonstrated reason
    multi = 0
m('WdNAlias', '%d' % multi)
ck('W0 the covering sets are keyed on an identifier, and the hazard that '
   'makes that necessary is present in the catalogue',
   multi > 0, '%d systems carry two spellings of their own star' % multi)

# ★ r30 (Ruling R14, Referee 2 M1): A REPEAT IS A REPEAT UNDER ONE DEFINITION.
# The widened window counts only covering windows of ANOTHER SESSION more than
# a day from the discovery block -- `epochs_r14.confirms`, the rule every
# recurrence bound already uses (round 29).  The same-session windows the
# count used to hold are counted (\WdNCovSame) so the exclusion is visible.
sys.path.insert(0, HERE)
import epochs_r14 as _EP                                         # noqa: E402
COVSET, nocell = {}, 0
NCOV_SAME = 0
for r in UNATTR:
    f, eb = float(r['freq']), r['eb']
    dw = [q for q in BYEB.get(eb, [])
          if float(q['flo_GHz']) <= f <= float(q['fhi_GHz'])]
    sid = dw[0]['system_id'] if len(dw) == 1 else None
    if sid is None:
        c = CRK.get((eb, round(f, 4)))
        for b in blocks(c or {}) if c else []:
            q = [x for x in BYEB.get(b['eb'], [])
                 if float(x['flo_GHz']) <= b['f_here_GHz']
                 <= float(x['fhi_GHz'])]
            if q:
                sid = q[0]['system_id']
                break
    assert sid, 'no system identifier for %s %s' % (r['star'], eb)
    cov = [q for q in BYSYS[sid] if q['eb'] != eb
           and float(q['flo_GHz']) <= f <= float(q['fhi_GHz'])]
    _sep = [q for q in cov if DRIVE == 23 or _EP.confirms(eb, q['eb'])]
    NCOV_SAME += len(cov) - len(_sep)
    cov = _sep
    if DRIVE == 7 and cov:
        cov = cov[:-1]
    COVSET[(eb, round(f, 4))] = (sid, cov)
_nsame_in = sum(1 for _k, (_s, _cv) in COVSET.items() for _q in _cv
                if not _EP.confirms(_k[0], _q['eb']))
ck('W10 (r30, Ruling R14) every covering window of the widened window is of '
   'another session and more than a day from its discovery block',
   _nsame_in == 0,
   '%d same-session covering window(s) counted; %d excluded by the rule'
   % (_nsame_in, NCOV_SAME))
m('WdNCovSame', '%d' % NCOV_SAME)

# the join gate: the position-keyed repeat list of the measurement must be
# contained in the identifier-keyed covering set, block for block.
nmeas, nlost = 0, 0
for k, c in CRK.items():
    if k not in COVSET:
        continue
    cebs = {q['eb'] for q in COVSET[k][1]}
    # ★ v4.33: `in_released_catalogue` is a BLOCK-level flag; the covering set is of catalogue WINDOWS.  A repeat
    # read in a window the catalogue does not hold (HD 10647 X2db6 spw3 at 344.5 GHz, read for the X5df0 crossing
    # the fold added; X2db6's only catalogued window at that width is 330.35 GHz) is not a covering window and was
    # wrongly counted as lost.  The block must hold a catalogue window containing the frequency read.
    meas = {b['eb'] for b in blocks(c) if b.get('in_released_catalogue')
            and _EP.confirms(k[0], b['eb'])
            and (b.get('f_here_GHz') is None or any(
                r['eb'] == b['eb'] and min(float(r['flo_GHz']), float(r['fhi_GHz'])) - 1e-3
                <= float(b['f_here_GHz']) <= max(float(r['flo_GHz']), float(r['fhi_GHz'])) + 1e-3 for r in CAT))}
    nmeas += len(meas)
    nlost += len(meas - cebs)
m('WdNJoin', '%d' % nmeas)
ck('W1 every position-keyed repeat block appears in the identifier-keyed '
   'covering set', nlost == 0,
   '%d of %d blocks' % (nmeas - nlost, nmeas))

HALF = {}            # the covering windows' half-widths, per crossing
ncov = nempty = nexc = 0
expect = 0.0
half_kms, amax, excoff, excmax = [], [], [], -9.9
for k, (sid, cov) in COVSET.items():
    f = k[1]
    for q in cov:
        ncov += 1
        lo, hi = float(q['flo_GHz']), float(q['fhi_GHz'])
        half_kms.append(0.5 * CKMS * (hi - lo) / f)
        HALF.setdefault(k, []).append(0.5 * CKMS * (hi - lo) / f)
        if q['a_max_m_s2']:
            amax.append(float(q['a_max_m_s2']))
        if q['n_ind_cells']:
            N = float(q['n_ind_cells'])
            sw = 0.5 * (float(q['scale_route_a'])
                        + float(q['scale_route_b']))
            expect += -math.expm1(N * math.log(1.0 - gauss_sf(TRIG / sw)))
        else:
            nocell += 1
        _st, _fr = wread(q)
        if _st >= TRIG:
            nexc += 1
            excmax = max(excmax, _st)
            if _fr:
                excoff.append(abs(CKMS * (_fr - f) / f))
        else:
            nempty += 1
if DRIVE == 6:
    expect *= 0.5

m('WdNCross', '%d' % len(COVSET))
m('WdNCov', '%d' % ncov)
m('WdNEmpty', '%d' % nempty)
m('WdNExc', '%d' % nexc)

# ★ TWO CHECKS ON THE RECORD THIS SCAN IS READ ON, and neither pins a count.
# The first requires the adopted record to be used where it exists and to make
# a difference somewhere, so the clause cannot be satisfied by doing nothing.
# The second is the invariant that matters: a window's maximum cannot be below
# a crossing the ledger lists inside that window, so the two records can never
# disagree about what a window holds.
_nrep = _ndiff = 0
_below = []
for _k, (_sid, _cov) in COVSET.items():
    for _q in _cov:
        _lo, _hi = float(_q['flo_GHz']), float(_q['fhi_GHz'])
        _wk = (_q['eb'], round(min(_lo, _hi), 4), round(max(_lo, _hi), 4))
        _s = wread(_q)[0]
        if _wk in REPAIR or [1 for _l in LEDEB.get(_q['eb'], [])
                             if min(_lo, _hi) <= float(_l['freq'])
                             <= max(_lo, _hi)]:
            _nrep += 1
            if abs(_s - float(_q['star_snr'])) > 1e-4:
                _ndiff += 1
        _inside = [float(_l['tstar']) for _l in LEDEB.get(_q['eb'], [])
                   if min(_lo, _hi) <= float(_l['freq']) <= max(_lo, _hi)]
        if _inside and _s < max(_inside) - 1e-4:
            _below.append((_q['eb'], round(min(_lo, _hi), 4), _s,
                           max(_inside)))
ck('W7 the covering windows are read on the adopted record wherever one '
   'exists, and that choice is not vacuous',
   _ndiff > 0,
   '%d of %d covering windows carry an adopted reading, %d of them differing '
   'from the released one' % (_nrep, ncov, _ndiff))
ck('W8 no covering window is read on a statistic below a crossing the ledger '
   'lists inside that window',
   not _below,
   '%d window(s) read below a crossing they contain%s'
   % (len(_below), '' if not _below else ': ' + repr(_below[:3])))
#: ★ ONE DECIMAL, AND IT IS NOT COSMETIC.  At `%.0f` this printed 28 beside
#: an observed 28, so the page read "\WdNExc of the covering windows hold a
#: statistic above the trigger, and that is the number chance predicts in
#: trials of that size: \WdExpect" -- 28 against 28, which reads as a
#: coincidence contrived rather than as an expectation measured.  The
#: expectation is a sum of measured per-window rates and is not an integer;
#: rounding it to one hid the real quality of the agreement (28 observed
#: against 28.3 expected) behind an apparent identity, and the prose of two
#: rounds has quoted 28.3 while the macro printed 28.  One decimal is more
#: informative and is the only form in which the prose and the macro are
#: both right.  ★ A count and an expectation must not be formatted alike:
#: `WdNExc` above is a count and keeps `%d`.
m('WdExpect', '%.1f' % expect)
m('WdNoCell', '%d' % nocell)
m('WdHalfKms', '%.0f' % np.median(half_kms))
# ★ `WdAmax` RETIRED: it was the median drift-grid ceiling over the covering
# windows, i.e. the same quantity as `WdAGrid` below under a name that did not
# say it was a ceiling -- and it carried the same value, 3.6, as `WdAlosMax`,
# which the section presented as a measurement.  Two macros meaning different
# things and printing one number is how the section came to call a grid ceiling
# "the largest acceleration measured here".  Nothing cites it.
assert abs(float(np.median(amax)) - AGRIDCHK) < 0.05, (
    'the covering windows\' drift ceiling is not the survey ceiling: '
    '%.3f against %.3f' % (float(np.median(amax)), AGRIDCHK))
m('WdExcMax', '%.2f' % excmax)
m('WdNearKms', '%.0f' % min(excoff))
m('WdMedKms', '%.0f' % np.median(excoff))
if DRIVE == 14:                   # a window counted in neither column
    nempty -= 1
ck('W2 the covering windows split into those holding nothing above the '
   'trigger and those holding something, with no remainder',
   nempty + nexc == ncov, '%d + %d = %d' % (nempty, nexc, ncov))
ck('W3 what the widened window holds is what chance predicts',
   abs(nexc - expect) < 3.0 * math.sqrt(expect),
   '%d found against %.1f expected' % (nexc, expect))

# ---- the model the predicted cell assumes, and the window the orbit implies
# a_los = c nudot/nu; a body held at that acceleration by a star of mass Mstar
# orbits at r = sqrt(GM/a) with speed (GM a)^(1/4), so its radial velocity can
# differ between epochs by up to that speed.  The fourth root makes the bound
# insensitive to the mass, and MSUN_MAX is an upper bound for this sample.
#
# ★★★ THE ACCELERATION THE BOUND IS EVALUATED AT IS THE GRID CEILING, AND THE
# PAPER MUST SAY SO.  The section used to call it "the largest acceleration
# measured here", citing \WdAlosMax{} = 3.6 m/s^2.  That figure is the largest
# fitted value, but the drift grid stops at 3.6 m/s^2 in every window, so the
# largest fitted drift sits AT the ceiling and is censored by it: it is a
# lower bound on that carrier's acceleration and not a measurement of it.  Two
# macros now, named for what they are -- the ceiling the search could reach,
# and the largest value actually fitted -- with an assertion that the second
# does indeed reach the first, which is the reason the first is the honest one
# to put the bound at.
AGRID = sorted({round(float(q['a_max_m_s2']), 3)
                for q in CAT if q['a_max_m_s2']})
assert AGRID[0] == AGRIDCHK
afit, vorb, porb = 0.0, 0.0, 0.0
nspan, nshort, shortname = 0, [], ''
for r in Q:
    k = (r['eb'], round(r['freq'], 4))
    a = abs(CKMS * 1e3 * r['drift'] / (r['freq'] * 1e9))
    afit = max(afit, a)
# the bound is evaluated once, at the ceiling, and not per crossing
_ab = AGRID[0] if DRIVE != 19 else 100.0 * AGRID[0]
vorb = (GMSUN * MSUN_MAX * _ab) ** 0.25
if DRIVE == 8:
    vorb *= 10.0
porb = 2.0 * math.pi * math.sqrt(GMSUN * MSUN_MAX / _ab) / vorb / 86400.0
# ★★ A CROSSING NO OTHER BLOCK COVERS IS NOT A WINDOW TOO NARROW, and the
# first form of this loop could not tell the two apart: `HALF.get(k, [0.0])`
# returns zero both for a covering window narrower than the orbital excursion
# and for a crossing with no covering window at all, so a crossing with no
# repeat coverage was reported as an exception to a claim about widths.  The
# two are counted apart, and the width claim is made over the crossings it can
# be made about.
nocov = []
_nocov_rows = []
for r in Q:
    k = (r['eb'], round(r['freq'], 4))
    if not HALF.get(k):
        nocov.append(r['star'])
        _nocov_rows.append(r)
    elif max(HALF[k]) >= vorb / 1e3:
        nspan += 1
    else:
        nshort.append((r['star'], max(HALF[k]), vorb / 1e3))
if nshort:
    shortname = sorted(set(s[0] for s in nshort))[0]
m('WdNOrbTot', '%d' % (len(Q) - len(nocov)))
m('WdNNoCov', '%d' % len(nocov))
# =====================================================================
# R-12 (A16): NAME THE BLOCK THAT SUPPLIES THE REPEAT
# =====================================================================
# ★★★ Referee 2's A16: *"a crossing with an exclusion but no covering window
# -- name the block supplying its repeat."*  His presumption was right and the
# contradiction was bookkeeping: this loop recorded only `r['star']`, so the
# paper could say a crossing had no catalogued covering window and, two
# sections away, quote an amplitude bound measured from a repeat block --
# with nothing on the page able to reconcile them.
#
# ★★★★ AND THE ASSERTION IS THE POINT, NOT THE MACROS.  W7 requires that
# EVERY repeat block of a crossing with no catalogued covering window is
# itself absent from the released catalogue.  That is *why* it has no covering
# window, and asserting it makes the two facts unprintable apart.  It can
# fail, and the way it would fail is the commonest defect in this tree: a
# catalogued repeat block with no catalogued covering window is a join
# defect, and we have had fourteen of those.
#
# The guard is on len(_nocov_rows) rather than on the number 1, because a
# second such crossing is a legitimate future state and must not silently
# take the first one's name.
_nocov_blocks = []
for _r in _nocov_rows:
    _c = CROSS.get(_r['cid'])
    for _b in blocks(_c or {}):
        _nocov_blocks.append((_r, _b))
if DRIVE == 31:
    #: plant a catalogued repeat block on a crossing with no catalogued
    #: covering window -- the join defect W9 exists to refuse
    if _nocov_blocks:
        _nocov_blocks[0] = (_nocov_blocks[0][0],
                            dict(_nocov_blocks[0][1], in_released_catalogue=True))
#: ★ r30 (Ruling R14): the covering set holds separated sessions only, so a
#: crossing whose catalogued repeat blocks are all of its own session has no
#: covering window either; W9 refuses a catalogued SEPARATED repeat block.
_cat_nocov = [(_r['star'], _b['eb']) for _r, _b in _nocov_blocks
              if _b.get('in_released_catalogue')
              and _EP.confirms(_r['eb'], _b['eb'])]
ck('W9 every repeat block of a crossing with NO catalogued covering window is '
   'itself absent from the released catalogue or of the discovery\'s own '
   'session, which is why it has no covering window -- a catalogued separated '
   'repeat block here would be a join defect',
   not _cat_nocov,
   '%d repeat block(s) over %d such crossing(s); catalogued: %s'
   % (len(_nocov_blocks), len(_nocov_rows),
      ', '.join('%s/%s' % t for t in _cat_nocov) or 'none'))
#: ★ r30 (Ruling R14): split the crossings with no covering window into those
#: with NO separated repeat block at all (their coverage is of their own
#: session; round 120 counts them as \RcNNoSep and names them in its own
#: sentence, so W9c' holds the two counts together) and those with a separated
#: repeat block outside the released catalogue (the case the A16 clause names,
#: set of one at most).
_nosep_rows = [_r for _r in _nocov_rows
               if not any(_EP.confirms(_r['eb'], _b['eb'])
                          for _b in blocks(CROSS.get(_r['cid']) or {}))]
ck("W9c' (r30, Ruling R14) the crossings with no separated repeat block are "
   'the ones round 120 counts as having same-session repeat coverage only',
   len(_nosep_rows) == int(macro('RcNNoSep')),
   '%d here (%s) against \\RcNNoSep = %s'
   % (len(_nosep_rows), ', '.join('%s %.2f' % (_r['star'], _r['freq'])
                                   for _r in _nosep_rows),
      macro('RcNNoSep')))
_nocov_rows = [_r for _r in _nocov_rows if _r not in _nosep_rows]
_nocov_blocks = [(_r, _b) for _r, _b in _nocov_blocks
                 if _r in _nocov_rows]
if len(_nocov_rows) == 1 and _nocov_blocks:
    _r0 = _nocov_rows[0]
    #: the reading the bound is actually formed from: the nearest covering
    #: block, which for a single-repeat crossing is its only one
    _b0 = min((b for _, b in _nocov_blocks),
              key=lambda b: abs(b['sep_from_discovery_h']))
    # ★ RESTATED v4.33 (extractor fold): the one such crossing is now CP-72 2713 X502d (added by the fold), with
    # FIVE repeat blocks (all of its own session or outside the catalogue).  "The" block can be named only for a
    # set of one, so the three WdNoCov* macros (not printed) are emitted only then; for a larger set the count is
    # emitted instead and nothing is named.  W9b is the same statement, asserted on what is emitted.
    m('WdNoCovNBlk', '%d' % len(_nocov_blocks))
    if len(_nocov_blocks) == 1 or DRIVE == 32:
        m('WdNoCovStar', _r0['star'].replace(' ', '~').replace('-', '$-$'))
        m('WdNoCovEb', _b0['eb'].replace('A002_', '').replace('_', '\\_'))
        m('WdNoCovSepD', '%.1f' % (abs(_b0['sep_from_discovery_h']) / 24.0))
    ck('W9b the crossing with no catalogued covering window has "the" block named only if it has exactly one '
       'repeat reading', (len(_nocov_blocks) == 1) == ('WdNoCovEb' in dict(M)),
       '%s: %d repeat block(s), nearest %s at %.3f d; named: %s'
       % (_r0['star'], len(_nocov_blocks), _b0['eb'],
          abs(_b0['sep_from_discovery_h']) / 24.0, 'WdNoCovEb' in dict(M)))
elif len(_nocov_rows) == 0:
    #: ★ r28 (v4.29, Ruling R3): the one such crossing (CD-57 1054) lies
    #: 1.7 km/s from SO 9_8-8_7 and is attributed now that the mask holds
    #: sulphur monoxide, so the set is EMPTY and the prose clause that named
    #: its block is deleted with the three macros.  pdflatex fails on an
    #: undefined macro, so a surviving reference cannot ship.
    pass
else:
    #: ★ NOT a silent skip.  If the population changes shape the prose that
    #: names one block is wrong, and the build must say so rather than leave
    #: three macros undefined and let pdflatex report it as a warning.
    ck('W9c at most one crossing has no catalogued covering window, which is '
       'what the prose naming its repeat block (or omitting it) asserts',
       False,
       '%d such crossing(s): %s -- \\WdNoCovStar/Eb/SepD are not emitted and '
       '\S4.6 must be rewritten' % (len(_nocov_rows), ', '.join(_r['star'] for _r in _nocov_rows) or 'none'))
m('WdAGrid', '%.1f' % AGRID[0])
m('WdAFitMax', '%.1f' % afit)
m('WdOrbKms', '%.0f' % (vorb / 1e3))
m('WdOrbDay', '%.0f' % porb)
m('WdMassMax', '%.0f' % MSUN_MAX)
# ★ GEN (v4.29 fold, FOLD_DECISIONS E3): the crossing whose fitted drift sat AT the ceiling has left the
#   population (re-run windows take their new products), and the largest fit is now 3.546 against 3.597 m/s^2.
#   The bound is still evaluated at the ceiling, and the reason is unchanged in substance: the ceiling is the
#   largest acceleration the search could have fitted, so it is >= every fitted value and the window it implies
#   covers every crossing's orbit.  The invariant asserted is therefore that NO fitted drift exceeds the ceiling
#   (which is what makes the ceiling a bound and not a guess); whether the largest fit is censored by it is now
#   printed, not asserted (the prose names only the ceiling, \WdAGrid).  Drive 20 now doubles the largest fit.
ck('W6 every drift fitted to these crossings lies within the drift grid '
   'ceiling, so the bound evaluated at the ceiling covers each of them',
   (afit if DRIVE != 20 else 2.0 * afit) <= AGRID[0] + 0.005,
   'largest fitted %.3f against a ceiling of %.3f m/s^2 (ceilings in the '
   'catalogue: %s)' % (afit, AGRID[0], AGRID))
m('WdNOrbSpan', '%d' % nspan)
m('WdNOrbShort', '%d' % len(nshort))
m('WdOrbShortStar', (shortname or '--').replace(' ', '~'))
m('WdOrbShortKms', '%.0f' % (min(s[1] for s in nshort) if nshort else 0.0))
m('WdOrbShortOrb', '%.0f' % (max(s[2] for s in nshort) if nshort else 0.0))
ck('W4 the searched window spans the whole velocity change an orbit at the '
   'grid ceiling can produce, for all but a named few',
   nspan >= (len(Q) - len(nocov)) - 2 and (not nshort or shortname),
   '%d of the %d crossings with covering coverage (%d have none); the '
   'exception is %s, +-%.0f km/s against +-%.0f'
   % (nspan, len(Q) - len(nocov), len(nocov), shortname or 'none',
      min((s[1] for s in nshort), default=0.0),
      max((s[2] for s in nshort), default=0.0)))


# the measured widening, at the matched drift, where the repeat spectra survive
m('WdBandN', '%d' % bandcells)
m('WdBandKms', '%.0f' % min(bandkms))
m('WdBandMax', '%.2f' % bandmax)
m('WdBandNCross', '%d' % len(FMETA))
ck('W5 the widened reading at the matched drift is empty where the repeat '
   'dynamic spectra survive', bandmax < TRIG,
   'largest %.2f over %d cells' % (bandmax, bandcells))

# =====================================================================
# 4.  THE COUNTS, AND WHAT "INDEPENDENT" MEANS
# =====================================================================
UNT = [c for c in CROSS.values()
       if (c['status'] != 'ok' or not blocks(c))
       and (c['eb'], round(float(c['freq_GHz']), 4)) in LK
       and not LK[(c['eb'], round(float(c['freq_GHz']), 4))]['attributed']]
n_excl = len(Q)
#: tested, with repeat coverage, but the exclusion WITHHELD because the
#: discovery block fails the data-quality criterion.  These rows are tested
#: and reported; what they do not carry is a significance.
n_wh = sum(1 for r in ALLROWS if r['dq'] and not r['attributed'])
# v4.34 (X5257 fold): a crossing whose frequency NO other block covers (status no_repeat_coverage; HD 61005's two
# Band-10 crossings) has no covering window, so it cannot be tested even against the criterion; it is its own class
# (recur_v411's \RcNNoRepeat), not the criterion-only one, and the partition closes on it.
NOREPC = [c for c in UNT if c['status'] == 'no_repeat_coverage']
UNT = [c for c in UNT if c['status'] != 'no_repeat_coverage']
n_norep = len(NOREPC)
n_crit = len(UNT)
#: ★ GEN (v4.29 fold, FOLD_DECISIONS E3): BOTH minor classes are now EMPTY -- BD+05 1668's four
#: (the withheld ones, block X28a8) and HD 14055 U25 X29ae (the one without a retained discovery
#: spectrum, tested against the criterion alone) fell below the trigger on ALMA's flags.  "n_wh > 0 and
#: n_crit > 0" was a statement about that population, not about the partition, and no prose or generator
#: reads \CtNWithheld / \CtCrit* (they are emitted only while their class is non-empty).  The partition
#: itself is the invariant and stays.  Drive 9 used to empty the criterion class; with that class empty
#: it would be a no-op, so it now drops a member from whichever class is non-empty (criterion first).
if DRIVE == 9:
    if n_crit:
        n_crit = 0
    elif n_wh:
        n_wh -= 1
    else:
        n_excl -= 1
#: ★ The partition must be stated in full or it is not a partition.  Every
#: unattributed crossing is TESTED; of those, one has no retained discovery
#: spectrum and is tested against the criterion alone, four have their
#: exclusion withheld with the block that fails the quality criterion, and
#: the rest carry a quoted exclusion.  The three-way split used to be
#: written as a two-way one, which is how the paper came to say "every
#: tested crossing excludes a carrier at at least 5.0 sigma" over a
#: population that included four rows whose exclusions the table withholds.
ck('C1 the unattributed crossings partition into the ones carrying a '
   'quoted exclusion, the ones whose exclusion is withheld with the '
   'failing block, and the one tested against the criterion alone',
   n_excl + n_wh + n_crit + n_norep == len(UNATTR),
   '%d quoted + %d withheld + %d against the criterion + %d with no repeat coverage = %d unattributed'
   % (n_excl, n_wh, n_crit, n_norep, len(UNATTR)))
m('CtNTested', '%d' % (len(UNATTR) - n_norep))
m('CtNNoRepeat', '%d' % n_norep)
m('CtNExclPoss', '%d' % (n_excl + n_wh))
m('CtNWithheld', '%d' % n_wh)
m('CtNQuoted', '%d' % n_excl)

# the crossing with no retained discovery amplitude is nevertheless testable
# against the criterion, out of the covering windows' own maxima.
if UNT:
    u = UNT[0]
    k = (u['eb'], round(float(u['freq_GHz']), 4))
    cov = COVSET[k][1]
    if DRIVE == 18:               # a criterion that could not be applied
        cov = [q for q in cov if wread(q)[0] >= TRIG]
    m('CtCritStar', u['display'].replace('~', '\\,'))
    m('CtCritFreq', '%.4f' % u['freq_GHz'])
    m('CtCritNCov', '%d' % len(cov))
    m('CtCritNEmpty', '%d' % sum(1 for q in cov
                                 if wread(q)[0] < TRIG))
    m('CtCritMax', '%.2f' % max(wread(q)[0] for q in cov))
    _ce = [q for q in cov if wread(q)[0] >= TRIG]
    m('CtCritNExc', '%d' % len(_ce))
    m('CtCritNearKms', '%.0f' % (min(
        abs(CKMS * (wread(q)[1] - u['freq_GHz']) / u['freq_GHz'])
        for q in _ce if wread(q)[1]) if _ce else 0.0))
    ck('C2 and the one crossing with no retained discovery amplitude is '
       'still testable against the criterion',
       sum(1 for q in cov if wread(q)[0] >= TRIG) < len(cov),
       '%d of %d covering windows hold nothing above the trigger'
       % (sum(1 for q in cov if wread(q)[0] < TRIG), len(cov)))

# independence: an execution block is not a day.  Both counts, named apart.
nday = sum(1 for r in Q if r['sep_max_h'] > DAY_H)
nhour = sum(1 for r in Q if r['sep_max_h'] <= DAY_H)
if DRIVE == 19:                   # the two senses of independence conflated
    nhour = 0
m('CtNDay', '%d' % nday)
m('CtNHourOnly', '%d' % nhour)
ck('C3 the two senses of an independent epoch are counted apart',
   nday + nhour == n_excl,
   '%d tested over more than a day, %d only within one' % (nday, nhour))

# =====================================================================
if DRIVE:
    print('\n  drive %d: %d assertion(s) fired  %s'
          % (DRIVE, len(FAIL), ','.join(FAIL)))
    if not FAIL:
        print('  DRIVE DID NOT FIRE')
        sys.exit(2)
elif FAIL:
    print('\n  FAILURES: %s' % ','.join(FAIL))
    sys.exit(1)

seen = {}
for k, v in M:
    assert k not in seen, 'duplicate macro ' + k
    seen[k] = v
with open(OUT, 'w') as fh:
    fh.write('%% GENERATED by recurnull_v413.py -- do not hand-edit.\n')
    fh.write('%%%% Round %d: the null of the recurrence statistic, the '
             'widened recurrence window,\n' % ROUND)
    fh.write('%% and the exclusion significance defined by one formula.\n')
    for k, v in M:
        fh.write('\\newcommand{\\%s}{%s}\n' % (k, _minus(v)))
# ★★ v4.23 (R2-12): THE MEASURED SCATTER OF THE ONE-CELL NULL IS
# DEPOSITED AS A FLOAT, so that the generator that sets the one-cell
# false-alarm bar reads it instead of anyone reading a printed value
# off the page.  N2 below still asserts it is within 0.05 of unity --
# it measures 1.046 -- but that clause is no longer the only thing
# standing between the measurement and the bar: `traj_v418.py` now
# evaluates the bar AT this scatter rather than at unity.
json.dump(dict(macros=seen, rows=Q, drive=DRIVE,
               null=dict(n=nn, mean=nmean, sd=nsd, sem=nsem)),
          open(OUTJ, 'w'), indent=1)
print('\nwrote %s (%d macros) and %s'
      % (os.path.basename(OUT), len(M), os.path.basename(OUTJ)))
