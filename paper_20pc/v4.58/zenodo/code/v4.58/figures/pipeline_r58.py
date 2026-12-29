#!/usr/bin/env python3
r"""pipeline_r56.py (r56 FIG: layout 3.3->3.5 left, 3.4+3.6 right, titles = W PLAN_r56 §3; from pipeline_r54/r55)

pipeline_r54.py -- r54 FIG (\Af 5450, FIG54-3): the block diagram (Fig. 3 in v4.54 numbering) = Section 3 of v4.54.

Six numbered boxes + two dashed output boxes, titles and one-line items parsed VERBATIM from W/FIG_TITLES.md (table rows
| 3.N | Title | items separated by ' . ' |).  Macro names in the items (\NCtrl, \KvGridCoef, \StageNullTrig, \MaskHalfKms, \RqThrH,
\QgCleanT) are filled from the r54 tree (one definition each, asserted); typed numbers ("thresholds 5, 5.5 and 6") must equal
\StageNullTrig, \RqThrH, \QgCleanT (assert).  Layout (FIG_TITLES): trunk 3.1 -> 3.2 (full width); left column 3.3 -> 3.4 ->
dashed 'Features (Section 4)'; right column 3.5 and a smaller 3.6 (thin arrow 'coarse channels') -> dashed 'Limits and coverage
(Section 5)'; thin arrow 3.5 -> 3.2 'same search'.  No counts, no banned words (assert).  Type >= 6.5 pt.
Usage: source <work>/SETI/r43build/env.sh; python3 pipeline_r54.py [col|text|both] -> results/FIG/figures/pipeline_v54.{pdf,png}
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fig_r49 as f49                                   # noqa: E402
import pipeline_r53 as p53                               # noqa: E402  (wrap helpers only)
import matplotlib.pyplot as plt                          # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402

R54 = os.path.dirname(os.path.dirname(HERE))
RES = os.path.join(R54, 'results', 'FIG')
OUT = os.path.join(RES, 'figures')
TITLES_MD = os.environ.get('FIG58_TITLES', os.path.join(R54, 'results', 'FIG', 'FIG_TITLES_r58.md'))   # r58-FIG (FIG58-6)
TREE = '<work>/SETI/r56build/i56/chain'   # r56-FIG (read-only)
ff = f49.ff
BLACK = f49.BLACK
COL = {'1': ('#0067A5', '#E6F0F8'), '2': ('#0067A5', '#E6F0F8'),          # data and search: blue
       '3': ('#007A56', '#E3F3EC'),                                        # gas and noise: green
       '5': ('#8A3F78', '#F6E7F1'),                                        # follow-up: purple (r56: 3.5)
       '4': ('#6B4F9E', '#EEE9F6'), '6': ('#6B4F9E', '#EEE9F6')}          # sensitivity: violet (r56: 3.4, 3.6)
BANNED = ('peak', 'slice', 'track', 'tone', 'control', 'union', 'holdout', 'forecast', 'stationary', 'unexplained',
          'threshold power', 'illustrative', 'upper values')
MACS = ('NCtrl', 'MaskHalfKms', 'StageNullTrig', 'RqThrH', 'QgCleanT', 'KvGridCoef')
FS_HEAD, FS_BOX, FS_TAG = 7.2, 6.8, 6.8
LH = FS_BOX * 1.18 / 72.0
p53.LH = LH


def macros():
    found = {k: set() for k in MACS}
    for f in glob.glob(os.path.join(TREE, '*.tex')) + glob.glob(os.path.join(TREE, 'numbers', '*.tex')):
        s = open(f, errors='replace').read()
        for k in MACS:
            for m in re.finditer(r'\\(?:re|provide)?newcommand\{\\%s\}\{([^}]*)\}' % k, s):
                found[k].add(m.group(1).strip())
    for k in MACS:
        assert len(found[k]) == 1, (k, found[k])
    return {k: found[k].pop() for k in MACS}


def parse_titles():
    rows = {}
    for ln in open(TITLES_MD, encoding='utf-8'):
        m = re.match(r'^\|\s*3\.(\d)\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*$', ln)
        if m:
            rows[m.group(1)] = (m.group(2), [x.strip() for x in m.group(3).split(' · ')])
    assert sorted(rows) == list('123456'), sorted(rows)
    for k in rows:
        assert 1 <= len(rows[k][1]) <= 3, (k, rows[k])
    txt = open(TITLES_MD, encoding='utf-8').read()
    m = re.search(r'[Tt]hin arrow from 3\.(\d) back to 3\.(\d) labelled "([^"]+)"', txt)
    assert m and m.group(1) == '4', 'same-search arrow not stated as 3.4 -> 3.x'
    m2 = re.search(r'3\.6[^\n]*thin arrow labelled\s*\n?\s*"([^"]+)"', txt)
    assert m2, 'coarse arrow label not found'
    out = sorted(set(re.findall(r'"([^"]+\(Sections? [\d and]+\))"', txt)), key=lambda x: 'Section 4' not in x)   # r58: Section 4 (left), Sections 5 and 6 (right)
    assert len(out) == 2 and out[0].endswith('(Section 4)') and out[1].endswith(os.environ.get('FIG58_RIGHT', '(Sections 5 and 6)')), out
    return rows, dict(back=m.group(2), back_label=m.group(3), coarse_label=m2.group(1), outputs=out), os.path.getmtime(TITLES_MD)


def templ(item, M):
    """W's LaTeX -> mathtext with macro values; typed numbers tied to macros (assert)."""
    s = item
    used = set()
    for k in MACS:
        if '\\' + k in s:
            used.add(k)
            s = re.sub(r'\\%s(?![A-Za-z])\s*' % k, M[k] + ' ', s)
    s = re.sub(r'\$T \\ge\$\s*(\d+(?:\.\d+)?)', lambda m: '$T \\geq %s$' % m.group(1), s)
    s = re.sub(r'\$\\pm\$\s*(\d+)', lambda m: '$\\pm$%s' % m.group(1), s)
    s = re.sub(r'\s+', ' ', s).strip()
    s = s.replace(' km', '\u00a0km').replace(' Hz s', '\u00a0Hz\u00a0s')
    assert '\\' not in re.sub(r'\$[^$]*\$', '', s), ('macro left', item, s)
    m = re.search(r'thresholds (\d+(?:\.\d+)?), (\d+(?:\.\d+)?) and (\d+(?:\.\d+)?)', s)
    if m:
        assert list(m.groups()) == [M['StageNullTrig'], M['RqThrH'], M['QgCleanT']], ('typed thresholds differ from macros', m.groups())
        used.update(('StageNullTrig', 'RqThrH', 'QgCleanT'))
        chk = s.replace(m.group(0), '')
    else:
        chk = s
    for k in used:
        chk = chk.replace(M[k], '')
    left = re.findall(r'\d+(?:\.\d+)?', re.sub(r'\$\^\{-1\}\$|3\.\d', '', chk))
    assert not left, ('number not tied to a macro', item, left)
    return s, used


