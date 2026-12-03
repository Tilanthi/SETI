#!/usr/bin/env python3
"""r37-A2 step 2: continuous-slope vs on-grid completeness, in the dynamic spectrum.

The calibrated visibilities of the 49 injected Class A windows were not kept, so
the visibility-domain campaign cannot be re-run.  The drift mismatch acts on the
dynamic spectrum the search statistic is computed from, so the test is done
there, on the SAME 49 windows, from their stored search products:

  <stem>_srcspec.npz  I_control_sample (nint, 8, nch) real noise at 8 retained
                      control positions, W, times, freqs, chanw
  <stem>_search.npz   sigma (nint_kept, nch_trim): the pipeline's own all-probe
                      MAD noise map (the invvar the search used)
  <stem>_result.json  drift grid (n_drift_trials, drift_step_Hz_s) for a check

Preprocessing, grid and statistic are the pipeline's (verbatim port in
validate_tstar.py, itself validated against star_peak_snr): adaptive edge trim,
integration cut, 65-channel block-median baseline, invvar = 1/sigma^2,
step = chanw / span / 2, integer shifts rint(sign * drift * dt / chanw),
T(c,k) = sum_t X[t,c+s_kt] / sqrt(sum_t invvar[t,c+s_kt]).

A carrier is added to the RAW control spectrum (before the baseline), so the
baseline filter acts on it as in the pipeline.  Per draw (paired arms, identical
in everything but the slope): control position p, start channel c0, sub-channel
phase u ~ U(-.5,.5), continuous slope d_c ~ U(-dmax, dmax); the ON-GRID arm uses
the trial slope nearest to d_c.  Channel profile: 'k399' = the deposition of the
published class campaign (inject_vis_v399: linear split between the two straddled
channels convolved with 0.25/0.5/0.25), and 'own' = the window's own response
R_N(x) = sum_{i=0}^{N-1} G(N x - i + (N-1)/2), G = the Hann lag-window response of
inject_vis_v401 (N = online averaging factor from the catalogue; for N = 1 R = G).
Amplitude: a = f * P_trig, P_trig = 5 * median_c[ 1/sqrt(sum_t invvar) ]
(= the window's bare 5 sigma single-channel stack, cf. S_min_measured_Jy).

Recovery:
  R0 'campaign': max over c in [c0-4, c0+4] of max_k T >= 5   (score_pass tol_chan=4)
  R1 'matched' : T >= 5 at some cell with |c - round(c0+u)| <= 1 AND
                 |k - k_true| <= 1, k_true = trial nearest d_c.
Null draws (a = 0) measure how often noise alone satisfies each rule.

Usage: a2_dynsim.py <window_tag> <n_per_rung> <seed> <outdir>
"""
import json, math, os, sys, time
for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_v, '1')
import numpy as np

MEDWIN = 65
EDGE_FRAC = 0.04
DRIFT_STEP_DIV = 2.0
DRIFT_COEFF_HZ_PER_GHZ = 12.0
SNR = 5.0
TOL = 4
AMPS = [0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0, 6.0, 8.0]
HANN = (0.25, 0.5, 0.25)

# --- inject_vis_v401 response G(x), tabulated
NLAG = 1024
_tau = np.arange(NLAG) - NLAG / 2.0
_W = 0.5 * (1.0 + np.cos(2.0 * math.pi * _tau / NLAG))
_xg = np.linspace(-12, 12, 24001)
_Gtab = np.array([(np.sum(_W * np.exp(2j * math.pi * x * _tau / NLAG)) / NLAG).real for x in _xg])


def G(x):
    return np.interp(x, _xg, _Gtab, left=0.0, right=0.0)


assert abs(G(0.0) - 0.5) < 1e-4 and abs(G(1.0) - 0.25) < 1e-4 and abs(G(0.5) - 0.4244) < 1e-3


def profile(model, x, N):
    """weights (K, nint) and channel offsets for a carrier at fractional index x(t)."""
    base = np.floor(x).astype(int)
    frac = x - base
    if model == 'k399':
        ks = np.arange(-1, 3)
        w = np.zeros((ks.size, x.size))
        for a, k in enumerate(ks):
            for j, hk in zip((-1, 0, 1), HANN):
                if k - j == 0:
                    w[a] += hk * (1.0 - frac)
                elif k - j == 1:
                    w[a] += hk * frac
        return ks, base, w
    ks = np.arange(-6, 8)
    w = np.zeros((ks.size, x.size))
    for a, k in enumerate(ks):
        xx = k - frac
        w[a] = sum(G(N * xx - i + (N - 1) / 2.0) for i in range(N))
    return ks, base, w


