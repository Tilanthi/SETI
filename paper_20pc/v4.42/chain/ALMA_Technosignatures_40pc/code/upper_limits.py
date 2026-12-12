#!/usr/bin/env python3
"""upper_limits.py -- the per-window upper limits of the carrier search, each system's limit and the prevalence bound,
rebuilt from the deposited injection records and tables.

Every Class A window of the systems searched at the star was calibrated by injecting continuous drifting carriers into
its own stored dynamic spectrum at the star (real noise, the window's own time sampling and channel response), running
the survey's search, grouping and line mask on the result, and scoring a carrier as RECOVERED when an unattributed group
with T >= 6 holds a channel within two of the carrier's start.  This program

  1. refits, for every window, the recovery curve p(f) = A Phi((ln f - mu) / s) by maximum likelihood to that window's
     injection records (sensitivity/injection_records.csv; f is the carrier power over the window's trigger power) and
     checks its 90 per cent multiple against the deposited one (sensitivity/window_upper_limits.csv, column m90);
  2. rebuilds each window's upper limit UL = E_unit x m90 x c_vis (c_vis from sensitivity/injection_parameters.csv),
     each system's limit (its smallest over the windows read at the star) and the summaries over the systems whose
     position is secure: the median, the numbers at or below 1e15 and 1e16 W, the deepest;
  3. rebuilds the prevalence bound: for system i and power E, C_i(E) is the chance that a carrier at a frequency drawn
     uniformly from the system's searched band outside the line mask (star's frame, 1 MHz grid) is recovered in at least
     one window covering that frequency, each window's curve taken in local units (the power over the trigger power of
     the channel the carrier starts in; sensitivity/window_channels.csv); the 95 per cent upper limit f95 on the fraction
     of systems hosting a transmitter solves prod_i (1 - f C_i) = 0.05; the lower bracket takes, at each frequency,
     only the window most likely to recover the carrier;
  4. checks the premise of the coarse-window limits: no group at or above the trigger at the star in any coarse window
     of the main sample read at the star (statistics/coarse_windows_at_star.csv).

    python3 upper_limits.py [--root DIR] [--json OUT.json] [--no-refit]

The printed quantities are written to the JSON file (default upper_limits.json) for reproduce.py.
"""
import argparse
import csv
import json
import math
import os
import statistics

import numpy as np
from scipy.optimize import minimize
from scipy.stats import norm

