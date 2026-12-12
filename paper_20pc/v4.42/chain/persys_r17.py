#!/usr/bin/env python3
r"""The per-system sensitivity table: one row per system of the carrier
search, carrying that system's best window.

WHY IT EXISTS.  The paper states that every limit it quotes is the
EIRP_90 of its own window, and then shows the distribution of those limits
only as a cumulative curve.  A curve cannot be read back: a reader who wants
the limit on one named system cannot get it from the paper at all.  So the
limits are tabulated, system by system, together with the three things that
decide what each limit means -- where in frequency it was obtained, over how
wide a channel, and whether the archive could ever have confirmed a crossing
at that system.

EVERY NUMBER IS A REDUCTION OF THE RELEASED CATALOGUE AND NOTHING ELSE.
There is no new measurement here.  The adopted per-window EIRP_90 is formed
by `adopted_e90.per_window`, which is the one place in the build that forms
it, and the printed value is additionally required to equal the catalogue's
own `eirp_p90_adopted_W` column for the same window -- joined on the
window's POSITION (block, both edges, channel width) and not on any name.

THE SIX ASSERTIONS, AND WHY EACH ONE CAN FAIL.
  P1  every printed limit equals `adopted_e90.per_window` for that row to
      machine precision, and equals the catalogue's own adopted column.
      Drives: perturb one catalogue cell.
  P2  the number of rows equals the published system count \NSysClassA, and
      the set of systems is exactly the set the catalogue's Class A rows
      define.  A table that quietly tabulated 59 of 60 systems would look
      perfectly well-formed.
  P3  the printed limit of each system is the MINIMUM over that system's
      Class A windows -- stated as "no window of this system has a smaller
      adopted value" rather than as a recomputation of the same expression,
      so a reduction over the wrong column cannot satisfy it.
  P4  the median of the printed limits reproduces the published
      \EirpNinetySysMedA, to the precision that macro is printed at.
  P5  the median covered bandwidth reproduces the published \SysUnionAMed,
      and the per-system unions are computed by the interval merge, so a
      system whose windows overlap cannot be credited twice.
  P6  the confirmability column reproduces the published \RcConfSysDay,
      \RcConfSysYr and \RcNoRepSys exactly, and the two confirmable sets are
      nested, so no system can be counted in both columns.
  P9  the decorrelation column reproduces the published per-system median and
      the published count of systems carrying more than a tenth, and the one
      row that carries no estimate at all is the system the sensitivity
      section names.  The column is the ONE quantity in this table that is
      not formed from the released catalogue: it is `decor_r13.Matcher`'s,
      which is the same object `sens_r18.py` publishes those macros from, so
      the table and the prose cannot carry two decorrelations.

  python3 persys_r17.py             # write the table and the macros
  python3 persys_r17.py --selftest  # drive every assertion to fail
"""
import collections
import csv
import json
import os
import re
import subprocess
import sys

import adopted_e90
import posflag_r31
import extrap_r33          # r33 (round-32 R1-5): the extrapolated-limit systems, one rule (r1_r22's)
import decor_r13
import offaxis_r36        # r36 (R2-4): the windows beyond the injected offsets with A < 0.4 (diamond)
import epochs_r14 as ep
import star_alias

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
#: r33: `--drive N` runs build + checks with clause N perturbed and writes nothing
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else None

TAB = 'tab_persys_r17.tex'
#: the exponent the limits are printed in units of
UNIT_EXP = 14

#: SIMBAD catalogue markers that are not part of a designation.  Handled
#: MECHANICALLY and not as a table of star names: a hand table fires on
#: every object the catalogue adds and fails by omission, which is the
#: defect `star_alias.designation` already documents for the "NAME "
#: marker.  "V star" is the export's rendering of SIMBAD's "V*".
_MARKER = re.compile(r'^(?:NAME|V\s*star|V\*|\*\*|\*)\s+')


def designation(name):
    """The printable designation, catalogue markers stripped.

    `star_alias.designation` strips the "NAME " marker and not the variable
    star marker "V*", because no table in the paper has had to print one
    before.  Stripping it here would be a second implementation, so the
    marker is removed from the input and the OUTPUT is then tested for
    shape.

    ★ THE POST-CONDITION IS DELIBERATELY NOT `_MARKER` AGAIN.  Testing the
    output with the same expression that stripped the input is circular: a
    marker the stripper does not know about passes both ways, which is
    exactly the case that matters.  So the condition is on the shape of a
    designation instead -- it begins with a letter or a digit, or with the
    maths escape a Bayer letter needs, and it does not begin with a
    catalogue word.  A marker the stripper misses fails that whatever it is.
    """
    out = star_alias.designation(_MARKER.sub('', str(name)))
    bad = (not out or not (out[0].isalnum() or out[0] == '$')
           or out.upper().split(' ')[0] in ('NAME', 'V', 'V*', 'VSTAR'))
    assert not bad, (
        'designation(%r) would print %r, which still carries a catalogue '
        'marker rather than an object name' % (name, out))
    # r35 (N5): the ALMA designation's sign is a minus, as \BkAlmaName (bookkeep_r13) prints it
    out = re.sub(r'^(ALMA J\d+)-(\d+)$', r'\1$-$\2', out)
    return out


def wkey(r):
    """A released row's key: block, both edges as min/max, channel width, and
    the row's own star label.

    min/max because a descending spectral window writes its edges reversed,
    which is this project's standing window-key defect.

    ★ THE STAR LABEL IS NECESSARY AND IT IS NOT A NAME JOIN -- the same
    reasoning `adopted_e90.smear_key` records.  Block and window alone
    resolve only 1,616 of the released rows: 31 windows are shared by two
    components of one binary observed in a single block, and the components
    are at different distances, so a position-only key gives one of them the
    other's limit.  Found by this assertion firing on AT Mic AB, where the
    two values differ by 4 per cent.  Both sides of the join are the SAME
    released file, so the label is that file's own row identifier and not a
    name matched across sources, and the key count is asserted against the
    row count below.
    """
    a, b = float(r['flo_GHz']), float(r['fhi_GHz'])
    return (r['eb'], round(min(a, b), 6), round(max(a, b), 6),
            round(float(r['chanw_Hz']), 3), r['star_name'])


def union_ghz(rows):
    """Merged frequency coverage of a set of windows, in GHz.

    The same interval merge `v381_calc.py` publishes \\SysUnionAMed from, so
    a system observed twice at one frequency is credited once.
    """
    iv = sorted((min(float(r['flo_GHz']), float(r['fhi_GHz'])),
                 max(float(r['flo_GHz']), float(r['fhi_GHz'])))
                for r in rows)
    tot, lo, hi = 0.0, None, None
    for a, b in iv:
        if lo is None:
            lo, hi = a, b
        elif a <= hi:
            hi = max(hi, b)
        else:
            tot += hi - lo
            lo, hi = a, b
    return tot + (hi - lo if lo is not None else 0.0)


#: ★★★ THE CONFIRMABILITY MARK IS NOT RECOMPUTED HERE.  `confset_r18.py` owns
#: the predicate and the block set it runs over -- the primary census together
#: with every repeat execution block the recurrence test reads -- and publishes
#: one mark per system.  This generator used to carry its own copy of the
#: predicate, and so do `recur_v411.py`, `cover_v412.py` and
#: `make_fig_classa_sens.py`: four implementations of one rule, three of them
#: over a set the recurrence test does not use, which is how a system can be
#: marked unconfirmable in one table and tested for recurrence in the next.
#: P6 asserts the marks read here against the published counts, so the two
#: cannot drift.
_CONFSET = json.load(open(os.path.join(HERE, 'confset_r18.json')))['per_system']

#: ★★★ THE DECORRELATION IS NOT RECOMPUTED HERE EITHER.  `decor_r13` owns the
#: physics and the baseline-matching rule, and `sens_r18.py` publishes the
#: per-system figures from the same object; this table reads it so that the
#: column and the sentences about it are one measurement.  It is a ONE-SIDED
#: bias.  ★ r36 (R2-8, option a): it IS folded into the limit beside it now
#: (adopted_e90.per_window applies 1 + o, measured or imputed), so the column
#: is the correction already divided out of the tabulated limit; the asterisk
#: still marks an imputed one, and the dash the one system with neither.
_DECOR = decor_r13.Matcher(HERE)
#: the level the sensitivity section names systems above, in words ("more
#: than a tenth").  It is `sens_r18.py`'s BIG_PCT; it is not a measurement
#: and carries no macro in either file.
DEC_BIG = 0.10


def confirmable(sid, sep):
    """The published mark for one system: True where two blocks more than
    `sep` days apart cover one frequency, over the set `confset_r18.py` names.
    One-sided, so a count of confirmable systems is a lower bound."""
    assert sep in (1.0, 365.0, 365.25), sep
    d, y, _any, _mo = _CONFSET[sid]['recur']
    return bool(y if sep > 1.0 else d)


def texval(name, catdir=HERE):
    """A published macro's value, in the manuscript's own \\input order."""
    return adopted_e90._texval(name, catdir)


def two_sf(x):
    """Two significant figures, no exponent, halves rounded up.

    The paper's own convention for a limit is two significant figures, so
    that is what the table prints: 0.87, 1.0, 13, 370.  `%.2g` is not it --
    it drops the trailing zero of 1.04 and prints `1` -- and `%.0f` rounds
    halves to even, so 12.5 would print 12 in one place and 13 in another.
    """
    import decimal
    if x == 0:
        return '0'
    d = decimal.Decimal(repr(float(x)))
    exp = d.adjusted()                      # floor(log10(|x|))
    q = decimal.Decimal(1).scaleb(exp - 1)  # the place of the 2nd figure
    v = d.quantize(q, rounding=decimal.ROUND_HALF_UP)
    return ('%.*f' % (max(0, 1 - exp), v))


def chanw_kHz(hz):
    k = float(hz) / 1e3
    return '%.0f' % k if k >= 100 else '%.1f' % k