def block_edges(n, win):
    nb = max(2, n // win)
    edges = np.linspace(0, n, nb + 1).astype(int)
    cen = 0.5 * (edges[:-1] + edges[1:])
    return nb, edges, cen


def prepare(stem):
    res = json.load(open(stem + '_result.json'))
    zs = np.load(stem + '_srcspec.npz', allow_pickle=True)
    zr = np.load(stem + '_search.npz', allow_pickle=True)
    I_star = np.asarray(zs['I_star'])
    I_ctrl = np.asarray(zs['I_control_sample'])
    W = np.asarray(zs['W']); times = np.asarray(zs['times']); freqs = np.asarray(zs['freqs'])
    chanw = float(zs['chanw'])
    sigma = np.asarray(zr['sigma']).astype(np.float64)
    nint, nch = I_star.shape
    e0 = int(EDGE_FRAC * nch)
    ok = (W > 0).mean(axis=0) > 0.5
    lo = e0
    while lo < nch // 2 and not ok[lo]:
        lo += 1
    hi = nch - e0
    while hi > nch // 2 and not ok[hi - 1]:
        hi -= 1
    I_star = I_star[:, lo:hi]; I_ctrl = I_ctrl[:, :, lo:hi]; W = W[:, lo:hi]; freqs = freqs[lo:hi]
    good = np.isfinite(I_star).all(axis=1) & (W > 0).all(axis=1)
    I_ctrl = I_ctrl[good].astype(np.float64); t = times[good]
    nint, nch = I_ctrl.shape[0], I_ctrl.shape[2]
    assert sigma.shape == (nint, nch), (sigma.shape, nint, nch)
    sigma[~(sigma > 0)] = np.nan
    invvar = 1.0 / sigma ** 2
    invvar[~np.isfinite(invvar)] = 0.0
    dmax = DRIFT_COEFF_HZ_PER_GHZ * float(np.median(freqs)) / 1e9
    dt = (t - t[0]).astype(np.float64)
    span = dt.max() - dt.min()
    step = chanw / max(span, 1.0) / DRIFT_STEP_DIV
    drifts = np.arange(-dmax, dmax + step, step)
    sgn = 1.0 if freqs[-1] >= freqs[0] else -1.0
    shifts = np.rint(sgn * np.outer(drifts, dt) / chanw).astype(np.int64)
    chk = dict(n_drift=len(drifts), n_drift_json=res['n_drift_trials'], step=step, step_json=res['drift_step_Hz_s'],
               n_int=nint, n_int_json=res['n_int'], n_chan=nch, n_chan_json=res['n_chan'])
    # clean block medians per control (nint, 8, nb)
    nb, edges, cen = block_edges(nch, MEDWIN)
    med = np.empty((nint, I_ctrl.shape[1], nb))
    Ic = np.nan_to_num(I_ctrl)
    for k in range(nb):
        med[:, :, k] = np.median(Ic[:, :, edges[k]:edges[k + 1]], axis=2)
    ptrig = SNR * float(np.median(1.0 / np.sqrt(invvar.sum(axis=0)[invvar.sum(axis=0) > 0])))
    return dict(res=res, Ic=Ic, invvar=invvar, dt=dt, span=span, step=step, drifts=drifts, dmax=dmax, sgn=sgn,
                shifts=shifts, chanw=chanw, nint=nint, nch=nch, nb=nb, edges=edges, cen=cen, med=med,
                ptrig=ptrig, chk=chk)


def baseline_cols(med_row, cen, cols):
    """baseline at channel indices `cols` from block medians (nint, nb) (verbatim interpolation)."""
    x = cols.astype(np.float64)
    nb = cen.size
    idx = np.clip(np.searchsorted(cen, x) - 1, 0, nb - 2)
    tt = np.clip((x - cen[idx]) / (cen[idx + 1] - cen[idx]), 0.0, 1.0)
    return med_row[:, idx] * (1.0 - tt) + med_row[:, idx + 1] * tt


def search_region(D, p, c_lo, c_hi, inj=None):
    """T(c, k) for output channels c in [c_lo, c_hi], control p, optional injection
    inj = (chan_idx (K,nint), weight (K,nint)) amplitudes already scaled."""
    nch, nint = D['nch'], D['nint']
    sh = D['shifts']
    smin, smax = int(sh.min()), int(sh.max())
    a = max(0, c_lo + smin); b = min(nch, c_hi + smax + 1)
    cols = np.arange(a, b)
    raw = D['Ic'][:, p, a:b].copy()
    med = D['med'][:, p, :]
    if inj is not None:
        ci, wv = inj
        okm = (ci >= 0) & (ci < nch)
        full_touch = np.unique(ci[okm])
        # add into raw region; recompute block medians of every touched block
        blocks = np.unique(np.searchsorted(D['edges'], full_touch, side='right') - 1)
        med = med.copy()
        tt = np.broadcast_to(np.arange(nint), ci.shape)
        for bk in blocks:
            e0, e1 = D['edges'][bk], D['edges'][bk + 1]
            blk = D['Ic'][:, p, e0:e1].copy()
            m = okm & (ci >= e0) & (ci < e1)
            np.add.at(blk, (tt[m], ci[m] - e0), wv[m])
            med[:, bk] = np.median(blk, axis=1)
        m = okm & (ci >= a) & (ci < b)
        np.add.at(raw, (tt[m], ci[m] - a), wv[m])
    resid = raw - baseline_cols(med, D['cen'], cols)
    iv = D['invvar'][:, a:b]
    X = resid * iv
    oc = np.arange(c_lo, c_hi + 1)
    # gather: index = oc[None,None,:] + sh[:,:,None] - a
    idx = oc[None, None, :] + sh[:, :, None] - a          # (nd, nint, nc)
    valid = (idx >= 0) & (idx < (b - a)) & ((oc[None, None, :] + sh[:, :, None]) < nch)
    idxc = np.clip(idx, 0, b - a - 1)
    trow = np.arange(nint)[None, :, None]
    num = np.where(valid, X[trow, idxc], 0.0).sum(axis=1)
    den = np.where(valid, iv[trow, idxc], 0.0).sum(axis=1)
    with np.errstate(invalid='ignore', divide='ignore'):
        T = np.nan_to_num(num / np.sqrt(den))
    return T                                             # (nd, nc)


def main():
    tag, nper, seed, outdir = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    meta = json.load(open(os.path.join(os.path.dirname(outdir.rstrip('/')), 'win49_meta_full.json')))[tag]
    N = int(meta.get('n_chan_avg') or 1)
    t0 = time.time()
    D = prepare(meta['path'])
    rng = np.random.default_rng(seed)
    nint, nch = D['nint'], D['nch']
    sh = D['shifts']
    maxs = int(np.abs(sh).max())
    out = dict(tag=tag, N=N, chk=D['chk'], ptrig=D['ptrig'], S_min_measured_Jy=D['res'].get('S_min_measured_Jy'),
               dmax=D['dmax'], step=D['step'], span=D['span'], trials=[])
    trials = []
    rungs = [0.0] + AMPS
    for f in rungs:
        for i in range(nper):
            p = int(rng.integers(0, D['Ic'].shape[1]))
            c0 = int(rng.integers(8, nch - 8))
            u = float(rng.uniform(-0.5, 0.5))
            dc = float(rng.uniform(-D['dmax'], D['dmax']))
            kn = int(np.argmin(np.abs(D['drifts'] - dc)))
            dg = float(D['drifts'][kn])
            mgrid = abs(dc - dg) / D['step']
            c_lo, c_hi = max(0, c0 - TOL), min(nch - 1, c0 + TOL)
            rec = dict(f=f, p=p, c0=c0, u=u, dc=dc, dg=dg, m=mgrid, k=kn)
            for arm, d in (('grid', dg), ('cont', dc)):
                for model in (('k399', 'own') if f > 0 else ('k399',)):
                    if f > 0:
                        x = c0 + u + D['sgn'] * d * D['dt'] / D['chanw']
                        ks, base, w = profile(model, x, N)
                        ci = base[None, :] + ks[:, None]
                        inj = (ci, f * D['ptrig'] * w)
                    else:
                        inj = None
                    T = search_region(D, p, c_lo, c_hi, inj)
                    r0 = float(T.max())
                    cm = int(round(c0 + u)) - c_lo
                    kk = slice(max(0, kn - 1), kn + 2)
                    cc = slice(max(0, cm - 1), cm + 2)
                    r1 = float(T[kk, cc].max()) if T[kk, cc].size else -99.0
                    kb, cb = np.unravel_index(int(np.argmax(T)), T.shape)
                    rec[f'{arm}_{model}_T0'] = round(r0, 4)
                    rec[f'{arm}_{model}_T1'] = round(r1, 4)
                    rec[f'{arm}_{model}_dk'] = int(kb - kn)
                    rec[f'{arm}_{model}_dc'] = int(cb - cm)
                if f == 0:
                    break           # one null per draw is enough
            trials.append(rec)
    out['trials'] = trials
    out['runtime_s'] = round(time.time() - t0, 1)
    json.dump(out, open(os.path.join(outdir, tag + '.json'), 'w'))
    print(tag, 'done', out['runtime_s'], 's', D['chk'], flush=True)


if __name__ == '__main__':
    main()
