#!/usr/bin/env python3
"""r40-R2 follow-up: per-window limits for the COARSE windows the paper quotes (coarse-only systems of the main sample:
Proxima Cen, Barnard's Star, Wolf 359, TRAPPIST-1, BD+05 1668, Wolf 28 ...) and for the bright stars of r39-T5
(alpha Cen A/B, Sirius A, Vega, Fomalhaut), with the machinery and the curve model of r2_fit.py.

For every window:
  m6     90 per cent multiple of P_trig for the upper-limit rule (unattributed group with T >= 6 at the carrier)
  m5     the same for the trigger (T >= 5 within +-4 channels, any drift): the per-window counterpart of the class-factor
         EIRP_90 the paper prints for coarse windows
  premise  False if the star's own spectrum already holds an unattributed group with T >= 6 in the window (then no
         T >= 6 upper limit can be read there; the window keeps only its trigger-level power)
VALIDATION (coarse): the 11 Class B windows of the channel-response campaign (vis-domain, own response, 13 rungs):
pooled P90 vis/dyn at T >= 5 and T >= 6 -> c_visB, applied to every coarse limit (and c_vis of r2_fit at T >= 6
to the fine-channel Vega windows of T5).
Limits: EIRP = E_unit x m x c, E_unit = (window power as tabled) / (its class-factor multiplier), every applied
term kept (distance, beam, smearing, decorrelation).
Usage: r2b_fit.py CONFIG_B.json CONFIG_T5.json INJDIR RESPONSE_TRIALS.csv C_VIS_A.json OUTDIR
"""
import glob, json, math, os, sys
for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_v, '1')
CB, CT, INJ, RTF, CVA, OUT = sys.argv[1:7]
_argv = sys.argv
sys.argv = [_argv[0], CB, INJ, OUT]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2_fit as F                          # noqa: E402  (reuses fit/m90/boot/ladder_p90/do_main)
sys.argv = _argv
import numpy as np                          # noqa: E402
import pandas as pd                         # noqa: E402
from multiprocessing import Pool            # noqa: E402

os.makedirs(OUT, exist_ok=True)
C = dict(json.load(open(CB))['windows'])
C.update(json.load(open(CT))['windows'])
F.C = C
CVA_ = json.load(open(CVA))['c_vis']


def one(path):
    r = F.do_main(path)
    z = np.load(path)
    # the trigger-level rule: bootstrap interval as for m6
    f, loc = z['f'], z['loc']
    th5 = F.fit(f, loc >= 5.0)
    r['m5'] = F.m90(th5)
    r['m5_lo'], r['m5_hi'] = F.boot(f, loc >= 5.0, th5)[:2]
    # an unattributed group with T >= 6 already at the star (any unmasked channel lies beside one) -> no T >= 6 limit
    r['premise'] = not ((r.get('null_rec6') or 0) > 0)
    return r


