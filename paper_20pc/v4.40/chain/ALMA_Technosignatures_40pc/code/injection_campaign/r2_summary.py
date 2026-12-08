#!/usr/bin/env python3
"""r40-R2: summary statistics and the frozen hand-off for the chain generator (r40inputs/R2/).

  criteria.json   the change of recovery criterion (G6), per window and pooled:
                    LOC5  T >= 5 within +-4 channels, any drift (the published rule)
                    LOC6  the same at T >= 6
                    REC6  an unattributed group with T >= 6 associated with the carrier (the upper-limit rule)
                  ratios of 90 per cent powers REC6/LOC5 (whole change), LOC6/LOC5 (threshold), REC6/LOC6 (grouping
                  and mask); each best window's recovery at its published (pooled) upper limit.
  injection_records.csv.gz   every injection of the main runs (deposit: seeds, draws, outcome)
Usage: r2_summary.py CONFIG.json INJDIR FITDIR PREVDIR OUTDIR DEP_SYSTEM_LIMITS.csv
"""
import glob, gzip, json, math, os, shutil, sys
import numpy as np, pandas as pd
from scipy.stats import norm

CFG, INJ, FIT, PREV, OUT, OLDSYS = sys.argv[1:7]
os.makedirs(OUT, exist_ok=True)
C = json.load(open(CFG))['windows']
L = pd.read_csv(os.path.join(FIT, 'window_limits.csv'))
V = json.load(open(os.path.join(FIT, 'validation.json')))
S = pd.read_csv(os.path.join(PREV, 'system_limits.csv'))
P = json.load(open(os.path.join(PREV, 'prevalence.json')))
O = pd.read_csv(OLDSYS)
cvis = V['c_vis']
U = L[L.window_use.isin(['as published', 're-extracted']) & np.isfinite(L.m6)].copy()
U['r_all'] = U.m6 / U.m_loc5
U['r_thr'] = U.m_loc6 / U.m_loc5
U['r_grp'] = U.m6 / U.m_loc6
crit = dict(n_windows=len(U), n_fully_masked=int(((L.window_use.isin(['as published', 're-extracted'])) & ~np.isfinite(L.m6)).sum()))
for k in ('r_all', 'r_thr', 'r_grp'):
    crit[k + '_median'] = float(U[k].median())
    crit[k + '_p05'] = float(U[k].quantile(0.05))
    crit[k + '_p95'] = float(U[k].quantile(0.95))
    crit[k + '_max'] = float(U[k].max())
crit['n_grp_gt2pct'] = int((U.r_grp > 1.02).sum())
crit['grp_gt2pct'] = U[U.r_grp > 1.02][['key', 'r_grp', 'masked_frac']].round(4).values.tolist()
crit['m6_median_N1'] = float(U[U.N == 1].m6.median())
crit['m6_median_N2'] = float(U[U.N == 2].m6.median())
crit['m6_p05_N1'] = float(U[U.N == 1].m6.quantile(0.05)); crit['m6_p95_N1'] = float(U[U.N == 1].m6.quantile(0.95))
crit['m6_p05_N2'] = float(U[U.N == 2].m6.quantile(0.05)); crit['m6_p95_N2'] = float(U[U.N == 2].m6.quantile(0.95))
crit['ceiling_A_min'] = float(U.A.min())
crit['frac_edge_median'] = float(U.frac_edge.median())
crit['iso_ratio_median'] = float(U.iso_ratio.median())
# old applied multiple at T >= 6 (class factor x channel response x clean ratio), in dynamic-spectrum units
_kc = float((O.eirp_upper_limit_W / O.eirp90_W).replace([np.inf], np.nan).median())   # the published clean ratio
U['m6_old'] = U.p90_mult_old * _kc / cvis
crit['clean_ratio_published'] = float((O.eirp_upper_limit_W / O.eirp90_W).replace([np.inf], np.nan).median())
crit['new_over_old_window_median'] = float((U.m6 / U.m6_old).median())
crit['new_over_old_window_p05'] = float((U.m6 / U.m6_old).quantile(0.05))
crit['new_over_old_window_p95'] = float((U.m6 / U.m6_old).quantile(0.95))
# recovery of each system's published best window at its published upper limit (the pooled calibration)
rec_old = []
LB = L.set_index('key')
for r in O.itertuples():
    if not np.isfinite(r.eirp_upper_limit_W):
        continue
    w = L[(L.eb == r.best_eb) & ((L.nu_lo_GHz - r.nu_lo_GHz).abs() < 1e-5)]
    if len(w) != 1 or not np.isfinite(w.iloc[0].m6):
        continue
    w = w.iloc[0]
    f = r.eirp_upper_limit_W / (w.e_unit_W * cvis) if w.window_use in ('as published', 're-extracted') else np.nan
    if not np.isfinite(f):
        continue
    q = w.A * norm.cdf((math.log(f) - w.mu) / w.s)
    rec_old.append(dict(system=r.system, key=w.key, q=float(q)))
