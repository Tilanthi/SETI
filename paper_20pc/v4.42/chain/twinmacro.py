#!/usr/bin/env python3
"""Two names, one quantity: the defect no other gate in this project can see.

`macrosyn` and `consistency` each compare a macro against the source it was
computed from, so both pass when two *different* macros describe the same
quantity and disagree.  That is how the manuscript came to say 41 M dwarfs in
Section 3 and 21 in Section 6, eleven pages apart, in a round whose whole
purpose was to remove exactly that kind of contradiction -- and the stale copy
was the flattering one.

The check is mechanical.  Strip the naming conventions this project uses as
prefixes (which generator family published it) and as suffixes (which class it
describes), and any two macros that collapse to the same stem are candidates
for being the same quantity.  Report them when their values differ.

Nothing is guessed: a differing pair must either be fixed or be listed in
TWINS_OK with a one-line reason.  Whitelisting is the point rather than a
loophole -- a Class A count legitimately differs from a survey count, and
being made to write down why is the same discipline the referees asked of the
prose.

Only macros actually used in the manuscript are considered.  An unused macro
cannot contradict anything a reader sees.
"""
import re
import glob
import os
import sys

# Generator-family prefixes.  Order matters: longest first, so that "SfM" is
# stripped to "M" rather than "fM".
PREFIXES = ('Sf', 'Hz', 'Ldg', 'Bud', 'Stk', 'Cov', 'Fom', 'Scr', 'Px', 'Ep',
            'Fl', 'Bpic', 'Cp', 'Mason', 'Occ', 'Dispo', 'N')
# Class/variant suffixes.
SUFFIXES = ('A', 'B')

