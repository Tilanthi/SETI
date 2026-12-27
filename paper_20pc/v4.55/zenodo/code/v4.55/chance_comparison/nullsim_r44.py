#!/usr/bin/env python3
"""v4.55 N null simulation (rules_r44 Amendment N44-e/e'): which noise estimator is unbiased, judged on synthetic data
with known truth (pure noise, no signal), independent of the observed data.

Per synthetic window: 512 control positions uniformly in the annulus r_in..r_out of a real comparison window (ringgeom),
noise spatially correlated as a Gaussian main lobe of FWHM = syn; 32 'star-like' positions with independent noise (not in
the control set: the star lies > 1 beam from every control).  True sigma varies smoothly in time and frequency (same for
all positions).  Search arithmetic as seti_drift_search_generic: T = sum_t x/s^2 / sqrt(sum_t 1/s^2) along each drift
track, max over drifts and channels.  Estimators: record (1.4826 x MAD over all 512 controls per cell, shared by every
position) and leave-one-beam-out (the same excluding the controls within one FWHM of the evaluated position).
Output per window: window maxima of 64 controls (record, LOBO) and 32 star-like positions (record sigma), n_excl.

    python3 nullsim_r44.py GEOM.json ARRAY START STOP OUTDIR
"""
import json
import math
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lobomad_np as LM  # noqa: E402

NINT, NCH, NCTRL, NSTAR, NEVAL = 24, 4096, 512, 32, 64
SLOPES = np.arange(-30, 31)          # 61 linear drift tracks (channels over the integrations)
SEED0 = 4430


def shifts():
    t = np.arange(NINT)
    return np.rint(np.outer(SLOPES, t) / (NINT - 1)).astype(int)     # (nd, nint)


SH = shifts()


def search(X, S):
    """X (nint, npos, nch) data, S (nint, npos, nch) sigma -> window max T per position.  As
    seti_drift_search_generic.one_drift / lobo_r43.stack_best: for every drift trial and channel c the sum over the
    integrations whose shifted channel lies in the band (partial tracks at the edges included), T = num / sqrt(den)."""
    w = (1.0 / (S.astype(np.float64) ** 2))
    num_c = X * w
    best = np.full(X.shape[1], -np.inf)
    for k in range(SH.shape[0]):
        num = np.zeros((X.shape[1], NCH))
        den = np.zeros((X.shape[1], NCH))
        for t in range(NINT):
            s = SH[k, t]
            if s >= 0:
                num[:, :NCH - s] += num_c[t, :, s:]
                den[:, :NCH - s] += w[t, :, s:]
            else:
                num[:, -s:] += num_c[t, :, :NCH + s]
                den[:, -s:] += w[t, :, :NCH + s]
        with np.errstate(divide='ignore', invalid='ignore'):
            T = np.where(den > 0, num / np.sqrt(den), 0.0)
        best = np.maximum(best, T.max(axis=1))
    return best


def mad_sigma(V):
    """V (..., n) -> 1.4826 x MAD over the last axis."""
    med = np.median(V, axis=-1, keepdims=True)
    return 1.4826 * np.median(np.abs(V - med), axis=-1)


