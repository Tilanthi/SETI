#!/usr/bin/env python3
"""t7_dsign_r39.py -- round 3981 (macro prefix \\Xc, names \\XcD...): decision D-SIGN for the whole main sample.

The deposited extractor evaluated each star's spectrum at the point reflected through the phase centre.  For every
published window this program applies, in order:
  re-extracted at the true position this round  -> the new reading (limit = record limit x noise ratio; crossings from
                                                    the new search)
  dirty-beam response at the star R >= 0.9       -> as published
  0.5 <= R < 0.9                                 -> limit L/R; its crossings leave the 'at the star' tallies (kept
                                                    in a separate count)
  R < 0.5 (or R unknown)                         -> excluded from limits, crossing tallies and the chance comparison
Inputs (r39inputs_T7/): damage_windows.csv (T7 retained.py/damage.py), reext_windows.csv (T7 + T2 re-extractions),
T4 clean-threshold system table; the deposit's catalogues (ALMA_Technosignatures_40pc/).
Outputs: window_sign_response_r39.csv (one row per window; deposited by zdeposit.py as catalogues/window_sign_response.csv),
r39inputs_T7/dsign_systems.csv, r39inputs_T7/dsign_windows_for_chance.csv (for the chance-comparison rerun),
numbers/survey_numbers_round3981.tex.

r40-R1 (branch r1, round 4010 macros \\Va...): PLAN r40 re-extraction rule -- every sign-affected window that was
re-extracted at the true position this round (r40inputs_R1/reext_windows_r40.csv, made by R1's collect_r1.py +
reext_table_r40.py from the hyd lane products) replaces its old entry; a sign-affected window that was NOT re-extracted
is EXCLUDED (no division by a modelled response any more: 'limit divided by response' no longer occurs).  Windows
re-read at a fitted continuum position (early-cycle blocks, C4) are re-extracted windows too.
"""
import json, os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
IN = os.path.join(HERE, 'r39inputs_T7')
DEP = os.environ.get('T7_DEP_IN', os.path.join(HERE, 'ALMA_Technosignatures_40pc'))   # read (made by make)
DEP_OUT = os.path.join(HERE, 'ALMA_Technosignatures_40pc')                               # write
OUT_TEX = os.path.join(HERE, 'numbers/survey_numbers_round3981.tex')

dw = pd.read_csv(os.path.join(IN, 'damage_windows.csv'))
sw = pd.read_csv(os.path.join(DEP, 'catalogues', 'spectral_windows.csv'))
sl = pd.read_csv(os.path.join(DEP, 'sensitivity', 'system_limits.csv'))
cx = pd.read_csv(os.path.join(DEP, 'candidates', 'crossings_by_data_set.csv'))
t4 = pd.read_csv(os.path.join(IN, 't4_clean_r39_systems.csv'))
rx = pd.read_csv(os.path.join(IN, 'reext_windows.csv'))
R40 = os.path.join(HERE, 'r40inputs_R1', 'reext_windows_r40.csv')
rx40 = pd.read_csv(R40) if os.path.exists(R40) else None
# r40-I pass 2b: R1's re-read of G 272-61 B in block A002_X877e41_X14c1 used A's position (T7's refined_R maps both
#   stars to Gaia DR3 5140693571158739840; R1.md 'Not done'), so it is not B's spectrum: dropped, B's windows stay excluded
if rx40 is not None:
    rx40 = rx40[~((rx40.eb == 'A002_X877e41_X14c1') & (rx40.star == 'G 272-61B'))].reset_index(drop=True)
if rx40 is not None:
    # r40 re-extractions supersede r39 ones of the same window
    k40 = set(zip(rx40.eb, rx40.nu_lo_GHz.round(3)))
    rx = rx[[(e, round(n, 3)) not in k40 for e, n in zip(rx.eb, rx.nu_lo_GHz)]]
    rx = pd.concat([rx, rx40], ignore_index=True, sort=False)
# r42-P1: WP-A3 re-extractions (r42inputs_P1/reext_windows_r42.csv) supersede earlier rows of the same window
R42 = os.path.join(HERE, 'r42inputs_P1', 'reext_windows_r42.csv')
if os.path.exists(R42):
    rx42 = pd.read_csv(R42)
    k42 = set(zip(rx42.eb, rx42.nu_lo_GHz.round(3), rx42.star))
    _st = rx['star'].fillna('').astype(str) if 'star' in rx else pd.Series([''] * len(rx), index=rx.index)
    rx = rx[[(e, round(n, 3), s_) not in k42 for e, n, s_ in zip(rx.eb, rx.nu_lo_GHz, _st)]]
    rx = pd.concat([rx, rx42], ignore_index=True, sort=False)
assert len(dw) == len(sw) and (dw.eb.values == sw.eb.values).all()

