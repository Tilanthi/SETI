#!/usr/bin/env python3
r"""r37-A1: HD 14055 follow-up bounds (v4.36 \TwHDFracFirst 0.37, \TwHDFracSecond
0.57) on the STATIONARY track.  Selection verbatim from twostars_r27.py
L1440-1490: the `deep['n']` covering blocks of lowest catalogue rms from
r8inputs/v409/hd14055_recur.json, of those the separated ones
(epochs_r14.confirms), inverse-variance combined; bound (T_rep+5)/T_pers.
The readings are r37's (same products; the frozen readings are reproduced
bit-exactly by r37's discovery-drift pass, asserted here).
Run from the sandbox chain dir.  Usage: r37_hd14055.py <stat_hd14055_own.json> <out.json>
(stat_hd14055_own.json = r37_recur_stat.py on a plan whose repeats are hd14055_recur.json's OWN stems,
 plan_hd14055_own.json, cids H14A/H14B)
"""
import json
import math
import os
import sys

sys.path.insert(0, os.getcwd())
import epochs_r14 as ep  # noqa

S = json.load(open(sys.argv[1]))
H = json.load(open('r8inputs/v409/hd14055_recur.json'))
EV = {e['tag']: e for e in H['events']}
CID = {'A': 'H14A', 'B': 'H14B'}
out = {}
for ev in 'AB':
    e = EV[ev]
    rs = sorted([r for r in H['rows'] if r['event'] == ev and not r['is_discovery']],
                key=lambda r: r['rms_combined_mJy'])
    deep = rs[:e['deep']['n']]
    sep = [r for r in deep if ep.confirms(e['eb'], r['eb'])]
    sr = {r['eb']: r for r in S['rows'] if r['cid'] == CID[ev] and r['stem'] in {q['stem'] for q in deep}}
    Sd, sd = e['amp_disc'] * 1e3, e['sig_disc'] * 1e3
    res = {}
    for tag, ka, ks in (('frozen', 'disc_amp_mJy', 'disc_sig_mJy'), ('stationary', 'amp_mJy', 'sig_mJy'),
                        ('stationary_mid', 'mid_amp_mJy', 'mid_sig_mJy')):
        for r in sep:
            if tag == 'frozen':
                assert abs(sr[r['eb']][ka] - r['amp'] * 1e3) < 1e-6, r['eb']
        w = [1.0 / sr[r['eb']][ks] ** 2 for r in sep]
        sb = 1.0 / math.sqrt(sum(w))
        ab = sum(sr[r['eb']][ka] * q for r, q in zip(sep, w)) / sum(w)
        res[tag] = dict(n_deep=len(deep), n_sep=len(sep), S_mJy=Sd, sig_disc_mJy=sd, abar_mJy=ab, sbar_mJy=sb,
                        T_pers=Sd / sb, T_rep=ab / sb, f5=(ab / sb + 5.0) / (Sd / sb))
    out[ev] = dict(cid=CID[ev], eb=e['eb'], f_GHz=e['f_GHz'], drift=e['drift'], **res)
    print(ev, {k: round(v['f5'], 3) for k, v in res.items()},
          'stationary %.1f +- %.1f mJy vs %.1f +- %.1f' % (res['stationary']['abar_mJy'], res['stationary']['sbar_mJy'], Sd, sd))
json.dump(out, open(sys.argv[2], 'w'), indent=1)

# ---- a STATIONARY copy of r8inputs/v409/hd14055_recur.json for the chain (twostars_r27.py reads it):
# every non-discovery row's reading replaced by the r37 stationary reading of the same block, and the
# frozen per-event summaries (deep / shallow / all_other) recomputed with the frozen formulae
# (sort by catalogue rms, the first `deep.n` are deep), so twostars' TS clause holds on the new rows.
import copy  # noqa: E402
import numpy as np  # noqa: E402
H2 = copy.deepcopy(H)
for ev in 'AB':
    sr = {r['stem']: r for r in S['rows'] if r['cid'] == CID[ev]}
    for r in H2['rows']:
        if r['event'] != ev or r['is_discovery']:
            continue
        s = sr[r['stem']]
        assert abs(s['disc_amp_mJy'] - r['amp'] * 1e3) < 1e-6
        r.update(frozen_amp=r['amp'], frozen_sig=r['sig'], frozen_T_matched=r['T_matched'],
                 frozen_chan=r['chan'], frozen_drift_used_Hz_s=r['drift_used_Hz_s'],
                 amp=s['amp_mJy'] * 1e-3, sig=s['sig_mJy'] * 1e-3, T_matched=s['T_matched'],
                 ctrl_T_max=s['ctrl_T_max'], chan=s['chan_first'], drift_used_Hz_s=s['track_drift_Hz_s'],
                 f_matched_GHz=s['f_here_first_GHz'], track='stationary in the star frame (r37)')
        r.pop('ctrl_T', None)
    e = [x for x in H2['events'] if x['tag'] == ev][0]
    o = sorted([r for r in H2['rows'] if r['event'] == ev and not r['is_discovery']], key=lambda r: r['rms_combined_mJy'])
    nd = e['deep']['n']

    def _c(rs):
        w = np.array([1.0 / r['sig'] ** 2 for r in rs])
        a = np.array([r['amp'] for r in rs])
        sb = float(1.0 / np.sqrt(w.sum()))
        ab = float((a * w).sum() / w.sum())
        return dict(n=len(rs), abar=ab, sbar=sb, T_if_persistent=e['amp_disc'] / sb,
                    exclusion_sigma=(e['amp_disc'] - ab) / sb, T_max=max(r['T_matched'] for r in rs),
                    T_median=float(np.median([r['T_matched'] for r in rs])))
    e['frozen_deep'], e['frozen_shallow'], e['frozen_all_other'] = e['deep'], e['shallow'], e['all_other']
    e['deep'], e['shallow'], e['all_other'] = _c(o[:nd]), _c(o[nd:]), _c(o)
H2['r37_note'] = 'readings on the stationary stellar-frame track (r37-A1); frozen_* keys keep the v4.36 discovery-drift values'
json.dump(H2, open(os.path.join(os.path.dirname(sys.argv[2]), 'stationary', 'hd14055_recur_stationary.json'), 'w'), indent=1)
print('wrote stationary hd14055_recur')
