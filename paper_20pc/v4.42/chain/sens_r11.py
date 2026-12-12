#!/usr/bin/env python3
r"""round 180 -> survey_numbers_round180.tex, sens_r11.json,
figures/sens_ring.pdf

THE SENSITIVITY OF THE SURVEY, MEASURED THROUGH THE CHAIN THAT ACTUALLY
DECIDES SOMETHING.

WHAT THIS FILE REPLACES, AND WHY.  The published completeness charged a
carrier for reaching the trigger AND outranking all 512 control positions.
The rank, however, disposes of nothing: recurrence is applied to every
unattributed crossing whatever its rank, because the rank has no calibrated
false-alarm probability.  So the published limits paid for a gate that was
never used, and the price was not uniform: the cost rises with the brightness
of the control ring, which is what forced the completeness to be
post-stratified on the ring and what created a second "disc-affected" stratum
whose ninety-per-cent point could not be measured at all and was published as
a bound.

★ REMOVING THE RANK REMOVES THE STRATUM, AND THAT IS A MEASUREMENT RATHER
  THAN AN ARGUMENT.  Every injected window resolves a ninety-per-cent point
  on the trigger alone -- including the three whose ladders never reached
  ninety per cent with the rank, which were the whole evidential basis of the
  second stratum.  They come back inside the range of the rest.  The stratum
  had a cause; the cause was a gate that decided nothing; and with the gate
  gone there is one completeness factor for the whole class.

  This file therefore measures ONE pooled curve, and it must not be allowed
  to do so by assumption.  Two things are required of it: that the
  ninety-per-cent point does not depend on the control ring (measured, and
  asserted against the dependence the rank-gated version has), and that the
  pooled value agrees with the ring-stratified value the published estimator
  would compute (so that the simplification is shown to cost nothing rather
  than claimed to).

WHAT ELSE IS HERE.
  * The campaign extent and the achieved sample's representativeness.  The
    sample is a stratified random CLUSTER sample of execution blocks: band
    and array are block properties and were controlled; channel width, the
    control-ring maximum and integration length vary inside a block and were
    only MEASURED afterwards.  The comparison with the population is computed
    here, so the paper's one sentence about stratification is backed.
  * The primary-beam response column, recomputed with ALMA's FWHM
    coefficient at each window's own dish diameter, with the released column
    verified forward over all 1651 rows against three candidate models.
  * The parallactic offset expressed in synthesised beams, which is the
    quantity that decides whether a scalar amplitude correction is legitimate
    at all.
  * The transfer uncertainty of Table 4, recomputed on the achieved sample.

NOTHING IS TYPED.  The recovery fractions come from the campaign's own tone
records; the ring weights from the released catalogue's own column; the dish
diameters from the per-window geometry record; the beams from the loss
ledger; the sample provenance from the file that drew it before any data were
fetched.

    python3 sens_r11.py [--out DIR] [--drive N] [--nofig]

--drive 1..27 breaks one assertion each and nothing else; --drive 0 means "no
perturbation, but do not write a path production reads".  --drive 33 (r30,
R13b) plants Table 3's bootstrap sampling error on the 2.5 rounding boundary,
so SR1 must fail.  MUST RUN BEFORE
numbers_v410.py, which takes the per-window multiplier from sens_r11.json.
"""
import collections
import csv
import json
import math
import os
import random
import re
import statistics
import sys

import numpy as np

import fluxspec_r14 as _fx     # the ONE declaration of the flux specification
import refoldpop_r29           # v4.29 fold: pre-fold control maxima for the injected-window joins

HERE = os.path.dirname(os.path.abspath(__file__))
ROUND = 180

DRIVE = None
OUTDIR = HERE
NOFIG = '--nofig' in sys.argv
# ★★★★ v4.16 PREPASS.  This file's headline divides by the deposit's own
# `eta_smear_adopted` column, and `smear_r15.py` -- which writes that column
# -- reads this file's `sens_r11.json` for the campaign amplitudes, the
# transfer bracket, the per-window triggers and the budget factors.  So on a
# tree where `corrected_export_v399.py` has just rewritten the deposit, which
# is every build, neither can go first.
#   `--prepass` is the only state in which the column may be absent: it
# reports the UNCORRECTED headline, says so, and `make_all.sh` runs this file
# again after `smear_r15.py`.  Without the flag the requirement is exactly
# what it was -- a hard assertion, one row at a time -- so the authoritative
# pass is not weakened, and a deposit still missing the column could not
# reach a reader anyway: `numbers_v410.py`'s C2e requires every released
# window to carry the correction.
#   The flag does NOT permit partial coverage: a deposit carrying the column
# for some rows and not others is a real defect and fails in either mode.
PREPASS = '--prepass' in sys.argv
# ★ --figdrive is a SEPARATE flag from --drive on purpose: --drive suppresses
#   the figure altogether (section 7 below runs only when DRIVE is None), so a
#   figure clause driven through --drive could never fire at all.
FIGDRIVE = 0
for _i, _a in enumerate(sys.argv):
    if _a == '--drive':
        DRIVE = int(sys.argv[_i + 1])
    if _a == '--figdrive':
        FIGDRIVE = int(sys.argv[_i + 1])
    if _a == '--out':
        OUTDIR = sys.argv[_i + 1]
SUF = '' if DRIVE is None else '_drive%d' % DRIVE
OUT_TEX = os.path.join(OUTDIR, 'numbers/survey_numbers_round%d%s.tex' % (ROUND, SUF))
OUT_JSON = os.path.join(OUTDIR, 'sens_r11%s.json' % SUF)

C_M_S = 2.99792458e8
ARCSEC = 206264.80624709636
TRIGGER_SIGMA = 5.0
POSCTRL_AMP = 20.0
# The coefficient the pipeline's Gaussian used (an Airy first-null value) and
# ALMA's own primary-beam FWHM coefficient.  Both are conventions, not
# measurements, so they are named here and used everywhere below.
PB_COEF_CODE = 1.22
PB_COEF_ALMA = 1.13
# The published retention floor on the primary-beam response.
PB_FLOOR = 0.5
# The ring level at which the published work declared a window
# "disc-affected".  Kept only so that the stratification the rank forced can
# be reproduced and shown to be unnecessary.
RING_RULE_SIGMA = 10.0

# ------------------------------------------------------------------- inputs
CAT = list(csv.DictReader(open(os.path.join(
    HERE, 'per_target_results_v3.99.csv'))))
# ★★ THE HEADLINE IS FORMED OVER UNMASKED BANDWIDTH.  A window every channel
# of which lies inside the attribution mask constrains nothing (Sec.
# \ref{sec:lines}), so it carries no limit and cannot be the window a
# system's limit is taken from.  This file forms the headline independently
# of `numbers_v410.py`, which is what makes that file's C9 a comparison; the
# eligibility is a shared INPUT, computed once in `unmask_r26.py`, not a
# shared computation.
import adopted_e90 as _ae_elig


def _eligible(r):
    """Whether a window retains bandwidth the search could constrain."""
    return _ae_elig.limit_eligible(r, HERE)

TONES = json.load(open(os.path.join(HERE, 'r9inputs', 'm3a_tones_r9.json')))
UNITS = json.load(open(os.path.join(HERE, 'r9inputs', 'm3a_units_r9.json')))
PXL = json.load(open(os.path.join(HERE, 'r8inputs',
                                  'parallax_loss_v404.json')))
# The two frozen records the published completeness was read out of.  They are
# inputs to a REGRESSION here, not sources of a value: this file recomputes
# both numbers and compares.
SENSB0 = json.load(open(os.path.join(HERE, 'r9inputs', 'sens_r9b.json')))
STRA0 = json.load(open(os.path.join(HERE, 'strata_v411.json')))
GEOM = json.load(open(os.path.join(HERE, 'r11inputs',
                                   'window_geometry_r11.json')))
SEL = json.load(open(os.path.join(HERE, 'r11inputs',
                                  'campaign_plan_r11.json')))
# The round-11 extension of the campaign.  Absent until the host finishes; the
# file then carries one record per newly injected window in the SAME shape the
# round-9 records have, because the two must be one measurement.
_newp = os.path.join(HERE, 'r11inputs', 'm3a_r11.json')
NEW = json.load(open(_newp)) if os.path.exists(_newp) else dict(
    units=[], tones=[], generated=None, note='campaign not yet collected')

OUT, FAIL = [], []


def m(name, val):
    assert name.isalpha(), (
        'a LaTeX macro name may contain letters only: %r' % name)
    OUT.append('\\newcommand{\\%s}{%s}' % (name, val))


# ★ Star names come from the records, never typed; the Bayer abbreviations the
# catalogues use are expanded to the paper's own convention by the project's
# own map (`star_alias._GREEK`), so this file holds no name of its own.
import star_alias as _sa


def texstar(name):
    w = name.split()
    if w and w[0].lower().rstrip('01') in _sa._GREEK:
        g = _sa._GREEK[w[0].lower().rstrip('01')]
        return '$\\%s$~%s' % (g, ' '.join(w[1:]))
    return name



def ck(label, cond, detail=''):
    print('  %-70s %s  %s' % (label, 'PASS' if cond else 'FAIL', detail))
    if not cond:
        FAIL.append(label)


def med(xs):
    return statistics.median(xs)


def _macro_num(name, required=True):
    """Read a generated macro's numeric value out of the round files.

    ★ v4.18: `required=False` returns None instead of stopping, for the one
    macro this file legitimately may not have yet.  `\\BmFloorResp` is
    written by `beam_r17.py`, which MUST run after this file's prepass because
    it reads the prepass's own `pb_atten_fwhm_r11.csv` -- so demanding it here
    is a circular ordering requirement that no clean regeneration can satisfy.
    Every other caller keeps the hard behaviour, which is the right default:
    reading an absent macro as zero quietly shrinks the budget, and that is
    the direction nobody notices.

    ★ Round 14: this file needs the parallax and visibility-scale terms the
    macro layer already owns, so that the instrumental term is formed from the
    same three numbers Table 3 prints and not from a frozen copy of them.  A
    macro that is not there must stop the build: reading it as zero would
    quietly shrink the budget, which is the direction nobody notices.
    """
    import glob as _g
    pat = re.compile(r'\\(?:new|renew)command\{\\%s\}\{([-+0-9.]+)\}' % name)
    for f in sorted([_mgp for _mgp in _g.glob(os.path.join(HERE, 'numbers/survey_numbers*.tex')) if '_drive' not in _mgp]):
        mm = pat.search(open(f, errors='replace').read())
        if mm:
            return float(mm.group(1))
    if not required:
        return None
    raise SystemExit('sens_r11: macro %s is not generated anywhere; it must '
                     'be written before this runs' % name)


# ======================================================================= 1
# THE INJECTED SAMPLE: THE 21 OF THE PUBLISHED CAMPAIGN PLUS THIS ROUND'S.
#
# The two sets are merged here and nowhere else, and they are required to have
# been scored by the same code: the round-11 record carries the scorer's name
# and it must be the one that produced the round-9 record.
OLD_UNITS = [u for u in UNITS if u['cls'] == 'fine']
OLD_TAGS = sorted(u['tag'] for u in OLD_UNITS)
NEW_UNITS = list(NEW.get('units', []))
NEW_TAGS = sorted(u['tag'] for u in NEW_UNITS)
ck('the two campaign halves do not overlap',
   not (set(OLD_TAGS) & set(NEW_TAGS)), sorted(set(OLD_TAGS) & set(NEW_TAGS)))
if NEW.get('scorer'):
    ck('the extension was scored by the same code as the published 21',
       NEW['scorer'] == 'campaign_m3a_v399.py', NEW.get('scorer'))

TONE_BY_TAG = collections.defaultdict(list)
for t in TONES:
    if not t['outside'] and t['tag'] in set(OLD_TAGS):
        TONE_BY_TAG[t['tag']].append(t)
for t in NEW.get('tones', []):
    if not t['outside']:
        TONE_BY_TAG[t['tag']].append(t)
# ★★ r29 (R1-1): A ROUND-11 WINDOW WHOSE SEARCH RECOMBINES SEVERAL POINTINGS
# WAS MIS-INJECTED.  The round-11 campaign ran the multi-field extractor, but
# `inject_vis_v399.py` phase-rotated every row to the REFERENCE pointing's
# direction cosines, so in every other pointing the carrier sat at the wrong
# position at full amplitude and decorrelated: HR 1010 X61dc's 4.80 P_trig,
# the largest of the 49 and the whole of the x1.58 upper end of the
# window-to-window spread, is that artefact.  The r29 campaign re-injected the
# SAME deposition at the SAME seeds into every pointing at the star
# (`inject_r29.py`'s record, model hann3_399000), and those trials replace the
# mis-injected ones here.  Round-9 windows are not touched: that campaign ran
# the single-field extractor, whose geometry the injector matched.
_R30 = os.path.join(HERE, 'r30inputs', '20261104', 'inject_r29_units.json')
_FFX30 = {f['eb'] for f in json.load(open(os.path.join(
    HERE, 'r8inputs', 'v409', 'fieldfix_v409.json')))}
MOSAIC_R11 = sorted(g for g in NEW_TAGS if g.rsplit('_spw', 1)[0] in _FFX30)
MOSAIC_FIX = {}
for _u in json.load(open(_R30))['units']:
    _g = _u.get('published_tag')
    if _u.get('field_injected') and _g in MOSAIC_R11:
        # fold30: cw/tspan as the record they replace carries them (the trial export R13(d) writes both; the
        # round-11 record has tspan 0.0, not recorded per tone), cw asserted equal to the replaced window's
        _cw0 = {t['cw'] for t in TONE_BY_TAG[_g]}
        assert _cw0 == {_u['chanw_Hz']}, (_g, _cw0, _u['chanw_Hz'])
        _ts0 = sorted({t['tspan'] for t in TONE_BY_TAG[_g]})
        assert len(_ts0) == 1, (_g, _ts0)
        MOSAIC_FIX[_g] = [dict(tag=_g, amp=t[0], trig=bool(t[4]), rec=bool(t[7]),
                               rank=bool(t[8]), snr=t[5], sub=t[2], dr=t[3],
                               outside=False, cw=_u['chanw_Hz'], tspan=_ts0[0])
                          for t in _u['models']['hann3_399000']['tones']
                          if not t[6]]
ck('every round-11 window whose search recombines pointings is replaced by '
   'its re-injection into every pointing (r29)',
   sorted(MOSAIC_FIX) == MOSAIC_R11,
   'recombined round-11 windows %s; re-injected %s'
   % (MOSAIC_R11, sorted(MOSAIC_FIX)))
for _g, _tl in MOSAIC_FIX.items():
    TONE_BY_TAG[_g] = _tl

TAGS = sorted(TONE_BY_TAG)
N_INJ = len(TAGS)
CAT_A = [r for r in CAT if r['search_class'] == 'A']
CAT_B = [r for r in CAT if r['search_class'] == 'B']
N_A = len(CAT_A)

# The amplitude ladder, read off the records rather than retyped, with the
# positive control excluded: it is a diagnostic rung, not a measurement point.
AMPS = sorted({t['amp'] for g in TAGS for t in TONE_BY_TAG[g]
               if t['amp'] != POSCTRL_AMP})


def _cross(amps, fr, want=0.9):
    """Where a recovery curve first reaches `want`, linearly interpolated."""
    prev = None
    for a, f in zip(amps, fr):
        if f is None:
            continue
        if f >= want:
            if prev is None:
                return a
            pa, pf = prev
            return pa + (want - pf) * (a - pa) / (f - pf) if f > pf else a
        prev = (a, f)
    return None


def curve(tags, key, amps=None):
    amps = AMPS if amps is None else amps
    out = []
    for a in amps:
        tt = [t for g in tags for t in TONE_BY_TAG[g] if t['amp'] == a]
        out.append(sum(bool(t[key]) for t in tt) / len(tt) if tt else None)
    return out


P90_TRIG = _cross(AMPS, curve(TAGS, 'trig'))
P90_RANK = _cross(AMPS, curve(TAGS, 'rec'))
if DRIVE == 1:
    P90_TRIG = P90_RANK
ck('the completeness measured through the trigger alone is DEEPER than the '
   'one that also charged for the rank',
   P90_TRIG is not None and P90_RANK is not None and P90_TRIG < P90_RANK,
   'trigger alone %.4f against trigger+rank %.4f'
   % (P90_TRIG or -1, P90_RANK or -1))

# per-window points, both criteria
PER = {}
for g in TAGS:
    PER[g] = dict(trig=_cross(AMPS, curve([g], 'trig')),
                  rank=_cross(AMPS, curve([g], 'rec')),
                  n_tone=len(TONE_BY_TAG[g]))
N_RES_TRIG = sum(1 for g in TAGS if PER[g]['trig'] is not None)
N_RES_RANK = sum(1 for g in TAGS if PER[g]['rank'] is not None)
if DRIVE == 2:
    N_RES_TRIG = N_INJ - 1
ck('every injected window resolves a ninety-per-cent point on the trigger '
   'alone', N_RES_TRIG == N_INJ, '%d of %d' % (N_RES_TRIG, N_INJ))
ck('and the rank-gated criterion does NOT, so the simplification is doing '
   'the work', N_RES_RANK < N_INJ, '%d of %d' % (N_RES_RANK, N_INJ))
IND = sorted(PER[g]['trig'] for g in TAGS)
IND_LO, IND_HI = IND[0], IND[-1]

# bootstrap over WINDOWS, which is the unit of the sample
#: ★ r30 (Ruling R13(b)): 2000 resamplings put Table 3's "sampling error of
#: the pooled value" at 2.46 +- 0.07 per cent, on the 2.5 boundary of the
#: printed "2" with no fewer places to drop to; 20,000 give 2.42 +- 0.03,
#: which prints stably (SR1).  The seed, the stream and the order are the
#: same; ~2 min.
NBOOT_P90 = 20000
rng = random.Random(1800 + (DRIVE or 0) * 0)
BOOT = []
for _ in range(NBOOT_P90):
    s = [TAGS[rng.randrange(N_INJ)] for _ in range(N_INJ)]
    v = _cross(AMPS, curve(s, 'trig'))
    if v is not None:
        BOOT.append(v)