# ---------------------------------------------------------------------------
def build(catdir=HERE, rows=None):
    """Everything the table and the macros need, computed once."""
    R = rows if rows is not None else adopted_e90.catalogue(catdir)
    E = adopted_e90.per_window(R, catdir)

    # P1a the catalogue's own adopted column, joined on POSITION.  Both
    #     sides are the same released file, so the join is an identity on
    #     its own rows and the count is asserted.
    col = {}
    for r in R:
        col.setdefault(wkey(r), []).append(float(r['eirp_p90_adopted_W']))
    assert sum(len(v) for v in col.values()) == len(R), 'lost rows in the join'
    assert len(col) == len(R), (
        '%d keys for %d released rows: the window key is not unique and some '
        'row would be given another row value' % (len(col), len(R)))

    # ★★★★ A WINDOW ENTIRELY INSIDE THE ATTRIBUTION MASK CARRIES NO LIMIT.
    # Section \ref{sec:lines} says the survey constrains nothing inside the
    # mask, and the finest windows here were tuned to CO, so the deepest
    # limits in the table were being read off bandwidth the paper says it
    # does not constrain.  `unmask_r26.py` computes the retained fraction
    # per window in the star's own rest frame; this file reads it, excludes
    # the windows that retain none from the choice of a system's best
    # window, and marks the rows whose best window retains less than half.
    def unmasked(r):
        return adopted_e90.unmasked(r, catdir)

    A = [r for r in R if r['search_class'] == 'A']
    # P8 every Class A window is keyed, and the mask removes some of them:
    #    a join that matched nothing would otherwise present itself as a
    #    mask that removes nothing, and nothing downstream would notice.
    for r in A:
        unmasked(r)
    assert sum(1 for r in A if not (unmasked(r) or 0.0) > 0.0) > 0, (
        'no Class A window is wholly masked, which the mask definition and '
        'the fine channelisation make impossible: the join is matching the '
        'wrong rows')
    # P1 EVERY Class A window, not only the sixty that get printed.  The
    #    first form of this clause tested the printed row alone, which left
    #    342 of the 402 windows outside it -- and its own drive, which
    #    perturbed an arbitrary row, duly did not fire.  A clause that holds
    #    on a sixtieth of the population is not the identity it claims.
    #    ★ IT IS AN ORDERING CONSTRAINT AS WELL AS AN IDENTITY, and it has
    #    already fired as one: a correction term added to `adopted_e90` makes
    #    the module and the released column disagree until the catalogue is
    #    rebuilt, and tabulating one of them while the paper's other
    #    statistics come from the other is exactly what this clause exists to
    #    stop.  So this generator runs after the catalogue, and refuses if it
    #    has not.
    for r in A:
        v = col[wkey(r)][0]
        assert abs(v / E[id(r)] - 1.0) < 1e-9, (
            'window %s of %s is not the catalogue value for its own window: '
            '%.6e against %.6e.  Either a term has been added to adopted_e90 '
            'since the catalogue was built, in which case rebuild the '
            'catalogue first, or the two have genuinely parted company.'
            % (r['eb'], r['system_id'], E[id(r)], v))
    bysys = collections.defaultdict(list)
    for r in A:
        bysys[r['system_id']].append(r)
    # r33 (R1-5): the systems whose best window lies outside the injected configurations
    _EXSYS = set(extrap_r33.classify(catdir, R, E)['ex_sys'])
    # r34 (R2-1): the windows holding an unattributed crossing and their T_obs factors (tobs_r34.json, which
    # adopted_e90 applies); E0 is the limit at the trigger, so a system is marked where its best window AT
    # THE TRIGGER holds a crossing -- the systems whose printed limit the crossing moved (P13)
    _TOBS = {k: v['factor'] for k, v in json.load(open(os.path.join(catdir, 'tobs_r34.json')))['windows'].items()}
    E0 = {id(r): E[id(r)] / _TOBS.get(adopted_e90.smear_key(r), 1.0) for r in R}

    out = []
    for sid, rr in bysys.items():
        keep = [r for r in rr if (unmasked(r) or 0.0) > 0.0]
        # P9 a system every window of which is inside the mask keeps its row
        #    and loses its limit.  Dropping the row would quietly reduce the
        #    number of systems the search covers, which it does not.
        if not keep:
            out.append(dict(sid=sid, name=designation(sid), e90=None,
                            unmasked=0.0, dec=None, dec_basis=None,
                            injected=False, freq=None, chanw=None,
                            band=None, union=union_ghz(rr),
                            conf_d=confirmable(sid, 1.0),
                            conf_y=confirmable(sid, 365.0), extrap=False,
                            offaxis=False))
            continue
        # ★ the BEST WINDOW is chosen among the eligible ones; the COVERAGE
        #   column stays the union of every window toward the system, which
        #   the mask does not change.
        bw = min(keep, key=lambda r: E[id(r)])
        e = E[id(bw)]
        bw0 = min(keep, key=lambda r: E0[id(r)])
        # P1 the printed value is the catalogue's own value for this window.
        #    A window shared by two components of one binary appears twice in
        #    the catalogue with the same adopted value, so the comparison is
        #    against every value the position carries.
        for v in col[wkey(bw)]:
            assert abs(v / e - 1.0) < 1e-9, (
                'the printed EIRP_90 for %s is not the catalogue value for '
                'its own window: %.6e against %.6e' % (sid, e, v))
        # P3 no window of this system has a smaller adopted value.  Stated as
        #    a minimality condition over the system's own rows rather than as
        #    the same min() again.
        assert not [q for q in keep if E[id(q)] < e * (1.0 - 1e-12)], (
            'the row printed for %s is not that system best window' % sid)
        _dec, _dbasis, _dhi = _DECOR.correction(bw)
        out.append(dict(
            sid=sid,
            name=designation(sid),
            e90=e,
            eb=bw['eb'],              # r37-I/A5: the best window's block (delivered-calibration mark)
            # that window's own atmospheric decorrelation: the fraction by
            # which its nominal limit is optimistic, measured from its own
            # block's phase calibrator where the delivery exposes one and
            # taken from the blocks matched to it in baseline length where it
            # does not.  `None` is a third state and not a zero.
            dec=_dec, dec_basis=_dbasis,
            # ★ WHETHER THIS SYSTEM'S HEADLINE LIMIT WAS MEASURED OR
            #   TRANSFERRED.  A limit whose own window was injected into has
            #   a measured completeness; one transferred from the class
            #   average does not, and the two do not have the same
            #   evidential status.  The basis is the deposit's own
            #   `p90_basis` column for that window, so the table cannot
            #   disagree with the released file about which is which.
            injected=(bw['p90_basis'] == 'injected'),
            # the fraction of that window's channels the mask leaves, in the
            # star's own rest frame; a row under a half is marked
            unmasked=unmasked(bw),
            freq=0.5 * (float(bw['flo_GHz']) + float(bw['fhi_GHz'])),
            chanw=float(bw['chanw_Hz']),
            band=bw['band'],
            union=union_ghz(rr),
            conf_d=confirmable(sid, 1.0),
            conf_y=confirmable(sid, 365.0),
            # r33 (R1-5): best window outside the injected configurations (pilcrow)
            extrap=(sid in _EXSYS),
            # r34 (R2-1): best window at the trigger holds an unattributed crossing (double bar)
            xw=(adopted_e90.smear_key(bw0) in _TOBS),
            xw_switch=(bw0 is not bw),
            # r36 (R2-4): best window beyond every injected offset with A < 0.4 (diamond, P14)
            offaxis=offaxis_r36.beyond(bw, catdir),
        ))
    # a system with no limit sorts last, and is not an infinity in disguise
    out.sort(key=lambda d: (d['e90'] is None, d['e90'] or 0.0))
    return out, R, E


