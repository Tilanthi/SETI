#!/usr/bin/env python3
"""P2 r42 WP-A2: inject drifting carriers into the CALIBRATED VISIBILITIES of one search MS (one spectral window).

Derived from the deposit's sign-corrected injector code/pipeline_signfix/injection/inject_vis_v401.py (FREEZE §4):
the same Fourier sign (V += S exp(+2 pi i nu (u l + v m)/c), the CASA convention the corrected extractor inverts),
the same tone layout (edge = max(4, min(96, n_chan/8)), separation = max(4, min(64, n_chan/16)) channels, slots
shuffled), a random sub-channel phase U(-1/2, 1/2) and drift U(-nu_dot_max, +nu_dot_max) per tone, one amplitude
per pass. Three extensions the freeze requires, nothing else changed:
  (1) mosaic / off-axis: the star is placed in EVERY pointing at its own (l, m) -- computed with the extractor's own
      star_lm_apparent() per field and integration (apparent topocentric position, Gaia DR3 astrometry) -- with
      amplitude S x that pointing's primary-beam response (Gaussian, FWHM 1.13 lambda/D: the response the limits use);
  (2) channel response with online averaging N: the spectrum-domain campaign's profile (r2_inj.profile 'own':
      sum over the N averaged Hann channels), so both domains deposit the same carrier;
  (3) rows processed in blocks (large 12 m MSs); only the parallel-hand correlations (XX, YY / RR, LL) receive the
      carrier (an unpolarised source).
usage: inject_vis_p2.py MS OUT.json  (env INJ_STAR=<json: ra dec pmra pmdec plx rv>, INJ_AMP_JY (sky flux),
       INJ_SEED, INJ_N (online averaging), INJ_DRIFT_MAX (Hz/s), INJ_DISH (m))
"""
import json, math, os, sys
import numpy as np
from casatools import table
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from star_lm_apparent import star_lm_apparent

C = 299792458.0
SEP_CHAN, EDGE_CHAN = 64, 96
NLAG = 1024
_tau = np.arange(NLAG) - NLAG / 2.0
_W = 0.5 * (1.0 + np.cos(2.0 * math.pi * _tau / NLAG))
_xg = np.linspace(-12, 12, 24001)
_Gtab = np.array([(np.sum(_W * np.exp(2j * math.pi * x * _tau / NLAG)) / NLAG).real for x in _xg])


def G(x):
    return np.interp(x, _xg, _Gtab, left=0.0, right=0.0)


assert abs(G(0.0) - 0.5) < 1e-4 and abs(G(1.0) - 0.25) < 1e-4 and abs(G(2.0)) < 1e-4 and abs(G(0.5) - 0.4244) < 1e-3


def profile(x, N):
    """r2_inj.profile('own'): channels base+k, k=-7..7, base = nearest channel"""
    base = np.floor(x + 0.5).astype(int)
    frac = x - base
    ks = np.arange(-7, 8)
    w = np.zeros((ks.size, x.size))
    for a, k in enumerate(ks):
        xx = k - frac
        w[a] = sum(G(N * xx - i + (N - 1) / 2.0) for i in range(N))
    return ks, base, w


