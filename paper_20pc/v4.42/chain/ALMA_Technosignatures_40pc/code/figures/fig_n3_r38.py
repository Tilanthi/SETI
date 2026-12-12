#!/usr/bin/env python3
r"""fig_n3_r38.py -- Fig. N3, the injection recovery curve (r38 S4, Glenn B.4 N3 / A6).  Round 3843.

THE QUESTION: what does "the 90 per cent recovery power" mean?  The fraction of
injected carriers that reach the trigger, against the injected power in units of
the class EIRP90 (amplitude / class factor kappa), pooled over the directly
injected carrier-search windows (blue line), with the window-to-window spread
(16th-84th percentile of the windows' own fractions at each rung, shaded) and the
range of the windows' own recovery at EIRP90 (the bar at 1).  Marked: the pooled
recovery at 0.5, at the 50 per cent point, at 1 and at 1.5 x EIRP90.

INPUT  inject_trials_r30.json (sens_r11.py's merged campaign records, the trials
       zdeposit.py deposits as sensitivity/injection_trials.csv); the
       positive-control rung (amp 20) is excluded, as for the class factor.
       The construction is r37-A2's a2_recovery.py (r37inputs/A2/code), re-run here
       on the chain's own record: pooled fraction per rung, linear interpolation,
       the 0.9 crossing IS the class factor.
ASSERTED (drives 1-4 break one each)
  N3a the 0.9 crossing of the pooled curve reproduces the reference class factor
      of the record and \YeKappaA
  N3b pooled recovery at 0.5 and 1.5 x EIRP90 reproduces \YbRecHalf, \YbRecOneHalf
  N3c the windows' own recovery at EIRP90 spans \YbRecWinLo--\YbRecWinHi per cent
  N3d the number of injected windows is the record's and \ZeRecNWin is printed
WRITES figures/recovery_curve_r38.pdf, numbers/survey_numbers_round3843.tex
MUST FOLLOW sens_r11.py (inject_trials_r30.json), drift_r37.py (round 3720, \Yb)
and ye_r37.py (round 3750, \YeKappaA).
Usage: fig_n3_r38.py [--drive N]
"""
import json

import numpy as np

import figs_r38 as F
from figs_r38 import ck, m, tv
import matplotlib.pyplot as plt          # noqa: E402

R = json.load(open(F.path_in('inject_trials_r30.json')))
ck('N3o the record is the trigger-criterion campaign at nine in ten',
   R['criterion'] == 'trig' and abs(R['want'] - 0.9) < 1e-12, '%s %s' % (R['criterion'], R['want']))
by = {}
for w in R['windows']:
    for t in w['trials']:
        if t['amp'] == R['positive_control_amp']:
            continue
        by.setdefault(w['tag'], []).append((float(t['amp']), bool(t['trig'])))
if F.DRIVE == 4:
    by.pop(sorted(by)[0])
AMPS = sorted({a for v in by.values() for a, _ in v})
WINS = sorted(by)


def curve(ws):
    return np.array([np.mean([h for w in ws for a, h in by[w] if a == x]) for x in AMPS])


def cross(fr, want):
    prev = None
    for a, f in zip(AMPS, fr):
        if f >= want:
            if prev is None:
                return a
            pa, pf = prev
            return pa + (want - pf) * (a - pa) / (f - pf) if f > pf else a
        prev = (a, f)
    return None


C = curve(WINS)
if F.DRIVE == 1:
    C = np.minimum(1.0, C * 1.05)
KAP = cross(C, 0.9)
ck('N3a pooled 0.9 crossing = record class factor = \\YeKappaA',
   abs(KAP - R['reference']['p90']) < 1e-9 and abs(KAP - F.numval(tv('YeKappaA'))) < 5e-4,
   '%.6f / %.6f / %s' % (KAP, R['reference']['p90'], tv('YeKappaA')))
X = np.array(AMPS) / KAP
at = lambda x: float(np.interp(x * KAP, AMPS, C))       # noqa: E731
r05, r15 = at(0.5), at(1.5)
if F.DRIVE == 2:
    r05 += 0.02
