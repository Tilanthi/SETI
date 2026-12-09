#!/usr/bin/env python3
r"""fig_n1_r38.py -- Fig. N1, the selection function (r38 S4, Glenn B.3 Sec. 2.1 / B.4 N1).  Round 3841.

THE QUESTION: which stars did the archive let us search, compared with all the
stars in the volume?  One bar per row of the former Table 1: the searched
fraction divided by the Gaia fraction (log scale; 1 = unbiased), grouped by
distance, colour class and the two other axes (confirmed planet hosts, white
dwarfs), with the counts behind each ratio written beside the bar.  The
planet-host row's reference is the ALMA-covered work list, as in Table 1
(Gaia carries no planet information); the bar says so.

INPUT  selfunc_rows_r38.json, written by selfunc_v411.py beside tab_selection_v437.tex
       from the same variables (r38 S4 patch: rows as data, no new number).
ASSERTED (drives 1-3 break one each)
  N1a every ratio recomputes from its counts and equals the printed Table 1 ratio
      string (the JSON row and tab_selection_v437.tex agree row by row)
  N1b the distance and colour groups each sum to their denominators
  N1c the searched-star count is \SfNStar and the Gaia count \SfCensusN
WRITES figures/selection_r38.pdf, numbers/survey_numbers_round3841.tex
MUST FOLLOW selfunc_v411.py.
Usage: fig_n1_r38.py [--drive N]
"""
import json
import re

import numpy as np

import figs_r38 as F
from figs_r38 import ck, m, tv
import matplotlib                         # noqa: E402
import matplotlib.ticker                  # noqa: E402
import matplotlib.pyplot as plt          # noqa: E402

J = json.load(open(F.path_in('selfunc_rows_r38.json')))
ROWS = J['rows']
if F.DRIVE == 1:
    ROWS[0]['searched'] += 1
TAB = open(F.path_in(J['table'])).read()


def lab(s):
    s = s.replace('\\,', ' ').replace('--', '–').replace('\\le', '\\leq')
    return s


bad = []
for r in ROWS:
    x = (r['searched'] / r['searched_den']) / (r['gaia'] / r['gaia_den'])
    r['x'] = x
    if '%.1f' % x != r['ratio']:
        bad.append('%s recomputes %.2f, printed %s' % (r['label'], x, r['ratio']))
    # the same row of the printed table: label & n (pct) & n (pct) & ratio
    cell = re.escape(r['label']) if r['group'] != 'other' else \
        ('Confirmed planet hosts' if r['label'] == 'planet hosts' else 'White dwarfs')
    mm = re.search(r'\\quad %s[^&]*&[^&]*&[^&]*& ([0-9.]+) \\\\' % cell, TAB)
    if not mm or mm.group(1) != r['ratio']:
        bad.append('%s not printed as %s in %s' % (r['label'], r['ratio'], J['table']))
ck('N1a every ratio recomputes from its counts and is the ratio Table 1 prints', not bad, bad or '%d rows' % len(ROWS))
gs = {}
for r in ROWS:
    if r['group'] in ('distance', 'colour'):
        g = gs.setdefault(r['group'], [0, 0, r['searched_den'], r['gaia_den']])
        g[0] += r['searched']
        g[1] += r['gaia']
if F.DRIVE == 2:
    gs['colour'][0] += 1
ck('N1b distance and colour groups sum to their denominators',
   all(g[0] == g[2] and g[1] == g[3] for g in gs.values()), gs)
nst = J['n_searched_stars'] + (1 if F.DRIVE == 3 else 0)
ck('N1c searched stars = \\SfNStar, Gaia stars = \\SfCensusN',
   nst == int(tv('SfNStar')) and J['n_gaia'] == int(F.numval(tv('SfCensusN'))),
   '%d / %d vs %s / %s' % (nst, J['n_gaia'], tv('SfNStar'), tv('SfCensusN')))
m('ZeSelNRow', len(ROWS), 'bars in Fig. N1 (= rows of the former Table 1)')

# ------------------------------------------------------------------ figure
F.style()
GROUPS = [('distance', 'Distance'), ('colour', 'Colour class'), ('other', 'Other')]
ypos, labels, y = [], [], 0.0
heads = []
for g, gname in GROUPS:
    heads.append((y, gname))
    y += 0.95
    for r in [q for q in ROWS if q['group'] == g]:
        r['y'] = y
        y += 1.0
    y += 0.35
fig, ax = plt.subplots(figsize=(3.4, 3.35))
XL = (0.0012, 200.0)
for r in ROWS:
    ax.barh(r['y'], r['x'] - 1.0, left=1.0, height=0.68, color=F.ORANGE, edgecolor='none',
            alpha=0.9 if r['reference'] == 'Gaia' else 0.5)
    ax.text(XL[0] * 1.08, r['y'], lab(r['label']) if r['group'] != 'other' else r['label'],
            fontsize=7.0, va='center', ha='left')
    ref = ' (ALMA-covered)' if r['reference'] != 'Gaia' else ''   # r41-F2 G11
    ax.text(0.40, r['y'], '%d/%d : %s/%s%s' % (r['searched'], r['searched_den'],
                                              format(r['gaia'], ',').replace(',', ' '),
                                              format(r['gaia_den'], ',').replace(',', ' '), ref),
            fontsize=6.6, va='center', ha='right', color='0.3')
    xt = r['x'] * 1.1 if r['x'] > 1 else 1.1
    ax.text(xt, r['y'], '\u00d7' + r['ratio'], fontsize=6.8, va='center', ha='left', color='0.1')
for yy, name in heads:
    ax.text(XL[0] * 1.08, yy + 0.15, name, fontsize=7.4, fontweight='bold', va='center', ha='left')
ax.axvline(1.0, color=F.BLACK, lw=0.7, zorder=1)
ax.set_xscale('log')
ax.set_xlim(*XL)
ax.text(0.40, heads[0][0] + 0.15, 'searched : Gaia', fontsize=6.6, va='center', ha='right', color='0.3')
ax.set_ylim(y - 0.2, -0.6)
ax.set_yticks([])
ax.grid(axis='y', visible=False)
ax.set_xticks([0.5, 1, 2, 5, 10, 20, 50, 100])
ax.set_xticklabels(['0.5', '1', '2', '5', '10', '20', '50', '100'])
ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
ax.spines['left'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.spines['top'].set_visible(False)
ax.set_xlabel('searched fraction / Gaia fraction')
F.save(fig, 'selection_r38.pdf', 'col')
F.finish('numbers/survey_numbers_round3841.tex', 'Fig. N1, the selection function')
