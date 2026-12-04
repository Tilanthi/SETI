#!/usr/bin/env python3
r"""figs_r38.py -- shared plumbing for the round-38 figure generators (r38 S4).

Imported by fig_n1_r38.py ... fig_n8_r38.py.  Writes nothing on import.

  HOUSE STYLE  the rcParams of make_fig_context_v410.py (serif STIX, 8.4 pt base,
               7 pt ticks, light grid) and the round-38 colour rule (Glenn B.4):
               blue = carrier search (Class A), grey = coarse windows and control
               positions, orange = stars, ONE accent colour for candidates.
  MACRO LAYER  tv(name): the value of \name as the manuscript would print it --
               the LAST definition in \input order of numbers/survey_numbers*.tex,
               drive artefacts, the round-37 draft and the caller's own round
               excluded (repeat_r37.py's reader).  A figure annotates a count
               only through this reader or from a JSON the chain wrote, never
               from a literal.
  SAVE         save(fig, name, width='col'|'text'): the artwork is written at
               EXACTLY the width the float will give it (figfloor_r17
               .save_to_width), with the build's pinned creation date, and the
               smallest line of type is measured on the written PDF against the
               paper's 6.5 pt floor (figfloor_r17.FLOOR_PT).  If the manuscript
               already places the file, the float and width are checked too.
  CHECKS       ck(label, ok, detail) collects failures; finish() writes the
               caller's macro file (its literal path, passed by the caller) and exits
               1 on any failure, so a drive fires by FAILED + exit 1.
  DRIVES       --drive N: every output gets a _driveN suffix; the caller uses N
               to break one input deliberately.

Development hook: CHAIN_DIR (read side) and S4_OUT (write side) may point the
generator at a tree it does not live in; in the chain both default to the
directory of the generator, which is the only configuration make_v437.sh uses.

Author: ASTRA PA (r38 S4 figures), for G. J. White.
"""
import glob
import os
import re
import sys
import warnings

import matplotlib
matplotlib.use('Agg')
import figfloor_r17 as ff                                   # noqa: E402
ff.pin_epoch()
import matplotlib.pyplot as plt                             # noqa: E402

HERE = os.environ.get('CHAIN_DIR') or os.path.dirname(os.path.abspath(sys.argv[0]))
OUTROOT = os.environ.get('S4_OUT') or HERE
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else 0
SFX = '' if DRIVE == 0 else '_drive%d' % DRIVE

# ---------------------------------------------------------------- colours (Glenn B.4)
BLUE = '#0072B2'        # carrier search (Class A)
GREY = '0.55'           # coarse windows, control positions
LGREY = '0.80'
ORANGE = '#E69F00'      # stars
ACCENT = '#D55E00'      # candidates / the adopted reading (one accent only)
BLACK = '0.15'
FS_MIN = ff.FLOOR_PT    # 6.5 pt: the smallest type the paper sets in a figure


def style():
    plt.rcParams.update({
        'font.family': 'serif',
        'font.serif': ['STIXGeneral', 'DejaVu Serif', 'Times New Roman'],
        'mathtext.fontset': 'stix',
        'font.size': 8.0, 'axes.titlesize': 8.0, 'axes.labelsize': 8.0,
        'xtick.labelsize': 7.0, 'ytick.labelsize': 7.0, 'legend.fontsize': 6.8,
        'legend.frameon': True, 'legend.framealpha': 0.92, 'legend.edgecolor': '0.7',
        'axes.grid': True, 'grid.color': '0.88', 'grid.linewidth': 0.4,
        'axes.axisbelow': True, 'axes.linewidth': 0.6,
        'xtick.major.width': 0.6, 'ytick.major.width': 0.6,
        'xtick.minor.width': 0.4, 'ytick.minor.width': 0.4,
        'xtick.major.size': 2.5, 'ytick.major.size': 2.5,
        'lines.linewidth': 1.0,
        'figure.dpi': 200, 'savefig.dpi': 200,
        'pdf.fonttype': 42, 'ps.fonttype': 42, 'pdf.compression': 6,
        'image.composite_image': False,
    })