def validation(nsel=None):
    """pooled vis/dyn over the campaign's coarse windows (nsel: only windows with that online averaging N;
    N >= 2 pooled as 2)"""
    t = pd.read_csv(RTF)
    t = t[(t.search_class == 'B') & (t.model == 'own_response_paired') & (t.amp_over_trigger < 20)]
    files = sorted(glob.glob(os.path.join(INJ, 'valb_*.npz')))
    F_, L5, L6, rows, tv = [], [], [], [], []
    keep = []
    for p in files:
        z = np.load(p); m = json.loads(str(z['meta']))
        if nsel is not None and min(int(m['N']), 2) != nsel:
            continue
        keep.append(p)
        tag = os.path.basename(m['stem'])
        tt = t[t.window_tag == tag]
        F_.append(z['f']); L5.append(z['loc'] >= 5); L6.append(z['loc'] >= 6); tv.append(tt)
        rows.append(dict(tag=tag, N=m['N'], dyn5=F.ladder_p90(z['f'], z['loc'] >= 5), vis5=F.ladder_p90(
            tt.amp_over_trigger.values, tt.reached_trigger.values == 1), n_vis=len(tt)))
    Fa, L5a, L6a = np.concatenate(F_), np.concatenate(L5), np.concatenate(L6)
    T = pd.concat(tv)
    vis5 = F.ladder_p90(T.amp_over_trigger.values, T.reached_trigger.values == 1)
    vis6 = F.ladder_p90(T.amp_over_trigger.values, T.rec_statistic.values >= 6)
    d5, d6 = F.ladder_p90(Fa, L5a), F.ladder_p90(Fa, L6a)
    rng = np.random.default_rng(40250001)
    b5, b6 = [], []
    for _ in range(1000):
        s = rng.integers(0, len(keep), len(keep))
        Fb = np.concatenate([F_[k] for k in s]); Tb = pd.concat([tv[k] for k in s])
        b5.append(F.ladder_p90(Tb.amp_over_trigger.values, Tb.reached_trigger.values == 1) /
                  F.ladder_p90(Fb, np.concatenate([L5[k] for k in s])))
        b6.append(F.ladder_p90(Tb.amp_over_trigger.values, Tb.rec_statistic.values >= 6) /
                  F.ladder_p90(Fb, np.concatenate([L6[k] for k in s])))
    if nsel is None:
        pd.DataFrame(rows).to_csv(os.path.join(OUT, 'validation_B_windows.csv'), index=False)
    return dict(n_windows=len(keep), vis5=vis5, dyn5=d5, vis6=vis6, dyn6=d6, c5=vis5 / d5, c6=vis6 / d6,
                c5_lo=float(np.percentile(b5, 5)), c5_hi=float(np.percentile(b5, 95)),
                c6_lo=float(np.percentile(b6, 5)), c6_hi=float(np.percentile(b6, 95)))


