#!/usr/bin/env python3
"""v4.55 R2: recovery curves, per-window 90 per cent powers, validation against the visibility-domain campaign, and
per-window / per-system upper limits at T = 6.

CURVE MODEL.  For each window, recovery against the injected amplitude f (in units of the window's P_trig) is
fitted by maximum likelihood (Bernoulli) with p(f) = A Phi((ln f - mu)/s), A in [0.3, 1] a ceiling (carriers that
can never be recovered: tracks that leave the window early, starts beside a stronger attributed feature at a mask
boundary).  The 90 per cent power m90 = exp(mu + s Phi^-1(0.9/A)) (infinite if A <= 0.9).  Uncertainty: 300
bootstrap resamples of the window's injections (5-95 per cent).  Cross-check: isotonic (monotone) regression of
the same data, m90_iso.  The same is done for the published local rule (LOC5: T >= 5 within +-4 channels, any
drift) and LOC6, and in LOCAL units (f over the start channel's own trigger power) for q(P, nu).

VALIDATION.  On the 49 windows of the visibility-domain class campaign, the campaign's profile on its 13 rungs: the
pooled P90 of the LOC5 rule by the campaign's own estimator (log interpolation of the pooled rung fractions) against
2.992 (sensitivity/injection_trials.csv), and the same at T >= 6 (LOC6) against the campaign trials re-read at 6;
per-window P90s compared window by window.  The ratio vis/dyn (pooled, LOC6; window bootstrap) is the calibration
factor c_vis carried into every limit.

LIMITS.  A window's upper limit UL6 = E_unit x m90(REC6, own response) x c_vis, with E_unit = (window table
eirp_p90_W) / p90_mult_adopted: the window's trigger power with every applied term (distance, primary beam,
parallax, smearing, decorrelation, re-extraction noise ratio) and none of the old multipliers (class factor,
channel response, T_obs factor).  Without the decorrelation correction: UL6 x eta_decor.
A system's limit = its smallest UL6 over its included windows (re-ranked).

Usage: r2_fit.py CONFIG.json INJDIR OUTDIR [INJECTION_TRIALS.csv]
"""
import glob, json, math, os, sys
from multiprocessing import Pool
import os as _os
for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    _os.environ.setdefault(_v, '1')
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.stats import norm

CFG, INJ, OUT = sys.argv[1:4]
TRIALS = sys.argv[4] if len(sys.argv) > 4 else os.path.join(os.path.dirname(CFG), '..', 'in/dep/ALMA_Technosignatures_40pc/sensitivity/injection_trials.csv')
os.makedirs(OUT, exist_ok=True)
C = json.load(open(CFG))['windows']
BYI = {w['i']: k for k, w in C.items()}
NBOOT = 300
RNG = np.random.default_rng(40230001)


def iso90(f, y, q=0.9):
    o = np.argsort(f)
    fs, ys = f[o], y[o].astype(float)
    # pool-adjacent-violators
    vals, wts, ends = [], [], []
    for v in ys:
        vals.append(v); wts.append(1.0); ends.append(len(ends))
        while len(vals) > 1 and vals[-2] > vals[-1]:
            v2, w2 = vals.pop(), wts.pop(); ends.pop()
            vals[-1] = (vals[-1] * wts[-1] + v2 * w2) / (wts[-1] + w2); wts[-1] += w2
    fit_ = np.repeat(vals, np.array(wts, int))
    k = np.flatnonzero(fit_ >= q)
    return float(fs[k[0]]) if k.size else float('inf')


def nll(th, lf, y):
    mu, s, A = th
    p = np.clip(A * norm.cdf((lf - mu) / s), 1e-9, 1 - 1e-9)
    return -np.sum(y * np.log(p) + (1 - y) * np.log(1 - p))


def fit1(f, y, th0):
    """single start (bootstrap resamples, warm-started at the full-sample MLE)."""
    r = minimize(nll, th0, args=(np.log(f), y.astype(float)), method='L-BFGS-B',
                 bounds=[(-3, 5), (0.02, 2.0), (0.3, 1.0)])
    return r.x