def panel(ax, fig, x0, ytop, w, key, title, items):
    dark, light = COL[key]
    head = p53.wrap(fig, '3.%s  %s' % (key, title), w - 0.20, FS_HEAD)
    hh = 0.05 + p53.nlines(head) * FS_HEAD * 1.18 / 72.0
    pad, gap = 0.05, 0.05
    bw = w - 0.10
    txt = [p53.wrap(fig, s, bw - 0.08, FS_BOX) for s in items]
    hs = [p53.nlines(s) * LH + 0.045 for s in txt]
    h = hh + pad + sum(hs) + gap * (len(hs) - 1) + pad
    y0 = ytop - h
    pan = FancyBboxPatch((x0, y0), w, h, boxstyle='round,pad=0,rounding_size=0.05', fc=light, ec='none', zorder=1)
    ax.add_patch(pan)
    hb = Rectangle((x0, ytop - hh), w, hh, fc=dark, ec='none', zorder=2)
    ax.add_patch(hb)
    hb.set_clip_path(pan)
    ax.add_patch(FancyBboxPatch((x0, y0), w, h, boxstyle='round,pad=0,rounding_size=0.05', fc='none', ec=dark, lw=0.9, zorder=3))
    ax.text(x0 + w / 2, ytop - hh / 2, head, ha='center', va='center', fontsize=FS_HEAD, color='white', fontweight='bold',
            linespacing=1.05, zorder=3)
    y = ytop - hh - pad
    xc = x0 + w / 2
    for s, bh in zip(txt, hs):
        yc = y - bh / 2
        ax.add_patch(FancyBboxPatch((xc - bw / 2, yc - bh / 2), bw, bh, boxstyle='round,pad=0,rounding_size=0.03', fc='white',
                                    ec=dark, lw=0.5, zorder=4))
        ax.text(xc, yc, s, ha='center', va='center', fontsize=FS_BOX, color=BLACK, linespacing=1.08, zorder=5)
        y -= bh + gap
    return y0, [head] + txt