# Pairs that legitimately differ.  Each needs a reason, and the reason is read
# by a human, not by this script.
TWINS_OK = {
    #: r40-I (R3): pairs whose A/B suffix names two objects of one kind, not one quantity twice
    ('WdProvACenA', 'WdProvACenB'): 'r42-I provisional low-resolution limits of alpha Cen A and B, two stars (gone with FINAL=1)',
    ('VcAcenSelfRatio', 'VcAcenSelfRatioB'): 'alpha Cen A and alpha Cen B after self-calibration, two stars',
    ('VcFrameYrA', 'VcFrameYrB'): 'the first and the last observing year of the frame check, two ends of a range',
    ('VcHdLastA', 'VcHdLastB'): 'the two HD 14055 blocks searched last, two different blocks',
    ('VcHdRefA', 'VcHdRefB'): 'the two HD 14055 blocks searched but not exported, two different blocks',
    ('QhNWin', 'QhNWinA'): 'all windows of the bright-star data vs the fine-channel ones among them',
    ('QeNWinPxLoss', 'QeNWinPxLossA'): 'windows losing amplitude to the omitted parallax, all vs fine-channel (T3 C3)',
    #: r39-I (T3 C3): the windows extracted without parallax, all of them and the fine-channel (Class A) part
    ('QeNWinNoPx', 'QeNWinNoPxA'): 'all windows extracted without parallax vs the fine-channel ones among them (T3 C3)',
    ('QeNWinPxGtOne', 'QeNWinPxGtOneA'): 'windows losing > 1 per cent to the omitted parallax, all vs fine-channel (T3 C3)',
    #: r38-I round 2 (F2 text, review E2 M2): the Lupus star's unexplained crossings A-D are four crossings, each its own
    #: sky frequency (lines_r38.py) -- the suffix is four objects of one kind, as for HD 14055's events A and B
    ('ZbLupFreqA', 'ZbLupFreqB'):
        'the sky frequencies of two different crossings toward the Lupus star (216.184 and 217.729 GHz rows of Table tab:lupus), not two names for one quantity',
    #: ★ r27 merge (row 11): HD 14055's two crossings, events A and B -- the
    #: fourth case in this file where the suffix is two objects of one kind.
    ('TwHDExclA', 'TwHDExclB'):
        "HD 14055's two crossings, events A and B, each excluded as a persistent carrier over its own covering epochs: two measurements at two frequencies, not two names for one quantity",
    #: ★ round 600: not a class split at all -- see the reason.
    ('SbPriorNStarA', 'SbPriorNStarB'):
        "the star counts of the TWO PUBLISHED SEARCHES above 30 GHz, not of two classes of this one: Steffes & DeBoer's 40 solar-type stars within 23 pc and Mauersberger et al.'s 17 Vega-like and solar-type targets.  The A/B suffix here distinguishes two other people's papers, which is the one case where the class heuristic means something else",
    ('NWinA', 'NWinB'): 'fine- and coarse-channel window counts: different sets by construction',
    #: r29 (Referee 2 M6): the Class B chance expectation beside Class A's
    ('CeExp', 'CeExpB'): 'the chance expectation of the Class A comparison (unattributed crossings at the fine windows) and of the Class B one (the clean coarse windows), each from the control positions of its own windows: two experiments, two expectations',
    ('CeIndCellsMedA', 'CeIndCellsMedB'): 'median independent cells per window in the fine and in the coarse class: the reason the two expectations differ by two orders of magnitude',
    #: ★ round 980 (item C of this round): FIVE pairs, one per property of
    #: the TWO image-coincident unattributed crossings -- toward
    #: ALMA J153702653-33192492 and toward HD 161868.  The A/B suffix is two
    #: crossings, not two channelisation classes: the third such case in this
    #: file after SbPriorNStarA/B and CenPairOffA/B, and declared in
    #: `synmacro.py` for the same five pairs and the same reason, because two
    #: gates group by name stem and both need the declaration.  A single
    #: value for any of the five would be a statement about neither crossing.
    ('ScImUnStarA', 'ScImUnStarB'):
        'the two stars toward which an unattributed crossing sits at an '
        'image position: two objects, not two classes',
    ('ScImUnCrossA', 'ScImUnCrossB'):
        'the topocentric frequencies of those two crossings',
    ('ScImUnLineA', 'ScImUnLineB'):
        'the parent transition each crossing\'s image position is bounded '
        'against -- CO(2-1) for the first, 13CO(3-2) for the second',
    ('ScImUnOffA', 'ScImUnOffB'):
        'the radius within which each image position is bounded against its '
        'own parent transition, in MHz: intervals about different lines in '
        'different windows',
    ('ScImUnRatioA', 'ScImUnRatioB'):
        'the measured parent-to-crossing amplitude ratio at each crossing, '
        'each read in the block that observed its own parent frequency, and '
        'each short of the leakage a 10 dB image rejection would need',
    #: ★ round 100 (r18 integration): the A/B suffix is TWO STARS, not two
    #: channelisation classes -- the second such case after SbPriorNStarA/B
    #: above.  Declared in `synmacro.py` for the same pair and for the same
    #: reason; two gates group by name stem, so both need the declaration.
    ('CenPairOffA', 'CenPairOffB'):
        'the offsets of the two components of one resolved pair from the same '
        'pointing centre, in arcsec: the primary and the companion of '
        'HD 139084, 10.3 arcsec apart on the sky.  A single value would be a '
        'statement about neither of them',
    #: ★ round 730 (r17-sample): the direct analogue of the pair above, over
    #: the stars the Gaia DR3 parallax requirement silently excluded (R2-7).
    #: ★ r37-I/A5 (referee C10): rho_N windows per class (ye_r37.py E6 asserts the A count = IjNWinA).
    ('YeRhoNWinA', 'YeRhoNWinB'): 'windows injected with their own response for rho_N, Class A against '
                                  'Class B: different sets by construction, like NWinA/NWinB',
    ('BsNWinA', 'BsNWinB'): 'fine- and coarse-channel window counts of the '
                            'bright stars the Gaia DR3 requirement excludes: '
                            'different sets by construction, like NWinA/NWinB',
    ('CvUnionA', 'CvUnionB'): 'union bandwidth of each search class; the two '
                              'classes cover different frequency sets, and '
                              'conclusion 2 quotes both side by side so that '
                              'the primary search is not read as the larger '
                              'one',
    ('EirpMinA', 'EirpMinB'): 'best limit in each class; the classes are different experiments',
    ('EirpMaxA', 'EirpMaxB'): 'worst limit in each class, as above',
    ('ChanLoA', 'ChanLoB'): 'channel-width range per class, as above',
    ('ChanHiA', 'ChanHiB'): 'channel-width range per class, as above',
    ('SurvFreqLoA', 'SurvFreqLo'): 'Class A span 114 GHz against the 90 GHz archival harvest; '
                                   'the distinction R1-5 requires',
    ('SurvFreqHiA', 'SurvFreqHi'): 'as above, upper edge',
    ('EirpNinetyMultA', 'EirpNinetyMultB'):
        'pooled completeness factor per class, measured separately on the fine and '
        'coarse experiments (x3.03 and x4.17); one factor per class, nothing '
        'stratified.  The name is legacy and should become EirpNinetyMultBlend at the '
        'next version bump.',
    ('MasonNStar', 'SfNStar', 'StkNStar'):
        'three different populations: the comparison programme\'s targets, the stars '
        'searched here, and the stars entering the multi-epoch stacks.',
    ('StkRegBpChanA', 'StkRegBpChanB'):
        'fine and coarse channel widths of the stacking registration grid.  These are '
        'the two widths whose conflation produced the velocity-tolerance error, so '
        'neither may ever be printed without its width named beside it.',
    ('StageNullEligible', 'StageNullEligibleA'):
        'windows eligible for the control null over both classes, and over Class A '
        'alone.  Both counts are quoted in the paper and each names its set.',
    ('ChnXrossA', 'ChnXrossB'):
        'threshold crossings in each search class.  Different sets by construction, '
        'summing to \\NCross, which blockq_v412.py asserts both ways; printing them '
        'apart is what R1-7 asks for, so that the two experiments stop being quoted '
        'as one.',
    ('ChnAttrA', 'ChnAttrB'):
        'line-attributed crossings in each class, the same two sets.  The Class B '
        'value is zero and that is itself the result: every Class B crossing is '
        'unattributed, and all of them come from the one execution block the '
        'block-quality criterion of Appendix D rejects.',
}


