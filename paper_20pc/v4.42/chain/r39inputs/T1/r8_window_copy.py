#!/usr/bin/env python3
"""r8_window.py -- per-window re-run of the survey's own baseline + drift
statistic from the RETAINED products, for the star and the 8 retained control
positions, with each channel labelled by its velocity offset from the window's
own tuned masked line.

Serves referee round 8 item R2-9 (the 345.48-345.64 GHz cluster).

Inputs, read-only:
  <stem>_srcspec.npz  : I_star (nint,nch0), I_control_sample (nint,8,nch0),
                        W, times, freqs, chanw, t1_ra, t1_dec, parallax
  <stem>_search.npz   : sigma (nint,nch), freqs (nch), best_src (n_src,nch)
  <stem>_result.json  : drift grid, published star_peak_snr

Method verbatim from seti_drift_search_generic.py via recur_verify.py:
edge trim, 65-channel frequency-median baseline with linear interpolation
between block centres, inverse-variance-weighted de-drifted stack.

GATE: the reconstructed per-channel star statistic must reproduce
search.npz's own `best_src[0]` to <1e-4 relative on the peak, and the
published star_peak_snr to <1e-5 relative.  A window that fails the gate is
reported as failed and contributes nothing.

Usage: r8_window.py <stem>            # prints json for one window
"""
import json
import os
import sys

for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
           'NUMEXPR_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'):
    os.environ[_v] = '1'
import numpy as np

MEDWIN = 65
EDGE_FRAC = 0.04
SNR_THRESH = 5.0
C = 299792.458

# the frozen 17-line mask, verbatim from v342_calc.py CAT
FROZEN = {
    'CO(1-0)': 115.2712018, 'CO(2-1)': 230.5380000, 'CO(3-2)': 345.7959899,
    'CO(4-3)': 461.0407682, 'CO(6-5)': 691.4730763,
    '13CO(2-1)': 220.3986842, 'C18O(2-1)': 219.5603541,
    'HCN(1-0)': 88.6316022, 'HCN(3-2)': 265.8864340,
    'HCO+(1-0)': 89.1885260, 'HCO+(3-2)': 267.5576259,
    'CS(5-4)': 244.9355565, 'CN(1-0)': 113.4909702,
    'SiO(5-4)': 217.1049800, 'H2CO(3-2)': 218.2221920,
    '[CI](1-0)': 492.1606510, 'H30a': 231.9009280,
}


