#!/usr/bin/env python3
"""fig_r56.py -- r56 FIG generator (\\Yh, run 5670).

  --eps        eps_walk_v56: eps Eri followed through the search, 2x2 at \\textwidth (C56-FIG, FIG56-1..3)
               (a) zero-drift spectrum at the star in the limit-setting window, record line mask shaded
               (b) dynamic spectrum with one carrier at the 90 per cent power along its trial path (record r48 extract, = v4.55 Fig. 4a)
               (c) largest T at the 512 blank-sky positions (record ctrl_max) with the star's value (record star_peak_snr)
               (d) recovery fraction against EIRP (record 4000 injections; 90 per cent point asserted = Table 5 limit)
  --captions   survey_numbers_round5670.tex + macros_FIG.json
Inputs: results/FIG/data/eps56.json (fig56_extract_hyd.py, record products), f2_eps_carrier.json + f2_eps_inj.json (r48 record
extracts), r48 system_limits_L.csv and r55 L tab5_allwin_L55.csv (Table 5 limit).
Usage: python3 fig_r56.py [--eps] [--captions]   (no flag = all)
"""
import csv
import json
import math
import os
import sys

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt                       # noqa: E402
from scipy.stats import norm                          # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
R56 = os.path.dirname(os.path.dirname(HERE))
RES = os.path.join(R56, 'results', 'FIG')
DAT = os.path.join(RES, 'data')
OUT = os.path.join(RES, 'figures')
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, '<work>/SETI/r48build/i48/chain')   # read-only: width helper only
import figfloor_r17 as ff                                 # noqa: E402

BLUE = '#0072B2'
GREY = '0.55'
LGREY = '0.80'
ORANGE = '#E69F00'
ACCENT = '#D55E00'
BLACK = '0.15'
FS = 6.8            # annotation type (>= 6.5 pt printed, FIG56-3)
T_DET, T_LIM = 5.0, 6.0
KEY = 'A002_Xe59f51_X1822'
MAC = {}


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
        'lines.linewidth': 1.0, 'axes.unicode_minus': True,
        'figure.dpi': 200, 'savefig.dpi': 200,
        'pdf.fonttype': 42, 'ps.fonttype': 42, 'pdf.compression': 6,
        'image.composite_image': False,
    })


def mac(name, value, meaning, source):
    assert name.startswith('Yh') and name.isalpha(), name
    MAC[name] = dict(value=str(value), meaning=meaning, source=source)


def sci(x, nd=1):
    e = int(math.floor(math.log10(x)))
    return ('%.*f' % (nd, x / 10 ** e)) + '\\times10^{%d}' % e


def tag(ax, s, right=False):
    ax.text(0.98 if right else 0.02, 0.95, s, transform=ax.transAxes, fontsize=7.4, va='top', ha='right' if right else 'left',
            bbox=dict(boxstyle='round,pad=0.1', fc='white', ec='none', alpha=0.85), zorder=10)


def limit_ul():
    L48 = {r['system']: r for r in csv.DictReader(open('<work>/SETI/review_r48/results/L/system_limits_L.csv'))}
    ul = float(L48['eps Eri']['ul_nom_W'])
    assert KEY in L48['eps Eri']['best_window']
    T5 = {r['system']: r for r in csv.DictReader(open('<work>/SETI/review_r55/results/L/tab5_allwin_L55.csv', encoding='utf-8-sig'))}
    assert abs(float(T5['eps Eri']['ul_table_W']) / ul - 1) < 2e-3, 'Table 5 eps Eri limit differs from the record'
    return ul