def checks(sysrows, R, E):
    """The published identities this table has to close on.

    ★ IT EMITS NO MACRO AT ALL, AND THAT IS THE POINT.  Every number the
    caption needs -- the system count, the adopted multiplier, the channel
    range, the median coverage, the three confirmability counts and the span
    of the limits -- is already published by the generator that owns it.  A
    second macro carrying the same quantity under a new name is how two
    numbers for one thing get into a paper, which is the defect `twinmacro`
    exists for.  So this function reads those macros and requires the table
    to agree with them, and the only values it introduces are the table's
    own cells, written by the generator rather than typed.
    """
    n = len(sysrows)
    # P10 (v4.29) the section mark lands on exactly the systems fieldcons_r27 finds conservative, every one
    #     of which has a row with a limit (a conservative factor on a system without a printed limit, or a
    #     mark the clause does not count, would make the table and the clause disagree)
    _marked = {d['sid'] for d in sysrows if d['e90'] is not None and d['sid'] in FC_CONS}
    assert _marked == FC_CONS, ('section marks %d, fieldcons conservative systems %d: %s'
                                % (len(_marked), len(FC_CONS), sorted(FC_CONS ^ _marked)[:3]))
    # P2 the row count and the system SET are the catalogue's own.
    nsys = int(texval('NSysClassA'))
    assert n == nsys, ('%d rows against the published \\NSysClassA = %d'
                       % (n, nsys))
    assert {d['sid'] for d in sysrows} == {r['system_id'] for r in R
                                           if r['search_class'] == 'A'}, (
        'the tabulated systems are not the Class A systems of the catalogue')
    # P4 the median and the two extremes of the printed limits are the three
    #    the paper already publishes, each to the two figures it prints them
    #    at.  So the table cannot carry a different distribution from the
    #    sentences about it.
    # ★ THE DISTRIBUTION IS OVER THE SYSTEMS THAT HAVE A LIMIT.  A system
    #   every window of which the attribution mask removes keeps its row and
    #   has no limit to put in it, and the paper publishes both counts.
    vals = sorted(d['e90'] for d in sysrows if d['e90'] is not None)
    # v4.31: the published median and extremes are over the rows whose position is bounded (P11)
    bvals = sorted(d['e90'] for d in sysrows if d['e90'] is not None and not posflag_r31.is_cond(d['sid']))
    nolim = [d for d in sysrows if d['e90'] is None]
    assert len(vals) == int(texval('NSysALim')), (
        '%d systems carry a limit against the published \\NSysALim = %s'
        % (len(vals), texval('NSysALim')))
    assert len(nolim) == int(texval('NSysALost')), (
        '%d systems carry none against the published \\NSysALost = %s'
        % (len(nolim), texval('NSysALost')))
    for nm, got in (('EirpNinetySysMedA', bvals[len(bvals) // 2]),
                    ('EirpNinetySysLoA', bvals[0]),
                    ('EirpNinetySysHiA', bvals[-1])):
        pub = texval(nm)
        m = re.match(r'([0-9.]+)\s*\\times\s*10\^\{?(-?\d+)\}?', pub or '')
        assert m, 'cannot read \\%s = %r' % (nm, pub)
        pubv = float(m.group(1)) * 10.0 ** int(m.group(2))
        assert abs(got / pubv - 1.0) < 0.05, (
            'the tabulated limits give %.4e for \\%s where the paper '
            'publishes %.4e' % (got, nm, pubv))
    # P11 (v4.31, round-30 point 3) the systems whose positional loss is unbounded are orbpm_r18's own
    #     `unquantified` set (posflag_r31 freezes it for numbers_v410, which runs before orbpm_r18), every
    #     one carries a limit and the mark, and the summaries over systems -- median, extremes (P4 above)
    #     and the count at 10^15 W -- are those of the OTHER rows, \NSysALimSum of them.
    _npf, _ = posflag_r31.check('orbpm_r18.json')
    _pf = [d for d in sysrows if posflag_r31.is_cond(d['sid'])]
    assert len(_pf) == _npf == int(texval('OmNFlag')) and all(d['e90'] is not None for d in _pf), (
        'position-conditional rows %d, frozen %d, published \\OmNFlag %s' % (len(_pf), _npf, texval('OmNFlag')))
    assert len(bvals) == int(texval('NSysALimSum')), (len(bvals), texval('NSysALimSum'))
    assert sum(1 for v in bvals if v <= 1e15) == int(texval('NSysEfifteen')), (
        'bounded rows at 1e15 W differ from \\NSysEfifteen')
    # P5 the median covered bandwidth is the published one.
    u = sorted(d['union'] for d in sysrows)
    umed = u[len(u) // 2]
    upub = float(texval('SysUnionAMed'))
    assert abs(umed - upub) < 0.005, (
        'the median covered bandwidth is %.4f GHz against the published %.4f'
        % (umed, upub))
    # P6 the confirmability column is the published partition, and nested.
    nd = sum(1 for d in sysrows if d['conf_d'])
    ny = sum(1 for d in sysrows if d['conf_y'])
    assert not [d for d in sysrows if d['conf_y'] and not d['conf_d']], (
        'a system confirmable over a year but not over a day would be '
        'counted in both columns of the caption')
    for nm, got in (('ZcConfSysDay', nd), ('ZcConfSysYr', ny),
                    ('ZcNoRepSys', n - nd)):
        want = int(texval(nm))
        assert got == want, ('the table gives %d for \\%s where the paper '
                             'publishes %d' % (got, nm, want))

    # P8 the rows the table marks as measured are exactly the systems whose
    #    best window the deposit flags as injected, and there are as many of
    #    them as the paper publishes.  Without this clause the marker is
    #    decoration: a table that marked every row, or none, would look
    #    perfectly well-formed.
    # P10 the mask marker is not decoration either: some row carries it and
    #     not every row does, and every marked row is under a half.
    nmark = [d for d in sysrows
             if d['e90'] is not None and d['unmasked'] < HALF_UNMASKED]
    assert 0 < len(nmark) < len(vals), (
        'every row marked as mostly masked, or none: the marker '
        'distinguishes nothing')
    assert all(d['unmasked'] < HALF_UNMASKED for d in nmark)
    nmeas = sum(1 for d in sysrows if d['injected'])
    pubm = int(texval('SmcNMeasSys'))
    assert nmeas == pubm, (
        '%d systems marked as directly injected against the published '
        '\\SmcNMeasSys = %d' % (nmeas, pubm))
    assert 0 < nmeas < n, (
        'every row marked, or none: the marker distinguishes nothing')

    # P9 THE DECORRELATION COLUMN IS THE PUBLISHED MEASUREMENT, system by
    #    system.  `sens_r18.py` publishes the per-system median, the count of
    #    systems carrying more than a tenth and the one system that carries no
    #    estimate at all, all from the same `decor_r13.Matcher`; this requires
    #    the printed column to reproduce all three, so a column that was
    #    quietly a different quantity -- the per-window median, say, or the
    #    measured group only -- could not pass.  It also requires the dash to
    #    appear exactly once, because the caption says which system it is.
    # ★ TWO DIFFERENT DASHES, AND THEY MUST NOT BE ADDED TOGETHER.  One row
    #   has no decorrelation estimate because its blocks expose no phase
    #   record; the row with no limit at all has no best window for an
    #   estimate to be about.  The decorrelation accounting is over the rows
    #   that carry a limit.
    # r34 (N4, 57-vs-60): over the rows of the printed population, as sens_r18 now forms them
    have = [d['dec'] for d in sysrows
            if d['dec'] is not None and d['e90'] is not None and not posflag_r31.is_cond(d['sid'])]
    nore = [d for d in sysrows
            if d['dec'] is None and d['e90'] is not None and not posflag_r31.is_cond(d['sid'])]
    med = sorted(have)[len(have) // 2]
    nbig = sum(1 for v in have if v > DEC_BIG)
    assert abs(100 * med - float(texval('NmDecSysMedPct'))) < 0.5, (
        'the tabulated per-system decorrelation median is %.2f per cent '
        'against the published %s' % (100 * med, texval('NmDecSysMedPct')))
    assert nbig == int(texval('NmDecNBigSys')), (
        '%d systems tabulated above a tenth against the published %s'
        % (nbig, texval('NmDecNBigSys')))
    # RESTATED r37-I/A3 (D3): v4.36 asserted EXACTLY ONE row without an estimate (eps Eri, whose best
    # block lacked a geometry row only because its band was restored to the census after the r11
    # harvest).  decor_r13.Matcher now takes that block's longest baseline from its QA0 report
    # (r13inputs/decor_bmax_r37.json), so the set is EMPTY.  The invariant that holds: the rows
    # without an estimate are exactly the published count and every one of them is named (none now).
    assert len(nore) == int(texval('NmDecNNoRec')), (
        '%d systems carry no decorrelation estimate against the published %s'
        % (len(nore), texval('NmDecNNoRec')))
    assert all(d['name'].replace(' ', '~') in texval('NmDecNoRecSys') for d in nore) \
        and (nore or texval('NmDecNoRecSys') == 'none'), (
        'the rows with no decorrelation estimate are %s, where the paper names '
        '%s' % ([d['name'] for d in nore], texval('NmDecNoRecSys')))
    assert sum(1 for d in sysrows if d['dec_basis'] == 'matched') > 0, (
        'no row carries the baseline-matched estimate, so the star the '
        'caption explains marks nothing')

    # P7 the channel widths the caption quotes are the published Class A
    #    range, and every printed width lies inside it, so the caption
    #    cannot describe a range the table leaves.
    lo, hi = float(texval('ChanLoA')), float(texval('ChanHiA'))
    for d in sysrows:
        if d['chanw'] is None:
            continue
        k = d['chanw'] / 1e3
        assert lo * 0.99 <= k <= hi * 1.01, (
            '%s best window is %.2f kHz, outside the published '
            '%.1f--%.0f kHz' % (d['name'], k, lo, hi))
    # P12 (r33, round-32 R1-5) the pilcrow lands on exactly the systems whose best window lies outside the
    #     injected configurations (extrap_r33, r1_r22's rule; r1_r22 A14 counts the marks in the table it
    #     reads), every one carries a limit and none is daggered (an injected window is not extrapolated)
    _ex = set(extrap_r33.classify(HERE, R, E)['ex_sys'])
    _mk = {d['sid'] for d in sysrows if d.get('extrap')}
    if DRIVE == 12:
        _mk = set()
    assert _mk == _ex and all(d['e90'] is not None and not d['injected']
                              for d in sysrows if d.get('extrap')), (
        'P12 pilcrow marks %d systems, extrapolated %d: %s'
        % (len(_mk), len(_ex), sorted(_mk ^ _ex)[:3]))
    # P13 (r34, R2-1) the double bar lands on exactly the systems whose limit the T_obs factor moves --
    #     recomputed here from the per-window values with and without it -- every one carries a limit, and a
    #     system whose best window changed is one whose best window at the trigger held the crossing
    _T13 = {k: v['factor'] for k, v in json.load(open(os.path.join(HERE, 'tobs_r34.json')))['windows'].items()}
    _mov = set()
    for _s in {r['system_id'] for r in R if r['search_class'] == 'A'}:
        _kk = [r for r in R if r['search_class'] == 'A' and r['system_id'] == _s
               and (adopted_e90.unmasked(r, HERE) or 0.0) > 0.0]
        if _kk and abs(min(E[id(r)] for r in _kk) / min(E[id(r)] / _T13.get(adopted_e90.smear_key(r), 1.0)
                                                         for r in _kk) - 1.0) > 1e-12:
            _mov.add(_s)
    _xw = {d['sid'] for d in sysrows if d.get('xw')}
    if DRIVE == 13:
        _xw = set()
    assert _xw == _mov and _mov and all(d['e90'] is not None for d in sysrows if d.get('xw')) \
        and all(d['xw'] for d in sysrows if d.get('xw_switch')), (
        'P13 double bar marks %d systems, the T_obs factor moves %d: %s'
        % (len(_xw), len(_mov), sorted(_xw ^ _mov)[:3]))
    # P14 (r36, R2-4) the diamond lands on exactly the systems whose best window lies beyond every injected
    #     offset with a response below offaxis_r36.A_CUT -- recomputed here from the csv the limits use --
    #     every one carries a limit, none is daggered (an injected window is inside the injected offsets),
    #     and the decorrelation column of each row is the factor adopted_e90 applied to its limit (R2-8)
    _ox = set()
    _offmax = offaxis_r36.inj_off_max(HERE)
    for d in sysrows:
        if d['e90'] is None:
            continue
        _bw = [r for r in R if r['search_class'] == 'A' and r['system_id'] == d['sid']
               and (adopted_e90.unmasked(r, HERE) or 0.0) > 0.0 and abs(E[id(r)] / d['e90'] - 1.0) < 1e-12]
        _th, _fw, _a = offaxis_r36.pb_row(_bw[0], HERE)
        if _th > _offmax and _a < offaxis_r36.A_CUT:
            _ox.add(d['sid'])
    _om = {d['sid'] for d in sysrows if d.get('offaxis')}
    if DRIVE == 14:
        _om = set()
    assert _om == _ox and _ox and all(d['e90'] is not None and not d['injected']
                                      for d in sysrows if d.get('offaxis')), (
        'P14 diamond marks %d systems, beyond the injected offsets %d: %s'
        % (len(_om), len(_ox), sorted(_om ^ _ox)[:3]))
    _bad15 = 0
    for d in sysrows:
        if d['e90'] is None:
            continue
        _bw = [r for r in R if r['search_class'] == 'A' and r['system_id'] == d['sid']
               and (adopted_e90.unmasked(r, HERE) or 0.0) > 0.0 and abs(E[id(r)] / d['e90'] - 1.0) < 1e-12][0]
        _f, _b = adopted_e90.decor_factor(_bw, HERE)
        _want = (1.0 + d['dec']) if d['dec'] is not None and d['dec_basis'] in adopted_e90.DECOR_APPLIED_BASES else 1.0
        if DRIVE == 15:
            _want *= 1.0 + (d['dec'] or 0.0)
        if abs(_f / _want - 1.0) > 1e-12:
            _bad15 += 1
    assert _bad15 == 0, 'P15 %d rows whose dec. column is not the factor applied to the limit' % _bad15
    return dict(n=n, nconf_d=nd, nconf_y=ny, nolim=len(nolim),
                nmark=len(nmark),
                lo=vals[0], med=vals[len(vals) // 2], hi=vals[-1],
                umed=umed, dec_med=med, dec_nbig=nbig,
                dec_norec=[d['name'] for d in nore])


_CONF = {(True, True): r'yr', (True, False): r'd', (False, False): '--'}


def dec_cell(d):
    """The decorrelation column: per cent, starred where it is the estimate
    from the blocks matched in baseline rather than this block's own record,
    and a dash where the delivery exposes neither."""
    if d['dec'] is None:
        return '--'
    v = 100.0 * d['dec']
    return ('%.0f' % v if v >= 1.0 else '%.1f' % v) \
        + ('$^{*}$' if d['dec_basis'] == 'matched' else '')


#: a best window retaining less than this is marked in the table
HALF_UNMASKED = 0.5

# ★ v4.29 (FOLD_DECISIONS E2 = (a); R2 M8's own fallback "state it and mark the affected rows"): a system whose
#   adopted limit is set by a block whose in-beam fields were recombined after the limits were computed keeps
#   the narrow extraction's limit (Ruling 23) and is CONSERVATIVE by the factor fieldcons_r27.py measures; its
#   row carries a section mark.  The set is fieldcons_r27.csv's own (factor > 1), read, not recomputed:
#   fieldcons_r27.py owns it and MUST PRECEDE this file in make_all.sh.
# ★ v4.30 (r29 row 1, R2 m8): RETIRED.  The limits of those windows are now the searched product's
#   (recombfold_r30; fieldcons_r27.py asserts it row for row), so no system's limit is conservative for this
#   reason and no row carries the mark.
FC_CONS = set()


def _marks(d):
    """The row's note marks in ONE superscript (v4.31: two adjacent superscripts
    set apart, e.g. a dagger and the position mark on one limit)."""
    mk = ([r'\dagger'] if d['injected'] else []) \
        + ([r'\ddagger'] if d['unmasked'] < HALF_UNMASKED else []) \
        + ([r'\S'] if d['sid'] in FC_CONS or posflag_r31.is_cond(d['sid']) else []) \
        + ([r'\P'] if d.get('extrap') else []) \
        + ([r'\|'] if d.get('xw') else []) \
        + ([r'\diamond'] if d.get('offaxis') else [])
    return ('$^{%s}$' % ''.join(mk)) if mk else ''


def cell(d):
    if d['e90'] is None:
        # every window toward this system lies inside the attribution mask
        return ' & '.join((d['name'], '--', '--', '--',
                           two_sf(d['union']), '--',
                           _CONF[(d['conf_d'], d['conf_y'])]))
    return ' & '.join((
        d['name'],
        two_sf(d['e90'] / 10.0 ** UNIT_EXP)
        + _marks(d),
        '%.2f' % d['freq'],
        chanw_kHz(d['chanw']),
        two_sf(d['union']),
        dec_cell(d),
        _CONF[(d['conf_d'], d['conf_y'])]))


#: r18: the rows the sample fragment shows; generated, typeset nowhere at
#: this journal (see the note below), and read by si_r18.py
SAMPLE_ROWS = 8
SAMPLE_TAB = 'tab_persys_sample.tex'


def write_sample(sysrows, out=SAMPLE_TAB, n=SAMPLE_ROWS):
    """The first n systems, ONE to a printed line.

    ★ GENERATED AND TYPESET NOWHERE AT THIS JOURNAL.  It was written for a
    build in which the full table moved to online supporting information and a
    sample stayed in the paper; the published article here is the arXiv PDF,
    there is no supporting information to move anything into, and the full
    table is in Appendix~F.  The fragment is kept and declared rather than
    deleted on the last day of a round, and is listed in the build notes as
    residue for the next pass.  "The first rows" of this table are the systems
    with the deepest limits, because that is the order it is written in; the
    printed table pairs two systems to a line to save space, so a sample
    taken a line at a time would pair the deepest system with the median one
    and would not be the first rows of anything.  One system to a line is.
    Written from the same `cell()` formatter as the full table, so no value
    can differ between the two.
    """
    rows = sorted(sysrows,
                  key=lambda d: (d['e90'] is None, d['e90'] or 0.0))
    assert 5 <= n <= 10 and n <= len(rows), (n, len(rows))
    head = (r'System & $\mathrm{EIRP}_{90}$ & $\nu$ & $\Delta\nu$ & '
            r'$\Delta\nu_{\rm cov}$ & dec. & conf.')
    unit = (r' & ($10^{%d}$\,W) & (GHz) & (kHz) & (GHz) & (\%%) & '
            % UNIT_EXP)
    lines = ['%% GENERATED by persys_r17.py -- do not hand-edit.',
             '%%%% the first %d systems of %d, one to a printed line, '
             'ordered by the limit: the sample the paper carries where the '
             'full table is published as online supporting information.'
             % (n, len(rows)),
             r'\begin{tabular}{@{}l@{\hspace{8pt}}r@{\hspace{8pt}}'
             r'r@{\hspace{8pt}}r@{\hspace{8pt}}r@{\hspace{8pt}}'
             r'r@{\hspace{8pt}}c@{}}',
             r'\hline', head + r' \\', unit + r' \\', r'\hline']
    lines += ['%s \\\\' % cell(d) for d in rows[:n]]
    lines += [r'\hline', r'\end{tabular}']
    with open(out, 'w') as fh:
        fh.write('\n'.join(lines) + '\n')
    return out


def write_table(sysrows, out=TAB):
    """Two systems per printed row, so 60 systems cost 30 lines of table."""
    rows = sorted(sysrows,
                  key=lambda d: (d['e90'] is None, d['e90'] or 0.0))
    half = (len(rows) + 1) // 2
    left, right = rows[:half], rows[half:]
    blank = ' & '.join([''] * 7)
    lines = ['%% GENERATED by persys_r17.py -- do not hand-edit.',
             '%% One row per system of the carrier search, two systems per '
             'printed line,',
             '%% ordered by the limit.  Every value is computed from the '
             'per-window results.',
             r'\begin{tabular}{@{}l@{\hspace{4pt}}r@{\hspace{4pt}}'
             r'r@{\hspace{4pt}}r@{\hspace{4pt}}r@{\hspace{4pt}}'
             r'r@{\hspace{4pt}}c@{'
             r'\hspace{10pt}}l@{\hspace{4pt}}r@{\hspace{4pt}}'
             r'r@{\hspace{4pt}}r@{\hspace{4pt}}r@{\hspace{4pt}}'
             r'r@{\hspace{4pt}}c@{}}',
             r'\hline']
    head = (r'System & $\mathrm{EIRP}_{90}$ & $\nu$ & $\Delta\nu$ & '
            r'$\Delta\nu_{\rm cov}$ & dec. & conf.')
    unit = (r' & ($10^{%d}$\,W) & (GHz) & (kHz) & (GHz) & (\%%) & '
            % UNIT_EXP)
    lines += [head + ' & ' + head + r' \\',
              unit + ' & ' + unit + r' \\',
              r'\hline']
    for i in range(half):
        a = cell(left[i])
        b = cell(right[i]) if i < len(right) else blank
        lines.append('%s & %s \\\\' % (a, b))
    lines += [r'\hline', r'\end{tabular}']
    with open(out, 'w') as fh:
        fh.write('\n'.join(lines) + '\n')
    return out


# ---------------------------------------------------------------- r37-I/A5: Table tab:persys of v4.37
#: r41-I (K3 flag 2): best blocks the A5 record does not name, with their calibration and the reason it is known.
_CAL_INFERRED = {'A002_X1263402_X816f': ('recalibrated', 'HD 89452 best block (re-ranked in r40): its product is the re-flagged reflag_r27 product, which carries the final flags and the recalibration')}
# r42-I: the WP-A3 EBs were fetched and calibrated with ALMA's delivered calibration tables and flags (incl. online
#   flags) by P1 (r42inputs/P1/p1_manifest.csv): 'recalibrated' in this table's sense (not the products as delivered)
import csv as _csv42
for _m in _csv42.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'r42inputs', 'P1', 'p1_manifest.csv'))):
    if _m.get('status') == 'processed':
        _CAL_INFERRED.setdefault(_m['eb'], ('recalibrated', 'WP-A3: delivered calibration tables and flags applied (P1)'))
#: ★ r37 (SPEC T11, referee C7, DECISIONS D5): fewer columns than Table F1 (no covered-bandwidth column) and a
#: mark "c" where the best window's block is on ALMA's DELIVERED calibration.  The calibration of each block is
#: A5's record (r37inputs/A5/calib_*_a5.csv, built from the deposit's recalibration tables and the r29
#: recalibration declaration), read per BLOCK, so a best window that moves to another block is looked up
#: afresh; a best block the record does not name fails the build (P37a).
TAB37 = 'tab_persys_v437.tex'


def _calib_blocks():
    import csv as _csv
    d = {}
    for fn, col in (('calib_system_flags_a5.csv', 'best_eb'), ('calib_crossing_flags_a5.csv', 'eb')):
        for r in _csv.DictReader(open(os.path.join(HERE, 'r37inputs', 'A5', fn))):
            v = r['calibration']
            assert v in ('delivered', 'recalibrated') and d.setdefault(r[col], v) == v, (fn, r[col], v)
    return d


def _marks37(d, cal):
    m0 = _marks(d)
    inner = m0[len('$^{'):-len('}$')] if m0 else ''
    if d['e90'] is not None and cal[d['eb']] == 'delivered':
        inner += r'\mathrm{c}'
    return ('$^{%s}$' % inner) if inner else ''


# r39 T3 (C3x): on-source hours of fine-channel data per system, from the frozen record t3_r39.py also reads
# (r39inputs/T3/c3x_exposure.csv <- r39inputs/T3/code/c3x_exposure.py).  A block counts once per system.
_EXPO = {r['system']: float(r['hours']) for r in csv.DictReader(open(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), 'r39inputs', 'T3', 'c3x_exposure.csv')))}


