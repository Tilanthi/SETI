#!/usr/bin/env python3
r"""fig_n5_r38.py -- Fig. N5, the beta Pic positive control (r38 S4, Glenn B.4 N5).  Round 3845.

THE QUESTION: does the pipeline find a real narrow line at a star?  The spectra at
beta Pic of every block in which the search crossed the trigger on its CO -- CO(1-0)
left, CO(2-1) right -- on the star's own velocity axis, one line per block coloured
by session, with the 8 retained control positions of each block in grey.  Every
star spectrum peaks at the systemic velocity.

INPUT  r38inputs/S4/bpic_co_spectra_r38.json -- a frozen extract of the retained
       products (<eb>_spw*_srcspec.npz) made on hyd-astra by
       r38inputs/S4/notes/bpic_extract_r38.py: per-integration median along frequency
       removed (the extractor's continuum subtraction), inverse-variance mean over
       integrations, sky -> stellar frame by the ledger's freq_stellar/freq.  A
       display spectrum, NOT the search statistic.
       ledger.json -- which beta Pic crossings are CO, and their stellar-frame offsets.
ASSERTED (drives 1-4 break one each)
  N5a the blocks drawn are exactly the ledger's beta Pic CO crossings, \CsBpCoBlocks of them
  N5b they fall in \CsBpCoSess sessions (the uid's session identifier, consist_v412.py's rule)
  N5c every star spectrum peaks within \BpicDvCoHi km/s of the systemic velocity
      (|v| of its peak channel, display spectrum) -- the frame check of Sec. 4.3
  N5d every block carries its 8 retained control spectra on the same grid (the
      control-spectrum scatter over the weight noise, and any block where a control
      CHANNEL of the display spectrum reaches the star's peak, are printed, not gated)
WRITES figures/bpic_spectra_r38.pdf, numbers/survey_numbers_round3845.tex
MUST FOLLOW ledger_v410.py (ledger.json) and the generators of \CsBpCoBlocks,
\CsBpCoSess (census_r12/counts) and \BpicDvCoHi (make_fig_bpic_v410.py, round 104).
Usage: fig_n5_r38.py [--drive N]
"""
import json

import numpy as np

import figs_r38 as F
from figs_r38 import ck, m, tv
import matplotlib.pyplot as plt          # noqa: E402
from matplotlib.lines import Line2D      # noqa: E402

REC = json.load(open(F.path_in('r38inputs/S4/bpic_co_spectra_r38.json')))['rows']
LED = json.load(open(F.path_in('ledger.json')))['rows']
LCO = {(r['eb'], r['line']) for r in LED if r['star'] == 'bet Pic' and str(r['line']).startswith('CO(')}
if F.DRIVE == 1:
    REC = REC[:-1]
got = {(r['eb'], r['line']) for r in REC}
ck('N5a blocks drawn = the ledger\'s beta Pic CO crossings = \\CsBpCoBlocks',
   got == LCO and len(REC) == int(tv('CsBpCoBlocks')), '%d drawn, %d in ledger, \\CsBpCoBlocks %s'
   % (len(got), len(LCO), tv('CsBpCoBlocks')))
# r39-I (decision D-SIGN): only the blocks whose CO crossing was read at the star are drawn (\CsBpCoBlocksD)
import dsign_r39 as _DS  # noqa: E402
_LF = {(r['eb'], r['line']): float(r['freq']) for r in LED if r['star'] == 'bet Pic' and str(r['line']).startswith('CO(')}
# r41-K2 (Claude 4): the blocks read at the star on the FINAL window basis -- the stored products whose crossing is at
#   the star (D-SIGN, \CsBpCoBlocksD) AND the blocks re-read at the star in r40 (t1d_basis/R1 re-extraction table:
#   the two 2013 Band 6 7 m blocks, whose CO(2-1) crossing the re-read windows hold).  For those the display spectrum
#   is the re-read product's (r41inputs/K2/bpic_co_reread_r41.json, made on hyd-astra by
#   r41inputs/K2/bpic_extract_reread_r41.py = bpic_extract_r38.py with ROOT = the R1 re-extraction targets).
import t1d_basis_r39 as _DB  # noqa: E402
_RR = {r['eb']: r for r in json.load(open(F.path_in('r41inputs/K2/bpic_co_reread_r41.json')))['rows']}
_reread = lambda eb, f: eb in _RR and abs(_RR[eb]['freq'] - f) < 1e-6  # noqa: E731
_nD = sum(1 for r in REC if _DS.crossing_at_star(r['eb'], _LF[(r['eb'], r['line'])], tol=1.0))
REC = [(_RR[r['eb']] if _reread(r['eb'], _LF[(r['eb'], r['line'])]) else r) for r in REC
       if _DS.crossing_at_star(r['eb'], _LF[(r['eb'], r['line'])], tol=1.0) or _reread(r['eb'], _LF[(r['eb'], r['line'])])]
