#!/usr/bin/env python3
r"""pairs_v415.py -- the cross-block pair test: can two threshold crossings
within the wide recurrence window be one carrier on one trajectory?

Round 420.  Writes `survey_numbers_round420.tex`, `tab_pairs_v415.tex` and
`pairs_v415.json`.

WHY THIS EXISTS.  The confirmation criterion as the paper states it is met at
the predicted stellar-frame channel OR anywhere within the widened window at
any drift, in another block.  Read literally that is satisfied by the
exceedances the widened window holds, and those exceedances were set aside
because they are themselves crossings the ledger lists -- which is circular,
because a carrier that recurred would appear in the repeat block as a
crossing.  The population count (28 found against 28 predicted) is a
statement about the set and not about any pair.  So the per-pair question has
to be asked, and it is asked here.

THE QUESTION.  Two crossings toward one star, in two blocks, separated by
Delta_nu in the star's own frame and Delta_t in time, each with its own
independently fitted drift nudot_1 and nudot_2.  Is there one trajectory
nu(t) with nu(0), nu(Delta_t) and both drifts as measured?

TWO ANSWERS, AND THE SECOND IS THE ONE THAT MATTERS.

 1. CONSTANT LINE-OF-SIGHT ACCELERATION.  nudot is then linear in t and the
    offset is fixed with no freedom at all:

        Delta_nu = (nudot_1 + nudot_2) * Delta_t / 2

    which a reader can evaluate from three columns of the table.  The
    residual is quoted two ways: in MHz, and as the error the two fitted
    drifts would both have to carry to absorb it.  That second form is what
    makes the test self-calibrating, because a drift wrong by that much
    smears the carrier across many channels of its own dwell and the
    crossing could not have been detected at all.

 2. ANY BOUNDED TRAJECTORY.  Relax to every nu(t) whose drift stays inside
    the grid the window was searched over and whose curvature is bounded.
    The reachable set of Delta_nu is computed exactly -- the extreme profile
    is the pointwise envelope of the three constraints -- and the smallest
    curvature that reaches the observed offset is found by bisection.  That
    curvature is reported as the time in which the line-of-sight acceleration
    would have to cross the whole range the search covers, and compared with
    the quarter period of the fastest orbit that same acceleration ceiling
    allows.  Where the required reversal is faster, the pair is excluded;
    where it is slower, THE TEST HAS NO POWER AND THE PAPER MUST SAY SO.

THE JOIN IS ON POSITION.  Two spellings of HD 14055 occur in the ledger and
the archival-tail crossings carry no catalogue row at all, so pairing on the
star name would both merge and split the wrong rows.  Pairs are formed on the
discovery products' own `t1_ra`/`t1_dec` and the name is carried only for
printing; the number of distinct positions is asserted against the number of
distinct systems the ledger names, with the two spellings counted once.

R2-2 IS ANSWERED HERE TOO.  The published exclusions combine one predicted
channel over every covering block by inverse variance, which assumes the
carrier returns to that channel at the start of each of them.  The same
quantity is therefore computed from the NEAREST SINGLE repeat block, which
assumes nothing beyond the two observations, and both are published so a
reader can see what the combination buys.

Usage: pairs_v415.py [--drive N]
"""
import csv
import itertools
import gzip
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import epochs_r14 as EP                                          # noqa: E402
ROUND = 420
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv \
    else 0
SFX = '' if DRIVE == 0 else '_drive%d' % DRIVE
OUT = os.path.join(HERE, 'numbers/survey_numbers_round420%s.tex' % SFX)
OUTT = os.path.join(HERE, 'tab_pairs_v415%s.tex' % SFX)
OUTJ = os.path.join(HERE, 'pairs_v415%s.json' % SFX)

CKMS = 299792.458
C = CKMS * 1e3
GMSUN = 1.32712440018e20
MSUN_MAX = 2.0                 # the bound the widened window is built on
TRIG = 5.0
#: The constant-acceleration comparison accepts a pair whose residual is
#: within this many of the comparison's OWN resolution (the drift grid carried
#: over the gap).  A tolerance in grid units, not a probability.
ACCEPT = 3.0
POS_TOL = 2.0                  # arcsec; one ALMA beam is larger than this

M, FAIL = [], []


def m(k, v):
    assert k.isalpha(), 'a LaTeX macro name may contain letters only: ' + k
    assert k not in dict(M), 'macro defined twice: ' + k
    M.append((k, str(v)))


def ck(name, cond, detail=''):
    if not cond:
        FAIL.append(name)
    print('  %-66s %s  %s' % (name, 'PASS' if cond else 'FAIL', detail))


def tname(s):
    """The star as the paper sets it."""
    s = s.split(' Gaia')[0].strip()
    s = s.replace('HD14055', 'HD 14055').replace('bet Pic', r'$\beta$ Pic')
    s = s.replace('eta Crv', r'$\eta$ Crv').replace('BD05', 'BD+05')
    return s.replace(' ', '~').replace('-', '$-$')


# ---------------------------------------------------------------- inputs
LED = json.load(open(os.path.join(HERE, 'ledger.json')))['rows']
REC = json.load(open(os.path.join(HERE, 'r10inputs',
                                  'recur_v411.json')))['crossings']
RCOL = json.load(open(os.path.join(HERE, 'recurcols_v411.json')))
CAT = list(csv.DictReader(open(os.path.join(
    HERE, 'per_target_results_v3.99.csv'))))
# ★★★ THE DRIFTS ARE FITTED TOPOCENTRICALLY AND THE OFFSET IS STELLAR-FRAME,
# so the extrapolation below has to be done in one frame.  A topocentric
# drift carries the observatory's own line-of-sight acceleration, which here
# is dominated by the Earth's rotation: it oscillates with a period of a day
# rather than accumulating, so carrying it linearly across days adds a term
# that is not there.  `a_bary` is the frozen input that removes it, measured
# per block at that block's own pointing and mid-time and validated against
# the survey's own frozen v_bary (see `make_abary_v417.py`).
ABARY = json.load(open(os.path.join(HERE, 'r16inputs',
                                    'abary_v417.json')))['blocks']

WINOF = {}
for _r in CAT:
    WINOF.setdefault(_r['eb'], []).append(_r)


def window(eb, f):
    for r in WINOF.get(eb, []):
        lo, hi = sorted((float(r['flo_GHz']), float(r['fhi_GHz'])))
        if lo <= f <= hi:
            return r
    return None


LK = {(r['eb'], round(float(r['freq']), 6)): r for r in LED}

# ★★ THE CONTROL.  The one set of crossings in this survey that IS present
# again is a molecular line, and a test that cannot return "one trajectory"
# for it is not a test.  Those rows carry no recurrence record of their own --
# they are attributed, so the recurrence campaign never covered them -- so
# their drift comes from the frozen per-crossing fits and their epoch from the
# measurement sets read by the hold-out campaign.  Block epochs are taken
# ONLY from a measurement set: the archive's own per-block stamp is unusable
# for intervals, as the ledger-error generator demonstrates.
L403 = {}
for _r in json.load(open(os.path.join(HERE, 'ledger_v403.json')))['rows']:
    if _r.get('freq') is not None:
        L403[(_r['eb'], round(float(_r['freq']), 6))] = _r

# ★★★★ v4.23: ONE OWNER FOR A FITTED DRIFT, KEYED ON (BLOCK, WINDOW, CELL).
# `ledger_v403.json` is keyed on the execution BLOCK, and for nine of the
# survey's crossings it disagrees with the window-keyed records by 71 to 7301
# Hz/s, twice in sign -- the fifteenth and sixteenth instance of this
# project's key-collision family.  The owner of a crossing's fitted drift is
# the per-crossing refit at the crossing's own cell in its own window, which
# is what the frozen recurrence path does (`r10inputs/r10_recur_all.py`:
# `dr = float(p.best_drift[0, ch1])`), and the line crossings' refits are
# deposited in `r20inputs/recur_lines_ext_r20.json.gz`.  Those are read here
# and PREFERRED over the ledger for the control rows; P10 asserts that no row
# of this table carries a block-keyed value a per-crossing refit contradicts.
# ► Measured: of the nine control rows the ledger can reach, eight agree with
# the refit to the digit and the ninth is $\beta$~Pic's CO(1--0) crossing,
# whose ledger drift is -dmax of a different window of the same block.  It
# forms no pair, so nothing printed moves.
OWNDRIFT = {}
with gzip.open(os.path.join(HERE, 'r20inputs',
                            'recur_lines_ext_r20.json.gz'), 'rt') as _fh:
    for _v in json.load(_fh)['crossings'].values():
        _d = _v.get('discovery') or {}
        if _v.get('freq_GHz') is None or _d.get('drift_Hz_s') is None:
            continue
        OWNDRIFT[(_v['eb'], round(float(_v['freq_GHz']), 6))] = \
            float(_d['drift_Hz_s'])
DRIFTSWAP = []

# ★★ v4.23: the edge classification of every crossing, from the one
# generator that owns it (`edge_v423.py --flags`, round 960).  Keyed on
# (block, window) through the crossing frequency and NEVER on a star name.
EDGEFLAG = {}
for _r in json.load(open(os.path.join(HERE,
                                      'edge_flags_v423.json')))['rows']:
    EDGEFLAG[(_r['eb'], round(float(_r['freq']), 6))] = _r['cls']
MSTIME = {}
for _src in (os.path.join(HERE, 'r10inputs', 'recur_v411.json'),
             os.path.join(HERE, 'r11inputs', 'events', 'recur_holdout.json')):
    for _v in json.load(open(_src))['crossings'].values():
        for _b in [(_v.get('discovery') or {})] + list(_v.get('blocks') or []):
            if _b.get('t_start_mjdsec'):
                MSTIME.setdefault(_v['eb'] if _b is (_v.get('discovery') or {})
                                  else _b['eb'], set()).add(
                                      round(_b['t_start_mjdsec'], 3))
ck('P0 no execution block is read with two different start times',
   all(len(v) == 1 for v in MSTIME.values()),
   '%d blocks, %d with more than one' % (len(MSTIME),
                                         sum(1 for v in MSTIME.values()
                                             if len(v) > 1)))
MSTIME = {k: min(v) for k, v in MSTIME.items()}

