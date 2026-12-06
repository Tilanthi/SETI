#!/usr/bin/env python3
r"""r37-A1: (1) check that the r37 pass reproduces the published (frozen,
discovery-drift) readings row by row; (2) write a STATIONARY-TRACK copy of a
frozen recurrence record (recur_v411.json / recur_holdout.json /
recur_lines_r20.json schema) in which every repeat-block reading is replaced by
the stationary-track reading of the same block and window, every other field
(plan, discovery, bad-weight flags, block choice) untouched, and the
per-crossing combinations recomputed with the frozen formulae.

Usage: r37_swap.py <frozen.json> <r37_stat.json> <out_stationary.json> [--variant mid_]
"""
import json
import math
import sys

import numpy as np

FROZ, STAT, OUT = sys.argv[1:4]
VAR = sys.argv[sys.argv.index('--variant') + 1] if '--variant' in sys.argv else ''
F = json.load(open(FROZ))
S = json.load(open(STAT))
SR = {(r['cid'], r['eb'], r['stem']): r for r in S['rows']}

# ---- (1) reproduction of the frozen readings
worst, n, miss = 0.0, 0, []
for r in F['rows']:
    if r.get('status') != 'ok':
        continue
    s = SR.get((r['cid'], r['eb'], r['stem']))
    if s is None or s.get('disc_status') != 'ok':
        miss.append((r['cid'], r['eb']))
        continue
    n += 1
    if r['eb'] == 'A002_Xdb3eb4_X899':
        # the product of record (/tmp/r29_extract/targets_F, astra-climate) no
        # longer exists; the SETI/targets extraction is read instead
        print('  substituted product %s %s: frozen T %.4f, this copy %.4f'
              % (r['cid'], r['eb'], r['T_matched'], s['disc_T_matched']))
        continue
    worst = max(worst, abs(s['disc_T_matched'] - r['T_matched']),
                abs(s['disc_amp_mJy'] - r['amp_mJy']) / max(abs(r['sig_mJy']), 1e-9))
print('reproduction of frozen readings: %d rows, worst |dT| %.2e, missing %s' % (n, worst, miss))
dworst = 0.0
for cid, c in F['crossings'].items():
    if c.get('status') == 'ok' and c.get('discovery') and 'T_matched' in S['crossings'].get(cid, {}).get('discovery', {}):
        dworst = max(dworst, abs(c['discovery']['T_matched'] - S['crossings'][cid]['discovery']['T_matched']))
print('discovery readings: worst |dT| %.2e' % dworst)
assert worst < 1e-3 and dworst < 1e-3 and not miss, 'frozen reading not reproduced'

# ---- (2) swap
KEYS = ('amp_mJy', 'sig_mJy', 'T_matched', 'T_bestdrift_pub', 'n_int_used')


def swap(r):
    s = SR[(r['cid'], r['eb'], r['stem'])]
    if s.get(VAR + 'status') != 'ok':
        return None
    r = dict(r)
    for k in ('amp_mJy', 'sig_mJy', 'T_matched', 'T_bestdrift_pub', 'n_int_used'):
        r['frozen_' + k] = r.get(k)
        r[k] = s[VAR + k]
    r['frozen_ctrl_T_matched_max'] = r.get('ctrl_T_matched_max')
    r['ctrl_T_matched_max'] = s[VAR + 'ctrl_T_max']
    r['frozen_f_here_GHz'], r['frozen_chan'], r['frozen_drift_Hz_s'] = r.get('f_here_GHz'), r.get('chan'), r.get('drift_Hz_s')
    r['f_here_GHz'] = s[VAR + 'f_here_first_GHz']
    r['f_here_last_GHz'] = s[VAR + 'f_here_last_GHz']
    r['chan'] = s[VAR + 'chan_first']
    r['chan_last'] = s[VAR + 'chan_last']
    r['drift_Hz_s'] = s[VAR + 'track_drift_Hz_s']
    r['track_chan_span'] = s[VAR + 'track_chan_span']
    r['n_chan_visited'] = s[VAR + 'n_chan_visited']
    r['dchan_from_sky'] = s[VAR + 'dchan_from_sky']
    r['track'] = 'stationary in the star frame (r37 %s)' % (VAR or 'primary')
    return r


def comb(rs, S_, sd):
    if not rs:
        return None
    w_ = np.array([1.0 / r['sig_mJy'] ** 2 for r in rs])
    am = np.array([r['amp_mJy'] for r in rs])
    sb = float(1.0 / math.sqrt(w_.sum()))
    ab = float((am * w_).sum() / w_.sum())
    return dict(n=len(rs), abar_mJy=ab, sbar_mJy=sb, T_if_persistent=S_ / sb,
                exclusion_sigma=(S_ - ab) / sb,
                T_max=max(r['T_matched'] for r in rs),
                T_bestdrift_max=max(r['T_bestdrift_pub'] for r in rs),
                T_median=float(np.median([r['T_matched'] for r in rs])))


lost = []
rows = []
for r in F['rows']:
    if r.get('status') == 'ok':
        q = swap(r)
        if q is None:
            lost.append((r['cid'], r['eb']))
            q = dict(r, status='stationary_cell_outside_window')
        rows.append(q)
    else:
        rows.append(r)
F['rows'] = rows
for cid, c in F['crossings'].items():
    if not c.get('blocks'):
        continue
    nb = []
    for b in c['blocks']:
        q = swap(b)
        if q is None:
            lost.append((cid, b['eb'], 'block'))
            continue
        nb.append(q)
    c['frozen_blocks_n'] = len(c['blocks'])
    c['blocks'] = nb
    d = c['discovery']
    S_, sd = d['amp_mJy'], d['sig_mJy']
    use = [b for b in nb]
    inf = [b for b in use if b['sig_mJy'] < 2.0 * sd]
    unf = [b for b in use if b['sig_mJy'] >= 2.0 * sd]
    c['all_other'], c['informative'], c['uninformative'] = comb(use, S_, sd), comb(inf, S_, sd), comb(unf, S_, sd)
    c['n_eff'] = (sd / c['all_other']['sbar_mJy']) ** 2 if c['all_other'] else 0.0
    c['n_repeat_blocks_measured'] = len(nb)
F['generator'] = 'r37_swap.py on %s (stationary track, %s)' % (F.get('generator'), VAR or 'primary')
F['r37_lost'] = lost
json.dump(F, open(OUT, 'w'), indent=1, default=float)
print('wrote %s; blocks lost on the stationary track: %s' % (OUT, lost))
