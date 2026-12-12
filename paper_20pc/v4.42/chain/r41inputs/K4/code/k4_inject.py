#!/usr/bin/env python3
"""r41-K4 full-path test, step 1: write drifting narrowband carriers into the calibrated visibilities of a copy of a
real 7 m search MS (star-free field NGC 924, A002_Xf4073d_X2e99 spw0, 4096 x 488 kHz) at a KNOWN off-centre
position P.  The geometry is CASA's own: ft() of a 1 Jy flat-spectrum point at P fills MODEL_DATA (per row and
channel), and each carrier is DATA += a_k G(chan - x_k(t)) MODEL_DATA, with G the correlator's Hann channel response
(same tabulation as the deposited injector, inject_vis_v401.py) and x_k(t) the carrier's channel position, drifting
linearly in time from the first integration.  Nothing of the survey's extractor is used here.
    k4_inject.py MS RA_DEG DEC_DEG S_MIN_JY OUT.json
"""
import json, math, sys
import numpy as np
from casatools import table, componentlist
from casatasks import ft

MS, RA, DEC, SMIN, OUT = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
NL = 1024
_tau = np.arange(NL) - NL / 2.0
_W = 0.5 * (1.0 + np.cos(2.0 * math.pi * _tau / NL))


def G(x):
    x = np.atleast_1d(np.asarray(x, float))
    return np.array([(np.sum(_W * np.exp(2j * math.pi * v * _tau / NL)) / NL).real for v in x])


GX = np.linspace(-8, 8, 3201); GY = G(GX)
assert abs(G(0)[0] - 0.5) < 1e-4 and abs(G(1)[0] - 0.25) < 1e-4 and abs(G(0.5)[0] - 0.4244) < 1e-3
cl = componentlist()
clf = OUT.replace('.json', '.cl')
import shutil, os
shutil.rmtree(clf, ignore_errors=True)
cl.addcomponent(dir='J2000 %.10fdeg %.10fdeg' % (RA, DEC), flux=1.0, fluxunit='Jy', freq='227.1GHz', shape='point',
                spectrumtype='constant')
cl.rename(clf); cl.close()
ft(vis=MS, complist=clf, usescratch=True)
tb = table()
tb.open(MS + '/SPECTRAL_WINDOW'); fr = tb.getcell('CHAN_FREQ', 0); tb.close()
nch = fr.size; df = fr[1] - fr[0]
tb.open(MS, nomodify=False)
tm = tb.getcol('TIME'); t0 = tm.min()
rng = np.random.default_rng(4140)
# allowed start channels: 200 from either edge, and > 0.45 GHz from the galaxy's CO(2-1) (227.18 GHz)
ok = [c for c in range(200, nch - 200, 72) if abs(fr[c] - 227.18e9) > 0.45e9]
rng.shuffle(ok)
slots = sorted(ok[:18])
dmax = 12.0 * fr.mean() / 1e9
amps = np.repeat([2.0, 4.0, 6.0], 6)
rng.shuffle(amps)
tones = []
for c0, a in zip(slots, amps):
    tones.append(dict(chan0=int(c0), sub=float(rng.uniform(-0.5, 0.5)), drift_Hz_s=float(rng.uniform(-dmax, dmax)),
                      amp_over_smin=float(a), amp_Jy=float(a * SMIN)))
for t in tones:
    t['nu0_GHz'] = float((fr[t['chan0']] + t['sub'] * df) / 1e9)
nrow = tb.nrows(); step = 2000
for r0 in range(0, nrow, step):
    n = min(step, nrow - r0)
    D = tb.getcol('DATA', startrow=r0, nrow=n)          # (npol, nch, n)
    Mo = tb.getcol('MODEL_DATA', startrow=r0, nrow=n)
    dt = tm[r0:r0 + n] - t0
    add = np.zeros(D.shape[1:], complex)
    for t in tones:
        x = t['chan0'] + t['sub'] + t['drift_Hz_s'] * dt / df        # channel position of the carrier per row
        for k in range(-6, 7):
            ci = np.floor(x).astype(int) + k
            w = np.interp(ci - x, GX, GY)
            m = (ci >= 0) & (ci < nch) & (np.abs(w) > 1e-4)
            idx = np.nonzero(m)[0]
            add[ci[m], idx] += t['amp_Jy'] * w[m]
    D += (add[None, :, :] * Mo).astype(D.dtype)
    tb.putcol('DATA', D, startrow=r0, nrow=n)
tb.flush(); tb.close()
json.dump(dict(ms=MS, ra=RA, dec=DEC, s_min_Jy=SMIN, t0=float(t0), df_Hz=float(df), drift_max=dmax, tones=tones),
          open(OUT, 'w'), indent=1)
print('injected', len(tones))