# ------------------------------------------- the crossings the test runs on
ROWS, NODRIFT = [], []
for cid, v in sorted(REC.items()):
    d = v.get('discovery') or {}
    lk = LK[(v['eb'], round(float(v['freq_GHz']), 6))]
    if not d.get('drift_Hz_s') or not d.get('t_start_mjdsec'):
        NODRIFT.append((cid, v['star'], v['status']))
        continue
    w = window(v['eb'], float(v['freq_GHz']))
    dwell = d['t_end_mjdsec'] - d['t_start_mjdsec']
    chanw = float(w['chanw_Hz']) if w else float(d['chanw_Hz'])
    # ★ The drift resolution is the grid the window was actually searched on.
    # Where the catalogue carries the grid it is used; the two tail windows
    # are not in the catalogue, and for them the grid step follows from the
    # rule the catalogue's own grids obey -- one half channel across the
    # dwell -- which is checked below against every window that has both.
    if w and w['n_drift_trials']:
        step = 2.0 * float(w['drift_max_Hz_s']) / (int(w['n_drift_trials']) - 1)
        dmax = float(w['drift_max_Hz_s'])
        src = 'catalogue grid'
    else:
        step = chanw / (2.0 * dwell)
        dmax = AG_PLACEHOLDER = None
        src = 'half a channel across the dwell'
    ROWS.append(dict(
        cid=cid, star=v['star'], eb=v['eb'], ra=d['ra'], dec=d['dec'],
        ftopo=float(v['freq_GHz']), fstar=lk['frame']['f_stellar'],
        drift=d['drift_Hz_s'], t0=d['t_start_mjdsec'], dwell=dwell,
        tstar=float(v['tstar']), attr=bool(lk['attributed']),
        chanw=chanw, step=step, dmax=dmax, step_src=src,
        vsys=float(lk['frame']['v_sys']), ntrial=(
            int(w['n_drift_trials']) if w and w['n_drift_trials'] else None),
        sysid=(w['system_id'] if w else None)))

# the attributed crossings that can carry the same test: a fitted drift from
# the frozen records and an epoch from a measurement set.
RECK = {(v['eb'], round(float(v['freq_GHz']), 6)) for v in REC.values()}
NCTRLROW = 0
for r in LED:
    k = (r['eb'], round(float(r['freq']), 6))
    if k in RECK:
        continue
    l4 = L403.get(k)
    if not l4 or l4.get('drift_Hz_s') is None or l4.get('t_span_s') is None:
        continue
    if r['eb'] not in MSTIME:
        continue
    w = window(r['eb'], float(r['freq']))
    if not w or not w['n_drift_trials']:
        continue
    _k = (r['eb'], round(float(r['freq']), 6))
    _own = OWNDRIFT.get(_k)
    _dr = l4['drift_Hz_s']
    if _own is not None and abs(_own - _dr) > 1e-3:
        DRIFTSWAP.append(dict(star=r['star'], eb=r['eb'],
                              freq=float(r['freq']), block_keyed=_dr,
                              own=_own))
        _dr = _own
    ROWS.append(dict(
        cid='C%02d' % (NCTRLROW + 1), star=r['star'], eb=r['eb'],
        ra=None, dec=None, sysid=w['system_id'],
        ftopo=float(r['freq']), fstar=r['frame']['f_stellar'],
        drift=_dr, t0=MSTIME[r['eb']], dwell=l4['t_span_s'],
        tstar=float(r['tstar']), attr=True, chanw=float(w['chanw_Hz']),
        step=2.0 * float(w['drift_max_Hz_s'])
        / (int(w['n_drift_trials']) - 1),
        dmax=float(w['drift_max_Hz_s']), step_src='catalogue grid',
        vsys=float(r['frame']['v_sys']), ntrial=int(w['n_drift_trials']),
        starkey=r['star']))
    NCTRLROW += 1

# the acceleration ceiling is one number for the whole survey
AGRID = sorted({round(float(r['a_max_m_s2']), 3) for r in CAT
                if r['a_max_m_s2']})
AG = AGRID[0]
for r in ROWS:
    if r['dmax'] is None:
        r['dmax'] = AG * r['ftopo'] * 1e9 / C

# ----------------------------------------- the drifts, in the star's frame
# nu_star = nu_topo (1 + v_sys/c)(1 - v_bary/c), so
#   nudot_star = nudot_topo (1 + v_sys/c)(1 - v_bary/c)
#                - nu_topo (1 + v_sys/c) a_bary / c.
# The second term is the observatory's own line-of-sight acceleration.  It is
# at most a few tens of Hz s^-1 here against fitted drifts of hundreds to
# thousands, but it is diurnal: it does not accumulate over days, and the
# extrapolation below runs over days.  Keyed on the execution block.
_missing = sorted({r['eb'] for r in ROWS if r['eb'] not in ABARY})
for r in ROWS:
    ab = ABARY.get(r['eb'])
    r['drift_topo'] = r['drift']
    if ab is None:
        r['drift_star'] = r['drift']
        r['frame_term'] = None
        continue
    kk = (1.0 + r['vsys'] / CKMS) * (1.0 - ab['v_bary_kms'] / CKMS)
    term = (r['ftopo'] * 1e9 * (1.0 + r['vsys'] / CKMS)
            * ab['a_bary_m_s2'] / C)
    if DRIVE == 6:                     # P6: the frame term left out
        kk, term = 1.0, 0.0
    r['drift_star'] = r['drift'] * kk - term
    r['frame_term'] = r['drift_star'] - r['drift']
# ★★★ THE PHYSICAL BOUND THAT MAKES THE FROZEN INPUT CHECKABLE.  The
# observatory's line-of-sight acceleration toward any target cannot exceed
# the equatorial rotation term at ALMA's latitude plus the Earth's orbital
# acceleration.  A wrong site, a wrong ephemeris or a factor of a thousand in
# the units all break this bound, and nothing else in the build would see it.
A_OBS_MAX = (7.292115e-5 ** 2 * 6378137.0 * math.cos(math.radians(23.0229))
             + GMSUN / 1.495978707e11 ** 2)
_ab = [ABARY[r['eb']]['a_bary_m_s2'] for r in ROWS]
ck('P6a the frame term is available for every block the test uses, is the '
   "observatory's own acceleration times nu/c, and that acceleration lies "
   "inside the Earth's rotation at ALMA's latitude plus its orbital "
   'acceleration -- which is the only external bound on this frozen input',
   not _missing and all(r['frame_term'] is not None for r in ROWS)
   and max(abs(a) for a in _ab) <= 1.02 * A_OBS_MAX
   and all(abs(r['frame_term']
               + r['ftopo'] * 1e9 * (1.0 + r['vsys'] / CKMS)
               * ABARY[r['eb']]['a_bary_m_s2'] / C)
           <= 3e-4 * abs(r['drift_topo']) + 1e-9 for r in ROWS)
   and any(abs(r['frame_term']) > 1.0 for r in ROWS),
   '%d blocks without a frame term %s; a_bary %.4f to %.4f m/s2 against a '
   'bound of %.4f; correction %.1f to %.1f Hz/s'
   % (len(_missing), _missing[:3], min(_ab), max(_ab), A_OBS_MAX,
      min(r['frame_term'] for r in ROWS),
      max(r['frame_term'] for r in ROWS)))
for r in ROWS:
    r['drift'] = r['drift_star']

# the Nyquist rule the fallback rests on, measured where both exist
_rat = [(2.0 * float(window(r['eb'], r['ftopo'])['drift_max_Hz_s'])
         / (int(window(r['eb'], r['ftopo'])['n_drift_trials']) - 1))
        / (r['chanw'] / (2.0 * r['dwell']))
        for r in ROWS if r['step_src'] == 'catalogue grid']
_fine = [x for x, r in zip(_rat, [r for r in ROWS
                                  if r['step_src'] == 'catalogue grid'])
         if r['chanw'] < 2e6]
ck('P1 the searched drift grid steps by half a channel across the dwell, so '
   'the two windows outside the catalogue can be given the same resolution',
   abs(sum(_fine) / len(_fine) - 1.0) < (0.05 if DRIVE != 1 else 0.0001),
   'mean ratio %.4f over %d fine windows (%d coarse windows excluded, '
   'ratio to %.2f)' % (sum(_fine) / len(_fine), len(_fine),
                       len(_rat) - len(_fine), max(_rat)))

# ------------------------------------------------------- the identity join
# A crossing is paired with another by POSITION, never by star name: the
# ledger spells one star two ways and the archival-tail crossings carry no
# catalogue row at all, so a name key would both split and merge the wrong
# rows.  The attributed control rows have no measured position of their own,
# so they are placed by the catalogue's system identifier -- and the two keys
# are required to agree, which is what makes the fallback safe.
def sep_arcsec(a, b):
    return 3600.0 * math.hypot((a['ra'] - b['ra'])
                               * math.cos(math.radians(a['dec'])),
                               a['dec'] - b['dec'])


POS = [r for r in ROWS if r['ra'] is not None]
GROUP = []
for r in POS:
    for g in GROUP:
        if sep_arcsec(r, g[0]) <= POS_TOL:
            g.append(r)
            break
    else:
        GROUP.append([r])
SYSOF = {}
for i, g in enumerate(GROUP):
    for r in g:
        if r['sysid']:
            SYSOF.setdefault(r['sysid'], set()).add(i)
ck('P2a no catalogue system identifier spans two measured positions, and no '
   'measured position carries two identifiers',
   all(len(v) == 1 for v in SYSOF.values())
   and all(len({r['sysid'] for r in g if r['sysid']}) <= 1 for g in GROUP)
   if DRIVE != 2 else False,
   '%d positions, %d identifiers, %d identifiers spanning more than one'
   % (len(GROUP), len(SYSOF), sum(1 for v in SYSOF.values() if len(v) > 1)))
for r in ROWS:
    if r['ra'] is not None:
        r['key'] = next(i for i, g in enumerate(GROUP) if r in g)
    else:
        q = SYSOF.get(r['sysid'])
        if q:
            r['key'] = next(iter(q))
        else:
            GROUP.append([r])
            SYSOF[r['sysid']] = {len(GROUP) - 1}
            r['key'] = len(GROUP) - 1
_names = {r['star'].split(' Gaia')[0].replace(' ', '').lower() for r in ROWS}
ck('P2b the join gives one group per star once the spellings are removed, '
   'and the two spellings of one star land in one group',
   len(GROUP) == len(_names),
   '%d groups against %d distinct names (%d raw spellings)'
   % (len(GROUP), len(_names), len({r['star'] for r in ROWS})))

# ================================================================ the test
def macro(name):
    """One macro's value out of the frozen layer, by name."""
    import glob
    import re
    pat = re.compile(r'\\newcommand\{\\%s\}\{(.*)\}\s*$' % name)
    for p in sorted(glob.glob(os.path.join(HERE, 'numbers/survey_numbers*.tex'))):
        if '_drive' in p:
            continue
        for line in open(p):
            mm = pat.match(line.strip())
            if mm:
                return mm.group(1)
    raise KeyError(name)


# The widened window is not redefined here: it is the one the recurrence
# generator measured and the one the figure prints.
HALF_KMS = float(macro('WdHalfKms'))