R = pd.DataFrame(rec_old)
crit.update(old_rec_n=len(R), old_rec_min=float(R.q.min()), old_rec_max=float(R.q.max()), old_rec_median=float(R.q.median()),
            old_rec_min_system=R.loc[R.q.idxmin()].system, old_rec_max_system=R.loc[R.q.idxmax()].system,
            old_rec_n_below_85=int((R.q < 0.85).sum()))
R.to_csv(os.path.join(OUT, 'old_limit_recovery.csv'), index=False)
# per-system uncertainty
M = S[S.pos_cond == 0]
crit['sys_relunc_median'] = float(((M.ul6_hi_W - M.ul6_lo_W) / (2 * M.ul6_W)).median())
crit['sys_relunc_max'] = float(((M.ul6_hi_W - M.ul6_lo_W) / (2 * M.ul6_W)).max())
_mo = M.merge(O, on='system')
_mo = _mo[np.isfinite(_mo.eirp_upper_limit_W) & (_mo.eirp_upper_limit_W > 0)]   # systems that had a published limit
# calibration change alone: the new limit of the SAME window that set the published limit, over that limit
_mo = _mo[np.isfinite(_mo.ul6_at_old_best_W)]
crit['sys_new_over_old'] = _mo.assign(r=lambda d: d.ul6_at_old_best_W / d.eirp_upper_limit_W).r.describe().to_dict()
crit['n_sys_new_limit'] = int(len(M) - len(_mo))
json.dump(crit, open(os.path.join(OUT, 'criteria.json'), 'w'), indent=1, default=float)
for f in ('window_limits.csv', 'validation.json', 'validation_windows.csv'):
    shutil.copy(os.path.join(FIT, f), OUT)
for f in ('system_limits.csv', 'prevalence.json', 'prevalence_curve.csv'):
    shutil.copy(os.path.join(PREV, f), OUT)
# injection records (main runs), vectorised
parts = []
for p in sorted(glob.glob(os.path.join(INJ, 'main_*.npz'))):
    z = np.load(p); m = json.loads(str(z['meta']))
    n = z['f'].size
    parts.append(pd.DataFrame(dict(window_row=np.full(n, C[m['key']]['i']), seed=m['seed'], profile=m['profile'],
                                   f_over_ptrig=z['f'].round(5), start_chan=z['x0'].round(4), drift_Hz_s=z['d'].round(3),
                                   rec6=z['rec6'].astype(int), loc_T=z['loc'].round(4), group_T=z['gT'].round(4),
                                   group_attributed=z['gattr'].astype(int), becomes_crossing=z['largest'].astype(int),
                                   ploc_over_ptrig=z['ploc_rel'].round(4), edge_chan=z['edge'].round(2),
                                   mask_dist_chan=np.minimum(z['mdist'], 99999).astype(int))))
REC = pd.concat(parts)
crit['n_inj_main'] = int(len(REC))
json.dump(crit, open(os.path.join(OUT, 'criteria.json'), 'w'), indent=1, default=float)
# where the losses are (G6): carriers starting beside the mask, tracks that leave the window, interior
_u = L[L.window_use.isin(['as published', 're-extracted']) & np.isfinite(L.m6)].set_index('i')
_R = REC[REC.window_row.isin(_u.index)].copy()
_R['x'] = _R.f_over_ptrig / _u.loc[_R.window_row, 'm6'].values
em = {}
for nm_, sel in (('all', np.ones(len(_R), bool)), ('near_mask_le3', _R.mask_dist_chan <= 3),
                 ('track_leaves', _R.edge_chan < 0), ('start_within5_of_edge', _R.edge_chan < 5),
                 ('interior', (_R.mask_dist_chan > 10) & (_R.edge_chan >= 5))):
    s1 = sel & (_R.x >= 1.0) & (_R.x < 1.5); s2 = sel & (_R.x >= 0.9) & (_R.x < 1.1)
    em[nm_] = dict(n=int(sel.sum()), frac=float(sel.mean()), rec_1to1p5=float(_R.rec6[s1].mean()) if s1.sum() else None,
                   rec_at_p90=float(_R.rec6[s2].mean()) if s2.sum() else None, n_p90=int(s2.sum()))
em['lost_attributed_frac_above_p90'] = float(((_R.rec6 == 0) & (_R.group_attributed == 1))[_R.x >= 1].mean())
em['becomes_crossing_at_p90'] = float(_R.becomes_crossing[(_R.x >= 0.9) & (_R.x < 1.1) & (_R.rec6 == 1)].mean())
json.dump(em, open(os.path.join(OUT, 'edge_mask.json'), 'w'), indent=1)
REC.to_csv(os.path.join(OUT, 'injection_records.csv.gz'), index=False, compression='gzip')
print(json.dumps({k: v for k, v in crit.items() if k != 'grp_gt2pct'}, indent=1, default=float))
