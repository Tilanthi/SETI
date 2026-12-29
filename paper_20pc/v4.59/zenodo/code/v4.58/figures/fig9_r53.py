#!/usr/bin/env python3
r"""fig9_r53.py -- r53-FIG (FIG53-3, C53-5): fig9_r52.py WITHOUT the coherence shading (panel a: legend entry gone); kappa CrB step
from the r53 inputs (fig_r53.inputs_r53).  Panel (b) is built for the record checks only, also without shading.
fig9_r52.py -- r52-FIG (FIG52-3): fig9_r51.py with the shading labelled an illustrative calibration bracket (labels only).
fig9_r51.py -- r51-FIG: Fig. 9 of v4.51, derived from the record script fig8_v49.py (v4.50 tree) with label/panel
changes only (rules_r51 FIG51-1/2): argv[1] = "a" -> panel (a) alone at column width (figures/occ_limits_v51.pdf);
"ab" -> both panels at text width without the Price et al. points (figures/occ_limits_ab_v51.pdf, fallback).
Run in the fig_r51 shadow (CHAIN_DIR); inputs exactly as fig8_v49 (r49inputs/R49/results/L = fig9 inputs).
Record docstring follows.


Same drawing as occ_r43.py's Fig. 8 (panel a: systems at or below each EIRP, nominal with the favourable-adverse range;
panel b: 95 per cent upper limit on the occurrence probability with its range, the floor 1-0.05^(1/N), Price+20 points),
  panel a  r49inputs/R49/results/L/system_limits_L.csv (ul_nom_W / ul_fav_W / ul_adv_W of the secure systems; = Table 5)
  panel b  r49inputs/R49/results/L/occ_curve_L.csv (E, f_p_nom, f_p_fav, f_p_adv) -- L's occurrence curve after its fold.
           If L has not written it yet, panel b falls back to the record curve occ_curve_r43.csv and the figure is
           marked PROVISIONAL (exit 2 unless I49_DRY=1): the bound would not match \ZlFninefive.
Run at the chain root (i49_make.py, after l_r49.py).  Checks (\Ul, \Jl, \Gl first, else \Kl): F1 N secure systems = \KlNSys; F2 floor drawn at
1-0.05^(1/N) inside the axis and no curve below it; F3 the curve at 1e15 W = \KlFninefiveExact per cent (0.05).
"""
import csv
import json
import math
import os
import re
import sys

import numpy as np

C = os.getcwd()
os.environ['CHAIN_DIR'] = C          # figs_r38 resolves the tree from CHAIN_DIR (else from this script's folder)
sys.path.insert(0, C)
import figs_r38 as FG  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

DRY = os.environ.get('I49_DRY') == '1'
VAR = sys.argv[1] if len(sys.argv) > 1 else 'a'
assert VAR in ('a', 'ab'), VAR
LD = os.path.join(C, 'r49inputs', 'R49', 'results', 'L')
if not os.path.exists(os.path.join(LD, 'system_limits_L.csv')):
    LD = os.path.join(C, 'r48inputs', 'R48', 'results', 'L')
    print('  fig8_v49: v4.58 L limits missing -> v4.58 L record limits (%s)' % LD)
FAIL = []


def ck(label, ok, detail=''):
    print('  %-4s %s  %s' % ('PASS' if ok else 'FAIL', label, detail))
    if not ok:
        FAIL.append(label)


def mac(name):
    for alt in (('Ul' + name[2:]) if name.startswith('Kl') else None, ('Jl' + name[2:]) if name.startswith('Kl') else None,
                ('Gl' + name[2:]) if name.startswith('Kl') else None, name):   # r49 \Ul, r48 \Jl, r47 \Gl, r46 \Kl
        v = _mac(alt) if alt else None
        if v is not None:
            return v
    return None


def _mac(name):
    for f in sorted(os.listdir('numbers')):
        if f.startswith('survey_numbers') and f.endswith('.tex'):
            m = re.search(r'\\(?:re|provide)?newcommand\{\\%s\}\{([^}%%]*)' % name, open(os.path.join('numbers', f)).read())
            if m and m.group(1):
                return m.group(1)
    return None


rows = list(csv.DictReader(open(os.path.join(LD, 'system_limits_L.csv'))))
sec = [r for r in rows if r['ul_nom_W'] not in ('', 'nan')]
N = len(sec)
ck('F1 secure systems in system_limits_L.csv = \\KlNSys', mac('KlNSys') is not None and N == int(mac('KlNSys')),
   '%d vs %s' % (N, mac('KlNSys')))
ulv = lambda k: np.sort([float(r[k]) for r in sec])  # noqa: E731
curf = os.path.join(LD, 'occ_curve_L.csv')
prov = not os.path.exists(curf)
CUR = list(csv.DictReader(open(curf if not prov else os.path.join(C, 'occ_curve_r43.csv'))))
Ep = np.array([float(r['E']) for r in CUR])
cl = lambda k: np.minimum([float(r[k]) for r in CUR], 1.0)  # noqa: E731
FLOOR = 1 - 0.05 ** (1.0 / N)

