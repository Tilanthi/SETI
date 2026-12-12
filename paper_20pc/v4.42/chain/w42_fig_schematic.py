#!/usr/bin/env python3
r"""w42_fig_schematic.py -- r42-I: Fig. fig:schematic of the round-42 paper (fig_n2_r38.py with the paper's words).
(a) the star and its control positions; (b) the candidates of the main sample through each step: candidates at
T >= \StageNullTrig (\SsNCand), outside the pre-inspection mask (\SsNOutPre; \SrLrgPreExp expected) and the full mask
(\SsNOutFull), with a repeat in a separate epoch (recounted from the repeat record = \XbcDRepTestedMain), and the
stationary emitters found by the repeat test (recounted; instructions Part 4.3: "0 stationary emitters found").
Checks N2a-N2e as fig_n2_r38.py, plus N2f: the funnel counts equal the candidate table's (\SsNCand, \SsNOutFull).
Drives --drive 1..5 as fig_n2_r38.py.  Writes figures/search_schematic_r42.pdf (no macros).
"""
import csv
import json

import numpy as np

import figs_r38 as F
from figs_r38 import ck, m, tv
import matplotlib.pyplot as plt          # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch, Wedge   # noqa: E402

TRIG = float(F.numval(tv('StageNullTrig')))
META = json.load(open(F.path_in('r11inputs/events/figdata_meta.json')))
lead = tv('EvAStar')
K = [k for k, v in META.items() if v['display'] == lead]
if F.DRIVE == 1:
    K = []
ck('N2a the extract is the field leader \\EvAStar', len(K) == 1, '%s -> %s' % (lead, K))
K = K[0] if K else sorted(META)[0]
z = np.load(F.path_in('r11inputs/events/figdata_%s.npz' % K))
mt = META[K]
half = int(z['half'])
Tpk = float(z['T_star'][half])
LROW = [r for r in json.load(open(F.path_in('ledger.json')))['rows']
        if r['eb'] == mt.get('eb', r['eb']) and abs(float(r['freq']) - float(mt['freq_GHz'])) < 1e-4]
ck('N2a\' stacked statistic at the crossing cell = the published statistic and the ledger\'s T_star',
   abs(Tpk - float(mt['T_pub'])) < 1e-4 and len(LROW) == 1 and abs(Tpk - float(LROW[0]['tstar'])) < 1e-3,
   '%.5f vs %.5f / %s' % (Tpk, float(mt['T_pub']), [r['tstar'] for r in LROW]))
# r39-I (decision D-SIGN): the funnel counts the crossings read at the star (t7_dsign_r39.py) and the adopted
#   expectation on the D-SIGN window set (t1d_family_r39.py)
nx, nc, no = int(tv('XcDCross')), int(tv('XcDCrossAttr')), int(tv('XcDCrossUnattr'))
if F.DRIVE == 2:
    nc += 1
ck('N2b attributed + unattributed = primary crossings', nc + no == nx, '%d + %d vs %d' % (nc, no, nx))
rows = list(csv.DictReader(open(F.path_in('r37inputs/A1/recurrence_tests_stationary.csv'))))
U = [r for r in rows if r['status'] == 'ok' and r['unattributed'] == 'True' and r['new_T_rep'] != '']
import dsign_r39 as _DS  # noqa: E402
def _at(r):    # r39-I: the discovery crossing is the star's where its window was read at the star as published (a
    #   re-extracted window's old crossings are gone); windows outside the main sample (searched-last blocks) are kept
    w = _DS.window(r['eb'], float(r['freq_GHz']))
    return w is not None and w['dsign_basis'] == 'as published'   # r39-I (E1 M3): the funnel is the main sample only


U = [r for r in U if _at(r)]
nrec = sum(1 for r in U if float(r['new_T_rep']) >= TRIG) + (1 if F.DRIVE == 3 else 0)
ck('N2c the repeat record holds \\XbcDRepTestedMain testable main-sample crossings, none at or above the trigger',
   len(U) == int(tv('XbcDRepTestedMain')) and nrec == 0, '%d testable, %d found again' % (len(U), nrec))
nge = int(mt['n_ctrl_ge_star']) + (1 if F.DRIVE == 4 else 0)
ck('N2d no control position of the drawn window reaches the star', nge == 0, '%d of %d' % (nge, mt['n_ctrl']))
dr = float(mt['drift']) * (1.1 if F.DRIVE == 5 else 1.0)
ck('N2e the drawn track is the fitted drift \\EvADrift', '%+.0f' % dr == tv('EvADrift'),
   '%+.0f vs %s Hz/s' % (dr, tv('EvADrift')))