# ★★★ v4.12: THE STEM HEURISTIC CANNOT SEE THE PAIRS THE REFEREE FOUND.
# Referee 2 tabulated five pairs of numbers that mean one thing and differ --
# 1614 against 1645 "windows retaining a control vector", 447 against 455
# "windows with a control maximum at the trigger", "390" used for two
# different Class A populations, 14 against 12 windows where the star
# outranks every control, 12 against 4 against 8 disc-affected windows -- and
# `twinmacro` reported "OK no unexplained twin" on every one of them, because
# `StageNullAllWin` and `VerNTested` do not collapse to a common stem and
# never will.  A naming heuristic cannot find a pair that was never named
# alike.  So the pairs are DECLARED.
#
# SAME: two names for one quantity.  The values must agree.  These are
# load-bearing: three of them were different numbers when this table was
# written, and the arithmetic that made them agree is in `consist_v412.py`.
SAME = {
    #: ★ r27 merge (row 11): ONE QUANTITY.  Both are ALMA J1537's 218.873 GHz
    #: crossing's offset from OCS 18-17 in the star's frame, -15.17 km/s:
    #: `twostars_r27.py` takes it as the largest wide-list offset over the
    #: two objects' crossings, `r21_lines.py` as the Lupus-sightline species
    #: that reaches a crossing.  Declared SAME so the two cannot part.
    ('TwWideDvMax', 'XlLupNamedDv'):
        "ALMA J1537's 218.873 GHz crossing's offset from OCS, read once as the largest wide-list offset of the two-object table and once as the Lupus-sightline species reaching a crossing",
    #: ★★ r17, and the gate asked for a DECISION rather than a whitelist:
    #: this pair is ONE QUANTITY and belongs here, not in
    #: valuetwin.COINCIDENCE.  `pairs_v415.py` writes
    #: `VORB = (GMSUN * MSUN_MAX * AG) ** 0.25` with `AG = AGRID[0]`;
    #: `recurnull_v413.py` writes `vorb = (GMSUN * MSUN_MAX * _ab) ** 0.25`
    #: with `_ab = AGRID[0]`.  Same formula, same solar-mass bound (2.0),
    #: same drift-grid ceiling, two generators that do not read each other.
    #: Declaring it a coincidence would have hidden the one thing worth
    #: seeing -- that if either generator's ceiling or mass bound moved, the
    #: paper would print two orbital speeds for one orbit.
    ('TjVorbKms', 'WdOrbKms'):
        'the orbital speed of the tightest bound orbit consistent with the '
        'drift grid, computed from the same ceiling and the same 2 solar-'
        'mass bound by two generators',
    #: ★★ v4.23, AND THE GATE ASKED FOR A DECISION: this is ONE QUANTITY
    #: under two names, not a coincidence.  `anchor_r18.py:158` reads
    #: `NEAR = float(macro('WdNearKms'))` -- i.e. it re-publishes
    #: `recurnull_v413.py`'s own figure under a second name so that its own
    #: sentence can print it.  It became visible only this round, because
    #: `valuetwin` groups CITED macros and S5.6's new opening is the first
    #: text to cite `\WdNearKms`.  Declared SAME, so the two can never
    #: print different distances for the same nearest exceedance.
    # r37-I: ('AnNearKms', 'WdNearKms') deleted -- anchor_r18 (round 804) retired with the drifting-track reading (A1/D1)
    ('CsNWinCtrlVec', 'NWindows'):
        'every released window retains a full 512-position control ensemble',
    ('StageNullAllWin', 'NWindows'):
        'the stage-1 null runs over the whole released catalogue; the '
        'published 1614 was the survivor count of a star-blind window key',
    ('CsNCtrlTrig', 'NCtrlWinObs'):
        'the windows whose control maximum reaches the trigger, counted from '
        'the stored ensembles and from the released scalar column',
    ('StageNullEligible', 'NCtrlWinObs'):
        'the same count inside the stage-1 null; 447 against 455 was the '
        'same key defect',
    ('CsNCtrlTrigA', 'StageNullEligibleA'): 'the Class A part of it',
    ('CsNCrossFreq', 'AppMNCrossF'):
        'crossings carrying a released peak frequency',
    ('CsNCrossFreq', 'IfPopNCross'):
        'the same set: the crossings inside the released-frequency '
        'population the fractional-position test runs over',
    # GEN (v4.29 fold, E2 = (a)): \IfPopNCrossAll counts the CATALOGUE's crossing column, which the catalogue
    # publishes as \NCrossReleased; \NCross is the census, which differs from it by the field-repair delta
    # (statchain N8 closes the two through it).  Before the fold both were 56.
    ('IfPopNCrossAll', 'NCrossReleased'): 'every crossing in the catalogue',
    ('IfPopNCrossNoFreq', 'CsNCrossNoFreq'):
        'the crossings with no released frequency column',
    ('CsBpCoBlocksScreen', 'NStageOneBpicEb'):
        'beta Pic CO blocks in which the star also outranks every control',
    ('CsBpCoBlocks', 'BpicPanelNCo'):
        'beta Pic CO crossings, one per block, which is why the count of '
        'blocks and the count of plotted points are the same number',
    ('CsNDiscTen', 'StrNDiscWin'):
        'Class A windows whose control ring reaches the disc-stratum rule',
    # ★ ('CsNDiscFourteen', 'ScrNBright') IS REMOVED, ROUND 14.  The
    # anti-vacuity clause added to `declared()` below found it the moment it
    # was written: `\ScrNBright` has not existed since v4.12, when Ruling 1
    # took the 512-position rank out of the disposition chain and retired
    # `screencost_v410.py` with it -- there is no screen cost to publish, so
    # there is no second name for this count.  The declaration had been
    # silently skipped ever since, which is the difference between a check
    # that passes and a check that ran.  Either both names are written or the
    # declaration goes; this one goes.
    ('CsNRingFourteen', 'NsrBrightN'):
        'windows of EITHER class whose ring reaches 14 sigma',
    ('CsNRingFourteenB', 'StrNBrightB'):
        'the coarse-channel windows with a bright ring',
    ('CsNNoiseRing', 'StrNNoiseWin'):
        'Class A windows whose control ring is noise',
    ('CsNRankFirstA', 'NStageOneWin'):
        'windows where the star outranks every control AND crosses',
    ('CsNRankFirst', 'NsrFirstObs'):
        'windows where the star outranks every control, trigger or not',
    # ★★★★ ROUND 14.  THE CONFIRMATION SCOPE WAS STATED SIX TIMES IN TWO
    # MACRO FAMILIES THAT DISAGREED -- \ScSys* (28 / 32, round 410, from the
    # epoch split) against \ZdCor* (21 / 39, round 421, from the measured
    # epochs) -- and the stem heuristic above could not see it, because
    # `ScSysIndep` and `ZdCorIndep` do not collapse to a common stem.  That is
    # exactly the blindness the declared table exists for.  The cause was a
    # broken join: `epochs_v386.json` resolved the blocks the archive does not
    # index by `asdm_uid` through their member OUS, so 252 of 404 stamps are
    # shared and a system whose repeats sit in one scheduling unit had every
    # gap equal to zero.  Six generators now take the epoch from
    # `epochs_r14.py`, the two families agree, and these three pairs are what
    # keeps them agreeing.
    ('ScSysIndep', 'ZdCorIndep'):
        'Class A systems with an independently separated epoch, from the '
        'epoch split and from the measured epochs; one quantity determined '
        'twice and required to agree',
    ('ScSysNoConf', 'ZdCorNoConf'): 'the complement of it',
    ('RcConfSysDay', 'ZdConfSysCor'):
        'Class A systems observed again at the same frequency more than a '
        'day apart, from the recurrence generator and from the epoch fix',
    # ★★★★ ROUND 15, FOUND BY `valuetwin.py` AND NOT BY THIS GATE.  Three
    # families below are one quantity under several names, published by
    # different generators with unrelated name stems -- so neither the stem
    # heuristic above nor `synmacro` could see them, and this gate's own rule
    # that a same-stem group whose members AGREE is "harmless" is exactly
    # wrong for a twin: agreement today is what hides the divergence
    # tomorrow.  `valuetwin.py` groups cited macros by (printed value, unit
    # read from the use site) and reports the groups spanning more than one
    # generator; a group is resolved there only by being declared here, which
    # ENFORCES the equality, or by being declared a coincidence of two
    # different quantities.  These are the first kind.
    ('CvUnionA', 'UnionClassA'):
        'the Class A union bandwidth, computed by the coverage generator and '
        'by the hold-out calculator; the abstract and the conclusions print '
        'the first and the method section printed the second until round 15',
    ('CvUnionA', 'DnuA'):
        'the same Class A union, formed a third time by the frequency '
        'definitions; Sec. 1 prints this one and the abstract the first',
    ('DnuA', 'UnionClassA'): 'the third pairing of the same union',
    ('DnuAB', 'UnionGHz'):
        'the union bandwidth over both search classes, from the frequency '
        'definitions and from the survey statistics',
    ('DnuAB', 'FrMaskUnionGHz'):
        'the same union, formed a third time by the mask generator as the '
        'denominator of the mask cost',
    ('FrMaskUnionGHz', 'UnionGHz'): 'the third pairing of the same union',
    ('EirpNinetyMultA', 'SensMultA'):
        'the Class A ninety-per-cent recovery power in units of the trigger '
        'power: measured by the injection campaign and republished by the '
        'adopted-sensitivity round.  Both were printed -- Sec. 5.1 used one '
        'and Sec. 6.1 the other -- with no gate able to compare them, '
        'because no unit follows the macro at the second use site.  Only '
        'the first is printed now and the equality is enforced here',
}
# DIFFERENT: two names that look alike and are not.  No numeric assertion is
# made -- a coincidence of value is not an error, and a check that fires only
# when two independent numbers happen to agree is a check that can only fail
# on good data.  What IS required is that neither may be printed without its
# denominator, which is referee 1's closing minor point mechanised.
DENOM = {
    'CsNNoiseRing': 'NWinA',
    'CsNCtrlTrigA': 'NWinA',
    'CsNDiscTen': 'NWinA',
    'CsNDiscFourteen': 'NWinA',
    'CsNRankFirst': 'NWindows',
    'CsNCtrlTrig': 'NWindows',
    'CsNCrossFreq': 'NCross',
}
DIFFERENT_OK = {
    ('VerNTested', 'NWindows'):
        'the before/after rank comparison runs on the windows that have a '
        'row in BOTH exports under an order-free window-edge key, which is '
        '1645 of the 1651; the shortfall is a property of the earlier '
        'export and is stated in the appendix as such.',
}


