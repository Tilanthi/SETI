#!/usr/bin/env python3
"""r55-V V55-1/2 frame check (no new simulation): read the record accepted orbits (r52 o52_trans.py output, used unchanged by
r53 o53_orbit.py for Table 4 'Repeats') and, for each star,
  (1) recompute numerically the data-frame (topocentric) slope at t0 of every stored orbit WITH the observatory term
      (record convention nu_d = nu_star (1 - (v_sys - v_bary(t))/c)) and check |slope - D| <= step/2;
  (2) the same WITHOUT the observatory term (v_bary held at its t0 value) -> how many accepted orbits would fall outside;
  (3) the observatory slope term f vdot_obs / c (Hz/s) vs D and step/2.
usage: v55_framecheck.py TRANSDIR OUT.json"""
import glob
import json
import os
import sys

for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[_v] = '1'
import numpy as np

CMS, CK = 299792458.0, 299792.458
STARS = ['61 Vir', 'HD 23484', 'HD 14055', 'HD 172555', 'HD 10647']   # Table 4 (HD 161868 dropped in v4.54)


def bary_t(ra, dec, times):
    from astropy.time import Time
    from astropy.coordinates import SkyCoord, EarthLocation
    import astropy.units as u
    ALMA = EarthLocation.from_geodetic(lon=-67.7548 * u.deg, lat=-23.0294 * u.deg, height=5058 * u.m)
    t = Time(np.asarray(times) / 86400.0, format='mjd', scale='utc')
    c = SkyCoord(ra=ra * u.deg, dec=dec * u.deg, frame='icrs')
    return np.asarray(c.radial_velocity_correction(kind='barycentric', obstime=t, location=ALMA).to(u.km / u.s).value)


def main():
    transd, outp = sys.argv[1:3]
    res = {}
    for star in STARS:
        TR = json.load(open(os.path.join(transd, 'trans_o_%s.json' % star.replace(' ', ''))))
        z = np.load(TR['disc_stem'] + '_srcspec.npz', allow_pickle=True)
        ra, dec = float(z['t1_ra']), float(z['t1_dec'])
        t0, D, step = TR['t_c'], TR['drift_obs'], TR['drift_step']
        plan_vs = None
        h = 30.0
        vb = bary_t(ra, dec, [t0 - h, t0, t0 + h])
        surv = TR['cases']['o']
        # v_sys: recover from fd0/f0 relation used by o52_trans.py: fd_first = f0 (1 - (vs - vc)/c), vc = vb(t0)
        vs_minus_vc = (1.0 - (TR['fd0_Hz'] - D * TR['t0_minus_tfirst_s']) / TR['f0_Hz']) * CK
        vs = vs_minus_vc + vb[1]
        with_obs, without_obs = [], []
        for s in surv[:400]:
            def nd(t, vbt):
                vl = s['v'] * np.sin(s['phi0'] + s['omega'] * (t - t0))
                return s['f_rest'] * (1.0 - vl / CMS) * (1.0 - (vs - vbt) / CK)
            sl_w = (nd(t0 + h, vb[2]) - nd(t0 - h, vb[0])) / (2 * h)
            sl_wo = (nd(t0 + h, vb[1]) - nd(t0 - h, vb[1])) / (2 * h)
            with_obs.append(sl_w)
            without_obs.append(sl_wo)
        w, wo = np.array(with_obs), np.array(without_obs)
        obs_term = TR['fd0_Hz'] * (vb[2] - vb[0]) / (2 * h) / CK
        res[star] = dict(n_orbits=len(surv[:400]), D=D, step=step, half_step=0.5 * step, tol_rel=0.5 * step / abs(D),
                         obs_term_Hz_s=float(obs_term), obs_term_rel=float(obs_term / D), obs_term_over_halfstep=float(obs_term / (0.5 * step)),
                         vtp_record=TR['vtp_kms2'], obs_term_record=TR['vtp_kms2'] * TR['fd0_Hz'] / CK,
                         n_inside_with=int((np.abs(w - D) <= 0.5 * step + 1e-6).sum()),
                         n_inside_without=int((np.abs(wo - D) <= 0.5 * step + 1e-6).sum()),
                         max_abs_dev_with=float(np.max(np.abs(w - D))), v_sys_implied=float(vs))
        print(star, json.dumps(res[star]), flush=True)
    json.dump(res, open(outp, 'w'), indent=1)


if __name__ == '__main__':
    main()