npre, nfull = int(tv('SsNOutPre')), int(tv('SsNOutFull'))
ck('N2f the funnel counts equal the candidate table (\\SsNCand, \\SsNOutFull)', nx == int(tv('SsNCand')) and no == nfull,
   '%d/%d vs %s/%s' % (nx, no, tv('SsNCand'), tv('SsNOutFull')))

# ------------------------------------------------------------------ figure
F.style()
plt.rcParams.update({'axes.titlesize': 7.8, 'axes.labelsize': 7.8})   # r38-I (E2): larger type
NB = int(tv('EvANBin'))
DYN = 13.0                                   # MHz half-range, as Fig. 5
fig = plt.figure(figsize=(3.4, 1.75))
# r38-I (coordinator ruling R7): only panels (a) and (e) of the S4 design are drawn, single column, lettered (a), (b);
# the 61 Vir de-drift panels are Fig. 5's.  The extract is still read and checked (N2a, N2a', N2d, N2e).
gs = fig.add_gridspec(1, 2, width_ratios=[0.8, 1.45], wspace=0.1,
                      left=0.01, right=0.99, bottom=0.04, top=0.88)

# (a) schematic field
ax = fig.add_subplot(gs[0, 0])
ax.set_aspect('equal')
ax.axis('off')
nctrl = int(F.numval(tv('NCtrl')))
rng = np.random.default_rng(nctrl)
r_in, r_out = 0.22, 0.85
r = np.sqrt(rng.uniform(r_in ** 2, r_out ** 2, nctrl))
th = rng.uniform(0, 2 * np.pi, nctrl)
ax.add_patch(Wedge((0, 0), r_out, 0, 360, width=r_out - r_in, facecolor=F.LGREY, alpha=0.35, edgecolor='none'))
ax.add_patch(Circle((0, 0), 1.0, fill=False, ls='--', lw=0.6, edgecolor='0.4'))
ax.scatter(r * np.cos(th), r * np.sin(th), s=0.9, color=F.GREY, linewidths=0)
ax.plot([0], [0], marker='*', ms=8, color=F.ORANGE, mec='0.3', mew=0.3)
ax.text(0, -1.12, 'primary beam', fontsize=7.0, ha='center', va='top', color='0.35')
ax.text(0, 1.06, '%d controls' % nctrl, fontsize=7.0, ha='center', va='bottom', color=F.GREY)
ax.set_xlim(-1.12, 1.12)
ax.set_ylim(-1.45, 1.3)
ax.set_title('(a) star and controls', pad=2)

# (e) funnel
axe = fig.add_subplot(gs[0, 1])
axe.axis('off')
stages = [(nx, '%d candidates, $T\\geq%s$' % (nx, tv('StageNullTrig')), F.BLUE, 'detection threshold'),
          (npre, '%d / %d outside the mask (pre / full)' % (npre, nfull), F.BLUE, 'line check'),
          (len(U), '%d with a repeat in a separate epoch' % len(U), F.BLUE, 'repeat test'),
          (nrec, '%d stationary emitters found' % nrec, F.ACCENT, '')]
# r39-I round 4 (review E3 cosmetic): the last box also names the tested set of section 4.4 (main sample + the blocks
#   searched last); none of them is found again either
y0, dy = 0.88, 0.29
for i, (n, txt, c, step) in enumerate(stages):
    y = y0 - i * dy
    w = 0.98 * n / nx
    if n:
        axe.add_patch(FancyBboxPatch((0.5 - w / 2, y - 0.075), w, 0.15, boxstyle='round,pad=0.0,rounding_size=0.015',
                                     facecolor=c, alpha=0.22, edgecolor=c, lw=0.6))
    axe.text(0.5, y, txt, fontsize=7.3, ha='center', va='center', color='0.1' if n else F.ACCENT)
    if i < len(stages) - 1:
        axe.annotate('', xy=(0.5, y - dy + 0.085), xytext=(0.5, y - 0.085),
                     arrowprops=dict(arrowstyle='-|>', lw=0.6, color='0.35', mutation_scale=6))
        axe.text(0.53, y - dy / 2, stages[i + 1][3], fontsize=7.0, ha='left', va='center', color='0.4',
                 style='italic')
axe.set_xlim(0, 1)
axe.set_ylim(-0.08, 1.0)
axe.set_title('(b) the candidates', pad=2)
F.save(fig, 'search_schematic_r42.pdf', 'col')
F.finish('numbers/survey_numbers_round4271.tex', 'Fig. schematic (r42)')
