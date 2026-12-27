#!/usr/bin/env python3
"""r54-L (L54-K iv, L54-C drift): per searched window, the retained integration sampling (median spacing), span, channel width,
largest drift searched and the largest channel shift over the drift grid -- exactly as r2_inj.prepare() builds them (read-only).
usage: tint_r54.py CONFIG.json OUT.json   (hyd, 1 proc)"""
import json, sys, os
import numpy as np
EDGE_FRAC, DRIFT_STEP_DIV, COEF = 0.04, 2.0, 12.0
C = json.load(open(sys.argv[1]))['windows']
out, bad = {}, []
for key, cfg in C.items():
    stem = cfg.get('stem')
    if not stem or not os.path.exists(stem + '_srcspec.npz'):
        bad.append((key, 'no product')); continue
    try:
        zs = np.load(stem + '_srcspec.npz', allow_pickle=True)
        I = np.asarray(zs['I_star']); W = np.asarray(zs['W']); times = np.asarray(zs['times'], float); freqs = np.asarray(zs['freqs'], float)
        chanw = float(zs['chanw'])
        nint0, nch0 = I.shape
        e0 = int(EDGE_FRAC * nch0); ok = (W > 0).mean(axis=0) > 0.5
        lo = e0
        while lo < nch0 // 2 and not ok[lo]:
            lo += 1
        hi = nch0 - e0
        while hi > nch0 // 2 and not ok[hi - 1]:
            hi -= 1
        good = np.isfinite(I[:, lo:hi]).all(axis=1) & (W[:, lo:hi] > 0).all(axis=1)
        t = times[good]; dt = t - t[0]; span = float(dt.max() - dt.min()) if t.size else 0.0
        fr = freqs[lo:hi]
        dmax = COEF * float(np.median(fr)) / 1e9
        step = chanw / max(span, 1.0) / DRIFT_STEP_DIV
        drifts = np.arange(-dmax, dmax + step, step)
        sh = np.rint(np.outer(drifts, dt) / chanw).astype(np.int64)
        nz = len({tuple(r) for r in sh.tolist()})
        tint = float(np.median(np.diff(t))) if t.size > 1 else float('nan')
        out[key] = dict(i=cfg['i'], system=cfg['system'], N=cfg.get('N'), chanw=abs(chanw), nu=float(np.median(fr)), n_int=int(t.size),
                        t_int=tint, span=span, dmax=dmax, n_drift=int(drifts.size), n_distinct_shift_paths=nz,
                        max_abs_shift=int(np.abs(sh).max()) if sh.size else 0, dx_dump=dmax * tint / abs(chanw))
    except Exception as e:
        bad.append((key, str(e)[:100]))
json.dump(dict(windows=out, bad=bad), open(sys.argv[2], 'w'))
print('windows', len(out), 'bad', len(bad), bad[:5])