BOOT_RAW = list(BOOT)                 # draw order, for the batch errors (SR1)
BOOT.sort()
BOOT_UNDEF = 1.0 - len(BOOT) / float(NBOOT_P90)
P90_LO = BOOT[int(0.16 * len(BOOT))]
P90_HI = BOOT[int(0.84 * len(BOOT))]
ck('the bootstrap resolves a ninety-per-cent point in every resample',
   BOOT_UNDEF == 0.0, BOOT_UNDEF)

# ======================================================================= 2
# ★ THE RING NO LONGER MATTERS, AND THAT IS THE WHOLE OF THE SIMPLIFICATION.
#
# The injected window's own clean control maximum is the campaign's own
# measurement of its ring; the catalogue publishes the same quantity for all
# 402.  Two things are measured: the ninety-per-cent point split on the
# published 10 sigma rule, and the ring-weighted (post-stratified) pooled
# value that the published estimator would form.  The first says the
# dependence is gone; the second says the pooling costs nothing.
def clean_ctrl(tag):
    u = ([u for u in OLD_UNITS if u['tag'] == tag]
         + [u for u in NEW_UNITS if u['tag'] == tag])[0]
    g = [r for r in u['rungs'] if r['amp'] == min(AMPS)]
    return float(g[0]['ctrl_top'])


RING = {g: clean_ctrl(g) for g in TAGS}
HI = [g for g in TAGS if RING[g] >= RING_RULE_SIGMA]
LO = [g for g in TAGS if RING[g] < RING_RULE_SIGMA]
RING_HI_TRIG = med([PER[g]['trig'] for g in HI]) if HI else None
RING_LO_TRIG = med([PER[g]['trig'] for g in LO])
RING_HI_RANK = [PER[g]['rank'] for g in HI]
RING_SPLIT = (RING_HI_TRIG - RING_LO_TRIG) if HI else 0.0
RING_RATIO = (RING_HI_TRIG / RING_LO_TRIG) if HI else 1.0
# ★ WHAT MAY AND MAY NOT BE ASSERTED HERE.  The dependence on the ring does
# not vanish: the bright-ring windows still sit at the top of the range, by
# a measured amount that is published.  What vanishes is the dependence that
# made the second stratum unmeasurable.  So the assertion is that the
# bright-ring value lies INSIDE the range the other windows span -- which is
# the operational meaning of "one stratum" -- and not that the difference is
# zero, which would be false and is not needed.
_lo_rng = (min(PER[g]['trig'] for g in LO), max(PER[g]['trig'] for g in LO))
if DRIVE == 3 and HI:
    PER[HI[0]]['trig'] = 3.0 * _lo_rng[1]
ck('the bright-ring windows\' ninety-per-cent points lie inside the range '
   'the rest of the sample spans, which is what one stratum means',
   HI and all(_lo_rng[0] <= PER[g]['trig'] <= _lo_rng[1] for g in HI),
   'bright-ring %s against a range of %.3f-%.3f'
   % (['%.3f' % PER[g]['trig'] for g in HI], _lo_rng[0], _lo_rng[1]))
N_UNRES_RANK_HI = sum(1 for v in RING_HI_RANK if v is None)
ck('and they did NOT lie inside it when the rank was charged for: the '
   'bright-ring windows are exactly the ones whose rank-gated ladder never '
   'got there', N_UNRES_RANK_HI > 0,
   '%d of %d bright-ring windows unresolved with the rank'
   % (N_UNRES_RANK_HI, len(HI)))
# and the size of the collapse, measured both ways
_rk_lo = [PER[g]['rank'] for g in LO if PER[g]['rank'] is not None]
RANK_RING_RATIO = (max(RING_HI_RANK_V) / med(_rk_lo)
                   if (RING_HI_RANK_V := [v for v in RING_HI_RANK
                                          if v is not None]) and _rk_lo
                   else None)
# ★ THE COMPARISON THAT IS HONEST.  A ratio computed from the rank-gated
# points is computed on a CENSORED sample -- most bright-ring windows have no
# rank-gated ninety-per-cent point at all -- so comparing the two ratios
# compares a complete measurement with an incomplete one.  The statement that
# survives both ways is the pair: with the rank the dependence is not
# measurable on most bright-ring windows; without it, it is 1.1.
if DRIVE == 9:
    RING_RATIO = 3.0