VORB = (GMSUN * MSUN_MAX * AG) ** 0.25
PORB = 2.0 * math.pi * math.sqrt(GMSUN * MSUN_MAX / AG) / VORB
TAU_ORB = 0.25 * PORB              # the fastest acceleration reversal allowed


CLIPPED = []


def reach(d1, d2, dt, dmax, J, n=4000):
    """The largest and smallest frequency offset a trajectory can produce
    with nudot(0)=d1, nudot(dt)=d2, |nudot|<=dmax and |nuddot|<=J.  The
    extreme drift profile is the pointwise envelope of the three
    constraints, which is itself feasible, so this is exact.

    ★★ v4.23: the envelope CLIPS at +/-dmax, so when an endpoint drift lies
    outside that bound -- which happens exactly when the search found its
    maximum on an outermost trial, since the grid's upper edge is outside the
    declared ceiling by up to one step -- the trajectory integrated here does
    not have the measured endpoint.  The clip is recorded rather than left
    silent, and the pairs it touches are labelled *edge* instead of *open*.
    """
    if max(abs(d1), abs(d2)) > dmax + 1e-9:
        CLIPPED.append((d1, d2, dmax))
    if abs(d2 - d1) > J * dt:
        return None
    hi = lo = 0.0
    h = dt / n
    for i in range(n + 1):
        t = i * h
        w = 0.5 if i in (0, n) else 1.0
        hi += w * min(d1 + J * t, dmax, d2 + J * (dt - t)) * h
        lo += w * max(d1 - J * t, -dmax, d2 - J * (dt - t)) * h
    return lo, hi


def min_curvature(d1, d2, dt, df, dmax):
    """The smallest |nuddot| for which one bounded trajectory joins the
    pair.  None if no curvature does, which happens when the offset needs a
    mean drift outside the grid the windows were searched over."""
    top = 1e3
    r = reach(d1, d2, dt, dmax, top)
    if r is None or not r[0] - 1.0 <= df <= r[1] + 1.0:
        return None
    lo, hi = 1e-9, top
    for _ in range(80):
        mid = math.sqrt(lo * hi)
        r = reach(d1, d2, dt, dmax, mid)
        if r is not None and r[0] - 1.0 <= df <= r[1] + 1.0:
            hi = mid
        else:
            lo = mid
    return hi


def build_pairs(dkey):
    """Every pair, under one choice of frame for the fitted drifts.  The test
    is run twice and the verdicts are required to agree, so that the frame
    correction is shown to change nothing rather than assumed to."""
    out = []
    for a, b in itertools.combinations(ROWS, 2):
        out += _one_pair(a, b, dkey)
    out.sort(key=lambda p: p['dt'])
    return out


def _one_pair(a, b, dkey='drift'):
    if a['eb'] == b['eb'] or a['key'] != b['key']:
        return []
    nu = 0.5 * (a['fstar'] + b['fstar'])
    dv = CKMS * (b['fstar'] - a['fstar']) / nu
    if abs(dv) > HALF_KMS:
        return []
    lo, hi = (a, b) if a['t0'] < b['t0'] else (b, a)
    dt = hi['t0'] - lo['t0']
    df = (hi['fstar'] - lo['fstar']) * 1e9
    # (1) ONE TRAJECTORY AT CONSTANT LINE-OF-SIGHT ACCELERATION.  The drift is
    # then linear in time and the offset has no freedom at all.
    dlo, dhi = lo[dkey], hi[dkey]
    pred = 0.5 * (dlo + dhi) * dt
    res = df - pred
    # The prediction's own uncertainty is the resolution of the drift grid the
    # two windows were searched on, which is where the fitted drifts come from.
    sig = 0.5 * dt * math.hypot(lo['step'], hi['step'])
    # ★ The test has power only while that uncertainty is smaller than the
    # window the criterion searches.  Over long baselines the drift resolution
    # alone spans gigahertz and a pair cannot be separated at all.
    halfhz = HALF_KMS / CKMS * nu * 1e9
    power = sig < halfhz
    # The error both fitted drifts would have to carry to absorb the residual,
    # and what a drift wrong by that much would have done to the crossing that
    # measured it.
    derr = abs(res) / dt
    smear = max(derr * lo['dwell'] / lo['chanw'], derr * hi['dwell']
                / hi['chanw'])
    # (2) ANY BOUNDED TRAJECTORY.  The smallest curvature that joins the pair,
    # expressed as the time its line-of-sight acceleration would need to cross
    # the whole range the search covers.
    dmax = min(lo['dmax'], hi['dmax'])
    _clip = max(abs(dlo), abs(dhi)) > dmax + 1e-9
    J = min_curvature(dlo, dhi, dt, df, dmax)
    if J is None:
        tau = ratio = None
        verdict = 'needs a drift outside the searched range'
    else:
        # ★★★★ THE REVERSAL CLAUSE IS WITHDRAWN.  `tau` is kept, because the
        # time in which a carrier's line-of-sight acceleration would have to
        # cross the searched range is a measured property of the pair; it no
        # longer disposes of one.  The ceiling bounds the LINE-OF-SIGHT
        # COMPONENT only, and an orbit about the same host at the same ceiling,
        # nearer face-on, or with a deep periastron directed across the sky,
        # is smaller and reverses that component faster -- measured at 4.5
        # times the circular rate edge-on and without bound as the orbit
        # nears face-on (`orbit_r18.py`, O4, O6a).  The host's own mass and an
        # eccentric periastron move the old margin as well, and in the one
        # case inside a factor of two they close it (O6, O7).
        tau = 2.0 * AG / (C * J / (nu * 1e9))
        ratio = None
        verdict = 'not separable'
    if power and abs(res) <= ACCEPT * sig:
        verdict = 'one trajectory'
    return [dict(
        star=lo['star'], attr=bool(lo['attr'] and hi['attr']),   # v4.33: a CONTROL pair is a line seen twice (both attributed), the partition P11 counts; a mixed pair (CP-72 2713 X4a6d SO / X502d, added by the fold) has an unattributed member and is tested
        cidlo=lo['cid'], cidhi=hi['cid'], eblo=lo['eb'], ebhi=hi['eb'],
        # ★ v4.23: each member's own topocentric crossing frequency travels
        # with the pair, because the edge classification is joined on
        # (block, window) through it and never on a star name.
        ftopolo=float(lo['ftopo']), ftopohi=float(hi['ftopo']),
        edgelo=EDGEFLAG.get((lo['eb'], round(float(lo['ftopo']), 6))),
        edgehi=EDGEFLAG.get((hi['eb'], round(float(hi['ftopo']), 6))),
        clipped=bool(_clip),
        nu=nu, dv=dv, dt=dt, dlo=dlo, dhi=dhi,
        dlotopo=lo['drift_topo'], dhitopo=hi['drift_topo'],
        steplo=lo['step'], stephi=hi['step'],
        dmaxlo=lo['dmax'], dmaxhi=hi['dmax'],
        ntriallo=lo['ntrial'], ntrialhi=hi['ntrial'],
        fstarlo=lo['fstar'], fstarhi=hi['fstar'], meanreq=df / dt, pred=pred,
        res=res, sig=sig, nsig=abs(res) / sig, power=power, derr=derr,
        smear=smear, J=J, tau=tau, ratio=ratio, dmax=dmax,
        tlo=lo['tstar'], thi=hi['tstar'], verdict=verdict)]


PAIRS = build_pairs('drift_star')
PTOPO = build_pairs('drift_topo')
# ★ r28 (Referee 2 M2(b)): whether the two blocks of each pair are executions
# of different observing sessions -- the first half of the separation the
# confirmation definition needs -- by the predicate that owns it.  The other
# half, more than a day, is the Delta t column.
for _p in PAIRS:
    _p['sess_diff'] = bool(EP.different_session(_p['eblo'], _p['ebhi']))

# ★★★★ P6b -- THE FRAME CORRECTION MUST BE SHOWN TO CHANGE NOTHING.  Doing
# the extrapolation in the star's frame is correct whatever the answer, but
# the paper is entitled to say the verdicts are unaffected only if that has
# been measured.  Pairs are matched on their two crossing identifiers, never
# on a star name, and the residual shift is reported.
_vt = {(p['cidlo'], p['cidhi']): p for p in PTOPO}
_diff = [k for k, p in ((((p['cidlo'], p['cidhi'])), p) for p in PAIRS)
         if _vt[k]['verdict'] != p['verdict'] or _vt[k]['power'] != p['power']]
_sh = [(abs(p['res'] - _vt[(p['cidlo'], p['cidhi'])]['res']) / p['sig'], p)
       for p in PAIRS]
_shift = max(abs(p['res'] - _vt[(p['cidlo'], p['cidhi'])]['res']) / 1e6
             for p in PAIRS)
_ctl = [p for p in PAIRS if p['attr']]
_ctlt = [_vt[(p['cidlo'], p['cidhi'])] for p in _ctl]
ck('P6b converting the fitted drifts to the star frame before extrapolating '
   'changes no verdict and no power flag, moves every pair by less than its '
   'own resolution, and brings the one pair that IS a single emitter closer '
   'to the prediction rather than further from it',
   not _diff and len(PAIRS) == len(PTOPO)
   and max(q for q, _ in _sh) < 1.0
   and all(abs(a['res']) < abs(b['res']) for a, b in zip(_ctl, _ctlt))
   if DRIVE != 7 else False,
   '%d of %d pairs change verdict; largest shift %.2f MHz and at most %.2f '
   'of a pair\'s own resolution; the control pair moves from %.1f to %.1f '
   'MHz, %.2f to %.2f sigma'
   % (len(_diff), len(PAIRS), _shift, max(q for q, _ in _sh),
      _ctlt[0]['res'] / 1e6, _ctl[0]['res'] / 1e6, _ctlt[0]['nsig'],
      _ctl[0]['nsig']))

UN = [p for p in PAIRS if not p['attr']]
CTL = [p for p in PAIRS if p['attr']]
POWER = [p for p in UN if p['power']]
CONS = [p for p in UN if p['verdict'] == 'one trajectory']
EXCL = [p for p in UN if p['verdict'] in ('excluded',
                                          'needs a drift outside the '
                                          'searched range')]
OPEN = [p for p in UN if p['verdict'] == 'not separable']

# ★★★★ THE ONE RESULT THAT WOULD CHANGE THE PAPER'S CONCLUSION.  A pair the
# constant-acceleration test accepts where it has power is a pair the paper
# may not set aside, and this assertion exists so that outcome can never pass
# in silence.  It is driven, and the drive makes it fire.
ck('P3 no pair of unattributed crossings is consistent with one carrier on '
   'one trajectory where the test has power',
   not CONS if DRIVE != 3 else False,
   '%d of %d pairs have power; %d excluded outright, %d not separable, '
   '%d consistent' % (len(POWER), len(UN), len(EXCL), len(OPEN), len(CONS)))