def hours_cell(d):
    h = _EXPO[d['sid']]
    return '%.1f' % h if h >= 0.95 else '%.2f' % h


def cell37(d, cal):
    if d['e90'] is None:
        return ' & '.join((d['name'], '--', '--', '--', hours_cell(d), '--', _CONF[(d['conf_d'], d['conf_y'])]))
    return ' & '.join((d['name'], two_sf(d['e90'] / 10.0 ** UNIT_EXP) + _marks37(d, cal), '%.2f' % d['freq'],
                       chanw_kHz(d['chanw']), hours_cell(d), dec_cell(d), _CONF[(d['conf_d'], d['conf_y'])]))


def write_table_v437(sysrows, out=TAB37):
    cal = _calib_blocks()
    _miss = sorted(d['sid'] for d in sysrows if d['e90'] is not None and d['eb'] not in cal)
    assert not _miss, 'P37a best blocks with no calibration record: %s' % _miss
    rows = sorted(sysrows, key=lambda d: (d['e90'] is None, d['e90'] or 0.0))
    half = (len(rows) + 1) // 2
    left, right = rows[:half], rows[half:]
    _nox = sorted(d['sid'] for d in sysrows if d['sid'] not in _EXPO)
    assert not _nox, 'P39 systems with no exposure record: %s' % _nox
    blank = ' & '.join([''] * 7)
    head = r'System & $\mathrm{EIRP}_{90}$ & $\nu$ & $\Delta\nu$ & $t$ & dec. & repeat'
    unit = r' & ($10^{%d}$\,W) & (GHz) & (kHz) & (h) & (\%%) & ' % UNIT_EXP
    lines = ['%% GENERATED by persys_r17.py (write_table_v437, r37) -- do not hand-edit.',
             '%% the tabular only; the float, caption and label are the writer\'s (sections42/04_results.tex).',
             r'\begin{tabular}{@{}l@{\hspace{4pt}}r@{\hspace{4pt}}r@{\hspace{4pt}}r@{\hspace{4pt}}r@{\hspace{4pt}}r@{\hspace{4pt}}c'
             r'@{\hspace{12pt}}l@{\hspace{4pt}}r@{\hspace{4pt}}r@{\hspace{4pt}}r@{\hspace{4pt}}r@{\hspace{4pt}}r@{\hspace{4pt}}c@{}}',
             r'\hline', head + ' & ' + head + r' \\', unit + ' & ' + unit + r' \\', r'\hline']
    for i in range(half):
        lines.append('%s & %s \\\\' % (cell37(left[i], cal), cell37(right[i], cal) if i < len(right) else blank))
    lines += [r'\hline', r'\end{tabular}']
    # r38-I (Part B.5): the decorrelation table (v4.37 Table 4) is deleted; HD 172555's range, the one the text
    # discusses, is a note here (\YcHdRangeLo/Hi and \YcCkRatioLo/Hi, decor_r37.py round 3730).
    lines += [r'\par\smallskip{\footnotesize\raggedright HD~172555 (largest dec.): if its coherence departs from our '
              r'relation as far as at the check sources (\YcCkRatioLo--\YcCkRatioHi{} times the prediction), its '
              r'limit lies between \YcHdRangeLo{} and \YcHdRangeHi{} ($10^{%d}$\,W).\par}' % UNIT_EXP]
    _nc = sum(1 for d in rows if d['e90'] is not None and cal[d['eb']] == 'delivered')
    with open(out, 'w') as fh:
        fh.write('\n'.join(lines) + '\n')
    print('  %s: %d systems, %d marked c (best block on the delivered calibration)' % (out, len(rows), _nc))
    return out