def declared(vals, body):
    """The declared pairs: equal values where equality is claimed, and a
    denominator in the same sentence where distinctness is."""
    def norm(v):
        return re.sub(r'[\\,\s{}~]', '', v)

    bad = []
    for (a, b), why in sorted(SAME.items()):
        # ★★★ ANTI-VACUITY, ADDED ROUND 14.  This used to `continue` when
        # either member was absent from the layer, so a declared pair whose
        # second name had been retired was silently not compared -- a check
        # that cannot fail, which is this project's commonest defect and the
        # reason `citegate`'s G4 and `wordcase`'s W2/W3 exist.  A declared pair
        # that cannot be evaluated is now a FAILURE: either both names are
        # written, or the declaration should go.  `retire_macros.py` protects
        # every name declared here, for the same reason it protects the ones
        # `macrosyn.py` compares.
        if a not in vals or b not in vals:
            bad.append('SAME  \\%s / \\%s cannot be compared: %s is not in '
                       'the macro layer, so the declaration is vacuous  (%s)'
                       % (a, b, a if a not in vals else b, why))
            continue
        if norm(vals[a][0]) != norm(vals[b][0]):
            bad.append('SAME  \\%s = %s but \\%s = %s  (%s)'
                       % (a, vals[a][0], b, vals[b][0], why))
    flat = re.sub(r'\s+', ' ', body)
    for mac, den in sorted(DENOM.items()):
        if mac not in vals:
            continue
        hits = [m.start() for m in re.finditer(r'\\%s(?![A-Za-z])' % mac, flat)]
        if not hits:
            continue                      # not cited: nothing to qualify
        for h in hits:
            win = flat[max(0, h - 320):h + 320]
            if re.search(r'\\%s(?![A-Za-z])' % den, win):
                break
        else:
            bad.append('DENOM \\%s is printed without \\%s anywhere near it; '
                       'every denominator must be stated at first occurrence'
                       % (mac, den))
    return bad


