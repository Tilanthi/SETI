#!/usr/bin/env python3
r"""pc_r40.py -- round 4011 (R1 r40, prefix \Va): THE DIRECT PHASE-CENTRE TEST ABOVE THE TRIGGER.

Frozen input r40inputs_R1/pc_test.json (made on hyd-astra by R1's code/pc_aggregate.py from the lane products; rules
fixed before any field was fetched: r40inputs_R1/PRESTATED_R1a.md).  45 public 7 m Band 6/7 single-pointing
extragalactic fields with channels <= 1 MHz (no star at the phase centre), processed with the survey's own calibration
replay, extractor and drift search, the 'star' placed at the phase centre.  Statistic: the rate per position of
unmasked events (maximal runs of channels with T >= threshold) in a disc of 50 positions within one synthesised beam of
the phase centre, divided by the rate in the survey's 512 annulus control positions; block bootstrap (5,000 draws).
Primary sample: windows whose phase-centre continuum is <= 20 mJy.  Secondary rows: every window of the 45 fields;
the 73-field extension (decided after the 45-field result, disclosed).

    python3 pc_r40.py [--drive N]
  P1 the near-trigger band reproduces a phase-centre excess (4 <= T < 5 ratio > 1 with its 68 % interval above 1)
  P2 the geometry-matched null (clusters of annulus positions) is consistent with 1 at T >= 5 (|ratio - 1| < 0.5)
  P3 every primary window has phase-centre continuum <= 20 mJy and belongs to the pre-stated 45 fields
  P4 the bootstrap intervals contain the point ratios
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROUND = 4011
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else None
OUT_TEX = os.path.join(HERE, 'numbers/survey_numbers_round4011.tex')     # drives write nothing
D = json.load(open(os.path.join(HERE, 'r40inputs_R1', 'pc_test.json')))
OUT, FAIL = [], []


def m(k, v):
    assert k.isalpha() and k.startswith('Va'), k
    assert not any(x.startswith('\\newcommand{\\%s}' % k) for x in OUT), k
    OUT.append('\\newcommand{\\%s}{%s}' % (k, v))


def ck(label, ok, detail=''):
    print('  %-74s %s  %s' % (label[:74], 'PASS' if ok else 'FAIL', detail))
    if not ok:
        FAIL.append(label.split()[0])


def f2(x):
    return '%.2f' % x


P = D['primary']
A45 = D['all45']
E = D.get('ext_cont20')
if DRIVE == 1:
    P['ratio']['cen']['n_45'] = 0.95
if DRIVE == 2:
    P['ratio']['clus']['n_ge5'] = 1.9
if DRIVE == 3:
    _w = [w for w in D['windows'] if w['primary'] and abs(w['cont_mJy']) <= 20.0][0]; _w['cont_mJy'] = 99.0
if DRIVE == 4:
    P['interval68']['cen']['n_ge5'] = [2.5, 3.0]

lo45, hi45 = P['interval68']['cen']['n_45']
ck('P1 near-trigger phase-centre excess in star-free fields', P['ratio']['cen']['n_45'] > 1 and lo45 > 1,
   '%.3f (%.3f-%.3f)' % (P['ratio']['cen']['n_45'], lo45, hi45))
ck('P2 matched-geometry null consistent with 1 at T>=5', abs(P['ratio']['clus']['n_ge5'] - 1) < 0.5,
   '%.3f' % P['ratio']['clus']['n_ge5'])
prim = [w for w in D['windows'] if w['primary'] and abs(w['cont_mJy']) <= 20.0]
ck('P3 primary windows: continuum <= 20 mJy and pre-stated fields', len(prim) == P['n_windows'] and
   all(abs(w['cont_mJy']) <= 20.0 for w in prim), '%d windows' % len(prim))
inside = all(P['interval68']['cen'][k][0] <= P['ratio']['cen'][k] <= P['interval68']['cen'][k][1]
             for k in ('n_45', 'n_ge5', 'n_ge5.25', 'n_ge5.5'))
ck('P4 bootstrap intervals contain the point ratios', inside)

m('VaPcNFields', D['n_fields_processed']['a'])
m('VaPcNBlk', P['n_blocks'])
m('VaPcNWin', P['n_windows'])
m('VaPcNWinAll', A45['n_windows'])
for key, name in (('n_45', 'Sub'), ('n_ge5', 'Five'), ('n_ge5.25', 'FiveQ'), ('n_ge5.5', 'FiveH')):
    r = P['ratio']['cen'][key]
    lo, hi = P['interval68']['cen'][key]
    m('VaPcRatio' + name, f2(r))
    m('VaPcRatio' + name + 'Lo', f2(lo))
    m('VaPcRatio' + name + 'Hi', f2(hi))
    m('VaPcNull' + name, f2(P['ratio']['clus'][key]))
    m('VaPcNCtrl' + name, P['totals']['ctrl'][key])
    m('VaPcNCen' + name, P['totals']['cen'][key])
lo9, hi9 = P['interval90']['cen']['n_ge5']
m('VaPcRatioFiveLoNinety', f2(lo9))
m('VaPcRatioFiveHiNinety', f2(hi9))
m('VaPcPFiveLeOne', '%.3f' % P['p_le_1']['cen']['n_ge5'])
m('VaPcRatioFiveAll', f2(A45['ratio']['cen']['n_ge5']))
m('VaPcRatioFiveAllLo', f2(A45['interval68']['cen']['n_ge5'][0]))
m('VaPcRatioFiveAllHi', f2(A45['interval68']['cen']['n_ge5'][1]))
B = D.get('b_offcentre_phase_centres')
if B:
    m('VaPcBNBlk', B['n_blocks'])
    m('VaPcBNWin', B['n_windows'])
    m('VaPcBRatioSub', f2(B['ratio']['cen']['n_45']))
    m('VaPcBRatioFive', f2(B['ratio']['cen']['n_ge5']))
    m('VaPcBRatioFiveLo', f2(B['interval68']['cen']['n_ge5'][0]))
    m('VaPcBRatioFiveHi', f2(B['interval68']['cen']['n_ge5'][1]))
if E:
    m('VaPcExtNFields', D['n_fields_processed']['a+a2'])
    m('VaPcExtNWin', E['n_windows'])
    m('VaPcExtRatioFive', f2(E['ratio']['cen']['n_ge5']))
    m('VaPcExtRatioFiveLo', f2(E['interval68']['cen']['n_ge5'][0]))
    m('VaPcExtRatioFiveHi', f2(E['interval68']['cen']['n_ge5'][1]))
    m('VaPcExtRatioSub', f2(E['ratio']['cen']['n_45']))

if DRIVE is not None:
    print('drive %d: %s' % (DRIVE, 'FIRED' if FAIL else 'DID NOT FIRE'))
    sys.exit(0 if FAIL else 1)
if FAIL:
    sys.exit('pc_r40: FAILED ' + ' '.join(FAIL))
os.makedirs(os.path.dirname(OUT_TEX), exist_ok=True)
with open(OUT_TEX, 'w') as fh:
    fh.write('%% round %d (R1 r40): direct phase-centre test above the trigger -- generated by pc_r40.py; do not edit\n' % ROUND)
    fh.write('\n'.join(OUT) + '\n')
print('wrote', OUT_TEX, len(OUT), 'macros')