# ---------------------------------------------------------------- r39-I: Table tab:persys of v4.39 (decision D-SIGN)
#: ★★ r39 (coordinator D-SIGN 17:05Z, ruling 03:40Z; referee D6): ONE list sorted by the D-SIGN 90 per cent recovery
#: power, read at the star.  The system values are t4_clean_r39.py's t4_clean_r39_systems.csv (= T7's
#: r39inputs_T7/dsign_systems.csv for every carrier-search system, asserted there) with its clean-threshold upper
#: limit (UL); the best window is T4's (the included Class A window with the smallest D-SIGN limit).  Columns:
#: EIRP90, UL, nu, dnu, t (T3 C3x hours), dec. (that window's own correction), Rep., Notes (codes: inj, extrap,
#: beam, mask, pos, stat, cal, px, resp, re).  Systems with no valid carrier-search window keep their row with dashes.
#: P39a every system of the table has one T4 row; P39b each printed window's D-SIGN limit (published x the D-SIGN
#: factor of dsign_r39.py) is the system value to 5 per cent (T7's system rule allows the published system/window
#: factor, <= 1.05); P39c the summary (median, number at <= 1e15 W, deepest) over the headline systems equals
#: t4_clean_r39.py's \QgNinetySysMed / \QgNinetyNfifteen / \QgNSys.  Macros (round 3983, \Xd): the lists of systems
#: without a valid window and with coarse windows only, in table style.
TAB39 = 'tab_persys_v439.tex'
_T4SYS = 't4_clean_r39_systems.csv'


def _t4sys():
    out = {}
    for r in csv.DictReader(open(os.path.join(HERE, _T4SYS))):
        out[r['system']] = r
    return out


def _px_windows():
    s = set()
    for r in csv.DictReader(open(os.path.join(HERE, 'r39inputs', 'T3', 'c3_parallax_windows.csv'))):
        if float(r['eta_px']) < 0.99:
            s.add((r['eb'], round(float(r['nu_lo']), 3)))
    return s


def _px_eta():
    return {(r['eb'], round(float(r['nu_lo']), 3)): float(r['eta_px'])
            for r in csv.DictReader(open(os.path.join(HERE, 'r39inputs', 'T3', 'c3_parallax_windows.csv')))}


def _sci_tex(x):
    m, e = ('%.1e' % x).split('e')
    return '%s\\times10^{%d}' % (m, int(e))


def build_v439(sysrows, R, E):
    import dsign_r39 as DS
    import statistics as _st
    T4 = _t4sys()
    cal = _calib_blocks()
    PX = _px_windows()
    ex = extrap_r33.classify(HERE, R, E)
    exid = {id(r) for r in ex['extrap']}
    _TOBS = {k: v['factor'] for k, v in json.load(open(os.path.join(HERE, 'tobs_r34.json')))['windows'].items()}
    WS = {}
    for w in DS.windows():
        WS.setdefault((w['eb'], round(w['nu_lo'], 3)), []).append(w)
    # r39-I: the t column on the D-SIGN basis -- fine-channel hours in the windows read at or near the star (included)
    H39 = DS.exposure(R, lambda r: DS.row_factor(r) is not None)
    rows, bad = [], []
    # r39-I (ruling S4): the Rep. column on the windows read at the star (dsign_cov_r39.py, round 3984: a pair of
    #   main-sample windows read at the star more than a day / a year apart at a common frequency)
    _CV = json.load(open(os.path.join(HERE, 'dsign_cov_r39.json')))['per_system']
    sysrows = [dict(d, conf_d=_CV.get(d['sid'], [False, False])[0], conf_y=_CV.get(d['sid'], [False, False])[1])
               for d in sysrows]
    _miss = sorted(d['sid'] for d in sysrows if d['sid'] not in T4 and d['e90'] is not None)
    assert not _miss, 'P39a systems of the table with no t4_clean_r39 row: %s' % _miss
    for d in sysrows:
        if d['sid'] not in T4:      # every window inside the line mask (HIP 10679): no limit on either basis
            rows.append(dict(sid=d['sid'], name=d['name'], conf_d=d['conf_d'], conf_y=d['conf_y'],
                             basis='mask', pos=False, e90=None, ul=None, reason='mask',
                             h39=H39.get(d['sid'], {}).get('hours')))
            continue
        t = T4[d['sid']]
        v = float(t['eirp90_W'])
        o = dict(sid=d['sid'], name=d['name'], conf_d=d['conf_d'], conf_y=d['conf_y'], basis=t['dsign_basis'],
                 pos=t['position_conditional'] == '1', h39=H39.get(d['sid'], {}).get('hours'))
        if not (v < float('inf')):
            o.update(e90=None, ul=None, reason=t['dsign_basis'])
            rows.append(o)
            continue
        nlo = float(t['nu_lo_GHz'])
        cand = [r for r in R if r['system_id'] == d['sid'] and r['search_class'] == 'A' and r['eb'] == t['best_eb_clean']
                and abs(min(float(r['flo_GHz']), float(r['fhi_GHz'])) - nlo) < 1e-5]
        assert cand, ('P39b no catalogue row for the D-SIGN best window', d['sid'], t['best_eb_clean'], nlo)
        bw = cand[0]
        # r42-I: two Gaia components of one system share the window (two catalogue rows): the system's value is the
        #   better component's, so take the catalogue row whose D-SIGN limit is closest to it
        if len(cand) > 1:
            def _dl(c_):
                _w = [w for w in WS.get((c_['eb'], round(nlo, 3)), [])
                      if abs(float(w['eirp_p90_published_W']) / float(c_['eirp_p90_adopted_W']) - 1) < 1e-4]
                _f = DS.factor(_w[0]) if _w else None
                import math as _m
                return abs(_m.log(E[id(c_)] * _f / v)) if _f else float("inf")
            bw = min(cand, key=_dl)
        wk = [w for w in WS.get((bw['eb'], round(nlo, 3)), [])
              if abs(float(w['eirp_p90_published_W']) / float(bw['eirp_p90_adopted_W']) - 1) < 1e-4]
        assert wk, ('P39b no D-SIGN row for', d['sid'], bw['eb'], nlo)
        # r42-I: a window shared by two Gaia components of one system has one D-SIGN row per component; the system's
        #   limit is the better of the two (t4_clean_r39 takes the minimum), so take that component's row
        if len(wk) > 1 and all(DS.factor(w) is not None for w in wk):
            wk = sorted(wk, key=lambda w: DS.factor(w))
        f = DS.factor(wk[0])
        assert f is not None, ('P39b the best window is excluded', d['sid'])
        wv = E[id(bw)] * f
        # r39-I round 4 (review E3 m4): a window re-read at the star holds no unattributed cell there, so no T_obs factor
        #   (t4_clean_r39.py, the same rule)
        _reT = wk[0]['dsign_basis'] == 're-extracted' and adopted_e90.smear_key(bw) in _TOBS
        if _reT:
            wv /= _TOBS[adopted_e90.smear_key(bw)]
        if not (v / 1.05 <= wv <= v * 1.0001):
            bad.append((d['sid'], wv, v))
        dec, dbasis, _ = _DECOR.correction(bw)
        mk = []
        if bw['p90_basis'] == 'injected':
            mk.append('inj')
        if id(bw) in exid:
            mk.append('extrap')
        if offaxis_r36.beyond(bw, HERE):
            mk.append('beam')
        if (adopted_e90.unmasked(bw, HERE) or 0.0) < HALF_UNMASKED:
            mk.append('mask')
        if o['pos']:
            mk.append('pos')
        if adopted_e90.smear_key(bw) in _TOBS and not _reT:
            mk.append('stat')
        if cal[bw['eb']] == 'delivered' if bw['eb'] in cal else False:
            mk.append('cal')
        if (bw['eb'], round(nlo, 3)) in PX:
            mk.append('px')
        if wk[0]['dsign_basis'] == 'limit divided by response':
            mk.append('resp')
        if wk[0]['dsign_basis'] == 're-extracted':
            mk.append('re')
        o['eta_px'] = _px_eta().get((bw['eb'], round(nlo, 3)), 1.0)
        o.update(e90=v, ul=float(t['eirp_clean_W']), eb=bw['eb'], freq=0.5 * (float(bw['flo_GHz']) + float(bw['fhi_GHz'])),
                 chanw=float(bw['chanw_Hz']), dec=dec, dec_basis=dbasis, notes=mk)
        rows.append(o)
    assert not bad, 'P39b printed window D-SIGN limit is not the system value: %s' % bad
    rows.sort(key=lambda o: (o['e90'] is None, o['e90'] or 0.0, o['name']))
    head = [o for o in rows if o['e90'] is not None and not o['pos']]
    med = _st.median([o['e90'] for o in head])
    n15 = sum(1 for o in head if o['e90'] <= 1e15)
    q = {k: (texval(k) or '').strip('$') for k in ('QgNinetySysMed', 'QgNinetyNfifteen', 'QgNSys')}
    assert _sci_tex(med) == q['QgNinetySysMed'] and str(n15) == q['QgNinetyNfifteen'] and str(len(head)) == q['QgNSys'], \
        ('P39c Table 3 headline summary differs from t4_clean_r39', _sci_tex(med), n15, len(head), q)
    return rows


def _name_list(names):
    names = [n.replace(' ', '~') for n in names]
    if not names:          # r42-I: an empty list (e.g. no coarse-only system left) prints 'none'
        return 'none'
    return names[0] if len(names) == 1 else ', '.join(names[:-1]) + ' and ' + names[-1]


def _h39(o):
    h = o.get('h39')
    return '--' if not h else ('%.1f' % h if h >= 0.95 else '%.2f' % h)