# ---------------------------------------------------------------- checks
FAIL = []
MAC = {}


def ck(label, ok, detail=''):
    print('  %-74s %s  %s' % (label[:74], 'PASS' if ok else 'FAIL', detail))
    if not ok:
        FAIL.append(label.split()[0])
    return ok


def m(name, value, meaning=''):
    assert name.startswith('Ze') and name.isalpha() and name not in MAC, name
    MAC[name] = (str(value), meaning)


# ---------------------------------------------------------------- the macro layer
_LAY = None


def _mainfile():
    mains = sorted(f for f in os.listdir(HERE) if f.startswith('technosignatures_') and f.endswith('.tex'))
    return mains[-1] if mains else None


def layer(exclude_round=None):
    global _LAY
    if _LAY is not None:
        return _LAY
    order = []
    mf = _mainfile()
    if mf:
        order = [x + '.tex' for x in re.findall(r'\\input\{(?:numbers/)?(survey_numbers[A-Za-z0-9_]*)\}',
                                                open(os.path.join(HERE, mf), errors='ignore').read())]
    have = {os.path.basename(p) for p in glob.glob(os.path.join(HERE, 'numbers/survey_numbers*.tex'))
            if '_drive' not in p and 'round37draft' not in p
            and (exclude_round is None or 'round%d.' % exclude_round not in os.path.basename(p))}
    files = [f for f in order if f in have] + sorted(have - set(order))
    pat = re.compile(r'\\(?:new|renew|provide)command\{\\([A-Za-z]+)\}\{((?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*)\}')
    L = {}
    for f in files:
        for mm in pat.finditer(open(os.path.join(HERE, 'numbers', f), errors='ignore').read()):
            L[mm.group(1)] = mm.group(2)
    _LAY = L
    return L


def tv(name):
    L = layer()
    if name not in L:
        raise KeyError('macro \\%s is not in the macro layer' % name)
    return L[name]


def has(name):
    return name in layer()


def numval(v):
    """A printed number back to a float ('\\ensuremath{-}0.8', '+3.32', '$<3\\times10^{-4}$', '13\\,082')."""
    t = v.replace('\\ensuremath{-}', '-').replace('$', '').replace('\\,', '').replace('{,}', '')
    t = t.replace('\\thinspace', '').replace('~', '')
    mm = re.search(r'[-+]?\d+(?:\.\d+)?(?:\s*\\times\s*10\^\{?([-+]?\d+)\}?)?', t)
    if not mm:
        return None
    x = float(re.match(r'[-+]?\d+(?:\.\d+)?', mm.group(0)).group(0))
    if mm.group(1):
        x *= 10.0 ** int(mm.group(1))
    return x


def plain(v):
    """A macro value as plain text for a figure label (mathtext kept)."""
    t = v.replace('\\ensuremath{-}', '\u2212').replace('\\,', ' ').replace('{,}', ',')
    t = t.replace('~', '\u00a0')
    return t


# ---------------------------------------------------------------- paths and saving
def path_out(rel):
    root, ext = os.path.splitext(rel)
    p = os.path.join(OUTROOT, root + SFX + ext)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    return p


def path_in(rel):
    return os.path.join(HERE, rel)


def _placed(relpath):
    """(env, frac) if a v4.38/v4.37 section file or the manuscript includes the figure, else None."""
    # r38-I: the manuscript by name and the section directories (not a broad *.tex of the build root: numbers_check)
    srcs = sorted(glob.glob(os.path.join(HERE, 'technosignatures_*.tex'))) \
        + sorted(glob.glob(os.path.join(HERE, 'sections38', '*.tex')))
    for f in srcs:
        s = re.sub(r'(?m)^\s*%.*$', '', open(f, errors='ignore').read())
        mm = re.search(r'\\includegraphics\[([^\]]*)\]\{%s\}' % re.escape(relpath), s)
        if mm:
            head = s[:mm.start()]
            env = 'figure*' if head.rfind('\\begin{figure*}') > head.rfind('\\begin{figure}') else 'figure'
            w = re.search(r'width\s*=\s*([0-9.]*)\s*\\(columnwidth|textwidth|linewidth)', mm.group(1))
            frac = float(w.group(1)) if w and w.group(1) else 1.0
            return env, frac, w.group(2) if w else None, os.path.basename(f)
    return None