def outbox(ax, fig, x0, ytop, w, text):
    t = p53.wrap(fig, text, w - 0.12, FS_BOX)
    h = p53.nlines(t) * LH + 0.10
    ax.add_patch(FancyBboxPatch((x0, ytop - h), w, h, boxstyle='round,pad=0,rounding_size=0.04', fc='white', ec='0.35',
                                lw=0.8, ls=(0, (3, 2)), zorder=3))
    ax.text(x0 + w / 2, ytop - h / 2, t, ha='center', va='center', fontsize=FS_BOX, color=BLACK, style='italic', zorder=5)
    return ytop - h, t


def draw(variant):
    rows, geo, mt = parse_titles()
    M = macros()
    items, used = {}, set()
    for k, (t, it) in rows.items():
        items[k] = []
        for x in it:
            s, u = templ(x, M)
            items[k].append(s); used |= u
    assert used >= {'NCtrl', 'MaskHalfKms', 'StageNullTrig', 'RqThrH', 'QgCleanT', 'KvGridCoef'}, used
    W = 3.39 if variant == 'col' else 7.10
    G = 0.20
    CW = (W - 0.04 - G) / 2
    xl, xr = 0.02, 0.02 + CW + G
    H = 12.0
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis('off')
    VG = 0.17
    alltxt = []
    top, bot = {}, {}
    # trunk
    y = H - 0.02
    for k in '12':
        y0, tx = panel(ax, fig, xl, y, W - 0.04, k, rows[k][0], items[k])
        top[k], bot[k] = y, y0; alltxt += tx
        y = y0 - VG
    f49.arrow(ax, xl + CW / 2, bot['1'], xl + CW / 2, top['2'], color='0.40', lw=1.0, ms=7)
    ycol = bot['2'] - 0.30
    # left column
    y = ycol
    for k in '35':
        y0, tx = panel(ax, fig, xl, y, CW, k, rows[k][0], items[k])
        top[k], bot[k] = y, y0; alltxt += tx
        y = y0 - VG
    f49.arrow(ax, xl + CW / 2, bot['2'], xl + CW / 2, top['3'], color='0.40', lw=1.0, ms=7)
    f49.arrow(ax, xl + CW / 2, bot['3'], xl + CW / 2, top['5'], color='0.40', lw=1.0, ms=7)
    # right column: 3.5 full column width, 3.6 smaller and set to the right
    vio = COL['4'][0]
    y0, tx = panel(ax, fig, xr, ycol, CW, '4', rows['4'][0], items['4'])
    top['4'], bot['4'] = ycol, y0; alltxt += tx
    w6 = CW * (0.80 if variant == 'col' else 0.72)
    x6 = xr + CW - w6
    top['6'] = bot['4'] - 0.30
    y0, tx = panel(ax, fig, x6, top['6'], w6, '6', rows['6'][0], items['6'])
    bot['6'] = y0; alltxt += tx
    xa6 = x6 + w6 / 2
    f49.arrow(ax, xa6, bot['4'], xa6, top['6'], color=vio, lw=0.6, ms=5)
    lab_c = ax.text(xa6 + 0.04, (bot['4'] + top['6']) / 2, geo['coarse_label'], ha='left', va='center', fontsize=FS_TAG,
                    color=vio, zorder=7)
    # 'same search': thin arrow 3.4 -> 3.2 (up, in the right column)
    xs = xr + CW / 2
    f49.arrow(ax, xs, top['4'], xs, bot[geo['back']], color=vio, lw=0.6, ms=5)
    lab_s = ax.text(xs + 0.04, (top['4'] + bot[geo['back']]) / 2, geo['back_label'], ha='left', va='center', fontsize=FS_TAG,
                    color=vio, zorder=7)
    # output boxes at a common level
    yo = min(bot['5'], bot['6']) - 0.22
    yf, tf = outbox(ax, fig, xl, yo, CW, geo['outputs'][0])
    yl, tl = outbox(ax, fig, xr, yo, CW, geo['outputs'][1])
    f49.arrow(ax, xl + CW / 2, bot['5'], xl + CW / 2, yo, color='0.40', lw=1.0, ms=7)
    xb = xr + (x6 - xr) / 2                      # 3.4 -> limits, in the free strip left of 3.6
    f49.arrow(ax, xb, bot['4'], xb, yo, color=vio, lw=1.0, ms=7)
    f49.arrow(ax, xa6, bot['6'], xa6, yo, color=vio, lw=1.0, ms=7)
    assert x6 - xr >= 0.12, 'no room for the 3.4 -> limits arrow'
    alltxt += [geo['coarse_label'], geo['back_label'], tf, tl] + ['3.%s  %s' % (k, rows[k][0]) for k in rows]
    low = ' '.join(alltxt).lower()
    bad = [b for b in BANNED if b in low]
    assert not bad, bad
    assert not re.search(r'\b\d{2,}\s+(?:of|systems|stars|windows|features)\b', low), 'count in the diagram'
    lo = min(yf, yl)
    ax.set_ylim(lo - 0.02, H)
    fig.set_size_inches(W, H - lo + 0.02)
    # labels must not overlap boxes' text: check against all texts drawn
    r = fig.canvas.get_renderer()
    others = [t for t in ax.texts if t not in (lab_c, lab_s)]
    for lab in (lab_c, lab_s):
        bb = lab.get_window_extent(renderer=r)
        for t in others:
            assert not bb.overlaps(t.get_window_extent(renderer=r)), ('label overlaps', lab.get_text(), t.get_text()[:30])
        assert bb.x1 <= fig.bbox.x1, ('label outside figure', lab.get_text())
    name = os.environ.get('FIG58_NAME', 'pipeline_v58') if variant == 'col' else 'pipeline_text_v58'
    p = os.path.join(OUT, name + '.pdf')
    w = ff.save_to_width(fig, p, ff.COL_PT if variant == 'col' else ff.TEXT_PT, pad_inches=0.01)
    fig.savefig(p.replace('.pdf', '.png'), bbox_inches='tight', pad_inches=0.01, dpi=240)
    plt.close(fig)
    info = dict(file=name, width_pt=w, height_in=H - lo + 0.02, titles_mtime=mt, macros=M, geometry=geo,
                titles={k: rows[k][0] for k in rows}, items={k: rows[k][1] for k in rows}, drawn=items)
    json.dump(info, open(os.path.join(RES, name + '_info.json'), 'w'), indent=1, ensure_ascii=False)
    print('wrote %s (%.2f pt wide, %.2f in tall)' % (p, w, info['height_in']))
    return info


if __name__ == '__main__':
    f49.style()
    v = sys.argv[1] if len(sys.argv) > 1 else 'col'
    for x in (('col', 'text') if v == 'both' else (v,)):
        draw(x)
