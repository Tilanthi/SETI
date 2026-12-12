#!/usr/bin/env python3
"""r41-K2 C8 (Claude 8): for each repeat-tested unattributed crossing, the profile of the search statistic against
drift at the discovery group, from the stored discovery product, with the survey's own search (r8_window_copy.Window =
seti_drift_search_generic.py's baseline + de-drifted stack, gated against the stored search output).

At each trial drift d the group's statistic is T(d) = max over start channels within +-NWIN channels of the discovery
channel of the star's de-drifted S/N.  For a matched filter with free amplitude, -2 Delta ln L = T_max^2 - T(d)^2, so
the 90 per cent interval on the drift is {d : T(d)^2 >= T_max^2 - 2.706} (one parameter, Wilks).  Zero drift is
'inside' where T(0)^2 >= T_max^2 - 2.706 (0 is a grid point of every window).  Also reported: T(0) itself, the
interval's ends, and its extent in channels over the block.

    python3 drift_ci_r41.py recur_v411.json tested.json out.json [SUBST_FROM=TO ...]
"""
import json
import os
import sys

for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[_v] = '1'
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r8_window_copy import Window, drift_stat  # noqa: E402

NWIN = 3
DCHI90 = 2.705543
REC = json.load(open(sys.argv[1]))['crossings']
TESTED = json.load(open(sys.argv[2]))['tested']
SUB = [a.split('=', 1) for a in sys.argv[4:]]


def resolve(p):
    for q in [p] + [b + p[len(a):] for a, b in SUB if p.startswith(a)]:
        if os.path.exists(q + '_srcspec.npz') and os.path.exists(q + '_search.npz'):
            return q
    return None


out = []
for t in TESTED:
    c = REC[t['cid']]
    d = c['discovery']
    stem = resolve(d['stem'])
    row = dict(cid=t['cid'], star=c['star'], eb=c['eb'], f_GHz=c['freq_GHz'], drift_disc_Hz_s=d['drift_Hz_s'],
               T_disc=d['T_matched'], deep=t['deep'], f_trig=t['f_trig'], stem=d['stem'], found=stem is not None)
    if stem is None:
        out.append(row)
        print('MISSING', t['cid'], d['stem'], flush=True)
        continue
    w = Window(stem)
    ch = int(np.argmin(np.abs(w.freqs / 1e9 - d['f_chan_GHz'])))
    lo, hi = max(0, ch - NWIN), min(len(w.freqs), ch + NWIN + 1)
    # star only, every trial drift: the per-drift S/N (drift_stat keeps only the max over drifts, so loop)
    prof = []
    for k, dr in enumerate(w.drifts):
        b, _bd = drift_stat(w.I[:, :1, :], w.sigma, w.times, w.chanw, w.freqs, np.array([dr]))
        prof.append(float(b[0, lo:hi].max()))
    prof = np.array(prof)
    tmax = float(prof.max())
    k0 = int(np.argmin(np.abs(w.drifts)))
    inside = prof ** 2 >= tmax ** 2 - DCHI90
    dur = float(w.times[-1] - w.times[0])
    row.update(found=True, stem_used=stem, chan=ch, chan_rec=d['chan'], chanw_Hz=w.chanw, duration_s=dur,
               n_drift=len(w.drifts), drift_step=float(w.drifts[1] - w.drifts[0]),
               drift_max=float(w.drifts[-1]), T_max_profile=tmax, drift_at_max=float(w.drifts[int(prof.argmax())]),
               T_zero=float(prof[k0]), zero_drift=float(w.drifts[k0]),
               ci90_lo=float(w.drifts[inside].min()), ci90_hi=float(w.drifts[inside].max()),
               ci90_contiguous=bool(np.all(np.diff(np.flatnonzero(inside)) == 1)),
               zero_inside_ci90=bool(inside[k0]),
               gate_T=abs(tmax - d['T_matched']) < 2e-3)
    out.append(row)
    print('%s %-12s drift %+8.1f  Tmax %.3f (disc %.3f)  T(0) %.2f  90%% [%+.0f, %+.0f]  zero inside %s  gate %s'
          % (t['cid'], c['star'][:12], d['drift_Hz_s'], tmax, d['T_matched'], prof[k0], row['ci90_lo'], row['ci90_hi'],
             row['zero_inside_ci90'], row['gate_T']), flush=True)
json.dump(dict(generated_by='drift_ci_r41.py', nwin=NWIN, dchi90=DCHI90, rows=out), open(sys.argv[3], 'w'), indent=1)