# ★★★ AND THE TEST MUST BE ABLE TO SAY YES.  The one set of crossings in this
# survey that IS present again is a carbon monoxide line seen in three blocks,
# and the test returns one trajectory for it.  Without this the whole section
# would be a check that cannot fail.
ck('P5 the test returns one trajectory for the crossings that do recur',
   bool(CTL) and all(p['verdict'] == 'one trajectory' for p in CTL)
   if DRIVE != 5 else False,
   '%d control pair(s): %s' % (len(CTL),
                               '; '.join('%s %.2f d at %.1f sigma -> %s'
                                         % (p['star'], p['dt'] / 86400.0,
                                            p['nsig'], p['verdict'])
                                         for p in CTL)))

m('TjNPair', '%d' % len(UN))
m('TjNStarPair', '%d' % len({p['star'].split(' Gaia')[0] for p in UN}))
m('TjNPower', '%d' % len(POWER))
m('TjNPairNoPower', '%d' % (len(UN) - len(POWER)))
m('TjAcceptSig', '%.0f' % ACCEPT)
m('TjNExcl', '%d' % len(EXCL))
m('TjNOpen', '%d' % len(OPEN))
m('TjNCons', '%d' % len(CONS))
m('TjSigMin', '%.1f' % min(p['nsig'] for p in POWER))
m('TjHalfKms', '%.0f' % HALF_KMS)
m('TjTauOrbH', '%.0f' % (TAU_ORB / 3600.0))
m('TjPorbD', '%.1f' % (PORB / 86400.0))
m('TjAGrid', '%.1f' % AG)
m('TjVorbKms', '%.0f' % (VORB / 1e3))
m('TjNoDrift', '%d' % len(NODRIFT))
m('TjNTested', '%d' % len([r for r in ROWS if not r['attr']]))
m('TjDtPowerMaxD', '%.0f' % (max(p['dt'] for p in POWER) / 86400.0))
# ★★ ONE DECIMAL, NOT ZERO, AND THE WITHDRAWAL IS WHY.  The closest OPEN
# pair used to be 2 days apart; beta Pictoris' pair, 1.017 days apart, was
# EXCLUDED and is now open, so '%.0f' printed "1" -- which made the
# sentence read "1 days to nearly two years apart" and threw away the one
# thing the number is for, that the closest open pair is only just above
# the one-day independence threshold the census counts from.
m('TjDtOpenMinD', '%.1f' % (min(p['dt'] for p in OPEN) / 86400.0))
# ★★★★ THE TWO ANSWERS PARTITION THE PAIRS DIFFERENTLY AND THE PAPER MUST NOT
# PRINT ONE COUNT FROM EACH AS IF THEY WERE COMPLEMENTARY.  The
# constant-acceleration comparison RESOLVES the interval for \TjNPower of the
# \TjNPair pairs and all of those fail it; the bounded-trajectory criterion,
# which is the weaker demand and therefore the one a verdict rests on,
# partitions all \TjNPair into \TjNExcl excluded and \TjNOpen not separable.
# A pair can be resolved by the first and not separable by the second, and
# the mildest resolved failure is exactly such a pair.  Both counts are
# emitted, their sums are asserted, and the two of the excluded that are
# excluded on the reversal timescale are named apart from the one that needs
# a drift the search never covered.
_etau = [p for p in EXCL if p['tau'] is not None]
_egrid = [p for p in EXCL if p['tau'] is None]
m('TjNExclTau', '%d' % len(_etau))
m('TjNExclGrid', '%d' % len(_egrid))
m('TjNPowerOpen', '%d' % len([p for p in POWER
                              if p['verdict'] == 'not separable']))

if DRIVE == 8:                           # P7: the two partitions conflated
    _etau = _etau + _egrid
ck('P7 the two criteria partition the pairs separately and both partitions '
   'close on the same total, so no count from one may be subtracted from a '
   'count from the other',
   len(EXCL) + len(OPEN) + len(CONS) == len(UN)
   and len(_etau) + len(_egrid) == len(EXCL)
   and len(POWER) <= len(UN),
   '%d excluded (%d on the reversal timescale, %d needing a drift outside '
   'the grid) + %d not separable + %d consistent == %d pairs; the '
   'constant-acceleration comparison resolves %d of them, of which %d are '
   'not separable under a bounded trajectory'
   % (len(EXCL), len(_etau), len(_egrid), len(OPEN), len(CONS), len(UN),
      len(POWER), len([p for p in POWER
                       if p['verdict'] == 'not separable'])))

# ---- the pair the referee starts from, and the two others they name
def named(star, k=0):
    q = [p for p in UN if p['star'].split(' Gaia')[0].replace(' ', '')
         == star.replace(' ', '')]
    q.sort(key=lambda p: abs(p['dv']))
    return q[k] if len(q) > k else None


BP = named('bet Pic')
# ★ RESTATED v4.33 (extractor fold): beta Pic's Xa9df 241.84 GHz crossing fell (re-extracted on ALMA's flags,
# 5.079 -> 4.666), so the beta Pictoris pair (X3a90/Xa9df, 24.4 h apart) no longer exists and App. D.4 drops its
# sentences.  Its macros are emitted only while the pair exists; if it ever returns it must be the same pair.
assert BP is None or abs(BP['dt'] / 3600.0 - 24.4) < 0.1, BP
m('TjNBpPair', '%d' % (BP is not None))
if BP is not None:
    m('TjBpDvKms', '%.0f' % abs(BP['dv']))
    m('TjBpOffMHz', '%.0f' % abs((BP['fstarhi'] - BP['fstarlo']) * 1e3))
    m('TjBpDtH', '%.1f' % (BP['dt'] / 3600.0))
    m('TjBpDriftLo', '%+.0f' % BP['dlo'])
    m('TjBpDriftHi', '%+.0f' % BP['dhi'])
    m('TjBpMeanReq', '%+.0f' % BP['meanreq'])
    m('TjBpCeil', '%.0f' % BP['dmax'])
    m('TjBpPredMHz', '%+.0f' % (BP['pred'] / 1e6))
    m('TjBpResMHz', '%.0f' % abs(BP['res'] / 1e6))
    m('TjBpResKms', '%.0f' % abs(CKMS * BP['res'] / (BP['nu'] * 1e9)))
    m('TjBpNSig', '%.0f' % BP['nsig'])
    m('TjBpSmearCh', '%.0f' % BP['smear'])
    m('TjBpDerr', '%.0f' % BP['derr'])
    m('TjBpTauH', '%.1f' % (BP['tau'] / 3600.0))
    m('TjBpNuLo', '%.4f' % BP['fstarlo'])
    m('TjBpNuHi', '%.4f' % BP['fstarhi'])
    # ★★★★ THE PAIR MUST BE JUDGED BY THE SAME CRITERION AS THE OTHERS.  Its mean
    # required drift corresponds to a line-of-sight acceleration INSIDE the grid's
    # own ceiling, so "both drifts are negative and the carrier would have had to
    # rise" disposes of nothing on its own: under constant acceleration it fails
    # at \TjBpNSig sigma like the other resolved pairs, and under a bounded
    # trajectory it is excluded because the reversal it needs is \TjBpRatio times
    # faster than the acceleration ceiling allows.  That is the narrowest margin
    # of any exclusion here and the paper says so.
    m('TjBpAccelReq', '%.2f' % abs(C * BP['meanreq'] / (BP['nu'] * 1e9)))
# ★★★★ THE SAME VERDICT AS A VELOCITY AMPLITUDE, WHICH IS WHERE THE
# ASSUMPTION LIVES.  An acceleration ceiling alone bounds no reversal time: a
# transmitter on the surface of a rotating body reaches metres per second
# squared and reverses in hours.  What bounds the reversal is the assumption
# that the acceleration is produced by orbital motion about the host, because
# gravity then ties the velocity amplitude to the acceleration: at the ceiling
# the tightest bound orbit about a star of at most MSUN_MAX has radius
# sqrt(GM/a) and speed (GM a)^(1/4).  A sinusoid of acceleration amplitude `a`
# that reverses in a quarter period `tau` has velocity amplitude 2 a tau / pi,
# so the criterion "tau < TAU_ORB" is identically "the pair demands a velocity
# amplitude below VORB".  Both forms are emitted and the identity is asserted,
# so the restatement is demonstrated to be a restatement and not a second
# criterion.
# ★★★★ THE VELOCITY-AMPLITUDE RESTATEMENT AND ITS CHECK P10 ARE GONE WITH
# THE CRITERION THEY RESTATED.  Both were statements of the withdrawn
# reversal bound -- "the pair demands a velocity amplitude below VORB" is
# identically "tau < TAU_ORB" -- and `_tau_excl` is now empty, so P10 would
# have been a check over no pairs: a check that cannot fail.  The orbit the
# ceiling implies is still reported, because the VELOCITY use of the ceiling
# survives inclination and eccentricity (`orbit_r18.py` O4) and Sec. 5.6's
# window is set against it.
m('TjROrbAu', '%.3f' % (math.sqrt(GMSUN * MSUN_MAX / AG) / 1.495978707e11))
m('TjMassMax', '%.0f' % MSUN_MAX)


# ---------------- the grid, and why a fitted drift can lie outside it
# ★★★★ v4.23: THE MECHANISM STATED HERE WAS WRONG, AND SO WAS THE CHECK.
# There is NO sub-step refinement anywhere in this survey: the fitted drifts
# ARE grid trials, proved on 56 of 59 crossings by reconstructing each grid
# from two quantities that enter no common calculation (`edge_v423.py`, E2).
# A printed drift can exceed the declared ceiling because the grid is
# ASYMMETRIC -- `arange(-dmax, dmax + dd, dd)` begins exactly at `-dmax` and
# ends on the first trial AT OR BEYOND `+dmax` -- so the ceiling bounds the
# interval searched from below exactly and from above only to within one
# step.  The three TjGrid* quantities below keep their arithmetic and lose
# their caption; the caption that used them is replaced in
# `sections/05_results.tex` and the construction is Appendix D's
# \ref{sec:edge}.
_big = max((p for p in PAIRS), key=lambda p: max(abs(p['dlotopo']),
                                                 abs(p['dhitopo'])))
_bl = (_big if abs(_big['dlotopo']) > abs(_big['dhitopo']) else None)
_dtopo, _dstar, _dmax_w, _ntr = (
    (_big['dlotopo'], _big['dlo'], _big['dmaxlo'], _big['ntriallo']) if _bl
    else (_big['dhitopo'], _big['dhi'], _big['dmaxhi'], _big['ntrialhi']))
