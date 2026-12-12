#!/usr/bin/env python3
r"""fig_n9_r38.py (r38-S2, plan B.4 N9): the Lupus star's unattributed crossings, drawn from the retained spectra.

Writes figures/fig_lupus_r38.pdf.  No macros of its own (every number on the figure is read from the macro layer or
from the frozen inputs below, never typed here).

Inputs:
  r38inputs/S2/figdata_lupus_r38.npz/.json -- the host-side extract (figdata_lupus_r38.py, run on the SETI host with
      the survey's own estimator): per crossing, the inverse-variance de-drifted stack at the crossing's fitted drift,
      in units of its own noise, over +-220 channels, at the star and at the 8 retained control positions of the
      window; its gate reproduces the published T* of every crossing to < 1e-6.
  lines_r38.json (round 3820) -- the candidate transitions (OCS, H2CO, c-C3H2, DCO+, SiO, DCN, CH3OH, HC3N) of each
      crossing's own window, their offsets at v_r = 0 and at the cloud velocity, the cloud velocity in both frames.
  vis_r37.json -- the visibility test of each crossing (rho = Re/sigma / T*, compact or not; the source of Table 9's
      rho and compactness columns); the macro layer -- \LsLupVco, \MaskHalfKms, \ZbOcsDvCloud.

Panels: one per unattributed crossing, in sky-frequency order.  x = velocity offset from the crossing in the star's
frame (v_r = 0); y = the de-drifted statistic T.  Star: orange; the 8 retained controls: grey; trigger: dotted.
Each candidate transition is drawn where gas at the Lupus cloud velocity would put it (solid tick, accent colour for
the one within the mask half-width, OCS J=18-17; dark grey otherwise), with a light band of +-\MaskHalfKms km/s about
the crossing.

Assertions F1-F4; drives 1-4.
"""
import glob
import json
import os
import re
import sys

import numpy as np
import matplotlib
matplotlib.use('Agg')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import figfloor_r17 as ff                                        # noqa: E402
ff.pin_epoch()
import matplotlib.pyplot as plt                                  # noqa: E402

plt.rcParams.update({
    'font.family': 'serif', 'font.serif': ['STIXGeneral', 'DejaVu Serif', 'Times New Roman'],
    'mathtext.fontset': 'stix', 'font.size': 7.0, 'axes.linewidth': 0.6,
    'xtick.major.width': 0.5, 'ytick.major.width': 0.5, 'xtick.major.size': 2.2, 'ytick.major.size': 2.2,
    'pdf.fonttype': 42, 'ps.fonttype': 42, 'figure.dpi': 200})
C = 299792.458
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else 0
SFX = '' if DRIVE == 0 else '_drive%d' % DRIVE
FIG = (os.path.join(HERE, 'figures', 'fig_lupus_r38.pdf') if DRIVE == 0     # a driven run writes only to TMPDIR
       else os.path.join(os.environ.get('TMPDIR', '/tmp'), 'fig_lupus_r38_drive%d.pdf' % DRIVE))
COL_STAR, COL_CTRL, COL_ACC, COL_LINE = '#d9730d', '#9a9a9a', '#c0185d', '#404040'
TEXN = {'OCS': 'OCS', 'H2CO': r'H$_2$CO', 'c-HCCCH': r'c-C$_3$H$_2$', 'DCO+': r'DCO$^+$', 'SiO': 'SiO',
        'DCN': 'DCN', 'CH3OH': r'CH$_3$OH', 'HC3N': r'HC$_3$N'}
XR = 140.0
FAIL = []


def ck(name, ok, detail=''):
    print('  %-66s %s  %s' % (name[:66], 'PASS' if ok else 'FAIL', detail))
    if not ok:
        FAIL.append(name.split()[0])


def macro(name):
    pat = re.compile(r'\\(?:new|renew|provide)command\{\\%s\}\{((?:[^{}]|\{[^{}]*\})*?)\}' % name)
    v = None
    for fn in sorted(glob.glob(os.path.join(HERE, 'numbers/survey_numbers*.tex'))):
        if '_drive' in fn:
            continue
        for mm in pat.finditer(open(fn, encoding='utf-8', errors='ignore').read()):
            if mm.group(1).strip():
                v = mm.group(1).strip()
    if v is None:
        raise SystemExit('macro %s not found' % name)
    return v


D = np.load(os.path.join(HERE, 'r38inputs/S2/figdata_lupus_r38.npz'))
DM = json.load(open(os.path.join(HERE, 'r38inputs/S2/figdata_lupus_r38.json')))['crossings']
LN = json.load(open(os.path.join(HERE, 'lines_r38.json')))
LED = json.load(open(os.path.join(HERE, 'ledger.json')))['rows']
HALF = float(macro('MaskHalfKms'))
VC = float(macro('LsLupVco'))
if DRIVE == 1:                                   # F1: an extract that is not the ledger's crossing
    DM[2] = dict(DM[2], T_pub=DM[2]['T_pub'] + 0.01)
if DRIVE == 2:                                   # F2: a candidate drawn in the wrong frame (sky, not star)
    LN['rows'] = [dict(r, cand_lines=[dict(x, dv_cloud=x['dv_cloud'] - 26.5) for x in r.get('cand_lines', [])])
                  for r in LN['rows']]

LUP = sorted([r for r in LN['rows'] if r['group'] == 'lupus' and not r['attributed']], key=lambda r: r['f_topo'])
LEDU = sorted([r for r in LED if r['star'].replace(' ', '').startswith('ALMAJ1537') and not r['attributed']],
              key=lambda r: r['freq'])
