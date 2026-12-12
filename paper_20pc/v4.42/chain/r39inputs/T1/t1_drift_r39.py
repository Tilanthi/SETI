#!/usr/bin/env python3
"""r39-T1 (A2 input): re-run the survey's own per-window drift search (r8_window.py unchanged; the fold windows with
cells_fold.FoldWindow's integration cut) on the products the retained profiles were made from, and keep, for every
group at T >= 5 at the star AND at the 8 retained control positions, the drift the search attained at its peak
channel, plus the block's times and pointing (for hour angle / elevation).  Gate: the re-run star and control
profiles equal the retained profile to 1e-4 relative.
    python3 t1_drift_r39.py jobs.json out.json SUBST_JSON
SUBST_JSON: list of [from, to] path prefixes.
"""
import json
import os
import sys

for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[_v] = '1'
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r8_window_copy import Window  # noqa: E402

jobs = json.load(open(sys.argv[1]))
SUB = json.load(open(sys.argv[3]))


class FoldWindow(Window):
    def __init__(self, stem):
        super().__init__(stem)
        z = np.load(stem + '_srcspec.npz', allow_pickle=True)
        W = np.asarray(z['W'])[:, self.lo:self.hi]
        Ist = np.asarray(z['I_star'])[:, self.lo:self.hi]
        good = np.isfinite(Ist).all(axis=1) & (W > 0).all(axis=1)
        if (~good).sum():
            self.I = self.I[good]
            self.times = self.times[good]
        assert self.I.shape[0] == self.sigma.shape[0]


def resolve(p):
    for a, b in SUB:
        if p.startswith(a):
            q = b + p[len(a):]
            if os.path.exists(q + '_srcspec.npz'):
                return q
    return p if os.path.exists(p + '_srcspec.npz') else None


def groups(row, T=5.0):
    above = np.flatnonzero(row >= T)
    out, cur = [], []
    for c in above:
        if cur and c - cur[-1] > 1:
            out.append(cur)
            cur = []
        cur.append(int(c))
    if cur:
        out.append(cur)
    return [g[int(np.argmax(row[g]))] for g in out]


res, miss = [], []
for j in jobs:
    st = resolve(j['stem'])
    if st is None:
        miss.append(j['key'])
        continue
    try:
        w = FoldWindow(st) if 'stage2' in j['profile'] else Window(st)
        best, bestd = w.run()
    except Exception as e:  # noqa: BLE001
        miss.append(j['key'] + ' ' + repr(e)[:80])
        continue
    rec = dict(key=j['key'], stem=st, nint=int(len(w.times)), t_start=float(w.times.min()),
               t_end=float(w.times.max()), ra=w.t1_ra, dec=w.t1_dec, nch=int(best.shape[1]),
               star=[[c, float(best[0, c]), float(bestd[0, c])] for c in groups(best[0])],
               ctrl=[[[c, float(best[k, c]), float(bestd[k, c])] for c in groups(best[k])]
                     for k in range(1, best.shape[0])],
               star_peak=float(best[0].max()), ctrl_peaks=[float(best[k].max()) for k in range(1, best.shape[0])])
    res.append(rec)
json.dump(dict(n=len(res), missing=miss, windows=res), open(sys.argv[2], 'w'))
print(len(res), 'done', len(miss), 'missing', miss[:5])