w = sw.copy()
w['R'] = dw.R.values
w['R_basis'] = dw.R_basis.values
# refined response (true apparent position from Gaia DR3 at the block epoch vs the actually extracted point, the
# mirror of the stored (l,m)): used wherever the Gaia star matches the product's own epoch position to < 1"
rf_p = os.path.join(IN, 'refined_R.csv')
if os.path.exists(rf_p):
    rf = pd.read_csv(rf_p).set_index('i')
    ok = (rf.status == 'ok') & (rf.t1_vs_gaia_arcsec < 1.0) & np.isfinite(rf.R_refined)
    idx = rf.index[ok]
    w.loc[idx, 'R'] = rf.loc[idx, 'R_refined'].values
    w.loc[idx, 'R_basis'] = 'refined:' + rf.loc[idx, 'basis'].astype(str).values
    w['R_unrefined'] = dw.R.values
# re-extracted windows
w['reext'] = False; w['T_star_new'] = np.nan; w['noise_ratio'] = np.nan; w['n_new_crossings'] = 0
w['reext_source'] = ''; w['n_new_attr'] = 0
for _, r in rx.iterrows():
    m = (w.eb == r.eb) & ((w.nu_lo_GHz - r.nu_lo_GHz).abs() < 1e-3)
    if 'target_id' in rx and isinstance(r.get('target_id'), str) and r.get('target_id'):
        m &= (w.target_id == r.target_id)          # r42-P1: Gaia component (two stars may share one name)
    elif 'star' in rx and isinstance(r.get('star'), str) and r.get('star'):
        m &= (w.star == r.star)
    if m.sum() != 1:
        print('WARNING: re-extracted window not matched uniquely', r.eb, r.nu_lo_GHz, int(m.sum())); continue
    i = w.index[m][0]
    w.loc[i, ['reext', 'T_star_new', 'noise_ratio', 'n_new_crossings', 'reext_source']] = [
        True, r.T_max_new, max(1.0, r.noise_ratio) if np.isfinite(r.noise_ratio) else 1.0, int(r.n_new_crossings), r.source]
    if 'n_new_attributed' in r and np.isfinite(r.n_new_attributed): w.loc[i, 'n_new_attr'] = int(r.n_new_attributed)
    # noise ratio = re-extracted rms / published rms; floored at 1 (a re-extraction never deepens a published limit)


NO_DIVIDE = True      # r40 PLAN: sign-affected windows that are not re-extracted are excluded


def basis(r):
    if r.reext:
        return 're-extracted'
    if not np.isfinite(r.R):
        return 'excluded (response unknown)'
    if r.R >= 0.9:
        return 'as published'
    if r.R >= 0.5:
        return 'excluded (not re-extracted)' if NO_DIVIDE else 'limit divided by response'
    return 'excluded (response < 0.5)'


w['dsign_basis'] = w.apply(basis, axis=1)
w['included'] = ~w.dsign_basis.str.startswith('excluded')
w['eirp_p90_dsign_W'] = np.where(w.dsign_basis == 're-extracted', w.eirp_p90_W * w.noise_ratio,
                        np.where(w.dsign_basis == 'as published', w.eirp_p90_W,
                        np.where(w.dsign_basis == 'limit divided by response', w.eirp_p90_W / w.R, np.nan)))
w['at_star_crossings_ok'] = w.dsign_basis.isin(['as published', 're-extracted'])

# ---- crossings (main sample, as counted in crossings_by_data_set) ----
cm = cx[cx.data_set == 'main sample'].copy()
def win_of(eb, nu):
    x = w[(w.eb == eb) & (w.nu_lo_GHz <= nu + 1e-6) & (w.nu_hi_GHz >= nu - 1e-6)]
    return x.index[0] if len(x) else None
cm['widx'] = [win_of(e, n) for e, n in zip(cm.eb, cm.nu_topo_GHz)]
assert cm.widx.notna().all(), cm[cm.widx.isna()]
cm['basis'] = w.loc[cm.widx.astype(int), 'dsign_basis'].values
keep = cm.basis == 'as published'
reext_old = cm.basis == 're-extracted'
red = cm.basis == 'limit divided by response'
exc = cm.basis.str.startswith('excluded')
n_new = int(w.loc[w.reext, 'n_new_crossings'].sum()); n_new_attr = int(w.loc[w.reext, 'n_new_attr'].sum())
C = dict(old=len(cm), old_attr=int((cm.attributed == 1).sum()), old_unattr=int((cm.attributed == 0).sum()),
         kept=int(keep.sum()), kept_attr=int((keep & (cm.attributed == 1)).sum()),
         kept_unattr=int((keep & (cm.attributed == 0)).sum()),
         reext_removed=int(reext_old.sum()), reext_new=n_new, reext_new_attr=n_new_attr,
         reduced_sep=int(red.sum()), reduced_sep_unattr=int((red & (cm.attributed == 0)).sum()),
         excluded=int(exc.sum()), excluded_unattr=int((exc & (cm.attributed == 0)).sum()))