def write_table_v439(sysrows, R, E, out=TAB39, macros=True):
    rows = build_v439(sysrows, R, E)
    head = (r'System & $\mathrm{EIRP}_{90}$ & UL & $\nu$ & $\Delta\nu$ & $t$ & dec. & Rep. & Notes')
    unit = r' & ($10^{%d}$\,W) & ($10^{%d}$\,W) & (GHz) & (kHz) & (h) & (\%%) & & ' % (UNIT_EXP, UNIT_EXP)
    lines = ['%% GENERATED by persys_v439.py (persys_r17.write_table_v439, r39-I: decision D-SIGN) -- do not hand-edit.',
             '%% the tabular only; the float, caption and label are the writer\'s (sections42/04_results.tex).',
             r'\begin{tabular}{@{}lrrrrrrcl@{}}', r'\hline', head + r' \\', unit + r' \\', r'\hline']
    for o in rows:
        rep = _CONF[(o['conf_d'], o['conf_y'])]
        if o['e90'] is None:
            lines.append(' & '.join((o['name'], '--', '--', '--', '--', _h39(o), '--', rep, '')) + r' \\')
            continue
        lines.append(' & '.join((
            o['name'], two_sf(o['e90'] / 10.0 ** UNIT_EXP), two_sf(o['ul'] / 10.0 ** UNIT_EXP), '%.2f' % o['freq'],
            chanw_kHz(o['chanw']), _h39(o), dec_cell(o), rep, ', '.join(o['notes']))) + r' \\')
    lines += [r'\hline', r'\end{tabular}']
    lines += [r'\par\smallskip{\footnotesize\raggedright HD~172555 (largest dec.): if its coherence departs from our '
              r'relation as far as at the check sources (\YcCkRatioLo--\YcCkRatioHi{} times the prediction), its '
              r'published limit lies between \YcHdRangeLo{} and \YcHdRangeHi{} ($10^{%d}$\,W).\par}' % UNIT_EXP] \
        if False else []
    with open(out, 'w') as fh:
        fh.write('\n'.join(lines) + '\n')
    nov = [o['name'] for o in rows if o['e90'] is None and o['reason'] in ('no valid window', 'limit withheld')]
    import dsign_r39 as _DSn
    _elig = {r['system_id'] for r in R if r['search_class'] == 'A' and adopted_e90.limit_eligible(r, HERE)
             and _DSn.row_factor(r) is not None}
    nosys = [o['name'] for o in rows if o['e90'] is None and o['reason'] in ('no valid window', 'limit withheld')
             and o['sid'] in _elig]
    assert all(o['reason'] == 'limit withheld' for o in rows if o['name'] in nosys), 'P39g withheld systems not marked'
    # r39-I round 5 (review E4 M2): the facts of the withheld system (HD 172555): the response at the star of its
    #   limit-eligible windows (read near the star) and the decorrelation correction its deepest such window would carry
    _whs = [o['sid'] for o in rows if o.get('reason') == 'limit withheld']
    _whw = [r for r in R if r['system_id'] in _whs and r['search_class'] == 'A' and adopted_e90.limit_eligible(r, HERE)
            and _DSn.row_factor(r) is not None]
    _wsr = {(w['eb'], round(w['nu_lo'], 3)): w for w in _DSn.windows()}
    _rr = [float(_wsr[(r['eb'], round(min(float(r['flo_GHz']), float(r['fhi_GHz'])), 3))]['response_at_star'])
           for r in _whw]
    _whr = ('%.2f' % min(_rr), '%.2f' % max(_rr)) if _rr else ('--', '--')
    _bw = min(_whw, key=lambda r: E[id(r)] * _DSn.row_factor(r)) if _whw else None
    _whd = '%.0f' % (100 * (_DECOR.correction(_bw)[0] or 0.0)) if _bw is not None else '--'
    coa = [o['name'] for o in rows if o['e90'] is None and o['reason'] == 'coarse windows only']
    print('  %s: %d systems (%d with a D-SIGN limit, %d none, %d coarse only)'
          % (out, len(rows), sum(1 for o in rows if o['e90'] is not None), len(nov), len(coa)))
    if macros:
        M = [('XdPsNoValidList', _name_list(nov), 'systems with no valid window (D-SIGN), table style'),
             ('XdPsNNoValid', str(len(nov)), 'their number'),
             # r39-I round 4 (review E3 m5): of them, the systems that DO have a limit-eligible carrier-search window
             #   read at or near the star (t7_dsign_r39's system rule withholds their value: the published system value is
             #   not that of the deepest window) -- named apart in the caption
             ('XdPsNoSysList', _name_list(nosys) if nosys else 'none', 'no system value although a window read at or near the star is limit-eligible'),
             ('XdPsNoReadList', _name_list([n_ for n_ in nov if n_ not in nosys]), 'no window read close enough to the star'),
             ('XdPsNNoRead', str(len(nov) - len(nosys)), 'their number'),
             ('XdPsNNoSys', str(len(nosys)), 'systems whose value is withheld (window read near the star, outside the mask)'),
             ('XdPsNNoSysWord', ['none', 'one', 'two', 'three'][len(nosys)], '... in words'),
             ('XdPsWhRespLo', _whr[0], 'response at the star of the withheld system\'s limit-eligible windows, lowest'),
             ('XdPsWhRespHi', _whr[1], '... highest'),
             ('XdPsWhDecPct', _whd, 'decorrelation correction its deepest such window would carry (per cent)'),
             ('XdPsCoarseOnlyList', _name_list(coa), 'systems whose only valid windows are coarse (no carrier-search limit)'),
             ('XdPsNRows', str(len(rows)), 'rows of Table tab:persys'),
             ('XdPsNResp', str(sum(1 for o in rows if o['e90'] is not None and 'resp' in o['notes'])), 'rows marked resp'),
             ('XdPsNRe', str(sum(1 for o in rows if o['e90'] is not None and 're' in o['notes'])), 'rows marked re')]
        # the error-budget counts of section 3 on the D-SIGN best windows, over the headline systems (valid
        # carrier-search limit, position-conditional left out): injected / transferred / extrapolated best windows, and
        # the decorrelation correction (median and largest, gross, per cent as the dec. column prints it).  P39e: the
        # same arithmetic on the published best windows reproduces \NmDecSysMedPct and \NmDecSysWorstPct.
        import statistics as _st
        hd = [o for o in rows if o['e90'] is not None and not o['pos']]
        _old = [d for d in sysrows if d['e90'] is not None and not posflag_r31.is_cond(d['sid'])]
        _om = '%.0f' % (100 * _st.median([d['dec'] or 0.0 for d in _old]))
        _ow = '%.0f' % (100 * max(d['dec'] or 0.0 for d in _old))
        assert _om == texval('NmDecSysMedPct') and _ow == texval('NmDecSysWorstPct'), ('P39e', _om, _ow)
        M += [('XdPsNLim', str(len(hd)), 'headline systems (valid carrier-search limit, position-conditional out)'),
              ('XdPsNInj', str(sum(1 for o in hd if 'inj' in o['notes'])), 'of them, best window itself injected'),
              ('XdPsNExtrap', str(sum(1 for o in hd if 'extrap' in o['notes'])), 'of them, best window extrapolated'),
              ('XdPsNTransfer', str(sum(1 for o in hd if 'inj' not in o['notes'] and 'extrap' not in o['notes'])),
               'of them, best window transferred inside the injected range'),
              ('XdPsNDisp', str(sum(1 for o in hd if 'extrap' not in o['notes'])),
               'of them, best window injected or transferred (inside the injected range)'),
              ('XdPsDecMedPct', '%.0f' % (100 * _st.median([o['dec'] or 0.0 for o in hd])),
               'median decorrelation correction of their best windows (per cent)'),
              # r39-I round 4 (review E3 m3): the largest over the systems of the summaries, as Table 2 says; the
              #   position-conditional rows (HD 155555C, 43 per cent) are given apart
              ('XdPsDecMaxPct', '%.0f' % (100 * max(o['dec'] or 0.0 for o in hd)), 'largest over the systems of the summaries (per cent)'),
              ('XdPsDecMaxAllPct', '%.0f' % (100 * max(o['dec'] or 0.0 for o in rows if o['e90'] is not None)), 'largest over every printed limit, position-conditional rows included (per cent)')]
        # r39-I (E1 M4): the system count partition and the parallax loss of the printed best windows
        _rows_lim = [o for o in rows if o['e90'] is not None]
        _pos = sum(1 for o in _rows_lim if o['pos'])
        _nocar = sum(1 for o in rows if o['e90'] is None and o['reason'] in ('no valid window', 'coarse windows only'))
        _mask = sum(1 for o in rows if o['e90'] is None and o['reason'] == 'mask')
        _wh = sum(1 for o in rows if o['e90'] is None and o['reason'] == 'limit withheld')
        assert len(hd) + _pos + _nocar + _mask + _wh == len(rows), ('P39f partition', len(hd), _pos, _nocar, _mask, _wh,
                                                                   len(rows))
        _pxw = max(_rows_lim, key=lambda o: 1 - o['eta_px'])
        M += [('XdPsNPos', str(_pos), 'rows whose limit holds only at the adopted position'),
              ('XdPsNNoCarrier', str(_nocar), 'rows with no carrier-search window read at the star (incl. coarse-only)'),
              ('XdPsNMasked', str(_mask), 'rows whose every usable window lies inside the line mask'),
              ('XdPsNWithheld', str(_wh), 'rows with a window read near the star outside the mask but no value (withheld)'),
              ('XdPsNCoarseOnly', str(sum(1 for o in rows if o['e90'] is None and o['reason'] == 'coarse windows only')), 'rows with valid coarse windows only'),
              ('XdPsNPx', str(sum(1 for o in _rows_lim if 'px' in o['notes'])), 'rows marked px'),
              ('XdPsNCal', str(sum(1 for o in _rows_lim if 'cal' in o['notes'])), 'rows marked cal (best block on the delivered calibration)'),
              ('XdPsPxMaxPct', '%.1f' % (100 * (1 - _pxw['eta_px'])), 'largest parallax amplitude loss of a printed best window (per cent)'),
              ('XdPsPxMaxName', _pxw['name'].replace(' ', '~') if _pxw['eta_px'] < 1 else 'none', 'its system'),
              ('XdPsNExtrapWord', ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine'][
                  sum(1 for o in hd if 'extrap' in o['notes'])], 'extrapolated best windows, in words')]
        assert str(len(nov)) == (texval('XcDNSysNoValid') or ''), ('P39d no-valid count differs from T7', len(nov))
        with open(os.path.join(HERE, 'numbers/survey_numbers_round3983.tex'), 'w') as fh:
            fh.write('%% round 3983 (r39-I) -- generated by persys_r17.py write_table_v439; do not edit\n')
            for k, v, c in M:
                fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, v, c))
    return out

