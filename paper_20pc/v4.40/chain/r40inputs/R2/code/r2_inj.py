#!/usr/bin/env python3
"""r40-R2: per-window injection-recovery in the STORED dynamic spectrum at the star (real noise), scored with the
survey's own search, grouping and line-mask rules at T >= 6.

WHAT IS INJECTED.  A continuous carrier of constant drift is added to the raw spectrum the search read at the star
(<stem>_srcspec.npz I_star, before the 65-channel block-median baseline, so the baseline acts on it as in the
pipeline).  Per draw: start frequency uniform over the window's UNMASKED searched channels (a channel drawn uniformly
among the channels whose stellar-frame frequency lies outside the attribution mask, plus a sub-channel phase
U(-1/2, 1/2)), so draws reach the mask boundaries and the window edges; drift U(-nu_dot_max, +nu_dot_max), the
window's own searched range; amplitude f x P_trig with ln f uniform (P_trig = 5 x the median over channels of the
de-drifted single-channel noise, = the pipeline's S_min_measured).  The window's own time sampling (integration
centres, gaps) is used.  Channel deposition: 'own' = the window's channel response with its online averaging N
(inject_vis_v401's Hann lag-window response; r37-A2), or 'k399' = the class campaign's profile (validation only).

WHAT IS SEARCHED.  The pipeline's statistic (port validated in r37-A2 against best_src to 4e-7): edge trim,
integration cut, invvar = 1/sigma^2 from the search's own noise map, step = chanw/span/2, integer shifts,
T(c,k) = sum_t X[t, c+s_kt] / sqrt(sum_t invvar[t, c+s_kt]).  T is recomputed for start channels within +-L of the
injection (L = 6 by default; the block medians of every block the carrier touches are recomputed); elsewhere the
stored per-channel maximum best_src[0] is used.

HOW IT IS SCORED.
  groups: channels whose maximum over drifts is >= 5 (the trigger), contiguous in channel, form one group (the
          paper's definition); a group's T is its largest cell, its frequency that cell's start-label frequency;
  attributed: that frequency, in the star's frame (v_bary, v_sys of the window, unmask_r26), lies in the mask;
  REC6 (the upper-limit criterion): an UNATTRIBUTED group with T >= 6 that contains a channel within +-ASSOC (2)
          channels of the injected start channel;
  LOC5 (the published local rule): T >= 5 at any drift within +-4 channels of the injected start; LOC6 the same
          at 6 (to split the change of criterion into threshold and grouping/mask parts).

Usage:
  r2_inj.py run   CONFIG.json KEY N SEED OUT.npz [--profile own|k399] [--fmin 1.2 --fmax 15] [--L 6]
                  [--mode star|ctrl]
  r2_inj.py check CONFIG.json KEY            (validation: region T vs stored best_src[0]; L-sensitivity)
"""
import argparse, json, math, os, sys, time
for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_v, '1')
import numpy as np

MEDWIN = 65
EDGE_FRAC = 0.04
DRIFT_STEP_DIV = 2.0
DRIFT_COEFF_HZ_PER_GHZ = 12.0
TRIG = 5.0
CLEAN = 6.0
TOL = 4
ASSOC = 2
HANN = (0.25, 0.5, 0.25)
LADDER = [0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0, 6.0, 8.0]   # the class campaign's rungs
C_KMS = 299792.458

NLAG = 1024
_tau = np.arange(NLAG) - NLAG / 2.0
_W = 0.5 * (1.0 + np.cos(2.0 * math.pi * _tau / NLAG))
_xg = np.linspace(-12, 12, 24001)
_Gtab = np.array([(np.sum(_W * np.exp(2j * math.pi * x * _tau / NLAG)) / NLAG).real for x in _xg])


def G(x):
    return np.interp(x, _xg, _Gtab, left=0.0, right=0.0)


assert abs(G(0.0) - 0.5) < 1e-4 and abs(G(1.0) - 0.25) < 1e-4


def profile(model, x, N):
    base = np.floor(x + 0.5).astype(int)          # nearest channel
    frac = x - base                               # in [-0.5, 0.5)
    if model == 'k399':
        b2 = np.floor(x).astype(int)
        fr = x - b2
        ks = np.arange(-1, 3)
        w = np.zeros((ks.size, x.size))
        for a, k in enumerate(ks):
            for j, hk in zip((-1, 0, 1), HANN):
                if k - j == 0:
                    w[a] += hk * (1.0 - fr)
                elif k - j == 1:
                    w[a] += hk * fr
        return ks, b2, w
    ks = np.arange(-7, 8)
    w = np.zeros((ks.size, x.size))
    for a, k in enumerate(ks):
        xx = k - frac
        w[a] = sum(G(N * xx - i + (N - 1) / 2.0) for i in range(N))
    return ks, base, w