def eps():
    E = json.load(open(os.path.join(DAT, 'eps56.json')))
    J = json.load(open(os.path.join(DAT, 'f2_eps_carrier.json')))
    R = json.load(open(os.path.join(DAT, 'f2_eps_inj.json')))
    assert KEY in E['key'] and KEY in J['key'] and KEY in R['meta']['key']
    rec = E['rec']
    ul = limit_ul()
    m6 = float(R['m6'])
    assert abs(m6 - 2.0579559681672026) < 1e-9 and abs(J['F'] - m6) < 1e-9
    k = ul / m6
    # ---- record checks (FIG56-2)
    ctrl = np.array(E['ctrl_max'])
    tstar = float(rec['star_peak_snr'])
    assert ctrl.size == rec['n_control'] == 512
    nge = int((ctrl >= tstar).sum())
    assert nge == rec['n_control_ge_star'] == 147, nge
    assert abs(E['M0_max_unmasked'] - tstar) < 1e-4 and abs(R['meta']['M0_max_unmasked'] - tstar) < 1e-4
    n5 = int((ctrl >= T_DET).sum())
    assert abs(rec['rms_combined_mJy'] - 0.75) < 0.01            # Table 5 sigma-bar 0.75 mJy

    fig = plt.figure(figsize=(7.0, 4.7))
    gs = fig.add_gridspec(2, 2, hspace=0.42, wspace=0.26, left=0.07, right=0.985, top=0.975, bottom=0.10)
    a, b, c, d = (fig.add_subplot(gs[i, j]) for i in (0, 1) for j in (0, 1))

    # (a) zero-drift spectrum at the star
    nu = np.array(E['nu_star_GHz']); fl = np.array(E['flux0_mJy'], float); msk = np.array(E['masked'], bool)
    o = np.argsort(nu); nu, fl, msk = nu[o], fl[o], msk[o]
    a.plot(nu, fl, color=BLUE, lw=0.45, drawstyle='steps-mid')
    edges = np.flatnonzero(np.diff(np.r_[0, msk.astype(int), 0]))
    dnu = np.median(np.diff(nu))
    for s0, s1 in zip(edges[::2], edges[1::2]):
        a.axvspan(nu[s0] - dnu / 2, nu[s1 - 1] + dnu / 2, color=ORANGE, alpha=0.35, lw=0, zorder=0)
    lo_m, hi_m = nu[msk].min(), nu[msk].max()
    yl = np.nanmax(np.abs(fl[~msk])) * 1.55
    a.set_ylim(-yl, yl)
    a.text(0.5 * (lo_m + hi_m) - 0.03, yl * 0.80, 'CO(2$-$1) band,\nleft out', fontsize=FS, ha='right', va='top', color=BLACK,
           bbox=dict(boxstyle='round,pad=0.15', fc='white', ec='none', alpha=0.9))
    a.text(0.02, 0.06, '$\\bar\\sigma = %.2f$ mJy per channel' % rec['rms_combined_mJy'], transform=a.transAxes, fontsize=FS,
           ha='left', va='bottom', bbox=dict(boxstyle='round,pad=0.15', fc='white', ec='none', alpha=0.9))
    a.set_xlim(nu[0], nu[-1])
    a.set_xlabel("frequency in the star's frame (GHz)")
    a.set_ylabel('flux density (mJy)')
    tag(a, '(a)', right=True)

    # (b) dynamic spectrum with one carrier at the 90 per cent power
    ch = np.array(J['chan_rel']); t = np.array(J['t_min']); Z = np.array(J['dyn_inj'])
    CW = 20
    s = np.abs(ch) <= CW
    dt = np.median(np.diff(t))
    im = b.imshow(Z[:, s], origin='lower', aspect='auto', cmap='RdBu_r', vmin=-3, vmax=3, interpolation='nearest',
                  extent=[ch[s][0] - 0.5, ch[s][-1] + 0.5, t[0] - dt / 2, t[-1] + dt / 2])
    b.grid(False)
    tr_t, tr_c = np.array(J['track_t_min']), np.array(J['track_chan'])
    for off in (-2.0, 2.0):
        b.plot(tr_c + off, tr_t, color='black', lw=0.8, ls=(0, (3, 1.5)))
    b.text(11.5, t[-1] * 0.50, 'trial path of\nthe carrier,\n$T = %.1f$' % J['T_inj_peak'], fontsize=FS, ha='center', va='center',
           color=BLACK, bbox=dict(boxstyle='round,pad=0.2', fc='white', ec='none', alpha=0.9))
    b.set_xlim(-CW - 0.5, CW + 0.5)
    b.set_ylabel('elapsed time (min)')
    b.set_xlabel("channel, from the carrier's starting channel")
    cb = fig.colorbar(im, ax=b, pad=0.02, fraction=0.05, aspect=14)
    cb.set_label('$S/\\sigma$', fontsize=7.0)
    cb.ax.tick_params(labelsize=6.8)
    tag(b, '(b)')

    # (c) blank-sky comparison
    bins = np.arange(3.6, 6.21, 0.1)
    c.hist(ctrl, bins=bins, color=LGREY, edgecolor=GREY, lw=0.4, label='512 blank-sky positions')
    c.axvline(tstar, color=BLUE, lw=1.2)
    c.axvline(T_DET, color=ACCENT, lw=0.9, ls='--')
    hmax = np.histogram(ctrl, bins=bins)[0].max()
    ymax = hmax * 1.5
    c.set_ylim(0, ymax)
    c.text(tstar - 0.04, ymax * 0.95, 'star, $T = %.2f$' % tstar, fontsize=FS, ha='right', va='top', color=BLUE,
           bbox=dict(boxstyle='round,pad=0.12', fc='white', ec='none', alpha=0.9))
    c.text(tstar + 0.05, ymax * 0.84, '%d of %d positions\nreach the star\'s value' % (nge, ctrl.size), fontsize=FS, ha='left',
           va='top', color=BLACK, bbox=dict(boxstyle='round,pad=0.12', fc='white', ec='none', alpha=0.9), zorder=5)
    c.text(T_DET + 0.05, ymax * 0.45, 'threshold for\na feature, $T = 5$', fontsize=FS, ha='left', va='center', color=ACCENT,
           bbox=dict(boxstyle='round,pad=0.12', fc='white', ec='none', alpha=0.9))
    c.set_xlim(bins[0], bins[-1])
    c.set_xlabel('largest $T$ in the window')
    c.set_ylabel('number of positions')
    tag(c, '(c)')

    # (d) recovery against EIRP (as fig_r48.fig2 panel c)
    f = np.array(R['f']); y = np.array(R['rec6'], float)
    ed = np.exp(np.linspace(math.log(0.9), math.log(10.0), 19))
    idx = np.digitize(f, ed) - 1
    xb, yb, eb = [], [], []
    for i in range(len(ed) - 1):
        w = idx == i
        if w.sum() >= 20:
            p = y[w].mean(); n = w.sum()
            xb.append(math.sqrt(ed[i] * ed[i + 1]) * k); yb.append(p); eb.append(math.sqrt(max(p * (1 - p), 1e-4) / n))
    mu, sg, A = R['theta']
    xf = np.exp(np.linspace(math.log(0.9), math.log(10.0), 300))
    d.plot(xf * k, A * norm.cdf((np.log(xf) - mu) / sg), color=BLUE, lw=1.1, label='fitted curve')
    d.errorbar(xb, yb, yerr=eb, fmt='o', ms=2.6, color=BLUE, mfc='white', mew=0.7, elinewidth=0.6, capsize=0,
               label='%s injected carriers' % '{:,}'.format(len(f)))
    d.axhline(0.9, color=GREY, lw=0.7, ls=':')
    d.axvline(ul, color=ACCENT, lw=0.9, ls='--')
    d.set_xscale('log')
    d.set_xlim(0.9 * k, 10.0 * k)
    d.set_ylim(-0.03, 1.05)
    d.set_xlabel('EIRP of the injected carrier (W)')
    d.set_ylabel('fraction recovered, $T \\geq 6$')
    d.text(ul * 1.08, 0.42, 'limit\n$%s$ W' % sci(ul, 1), fontsize=FS, ha='left', va='center', color=ACCENT)
    d.text(6.0 * k, 0.86, 'nine in ten', fontsize=FS, ha='center', va='top', color=GREY)
    d.legend(loc='lower right', fontsize=FS, handlelength=1.4, borderpad=0.3, labelspacing=0.2)
    tag(d, '(d)')
    tk = [2e13, 5e13, 1e14]
    d.set_xticks(tk); d.set_xticklabels(['$2\\times10^{13}$', '$5\\times10^{13}$', '$10^{14}$'])
    d.minorticks_off()
    e90 = math.exp(mu + sg * norm.ppf(0.9 / A)) * k
    assert abs(e90 / ul - 1) < 1e-9, (e90, ul)
    p = os.path.join(OUT, 'eps_walk_v56.pdf')
    ff.save_to_width(fig, p, ff.TEXT_PT, pad_inches=0.01)
    fig.savefig(p.replace('.pdf', '.png'), bbox_inches='tight', pad_inches=0.01, dpi=220)
    plt.close(fig)
    # ---- macros (record values only)
    mac('YhEpsUL', '%.1f' % (ul / 1e13), 'eps Eri limit, 1e13 W (= Table 5)', 'r48 system_limits_L ul_nom_W = r55 tab5_allwin_L55')
    mac('YhEpsStarT', '%.2f' % tstar, 'largest T at eps Eri in its limit window (record star_peak_snr 4.463)', 'r43 _result.json')
    mac('YhEpsNctrl', '%d' % ctrl.size, 'blank-sky positions', 'r43 _search.npz ctrl_max')
    mac('YhEpsNctrlGe', '%d' % nge, 'blank-sky positions reaching the star T (record n_control_ge_star)', 'r43 _result.json')
    mac('YhEpsNctrlFive', '%d' % n5, 'blank-sky positions reaching T>=5 in this window (count from record array; no summary field)',
        'r43 _search.npz ctrl_max')
    mac('YhEpsCarrierT', '%.1f' % J['T_inj_peak'], 'T of the drawn carrier at the 90 per cent power', 'r48 f2_eps_carrier.json')
    mac('YhEpsNinj', '{:,}'.format(len(f)).replace(',', '\\,'), 'carriers injected', 'r48 f2_eps_inj.json (seed 43100006)')
    mac('YhEpsSpanMin', '%.0f' % J['span_min'], 'length of the observation (min)', 'r48 f2_eps_carrier.json')
    mac('YhEpsSigma', '%.2f' % rec['rms_combined_mJy'], 'noise per channel (mJy) = Table 5 sigma-bar', 'r43 _result.json rms_combined_mJy')
    mac('YhEpsNmask', '%d' % E['n_masked'], 'channels left out round CO(2-1)', 'record mask (cfg_eps mask_intervals)')
    chk = R['meta']['chk']
    assert chk['n_drift'] == chk['n_drift_json'] == 45 and abs(chk['dmax'] - J['dmax']) < 1e-6
    mac('YhEpsDmaxKHz', '%.1f' % (J['dmax'] / 1e3), 'largest trial drift in the eps Eri limit window (kHz/s; record drift_max_Hz_s)', 'r43 _result.json / r48 f2 extract')
    mac('YhEpsNdrift', '%d' % chk['n_drift'], 'number of trial drifts (slopes) in that window (record n_drift_trials)', 'r43 _result.json')
    mac('YhEpsNchan', '%d' % E['nch'], 'channels searched in the window', 'record prepare()')
    print('eps_walk_v56: star T %.3f, %d/%d >= star, %d >= 5, limit %.4e, carrier T %.2f' % (tstar, nge, ctrl.size, n5, ul, J['T_inj_peak']))


