#!/usr/bin/env python3
r"""pipeline_r52.py -- r52 FIG (\\Qr 5260, FIG52-5): pipeline_r51.py with W/FIG_TITLES.md titles and one-rule/one-orbit-set steps.
pipeline_r51.py -- r51 FIG (\Hf 5160): the block diagram (Fig. 4) = map of Section 3 (rules_r51 FIG51-4).

Six boxes, titles = the Section 3 subsection titles of W/PLAN_r51.md (numbered 3.1-3.6); each box lists its steps;
tags give the question of Section 1 that the box answers.  No number that can change (only the fixed thresholds
T = 5, 5.5, 6).  House style and drawing helpers from fig_r49.py (the v4.49/v4.50 diagram).
  col  (default) single column, figures/pipeline_v51.{pdf,png}: left column finds and tests signals (3.1-3.4),
       right column measures what the search could have found (3.5-3.6).
  text fallback double column (figure*), figures/pipeline_text_v51.{pdf,png}: top row 3.1-3.4, bottom row 3.5-3.6.
Titles/steps: results/FIG/sections_r51.json if present (W renames), else the PLAN titles below.
Usage: source <work>/SETI/r43build/env.sh; python3 pipeline_r51.py [col|text|both]
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fig_r49 as f49                                   # noqa: E402  (colours, panel/box/arrow helpers, ff)
import matplotlib.pyplot as plt                          # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402

R51 = os.path.dirname(os.path.dirname(HERE))
RES = os.path.join(R51, 'results', 'FIG')
OUT = os.path.join(RES, 'figures')
ff = f49.ff
BLACK = f49.BLACK
C = dict(f49.C)
C['5'] = C['4']                                          # limits branch: one hue for 3.5 and 3.6
C['6'] = ('#6B4F9E', '#EEE9F6')
C['4'] = ('#9C5A00', '#F8EBDA')                          # follow-up shares the 3.3 family, a shade darker
TITLES = {}                                              # r52: read from W/FIG_TITLES.md (verbatim, FIG52-5)
for _ln in open(os.path.join(R51, 'W', 'FIG_TITLES.md')):
    if _ln[:2] == '3.' and _ln[2] in '123456' and _ln[3] == ' ':
        TITLES[_ln[2]] = _ln[4:].strip()
assert sorted(TITLES) == list('123456'), TITLES
STEPS = {
    '1': ['calibrated ALMA visibilities', 'spectrum at the star and at\nblank-sky positions beside it',
          'noise measured on blank sky'],
    '2': ['each integration shifted along a\ntrial drift and summed: statistic $T$', 'features: $T \\geq 5$'],
    '3': ['strongest feature per window,\nat the star and on blank sky,\nat any frequency',
          'windows left out of the comparison\nwith blank sky: a molecular line at\nthe star reaching $T = 5$ at zero\ndrift, and the TWA 3A windows\n(disc line producing drifting features)',
          'star compared with the number\nexpected from blank sky'],
    '4': ['strongest features, $T \\geq 5.5$,\nsought in other observations',
          'orbits fitting the drift set\nthe frequencies searched',
          'interference and instrument checks'],
    '5': ['synthetic carriers added\nat the star, with the\nchannel response', 'same search as 3.2;\nrecovered if $T \\geq 6$',
          'limit: the power recovered\nnine times in ten', 'coherence correction'],
    '6': ['detection probability at\neach frequency searched,\nfrom the best window',
          'expected detections and\nlimit per GHz, all systems'],
}
ANSWERS = {}   # r51 focus read: italic 'answers question' labels deleted (scaffolding)
SF = os.path.join(RES, 'sections_r52.json')
if os.path.exists(SF):
    _d = json.load(open(SF))
    TITLES.update(_d.get('TITLES', {}))
    STEPS.update(_d.get('STEPS', {}))
FS_HEAD, FS_BOX, FS_TAG = 7.4, 6.8, 6.8
LH = FS_BOX * 1.16 / 72.0                                # line height of box text (in)


def nlines(s):
    return s.count('\n') + 1


def panel(ax, x0, ytop, w, key, head, bw):
    """A subsection panel: header band with the number and title, a stack of step boxes, the answer tag.
    Returns (bottom y, list of step-box centres)."""
    dark, light = C[key]
    hh = 0.05 + nlines(head) * FS_HEAD * 1.18 / 72.0
    pad, gap = 0.06, 0.075
    hs = [nlines(s) * LH + 0.05 for s in STEPS[key]]
    tag = key in ANSWERS
    h = hh + pad + sum(hs) + gap * (len(hs) - 1) + pad + (LH + 0.01 if tag else 0)
    y0 = ytop - h
    pan = FancyBboxPatch((x0, y0), w, h, boxstyle='round,pad=0,rounding_size=0.05', fc=light, ec='none', zorder=1)
    ax.add_patch(pan)
    hb = Rectangle((x0, ytop - hh), w, hh, fc=dark, ec='none', zorder=2)
    ax.add_patch(hb)
    hb.set_clip_path(pan)
    ax.add_patch(FancyBboxPatch((x0, y0), w, h, boxstyle='round,pad=0,rounding_size=0.05', fc='none', ec=dark,
                                lw=0.9, zorder=3))
    ax.text(x0 + w / 2, ytop - hh / 2, head, ha='center', va='center', fontsize=FS_HEAD, color='white',
            fontweight='bold', linespacing=1.05, zorder=3)
    y = ytop - hh - pad
    xc = x0 + w / 2
    cs = []
    for i, (s, bh) in enumerate(zip(STEPS[key], hs)):
        yc = y - bh / 2
        ax.add_patch(FancyBboxPatch((xc - bw / 2, yc - bh / 2), bw, bh, boxstyle='round,pad=0,rounding_size=0.03',
                                    fc='white', ec=dark, lw=0.6, zorder=4))
        ax.text(xc, yc, s, ha='center', va='center', fontsize=FS_BOX, color=BLACK, linespacing=1.05, zorder=5)
        if i:
            f49.arrow(ax, xc, cs[-1][1] - hs[i - 1] / 2, xc, yc + bh / 2, color=dark, lw=0.6, ms=5)
        cs.append((xc, yc, bh))
        y -= bh + gap
    if tag:
        ax.text(x0 + w - 0.05, y0 + pad * 0.6, 'answers question %s' % ANSWERS[key], ha='right', va='bottom',
                fontsize=FS_TAG, color=dark, style='italic', zorder=5)
    return y0, cs


def head(key, wrap):
    t = '%s.%s  %s' % ('3', key, TITLES[key])
    if wrap and key in wrap:
        a, b = wrap[key]
        t = '3.%s  %s\n%s' % (key, a, b)
    return t


def save(fig, name, target):
    p = os.path.join(OUT, name + '.pdf')
    w = ff.save_to_width(fig, p, target, pad_inches=0.01)
    fig.savefig(p.replace('.pdf', '.png'), bbox_inches='tight', pad_inches=0.01, dpi=240)
    plt.close(fig)
    print('wrote %s (%.2f pt wide; target %.2f)' % (p, w, target))


def col():
    W = 3.39
    LW, RW, G = 1.74, 1.47, 0.14
    xl, xr = 0.02, 0.02 + LW + G
    wrap = {}                                             # r52: titles wrapped at the word nearest the middle when too long
    for k, t in TITLES.items():
        if len(t) > (25 if k in '1234' else 19):
            w_ = t.split(); n_ = len(t) / 2.0
            i_ = min(range(1, len(w_)), key=lambda j: abs(len(' '.join(w_[:j])) - n_))
            wrap[k] = (' '.join(w_[:i_]), ' '.join(w_[i_:]))
    H = 6.0
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis('off')
    VG = 0.16
    y = H - 0.02
    bot = {}
    for k in '1234':
        y0, cs = panel(ax, xl, y, LW, k, head(k, wrap), LW - 0.12)
        bot[k] = (y, y0)
        y = y0 - VG
    for k in '123':                                       # arrows between the left panels
        f49.arrow(ax, xl + LW / 2, bot[k][1], xl + LW / 2, bot[str(int(k) + 1)][0], color='0.40', lw=1.0, ms=7)
    yr = bot['2'][0]                                       # right column starts level with 3.2
    y0, _ = panel(ax, xr, yr, RW, '5', head('5', wrap), RW - 0.12)
    b5 = (yr, y0)
    y06, _ = panel(ax, xr, y0 - VG, RW, '6', head('6', wrap), RW - 0.12)
    f49.arrow(ax, xr + RW / 2, b5[1], xr + RW / 2, y0 - VG, color=C['5'][0], lw=1.0, ms=7)
    # branch: copies of the data from 3.1 to 3.5
    yb = (bot['1'][0] + bot['1'][1]) / 2
    xm = xr + RW / 2
    ax.plot([xl + LW, xm], [yb, yb], color=C['5'][0], lw=1.0, zorder=6, solid_capstyle='butt')
    f49.arrow(ax, xm, yb, xm, yr, color=C['5'][0], lw=1.0, ms=7)
    ax.text(xm, yb + 0.03, 'copies of\nthe data', ha='center', va='bottom', fontsize=FS_TAG, color=C['5'][0],
            linespacing=1.0, zorder=7)
    lo = min(bot['4'][1], y06)
    ax.set_ylim(lo - 0.02, H)
    fig.set_size_inches(W, H - lo + 0.02)
    save(fig, 'pipeline_v52', ff.COL_PT)


def text():
    W = 7.10
    GAP = 0.22
    PW = (W - 0.04 - 3 * GAP) / 4
    xs = [0.02 + i * (PW + GAP) for i in range(4)]
    H = 4.0
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis('off')
    ytop = H - 0.02
    lows = []
    for k, x0 in zip('1234', xs):
        y0, _ = panel(ax, x0, ytop, PW, k, head(k, {'3': ('Comparing the star', 'with blank sky')} if True else None), PW - 0.14)
        lows.append(y0)
    ymid = ytop - 0.35
    for x0 in xs[:3]:
        f49.arrow(ax, x0 + PW + 0.02, ymid, x0 + PW + GAP - 0.02, ymid, color='0.40', lw=1.0, ms=7)
    yb = min(lows) - 0.30
    BW = (W - 0.04 - GAP) / 2
    y5, _ = panel(ax, 0.02, yb, BW, '5', head('5', None), BW - 0.6)
    y6, _ = panel(ax, 0.02 + BW + GAP, yb, BW, '6', head('6', None), BW - 0.6)
    f49.arrow(ax, 0.02 + BW + 0.02, yb - 0.3, 0.02 + BW + GAP - 0.02, yb - 0.3, color=C['5'][0], lw=1.0, ms=7)
    f49.arrow(ax, xs[0] + PW / 2, lows[0], xs[0] + PW / 2, yb, color=C['5'][0], lw=1.0, ms=7)
    ax.text(xs[0] + PW / 2 + 0.05, (lows[0] + yb) / 2, 'copies of the data', ha='left', va='center', fontsize=FS_TAG,
            color=C['5'][0], style='italic', zorder=7)
    lo = min(y5, y6)
    ax.set_ylim(lo - 0.02, H)
    fig.set_size_inches(W, H - lo + 0.02)
    save(fig, 'pipeline_text_v52', ff.TEXT_PT)


if __name__ == '__main__':
    f49.style()
    v = sys.argv[1] if len(sys.argv) > 1 else 'col'
    if v in ('col', 'both'):
        col()
    if v in ('text', 'both'):
        text()
