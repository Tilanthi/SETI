#!/usr/bin/env python3
r"""r37-A1: validate the stationary repeat reader with injected STATIONARY tones.

For one crossing (cid) of a stationary-reader output (r37_recur_stat.py), take
the repeat blocks the reader combined (one window per block), and inject into
each block's STORED dynamic spectrum, at the STAR position and before the
baseline, a tone fixed in the star's frame:

   f_true(t) = (f_stel + (k + phi) * dnu) * (1 - (v_sys - v_corr(t))/c)

for every integration t (v_corr per integration, barycentric + rotation at the
ALMA site), laid down with the correlator response `resp()` imported
unmodified from `bin/inject_vis_v401.py` (the injector of the S5.1 campaign and
of r19).  k is a random clean cell offset (independent noise per realisation,
the r19 'cell' mode), phi a random sub-channel phase, dnu the channel width.
Several tones (>= 2 baseline blocks apart) are laid into one pass.

Each realisation is then read, in every block, by
  * the STATIONARY reader (r37): nearest channel to the predicted stationary
    track of f_stel + k*dnu at each integration, inverse-variance stack;
  * the FROZEN reader (v4.36): start at the predicted channel (scalar mid-time
    v_corr) at the first integration and walk at the discovery drift.
and the per-block (amp, sigma) are written; the combination over separated
blocks and the comparison with Phi(A/sigmabar - 5) is done downstream.

The tone flux is F = A / g, where g is the phase-averaged noiseless gain of
the stationary reading on that crossing's blocks (so the mean stationary
reading is A).  The injection is into the stored dynamic spectra: the
calibrated visibilities were not kept, so the imaging/extraction step is not
re-run.  Usage:  r37_inject_stat.py <stat.json> <cid> <npass> <out.json> [seed]
"""
import importlib.util
import json
import math
import os
import sys
import time

for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
           'NUMEXPR_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'):
    os.environ[_v] = '1'
import numpy as np

