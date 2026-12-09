#!/usr/bin/env python3
r"""Fig. N7 (r38-S1, plan A4(5)): the star-to-control excess below the trigger.  -> figures/fig_7m_r38.pdf
Reads za4_r38.json only (written by za4_r38.py, round 3811); no number is typed here.
 (a) the star-to-control ratio of CUMULATIVE event rates (star events per window over control events per control
     position, events with statistic >= T outside the line mask), T = 3 ... 6, for the 7 m and the 12 m windows,
     with block-resampled 95 per cent bands; the band 4 <= T < 5 that defines the stellar-rate factor is shaded, and
     levels at and above the trigger (which hold the crossings under test) are drawn open.
 (b) the ratio in 4 <= T < 5 split by continuum S/N at the star, by the star's offset from the phase centre and by
     field type, for each array (block-resampled 95 per cent intervals); the weaker cells found at the stars / expected
     are printed above the continuum bins (both arrays together).
    python3 fig_n7_r38.py [OUTDIR]
"""
import json
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
CHAIN = os.environ.get('ZA_CHAIN', HERE)
OUTD = os.environ.get('ZA_OUT', CHAIN)
Z = json.load(open(os.path.join(OUTD, 'za4_r38.json')))
COL = {'7m': '#000000', '12m': '#56B4E9'}   # r38-I (E2): orange is the stars' colour; arrays black / sky blue
LAB = {'7m': '7 m array', '12m': '12 m array'}

plt.rcParams.update({
    "font.family": "serif", "font.serif": ["STIXGeneral", "DejaVu Serif", "Times New Roman"],
    "mathtext.fontset": "stix", "font.size": 8.4, "axes.titlesize": 8.0, "axes.labelsize": 8.0,
    "xtick.labelsize": 7.0, "ytick.labelsize": 7.0, "legend.fontsize": 6.8, "legend.frameon": True,
    "legend.framealpha": 0.92, "legend.edgecolor": "0.7", "axes.grid": True, "grid.color": "0.85",
    "grid.linewidth": 0.4, "axes.axisbelow": True, "axes.linewidth": 0.6, "lines.linewidth": 1.0,
    "figure.dpi": 200, "savefig.dpi": 200})

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(3.4, 4.6), gridspec_kw=dict(height_ratios=[1.0, 1.05], hspace=0.42))
lo_b, hi_b = float(Z['macros']['ZaNearBandLo']['value']), float(Z['macros']['ZaNearBandHi']['value'])
ax1.axvspan(lo_b, hi_b, color='0.92', zorder=0)
ax1.axhline(1.0, color='0.45', lw=0.7, ls='--', zorder=1)
ax1.axvline(hi_b, color='0.3', lw=0.6, ls=':', zorder=1)
for k, arr in enumerate(('7m', '12m')):
    rows = sorted([r for r in Z['cumulative'] if r['array'] == arr and r['level'] <= hi_b + 1e-9],
                  key=lambda r: r['level'])
    x = [r['level'] + (k - 0.5) * 0.05 for r in rows]
    y = [r['ratio'] for r in rows]
    for xi, r in zip(x, rows):
        ax1.plot([xi, xi], [r['ratio_lo95'], r['ratio_hi95']], color=COL[arr], lw=0.9)
    below = [i for i, r in enumerate(rows) if not r['includes_trigger_cells']]
    above = [i for i, r in enumerate(rows) if r['includes_trigger_cells']]
    ax1.plot([x[i] for i in below], [y[i] for i in below], 'o-', color=COL[arr], ms=3.2, lw=0.9)
    ax1.plot([x[i] for i in above], [y[i] for i in above], 'o', mfc='white', mec=COL[arr], ms=3.2)
nr = Z['near_by_array_dsign']   # r39-I: the D-SIGN windows (the legend = the text's ratios)
ax1.set_xlabel(r'level $T$ (events with statistic $\geq T$)')
ax1.set_xlim(2.8, 5.25)
ax1.set_ylabel('star / control event rate')
ax1.text(0.5 * (lo_b + hi_b), 0.03, 'band of the\nstellar-rate factor', transform=ax1.get_xaxis_transform(),
         ha='center', va='bottom', fontsize=6.3, color='0.35')
ax1.text(hi_b - 0.03, 0.97, 'trigger', transform=ax1.get_xaxis_transform(), ha='right', va='top', fontsize=6.3,
         color='0.3', rotation=90)
ax1.legend(handles=[Line2D([], [], color=COL[a], marker='o', ms=3.2, lw=0.9,
                           label='%s: %.3f (%.2f\u2013%.2f)' % (LAB[a], nr[a]['ratio'], nr[a]['lo95'], nr[a]['hi95']))
                    for a in ('7m', '12m')], loc='upper left', title='ratio in $%g\\leq T<%g$' % (lo_b, hi_b),
           title_fontsize=6.5)
