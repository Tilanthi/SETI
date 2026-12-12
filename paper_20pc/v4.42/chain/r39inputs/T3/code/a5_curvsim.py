#!/usr/bin/env python3
"""T3 / A5: recovery of a carrier on a short-period planet (curved frequency track) vs the same carrier on the
straight track the search assumes, in the dynamic spectrum of the real window (r37 A2 framework, a2_dynsim.py).

    python3 a5_curvsim.py STEM N_PER_RUNG SEED OUTJSON PLANET_P_DAYS V_ORB_KMS [N_chan_avg]

Per draw (paired arms identical except the track): control position p, start channel c0, sub-channel
phase u, orbital phase phi0 ~ U(0, 2pi), sin i = 1 (worst case).  Curved arm: the carrier's frequency
follows nu(t) = nu0 (1 - v sin(n t + phi0)/c) over the block's own integration times.  Straight arm: the
least-squares straight line through the curved track (same mean frequency and mean drift), i.e. what a
constant-drift transmitter with the same average behaviour would do.  Draws whose straight-line drift
exceeds the window's searched ceiling are recorded but flagged (an acceleration limit, not a curvature
effect).  Recovery = campaign rule (max T over c0 +- 4 channels and every trial drift >= 5).
Amplitude rungs f x P_trig as in a2_dynsim (P_trig = the window's bare 5 sigma single-channel stack).
"""
import json, math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import a2_dynsim as A2

C = 2.99792458e8


def main():
    stem, nper, seed, outj = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    Pd, vkms = float(sys.argv[5]), float(sys.argv[6])
    N = int(sys.argv[7]) if len(sys.argv) > 7 else 1
    t0 = time.time()
    D = A2.prepare(stem)
    # the TRAPPIST-1 windows were searched to the wider ceiling (4.0 m s^-2); rebuild the grid from the product
    dm = float(D['res'].get('drift_max_Hz_s') or D['dmax'])
    if abs(dm - D['dmax']) > 1e-6 * dm:
        D['dmax'] = dm
        D['drifts'] = np.arange(-dm, dm + D['step'], D['step'])
        D['shifts'] = np.rint(D['sgn'] * np.outer(D['drifts'], D['dt']) / D['chanw']).astype(np.int64)
    D['chk']['n_drift'] = len(D['drifts'])
    assert D['chk']['n_drift'] == D['chk']['n_drift_json'], D['chk']
    zs = np.load(stem + '_srcspec.npz', allow_pickle=True)
    nu0 = float(np.median(zs['freqs']))
    rng = np.random.default_rng(seed)
    nch = D['nch']
    n = 2 * math.pi / (Pd * 86400.0)
    v = vkms * 1e3
    t = D['dt']
    trials = []
    for f in A2.AMPS[:9]:                         # 0.75 .. 3.5 x P_trig
        for i in range(nper):
            p = int(rng.integers(0, D['Ic'].shape[1]))
            c0 = int(rng.integers(12, nch - 12))
            u = float(rng.uniform(-0.5, 0.5))
            phi = float(rng.uniform(0, 2 * math.pi))
            dnu = -nu0 * v * (np.sin(n * t + phi) - math.sin(phi)) / C        # Hz, zero at t = 0
            A = np.vstack([np.ones_like(t), t]).T
            coef, *_ = np.linalg.lstsq(A, dnu, rcond=None)
            line = A @ coef
            resid_ch = float(np.max(np.abs(dnu - line))) / D['chanw']
            slope = float(coef[1])
            rec = dict(f=f, p=p, c0=c0, u=u, phi=phi, slope=slope, in_range=abs(slope) <= D['dmax'],
                       resid_ch=resid_ch)
            c_lo, c_hi = max(0, c0 - A2.TOL), min(nch - 1, c0 + A2.TOL)
            for arm, track in (('line', line), ('curve', dnu)):
                x = c0 + u + D['sgn'] * track / D['chanw']
                ks, base, w = A2.profile('own', x, N)
                ci = base[None, :] + ks[:, None]
                T = A2.search_region(D, p, c_lo, c_hi, (ci, f * D['ptrig'] * w))
                rec[arm + '_T0'] = round(float(T.max()), 4)
            trials.append(rec)
    out = dict(stem=stem, nu0=nu0, P_d=Pd, v_kms=vkms, span=D['span'], dmax=D['dmax'], chanw=D['chanw'],
               ptrig=D['ptrig'], N=N, chk=D['chk'], trials=trials, runtime_s=round(time.time() - t0, 1))
    json.dump(out, open(outj, 'w'))
    print(stem, 'done', out['runtime_s'], flush=True)


if __name__ == '__main__':
    main()
