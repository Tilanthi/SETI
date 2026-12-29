#!/usr/bin/env python3
"""r52-V ORB52 (rules_r52 V52-1..10): ONE physically constrained orbit set per star.
Prior: circular orbit, cos i uniform [0,1], phase at t0 uniform [0,2pi) (both velocity branches), radius log-uniform between the
0.5-d orbit and the widest orbit able to give the drift (20 % margin), stellar mass lognormal 0.10.
Model: v_LOS(t) = K sin(phi0 + w (t - t0)), K = v sin i, receding positive; star frame nu(t) = nu_rest (1 - v_LOS/c);
data frame nu_d(t) = nu(t) (1 - (v_sys - v_bary(t))/c)  [record injector convention, v in km/s].
t0 = mid-time of the kept discovery integrations; anchor nu_d(t0) = record peak (first-integration channel) + D (t0 - t_first).
POSTHOC-V1: first-order identity tolerance = 2K/c (the neglected term is of order v_LOS(t0)/c), not 1e-4.
Keep: |dnu_d/dt(t0) - D| <= step/2 AND max |nu_d - LSQ line| over the kept discovery times < 1 channel.
First 400 survivors are used. Output trans_o_<star>.json with cases {'o': [...]} in the v51_orbit.py format
(f_rest, v (=K), omega, phi0; t_c = t0) + interval_Hz (star frame, record convention) + unit test + survival fractions.
usage: o52_trans.py PLAN_MAIN PLAN_NEAR PEAKS.csv OUTDIR [N=400] [SEED=5220]"""
import csv
import json
import math
import os
import sys

for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[_v] = '1'
import numpy as np

SETI = '<data>/SETI'
sys.path.insert(0, SETI + '/r8')
import r8_window as R8  # noqa: E402

G, MSUN, CMS, CK = 6.674e-11, 1.989e30, 299792458.0, 299792.458
STARS = ['Vega']   # r56-V V56-4: Vega only; record code otherwise unchanged
# approximate stellar radii (solar), literature, rounded up -- only to check the 0.5-d floor lies outside the star
RSTAR = {'Vega': 2.9, '61 Vir': 1.0, 'HD 23484': 0.9, 'HD 14055': 2.6, 'HD 172555': 1.6, 'HD 10647': 1.2, 'HD 161868': 2.4}
RSUN = 6.957e8


def bary_t(ra, dec, times):
    from astropy.time import Time
    from astropy.coordinates import SkyCoord, EarthLocation
    import astropy.units as u
    ALMA = EarthLocation.from_geodetic(lon=-67.7548 * u.deg, lat=-23.0294 * u.deg, height=5058 * u.m)
    t = Time(np.asarray(times) / 86400.0, format='mjd', scale='utc')
    c = SkyCoord(ra=ra * u.deg, dec=dec * u.deg, frame='icrs')
    return np.asarray(c.radial_velocity_correction(kind='barycentric', obstime=t, location=ALMA)
                      .to(u.km / u.s).value, dtype=np.float64)