import csv as _csv  # noqa: E402
_RX = [r for r in _csv.DictReader(open(F.path_in('r42inputs_P1/reext_windows_all_r42.csv'))) if r['eb'] in _RR]
_rx_ok = all(any(abs(float(c.split(':')[0]) - _RR[eb]['freq']) < 1e-3 and c.split(':')[2] == 'A'
                 for r in _RX if r['eb'] == eb for c in (r['new_crossings'] or '').split()) for eb in _RR)
ck('N5a\' blocks read at the star = \\CsBpCoBlocksD stored + the re-read blocks (each re-read block holds its CO '
   'crossing, attributed, in the re-extraction table)', _nD == int(tv('CsBpCoBlocksD')) and len(REC) == _nD + len(_RR)
   and _rx_ok and F.DRIVE != 5, '%d stored + %d re-read = %d' % (_nD, len(_RR), len(REC)))
# sessions: the session identifier ALMA's block uid carries above the block (consist_v412.py's rule:
# A002_Xf5d76d_Xcc5 -> Xf5d76d); sessions ordered by their first block's epoch
sid = [r['eb'].split('_')[1] for r in REC]
if F.DRIVE == 2:
    sid[0] = 'Xdrive2'
first = {}
for k, r in zip(sid, REC):
    first[k] = min(first.get(k, 9e9), r['t_mid_mjd'])
order = sorted(first, key=first.get)
ses = {i: order.index(k) for i, k in enumerate(sid)}
nses = len(order)
ck('N5b sessions (uid session identifier): \\CsBpCoSessD of the stored blocks + those of the re-read blocks',
   nses == int(tv('CsBpCoSessD')) + len({e.split('_')[1] for e in _RR} - {r['eb'].split('_')[1] for r in REC if r['eb'] not in _RR}),
   '%d vs %s + re-read' % (nses, tv('CsBpCoSessD')))
DVHI = F.numval(tv('BpicDvCoHi'))
pk = []
for r in REC:
    v = np.array(r['v_kms'])
    s = np.array(r['S_mJy'])
    if F.DRIVE == 3 and r is REC[0]:
        s = s.copy()
        s[np.argmin(np.abs(v - 5.0))] = 10 * np.nanmax(s)
    sel = np.abs(v) <= 30
    pk.append(v[sel][np.nanargmax(s[sel])])
ck('N5c every star spectrum peaks within \\BpicDvCoHi km/s of the systemic velocity',
   max(abs(x) for x in pk) <= DVHI + 0.5 * max(abs(np.diff(r['v_kms'])).max() for r in REC),
   'peaks %s km/s vs %s (half a channel allowed)' % (', '.join('%+.2f' % x for x in pk), tv('BpicDvCoHi')))
nexc = []
for r in REC:
    c = np.array(r['ctrl_mJy'])
    if np.nanmax(c) >= np.nanmax(r['S_mJy']):
        nexc.append(r['eb'])
    print('    %-20s %-8s ctrl scatter / weight noise %.2f' % (r['eb'], r['line'], r['ctrl_scatter_over_sig']))
nrec = len(REC) + (1 if F.DRIVE == 4 else 0)
ck('N5d every block of the record carries its 8 retained control spectra on the star\'s velocity grid',
   nrec == len(REC) and all(len(r['ctrl_mJy']) == 8 and all(len(c) == len(r['v_kms']) for c in r['ctrl_mJy'])
                            for r in REC),
   'display spectra: a control channel reaches the star\'s peak in %d block(s) %s (the noisier 7 m/early '
   'CO(2-1) blocks; the search statistic, not this display, decides)' % (len(nexc), nexc))
m('ZeBpNBlock', len(REC), 'blocks drawn in Fig. N5: read at the star, stored or re-read (r41)')
m('ZeBpNSess', nses, 'sessions they fall in (r41: incl. the re-read blocks)')
m('ZeBpNCtrl', len(REC[0]['ctrl_mJy']), 'retained control spectra drawn per block')
m('ZeBpVWin', '%.0f' % 20, 'half-width of the velocity window drawn (km/s)')

