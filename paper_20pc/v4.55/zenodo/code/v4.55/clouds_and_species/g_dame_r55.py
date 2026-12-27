#!/usr/bin/env python3
"""r55-G CLOUDS: Dame, Hartmann & Thaddeus (2001) composite CO(1-0) cubes (record copies on hyd, r49/v/dame) at HD 48370 and the
nearest pixel, the channel of peak T_mb within +-3 km/s of the feature velocity, the peak within 0.5 deg, and the velocity of the peak
of the line within +-6 km/s; survey rms from line-free channels (|v - v_feat| > 15 km/s) at the nearest pixel. Same rule as V49-4.
Run on hyd: SETI/venv_v442/bin/python g_dame_r55.py > dame_r55.json"""
import json
import numpy as np
from astropy.io import fits
D = '<data>/SETI/r49/v/dame/'
POS = {'HD 48370': (214.54629, -3.18919, 23.88), 'Lupus star': (338.43158, 17.89558, 3.77),
       'HD 285968 (check)': (180.0, -17.0, 5.4), 'HD 139084 (check)': (323.8, -1.8, -20.8)}
out = {}
for nm in ['COGAL_local_interp', 'COGAL_deep_interp']:
    h = fits.open(D + nm + '.fits.gz')[0]; H = h.header; dat = h.data
    ax = {}
    for i in (1, 2, 3):
        n = H['NAXIS%d' % i]
        ax[H['CTYPE%d' % i].strip()[:4]] = (H['CRVAL%d' % i] + (np.arange(n) + 1 - H['CRPIX%d' % i]) * H['CDELT%d' % i], i)
    order = [H['CTYPE%d' % i].strip()[:4] for i in (3, 2, 1)]  # numpy axis order
    for s, (l, b, v) in POS.items():
        L = ax['GLON'][0]; B = ax['GLAT'][0]; V = ax['VELO'][0] if 'VELO' in ax else ax['VRAD'][0]
        if V.max() > 1000: V = V / 1000.
        lw = ((L - l + 180) % 360) - 180
        if np.min(np.abs(lw)) > 0.5 or np.min(np.abs(B - b)) > 0.5:
            out.setdefault(s, {})[nm] = 'outside'; continue
        il = int(np.argmin(np.abs(lw))); ib = int(np.argmin(np.abs(B - b)))
        def spec(i_l, i_b):
            idx = {'GLON': i_l, 'GLAT': i_b, 'VELO': slice(None), 'VRAD': slice(None)}
            return np.asarray(dat[tuple(idx[o] for o in order)], float)
        sp = spec(il, ib)
        win = np.abs(V - v) <= 3; free = np.abs(V - v) > 15
        rms = float(np.nanstd(sp[free]))
        k = np.nanargmax(np.where(win, sp, -np.inf))
        best = (-1, None, None)
        for jl in np.where(np.hypot(lw * np.cos(np.radians(b)), 0) <= 0.5)[0]:
            for jb in np.where(np.abs(B - b) <= 0.5)[0]:
                if np.hypot(lw[jl] * np.cos(np.radians(b)), B[jb] - b) > 0.5: continue
                q = spec(jl, jb); 
                if not np.any(np.isfinite(q[win])): continue
                kk = np.nanargmax(np.where(win, q, -np.inf))
                if q[kk] > best[0]: best = (float(q[kk]), float(V[kk]), (float(L[jl]), float(B[jb])))
        top = sorted([(float(V[j]), round(float(sp[j]), 2)) for j in np.where(np.abs(V - v) <= 10)[0]], key=lambda x: -x[1])[:6]
        out.setdefault(s, {})[nm] = dict(nearest_lb=(float(L[il]), float(B[ib])), v_feature=v, dv_chan=float(abs(V[1] - V[0])),
            peak_nearest_K=round(float(sp[k]), 2), v_peak_nearest=float(V[k]), rms_nearest_K=round(rms, 3),
            peak_0p5deg_K=round(best[0], 2), v_peak_0p5deg=best[1], lb_peak_0p5deg=best[2], spectrum_pm10=top)
print(json.dumps(out, indent=1))