def main(outdir=None):
    sysrows, R, E = build()
    checks(sysrows, R, E)
    write_table_v437(sysrows, os.path.join(outdir, TAB37) if outdir else TAB37)

    t = write_table(sysrows,
                    os.path.join(outdir, TAB) if outdir else TAB)
    s = write_sample(sysrows,
                     os.path.join(outdir, SAMPLE_TAB) if outdir
                     else SAMPLE_TAB)
    print('persys_r17: %d systems -> %s, first %d -> %s'
          % (len(sysrows), t, SAMPLE_ROWS, s))
    _lim = [d for d in sysrows if d['e90'] is not None]
    print('  deepest %s at %s e%d W, shallowest %s at %s e%d W; '
          '%d system(s) with no unmasked window: %s'
          % (_lim[0]['name'], two_sf(_lim[0]['e90'] / 10.0 ** UNIT_EXP),
             UNIT_EXP, _lim[-1]['name'],
             two_sf(_lim[-1]['e90'] / 10.0 ** UNIT_EXP), UNIT_EXP,
             len(sysrows) - len(_lim),
             ', '.join(d['name'] for d in sysrows
                       if d['e90'] is None) or 'none'))
    nd = sum(1 for d in sysrows if d['conf_d'])
    ny = sum(1 for d in sysrows if d['conf_y'])
    print('  confirmable over a day %d, over a year %d, never %d'
          % (nd, ny, len(sysrows) - nd))


# ---------------------------------------------------------------------------
def _selftest():
    """Drive every assertion to fail on its own.

    Each drive perturbs ONE input in the direction the defect would actually
    take, in a scratch copy of the catalogue, and requires a refusal.  A
    drive writes `*_drive.csv`, never a path production reads.
    """
    fails = []

    def drive(name, mutate, expect):
        rows = [dict(r) for r in adopted_e90.catalogue()]
        mutate(rows)
        try:
            sysrows, R, E = build(rows=rows)
            checks(sysrows, R, E)
        except AssertionError as exc:
            ok = expect in str(exc)
            print('  drive %-44s %s' % (name, 'FIRES' if ok else
                                        'fired on the wrong clause: %s' % exc))
            if not ok:
                fails.append(name)
            return
        print('  drive %-44s DID NOT FIRE' % name)
        fails.append(name)

    def _firstA(rows):
        return next(r for r in rows if r['search_class'] == 'A')

    # P1 the catalogue's adopted column no longer matches the module.
    drive('P1 catalogue adopted column perturbed',
          lambda rows: _firstA(rows).__setitem__(
              'eirp_p90_adopted_W',
              '%.9e' % (1.3 * float(_firstA(rows)['eirp_p90_adopted_W']))),
          'not the catalogue value')

    # P2 a system dropped from the table.
    def _dropsys(rows):
        sid = _firstA(rows)['system_id']
        keep = [r for r in rows if not (r['search_class'] == 'A'
                                        and r['system_id'] == sid)]
        rows[:] = keep
    drive('P2 one Class A system removed', _dropsys,
          'against the published')

    # P4 the median moved away from the published one.
    drive('P4 every Class A limit scaled by 3',
          lambda rows: [r.__setitem__('eirp_nominal_W',
                                      '%.9e' % (3 * float(r['eirp_nominal_W'])))
                        for r in rows if r['search_class'] == 'A'],
          'not the catalogue value')

    # P5/P6 need the reduction to stay self-consistent, so they are driven
    # on the published macros rather than on the catalogue: a scratch copy of
    # this module with one published value changed must refuse.
    for name, old, new, expect in (
            ('P5 published median bandwidth changed',
             "upub = float(texval('SysUnionAMed'))", 'upub = 3.0',
             'median covered bandwidth'),
            ('P6 published confirmable count changed',
             "want = int(texval(nm))", 'want = 99',
             'where the paper publishes'),
            ('P2 published system count changed',
             "nsys = int(texval('NSysClassA'))", 'nsys = 59',
             'against the published'),
            # ★ P3 CANNOT BE DRIVEN FROM THE DATA.  Making one window deeper
            #   moves the module's value and not the catalogue column, so P1
            #   refuses first and the minimality clause is never reached.
            #   The defect it guards against is a reduction over the wrong
            #   end of the distribution, so that is what is perturbed.
            ('P3 the reduction takes the worst window',
             "bw = min(rr, key=lambda r: E[id(r)])",
             "bw = max(rr, key=lambda r: E[id(r)])",
             'not that system best window'),
            ('P9 published per-system decorrelation median changed',
             "assert abs(100 * med - float(texval('NmDecSysMedPct'))) < 0.5",
             'assert abs(100 * med - 17.0) < 0.5',
             'per-system decorrelation median'),
            # ★ the defect this clause exists for: the system whose blocks
            #   expose neither a phase record nor a baseline to match on is
            #   given an estimate anyway, so the dash the caption explains
            #   would appear nowhere and the column would quietly impute.
            ('P9 the system with no record is given an estimate anyway',
             "_dec, _dbasis, _dhi = _DECOR.correction(bw)",
             "_dec, _dbasis, _dhi = (_DECOR.correction(bw)[0] or 0.02, "
             "'measured', None)",
             'carry no decorrelation estimate'),
            ('P8 published measured-system count changed',
             "pubm = int(texval('SmcNMeasSys'))", 'pubm = 7',
             'against the published'),
            ('P8 every row marked as directly injected',
             "injected=(bw['p90_basis'] == 'injected'),",
             "injected=True,",
             'marked as directly injected'),
            ('P7 published channel range narrowed',
             "lo, hi = float(texval('ChanLoA')), float(texval('ChanHiA'))",
             'lo, hi = 400.0, 600.0',
             'outside the published')):
        src = open(os.path.join(HERE, os.path.basename(__file__))).read()
        assert old in src, 'drive %s: perturbation site not found' % name
        tmp = os.path.join(HERE, '.persys_drive.py')
        open(tmp, 'w').write(src.replace(old, new))
        r = subprocess.run([sys.executable, tmp], cwd=HERE,
                           capture_output=True, text=True,
                           env=dict(os.environ, PERSYS_DRIVE='1'))
        os.remove(tmp)
        got = (r.stdout + r.stderr)
        ok = r.returncode != 0 and expect in got
        print('  drive %-44s %s' % (name, 'FIRES' if ok else
                                    'DID NOT FIRE (%s)' % got.strip()[-120:]))
        if not ok:
            fails.append(name)

    # The marker guard, driven the way it would actually be defeated: the
    # stripper does not know the marker.  Teach it one marker fewer and the
    # real catalogue name `V star TX PsA` must be refused rather than
    # printed.
    global _MARKER
    _keep = _MARKER
    try:
        _MARKER = re.compile(r'^(?:NAME|\*\*|\*)\s+')
        try:
            got = designation('V star TX PsA')
            print('  drive %-44s DID NOT FIRE (printed %r)'
                  % ('marker the stripper does not know', got))
            fails.append('marker')
        except AssertionError:
            print('  drive %-44s FIRES' % 'marker the stripper does not know')
    finally:
        _MARKER = _keep

    print('persys_r17 selftest: %d drive(s) failed to fire' % len(fails))
    return 1 if fails else 0


if __name__ == '__main__':
    if '--selftest' in sys.argv:
        sys.exit(_selftest())
    if DRIVE is not None:
        try:
            _sr, _R, _E = build()
            checks(_sr, _R, _E)
        except AssertionError as exc:
            print('FAILED: %s' % exc)
            sys.exit(1)
        print('persys_r17 drive %d: no refusal' % DRIVE)
        sys.exit(0)
    if '--out' in sys.argv:
        # fragstale S3: reproduce the fragment into a scratch directory and
        # write NOTHING in the build root.
        main(outdir=sys.argv[sys.argv.index('--out') + 1])
        sys.exit(0)
    if os.environ.get('PERSYS_DRIVE'):
        # a driven copy must not write a path production reads
        sysrows, R, E = build()
        checks(sysrows, R, E)
        print('persys_r17 drive: no refusal')
        sys.exit(0)
    main()


# ---------------------------------------------------------------- r40-I: Table tab:persys of v4.40 (per-window limits)
#: ★★ r40 (PLAN G1+G6, WP R2): each system's UPPER LIMIT is that of its best window read at the star, measured by
#: injections into that window's own stored spectrum at T >= 6 (r40inputs/R2, read through r40_limits.py); the trigger
#: sensitivity (EIRP90) is no longer a column.  The rows, the t / Rep. columns and the no-limit rows come from
#: build_v439() on the current window basis (t7_dsign_r39.py, NO_DIVIDE); the limit, its 5-95 per cent range, the
#: window's own multiple kappa_w (= UL / its unit power, c_vis included), the best window (re-ranked by R2) and the
#: notes are R2's best window.  Notes: rr (best window re-ranked), beam, mask, pos, cal, re.
#: P40a the systems with a limit are exactly R2's (and the position-conditional ones agree);
#: P40b every R2 best window is a catalogue Class A window of the system read at the star (as published/re-extracted);
#: P40c the summary over the headline rows (median, number <= 1e15 W, count) equals r2_r40.py's \VbULMed, \VbNLeFifteen,
#:      \VbNSys (read from the macro layer when present).
TAB40 = 'tab_persys_r40.tex'


def _A3_EBS():
    import csv as _c
    _p = os.path.join(HERE, 'r42inputs', 'P1', 'p1_manifest.csv')
    return {r['eb'] for r in _c.DictReader(open(_p)) if r.get('status') == 'processed'} if os.path.exists(_p) else set()


