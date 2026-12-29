#!/usr/bin/env python3
r"""pipeline_r53.py -- r53 FIG (\Pf 5350, FIG53-5): Fig. 4 block diagram with SEVEN numbered boxes = Section 3 of v4.53.

Titles and one-line items are parsed VERBATIM from W/FIG_TITLES.md (the markdown table: | Box | Title | items separated by ' · ' |).
Numbers inside the items (512, +-50 km/s, T values) are templated and filled from the macro files of the r53 tree
(\NCtrl, \MaskHalfKms, \StageNullTrig, \RqThrH, \QgCleanT); each typed number must equal its macro (assert), so the figure cannot
disagree with the text.  Layout (FIG_TITLES): left column = signal path 3.1 -> 3.5; right column = sensitivity path 3.6 -> 3.7,
fed by an arrow 'copies of the data' from 3.2; a thin arrow 3.6 -> 3.4 labelled 'same search'.  No counts, no banned words (assert).
House style and helpers from fig_r49.py.  Items wrapped by measured text width (no item is cut).
Usage: source <work>/SETI/r43build/env.sh; python3 pipeline_r53.py [col|text|both]   -> results/FIG/figures/pipeline_v53.{pdf,png}
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fig_r49 as f49                                   # noqa: E402
import matplotlib.pyplot as plt                          # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402

R53 = os.path.dirname(os.path.dirname(HERE))
RES = os.path.join(R53, 'results', 'FIG')
OUT = os.path.join(RES, 'figures')
TITLES_MD = os.path.join(R53, 'W', 'FIG_TITLES.md')
TREE = '<work>/SETI/r53build/i53/chain'
ff = f49.ff
BLACK = f49.BLACK
COL = {'1': ('#0067A5', '#E6F0F8'), '2': ('#0067A5', '#E6F0F8'),          # data: blue
       '3': ('#B35F00', '#FBEEDC'), '4': ('#007A56', '#E3F3EC'),          # lines: orange; search: green
       '5': ('#8A3F78', '#F6E7F1'),                                        # follow-up: purple
       '6': ('#6B4F9E', '#EEE9F6'), '7': ('#6B4F9E', '#EEE9F6')}          # sensitivity path: violet
BANNED = ('peak', 'slice', 'track', 'tone', 'control', 'union', 'holdout', 'forecast', 'disc line produces drifting features',
          'illustrative', 'upper values')
FS_HEAD, FS_BOX, FS_TAG = 7.2, 6.8, 6.8
LH = FS_BOX * 1.18 / 72.0


def macros():
    """Values of the five macros from the r53 tree (all definitions must agree)."""
    want = ('NCtrl', 'MaskHalfKms', 'StageNullTrig', 'RqThrH', 'QgCleanT', 'KvGridCoef')
    found = {k: set() for k in want}
    files = glob.glob(os.path.join(TREE, '*.tex')) + glob.glob(os.path.join(TREE, 'numbers', '*.tex'))
    for f in files:
        s = open(f, errors='replace').read()
        for k in want:
            for m in re.finditer(r'\\(?:re|provide)?newcommand\{\\%s\}\{([^}]*)\}' % k, s):
                found[k].add(m.group(1).strip())
    for k in want:
        assert len(found[k]) == 1, (k, found[k])
    M = {k: found[k].pop() for k in want}
    M['PzAtmRadMHz'] = json.load(open(os.path.join(R53, 'results', 'Z', 'macros_Z.json')))['PzAtmRadMHz']['value']
    return M


def parse_titles():
    """{n: (title, [items])} from the FIG_TITLES.md table; also its mtime (one redraw per W revision)."""
    rows = {}
    for ln in open(TITLES_MD, encoding='utf-8'):
        m = re.match(r'^\|\s*3\.(\d)\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*$', ln)
        if m:
            rows[m.group(1)] = (m.group(2), [x.strip() for x in m.group(3).split(' · ')])
    assert sorted(rows) == list('1234567'), sorted(rows)
    txt = open(TITLES_MD, encoding='utf-8').read()
    m = re.search(r'thin arrow from 3\.6 back to 3\.(\d)', txt)
    assert m, 'same-search target not stated'
    rows['_back'] = m.group(1)
    ov = os.path.join(RES, 'titles_override_r53.json')
    if os.path.exists(ov):
        for k, (i, old, new) in json.load(open(ov))['items'].items():
            assert rows[k[0]][1][i] == old or rows[k[0]][1][i] == new, (k, rows[k[0]][1][i])
            rows[k[0]][1][i] = new
    for k in '1234567':
        assert 1 <= len(rows[k][1]) <= 3, (k, rows[k])
    return rows, os.path.getmtime(TITLES_MD)


def templ(item, M):
    """Typed numbers -> macro values (assert equal), then mathtext."""
    s = item
    reps = [(r'(?<![\d.])512(?![\d.])', 'NCtrl', lambda v: v),
            (r'±(\d+(?:\.\d+)?) km/s', 'MaskHalfKms', lambda v: '$\\pm$%s km s$^{-1}$' % v),
            (r'T ≥ (5\.5)', 'RqThrH', lambda v: '$T \\geq %s$' % v),
            (r'T ≥ (5)(?![\d.])', 'StageNullTrig', lambda v: '$T \\geq %s$' % v),
            (r'T ≥ (6)(?![\d.])', 'QgCleanT', lambda v: '$T \\geq %s$' % v),
            (r'T = (6)(?![\d.])', 'QgCleanT', lambda v: '$T = %s$' % v),
            (r'statistic (T)\b', None, lambda v: 'statistic $T$'),
            (r'±(\d+(?:\.\d+)?) MHz', 'PzAtmRadMHz', lambda v: '$\\pm$%s MHz' % v),
            (r'(\d+) Hz/s per GHz', 'KvGridCoef', lambda v: '%s Hz s$^{-1}$ per GHz' % v)]
    used = []
    chk = item
    for pat, mac, fmt in reps:
        chk = re.sub(pat, '', chk)
    left = re.findall(r'\d+(?:\.\d+)?', re.sub(r'3\.\d|TWA 3A|Band \d', '', chk))
    assert not left, ('number not tied to a macro', item, left)
    for pat, mac, fmt in reps:
        for m in list(re.finditer(pat, s)):
            typed = m.group(1) if m.groups() else m.group(0)
            if mac:
                assert typed == M[mac], ('W typed %s but \\%s = %s' % (typed, mac, M[mac]))
                used.append(mac)
        s = re.sub(pat, lambda m, f=fmt, mac=mac: f(M[mac] if mac else ''), s)
    return s, used


def wrap(fig, s, width_in, fs):
    """Balanced wrap: the narrowest width that keeps the greedy line count (no orphan words)."""
    g = _wrap(fig, s, width_in, fs)
    n = nlines(g)
    if n == 1:
        return g
    best, w = g, width_in
    while w > 0.3 * width_in:
        w -= 0.02
        t = _wrap(fig, s, w, fs)
        if nlines(t) != n:
            break
        best = t
    return best


def _wrap(fig, s, width_in, fs):
    """Greedy word wrap by measured rendered width (inches)."""
    r = fig.canvas.get_renderer()
    words, lines, cur = re.findall(r'(?:\S*\$[^$]*\$\S*)|\S+', re.sub(r'(TWA|Band) (\w+)', '\\1\u00a0\\2', s)), [], ''
    for w in words:
        trial = (cur + ' ' + w).strip()
        t = fig.text(0, 0, trial, fontsize=fs)
        wi = t.get_window_extent(renderer=r).width / fig.dpi
        t.remove()
        if wi > width_in and cur:
            lines.append(cur); cur = w
        else:
            cur = trial
    lines.append(cur)
    return '\n'.join(lines)


def nlines(s):
    return s.count('\n') + 1


def panel(ax, fig, x0, ytop, w, key, title, items):
    dark, light = COL[key]
    head = wrap(fig, '3.%s  %s' % (key, title), w - 0.22, FS_HEAD)
    hh = 0.05 + nlines(head) * FS_HEAD * 1.18 / 72.0
    pad, gap = 0.05, 0.055
    bw = w - 0.10
    txt = [wrap(fig, s, bw - 0.08, FS_BOX) for s in items]
    hs = [nlines(s) * LH + 0.045 for s in txt]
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
    return y0, h, txt


def save(fig, name, target):
    p = os.path.join(OUT, name + '.pdf')
    w = ff.save_to_width(fig, p, target, pad_inches=0.01)
    fig.savefig(p.replace('.pdf', '.png'), bbox_inches='tight', pad_inches=0.01, dpi=240)
    plt.close(fig)
    print('wrote %s (%.2f pt wide; target %.2f)' % (p, w, target))
    return w


def draw(variant):
    rows, mt = parse_titles()
    M = macros()
    items, used = {}, set()
    back = rows.pop('_back')
    for k, (t, it) in rows.items():
        items[k] = []
        for x in it:
            s, u = templ(x, M)
            items[k].append(s); used.update(u)
    assert used >= {'NCtrl', 'MaskHalfKms', 'StageNullTrig', 'RqThrH', 'QgCleanT'}, used
    if variant == 'col':
        W, LW, RW, G = 3.39, 1.72, 1.29, 0.34
    else:
        W, LW, RW, G = 7.10, 4.05, 2.85, 0.20
    xl, xr = 0.02, 0.02 + LW + G
    H = 12.0
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis('off')
    VG = 0.15
    y = H - 0.02
    top, bot = {}, {}
    alltxt = []
    for k in '12345':
        y0, h, tx = panel(ax, fig, xl, y, LW, k, rows[k][0], items[k])
        top[k], bot[k] = y, y0
        alltxt += tx
        y = y0 - VG
    for k in '1234':
        f49.arrow(ax, xl + LW / 2, bot[k], xl + LW / 2, top[str(int(k) + 1)], color='0.40', lw=1.0, ms=7)
    # right column: 3.6 starts below the level of 3.2 so that the 'copies of the data' arrow leaves 3.2 horizontally
    y6top = bot['2'] - 0.05
    y0, h, tx = panel(ax, fig, xr, y6top, RW, '6', rows['6'][0], items['6'])
    top['6'], bot['6'] = y6top, y0; alltxt += tx
    y0, h, tx = panel(ax, fig, xr, bot['6'] - VG, RW, '7', rows['7'][0], items['7'])
    top['7'], bot['7'] = bot['6'] - VG, y0; alltxt += tx
    vio = COL['6'][0]
    f49.arrow(ax, xr + RW / 2, bot['6'], xr + RW / 2, top['7'], color=vio, lw=1.0, ms=7)
    # 3.2 -> 3.6: 'copies of the data'
    yb = (top['2'] + bot['2']) / 2
    xm = xr + RW / 2
    ax.plot([xl + LW, xm], [yb, yb], color=vio, lw=1.0, zorder=6, solid_capstyle='butt')
    f49.arrow(ax, xm, yb, xm, top['6'], color=vio, lw=1.0, ms=7)
    ax.text(xl + LW + 0.06, yb + 0.03, 'copies of the data', ha='left', va='bottom', fontsize=FS_TAG, color=vio, zorder=7)
    # 3.6 -> 3.4: thin 'same search'
    ys = (top[back] + bot[back]) / 2
    ys = min(max(ys, bot['7'] + 0.10 if back > '4' else ys), top[back] - 0.15)
    f49.arrow(ax, xr, ys, xl + LW, ys, color=vio, lw=0.6, ms=5, ls='-')
    ax.text((xr + xl + LW) / 2, ys + 0.03, 'same\nsearch' if variant == 'col' else 'same search', ha='center', va='bottom', fontsize=FS_TAG, color=vio,
            linespacing=1.0, zorder=7)
    alltxt += ['copies of the data', 'same search'] + ['3.%s  %s' % (k, rows[k][0]) for k in rows]
    low = ' '.join(alltxt).lower()
    bad = [b for b in BANNED if b in low]
    assert not bad, bad
    lo = min(bot['5'], bot['7'])
    ax.set_ylim(lo - 0.02, H)
    fig.set_size_inches(W, H - lo + 0.02)
    name = 'pipeline_v53' if variant == 'col' else 'pipeline_text_v53'
    w = save(fig, name, ff.COL_PT if variant == 'col' else ff.TEXT_PT)
    info = dict(file=name, back=back, width_pt=w, height_in=H - lo + 0.02, titles_mtime=mt, macros=M,
                titles={k: rows[k][0] for k in rows}, items={k: rows[k][1] for k in rows})
    json.dump(info, open(os.path.join(RES, name + '_info.json'), 'w'), indent=1, ensure_ascii=False)
    return info


if __name__ == '__main__':
    f49.style()
    v = sys.argv[1] if len(sys.argv) > 1 else 'col'
    for x in (('col', 'text') if v == 'both' else (v,)):
        print(json.dumps({k: draw(x)[k] for k in ('file', 'width_pt', 'height_in')}))