def fit(f, y, th0=None):
    """MLE from several starts (the likelihood has a shallow ridge when the lower tail is thinly sampled)."""
    lf = np.log(f)
    y = y.astype(float)
    starts = [] if th0 is None else [tuple(th0)]
    if y.any() and not y.all():
        # empirical 50 per cent point from the isotonic curve
        m50 = iso90(f, y, 0.5)
        mu0 = math.log(m50) if np.isfinite(m50) else float(np.median(lf))
    else:
        mu0 = float(np.median(lf))
    for s0 in (0.08, 0.15, 0.3, 0.6):
        starts.append((mu0, s0, 0.999))
    best = None
    for st in starts:
        r = minimize(nll, st, args=(lf, y), method='L-BFGS-B', bounds=[(-3, 5), (0.02, 2.0), (0.3, 1.0)])
        if best is None or r.fun < best.fun:
            best = r
    return best.x


def m90(th, q=0.9):
    mu, s, A = th
    return float(math.exp(mu + s * norm.ppf(q / A))) if A > q + 1e-9 else float('inf')


def boot(f, y, th):
    out = []
    n = f.size
    nboot = NBOOT if n >= 4000 else 120          # best windows 300, others 120
    rng = np.random.default_rng(abs(hash((n, float(f.sum())))) % 2**32)
    for _ in range(nboot):
        j = rng.integers(0, n, n)
        out.append(m90(fit1(f[j], y[j], th)))
    a = np.array(out)
    a = a[np.isfinite(a)] if np.isfinite(a).mean() > 0.5 else a
    return float(np.percentile(a, 5)), float(np.percentile(a, 95)), float(np.percentile(a, 16)), float(np.percentile(a, 84)), float(np.isfinite(np.array(out)).mean())


def do_main(path):
    z = np.load(path)
    meta = json.loads(str(z['meta']))
    key = meta['key']
    f, rec6, loc = z['f'], z['rec6'], z['loc']
    r = dict(key=key, i=C[key]['i'], n=int(f.size), mode=meta['mode'], N=meta['N'], ptrig=meta['ptrig'],
             masked_frac=meta['masked_frac'], n_unmasked=meta['n_unmasked'], null_rec6=meta['null_rec6'],
             null_loc5=meta['null_loc5'], M0_max_unmasked=meta['M0_max_unmasked'])
    if f.size == 0 or meta['n_unmasked'] == 0:
        r['m6'] = float('inf'); return r
    th = fit(f, rec6)
    r.update(mu=th[0], s=th[1], A=th[2], m6=m90(th), m6_iso=iso90(f, rec6))
    r['iso_ratio'] = r['m6'] / r['m6_iso'] if np.isfinite(r['m6_iso']) else float('nan')
    r['m6_lo'], r['m6_hi'], r['m6_p16'], r['m6_p84'], r['m6_boot_finite'] = boot(f, rec6, th)
    for nm, y in (('loc5', loc >= 5.0), ('loc6', loc >= 6.0)):
        t2 = fit(f, y)
        r['m_' + nm] = m90(t2)
    # local units for q(P, nu)
    fl = f / z['ploc_rel']
    tl = fit(fl, rec6)
    r.update(mu_l=tl[0], s_l=tl[1], A_l=tl[2], m6_local=m90(tl))
    # where the losses are: at 1.0-1.5 x m6, recovery of interior starts vs tracks that leave the window vs starts
    # within 3 channels of the mask
    s_ = (f > r['m6']) & (f < 1.5 * r['m6']) if np.isfinite(r['m6']) else np.zeros(f.size, bool)
    edge = z['edge'] < 0
    near = z['mdist'] <= 3
    inner = ~edge & ~near
    for nm, sel in (('inner', inner), ('edge', edge), ('nearmask', near)):
        q = s_ & sel
        r['rec_%s' % nm] = float(rec6[q].mean()) if q.sum() else None
        r['n_%s' % nm] = int(q.sum())
    r['frac_edge'] = float(edge.mean()); r['frac_nearmask'] = float(near.mean())
    # recovery at the window's old multiplier (p90_mult_adopted) and at m6 under the old local rule
    return r


def ladder_p90(f, y):
    rungs = np.unique(f)
    p = np.array([y[f == a].mean() for a in rungs])
    p = np.maximum.accumulate(p)
    if p[-1] < 0.9:
        return float('inf')
    return float(np.exp(np.interp(0.9, p, np.log(rungs))))


