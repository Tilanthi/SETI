#!/usr/bin/env python3
r"""fig_n8_r38.py -- Fig. N8 (optional), lines are the false positive (r38 S4, Glenn B.4 N8).  Round 3848.

THE QUESTION: why do so many crossings coincide with molecular lines?  In the
observatory's frame, the census crossings against their offset from the nearest bright
line the observers tuned to (the frozen tuned-line list of appm_v405 / v342_calc), in
25 km/s bins (bars: attributed crossings dark, unattributed blue), with the number
expected if each crossing fell on a random channel of its own window (grey steps).
The +-50 km/s tube is shaded: \NtTubeCenObs crossings lie in it where \NtTubeCenNull
are expected.

INPUT  misc_r35.json, tube_census.figure_r38 (misc_r35.py, r38 S4 patch: per-crossing
       offsets dvn() and the exact null expectation per bin from each crossing's own
       channel grid -- the mean of the Monte Carlo misc_r35 already runs; its new check
       S4b asserts the two agree).
ASSERTED (drives 1-3 break one each)
  N8a the crossings drawn are the census (\CsNCross)
  N8b the number inside the tube is \NtTubeCenObs; the exact expectation rounds to \NtTubeCenNull
  N8c the expectation over all bins plus beyond the range equals the number of crossings
WRITES figures/tube_offsets_r38.pdf, numbers/survey_numbers_round3848.tex
MUST FOLLOW misc_r35.py (round 3540).
Usage: fig_n8_r38.py [--drive N]
"""
import json

import numpy as np

import figs_r38 as F
from figs_r38 import ck, m, tv
import matplotlib.pyplot as plt          # noqa: E402
from matplotlib.patches import Patch     # noqa: E402
from matplotlib.lines import Line2D      # noqa: E402

D = json.load(open(F.path_in('misc_r35.json')))['tube_census']['figure_r38']
X = D['crossings']
if F.DRIVE == 1:
    X = X[:-1]
E = np.array(D['edges_kms'])
EXP = np.array(D['expected'])
HALF = float(D['mask_half_kms'])
dv = np.array([c['dv_kms'] for c in X])
att = np.array([c['attributed'] for c in X])
ck('N8a crossings drawn = the crossings read at the star \\XcDCross (r39-I, D-SIGN)', len(X) == int(tv('XcDCross')), '%d vs %s' % (len(X), tv('XcDCross')))
nin = int(np.sum(np.abs(dv) <= HALF)) + (1 if F.DRIVE == 2 else 0)
ck('N8b in the tube: \\NtTubeCenObs observed, \\NtTubeCenNull expected',
   nin == int(tv('NtTubeDObs')) and '%.1f' % D['expected_in_tube'] == tv('NtTubeDNull'),
   '%d / %.2f vs %s / %s' % (nin, D['expected_in_tube'], tv('NtTubeDObs'), tv('NtTubeDNull')))
tot = EXP.sum() + D['expected_beyond'] + (1 if F.DRIVE == 3 else 0)
ck('N8c expectation sums to the number of crossings', abs(tot - len(X)) < 1e-6, '%.6f vs %d' % (tot, len(X)))
nout = int(np.sum(np.abs(dv) > E[-1]))
m('ZeTuNOut', nout, 'census crossings beyond +-%g km/s of every tuned line (outside Fig. N8)' % E[-1])
m('ZeTuBinKms', '%.0f' % (E[1] - E[0]), 'bin width of Fig. N8 (km/s)')
m('ZeTuRangeKms', '%.0f' % E[-1], 'half-range of Fig. N8 (km/s)')

# ------------------------------------------------------------------ figure
F.style()
fig, ax = plt.subplots(figsize=(3.4, 2.2))
ax.axvspan(-HALF, HALF, color=F.ORANGE, alpha=0.15, lw=0, zorder=0)
ha, _ = np.histogram(dv[att], bins=E)
hu, _ = np.histogram(dv[~att], bins=E)
c = 0.5 * (E[1:] + E[:-1])
w = E[1] - E[0]
ax.bar(c, ha, width=w, color=F.BLACK, edgecolor='white', lw=0.3, zorder=2)
ax.bar(c, hu, width=w, bottom=ha, color=F.BLUE, edgecolor='white', lw=0.3, zorder=2)
ax.step(E, np.r_[EXP, EXP[-1]], where='post', color=F.GREY, lw=1.0, zorder=3)
ax.set_xlim(E[0], E[-1])
ax.set_ylim(0, 1.12 * max((ha + hu).max(), EXP.max()))
ax.set_xlabel('offset from the nearest tuned line, observatory frame (km s$^{-1}$)')
ax.set_ylabel('crossings per %.0f km s$^{-1}$' % w)
ax.text(HALF + 30, ax.get_ylim()[1] * 0.97, '%d in ±%.0f km s$^{-1}$\n(%.1f expected)' % (nin, HALF, D['expected_in_tube']),
        fontsize=6.8, ha='left', va='top', transform=ax.transData)
h = [Patch(color=F.BLACK), Patch(color=F.BLUE), Line2D([], [], color=F.GREY, lw=1.0)]
ax.legend(h, ['attributed', 'unattributed', 'expected (random channel)'], loc='upper left', fontsize=6.6,
          borderpad=0.3, handlelength=1.2)
F.save(fig, 'tube_offsets_r38.pdf', 'col')
F.finish('numbers/survey_numbers_round3848.tex', 'Fig. N8, crossings against the tuned lines')