def captions():
    cap = ('$\\epsilon$~Eri followed through the search, in the window that sets its limit (a single observation of '
           '\\YhEpsSpanMin{}~min). (a)~The spectrum at the star with no drift applied. The shaded band round the CO(2--1) line '
           'is left out of the search. (b)~The dynamic spectrum with one synthetic carrier added at the power recovered nine '
           'times in ten. The dashed lines enclose its trial path. (c)~The largest $T$ in the window at each of the '
           '\\YhEpsNctrl{} blank-sky positions. The star reaches $T = \\YhEpsStarT$, which \\YhEpsNctrlGe{} positions equal '
           'or exceed. (d)~The fraction of \\YhEpsNinj{} synthetic carriers recovered at $T \\geq 6$ against their EIRP. '
           'The nine-in-ten point, \\YhEpsUL$\\times10^{13}$\\,W, is the limit.')
    mac('YhCapEpsWalk', cap, 'suggested caption for eps_walk_v56 (W owns captions)', 'fig_r56.py')
    with open(os.path.join(RES, 'survey_numbers_round5670.tex'), 'w') as fh:
        fh.write('% r56 FIG macros (\\Yh, run 5670), written by code/FIG/fig_r56.py\n')
        for k_, v in MAC.items():
            fh.write('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%% %s\n' % (k_, k_, v['value'], v['meaning']))
    json.dump(MAC, open(os.path.join(RES, 'macros_FIG.json'), 'w'), indent=1)


if __name__ == '__main__':
    style()
    args = set(sys.argv[1:]) or {'--eps', '--captions'}
    if '--eps' in args or '--captions' in args:
        eps()
    if '--captions' in args:
        captions()