ck('F1 the extract is the ledger\'s unattributed Lupus crossings (block, sky frequency, T* to 5e-4) and the '
   'lines record is the same set', len(DM) == len(LEDU) == len(LUP) == 4
   and all(d['eb'] == r['eb'] and abs(d['f_topo_GHz'] - r['freq']) < 1e-6 and abs(d['T_pub'] - r['tstar']) < 5e-4
           and abs(q['f_topo'] - r['freq']) < 1e-6 for d, r, q in zip(DM, LEDU, LUP)),
   ', '.join('%.3f' % r['freq'] for r in LEDU))
# F2: a line's position at the cloud velocity is its v_r = 0 position shifted by the cloud's star-frame velocity
_vcs = LUP[0]['v_cloud_star']
_f2 = [abs((x['dv'] - x['dv_cloud']) - (-_vcs)) for r in LUP for x in r['cand_lines']]
if DRIVE == 3:
    _vcs += 5.0
ck('F2 each candidate is drawn at the cloud velocity in the star frame (dv - dv_cloud = -v_cloud,star = %+.2f)'
   % -LUP[0]['v_cloud_star'], max(_f2) < 0.05 and abs(_vcs - (VC - LUP[0]['v_sun'])) < 1e-6,
   'max deviation %.3f km/s' % max(_f2))

FIGW = ff.COL_PT / 72.27
fig, axs = plt.subplots(4, 1, figsize=(FIGW, 1.30 * 4 + 0.35), sharex=True)
VIS = [v for v in json.load(open(os.path.join(HERE, 'vis_r37.json')))['rows'] if 'J1537' in v['star']]
n_acc = 0
for k, (ax, r, d) in enumerate(zip(axs, LUP, DM)):
    Ts, Tc, fr = D['T_star_%d' % k], D['T_ctrl_%d' % k], D['freqs_%d' % k]
    ratio = r['f_star'] / r['f_topo']                          # sky -> star frame (v_r = 0) for this block
    x = C * (fr * 1e-9 * ratio - r['f_star']) / r['f_star']
    ok = np.isfinite(x) & (np.abs(x) <= XR)
    ax.axvspan(-HALF, HALF, color='#f3e3d3', lw=0, zorder=0)
    for c in Tc:
        ax.plot(x[ok], c[ok], color=COL_CTRL, lw=0.35, alpha=0.8, zorder=1)
    ax.plot(x[ok], Ts[ok], color=COL_STAR, lw=0.8, zorder=3)
    ax.axhline(5.0, color='k', lw=0.5, ls=':', zorder=2)
    seen, lab = [], []
    for ln in r['cand_lines']:
        xl = -ln['dv_cloud']
        if abs(xl) > XR or any(q[0] == ln['mol'] and abs(q[1] - xl) < 2.0 for q in seen):
            continue
        seen.append((ln['mol'], xl))
        acc = abs(ln['dv_cloud']) <= HALF
        n_acc += acc
        col = COL_ACC if acc else COL_LINE
        # stagger a label that would run into the previous one
        lvl = 1 if (lab and abs(lab[-1][0] - xl) < 45 and lab[-1][1] == 0) else 0
        lab.append((xl, lvl))
        y0 = 5.6 + 1.15 * lvl
        ax.plot([xl, xl], [y0, y0 + 0.9], color=col, lw=1.1 if acc else 0.7, zorder=4)
        right = xl > XR - 30
        ax.text(xl + (-2.5 if right else 2.5), y0 + 0.45, TEXN.get(ln['mol'], ln['mol']), color=col, fontsize=6.6,
                ha='right' if right else 'left', va='center')
    # the visibility test (Table 9), by sky-frequency key
    vv = [v for v in VIS if v['eb'] == r['eb'] and abs(v['f_topo_GHz'] - r['f_topo']) < 6e-4]
    assert len(vv) == 1, (r['f_topo'], len(vv))
    ax.text(-XR + 3, 9.75, r'%.3f GHz   $T_\star$ %.2f   $\rho$ %.2f (%s)' % (r['f_topo'], d['T_pub'], vv[0]['rho'],
            'compact' if vv[0]['compact'] else 'not compact'), fontsize=6.8, va='top', ha='left')
    ax.set_ylim(-4.2, 10.2)
    ax.set_xlim(-XR, XR)
    ax.set_yticks([-4, 0, 4, 8])
    ax.set_ylabel(r'$T$')
axs[-1].set_xlabel(r'frequency offset from the crossing, $c\,(\nu-\nu_\star)/\nu_\star$ (km s$^{-1}$)')   # r38-I (E3 M8)
_hs, = axs[-1].plot([], [], color=COL_STAR, lw=0.8, label='star')
_hc, = axs[-1].plot([], [], color=COL_CTRL, lw=0.6, label='8 retained controls')
axs[-1].legend(handles=[_hs, _hc], loc='lower left', fontsize=6.6, frameon=False, ncol=2, handlelength=1.6,
               borderaxespad=0.2, columnspacing=1.0)
fig.subplots_adjust(left=0.13, right=0.98, top=0.99, bottom=0.075, hspace=0.08)
if DRIVE == 4:
    n_acc += 1
ck('F3 exactly one candidate transition lies within the mask half-width of a crossing at the cloud velocity '
   '(OCS, as lines_r38 \\ZbOcsDvCloud)', n_acc == 1 and abs(float(macro('ZbOcsDvCloud').replace('$-$', '-'))) <= HALF,
   '%d accent lines' % n_acc)
os.makedirs(os.path.dirname(FIG), exist_ok=True)
_w = ff.save_to_width(fig, FIG, ff.COL_PT)
ck('F4 the PDF is the single-column width (%.2f pt)' % ff.COL_PT, abs(_w - ff.COL_PT) < 0.05, '%.2f pt' % _w)
print('wrote', FIG)
if FAIL:
    print('FAILED: ' + ' '.join(FAIL))
    sys.exit(1)
print('ALL PASS')
