#!/usr/bin/env python3
r"""fig_n4_r38.py -- Fig. N4, every comparison with chance as a forest plot (r38 S4, Glenn B.4 N4).  Round 3844.

THE QUESTION: do the stars cross the trigger more often than the empty sky in their
own fields, under every reading?  One row per row of Table 6 (the chance table): the
observed count (dot; the adopted reading in the accent colour), the expectation from
the control positions (tick) and its 90 per cent interval (bar), and P at the right.
Rows marked + are the 8 computable rule x field x mask combinations (dagger rows);
indented rows change one input of the row above; check-data rows follow the rule.

THE ROWS ARE READ FROM THE TABLE THE BUILD WRITES, NOT TYPED HERE.  The generator
parses the chance table fragment (TABLE below; v4.37: tab_chance_v437.tex, written by
yd_r37.py) row by row, takes each cell's MACRO NAME, and resolves it in the macro
layer -- so when round 38 (S1: A3/A4/A5; S2: the OCS row) changes, adds or deletes
rows of the table, the figure follows with no edit.  The table's own ordering and
indentation are kept.

THE INTERVAL.  For a row whose expectation macro \X has companion macros \XLo and
\XHi in the layer, or an entry {"X": ["Lo-macro", "Hi-macro"]} in the optional
forest_intervals_r38.json (for intervals published under other names, e.g. round-38
S1's block-resampled \Za... intervals), the bar is that interval.  Otherwise the bar is the central 90 per cent range of a Poisson count
with mean \X -- a PLACEHOLDER that understates the block-resampled spread, drawn
dashed and counted in \ZeFoNPoisson so the caption can say so (or the integrator can
require \ZeFoNPoisson = 0 before typesetting).
ASSERTED (drives 1-4 break one each)
  N4a every cell of every data row resolves in the macro layer (no row dropped)
  N4b the adopted row is the first row and its values are \CeObs, \CeExp, \CeProbNull
  N4c the dagger rows are the 8 combinations of rulegrid_r37.json, value for value
  N4d the smallest dagger P is rulegrid_r37.json's pmin
WRITES figures/chance_forest_r38.pdf, numbers/survey_numbers_round3844.tex
MUST FOLLOW yd_r37.py (round 3740, the table and rulegrid_r37.json) and every generator
of a macro the table prints (f2a_r37.py, chance_v414.py, ... and round-38 S1/S2).
Usage: fig_n4_r38.py [--table tab_chance_v437.tex] [--drive N]
"""
import json
import math
import os
import textwrap
import re
import sys

import numpy as np

import figs_r38 as F
from figs_r38 import ck, m, tv
import matplotlib.pyplot as plt          # noqa: E402
from matplotlib.lines import Line2D      # noqa: E402

TABLE = sys.argv[sys.argv.index('--table') + 1] if '--table' in sys.argv else 'tab_chance_full_r42.tex'   # r42-S2: every reading of s2_r42.py (r38-I: tab_chance_full_r38.tex)
SRC = open(F.path_in(TABLE)).read()
GRID = json.load(open(F.path_in('rulegrid_r37.json')))


def resolve_text(s):
    """A table label to plain figure text: macros by value, LaTeX to Unicode."""
    s = s.replace('$^\\dagger$', '\u2020').replace('\\quad', '').strip()
    s = re.sub(r'\\([A-Za-z]+)\{\}', lambda mm: F.plain(tv(mm.group(1))), s)
    s = re.sub(r'\$\\times\\([A-Za-z]+)\$', lambda mm: '\u00d7' + F.plain(tv(mm.group(1))), s)
    s = re.sub(r'\\([A-Za-z]+)', lambda mm: F.plain(tv(mm.group(1))) if F.has(mm.group(1)) else mm.group(0), s)
    s = s.replace('\\times', '\u00d7').replace('\\ge', '\u2265')   # r42-S2: the round-42 table's labels
    s = s.replace('\\,', ' ').replace('$', '').replace('7 m', '7 m').replace('12 m', '12 m')
    return s


def mval(cell):
    cell = cell.strip()
    mm = re.fullmatch(r'\\([A-Za-z]+)(?:\{\})?', cell)
    if not mm:
        return cell, None, None
    v = tv(mm.group(1))
    return mm.group(1), v, F.numval(v)


ROWS, bad, section = [], [], 0
body = SRC[SRC.index('\\hline', SRC.index('$P$')) + 6:]
for line in body.split('\n'):
    line = line.strip()
    if line.startswith('\\hline'):
        section += 1
        continue
    if '&' not in line:
        continue
    cells = [c.strip() for c in line.rstrip('\\').rstrip().rstrip('\\').split('&')]
    if len(cells) != 6:
        bad.append(line[:40])
        continue
    try:
        o, e, p = mval(cells[3]), mval(cells[4]), mval(cells[5])
    except KeyError as err:
        bad.append(str(err))
        continue
    ROWS.append(dict(raw=cells[0], indent=cells[0].startswith('\\quad'), dagger='\\dagger' in cells[0],
                     label=resolve_text(cells[0]), field=cells[1], mask=cells[2], section=section,
                     obs=o, exp=e, p=p))