def save(fig, name, width='col'):
    """Write figures/<name> at exactly the float width; measure the type floor on the file."""
    target = ff.COL_PT if width == 'col' else ff.TEXT_PT
    rel = 'figures/' + name
    p = path_out(rel)
    # pre-solve the canvas width: the trimmed width is affine in the canvas width, but where fixed-size
    # labels dominate its slope is small and figfloor's fixed-point steps converge too slowly; two
    # measurements give the line, and save_to_width then closes the last tenth of a point on the file.
    h_in = fig.get_size_inches()[1]
    ws = []
    for w in (fig.get_size_inches()[0], fig.get_size_inches()[0] * 1.25):
        fig.set_size_inches(w, h_in)
        fig.canvas.draw()
        ws.append((w, fig.get_tightbbox(fig.canvas.get_renderer()).width + 0.04))
    (w1, t1), (w2, t2) = ws
    slope = (t2 - t1) / (w2 - w1)
    if slope > 0.05:
        fig.set_size_inches(w1 + (target / 72.0 - t1) / slope, h_in)
    with warnings.catch_warnings(record=True) as _w:
        warnings.simplefilter('always')
        ff.save_to_width(fig, p, target, iters=25, pad_inches=0.02)
    plt.close(fig)
    _miss = sorted({str(x.message) for x in _w if 'missing from font' in str(x.message)})
    ck('F0 %s: every glyph exists in the figure font (no tofu boxes)' % name, not _miss, _miss or 'none missing')
    lines, spans, nat, hei, stamp = ff.lines_pt(p)
    small = min(lines) if lines else (0, '')
    ck('F1 %s written %.1f pt wide for a %s float (%.1f pt)' % (name, nat, width, target),
       abs(nat - target) < 0.05, '%.2f x %.2f pt' % (nat, hei))
    ck('F2 %s: smallest line of type %.2f pt >= floor %.1f pt' % (name, small[0], FS_MIN),
       small[0] >= FS_MIN - 5e-3, repr(small[1])[:40])
    ck('F3 %s carries the build epoch' % name, stamp.startswith(ff._EPOCH_STAMP), stamp)
    pl = _placed(rel)
    if pl is None:
        print('  F4 %s is not yet placed by the manuscript (integrator: \\includegraphics[width=\\%s]{%s})'
              % (name, 'columnwidth' if width == 'col' else 'textwidth', rel))
    else:
        want = 'figure' if width == 'col' else 'figure*'
        ck('F4 %s placed in a %s at full width (%s)' % (name, want, pl[3]), pl[0] == want and abs(pl[1] - 1) < 1e-9,
           '%s %s' % pl[:2])
    if DRIVE:
        os.remove(p)              # a drive leaves no artefact behind (macrosource M-clauses)
    return p


def finish(relpath, what):
    """Write the caller's macro file (its LITERAL relative path, for roundcollide.py) and exit 1 on failure."""
    if MAC and not FAIL:
        p = path_out(relpath)
        with open(p, 'w') as fh:
            fh.write('%% %s: %s -- GENERATED by %s, do not hand-edit.\n'
                     % (os.path.basename(relpath), what, os.path.basename(sys.argv[0])))
            for k, (v, mean) in MAC.items():
                fh.write('\\newcommand{\\%s}{%s}%s\n' % (k, v, ('  % ' + mean) if mean else ''))
        print('  wrote %s (%d macros)' % (os.path.relpath(p, OUTROOT), len(MAC)))
    if FAIL:
        print('FAILED: %s' % ', '.join(FAIL))
        sys.exit(1)
    print('ALL CHECKS PASS')