SETI = '/data/work/astra-pa/SETI'
sys.path.insert(0, SETI + '/r8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r8_window import Window, spectral_baseline, bary_kms, MEDWIN  # noqa
_sp = importlib.util.spec_from_file_location('inj401', SETI + '/bin/inject_vis_v401.py')
_inj = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(_inj)
RESP, KHALF = _inj.resp, _inj.KHALF
assert abs(float(RESP(np.array([0.0]))[0]) - 0.5000) < 1e-4
assert abs(float(RESP(np.array([0.5]))[0]) - 0.4244) < 1e-3

C = 299792.458
SPACING = 140          # channels between simultaneous tones (> 2 baseline blocks of 65)
GUARD = 12             # channels kept clear of the real crossing's cell
XGRID = (2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0)   # A / sigmabar levels


def resolve(stem):
    import r37_recur_stat as R  # noqa  (path rules only)
    return R.resolve(stem)


def bary_t(ra, dec, times):
    from astropy.time import Time
    from astropy.coordinates import SkyCoord, EarthLocation
    import astropy.units as u
    ALMA = EarthLocation.from_geodetic(lon=-67.7548 * u.deg, lat=-23.0294 * u.deg, height=5058 * u.m)
    t = Time(np.asarray(times) / 86400.0, format='mjd', scale='utc')
    c = SkyCoord(ra=ra * u.deg, dec=dec * u.deg, frame='icrs')
    return np.asarray(c.radial_velocity_correction(kind='barycentric', obstime=t,
                                                   location=ALMA).to(u.km / u.s).value)


def deposit_track(nch, freqs, nu_t, amp):
    """Tone with an ARBITRARY per-integration frequency nu_t, laid down with
    the injector's response, as inject_vis_v401.main() / r19 deposit() do."""
    df = float(freqs[1] - freqs[0])
    fidx = (nu_t - float(freqs[0])) / df
    base = np.floor(fidx).astype(np.int64)
    frac = fidx - base
    out = np.zeros((len(nu_t), nch), dtype=np.float32)
    for k in range(-KHALF, KHALF + 1):
        w = RESP(k - frac)
        ci = base + k
        ok = (ci >= 0) & (ci < nch) & (np.abs(w) > 1e-4)
        if ok.any():
            np.add.at(out, (np.nonzero(ok)[0], ci[ok]), (amp * w[ok]).astype(np.float32))
    return out


class Blk:
    def __init__(self, stem, vs, f_stel, disc):
        self.w = w = Window(resolve(stem))
        self.raw = np.nan_to_num(np.asarray(w.I[:, 0, :], dtype=np.float32))
        iv = 1.0 / np.asarray(w.sigma, dtype=np.float64) ** 2
        iv[~np.isfinite(iv)] = 0.0
        self.iv = iv
        self.nch = self.raw.shape[1]
        self.df = float(w.freqs[1] - w.freqs[0])
        self.sign = 1.0 if self.df > 0 else -1.0
        self.dt = w.times - w.times[0]
        z = np.load(resolve(stem) + '_srcspec.npz', allow_pickle=True)
        ra, dec = float(z['t1_ra']), float(z['t1_dec'])
        self.v_t = bary_t(ra, dec, w.times)
        self.v_mid = bary_kms(ra, dec, w.times)
        self.vs = vs
        self.f_stel = f_stel
        self.disc = disc

    def stat_chans(self, fst):
        f_t = fst * (1.0 - (self.vs - self.v_t) / C)
        return f_t, np.rint((f_t - self.w.freqs[0]) / self.df).astype(np.int64)

    def frozen_chans(self, fst_frozen):
        f_here = fst_frozen * (1.0 - (self.vs - self.v_mid) / C)
        ch = int(np.argmin(np.abs(self.w.freqs - f_here)))
        dr = self.disc['drift_Hz_s'] * (f_here / (self.disc['f_ev']))
        sh = np.rint(self.sign * dr * self.dt / self.w.chanw).astype(np.int64)
        return ch + sh

    def read(self, I, chans):
        t = np.arange(I.shape[0])
        ok = (chans >= 0) & (chans < self.nch)
        if not ok.any():
            return None
        x = I[t[ok], chans[ok]].astype(np.float64)
        v = self.iv[t[ok], chans[ok]]
        den = v.sum()
        if den <= 0:
            return None
        return float((x * v).sum() / den), float(1.0 / math.sqrt(den))


def main():
    statp, cid, npass, outp = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
    seed = int(sys.argv[5]) if len(sys.argv) > 5 else 37
    rng = np.random.default_rng(seed + sum(map(ord, cid)))
    t0 = time.time()
    S = json.load(open(statp))
    c = S['crossings'][cid]
    d = c['discovery']
    rows = {(r['cid'], r['eb']): r for r in S['rows'] if r['cid'] == cid and r.get('status') == 'ok'}
    disc = dict(drift_Hz_s=d['drift_Hz_s'], f_ev=c['freq_GHz'] * 1e9)
    vs = d['v_sys']
    blks = []
    for eb in c['blocks_eb']:
        r = rows[(cid, eb)]
        blks.append((eb, Blk(r['stem'], vs, d['f_stel_first_Hz'], disc), r))
    # reference channel width (stellar frame step) = finest among blocks
    dnu = min(abs(b.df) for _, b, _ in blks)
    # allowed offsets k: the whole stationary track inside every block with a
    # margin, and clear of the real crossing's cell
    kmin, kmax = -10 ** 9, 10 ** 9
    for eb, b, r in blks:
        f_t, j = b.stat_chans(d['f_stel_first_Hz'])
        jlo, jhi = j.min(), j.max()
        # offset of k channels in frequency moves the channel index by k*dnu/df
        s = dnu / b.df
        lo_k = (KHALF + 2 - jlo) / s if s > 0 else (b.nch - KHALF - 3 - jhi) / s
        hi_k = (b.nch - KHALF - 3 - jhi) / s if s > 0 else (KHALF + 2 - jlo) / s
        kmin, kmax = max(kmin, math.ceil(lo_k)), min(kmax, math.floor(hi_k))
    # noiseless gain of the stationary reader, phase-averaged, per block
    phis = np.linspace(-0.5, 0.5, 21)[:-1] + 0.025
    gains = []
    for eb, b, r in blks:
        g = []
        for ph in phis:
            fst = d['f_stel_first_Hz'] + ph * dnu
            f_t, j = b.stat_chans(d['f_stel_first_Hz'])
            dep = deposit_track(b.nch, b.w.freqs, fst * (1.0 - (vs - b.v_t) / C), 1.0)
            g.append(b.read(dep, j)[0])
        gains.append(float(np.mean(g)))
    sig = np.array([r['sig_mJy'] for _, _, r in blks]) * 1e-3
    wts = 1.0 / sig ** 2
    gbar = float((np.array(gains) * wts).sum() / wts.sum())
    sbar = float(1.0 / math.sqrt(wts.sum()))
    S_amp = d['amp_mJy'] * 1e-3
    levels = [('x%.0f' % x, x * sbar) for x in XGRID] + [('S', S_amp), ('S5T', S_amp * 5.0 / d['T_matched'])]
    real = []
    nk = kmax - kmin + 1
    print('%s: %d blocks, k in [%d,%d], gbar %.3f, sbar %.3f mJy, S %.2f mJy'
          % (cid, len(blks), kmin, kmax, gbar, sbar * 1e3, S_amp * 1e3), flush=True)
    if nk < 3 * GUARD:
        json.dump(dict(cid=cid, error='window too small', kmin=kmin, kmax=kmax), open(outp, 'w'))
        return
    fst_frozen = d['f_stel_frozen_Hz']
    for ip in range(npass):
        # choose tone offsets for this pass: random start, SPACING apart, skip guard
        nt = max(1, nk // SPACING)
        start = kmin + int(rng.integers(0, SPACING))
        ks = [k for k in range(start, kmax + 1, SPACING) if abs(k) > GUARD][:nt]
        if not ks:
            continue
        phs = rng.uniform(-0.5, 0.5, len(ks))
        lv = [levels[int(rng.integers(0, len(levels)))] for _ in ks]
        rec = [dict(k=int(k), phi=float(ph), level=l[0], A_Jy=float(l[1]), blocks=[])
               for k, ph, l in zip(ks, phs, lv)]
        for eb, b, r in blks:
            inj = np.zeros_like(b.raw)
            for q in rec:
                fst = d['f_stel_first_Hz'] + (q['k'] + q['phi']) * dnu
                inj += deposit_track(b.nch, b.w.freqs, fst * (1.0 - (vs - b.v_t) / C), q['A_Jy'] / gbar)
            if not hasattr(b, 'Inull'):
                b.Inull = b.raw - spectral_baseline(b.raw, MEDWIN)
            I0 = b.raw + inj
            for variant, I in (('inj', I0 - spectral_baseline(I0, MEDWIN)), ('null', b.Inull)):
                for q in rec:
                    fst_k = d['f_stel_first_Hz'] + q['k'] * dnu
                    _, js = b.stat_chans(fst_k)
                    jf = b.frozen_chans(fst_frozen + q['k'] * dnu)
                    a1 = b.read(I, js)
                    a0 = b.read(I, jf)
                    q['blocks'].append(dict(eb=eb, variant=variant,
                                            stat=a1, frozen=a0))
        real.extend(rec)
    json.dump(dict(cid=cid, gbar=gbar, gains=gains, sbar_all_Jy=sbar, S_Jy=S_amp,
                   T_star=d['T_matched'], dnu_Hz=dnu, kmin=kmin, kmax=kmax,
                   blocks=[eb for eb, _, _ in blks], levels=dict(levels),
                   runtime_s=time.time() - t0, realisations=real), open(outp, 'w'))
    print('%s: %d realisations, %.0f s' % (cid, len(real), time.time() - t0), flush=True)


if __name__ == '__main__':
    main()