if F.DRIVE == 1:
    bad.append('drive 1')
ck('N4a every data row of %s parses and every cell resolves' % TABLE, not bad and len(ROWS) >= 8,
   '%d rows; %s' % (len(ROWS), bad or 'all resolve'))
A = ROWS[0]
if F.DRIVE == 2:
    A = ROWS[1]
# r39-I (decision D-SIGN): the table is T1d's (t1d_family_r39.json): the adopted row is \QaDLrg*, the dagger rows its family
# r42-S2: the main reading is the standard rule with the pre-inspection mask (FREEZE_r42 F0-D2, s2_r42.py)
ck('N4b the main row is first: \\SrLrgPreObs, \\SrLrgPreExp, \\SrLrgPreP',
   (A['obs'][0], A['exp'][0], A['p'][0]) == ('SrLrgPreObs', 'SrLrgPreExp', 'SrLrgPreP') and 'main' in A['label'],
   '%s %s %s' % (A['obs'][1], A['exp'][1], A['p'][1]))
DG = [r for r in ROWS if r['dagger']]
gm = {}
_S2 = json.load(open(F.path_in('s2_r42.json')))     # r42-S2: the family of eight (4 rules x {pre-inspection, full})
_T1F = dict(family=_S2['readings'], family_min=dict(p=_S2['family_factor1']['min_p']))
_FNM = {'%s | %s' % (r, mk): 'Sr' + t + mt for r, t in (('largest cell | whole beam', 'Lrg'),
        ('largest cell | nearest field', 'Nar'), ('any cell, by window | whole beam', 'Win'),
        ('every cell | whole beam', 'Cell')) for mk, mt in (('pre-inspection mask', 'Pre'), ('full mask', 'Full'))}
for k, v in _T1F['family'].items():
    gm[(_FNM[k] + 'Obs', _FNM[k] + 'Exp', _FNM[k] + 'P')] = v
mis = []
for r in DG:
    key = (r['obs'][0], r['exp'][0], r['p'][0])
    g = gm.get(key)
    if F.DRIVE == 3 and r is DG[-1]:
        g = None
    if g is None or g['obs'] != r['obs'][2] or abs(g['exp'] - r['exp'][2]) > 0.051:
        mis.append(key)
ck('N4c the dagger rows are s2_r42.json\'s family of 8, value for value',
   len(DG) == len(gm) == 8 and not mis, '%d dagger rows; mismatched %s' % (len(DG), mis or 'none'))
pmin = min(r['p'][2] for r in DG) + (0.01 if F.DRIVE == 4 else 0.0)
_fpm = float(_T1F['family_min']['p'] if isinstance(_T1F['family_min'], dict) else _T1F['family_min'])
ck('N4d smallest dagger P = s2_r42 family minimum (as printed)', abs(pmin - _fpm) < 0.0006,
   '%.4f vs %.4f' % (pmin, _fpm))

# ------------------------------------------------------------------ intervals


def pois_q(mu, q):
    """Smallest n with Poisson CDF(n; mu) >= q."""
    c, k, t = 0.0, 0, math.exp(-mu)
    while True:
        c += t
        if c >= q - 1e-12:
            return k
        k += 1
        t *= mu / k


# optional map {expectation macro: [lo macro, hi macro]} for intervals published under other names (S1's \\Za...)
IMAP = {}
if os.path.exists(F.path_in('forest_intervals_r38.json')):
    IMAP = json.load(open(F.path_in('forest_intervals_r38.json')))
npois = 0
for r in ROWS:
    mu = r['exp'][2]
    lo, hi = (r['exp'][0] + 'Lo', r['exp'][0] + 'Hi') if r['exp'][0] else (None, None)
    if r['exp'][0] in IMAP:
        lo, hi = IMAP[r['exp'][0]]
    if lo and F.has(lo) and F.has(hi):
        r['ci'] = (F.numval(tv(lo)), F.numval(tv(hi)))
        r['ci_kind'] = 'resampled'
    elif mu is not None:
        r['ci'] = (pois_q(mu, 0.05), pois_q(mu, 0.95))
        r['ci_kind'] = 'poisson'
        npois += 1