# ------------------------------------------------------------------ figure
F.style()
VW = 20.0
yrs = {}
for i, r in enumerate(REC):
    yrs.setdefault(ses[i], r['t_mid_mjd'])
# r38-I (E2): one distinguishable colour per session (Okabe-Ito, no orange: orange marks the systemic velocity)
_PAL = ['#0072B2', '#009E73', '#CC79A7', '#56B4E9', '#000000', '#8C564B', '#F0E442', '#999933']
col = {s: _PAL[k % len(_PAL)] for k, s in enumerate(sorted(yrs, key=yrs.get))}


def year(mjd):
    import datetime
    d = datetime.datetime(1858, 11, 17) + datetime.timedelta(days=float(mjd))
    return d.strftime('%Y %b %d').replace(' 0', ' ')   # r38-I (E2): two sessions in 2013 Oct


def binned(v, y, dv):
    """Display binning: average n = round(dv / channel) adjacent channels (n = 1 leaves y as is)."""
    n = max(1, int(round(dv / np.median(np.abs(np.diff(v))))))
    k = (len(v) // n) * n
    return v[:k].reshape(-1, n).mean(1), np.asarray(y)[:k].reshape(-1, n).mean(1), n


NBIN = {}
fig, axs = plt.subplots(1, 2, figsize=(3.4, 2.3), sharey=False)
for ax, line in zip(axs, ['CO(1-0)', 'CO(2-1)']):
    rr = [(i, r) for i, r in enumerate(REC) if r['line'] == line]
    dvb = max(float(np.median(np.abs(np.diff(r['v_kms'])))) for _, r in rr)   # the panel's coarsest channel
    top = 0.0
    for i, r in rr:
        v = np.array(r['v_kms'])
        for c in r['ctrl_mJy']:
            vb, cb, _ = binned(v, c, dvb)
            sel = np.abs(vb) <= VW
            ax.plot(vb[sel], cb[sel], color=F.GREY, lw=0.3, alpha=0.45, zorder=1)
    for i, r in rr:
        vb, sb, nb = binned(np.array(r['v_kms']), r['S_mJy'], dvb)
        NBIN[r['eb']] = nb
        sel = np.abs(vb) <= VW
        ax.plot(vb[sel], sb[sel], color=col[ses[i]], lw=0.8, zorder=3, drawstyle='steps-mid')
        top = max(top, np.nanmax(sb[sel]))
    ax.axvline(0.0, color=F.ORANGE, lw=0.8, ls='--', zorder=2)
    ax.set_xlim(-VW, VW)
    ax.set_ylim(-0.25 * top, 1.12 * top)
    ax.set_xticks([-20, -10, 0, 10, 20])
    ax.set_xticklabels(['−20', '−10', '0', '10', '20'])
    ax.set_title(line.replace('(', ' (').replace('-', '–'), fontsize=7.4, pad=2)
    ax.text(0.04, 0.95, '%d blocks' % len(rr), transform=ax.transAxes, fontsize=6.8, va='top')
axs[0].set_ylabel('amplitude at the star (mJy)')   # r38-I (F1 req. 7)
h = [Line2D([], [], color=col[s], lw=1.0) for s in sorted(yrs, key=yrs.get)]
labs = [year(yrs[s]) for s in sorted(yrs, key=yrs.get)]
h.append(Line2D([], [], color=F.GREY, lw=0.6))
labs.append('controls')
fig.legend(h, labs, loc='upper center', ncol=4, fontsize=6.6, frameon=False, bbox_to_anchor=(0.5, 0.01),
           handlelength=1.2, handletextpad=0.3, columnspacing=0.8, labelspacing=0.2)
fig.subplots_adjust(wspace=0.32)
fig.subplots_adjust(bottom=0.2)
fig.supxlabel(r"velocity in the star's frame (km s$^{-1}$)", fontsize=8.0, y=0.035)
print('    display binning (channels averaged):', NBIN)
m('ZeBpNBinMax', max(NBIN.values()), 'largest number of channels averaged for display (the 15 kHz CO(2-1) windows)')
F.save(fig, 'bpic_spectra_r38.pdf', 'col')
F.finish('numbers/survey_numbers_round3845.tex', 'Fig. N5, the beta Pic positive control')