def main():
    ms, out = sys.argv[1], sys.argv[2]
    star = json.loads(os.environ['INJ_STAR'])
    S = float(os.environ['INJ_AMP_JY'])
    seed = int(os.environ['INJ_SEED'])
    N = int(os.environ.get('INJ_N', '1'))
    dmax = float(os.environ['INJ_DRIFT_MAX'])
    dish = float(os.environ.get('INJ_DISH', '12'))
    rng = np.random.default_rng(seed)
    tb = table()
    tb.open(ms + '/SPECTRAL_WINDOW'); freqs = np.array(tb.getcell('CHAN_FREQ', 0), float); tb.close()
    tb.open(ms + '/POLARIZATION'); ct = list(tb.getcell('CORR_TYPE', 0)); tb.close()
    par = [i for i, c in enumerate(ct) if c in (5, 8, 9, 12)]          # RR LL XX YY
    tb.open(ms + '/FIELD'); pdir = tb.getcol('PHASE_DIR')[:, 0, :]; tb.close()
    nch = freqs.size; df = float(freqs[1] - freqs[0]); fmid = float(freqs.mean())
    lam = C / fmid
    fwhm = 1.13 * lam / dish                                          # rad
    st = dict(ra_deg=star['ra'], dec_deg=star['dec'], pmra=star['pmra'], pmdec=star['pmdec'], parallax=star['plx'],
              parallax_err=1e-3, epoch=2016.0, rv_kms=star.get('rv', 0.0))
    tb.open(ms, nomodify=False)
    nrow = tb.nrows()
    times = tb.getcol('TIME'); fld = tb.getcol('FIELD_ID')
    tmin = float(times.min())
    # star (l, m) and primary-beam response per (field, integration)
    LM = {}
    for f in np.unique(fld):
        for t in np.unique(times[fld == f]):
            l, m, _ = star_lm_apparent(pdir[0, f], pdir[1, f], float(t), st)
            LM[(int(f), float(t))] = (l, m, math.exp(-4 * math.log(2) * (l * l + m * m) / fwhm ** 2))
    edge = max(4, min(EDGE_CHAN, nch // 8)); sep = max(4, min(SEP_CHAN, nch // 16))
    slots = list(range(edge, nch - edge, sep)); rng.shuffle(slots); slots = sorted(slots)
    tones = []
    for c0 in slots:
        sub = float(rng.uniform(-0.5, 0.5)); drift = float(rng.uniform(-dmax, dmax))
        tones.append(dict(chan=int(c0), subchan=sub, drift_Hz_s=drift, freq0_Hz=float(freqs[c0] + sub * df), amp_Jy=S))
    step = max(1, int(4e8 // (nch * max(1, len(ct)) * 8)))
    for r0 in range(0, nrow, step):
        n = min(step, nrow - r0)
        D = tb.getcol('DATA', r0, n)
        uvw = tb.getcol('UVW', r0, n)
        tt = times[r0:r0 + n]; ff = fld[r0:r0 + n]
        lm = np.array([LM[(int(a), float(b))] for a, b in zip(ff, tt)])
        dt = tt - tmin
        for t in tones:
            nu = t['freq0_Hz'] + t['drift_Hz_s'] * dt
            x = (nu - freqs[0]) / df
            ks, base, w = profile(x, N)
            ph = (S * lm[:, 2]) * np.exp(+2j * math.pi * nu / C * (uvw[0] * lm[:, 0] + uvw[1] * lm[:, 1]))  # SIGN FIX convention
            for a, k in enumerate(ks):
                ci = base + k
                ok = (ci >= 0) & (ci < nch) & (np.abs(w[a]) > 1e-5)
                if not ok.any():
                    continue
                j = np.nonzero(ok)[0]
                v = (w[a][ok] * ph[ok]).astype(D.dtype)
                for p in par:
                    np.add.at(D[p], (ci[ok], j), v)
        tb.putcol('DATA', D, r0, n)
    tb.flush(); tb.close()
    json.dump(dict(ms=ms, seed=seed, amp_Jy=S, N=N, drift_max=dmax, dish_m=dish, pb_fwhm_arcsec=fwhm * 206264.806,
                   n_chan=nch, df_Hz=df, t_min=tmin, edge=edge, sep=sep, par_corr=par, tones=tones,
                   pb_resp_fields={str(f): float(np.mean([v[2] for k, v in LM.items() if k[0] == f])) for f in np.unique(fld)},
                   lm_fields_arcsec={str(f): [float(np.mean([v[0] for k, v in LM.items() if k[0] == f]) * 206264.806),
                                              float(np.mean([v[1] for k, v in LM.items() if k[0] == f]) * 206264.806)]
                                     for f in np.unique(fld)}),
              open(out, 'w'), indent=1)
    print('injected %d tones, S=%.4g Jy' % (len(tones), S))


if __name__ == '__main__':
    main()