m('ZeFoNRow', len(ROWS), 'rows drawn in Fig. N4 (= data rows of the chance table)')
m('ZeFoNPoisson', npois, 'rows whose interval is the Poisson placeholder (0 once S1 publishes \\XLo/\\XHi)')
m('ZeFoNDagger', len(DG), 'dagger rows (computable combinations)')

# ------------------------------------------------------------------ figure
F.style()
n = len(ROWS)
fig = plt.figure(figsize=(3.4, 0.75 + 0.15 * n))
ax = fig.add_axes([0.5, 0.1, 0.4, 0.88])
TR = ax.get_yaxis_transform()   # x in axes fraction, y in data
WRAP = 37
LX = -1.22                       # label column's left edge, in axes fractions
y, Y = 0.0, []
prev = 0
for r in ROWS:
    if r['section'] != prev:
        y += 0.6
        prev = r['section']
    nl = len(textwrap.wrap(r['label'], WRAP))
    y += 0.25 * (nl - 1)
    Y.append(y)
    y += 1.0 + 0.25 * (nl - 1)
XMIN, XMAX = 0.08, 70.0
for r, yy in zip(ROWS, Y):
    adopted = r is ROWS[0]
    col = F.ACCENT if adopted else F.BLUE
    if 'ci' in r:
        lo, hi = max(r['ci'][0], XMIN * 1.05), r['ci'][1]
        ax.plot([lo, hi], [yy, yy], color=F.GREY, lw=2.2 if r['ci_kind'] == 'resampled' else 1.4,
                ls='-' if r['ci_kind'] == 'resampled' else (0, (2, 1)), solid_capstyle='butt', zorder=2)
    if r['exp'][2] is not None:
        ax.plot([r['exp'][2]], [yy], marker='|', ms=7, mew=1.3, color=F.BLACK, zorder=3)
    if r['obs'][2] is not None:
        ax.plot([max(r['obs'][2], XMIN * 1.05)], [yy], marker='o', ms=4.0, color=col, mec='white', mew=0.4,
                zorder=4)
    lab = r['label']
    if r['dagger']:
        # r39-I round 4 (review E3 cosmetic): Table 5's wording and dagger position ('Largest cell, without SO\u2020')
        lab = lab.replace('\u2020', '').rstrip() + ''.join(t for t, ok in ((', nearest field', r['field'] == 'nearest field'),
                                       (', full mask', r['mask'] == 'full mask')) if ok) + '\u2020'
    lab = '\n'.join(textwrap.wrap(lab, WRAP, subsequent_indent='  '))
    if r['indent']:
        lab = '\n'.join('    ' + q for q in lab.split('\n'))
    ax.text(LX, yy, lab, transform=TR, fontsize=6.6, ha='left', va='center',
            color=F.ACCENT if adopted else '0.1', fontweight='bold' if adopted else 'normal')
    pv = r['p'][1]
    if pv and pv != '--':
        ax.text(1.03, yy, F.plain(pv).replace('$', ''), transform=TR, fontsize=6.6, ha='left', va='center')
ax.text(1.03, -0.9, '$P$', transform=TR, fontsize=7.0, ha='left', va='center')
ax.set_xscale('log')
ax.set_xlim(XMIN, XMAX)
ax.set_ylim(y - 0.4, -1.4)
ax.set_yticks([])
ax.grid(axis='y', visible=False)
ax.set_xticks([0.1, 1, 10, 50])
ax.set_xticklabels(['0.1', '1', '10', '50'])
ax.set_xlabel('unattributed crossings (or groups)')
# r38-I (review E2 m7): the legend says which intervals are which -- the Poisson range of the count given the
# expectation (dashed) and the block-resampled 90 per cent range of the expectation itself (solid, where published)
nres = sum(1 for r in ROWS if r.get('ci_kind') == 'resampled')
h = [Line2D([], [], ls='', marker='o', color=F.BLUE, ms=4), Line2D([], [], ls='', marker='|', color=F.BLACK, ms=7, mew=1.3)]
lb = ['observed', 'expected']
if npois:
    h.append(Line2D([], [], color=F.GREY, lw=1.4, ls=(0, (2, 1))))
    lb.append('90% range of a Poisson count')
if nres:
    h.append(Line2D([], [], color=F.GREY, lw=2.2, ls='-'))
    lb.append('90% range of the expectation (block resampling)')
m('ZeFoNResampled', nres, 'rows whose interval is the block-resampled range of the expectation')
ax.legend(h, lb, loc='upper right',
          bbox_to_anchor=(1.12, -0.075), ncol=2, frameon=False,
          fontsize=6.6, handlelength=1.3, borderpad=0.3, labelspacing=0.2, columnspacing=0.8)
F.save(fig, 'chance_forest_r38.pdf', 'col')
F.finish('numbers/survey_numbers_round3844.tex', 'Fig. N4, the comparison with chance')
