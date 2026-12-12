#!/usr/bin/env python3
r"""tab_chance_r38.py -- r38-I: Table tab:chance (every comparison of the crossing count with chance), compact v4.38 form.
-> tab_chance_v437.tex (the fragment sections42/04_results.tex \inputs and fig_n4_r38.py draws; file name kept).

Until v4.37 yd_r37.py (round 3740) wrote this fragment.  Round 38 adds rows whose macros are generated AFTER round 3740
(r38-S1 za3_r38.py round 3810: block-resampled weaker cells, the two line-primary windows left out, stellar rate per
array, single pointings / mosaics; r38-S2 maskocs_r38.py round 3821: the adopted mask + OCS), so the table is written
here, after those generators, and yd_r37.py no longer writes it.  Changes against v4.37 (plan Part B.5 "T6 compact",
A3, A4(2), A5, A8; coordinator rulings R1, R2, R4):
  * "stellar rate x1.102" rows -> "stellar rate per array" (same printed values, S1 A4(2): \ZaSrArr*);
  * weaker cells: P from the block resampling with the control rate re-estimated (\ZaSecP; S1 A3), the two
    line-primary windows left out (\ZaXlSec*), per array with its own control rate (\ZaSevSecP, \ZaTwlSecP);
  * every cell without the two line-primary windows (\ZaXlCell*);
  * single-pointing and mosaic windows (S1 A5: \ZaSgl*, \ZaMos*);
  * the adopted mask + OCS (S2), in its own block, labelled as outside the family of the 8 dagger readings;
  * dropped: "N noisiest windows removed" (its statement is in the text) and "Coarse windows" (no count).
The 8 dagger rows are exactly rulegrid_r37.json's combinations (yd_r37.py), macro for macro.

ASSERTIONS (--drive N; a drive writes nothing):
  C1 the dagger rows are rulegrid_r37.json's 8 combinations, in its order                          (drive 1)
  C2 every macro the table prints has exactly one value in the macro layer                        (drive 2)
  C3 the per-array rows reproduce the v4.37 x1.102 rows at print precision (\CeExpNear, \AcExpCellNear) (drive 3)
  C4 the weaker-cell rows: \AcStarSecN = \YdSixN, \AcSecExp = \YdSecExp, \ZaSecP = \AcProbSec  (drive 4)
    python3 tab_chance_r38.py [--drive N]
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else None
FAIL = []
OUT = os.path.join(HERE, 'tab_chance_v437.tex')
OUT_FULL = os.path.join(HERE, 'tab_chance_full_r38.tex')


def ck(label, ok, detail=''):
    print('  %-80s %s  %s' % (label[:80], 'PASS' if ok else 'FAIL', detail))
    if not ok:
        FAIL.append(label.split()[0])


_LAYER = None


def layer(name):
    """every distinct value of \\name in numbers/survey_numbers_round*.tex (drive files excluded)"""
    global _LAYER
    if _LAYER is None:
        _LAYER = {}
        pat = re.compile(r'\\(?:new|renew|provide)command\{\\([A-Za-z]+)\}\{((?:[^{}]|\{[^{}]*\})*)\}')
        nd = os.path.join(HERE, 'numbers')
        for f in sorted(os.listdir(nd)):
            if f.startswith('survey_numbers') and f.endswith('.tex') and '_drive' not in f and 'draft' not in f:
                for k, v in pat.findall(open(os.path.join(nd, f), errors='ignore').read()):
                    if v:
                        _LAYER.setdefault(k, set()).add(v)
    return _LAYER.get(name, set())


def tv(name):
    v = layer(name)
    assert len(v) == 1, (name, sorted(v))
    return next(iter(v))


# r39-I (decision D-SIGN; T1d round 3915): every reading on the D-SIGN window basis -- the windows whose spectrum is the
# star's ('as published' R >= 0.9 + 're-extracted'), both sides; 'limit divided by response' and excluded windows leave
# both sides.  The 8 dagger rows are t1d_family_r39.json's family, macro for macro; the round-38 rows that T1d did not
# recompute on this basis (single-pointing / mosaic split, every cell without the line-primary windows, mask + OCS)
# are dropped; the check-data rows are separate data sets outside the main-sample window basis (not D-SIGN audited).
FAM = json.load(open(os.path.join(HERE, 't1d_family_r39.json')))['family']
_FN = {'largest | whole beam | with SO': ('QaDLrgObs', 'QaDLrgExp', 'QaDLrgP'),
       'largest | whole beam | without SO': ('QaDLrgNoSOObs', 'QaDLrgNoSOExp', 'QaDLrgNoSOP'),
       'largest | nearest field | with SO': ('QaDNarObs', 'QaDNarExp', 'QaDNarP'),
       'largest | nearest field | without SO': ('QaDNarNoSOObs', 'QaDNarNoSOExp', 'QaDNarNoSOP'),
       'any cell | whole beam | with SO': ('QaDWinObs', 'QaDWinExp', 'QaDWinP'),
       'any cell | whole beam | without SO': ('QaDWinNoSOObs', 'QaDWinNoSOExp', 'QaDWinNoSOP'),
       'every cell | whole beam | with SO': ('QaDCellObs', 'QaDCellExp', 'QaDCellP'),
       'every cell | whole beam | without SO': ('QaDCellNoSOObs', 'QaDCellNoSOExp', 'QaDCellNoSOP')}
G = [_FN[k] for k in _FN]
DAG = '$^\\dagger$'
WB, NF, WS, WO = 'whole beam', 'nearest field', 'with SO', 'without SO'
# r41-K2 (Claude 6 + ChatGPT): the phase-centre rows scale the 7 m expectation by the factor measured in the pre-stated
#   STAR-FREE 7 m fields below the trigger (\KbSfRatio, drawn per simulation from its block bootstrap; k2_r41.py from
#   r3_c1_r40.json 'star_free'); the in-star-field factor (1.23, \VcPc*) is a consistency check given in the text.
ROWS = [
    ('Largest group (adopted)' + DAG, WB, WS) + G[0],
    ('\\quad expectation scaled per array', WB, WS, 'QaDLrgObs', 'QaDSrLrgExp', 'QaDSrLrgP'),
    ('\\quad phase-centre ratio', WB, WS, 'QaDLrgObs', 'KbSfLrgExp', 'KbSfLrgP'),   # r40-I (R3 C1): 7 m scaled by the resampled phase-centre ratio
    ('\\quad 7\\,m windows only', WB, WS, 'QaDSevLrgObs', 'QaDSevLrgExp', 'QaDSevLrgP'),
    ('\\quad 12\\,m windows only', WB, WS, 'QaDTwlLrgObs', 'QaDTwlLrgExp', 'QaDTwlLrgP'),
    ('Largest group' + DAG, WB, WO) + G[1],
    ('\\quad phase-centre ratio', WB, WO, 'QaDLrgNoSOObs', 'KbSfLrgNoSOExp', 'KbSfLrgNoSOP'),
    ('Largest group' + DAG, NF, WS) + G[2],
    ('\\quad phase-centre ratio', NF, WS, 'QaDNarObs', 'KbSfNarExp', 'KbSfNarP'),
    ('Largest group' + DAG, NF, WO) + G[3],
    ('\\quad phase-centre ratio', NF, WO, 'QaDNarNoSOObs', 'KbSfNarNoSOExp', 'KbSfNarNoSOP'),
    ('Any group' + DAG, WB, WS) + G[4],
    ('\\quad phase-centre ratio', WB, WS, 'QaDWinObs', 'KbSfWinExp', 'KbSfWinP'),
    ('Any group' + DAG, WB, WO) + G[5],
    ('\\quad phase-centre ratio', WB, WO, 'QaDWinNoSOObs', 'KbSfWinNoSOExp', 'KbSfWinNoSOP'),
    ('Every group' + DAG, WB, WS) + G[6],
    ('\\quad expectation scaled per array', WB, WS, 'QaDCellObs', 'QaDSrCellExp', 'QaDSrCellP'),
    ('\\quad phase-centre ratio', WB, WS, 'QaDCellObs', 'KbSfCellExp', 'KbSfCellP'),   # r40-I (R3 C1): ratio drawn per simulation (was the fixed 1.23 of t1d_family_r39)
    ('\\quad 7\\,m windows only', WB, WS, 'QaDSevCellObs', 'QaDSevCellExp', 'QaDSevCellP'),
    ('\\quad 12\\,m windows only', WB, WS, 'QaDTwlCellObs', 'QaDTwlCellExp', 'QaDTwlCellP'),
    ('Every group' + DAG, WB, WO) + G[7],
    ('\\quad phase-centre ratio', WB, WO, 'QaDCellNoSOObs', 'KbSfCellNoSOExp', 'KbSfCellNoSOP'),
    ('Secondary peaks only', WB, WS, 'QaObs', 'QaExp', None),
    ('\\quad without the %s windows whose crossing is a line' % json.load(open(os.path.join(HERE, 't1_wc_r39.json')))['macros']['QaXlNWinWord']['value'], WB, WS, 'QaXlObs', 'QaXlExp', None),   # r40-I final: count by macro (three with the Lupus star)
    ('\\quad 7\\,m windows only', WB, WS, 'QaSevObs', 'QaSevExp', None),
    ('\\quad 12\\,m windows only', WB, WS, 'QaTwlObs', 'QaTwlExp', None),
    ('\\quad expectation scaled per array', WB, WS, 'QaObs', 'XfWkSrExp', None),
    ('\\quad phase-centre ratio', WB, WS, 'QaObs', 'KbSfWkExp', None),   # r41-K2: was XfWkPc (in-star-field 1.23)   # r39-I round 4 (ruling U1): i39_extra_r39.py
    ('Second unattributed group, crossing windows', WB, WS, 'QaCondStarK', 'QaCondExp', 'QaCondP'),   # r39-I round 4 (U1): t1_nz_r39.py, Fisher
    None,
    ('Check data: reserved blocks', WB, WS, 'CgHoObs', 'CgHoExp', 'CgHoProb'),
    ('Check data: blocks added later', WB, WS, 'QxObsUnattr', 'QxLam', 'QxPGe'),
    ('Repeat windows (any group above trigger)', WB, '--', 'QaDWuNWinExc', 'QaDWuExp', 'QaDWuP')]

#: the printed (compact) table: every row but the repeat-window row (its statement is in the text)
# r41-I (F1 G4): the printed table keeps nine readings (the adopted count and every group, each with its
#   phase-centre row, the 7 m every-group row, the secondary peaks, the second-group test and the two check data
#   sets); every reading stays in tab_chance_full_r38.tex (Fig. 9) and the data record
COMPACT = {('QaDLrgObs', 'QaDLrgExp', 'QaDLrgP'), ('QaDLrgObs', 'KbSfLrgExp', 'KbSfLrgP'),
           ('QaDCellObs', 'QaDCellExp', 'QaDCellP'), ('QaDCellObs', 'KbSfCellExp', 'KbSfCellP'),
           ('QaDSevCellObs', 'QaDSevCellExp', 'QaDSevCellP'), ('QaObs', 'QaExp', None),
           ('QaCondStarK', 'QaCondExp', 'QaCondP'), ('CgHoObs', 'CgHoExp', 'CgHoProb'),
           ('QxObsUnattr', 'QxLam', 'QxPGe')}
# C1 dagger rows = T1d's family of eight, and each printed value is T1d's number at print precision
dag = [r[3:] for r in ROWS if r and DAG in r[0]]
if DRIVE == 1:
    dag = dag[1:] + dag[:1]
_c1 = []
for (k, v), trip in zip(sorted(FAM.items(), key=lambda kv: list(_FN).index(kv[0])), dag):
    if _FN.get(k) != trip or int(tv(trip[0])) != v['obs'] or abs(float(tv(trip[1])) - v['exp']) > 0.051:
        _c1.append(k)
ck('C1 the dagger rows are t1d_family_r39.json\'s %d readings, in order, values at print precision' % len(FAM),
   not _c1 and len(dag) == 8 == len(FAM), '%d dagger rows; %s' % (len(dag), _c1 or 'all agree'))
# C2 every printed macro resolves once
bad = []
for r in ROWS:
    for nm in (r[3:] if r else ()):
        if nm is None:          # r42-S2 step 8: a secondary-peak row prints no P
            continue
        if len(layer(nm)) != 1:
            bad.append('%s:%d' % (nm, len(layer(nm))))
if DRIVE == 2:
    bad.append('drive2')
ck('C2 every macro the table prints has exactly one value in the layer', not bad, ', '.join(bad[:6]) or 'all')
# C3 the adopted row counts T7's unattributed crossings at the stars (D-SIGN tallies)
c3 = [(tv('QaDLrgObs'), tv('XcDCrossUnattr'))]
if DRIVE == 3:
    c3[0] = ('0', c3[0][1])
ck('C3 adopted N_obs = \\XcDCrossUnattr (t7_dsign_r39.py)', all(int(a) == int(b) for a, b in c3), str(c3))
# C4 weaker-cell row
import t1d_basis_r39 as _DB  # noqa: E402  r40-I pass 2b: + the weaker cells of the windows read again at the star
c4 = [(tv('QaObs'), str(int(tv('YdSixN')) + _DB.reext_new_weaker()))]
if DRIVE == 4:
    c4[0] = ('5', c4[0][1])
ck("C4 weaker cells: QaObs = YdSixN + the weaker cells of the re-extracted windows",
   all(int(a) == int(b) for a, b in c4), str(c4))

if FAIL:
    print('\nFAILED: %s' % ', '.join(FAIL))
    sys.exit(1)
if DRIVE is not None:
    print('tab_chance_r38: drive %d passed every check -- it did NOT fire' % DRIVE)
    sys.exit(0)
T = ['% GENERATED by tab_chance_r38.py (r38-I; r39-I: D-SIGN rows of t1d_family_r39.py) -- do not hand-edit.  Values by '
     'macro name; dagger rows = t1d_family_r39.json.',
     '\\begin{tabular}{@{}lllrrr@{}}', '\\hline',
     'Way of counting & Field & Mask & $N_{\\rm obs}$ & $\\bar N$ & $P$ \\\\', '\\hline']
for r in ROWS:
    if r is None:
        T.append('\\hline')
        continue
    mask = r[2] + (' + OCS' if r[0].startswith('Mask + OCS') or (r[0] == '\\quad every cell') else '')
    T.append('%s & %s & %s & %s \\\\' % (r[0], r[1], mask, ' & '.join(('\\' + nm) if nm else '--' for nm in r[3:])))
T += ['\\hline', '\\end{tabular}']
# r38-I round 2 (review E2: the table repeats the forest plot): EVERY reading goes to tab_chance_full_r38.tex, which
# Fig. 8 (fig_n4_r38.py) draws and nothing typesets; the printed table tab_chance_v437.tex keeps the essential
# readings (COMPACT below) in four columns, field and mask folded into the reading's name.
T[0] = T[0].replace('-- do not hand-edit.', '-- do not hand-edit.  ALL readings, drawn by fig_n4_r38.py; not typeset.')
open(OUT_FULL, 'w').write('\n'.join(T) + '\n')
_ab = {WB: '', NF: ', nearest field'}
C = ['% GENERATED by tab_chance_r38.py (r38-I) -- do not hand-edit.  The essential readings; every reading is in '
     'tab_chance_full_r38.tex (Fig. 8).',
     '\\begin{tabular}{@{}lrrr@{}}', '\\hline',
     'Way of counting & $N_{\\rm obs}$ & $\\bar N$ & $P$ \\\\', '\\hline']
_missing = []
for r in ROWS:
    if r is None:
        if C[-1] != '\\hline':
            C.append('\\hline')
        continue
    if r[3:] not in COMPACT:
        continue
    lab = r[0].replace(DAG, '')
    if not lab.startswith('\\quad'):   # r40-I: an indented row changes one input of the row above; its field/mask are that row's
        lab += _ab[r[1]] + (', without SO' if r[2] == WO else '')
    lab += DAG if DAG in r[0] else ''
    C.append('%s & %s \\\\' % (lab, ' & '.join(('\\' + nm) if nm else '--' for nm in r[3:])))
_kept = [tuple(x.split(' & ')[1:]) for x in C if ' & ' in x]
ck('C5 the compact table keeps exactly the readings listed in COMPACT, dagger marks included',
   all(c in [r[3:] for r in ROWS if r] for c in COMPACT) and len(_kept) - 1 == len(COMPACT)
   and sum(1 for x in C if DAG in x) == sum(1 for r in ROWS if r and DAG in r[0] and r[3:] in COMPACT),
   '%d rows' % (len(_kept) - 1))
if FAIL:
    print('\nFAILED: %s' % ', '.join(FAIL))
    sys.exit(1)
C += ['\\hline', '\\end{tabular}']
open(OUT, 'w').write('\n'.join(C) + '\n')
print('tab_chance_r38: %d readings -> tab_chance_full_r38.tex, %d -> tab_chance_v437.tex'
      % (sum(1 for r in ROWS if r), len(_kept) - 1))