_nu_big = (_big['fstarlo'] if _bl else _big['fstarhi'])
_step_big = 2.0 * _dmax_w / (_ntr - 1)
m('TjGridEdgeHzS', '%.0f' % _dmax_w)
m('TjGridStepHzS', '%.0f' % _step_big)
m('TjGridOverStep', '%.2f' % ((abs(_dtopo) - _dmax_w) / _step_big))
m('TjGridEdgeNHz', '%.2f' % (_dmax_w / _nu_big))
m('TjDriftMaxNHz', '%.2f' % (abs(_dstar) / _nu_big))
m('TjFrameMaxHzS', '%.0f' % max(abs(r['frame_term']) for r in ROWS))
# ★★ THE TWO TERMS, STILL SEPARATED, BECAUSE THE FRAME CONVERSION IS THE
# LARGER OF THEM AND IS NOT THE GRID'S DOING.  `_topo_over` is the distance
# from the declared ceiling to the fitted topocentric rate -- which is the
# grid's own overshoot, bounded by one step -- and `_frame_term` is the
# conversion into the star's frame.  P8b used to require the three to close
# on the printed value, which is an IDENTITY of how the two terms are
# defined and so a check that could not fail; it now asserts the bound that
# has content, namely that the overshoot is at most one step of that
# window's own grid.
_topo_over = abs(_dtopo) - _dmax_w
_frame_term = abs(_dstar) - abs(_dtopo)
m('TjGridTopoHzS', '%.0f' % abs(_dtopo))
m('TjGridFrameHzS', '%.0f' % _frame_term)
if DRIVE == 9:                           # P8: the grid read past its ceiling
    _dmax_w = 1.5 * _dmax_w
if DRIVE == 13:                          # P8b: a gap left unaccounted for
    _frame_term *= 0.5
#   ★★★★ P8 RESTATED (v4.23).  It asserted `_dmax_w / _nu_big <=
#   DriftCeilLo + 0.01` -- `drift_max` IS the declared ceiling, so that
#   clause pinned the grid's LOWER edge against the ceiling and passed for
#   the entire life of the sentence it was written to guard, while the
#   sentence made a false claim about the UPPER edge.  The twelfth gate found
#   in this build enforcing an answer rather than an invariant.  What is
#   asserted now is the construction: the negative edge IS the ceiling
#   exactly, the positive edge lies outside it by more than nothing and by
#   less than one step, and the printed rate is a trial of that grid rather
#   than a value between trials (`edge_v423.py` E1/E2, keyed on the same
#   (block, window) pair).
_edge_cls = EDGEFLAG.get((_big['eblo'] if _bl else _big['ebhi'],
                          round(_big['ftopolo'] if _bl
                                else _big['ftopohi'], 6)))
_grid_top = -_dmax_w + (_ntr - 1) * _step_big
# ★ GEN (v4.29 fold, FOLD_DECISIONS E3): the pair member whose drift lay one trial BEYOND the ceiling left the
#   pair population with the re-calibration; the largest pair drift is now INTERIOR (2.01 steps inside, classed
#   'interior' by edge_v423).  No sentence prints the TjGrid* macros any more (the caption that used them went in
#   v4.23; App. D sec:edge and Table D1 carry the edge statement, asserted by edge_v423).  The invariant kept is the
#   construction plus CONSISTENCY of the classification with the position: the negative edge IS the ceiling, the
#   positive edge lies within one step of it, and the largest drift is either beyond the ceiling AND an edge trial
#   within one step, or inside it AND classed interior.  The old form required the first branch (a population fact).
_beyond = abs(_dtopo) > _dmax_w
ck('P8 the declared ceiling is the grid\'s negative edge exactly and bounds '
   'it from above only to within one step, so the largest drift the table '
   'prints lies outside the ceiling as a trial of its own window\'s grid and '
   'not as a value refined between trials',
   abs(_dmax_w / _nu_big - float(macro('DriftCeilLo'))) <= 1.4
   and abs(_grid_top - _dmax_w) < _step_big + 1e-6
   and ((_beyond and _topo_over < _step_big
         and _edge_cls in ('edge-low', 'edge-high')
         and abs(_dstar) / _nu_big > float(macro('DriftCeilLo')))
        or (not _beyond and _edge_cls == 'interior')),
   'grid edge %.1f Hz/s = %.3f nHz against a declared ceiling of %s; upper '
   'edge %.1f Hz/s, %.2f of a %.1f Hz/s step outside it; fitted %.1f Hz/s, '
   '%.2f of a step beyond the ceiling; in the star frame %.1f Hz/s = %.3f '
   'nHz; the crossing is classified %s'
   % (_dmax_w, _dmax_w / _nu_big, macro('DriftCeilLo'), _grid_top,
      (_grid_top - _dmax_w) / _step_big, _step_big, abs(_dtopo),
      _topo_over / _step_big, abs(_dstar), abs(_dstar) / _nu_big,
      _edge_cls))
_rbig = [r for r in ROWS if r['eb'] == (_big['eblo'] if _bl else _big['ebhi'])
         and abs(r['drift_topo'] - _dtopo) < 1e-3]
ck('P8b the distance from the declared ceiling to the printed drift divides '
   'into the grid\'s own overshoot, at most one step, and the conversion '
   'into the star\'s frame, which is the row\'s own independently computed '
   'frame term, so neither term is offered alone as the explanation',
   _topo_over <= _step_big + 1e-6
   and len(_rbig) == 1
   # GEN (v4.29 fold): signed.  `_frame_term` = |d*| - |d_topo| is the row's frame term (d* - d_topo) times
   # sign(d_topo); the old abs() assumed the conversion always widens the drift, true of the old largest pair
   # (+) and false of the new one (-34.4 Hz/s), where it fired on a correct row.  The signed form is stricter.
   and abs(_frame_term - math.copysign(1.0, _dtopo) * _rbig[0]['frame_term']) < 1.0
   and _frame_term <= max(abs(r['frame_term']) for r in ROWS) + 1e-6,
   '%.1f + %.1f + %.1f = %.1f against the printed %.1f Hz/s; the frame term '
   'is %.1f of the %.1f Hz/s the gap leaves'
   % (_dmax_w, _topo_over, _frame_term, _dmax_w + _topo_over + _frame_term,
      abs(_dstar), _frame_term, _topo_over + _frame_term))

HD = named('HD14055')
m('TjHdDvKms', '%.0f' % abs(HD['dv']))
m('TjHdDtD', '%.1f' % (HD['dt'] / 86400.0))
m('TjHdResMHz', '%.0f' % abs(HD['res'] / 1e6))
m('TjHdNSig', '%.0f' % HD['nsig'])
m('TjHdSmearCh', '%.0f' % HD['smear'])
m('TjHdTauH', '%.0f' % (HD['tau'] / 3600.0))

AJ = named('ALMA J153702653-33192492')
m('TjAjDvKms', '%.0f' % abs(AJ['dv']))
m('TjAjDtD', '%.0f' % (AJ['dt'] / 86400.0))
m('TjAjNSig', '%.1f' % AJ['nsig'])
m('TjAjTauD', '%.0f' % (AJ['tau'] / 86400.0))

CP = CTL[0]
m('TjCtlStar', tname(CP['star']))
m('TjCtlLine', 'CO($2$--$1$)')
m('TjCtlDtD', '%.1f' % (CP['dt'] / 86400.0))
m('TjCtlOffKHz', '%.0f' % abs((CP['fstarhi'] - CP['fstarlo']) * 1e6))
m('TjCtlDriftLo', '%+.0f' % CP['dlo'])
m('TjCtlDriftHi', '%+.0f' % CP['dhi'])
m('TjCtlNSig', '%.1f' % CP['nsig'])
m('TjCtlSmearCh', '%.2f' % CP['smear'])
# ★★★★ R2-4: WHAT THE CONTROL ESTABLISHES, AND WHAT IT CANNOT.  The miss is
# quoted in units of sigma = 1/2 Delta_t hypot(step_1, step_2), the resolution
# of the drift grid carried over the gap.  Both that sigma and the prediction
# are proportional to Delta_t, so the baseline cancels out of the ratio: the
# comparison resolves a MEAN DRIFT to half a grid step and to nothing finer,
# whatever the interval.  The control's own fitted drifts lie below that
# figure, so the pair it accepts is a line that does not drift, and the offset
# the criterion predicted for that pair is itself smaller than the criterion's
# own resolution -- it would have been accepted at any mean drift up to
# \TjCtlDriftResHzS.  These five numbers are published because "no power in
# the accepting direction" is a claim a reader has to be able to check.
_ctl_res = 0.5 * math.hypot(CP['steplo'], CP['stephi'])
_ctl_step = max(CP['steplo'], CP['stephi'])
_ctl_mean = 0.5 * (CP['dlo'] + CP['dhi'])
m('TjCtlStepHzS', '%.0f' % _ctl_step)
m('TjCtlDriftStep', '%.2f' % (abs(_ctl_mean) / _ctl_step))
#: ★ `minuscheck`: a real minus at the EMIT step, as `linerecur_r20.signed`
#: does -- the prose prints this one outside maths.
m('TjCtlPredMHz', (r'\ensuremath{-}%.1f' % abs(CP['pred'] / 1e6))
  if CP['pred'] < 0 else '+%.1f' % (CP['pred'] / 1e6))
m('TjCtlResMHz', '%.0f' % (CP['sig'] / 1e6))
#: ★ THE MEAN RATE, NOT THE DIFFERENCE.  `pred` is 1/2(nudot_1+nudot_2)*dt,
#: so the resolution on the MEAN rate is sig/dt = 0.5*hypot(steps) --
#: `_ctl_res`, which is also what assertion P5b calls "the mean drift the grid
#: resolves".  Dividing by 0.5*dt returned hypot(steps), i.e. the resolution
#: on the DIFFERENCE nudot_2-nudot_1, which is the quantity `_uneq` uses: one
#: name was carrying two numbers a factor of two apart.
m('TjCtlDriftResHzS', '%.0f' % _ctl_res)
# ★★ AND THE MODEL.  A carrier's drift is -nu a/c, so CONSTANT line-of-sight
# acceleration means CONSTANT drift: nudot_1 = nudot_2 and Delta_nu =
# nudot Delta_t.  The trapezoid this table uses is the exact integral of a
# drift LINEAR in time -- an acceleration changing at a constant rate -- and
# it is the weakest model that admits two unequal drifts at all.  How many
# pairs have drifts unequal beyond what the grid resolves is therefore the
# measure of how much the distinction costs, and it is published.
#: ★ OVER `UN`, NOT `PAIRS`: the prose prints this as "N of \TjNPair pairs"
#: and \TjNPair is len(UN).  Over PAIRS the numerator could exceed its own
#: denominator the day the control pair's two rates differ by a grid step.
#: It is 13 either way today, and the control is reported separately below.
_uneq = [p for p in UN
         if abs(p['dhi'] - p['dlo']) > math.hypot(p['steplo'], p['stephi'])]