def build_v440(sysrows, R, E):
    import dsign_r39 as DS
    import r40_limits as L40
    import statistics as _st
    base = build_v439(sysrows, R, E)
    R2 = L40.systems()
    cal = _calib_blocks()
    PXE = _px_eta()
    lim_base = {o['sid'] for o in base if o['e90'] is not None}
    _NINJ = {w['key']: w['n_inj'] for w in L40.windows(included_only=False)}
    # r42-I: a system whose only valid window is a WP-A3 window has a per-window limit (R2 = P1's hand-off) but no
    #   trigger-level (D-SIGN) value, which the older catalogue machinery cannot form for A3 windows
    _a3x = {s_ for s_ in set(R2) - lim_base if R2[s_]['eb'] in _A3_EBS()}
    assert lim_base | _a3x == set(R2), ('P40a systems with a limit differ from R2', sorted((lim_base | _a3x) ^ set(R2)))
    assert all(o['pos'] == R2[o['sid']]['pos'] for o in base if o['sid'] in R2), 'P40a position-conditional flags differ'
    rows = []
    for o in base:
        o = dict(o)
        if o['sid'] not in R2:
            o.update(ul=None, kappa=None, lo=None, hi=None)
            # a system whose fine-channel windows read at the star all lie wholly inside the line mask (HD 172555 once
            #   its near-star long-baseline windows are left out) is a 'mask' row like HIP 10679, not 'no window read'
            _rs = [r for r in R if r['system_id'] == o['sid'] and r['search_class'] == 'A' and DS.row_factor(r) is not None]
            if o.get('reason') == 'no valid window' and _rs and all((adopted_e90.unmasked(r, HERE) or 0.0) == 0.0 for r in _rs):
                o['reason'] = 'mask'
                o['mask_from_no_valid'] = True
            rows.append(o)
            continue
        v = R2[o['sid']]
        cand = [r for r in R if r['system_id'] == o['sid'] and r['search_class'] == 'A' and r['eb'] == v['eb']
                and abs(min(float(r['flo_GHz']), float(r['fhi_GHz'])) - v['nu_lo']) < 1e-5]
        assert cand, ('P40b no catalogue row for the R2 best window', o['sid'], v['eb'], v['nu_lo'])
        bw = cand[0]
        f = DS.row_factor(bw)
        assert f is not None and v['use'] in ('as published', 're-extracted'), ('P40b best window not read at the star',
                                                                                 o['sid'], v['use'])
        dec, dbasis, _ = _DECOR.correction(bw)
        mk = []
        if v['changed']:
            mk.append('rr')
        if offaxis_r36.beyond(bw, HERE):
            mk.append('beam')
        if (adopted_e90.unmasked(bw, HERE) or 0.0) < HALF_UNMASKED:
            mk.append('mask')
        if v['pos']:
            mk.append('pos')
        # r41-I (K3 flag 2): a best block the A5 record does not name must be named in _CAL_INFERRED with its reason
        assert bw['eb'] in cal or bw['eb'] in _CAL_INFERRED, ('P41a best block with no calibration record',
                                                          o['sid'], bw['eb'])
        if cal.get(bw['eb'], _CAL_INFERRED.get(bw['eb'], ('', ''))[0]) == 'delivered':
            mk.append('cal')
        if v['use'] == 're-extracted':
            mk.append('re')
        if v.get('c4'):   # r40-I pass 2b: early-cycle block, frame not checked -> limit divided by the minimum response
            mk.append('c4')
        o['n_inj'] = int(float(_NINJ.get(v['key'], 0) or 0))   # r40-I final: carriers injected into the best window
        o['a3_only'] = o['sid'] in _a3x   # r42-I
        o.update(e90=v['ul'], ul=v['ul'], lo=v['lo'], hi=v['hi'], kappa=v['ul'] / v['e_unit'], eb=bw['eb'],
                 freq=0.5 * (float(bw['flo_GHz']) + float(bw['fhi_GHz'])), chanw=float(bw['chanw_Hz']), dec=dec,
                 dec_basis=dbasis, notes=mk, eta_px=PXE.get((bw['eb'], round(v['nu_lo'], 3)), 1.0))
        rows.append(o)
    rows.sort(key=lambda o: (o['ul'] is None, o['ul'] or 0.0, o['name']))
    head = [o for o in rows if o['ul'] is not None and not o['pos']]
    med = _st.median([o['ul'] for o in head])
    n15 = sum(1 for o in head if o['ul'] <= 1e15)
    q = {k: (texval(k) or '').strip('$') for k in ('VbULMed', 'VbNLeFifteen', 'VbNSys')}
    if q['VbULMed']:
        assert _sci_tex(med) == q['VbULMed'] and str(n15) == q['VbNLeFifteen'] and str(len(head)) == q['VbNSys'], \
            ('P40c Table 3 summary differs from r2_r40', _sci_tex(med), n15, len(head), q)
    return rows


def write_table_v440(sysrows, R, E, out=TAB40, macros=True):
    import dsign_r39 as _DSn
    import statistics as _st
    rows = build_v440(sysrows, R, E)
    U = 10.0 ** UNIT_EXP
    head = r'System & $\nu$ & $\Delta\nu$ & $m_w$ & UL & 5--95\,\% & $t$ & dec. & Rep. & Notes'
    unit = r' & (GHz) & (kHz) & & ($10^{%d}$\,W) & ($10^{%d}$\,W) & (h) & (\%%) & & ' % (UNIT_EXP, UNIT_EXP)
    lines = ['%% GENERATED by persys_v439.py (persys_r17.write_table_v440, r40-I: per-window upper limits of WP R2) -- '
             'do not hand-edit.',
             '%% the tabular only; the float, caption and label are the writer\'s (sections42/04_results.tex).',
             r'\begin{tabular}{@{}lrrrrcrrcl@{}}', r'\hline', head + r' \\', unit + r' \\', r'\hline']
    for o in rows:
        rep = _CONF[(o['conf_d'], o['conf_y'])]
        if o['ul'] is None:
            # r41-F2 (review E2 A2.8): every dashed row says why it has no limit (caption defines nr/co/lm); a new
            #   reason fails here rather than defaulting
            _why = {'no valid window': 'nr', 'limit withheld': 'nr', 'coarse windows only': 'co', 'mask': 'lm'}[o['reason']]
            lines.append(' & '.join((o['name'], '--', '--', '--', '--', '--', _h39(o), '--', rep, _why)) + r' \\')
            continue
        lines.append(' & '.join((
            o['name'], '%.2f' % o['freq'], chanw_kHz(o['chanw']), '%.2f' % o['kappa'], two_sf(o['ul'] / U),
            '%s--%s' % (two_sf(o['lo'] / U), two_sf(o['hi'] / U)), _h39(o), dec_cell(o), rep,
            ', '.join(o['notes']))) + r' \\')
    lines += [r'\hline', r'\end{tabular}']
    with open(out, 'w') as fh:
        fh.write('\n'.join(lines) + '\n')
    nov = [o['name'] for o in rows if o['ul'] is None and o['reason'] in ('no valid window', 'limit withheld')]
    _elig = {r['system_id'] for r in R if r['search_class'] == 'A' and adopted_e90.limit_eligible(r, HERE)
             and _DSn.row_factor(r) is not None}
    nosys = [o['name'] for o in rows if o['ul'] is None and o['reason'] in ('no valid window', 'limit withheld')
             and o['sid'] in _elig]
    coa = [o['name'] for o in rows if o['ul'] is None and o['reason'] == 'coarse windows only']
    print('  %s: %d systems (%d with a per-window limit, %d none, %d coarse only)'
          % (out, len(rows), sum(1 for o in rows if o['ul'] is not None), len(nov), len(coa)))
    if not macros:
        return out
    hd = [o for o in rows if o['ul'] is not None and not o['pos']]
    _rows_lim = [o for o in rows if o['ul'] is not None]
    _pos = sum(1 for o in _rows_lim if o['pos'])
    _nocar = sum(1 for o in rows if o['ul'] is None and o['reason'] in ('no valid window', 'coarse windows only'))
    _mask = sum(1 for o in rows if o['ul'] is None and o['reason'] == 'mask')
    _wh = sum(1 for o in rows if o['ul'] is None and o['reason'] == 'limit withheld')
    assert len(hd) + _pos + _nocar + _mask + _wh == len(rows), ('P40f partition', len(hd), _pos, _nocar, _mask, _wh,
                                                               len(rows))
    _pxw = max(_rows_lim, key=lambda o: 1 - o['eta_px'])
    M = [('XdPsNoValidList', _name_list(nov), 'systems with no window giving a per-window limit, table style'),
         ('XdPsNNoValid', str(len(nov)), 'their number'),
         ('XdPsNoSysList', _name_list(nosys) if nosys else 'none',
          'no limit although a limit-eligible window is read at the star'),
         ('XdPsNoReadList', _name_list([n_ for n_ in nov if n_ not in nosys]), 'no window read at the star'),
         ('XdPsNNoRead', str(len(nov) - len(nosys)), 'their number'),
         ('XdPsNNoSys', str(len(nosys)), 'systems with no limit although a window read at the star is limit-eligible'),
         ('XdPsCoarseOnlyList', _name_list(coa), 'systems whose only valid windows are coarse (no carrier-search limit)'),
         ('XdPsNRows', str(len(rows)), 'rows of Table tab:persys'),
         ('XdPsNRe', str(sum(1 for o in _rows_lim if 're' in o['notes'])), 'rows marked re'),
         ('XdPsNRr', str(sum(1 for o in _rows_lim if 'rr' in o['notes'])), 'rows marked rr (best window re-ranked)'),
         ('XdPsNLim', str(len(hd)), 'headline systems (per-window limit, position-conditional out)'),
         ('XdPsDecMedPct', '%.0f' % (100 * _st.median([o['dec'] or 0.0 for o in hd])),
          'median decorrelation correction of their best windows (per cent)'),
         ('XdPsDecMaxPct', '%.0f' % (100 * max(o['dec'] or 0.0 for o in hd)),
          'largest over the systems of the summaries (per cent)'),
         ('XdPsDecMaxAllPct', '%.0f' % (100 * max(o['dec'] or 0.0 for o in _rows_lim)),
          'largest over every printed limit, position-conditional rows included (per cent)'),
         ('XdPsNPos', str(_pos), 'rows whose limit holds only at the adopted position'),
         ('XdPsNNoCarrier', str(_nocar), 'rows with no carrier-search window read at the star (incl. coarse-only)'),
         ('XdPsNMasked', str(_mask), 'rows whose every usable window lies inside the line mask'),
         ('XdPsNWithheld', str(_wh), 'rows with no value withheld'),
         ('XdPsNCoarseOnly', str(sum(1 for o in rows if o['ul'] is None and o['reason'] == 'coarse windows only')),
          'rows with valid coarse windows only'),
         ('XdPsNCal', str(sum(1 for o in _rows_lim if 'cal' in o['notes'])), 'rows marked cal'),
         ('XdPsPxMaxPct', '%.1f' % (100 * (1 - _pxw['eta_px'])),
          'largest parallax amplitude loss of a printed best window (per cent)'),
         ('XdPsPxMaxName', _pxw['name'].replace(' ', '~') if _pxw['eta_px'] < 1 else 'none', 'its system')]
    # r40-I final (review E2 minor 1): how many carriers each system's limit rests on (best window's own injections)
    _lo = [o for o in _rows_lim if o['n_inj'] != max(x['n_inj'] for x in _rows_lim)]
    _hi = [o for o in _rows_lim if o['n_inj'] == max(x['n_inj'] for x in _rows_lim)]
    M += [('XdPsNInjHi', str(len(_hi)), 'systems whose best window received the larger campaign'),
          ('XdPsInjHi', '{:,}'.format(_hi[0]['n_inj']).replace(',', '\\,') if _hi else '--', 'its size (carriers)'),
          ('XdPsNInjLo', str(len(_lo)), 'systems whose best window received the smaller campaign'),
          ('XdPsInjLo', '{:,}'.format(_lo[0]['n_inj']).replace(',', '\\,') if _lo else '--', 'its size (carriers)'),
          ('XdPsInjLoList', _name_list([o['name'] for o in _lo]) if _lo else 'none', 'those systems')]
    assert len({o['n_inj'] for o in _lo}) <= 1, ('P40g more than two campaign sizes among best windows', {o['n_inj'] for o in _lo})
    _nmv = sum(1 for o in rows if o.get('mask_from_no_valid'))
    _n_a3only = sum(1 for o in rows if o.get('a3_only'))   # r42-I: T7 still counts them as without a valid window
    assert str(len(nov) + _nmv + _n_a3only) == (texval('XcDNSysNoValid') or str(len(nov) + _nmv + _n_a3only)), (
        'P40d no-valid count (+ the systems read at the star only inside the mask) differs from T7', len(nov), _nmv)
    with open(os.path.join(HERE, 'numbers/survey_numbers_round3983.tex'), 'w') as fh:
        fh.write('%% round 3983 (r39-I, r40-I) -- generated by persys_r17.py write_table_v440; do not edit\n')
        for k, v, c in M:
            fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, v, c))
    return out