def main():
    pm, pn, pkc, outd = sys.argv[1:5]
    N = int(sys.argv[5]) if len(sys.argv) > 5 else 400
    seed = int(sys.argv[6]) if len(sys.argv) > 6 else 5220
    plan = json.load(open(pm))['plan'] + json.load(open(pn))['plan']
    os.makedirs(outd, exist_ok=True)
    allsum = {}
    for star in STARS:
        rng = np.random.default_rng(seed + sum(map(ord, star)))
        p = [x for x in csv.DictReader(open(pkc)) if x['star'] == star][0]
        e = [x for x in plan if x['eb'] == p['eb'] and abs(float(x['f_star_GHz']) - float(p['f_star_GHz'])) < 2e-3][0]
        W = R8.Window(e['disc_stem'])
        times = np.asarray(W.times, float)
        if np.asarray(W.sigma).shape[0] != len(times):
            z0 = np.load(e['disc_stem'] + '_srcspec.npz', allow_pickle=True)
            keep = (np.asarray(z0['W']) > 0).any(axis=1)
            assert keep.sum() == np.asarray(W.sigma).shape[0]
            times = times[keep]
        t_first, t0 = float(times[0]), float(0.5 * (times.min() + times.max()))
        dr = np.sort(np.asarray(W.drifts, float))
        step = float(np.median(np.diff(dr)))
        chanw = abs(float(W.chanw))
        D = float(p['drift_Hz_s'])
        M = float(p['M_msun'])
        vs = float(e['v_sys'])
        f0 = float(e['f_star_GHz']) * 1e9              # record star frame (ratio at mid-EB) at the first integration
        vc = float(bary_t(W.t1_ra, W.t1_dec, [t0])[0])
        fd_first = f0 * (1.0 - (vs - vc) / CK)         # data frame at first integration
        fd0 = fd_first + D * (t0 - t_first)            # data frame at t0 (anchor)
        vt = bary_t(W.t1_ra, W.t1_dec, times)
        vt0 = float(bary_t(W.t1_ra, W.t1_dec, [t0])[0])
        h = 30.0
        vtp = float((bary_t(W.t1_ra, W.t1_dec, [t0 + h])[0] - bary_t(W.t1_ra, W.t1_dec, [t0 - h])[0]) / (2 * h))  # km/s/s
        tt = times - t0
        a_min = CMS * max(abs(D) - 0.5 * step, 1.0) / fd0
        surv, ndraw, npass_a = [], 0, 0
        while len(surv) < N:
            B = 200000
            ndraw += B
            Mk = M * np.exp(0.10 * rng.standard_normal(B))
            GM = G * Mk * MSUN
            cosi = rng.uniform(0.0, 1.0, B)
            sini = np.sqrt(1 - cosi ** 2)
            ph = rng.uniform(0.0, 2 * math.pi, B)
            rmin = (GM * (0.5 * 86400.0) ** 2 / (4 * math.pi ** 2)) ** (1.0 / 3.0)
            rmax = 1.2 * np.sqrt(GM / a_min)
            r = np.exp(rng.uniform(np.log(rmin), np.log(rmax)))
            v = np.sqrt(GM / r)
            om = v / r
            K = v * sini
            vlos0 = K * np.sin(ph)
            fac0 = 1.0 - (vs - vt0) / CK
            nur = fd0 / ((1.0 - vlos0 / CMS) * fac0)
            slope = nur * (-(K * om * np.cos(ph)) / CMS * fac0 + (1.0 - vlos0 / CMS) * vtp / CK)
            okA = np.abs(slope - D) <= 0.5 * step
            npass_a += int(okA.sum())
            for k in np.flatnonzero(okA):
                vl = K[k] * np.sin(ph[k] + om[k] * tt)
                nd = nur[k] * (1.0 - vl / CMS) * (1.0 - (vs - vt) / CK)
                cf = np.polyfit(tt, nd, 1)
                dev = float(np.max(np.abs(nd - np.polyval(cf, tt))))
                if dev < chanw:
                    surv.append(dict(M=float(Mk[k]), cosi=float(cosi[k]), r=float(r[k]), v=float(K[k]), v_orb=float(v[k]),
                                     omega=float(om[k]), P_days=float(2 * math.pi / om[k] / 86400.0), phi0=float(ph[k]),
                                     f_rest=float(nur[k]), slope_t0=float(slope[k]), curv_dev_ch=dev / chanw,
                                     branch='receding' if vlos0[k] > 0 else 'approaching',
                                     rmin=float(rmin[k]), rmax=float(rmax[k])))
            if ndraw > 2e8:
                break
        nsurv_total = len(surv)
        surv = surv[:N]
        # unit test on 10 survivors
        ut = []
        for s in surv[:10]:
            def nd_(t):
                vl = s['v'] * np.sin(s['phi0'] + s['omega'] * (np.asarray(t) - t0))
                vtt = bary_t(W.t1_ra, W.t1_dec, np.atleast_1d(t))
                return s['f_rest'] * (1.0 - vl / CMS) * (1.0 - (vs - vtt) / CK)
            off0 = float(nd_([t0])[0] - fd0)
            num_slope = float((nd_([t0 + h])[0] - nd_([t0 - h])[0]) / (2 * h))
            # first-order identity in the star frame at a later epoch (+100 d)
            t1 = t0 + 100 * 86400.0
            nu_s = lambda t: s['f_rest'] * (1.0 - s['v'] * math.sin(s['phi0'] + s['omega'] * (t - t0)) / CMS)
            dnu = nu_s(t1) - nu_s(t0)
            approx = -nu_s(t0) * (s['v'] * math.sin(s['phi0'] + s['omega'] * (t1 - t0)) - s['v'] * math.sin(s['phi0'])) / CMS
            ut.append(dict(offset_t0_Hz=off0, slope_num=num_slope, slope_model=s['slope_t0'], D=D,
                           slope_rel=abs(num_slope - s['slope_t0']) / abs(D), in_step=abs(num_slope - D) <= 0.5 * step,
                           first_order_rel=abs(dnu - approx) / max(abs(dnu), 1.0), first_order_tol=2 * s['v'] / CMS))
        ut_pass = all(abs(u['offset_t0_Hz']) < 1.0 and u['slope_rel'] < 1e-3 and u['in_step'] and u['first_order_rel'] < u['first_order_tol']
                      for u in ut)
        lo = min(s['f_rest'] * (1 - s['v'] / CMS) for s in surv)
        hi = max(s['f_rest'] * (1 + s['v'] / CMS) for s in surv)
        # record star-frame convention for the interval: data frame x ratio(vc) ~ nu_rest x (1 - (vs - vt)/c)/(1 - (vs - vc)/c) ~ nu_rest
        rstar_ok = all(s['rmin'] > RSTAR[star] * RSUN for s in surv)
        Ps = np.array([s['P_days'] for s in surv])
        out = dict(star=star, disc_eb=p['eb'], disc_stem=e['disc_stem'], f0_Hz=f0, fd0_Hz=fd0, drift_obs=D, M_msun=M,
                   drift_step=step, chanw_Hz=chanw, t_first=t_first, t_c=t0, t0_minus_tfirst_s=t0 - t_first,
                   dur_s=float(times.max() - times.min()), vtp_kms2=vtp, N=N, seed=seed,
                   n_drawn=ndraw, frac_drift_ok=npass_a / ndraw, frac_kept=nsurv_total / ndraw,
                   straight_given_drift=nsurv_total / max(npass_a, 1), n_survivors_found=nsurv_total,
                   interval_Hz=[lo, hi], interval_halfwidth_MHz=0.5 * (hi - lo) / 1e6,
                   interval_centre_offset_MHz=(0.5 * (lo + hi) - f0) / 1e6,
                   P_days_q=[float(np.percentile(Ps, q)) for q in (0, 2.5, 50, 97.5, 100)],
                   cosi_median=float(np.median([s['cosi'] for s in surv])),
                   frac_receding=float(np.mean([s['branch'] == 'receding' for s in surv])),
                   rmin_outside_star=rstar_ok, unit_test=ut, unit_test_pass=ut_pass, cases={'o': surv})
        fn = os.path.join(outd, 'trans_o_%s.json' % star.replace(' ', ''))
        json.dump(out, open(fn, 'w'))
        allsum[star] = {k: out[k] for k in out if k not in ('cases', 'unit_test')}
        print(star, 'step %.1f chan %.0f Hz dur %.0f s' % (step, chanw, out['dur_s']),
              'drawn %d drift-ok %.4f kept %.5f straight|drift %.3f' % (ndraw, out['frac_drift_ok'], out['frac_kept'],
                                                                         out['straight_given_drift']),
              'interval +-%.0f MHz (centre %+.1f)' % (out['interval_halfwidth_MHz'], out['interval_centre_offset_MHz']),
              'P %.2f..%.2f d' % (Ps.min(), Ps.max()), 'UT', ut_pass, 'rmin>R*', rstar_ok, flush=True)
    json.dump(allsum, open(os.path.join(outd, 'trans_o_summary.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