def one_window(geo, seed):
    g = np.random.default_rng(seed)
    rin, rout, syn = geo['r_in'], geo['r_out'], geo['syn']
    rr = np.sqrt(g.uniform(rin ** 2, rout ** 2, NCTRL))
    th = g.uniform(0, 2 * np.pi, NCTRL)
    x, y = rr * np.cos(th), rr * np.sin(th)
    d2 = (x[:, None] - x[None, :]) ** 2 + (y[:, None] - y[None, :]) ** 2
    C = np.exp(-4 * math.log(2) * d2 / syn ** 2)
    ev, U = np.linalg.eigh(C)
    L = U * np.sqrt(np.clip(ev, 0, None))[None, :]                     # C = L L^T
    # true sigma field (smooth in t and nu), same for all positions
    st = 1.0 + 0.25 * g.uniform(-1, 1, NINT)
    sn = 1.0 + 0.15 * np.sin(2 * np.pi * (np.arange(NCH) / NCH * g.uniform(0.5, 3) + g.uniform()))
    sig = (st[:, None] * sn[None, :]).astype(np.float32)               # (nint, nch)
    Z = g.standard_normal((NINT, NCTRL, NCH)).astype(np.float32)
    Xc = np.einsum('ij,tjc->tic', L.astype(np.float32), Z, optimize=True) * sig[:, None, :]
    Xs = (g.standard_normal((NINT, NSTAR, NCH)).astype(np.float32)) * sig[:, None, :]
    # one sort per cell (exact leave-out MAD by rank arithmetic, numpy port of lobo_r43.lobo_sigma)
    V = np.ascontiguousarray(np.moveaxis(Xc, 1, 2)).reshape(NINT * NCH, NCTRL)
    order = np.argsort(V, axis=1)
    srt = np.take_along_axis(V, order, 1)
    rank = np.empty_like(order)
    np.put_along_axis(rank, order, np.broadcast_to(np.arange(NCTRL), order.shape), 1)
    del V, order
    srec = LM.mad_excl(srt, np.zeros((srt.shape[0], 0), np.int64), NCTRL).reshape(NINT, NCH)
    ev_idx = np.sort(g.choice(NCTRL, NEVAL, replace=False))
    near = d2[ev_idx] < syn ** 2                                       # within one FWHM (incl. self)
    n_excl = near.sum(1)
    Xe = Xc[:, ev_idx, :]
    T_rec = search(Xe, np.broadcast_to(srec[:, None, :], Xe.shape))
    T_star = search(Xs, np.broadcast_to(srec[:, None, :], Xs.shape))
    Slobo = np.empty_like(Xe)
    for i in range(NEVAL):
        R = np.sort(rank[:, np.flatnonzero(near[i])], axis=1)
        Slobo[:, i, :] = LM.mad_excl(srt, R, NCTRL).reshape(NINT, NCH)
    T_lobo = search(Xe, Slobo)
    T_true = search(Xe, np.broadcast_to(sig[:, None, :], Xe.shape))    # known sigma (reference)
    Ts_true = search(Xs, np.broadcast_to(sig[:, None, :], Xs.shape))
    return dict(seed=seed, geo=geo, n_excl=n_excl.tolist(), T_rec=T_rec.round(4).tolist(), T_lobo=T_lobo.round(4).tolist(),
                T_star=T_star.round(4).tolist(), T_true=T_true.round(4).tolist(), Ts_true=Ts_true.round(4).tolist(),
                srec_bias=float(np.median(srec / sig)))


def main():
    geof, arr, a, b, outd = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    G = json.load(open(geof))[arr]
    os.makedirs(outd, exist_ok=True)
    gsel = np.random.default_rng(SEED0 + (0 if arr == '7m' else 1))
    pick = gsel.integers(0, len(G), 100000)
    for i in range(a, b):
        fn = os.path.join(outd, '%s_%04d.json' % (arr, i))
        if os.path.exists(fn):
            continue
        t0 = time.time()
        r = one_window(G[pick[i]], SEED0 * 1000 + (0 if arr == '7m' else 500000) + i)
        r['sec'] = time.time() - t0
        json.dump(r, open(fn + '.tmp', 'w'))
        os.replace(fn + '.tmp', fn)
        print('%s %d %.0fs excl med %d rec>=5 %d lobo>=5 %d star>=5 %d' % (arr, i, r['sec'], np.median(r['n_excl']),
              sum(t >= 5 for t in r['T_rec']), sum(t >= 5 for t in r['T_lobo']), sum(t >= 5 for t in r['T_star'])),
              flush=True)


if __name__ == '__main__':
    main()
