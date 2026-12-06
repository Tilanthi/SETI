#!/usr/bin/env python3
r"""recur_v411.py -- the stellar-frame recurrence test on every unattributed
crossing, the two-number separation of searchability from confirmability, and
the single candidate table.

Round 120.  Writes `survey_numbers_round120.tex`, `tab_recurcand_v411.tex`,
`tab_visfit_v411.tex` and `recurcols_v411.json` (NOT tab_recurcols_v411.tex, retired).

r37-I (A1, DECISIONS D1): THE RECORD IT READS IS NOW THE STATIONARY-TRACK READING.  `r10inputs/recur_v411.json`
holds, for every repeat block, the reading at the crossing's labelled frequency held fixed in the star's frame
(carried to the star frame at the discovery's first integration) and converted to the telescope frame at EVERY repeat
integration (r37inputs/A1/code/r37_recur_stat.py + r37_swap.py).  v4.36's reading followed the discovery's fitted
topocentric drift; it is kept in the same record under `frozen_*` keys and in the deposit as "read along the
discovery drift".  Everything below (combination, weights, controls, separation rule) is unchanged.

WHY THIS EXISTS.  The spatial rank has no calibrated false-alarm probability,
so the paper states that it is not used as evidence for detection; and the
paper then disposed of most unattributed crossings on that rank and concluded
that none of them recurs.  Only ten had ever been tested.  The test is now run
on all of them: `r10inputs/recur_v411.json` is the measurement, made on the
retained dynamic spectra with the survey's own estimator at a single drift --
the discovery drift transported to each repeat epoch's observed frequency -- at
the channel the event's stellar-frame rest frequency lands on in that epoch.
That is the same code path and the same registration that produced the
published eta Crv exclusion, and it reproduces it to the printed digits, which
is this generator's first assertion.

THREE THINGS THE MEASUREMENT HAD TO GET RIGHT, each of which was wrong once:

* **Two extractions of one block live on this host.**  489 of 2729 retained
  windows exist in more than one directory and 372 of those pairs disagree
  about the window's own peak statistic; the per-block `_EB_` copy is the one
  the released catalogue carries.  So the discovery window is *identified* by
  reproducing the T* the paper prints for that crossing, not preferred by sort
  order.  All \RcNTested{} of them do, to better than 1e-7 relative.
* **The join from a crossing to its repeat blocks is on position**, taken from
  each product's own `t1_ra`/`t1_dec`, never on the star name: the catalogue,
  the worklist, the stack inventory and the recurrence worker spell one star
  four ways.
* **One repeat product's published noise is 1.4 microJy where its siblings are
  7-12 mJy.**  It is on the paper's own list of 27 weight-pathology products
  (`badweight.json`, \StkBadWeight), and it is dropped by that list rather than
  by a cut invented here.  Without it the combined noise of HR 1010's repeat
  coverage was wrong by a factor of 2e3.

Usage: recur_v411.py [--drive N]
"""
import csv
import collections
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'numbers/survey_numbers_round120.tex')
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv \
    else 0
SFX = '' if DRIVE == 0 else '_drive%d' % DRIVE
# ★★★★ v4.16: THE PREPASS, AND THE CYCLE THAT MADE IT NECESSARY.
# Table 5's last two rows are round 550's (`recurcond_v416.py`): the
# displacement the exclusion permits and what an orbit at 1 au would do over
# the same baseline.  They are READ here rather than recomputed, which is
# right -- two generators computing one quantity drift, one computing it and
# the other reading it cannot.  But `recurcond_v416.py` reads THIS file's
# `recurcols_v411.json` and round 120's \RcFrac... in return, so on a tree
# with no macro layer at all -- which is exactly what `cleanregen.py` makes,
# and what a fresh checkout is -- neither generator can go first and
# `macro('RcFreqSx')` raises `macro ... not found`.
#
# Resolved the same way `ledger_v410.py --no-recur` resolves the identical
# cycle with this file: a PREPASS writes the products the other generator
# needs and nothing else.  `--no-round550` writes `recurcols_v411.json` and
# round 120, does not read round 550, and does not emit Table 5 -- and it
# DELETES any Table 5 left from an earlier run, so the prepass cannot leave a
# tree that typesets.  The full run follows immediately in `make_all.sh`,
# re-reads round 550, re-runs A18 and writes every product.  Nothing in the
# authoritative pass is weakened, and the prepass cannot be mistaken for it.
PREPASS = '--no-round550' in sys.argv


def out(name):
    """Every product of a driven run is suffixed.  A test must never write a
    path production reads; the suffix follows the FLAG, not the perturbation."""
    b, e = os.path.splitext(name)
    return os.path.join(HERE, b + SFX + e)


TRIG = 5.0
SEP_DAY = 1.0           # the paper's own definition of an independent epoch
# ★★★ WHERE THE CONFIRMATION TEST HAS USEFUL POWER.  The criterion is that the
# repeat reach the trigger again at the predicted cell, and the reading there
# scatters by one, so a carrier persisting at an amplitude giving T_pers is
# recovered with probability Phi(T_pers - 5).  Below this probability the
# criterion is not a test of that crossing and the paper must not read its
# silence as an exclusion.  One declared level, used everywhere.
POWER = 0.90


def _phi(x):
    """The standard normal distribution function.  No new apparatus: the
    recurrence reading is centred on zero and scatters by one, measured in
    Appendix B, so the probability of clearing the trigger is this and
    nothing more."""
    return 0.5 * math.erfc(-x / math.sqrt(2.0))


def power_at(t_pers):
    """Probability that a carrier giving T_pers is recovered by the
    criterion."""
    return _phi(t_pers - TRIG)


