#!/usr/bin/env python3
"""fig_cofeat_r51.py -- r51-FIG copy of v4.58 V fig_cofeat_v49.py: type raised to >= 6.6 pt (rules_r51 FIG51-3; labels only),
output dir = argv[2], file cofeat_v54.  Record docstring:

Top row: spectrum at the star from the search data (time-weighted mean at zero drift, running-median baseline removed, record
weights), against LSRK velocity (radio convention). TWA 3A also shows the same data summed along the feature's best-fitting
trial drift. Marked: the feature, the catalogued CO velocity of the cloud (Dame et al. 2001) or the disc's systemic velocity
(Czekala et al. 2021). Bottom row: integrated emission over the feature's velocities from the ALMA archive pipeline image
(planes fetched by v49_cube.py, moment 0 by v49_maps.py), with the beam and the star.
Inputs: tmpV/pull (spec/*.npz, map_*.npz, cloud_all.json).  Output: results/V/figures/cofeat_v49.{pdf,png} (figure*, textwidth).
Usage: python3 fig_cofeat_v49.py PULLDIR
"""
import json
import os
import sys

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt                       # noqa: E402
from matplotlib.patches import Ellipse, Circle        # noqa: E402

PULL = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
R49 = os.path.dirname(os.path.dirname(HERE))
OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)
TEXT_IN = 513.11743 / 72.27
BLACK, GREY, ORANGE, BLUE, RED = '0.15', '0.55', '#D55E00', '#0072B2', '#CC79A7'
RED_TXT = '#A0457E'
import sys as _s; _s.path.insert(0, '<work>/SETI/r48build/i48/chain'); import figfloor_r17 as ff
plt.rcParams.update({
    'font.family': 'serif', 'font.serif': ['STIXGeneral', 'DejaVu Serif', 'Times New Roman'], 'mathtext.fontset': 'stix',
    'font.size': 8.0, 'axes.titlesize': 8.0, 'axes.labelsize': 8.0, 'xtick.labelsize': 7.0, 'ytick.labelsize': 7.0,
    'legend.fontsize': 6.6, 'axes.linewidth': 0.6, 'xtick.major.width': 0.6, 'ytick.major.width': 0.6,
    'xtick.direction': 'in', 'ytick.direction': 'in', 'xtick.top': True, 'ytick.right': True,
    'figure.dpi': 200, 'savefig.dpi': 200, 'pdf.fonttype': 42, 'ps.fonttype': 42,
})
cloud = {r['eb']: r for r in json.load(open(os.path.join(PULL, 'cloud_all.json')))}
M0SIG = json.load(open(os.path.join(PULL, 'm0sig.json')))
SIGUSED = {}
SYS = dict(
    HD285968=dict(title='HD 285968', ebs=['A002_Xd98580_X3bf6', 'A002_Xdb4b9a_X108f', 'A002_Xdb7ab7_X5b4e'], map='map_HD285968',
                  ref=6.5, reflab=' cloud', win=12.0, mapr=36.0),
    HD139084=dict(title='HD 139084', ebs=['A002_Xcd8029_Xb6b0'], map='map_HD139084', ref=-20.8, reflab='Galactic cloud',
                  win=12.0, mapr=10.0),
    TWA3A=dict(title='TWA 3A', ebs=['A002_Xd40be0_X749c'], map='map_TWA3A', ref=1.22, reflab='disc centre', win=12.0, mapr=1.2),
)
fig, axs = plt.subplots(2, 3, figsize=(TEXT_IN, 4.55), gridspec_kw=dict(height_ratios=[1.0, 1.25], hspace=0.42, wspace=0.55))
fig.subplots_adjust(left=0.075, right=0.935, top=0.93, bottom=0.085)
for j, (key, S) in enumerate(SYS.items()):
    a = axs[0, j]
    vfeat = None
    for i, eb in enumerate(S['ebs']):
        z = np.load(os.path.join(PULL, 'spec', eb + '_spec.npz'))
        vl = cloud[eb]['v_sys_lsr'] + z['v_radio']
        c = int(z['chan'])
        vf = vl[c] if vfeat is None else vfeat
        vfeat = vf
        m = np.abs(vl - vf) <= S['win']
        o = np.argsort(vl[m])
        lw, col = (0.9, BLACK) if i == 0 else (0.6, GREY)
        a.step(vl[m][o], 1e3 * z['S0'][m][o], where='mid', lw=lw, color=col,
               label=('zero drift' if key == 'TWA3A' else ('first observation' if (len(S['ebs']) > 1 and i == 0) else
                      ('other observations' if i == 1 else None))))
        if key == 'TWA3A':
            a.step(vl[m][o], 1e3 * z['Sd'][m][o], where='mid', lw=0.8, color=ORANGE, label='along the path of largest $T$')
    a.axvline(vfeat, color=BLUE, lw=0.7, ls='--')
    a.axvline(S['ref'], color=RED, lw=0.7, ls=':')
    a.axhline(0, color=GREY, lw=0.4)
    yl = a.get_ylim()
    a.set_ylim(yl[0], yl[1] + 0.35 * (yl[1] - yl[0]))
    yl = a.get_ylim()
    a.text(vfeat, yl[1] - 0.03 * (yl[1] - yl[0]), 'feature ', color=BLUE, fontsize=6.6, ha='right', va='top', bbox=dict(fc='white', ec='none', pad=0.3), zorder=7)
    a.text(S['ref'], yl[1] - 0.03 * (yl[1] - yl[0]), ' ' + S['reflab'].replace('\n', ' '), color=RED_TXT, fontsize=6.6,
           ha='left', va='top', bbox=dict(fc='white', ec='none', pad=0.3), zorder=7)
    a.set_xlim(vfeat - S['win'], vfeat + S['win'])
    a.set_xlabel('$v_{\\rm LSR}$ (km s$^{-1}$)')
    if j == 0:
        a.set_ylabel('flux density at the star (mJy)')
    a.set_title(S['title'], fontsize=8.4)
    if key != 'HD139084':
        lg = a.legend(loc='upper left', bbox_to_anchor=(0.0, 0.90), frameon=True, framealpha=1.0, facecolor='white', edgecolor='none', handlelength=1.2, borderaxespad=0.2, borderpad=0.2); lg.set_zorder(8)
    # map
    b = axs[1, j]
    Mz = np.load(os.path.join(PULL, S['map'] + '.npz'))
    m0, X, Y, sig = Mz['m0'], Mz['X'], Mz['Y'], float(Mz['sig'])
    bmaj, bmin, bpa = [float(t) for t in Mz['beam']]
    R = S['mapr']
    ext = [X.max(), X.min(), Y.min(), Y.max()]
    vmax = np.nanpercentile(np.abs(m0[(np.abs(X) <= R) & (np.abs(Y) <= R)]), 99.5)
    im = b.imshow(1e3 * m0, origin='lower', extent=[X[0, 0], X[0, -1], Y[0, 0], Y[-1, 0]], cmap='RdBu_r',
                  vmin=-1e3 * vmax, vmax=1e3 * vmax, interpolation='nearest')
    sg = (M0SIG.get(key) or {}).get('sigma_Jy_kms')
    if sg is None:   # TWA 3A: fetched planes all within the disc line -> robust sigma of the map away from the disc (> 3 beams)
        far = np.hypot(X, Y) > 3 * bmaj
        mm_ = m0[far & np.isfinite(m0)]
        sg = 1.4826 * float(np.median(np.abs(mm_ - np.median(mm_))))
    SIGUSED[key] = sg
    b.contour(X, Y, m0, levels=[3 * sg], colors=[BLACK], linewidths=0.5)
    b.contour(X, Y, m0, levels=[-3 * sg], colors=[BLACK], linewidths=0.5, linestyles='dashed')
    b.set_xlim(R, -R); b.set_ylim(-R, R)
    b.plot([0], [0], marker='+', color=BLACK, ms=7, mew=0.9)
    e = Ellipse((R * 0.78, -R * 0.78), bmin, bmaj, angle=-bpa, fc='none', ec=BLACK, lw=0.7)
    b.add_patch(e)
    b.set_xlabel('offset east (arcsec)')
    if j == 0:
        b.set_ylabel('offset north (arcsec)')
    cb = fig.colorbar(im, ax=b, fraction=0.046, pad=0.03)
    cb.set_label('mJy beam$^{-1}$ km s$^{-1}$', fontsize=6.6)
    cb.ax.tick_params(labelsize=6.6)
fig.text(0.008, 0.955, '(a)', fontsize=7.6, va='top')
fig.text(0.008, 0.50, '(b)', fontsize=7.6, va='top')
os.makedirs(OUT, exist_ok=True)
w = ff.save_to_width(fig, os.path.join(OUT, 'cofeat_v54.pdf'), ff.TEXT_PT, pad_inches=0.02)
fig.savefig(os.path.join(OUT, 'cofeat_v54.png'), dpi=220, bbox_inches='tight', pad_inches=0.02)
print('width', w)
pass
print('sigma used', SIGUSED)
print('wrote', OUT)