def stem(name):
    s = name
    for p in PREFIXES:
        if s.startswith(p) and len(s) > len(p) + 1:
            s = s[len(p):]
            break
    for x in SUFFIXES:
        if s.endswith(x) and len(s) > len(x) + 1:
            s = s[:-len(x)]
            break
    return s.lower()


def _macro_files_tex_order(here):
    """★ v4.29 (Ruling R25): the macro files in the order TeX reads them -- the
    manuscript's own \input order -- then any file it does not \input, sorted.
    Last definition wins, as in TeX.  Filesystem order (the old glob) made the
    value of a twice-defined macro depend on the checkout."""
    _mains = glob.glob(os.path.join(here, 'technosignatures_*.tex'))
    assert len(_mains) == 1, ('expected one manuscript', _mains)
    _order = re.findall(r'\\input\{(?:numbers/)?(survey_numbers[A-Za-z0-9_]*)\}',
                        open(_mains[0], encoding='utf8', errors='ignore').read())
    _have = sorted(glob.glob(os.path.join(here, 'numbers/survey_numbers*.tex')))
    _rank = {_n: _i for _i, _n in enumerate(_order)}
    return sorted(_have, key=lambda _p: (
        _rank.get(os.path.basename(_p)[:-4], len(_rank)), os.path.basename(_p)))