def validation():
    vk = sorted(glob.glob(os.path.join(INJ, 'valk_*.npz')))
    vo = sorted(glob.glob(os.path.join(INJ, 'valo_*.npz')))
    t = pd.read_csv(TRIALS)
    t = t[t.amp_over_trigger < 20]
    rows = []
    pool = dict(f=[], l5=[], l6=[], w=[], fo=[], o5=[], o6=[])
    for j, p in enumerate(vk):
        z = np.load(p); m = json.loads(str(z['meta'])); w = C[m['key']]
        zo = np.load(p.replace('valk_', 'valo_'))
        tt = t[(t.eb == w['eb']) & ((t.window_nu_lo_GHz - w['nu_lo_GHz']).abs() < 1e-3)]
        rows.append(dict(key=m['key'], i=w['i'], N=w['N'], window_use=w['window_use'],
                         dyn_k_loc5=ladder_p90(z['f'], z['loc'] >= 5), dyn_k_loc6=ladder_p90(z['f'], z['loc'] >= 6),
                         dyn_k_rec6=ladder_p90(z['f'], z['rec6']),
                         dyn_o_loc5=ladder_p90(zo['f'], zo['loc'] >= 5), dyn_o_rec6=ladder_p90(zo['f'], zo['rec6']),
                         vis_loc5=ladder_p90(tt.amp_over_trigger.values, tt.reached_trigger.values == 1),
                         vis_loc6=ladder_p90(tt.amp_over_trigger.values, tt.rec_statistic.values >= 6),
                         n_vis=len(tt)))
        for a, b in (('f', z['f']), ('l5', z['loc'] >= 5), ('l6', z['loc'] >= 6), ('fo', zo['f']), ('o5', zo['loc'] >= 5),
                     ('o6', zo['rec6'])):
            pool[a].append(b)
        pool['w'].append(np.full(z['f'].size, j))
    V = pd.DataFrame(rows)
    F = np.concatenate(pool['f']); L5 = np.concatenate(pool['l5']); L6 = np.concatenate(pool['l6'])
    FO = np.concatenate(pool['fo']); O6 = np.concatenate(pool['o6']); O5 = np.concatenate(pool['o5'])
    WI = np.concatenate(pool['w'])
    vis5 = ladder_p90(t.amp_over_trigger.values, t.reached_trigger.values == 1)
    vis6 = ladder_p90(t.amp_over_trigger.values, t.rec_statistic.values >= 6)
    dyn5 = ladder_p90(F, L5); dyn6 = ladder_p90(F, L6)
    # window bootstrap of the two ratios (same windows resampled on both sides)
    tw = {r.i: t[(t.eb == C[r.key]['eb']) & ((t.window_nu_lo_GHz - C[r.key]['nu_lo_GHz']).abs() < 1e-3)] for r in V.itertuples()}
    idx = [np.flatnonzero(WI == j) for j in range(len(V))]
    b5, b6 = [], []
    rng = np.random.default_rng(40230002)
    for _ in range(1000):
        s = rng.integers(0, len(V), len(V))
        jj = np.concatenate([idx[k] for k in s])
        tv = pd.concat([tw[V.i.iloc[k]] for k in s])
        b5.append(ladder_p90(tv.amp_over_trigger.values, tv.reached_trigger.values == 1) / ladder_p90(F[jj], L5[jj]))
        b6.append(ladder_p90(tv.amp_over_trigger.values, tv.rec_statistic.values >= 6) / ladder_p90(F[jj], L6[jj]))
    res = dict(n_windows=len(V), vis_p90_loc5=vis5, vis_p90_loc6=vis6, dyn_k399_p90_loc5=dyn5, dyn_k399_p90_loc6=dyn6,
               ratio5=vis5 / dyn5, ratio5_lo=float(np.percentile(b5, 5)), ratio5_hi=float(np.percentile(b5, 95)),
               ratio6=vis6 / dyn6, ratio6_lo=float(np.percentile(b6, 5)), ratio6_hi=float(np.percentile(b6, 95)),
               ratio6_sd=float(np.std(b6)),
               dyn_own_p90_loc5=ladder_p90(FO, O5), dyn_own_p90_rec6=ladder_p90(FO, O6),
               dyn_k399_p90_rec6=ladder_p90(F, np.concatenate([np.load(p)['rec6'] for p in vk])),
               perwin_ratio5_median=float(np.median(V.vis_loc5 / V.dyn_k_loc5)),
               perwin_ratio5_p10=float(np.percentile(V.vis_loc5 / V.dyn_k_loc5, 10)),
               perwin_ratio5_p90=float(np.percentile(V.vis_loc5 / V.dyn_k_loc5, 90)),
               perwin_corr5=float(np.corrcoef(np.log(V.vis_loc5), np.log(V.dyn_k_loc5))[0, 1]),
               perwin_ratio5_min=float((V.vis_loc5 / V.dyn_k_loc5).min()), perwin_ratio5_max=float((V.vis_loc5 / V.dyn_k_loc5).max()))
    for N in (1, 2):
        s = V[V.N == N]
        res['rho%d_own_over_k399_loc5' % N] = float(np.median(s.dyn_o_loc5 / s.dyn_k_loc5)) if len(s) else None
    V.to_csv(os.path.join(OUT, 'validation_windows.csv'), index=False)
    return res