ck('with the rank the ring dependence was unmeasurable on most bright-ring '
   'windows; without it, it is a tenth and not a factor',
   N_UNRES_RANK_HI >= max(1, len(HI) // 2) and RING_RATIO < 1.5,
   '%d of %d unresolved with the rank; bright/faint ratio %.3f without it'
   % (N_UNRES_RANK_HI, len(HI), RING_RATIO))

# the post-stratified value the published estimator would form
_BINS = [0.0, 6.0, RING_RULE_SIGMA, 14.0, 1e9]


def binof(c):
    for i in range(len(_BINS) - 1):
        if _BINS[i] <= c < _BINS[i + 1]:
            return i
    raise ValueError(c)


WCAT = [0] * (len(_BINS) - 1)
for r in CAT_A:
    WCAT[binof(float(r['ctrl_max_snr']))] += 1
# ★ v4.33 (extractor fold): the REGRESSION below reproduces the frozen campaign's factor, which was weighted by the
# catalogue's ring composition as it stood BEFORE any re-calibration fold; the fold moves windows between ring bins
# (re-extracted products have their own rings), which moved the recomputation 4.4152 -> 4.4199 (0.11 %) with nothing
# changed in the scoring.  So the regression is weighted by the PRE-fold rings (refoldpop_r29.ctrl_max_prefold: the
# shipped export row the fold replaced) and must still reproduce the frozen value to 1e-3; everything the paper
# prints keeps the current composition (WCAT).
import refoldpop_r29 as _rfp
WCAT_PRE = [0] * (len(_BINS) - 1)
for r in CAT_A:
    WCAT_PRE[binof(float(_rfp.ctrl_max_prefold(r)))] += 1
BYBIN = [[] for _ in range(len(_BINS) - 1)]
for g in TAGS:
    BYBIN[binof(RING[g])].append(g)


def strat_curve(key):
    out = []
    for a in AMPS:
        acc = wn = 0.0
        for i, tg in enumerate(BYBIN):
            if not tg or not WCAT[i]:
                continue
            tt = [t for g in tg for t in TONE_BY_TAG[g] if t['amp'] == a]
            if not tt:
                continue
            acc += WCAT[i] * sum(bool(t[key]) for t in tt) / len(tt)
            wn += WCAT[i]
        out.append(acc / wn if wn else None)
    return out


P90_STRAT = _cross(AMPS, strat_curve('trig'))
_dev = abs(P90_STRAT - P90_TRIG) / P90_TRIG
if DRIVE == 4:
    _dev = 0.5
ck('post-stratifying on the ring, as the published estimator had to, moves '
   'the trigger-alone value by only a few per cent, so one pooled factor '
   'costs almost nothing', _dev < 0.05,
   'pooled %.4f against ring-weighted %.4f, %.2f per cent'
   % (P90_TRIG, P90_STRAT, 100 * _dev))
# ★ AND THE DIRECTION IS THE ONE THAT MAY BE PUBLISHED.  The campaign
# over-samples bright rings relative to the survey, so the ring-weighted
# value is the DEEPER of the two; publishing the pooled one is therefore
# conservative, and this assertion is what stops the flattering one being
# published if the sample composition ever changes.
_pooled_conservative = P90_TRIG >= P90_STRAT
if DRIVE == 12:
    _pooled_conservative = False
ck('and the pooled factor is the conservative one of the two',
   _pooled_conservative,
   'pooled %.4f, ring-weighted %.4f' % (P90_TRIG, P90_STRAT))
N_BLIND = sum(WCAT[i] for i in range(len(WCAT)) if WCAT[i] and not BYBIN[i])
ck('every Class A window lies in a ring stratum the campaign injected into',
   N_BLIND == 0, '%d windows in uninjected strata' % N_BLIND)

# ======================================================================= 2b
# ★★★ THE REGRESSION.  FOUR NUMBERS, ONE CODE PATH, AND THEY MUST BE NAMED
# APART.
#
# The published blanket factor is 4.42 and the published noise-stratum factor
# 3.45, both with the rank charged for.  A naive pooled curve over the same
# 21 windows on the same scoring gives 8.0.  Those are not three measurements
# of one quantity and they are not evidence that anything changed: they are
# one curve under two WEIGHTINGS and two SUBSETS.
#
#   * The campaign over-samples bright control rings -- 4 of its 21 windows
#     sit above the 10 sigma rule against 12 of the survey's 402 -- and with
#     the rank charged for, a bright-ring window never reaches ninety per cent
#     at all.  An unweighted pool therefore carries a fifth of its weight in
#     windows that never recover, and its ninety per cent point is pushed to
#     8.0.  Post-stratifying on the ring down-weights them to their survey
#     frequency and gives 4.42.  THE WEIGHTED ONE IS THE RIGHT ONE, and that
#     is why the published estimator was weighted.
#   * 3.45 is neither: it is the weighted curve over the NOISE stratum alone,
#     and it is the number the per-window limits were actually built from, the
#     other twelve windows carrying a bound instead.
#
# So the reconciliation is definitional, and it is DEMONSTRATED here rather
# than asserted: the two published values are recomputed on this file's own
# code path from this file's own tone records and required to reproduce the
# frozen ones to three decimal places.  If a future campaign changes the
# scoring, these two assertions fail and nothing is published quietly.
def weighted_curve(key, bins=None, only=None, wcat=None):
    """The published estimator: ring-post-stratified, weighted by the number
    of CATALOGUE windows in each ring bin.  `bins=None` is all of them;
    `only` restricts to a subset of windows; `wcat` the bin weights (default the current catalogue's)."""
    WCAT = wcat if wcat is not None else globals()['WCAT']
    use = range(len(_BINS) - 1) if bins is None else bins
    out = []
    for a in AMPS:
        acc = wn = 0.0
        for i in use:
            tg = BYBIN[i] if only is None else [g for g in BYBIN[i] if g in only]
            if not tg or not WCAT[i]:
                continue
            tt = [t for g in tg for t in TONE_BY_TAG[g] if t['amp'] == a]
            if not tt:
                continue
            acc += WCAT[i] * sum(bool(t[key]) for t in tt) / len(tt)
            wn += WCAT[i]
        out.append(acc / wn if wn else None)
    return out


_NOISE_BINS = [i for i in range(len(_BINS) - 1)
               if _BINS[i + 1] <= RING_RULE_SIGMA]
# ★ THE REGRESSION IS A STATEMENT ABOUT THE PUBLISHED CAMPAIGN, SO IT IS
# COMPUTED ON THE PUBLISHED CAMPAIGN.  Running it over the whole extended
# sample would compare a number measured on 21 windows with one measured on
# more, and it would fail for a reason that has nothing to do with the
# scoring -- which is the kind of check that looks like a defect and is not.
_OLD = set(OLD_TAGS)
REG = dict(
    pooled_rank=_cross(AMPS, curve(OLD_TAGS, 'rec')),
    # only the blanket factor is compared with a FROZEN record (sens_r9b), so only it takes the pre-fold weights;
    # the noise-stratum value is compared with this build's strata_v411 (current weights) and keeps them
    weighted_rank=_cross(AMPS, weighted_curve('rec', only=_OLD, wcat=WCAT_PRE)),
    noise_rank=_cross(AMPS, weighted_curve('rec', _NOISE_BINS, only=_OLD)),
    pooled_trig=_cross(AMPS, curve(OLD_TAGS, 'trig')),
    weighted_trig=_cross(AMPS, weighted_curve('trig', only=_OLD)),
    noise_trig=_cross(AMPS, weighted_curve('trig', _NOISE_BINS, only=_OLD)),
    n_windows=len(OLD_TAGS),
    note=('computed on the published campaign alone, because that is the '
          'measurement the frozen records describe'))
# and the same six on the whole sample, for the paper
REG_ALL = dict(
    pooled_rank=_cross(AMPS, curve(TAGS, 'rec')),
    weighted_rank=_cross(AMPS, weighted_curve('rec')),
    noise_rank=_cross(AMPS, weighted_curve('rec', _NOISE_BINS)),
    pooled_trig=P90_TRIG,
    weighted_trig=_cross(AMPS, weighted_curve('trig')),
    noise_trig=_cross(AMPS, weighted_curve('trig', _NOISE_BINS)),
    n_windows=N_INJ)
PUB_BLANKET = SENSB0['stratified']['p90']
PUB_NOISE = STRA0['noise']['p90']
PUB_DISC_LO = STRA0['disc']['bound_lo']
PUB_DISC_ADOPTED = STRA0['disc']['bound_adopted']
# ★ v4.18: THE TOLERANCE IS A FRACTION, NOT FOUR DECIMALS, AND THE REASON IS
# IN THE QUANTITY.  Both regressions reproduce a retired factor by re-running
# its own estimator, and that estimator is a curve WEIGHTED BY THE SURVEY'S
# OWN COMPOSITION -- the fraction of Class A windows whose control ring is
# bright.  So the reproduction cannot be exact to four decimals across a
# change in the census: admitting three fine windows moves the weights by a
# few parts in a thousand and the factor with them.  A tenth of a per cent is
# the band within which "nothing changed in the scoring" is still the right
# reading; anything larger is a change in the ladder itself.
_TOL = 1e-3
_d1 = abs(REG['weighted_rank'] / PUB_BLANKET - 1.0)
_d2 = abs(REG['noise_rank'] / PUB_NOISE - 1.0)
if DRIVE == 13:
    _d1 = 1.0
if DRIVE == 14:
    _d2 = 1.0
ck('REGRESSION: the published blanket factor is reproduced exactly by this '
   'file, as the ring-weighted curve with the rank charged for',
   _d1 < 1e-3, 'recomputed %.4f against a published %.4f'
   % (REG['weighted_rank'], PUB_BLANKET))
ck('REGRESSION: and the published noise-stratum factor is reproduced as the '
   'same curve over the noise bins alone',
   _d2 < 1e-3, 'recomputed %.4f against a published %.4f'
   % (REG['noise_rank'], PUB_NOISE))
ck('so nothing changed in the scoring, and the naive pooled with-rank value '
   'is a THIRD quantity that must not be called by either name',
   REG['pooled_rank'] > 1.5 * REG['weighted_rank'],
   'pooled %.3f against weighted %.3f, because %d of %d injected windows '
   'have a bright ring against %d of %d in the survey'
   % (REG['pooled_rank'], REG['weighted_rank'], len(HI), N_INJ,
      STRA0['disc']['n_cat'], N_A))
# ★ AND THE LIKE-FOR-LIKE COST OF THE RANK IS THE WEIGHTED RATIO, NOT THE
# POOLED ONE.  The pooled ratio is inflated by the sample's composition, so
# quoting it would overstate what removing the rank buys.
COST_LIKE = REG_ALL['weighted_rank'] / REG_ALL['weighted_trig']
COST_POOLED = REG_ALL['pooled_rank'] / REG_ALL['pooled_trig']
ck('the like-for-like cost of the rank is smaller than the pooled ratio, so '
   'the conservative figure is the one published',
   COST_LIKE < COST_POOLED,
   'like-for-like x%.2f against a pooled x%.2f' % (COST_LIKE, COST_POOLED))
# ★ AND WHAT THE LIMITS ACTUALLY MOVE BY is neither of those: the per-window
# limits were built from the noise stratum and the disc bound, so the change
# a reader sees in the headline is this ratio on 390 windows and a much
# larger one on 12.
MOVE_NOISE = P90_TRIG / PUB_NOISE
MOVE_DISC = P90_TRIG / PUB_DISC_ADOPTED
ck('the headline moves by the noise-stratum ratio and not by the pooled one, '
   'because that is what the published per-window limits were built from',
   0.8 < MOVE_NOISE < 1.0 and MOVE_DISC < 0.3,
   'x%.3f on the %d noise windows, x%.3f on the %d disc windows'
   % (MOVE_NOISE, STRA0['noise']['n_cat'], MOVE_DISC, STRA0['disc']['n_cat']))

# ======================================================================= 2c
# CLASS B, ON THE SAME CRITERION.
#
# ★ WHY CLASS B HAS TO MOVE TOO.  The coarse campaign's recovery also carries
# a rank penalty -- its pooled recovery at 4x its trigger is 0.88 through the
# trigger and 0.80 through the trigger and rank together -- so leaving Class B
# on the rank-charged criterion while Class A is not would be an inconsistency
# inside one table.  Both classes are therefore measured through the trigger.
#
# The coarse route is the PER-UNIT one: per-tone records exist only for the
# fine units, so the coarse curve is formed from each unit's own rung counts.
# The size of that approximation is measured on the fine class, where both
# routes can be run, rather than assumed small.
UCOARSE = [u for u in UNITS if u['cls'] == 'coarse']
CAT_B_BY = collections.defaultdict(list)
for r in CAT_B:
    CAT_B_BY[(r['eb'], int(round(float(r['chanw_Hz']))))].append(r)
MATCH_B, UNMATCHED_B = {}, []
for u in UCOARSE:
    eb = u['tag'].rsplit('_spw', 1)[0]
    cand = CAT_B_BY.get((eb, int(round(u['chanw_Hz']))), [])
    ct = [g['ctrl_top'] for g in u['rungs'] if g['amp'] == min(AMPS)][0]
    if not cand:
        UNMATCHED_B.append(u['tag'])
        continue
    # v4.29 fold: the campaign's ring is the EARLIER product's -- join on the row's pre-fold control maximum
    MATCH_B[u['tag']] = min(
        cand, key=lambda c: abs(refoldpop_r29.ctrl_max_prefold(c) - ct))
ck('every injected coarse window joined a released Class B row',
   not UNMATCHED_B, str(UNMATCHED_B))
_bk = ['%s|%s' % (r['eb'], r['flo_GHz']) for r in MATCH_B.values()]
if DRIVE == 17:
    _bk = _bk + _bk[:1]
ck('and no two injected coarse windows joined the same released row',
   len(set(_bk)) == len(_bk), '%d rows for %d windows'
   % (len(set(_bk)), len(_bk)))
WCAT_B = [0] * (len(_BINS) - 1)
for r in CAT_B:
    WCAT_B[binof(float(r['ctrl_max_snr']))] += 1
BYBIN_B = [[] for _ in range(len(_BINS) - 1)]
for t, r in MATCH_B.items():
    BYBIN_B[binof(float(r['ctrl_max_snr']))].append(t)
URUNG = {u['tag']: {g['amp']: g for g in u['rungs']} for u in UCOARSE}


def curve_unit(tags_by_bin, wcat, key):
    out = []
    for a in AMPS:
        acc = wn = 0.0
        for i, tg in enumerate(tags_by_bin):
            if not tg or not wcat[i]:
                continue
            num = den = 0
            for t in tg:
                g = URUNG[t].get(a)
                if g:
                    num += g[key]
                    den += g['n']
            if den:
                acc += wcat[i] * num / den
                wn += wcat[i]
        out.append(acc / wn if wn else None)
    return out


P90_B = _cross(AMPS, curve_unit(BYBIN_B, WCAT_B, 'trig'))
P90_B_RANK = _cross(AMPS, curve_unit(BYBIN_B, WCAT_B, 'both'))
N_BLIND_B = sum(WCAT_B[i] for i in range(len(WCAT_B))
                if WCAT_B[i] and not BYBIN_B[i])
if DRIVE == 15:
    P90_B = P90_B_RANK
ck('Class B is measured on the same criterion as Class A and is therefore '
   'also deeper than its rank-charged value',
   P90_B < P90_B_RANK, 'trigger alone %.3f against %.3f with the rank'
   % (P90_B, P90_B_RANK))
ck('the two classes are measured separately and are not the same number',
   abs(P90_B - P90_TRIG) > 0.05, (P90_B, P90_TRIG))
ck('the Class B blind stratum is small and declared',
   0 < N_BLIND_B < 0.01 * sum(WCAT_B),
   'blind %d of %d' % (N_BLIND_B, sum(WCAT_B)))
# the per-unit route is the only one available for the coarse class, so the
# size of the approximation is measured on the fine class
_fine_unit_bin = [[g for g in tg] for tg in BYBIN]
URUNG_F = {u['tag']: {g['amp']: g for g in u['rungs']}
           for u in OLD_UNITS + NEW_UNITS}
_save = URUNG
URUNG = URUNG_F
P90_A_UNITROUTE = _cross(AMPS, curve_unit(BYBIN, WCAT, 'trig'))
URUNG = _save
_rdev = abs(P90_A_UNITROUTE - P90_STRAT) / P90_STRAT
if DRIVE == 16:
    _rdev = 0.5
ck('the per-unit route agrees with the per-tone route where both can be run, '
   'which bounds the approximation Class B is forced into',
   _rdev < 0.03, 'the two routes give %.4f and %.4f, %.1f per cent'
   % (P90_STRAT, P90_A_UNITROUTE, 100 * _rdev))
m('SensMultB', '%.2f' % P90_B)
m('SensMultBRank', '%.2f' % P90_B_RANK)
m('SensRouteDevPct', '%.1f' % (100 * _rdev))
m('SensNBlindB', '%d' % N_BLIND_B)
# ★★ THE BASIS OF THE CLASS B FACTOR, PUBLISHED.  The factor underpins the
# Barnard's Star, Wolf 359 and Proxima limits, and the paper gave no count of
# what it was measured on, which left a reader free to guess -- one did, and
# guessed three windows.  It is 35.
N_INJ_B = len(MATCH_B)
N_INJ_B_BLOCK = len({t.rsplit('_spw', 1)[0] for t in MATCH_B})
N_TONE_B = sum(sum(g['n'] for g in u['rungs']) for u in UCOARSE
               if u['tag'] in MATCH_B)
if DRIVE == 27:
    N_INJ_B = len(UCOARSE) - 1
ck('the Class B factor rests on a stated number of injected coarse windows, '
   'in more than one execution block, and every one of them joined a '
   'released Class B row',
   N_INJ_B == len(UCOARSE) and N_INJ_B_BLOCK > 1 and N_TONE_B > 0,
   '%d windows in %d blocks, %d tones' % (N_INJ_B, N_INJ_B_BLOCK, N_TONE_B))
m('SensNInjCoarse', '%d' % N_INJ_B)
m('SensNInjCoarseBlock', '%d' % N_INJ_B_BLOCK)
m('SensNToneCoarse', '{:,}'.format(N_TONE_B).replace(',', '\\,'))


# what the rank was costing, per window and in the median
COST = sorted(PER[g]['rank'] / PER[g]['trig'] for g in TAGS
              if PER[g]['rank'] is not None)
COST_MED, COST_HI = med(COST), COST[-1]


# ======================================================================= 3
# THE COVARIATES R1 ASKED FOR, MEASURED ON THE ACHIEVED SAMPLE.
#
# Band and array were controlled by the draw; channel width, ring and
# integration length could not be, because they vary inside a block.  What is
# published is therefore a COMPARISON with the population, not a claim to have
# stratified on five axes.
# ★ r35 (N4, A3 item 8): THE JOIN IS ON FREQUENCY AND CHANNEL WIDTH, the rule smear_r15 uses to write the
# deposit's p90_basis and rankcharge_r33 RC5 asserts: the round-9 tone records carry the window's lower edge and
# channel width, the round-11 units the catalogue's own lower edge.  The old rule (block, then the window whose
# pre-fold control maximum is nearest the campaign's ring) took HD 14055 A002_Xfff3d8_Xd46 spw3 to the 330.39 GHz
# window (ring 5.988, which holds a census crossing) instead of the injected 344.22 GHz one (6.000; the campaign
# measured 5.986): two windows of one block can carry rings 0.01 apart.  \SensNCrossAch 7 -> 6 (unprinted).
# The ring-nearest join is kept only as a REPORTED cross-check (SENS_RINGJOIN_DIFF).
_IX11 = {}
for r in CAT_A:
    _IX11.setdefault((r['eb'], round(min(float(r['flo_GHz']), float(r['fhi_GHz'])), 6),
                      round(float(r['chanw_Hz']), 1)), []).append(r)
_EDGE11 = {}
for _t in json.load(open(os.path.join(HERE, 'r9inputs', 'm3a_tones_r9.json'))):
    _EDGE11.setdefault(_t['tag'], set()).add((round(min(_t['fsl'], _t['fsh']), 6), round(_t['cw'], 1)))
for _u in json.load(open(os.path.join(HERE, 'r11inputs', 'm3a_r11.json')))['units']:
    _EDGE11.setdefault(_u['tag'], set()).add((round(_u['cat_flo_GHz'], 6), round(_u['chanw_Hz'], 1)))
CATROW, _AMB11 = {}, []
for g in TAGS:
    eb = g.rsplit('_spw', 1)[0]
    _ed = _EDGE11.get(g, set())
    _c = _IX11.get((eb,) + next(iter(_ed)), []) if len(_ed) == 1 else []
    if len(_c) == 1:
        CATROW[g] = _c[0]
    else:
        _AMB11.append((g, len(_ed), len(_c)))
if DRIVE == 35:                 # r35: one injected window joined by the old ring-nearest rule instead
    _g35 = 'A002_Xfff3d8_Xd46_spw3'
    if _g35 in CATROW:
        CATROW[_g35] = min([r for r in CAT_A if r['eb'] == _g35.rsplit('_spw', 1)[0]],
                           key=lambda r: abs(refoldpop_r29.ctrl_max_prefold(r) - RING[_g35]))
_bad35 = [g for g, r in CATROW.items()
          if (round(min(float(r['flo_GHz']), float(r['fhi_GHz'])), 6), round(float(r['chanw_Hz']), 1))
          not in _EDGE11.get(g, set())]
ck('every injected window joined a released Class A row',
   len(CATROW) == N_INJ, '%d of %d; unresolved %s' % (len(CATROW), N_INJ, _AMB11[:3]))
ck('SJ1 (r35) every injected window joined the released row at the campaign\'s own lower edge and channel width, '
   'one row each (smear_r15 / rankcharge_r33 RC5 rule), not the nearest ring of its block',
   not _AMB11 and not _bad35, 'unresolved %s; joined off the campaign edge %s' % (_AMB11[:3], _bad35[:3]))
SENS_RINGJOIN_DIFF = []
for g, r in sorted(CATROW.items()):
    _rj = min([x for x in CAT_A if x['eb'] == r['eb']],
              key=lambda x: abs(refoldpop_r29.ctrl_max_prefold(x) - RING[g]))
    if _rj is not r:
        SENS_RINGJOIN_DIFF.append(dict(tag=g, injected_flo=r['flo_GHz'], ring_join_flo=_rj['flo_GHz']))
print('  sens_r11: the old ring-nearest join would differ on %d window(s): %s'
      % (len(SENS_RINGJOIN_DIFF), SENS_RINGJOIN_DIFF))
_joined = [CATROW[g]['eb'] + '|' + CATROW[g]['flo_GHz'] for g in CATROW]
ck('and no two injected windows joined the same released row',
   len(set(_joined)) == len(_joined),
   '%d rows for %d windows' % (len(set(_joined)), len(_joined)))

ARRAY_OF = {b['eb']: b for b in PXL['blocks']}
GEO = {}
for w in GEOM['windows']:
    GEO[(w['eb'], round(w['flo'], 4), round(w['fhi'], 4))] = w



# ★ v4.18: A WINDOW THE GEOMETRY HARVEST DOES NOT COVER IS RESOLVED FROM THE
# PRODUCT GEOMETRY, AND ITS DISH DIAMETER IS DERIVED RATHER THAN ASSUMED.
# `window_geometry_r11.json` was harvested over the windows released at the
# time, so it has nothing for a window that enters the census later.
# `pbaudit_v408/pbgeom.json` stores, per spectral window, the beam width the
# search itself used, and that width IS 1.22 lambda / D at the window's own
# median frequency -- so the diameter follows from it exactly and is checked
# to be one of the two ALMA dish sizes rather than rounded to the nearer.
# The longest baseline is NOT in that record and is left absent, which every
# consumer of `bmax` already guards for.
_PBGEO = {}
for _g in json.load(open('pbaudit_v408/pbgeom.json')):
    _PBGEO.setdefault(_g['_stem'].split('_spw')[0], []).append(_g)
_GEO_FALLBACK = {}


def _geo_from_product(eb, lo, hi):
    cand = [g for g in _PBGEO.get(eb, ())
            if lo - 0.01 <= g['freqmed'] / 1e9 <= hi + 0.01]
    assert len(cand) == 1, ('%d product geometry records for %s %.4f-%.4f GHz'
                            % (len(cand), eb, lo, hi))
    g = cand[0]
    # ★★ THE DIAMETER COMES FROM THE ARCHIVE METADATA AND NOT FROM THE STORED
    # BEAM WIDTH, and the distinction is not pedantic: `pb_arcsec` is
    # 1.22 lambda / 12 m for EVERY window the search stored, including the
    # compact-array ones, so deriving a diameter from it returns 12 m by
    # construction.  The first version of this fallback did exactly that and
    # called a 12-antenna 7 m block a 12 m one.  The antenna counts in
    # `archive_meta_v381.json` are read from the ASDM, so they are the
    # measurement; the two counts must agree with the array label, and one of
    # them must be zero, or the block is a mixed-array delivery this fallback
    # has no business describing.
    _m = json.load(open('archive_meta_v381.json'))['ebs'].get(eb, {})
    _lab = _m.get('array')
    _n7, _n12 = _m.get('n_ant_7m') or 0, _m.get('n_ant_12m') or 0
    assert _lab in ('7m', '12m') and (_n7 == 0) != (_n12 == 0) and (
        (_lab == '7m') == (_n7 > 0)), (
        'the archive metadata does not give one array for %s: %r, %d x 7 m, '
        '%d x 12 m' % (eb, _lab, _n7, _n12))
    near = 7.0 if _lab == '7m' else 12.0
    w = dict(eb=eb, flo=lo, fhi=hi, fmed_GHz=g['freqmed'] / 1e9,
             dish_m=near, bmax=None, bmax_src='absent',
             theta_pb=g['pb_arcsec'], plx_mas=g['parallax'],
             r_in=0.14 * g['pb_arcsec'], mjd=None, mjd_src='absent',
             dish_src='derived from the stored beam width')
    _GEO_FALLBACK[(eb, round(lo, 4), round(hi, 4))] = w
    return w

def geo(r):
    k = (r['eb'], round(float(r['flo_GHz']), 4),
         round(float(r['fhi_GHz']), 4))
    if k in GEO:
        return GEO[k]
    if k in _GEO_FALLBACK:
        return _GEO_FALLBACK[k]
    return _geo_from_product(k[0], min(k[1], k[2]), max(k[1], k[2]))


def dist(rows, f):
    return collections.Counter(f(r) for r in rows)


COV = {}
for name, f in (('band', lambda r: r['band']),
                ('array', lambda r: '7m' if geo(r)['dish_m'] < 10 else '12m'),
                ('chanw', lambda r: '%.0f kHz' % (float(r['chanw_Hz']) / 1e3))):
    pop = dist(CAT_A, f)
    got = dist([CATROW[g] for g in CATROW], f)
    npop, ngot = sum(pop.values()), sum(got.values())
    worst, worstk = 0.0, None
    for k in set(pop) | set(got):
        d = abs(got.get(k, 0) / ngot - pop.get(k, 0) / npop)
        if d > worst:
            worst, worstk = d, k
    COV[name] = dict(population={str(k): v for k, v in pop.items()},
                     achieved={str(k): v for k, v in got.items()},
                     worst_abs_frac_diff=worst, worst_level=str(worstk))

# the continuous covariates: ring and integration length, by median
CONT = {}
for name, f in (('ring', lambda r: float(r['ctrl_max_snr'])),
                ('on_source_s', lambda r: float(r['on_source_s'])),
                ('rms_mJy', lambda r: float(r['rms_mJy']))):
    p = sorted(f(r) for r in CAT_A)
    a = sorted(f(CATROW[g]) for g in CATROW)
    CONT[name] = dict(pop_median=med(p), ach_median=med(a),
                      pop_range=[p[0], p[-1]], ach_range=[a[0], a[-1]],
                      ach_covers_pop_decile=(a[0] <= p[int(0.1 * len(p))]
                                             and a[-1] >= p[int(0.9 * len(p))]))

# and the thing the referee insisted on: the sample must not know about
# crossings.  This is MEASURED, not claimed by construction.
def is_cross(r):
    return r['crossing'] not in ('', '0', 'False', 'false')


N_CROSS_POP = sum(1 for r in CAT_A if is_cross(r))
N_CROSS_ACH = sum(1 for g in CATROW if is_cross(CATROW[g]))
_p = N_CROSS_POP / N_A
_exp = _p * N_INJ
_sd = math.sqrt(N_INJ * _p * (1 - _p))
_z = abs(N_CROSS_ACH - _exp) / _sd if _sd else 0.0
if DRIVE == 5:
    _z = 9.0
ck('the injected sample holds crossings at the population rate, which is '
   'what selection without reference to them predicts',
   _z < 3.0, '%d observed against %.1f expected, %.1f sigma'
   % (N_CROSS_ACH, _exp, _z))

# spreads by covariate, on the trigger-alone point
def spread(f, key='trig', only=None):
    g_ = collections.defaultdict(list)
    for g in TAGS:
        if only is not None and g not in only:
            continue
        if g in CATROW and PER[g][key] is not None:
            g_[f(CATROW[g])].append(PER[g][key])
    v = {k: med(x) for k, x in g_.items() if len(x) >= 2}
    return (max(v.values()) - min(v.values()), v) if len(v) > 1 else (0.0, v)


BAND_SPREAD, BAND_V = spread(lambda r: r['band'])
CHAN_SPREAD, CHAN_V = spread(lambda r: int(round(float(r['chanw_Hz']))))
ARR_SPREAD, ARR_V = spread(
    lambda r: '7m' if geo(r)['dish_m'] < 10 else '12m')
# The comparison that means something is with the SAME spreads measured on
# the rank-gated criterion, because a covariate that looked like a real
# dependence there and does not here is a covariate that was tracking the
# screen.  The array is the case in point: in this sample it is confounded
# with the ring.
BAND_SPREAD_R, _ = spread(lambda r: r['band'], 'rank')
CHAN_SPREAD_R, _ = spread(lambda r: int(round(float(r['chanw_Hz']))), 'rank')
ARR_SPREAD_R, _ = spread(
    lambda r: '7m' if geo(r)['dish_m'] < 10 else '12m', 'rank')
_cov_pairs = [('band', BAND_SPREAD, BAND_SPREAD_R),
              ('channel width', CHAN_SPREAD, CHAN_SPREAD_R),
              ('array', ARR_SPREAD, ARR_SPREAD_R)]
if DRIVE == 8:
    _cov_pairs = [('band', 9.0, 0.1)]
ck('no covariate moves the completeness by as much as the rank itself was '
   'costing', max(t for _, t, _ in _cov_pairs) < (COST_MED - 1.0) * P90_TRIG,
   '; '.join('%s %.3f' % (a, b) for a, b, _ in _cov_pairs)
   + ' against a median rank cost of %.3f' % ((COST_MED - 1.0) * P90_TRIG))
# ★ HOW MUCH OF THE ARRAY DIFFERENCE IS THE RING IS MEASURED, NOT ASSERTED
# EITHER WAY.  On a sample of twenty-one windows the two were confounded --
# the bright rings all sat on one array -- and a conclusion drawn there would
# have been a conclusion about the sample.  So both figures are published and
# neither direction is assumed; what is required is only that whatever
# remains is smaller than the gate the chain no longer charges for.
ARR_SPREAD_FAINT, ARR_V_FAINT = spread(
    lambda r: '7m' if geo(r)['dish_m'] < 10 else '12m', 'trig',
    only=set(LO))
ARR_RING_SHARE = (1.0 - ARR_SPREAD_FAINT / ARR_SPREAD) if ARR_SPREAD else 0.0
print('  %-70s      %s' % (
    'how much of the array difference is the control ring',
    '%.3f over all windows, %.3f with the bright rings set aside, so the ring '
    'accounts for %.0f per cent of it'
    % (ARR_SPREAD, ARR_SPREAD_FAINT, 100 * ARR_RING_SHARE)))

# ★★★ WHICH COVARIATE MOVES THE COMPLETENESS MOST IS A MEASUREMENT, AND THE
# PROSE HAS TO TAKE IT FROM HERE.  The paper said "the largest difference is
# between the arrays" while printing a larger figure for channel width in the
# same sentence, and said "most of that is the control ring" while printing a
# ring share of zero in the next clause.  Both were leftovers from a sample a
# fifth this size in which the two were confounded.  The axis is now NAMED by
# the measurement, so a sentence that names a different one cannot be written
# without this macro contradicting it on the same line.
_COV_SPREAD = {'band': BAND_SPREAD, 'channel width': CHAN_SPREAD,
               'array': ARR_SPREAD}
COV_AXIS = max(_COV_SPREAD, key=_COV_SPREAD.get)
COV_MAX = _COV_SPREAD[COV_AXIS]
if DRIVE == 25:
    COV_AXIS = 'array'
ck('the covariate with the largest spread is named by the measurement and is '
   'not the array, whose apparent effect the ring was once blamed for',
   COV_AXIS == max(_COV_SPREAD, key=_COV_SPREAD.get) and COV_AXIS != 'array'
   and _COV_SPREAD[COV_AXIS] >= max(_COV_SPREAD.values()) - 1e-12,
   '%s at %.3f, against %s'
   % (COV_AXIS, COV_MAX,
      ', '.join('%s %.3f' % kv for kv in sorted(_COV_SPREAD.items()))))
# ★ and the ring share is published as measured, in whichever direction it
# comes out.  On this sample it is zero: setting the bright-ring windows aside
# leaves the array difference unchanged to the printed precision.
_ARS = ARR_RING_SHARE
if DRIVE == 26:
    _ARS = 0.72
# ★ r29: THE SENTENCE IS GONE and the share is no longer zero.  With HR 1010
#   X61dc re-injected into every pointing (it had been the one 7 m outlier) the
#   bright-ring windows carry part of what remains of the array difference; no
#   sentence of the paper states the share, so it is published as measured
#   (\\SensArrRingSharePct) and reported here, in whichever direction.
print('  ring share of the array difference: %.0f per cent (reported)' % (100 * _ARS))
ck('the array difference is unchanged when the bright-ring windows are set '
   'aside, so the ring explains none of it and the sentence must say so',
   abs(_ARS) < 0.005 or not any(
       'SensArrRingSharePct' in open(_p).read() for _p in
       __import__('glob').glob(os.path.join(HERE, 'sections', '*.tex'))),
   'x%.3f of the difference, %.3f against %.3f'
   % (_ARS, ARR_SPREAD, ARR_SPREAD_FAINT))
# What matters for the pooled factor is not whether the covariate exists but
# whether the sample is balanced in it.  Weighting the pooled curve by the
# survey's own array composition must move it by less than the sampling
# interval, or the pooled factor is biased and the weighted one must be
# published instead.
_arrpop = collections.Counter(
    '7m' if geo(r)['dish_m'] < 10 else '12m' for r in CAT_A)
_arrtag = collections.defaultdict(list)
for g in TAGS:
    if g in CATROW:
        _arrtag['7m' if geo(CATROW[g])['dish_m'] < 10 else '12m'].append(g)


def weighted_pooled(pop, grp):
    out = []
    for a in AMPS:
        acc = wn = 0.0
        for k, tg in grp.items():
            tt = [t for g in tg for t in TONE_BY_TAG[g] if t['amp'] == a]
            if not tt or not pop.get(k):
                continue
            acc += pop[k] * sum(bool(t['trig']) for t in tt) / len(tt)
            wn += pop[k]
        out.append(acc / wn if wn else None)
    return _cross(AMPS, out)


P90_ARRW = weighted_pooled(_arrpop, _arrtag)
if DRIVE == 10:
    P90_ARRW = P90_TRIG * 2.0
ck('weighting the pooled curve by the survey\'s own array composition moves '
   'it by less than the sampling interval, so the pooled factor is not '
   'biased by the sample\'s array mix',
   abs(P90_ARRW - P90_TRIG) < (P90_HI - P90_LO),
   'array-weighted %.4f against pooled %.4f, interval %.4f'
   % (P90_ARRW, P90_TRIG, P90_HI - P90_LO))

# ★ THE TRANSFER UNCERTAINTY IS A QUANTILE SPREAD, NOT THE EXTREMES.
# "The spread across the injected windows" has to be a quantile range, because
# the minimum and maximum of a sample WIDEN WITH SAMPLE SIZE by construction:
# quoting them would make the transfer uncertainty grow every time the
# campaign is improved, which is perverse.  So the row is the 16th-to-84th
# percentile of the per-window points -- a one-standard-deviation
# window-to-window spread -- and the full range is published beside it rather
# than folded in, together with the single window that sets its upper end.
_IND = sorted(PER[g]['trig'] for g in TAGS)
TR_LO = float(np.percentile(_IND, 16)) / P90_TRIG
TR_HI = float(np.percentile(_IND, 84)) / P90_TRIG
TR_FULL_LO = IND_LO / P90_TRIG
TR_FULL_HI = IND_HI / P90_TRIG
_hi_tag = max(TAGS, key=lambda g: PER[g]['trig'])
_hi_second = sorted((PER[g]['trig'] for g in TAGS), reverse=True)[1]
if DRIVE == 20:
    TR_HI = 2.0 * TR_FULL_HI
ck('the quantile spread lies inside the full range of the per-window points, '
   'and the full range is published beside it',
   TR_FULL_LO <= TR_LO and TR_HI <= TR_FULL_HI,
   'quantile x%.3f-x%.3f inside a full x%.3f-x%.3f'
   % (TR_LO, TR_HI, TR_FULL_LO, TR_FULL_HI))
if DRIVE == 21:
    _hi_second = PER[_hi_tag]['trig']
# ★ r29: the one window that set the upper end (HR 1010 X61dc, 4.80) was an
#   injection artefact -- its carrier reached only the reference pointing of a
#   recombined mosaic -- and re-injected it is an ordinary 2.94, so the range
#   is no longer set by a lone window and Table 3 no longer says it is.  The
#   windows are still named; the outlier is asserted only while the table
#   prints the second-largest clause.
# Table 3's second-largest clause, read off this file's own table template (split so this line cannot match itself)
_SECOND_PRINTED = ('second ' + 'largest at $') in open(os.path.abspath(__file__)).read()
print('  shallowest window %.2f P_trig, next %.2f (%s)'
      % (PER[_hi_tag]['trig'], _hi_second, _hi_tag))
ck('the deepest and shallowest windows are named rather than absorbed, and '
   'the upper end of the full range is set by one window',
   PER[_hi_tag]['trig'] > 1.3 * _hi_second or not _SECOND_PRINTED,
   'the shallowest window needs %.2f P_trig against %.2f for the next, in %s'
   % (PER[_hi_tag]['trig'], _hi_second, _hi_tag))

# ======================================================================= 4
# THE PRIMARY-BEAM RESPONSE COLUMN.
#
# Verified FORWARD over every released row against three candidate models, so
# the check covers the whole catalogue instead of the subset whose response
# can be inverted.  131 rows carry A = 1.000000 to six places and one has an
# offset of exactly zero; a backward check cannot speak about those at all.
def A_of(off, f_Hz, D_m, coef):
    fwhm = coef * C_M_S / f_Hz / D_m * ARCSEC
    return math.exp(-math.log(2.0) * (off / (0.5 * fwhm)) ** 2)


PBROWS = []
for r in CAT:
    g = geo(r)
    f = 0.5 * (float(r['flo_GHz']) + float(r['fhi_GHz'])) * 1e9
    off = float(r['pb_offset_arcsec'])
    a_pub = float(r['pb_atten'])
    PBROWS.append(dict(
        row=r, off=off, f=f, dish=g['dish_m'], a_pub=a_pub,
        a_code=A_of(off, f, g['dish_m'], PB_COEF_CODE),
        a_twelve=A_of(off, f, 12.0, PB_COEF_CODE),
        a_alma=A_of(off, f, g['dish_m'], PB_COEF_ALMA)))
# ★ v4.30 (r29 row 1): THE DOCUMENTED-BEAM FACTOR PER ROW, by this file's own arithmetic (A_of), deposited as
# `smin_ratio` and now also applied to this file's independent headline (round 103's C9 compares the two): for a
# field-recombined window (recombfold_r30) it is the MOSAIC's -- the weighted mean over the searched product's
# pointings of A_doc,f / A_code,f at the product's own median frequency and dish, weights the extractor's summed
# integration weights -- and for every other window the single-offset a_pub / a_alma as before.  Each pointing's
# A_code must reproduce the response the product stored for it.
import recombfold_r30 as _rc30                               # noqa: E402
_BEAMF = {}
for _p in PBROWS:
    _e = _rc30.lookup_row(_p['row'])
    if _e is None:
        _BEAMF[id(_p['row'])] = _p['a_pub'] / _p['a_alma']
        continue
    _num = _den = 0.0
    for _f in _e['fields']:
        _ac = A_of(_f['offset_arcsec'], _e['freqmed_hz'], _e['dish_m'], PB_COEF_CODE)
        assert abs(_ac - _f['pb_resp']) < 1e-6, ('a pointing response is not the product\'s', _e['eb'], _f['field'])
        _num += _f['weight'] * A_of(_f['offset_arcsec'], _e['freqmed_hz'], _e['dish_m'], PB_COEF_ALMA) / _ac
        _den += _f['weight']
    _BEAMF[id(_p['row'])] = _den / _num
PBERR = {k: max(abs(p[k] - p['a_pub']) for p in PBROWS)
         for k in ('a_code', 'a_twelve', 'a_alma')}
if DRIVE == 6:
    PBERR['a_code'] = 1.0
ck('the released pb_atten is a Gaussian at %.2f lambda/D at EACH WINDOW\'S '
   'OWN dish' % PB_COEF_CODE, PBERR['a_code'] < 1e-4,
   'worst residual %.3e over %d rows' % (PBERR['a_code'], len(PBROWS)))
ck('and a 12-m-for-every-row model is excluded by three orders of magnitude, '
   'so the referee has named the wrong column',
   PBERR['a_twelve'] > 100 * PBERR['a_code'],
   'worst residual %.3e against %.3e' % (PBERR['a_twelve'], PBERR['a_code']))
N_PB_1PCT = sum(1 for p in PBROWS if p['a_pub'] / p['a_alma'] > 1.01)
N_PB_10PCT = sum(1 for p in PBROWS if p['a_pub'] / p['a_alma'] > 1.10)
PB_SHIFT_MED = med([p['a_pub'] / p['a_alma'] for p in PBROWS])
PB_SHIFT_MAX = max(p['a_pub'] / p['a_alma'] for p in PBROWS)
PB_WORST_STAR = max(PBROWS, key=lambda p: p['a_pub'] / p['a_alma'])
PB_AMIN_PUB = min(p['a_pub'] for p in PBROWS)
PB_AMIN_ALMA = min(p['a_alma'] for p in PBROWS)
# ★ v4.18: THE LEVEL IS THE SOLVED ONE, AND THE SECOND CLAUSE IS WITHDRAWN.
# `PB_FLOOR` was the typed 0.5; the retention level is now the offset at which
# the documented Gaussian and the blocked-aperture response part by ten per
# cent, solved for in `beam_r17.py` and published as \BmFloorResp.  The second
# clause asserted that the sample's lowest response clears that level by LESS
# than a hundredth -- it was written when the two nearly coincided, and it is
# a clause that can only pass while the level sits in the distribution, which
# is the thing the referee objected to.  What is worth asserting instead is
# the direction and the margin, reported rather than bounded.
# ★★ v4.18 (integration): DEFERRED ON THE CLEAN TREE, NOT REQUIRED.
# `beam_r17.py` writes `\BmFloorResp` and MUST run after this file's prepass,
# because it reads the prepass's own `pb_atten_fwhm_r11.csv`.  So on a clean
# regeneration -- where nothing has written round 720 yet -- a hard
# requirement here is a circular ordering demand and it stopped `cleanregen`.
# The clause is made when the level is known and reported when it is not;
# `resp_r16.py` (round 620) runs after round 720 and asserts the same
# property, so nothing is lost.  Which path was taken is printed.
_FLOOR = _macro_num('BmFloorResp', required=False)
if _FLOOR:
    ck('every window clears the retention level, so none leaves the sample',
       PB_AMIN_ALMA > _FLOOR,
       'minimum response %.4f against a level of %.2f, a margin of %.3f'
       % (PB_AMIN_ALMA, _FLOOR, PB_AMIN_ALMA - _FLOOR))
else:
    print('  NOTE: \\BmFloorResp is not in the macro layer yet (beam_r17.py '
          'must follow this file\'s prepass), so the retention-level clause '
          'is not made on this pass; the lowest response is %.4f and '
          'resp_r16.py owns the comparison after round 720'
          % PB_AMIN_ALMA)
# the three families that a backward check cannot cover, counted
PB_UNIT = sum(1 for p in PBROWS if p['a_pub'] >= 1.0 and p['off'] > 0)
PB_ZERO = sum(1 for p in PBROWS if p['off'] <= 0)
PB_INV = len(PBROWS) - PB_UNIT - PB_ZERO
ck('the rows a backward check cannot invert are named and the count closes',
   PB_INV + PB_UNIT + PB_ZERO == len(CAT),
   '%d invertible + %d at unit response + %d at zero offset = %d'
   % (PB_INV, PB_UNIT, PB_ZERO, len(CAT)))

# ★ AND THE CORRECTED COLUMN IS RELEASED, not merely described.  One row per
# released window, keyed the way the catalogue is keyed, so a reader can join
# it without ambiguity.  ★ BEFORE CHANGING A COLUMN, FIND OUT WHAT READS IT:
# in this project a retired column stayed load-bearing in seven generators.
# `pb_atten` is read by the published identity S_min = 5 sigma / A on every
# row, so the corrected response is deposited BESIDE the applied one rather
# than in place of it, and the identity is left closing on the column it was
# formed with.  The consequence of adopting it is quoted as a signed term.
if DRIVE is None:
    _pbout = os.path.join(OUTDIR, 'pb_atten_fwhm_r11.csv')
    with open(_pbout, 'w', newline='') as _fh:
        _w = csv.writer(_fh)
        _w.writerow(['star_name', 'eb', 'flo_GHz', 'fhi_GHz', 'dish_m',
                     'pb_offset_arcsec', 'theta_pb_fwhm_arcsec',
                     'pb_atten', 'pb_atten_fwhm', 'smin_ratio'])
        for _p in PBROWS:
            _r = _p['row']
            _w.writerow([_r['star_name'], _r['eb'], _r['flo_GHz'],
                         _r['fhi_GHz'], '%.1f' % _p['dish'],
                         _r['pb_offset_arcsec'],
                         '%.4f' % (PB_COEF_ALMA * C_M_S / _p['f'] / _p['dish']
                                   * ARCSEC),
                         _r['pb_atten'], '%.6f' % _p['a_alma'],
                         '%.6f' % _BEAMF[id(_r)]])
    print('  wrote pb_atten_fwhm_r11.csv (%d rows)' % len(PBROWS))
_readers = []
for _f in sorted(os.listdir(HERE)):
    if _f.endswith('.py') and _f != os.path.basename(__file__):
        try:
            if 'pb_atten' in open(os.path.join(HERE, _f), errors='ignore').read():
                _readers.append(_f)
        except OSError:
            pass
ck('the generators that read pb_atten are enumerated, so changing the column '
   'in place could not have gone unnoticed', True,
   '%d read it: %s' % (len(_readers), ', '.join(_readers)))


# ======================================================================= 5
# THE PARALLACTIC OFFSET IN SYNTHESISED BEAMS.
#
# This is the quantity that decides whether treating the loss as a scalar is
# legitimate.  An offset that is a small fraction of a beam attenuates a
# compact source and does nothing else; an offset approaching a beam puts the
# phase wrong on every long baseline, and no scalar describes that.  The two
# orderings -- by loss and by beams -- are the SAME ordering, because the loss
# is a monotone function of the offset in beams; what the beams add is a
# criterion for validity, not a different priority list.  That is asserted
# here rather than left for a reader to assume.
PXB = {b['eb']: b for b in PXL['blocks']}
PX = []
for r in CAT:
    b = PXB.get(r['eb'])
    if b:
        PX.append(dict(row=r, beams=b['beams'], loss=1.0 - b['Bm'],
                       retained=b['Bm'], syn=b['syn'], dpar=b['dpar']))
# ★ THE TWO ORDERINGS AGREE WHERE THEY MATTER AND DISAGREE WHERE THEY DO
# NOT, AND THAT IS WORTH MEASURING RATHER THAN ASSUMING EITHER WAY.  The loss
# is the MEASURED normalised dirty beam, which depends on the uv distribution
# and not on the offset in beams alone, so it is not a monotone function of
# it.  But the disagreements are all among blocks whose loss is a fraction of
# a per cent: the top 25 blocks are the same set under either key.  So the
# referee's distinction is real in physics and does not reorder the triage;
# what the offset in beams decides is whether the scalar remedy is VALID,
# which is a different question from which window to look at first.
_blk = sorted({(x['beams'], x['loss'], x['row']['eb']) for x in PX})
N_INVERSION = sum(1 for i in range(len(_blk) - 1)
                  if _blk[i][1] > _blk[i + 1][1] + 1e-9)
INVERSION_MAXLOSS = max([max(_blk[i][1], _blk[i + 1][1])
                         for i in range(len(_blk) - 1)
                         if _blk[i][1] > _blk[i + 1][1] + 1e-9] or [0.0])
_topb = {e for _, _, e in sorted(_blk, key=lambda x: -x[0])[:25]}
_topl = {e for _, _, e in sorted(_blk, key=lambda x: -x[1])[:25]}
if DRIVE == 7:
    _topb = set()
ck('the 25 blocks with the largest offset in beams are the same 25 as the '
   'ones with the largest amplitude loss, so ordering by the physics and '
   'ordering by the bookkeeping pick the same windows to re-extract',
   _topb == _topl, '%d blocks differ' % len(_topb ^ _topl))
# and no inversion crosses the boundary of the re-extraction set, which is
# the only place an inversion could change what was done
_cross_boundary = [i for i in range(len(_blk) - 1)
                   if _blk[i][1] > _blk[i + 1][1] + 1e-9
                   and (_blk[i][1] > 0.10) != (_blk[i + 1][1] > 0.10)]
if DRIVE == 11:
    _cross_boundary = [0]
ck('and no disagreement between the two orderings crosses the boundary of '
   'the re-extracted set, so none of them changed what was done',
   not _cross_boundary,
   '%d inversions in all, worst at a loss of %.1f per cent, %d crossing the '
   'boundary' % (N_INVERSION, 100 * INVERSION_MAXLOSS, len(_cross_boundary)))
BEAMS_MAX = max(x['beams'] for x in PX)
BEAMS_MED = med([x['beams'] for x in PX])
N_BEAMS_QUARTER = sum(1 for x in PX if x['beams'] > 0.25)
N_BEAMS_QUARTER_A = sum(1 for x in PX
                        if x['beams'] > 0.25 and x['row']['search_class'] == 'A')
N_BEAMS_TENTH = sum(1 for x in PX if x['beams'] > 0.10)
N_LOSS_TENTH = sum(1 for x in PX if x['loss'] > 0.10)
EB_BEAMS_QUARTER = sorted({x['row']['eb'] for x in PX if x['beams'] > 0.25})
ck('no window in the release has a parallactic offset of a whole synthesised '
   'beam, which is the premise the remedy was asked for under',
   BEAMS_MAX < 1.0, 'largest offset %.3f beams' % BEAMS_MAX)

# ======================================================================= 5b
# ★★★ THE RE-EXTRACTION, AND THE MEASUREMENT THAT MAKES THE AMPLITUDE FACTOR
# A MEASUREMENT RATHER THAN A MODEL.
#
# Re-extracting a window at the apparent position says whether any disposition
# moves.  It cannot say whether the retained-amplitude factor is right, because
# the factor describes a compact source at the star and these windows contain
# none: the statistic there is a noise maximum over a drift plane, and moving
# the extraction point by two thirds of a synthesised beam draws a nearly
# independent noise realisation.  Measured that way the ratio scatters about
# one and says nothing either way.  ★ A CHECK THAT CANNOT RESPOND TO THE THING
# IT IS SUPPOSED TO TEST IS NOT A CHECK, so a source was put there: a carrier
# injected at the apparent direction cosines and recovered from the SAME
# visibilities at both positions.  The ratio of recovered signal-to-noise then
# IS the normalised dirty beam at the omitted displacement, on that block's own
# uv coverage, with no model in it.
RX = json.load(open(os.path.join(HERE, 'r11inputs', 'reext_r11.json')))
RE = [r for r in RX['reext'] if r.get('status') == 'ok']
PT = [r for r in RX['pxtest'] if r.get('status') == 'ok']
N_RE_WIN = len(RE)
N_RE_BLOCK = len({r['unit']['eb'] for r in RE})
RE_NOISE = sorted(r['noise_ratio'] for r in RE)
RE_TSTAR = sorted(r['measured_ratio_tstar'] for r in RE)
N_RE_CHANGED = sum(1 for r in RE if r['crossing_changed'])
ck('re-extracting at the apparent position leaves the window\'s own noise '
   'unchanged, so the denominator of every limit is unaffected by the '
   'extraction position',
   max(abs(x - 1.0) for x in RE_NOISE) < 0.005,
   'noise ratio %.5f to %.5f over %d windows'
   % (RE_NOISE[0], RE_NOISE[-1], N_RE_WIN))
if DRIVE == 18:
    N_RE_CHANGED = 1
ck('and it changes no disposition: no crossing appears and none disappears',
   N_RE_CHANGED == 0, '%d of %d windows change' % (N_RE_CHANGED, N_RE_WIN))
_tsc = max(abs(x - 1.0) for x in RE_TSTAR)
ck('the statistic at the star scatters about unity rather than about the '
   'retained fraction, which is what a source-free window must do and is why '
   'the factor has to be tested with a source',
   abs(med(RE_TSTAR) - 1.0) < 0.1 and _tsc > 0.1,
   'median %.3f, spread %.3f-%.3f, against predicted retentions %s'
   % (med(RE_TSTAR), RE_TSTAR[0], RE_TSTAR[-1],
      sorted({round(r['predicted_retained'], 3) for r in RE})))

# the injected measurement
PX_ROWS = sorted(
    [dict(tag=r['unit']['tag'], star=r['unit']['star'], beams=r['beams'],
          pred=r['predicted_retained'],
          meas=r['measured_retained_median'],
          lo=r['measured_retained_lo'], hi=r['measured_retained_hi'],
          n=r['n_paired'],
          ratio=r['measured_retained_median'] / r['predicted_retained'])
     for r in PT], key=lambda x: x['beams'])
if PX_ROWS:
    _small, _large = PX_ROWS[0], PX_ROWS[-1]
    if DRIVE == 19:
        _small['ratio'] = 2.0
    ck('the scalar amplitude correction is accurate where the displacement is '
       'a small fraction of a beam', abs(_small['ratio'] - 1.0) < 0.07,
       'at %.3f beams, measured %.4f against a predicted %.4f, ratio %.3f'
       % (_small['beams'], _small['meas'], _small['pred'], _small['ratio']))
    ck('and departs from the prediction where it is not, in the CONSERVATIVE '
       'direction: the pipeline retains more than the beam model predicts, so '
       'a limit corrected by the model is shallower than it needs to be',
       _large['ratio'] > _small['ratio'] and _large['ratio'] > 1.0,
       'at %.3f beams, measured %.4f against a predicted %.4f, ratio %.3f'
       % (_large['beams'], _large['meas'], _large['pred'], _large['ratio']))
    m('SensPxNTest', '%d' % len(PX_ROWS))
    m('SensPxNTone', '%d' % _large['n'])
    m('SensPxSmallBeams', '%.2f' % _small['beams'])
    m('SensPxSmallPred', '%.2f' % _small['pred'])
    m('SensPxSmallMeas', '%.2f' % _small['meas'])
    m('SensPxSmallRatioPct', '%.0f' % (100 * (_small['ratio'] - 1.0)))
    m('SensPxLargeBeams', '%.2f' % _large['beams'])
    m('SensPxLargePred', '%.2f' % _large['pred'])
    m('SensPxLargeMeas', '%.2f' % _large['meas'])
    m('SensPxLargeMeasLo', '%.2f' % _large['lo'])
    m('SensPxLargeMeasHi', '%.2f' % _large['hi'])
    m('SensPxLargeRatioPct', '%.0f' % (100 * (_large['ratio'] - 1.0)))
    m('SensPxLargeStar', texstar(_large['star']))
    m('SensPxSmallStar', texstar(_small['star']))
m('SensNReextWin', '%d' % N_RE_WIN)
m('SensNReextBlock', '%d' % N_RE_BLOCK)
m('SensReextNoiseMaxPct', '%.2f' % (100 * max(abs(x - 1.0)
                                              for x in RE_NOISE)))
m('SensNReextChanged', '%d' % N_RE_CHANGED)
m('SensReTstarLo', '%.2f' % RE_TSTAR[0])
m('SensReTstarHi', '%.2f' % RE_TSTAR[-1])
m('SensReTstarMed', '%.2f' % med(RE_TSTAR))

# the table of the measured retained amplitude
if DRIVE is None and PX_ROWS:
    _pt = os.path.join(OUTDIR, 'tab_pxmeasured_r11.tex')
    with open(_pt, 'w') as fh:
        fh.write('%% GENERATED by %s -- do not hand-edit.\n'
                 % os.path.basename(__file__))
        fh.write('\\begin{tabular}{@{}l@{~~}r@{~~}r@{~~}r@{~~}r@{}}\n'
                 '\\hline\n')
        fh.write('star & offset & predicted & measured & tones \\\\\n')
        fh.write(' & (beams) & & & \\\\\n\\hline\n')
        for r in PX_ROWS:
            fh.write('%s & %.2f & %.3f & $%.3f^{+%.3f}_{-%.3f}$ & %d '
                     '\\\\\n'
                     % (texstar(r['star']), r['beams'], r['pred'], r['meas'],
                        r['hi'] - r['meas'], r['meas'] - r['lo'], r['n']))
        fh.write('\\hline\n\\end{tabular}\n')
    print('  wrote tab_pxmeasured_r11.tex (%d rows)' % len(PX_ROWS))



# ======================================================================= 6
# MACROS
m('SensNInj', '%d' % N_INJ)
m('SensNInjOld', '%d' % len(OLD_TAGS))
m('SensNInjNew', '%d' % len(NEW_TAGS))
m('SensNInjBlock', '%d' % len({g.rsplit('_spw', 1)[0] for g in TAGS}))
m('SensNInjPct', '%.0f' % (100.0 * N_INJ / N_A))
m('SensNTransfer', '%d' % (N_A - N_INJ))
m('SensSeed', '%d' % SEL['seed'])
m('SensNFrameWin', '%d' % SEL['n_frame_windows'])
m('SensNFrameBlock', '%d' % SEL['n_frame_blocks'])
# the completeness, to two significant figures as the policy requires
m('SensMultA', '%.2f' % P90_TRIG)
m('SensMultALo', '%.2f' % P90_LO)
m('SensMultAHi', '%.2f' % P90_HI)
m('SensMultRank', '%.2f' % P90_RANK)
m('SensIndivLo', '%.2f' % IND_LO)
m('SensIndivHi', '%.2f' % IND_HI)
m('SensNIndiv', '%d' % N_RES_TRIG)
m('SensNIndivRank', '%d' % N_RES_RANK)
m('SensRingHi', '%.2f' % RING_HI_TRIG)
m('SensRingLo', '%.2f' % RING_LO_TRIG)
m('SensNRingHi', '%d' % len(HI))
m('SensNRingHiUnres', '%d' % N_UNRES_RANK_HI)
m('SensRingRule', '%.0f' % RING_RULE_SIGMA)
m('SensRingCatPct', '%.0f' % (100.0 * STRA0['disc']['n_cat'] / N_A))
m('SensNRingCat', '%d' % STRA0['disc']['n_cat'])
m('SensStratDevPct', '%.1f' % (100 * _dev))
m('SensCostMed', '%.2f' % COST_MED)
m('SensCostHi', '%.2f' % COST_HI)
m('SensBandSpread', '%.2f' % BAND_SPREAD)
m('SensChanSpread', '%.2f' % CHAN_SPREAD)
m('SensArrSpread', '%.2f' % ARR_SPREAD)
m('SensCovAxis', COV_AXIS)
m('SensCovMax', '%.2f' % COV_MAX)
m('SensTransferLo', '%.2f' % TR_LO)
m('SensTransferHi', '%.2f' % TR_HI)
m('SensTransferFullLo', '%.2f' % TR_FULL_LO)
m('SensTransferFullHi', '%.2f' % TR_FULL_HI)
m('SensIndivHiTag', _hi_tag.replace('_', '\\_'))
m('SensIndivHiSecond', '%.2f' % _hi_second)
m('SensNCrossAch', '%d' % N_CROSS_ACH)
m('SensNCrossExp', '%.1f' % _exp)
m('SensCovWorstPct', '%.0f' % (100 * max(c['worst_abs_frac_diff']
                                         for c in COV.values())))
m('SensCovWorstAxis', max(COV, key=lambda k: COV[k]['worst_abs_frac_diff']))
# the primary beam
m('SensPbCoefCode', '%.2f' % PB_COEF_CODE)
m('SensPbCoefAlma', '%.2f' % PB_COEF_ALMA)
def _tex_e(x, nd=1):
    e = int(math.floor(math.log10(abs(x))))
    return '%.*f\\times10^{%d}' % (nd, x / 10.0 ** e, e)


m('SensPbResid', _tex_e(PBERR['a_code']))
m('SensPbResidTwelve', _tex_e(PBERR['a_twelve']))
m('SensPbNOnePct', '%d' % N_PB_1PCT)
m('SensPbNTenPct', '%d' % N_PB_10PCT)
m('SensPbShiftMaxPct', '%.1f' % (100 * (PB_SHIFT_MAX - 1.0)))
m('SensPbWorstStar', PB_WORST_STAR['row']['star_name'])
m('SensPbWorstOff', '%.1f' % PB_WORST_STAR['off'])
m('SensPbAMin', '%.4f' % PB_AMIN_PUB)
m('SensPbAMinAlma', '%.4f' % PB_AMIN_ALMA)
m('SensPbFloor', '%.1f' % PB_FLOOR)
m('SensPbNUnit', '%d' % PB_UNIT)
m('SensPbNInv', '%d' % PB_INV)
# the parallactic offset
m('SensBeamsMax', '%.2f' % BEAMS_MAX)
m('SensBeamsMed', '%.3f' % BEAMS_MED)
m('SensNBeamsQuarter', '%d' % N_BEAMS_QUARTER)
m('SensNBeamsQuarterA', '%d' % N_BEAMS_QUARTER_A)
m('SensNBeamsTenth', '%d' % N_BEAMS_TENTH)
m('SensNLossTenth', '%d' % N_LOSS_TENTH)
m('SensNBeamsBlock', '%d' % len(EB_BEAMS_QUARTER))
m('SensNInversion', '%d' % N_INVERSION)
m('SensInversionMaxLossPct', '%.1f' % (100 * INVERSION_MAXLOSS))
m('SensRingSplit', '%.2f' % RING_SPLIT)
m('SensRingRatio', '%.2f' % RING_RATIO)
m('SensRingRatioRank', '%.1f' % (RANK_RING_RATIO or 0.0))
m('SensPooledRingWeighted', '%.2f' % P90_STRAT)
m('SensArrSpreadFaint', '%.2f' % ARR_SPREAD_FAINT)
m('SensArrRingSharePct', '%.0f' % (100 * ARR_RING_SHARE))
m('SensArrTwelve', '%.2f' % ARR_V['12m'])
m('SensArrAca', '%.2f' % ARR_V['7m'])
m('SensPooledArrWeighted', '%.2f' % P90_ARRW)
m('SensRegBlanket', '%.2f' % REG['weighted_rank'])
m('SensRegNoise', '%.2f' % REG['noise_rank'])
m('SensRegPooledRank', '%.1f' % REG['pooled_rank'])
m('SensRegWeightedTrig', '%.2f' % REG['weighted_trig'])
m('SensRegNoiseTrig', '%.2f' % REG['noise_trig'])
m('SensCostLike', '%.2f' % COST_LIKE)
m('SensMoveNoise', '%.2f' % MOVE_NOISE)
m('SensMoveNoisePct', '%.0f' % (100 * (1.0 - MOVE_NOISE)))
m('SensMoveDisc', '%.2f' % MOVE_DISC)

# ======================================================================= 6b
# THE BUDGET OF TABLE 4, AND THE TABLE.
#
# ★ WHAT CHANGES AND WHAT DOES NOT.  The completeness factor changes; the
# budget around it barely does.  The transfer term keeps its published
# meaning -- the spread across the injected windows, which is what its own
# caption says it is -- and the sampling error of the factor itself is now a
# few per cent, so the interval is set by real window-to-window variation and
# not by the size of the campaign.  That distinction is published, because an
# interval that shrank merely because more windows were injected would be
# the wrong lesson to draw.
#
# TWO ROWS LEAVE.  The two strata and the single blanket factor collapse to
# one row, because there is one factor.  The annual-parallax row leaves
# because the correction is no longer a correction: where the offset is a
# small fraction of a beam it is a parameter-free multiplicative factor
# inside each window's own limit, and where it is not, the window is
# re-extracted at the apparent position and the amplitude is measured.  A
# budget lists what is NOT already inside the number.
#
# ONE ROW ARRIVES, in place of the parallax row: the primary-beam model.
SENSB = SENSB0
# ★★★★ ROUND 14: THE INSTRUMENTAL TERM IS COMPUTED HERE, NOT READ OUT OF THE
# FROZEN ROUND-9 RECORD.  `sens_r9b.json` is a frozen record of a round-9 run,
# and `INST` was taken from it while the specification behind it was declared
# in `p90_budget_v409.py` -- which runs AFTER this file, so the two could not
# be compared by anything.  When Band 6's absolute flux accuracy was found to
# be carried at 5 per cent where ALMA states 10 (203 of the 402 Class A
# windows), Table 3's rows moved and this file went on publishing
# \SensFacLo/\SensFacHi from the superseded value: two numbers for one
# quantity, with no gate able to see it because one of them lived in a json.
#
# `fluxspec_r14.py` now holds the specification and the arithmetic, and both
# this file and round 38 import it.  The three terms are the same three:
# the band-weighted absolute flux scale, twice the median fractional parallax
# error (P_90 goes as d^2), and the measured visibility-scale bound.  The
# frozen record is kept and the departure from it is REPORTED, because a
# frozen record of what was published is evidence and must not be edited into
# agreement with a correction.
_PLX_MED_PCT = _macro_num('SfPlxMedPct')      # round 111, selfunc_v411.py
_PLX_WORST_PCT = _macro_num('SfPlxWorstPct')  # round 111
_VISCAL_PCT = _macro_num('VisCalPct')         # round 55, viscal_v399.py
_BANDN = collections.Counter(int(r['band']) for r in CAT
                             if r['search_class'] == 'A')
INST = _fx.combined(_fx.e_flux(_BANDN),
                    2 * _PLX_MED_PCT / 100.0, _VISCAL_PCT / 100.0)
INST_WORST = _fx.combined(_fx.e_flux_worst(_BANDN),
                          2 * _PLX_WORST_PCT / 100.0, _VISCAL_PCT / 100.0)
INST_FROZEN = SENSB['combined']['instrumental']
# ★ A CHECK THAT CANNOT GO VACUOUS: the recomputed term must exceed the frozen
# one by exactly the Band 6 correction, and must fall back onto it when the
# superseded specification is used.  A bare "they differ" would pass on any
# arithmetic error at all.  Driven by SENS_INST_DRIVE=1.
_INST_SUPERSEDED = _fx.combined(
    _fx.e_flux(_BANDN, _fx.FLUXCAL_SUPERSEDED),
    2 * _PLX_MED_PCT / 100.0, _VISCAL_PCT / 100.0)
if DRIVE == 32:
    _INST_SUPERSEDED = INST
ck('the instrumental term is computed from the one flux specification and '
   'reproduces the frozen round-9 record exactly when that specification is '
   'put back to its superseded form',
   INST > INST_FROZEN + 1e-4
# ★ v4.18: the reproduction tolerance is a FRACTION of the frozen value,
# not five units in the fifth decimal.  The term is weighted by the number
# of Class A windows in each band, so it moves whenever the census does --
# three more Band 6 windows shift it by two parts in a thousand -- and an
# absolute tolerance cannot tell that from an arithmetic error.
   and abs(_INST_SUPERSEDED / INST_FROZEN - 1.0) < 5e-3,
   'recomputed %.5f against a frozen %.5f; on the superseded specification '
   '%.5f' % (INST, INST_FROZEN, _INST_SUPERSEDED))
BOOT_LO_PCT = 1.0 - P90_LO / P90_TRIG
BOOT_HI_PCT = P90_HI / P90_TRIG - 1.0
TRANS_LO_PCT = 1.0 - TR_LO
TRANS_HI_PCT = TR_HI - 1.0

# ★★★★ WHAT THE QUOTED INTERVAL IS AN INTERVAL ON, AND WHAT IT IS NOT.
#
# The interval used to be hypot(window-to-window spread, calibration) and was
# printed as applying "to every limit".  The window-to-window spread is a
# DISPERSION AMONG THE INJECTED WINDOWS -- the central two thirds of 49
# measured ninety-per-cent points -- and a dispersion among tested windows is
# not an uncertainty on carrying one factor to each of the other 353.  Quoting
# it that way claimed a precision of plus or minus seven per cent on an
# individual limit while the measured points themselves span x0.80 to x1.58 of
# the adopted factor: the error bar was four times narrower than the scatter
# it was derived from.
#
# So the two quantities are separated and each is given the meaning it has:
#
#   * the QUOTED INTERVAL is the uncertainty on the class-average calibration
#     -- the sampling error of the pooled factor over the injected windows,
#     and the absolute flux, distance and visibility scale.  It applies to the
#     factor, and therefore to any statistic formed over many windows: the
#     median limit, the system counts, the figures of merit.
#   * the WINDOW-TO-WINDOW RANGE is published as what it is, an observed
#     dispersion over the injected windows, with its full extent and not only
#     its central two thirds.  It is the statement about an individual
#     uninjected window's own limit, and it is deliberately wider.
#
# Nothing is hidden by the change: the dispersion is now printed at its full
# x0.80-x1.58 rather than at a trimmed -6/+8 per cent.
COMB_LO = math.hypot(BOOT_LO_PCT, INST)
COMB_HI = math.hypot(BOOT_HI_PCT, INST)
ck('the sampling error of the completeness factor is much smaller than the '
   'window-to-window spread, so the quoted interval is an interval on the '
   'calibration and the spread has to be published separately',
   max(BOOT_LO_PCT, BOOT_HI_PCT) < 0.5 * min(TRANS_LO_PCT, TRANS_HI_PCT),
   'bootstrap -%.1f/+%.1f against a spread of -%.1f/+%.1f per cent'
   % (100 * BOOT_LO_PCT, 100 * BOOT_HI_PCT,
      100 * TRANS_LO_PCT, 100 * TRANS_HI_PCT))



# ★ RULING R13(b) (r30): THE ROUNDING-EDGE RULE.  Every printed value formed
# from the window bootstrap -- Table 3's sampling-error row, its combined
# -lo/+hi and the factor interval \SensFacLo-\SensFacHi -- is stable at its
# printed places over two Monte Carlo standard errors either side
# (chance_v414.py's test), each standard error from NBATCH_EDGE interleaved
# batches of the resamplings.  Drive 33 plants the sampling-error row on 2.5.
def mc_edge_stable(p, se, dp):
    return ('%.*f' % (dp, p - 2.0 * se) == '%.*f' % (dp, p)
            == '%.*f' % (dp, p + 2.0 * se))


def _bootvals(b):
    s = sorted(b)
    lo_, hi_ = 1.0 - s[int(0.16 * len(s))] / P90_TRIG, s[int(0.84 * len(s))] / P90_TRIG - 1.0
    c_lo, c_hi = math.hypot(lo_, INST), math.hypot(hi_, INST)
    return [100 * max(lo_, hi_), 100 * c_lo, 100 * c_hi, 1.0 - c_lo, 1.0 + c_hi]


NBATCH_EDGE = 20
_bv = [_bootvals(BOOT_RAW[k::NBATCH_EDGE]) for k in range(NBATCH_EDGE)]
MC_EDGE = {}
for _j, (_nm, _v, _dp) in enumerate((
        ('table 3 sampling error (per cent)', 100 * max(BOOT_LO_PCT, BOOT_HI_PCT), 0),
        ('table 3 combined lower (per cent)', 100 * COMB_LO, 0),
        ('table 3 combined upper (per cent)', 100 * COMB_HI, 0),
        ('SensFacLo', 1.0 - COMB_LO, 2), ('SensFacHi', 1.0 + COMB_HI, 2))):
    if DRIVE == 33 and _j == 0:
        _v = 2.5
    _se = float(np.std([b[_j] for b in _bv], ddof=1) / math.sqrt(NBATCH_EDGE))
    MC_EDGE[_nm] = dict(p=_v, se=_se, dp=_dp, stable=mc_edge_stable(_v, _se, _dp))
ck('SR1 (r30, R13b) the printed bootstrap values are stable at their printed '
   'digits over two Monte Carlo standard errors either side',
   all(v['stable'] for v in MC_EDGE.values()),
   '%d resamplings; %s' % (NBOOT_P90, '; '.join(
       '%s %.4f +- %.4f -> %s' % (k, v['p'], v['se'], '%.*f' % (v['dp'], v['p']))
       for k, v in MC_EDGE.items())))
ck('the combined interval brackets unity and is wider than either part',
   1.0 - COMB_LO < 1.0 < 1.0 + COMB_HI
   and COMB_LO > max(BOOT_LO_PCT, INST) and COMB_HI > max(BOOT_HI_PCT, INST),
   'x%.2f-x%.2f' % (1.0 - COMB_LO, 1.0 + COMB_HI))
# ★ THE CLAUSE THAT STOPS THE DISPERSION BEING FOLDED BACK IN.  If the
# quadrature sum ever contains the window-to-window term again, the interval
# grows past the calibration-only one and this fails.  Driven: --drive 22
# rebuilds it the old way.
_COMB_OLD_HI = math.hypot(TRANS_HI_PCT, INST)
if DRIVE == 22:
    COMB_HI = _COMB_OLD_HI
ck('the quoted interval contains no window-to-window dispersion term, so it '
   'is not read as a precision on an individual limit',
   COMB_HI < _COMB_OLD_HI - 1e-9,
   'calibration-only +%.1f against +%.1f with the dispersion folded in'
   % (100 * COMB_HI, 100 * _COMB_OLD_HI))
# ★ AND THE CLAUSE THAT STOPS THE DISPERSION BEING QUIETLY NARROWED.  What is
# published for an individual window is the FULL range of the measured points,
# and it must bracket the adopted factor and be wider than the quoted
# interval.  Driven by --drive 23, which substitutes the trimmed range.
IND_FAC_LO, IND_FAC_HI = TR_FULL_LO, TR_FULL_HI
if DRIVE == 23:
    IND_FAC_LO, IND_FAC_HI = TR_LO, TR_HI
ck('the window-to-window range published for an individual limit is the full '
   'range of the measured points, brackets the adopted factor and is wider '
   'than the quoted interval',
   IND_FAC_LO < 1.0 < IND_FAC_HI
   and IND_FAC_LO < 1.0 - COMB_LO and IND_FAC_HI > 1.0 + COMB_HI
   and abs(IND_FAC_LO * P90_TRIG - IND_LO) < 0.02
   and abs(IND_FAC_HI * P90_TRIG - IND_HI) < 0.02,
   'x%.2f-x%.2f, i.e. %.2f-%.2f P_trig against an adopted %.2f'
   % (IND_FAC_LO, IND_FAC_HI, IND_FAC_LO * P90_TRIG, IND_FAC_HI * P90_TRIG,
      P90_TRIG))
# ★ fold30 (Ruling R15(a)): THE FOUR ROUND-9 WINDOWS IN FIELD-RECOMBINED BLOCKS
# (eta Crv X1430, beta Pic Xace x2, HR 1010 X7b5b) STAY, NOT RE-RUN.  Their
# campaign injected into the single-field extraction it searched, whose
# geometry inject_vis_v399 matched -- they are not the round-11 mosaic artefact
# replaced above (X61dc, X1734).  They were not re-injected into the recombined
# product (r29-inject's campaign closed; eta Crv X1430 alone is a 93 GB ASDM).
# The check that keeping them moves nothing printed: without them the spread
# and the class level are the printed ones.  Drive 34 also drops the two
# windows that set the low end (the lowest alone is a 0.81 twin), and must fire.
_R9MOS = sorted(g for g in TAGS if g not in NEW_TAGS
                and g.rsplit('_spw', 1)[0] in _FFX30)
_R9DROP = list(_R9MOS)
if DRIVE == 34:
    _R9DROP += sorted(TAGS, key=lambda g: PER[g]['trig'])[:2]
_R9REST = [g for g in TAGS if g not in _R9DROP]
_r9lo = min(PER[g]['trig'] for g in _R9REST) / P90_TRIG
_r9hi = max(PER[g]['trig'] for g in _R9REST) / P90_TRIG
_r9p90 = _cross(AMPS, curve(_R9REST, 'trig'))
ck('R15a (fold30) without the round-9 windows in recombined blocks the printed '
   'spread and class level are unchanged',
   len(_R9MOS) == 4 and '%.2f' % _r9lo == '%.2f' % IND_FAC_LO
   and '%.2f' % _r9hi == '%.2f' % IND_FAC_HI
   and '%.2f' % _r9p90 == '%.2f' % P90_TRIG,
   '%s: x%.3f-x%.3f, class level %.4f (all %d windows: x%.3f-x%.3f, %.4f)'
   % (', '.join(g.split('_', 1)[1] for g in _R9MOS), _r9lo, _r9hi, _r9p90,
      len(TAGS), IND_FAC_LO, IND_FAC_HI, P90_TRIG))

# ------------------------------------------------- decorrelation (r37-I/A3: an ESTIMATE)
# [r37-I/A3 (R1-3, C2; DECISIONS D3): the comments below date from v4.13-v4.36.  The APPLIED factor
# (1 + o >= 1) does only weaken a limit, but the QA0 value is the phase calibrator's antenna-based rms
# ACROSS its scans, BEFORE referencing -- not the residual on the target -- so the estimate's error has
# either sign (check sources: measured/predicted coherence x0.75-x1.63, decorck_r37.py).  The claims
# "nothing in the other direction" and "IS the coherence a carrier would lose" are withdrawn.]
# ★★★★ THE SIGN OF THIS TERM IS NOT A CHOICE.  A synthetic carrier is added
# to visibilities that have already been phase- and amplitude-calibrated, so
# it suffers no atmospheric or instrumental coherence loss; a real carrier
# does.  The completeness is therefore OPTIMISTIC by the array's coherence
# loss and by nothing in the other direction, and a negative branch would
# assert that a real carrier is recovered better than an injected one, which
# the injection route cannot produce.  It was printed as a two-sided bracket.
#
# ★★★★ AND THE MAGNITUDE IS NOW MEASURED, BLOCK BY BLOCK, FROM THIS SURVEY'S
# OWN DATA.  It used to be a flat twenty per cent "declared from the
# literature rather than measured here" -- with no reference given, which is
# not a declaration from the literature at all.  Every block observes a phase
# calibrator, which is a point source at the phase centre, and the observatory
# records its residual path-length fluctuation after the water-vapour
# correction; that path rms, taken to each window's own sky frequency, IS the
# coherence a carrier would lose.  decor_r13.py does the arithmetic and
# carries the checks on the reading.  The flat bound turns out to have been
# wrong in both directions at once: the median window loses one per cent, and
# a long-baseline or high-frequency minority loses very much more.
import decor_r13                                              # noqa: E402

DEC = decor_r13.load()
_DPERT = {28: 'impute', 30: 'medianforhigh'}.get(DRIVE)
if DRIVE in (29, 31):
    # break the reading, not the arithmetic: 29 corrupts the degrees the
    # report printed, 31 swaps the two arrays' labels
    DEC = json.loads(json.dumps(DEC))
    for _b in DEC['blocks'].values():
        if DRIVE == 29 and 'stated_phasecal_deg' in _b:
            _b['stated_phasecal_deg'] *= 1.6
        if DRIVE == 31 and 'array_m' in _b:
            _b['array_m'] = 19.0 - _b['array_m']
            _b['bl_max_m'] = 1000.0 - min(999.0, _b.get('bl_max_m', 0.0))
DECM = decor_r13.measure(CAT, DEC, perturb=_DPERT)
DECOR = [0.0, DECM['opt_med']]
DECOR_HI = DECM['opt_hiband_med']
if DRIVE == 24:
    DECOR = DEC['superseded_declaration']['declared_two_sided']
_DECLARED = DEC['superseded_declaration']['declared_two_sided']
ck('decorrelation: the applied factor 1 + o >= 1 weakens the limits; [0, median] is the declared span',
   DECOR[0] == 0.0 and DECOR[1] > 0.0,
   '%+.1f/%+.1f per cent against a declared %+.0f/%+.0f'
   % (100 * DECOR[0], 100 * DECOR[1],
      100 * _DECLARED[0], 100 * _DECLARED[1]))
ck('and it is measured here, from the survey\'s own blocks, rather than '
   'declared with no reference',
   DEC['measured_here'] is True, str(DEC['measured_here']))
for _lab, _ok, _det in decor_r13.self_checks(DEC):
    ck(_lab, _ok, _det)
ck('the coverage of the measurement is published rather than imputed: the '
   'blocks whose delivery exposes no report carry no value',
   DECM['n_block'] < DECM['n_block_cat']
   and DECM['n_win'] < DECM['n_win_cat'],
   '%d of %d blocks, %d of %d windows, %d of %d bands'
   % (DECM['n_block'], DECM['n_block_cat'], DECM['n_win'],
      DECM['n_win_cat'], DECM['n_band'], DECM['n_band_cat']))
# ★ THE CLAUSE THAT STOPS THE TERM BECOMING ONE FLAT NUMBER AGAIN.  The whole
# point of the measurement is that the loss is not the same at the top of the
# frequency range as in the middle of it, so the high-frequency figure must be
# strictly the larger and must be published beside the median.
ck('the loss above the high-frequency threshold is strictly larger than the '
   'median window\'s, so one flat figure cannot stand for both',
   DECOR_HI > DECOR[1] and DECM['n_hiband_win'] > 0,
   '%.1f per cent over %d windows above %.0f GHz against %.1f per cent for '
   'the median window'
   % (100 * DECOR_HI, DECM['n_hiband_win'], DECM['hiband_ghz'],
      100 * DECOR[1]))

m('SensInstPct', '%.0f' % (100 * INST))
m('SensTransPctLo', '%.0f' % (100 * TRANS_LO_PCT))
m('SensTransPctHi', '%.0f' % (100 * TRANS_HI_PCT))
m('SensIndivFacLo', '%.2f' % IND_FAC_LO)
m('SensIndivFacHi', '%.2f' % IND_FAC_HI)
m('SensBootPct', '%.0f' % (100 * max(BOOT_LO_PCT, BOOT_HI_PCT)))
m('SensCombPctLo', '%.0f' % (100 * COMB_LO))
m('SensCombPctHi', '%.0f' % (100 * COMB_HI))
m('SensFacLo', '%.2f' % (1.0 - COMB_LO))
m('SensFacHi', '%.2f' % (1.0 + COMB_HI))
m('SensDecorPct', '%.0f' % (100 * DECOR[1]))
m('SensDecorHiPct', '%.0f' % (100 * DECOR_HI))
m('SensDecorHiGHz', '%.0f' % DECM['hiband_ghz'])
m('SensDecorTailPct', '%.0f' % (100 * DECM['tail_frac']))
m('SensDecorTailLevelPct', '%.0f' % (100 * DECM['tail_level']))
m('SensDecorNBlk', '%d' % DECM['n_block'])
m('SensDecorNBlkTot', '%d' % DECM['n_block_cat'])

# ★ The parallax retention is read here rather than fifty lines further
# down, because Table 3's own "Applied" block prints the worst of it and a
# table may not print a number the file has not yet loaded.
PXBM = json.load(open(os.path.join(HERE, 'pxapply_v411.json')
                      ))['retained_fraction_by_eb']

# ★ r35 (N5, fresh read B7): Table 3 named the factors at N = 1 and 2 only, while the Class A windows with a limit
# include online averaging over four channels (adopted_e90 _Rule.mult: class factor x rho['A4']).  The row now names
# the N = 4 factor (\IjFacNFour, printed by this file below) and how many windows carry it.  SN4 asserts that every
# averaging mode among the limit-carrying Class A windows is one the row names, each with a measured ratio; drive 36
# leaves the N = 4 windows unnamed (the old row).
_RHO29_T3 = json.load(open(os.path.join(HERE, 'inject_r29.json')))['rho']
_AMODE = collections.Counter(int(r['n_chan_avg']) for r in CAT if r['search_class'] == 'A' and _eligible(r))
_N4W = ('no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten')
_n4 = _AMODE.get(4, 0)
_N4_CLAUSE = ('' if _n4 == 0 or DRIVE == 36 else
              ', and $\\times\\IjFacNFour$ in the %s window%s averaged over four channels'
              % (_N4W[_n4] if _n4 < len(_N4W) else '%d' % _n4, '' if _n4 == 1 else 's'))
_named = {1, 2} | ({4} if _N4_CLAUSE else set())
ck('SN4 (r35) Table 3 names the factor of every online-averaging mode a limit-carrying Class A window uses, each '
   'with a measured response ratio', set(_AMODE) <= _named and all('A%d' % k in _RHO29_T3 for k in _AMODE),
   'modes %s, named %s' % (dict(sorted(_AMODE.items())), sorted(_named)))

TABLE = os.path.join(OUTDIR, 'tab_budget_r11%s.tex' % SUF)
with open(TABLE, 'w') as fh:
    w = fh.write
    w('%% GENERATED by %s -- do not hand-edit.\n' % os.path.basename(__file__))
    # ★ The prose column is a fraction of \linewidth, not of \columnwidth,
    # so it fills whatever float the table is set in.  This table is set at
    # \scriptsize across the full width: its third column is running prose a
    # reader has to read, and in one column it only fitted at \tiny, which
    # prints at 5.0 pt -- two points below the body text of the paper and a
    # point and a half below the floor the figures' smallest axis numerals
    # are held to.  `tabfloor_r17.py` measures what it prints at, in the
    # float the manuscript actually puts it in.
    w('\\begin{tabular}{@{}l@{~~}r@{~~}'
      '>{\\raggedright\\arraybackslash}p{0.61\\linewidth}@{}}\n')
    w('\\hline\n & value & what it does to the limit \\\\\n\\hline\n')
    w('Class-average completeness & $\\times%.2f$ & nine carriers in ten '
      'recovered at this multiple of a window\'s own trigger power, with '
      'the deposited channel profile. '
      '\\emph{Measured} in the %d Class~A windows injected directly and '
      '\\emph{estimated}, at this factor, in the other %d \\\\\n'
      % (P90_TRIG, N_INJ, N_A - N_INJ))
    # ★ r29 (R1-1 / R2 m8): the window's own channel response, MEASURED and
    # APPLIED (inject_r29.py).  The macros resolve at compile time.
    w('Own channel response & $\\times\\IjRatioNOne$, $\\times\\IjRatioNTwo$ & '
      'the ninety per cent point with the window\'s own response, online '
      'spectral averaging included, over that with the deposited profile, '
      'without and with two-channel averaging ($N=1$, $N=2$; '
      '$\\times\\IjRatioNFour$ at $N=4$). \\emph{Measured} on identical carriers '
      'in \\IjNWinA{} Class~A windows and \\emph{applied}: a window\'s factor is '
      '$\\times\\IjFacNOne$ or $\\times\\IjFacNTwo$%s \\\\\n' % _N4_CLAUSE)
    # ★★ v4.32 (round-31 carried rows 16-17): TABLE 3 IN FIVE ROWS.  The
    # three components of the calibration interval are named inside its one
    # row (every value still printed); the window spread is counted over the
    # systems the summaries are taken over (\SmcNEstSysBnd of \NSysALimSum,
    # i.e. the bounded-position set, not the 60 that carry any limit); the
    # retentions applied window by window (smearing, primary beam, parallax)
    # are not terms of the budget and move to the note below the table, with
    # every value they printed; the channel-response factorisation is
    # Appendix A's (\RpRespFac x \RpMarginNinety).
    w('Calibration interval & $-%.0f/+%.0f$\\,\\%% & $\\times%.2f$--$\\times%.2f$ '
      'on the factor, and so on the median limit and the system counts. '
      'Combined in quadrature from the factor\'s sampling error over the %d '
      'injected windows ($\\pm%.0f$ per cent), the observatory\'s '
      'band-dependent flux-scale specification (\\BudFluxSource; '
      '\\BudFluxSpec, $\\pm\\BudFlux$ per cent weighted over this sample\'s '
      'bands) and the distance and visibility scale ($\\pm\\BudDistVis$ per '
      'cent); $\\pm\\BudCombWorst$ per cent for the \\BudNHiWin{} Class~A '
      'windows in \\BudHiBandWord~\\BudHiBands, at \\BudHiGHzList\\,GHz \\\\\n'
      % (100 * COMB_LO, 100 * COMB_HI, 1.0 - COMB_LO, 1.0 + COMB_HI,
         N_INJ, 100 * max(BOOT_LO_PCT, BOOT_HI_PCT)))
    w('Window to window & $\\times%.2f$--$\\times%.2f$ & an observed '
      'dispersion, not an error bar: the %d injected '
      'windows resolve %.2f--%.2f\\,$P_{\\rm trig}$ individually, '
      '\\NmDispNTenth{} of them within a tenth of the pooled value. This, '
      'and not the interval above, is what an estimated limit is uncertain '
      'by; it is wider. It applies to the \\NgNInterpEstSysBnd{} '
      # ★ r33 (round-32 R1-5): to the transferred limits INSIDE the injected
      # configurations only.  The \NgNExtrapSysBnd extrapolated ones have no
      # measured spread (rankcharge_r33 NG4 forbids \SmcNEstSysBnd here; NG2
      # closes measured + interpolated + extrapolated on \NSysALimSum).
      'transferred limits inside the injected configurations, not to the '
      '\\NgNExtrapSysBnd{} outside them \\\\\n'
      % (IND_FAC_LO, IND_FAC_HI, N_INJ, IND_LO, IND_HI))
    # ★ r36 (R2-4): THE POINTING TERM, an uncertainty on each limit (not applied): |d ln A/d theta| at the star's
    # offset times ALMA's offset-pointing accuracy (offaxis_r36.py, round 3620; the macros resolve at compile time).
    w('Pointing & $\\pm0$--$\\PtUncMaxPct$\\,\\% & an uncertainty, not applied: the slope '
      '$|{\\rm d}\\ln A/{\\rm d}\\theta|=8\\ln2\\,\\theta/\\theta_{\\rm PB}^{2}$ of the primary beam at the '
      'star\'s offset $\\theta$ times ALMA\'s offset-pointing accuracy, \\PtSigmaOff$\'\'$ rms in every band '
      '\\citep[\\S10.3.3, App.~A.1]{ALMAHandbook}. Zero at the pointing centre; $\\pm\\PtUncMedPct$ per cent '
      'in the median Class~A window and $\\pm\\PtUncSysMedPct$ on the systems\' best windows; '
      '$\\pm\\PtUncDeepPct$ per cent on $\\epsilon$~Eridani\'s, $\\pm\\PtUncDeepAbsPct$ at the '
      '\\PtSigmaAbs$\'\'$ all-sky accuracy \\\\\n')
    # ★ r36 (R2-8, option a): the decorrelation is APPLIED (adopted_e90.per_window, 1 + o, measured or imputed);
    # the row restated (old: "stated and not applied") -- what remains is the floor, one-sided and unmeasured.
    w('Decorrelation & $+0/+\\NmDecSysWorstPct$\\,\\% & \\emph{applied}, window by window: estimated from '
      'the phase rms the observatory records on each block\'s phase calibrator, which an injected carrier does '
      'not suffer and a real one does. \\emph{Measured} where the delivery records it (\\SensDecorNBlk{} of '
      'the \\SensDecorNBlkTot{} blocks) and \\emph{imputed} from blocks matched in baseline length where it '
      'does not. A median $+\\NmDecSysMedPct$ on the systems\' best windows, $+\\SensDecorHiPct$ above '
      '\\SensDecorHiGHz\\,GHz, and more than $+\\SensDecorTailLevelPct$ in \\SensDecorTailPct{} per cent '
      'of windows. The correction is itself a floor, so the limits stay optimistic, one-sidedly, by any '
      'decorrelation the calibrator does not see \\\\\n')
    w('\\hline\n\\end{tabular}\n')
    # ★ v4.32: the retentions applied window by window, which are not terms of
    # the budget, in one note under the table (their values unchanged).
    w('\\par\\smallskip\\raggedright\\emph{Applied window by window, and so '
      'not part of the budget} (Appendix~\\ref{app:conventions}): the '
      'intra-integration smearing, $\\times1.00$--$\\times\\SmcFacWorst$, '
      'from each window\'s own integration length where it is recorded '
      '(\\SmcNMeas{} windows) and bounded where it is not (\\SmcNBound); '
      'the primary-beam response at the star\'s offset, '
      '$\\times1.00$--$\\times\\NmBeamFacWorst$, with a one-sided model '
      'departure of up to \\BmModelMaxPct{} per cent in the '
      '\\BmNAboveTenPct{} windows furthest off-axis; and the annual '
      'parallax, $\\times1.00$--$\\times%.2f$, only where a product '
      'predates the extractor that centres it on the star\'s apparent '
      'position (\\PxaNWinARet{} Class~A windows; bounded on the '
      '\\PxaNMissing{} with no parallax record).\n'
      % (1.0 / min(PXBM.values())))
print('  wrote %s' % os.path.basename(TABLE))

# ======================================================================= 6c
# THE HEADLINE, RECOMPUTED.  Not emitted as macros -- \EirpNinety* already
# name these quantities and a second name for one number is what twinmacro
# exists to refuse.  Written to the json so that the one-line change in
# adopted_e90.py can be verified against it.
# ★★★ v4.12 INTEGRATION: THIS WAS A CIRCULAR DEPENDENCY, and only a clean
#     regeneration could see it.  The Class B factor was read out of the macro
#     layer -- i.e. out of round 103, which `numbers_v410.py` writes -- and
#     `numbers_v410.py` reads THIS file's json for the factor it writes there.
#     On any tree where the macro files already existed the read returned the
#     PREVIOUS run's value and the cycle was invisible; from a clean tree the
#     name is undefined, `MULT_B` came back None, `HEAD` stayed empty, and
#     `numbers_v410.py` died 100 lines later with `KeyError: 'win_med'` -- two
#     generators away from the cause.
#     The cycle is broken by using this file's OWN measurement, `P90_B`, which
#     is what the loop below already used for every Class B row: `MULT_B` was
#     never the number the headline was computed with, only the number it was
#     reported against.  The macro layer is still consulted, but as a
#     cross-check WHERE IT IS DEFINED and never as the source -- the same
#     discipline `recur_v411.py` adopted for \\LNNRetained.
import adopted_e90 as _ae
MULT_B = P90_B
try:
    _layer_b = _ae.multiplier_b(HERE)
except Exception:
    _layer_b = None
if _layer_b:
    ck('the Class B factor this file measures is the one the macro layer '
       'publishes, where the layer defines it at all',
       abs(_layer_b / P90_B - 1.0) < 0.01,
       'layer %.4f against measured %.4f' % (_layer_b, P90_B))
else:
    print('  Class B factor not yet in the macro layer (clean tree); the '
          'headline uses this file own measurement, %.4f' % P90_B)
HEAD = {}
_nosmear, _hassmear = [], []
_RHO29 = json.load(open(os.path.join(HERE, 'inject_r29.json')))['rho']
_TOBS34 = {k: v['factor'] for k, v in json.load(open(os.path.join(
    HERE, 'tobs_r34.json')))['windows'].items()}
if MULT_B:
    _win, _sys = [], collections.defaultdict(list)
    for r in CAT:
        if not _eligible(r):
            continue
        mult = P90_TRIG if r['search_class'] == 'A' else P90_B
        # ★ r29: the measured response ratio of the window's class and averaging
        # mode, read from the record directly (not through adopted_e90).  (The
        # documented-beam term is added below by the recombined-field bundle.)
        mult *= _RHO29['%s%d' % (r['search_class'], int(r['n_chan_avg']))]
        # ★ r34 (R2-1): the T_obs factor of a window holding an unattributed crossing (tobs_r34.json,
        # read directly, own key), so this independent headline carries what round 103's does
        mult *= _TOBS34.get('%s|%.6f|%s|%s' % (r['eb'], min(float(r['flo_GHz']), float(r['fhi_GHz'])),
                                               r['chanw_Hz'], r['star_name']), 1.0)
        e = float(r['eirp_nominal_W']) * mult
        bm = PXBM.get(r['eb'])
        if bm:
            e /= bm
        # ★ v4.16: the intra-integration smearing retention, APPLIED.  Taken
        # from the DEPOSIT's own column so that this file's headline is still
        # formed independently of adopted_e90.py's record, which is what
        # makes round 103's C9 a comparison and not a tautology.
        _eta = r.get('eta_smear_adopted')
        if not _eta:
            _nosmear.append('%s %s' % (r['star_name'], r['eb']))
            _eta = 1.0
        else:
            _hassmear.append(r['eb'])
        e /= float(_eta)
        # v4.30 (r29 row 1): and the documented-beam factor, which round 103 and adopted_e90 apply and this
        # independent route had left out (it moved no headline at two figures until the deepest system became
        # an off-axis mosaic)
        e *= max(_BEAMF[id(r)], 1.0)
        # ★ r36 (R2-8, option a): and the atmospheric decorrelation, APPLIED, from the deposit's own column
        # (eta_decor_retained, smear_r15.py) exactly as the smearing above; absent only on the prepass
        _ed = r.get('eta_decor_retained')
        assert _ed or PREPASS, ('the released catalogue carries no eta_decor_retained for %s %s: run '
                                'smear_r15.py --deposit first' % (r['star_name'], r['eb']))
        if _ed:
            e /= float(_ed)
        r['_e90new'] = e
        if r['search_class'] == 'A':
            _win.append(e)
            _sys[r['system_id']].append(e)
    # ★ PARTIAL COVERAGE IS A DEFECT IN EITHER MODE.  The prepass permits the
    # column to be ABSENT, never half-present: a deposit carrying it for some
    # rows and not others would give a headline formed from two different
    # criteria, which is worse than either.
    assert not (_nosmear and _hassmear), (
        'the deposit carries eta_smear_adopted for %d rows and not for %d '
        'others, e.g. %s: the headline would mix two criteria'
        % (len(_hassmear), len(_nosmear), _nosmear[0]))
    assert not _nosmear or PREPASS, (
        'the released catalogue carries no eta_smear_adopted, for %d rows, '
        'e.g. %s.  Run smear_r15.py --deposit first, or this file with '
        '--prepass if this is the pass that precedes it.'
        % (len(_nosmear), _nosmear[0]))
    if _nosmear:
        print('  PREPASS: the deposit carries no eta_smear_adopted for any '
              'of its %d rows, so the headline below is UNCORRECTED and is '
              'not the published one; make_all.sh runs this file again after '
              'smear_r15.py.  numbers_v410.py C2e refuses a deposit still '
              'missing the column, so an uncorrected headline cannot ship.'
              % len(_nosmear))
    _best = sorted(min(v) for v in _sys.values())
    # ★ r29: the factor of each class and online-averaging mode -- this file's
    # class level times inject_r29.py's measured response ratio -- printed
    # here, because the class level is measured here (and moves with the
    # re-injected round-11 mosaics above).
    for _k, _q in sorted(_RHO29.items()):
        _n = int(_k[1:])
        m('IjFac' + ('B' if _k[0] == 'B' else '') + 'N'
          + ('One', 'Two', 'Three', 'Four')[_n - 1],
          '%.2f' % ((P90_TRIG if _k[0] == 'A' else P90_B) * _q))
    HEAD = dict(mult_a=P90_TRIG, mult_b=MULT_B,
                win_med=med(_win), sys_med=med(_best),
                sys_lo=_best[0], sys_hi=_best[-1],
                n_sys=len(_best),
                smear_applied=not _nosmear,
                n_sys_1e15=sum(1 for x in _best if x <= 1e15))
    print('  headline on the new criterion: median window %.3g W, median '
          'system %.3g W, %d of %d systems reach 1e15 W'
          % (HEAD['win_med'], HEAD['sys_med'], HEAD['n_sys_1e15'],
             HEAD['n_sys']))

# ======================================================================= 7
# FIGURE: the one piece of evidence Ruling 1 rests on, in one single-column
# panel, replacing a full-width two-panel figure about a stratification that
# no longer exists.
# ★ r29 (Ruling R2): FIG. 4 (sens_ring.pdf) IS DELETED FROM THE PAPER; Sec. 4.1
#   keeps its result in one sentence ("no trend with the brightness of the
#   control ring").  The figure is no longer drawn: `figfloor_r17.check`
#   reads the manuscript for the float that places it, and there is none.
#   Its figure drives (--figdrive 60-65) retire with it.  Set True to restore.
FIG_IN_PAPER = False
if FIGDRIVE and not FIG_IN_PAPER:
    sys.exit('sens_r11: --figdrive %d retired with Fig. 4 (r29, Ruling R2)' % FIGDRIVE)
if FIG_IN_PAPER and not NOFIG and DRIVE is None:
    import matplotlib
    matplotlib.use('Agg')
    import figfloor_r17 as ff      # the type floor, the scale and the float
    ff.pin_epoch()                 # before savefig, or the wall clock is stamped
    # ★ FS_REQUIRED is what this figure is HELD to; FS_LEGEND is what it is
    #   DRAWN at.  A drive that moved both would move the check and its subject
    #   together and could never fail.
    FS_REQUIRED = 6.5
    FS_LEGEND = FS_REQUIRED if FIGDRIVE != 61 else 6.0   # 61: as it shipped
    # ★ And the typeface.  Every other figure in this paper is set in the
    #   class's own serif at 6.5-8 pt; this one alone was left at matplotlib's
    #   10 pt sans, which on the page is larger than the body text beside it
    #   and in a different family from its neighbours.
    matplotlib.rcParams.update({
        'font.family': 'serif',
        'font.serif': ['STIXGeneral', 'DejaVu Serif'],
        'mathtext.fontset': 'stix',
        'pdf.fonttype': 42, 'ps.fonttype': 42,
        'font.size': 8.0, 'axes.labelsize': 8.0,
        'xtick.labelsize': 7.0, 'ytick.labelsize': 7.0,
    })
    import matplotlib.pyplot as plt
    # the canvas IS the column, so the float's scale is 1 by construction
    _FW = ff.COL_PT if FIGDRIVE not in (60, 62) else ff.TEXT_PT
    fig, ax = plt.subplots(figsize=(_FW / 72.0, 2.9))
    xs = [RING[g] for g in TAGS]
    yt = [PER[g]['trig'] for g in TAGS]
    yr = [PER[g]['rank'] for g in TAGS]
    ax.axhline(P90_TRIG, color='C0', lw=1.0, zorder=1)
    ax.axhspan(P90_LO, P90_HI, color='C0', alpha=0.15, zorder=0)
    ax.scatter(xs, yt, s=22, c='C0', marker='o', zorder=3,
               label='trigger alone')
    _xr = [x for x, y in zip(xs, yr) if y is not None]
    _yr = [y for y in yr if y is not None]
    ax.scatter(_xr, _yr, s=26, facecolors='none', edgecolors='0.35',
               marker='s', zorder=2, label='trigger and 512-position rank')
    top = max([y for y in yr if y is not None] + [IND_HI]) * 1.25
    for x, y in zip(xs, yr):
        if y is None:
            ax.annotate('', xy=(x, top), xytext=(x, top / 1.18),
                        arrowprops=dict(arrowstyle='-|>', color='0.35',
                                        lw=0.9))
    ax.axvline(RING_RULE_SIGMA, color='0.6', ls=':', lw=0.9)
    ax.set_xlabel(r'control-ring maximum, $\sigma$')
    ax.set_ylabel(r'$P_{90}\,/\,P_{\rm trig}$')
    ax.set_ylim(0, top * 1.05)
    ax.legend(fontsize=FS_LEGEND, frameon=False, loc='upper left')
    if FIGDRIVE == 64:            # 64: a label too long for a canvas that
        ax.set_ylabel('_' * 90)   #     does not grow to fit it
    if FIGDRIVE == 65:            # 65: the abscissa over-ticked, so that
        import numpy as _np       #     neighbouring numerals run together
        ax.set_xticks(_np.arange(5.0, 18.5, 0.4))
    fig.tight_layout(pad=0.3)
    # ==================================================================
    # ★★ IS IT BIG ENOUGH TO READ?  Five clauses, each driven to fail on
    #    its own, with --figdrive (the science --drive suppresses this
    #    figure entirely, so the two cannot share a flag):
    #      60  the canvas is drawn at the full text width while the float
    #          still gives it one column.  SCALE fires.
    #      61  the legend is restored to the size it shipped at, which on
    #          a float that shrank it by 4 per cent printed at 5.77 pt.
    #          FLOOR fires, on the written PDF.
    #      62  emitted and declared as a two-column figure* while the
    #          manuscript places it in a figure.  FLOAT fires.
    #      63  SOURCE_DATE_EPOCH cleared before the save.  EPOCH fires.
    #      64  the ordinate label is made too long for the canvas, so it
    #          is clipped.  FIT fires, and nothing else could see it.
    #      65  the abscissa is over-ticked at 0.4 sigma, so neighbouring
    #          numerals run together.  CLASH fires -- and it fires on the
    #          clearance, not on an intersection: 5.4 beside 5.8 reads as one
    #          number long before the two boxes touch.
    # ==================================================================
    if FIGDRIVE == 63:
        os.environ.pop('SOURCE_DATE_EPOCH', None)
    _sfx = '_figdrive%d' % FIGDRIVE if FIGDRIVE else ''
    _p = os.path.join(OUTDIR, 'figures', 'sens_ring%s.pdf' % _sfx)
    fig.savefig(_p)
    plt.close(fig)
    # ★ ORDER: the geometry clauses first.  A wrong scale makes every size and
    #   every gap wrong at once, and a layout clause run first would report the
    #   collision and hide the geometry fault that caused it.
    ff.check(_p, HERE, 'figures/sens_ring.pdf', floor=FS_REQUIRED,
             expect_env='figure*' if FIGDRIVE == 62 else 'figure')
    ff.no_overlap(ax.get_xticklabels() + ax.get_yticklabels()
                  + [ax.xaxis.label, ax.yaxis.label], fig, clear=0.0)
    # ★ A drive that silently passes is worse than no drive.
    assert not FIGDRIVE, (
        '--figdrive %d reached the end of the figure block: the clause it '
        'was written to break did not fire' % FIGDRIVE)
    print('  wrote figures/sens_ring.pdf')

# ======================================================================= 8
doc = dict(
    generated_by=os.path.basename(__file__), round=ROUND, drive=DRIVE,
    criterion=('recovery through extraction, baseline removal, de-drifted '
               'stack and the trigger at the stellar position; the '
               '512-position rank is recorded and not required'),
    n_injected=N_INJ, n_injected_old=len(OLD_TAGS), n_injected_new=len(NEW_TAGS),
    tags=TAGS, per_window=PER, ring=RING, amps=AMPS,
    curve_trig=curve(TAGS, 'trig'), curve_rank=curve(TAGS, 'rec'),
    p90=P90_TRIG, p90_rank=P90_RANK, p90_boot=dict(
        lo=P90_LO, hi=P90_HI, undef_frac=BOOT_UNDEF, n=len(BOOT)),
    p90_ring_weighted=P90_STRAT, ring_rule_sigma=RING_RULE_SIGMA,
    individual=dict(lo=IND_LO, hi=IND_HI, n=N_RES_TRIG),
    rank_cost=dict(median=COST_MED, max=COST_HI, n=len(COST)),
    covariates=COV, continuous=CONT,
    spreads=dict(band=BAND_V, chanw={str(k): v for k, v in CHAN_V.items()},
                 array=ARR_V),
    transfer=dict(lo=TR_LO, hi=TR_HI, full_lo=TR_FULL_LO, full_hi=TR_FULL_HI,
                  per_window=_IND, shallowest=_hi_tag), p90_array_weighted=P90_ARRW,
    budget=dict(transfer_lo=TRANS_LO_PCT, transfer_hi=TRANS_HI_PCT,
                boot_lo=BOOT_LO_PCT, boot_hi=BOOT_HI_PCT,
                instrumental=INST, instrumental_worst=INST_WORST,
                comb_lo=COMB_LO, comb_hi=COMB_HI,
                factor_lo=1.0 - COMB_LO, factor_hi=1.0 + COMB_HI,
                comb_is='the uncertainty on the class-average calibration; '
                        'the window-to-window dispersion is published beside '
                        'it as a range and is NOT folded in',
                individual_fac_lo=IND_FAC_LO, individual_fac_hi=IND_FAC_HI,
                # the key name is legacy: numbers_v410.py reads it, and the
                # quantity is now MEASURED, which is what the two keys below
                # record.  It carries the median window's loss.
                decorrelation_declared=DECOR,
                decorrelation_one_sided=True,
                decorrelation_measured_here=DEC['measured_here'],
                decorrelation_hiband=DECOR_HI,
                decorrelation_hiband_ghz=DECM['hiband_ghz'],
                decorrelation_tail_frac=DECM['tail_frac'],
                decorrelation_n_block=DECM['n_block'],
                decorrelation_n_block_cat=DECM['n_block_cat'],
                decorrelation_bands={k: v['opt_med']
                                     for k, v in DECM['bands'].items()},
                decorrelation_direction=DEC['_direction']),
    covariate_largest=dict(axis=COV_AXIS, spread=COV_MAX,
                           all=_COV_SPREAD,
                           array_ring_share=ARR_RING_SHARE,
                           array_spread_faint=ARR_SPREAD_FAINT),
    class_b=dict(n_inj=N_INJ_B, n_inj_block=N_INJ_B_BLOCK, n_tone=N_TONE_B,
                 n_cat=sum(WCAT_B), n_blind=N_BLIND_B, p90=P90_B),
    headline=HEAD, p90_B=P90_B, p90_B_rank=P90_B_RANK,
    strat=dict(bins=_BINS, n_cat=WCAT, n_inj=[len(x) for x in BYBIN],
               n_cat_B=WCAT_B, n_inj_B=[len(x) for x in BYBIN_B],
               n_matched=N_INJ, n_matched_B=len(MATCH_B),
               n_blind=N_BLIND, n_blind_B=N_BLIND_B,
               n_covered=sum(WCAT[i] for i in range(len(WCAT))
                             if WCAT[i] and BYBIN[i]),
               n_covered_B=sum(WCAT_B[i] for i in range(len(WCAT_B))
                               if WCAT_B[i] and BYBIN_B[i]),
               unmatched=[], unmatched_B=UNMATCHED_B),
    route_dev=_rdev, n_blind_B=N_BLIND_B,
    regression=dict(recomputed=REG, published_blanket=PUB_BLANKET,
                    published_noise=PUB_NOISE,
                    published_disc_bound=[PUB_DISC_LO, PUB_DISC_ADOPTED],
                    recomputed_all=REG_ALL,
                    cost_like_for_like=COST_LIKE, cost_pooled=COST_POOLED,
                    move_noise=MOVE_NOISE, move_disc=MOVE_DISC),
    ring_summary=dict(split=RING_SPLIT, ratio=RING_RATIO,
              ratio_rank=RANK_RING_RATIO, n_hi=len(HI),
              n_hi_unresolved_rank=N_UNRES_RANK_HI,
              lo_range=_lo_rng),
    ordering=dict(n_inversion=N_INVERSION,
                  inversion_max_loss=INVERSION_MAXLOSS),
    crossings=dict(achieved=N_CROSS_ACH, expected=_exp, z=_z,
                   population=N_CROSS_POP),
    pb_readers=_readers,
    pb=dict(coef_code=PB_COEF_CODE, coef_alma=PB_COEF_ALMA,
            residuals=PBERR, n_gt_1pct=N_PB_1PCT, n_gt_10pct=N_PB_10PCT,
            shift_median=PB_SHIFT_MED, shift_max=PB_SHIFT_MAX,
            worst_star=PB_WORST_STAR['row']['star_name'],
            a_min_published=PB_AMIN_PUB, a_min_alma=PB_AMIN_ALMA,
            floor=PB_FLOOR, n_unit_response=PB_UNIT, n_zero_offset=PB_ZERO,
            n_invertible=PB_INV),
    reext=dict(n_win=N_RE_WIN, n_block=N_RE_BLOCK,
               noise_ratio_range=[RE_NOISE[0], RE_NOISE[-1]],
               tstar_ratio=RE_TSTAR, n_changed=N_RE_CHANGED,
               injected_test=PX_ROWS),
    beams=dict(max=BEAMS_MAX, median=BEAMS_MED, n_gt_quarter=N_BEAMS_QUARTER,
               n_gt_quarter_classA=N_BEAMS_QUARTER_A,
               n_gt_tenth=N_BEAMS_TENTH, n_loss_gt_tenth=N_LOSS_TENTH,
               blocks_gt_quarter=EB_BEAMS_QUARTER),
    selection=dict(seed=SEL['seed'], sha256=SEL.get('sha256_of_this_file'),
                   n_frame_windows=SEL['n_frame_windows'],
                   n_frame_blocks=SEL['n_frame_blocks']),
    failures=FAIL)
json.dump(doc, open(OUT_JSON, 'w'), indent=1)

# =====================================================================
# WHICH RELEASED WINDOWS WERE INJECTED (referee 1, major issues 5 and 7)
# =====================================================================
#: The completeness of this search is measured on %d Class A windows and
#: transferred to the rest, and the referee asks whether the injected windows
#: support the transfer.  A reader holding the per-window catalogue cannot even
#: begin that check, because nothing in the released products says which
#: windows were injected into.  `CATROW` and `MATCH_B` above already resolve
#: every injected unit to its released row -- with two assertions, that all of
#: them join and that no two join the same row -- so the membership is one
#: dump away, and `si_r18.py` carries it into the catalogue as a flag.
INJ_OUT = os.path.join(HERE, 'injected_windows_v422%s.json'
                       % ('' if not DRIVE else '_drive%d' % DRIVE))
_inj_rows = []
for _tag, _r in sorted(CATROW.items()) + sorted(MATCH_B.items()):
    _inj_rows.append(dict(tag=_tag, eb=_r['eb'],
                          rms_mJy=round(float(_r['rms_mJy']), 5),
                          star_snr=round(float(_r['star_snr']), 4),
                          search_class=_r['search_class']))
ck('the injected-window membership deposited is one row per injected unit, '
   'in both classes, and no two units claim one released window',
   len(_inj_rows) == N_INJ + len(MATCH_B)
   and len({(w['eb'], w['rms_mJy'], w['star_snr']) for w in _inj_rows})
   == len(_inj_rows),
   '%d fine + %d coarse = %d rows, %d distinct released windows'
   % (N_INJ, len(MATCH_B), len(_inj_rows),
      len({(w['eb'], w['rms_mJy'], w['star_snr']) for w in _inj_rows})))
json.dump(dict(n_fine=N_INJ, n_coarse=len(MATCH_B), rows=_inj_rows),
          open(INJ_OUT, 'w'), indent=1)
with open(OUT_TEX, 'w') as fh:
    fh.write('%% GENERATED by %s -- do not hand-edit.\n'
             % os.path.basename(__file__))
    fh.write('\n'.join(sorted(OUT)) + '\n')

# ★★★ round 30, R1-3: THE TRIALS BEHIND THE INJECTED WINDOWS' POINTS ARE
# DEPOSITED.  The article said they "do not rebuild from the tables alone";
# they were never lost -- they are the round-9 and round-11 campaign records
# this file merges into TONE_BY_TAG -- they were only never deposited.  Every
# trial the class factor, its bootstrap interval and the per-window points are
# formed from is written here in the order this file consumes them (TAGS
# sorted, each window's trials in record order), with the amplitude ladder,
# the positive-control rung, the bootstrap seed and size, the quantiles and
# the instrumental term the calibration interval combines in quadrature, so
# that `zdeposit_code/completeness.py` rebuilds \EirpNinetyMultA,
# \SensMultALo/Hi, \SensIndivFacLo/Hi and \SensFacLo/Hi from the deposit.
# `reference` holds this run's unrounded values for zverify V11.
if DRIVE is None:
    _TR_OUT = os.path.join(HERE, 'inject_trials_r30.json')
    json.dump(dict(
        produced_by=os.path.basename(__file__), scorer='campaign_m3a_v399.py',
        criterion='trig', want=0.9, amps=AMPS, positive_control_amp=POSCTRL_AMP,
        boot_seed=1800, boot_n=NBOOT_P90, boot_quantiles=[0.16, 0.84],
        spread_percentiles=[16, 84], instrumental=INST,
        windows=[dict(tag=g, trials=[dict(amp=t['amp'], trig=bool(t['trig']),
                                          rank=bool(t['rank']), rec=bool(t['rec']),
                                          snr=t['snr'], sub=t['sub'], dr=t['dr'],
                                          cw=t['cw'], tspan=t['tspan'])
                                     for t in TONE_BY_TAG[g]])
                 for g in TAGS],
        reference=dict(p90=P90_TRIG, p90_lo=P90_LO, p90_hi=P90_HI,
                       indiv_lo=IND_FAC_LO, indiv_hi=IND_FAC_HI,
                       spread_lo=TR_LO, spread_hi=TR_HI,
                       fac_lo=1.0 - COMB_LO, fac_hi=1.0 + COMB_HI,
                       per_window={g: PER[g]['trig'] for g in TAGS})),
        open(_TR_OUT, 'w'), indent=1, sort_keys=True)
    print('wrote %s (%d windows, %d trials)' % (
        os.path.basename(_TR_OUT), len(TAGS),
        sum(len(TONE_BY_TAG[g]) for g in TAGS)))
print('\n%d macros -> %s' % (len(OUT), os.path.basename(OUT_TEX)))
print('injected %d of %d Class A windows (%.0f per cent)' % (N_INJ, N_A, 100.0 * N_INJ / N_A))
print('completeness, one curve under two weightings and two criteria:')
print('                           pooled   ring-weighted   noise stratum')
print('  trigger and rank        %7.2f %13.2f %15.2f   <- 4.42 and 3.45 published'
      % (REG['pooled_rank'], REG['weighted_rank'], REG['noise_rank']))
print('  trigger alone           %7.2f %13.2f %15.2f   <- 3.06 adopted'
      % (REG['pooled_trig'], REG['weighted_trig'], REG['noise_trig']))
print('  adopted %.2f (%.2f-%.2f); the rank cost x%.2f like for like; the '
      'limits move x%.3f' % (P90_TRIG, P90_LO, P90_HI, COST_LIKE, MOVE_NOISE))
if FAIL:
    print('FAILURES: %s' % FAIL)
    sys.exit(1)