if __name__ == '__main__':
    files = sorted(glob.glob(os.path.join(INJ, 'coarse_*.npz')) + glob.glob(os.path.join(INJ, 't5_*.npz')))
    cache = os.path.join(OUT, 'fits_cache.json')
    if os.environ.get('REUSE') == '1' and os.path.exists(cache):
        R = json.load(open(cache))
    else:
        with Pool(int(os.environ.get('NPROC', '2'))) as P:
            R = P.map(one, files)
        json.dump(R, open(cache, 'w'), default=float)
    V = validation()
    VN = {1: validation(1), 2: validation(2)}      # the coarse vis/dyn ratio depends on the online averaging N
    rows = []
    for r in R:
        w = C[r['key']]
        fine = (w.get('search_class') == 'A') or (w['chan_width_Hz'] < 2.5e6)
        c6 = CVA_ if fine else VN[min(int(w['N']), 2)]['c6']
        c5 = CVA_ if fine else VN[min(int(w['N']), 2)]['c5']
        eu = w['eirp_p90_W_dsign'] / w['p90_mult_adopted']
        rows.append(dict(key=r['key'], i=w['i'], set='T5' if r['key'].startswith('T5|') else 'coarse',
                         star=w['star'], system=w['system'], eb=w['eb'], nu_lo_GHz=w['nu_lo_GHz'],
                         nu_hi_GHz=w['nu_hi_GHz'], chan_width_Hz=w['chan_width_Hz'], N=w['N'], array=w['array'],
                         band=w['band'], window_use=w['window_use'], e_unit_W=eu, mult_old=w['p90_mult_adopted'],
                         eirp90_old_W=w['eirp_p90_W_dsign'], m5=r['m5'], m5_lo=r['m5_lo'], m5_hi=r['m5_hi'],
                         m6=r['m6'], m6_lo=r.get('m6_lo'), m6_hi=r.get('m6_hi'), A=r.get('A'),
                         eirp90_W=eu * r['m5'] * c5, ul6_W=eu * r['m6'] * c6 if bool(r['premise']) else float('inf'),
                         ul6_any_W=eu * r['m6'] * c6, ul6_lo_W=eu * (r.get('m6_lo') or np.nan) * c6,
                         ul6_hi_W=eu * (r.get('m6_hi') or np.nan) * c6, ul6_nodecor_W=eu * r['m6'] * c6 * w['eta_decor'],
                         premise=bool(r['premise']), M0_max_unmasked=r.get('M0_max_unmasked'), null_rec6=r.get('null_rec6'),
                         masked_frac=r.get('masked_frac'), n_inj=r['n'], c5=c5, c6=c6))
    L = pd.DataFrame(rows).sort_values(['set', 'system', 'ul6_any_W'])
    L.to_csv(os.path.join(OUT, 'coarse_window_limits.csv'), index=False)
    S = []
    for (st, s), g in L.groupby(['set', 'system']):
        for star, gg in (g.groupby('star') if st == 'T5' else [(s, g)]):
            ok = gg[np.isfinite(gg.ul6_W)]
            b = ok.loc[ok.ul6_W.idxmin()] if len(ok) else None
            bo = gg.loc[gg.eirp90_old_W.idxmin()]
            bt = gg.loc[gg.eirp90_W.idxmin()]
            S.append(dict(set=st, system=s, star=star, n_windows=len(gg), n_premise_fail=int((~gg.premise).sum()),
                          ul6_W=(b.ul6_W if b is not None else np.inf), ul6_lo_W=(b.ul6_lo_W if b is not None else np.nan),
                          ul6_hi_W=(b.ul6_hi_W if b is not None else np.nan),
                          ul6_nodecor_W=(b.ul6_nodecor_W if b is not None else np.inf),
                          best_key=(b.key if b is not None else bt.key),
                          best_nu_lo_GHz=(b.nu_lo_GHz if b is not None else bt.nu_lo_GHz),
                          best_chan_Hz=(b.chan_width_Hz if b is not None else bt.chan_width_Hz),
                          eirp90_W=gg.eirp90_W.min(), eirp90_range_lo_W=gg.eirp90_W.min(), eirp90_range_hi_W=gg.eirp90_W.max(),
                          ul6_range_lo_W=ok.ul6_W.min() if len(ok) else np.inf, ul6_range_hi_W=ok.ul6_W.max() if len(ok) else np.inf,
                          eirp90_old_W=bo.eirp90_old_W, eirp90_old_range_hi_W=gg.eirp90_old_W.max(),
                          old_best_key=bo.key, ratio_eirp90_new_old=gg.eirp90_W.min() / bo.eirp90_old_W))
    S = pd.DataFrame(S)
    S.to_csv(os.path.join(OUT, 'coarse_system_limits.csv'), index=False)
    json.dump(dict(validation_B=V, validation_B_N1=VN[1], validation_B_N2=VN[2], c_vis_A=CVA_, n_windows=len(L), n_inj=int(L.n_inj.sum()),
                   n_premise_fail=int((~L.premise).sum()),
                   n_B_N2=int(((L.chan_width_Hz > 2.5e6) & (L.N >= 2)).sum()),
                   applied_m5_median_B=float((L[L.chan_width_Hz > 2.5e6].m5 * L[L.chan_width_Hz > 2.5e6].c5).median()),
                   applied_m6_median_B=float((L[L.chan_width_Hz > 2.5e6].m6 * L[L.chan_width_Hz > 2.5e6].c6).median()),
                   applied_m5_p05_B=float((L[L.chan_width_Hz > 2.5e6].m5 * L[L.chan_width_Hz > 2.5e6].c5).quantile(.05)),
                   applied_m5_p95_B=float((L[L.chan_width_Hz > 2.5e6].m5 * L[L.chan_width_Hz > 2.5e6].c5).quantile(.95)),
                   m5_median_B=float(L[L.chan_width_Hz > 2.5e6].m5.median()),
                   m6_median_B=float(L[L.chan_width_Hz > 2.5e6].m6.median()),
                   m5_p05_B=float(L[L.chan_width_Hz > 2.5e6].m5.quantile(.05)),
                   m5_p95_B=float(L[L.chan_width_Hz > 2.5e6].m5.quantile(.95)),
                   mult_old_B=float(L[L.chan_width_Hz > 2.5e6].mult_old.median())),
              open(os.path.join(OUT, 'coarse_summary.json'), 'w'), indent=1, default=float)
    print(S.to_string())
    print(json.dumps(dict(all=V, N1=VN[1], N2=VN[2]), indent=1))
