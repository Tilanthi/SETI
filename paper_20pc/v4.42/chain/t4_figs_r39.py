#!/usr/bin/env python3
r"""t4_figs_r39.py -- round 3944 (writes no macros).  r39 T4 figures, house style of figs_r38.py.

figures/t4_limits_r39.pdf (text width, two panels)
  (a) how many systems a single epoch constrains: systems whose best window reaches a power, for the 90 per cent
      recovery power at the trigger (EIRP_90, grey dashed) and for the clean-threshold upper limit (blue);
      dotted lines at the Arecibo planetary radar (\AreciboW) and at 1e15 W.
  (b) the 95 per cent upper limit on the fraction of these systems hosting a continuous carrier aimed at us within
      the band searched toward each (t4_prev_r39), with the binomial floor for the number of systems, and the
      Breakthrough Listen limits of Price et al. (2020) at their 50 pc EIRP (literature_T4.json).
figures/t4_multiband_r39.pdf (column width)
  each star searched both by Breakthrough Listen at 1.1-3.45 GHz (Price et al. 2020) and here: its centimetre
  limit (open circle, at the receiver's centre) joined to its ALMA limit (filled: blue carrier search at the clean
  threshold, grey coarse window).
Inputs: t4_clean_r39.json, t4_prev_r39.json, t4_context_r39.json, r39inputs/T4/literature_T4.json.
Checks: G1 the curves are the JSON's (end counts = systems), G2 every multiband star is plotted once.
"""
import json
import os

import numpy as np

import figs_r38 as F
from figs_r38 import ck
import matplotlib.pyplot as plt          # noqa: E402

CL = json.load(open(F.path_in('t4_clean_r39.json')))
PV = json.load(open(F.path_in('t4_prev_r39.json')))
CX = json.load(open(F.path_in('t4_context_r39.json')))
LIT = json.load(open(F.path_in(os.path.join('r39inputs', 'T4', 'literature_T4.json'))))
ARE = F.numval(F.tv('AreciboW'))
F.style()

# ----------------------------------------------------------------- figure 1
E = np.array([c['E'] for c in CL['curve']])
n90 = np.array([c['n90'] for c in CL['curve']])
ncl = np.array([c['nclean'] for c in CL['curve']])
ck('G1 the cumulative curves end at the number of systems', n90[-1] == CL['systems']['n'] == ncl[-1],
   '%d %d %d' % (n90[-1], ncl[-1], CL['systems']['n']))
fig, ax = plt.subplots(1, 2, figsize=(7.0, 2.5))
a = ax[0]
a.step(E, n90, where='post', color=F.GREY, ls='--', label='90 per cent recovery power (trigger)')
a.step(E, ncl, where='post', color=F.BLUE, label='upper limit (clean threshold, $T \\geq 6$)')
for x, lab in ((ARE, 'Arecibo radar'), (1e15, None)):
    a.axvline(x, color=F.BLACK, ls=':', lw=0.7)
a.text(ARE * 1.15, 0.93 * n90[-1], 'Arecibo\nradar', fontsize=6.8, va='top')
a.set_xscale('log')
a.set_xlim(1e13, 1e17)
a.set_ylim(0, n90[-1] + 2)
a.set_xlabel('EIRP (W)')
a.set_ylabel('systems at or below this EIRP')
a.legend(loc='lower right')
a.set_title('(a) single-epoch limits, %d systems' % CL['systems']['n'], loc='left')
b = ax[1]
Ep = np.array([c['E'] for c in PV['curve']])
f95 = np.array([c['f95'] if c['f95'] is not None and np.isfinite(c['f95']) else np.nan for c in PV['curve']])
b.plot(Ep, np.minimum(f95, 1.0), color=F.BLUE, label='this survey, within the band searched')
b.axhline(PV['floor'], color=F.GREY, ls=':', lw=0.8)
b.text(2e16, PV['floor'] * 1.12, 'floor for %d systems' % PV['n_systems'], fontsize=6.8, ha='right')
p20 = LIT['price2020']['prevalence']
mk = {'GBT_L': 'o', 'GBT_S': 's', 'Parkes_10cm': '^'}
for k, (f, e) in p20.items():
    b.plot([e], [f], mk[k], mfc='none', mec=F.BLACK, ms=4,
           label='Price+20 %s' % k.replace('_', ' ').replace('10cm', '10 cm'))
b.set_xscale('log')
b.set_yscale('log')
b.set_xlim(1e12, 1e17)
b.set_ylim(2e-3, 1.0)
b.set_xlabel('EIRP (W)')
b.set_ylabel('fraction of systems (95 per cent upper limit)')
b.legend(loc='upper right')
b.set_title('(b) how many systems could host one', loc='left')
fig.tight_layout()
F.save(fig, 't4_limits_r39.pdf', width='text')

# ----------------------------------------------------------------- figure 2
CEN = {'GBT_L': 1.5, 'GBT_S': 2.3, 'Parkes_10cm': 3.0}
fig, a = plt.subplots(figsize=(3.4, 3.0))
n = 0
for r in CX['multiband']:
    if r['alma_eirp'] is None:            # no window still read at the star: centimetre limit only
        a.plot([CEN[b] for b in r['bands']], [r['cm_eirp'][b] for b in r['bands']], 'o', mfc='white', mec=F.GREY,
               ms=3, mew=0.6, zorder=2)
        n += 1
        continue
    bands = r['bands']
    xb = [CEN[b] for b in bands]
    yb = [r['cm_eirp'][b] for b in bands]
    col = F.BLUE if r['alma_kind'] in ('carrier', 'bright carrier', 'position-conditional') else F.GREY
    mk_ = 'D' if r['alma_kind'].startswith('bright') else 'o'
    a.plot([min(xb), r['alma_nu_GHz']], [min(yb), r['alma_eirp']], color=F.LGREY, lw=0.5, zorder=1)
    a.plot(xb, yb, 'o', mfc='white', mec=F.BLACK, ms=3, mew=0.6, zorder=2)
    a.plot([r['alma_nu_GHz']], [r['alma_eirp']], mk_, color=col, ms=3.2, zorder=3)
    n += 1
ck('G2 every multiband star is drawn once', n == len(CX['multiband']), '%d' % n)
a.plot([], [], 'o', mfc='white', mec=F.BLACK, ms=3, label='Breakthrough Listen (Price+20)')
a.plot([], [], 'o', color=F.BLUE, ms=3, label='this survey, carrier search')
a.plot([], [], 'o', color=F.GREY, ms=3, label='this survey, low-resolution windows')
a.plot([], [], 'D', color=F.GREY, ms=3, label='bright stars (Hipparcos astrometry)')
a.axhline(ARE, color=F.BLACK, ls=':', lw=0.7)
a.text(400, ARE * 1.25, 'Arecibo radar', fontsize=6.8, ha='right')
a.set_xscale('log')
a.set_yscale('log')
a.set_xlim(1.0, 600)
a.set_xlabel('frequency (GHz)')
a.set_ylabel('EIRP limit (W)')
a.legend(loc='upper left', fontsize=6.8)
fig.tight_layout()
F.save(fig, 't4_multiband_r39.pdf', width='col')
F.finish('numbers/survey_numbers_round3944.tex', 'r39 T4 figures (no macros)')
