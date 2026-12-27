#!/usr/bin/env python3
"""r51-L L51-2b: input for l51_strong_hyd.py for the two 7 m windows (HD 45184 X259f, HD 377 X812d) with the as-run
E1 blank-sky offsets (pb from 12 m, annulus 0.14-0.78 pb, seed 20260825), dish 7.0 for the beam."""
import json, gzip, math, numpy as np
T = '<data>/SETI/targets/'
C = 299792458.0
W = []
for sysn, eb, d, bmax in (('HD 45184', 'A002_X126d12f_X259f', 'HD_45184_B6_EB_X259f', 48.87265628562722),
                          ('HD 377', 'A002_X1268362_X812d', 'HD377_B6_EB_X812d', 43.525305299456754)):
    st = T + d + '/products/' + eb + '_spw3'
    j = json.load(open(st + '_result.json')); z = np.load(st + '_search.npz', allow_pickle=True)
    zs = np.load(st + '_srcspec.npz', allow_pickle=True)
    pb = float(zs['pb_arcsec'])
    rng = np.random.default_rng(20260825)
    rr = np.sqrt(rng.uniform((0.14 * pb) ** 2, (0.78 * pb) ** 2, 512)); th = rng.uniform(0, 2 * np.pi, 512)
    nu = 0.5 * (j['freq_lo_GHz'] + j['freq_hi_GHz'])
    tt = np.asarray(zs['times']); nint = int(j['n_int'])
    W.append(dict(file=eb + '_spw3.e1', eb=eb, star=sysn, nu=nu, dish=7.0, syn=math.degrees(1.22 * C / (nu * 1e9) / bmax) * 3600,
                  dl=list(rr * np.cos(th)), dm=list(rr * np.sin(th)), kind='limit-7m-prefix', system=sysn, nint=nint,
                  seconds=float(j['time_span_s']), chanw=float(j['chanwidth_Hz']), drift_max=float(j['drift_max_Hz_s']),
                  n_drift=int(j['n_drift_trials']), drift_step=float(j['drift_step_Hz_s']),
                  noise_max=[float(x) for x in np.asarray(z['ctrl_max'])]))
json.dump(W, gzip.open('strong51_in.json.gz', 'wt'))
print([(w['system'], w['nint'], w['seconds'], round(w['syn'], 2)) for w in W])
