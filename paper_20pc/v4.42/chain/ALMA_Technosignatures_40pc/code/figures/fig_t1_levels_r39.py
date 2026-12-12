#!/usr/bin/env python3
"""r39-T1 (A1 figure panel): observed / expected against the trigger level, adopted reading, every cell and weaker
cells, 7 m and 12 m windows, from t1_lv_r39.csv (t1_lv_r39.py).  -> figures/levels_r39.pdf
Points with an expectation below 0.3, or where the expectation is only bounded (r41), are not drawn.  The shaded bar is the 90 per cent Poisson range of the count for the printed expectation, divided by it.
    python3 fig_t1_levels_r39.py
"""
import csv
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
from scipy.stats import poisson  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
R = list(csv.DictReader(open(os.path.join(HERE, 't1_lv_r39.csv'))))
fig, ax = plt.subplots(1, 3, figsize=(7.0, 2.1), sharey=True)
for a, (rd, title) in zip(ax, (('largest', 'Largest cell (adopted)'), ('cell', 'Every cell'),
                               ('weaker', 'Weaker cells'))):
    for arr, col, mk, dx in (('7m', 'C1', 'o', -0.02), ('12m', 'C0', 's', 0.02)):
        xs, ys, lo, hi = [], [], [], []
        for r in R:
            if r['reading'] != rd or r['array'] != arr:
                continue
            if r.get('bound') == '1':   # r41-K2: an upper bound on the expectation (all control crossings on lines)
                continue
            e = float(r['n_expected'])
            if e < 0.3:          # ratios on smaller expectations say nothing
                continue
            xs.append(float(r['level']) + dx)
            ys.append(int(r['n_obs']) / e)
            lo.append(poisson.ppf(0.05, e) / e)
            hi.append(poisson.ppf(0.95, e) / e)
        a.vlines(xs, lo, hi, color=col, lw=3.0, alpha=0.3)
        a.plot(xs, ys, mk, color=col, ms=3.5, label='%s windows' % arr.replace('m', '\u2009m'))
    a.axhline(1.0, color='0.5', lw=0.6, ls='--')
    a.set_ylim(0, 5)
    a.set_xlim(4.9, 6.1)
    a.set_title(title, fontsize=7.5)
    a.set_xlabel('trigger level $T$', fontsize=7)
    a.set_xticks([5.0, 5.25, 5.5, 6.0])
    a.tick_params(labelsize=6.5)
ax[0].set_ylabel('found / expected', fontsize=7)
ax[0].legend(fontsize=6.5, frameon=False)
fig.tight_layout()
os.makedirs(os.path.join(HERE, 'figures'), exist_ok=True)
fig.savefig(os.path.join(HERE, 'figures', 'levels_r39.pdf'))
print('figures/levels_r39.pdf')