if __name__ == '__main__':
    files = sorted(glob.glob(os.path.join(INJ, 'main_*.npz')))
    with Pool(int(os.environ.get('NPROC', '12'))) as P:
        R = P.map(do_main, files)
    W = pd.DataFrame(R)
    val = validation()
    cvis, cvis_lo, cvis_hi = val['ratio6'], val['ratio6_lo'], val['ratio6_hi']
    _cj = os.environ.get('P1_CVIS_JSON')
    if _cj:
        import json as _j; _a = _j.load(open(_cj))['at_star']
        cvis, cvis_lo, cvis_hi = _a['ratio6'], _a['ratio6_lo'], _a['ratio6_hi']
        val['c_vis_adopted_source'] = 'ruling R2: at-star windows (%d) of S1 cvis_s1.json' % _a['n_windows']
    rows = []
    for r in W.itertuples():
        w = C[r.key]
        e_unit = (w['eirp_p90_W_dsign'] / w['p90_mult_adopted']) if w['eirp_p90_W_dsign'] else np.nan
        ul = e_unit * r.m6 * cvis
        rows.append(dict(key=r.key, i=w['i'], star=w['star'], system=w['system'], eb=w['eb'], nu_lo_GHz=w['nu_lo_GHz'],
                         nu_hi_GHz=w['nu_hi_GHz'], array=w['array'], band=w['band'], chan_width_Hz=w['chan_width_Hz'],
                         dist_pc=w['dist_pc'], N=w['N'], window_use=w['window_use'], included=w['included'],
                         best_window_old=w['best_window'], position_conditional=w['position_conditional'],
                         completeness_basis_old=w['completeness_basis'], mode=r.mode,
                         e_unit_W=e_unit, eirp90_old_W=w['eirp_p90_W_dsign'], ul6_old_W=(w['eirp_p90_W_dsign'] or np.nan) * 1.1675,
                         p90_mult_old=w['p90_mult_adopted'], m6=r.m6, m6_lo=r.m6_lo, m6_hi=r.m6_hi, m6_iso=r.m6_iso,
                         m_loc5=r.m_loc5, m_loc6=r.m_loc6, A=r.A, iso_ratio=r.iso_ratio, ul6_W=ul,
                         ul6_lo_W=e_unit * r.m6_lo * cvis_lo, ul6_hi_W=e_unit * r.m6_hi * cvis_hi,
                         ul6_nodecor_W=ul * w['eta_decor'], eta_decor=w['eta_decor'], decor_basis=w['decor_basis'],
                         n_inj=r.n, masked_frac=r.masked_frac, null_rec6=r.null_rec6, M0_max_unmasked=r.M0_max_unmasked,
                         rec_inner=r.rec_inner, rec_edge=r.rec_edge, rec_nearmask=r.rec_nearmask, frac_edge=r.frac_edge,
                         frac_nearmask=r.frac_nearmask, mu=r.mu, s=r.s, mu_l=r.mu_l, s_l=r.s_l, A_l=r.A_l))
    L = pd.DataFrame(rows).sort_values('i')
    L.to_csv(os.path.join(OUT, 'window_limits.csv'), index=False)
    json.dump(dict(validation=val, c_vis=cvis, c_vis_lo=cvis_lo, c_vis_hi=cvis_hi), open(os.path.join(OUT, 'validation.json'), 'w'), indent=1)
    print(json.dumps(val, indent=1))