FG.style()
ARE = FG.numval(FG.tv('AreciboW'))
LIT = json.load(open(FG.path_in(os.path.join('r39inputs', 'T4', 'literature_T4.json'))))
E = np.logspace(13, 17.3, 400)
if VAR == 'a':
    fig, a = plt.subplots(1, 1, figsize=(3.4, 2.5))
else:
    fig, ax = plt.subplots(1, 2, figsize=(7.0, 2.5))
    a = ax[0]
cnt = lambda v: np.searchsorted(v, E, side='right')  # noqa: E731
a.step(E, cnt(ulv('ul_nom_W')), where='post', color=FG.BLUE, label='upper limit (most sensitive window)')
assert len(ulv('ul_nom_W')) == 60, 'FIG53-3: 60 steps'
print('R53 kappa CrB step at %.4g W' % [float(r['ul_nom_W']) for r in sec if r['system'] == 'kap CrB'][0])
nv = sorted(float(r['ul_nom_W']) for r in sec if r.get('coherence', 'measured') != 'measured')
if nv:   # coherence not measured in the limit-setting EB: a cross at the system's step of the nominal curve
    un = ulv('ul_nom_W')
    a.plot(nv, [int(np.searchsorted(un, x, side='right')) for x in nv], 'x', color=FG.BLACK, ms=4.5, mew=0.7, zorder=4,
           label='coherence not measured')
a.axvline(ARE, color=FG.BLACK, ls=':', lw=0.7)
a.axvline(1e15, color=FG.BLACK, ls=':', lw=0.7)
a.text(ARE * 1.15, 0.93 * N, 'Arecibo\nradar', fontsize=6.8, va='top')
a.set_xscale('log'); a.set_xlim(1e13, 1e17); a.set_ylim(0, N + 2)
a.set_xlabel('EIRP (W)'); a.set_ylabel('systems at or below this EIRP')
a.legend(loc='lower right')
if VAR == 'ab':
    a.set_title('(a) upper limits, %d systems' % N, loc='left')
b = ax[1] if VAR == 'ab' else plt.figure().add_subplot()   # panel (b) built for the checks only when VAR == 'a'
b.plot(Ep, cl('f_p_nom'), color=FG.BLUE, label='95 per cent upper limit')
fln = b.axhline(FLOOR, color=FG.GREY, ls=':', lw=0.8)
b.text(8e16, FLOOR * 1.12, 'floor for %d systems' % N, fontsize=6.8, ha='right', va='bottom')
for k, (f, e) in ([] and LIT['price2020']['prevalence'].items()):   # r51-FIG: Price et al. points removed (CL-C2)
    b.plot([e], [f], {'GBT_L': 'o', 'GBT_S': 's', 'Parkes_10cm': '^'}[k], mfc='none', mec=FG.BLACK, ms=4,
           label='Price+20 %s' % k.replace('_', ' ').replace('10cm', '10 cm'))
b.set_xscale('log'); b.set_yscale('log'); b.set_xlim(1e13, 1e17); b.set_ylim(0.03, 1.3)   # r51: was 1e12-1e17, 3e-4-1 (only the Price points lay outside)
b.set_xlabel('EIRP (W)'); b.set_ylabel('occurrence probability')
b.legend(loc='lower left', bbox_to_anchor=(0.0, 0.14)); b.set_title('(b) upper limit on the occurrence probability', loc='left')
fig.tight_layout()
fig.canvas.draw()
lo_, hi_ = b.get_ylim()
nomc = np.array([float(r['f_p_nom']) for r in CUR]); nomc = nomc[np.isfinite(nomc)]
ck('F2 floor 1-0.05^(1/N) = %.4f inside the axis, no curve below it' % FLOOR,
   lo_ < FLOOR < hi_ and nomc.min() >= FLOOR * (1 - 1e-6), 'min curve %.4f' % nomc.min())
f15 = float(np.interp(15.0, np.log10(Ep[np.isfinite(cl('f_p_nom'))]), cl('f_p_nom')[np.isfinite(cl('f_p_nom'))])) * 100
want = mac('KlFninefiveExact')
ck('F3 curve at 1e15 W = \\KlFninefiveExact (%s per cent)' % want, (not prov) and want is not None and abs(f15 - float(want)) < 0.051,
   '%.2f per cent%s' % (f15, ' (PROVISIONAL: record curve, occ_curve_L.csv missing)' if prov else ''))
_ok = np.isfinite(cl('f_p_nom'))   # r49: the 1e16 W value the text quotes (f95 5.3 per cent)
f16 = float(np.interp(16.0, np.log10(Ep[_ok]), cl('f_p_nom')[_ok])) * 100
want16 = _mac('JoFninefiveSixteen')
if want16 is not None:
    ck('F3b curve at 1e16 W = \\JlFninefiveSixteen (%s per cent)' % want16, (not prov) and abs(f16 - float(want16)) < 0.051, '%.2f per cent' % f16)
FG.save(fig, 'occ_limits_v53.pdf' if VAR == 'a' else 'occ_limits_ab_v53.pdf', width='col' if VAR == 'a' else 'text')
if FG.FAIL:
    FAIL.append('figure: ' + ' '.join(FG.FAIL))
print('fig8_v49: %s; %d FAIL' % ('PROVISIONAL (record occurrence curve)' if prov else 'L curve', len(FAIL)))
sys.exit(0 if not FAIL or DRY else (2 if prov else 1))