def block_edges(n, win):
    nb = max(2, n // win)
    edges = np.linspace(0, n, nb + 1).astype(int)
    return nb, edges, 0.5 * (edges[:-1] + edges[1:])


def mask_channels(freqs_GHz, cfg, intervals):
    vb = cfg.get('v_bary_kms') or 0.0
    vs = cfg.get('v_sys_kms') or 0.0
    nu = freqs_GHz * (1.0 - vb / C_KMS) * (1.0 + vs / C_KMS)
    m = np.zeros(nu.size, bool)
    for a, b in intervals:
        m |= (nu >= a) & (nu <= b)
    return m, nu


def prepare(cfg, intervals, mode='star', ctrl=0):
    stem = cfg['stem']
    zs = np.load(stem + '_srcspec.npz', allow_pickle=True)
    zr = np.load(stem + '_search.npz', allow_pickle=True)
    res = json.load(open(stem + '_result.json'))
    I_star = np.asarray(zs['I_star'])
    W = np.asarray(zs['W']); times = np.asarray(zs['times']); freqs = np.asarray(zs['freqs'])
    chanw = float(zs['chanw'])
    sigma = np.asarray(zr['sigma']).astype(np.float64)
    nint0, nch0 = I_star.shape
    e0 = int(EDGE_FRAC * nch0)
    ok = (W > 0).mean(axis=0) > 0.5
    lo = e0
    while lo < nch0 // 2 and not ok[lo]:
        lo += 1
    hi = nch0 - e0
    while hi > nch0 // 2 and not ok[hi - 1]:
        hi -= 1
    good = np.isfinite(I_star[:, lo:hi]).all(axis=1) & (W[:, lo:hi] > 0).all(axis=1)
    if mode == 'star':
        X0 = I_star[:, lo:hi]
    else:
        X0 = np.asarray(zs['I_control_sample'])[:, ctrl, lo:hi]
    X0 = np.nan_to_num(X0[good].astype(np.float64))
    t = times[good]
    freqs = freqs[lo:hi]
    nint, nch = X0.shape
    assert sigma.shape == (nint, nch), (sigma.shape, nint, nch)
    fz = np.asarray(zr['freqs'])
    assert fz.shape[0] == nch and np.allclose(fz, freqs), 'search freqs differ from trimmed srcspec freqs'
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
    nb, edges, cen = block_edges(nch, MEDWIN)
    med = np.empty((nint, nb))
    for k in range(nb):
        med[:, k] = np.median(X0[:, edges[k]:edges[k + 1]], axis=1)
    S = invvar.sum(axis=0)
    ploc = np.where(S > 0, TRIG / np.sqrt(np.where(S > 0, S, 1.0)), np.inf)
    ptrig = float(np.median(ploc[S > 0]))
    masked, nu_star = mask_channels(freqs / 1e9, cfg, intervals)
    D = dict(X0=X0, invvar=invvar, dt=dt, t=t, span=span, step=step, drifts=drifts, dmax=dmax, sgn=sgn,
             shifts=shifts, chanw=chanw, nint=nint, nch=nch, nb=nb, edges=edges, cen=cen, med=med, ptrig=ptrig,
             ploc=ploc, masked=masked, nu_star=nu_star, freqs=freqs, res=res,
             chk=dict(n_drift=len(drifts), n_drift_json=res.get('n_drift_trials'), n_int=nint,
                      n_int_json=res.get('n_int'), ptrig=ptrig, S_min_measured=res.get('S_min_measured_Jy'),
                      dmax=dmax, dmax_json=res.get('drift_max_Hz_s')))
    if mode == 'star':
        D['M0'] = np.asarray(zr['best_src'])[0].astype(np.float64)
    else:
        D['M0'] = full_search(D)
    assert D['M0'].shape == (nch,)
    return D


def baseline_cols(med_row, cen, cols):
    x = cols.astype(np.float64)
    nb = cen.size
    idx = np.clip(np.searchsorted(cen, x) - 1, 0, nb - 2)
    tt = np.clip((x - cen[idx]) / (cen[idx + 1] - cen[idx]), 0.0, 1.0)
    return med_row[:, idx] * (1.0 - tt) + med_row[:, idx + 1] * tt


def search_region(D, c_lo, c_hi, inj=None):
    """T(k, c) for start channels c in [c_lo, c_hi] at the base position; inj = (chan (K,nint), amp (K,nint))."""
    nch, nint = D['nch'], D['nint']
    sh = D['shifts']
    smin, smax = int(sh.min()), int(sh.max())
    a = max(0, c_lo + smin); b = min(nch, c_hi + smax + 1)
    cols = np.arange(a, b)
    raw = D['X0'][:, a:b].copy()
    med = D['med']
    if inj is not None:
        ci, wv = inj
        okm = (ci >= 0) & (ci < nch)
        blocks = np.unique(np.searchsorted(D['edges'], ci[okm], side='right') - 1)
        med = med.copy()
        tt = np.broadcast_to(np.arange(nint), ci.shape)
        for bk in blocks:
            e0, e1 = D['edges'][bk], D['edges'][bk + 1]
            blk = D['X0'][:, e0:e1].copy()
            m = okm & (ci >= e0) & (ci < e1)
            np.add.at(blk, (tt[m], ci[m] - e0), wv[m])
            med[:, bk] = np.median(blk, axis=1)
        m = okm & (ci >= a) & (ci < b)
        np.add.at(raw, (tt[m], ci[m] - a), wv[m])
    resid = raw - baseline_cols(med, D['cen'], cols)
    iv = D['invvar'][:, a:b]
    X = resid * iv
    oc = np.arange(c_lo, c_hi + 1)
    gi = oc[None, None, :] + sh[:, :, None]
    valid = (gi >= a) & (gi < b)
    idxc = np.clip(gi - a, 0, b - a - 1)
    trow = np.arange(nint)[None, :, None]
    num = np.where(valid, X[trow, idxc], 0.0).sum(axis=1)
    den = np.where(valid, iv[trow, idxc], 0.0).sum(axis=1)
    with np.errstate(invalid='ignore', divide='ignore'):
        T = np.nan_to_num(num / np.sqrt(den))
    return T


def full_search(D, chunk=48):
    M = np.empty(D['nch'])
    for c in range(0, D['nch'], chunk):
        c2 = min(D['nch'] - 1, c + chunk - 1)
        M[c:c2 + 1] = search_region(D, c, c2).max(axis=0)
    return M


def groups_near(M, c0, masked, assoc=ASSOC):
    """the groups (runs of M >= TRIG) holding a channel within +-assoc of c0: list of (lo, hi, peak_chan, peakT)."""
    n = M.size
    seen = []
    for c in range(max(0, c0 - assoc), min(n, c0 + assoc + 1)):
        if M[c] < TRIG or any(g[0] <= c <= g[1] for g in seen):
            continue
        a = c
        while a > 0 and M[a - 1] >= TRIG:
            a -= 1
        b = c
        while b < n - 1 and M[b + 1] >= TRIG:
            b += 1
        pk = a + int(np.argmax(M[a:b + 1]))
        seen.append((a, b, pk, float(M[pk]), bool(masked[pk])))
    return seen


def inject_one(D, x0, d, amp, model, N, L):
    x = x0 + D['sgn'] * d * D['dt'] / D['chanw']
    ks, base, w = profile(model, x, N)
    ci = base[None, :] + ks[:, None]
    c0 = int(np.floor(x0 + 0.5))
    c_lo, c_hi = max(0, c0 - L), min(D['nch'] - 1, c0 + L)
    T = search_region(D, c_lo, c_hi, (ci, amp * w))
    Mreg = T.max(axis=0)
    M = D['M0'].copy()
    M[c_lo:c_hi + 1] = Mreg
    loc = Mreg[max(0, c0 - TOL - c_lo):c0 + TOL - c_lo + 1].max()
    gs = groups_near(M, c0, D['masked'])
    rec6 = any(g[3] >= CLEAN and not g[4] for g in gs)
    gT = max([g[3] for g in gs], default=0.0)
    gattr = any(g[4] for g in gs if g[3] == gT) if gs else False
    # does the carrier's group become the window's crossing (largest group)?
    if gs:
        a = min(g[0] for g in gs); b = max(g[1] for g in gs)
        other = np.concatenate([M[:a], M[b + 1:]])
        largest = gT > (other.max() if other.size else -1)
    else:
        largest = False
    return c0, loc, rec6, gT, gattr, largest


def run(args):
    C = json.load(open(args.config))
    cfg = C['windows'][args.key]
    D = prepare(cfg, C['mask_intervals'], args.mode, args.ctrl)
    rng = np.random.default_rng(args.seed)
    unm = np.flatnonzero(~D['masked'] & np.isfinite(D['ploc']))
    if args.allchan:          # validation against the campaign, which injected anywhere in the window
        unm = np.flatnonzero(np.isfinite(D['ploc']))
    nch = D['nch']
    n = args.n
    out = {k: np.zeros(n) for k in ('f', 'x0', 'd', 'loc', 'gT', 'ploc_rel', 'edge', 'mdist')}
    for k in ('rec6', 'gattr', 'largest'):
        out[k] = np.zeros(n, bool)
    out['c0'] = np.zeros(n, np.int32)
    mi = np.flatnonzero(D['masked'])
    t0 = time.time()
    for j in range(n):
        if unm.size == 0:
            break
        c = int(rng.choice(unm))
        x0 = c + float(rng.uniform(-0.5, 0.5))
        d = float(rng.uniform(-D['dmax'], D['dmax']))
        f = LADDER[j % len(LADDER)] if args.ladder else math.exp(rng.uniform(math.log(args.fmin), math.log(args.fmax)))
        c0, loc, rec6, gT, gattr, largest = inject_one(D, x0, d, f * D['ptrig'], args.profile, cfg['N'], args.L)
        out['f'][j] = f; out['x0'][j] = x0; out['d'][j] = d; out['loc'][j] = loc; out['gT'][j] = gT
        out['rec6'][j] = rec6; out['gattr'][j] = gattr; out['largest'][j] = largest; out['c0'][j] = c0
        out['ploc_rel'][j] = D['ploc'][c] / D['ptrig']
        x_end = x0 + D['sgn'] * d * D['span'] / D['chanw']
        out['edge'][j] = min(x0, x_end, nch - 1 - x0, nch - 1 - x_end)      # <0: the track leaves the window
        out['mdist'][j] = np.min(np.abs(mi - c)) if mi.size else 1e9
    meta = dict(stem=cfg['stem'], key=args.key, ladder=bool(args.ladder), allchan=bool(args.allchan), profile=args.profile, N=cfg['N'], mode=args.mode, ctrl=args.ctrl, seed=args.seed,
                L=args.L, fmin=args.fmin, fmax=args.fmax, nch=nch, n_unmasked=int(unm.size),
                masked_frac=float(D['masked'].mean()), ptrig=D['ptrig'], chk=D['chk'],
                runtime_s=round(time.time() - t0, 1), M0_max_unmasked=float(D['M0'][~D['masked']].max()) if (~D['masked']).any() else None,
                null_rec6=float(np.mean([any(g[3] >= CLEAN and not g[4] for g in groups_near(D['M0'], int(c), D['masked']))
                                         for c in np.flatnonzero(~D['masked'])])) if (~D['masked']).any() else None,
                null_loc5=float(np.mean([D['M0'][max(0, int(c) - TOL):int(c) + TOL + 1].max() >= TRIG for c in unm]))
                if unm.size else None)
    np.savez_compressed(args.out, meta=json.dumps(meta), ploc_over_ptrig=D['ploc'][unm] / D['ptrig'], **out)
    print(args.key, 'done', meta['runtime_s'], 's', json.dumps(meta['chk'], default=float), flush=True)


def check(args):
    C = json.load(open(args.config))
    cfg = C['windows'][args.key]
    D = prepare(cfg, C['mask_intervals'], 'star')
    rng = np.random.default_rng(7)
    devs = []
    for c in list(rng.integers(0, D['nch'] - 13, 10)) + [max(0, int(np.argmax(D['M0'])) - 6)]:
        T = search_region(D, int(c), int(c) + 12)
        devs.append(float(np.max(np.abs(T.max(axis=0) - D['M0'][c:c + 13]))))
    # L sensitivity: the same injections scored with L = 6 and L = 24
    unm = np.flatnonzero(~D['masked'])
    agree = tot = 0
    for j in range(args.n):
        c = int(rng.choice(unm)); x0 = c + rng.uniform(-.5, .5); d = rng.uniform(-D['dmax'], D['dmax'])
        f = math.exp(rng.uniform(math.log(2.0), math.log(6.0)))
        r6 = inject_one(D, x0, d, f * D['ptrig'], 'own', cfg['N'], 6)[2]
        r24 = inject_one(D, x0, d, f * D['ptrig'], 'own', cfg['N'], 24)[2]
        agree += (r6 == r24); tot += 1
    print(json.dumps(dict(key=args.key, max_dev=max(devs), chk=D['chk'], L6_vs_L24_agree=agree, of=tot),
                     default=float), flush=True)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd')
    ap.add_argument('config')
    ap.add_argument('key')
    ap.add_argument('n', type=int, nargs='?', default=200)
    ap.add_argument('seed', type=int, nargs='?', default=1)
    ap.add_argument('out', nargs='?', default='')
    ap.add_argument('--profile', default='own')
    ap.add_argument('--fmin', type=float, default=1.2)
    ap.add_argument('--fmax', type=float, default=15.0)
    ap.add_argument('--L', type=int, default=6)
    ap.add_argument('--mode', default='star')
    ap.add_argument('--ctrl', type=int, default=0)
    ap.add_argument('--ladder', action='store_true')
    ap.add_argument('--allchan', action='store_true')
    a = ap.parse_args()
    run(a) if a.cmd == 'run' else check(a)