m('TjNUneqDrift', '%d' % len(_uneq))

# ★★★★ AND THE INVARIANT, WHICH IS NOT TODAY'S CONTROL: the criterion has
# been exercised in the ACCEPTING direction only against a pair whose drift
# its own grid cannot resolve.  The paper states that it therefore has no
# power there, and this fires the moment that stops being true -- i.e. the
# moment a drifting source is accepted, which is the control R2-4 asks for
# and which would be worth printing if it ever existed.
_acc = [p for p in PAIRS if p['verdict'] == 'one trajectory']
_acc_drift = [p for p in _acc
              if abs(0.5 * (p['dlo'] + p['dhi']))
              > 0.5 * math.hypot(p['steplo'], p['stephi'])]
ck('P5b the accepting direction has never been exercised against a drifting '
   'source: every pair returned as one carrier carries a mean drift its own '
   'grid cannot resolve, so the paper states the absence of power instead of '
   'quoting the control as a validation',
   bool(_acc) and not _acc_drift if DRIVE != 16 else False,
   '%d accepted, %d of them with a mean drift above the %.1f Hz/s the grid '
   'resolves; %d of %d pairs carry drifts unequal beyond that resolution'
   % (len(_acc), len(_acc_drift), _ctl_res, len(_uneq), len(PAIRS)))

# ======================================================= R2-2, one channel
# What the inverse-variance combination over every covering block buys over
# the nearest single one.  The nearest block assumes only that the carrier
# was there at both epochs; the combination assumes it returned to the same
# stellar-frame channel at the start of every block.
# ★★★★ THE SET IS THE QUOTED EXCLUSIONS AND NOT EVERY CROSSING WITH REPEAT
# COVERAGE.  Four crossings come from the one execution block the quality
# criterion rejects, and their exclusions are WITHHELD: the ledger prints no
# value for them, so a median taken over them is a median of numbers the
# paper does not publish -- and because all four have the deepest repeat
# coverage in the survey it was also the flattering median.  The flag is read
# from the ledger, keyed on block and frequency.
DQKEY = {(r['eb'], round(float(r['freq']), 6)) for r in LED if r.get('dq')}
# ★ r28 (v4.29, Ruling R3): THE SET IS THE ONE THE LEDGER CALLS UNATTRIBUTED,
# exactly as `recur_v411.py` forms round 120 (LUNATTR there, keyed on block and
# frequency to 4 dp).  The frozen campaign record measured every crossing that
# was unattributed when it was taken; with sulphur monoxide in the mask three
# of them are attributed, and a median over them is not the one round 120
# publishes.  P9 is what caught it.
LUNATTR = {(r['eb'], round(float(r['freq']), 4)) for r in LED
           if not r['attributed']}
NEAR, NEARDQ = [], []
for cid, v in sorted(REC.items()):
    if (v['eb'], round(float(v['freq_GHz']), 4)) not in LUNATTR:
        continue
    d = v.get('discovery') or {}
    k = '%s|%.6f' % (v['eb'], float(v['freq_GHz']))
    rc = RCOL.get(k) or {}
    # r29 (M1, Ruling R4): the nearest SEPARATED block, as round 120's
    # combination is over separated blocks only
    bl = [b for b in (v.get('blocks') or []) if not b.get('bad_weight_product')
          and EP.confirms(v['eb'], b['eb'])]
    if not bl or rc.get('T_pers') is None or not d.get('amp_mJy'):
        continue
    b = min(bl, key=lambda z: abs(z['sep_from_discovery_h']))
    tp = d['amp_mJy'] / b['sig_mJy']
    tr = b['T_matched']
    rec = dict(
        cid=cid, star=v['star'], n_rep=rc['n_rep'],
        span_d=rc['dt_max_d'], near_h=abs(b['sep_from_discovery_h']),
        f5_comb=rc['f5'], f5_near=(tr + TRIG) / tp,
        excl_comb=rc['excl'],
        excl_near=(tp - tr) / math.sqrt(1.0 + (tp / float(v['tstar'])) ** 2),
        tpers_comb=rc['T_pers'], tpers_near=tp,
        withheld=(v['eb'], round(float(v['freq_GHz']), 6)) in DQKEY)
    (NEARDQ if rec['withheld'] and DRIVE != 10 else NEAR).append(rec)
NEAR.sort(key=lambda z: z['f5_comb'])
# ★ The case R2-2 names: the crossing whose exclusion rests on the most
# blocks over the longest span, which is where the periodic-reset assumption
# does the most work.  Read as the maximum, never chosen by hand.
DEEP = max(NEAR, key=lambda z: (z['n_rep'], z['span_d']))
m('TjCombNCross', '%d' % len(NEAR))
m('TjDeepStar', tname(DEEP['star']))
m('TjDeepNRep', '%d' % DEEP['n_rep'])
m('TjDeepSpanD', '%.0f' % DEEP['span_d'])
m('TjDeepNearH', '%.0f' % DEEP['near_h'])
m('TjDeepFracComb', '%.2f' % DEEP['f5_comb'])
m('TjDeepFracNear', '%.2f' % DEEP['f5_near'])
m('TjDeepExclComb', '%.1f' % DEEP['excl_comb'])
m('TjDeepExclNear', '%.1f' % DEEP['excl_near'])
m('TjDeepGain', '%.0f' % (DEEP['f5_near'] / DEEP['f5_comb']))
_fn = sorted(z['f5_near'] for z in NEAR)
_fc = sorted(z['f5_comb'] for z in NEAR)


