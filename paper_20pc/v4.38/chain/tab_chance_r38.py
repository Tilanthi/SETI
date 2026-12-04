#!/usr/bin/env python3
r"""tab_chance_r38.py -- r38-I: Table tab:chance (every comparison of the crossing count with chance), compact v4.38 form.
-> tab_chance_v437.tex (the fragment sections38/04_results.tex \inputs and fig_n4_r38.py draws; file name kept).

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


GRID = json.load(open(os.path.join(HERE, 'rulegrid_r37.json')))['grid']
G = [tuple(v['macros']) for v in GRID.values()]
GL = list(GRID)
DAG = '$^\\dagger$'
WB, NF, WS, WO = 'whole beam', 'nearest field', 'with SO', 'without SO'
ROWS = [
    ('Largest cell (adopted)' + DAG, WB, WS) + G[0],
    ('\\quad share of masked maxima pooled over windows', WB, WS, 'CeObs', 'CeExpPool', 'CeProbNullPool'),
    ('\\quad stellar rate per array', WB, WS, 'CeObs', 'ZaSrArrLrgExp', 'ZaSrArrLrgP'),
    ('\\quad 7\\,m windows only', WB, WS, 'FhSevPrimObs', 'FhSevPrimExp', 'FhSevPrimP'),
    ('\\quad 12\\,m windows only', WB, WS, 'FhTwlPrimObs', 'FhTwlPrimExp', 'FhTwlPrimP'),
    ('\\quad single-pointing windows', WB, WS, 'ZaSglLrgObs', 'ZaSglLrgExp', 'ZaSglLrgP'),
    ('\\quad mosaic windows', WB, WS, 'ZaMosLrgObs', 'ZaMosLrgExp', 'ZaMosLrgP'),
    ('Largest cell' + DAG, WB, WO) + G[1],
    ('Largest cell' + DAG, NF, WS) + G[2],
    ('Largest cell' + DAG, NF, WO) + G[3],
    ('Any cell' + DAG, WB, WS) + G[4],
    ('Any cell' + DAG, WB, WO) + G[5],
    ('Every cell' + DAG, WB, WS) + G[6],
    ('\\quad stellar rate per array', WB, WS, 'YdCellObs', 'ZaSrArrCellExp', 'ZaSrArrCellP'),
    ('\\quad 7\\,m windows only', WB, WS, 'FhSevCellObs', 'FhSevCellExp', 'FhSevCellP'),
    ('\\quad 12\\,m windows only', WB, WS, 'FhTwlCellObs', 'FhTwlCellExp', 'FhTwlCellP'),
    ('\\quad single-pointing windows', WB, WS, 'ZaSglCellObs', 'ZaSglCellExp', 'ZaSglCellP'),
    ('\\quad without the two line-primary windows', WB, WS, 'ZaXlCellObs', 'ZaXlCellExp', 'ZaXlCellP'),
    ('Every cell' + DAG, WB, WO) + G[7],
    ('Weaker cells only', WB, WS, 'AcStarSecN', 'AcSecExp', 'ZaSecP'),
    ('\\quad without the two line-primary windows', WB, WS, 'ZaXlSecObs', 'ZaXlSecExp', 'ZaXlSecP'),
    ('\\quad 7\\,m windows only', WB, WS, 'FhSevSecObs', 'FhSevSecExp', 'ZaSevSecP'),
    ('\\quad 12\\,m windows only', WB, WS, 'FhTwlSecObs', 'FhTwlSecExp', 'ZaTwlSecP'),
    None,
    ('Mask + OCS, outside the family: largest cell', WB, WS, 'ZbMoObs', 'ZbMoExp', 'ZbMoProb'),
    ('\\quad every cell', WB, WS, 'ZbMoCellObs', 'ZbMoCellExp', 'ZbMoCellP'),
    None,
    ('Check data: reserved blocks', WB, WS, 'CgHoObs', 'CgHoExp', 'CgHoProb'),
    ('Check data: later archival blocks', WB, WS, 'QxObsUnattr', 'QxLam', 'QxPGe'),
    ('Repeat windows (any cell above trigger)', WB, '--', 'WuNWinExc', 'WuExpWinCtrl', 'WuProbWinCtrl')]

#: the printed (compact) table: the essential readings the text quotes; the forest plot draws every row of ROWS
COMPACT = set(G) | {('FhSevPrimObs', 'FhSevPrimExp', 'FhSevPrimP'), ('FhTwlPrimObs', 'FhTwlPrimExp', 'FhTwlPrimP'),
                    ('CeObs', 'ZaSrArrLrgExp', 'ZaSrArrLrgP'), ('YdCellObs', 'ZaSrArrCellExp', 'ZaSrArrCellP'),
                    ('FhSevCellObs', 'FhSevCellExp', 'FhSevCellP'), ('FhTwlCellObs', 'FhTwlCellExp', 'FhTwlCellP'),
                    ('AcStarSecN', 'AcSecExp', 'ZaSecP'), ('ZaXlSecObs', 'ZaXlSecExp', 'ZaXlSecP'),
                    ('FhSevSecObs', 'FhSevSecExp', 'ZaSevSecP'), ('FhTwlSecObs', 'FhTwlSecExp', 'ZaTwlSecP'),
                    ('CgHoObs', 'CgHoExp', 'CgHoProb'), ('QxObsUnattr', 'QxLam', 'QxPGe'),
                    ('ZaSglLrgObs', 'ZaSglLrgExp', 'ZaSglLrgP'), ('ZaMosLrgObs', 'ZaMosLrgExp', 'ZaMosLrgP')}   # §3.1 cites them
# C1 dagger rows = the grid, in order
dag = [r[3:] for r in ROWS if r and DAG in r[0]]
if DRIVE == 1:
    dag = dag[1:] + dag[:1]
ck('C1 the dagger rows are rulegrid_r37.json\'s %d combinations, in order' % len(G), dag == G and len(G) == 8,
   '%d dagger rows' % len(dag))
# C2 every printed macro resolves once
bad = []
for r in ROWS:
    for nm in (r[3:] if r else ()):
        if len(layer(nm)) != 1:
            bad.append('%s:%d' % (nm, len(layer(nm))))
if DRIVE == 2:
    bad.append('drive2')
ck('C2 every macro the table prints has exactly one value in the layer', not bad, ', '.join(bad[:6]) or 'all')
# C3 per-array rows = the v4.37 x1.102 rows at print precision (S1 A4(2): identical where printed)
c3 = [(tv('ZaSrArrLrgExp'), tv('CeExpNear')), (tv('ZaSrArrLrgP'), tv('CeProbNear')),
      (tv('ZaSrArrCellExp'), tv('AcExpCellNear')), (tv('ZaSrArrCellP'), tv('AcProbCellNear'))]
if DRIVE == 3:
    c3[0] = ('0', c3[0][1])
ck('C3 stellar rate per array = the v4.37 x\\CeNear rows at print precision (S1 A4(2))',
   all(float(a) == float(b) for a, b in c3), str(c3))
# C4 weaker-cell row
c4 = [(tv('AcStarSecN'), tv('YdSixN')), (tv('AcSecExp'), tv('YdSecExp')), (tv('ZaSecP'), tv('AcProbSec'))]
if DRIVE == 4:
    c4[2] = ('0.5', c4[2][1])
ck('C4 weaker cells: \\AcStarSecN = \\YdSixN, \\AcSecExp = \\YdSecExp, block-resampled \\ZaSecP = \\AcProbSec',
   all(float(a) == float(b) for a, b in c4), str(c4))

if FAIL:
    print('\nFAILED: %s' % ', '.join(FAIL))
    sys.exit(1)
if DRIVE is not None:
    print('tab_chance_r38: drive %d passed every check -- it did NOT fire' % DRIVE)
    sys.exit(0)
T = ['% GENERATED by tab_chance_r38.py (r38-I; was yd_r37.py) -- do not hand-edit.  Values by macro name; '
     'dagger rows = rulegrid_r37.json.',
     '\\begin{tabular}{@{}lllrrr@{}}', '\\hline',
     'Reading & Field & Mask & $N_{\\rm obs}$ & $\\bar N$ & $P$ \\\\', '\\hline']
for r in ROWS:
    if r is None:
        T.append('\\hline')
        continue
    mask = r[2] + (' + OCS' if r[0].startswith('Mask + OCS') or (r[0] == '\\quad every cell') else '')
    T.append('%s & %s & %s & %s \\\\' % (r[0], r[1], mask, ' & '.join('\\' + nm for nm in r[3:])))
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
     'Reading & $N_{\\rm obs}$ & $\\bar N$ & $P$ \\\\', '\\hline']
_missing = []
for r in ROWS:
    if r is None:
        if C[-1] != '\\hline':
            C.append('\\hline')
        continue
    if r[3:] not in COMPACT:
        continue
    lab = r[0].replace(DAG, '')
    lab += _ab[r[1]] + (', without SO' if r[2] == WO else '') + (DAG if DAG in r[0] else '')
    C.append('%s & %s \\\\' % (lab, ' & '.join('\\' + nm for nm in r[3:])))
_kept = [tuple(x.split(' & ')[1:]) for x in C if ' & ' in x]
ck('C5 the compact table keeps the 8 dagger readings and every reading listed in COMPACT',
   all(c in [r[3:] for r in ROWS if r] for c in COMPACT) and sum(1 for x in C if DAG in x) == 8,
   '%d rows' % (len(_kept) - 1))
if FAIL:
    print('\nFAILED: %s' % ', '.join(FAIL))
    sys.exit(1)
C += ['\\hline', '\\end{tabular}']
open(OUT, 'w').write('\n'.join(C) + '\n')
print('tab_chance_r38: %d readings -> tab_chance_full_r38.tex, %d -> tab_chance_v437.tex'
      % (sum(1 for r in ROWS if r), len(_kept) - 1))
