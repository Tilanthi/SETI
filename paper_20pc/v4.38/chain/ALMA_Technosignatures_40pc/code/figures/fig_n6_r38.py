#!/usr/bin/env python3
r"""fig_n6_r38.py -- Fig. N6, the repeat test (r38 S4, Glenn B.4 N6).  Round 3846.

THE QUESTION: do the crossings come back?  Each crossing with a block of another
session at its stellar-frame frequency is drawn at the reading the separated
blocks give on the stationary track (T_rep, vertical) against the reading an
emitter that stayed at the discovery amplitude would give there (T_pers =
S/sigma_rep, horizontal).  The bound line T_rep + 5 = T_pers separates crossings
whose repeats bound a line-like emitter below the discovery amplitude (below
the line) from those they do not; T_rep = 5 is the trigger, i.e. a recurrence.
Unattributed crossings are open blue circles; the attributed lines read the same
way (the repeat test's own positive control) are filled.

INPUTS (frozen r37-A1 records the chain already installs; nothing typed)
  r37inputs/A1/recurrence_tests_stationary.csv   per-crossing readings (new_*)
  r37inputs/A1/lines_holdout_stationary.json     the 15 line crossings (new_sep)
  macro layer: \RcNExcl, \RcNFracBelow, \YaNewTRepMax, \YaLinesNRecNew,
               \StageNullTrig, \EvAStar
ASSERTED (drives 1-4 break one each)
  N6a the plotted unattributed set is the set round 120 counts (\RcNExcl), the
      repeat_r37 R3 rule (status ok, unattributed, a reading present)
  N6b the number below the bound line is \RcNFracBelow
  N6c none reaches the trigger and the largest reading is \YaNewTRepMax
  N6d the filled points that reach the trigger number \YaLinesNRecNew
WRITES figures/repeat_test_r38.pdf, numbers/survey_numbers_round3846.tex (\Ze*)
MUST FOLLOW repeat_r37.py (round 3710) and recur_v411.py (round 120).
Usage: fig_n6_r38.py [--drive N]
"""
import csv
import json
import math

import numpy as np

import figs_r38 as F
from figs_r38 import ck, m, tv
import matplotlib                         # noqa: E402
import matplotlib.ticker                  # noqa: E402
import matplotlib.pyplot as plt          # noqa: E402  (figs_r38 set the backend)
from matplotlib.lines import Line2D      # noqa: E402

TRIG = float(F.numval(tv('StageNullTrig')))
rows = list(csv.DictReader(open(F.path_in('r37inputs/A1/recurrence_tests_stationary.csv'))))
U = [r for r in rows if r['status'] == 'ok' and r['unattributed'] == 'True' and r['new_T_rep'] != '']
if F.DRIVE == 1:
    U = U[1:]
LH = json.load(open(F.path_in('r37inputs/A1/lines_holdout_stationary.json')))['lines']
Ls = [(k, v) for k, v in sorted(LH.items()) if v['new_sep']['n'] > 0]

tp = np.array([float(r['new_T_pers']) for r in U])
tr = np.array([float(r['new_T_rep']) for r in U])
if F.DRIVE == 2:
    tr[0] = tp[0]
if F.DRIVE == 3:
    tr[-1] = TRIG + 0.5
lp = np.array([v['new_sep']['T_pers'] for _, v in Ls])
lr = np.array([v['new_sep']['T_rep'] for _, v in Ls])
if F.DRIVE == 4:
    lr[np.argmax(lr < TRIG)] = TRIG + 1

nb = int(np.sum((tr + TRIG) / tp < 1.0))
ck('N6a unattributed crossings with a separated repeat = \\RcNExcl', len(U) == int(tv('RcNExcl')),
   '%d vs %s' % (len(U), tv('RcNExcl')))
ck('N6b bounded below the discovery amplitude (T_rep + %g < T_pers) = \\RcNFracBelow' % TRIG,
   nb == int(tv('RcNFracBelow')), '%d vs %s' % (nb, tv('RcNFracBelow')))
