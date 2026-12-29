#!/usr/bin/env python3
"""fig_r48.py -- the three new figures of v4.48 (r48 FIG), in the house style of the chain's figure scripts.

  F1 figures/lines_example_v48.pdf   (Sec. 3.4)  beta Pic CO(1-0): dynamic spectrum at the star and the search statistic,
                                                  with the +-50 km/s band left out around the line
  F2 figures/limit_example_v48.pdf   (Sec. 3.6)  how a limit is made, eps Eri's limit-setting window: one carrier at the
                                                  window's 90 per cent power, T with and without it, and the recovery curve
  F3 figures/pipeline_v48.pdf        (Sec. 3)    block diagram of the processing

  results/FIG/data/f1_bpic.json, f2_eps_carrier.json, f2_eps_inj.json
Numbers that reach the paper are written as \\Jf macros (run 4860) to results/FIG/survey_numbers_round4860.tex and
results/FIG/macros_FIG.json.  The eps Eri limit is read from the L table (system_limits_L.csv): the EIRP axis of F2(c)
is the injected power in units of the trigger power times (limit / the window's 90 per cent multiple), so its 90 per cent
point IS the Table 5 limit (asserted).
Usage: python3 fig_r48.py   (from anywhere)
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
from matplotlib.patches import FancyBboxPatch         # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
R48 = os.path.dirname(os.path.dirname(HERE))
RES = os.path.join(R48, 'results', 'FIG')
DAT = '<work>/SETI/review_r48/results/FIG/data'   # r49: read the r48 extracts in place
OUT = os.path.join(RES, 'figures')
os.makedirs(OUT, exist_ok=True)
CHAIN = '<work>/SETI/r48build/i48/chain'          # read-only: house-style width helper only
sys.path.insert(0, CHAIN)
import figfloor_r17 as ff                             # noqa: E402

BLUE = '#0072B2'
GREY = '0.55'
LGREY = '0.80'
ORANGE = '#E69F00'
ACCENT = '#D55E00'
BLACK = '0.15'
MASK_KMS = 50.0          # \MaskHalfKms
T_DET, T_STRONG, T_LIM = 5.0, 5.5, 6.0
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


def m(name, value, meaning, source):
    assert name.startswith('Jf') and name.isalpha(), name
    MAC[name] = dict(value=str(value), meaning=meaning, source=source)


def save(fig, name, width='col'):
    p = os.path.join(OUT, name)
    w = ff.save_to_width(fig, p, ff.COL_PT if width == 'col' else ff.TEXT_PT, pad_inches=0.01)
    fig.savefig(p.replace('.pdf', '.png'), bbox_inches='tight', pad_inches=0.01, dpi=220)
    plt.close(fig)
    print('wrote %s (%.2f pt wide)' % (p, w))


def sci(x, nd=1):
    e = int(math.floor(math.log10(x)))
    return '%.*f\\times10^{%d}' % (nd, x / 10 ** e, e)


# ------------------------------------------------------------------ F1
def fig1():
    J = json.load(open(os.path.join(DAT, 'f1_bpic.json')))
    v = np.array(J['v_kms']); t = np.array(J['t_min']); Z = np.array(J['snr_dyn']); T = np.array(J['T'])
    VW = 100.0
    s = np.abs(v) <= VW
    o = np.argsort(v[s])
    vv, ZZ, TT = v[s][o], Z[:, s][:, o], T[s][o]
    dv = np.median(np.diff(vv))
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(3.4, 3.7), sharex=True, gridspec_kw=dict(height_ratios=[1.25, 1.0], hspace=0.08))
    dt = np.median(np.diff(t))
    im = a1.imshow(ZZ, origin='lower', aspect='auto', cmap='RdBu_r', vmin=-3, vmax=3, interpolation='nearest',
                   extent=[vv[0] - dv / 2, vv[-1] + dv / 2, t[0] - dt / 2, t[-1] + dt / 2])
    a1.grid(False)
    for x in (-MASK_KMS, MASK_KMS):
        a1.axvline(x, color=BLACK, lw=0.8, ls='--')
        a2.axvline(x, color=BLACK, lw=0.8, ls='--')
    # the steepest trial track, drawn beside the line for comparison with the zero-drift track the line follows
    span_min = J['span_s'] / 60.0
    dvdt = J['drift_max_Hz_s'] / (J['rest_GHz'] * 1e9) * 299792.458      # km/s per s
    v0 = 72.0
    tt_ = np.array([t[0] - dt / 2, t[-1] + dt / 2])
    a1.plot(v0 + dvdt * (tt_ - tt_[0]) * 60.0, tt_, color='black', lw=1.1, ls=(0, (2, 1.2)))
    a1.text(v0 + 12.0, 0.5 * span_min, 'largest\ntrial\ndrift', fontsize=6.6, ha='left', va='center', color=BLACK,
            bbox=dict(boxstyle='round,pad=0.15', fc='white', ec='none', alpha=0.9))
    a1.annotate('zero-drift track at\nthe star\'s velocity', xy=(0.0, t[-1] * 0.98), xytext=(28.0, t[-1] * 0.80), fontsize=6.6, ha='center',
                va='center', color=BLACK, arrowprops=dict(arrowstyle='->', lw=0.6, color=BLACK),
                bbox=dict(boxstyle='round,pad=0.15', fc='white', ec='none', alpha=0.85))
    a1.set_ylabel('time (min)')
    cb = fig.colorbar(im, ax=a1, pad=0.02, fraction=0.05, aspect=14)
    cb.set_label('$S/\\sigma$ per channel', fontsize=7.0)
    cb.ax.tick_params(labelsize=6.6)
    a1.text(0.02, 0.96, '(a)', transform=a1.transAxes, fontsize=7.4, va='top',
            bbox=dict(boxstyle='round,pad=0.1', fc='white', ec='none', alpha=0.85))
    a2.axvspan(-MASK_KMS, MASK_KMS, color=ORANGE, alpha=0.16, lw=0)
    a2.plot(vv, TT, color=BLUE, lw=0.8, drawstyle='steps-mid')
    a2.axhline(T_DET, color=ACCENT, lw=0.8, ls='--')
    a2.text(VW - 2, T_DET + 1.0, 'detection threshold, $T=5$', fontsize=6.6, ha='right', va='bottom', color=ACCENT)
    a2.text(-26.0, 27.0, 'features in\nthis band are\nattributed\nto CO', fontsize=6.6, ha='center', va='top', color=BLACK)
    a2.text(4.0, TT.max(), 'CO (1–0)', fontsize=6.6, ha='left', va='top', color=BLUE)
    a2.set_ylim(min(-1.0, TT.min() - 0.5), 1.1 * TT.max())
    a2.set_xlim(-VW, VW)
    a2.set_ylabel('search statistic $T$')
    a2.set_xlabel("velocity in the star's frame (km s$^{-1}$)")
    a2.text(0.02, 0.96, '(b)', transform=a2.transAxes, fontsize=7.4, va='top')
    # keep the two panels the same width (the colourbar steals from (a) only)
    fig.canvas.draw()
    p1, p2 = a1.get_position(), a2.get_position()
    a2.set_position([p2.x0, p2.y0, p1.width, p2.height])
    m('JfLineT', '%.0f' % J['peak_T'], 'T of the beta Pic CO(1-0) feature drawn in the lines figure (EB A002_Xf5d76d_Xeb8)', 'f1_bpic.json')
    m('JfLineTout', '%.1f' % J['T_max_outside_50'], 'largest T in that window more than 50 km/s from the line (within +-160 km/s)', 'f1_bpic.json')
    m('JfLineMin', '%.0f' % span_min, 'length of the EB drawn (min)', 'f1_bpic.json')
    save(fig, 'lines_example_v49.pdf')
    return J


# ------------------------------------------------------------------ F2
def fig2():
    J = json.load(open(os.path.join(DAT, 'f2_eps_carrier.json')))
    R = json.load(open(os.path.join(DAT, 'f2_eps_inj.json')))
    L = {r['system']: r for r in csv.DictReader(open(os.path.join(R48, 'results', 'L', 'system_limits_L.csv')))}
    ul = float(L['eps Eri']['ul_nom_W'])
    assert 'A002_Xe59f51_X1822' in L['eps Eri']['best_window'], 'eps Eri limit window changed: redo F2 extract'
    m6 = float(R['m6'])
    assert abs(m6 - 2.0579559681672026) < 1e-9, 'record 90 per cent multiple not reproduced'
    assert abs(J['F'] - m6) < 1e-9
    k = ul / m6                                            # W per unit trigger power
    ch = np.array(J['chan_rel']); t = np.array(J['t_min']); Z = np.array(J['dyn_inj'])
    T0, T1 = np.array(J['T0']), np.array(J['T_inj'])
    fig = plt.figure(figsize=(3.4, 4.5))
    gs = fig.add_gridspec(3, 1, height_ratios=[1.05, 0.8, 1.0], hspace=0.55)
    a1, a2, a3 = (fig.add_subplot(gs[i]) for i in range(3))
    CW = 20
    s = np.abs(ch) <= CW
    dt = np.median(np.diff(t))
    im = a1.imshow(Z[:, s], origin='lower', aspect='auto', cmap='RdBu_r', vmin=-3, vmax=3, interpolation='nearest',
                   extent=[ch[s][0] - 0.5, ch[s][-1] + 0.5, t[0] - dt / 2, t[-1] + dt / 2])
    a1.grid(False)
    tr_t, tr_c = np.array(J['track_t_min']), np.array(J['track_chan'])
    for off in (-2.0, 2.0):
        a1.plot(tr_c + off, tr_t, color='black', lw=0.8, ls=(0, (3, 1.5)))
    a1.text(11.0, t[-1] * 0.55, 'the carrier lies\nbetween the\ndashed lines', fontsize=6.4, ha='center', va='center', color=BLACK,
            bbox=dict(boxstyle='round,pad=0.2', fc='white', ec='none', alpha=0.9))
    a1.set_xlim(-CW - 0.5, CW + 0.5)
    a1.set_ylabel('time (min)')
    a1.set_xlabel('channel, from the carrier\'s starting channel')
    cb = fig.colorbar(im, ax=a1, pad=0.02, fraction=0.05, aspect=12)
    cb.set_label('$S/\\sigma$', fontsize=7.0)
    cb.ax.tick_params(labelsize=6.6)
    a1.text(0.02, 0.95, '(a)', transform=a1.transAxes, fontsize=7.4, va='top',
            bbox=dict(boxstyle='round,pad=0.1', fc='white', ec='none', alpha=0.85))
    a2.plot(ch[s], T0[s], color=GREY, lw=0.8, drawstyle='steps-mid', label='without the carrier')
    a2.plot(ch[s], T1[s], color=BLUE, lw=1.0, drawstyle='steps-mid', label='with the carrier')
    a2.axhline(T_LIM, color=ACCENT, lw=0.8, ls='--')
    a2.text(CW, T_LIM + 0.25, 'threshold for the limits, $T=6$', fontsize=6.6, ha='right', va='bottom', color=ACCENT,
            bbox=dict(boxstyle='round,pad=0.1', fc='white', ec='none', alpha=0.9))
    a2.set_xlim(-CW - 0.5, CW + 0.5)
    a2.set_ylim(-0.5, 11.0)
    a2.set_ylabel('$T$')
    a2.set_xlabel('start channel of the trial track')
    a2.legend(loc='upper left', fontsize=6.4, handlelength=1.4, borderpad=0.3, labelspacing=0.2)
    a2.text(0.98, 0.95, '(b)', transform=a2.transAxes, fontsize=7.4, va='top', ha='right')
    # (c) recovery against EIRP
    f = np.array(R['f']); y = np.array(R['rec6'], float)
    E = f * k
    edges = np.exp(np.linspace(math.log(0.9), math.log(10.0), 19))
    idx = np.digitize(f, edges) - 1
    xb, yb, eb = [], [], []
    for i in range(len(edges) - 1):
        w = idx == i
        if w.sum() >= 20:
            p = y[w].mean(); n = w.sum()
            xb.append(math.sqrt(edges[i] * edges[i + 1]) * k); yb.append(p); eb.append(math.sqrt(max(p * (1 - p), 1e-4) / n))
    mu, sg, A = R['theta']
    from scipy.stats import norm
    xf = np.exp(np.linspace(math.log(0.9), math.log(10.0), 300))
    a3.plot(xf * k, A * norm.cdf((np.log(xf) - mu) / sg), color=BLUE, lw=1.1, label='fitted curve')
    a3.errorbar(xb, yb, yerr=eb, fmt='o', ms=2.4, color=BLUE, mfc='white', mew=0.7, elinewidth=0.6, capsize=0, label='injected carriers')
    a3.axhline(0.9, color=GREY, lw=0.7, ls=':')
    a3.axvline(ul, color=ACCENT, lw=0.9, ls='--')
    a3.set_xscale('log')
    a3.set_xlim(0.9 * k, 10.0 * k)
    a3.set_ylim(-0.03, 1.05)
    a3.set_xlabel('EIRP of the injected carrier (W)')
    a3.set_ylabel('fraction recovered')
    a3.text(ul * 1.08, 0.42, 'limit\n$%s$ W' % sci(ul, 1), fontsize=6.6, ha='left', va='center', color=ACCENT)
    a3.text(6.0 * k, 0.86, 'nine in ten', fontsize=6.4, ha='center', va='top', color=GREY)
    a3.legend(loc='lower right', fontsize=6.4, handlelength=1.4, borderpad=0.3, labelspacing=0.2)
    a3.text(0.02, 0.95, '(c)', transform=a3.transAxes, fontsize=7.4, va='top')
    tk = [2e13, 5e13, 1e14]
    a3.set_xticks(tk); a3.set_xticklabels(['$2\\times10^{13}$', '$5\\times10^{13}$', '$10^{14}$'])
    a3.minorticks_off()
    fig.canvas.draw()
    p1 = a1.get_position()
    for a in (a2, a3):
        p = a.get_position(); a.set_position([p.x0, p.y0, p1.width, p.height])
    # check: the fitted 90 per cent point is the Table 5 limit
    e90 = math.exp(mu + sg * norm.ppf(0.9 / A)) * k
    assert abs(e90 / ul - 1) < 1e-9, (e90, ul)
    m('JfLimSys', '$\\epsilon$~Eri', 'star whose limit is illustrated in the limit figure', 'system_limits_L.csv')
    m('JfLimUL', '%.1f' % (ul / 1e13), 'its limit, 1e13 W (= Table 5)', 'system_limits_L.csv ul_nom_W')
    m('JfLimNinj', '{:,}'.format(len(f)).replace(',', '\\,'), 'carriers injected into that window', 'f2_eps_inj.json (record run, seed 43100006)')
    m('JfLimCarrierT', '%.1f' % J['T_inj_peak'], 'T reached by the single carrier drawn, injected at the 90 per cent power', 'f2_eps_carrier.json')
    m('JfLimNoCarrierT', '%.1f' % J['T0_max'], 'largest T in the drawn channels without the carrier', 'f2_eps_carrier.json')
    m('JfLimMin', '%.0f' % J['span_min'], 'length of the eps Eri EB (min)', 'f2_eps_carrier.json')
    m('JfLimDriftChan', '%.0f' % abs(J['track_chan'][-1] - J['track_chan'][0]), 'channels the drawn carrier crosses during the EB', 'f2_eps_carrier.json')
    save(fig, 'limit_example_v48.pdf')


# ------------------------------------------------------------------ F3
def box(ax, x, y, w, h, text, fc='white', ec=BLACK, fs=6.8, bold=False):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle='round,pad=0.0,rounding_size=0.06',
                                fc=fc, ec=ec, lw=0.7))
    ax.text(x, y, text, ha='center', va='center', fontsize=fs, color=BLACK, linespacing=1.15,
            fontweight='bold' if bold else 'normal')


def arrow(ax, x0, y0, x1, y1):
    ax.annotate('', xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle='-|>', lw=0.7, color=BLACK,
                                                                  shrinkA=0, shrinkB=0, mutation_scale=7))


def fig3():
    fig, ax = plt.subplots(figsize=(3.4, 4.35))
    ax.set_xlim(0, 3.4); ax.set_ylim(0, 4.35); ax.axis('off')
    XL, XR, W, WR, H = 0.92, 2.68, 1.80, 1.40, 0.36
    main = [
        'ALMA archive: execution\nblocks (EBs) towards each star',
        'calibration delivered with the\ndata, plus the online flags',
        'spectra at the star and at off-star\npositions (phased visibilities)',
        'dedrifted sums $T$ over\nthe grid of trial drifts',
        'noise and false-alarm rate\nfrom the off-star positions',
        'features at the star ($T\\geq5$)',
        'compared with the short\nand full line lists',
        'unmatched features and\nstrong peaks ($T\\geq5.5$)',
        'repeat observations and\ninterference checks',
    ]
    top, gap = 4.12, 0.47
    ys = [top - i * gap for i in range(len(main))]
    BLUEF = '#E8F1F8'
    for i, (y, s) in enumerate(zip(ys, main)):
        box(ax, XL, y, W, H, s, fc='white')
        if i:
            arrow(ax, XL, ys[i - 1] - H / 2, XL, y + H / 2)
    side = [
        'synthetic drifting carriers\nadded at the star',
        'the same search: recovered\nif $T\\geq6$ away from lines',
        'upper limit of each star:\nnine in ten recovered (Eq. 2)',
        'how common transmitters\ncould be (Eq. 3)',
    ]
    yr = [ys[3] - 0.0, ys[4] - 0.17, ys[5] - 0.34, ys[6] - 0.51]
    yr = [ys[2] - 0.36 - i * 0.55 for i in range(4)]
    for i, (y, s) in enumerate(zip(yr, side)):
        box(ax, XR, y, WR, H, s, fc=BLUEF, ec=BLUE, fs=6.6)
        if i:
            arrow(ax, XR, yr[i - 1] - H / 2, XR, y + H / 2)
    # branch: from the extraction box to the injections
    ax.annotate('', xy=(XR, yr[0] + H / 2), xytext=(XL + W / 2, ys[2]),
                arrowprops=dict(arrowstyle='-|>', lw=0.7, color=BLUE, shrinkA=0, shrinkB=0, mutation_scale=7,
                                connectionstyle='angle,angleA=0,angleB=90,rad=0'))
    ax.text(XR, yr[-1] - H / 2 - 0.08, 'sensitivity', fontsize=6.6, ha='center', va='top', color=BLUE, style='italic')
    ax.text(XL, ys[-1] - H / 2 - 0.08, 'detection', fontsize=6.6, ha='center', va='top', color=BLACK, style='italic')
    save(fig, 'pipeline_v48.pdf')


def finish():
    with open(os.path.join(RES, 'survey_numbers_round4860.tex'), 'w') as fh:
        fh.write('% r48 FIG (\\Jf, run 4860): numbers shown in or quoted beside the three new figures. Generated by fig_r48.py.\n')
        for k, v in MAC.items():
            fh.write('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%% %s\n' % (k, k, v['value'], v['meaning']))
    json.dump(MAC, open(os.path.join(RES, 'macros_FIG.json'), 'w'), indent=1)
    print('%d macros' % len(MAC))


if __name__ == '__main__':
    style()
    which = sys.argv[1:] or ['1', '2', '3']
    if '1' in which:
        fig1()
    if '2' in which:
        fig2()
    if '3' in which:
        fig3()
    finish()