def med(v):
    """The median, properly, for an even-length sample too.  Taking the upper
    middle element is this project's habit and it is not a median."""
    s = sorted(v)
    n = len(s)
    return s[n // 2] if n % 2 else 0.5 * (s[n // 2 - 1] + s[n // 2])


def namelist(items):
    """A readable list of crossings, grouped by star, built from the rows and
    never typed: `(display, frequency)` pairs in, English out.  A generator
    that names results must read them."""
    byname, order = {}, []
    for disp, f in items:
        if disp not in byname:
            byname[disp] = []
            order.append(disp)
        byname[disp].append(f)
    parts = []
    for disp in order:
        fs = ['%.2f' % f for f in sorted(byname[disp])]
        if len(fs) == 1:
            parts.append('%s at %s\\,GHz' % (tname(disp), fs[0]))
        else:
            parts.append('%s at %s and %s\\,GHz'
                         % (tname(disp), ', '.join(fs[:-1]), fs[-1]))
    if len(parts) == 1:
        return parts[0]
    return ' and '.join([', '.join(parts[:-1]), parts[-1]])


def macro(name):
    """One macro's value out of the frozen layer, by name.  A generator that
    prints a number another generator owns must READ it, or the two drift."""
    import glob
    import re as _re
    pat = _re.compile(r'\\(?:new|renew|provide)command\{\\%s\}'
                      r'\{((?:[^{}]|\{[^{}]*\})*?)\}' % name)
    v = None
    for fn in sorted([_mgp for _mgp in glob.glob(os.path.join(HERE, 'numbers/survey_numbers*.tex')) if '_drive' not in _mgp]):
        for mm in pat.finditer(open(fn, encoding='utf-8').read()):
            if mm.group(1).strip():
                v = mm.group(1).strip()
    if v is None:
        raise SystemExit('macro %s not found' % name)
    return v
def tname(s):
    """The ledger's display name, shortened for a narrow column.  It must NOT
    convert hyphens to en-dashes: the ledger already ships `CP$-$72 2713` with
    a maths minus, and `-` -> `--` inside that turns it into `CP$--$72`."""
    s = s.split('  Gaia')[0].split(' (Gaia')[0].split(' Gaia')[0]
    if '$' not in s:
        s = s.replace('-', '$-$')
    return s.replace(' ', '~')


def _mant(x):
    e = int(math.floor(math.log10(abs(x))))
    return [x / 10.0 ** e, e]


def linetex(s):
    """The transition name as the paper sets it: an en-dash between the
    quantum numbers, and SO's two subscripts."""
    if s == 'SO(8_8-7_7)':
        return r'SO($8_8$--$7_7$)'
    return s.replace('-', '--')


def num(x, dp=2, signed=False):
    """A number for maths mode.  An ASCII hyphen typesets as a hyphen, not a
    minus, which is why the drift rates in the shipped table read `-2056`."""
    t = ('%+.*f' if signed else '%.*f') % (dp, x)
    return t.replace('-', '-')


def mjd_to_date(mjd):
    """The calendar date of an MJD, to the day (Fliegel & van Flandern).  A
    reader asked to judge a two-hour non-recurrence needs the dates, and a
    date is not a number this project may type."""
    jd = int(math.floor(mjd + 2400001.0))
    L = jd + 68569
    n = (4 * L) // 146097
    L = L - (146097 * n + 3) // 4
    i = (4000 * (L + 1)) // 1461001
    L = L - (1461 * i) // 4 + 31
    j = (80 * L) // 2447
    d = L - (2447 * j) // 80
    L = j // 11
    mo = j + 2 - 12 * L
    y = 100 * (n - 49) + i + L
    return '%d %s %d' % (y, ('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov '
                             'Dec').split()[mo - 1], d)


def sig(x):
    """A signal-to-noise ratio is not a probability.  Print it with the
    precision it has: two digits below ten, none above twenty."""
    return ('%.1f' % x) if x < 20 else ('%.0f' % x)


M = []
fail = []


def m(k, v):
    M.append((k, v))


def ck(name, cond, detail=''):
    if not cond:
        fail.append(name)
    print('  %-56s %s  %s' % (name, 'PASS' if cond else 'FAIL', detail))


# ---------------------------------------------------------------- inputs
R = json.load(open(os.path.join(HERE, 'r10inputs', 'recur_v411.json')))
CROSS = R['crossings']
LED = json.load(open(os.path.join(HERE, 'ledger.json')))
# ★★ EVERY FREQUENCY THIS GENERATOR NAMES IN RUNNING TEXT IS THE ONE IN THE
# STAR'S OWN FRAME.  The measurement record carries the topocentric
# frequency the correlator delivered, and the prose elsewhere quotes the same
# crossings in the stellar frame, so a list built from the record read two
# frequencies for one event -- 241.75 and 241.77 GHz for the same beta Pic
# crossing, 23 MHz apart, which is the barycentric term.  The ledger is the
# one place the transported frequency is computed, so it is read from there
# and joined on block and frequency, never on a star name.
FSTELLAR = {(r['eb'], round(float(r['freq']), 4)): r['frame']['f_stellar']
            for r in LED['rows']}


def fstellar(c):
    return FSTELLAR[(c['eb'], round(float(c['freq_GHz']), 4))]


# ★ r34 (Referee 2, item 17): THE DRIFT IN BOTH FRAMES.  The fitted drift is the
# apparent one at the telescope; Table 4 (pairs_v415.py) quotes rates in the
# star's frame, where the observatory's own line-of-sight acceleration is
# removed.  The same transform, from the same frozen per-block input, so the
# two tables print one number each per frame (ledger_r34.py Q7 compares them):
#   nudot_star = nudot_topo (1 + v_sys/c)(1 - v_bary/c) - nu_topo (1 + v_sys/c) a_bary / c
_ABARY = json.load(open(os.path.join(HERE, 'r16inputs', 'abary_v417.json')))['blocks']
_VSYS = {(r['eb'], round(float(r['freq']), 4)): r['frame']['v_sys'] for r in LED['rows']}


def drift_star(c):
    _ck = 299792.458
    ab = _ABARY[c['eb']]
    vs = float(_VSYS[(c['eb'], round(float(c['freq_GHz']), 4))])
    return (float(c['discovery']['drift_Hz_s']) * (1.0 + vs / _ck) * (1.0 - ab['v_bary_kms'] / _ck)
            - float(c['freq_GHz']) * 1e9 * (1.0 + vs / _ck) * ab['a_bary_m_s2'] / (_ck * 1e3))


CAT = list(csv.DictReader(open(os.path.join(
    HERE, 'per_target_results_v3.99.csv'))))
import epochs_r14 as _ep    # the ONE determination of a block's epoch
MJD = _ep.EPOCHS            # measured where one survives, stored elsewhere

UNATTR = [r for r in LED['rows'] if not r['attributed']]
N_UNATTR = len(UNATTR)


def blocks(c):
    """The covering repeat blocks of one crossing, with the paper's own
    weight-pathology list applied.  A product whose published noise is three
    orders of magnitude below its siblings' is a noise-estimation failure, not
    a deeper observation, and the paper already names 27 of them.

    ★★★ r29 (Referee 2 M1, Ruling R4): AND ONLY SEPARATED BLOCKS.  The
    paper's own rule is that a repeat counts only from a block of another
    observing session more than a day away (`epochs_r14.confirms`, the one
    implementation of it), and the bounds of both rank-leading events had
    been built partly from blocks two hours from the discovery in the same
    session.  Every bound below is now formed over separated blocks alone;
    the same-session readings are kept apart (`same_session`) for the one
    labelled sentence the section may carry, and enter no bound."""
    return [b for b in c.get('blocks', []) if not b.get('bad_weight_product')
            and (DRIVE == 20 or _ep.confirms(c['eb'], b['eb']))]


def same_session(c):
    """The covering blocks the separation rule sets aside: weight-sound,
    but of the discovery's own session or within a day of it."""
    return [b for b in c.get('blocks', []) if not b.get('bad_weight_product')
            and not _ep.confirms(c['eb'], b['eb'])]


def comb(c, bl):
    """Inverse-variance combination of the repeat coverage at the registered
    cell: what a carrier persisting at the discovery flux would have given
    there, what was measured, and the significance at which the two readings
    of one amplitude disagree.

    ★★★ ONE FORMULA, AND THE DISCOVERY'S OWN NOISE IS IN IT.

        T_pers = S / sigmabar          sigmabar = (sum 1/sigma_i^2)^(-1/2)
        T_rep  = abar / sigmabar       abar     = sum(a_i/sigma_i^2)/sum(...)
        excl   = (S - abar) / sqrt(sigma_d^2 + sigmabar^2)
               = (T_pers - T_rep) / sqrt(1 + (T_pers/T_star)^2)

    so the exclusion follows from three quantities the ledger prints and
    nothing else.  It replaces (S - abar)/sigmabar, which treats the
    discovery amplitude as exact: that reading could and did exceed the
    strength of the discovery it was built from, and it is not what a reader
    comparing two measurements of one carrier wants to know.  What the deep
    repeat coverage really buys is stated as a limit instead, `f5`: the
    fraction of the discovery amplitude that is still excluded at the
    trigger, (T_rep + 5)/T_pers.  Because a discovery amplitude selected as
    the maximum over many cells at T ~ 5 is biased high, the true amplitude
    is on average below the measured one -- and f < 1 is exactly that case,
    so the limit form carries the selection bias rather than ignoring it.
    """
    S = c['discovery']['amp_mJy']
    sd = c['discovery']['sig_mJy']
    w = [1.0 / b['sig_mJy'] ** 2 for b in bl]
    sb = 1.0 / math.sqrt(sum(w))
    ab = sum(b['amp_mJy'] * q for b, q in zip(bl, w)) / sum(w)
    return dict(n=len(bl), sbar=sb, abar=ab, T_pers=S / sb,
                T_rep=ab / sb,
                excl=(S - ab) / math.sqrt(sd * sd + sb * sb),
                excl_conditional=(S - ab) / sb,
                f5=(ab / sb + TRIG) / (S / sb),
                # ★★ THE POWER OF THE CRITERION ON THIS CROSSING, which is
                # what turns a silence into an exclusion or leaves it a
                # silence.  Two amplitudes, because the discovery amplitude
                # is biased high: the measured one, and the trigger
                # amplitude S x 5/T_star -- the faintest carrier that could
                # have produced the crossing at all, and so the most
                # pessimistic reading available without assuming a prior.
                p_conf=power_at(S / sb),
                p_conf_trig=power_at(
                    (S / sb) * TRIG / c['discovery']['T_matched']),
                T_max=max(b['T_matched'] for b in bl),
                T_bestdrift_max=max(b['T_bestdrift_pub'] for b in bl),
                n_eff=(c['discovery']['sig_mJy'] / sb) ** 2,
                sep_min_h=min(abs(b['sep_from_discovery_h']) for b in bl),
                sep_max_h=max(abs(b['sep_from_discovery_h']) for b in bl),
                nearest_eb=min(bl, key=lambda b: abs(
                    b['sep_from_discovery_h']))['eb'],
                nearest_block=min(bl, key=lambda b: abs(
                    b['sep_from_discovery_h'])),
                n_day=sum(1 for b in bl
                          if abs(b['sep_from_discovery_h']) > 24.0),
                deepest_eb=min(bl, key=lambda b: b['sig_mJy'])['eb'],
                n_in_catalogue=sum(
                    1 for b in bl if b.get('in_released_catalogue')),
                n_outside_catalogue=sum(
                    1 for b in bl if not b.get('in_released_catalogue')))


ROWS, UNTESTED, NOSEP = {}, [], []
for cid, c in CROSS.items():
    if c['status'] != 'ok':
        UNTESTED.append(c)
        continue
    bl = blocks(c)
    if not bl:
        # ★ r29 (M1): repeat coverage exists but none of it is separated --
        # neither untested for want of a spectrum nor without coverage; a
        # third population, counted and named apart.
        if same_session(c):
            NOSEP.append(c)
        else:
            UNTESTED.append(c)
        continue
    ROWS[cid] = dict(c=c, s=comb(c, bl))

# ★★★ v4.12.  THE SET TESTED IS THE SET THE LEDGER CALLS UNATTRIBUTED, not
# the set the frozen measurement record called unattributed.  Those were the
# same thing until the line list was rebuilt; they are not now, and the
# paper's sentence is about the first.  Keyed on (block, crossing
# frequency), which is the key the ledger itself uses, never on a star name.
LUNATTR = {(r['eb'], round(float(r['freq']), 4))
           for r in LED['rows'] if not r['attributed']}
# ★★ AND THE SET CARRYING AN EXCLUSION IS SMALLER STILL.  Four crossings come
# from the one execution block that fails the predefined quality criterion.
# Their repeat readings are sound -- they are made on other blocks -- but the
# exclusion inherits the DISCOVERY amplitude, which comes from the block the
# paper calls defective, so the ledger withholds it on those rows.  The text
# used to say "every tested crossing excludes ... by at least" over all of
# them, which was false for exactly those four: they are tested and they
# carry no exclusion.  Both populations are now counted and named apart.
LDQ = {(r['eb'], round(float(r['freq']), 4))
       for r in LED['rows'] if r.get('dq')}


def _lkey(c):
    return (c['eb'], round(float(c['freq_GHz']), 4))


U = [k for k in ROWS if _lkey(ROWS[k]['c']) in LUNATTR]
UNTESTED = [q for q in UNTESTED if _lkey(q) in LUNATTR]
N_TESTED = len(U)
N_UNTESTED = len(UNTESTED)
if DRIVE == 1:                       # a crossing silently left out
    U = U[:-1]
    N_TESTED = len(U)
# ★★★ EVERY UNATTRIBUTED CROSSING IS TESTED AGAINST THE CRITERION.  The
# criterion is the trigger at the predicted stellar-frame cell, and that
# needs the crossing's frequency and a drift grid, not its amplitude; a
# crossing with no reading of its own is therefore testable, out of the
# covering windows' own maxima, even though no exclusion can be formed for
# it.  So the tested population is all of them, and the population carrying
# an exclusion is the smaller number -- two counts, named apart.
# ★★★ v4.29 (Ruling R10): the one such crossing is NOT one without a
# discovery spectrum.  HD 14055 X29ae's spectrum survives; the campaign's
# index looked for search records and missed it (status
# `discovery_spectrum_unsearched`, product named in the record).  It is
# counted as NOT READ (`\RcNUnread`), and no crossing may be reported as
# lacking its spectrum unless the plan's search by block and window edges
# found no product (asserted below).
# ★ v4.29 (fold E5): a crossing whose frequency NO other block covers has no
# repeat epoch at all -- not an unread one, not one with a lost spectrum -- so
# it is neither tested nor "not read"; it is counted apart (`\RcNNoRepeat`)
# and A2 closes on it.  HIP 10679 X14cd, which the fold brings in, is one.
N_NOREP = sum(1 for _q in UNTESTED if _q['status'] == 'no_repeat_coverage')
N_NOSPEC = N_UNTESTED - N_NOREP
for _q in UNTESTED:
    _st = _q['status']
    assert _st in ('discovery_spectrum_unsearched', 'discovery_products_do_not_survive',
                   'discovery_product_unidentified', 'no_crossing_frequency_recorded', 'ok',
                   'no_repeat_coverage'), _st
    if _st == 'discovery_spectrum_unsearched':
        assert (_q.get('diagnostic') or {}).get('products_by_edges'), \
            '%s: unsearched spectrum with no product named' % _q['cid']
    if _st == 'discovery_products_do_not_survive':
        assert 'products_by_edges' in (_q.get('diagnostic') or {}) and \
            not _q['diagnostic']['products_by_edges'], \
            ('%s: reported without a discovery spectrum, but the record carries no search by block and window '
             'edges (R10)' % _q['cid'])
N_ALLTEST = N_TESTED + N_NOSPEC
NOSEP = [q for q in NOSEP if _lkey(q) in LUNATTR]
N_NOSEP = len(NOSEP)

QU = [k for k in U if _lkey(ROWS[k]['c']) not in LDQ]
if DRIVE == 13:                      # a withheld row counted as an exclusion
    QU = list(U)
TMAX = max(ROWS[k]['s']['T_max'] for k in U)
TREPMAX = max(ROWS[k]['s']['T_rep'] for k in U)
TBD = max(ROWS[k]['s']['T_bestdrift_max'] for k in U)
EXCL = sorted(ROWS[k]['s']['excl'] for k in QU)
FFIVE = sorted(ROWS[k]['s']['f5'] for k in QU)
NREP_MEAS = sum(ROWS[k]['s']['n'] for k in U)
REP_EB = {b['eb'] for k in U for b in blocks(CROSS[k])}
REP_OUT = {b['eb'] for k in U for b in blocks(CROSS[k])
           if not b.get('in_released_catalogue')}

m('RcNUnattr', '%d' % N_UNATTR)
m('RcNTested', '%d' % N_ALLTEST)
m('RcNExclPoss', '%d' % N_TESTED)
m('RcNUnread', '%d' % N_NOSPEC)
m('RcNNoRepeat', '%d' % N_NOREP)
m('RcNNoSep', '%d' % N_NOSEP)
# v4.29 fold: the §4.6 sentence about an untested unattributed crossing exists only while there is one (HIP 10679 on
# harvest g8; none once it is attributed): the sentence is generated, never typed, and is empty at zero
_NW = ('No', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine')
# ★ r29 (M1): the crossings whose only repeat coverage is same-session join
# the sentence, named, because the separation rule is what leaves them
# untested.
_NNR = N_NOREP + N_NOSEP
# v4.34 (X5257 fold): the two HD 61005 Band-10 crossings are the first UNATTRIBUTED ones whose frequency no other block
# covers at all (status no_repeat_coverage, \RcNNoRepeat).  The sentence used to give the count of both kinds and name
# only the same-session ones, saying "no separated repeat block" of all of them; the two kinds are now named apart.
# With no such crossing the sentence is the v4.33 one, character for character.
NOREPQ = [q for q in UNTESTED if q['status'] == 'no_repeat_coverage']
assert len(NOREPQ) == N_NOREP
if N_NOREP == 0:
    _RNS = ('' if _NNR == 0 else
            ('%s further unattributed crossing%s no separated repeat block and %s not '
             'tested%s. '
             % (_NW[_NNR] if _NNR < len(_NW) else '%d' % _NNR,
                ' has' if _NNR == 1 else 's have', 'is' if _NNR == 1 else 'are',
                (' (%s)' % namelist([(q['display'], fstellar(q)) for q in NOSEP])
                 if NOSEP else ''))))
else:
    _parts = []
    if NOSEP:
        _parts.append('%s ha%s no separated repeat block'
                      % (namelist([(q['display'], fstellar(q)) for q in NOSEP]), 's' if N_NOSEP == 1 else 've'))
    _parts.append('no other block covers %s'
                  % namelist([(q['display'], fstellar(q)) for q in NOREPQ]))
    _RNS = ('%s further unattributed crossing%s not tested: %s. '
            % (_NW[_NNR] if _NNR < len(_NW) else '%d' % _NNR, ' is' if _NNR == 1 else 's are',
               ', and '.join(_parts)))
# r34 (fresh read): the sentence carries its LEADING space and no trailing one, and the prose writes it directly after the
# previous full stop ("...).\RcNoRepeatSentence{} None ..."), so there is one space whether it is empty or not (a trailing
# space in the value plus the source space after {} printed a visibly wide gap).
_RNS = (' ' + _RNS.strip()) if _RNS.strip() else ''
m('RcNoRepeatSentence', _RNS)
m('RcNRepeatMeas', '%d' % NREP_MEAS)
m('RcNRepeatBlock', '%d' % len(REP_EB))
m('RcNRepeatFollow', '%d' % len(REP_OUT))
# ★ TWO readings of the same cell, and the paper must not use one word for
# both.  `RcTMatched` is the statistic at the discovery drift transported to
# the repeat epoch -- an unbiased amplitude, which is what the exclusion is
# built from.  `RcTMax` is the largest value found at that cell over every
# drift trial, which is what Referee 2 asks to see tabulated and is the
# conservative number; it is also what Appendix C already quotes for
# \RcCpStar{} (\CpRecT), so the two parts of the paper now agree.
m('RcTMatched', '%.2f' % TMAX)
m('RcTRepMax', '%+.2f' % TREPMAX)
m('RcTMax', '%.2f' % TBD)
m('RcNExcl', '%d' % len(QU))
m('RcNWithheld', '%d' % (len(U) - len(QU)))
m('RcExclMin', '%.1f' % EXCL[0])
m('RcExclMed', '%.1f' % med(EXCL))
m('RcExclMax', '%.1f' % EXCL[-1])
m('RcNExclFive', '%d' % sum(1 for e in EXCL if e >= TRIG))
# ★★ `RcFracMed` IS A MEDIAN AND MUST BE CALLED ONE.  It was printed in the
# chain figure as "carriers above \RcFracMed{} of the discovery amplitude
# excluded", which is a bound; the values run to \RcFracMax, so the figure
# claimed an exclusion the ledger refutes.  The median, the range and the
# number of crossings the test cannot exclude now travel together.
m('RcFracMed', '%.2f' % med(FFIVE))
m('RcFracMin', '%.3f' % FFIVE[0])
#: ★★★ THREE DECIMALS, AND IT IS NOT COSMETIC.  At `%.2f` the weakest
#: exclusion printed 1.00 where the value is 0.997, and 1 is the one value of
#: this quantity that means NOTHING WAS EXCLUDED -- so the page reported the
#: opposite of what the measurement says, which is that every one of these
#: limits lies below the discovery amplitude.  A format may not round a
#: measurement onto the boundary that reverses its meaning.  `RcNFracBelow`
#: counts the set rather than leaving the reader to infer it from a maximum.
m('RcFracMax', '%.3f' % FFIVE[-1])
m('RcNFracBelow', '%d' % sum(1 for f in FFIVE if f < 1.0))
m('RcNFracHalf', '%d' % sum(1 for f in FFIVE if f <= 0.5))
# ---- where the criterion has power, and where it has not
PCONF = [(ROWS[k]['s']['p_conf'], ROWS[k]['s']['p_conf_trig'],
          ROWS[k]['c']['display'], fstellar(ROWS[k]['c']),
          ROWS[k]['s']['T_pers']) for k in QU]
PCONF.sort()
_lo = [p for p in PCONF if p[0] < POWER]
_lotrig = [p for p in PCONF if p[1] < POWER]
m('RcPowerLevel', '%.0f' % (100.0 * POWER))
m('RcNPowerHi', '%d' % (len(PCONF) - len(_lo)))
m('RcNPowerLo', '%d' % len(_lo))
m('RcNPowerLoTrig', '%d' % len(_lotrig))
m('RcPowerMin', '%.2f' % PCONF[0][0])
m('RcPowerMinTrig', '%.2f' % min(p[1] for p in PCONF))
m('RcPowerLoHi', '%.2f' % (max(p[0] for p in _lo) if _lo else 0.0))
m('RcPowerLoList', namelist([(p[2], p[3]) for p in _lo]) if _lo else 'none')
m('RcPowerLoTPersLo', '%.1f' % (min(p[4] for p in _lo) if _lo else 0.0))
m('RcPowerLoTPersHi', '%.1f' % (max(p[4] for p in _lo) if _lo else 0.0))
# ---- and the crossings whose limit on the amplitude is weakest, which is a
#      different question and a different set: the two overlap but neither
#      contains the other, so both are named.
_worst = sorted([(ROWS[k]['s']['f5'], ROWS[k]['c']['display'],
                  fstellar(ROWS[k]['c'])) for k in QU], reverse=True)
_wsel = [w for w in _worst if w[0] >= 0.8]
m('RcNFracWeak', '%d' % len(_wsel))
m('RcFracWeakLo', '%.2f' % (min(w[0] for w in _wsel) if _wsel else 0.0))
m('RcFracWeakList',
  namelist([(w[1], w[2]) for w in _wsel]) if _wsel else 'none')
m('RcNeffMax', '%.0f' % max(ROWS[k]['s']['n_eff'] for k in U))
# ★ The exclusion must be reproducible from the three quantities the ledger
# prints, for every row, or the caption's claim that every disposition can be
# reproduced from the table is false.  Checked here against the amplitudes.
_rep = []
for k in QU:
    c, s = ROWS[k]['c'], ROWS[k]['s']
    _ts = c['discovery']['T_matched'] * (1.01 if DRIVE == 14 else 1.0)
    _rep.append(abs((s['T_pers'] - s['T_rep'])
                    / math.sqrt(1.0 + (s['T_pers'] / _ts) ** 2) - s['excl']))
ck('A13 the exclusion follows from T_star, T_pers and T_rep alone, for '
   'every row that carries one', max(_rep) < 5e-3,
   'largest departure %.2e over %d rows' % (max(_rep), len(QU)))
_xmax = (max(ROWS[k]['s']['excl_conditional'] for k in QU) if DRIVE == 15
         else EXCL[-1])
ck('A14 and no exclusion exceeds the strength of the discovery it is built '
   'from', _xmax <= max(ROWS[k]['c']['discovery']['T_matched']
                        for k in QU) + 0.05,
   'largest %.2f against the largest T_star %.2f'
   % (_xmax, max(ROWS[k]['c']['discovery']['T_matched'] for k in QU)))
# the range of usable baselines, over the blocks the test actually used, in
# the units they fall in: hours at one end and years at the other.
_sh = [ROWS[k]['s']['sep_min_h'] for k in U]
_sx = [ROWS[k]['s']['sep_max_h'] for k in U]
m('RcSepMinH', '%.2f' % min(_sh))
m('RcSepMaxYr', '%.1f' % (max(_sx) / 24.0 / 365.25))
m('RcNSepSameDay', '%d' % sum(1 for h in _sh if h < 24.0))
if UNTESTED:
    q = UNTESTED[0]
    m('RcUntStar', q['display'].replace('~', '\\,'))
    m('RcUntEb', q['eb'].replace('A002_', '').replace('_', '\\_'))
    m('RcUntFreq', '%.4f' % q['freq_GHz'])
    m('RcUntT', '%.2f' % q['tstar'])
    # v4.29 (R10): the discovery spectrum survives (the campaign's index
    # missed it); the crossing simply has no reading of its own.
    _same = [CROSS[b] for b in CROSS if CROSS[b]['status'] == 'ok'
             and CROSS[b]['star'] == q['star']]
    m('RcUntNRep', '%d' % (max((c['n_repeat_blocks_measured']
                                for c in _same), default=0)))

# ---- the two crossings whose star outranks every control position
# ★★ These used to be selected as "the unattributed one that outranks its
# controls" and "the attributed one", which makes the pair depend on the line
# list: move one transition into the mask and the second column silently
# becomes a different crossing, or disappears.  They are now selected by the
# property the section is about -- the star outranks every control position --
# which is a measurement and does not move when the mask is rebuilt.  The
# ordering is by discovery statistic, so `Sx` is the stronger of the two.
_LIMREAD = {}


def _limit_window(c):
    """r36 (R2-1): the catalogue window that sets the crossing's star's adopted limit (smallest adopted EIRP90),
    and only if it covers the crossing frequency in its own block; else None.  Joined on the catalogue's star name
    exactly as r10_plan2's covering-block count is (`n_catalogue_covering_blocks`)."""
    rows = [r for r in CAT if r['star_name'] == c['star'] and r.get('eirp_p90_adopted_W')]
    if not rows:
        return None
    w = min(rows, key=lambda r: float(r['eirp_p90_adopted_W']))
    lo, hi = sorted((float(w['flo_GHz']), float(w['fhi_GHz'])))
    return w if (lo <= float(c['freq_GHz']) <= hi and w['eb'] != c['eb']) else None


_SCRALL = sorted([k for k in ROWS if CROSS[k]['screen']],
                 key=lambda k: -ROWS[k]['c']['discovery']['T_matched'])
SCR = [k for k in U if CROSS[k]['screen']]
for tag, keys in (('Sx', _SCRALL[:1]), ('Cp', _SCRALL[1:2])):
    if not keys:
        continue
    k = keys[0]
    c, s = ROWS[k]['c'], ROWS[k]['s']
    m('Rc%sStar' % tag, c['display'])
    m('Rc%sFreq' % tag, '%.6f' % c['freq_GHz'])
    m('Rc%sT' % tag, '%.3f' % c['discovery']['T_matched'])
    # ★★ R2-M7: "five repeat blocks but one covering block in the
    # catalogue" is two different counts of two different sets, and the
    # table printed them as though they were one.  `NRep` is the number of
    # execution blocks measured at the predicted cell; `NRepCat` is how many
    # of those the released catalogue carries; `NCat` is how many blocks the
    # catalogue lists as covering the frequency at all, which includes
    # blocks whose dynamic spectrum was not retained and which therefore
    # cannot be measured.  All three are now printed, each labelled.
    m('Rc%sNRep' % tag, '%d' % s['n'])
    m('Rc%sNRepCat' % tag, '%d' % s['n_in_catalogue'])
    m('Rc%sNCat' % tag, '%d' % c['n_catalogue_covering_blocks'])
    m('Rc%sNearH' % tag, '%.2f' % s['sep_min_h'])
    # ★ r29 (M1): the same-session block nearest the discovery, for the one
    # labelled sentence the section keeps; it enters no bound.
    _ss = same_session(c)
    if _ss:
        _sn = min(_ss, key=lambda b: abs(b['sep_from_discovery_h']))
        m('Rc%sSameH' % tag, '%.2f' % abs(_sn['sep_from_discovery_h']))
        m('Rc%sSameSign' % tag, 'earlier' if _sn['sep_from_discovery_h'] < 0
          else 'later')
        m('Rc%sSameTRep' % tag, '%+.2f' % _sn['T_matched'])
        m('Rc%sSameN' % tag, '%d' % len(_ss))
    # ★ r29 (M1): the clause the section prints for this event, generated
    # because its wording depends on the data: a bound where the separated
    # coverage can test the nominal threshold-equivalent amplitude, a
    # statement that it cannot where it cannot.
    _nsep = s['n']
    _wd = ('one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight',
           'nine')
    if s['p_conf_trig'] >= POWER:
        m('Rc%sSepClause' % tag,
          'the %s separated block%s, %s%s\\,h from the discovery, '
          'bound%s a line-like emitter present at the predicted cell in those sessions to below '
          '%.2f of the discovery amplitude'
          % (_wd[_nsep - 1] if _nsep <= 9 else '%d' % _nsep,
             's' if _nsep > 1 else '', 'the nearest ' if _nsep > 1 else '',
             '%.2f' % s['sep_min_h'], '' if _nsep > 1 else 's', s['f5']))
    else:
        m('Rc%sSepClause' % tag,
          '%s separated block%s, %s%s\\,h from the discovery, '
          '%s too shallow to test it ($T_{\\rm pers}=%.2f$)'
          % ('the one' if _nsep == 1 else 'the %d' % _nsep,
             '' if _nsep == 1 else 's', '' if _nsep == 1 else 'the nearest ',
             '%.2f' % s['sep_min_h'], 'is' if _nsep == 1 else 'are',
             s['T_pers']))
    m('Rc%sPowerTrig' % tag, '%.2f' % s['p_conf_trig'])
    m('Rc%sTested' % tag, 'tested' if s['p_conf_trig'] >= POWER
      else 'untested')
    # ★ the nearest covering epoch is not always a LATER one: all of the
    # stronger event's covering epochs precede its discovery block, and a
    # sentence saying "the next observation" would be false.
    m('Rc%sNearSign' % tag,
      'earlier' if s['nearest_block']['sep_from_discovery_h'] < 0
      else 'later')
    m('Rc%sDate' % tag,
      mjd_to_date(c['discovery']['t_start_mjdsec'] / 86400.0))
    m('Rc%sNearDate' % tag,
      mjd_to_date(s['nearest_block']['t_start_mjdsec'] / 86400.0))
    m('Rc%sSpanD' % tag, '%.0f' % (s['sep_max_h'] / 24.0))
    # ★★ r36 (Referee 2 R2-1): THE DEEP REPEATS, and the block that sets the star's limit.  61 Vir's discovery is
    # an ACA block at 19.9 mJy per channel while its limit (Table F1) comes from a 2015 12-m block at 1.95 mJy, and
    # the referee read the two as one noise.  The round-10 join dropped that block and three more of 2015 (the
    # proper-motion carry in r10_plan2.py restores them), so the separated blocks a tenth as noisy as the discovery
    # are counted and dated here, and _LIMCLAUSE says whether the window setting the star's adopted limit is one of
    # the blocks read (A22 requires it whenever that window covers the crossing).
    _deep = [b for b in blocks(c) if b['sig_mJy'] < c['discovery']['sig_mJy'] / 3.0]
    m('Rc%sNDeep' % tag, '%d' % len(_deep))
    m('Rc%sNDeepWord' % tag, (_wd[len(_deep) - 1] if 1 <= len(_deep) <= 9 else '%d' % len(_deep)))
    if _deep:
        m('Rc%sDeepSigLo' % tag, '%.1f' % min(b['sig_mJy'] for b in _deep))
        m('Rc%sDeepSigHi' % tag, '%.1f' % max(b['sig_mJy'] for b in _deep))
        _yrs = sorted({mjd_to_date(b['t_start_mjdsec'] / 86400.0).split()[0] for b in _deep})
        m('Rc%sDeepYears' % tag, _yrs[0] if len(_yrs) == 1 else '%s--%s' % (_yrs[0], _yrs[-1]))
        # ★ r36 fresh read A1: the blocks span a range of separations (759-772 d for 61 Vir); printing only the
        #   minimum put the limit block (772 d) at 759 d.  The range is printed, collapsed to one value if equal.
        _sd = sorted(round(abs(b['sep_from_discovery_h']) / 24.0) for b in _deep)
        m('Rc%sDeepSepD' % tag, '%d' % _sd[0] if _sd[0] == _sd[-1] else '%d--%d' % (_sd[0], _sd[-1]))
    _lim = _limit_window(c)
    _LIMREAD[k] = (_lim, _lim is not None and _lim['eb'] in {b['eb'] for b in blocks(c)})
    if _LIMREAD[k][1]:
        # the limit window's own catalogue noise (per channel, its own channel width) and its block's date, so the
        # Table F1 note can say where the star's limit comes from without a typed number
        _lb = [b for b in blocks(c) if b['eb'] == _lim['eb']][0]
        m('Rc%sLimRms' % tag, '%.2f' % float(_lim['rms_mJy']))
        m('Rc%sLimChankHz' % tag, '%.0f' % (float(_lim['chanw_Hz']) / 1e3))
        m('Rc%sLimDate' % tag, mjd_to_date(_lb['t_start_mjdsec'] / 86400.0))
        m('Rc%sDiscRms' % tag, '%.1f' % c['discovery']['rms_combined_mJy'])
    m('Rc%sLimClause' % tag, ("; the deepest of them is the block that sets the star's limit"
                              if _LIMREAD[k][1] and _deep
                              and _lim['eb'] == min(_deep, key=lambda b: b['sig_mJy'])['eb']
                              else "; one of them sets the star's limit" if _LIMREAD[k][1] else ''))
    m('Rc%sTPers' % tag, '%.2f' % s['T_pers'])
    m('Rc%sTObs' % tag, '%.2f' % s['T_bestdrift_max'])
    m('Rc%sTObsMatched' % tag, '%+.2f' % s['T_max'])
    m('Rc%sExcl' % tag, '%.1f' % s['excl'])
    # ★ The excluded amplitude fraction, which is what the section quotes:
    # the significance at which two readings of one amplitude disagree
    # saturates at the discovery significance when the repeat is deep, so it
    # is kept in the released ledger and not in the running text.
    m('Rc%sFive' % tag, '%.2f' % s['f5'])
    m('Rc%sFlux' % tag, '%.1f' % c['discovery']['amp_mJy'])
    m('Rc%sFluxErr' % tag, '%.1f' % c['discovery']['sig_mJy'])
    m('Rc%sDrift' % tag, '%.0f' % c['discovery']['drift_Hz_s'])
    m('Rc%sChanwkHz' % tag, '%.2f' % (c['discovery']['chanw_Hz'] / 1e3))
    m('Rc%sCtrl' % tag, '%.2f' % (c['rank_ctrl'] or 0.0))
    m('Rc%sBand' % tag, str(c['band']))
    m('Rc%sDv' % tag, '%.0f' % c['dv_stellar'])
    m('Rc%sLine' % tag, c.get('line_tex') or linetex(c['line']))
# ★ R2-minor 7: the released "2--769 d" came from a generator that knew only
# catalogue blocks, so it could not see a repeat 2.05 HOURS later in a
# follow-up execution block.  These two come from the products' own time
# stamps, over exactly the blocks the test used, and carry both units.
_scrkeys = _SCRALL
# ★★ v4.22 (R2-8 / R2-3): the two columns of Table 6 carry two further rows
# whose values `tolrecur_r21.py` (round 940) computes AFTER this generator
# runs.  The cells therefore print MACRO NAMES, one pair per column, and the
# tag that selects the pair is taken from this list's own order rather than
# from a star name -- a name-keyed join is how this project has merged two
# stars fourteen times.  Round 940 pins the same ordering from the ledger
# (its clause R12), so the two cannot drift apart silently.
_R21TAGS = ('Sx', 'Cp')


def _r21tag(c):
    """The round-940 macro prefix for the column this crossing is in."""
    for _k, _t in zip(_scrkeys, _R21TAGS):
        if ROWS[_k]['c'] is c:
            return _t
    raise KeyError('crossing is not one of Table 6\'s columns')

# ★ r29 (M1): Table 6's bounds are the separated ones.  Each tabulated
# event's nearest epoch is separated (another session, more than a day), and
# its printed bound is the bound over separated blocks; drive 21 rebuilds one
# event over every block, as v4.29 did, and this must fire.
_a20 = []
for k in _scrkeys:
    _c, _s = ROWS[k]['c'], ROWS[k]['s']
    if DRIVE == 21:
        _s = comb(_c, [b for b in _c.get('blocks', [])
                       if not b.get('bad_weight_product')])
    _nb = _s['nearest_block']
    _a20.append(abs(_nb['sep_from_discovery_h']) > 24.0
                and _ep.confirms(_c['eb'], _nb['eb'])
                and abs(_s['f5'] - comb(_c, blocks(_c))['f5']) < 1e-12)
# v4.33 (extractor fold): "both" -> every tabulated event (one since CP-72 2713 X4a6d stopped leading its field)
ck('A20 every tabulated event is bounded over separated blocks only: the '
   'nearest epoch printed is separated and the bound is the separated one',
   len(_a20) == len(_scrkeys) >= 1 and all(_a20),
   '%s' % ['%s nearest %+.2f h, bound %.2f S over %d separated'
           % (ROWS[k]['c']['display'],
              ROWS[k]['s']['nearest_block']['sep_from_discovery_h'],
              ROWS[k]['s']['f5'], ROWS[k]['s']['n']) for k in _scrkeys])
# ★★ r36 (Referee 2 R2-1): A21 -- NO CATALOGUED BLOCK COVERING A TESTED CROSSING IS LEFT UNREAD.  The round-10 plan
# listed 61 Vir's limit-setting 12-m block as `catalogue_blocks_without_spectra` when its spectra existed and only the
# fixed 2-arcsec position join (no proper motion) had failed; every such list is now empty and must stay so, because a
# block that is named and not read is exactly how the field leader's deepest repeat went missing.  Drive 22 puts one
# block back on one list.  A22 -- the window that sets a tabulated star's adopted limit, where it covers the crossing,
# is among the separated blocks read.  Drive 23 removes it from the read set.
_cbws = {k: list(CROSS[k].get('catalogue_blocks_without_spectra') or []) for k in ROWS}
if DRIVE == 22:
    _cbws[sorted(_cbws)[0]].append('A002_DRIVE22')
ck('A21 every catalogued block covering a tested crossing is read at the predicted cell (none named and left unread)',
   not any(_cbws.values()), '%s' % {k: v for k, v in _cbws.items() if v})
_a22 = {k: v for k, v in _LIMREAD.items()}
if DRIVE == 23:
    _a22 = {k: (v[0], False) for k, v in _a22.items()}
ck('A22 the window setting a tabulated star\'s limit, where it covers the crossing, is among the separated blocks read',
   all(v[1] for v in _a22.values() if v[0] is not None),
   '%s' % {ROWS[k]['c']['display']: (None if v[0] is None else v[0]['eb'], v[1]) for k, v in _a22.items()})
if _scrkeys:
    _h = [ROWS[k]['s']['sep_min_h'] for k in _scrkeys]
    _d = [ROWS[k]['s']['sep_max_h'] / 24.0 for k in _scrkeys]
    m('RcScrSepMinH', '%.2f' % min(_h))
    m('RcScrSepMaxD', '%.0f' % max(_d))

# ------------------------------------------- searchability, confirmability
A = [r for r in CAT if r['search_class'] == 'A']
bysys = collections.defaultdict(list)
for r in A:
    bysys[r['system_id']].append(r)


def union(iv):
    iv, o = sorted(iv), []
    for a, b in iv:
        if o and a <= o[-1][1]:
            o[-1][1] = max(o[-1][1], b)
        else:
            o.append([a, b])
    return o


def total(iv):
    return sum(b - a for a, b in iv)


def doubly(rows, sep):
    """The frequency interval of one system covered by two execution blocks
    more than `sep` days apart.  Computed on the interval boundaries, so a
    partial overlap counts only where it overlaps."""
    iv = [(min(float(r['flo_GHz']), float(r['fhi_GHz'])),
           max(float(r['flo_GHz']), float(r['fhi_GHz'])), r['eb'])
          for r in rows]
    pts = sorted({x for a, b, _ in iv for x in (a, b)})
    keep = []
    for i in range(len(pts) - 1):
        mid = 0.5 * (pts[i] + pts[i + 1])
        # ★★★ ROUND 14: the separation is MEASURED, through epochs_r14, not
        # read out of epochs_v386.json -- which resolved every block the
        # archive does not index by asdm_uid through its member OUS and
        # returned the earliest block of the unit, so 252 of 404 stamps are
        # shared and 90 of the 141 checkable ones are wrong.  \RcConfSysDay
        # was understated: 30 of the 60 Class A systems against 37.
        if _ep.separated_confirming(
                [e for _a, _b, e in iv if _a <= mid <= _b], sep):
            keep.append([pts[i], pts[i + 1]])
    return union(keep), union([(a, b) for a, b, _ in iv])


def revisited(rows, sep):
    """A system two of whose execution blocks are more than `sep` days
    apart, WHETHER OR NOT they cover a common frequency.  This is the weaker
    of the two criteria and is counted only so the paper can say how much
    weaker: a revisit at a different tuning cannot retest a crossing, and this
    predicate asks neither for a common frequency nor for a second session."""
    return _ep.separated([r['eb'] for r in rows], sep)


ALLSYS = collections.defaultdict(list)
for r in CAT:
    ALLSYS[r['system_id']].append(r)

# ★★★ R2-M7, FIRST BULLET.  Two statements of "how many systems could be
# retested" disagreed, and the referee attributes it to an unstated
# denominator.  That is half of it.  They differ by TWO things, and the
# second matters more:
#   * the DENOMINATOR -- all \NSysAll{} searched systems, or the \NSysA{}
#     with a Class A window;
#   * the CRITERION -- two execution blocks more than a day apart (which is
#     what a reader counting epochs gets), or two execution blocks more than
#     a day apart THAT COVER A COMMON FREQUENCY (which is what it takes to
#     retest a crossing).  ALMA retunes between visits, so these are not the
#     same set, and the second is the one a confirmation statement may use.
# Every one of the four combinations is published, each named by both its
# denominator and its criterion, and the two the paper quotes are asserted
# to be the smaller pair.
CONF = {}
for sep, tag in ((SEP_DAY, 'Day'), (365.25, 'Yr')):
    nsys, gd, ga = 0, 0.0, 0.0
    for s, rows in bysys.items():
        d, u = doubly(rows, sep)
        ga += total(u)
        gd += total(d)
        if d:
            nsys += 1
    CONF[tag] = (nsys, gd, ga)
    nall = sum(1 for s, rows in ALLSYS.items() if doubly(rows, sep)[0])
    m('RcConfSys' + tag, '%d' % nsys)              # Class A, same frequency
    m('RcConfSysAll' + tag, '%d' % nall)           # all systems, same freq
    m('RcRevSys' + tag,                            # Class A, any revisit
      '%d' % sum(1 for s, rows in bysys.items() if revisited(rows, sep)))
    m('RcRevSysAll' + tag,                         # all systems, any revisit
      '%d' % sum(1 for s, rows in ALLSYS.items() if revisited(rows, sep)))
# ★ the systems that cannot be retested at all, which is what the protocol
# statement R2 asks for has to be about.
_nconfA = sum(1 for s, rows in bysys.items() if doubly(rows, 0.0)[0])
_nconfAll = sum(1 for s, rows in ALLSYS.items() if doubly(rows, 0.0)[0])
m('RcNoRepSys', '%d' % (len(bysys) - _nconfA))
m('RcNoRepSysAll', '%d' % (len(ALLSYS) - _nconfAll))
_nocat = sorted({e for k in U
                 for e in CROSS[k].get('catalogue_blocks_without_spectra', [])})
m('RcNCatNoSpec', '%d' % len(_nocat))
m('RcSearchSys', '%d' % len(bysys))
m('RcSearchSysAll', '%d' % len(ALLSYS))
m('RcSearchWin', '%d' % len(A))
# ★ The frequency extents are NOT emitted here.  They are the same
# quantities the coverage generator publishes as \CvUnionA, \CvConfGHzDay,
# \CvConfGHzYr and \CvConfPctDay, measured on the survey-wide union rather
# than summed over systems, and two names for one idea carrying two values
# is exactly what this round is removing.  This section quotes those.

# ------------------------------------------------------------- assertions
print('\nassertions')
# ★ v4.29 re-calibration fold (E3): A1 pins the measurement of eta Crv's crossing in block X1041e (the 11.57 sigma
#   persistence exclusion).  The re-calibration took that crossing below the trigger, so it left the population;
#   a NEW eta Crv crossing (block X1430) entered with it, and A1's numbers are not about that one.  Keyed on the
#   BLOCK, not the star name; while X1041e is a crossing A1 holds as before.  If it is absent it must have left
#   by the fold (its block re-run), which is the only admissible way.
import refoldpop_r29                                          # noqa: E402
_ETA_EB = 'A002_X122b6ff_X1041e'
_e = [k for k in ROWS if CROSS[k].get('eb') == _ETA_EB]
if not _e:
    ck('A1 eta Crv reproduces its published measurement under both readings',
       _ETA_EB in {x[0] for x in refoldpop_r29.rerun_keys()} if DRIVE != 2 else False,
       'eta Crv X1041e left with the re-calibration fold; A1 not evaluated')
if _e:
    s = ROWS[_e[0]]['s']
    v = (abs(s['T_pers'] - 10.95) if DRIVE != 2 else 9.0)
    # ★ Both readings are pinned, so that redefining the exclusion cannot
    # silently move the underlying measurement: the first number is the one
    # the paper quotes, the second is the same arithmetic with the discovery
    # amplitude treated as exact, and the frame transport is the third.
    ck('A1 eta Crv reproduces its published measurement under both readings',
       v < 0.02 and abs(s['excl'] - 4.81) < 0.02
       and abs(s['excl_conditional'] - 11.57) < 0.02
       and abs(s['n_eff'] - 4.79) < 0.01,
       'T_pers %.2f (10.95), excl %.2f (4.81), conditional %.2f (11.57), '
       'N_eff %.2f (4.79)'
       % (s['T_pers'], s['excl'], s['excl_conditional'], s['n_eff']))
ck('A2 every unattributed crossing is tested, and the rows whose exclusion '
   'is withheld are exactly the ones the ledger flags on quality',
   N_ALLTEST + N_NOREP + N_NOSEP == N_UNATTR
   and len(U) - len(QU) == len(LDQ & LUNATTR)
   and len(QU) + len(LDQ & LUNATTR) + N_NOSPEC + N_NOREP + N_NOSEP
   == N_UNATTR,
   '%d with an exclusion + %d withheld (%d flagged in the ledger) + %d '
   'criterion-only + %d with no repeat coverage + %d with same-session '
   'coverage only == %d'
   % (len(QU), len(U) - len(QU), len(LDQ & LUNATTR), N_NOSPEC, N_NOREP,
      N_NOSEP, N_UNATTR))
# ★ r29 (M1): the separation rule is applied, and bites.  Every block a bound
# is formed over satisfies the confirmation criterion, and the rule removes
# something (drive 20 restores the same-session blocks; this must fire).
_allb = [b for k in ROWS for b in blocks(ROWS[k]['c'])]
_ssb = [b for k in ROWS for b in same_session(ROWS[k]['c'])]
ck('A19 every repeat block entering a bound is of another session and more '
   'than a day from the discovery, and the rule removes blocks',
   all(_ep.confirms(ROWS[k]['c']['eb'], b['eb'])
       for k in ROWS for b in blocks(ROWS[k]['c']))
   and (len(_ssb) + sum(len(same_session(q)) for q in NOSEP)) > 0,
   '%d separated block readings enter bounds; %d same-session readings set '
   'aside (%d crossings left with none separated)'
   % (len(_allb), len(_ssb) + sum(len(same_session(q)) for q in NOSEP),
      len(NOSEP)))
v = TBD if DRIVE != 3 else 9.9
ck('A3 nothing reaches the trigger at the registered cell, at any drift',
   v < TRIG, 'largest drift-maximised T* over %d blocks = %.2f'
   % (NREP_MEAS, TBD))
# ★★ WHAT THE EXCLUSIONS SUPPORT, STATED AS A LIMIT RATHER THAN AS A
# SIGNIFICANCE.  "Every tested crossing is excluded above the trigger" was
# true only of the reading that treats the discovery amplitude as exact, and
# it was asserted in a form that could not notice the difference.  The claim
# that does survive is the limit: for every crossing carrying an exclusion, a
# carrier at the discovery amplitude is ruled out at the trigger, and for most
# of them a carrier well below it is too.
# ★★★ THE MEDIAN IS NOT A BOUND, AND THIS IS THE CHECK THAT SAYS SO.  The
# previous assertion here was `max(f5) <= 1.0`, which is almost a tautology --
# f5 is a ratio of a reading to an expectation and sits near one whenever the
# repeat coverage is no deeper than the discovery -- and the figure built on
# it printed the median as though it were the worst case.  What must be true
# is that the median is strictly smaller than the largest value, so the two
# cannot be interchanged, and that the rows at the weak end are named rather
# than averaged away.  Driven at 4 by collapsing the spread.
_fm, _fx = med(FFIVE), FFIVE[-1]
if DRIVE == 4:
    _fm = _fx
ck('A4 the fraction of the discovery amplitude still excluded has a spread, '
   'so its median cannot be read as a bound, and the weak end is named',
   _fm < _fx - 0.01 and (not _wsel or _wsel[0][0] == _fx),
   'median %.2f against a largest %.2f; %d of %d at or below one half; the '
   'weakest are %s' % (_fm, _fx, sum(1 for f in FFIVE if f <= 0.5),
                       len(FFIVE), dict(M)['RcFracWeakList']))
# ★★ AND WHERE THE CRITERION HAS NO POWER IT IS NOT AN EXCLUSION.  A carrier
# persisting at the discovery amplitude clears the trigger again with
# probability Phi(T_pers-5); the crossings below the declared level are
# counted and named, and the count must not be allowed to go quietly to zero
# by a change of definition.  Driven at 17.
_nlo = len(_lo) if DRIVE != 17 else 0
ck('A16 every crossing the criterion cannot test at the declared power is '
   'counted and named',
   (_nlo == len(_lo)) and (len(_lo) == 0 or dict(M)['RcPowerLoList'] != 'none')
   and len(_lo) + (len(PCONF) - len(_lo)) == len(QU),
   '%d of %d below %.0f per cent, T_pers %.1f-%.1f: %s'
   % (len(_lo), len(QU), 100 * POWER,
      min((p[4] for p in _lo), default=0.0),
      max((p[4] for p in _lo), default=0.0),
      dict(M)['RcPowerLoList']))
# ★ the bias-corrected amplitude must be the pessimistic one, or quoting both
# buys nothing: the trigger amplitude is at or below the measured amplitude
# for every row, so its power can only be lower.
_pp = [(p[0], p[1]) for p in PCONF]
if DRIVE == 18:
    _pp = [(b, a) for a, b in _pp]
ck('A17 the power at the trigger amplitude is never above the power at the '
   'measured amplitude', all(b <= a + 1e-9 for a, b in _pp),
   'lowest %.2f measured against %.2f at the trigger amplitude'
   % (PCONF[0][0], min(p[1] for p in PCONF)))
_g = [c['discovery'] for c in CROSS.values() if c['status'] == 'ok']
v = max(abs(d['gate_rel']) for d in _g) if DRIVE != 5 else 1.0
ck('A5 every discovery window reproduces its published statistic',
   v < 1e-6, 'worst relative error %.1e over %d windows' % (v, len(_g)))
v = CONF['Day'][0] if DRIVE != 6 else len(bysys)
ck('A6 confirmability is strictly smaller than searchability',
   v < len(bysys), '%d of %d Class A systems have an independent repeat at '
   'the same frequency' % (CONF['Day'][0], len(bysys)))
# ★ this one can only fail if the deposit loses the pathology list, which is
# how a 1.4 microJy noise got into a combined sigma in the first place
v = R['n_bad_weight_block_measurements'] if DRIVE != 7 else 0
ck('A7 the weight-pathology list is applied and bites',
   v >= 1, '%d repeat measurement(s) dropped by badweight.json' % v)
# ★★ R2-M7: the two criteria must be demonstrably different, or publishing
# both is noise.  A revisit at any tuning is a weaker condition than a
# revisit covering the same frequency, so its count must be strictly larger
# on at least one denominator; if the two ever agree, one of them is being
# computed by the other's rule.
_mm = dict(M)
_a = (int(_mm['RcRevSysAllDay']), int(_mm['RcConfSysAllDay']))
if DRIVE == 8:
    _a = (_a[1], _a[1])
ck('A8 revisiting a system and recovering its frequencies are different '
   'conditions', _a[0] > _a[1],
   '%d of %d systems revisited after a day, %d of them at a frequency the '
   'earlier block also covered' % (_a[0], len(ALLSYS), _a[1]))
# ★ and the Class A subset cannot exceed the whole sample
v = (int(_mm['RcConfSysDay']) <= int(_mm['RcConfSysAllDay'])
     and int(_mm['RcRevSysDay']) <= int(_mm['RcRevSysAllDay'])
     ) if DRIVE != 9 else False
ck('A9 every Class A count lies inside its all-system count', v,
   'Class A %s/%s against all %s/%s' % (_mm['RcConfSysDay'],
                                        _mm['RcRevSysDay'],
                                        _mm['RcConfSysAllDay'],
                                        _mm['RcRevSysAllDay']))
# ★ the events the section and the figure describe are selected by a
# measured property, and their number is the one the prose is written for.
# ★ RESTATED v4.33 (extractor fold): CP-72 2713's Band 7 crossing (X4a6d, re-extracted on ALMA's flags: 5.809 ->
# 5.699 against a control maximum 5.841) no longer outranks its controls, so ONE crossing does (61 Vir): Sec. 4.3,
# Table 5 and the event figure are written for one field leader, and this pin is on that count (drive 10 fires).
_n = len(_SCRALL) if DRIVE != 10 else 3
ck('A10 exactly one crossing outranks every control position (Sec. 4.3 and Table 5 are written for one)', _n == 1,
   '%s' % [ROWS[k]['c']['display'] for k in _SCRALL])
m('RcNScr', '%d' % len(_SCRALL))

# ------------------------------------------------------------ the tables
# (1) the recurrence columns of the crossing ledger, for ledger_v410.py
# ★★★ R2-M7, SECOND BULLET.  The ledger printed `T_max` and the event table
# printed "T_star measured", and the two disagreed -- 1.65 against 2.71 for
# one crossing and 0.96 against 3.60 for the other.  They were never the
# same quantity.  There are two readings of one cell and the paper needs
# both, so both are carried here under names that say which is which:
#
#   T_matched   the statistic at the predicted stellar-frame cell with the
#               DISCOVERY DRIFT transported to that epoch.  One cell, one
#               drift, nothing maximised, so it is an unbiased amplitude and
#               it is what the exclusion is built from.  It can be negative.
#   T_anydrift  the largest value found at that same cell over EVERY drift
#               trial.  It is a maximum over about 120 trials, so it is
#               biased upward and cannot be compared with the trigger as
#               though it were one measurement -- but it is the
#               conservative number, and it is the one a reader asking
#               "was anything there at all?" wants.
#
# Both now appear in both tables, with the same definitions and the same
# values.  `dt_min_d`/`dt_max_d` are the recurrence interval R1 asks for.
# ★★★ AND A THIRD, WHICH IS THE ONE THE EXCLUSION ACTUALLY USES AND WHICH
# THE LEDGER WAS NOT PRINTING.  `T_matched` above is the LARGEST of the
# per-block readings, and the mean of a maximum over n blocks is not zero:
# over the rows carrying exclusions it came out at +1.13 where a zero-mean
# statistic scatters by 0.18, which read as a systematic positive offset at
# the predicted cells and is nothing of the kind.  `T_rep` is the
# inverse-variance combination of the same readings -- one number for the
# whole repeat coverage, the quantity T_pers is compared against, and the
# quantity the exclusion is formed from.  Its mean over the same rows is
# -0.13.  THE LEDGER PRINTS `T_rep`; the per-block maximum is kept here and
# in the data release, where a maximum can be labelled as one.
# ★ `T_matched` IS KEPT AS AN ALIAS OF `T_rep`, DELIBERATELY.  The ledger
# generator reads this file by key name; if the key simply vanished, the
# ledger's recurrence column would quietly print "---" on every row, which is
# a blank column rather than a wrong one but is still a silent failure of a
# table whose caption promises every disposition can be reproduced from it.
# The alias carries the CORRECT value, so the ledger is right either way, and
# the maximum lives under a name that says it is one.
cols = {'_doc': 'T_rep is the inverse-variance combination of the repeat '
                'readings at the predicted cell and is what the exclusion is '
                'formed from; T_matched is a deprecated alias of it; '
                'T_matched_max is the largest single repeat block, which is '
                'a maximum over n_rep and positive on average whatever is '
                'there; T_anydrift is the largest over every drift trial at '
                'that cell; excl is (S-abar)/sqrt(sigma_d^2+sigmabar^2); '
                'excl_conditional treats the discovery amplitude as exact; '
                'f5 is the fraction of the discovery amplitude still ruled '
                'out at the trigger, (T_rep+5)/T_pers; p_conf is the '
                'probability Phi(T_pers-5) that a carrier persisting at the '
                'discovery amplitude would satisfy the confirmation '
                'criterion, and p_conf_trig the same at the nominal '
                'threshold-equivalent amplitude S x 5/T_star; both are '
                'conditional on that assumed true amplitude.  Every column '
                'is formed over separated repeat blocks only (another '
                'observing session, more than a day from the discovery).'}
for cid, r in ROWS.items():
    c, s = r['c'], r['s']
    cols['%s|%.6f' % (c['eb'], c['freq_GHz'])] = dict(
        n_rep=s['n'], n_rep_cat=s['n_in_catalogue'],
        # ★ r27 (MINOR B4 + R2-D7): the count of census blocks covering the
        # frequency, INCLUDING any whose dynamic spectrum was not retained.
        # It was published only as Table 7's "census repeats with no retained
        # spectrum" row; that row leaves the paper, so the number must be in
        # the deposit FIRST or 61 Vir's fourth covering block has no trace.
        n_cat_cov=c.get('n_catalogue_covering_blocks'),
        # r37-I: True for the crossings of \RcNExcl (QU: ledger-unattributed, not withheld); read by ctl_r18
        in_excl_set=(cid in QU),
        T_rep=round(s['T_rep'], 2),
        T_matched=round(s['T_rep'], 2),
        T_matched_max=round(s['T_max'], 2),
        T_anydrift=round(s['T_bestdrift_max'], 2),
        T_pers=round(s['T_pers'], 1), excl=round(s['excl'], 1),
        # ★ r29: the unrounded value for consumers that form a probability
        # from it (traj_v418's powtrig read the 1-dp column, which moves the
        # second decimal of Phi once Phi leaves saturation).
        T_pers_full=round(s['T_pers'], 6),
        excl_conditional=round(s['excl_conditional'], 1),
        f5=round(s['f5'], 3), n_eff=round(s['n_eff'], 2),
        p_conf=round(s['p_conf'], 3), p_conf_trig=round(s['p_conf_trig'], 3),
        dt_min_d=round(s['sep_min_h'] / 24.0, 3),
        dt_max_d=round(s['sep_max_h'] / 24.0, 3),
        rank_ctrl=(None if c.get('rank_ctrl') is None
                   else round(float(c['rank_ctrl']), 2)))
for q in UNTESTED:
    cols['%s|%.6f' % (q['eb'], q['freq_GHz'])] = dict(
        n_rep=None, n_rep_cat=None, T_rep=None, T_matched=None,
        T_matched_max=None,
        T_anydrift=None, T_pers=None, excl=None, excl_conditional=None,
        f5=None, n_eff=None, p_conf=None, p_conf_trig=None,
        dt_min_d=None, dt_max_d=None,
        rank_ctrl=(None if q.get('rank_ctrl') is None
                   else round(float(q['rank_ctrl']), 2)),
        note='not read: discovery spectrum found by block and edges, no search record (R10)')
_alias = [k for k, v in cols.items()
          if k != '_doc' and v.get('T_rep') != v.get('T_matched')]
if DRIVE == 16:
    _alias = ['forced']
ck('A15 the deprecated alias carries the combined reading, so the ledger '
   'prints the right number whichever key it reads', not _alias,
   '%d row(s) where the two disagree' % len(_alias))
json.dump(cols, open(out('recurcols_v411.json'), 'w'), indent=1)

# ★ `tab_recurcols_v411.tex` is NOT written any more.  It was a second,
# smaller copy of the ledger's recurrence columns, it was never \input by
# the manuscript, and a generated table fragment that nothing typesets is a
# second place for these numbers to live and drift.  The ledger carries
# them.

# (2) the event table: everything measured about the two crossings whose
#     star outranks every control position, in one place.
def flux_eirp(c):
    d = c['discovery']
    rows = [r for r in CAT if r['eb'] == c['eb']
            and min(float(r['flo_GHz']), float(r['fhi_GHz'])) <= c['freq_GHz']
            <= max(float(r['flo_GHz']), float(r['fhi_GHz']))]
    dist = float(rows[0]['dist_pc']) if rows else None
    e = None
    if dist:
        e = (4.0 * math.pi * (dist * 3.0856775814913673e16) ** 2
             * d['amp_mJy'] * 1e-29 * d['chanw_Hz'])
    return dist, e


# ★ The disposition is the LEDGER's, not this record's.  The frozen
# recurrence input carries the attribution the mask had when it was made,
# and if the mask changes the two would disagree in the same paper.
LDISPO = {(r['eb'], round(float(r['freq']), 4)): bool(r['attributed'])
          for r in LED['rows']}
LROWX = {(r['eb'], round(float(r['freq']), 4)): r for r in LED['rows']}
ck('A11 both tabulated events have a ledger row, so the table cannot state '
   'a disposition the ledger does not',
   all((ROWS[k]['c']['eb'],
        round(float(ROWS[k]['c']['freq_GHz']), 4)) in LDISPO
       for k in _scrkeys) if DRIVE != 11 else False,
   '%s' % [(ROWS[k]['c']['display'],
            LDISPO.get((ROWS[k]['c']['eb'],
                        round(float(ROWS[k]['c']['freq_GHz']), 4))))
           for k in _scrkeys])

# ★★ THE STELLAR-FRAME FREQUENCY IS THE LEDGER'S, and the two new rows of
# this table are round 550's, read by name and joined on that frequency
# rather than on the order the two events happen to come out in.  Two
# generators computing one quantity drift; one computing it and the other
# reading it cannot.
if PREPASS:
    # ★ THE PREPASS WRITES ROUND 120 AND `recurcols_v411.json`, WHICH IS ALL
    # ROUND 550 NEEDS, AND THEN REMOVES TABLE 5 so that a tree on which the
    # full pass did not follow cannot typeset: the manuscript \inputs
    # `tab_recurcand_v411.tex`, so its absence is a LaTeX error and the
    # `latexlog` gate's failure, not a quiet omission.  A18 is not "skipped":
    # the pass that skips it also destroys the only product it guards.
    DVMAC = {}
    _t5 = os.path.join(HERE, 'tab_recurcand_v411.tex')
    if os.path.exists(_t5):
        os.remove(_t5)
    print('  PREPASS (--no-round550): round 120 and recurcols_v411.json only;'
          ' Table 5 removed, A18 deferred to the full pass')
else:
    # ★★★ ONE TRAJECTORY MODEL, SO TWO ROWS GO.  The table used to print how
    # far a transmitter in a circular orbit at 1 au would move over the
    # nearest interval and over the longest baseline.  That orbit accelerates
    # along the line of sight at a few millimetres per second squared, while
    # every crossing in this table has a fitted drift corresponding to metres
    # per second squared: it crosses the cell inside a couple of minutes, as
    # the event figure shows it doing inside one observation.  Interpreting
    # the reading with an orbit a thousand times gentler than the carriers the
    # data describe read it as a bound on frequency-stable transmitters, which
    # it is not.  The model is stated once, in the text and in the caption,
    # and the two rows are gone.  Only the permitted displacement and the
    # nearest-block fraction are still read from round 550.
    # ★ r29: the reads are spelled out literally.  `retire_macros.py`
    # protects a macro a generator reads only when the name is a literal
    # argument of a call; built by concatenation, \RqNearFracSx/Cp -- printed
    # nowhere once the bounds are separated-only -- were retired at the end of
    # make_all and every later run of this file (the gate's drives) stopped
    # with "macro not found".
    _RQ = {'Sx': (macro('RqFreqSx'), macro('RqDispSx'), macro('RqNearFracSx'))}
    if len(_scrkeys) > 1:    # v4.33: the second column exists only while a second crossing leads its field
        _RQ['Cp'] = (macro('RqFreqCp'), macro('RqDispCp'), macro('RqNearFracCp'))
    DVMAC = {v[0]: (v[1], v[2]) for v in _RQ.values()}
    _fskeys = ['%.4f' % FSTELLAR[(ROWS[k]['c']['eb'],
                                 round(float(ROWS[k]['c']['freq_GHz']), 4))]
               for k in _scrkeys]
    if DRIVE == 19:
        _fskeys = ['%.4f' % ROWS[k]['c']['freq_GHz'] for k in _scrkeys]
    ck('A18 the displacement each tabulated event permits is round 550\'s, '
       'joined on the stellar-frame frequency, so neither row can be filled '
       'from the wrong event or from a topocentric frequency',
       all(f in DVMAC for f in _fskeys) and len(set(_fskeys)) == len(_scrkeys),
       'table keys %s against round 550 %s' % (_fskeys, sorted(DVMAC)))
    if DRIVE == 19:
        DVMAC = dict(DVMAC, **{f: ('?', '?', '?', '?') for f in _fskeys})

C1 = [r'%% GENERATED by recur_v411.py -- do not hand-edit.',
      # ★ The label column WRAPS.  Set as a bare `l` it ran 25 pt past the
      # column measure -- an overfull \hbox, which is a row of type printed
      # over the margin and which this build now treats as a failure.  A
      # fixed-width wrapping box cannot be outgrown by a longer row label.
      (r'\begin{tabular}{@{}>{\raggedright\arraybackslash}'
       r'p{0.49\columnwidth}' + '@{~~}r' * len(_scrkeys) + r'@{}}'),
      r'\hline']
HDR = [('Star', lambda c, s: c['display']),
       # ★ THE FREQUENCY IN THE STAR'S OWN FRAME COMES FIRST, because that is
       # the frame every statement about a crossing is made in; the frequency
       # the correlator delivered follows it, indented, so that a reader can
       # still find the window in the archive.  Printing one of them without
       # naming the frame is how one crossing came to be quoted at two
       # frequencies in two places.
       (r'Frequency, stellar frame (GHz)',
        lambda c, s: '%.6f' % FSTELLAR[(
            c['eb'], round(float(c['freq_GHz']), 4))]),
       (r'\quad as delivered, topocentric',
        lambda c, s: '%.6f' % c['freq_GHz']),
       (r'Drift rate, observatory frame (Hz\,s$^{-1}$)',
        lambda c, s: '$%s$' % num(c['discovery']['drift_Hz_s'], 0, True)),
       (r'\quad in the star\textquoteright s frame',
        lambda c, s: '$%s$' % num(drift_star(c), 0, True)),
       (r'$T_\star$', lambda c, s: '%.3f' % c['discovery']['T_matched']),
       (r'Highest control $T$',
        lambda c, s: '%.2f' % (c['rank_ctrl'] or 0.0)),
       # ★★ THE ROW IS NAMED FOR THE ESTIMATOR IT IS.  This is the amplitude
       # FITTED to the de-drifted carrier, with its own error.  The product
       # of the statistic and the window's published noise is a different
       # estimator of the same flux, carries no error, and was quoted
       # elsewhere in the paper as though the two were one measurement.
       (r'Fitted amplitude (mJy)',
        lambda c, s: '%.1f $\\pm$ %.1f' % (c['discovery']['amp_mJy'],
                                           c['discovery']['sig_mJy'])),
       # ★ R2 minor 27.  This row is the EIRP implied by the flux in the
       # PEAK CHANNEL, which is a measurement, and not EIRP_90, which is a
       # limit.  An intrinsically unresolved carrier passed through the
       # online Hanning smoothing leaves only about half its power in that
       # channel, so the power actually radiated is about twice this -- a
       # factor that is inside EIRP_90 because the injections carry it, and
       # is NOT inside this row.  Naming the row is the fix; the caption
       # gives the factor.
       (r'Peak-channel EIRP (W)', lambda c, s: '$%.1f \\times 10^{%d}$'
        % tuple(_mant(flux_eirp(c)[1]))),
       # ★ the band, the nearest transition and the stellar-frame offset
       # are Table 9's for these two crossings and are not repeated here.
       # ★★★★ THE LABEL WAS WRONG AND THE TWO ROWS READ AS A CONTRADICTION.
       # `n_catalogue_covering_blocks` counts the census blocks OTHER than
       # the discovery one whose window covers the frequency, INCLUDING any
       # whose dynamic spectrum was not retained; so for a crossing with one
       # census repeat the two rows printed "1" and "1", which says that the
       # only covering census block is the discovery block and that a census
       # repeat exists in it.  The difference between them is the quantity
       # worth printing -- census repeats with no retained spectrum -- and
       # that is what the third row now is.
       (r'Repeat epochs measured', lambda c, s: '%d' % s['n']),
       (r'\quad of them in the primary census',
        lambda c, s: '%d' % s['n_in_catalogue']),
       (r'\quad further census repeats, no spectrum',
        lambda c, s: '%d' % (c['n_catalogue_covering_blocks']
                             - s['n_in_catalogue'])),
       # ★ R2-minor 22: the nearest covering epoch of the stronger event is
       # EARLIER than its discovery, so neither the row label nor the text
       # may say "later"; and a block two hours away is an independent
       # execution block but not a temporally independent epoch, which is
       # R1-4.  Both are now stated as measurements: the signed separation
       # from the discovery, and how many of the covering epochs clear a day.
       # ★ The channel width is quoted once, in the text, and the two
       # observing dates are in the ledger: a table of two columns should not
       # spend three rows on numbers another part of the paper already gives.
       # ★ r29 (M1): the nearest SEPARATED epoch -- every row below is
       # formed over separated blocks alone; the same-session block is in
       # the text's one labelled sentence (\Rc<tag>SameH) and nowhere else.
       (r'Nearest separated epoch, separation (h)', lambda c, s: '$%s$' % num(
           s['nearest_block']['sep_from_discovery_h'], 2, True)),
       (r'\quad covering epochs more than a day away',
        lambda c, s: '%d' % s['n_day']),
       (r'Longest baseline (d)',
        lambda c, s: '%.0f' % (s['sep_max_h'] / 24.0)),
       (r'$T$ expected if it stayed in the cell, $T_{\rm pers}$',
        lambda c, s: '%.2f' % s['T_pers']),
       (r'$T$ measured at the stationary cell, $T_{\rm rep}$',
        lambda c, s: '$%+.2f$' % s['T_rep']),
       (r'\quad largest single epoch',
        lambda c, s: '$%+.2f$' % s['T_max']),
       (r'\quad maximised over every drift',
        lambda c, s: '%.2f' % s['T_bestdrift_max']),
       # ★★★ THE SINGLE-BLOCK READING, which assumes only the two
       # observations.  The combination above requires the carrier to return
       # to the same stellar-frame channel at the start of every covering
       # block, over the baseline the table prints four rows higher; the
       # survival of an orbiting transmitter can only be argued from this
       # pair of rows, over the interval to the nearest block.
       (r'Nearest block alone, $T_{\rm pers}$',
        lambda c, s: '%.2f' % (c['discovery']['amp_mJy']
                               / s['nearest_block']['sig_mJy'])),
       (r'\quad $T_{\rm rep}$',
        lambda c, s: '$%+.2f$' % s['nearest_block']['T_matched']),
       # ★★ THE EXCLUDED AMPLITUDE FRACTION IS THE EXCLUSION ROW, and
       # sigma_excl has been dropped from the table altogether.  The
       # significance at which the two readings disagree saturates at the
       # discovery significance when the repeat coverage is deep -- it is
       # (T_pers - T_rep)/sqrt(1 + (T_pers/T_star)^2), which tends to
       # T_star -- so on the deepest rows it restates a number the table
       # already prints two lines higher and says nothing about the repeat.
       # It stays in the released ledger, where a reader who wants it can
       # recompute it from these three columns.
       # ★ r29 (M1): where the separated coverage cannot reach the declared
       # power at the nominal threshold-equivalent amplitude the row says so
       # instead of printing a number that bounds nothing.
       (r'Amplitude still bounded, $(T_{\rm rep}+5)/T_{\rm pers}$',
        lambda c, s: ('%.2f $S$' % s['f5']) if s['p_conf_trig'] >= POWER
        else 'untested'),
       (r'\quad from the nearest block alone',
        lambda c, s: '%s $S$' % DVMAC[
            '%.4f' % FSTELLAR[(c['eb'],
                               round(float(c['freq_GHz']), 4))]][1]),
       # ★★ R2-8 / R2-3: the same depth read over covering blocks that
       # satisfy the confirmation criterion ALONE, and over a registration
       # tolerance matched to what the positive controls measure.  Both are
       # computed by `tolrecur_r21.py` (round 940), which runs AFTER this
       # generator, so the cells carry its MACRO NAMES rather than its
       # values: LaTeX resolves them at typesetting and no build order is
       # needed.  A second implementation of one depth is how two numbers
       # for it get into a paper, so neither is recomputed here.
       # RETIRED/RESTATED r37-I (A1, DECISIONS D1): tolrecur_r21.py (round 940) is retired -- its registration-
       # tolerance profile was measured on the discovery-drift track -- so the tolerance row is gone, and the
       # separated-blocks row is the reading itself (the combination is over separated blocks since r29 M1),
       # computed here rather than borrowed from round 940.
       (r'\quad from separated blocks alone',
        lambda c, s: '%.2f $S$ ($n=%d$)' % (s['f5'], s['n'])),
       # ★ WHAT THE EXCLUSION IS AN EXCLUSION OF.  The reading is taken at
       # one channel at one drift, so it holds only for a carrier whose
       # stellar-frame frequency returned to within half that channel at the
       # repeat epoch.  Stated as a velocity, it is the width of the model.
       (r'Displacement permitted (km\,s$^{-1}$)',
        lambda c, s: '$\\pm$%s' % DVMAC[
            '%.4f' % FSTELLAR[(c['eb'], round(float(c['freq_GHz']), 4))]][0]),
       # ★ the power of the criterion on this crossing, at the measured
       #   amplitude and at the trigger amplitude.  Two numbers, one row,
       #   no new section: a reader can see at once whether the silence
       #   that follows is an exclusion or only a silence.
       # ★ The ADOPTED reading is the one at the trigger amplitude, because a
       # discovery amplitude selected as the largest of many cells is biased
       # high; the reading at the measured amplitude follows in brackets so
       # the size of that bias is visible rather than argued.
       # ★ r29 (R1-5, Ruling R6): a recovery chance is conditional on an
       # ASSUMED true amplitude, and 5S/T_star is the nominal
       # threshold-equivalent amplitude, not a lower bound on the signal.
       (r'Recovery chance $\Phi$ if the amplitude is $5S/T_\star$ ($S$)',
        lambda c, s: '%.2f (%.2f)' % (s['p_conf_trig'], s['p_conf'])),
       # ★ r28 (R2 M3): THE NEAREST MASKED TRANSITION IS PRINTED HERE AFTER
       # ALL.  It used to be left to the ledger table on the ground that the
       # two rows repeat it, and that is how the table came to carry a
       # rank-leading crossing whose nearest line a reader of this section
       # could not see.  Read from the LEDGER row (its line and stellar-frame
       # offset), keyed on block and frequency, so it cannot differ from
       # Table D2 or from the disposition one row down.
       (r'Nearest masked transition',
        lambda c, s:
            LROWX[(c['eb'], round(float(c['freq_GHz']), 4))]['line_tex']),
       (r'\quad its offset $\Delta v_\star$ (km\,s$^{-1}$)',
        lambda c, s: '$%+.1f$' % (
            LROWX[(c['eb'], round(float(c['freq_GHz']), 4))]['dv_stellar'])),
       (r'Disposition', lambda c, s: (
           'attributed' if LDISPO.get(
               (c['eb'], round(float(c['freq_GHz']), 4)))
           else 'not confirmed'))]
if not PREPASS:
    C1.append(' & '.join([''] + [ROWS[k]['c']['display'] for k in _scrkeys])
              + r' \\')
    C1.append(r'\hline')
    # ★★ r27 (R2-D7): THE SUB-ROWS LEAVE THE PAPER AND NOT THE RECORD.  Every
    # row named here is evaluated by the SAME lambda that used to print it and
    # written to `repeat_epoch_readings_v411.json`, which the deposit emitter
    # turns into candidates/repeat_epoch_readings.csv; so the deposited value
    # is the value the table printed, by construction, and there is no second
    # implementation.  The two rows whose cells are MACRO NAMES resolved by
    # LaTeX (separated blocks alone, matched registration tolerance) are
    # emitted as those names and resolved by the emitter from round 940;
    # their values are also recurrence_tests.csv's f5_separated and f5_tol.
    # ★ 'Nearest covering epoch, separation (h)' STAYS PRINTED: confirm_r19.py
    # A5 reads it out of this fragment, and removing it would break the build.
    MOVED_R27 = (r'\quad as delivered, topocentric',
                 r'\quad of them in the primary census',
                 r'\quad further census repeats, no spectrum',  # MINOR B4-1's label
                 r'\quad covering epochs more than a day away',
                 r'Longest baseline (d)',
                 r'\quad largest single epoch',
                 r'\quad maximised over every drift',
                 r'Nearest block alone, $T_{\rm pers}$',
                 r'\quad $T_{\rm rep}$',
                 r'\quad from the nearest block alone',
                 r'\quad from separated blocks alone',
                 r'Displacement permitted (km\,s$^{-1}$)')
    _labs = [lab for lab, _ in HDR[1:]]
    assert all(mv in _labs for mv in MOVED_R27), (
        'a row named for the deposit is not in the table generator: %r'
        % [mv for mv in MOVED_R27 if mv not in _labs])
    _DEP = {'_doc': 'Table 7 rows moved to the deposit (r27, R2-D7); each '
                    'value is the cell the article printed through v4.27.',
            'rows': {}}
    for lab, fn in HDR[1:]:
        cells = [fn(ROWS[k]['c'], ROWS[k]['s']) for k in _scrkeys]
        if lab in MOVED_R27:
            _DEP['rows'][lab] = dict(zip(
                [ROWS[k]['c']['display'] for k in _scrkeys], cells))
            continue
        C1.append(lab + ' & ' + ' & '.join(cells) + r' \\')
    assert len(_DEP['rows']) == len(MOVED_R27)
    json.dump(_DEP, open(out('repeat_epoch_readings_v411.json'), 'w'),
              indent=1)
    C1 += [r'\hline', r'\end{tabular}']
    open(out('tab_recurcand_v411.tex'), 'w').write('\n'.join(C1) + '\n')

    # ★ r37-I (A1, SPEC T10): THE v4.37 FIELD-LEADER TABLE, `tab_leader_v437.tex` (tab:leader; the float, caption
    # and label are in sections39/04_results.tex, which \inputs this tabular).  Same cells as Table 6 of v4.36
    # from the same lambdas, with: the stationary-cell T_rep row (label changed: no "matched drift"); the calculated
    # recovery chance beside the MEASURED one (stationary tones injected into the repeat blocks, \YaSxMeasTrig and
    # \YaSxMeasS, round 3710, repeat_r37.py); the visibility response at the star and that of a point source of the
    # same T_star (\YdVirRe/\YdVirIm, \YdVirReExp..., round 3740).  Cells written as macro NAMES are resolved by
    # LaTeX, so no build order is needed.  The stellar-frame frequency is printed through \RqFreqSx (4 decimals):
    # the 6-decimal value of v4.36 was the mid-time carry of the discovery-drift reader, and the stationary
    # reading's labelled frequency differs from it in the 5th decimal (0.14 channel).
    _HD = dict(HDR)
    _LEAD = [
        (r'Frequency, stellar frame (GHz)', lambda c, s: '\\RqFreqSx'),
        (r'Drift rate, observatory frame (Hz\,s$^{-1}$)', None),
        (r'\quad in the star\textquoteright s frame', None),
        (r'$T_\star$', None),
        (r'Highest control $T$', None),
        (r'Fitted amplitude (mJy)', None),
        (r'Peak-channel EIRP (W)', None),
        (r'Visibility response at the star, Re/$\sigma$ (Im/$\sigma$)',
         lambda c, s: '\\YdVirRe{} (\\YdVirIm)'),
        (r'Point source of the same $T_\star$, Re/$\sigma$ (5--95\,\%)',
         lambda c, s: '\\YdVirReExp{} (\\YdVirReExpLo--\\YdVirReExpHi)'),
        (r'Repeat epochs measured', None),
        (r'Nearest separated epoch, separation (h)', None),
        (r'$T$ expected if it stayed in the cell, $T_{\rm pers}$', None),
        (r'$T$ measured at the stationary cell, $T_{\rm rep}$', None),
        # r38-I (A10/G5): the bound in mJy FIRST (\ZwSxAbsMJy, round 3850, a10_r38.py), then the fraction of the
        # measured discovery peak S (same cell as before, read from the old row's lambda).
        (r'Bound on a stationary emitter (mJy)', lambda c, s: '\\ZwSxAbsMJy'),
        (r'\quad as a fraction of the measured peak, $(T_{\rm rep}+5)/T_{\rm pers}$',
         lambda c, s: _HD[r'Amplitude still bounded, $(T_{\rm rep}+5)/T_{\rm pers}$'](c, s)),
        (r'Recovery chance $\Phi$ if the amplitude is $5S/T_\star$ ($S$)', None),
        (r'\quad measured with injected stationary tones', lambda c, s: '\\YaSxMeasTrig{} (\\YaSxMeasS)'),
        (r'Nearest masked transition', None),
        (r'\quad its offset $\Delta v_\star$ (km\,s$^{-1}$)', None),
        (r'Disposition', None)]
    _miss = [lab for lab, fn in _LEAD if fn is None and lab not in _HD]
    assert not _miss, 'tab_leader_v437: rows not in the table generator: %r' % _miss
    assert len(_scrkeys) == 1, 'tab_leader_v437 is written for ONE field leader (A10), found %d' % len(_scrkeys)
    L1 = [r'%% GENERATED by recur_v411.py -- do not hand-edit.',
          r'\begin{tabular}{@{}>{\raggedright\arraybackslash}p{0.56\columnwidth}@{~~}r@{}}',
          r'\hline']
    for lab, fn in _LEAD:
        fn = fn or _HD[lab]
        L1.append(lab + ' & ' + ' & '.join(fn(ROWS[k]['c'], ROWS[k]['s']) for k in _scrkeys) + r' \\')
    L1 += [r'\hline', r'\end{tabular}']
    open(out('tab_leader_v437.tex'), 'w').write('\n'.join(L1) + '\n')

# (3) the visibility-fit table, which replaces the box inside Fig. 7
S = json.load(open(os.path.join(HERE, 'ledger_v403.json')))['summary']
# ★ R2-minor 9 is right that "12 controls" looked inconsistent with "full
# dynamic spectra survive for only 8 of 512", and it was our own fault for
# printing one number without saying which control set it belonged to.  There
# are three, they are different things, and they are now tabulated together so
# the question cannot arise again.
_NVIS = int(macro('EpNVisCtrl'))
# ★★ The number of controls with a retained dynamic spectrum is MEASURED from
# the records this generator already reads, not taken from `\LNNRetained`.
# That macro's only prose citation is being deleted this round, and
# `retire_macros.py` deletes an uncited macro from the layer -- which would
# have stopped this generator dead on the next clean build, two steps away
# from the edit that caused it.  The macro is still compared against where it
# survives, so the two cannot drift.
_RETSET = {d['n_ctrl_retained'] for d in
           [c['discovery'] for c in CROSS.values() if c['status'] == 'ok']}
assert len(_RETSET) == 1, (
    'the retained-control count is not uniform across the discovery '
    'windows: %s' % sorted(_RETSET))
_NRET = _RETSET.pop()
try:
    _NRETMAC = int(macro('LNNRetained'))
except SystemExit:
    _NRETMAC = None
ck('A12 the measured retained-control count agrees with the macro layer '
   'where the layer still defines it',
   _NRETMAC in (None, _NRET) if DRIVE != 12 else False,
   'measured %d, layer %s' % (_NRET, _NRETMAC))
_NCTRL = int(macro('NCtrl'))
m('RcNVisCtrl', '%d' % _NVIS)
m('RcNRetCtrl', '%d' % _NRET)
V = [r'%% GENERATED by recur_v411.py -- do not hand-edit.',
     r'\begin{tabular}{@{}lr@{}}', r'\hline',
     r'Crossings re-measured in the visibility domain & %d of %d \\'
     % (S['n_fitted'], S['n_crossings']),
     r'\quad consistent with a point source at the stellar position & %d \\'
     % S['n_localised_corrected'],
     r'\quad of those, unattributed & %d \\'
     % S['n_localised_unattributed_corrected'],
     r'\hline',
     r'Control positions in the image-plane rank screen & %d \\' % _NCTRL,
     r'\quad with a full dynamic spectrum retained & %d \\' % _NRET,
     r'Control positions available in the visibility fit & %d \\' % _NVIS,
     r'\hline', r'\end{tabular}']
open(out('tab_visfit_v411.tex'), 'w').write('\n'.join(V) + '\n')

# --------------------------------------------------------------- emit
with open(out(os.path.join('numbers', os.path.basename(OUT))), 'w') as fh:
    fh.write('%% GENERATED by recur_v411.py -- do not hand-edit.\n')
    for k, v in M:
        assert k.isalpha(), 'a LaTeX macro name may contain letters only: ' + k
        fh.write('\\newcommand{\\%s}{%s}\n' % (k, v))
print('\n%d macros, %d assertions failed %s' % (len(M), len(fail), fail))
print('tested %d of %d unattributed crossings over %d repeat-block '
      'measurements in %d distinct blocks (%d outside the released catalogue)'
      % (N_TESTED, N_UNATTR, NREP_MEAS, len(REP_EB), len(REP_OUT)))
print('largest T* at the registered cell %.2f (stationary cell) / %.2f '
      '(any drift); exclusions %.1f-%.1f sigma, median %.1f'
      % (TMAX, TBD, EXCL[0], EXCL[-1], EXCL[len(EXCL) // 2]))
print('searchability %d Class A systems / %.1f GHz;  confirmability %d '
      'systems / %.1f GHz (%.0f%%) with an independent repeat at the same '
      'frequency; over years %d systems / %.1f GHz'
      % (len(bysys), CONF['Day'][2], CONF['Day'][0], CONF['Day'][1],
         100 * CONF['Day'][1] / CONF['Day'][2], CONF['Yr'][0], CONF['Yr'][1]))
if fail and DRIVE == 0:
    raise SystemExit('assertions failed: %s' % fail)