x50 = cross(C, 0.5) / KAP
ck('N3b recovery at 0.5 and 1.5 x EIRP90 = \\YbRecHalf, \\YbRecOneHalf',
   '%.0f' % (100 * r05) == tv('YbRecHalf') and '%.1f' % (100 * r15) == tv('YbRecOneHalf'),
   '%.1f / %.2f per cent vs %s / %s' % (100 * r05, 100 * r15, tv('YbRecHalf'), tv('YbRecOneHalf')))
PW = np.array([float(np.interp(KAP, AMPS, curve([w]))) for w in WINS])
if F.DRIVE == 3:
    PW[0] = 0.5
ck('N3c windows\' own recovery at EIRP90 spans \\YbRecWinLo--\\YbRecWinHi per cent',
   '%.0f' % (100 * PW.min()) == tv('YbRecWinLo') and '%.0f' % (100 * PW.max()) == tv('YbRecWinHi'),
   '%.1f-%.1f vs %s-%s' % (100 * PW.min(), 100 * PW.max(), tv('YbRecWinLo'), tv('YbRecWinHi')))
ck('N3d injected windows: every window of the record is drawn', len(WINS) == len(R['windows']),
   '%d of %d' % (len(WINS), len(R['windows'])))
NTR = sum(len(v) for v in by.values())
m('ZeRecNWin', len(WINS), 'directly injected carrier-search windows behind Fig. N3')
m('ZeRecNTrial', '%d' % NTR, 'trials drawn (positive-control rung excluded)')
m('ZeRecFiftyX', '%.2f' % x50, 'power (x EIRP90) at which half the injected carriers reach the trigger, pooled')
m('ZeRecHalfPct', '%.0f' % (100 * r05), 'per cent recovered at 0.5 x EIRP90 (= YbRecHalf)')
m('ZeRecOneHalfPct', '%.1f' % (100 * r15), 'per cent recovered at 1.5 x EIRP90 (= YbRecOneHalf)')

# ------------------------------------------------------------------ figure
PER = np.array([curve([w]) for w in WINS])            # (nwin, namp)
lo, hi = np.percentile(PER, 16, axis=0), np.percentile(PER, 84, axis=0)
F.style()
fig, ax = plt.subplots(figsize=(3.4, 2.5))
ax.fill_between(X, lo, hi, color=F.BLUE, alpha=0.16, lw=0, label='window to window (16th–84th pct.)')
ax.plot(X, C, color=F.BLUE, lw=1.3, marker='o', ms=2.6, label='pooled over %d windows' % len(WINS))
ax.plot([1, 1], [PW.min(), PW.max()], color=F.BLACK, lw=2.2, solid_capstyle='butt', zorder=5,
        label='each window\'s own recovery at the pooled power')
MK = [(0.5, r05, '%.0f%%' % (100 * r05)), (x50, 0.5, '50%'), (1.0, 0.9, '90%'), (1.5, r15, '%.1f%%' % (100 * r15))]
for (xx, yy, lab), (dx, dy, ha) in zip(MK, [(0.0, 0.07, 'center'), (-0.06, 0.0, 'right'),
                                           (0.07, -0.04, 'left'), (0.0, -0.11, 'center')]):
    ax.plot([xx], [yy], marker='o', ms=4.5, mfc='white', mec=F.ACCENT, mew=1.0, zorder=6)
    ax.annotate('%s at %.2g' % (lab, xx) if abs(xx - x50) < 1e-9 else lab, (xx, yy),
                xytext=(xx + dx, yy + dy), fontsize=6.8, ha=ha, va='center', color=F.ACCENT)
ax.axhline(0.9, color=F.LGREY, lw=0.6, ls='--', zorder=1)
ax.axvline(1.0, color=F.LGREY, lw=0.6, ls='--', zorder=1)
ax.set_xlim(0.2, 2.05)
ax.set_ylim(-0.03, 1.06)
ax.set_xlabel(r'injected power / pooled 90 per cent power')
ax.set_ylabel('fraction reaching the detection threshold')
ax.legend(loc='lower right', fontsize=6.8, handlelength=1.4, borderpad=0.35)
F.save(fig, 'recovery_curve_r38.pdf', 'col')
F.finish('numbers/survey_numbers_round3843.tex', 'Fig. N3, the injection recovery curve')
