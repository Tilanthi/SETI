#!/usr/bin/env python3
"""r37-A5 item 4 (Claude C5): ONE computation of the agreement between the adopted
Gaussian primary beam (FWHM 1.13 lambda/D) and the CASA blocked-aperture (Airy with
central blockage) response, at the offsets the paper quotes.

The blocked-aperture form is pbgate_v408.airy_casa, copied verbatim (effective
diameter 10.7 m / 6.25 m, blockage 0.75 m).  Deviation = |G/A - 1| (relative
difference of the response), the quantity beam_r17 / misc_r35 use.
Writes results/A5/beam_agree_a5.json.
"""
import json, math
from scipy.special import j1 as _j1

COEF = 1.13
TOL = 0.10


def j1(x):
    return float(_j1(x))


def airy_casa(c, dish):
    de, b = (10.7, 0.75) if dish > 9.5 else (6.25, 0.75)
    eps = b / de
    # c in units of lambda/dish -> x = pi * de * theta / lambda = pi * de * c / dish
    x = math.pi * de * c / dish
    if x < 1e-9:
        return 1.0
    v = (2 * j1(x) / x - eps * eps * 2 * j1(eps * x) / (eps * x)) / (1 - eps * eps)
    return v * v


def gauss(c):
    return math.exp(-4 * math.log(2) * (c / COEF) ** 2)


def dev(c, dish):
    return abs(gauss(c) / airy_casa(c, dish) - 1)


def floor_c(dish):
    lo, hi = 0.70, 1.30
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if dev(mid, dish) < TOL:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


out = dict(generator='beam_agree_a5.py', coef=COEF, tol=TOL, rows=[])
for dish in (12.0, 7.0):
    fc = floor_c(dish)
    for c in (0.50, 0.70, 0.77, 0.80, 0.83, 0.832, fc):
        out['rows'].append(dict(dish_m=dish, c=round(c, 4), gauss=round(gauss(c), 4),
                                casa=round(airy_casa(c, dish), 4), dev_pct=round(100 * dev(c, dish), 2)))
    out['floor_c_%dm' % dish] = round(fc, 4)
    out['floor_resp_%dm' % dish] = round(gauss(fc), 4)
mx = max(r['dev_pct'] for r in out['rows'] if r['c'] <= 0.832 + 1e-9 and r['c'] >= 0.0)
out['max_dev_pct_within_0p83'] = mx
out['note'] = ('deviation is not monotone (interior minimum near 0.7 lambda/D); within the searched '
               'offsets (<= 0.832 lambda/D) it is below the value at 0.83 for both dishes')
json.dump(out, open('/workspace/SETI/referee_r37/results/A5/beam_agree_a5.json', 'w'), indent=1)
for r in out['rows']:
    print(r)
print({k: v for k, v in out.items() if k != 'rows'})