C['new_total'] = C['kept'] + C['reext_new']
C['new_unattr'] = C['kept_unattr'] + C['reext_new'] - C['reext_new_attr']   # unvetted new crossings count unattributed
C['new_attr'] = C['kept_attr'] + C['reext_new_attr']
cm[['star', 'eb', 'nu_topo_GHz', 'T_star', 'attributed', 'basis']].to_csv(os.path.join(IN, 'dsign_crossings.csv'), index=False)

# ---- systems ----
rows = []
for _, s in sl.iterrows():
    ws = w[w.system == s.system]
    f = s.eirp90_W / ws.eirp_p90_W.min() if len(ws) and ws.eirp_p90_W.min() > 0 else 1.0
    f = max(f, 1.0)          # system processing never makes the system value deeper than its best window
    ok = ws[ws.included & np.isfinite(ws.eirp_p90_dsign_W)]
    bw = ws[ws.eb == s.best_eb]
    bw = bw.iloc[(bw.nu_lo_GHz - s.best_nu_lo_GHz).abs().argsort()[:1]] if len(bw) else bw
    best_pub_ok = bool(len(bw)) and bw.dsign_basis.iloc[0] == 'as published'
    if best_pub_ok:
        new = s.eirp90_W
    elif len(ok) and f <= 1.05:
        new = f * ok.eirp_p90_dsign_W.min()
    elif len(ok):
        # the published system value did not come from the system's deepest window (system-level processing used
        # only some windows); without that processing, do not promote another window -- no valid limit this round
        new = np.inf; ok = ok.iloc[0:0]
    else:
        new = np.inf
    b = ok.loc[ok.eirp_p90_dsign_W.idxmin()] if len(ok) else None
    t = t4[t4.system == s.system]
    clean_old = float(t.eirp_clean_W.iloc[0]) if len(t) else np.nan
    rows.append(dict(designation=s.designation, system=s.system, eirp90_published_W=s.eirp90_W, eirp90_dsign_W=new,
                     best_eb_dsign=(s.best_eb if best_pub_ok else (b.eb if b is not None else '')),
                     best_basis=('as published' if best_pub_ok else (b.dsign_basis if b is not None else 'no valid window')),
                     eirp_clean_published_W=clean_old,
                     eirp_clean_dsign_W=clean_old * new / s.eirp90_W if np.isfinite(new) else np.inf,
                     n_windows=len(ws), n_included=int(ws.included.sum())))
sy = pd.DataFrame(rows)
sy.to_csv(os.path.join(IN, 'dsign_systems.csv'), index=False)
valid = sy[np.isfinite(sy.eirp90_dsign_W)]
deep = valid.loc[valid.eirp90_dsign_W.idxmin()]

# ---- outputs ----
cols = ['star', 'system', 'eb', 'nu_lo_GHz', 'nu_hi_GHz', 'search_class', 'array', 'pb_offset_arcsec', 'R', 'R_basis'] + (['R_unrefined'] if 'R_unrefined' in w else []) + [
        'dsign_basis', 'included', 'reext', 'reext_source', 'T_star_new', 'noise_ratio', 'eirp_p90_W', 'eirp_p90_dsign_W',
        'at_star_crossings_ok']
w[cols].rename(columns={'R': 'response_at_star', 'R_basis': 'response_basis', 'eirp_p90_W': 'eirp_p90_published_W',
                        'T_star_new': 'T_star_true_position'}).to_csv(
    os.path.join(HERE, 'window_sign_response_r39.csv'), index=False, float_format='%.6g')
# r39-I: the chain-level copy above is what every generator reads (dsign_r39.py) and what zdeposit.py deposits as
# catalogues/window_sign_response.csv (the deposit tree is rebuilt by zdeposit; nothing writes into it here)
w[['eb', 'nu_lo_GHz', 'nu_hi_GHz', 'star', 'system', 'search_class', 'dsign_basis', 'included', 'reext']].to_csv(
    os.path.join(IN, 'dsign_windows_for_chance.csv'), index=False)


def sci(x, nd=1):
    m, e = f'{x:.{nd}e}'.split('e')
    return f'{m}\\times10^{{{int(e)}}}'