ck('N6c no unattributed crossing recurs; largest T_rep = \\YaNewTRepMax',
   tr.max() < TRIG and abs(tr.max() - F.numval(tv('YaNewTRepMax'))) < 0.0051,
   '%.3f vs %s' % (tr.max(), tv('YaNewTRepMax')))
nlr = int(np.sum(lr >= TRIG))
ck('N6d line crossings found again on the stationary cell = \\YaLinesNRecNew of %d' % len(Ls),
   nlr == int(tv('YaLinesNRecNew')), '%d vs %s' % (nlr, tv('YaLinesNRecNew')))

m('ZeRepNUnattr', len(U), 'unattributed crossings drawn in Fig. N6 (= RcNExcl)')
m('ZeRepNBound', nb, 'of them below the bound line (= RcNFracBelow)')
m('ZeRepNLines', len(Ls), 'attributed line crossings drawn (filled)')
m('ZeRepNLinesRec', nlr, 'of them at or above the trigger on the stationary cell (= YaLinesNRecNew)')

# ------------------------------------------------------------------ figure
F.style()
fig, ax = plt.subplots(figsize=(3.4, 2.75))
x = np.logspace(math.log10(0.25), math.log10(2e5), 400)
ax.set_xscale('log')
ax.set_yscale('symlog', linthresh=6.0, linscale=1.6)
yb = x - TRIG
ax.fill_between(x, -9, np.minimum(yb, TRIG), where=yb > -9, color=F.BLUE, alpha=0.07, lw=0, zorder=0)
ax.plot(x, yb, color=F.BLUE, lw=0.8, zorder=2)
ax.axhline(TRIG, color=F.BLACK, lw=0.7, ls='--', zorder=2)
ax.axhline(0, color=F.LGREY, lw=0.5, zorder=1)
ax.scatter(lp, lr, s=16, marker='D', facecolor=F.BLACK, edgecolor='none', zorder=4)
ax.scatter(tp, tr, s=18, marker='o', facecolor='white', edgecolor=F.BLUE, linewidths=0.8, zorder=5)
# 61 Vir: the field leader (Fig. 5), named from the macro layer
lead = tv('EvAStar')
i61 = [i for i, r in enumerate(U) if r['star'] == lead.replace('~', ' ')]
if i61:
    j = max(i61, key=lambda i: float(U[i]['T_star']))
    ax.annotate(F.plain(lead), (tp[j], tr[j]), xytext=(tp[j] * 6, -2.0), fontsize=6.8, color=F.BLUE,
                arrowprops=dict(arrowstyle='-', lw=0.4, color=F.BLUE, shrinkA=0.5, shrinkB=2.5))
ax.text(3e3, TRIG * 1.1, 'trigger: found again', fontsize=6.8, ha='center', va='bottom', color=F.BLACK)
ax.text(3e3, -3.3, 'bounded below the\nmeasured discovery peak', fontsize=6.8, ha='center', va='center',
        color=F.BLUE)
ax.text(0.3, -1.6, r'$T_{\rm rep}+5=T_{\rm pers}$', fontsize=6.8, ha='left', va='bottom', color=F.BLUE)
ax.set_xlim(0.25, 2e5)
ax.set_ylim(-5.5, 80)
ax.set_yticks([-4, 0, 5, 10, 20, 50])
ax.set_yticklabels(['\u22124', '0', '5', '10', '20', '50'])
ax.yaxis.set_minor_locator(matplotlib.ticker.NullLocator())
ax.set_xlabel(r'$T_{\rm pers}$: reading of an emitter that stayed at full strength')
ax.set_ylabel(r'$T_{\rm rep}$: combined reading of the repeats')
h = [Line2D([], [], ls='', marker='o', mfc='white', mec=F.BLUE, mew=0.8, ms=4.2),
     Line2D([], [], ls='', marker='D', mfc=F.BLACK, mec='none', ms=3.6)]
ax.legend(h, ['unattributed crossing (%d)' % len(U), 'attributed line (%d)' % len(Ls)],
          loc='upper right', fontsize=6.8, handletextpad=0.3, borderpad=0.35)
F.save(fig, 'repeat_test_r38.pdf', 'col')
F.finish('numbers/survey_numbers_round3846.tex', 'Fig. N6, the repeat test')