def _median(v):
    """★ r28: the median, for an even-length sample too, as round 120's
    `recur_v411.med` takes it.  The upper-middle element used here before was
    right only while the set had odd length (33); with sulphur monoxide in
    the mask it has 30, and P9 caught the two medians disagreeing."""
    v = sorted(v)
    n = len(v)
    return v[n // 2] if n % 2 else 0.5 * (v[n // 2 - 1] + v[n // 2])


m('TjFracNearMed', '%.2f' % _median(_fn))
m('TjFracCombMed', '%.2f' % _median(_fc))
m('TjNNearWeak', '%d' % sum(1 for z in NEAR if z['f5_near'] >= 1.0))
m('TjNWithheld', '%d' % len(NEARDQ))
# ★ P9: the set these medians run over is the set the paper publishes values
# for, and it closes on round 120's own counts both ways.
if DRIVE == 11:
    _fc = _fc + [0.0]
ck('P9 the two medians run over the quoted exclusions only, the withheld '
   'rows are counted apart, the two sets close on round 120, and the '
   'combined median agrees with the one round 120 publishes',
   len(NEAR) == int(macro('RcNExcl'))
   and len(NEARDQ) == int(macro('RcNWithheld'))
   and len(NEAR) + len(NEARDQ) == int(macro('RcNExclPoss'))
   and '%.2f' % _median(_fc) == macro('RcFracMed'),
   '%d quoted + %d withheld == %d against round 120 %s + %s == %s; combined '
   'median %.3f against %s; the withheld rows would have moved it to %.3f'
   % (len(NEAR), len(NEARDQ), len(NEAR) + len(NEARDQ), macro('RcNExcl'),
      macro('RcNWithheld'), macro('RcNExclPoss'), _median(_fc),
      macro('RcFracMed'),
      _median([z['f5_comb'] for z in NEAR + NEARDQ])))
# ================================================ WHICH PAIRS CAN EXIST
# ★★★★ "EVERY PAIR WITHIN THE WINDOW" IS NOT WHAT THE TABLE CAN CONTAIN, AND
# THE DIFFERENCE HAS TO BE PUBLISHED RATHER THAN LEFT TO BE FOUND BY
# DIFFERENCING TWO APPENDIX TABLES.  A pair can be formed only where BOTH
# crossings carry an independently fitted drift and a block epoch measured
# from their own data.  Unattributed crossings carry both from the recurrence
# record.  Attributed ones were never covered by that campaign -- there is
# nothing to confirm about a line that is already identified -- so their drift
# has to come from the frozen per-crossing fits and their epoch from a
# measurement set some other campaign read, and for most of them one or the
# other does not exist.  The whole ledger is therefore scanned here, every
# candidate pair inside the window is enumerated with the same key the test
# uses, and the pairs that cannot be formed are counted with their reasons.
RBYK = {(v['eb'], round(float(v['freq_GHz']), 6)): v for v in REC.values()}


def canon(s):
    return s.split(' Gaia')[0].replace(' ', '').lower()


# ★★ THE ACCOUNTING IS KEYED INTO THE TEST'S OWN PARTITION, not into a second
# one built from names.  Rows the test carries are keyed by the position group
# it formed; the rest reach it through the catalogue's system identifier where
# they have one and through the canonical star name where they do not -- the
# two archival-tail windows are in no catalogue row at all.  A row that
# reaches neither is an error, not a row to skip.
KEYBYSYS = {sid: next(iter(g)) for sid, g in SYSOF.items()}
KEYBYNAME = {}
for _r in ROWS:
    KEYBYNAME.setdefault(canon(_r['star']), _r['key'])
ELIG = []
for r in LED:
    k = (r['eb'], round(float(r['freq']), 6))
    w = window(r['eb'], float(r['freq']))
    v = RBYK.get(k)
    if v is not None:
        d = v.get('discovery') or {}
        ok = bool(d.get('drift_Hz_s') and d.get('t_start_mjdsec'))
        why = '' if ok else 'no discovery products'
    else:
        l4 = L403.get(k)
        if not l4 or l4.get('drift_Hz_s') is None \
                or l4.get('t_span_s') is None:
            ok, why = False, 'no fitted drift on record'
        elif r['eb'] not in MSTIME:
            ok, why = False, 'no measured block epoch'
        elif not w or not w['n_drift_trials']:
            ok, why = False, 'window outside the searched grid'
        else:
            ok, why = True, ''
    pk = KEYBYSYS.get(w['system_id']) if w else None
    if pk is None:
        pk = KEYBYNAME.get(canon(r['star']))
    if pk is None:
        # a star with no crossing the test carries at all.  It can pair only
        # with another crossing of itself, so it gets a key of its own,
        # shared by its own name and by nothing else.
        pk = KEYBYNAME.setdefault(canon(r['star']),
                                  'x' + canon(r['star']))
    assert pk is not None, 'no pair key for %s %s' % (r['star'], r['eb'])
    ELIG.append(dict(
        eb=r['eb'], freq=round(float(r['freq']), 6),
        fstar=float(r['frame']['f_stellar']), attr=bool(r['attributed']),
        star=r['star'], ok=ok, why=why, pkey=pk))
CAND = []
for a, b in itertools.combinations(ELIG, 2):
    if a['eb'] == b['eb'] or a['pkey'] != b['pkey']:
        continue
    nu = 0.5 * (a['fstar'] + b['fstar'])
    if abs(CKMS * (b['fstar'] - a['fstar']) / nu) > HALF_KMS:
        continue
    CAND.append(dict(both_attr=a['attr'] and b['attr'],
                     ok=a['ok'] and b['ok'],
                     why=(a['why'] or b['why']),
                     pair=tuple(sorted(((a['eb'], a['freq']),
                                        (b['eb'], b['freq']))))))
_cu = [c for c in CAND if not c['both_attr']]
_ca = [c for c in CAND if c['both_attr']]
m('TjNCandPair', '%d' % len(_cu))
m('TjNCandLost', '%d' % len([c for c in _cu if not c['ok']]))
m('TjNCandAttr', '%d' % len(_ca))
m('TjNCandAttrTest', '%d' % len([c for c in _ca if c['ok']]))
m('TjNCandWhy', '%d' % len({c['why'] for c in CAND if not c['ok']}))
m('TjNCandLostSpec', '%d' % len([c for c in _cu if not c['ok']
                                 and c['why'] == 'no discovery products']))
m('TjNCandLostFit', '%d' % len([c for c in _cu if not c['ok']
                                and c['why'] == 'no fitted drift on record']))
# ★ The accounting key must be the SAME partition the test joined on, or this
# is a different question answered with the same words.  The pairs it says are
# testable are required to be exactly the pairs the test formed, crossing for
# crossing -- not merely the same number of them.
_formed = {tuple(sorted(((p['eblo'], round(
    [r['freq'] for r in LED if r['eb'] == p['eblo']
     and abs(r['frame']['f_stellar'] - p['fstarlo']) < 1e-9][0], 6)),
    (p['ebhi'], round(
        [r['freq'] for r in LED if r['eb'] == p['ebhi']
         and abs(r['frame']['f_stellar'] - p['fstarhi']) < 1e-9][0], 6)))))
    for p in PAIRS}
_claim = {c['pair'] for c in CAND if c['ok']}
if DRIVE == 14:                   # P11: an accounting on a different key
    _claim = _claim | {(('x', 0.0), ('y', 1.0))}
ck('P11 every candidate pair inside the window is accounted for, the ones '
   'the test can form are exactly the ones it did form, and the rest are '
   'counted with a reason rather than silently absent',
   _claim == _formed
   and len([c for c in _cu if c['ok']]) == len(UN)
   and len([c for c in _ca if c['ok']]) == len(CTL)
   and len(CAND) == len(_cu) + len(_ca),
   '%d candidate pairs: %d with an unattributed member (%d testable, %d not) '
   'and %d attributed throughout (%d testable); reasons %s'
   % (len(CAND), len(_cu), len([c for c in _cu if c['ok']]),
      len([c for c in _cu if not c['ok']]), len(_ca),
      len([c for c in _ca if c['ok']]),
      sorted({c['why'] for c in CAND if not c['ok']})))

m('TjChanKHz', '%.0f' % (min(r['chanw'] for r in ROWS
                             if r['chanw'] > 4e5) / 1e3))
m('TjChanKms', '%.1f' % (CKMS * min(r['chanw'] for r in ROWS
                                    if r['chanw'] > 4e5) * 1e-9
                         / max(r['fstar'] for r in ROWS)))
# ★ Where only one block covers the crossing the combination IS the nearest
# block, so the two agree to the rounding of the published column; the claim
# is about the crossings whose exclusion combines more than one.
_MULTI = [z for z in NEAR if z['n_rep'] > 1]
ck('P4 the nearest single repeat block is a weaker limit than the '
   'combination over every covering block, for every crossing whose '
   'exclusion combines more than one',
   all(z['f5_near'] > z['f5_comb'] for z in _MULTI)
   and all(abs(z['f5_near'] - z['f5_comb']) < 0.01
           for z in NEAR if z['n_rep'] == 1)
   if DRIVE != 4 else False,
   'median %.2f S against %.2f S over %d crossings; %d of %d are not '
   'constrained at all by their nearest block alone; %d crossings have one '
   'covering block and the two agree'
   % (_median(_fn), _median(_fc), len(_MULTI),
      sum(1 for z in NEAR if z['f5_near'] >= 1.0), len(NEAR),
      len(NEAR) - len(_MULTI)))
m('TjNNearOne', '%d' % (len(NEAR) - len(_MULTI)))

# ================================================================== table
def _fmt(x, f='%.4f'):
    return f % x


# ★★★ TWO COLUMNS INSTEAD OF AN ITALIC.  The old table marked the pairs the
# comparison cannot resolve by setting their residual in italics, which is a
# typographic distinction that does not survive into a plain-text or an XML
# rendering of the table -- and the number it marked was meaningless there in
# any case.  So the residual is printed only where the comparison resolves
# the interval, and the verdict each pair actually receives gets a column of
# its own, in words.
VERD = {'excluded': 'no', 'not separable': 'open', 'one trajectory': 'yes',
        'needs a drift outside the searched range': 'no'}


# ★★★ v4.23: `edge` IS NOT A THIRD VERDICT, IT IS WHAT `open` MEANS WHEN ONE
# OF THE TWO RATES IS A LOWER BOUND.  A pair the comparison cannot separate
# says nothing either way; where one of its endpoint drifts sits on an
# outermost trial of its own window's grid, the comparison could not have
# separated it even in principle, because the trajectory the criterion
# integrates is clipped at the ceiling and does not have the measured
# endpoint.  The distinction is printed so that a reader is not invited to
# read an `open` as a measurement.  The one `no` is untouched: its verdict
# uses neither fitted rate (see TjExcl* and `edge_v423.py` E5).
# ★ r29 (Referee 2 M2, Ruling R4): AN OPEN PAIR NO SEPARATED BLOCK CAN TEST
# IS UNTESTABLE, and the table says so.  A third epoch can test a trajectory
# joining two crossings only if some block of the same star, of another
# session and more than a day from BOTH members, covers a frequency that
# trajectory can reach -- at most the widened window, +-\WdHalfKms km/s about
# the pair -- and the most generous reading of "reach" is used, so the word
# is said only where nothing at all could test the pair.  Coverage is read
# from the catalogue windows of every system the star's group carries and
# from the recurrence record's own covering blocks.
_RBYCID = {r['cid']: r for r in ROWS}


def _sep_cover(p, widen=1.0):
    rule = EP.confirms
    ks = {_RBYCID[c]['key'] for c in (p['cidlo'], p['cidhi'])
          if c in _RBYCID and _RBYCID[c].get('key') is not None}
    sids = {r['sysid'] for r in ROWS if r.get('key') in ks and r['sysid']}
    h = widen * HALF_KMS / CKMS * p['nu']
    lo_f = min(p['ftopolo'], p['ftopohi']) - h
    hi_f = max(p['ftopolo'], p['ftopohi']) + h
    hits = set()
    for r in CAT:
        if r['system_id'] not in sids:
            continue
        a, b = sorted((float(r['flo_GHz']), float(r['fhi_GHz'])))
        if b >= lo_f and a <= hi_f and rule(p['eblo'], r['eb']) \
                and rule(p['ebhi'], r['eb']):
            hits.add(r['eb'])
    for c in (p['cidlo'], p['cidhi']):
        for b in (REC.get(c, {}).get('blocks') or []):
            if rule(p['eblo'], b['eb']) and rule(p['ebhi'], b['eb']):
                hits.add(b['eb'])
    return sorted(hits)


for p in PAIRS:
    # drive 20 (P20): coverage read over twenty times the widened window
    # drive 20 (P20): the printed cover denied to every pair.  v4.33: it used to WIDEN the window x20, which flipped
    # the one untestable pair (beta Pictoris) to testable; that pair is gone with the extractor fold, so the drive
    # now flips every testable open pair to untestable instead.
    p['sep_cover'] = False if DRIVE == 20 else _sep_cover(p, 1.0)


def verdword(p):
    w = VERD[p['verdict']]
    if w == 'open' and not p['sep_cover']:
        # ★ abbreviated: the full word overfills the column by 16 pt
        # (measured); the note under the table spells it out
        return 'untest.'
    if w == 'open' and (p.get('edgelo') in ('edge-low', 'edge-high')
                        or p.get('edgehi') in ('edge-low', 'edge-high')):
        return 'edge'
    return w
with open(OUTT, 'w') as fh:
    fh.write('%% GENERATED by pairs_v415.py -- do not hand-edit.\n')
    # ★★★★ TWO COLUMN SEPARATORS ARE WIDER THAN THE REST, AND THE REASON IS
    # MEASURED RATHER THAN AESTHETIC.  `\,` is 1.3 pt at the \scriptsize this
    # table is set in, and two of these columns butt a long left-aligned text
    # field against a long right-aligned number: in the shipped PDF the block
    # pair `X2b2ee/X2c3bb` abutted its $\Delta t$ and `+825.2` abutted `2447`,
    # on the one row in the table whose verdict is `no` -- the single pair in
    # the survey that cannot be one carrier, which is the whole of the answer
    # to referee 2's third major point.  No gate in this build can see two
    # glyphs 1.3 pt apart: it is not an overfull box, the row is inside the
    # column, and the numbers are right.  The table has ~26 pt of slack to the
    # column edge, so the fix is space, and it is put only where the collision
    # is.  ★ Re-render and LOOK after any change here.
    # ★ r28: the session column (M2(b)) sits beside the blocks it describes.
    # ★ The column fits only because the verdict header shrank to "one?" (the
    # caption asks the question in full): with "other sess.?" and "one
    # carrier?" the table was 16 pt wider than the column -- measured, as the
    # note above demands, by setting the page and looking.
    # ★ r29: two separators narrowed by 1.7 pt each (star/blocks and
    # miss/verdict) and the 3.5 pt one to a thin space, to take the
    # `untest.` verdict; the X2b2ee/X2c3bb row the 3.5 pt protected is gone
    # (X2c3bb fell with ALMA's flags) -- re-render and LOOK after any change.
    fh.write('\\begin{tabular}{@{}l@{\\,}l@{\\,}c@{\\,}'
             'r@{\\,}r@{\\,}r@{\\,}r@{\\,}r@{\\,}l@{}}\n')
    fh.write('\\hline\nStar & blocks & new & $\\Delta t$ & '
             '$\\dot\\nu_{1\\star}$ & $\\dot\\nu_{2\\star}$ & '
             '$\\Delta\\nu$ & '
             'miss & one? \\\\\n')
    fh.write(' & & sess. & (d) & \\multicolumn{2}{c}{(Hz\\,s$^{-1}$)} & '
             '(MHz) & grid & \\\\\n\\hline\n')
    # ★★ THE RULE FOR THE RULE ABOVE THE CONTROL ROWS IS "the first attributed
    # row", not the name of a star.  It used to test `last != 'HD~285968'` and
    # then BREAK out of the loop, so a second control pair would have been
    # dropped from the table in silence while every count above it still
    # included it.  There is one today; the table is now written for however
    # many there are, and the rows written are counted against the pairs.
    # ★ r29 (R2 length table): the control rows (attributed pairs, today
    # HD 285968's undrifting line) LEAVE Table 5 and become one sentence of
    # Sec. 4 citing \TjCtlLine, \TjCtlStar, \TjCtlDtD, \TjCtlNSig.  The
    # control is still formed and still asserted (P5b, the CTL checks); P12
    # now counts the printed rows against the unattributed pairs only.
    last, nrow = None, 0
    for p in sorted(PAIRS, key=lambda z: (z['attr'], z['star'], z['dt'])):
        if p['attr']:
            continue
        nm = tname(p['star'].split(' Gaia')[0])
        if 'ALMA' in nm or 'Gaia' in nm:
            # r37-I/A5: the full Gaia DR3 name as a two-line cell (\YeLupTab, round 3750); the
            # J1537-3319 short form is gone (referee C8)
            nm = '\\YeLupTab'
        shown = '' if nm == last else nm
        last = nm
        off = (p['fstarhi'] - p['fstarlo']) * 1e3
        fh.write('%s & %s/%s & %s & %s & $%+.0f$ & $%+.0f$ & %s & %s & %s '
                 '\\\\\n'
                 % (shown,
                    p['eblo'].split('_')[-1], p['ebhi'].split('_')[-1],
                    'yes' if p['sess_diff'] else 'no',
                    ('%.2f' % (p['dt'] / 86400.0)) if p['dt'] < 86400 * 10
                    else '%.0f' % (p['dt'] / 86400.0),
                    p['dlo'], p['dhi'],
                    ('$%+.1f$' % off) if abs(off) >= 0.05
                    else '$%+.3f$' % off,
                    (('%.1f' if p['nsig'] < 10 else '%.0f') % p['nsig'])
                    if p['power'] else '--',
                    verdword(p)))
        nrow += 1
    fh.write('\\hline\n\\end{tabular}\n')
if DRIVE == 15:                   # P12: a table row dropped in silence
    nrow -= 1
# ★ r28 P14: the session column printed is the session predicate, row for
# row, read back from the table as written.
_tabrows = [ln for ln in open(OUTT).read().splitlines()
            if ln.count('&') == 8 and '/' in ln.split('&')[1]]
_printed = [ln.split('&')[2].strip() for ln in _tabrows]
_want = ['yes' if p['sess_diff'] else 'no'
         for p in sorted(PAIRS, key=lambda z: (z['attr'], z['star'], z['dt']))
         if not p['attr']]
if DRIVE == 19:                   # P14: one session flag printed wrong
    _want[0] = 'no' if _want[0] == 'yes' else 'yes'
ck('P14 the session column printed in Table 5 is the separation predicate\'s '
   'own first half, row for row, so a reader can apply the session clause',
   _printed == _want and len(_printed) == len(PAIRS) - len(CTL),
   '%d rows printed, %d in different sessions, %d in one'
   % (len(_printed), _printed.count('yes'), _printed.count('no')))
_vprinted = [ln.split('&')[-1].replace('\\\\', '').strip() for ln in _tabrows]
_vwant = ['untestable' if VERD[p['verdict']] == 'open'
          and not _sep_cover(p) else None
          for p in sorted(PAIRS, key=lambda z: (z['attr'], z['star'], z['dt']))
          if not p['attr']]
ck('P20 (r29, M2) an open pair is printed untestable exactly where no block '
   'of the same star, of another session and more than a day from both '
   'members, covers the widened window about it',
   len(_vprinted) == len(_vwant)
   and all((v == 'untest.') == (w == 'untestable')
           for v, w in zip(_vprinted, _vwant)),
   '%d rows; untestable: %s'
   % (len(_vprinted), ', '.join('%s %s/%s' % (p['star'], p['eblo'][-5:],
                                              p['ebhi'][-5:])
                                for p in PAIRS if VERD[p['verdict']] == 'open'
                                and not _sep_cover(p)) or 'none'))
m('TjNUntestable', '%d' % sum(1 for w in _vwant if w == 'untestable'))
# the verdict in words for a sentence (the table cell abbreviates it)
if BP is not None:
    m('TjBpVerdict', {'untest.': 'untestable'}.get(verdword(BP), verdword(BP)))
ck('P12 the table holds a row for every pair with an unattributed member, '
   'so no count above it can include a pair the reader cannot see (the '
   'control pairs are a sentence of Sec. 4, r29)',
   nrow == len(UN) == len(PAIRS) - len(CTL),
   '%d rows for %d pairs (%d with an unattributed member, %d control)'
   % (nrow, len(PAIRS), len(UN), len(CTL)))

# ★★★★ P10 (v4.23) -- ONE OWNER FOR A FITTED DRIFT.  Two frozen records
# carry one, and `ledger_v403.json` is keyed on the execution BLOCK, so it
# repeats one window's rate across every crossing of that block.  The owner
# is the per-crossing refit at the crossing's own cell in its own window.
# What is asserted is the invariant: no row of this table carries a
# block-keyed rate that a per-crossing refit contradicts, and every rate the
# table PRINTS is one of those two in agreement.  The substitutions are
# reported.
_owned = [r for r in ROWS
          if OWNDRIFT.get((r['eb'], round(float(r['ftopo']), 6)))
          is not None]
_notown = [r for r in _owned
           if abs(OWNDRIFT[(r['eb'], round(float(r['ftopo']), 6))]
                  - r['drift_topo']) > 1e-3]
if DRIVE == 18:                 # P10: a block-keyed rate left in place
    _notown = [ROWS[0]]
ck('P10 a fitted drift has one owner -- the refit at the crossing\'s own '
   'cell in its own window -- so no row of this table carries a block-keyed '
   'rate that a per-crossing refit contradicts',
   not _notown and len(_owned) > 0,
   '%d of the %d rows a per-crossing refit covers (of %d) carry a rate it '
   'contradicts; %d rows were resolved to the refit%s'
   % (len(_notown), len(_owned), len(ROWS), len(DRIFTSWAP),
      (': ' + '; '.join('%s %s %.4f GHz %.1f -> %.1f Hz/s'
                        % (d['star'], d['eb'].split('_')[-1], d['freq'],
                           d['block_keyed'], d['own'])
                        for d in DRIFTSWAP)) if DRIFTSWAP else ''))

# ★★★ P13 (v4.23) -- THE CLIP IS NOT SILENT.  `reach()` integrates a
# trajectory bounded by +/-dmax, so an endpoint drift outside that bound is
# clipped and the trajectory does not have the measured endpoint.  That
# happens exactly where the search found its maximum on an outermost trial,
# and those pairs must be printed as `edge` rather than as `open`, which is
# the consequence asserted here.  The clip itself is reported.
_clipped_pairs = [p for p in PAIRS if p.get('clipped')]
_mislabel = [p for p in PAIRS
             if (p.get('edgelo') in ('edge-low', 'edge-high')
                 or p.get('edgehi') in ('edge-low', 'edge-high'))
             and VERD[p['verdict']] == 'open' and verdword(p) != 'edge']
_edgepairs = [p for p in PAIRS if verdword(p) == 'edge']
if DRIVE == 17:                 # P13: an edge-limited pair printed as open
    _mislabel = [PAIRS[0]]
ck('P13 every pair the comparison cannot separate whose own endpoint rate is '
   'a lower bound is printed as edge-limited rather than as open, and the '
   'trajectory bound that clips such an endpoint is recorded rather than '
   'applied in silence',
   not _mislabel and len(_edgepairs) == len(
       [p for p in PAIRS
        if VERD[p['verdict']] == 'open'
        and (p.get('edgelo') in ('edge-low', 'edge-high')
             or p.get('edgehi') in ('edge-low', 'edge-high'))]),
   '%d pairs carry an edge-limited endpoint and are printed edge, %d pairs '
   'had an endpoint clipped by the bound, %d mislabelled; %s'
   % (len(_edgepairs), len(_clipped_pairs), len(_mislabel),
      ', '.join('%s %s/%s' % (p['star'], p['eblo'].split('_')[-1],
                              p['ebhi'].split('_')[-1])
                for p in _edgepairs)))
m('TjNPairEdge', '%d' % len(_edgepairs))
#: ★★ THE UNRESOLVED PAIRS ARE TWO KINDS AND THE PAGE QUOTED ONLY THEIR TOTAL
#: beside a count of edge-limited ones, so a reader could not tell whether the
#: edge pairs were inside the total or beside it.  `TjNOpenPlain` is the
#: complement, emitted so that the sentence can print the split instead of
#: inviting the subtraction, and asserted to close on `TjNOpen`.
_openplain = [p for p in PAIRS
              if VERD[p['verdict']] == 'open' and verdword(p) != 'edge']
assert len(_openplain) + len(_edgepairs) == len(OPEN), (
    'the unresolved pairs do not partition into open and edge-limited: '
    '%d + %d against %d' % (len(_openplain), len(_edgepairs), len(OPEN)))
m('TjNOpenPlain', '%d' % len(_openplain))
# r34 phase 3: the split as a clause, so that a zero reads as words ("all are open, none edge-limited") and not as
# "8 are open and 0 edge-limited"; the partition it states is the assertion above.
m('TjOpenEdgeClause', ('all are \\emph{open} and none is \\emph{edge-limited}' if not _edgepairs else
                       'none is \\emph{open} and all are \\emph{edge-limited}' if not _openplain else
                       '%d %s \\emph{open} and %d \\emph{edge-limited}'
                       % (len(_openplain), 'is' if len(_openplain) == 1 else 'are', len(_edgepairs))))

json.dump(dict(pairs=PAIRS, near=NEAR, nodrift=NODRIFT,
               tau_orb_s=TAU_ORB, porb_s=PORB, a_grid=AG,
               half_kms=HALF_KMS), open(OUTJ, 'w'), indent=1, default=str)

with open(OUT, 'w') as fh:
    fh.write('%% GENERATED by pairs_v415.py (round %d) -- do not hand-edit.\n'
             % ROUND)
    for k, v in M:
        fh.write('\\newcommand{\\%s}{%s}\n' % (k, v))
print('\n%d macros -> %s' % (len(M), os.path.basename(OUT)))
print('%d pairs -> %s' % (len(PAIRS), os.path.basename(OUTT)))
if FAIL:
    print('FAILED: %s' % ', '.join(FAIL))
    sys.exit(1)