def spectral_baseline(a, win):
    """Verbatim from seti_drift_search_generic.py."""
    lead = a.shape[:-1]
    n = a.shape[-1]
    nb = max(2, n // win)
    edges = np.linspace(0, n, nb + 1).astype(int)
    cen = 0.5 * (edges[:-1] + edges[1:])
    flat = a.reshape(-1, n)
    med = np.empty((flat.shape[0], nb), dtype=np.float32)
    for k in range(nb):
        med[:, k] = np.median(flat[:, edges[k]:edges[k + 1]], axis=1)
    x = np.arange(n, dtype=np.float64)
    M = np.zeros((nb, n), dtype=np.float32)
    idx = np.clip(np.searchsorted(cen, x) - 1, 0, nb - 2)
    t = np.clip((x - cen[idx]) / (cen[idx + 1] - cen[idx]), 0.0, 1.0)
    M[idx, np.arange(n)] = (1.0 - t).astype(np.float32)
    M[idx + 1, np.arange(n)] += t.astype(np.float32)
    return (med @ M).reshape(*lead, n)


def block_edges(n, win=MEDWIN):
    nb = max(2, n // win)
    return np.linspace(0, n, nb + 1).astype(int)


def drift_stat(I, sigma, times, chanw, freqs, drifts, inject=None):
    """Per-channel max-over-drift statistic for every position in I.

    I : (nint, npos, nch) already edge-trimmed, NOT yet baselined.
    Returns best (npos, nch), bestdrift (npos, nch).
    """
    I = np.nan_to_num(np.asarray(I, dtype=np.float32))
    if inject is not None:
        I = I + inject
    I = I - spectral_baseline(I, MEDWIN)
    invvar = 1.0 / np.asarray(sigma, dtype=np.float64) ** 2
    invvar[~np.isfinite(invvar)] = 0.0
    X = I.astype(np.float64) * invvar[:, None, :]
    nint, npos, nch = X.shape
    dt = (times - times[0]).astype(np.float64)
    freq_sign = 1.0 if freqs[-1] >= freqs[0] else -1.0
    shifts = np.rint(freq_sign * np.outer(drifts, dt) / chanw).astype(np.int64)
    best = np.full((npos, nch), -np.inf)
    bestd = np.zeros((npos, nch))
    num = np.empty((npos, nch))
    den = np.empty(nch)
    for k in range(len(drifts)):
        num[:] = 0.0
        den[:] = 0.0
        for t in range(nint):
            s = int(shifts[k, t])
            if s == 0:
                num += X[t]
                den += invvar[t]
            elif s > 0:
                if s >= nch:
                    continue
                num[:, :nch - s] += X[t][:, s:]
                den[:nch - s] += invvar[t][s:]
            else:
                s = -s
                if s >= nch:
                    continue
                num[:, s:] += X[t][:, :nch - s]
                den[s:] += invvar[t][:nch - s]
        with np.errstate(invalid='ignore', divide='ignore'):
            snr = np.nan_to_num(num / np.sqrt(den)[None, :])
        upd = snr > best
        best = np.where(upd, snr, best)
        bestd = np.where(upd, drifts[k], bestd)
    return best, bestd


class Window:
    def __init__(self, stem):
        self.stem = stem
        self.res = json.load(open(stem + '_result.json'))
        s = np.load(stem + '_search.npz', allow_pickle=True)
        z = np.load(stem + '_srcspec.npz', allow_pickle=True)
        self.sigma = s['sigma']
        self.freqs = np.asarray(s['freqs'], dtype=np.float64)
        self.best_src_pub = s['best_src']
        self.ctrl_max_pub = s['ctrl_max']
        Ist = z['I_star']
        Ict = z['I_control_sample']          # (nint, nc, nch0)
        W = z['W']
        self.times = np.asarray(z['times'], dtype=np.float64)
        self.chanw = float(z['chanw'])
        self.t1_ra = float(z['t1_ra'])
        self.t1_dec = float(z['t1_dec'])
        self.star_name = str(z['star_name'])
        nch0 = Ist.shape[1]
        e0 = int(EDGE_FRAC * nch0)
        chan_ok = (W > 0).mean(axis=0) > 0.5
        lo = e0
        while lo < nch0 // 2 and not chan_ok[lo]:
            lo += 1
        hi = nch0 - e0
        while hi > nch0 // 2 and not chan_ok[hi - 1]:
            hi -= 1
        assert hi - lo == self.sigma.shape[1], (lo, hi, self.sigma.shape)
        assert np.allclose(np.asarray(z['freqs'])[lo:hi], self.freqs)
        self.lo, self.hi = lo, hi
        self.I = np.concatenate([Ist[:, None, lo:hi], Ict[:, :, lo:hi]],
                                axis=1).astype(np.float32)
        self.ncontrol = Ict.shape[1]
        step = self.res['drift_step_Hz_s']
        dmax = self.res['drift_max_Hz_s']
        self.drifts = np.arange(-dmax, dmax + step, step)
        assert len(self.drifts) == self.res['n_drift_trials']

    def run(self, inject=None):
        return drift_stat(self.I, self.sigma, self.times, self.chanw,
                          self.freqs, self.drifts, inject=inject)


def bary_kms(t1_ra, t1_dec, times):
    from astropy.time import Time
    from astropy.coordinates import SkyCoord, EarthLocation
    import astropy.units as u
    ALMA = EarthLocation.from_geodetic(lon=-67.7548 * u.deg,
                                       lat=-23.0294 * u.deg, height=5058 * u.m)
    tmid = Time(0.5 * (times.min() + times.max()) / 86400.0,
                format='mjd', scale='utc')
    c = SkyCoord(ra=t1_ra * u.deg, dec=t1_dec * u.deg, frame='icrs')
    return float(c.radial_velocity_correction(kind='barycentric', obstime=tmid,
                                              location=ALMA).to(u.km / u.s).value)


def analyse(stem, vsys, want_profile=True):
    w = Window(stem)
    best, bestd = w.run()
    # ---------------- GATE ----------------
    pub = np.asarray(w.best_src_pub[0], dtype=np.float64)
    star = best[0]
    pk_rel = abs(star.max() - pub.max()) / max(abs(pub.max()), 1e-12)
    pk_rel_json = abs(star.max() - w.res['star_peak_snr']) / max(
        abs(w.res['star_peak_snr']), 1e-12)
    med_rel = float(np.nanmedian(np.abs(star - pub)) /
                    max(np.nanmedian(np.abs(pub)), 1e-12))
    gate = bool(pk_rel < 1e-4 and pk_rel_json < 1e-5 and med_rel < 1e-3)
    out = dict(stem=stem, star_name=w.star_name, gate=gate,
               gate_peak_rel=pk_rel, gate_peak_rel_json=pk_rel_json,
               gate_median_rel=med_rel,
               star_peak_pub=float(w.res['star_peak_snr']),
               star_peak_recon=float(star.max()),
               nch=int(len(w.freqs)), nint=int(len(w.times)),
               chanw_Hz=w.chanw, ncontrol=int(w.ncontrol),
               n_drift=int(len(w.drifts)),
               flo_GHz=float(w.freqs[0] / 1e9), fhi_GHz=float(w.freqs[-1] / 1e9))
    if not gate:
        return out, None
    vc = bary_kms(w.t1_ra, w.t1_dec, w.times)
    out['v_corr_kms'] = vc
    out['v_sys_kms'] = vsys
    # sky frequency a line at rest in the STELLAR frame appears at:
    #   f_sky = f_L * (1 - (v_sys - v_corr)/c)
    fac = 1.0 - (vsys - vc) / C
    fghz = w.freqs / 1e9
    inside = {k: v for k, v in FROZEN.items()
              if fghz[0] < v * fac < fghz[-1] or fghz[-1] < v * fac < fghz[0]}
    out['lines_inside_stellar'] = {k: v * fac for k, v in inside.items()}
    if not inside:
        out['note'] = 'no frozen-mask transition inside window in stellar frame'
        return out, None
    # nearest in-window line per channel, and dv from it (stellar frame)
    names = list(inside)
    fsky = np.array([inside[k] * fac for k in names]) * 1e9
    dv = C * (w.freqs[:, None] - fsky[None, :]) / fsky[None, :]   # (nch, nlines)
    j = np.argmin(np.abs(dv), axis=1)
    dv_near = dv[np.arange(len(w.freqs)), j]
    prof = dict(dv=dv_near.astype(np.float32),
                line=np.array(names)[j],
                star=best[0].astype(np.float32),
                ctrl=best[1:].astype(np.float32),
                freqs=w.freqs)
    out['line_sky_GHz'] = {k: float(inside[k] * fac) for k in names}
    return out, (prof if want_profile else None)


if __name__ == '__main__':
    stem = sys.argv[1]
    vsys = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
    o, p = analyse(stem, vsys)
    print(json.dumps(o, indent=1))
    if p is not None:
        st = p['star']
        ct = p['ctrl']
        print('star   channels >5: %d   max %.4f' % ((st > 5).sum(), st.max()))
        print('ctrl   channels >5: %d of %d   max %.4f'
              % ((ct > 5).sum(), ct.size, ct.max()))