def main():
    body = ''.join(open(f, encoding='utf8', errors='ignore').read()
                   for f in glob.glob('sections42/*.tex'))
    body = re.sub(r'(?<!\\)%.*', '', body)
    used = set(re.findall(r'\\([A-Za-z]{3,})', body))

    vals = {}
    for f in [_mgp for _mgp in _macro_files_tex_order('.') if '_drive' not in _mgp]:
        txt = open(f, encoding='utf8', errors='ignore').read()
        for m, v in re.findall(r'\\(?:new|renew|provide)command\*?\{\\([A-Za-z]+)\}\{([^}]*)\}', txt):
            vals[m] = (v.strip(), f)

    groups = {}
    for m in sorted(used & set(vals)):
        groups.setdefault(stem(m), []).append(m)

    def norm(v):
        return re.sub(r'[\\,\s{}~]', '', v)

    bad, noted = [], []
    for st, names in sorted(groups.items()):
        if len(names) < 2:
            continue
        seen = {}
        for nm in names:
            seen.setdefault(norm(vals[nm][0]), []).append(nm)
        if len(seen) < 2:
            continue                       # same value under two names: harmless
        key = tuple(sorted(names))
        reason = None
        for k, r in TWINS_OK.items():
            # A whitelisted group covers the pair if the names found are all in
            # it, OR if it is wholly contained in them.  The first direction
            # matters: a three-name group whose third member stops being cited
            # must not start failing.  That happened within an hour of this
            # gate being written, when a retirement pass dropped one member and
            # the remaining pair no longer matched the entry that explained it.
            if set(names) <= set(k) or set(k) <= set(names):
                reason = r
                break
        line = '  %-34s %s' % (st, '  '.join('%s=%s' % (n, vals[n][0]) for n in names))
        (noted if reason else bad).append((line, reason))

    decl = declared(vals, body)
    print('twinmacro: %d manuscript macros, %d stems with more than one name, '
          '%d declared pairs' % (len(used & set(vals)),
                                 sum(1 for g in groups.values() if len(g) > 1),
                                 len(SAME) + len(DENOM)))
    if decl:
        print('  FAIL declared pairs:')
        for line in decl:
            print('  ' + line)
    if noted:
        print('  whitelisted, differing for a stated reason:')
        for line, reason in noted:
            print(line + '\n      -- ' + reason)
    if bad:
        print('  FAIL two names for one quantity, with different values and no reason given:')
        for line, _ in bad:
            print(line)
        print('  Fix the stale one, or add the pair to TWINS_OK with a reason.')
    if bad or decl:
        sys.exit(1)
    print('  OK no unexplained twin, and every declared pair holds')


if __name__ == '__main__':
    main()