AP = argparse.ArgumentParser()
AP.add_argument('--root', '--data', dest='root', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
AP.add_argument('--json', default='upper_limits.json')
AP.add_argument('--no-refit', action='store_true')
A = AP.parse_args()
S = os.path.join(A.root, 'sensitivity')


def rows(name):
    return list(csv.DictReader(open(os.path.join(S, name))))


PAR = {r['parameter']: r['value'] for r in rows('injection_parameters.csv')}
CVIS = float(PAR['c_vis'])
WIN = rows('window_upper_limits.csv')
for w in WIN:
    for k in ('e_unit_W', 'm90', 'curve_A', 'curve_mu', 'curve_s', 'local_A', 'local_mu', 'local_s', 'eta_decor',
              'upper_limit_W', 'nu_lo_GHz', 'nu_hi_GHz'):
        w[k] = float(w[k]) if w[k] not in ('', 'inf', 'nan') else float('nan')
USE = [w for w in WIN if w['used'] == '1']
OUT = {}


def m90(A_, mu, s, q=0.9):
    return math.exp(mu + s * norm.ppf(q / A_)) if A_ > q + 1e-9 else float('inf')


# ---- 1. the recovery curves refitted from the injection records
def nll(th, lf, y):
    mu, s, A_ = th
    p = np.clip(A_ * norm.cdf((lf - mu) / s), 1e-9, 1 - 1e-9)
    return -np.sum(y * np.log(p) + (1 - y) * np.log(1 - p))


def fit(f, y):
    lf = np.log(f)
    o = np.argsort(f)
    c = np.cumsum(y[o]) / np.arange(1, y.size + 1)
    mu0 = float(lf[o][np.searchsorted(c, 0.5 * c[-1])]) if y.any() and not y.all() else float(np.median(lf))
    best = None
    for s0 in (0.08, 0.15, 0.3, 0.6):
        r = minimize(nll, (mu0, s0, 0.999), args=(lf, y), method='L-BFGS-B',
                     bounds=[(-3, 5), (0.02, 2.0), (0.3, 1.0)])
        if best is None or r.fun < best.fun:
            best = r
    return best.x


n_rec = 0
if not A.no_refit:
    import gzip
    REC = {}
    op = gzip.open if os.path.exists(os.path.join(S, 'injection_records.csv.gz')) else open
    fn = 'injection_records.csv.gz' if op is gzip.open else 'injection_records.csv'
    with op(os.path.join(S, fn), 'rt') as fh:
        for r in csv.DictReader(fh):
            if r['profile'] != 'own':
                continue
            REC.setdefault(r['window_row'], ([], [], set()))
            REC[r['window_row']][0].append(float(r['f_over_ptrig']))
            REC[r['window_row']][1].append(int(r['rec6']))
            REC[r['window_row']][2].add(r['seed'])
            n_rec += 1
    dev = []
    for w in WIN:
        if not math.isfinite(w['m90']):
            continue
        f, y, seeds = REC[w['window_row']]
        assert len(f) == int(w['n_injected']), ('records per window', w['window_row'], len(f), w['n_injected'])
        assert seeds == {w['seed']}, ('seed', w['window_row'], seeds, w['seed'])
        th = fit(np.array(f), np.array(y, float))
        dev.append(m90(th[2], th[0], th[1]) / w['m90'] - 1)
    dev = np.abs(np.array(dev))
    OUT['refit_windows'] = int(dev.size)
    OUT['refit_median_abs_dev'] = float(np.median(dev))
    OUT['refit_max_abs_dev'] = float(dev.max())
    assert OUT['refit_median_abs_dev'] < 0.002 and OUT['refit_max_abs_dev'] < 0.03, OUT
OUT['n_injection_records'] = n_rec

# ---- 2. limits
for w in USE:
    assert abs(m90(w['curve_A'], w['curve_mu'], w['curve_s']) / w['m90'] - 1) < 1e-6, ('m90 from the curve', w['window_key'])
    assert abs(w['e_unit_W'] * w['m90'] * CVIS / w['upper_limit_W'] - 1) < 1e-9, ('UL', w['window_key'])
SYS = {}
for w in USE:
    s = w['system']
    if s not in SYS or w['upper_limit_W'] < SYS[s]['upper_limit_W']:
        SYS[s] = w
DEP = {r['system']: r for r in rows('system_upper_limits.csv')}
assert set(DEP) == set(SYS), ('systems', sorted(set(DEP) ^ set(SYS)))
for s, w in SYS.items():
    assert DEP[s]['best_window_key'] == w['window_key'], ('best window', s)
MAIN = {s: w for s, w in SYS.items() if w['position_conditional'] != '1'}
UL = sorted(w['upper_limit_W'] for w in MAIN.values())
deep = min(MAIN, key=lambda s: MAIN[s]['upper_limit_W'])
OUT.update(n_systems=len(MAIN), n_position_conditional=len(SYS) - len(MAIN), median_upper_limit_W=statistics.median(UL),
           n_le_1e15=sum(1 for x in UL if x <= 1e15), n_le_1e16=sum(1 for x in UL if x <= 1e16),
           deepest_system=deep, deepest_W=MAIN[deep]['upper_limit_W'])

# ---- 3. prevalence
MASK = [(float(r['lo_GHz']), float(r['hi_GHz'])) for r in rows('injection_mask_intervals.csv')]
CH = {}
import gzip  # noqa: E402
op = gzip.open if os.path.exists(os.path.join(S, 'window_channels.csv.gz')) else open
fn = 'window_channels.csv.gz' if op is gzip.open else 'window_channels.csv'
with op(os.path.join(S, fn), 'rt') as fh:
    for r in csv.DictReader(fh):
        c = CH.setdefault(r['window_key'], ([], [], []))
        c[0].append(float(r['nu_star_GHz']))
        c[1].append(r['masked'] == '1')
        c[2].append(float(r['ploc_rel']) if r['ploc_rel'] else float('nan'))
BIN = float(PAR['prevalence_grid_GHz'])
CW = {w['window_key']: float(w['chan_width_Hz']) / 1e9 for w in WIN}


def grid(s):
    ws = []
    for w in USE:
        if w['system'] != s:
            continue
        nu, m, pl = (np.array(x) for x in CH[w['window_key']])
        o = np.argsort(nu)
        ws.append((w, nu[o], m[o], pl[o], CW[w['window_key']]))
    lo = min(x[1][0] for x in ws)
    hi = max(x[1][-1] for x in ws)
    cen = lo + (np.arange(int(math.ceil((hi - lo) / BIN))) + 0.5) * BIN
    masked = np.zeros(cen.size, bool)
    for a, b in MASK:
        masked |= (cen >= a) & (cen <= b)
    cols = []
    for w, nu, m, pl, cw in ws:
        j = np.clip(np.searchsorted(nu, cen), 1, nu.size - 1)
        j = np.where(np.abs(nu[j - 1] - cen) < np.abs(nu[j] - cen), j - 1, j)
        cover = (np.abs(nu[j] - cen) <= 0.5 * cw + 1e-12) & ~m[j] & np.isfinite(pl[j])
        cols.append((w, cover, np.where(cover, pl[j], np.inf)))
    anyc = np.zeros(cen.size, bool)
    for _, cv, _ in cols:
        anyc |= cv
    keep = anyc & ~masked
    return [(w, cv[keep], p[keep]) for w, cv, p in cols], int(keep.sum())


GR = {s: grid(s) for s in MAIN}


def C(s, E, best_only=False):
    # best_only: the lower bracket -- at each frequency only the window most likely to recover the carrier counts,
    # as if repeat looks at one frequency were not independent at all
    cols, nb = GR[s]
    if nb == 0:
        return 0.0
    miss = np.ones(nb)
    qmax = np.zeros(nb)
    qb = {}   # windows of one block are combined by their maximum, blocks by product (two stars of one binary read in
    #           the same block are one look, not two)
    for w, cv, pl in cols:
        x = E / (w['e_unit_W'] * CVIS * pl)
        q = np.where(cv, w['local_A'] * norm.cdf((np.log(np.maximum(x, 1e-30)) - w['local_mu']) / w['local_s']), 0.0)
        qb[w['eb']] = np.maximum(qb.get(w['eb'], 0.0), q)
        qmax = np.maximum(qmax, q)
    for q in qb.values():
        miss *= 1.0 - q
    return float(qmax.mean()) if best_only else float((1.0 - miss).mean())


def f95(c):
    c = np.asarray([x for x in c if x > 0])
    lo, hi = 0.0, 1.0 / c.max()
    if np.prod(1.0 - hi * c) > 0.05:
        return float('inf')
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if np.prod(1.0 - mid * c) > 0.05 else (lo, mid)
    return 0.5 * (lo + hi)


EG = np.logspace(13, 18, 101)
F = [f95([C(s, E) for s in MAIN]) for E in EG]


def at(E):
    return float(np.interp(math.log10(E), np.log10(EG), [x if math.isfinite(x) else 1e9 for x in F]))


OUT.update(f95_best_window_1e15=f95([C(s, 1e15, True) for s in MAIN]),
           f95_best_window_1e16=f95([C(s, 1e16, True) for s in MAIN]),
           n_systems_overlapping=sum(1 for s in MAIN if GR[s][1] and
                                     (sum(cv.astype(int) for _w, cv, _p in GR[s][0]) >= 2).any()))
OUT.update(f95_1e15=at(1e15), f95_1e16=at(1e16), f95_floor=1 - 0.05 ** (1.0 / len(MAIN)),
           searched_band_total_GHz=sum(GR[s][1] for s in MAIN) * BIN)
CUR = rows(os.path.join('..', 'statistics', 'prevalence_curve.csv'))
dv = max(abs(F[i] / float(CUR[i]['f95']) - 1) for i in range(len(EG)) if math.isfinite(F[i]) and F[i] < 1)
OUT['prevalence_curve_max_rel_dev'] = dv
# the local trigger powers are deposited to five significant figures, so the curve agrees to about 1e-4
assert dv < 3e-4, ('prevalence curve differs from statistics/prevalence_curve.csv', dv)


# ---- 4. the premise of the coarse-window limits: no group at the trigger at the star in any coarse window read there
CW_ROWS = rows(os.path.join('..', 'statistics', 'coarse_windows_at_star.csv'))
_cw = [r for r in CW_ROWS if r['data_set'] == 'main sample']
OUT.update(coarse_windows_at_star=len(_cw),
           coarse_groups_at_trigger=sum(int(r['n_groups_trigger']) for r in _cw),
           coarse_largest_T=max(float(r['T_max_unmasked']) for r in _cw))


def sci(x):
    m, e = ('%.1e' % x).split('e')
    return '%se%d' % (m, int(e))


def pct(x):
    v = 100.0 * x
    return '%.*f' % (1 if v < 10 else 0, v)


RES = []


def put(q, v):
    RES.append(dict(quantity=q, printed=str(v)))


put('systems in the summaries', OUT['n_systems'])
put('median upper limit (W)', sci(OUT['median_upper_limit_W']))
put('systems with an upper limit at or below 1e15 W', OUT['n_le_1e15'])
put('systems with an upper limit at or below 1e16 W', OUT['n_le_1e16'])
put('deepest upper limit (W)', sci(OUT['deepest_W']))
put('f95 at 1e15 W (per cent)', pct(OUT['f95_1e15']))
put('f95 at 1e16 W (per cent)', pct(OUT['f95_1e16']))
put('f95 floor (per cent)', pct(OUT['f95_floor']))
put('summed searched band outside the mask (GHz)', '%.0f' % OUT['searched_band_total_GHz'])
put('injected carriers', OUT['n_injection_records'])
put('f95 at 1e15 W, best window at each frequency (per cent)', pct(OUT['f95_best_window_1e15']))
put('f95 at 1e16 W, best window at each frequency (per cent)', pct(OUT['f95_best_window_1e16']))
put('systems with windows overlapping in frequency', OUT['n_systems_overlapping'])
put('coarse windows read at the star', OUT['coarse_windows_at_star'])
put('groups at or above the trigger in them', OUT['coarse_groups_at_trigger'])
put('largest statistic at the star in them', '%.2f' % OUT['coarse_largest_T'])
OUT['results'] = RES
json.dump(OUT, open(A.json, 'w'), indent=1, sort_keys=True)
print('upper_limits: %d systems (+%d position-conditional); median upper limit %.3g W; %d at or below 1e15 W; '
      'f95 %.3f at 1e15 W, %.3f at 1e16 W (floor %.3f)%s'
      % (OUT['n_systems'], OUT['n_position_conditional'], OUT['median_upper_limit_W'], OUT['n_le_1e15'],
         OUT['f95_1e15'], OUT['f95_1e16'], OUT['f95_floor'],
         '' if A.no_refit else '; %d windows refitted from %d records, median |dev| %.2g'
         % (OUT['refit_windows'], n_rec, OUT['refit_median_abs_dev'])))