ax1.set_title('(a)', loc='left', fontsize=8.0)

# (b)
groups = [('continuum', 'S/N < 3', 'S/N$<$3'), ('continuum', '3 <= S/N < 10', '3$-$10'),
          ('continuum', 'S/N >= 10', '$\\geq$10'), None,
          ('offset', 'within 1 beam', '$\\leq$1'), ('offset', 'beyond 1 beam', '$>$1'), None,
          ('field', 'single pointing', 'single'), ('field', 'mosaic', 'mosaic')]
cov = {(c['covariate'], c['array'], c['label']): c for v in Z['covariates'].values() for c in v}
# r40-R3 (review m2): a bin that holds no window in either array is not drawn, and the caption counts say why
#   (round 4036: every window of the comparison reads a star within one beam of a single-pointing phase centre)
_NW = lambda cn, lb: sum(cov[(cn, a, lb)]['n_windows'] for a in ('7m', '12m') if (cn, a, lb) in cov)  # noqa: E731
_M = {'VcSevNWinAll': _NW('offset', 'within 1 beam') + _NW('offset', 'beyond 1 beam'),
      'VcSevNWinWithin': _NW('offset', 'within 1 beam'), 'VcSevNWinBeyond': _NW('offset', 'beyond 1 beam'),
      'VcSevNWinSingle': _NW('field', 'single pointing'), 'VcSevNWinMosaic': _NW('field', 'mosaic')}
assert _M['VcSevNWinAll'] == _NW('continuum', 'S/N < 3') + _NW('continuum', '3 <= S/N < 10') + _NW('continuum', 'S/N >= 10')
if len(sys.argv) < 2 or '--drive' not in sys.argv:
    os.makedirs(os.path.join(OUTD, 'numbers'), exist_ok=True)
    with open(os.path.join(OUTD, 'numbers/survey_numbers_round4036.tex'), 'w') as _fh:
        _fh.write('% GENERATED by fig_n7_r38.py (r40-R3, round 4036) -- do not hand-edit.\n')
        for _k in sorted(_M):
            _fh.write('\\newcommand{\\%s}{%d}%% Fig. 14b: windows of the 4<=T<5 comparison, by offset / field type\n' % (_k, _M[_k]))
groups = [g for g in groups if g is None or _NW(g[0], g[1]) > 0]
while groups and groups[-1] is None:
    groups.pop()
xpos, xt, xl = 0.0, [], []
ax2.axhline(1.0, color='0.45', lw=0.7, ls='--', zorder=1)
ymax = 1.0
for g in groups:
    if g is None:
        xpos += 0.6
        continue
    cn, lb, short = g
    for k, arr in enumerate(('7m', '12m')):
        c = cov.get((cn, arr, lb))
        if c is None:
            continue
        xi = xpos + (k - 0.5) * 0.28
        ax2.plot([xi, xi], [c['lo95'], c['hi95']], color=COL[arr], lw=0.9)
        ax2.plot([xi], [c['ratio']], 'o', color=COL[arr], ms=3.2)
        ymax = max(ymax, c['hi95'])
    if False:   # r39-I (E1 M2): the per-bin weaker-cell annotation (unconditional expectation) dropped -- one source
        ca = cov[(cn, 'all', lb)]
        ax2.text(xpos, 0.95, '%d/%.1f' % (ca['star_sec'], ca['sec_exp']), transform=ax2.get_xaxis_transform(),
                 ha='center', va='top', fontsize=6.0, color='0.25',
                 bbox=dict(facecolor='white', edgecolor='none', alpha=0.85, pad=0.4))
    xt.append(xpos)
    xl.append(short)
    xpos += 1.0
ax2.set_xticks(xt)
ax2.set_xticklabels(xl, fontsize=6.6)
ax2.set_ylim(0.55, ymax * 1.18)
ax2.set_ylabel(r'star / control rate, $%g\leq T<%g$' % (lo_b, hi_b))
_lab = {'continuum': 'continuum S/N at the star', 'offset': 'offset (beams)', 'field': 'field'}
_gx, _x = {}, 0.0
for g in groups:
    if g is None:
        _x += 0.6
        continue
    _gx.setdefault(g[0], []).append(_x)
    _x += 1.0
for _cn, _xs in _gx.items():
    xc, txt = sum(_xs) / len(_xs), _lab[_cn]
    ax2.text(xc, -0.2, txt, transform=ax2.get_xaxis_transform(), ha='center', va='top', fontsize=6.6)
ax2.set_title('(b)', loc='left', fontsize=8.0)
os.makedirs(os.path.join(OUTD, 'figures'), exist_ok=True)
out = os.path.join(OUTD, 'figures', 'fig_7m_r38.pdf')
fig.savefig(out, bbox_inches='tight')
print('fig_n7_r38: wrote %s' % out)