M = {}
# r39-I (coordinator ruling 03:40Z): the HEADLINE system summaries (systems with a valid carrier-search window,
# position-conditional systems left out: \QgNSys, \QgNinetySysMed, ...) are made by t4_clean_r39.py; the values here are
# over every system with any valid window (incl. a coarse-only one and the position-conditional ones) and carry 'All'.
vc = w.dsign_basis.value_counts()
M['XcDNWinPub'] = int(vc.get('as published', 0))
M['XcDNWinReext'] = int(vc.get('re-extracted', 0))
M['XcDNWinScaled'] = int(vc.get('limit divided by response', 0))
M['XcDNWinExcl'] = int((~w.included).sum())
M['XcDNWinNotPub'] = int((w.dsign_basis != 'as published').sum())     # r39-I: windows first read away from the star (refined R)
M['XcDNWinIncl'] = int(w.included.sum())
M['XcDNBlkReext'] = int(w[w.reext].eb.nunique())
M['XcDNBlkExcl'] = int(w[~w.included].eb.nunique())
M['XcDNStarExclAll'] = int((w.groupby('star').included.sum() == 0).sum())
M['XcDNSys'] = int(len(sy))
M['XcDNSysValidAll'] = int(len(valid))
M['XcDNSysNoValid'] = int(len(sy) - len(valid))
M['XcDMedianWAll'] = f'${sci(float(np.median(valid.eirp90_dsign_W)))}$'
M['XcDNLeFifteenAll'] = int((valid.eirp90_dsign_W <= 1e15).sum())
M['XcDDeepW'] = f'${sci(float(deep.eirp90_dsign_W))}$'
M['XcDDeepName'] = str(deep.designation)
cv = sy[np.isfinite(sy.eirp_clean_dsign_W)]
M['XcDCleanMedianWAll'] = f'${sci(float(np.nanmedian(cv.eirp_clean_dsign_W)))}$'
M['XcDCleanNLeFifteenAll'] = int((cv.eirp_clean_dsign_W <= 1e15).sum())
ee = sy[sy.designation == 'epsilon Eri'].iloc[0]
M['XcDEpsEriW'] = f'${sci(float(ee.eirp90_dsign_W))}$' if np.isfinite(ee.eirp90_dsign_W) else 'none'
M['XcDCrossOld'] = C['old']; M['XcDCrossOldAttr'] = C['old_attr']; M['XcDCrossOldUnattr'] = C['old_unattr']
M['XcDCross'] = C['new_total']; M['XcDCrossAttr'] = C['new_attr']; M['XcDCrossUnattr'] = C['new_unattr']
M['XcDCrossReextGone'] = C['reext_removed']; M['XcDCrossReextNew'] = C['reext_new']; M['XcDCrossReextNewAttr'] = C['reext_new_attr']
M['XcDCrossScaledSep'] = C['reduced_sep']; M['XcDCrossExcl'] = C['excluded']; M['XcDCrossExclUnattr'] = C['excluded_unattr']
# ---- r40-R1 macros (round 4010, prefix \\Va) ----
OUT_TEX40 = os.path.join(HERE, 'numbers/survey_numbers_round4010.tex')
V = {}
r40w = w[w.reext_source.astype(str).str.startswith('R1 r40')]
V['VaNWinReextRforty'] = int(len(r40w))
V['VaNBlkReextRforty'] = int(r40w.eb.nunique())
V['VaNWinReextAll'] = int(w.reext.sum())
V['VaNBlkReextAll'] = int(w[w.reext].eb.nunique())
aff = w.R_unrefined < 0.9 if 'R_unrefined' in w else w.R < 0.9
affr = (w.R < 0.9) | aff
V['VaNWinAffected'] = int(affr.sum())
V['VaNWinAffectedReext'] = int((affr & w.reext).sum())
V['VaNWinExclNotReext'] = int((w.dsign_basis == 'excluded (not re-extracted)').sum())
V['VaNWinExclLowR'] = int((w.dsign_basis == 'excluded (response < 0.5)').sum())
V['VaNWinFitPos'] = int(w.reext_source.astype(str).str.contains('fitted position').sum())
V['VaNCrossNewReext'] = C['reext_new']
V['VaNCrossNewReextAttr'] = C['reext_new_attr']
V['VaNSysValidAll'] = int(len(valid))
with open(OUT_TEX40, 'w') as fh:
    fh.write('% round 4010 (R1 r40): re-extraction of sign-affected windows -- generated by t7_dsign_r39.py (branch r1); do not edit\n')
    for k, v in V.items():
        fh.write(f'\\newcommand{{\\{k}}}{{{v}}}\n')
os.makedirs(os.path.dirname(OUT_TEX), exist_ok=True)
with open(OUT_TEX, 'w') as fh:
    fh.write('% round 3981 (T7 r39): decision D-SIGN on the main sample -- generated by t7_dsign_r39.py; do not edit\n')
    for k, v in M.items():
        fh.write(f'\\newcommand{{\\{k}}}{{{v}}}\n')
json.dump(dict(macros=M, crossings=C), open(os.path.join(IN, 'dsign_summary.json'), 'w'), indent=1, default=str)
print(f'wrote {OUT_TEX}: {len(M)} macros')
if '-v' in sys.argv:
    print(json.dumps(dict(macros=M, crossings=C), indent=1, default=str))
