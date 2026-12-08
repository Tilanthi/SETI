#!/usr/bin/env python3
"""r40-R2 step 1: one configuration record per Class A window (JSON), the input of the injection runs.

Joins: window table (window_sign_response.csv; window_use/included), spectral_windows.csv (array, band, ids),
class_A_limits.csv (applied terms: p90_mult_adopted, eta_*; eirp_p90_W as published), window_products.csv (product
of record; products from astra-climate were copied under ./climate_products with their full path), the A2 catalogue
rows (n_chan_avg = online channel averaging N), unmask_r26.json (v_bary, v_sys of every window; the attribution mask
as disjoint stellar-frame intervals), system_limits_at_star.csv (the best window and position-conditional flag of
every system).
Usage: r2_config.py DEP_DIR WINDOW_PRODUCTS.csv CAT_ROWS.csv UNMASK.json LOCAL_CLIMATE_ROOT OUT.json
"""
import json, os, sys
import numpy as np, pandas as pd

DEP, WP, CR, UM, CLROOT, OUT = sys.argv[1:7]
w = pd.read_csv(os.path.join(DEP, 'catalogues/window_sign_response.csv'))
sw = pd.read_csv(os.path.join(DEP, 'catalogues/spectral_windows.csv'))
CLS = os.environ.get('R2_CLASS', 'A')          # r40-R2 follow-up: 'B' = the coarse windows (class_B_limits.csv)
ca = pd.read_csv(os.path.join(DEP, 'sensitivity/class_%s_limits.csv' % CLS))
sl = pd.read_csv(os.path.join(DEP, 'sensitivity/system_limits_at_star.csv'))
wp = pd.read_csv(WP).set_index('i')
cr = pd.read_csv(CR)
um = json.load(open(UM))
UW = um['windows']
assert len(UW) == len(sw)
out = {}
for i, r in w.iterrows():
    if r.search_class != CLS:
        continue
    s = sw.loc[i]
    # class_A_limits row: same target, block and band edge
    m = ca[(ca.target_id == s.target_id) & (ca.eb == r.eb) & ((ca.nu_lo_GHz - s.nu_lo_GHz).abs() < 1e-5)]
    assert len(m) == 1, (i, r.star, r.eb, len(m))
    c = m.iloc[0]
    q = cr[(cr.eb == r.eb) & ((cr.flo_GHz - s.nu_lo_GHz).abs() < 1e-5) & (cr.search_class == CLS)]
    if len(q) > 1 and (q.star_name == r.star).sum() == 1:
        q = q[q.star_name == r.star]
    assert len(q) >= 1 and q.n_chan_avg.nunique() == 1, (i, r.star, r.eb, len(q))
    u = UW[i]
    assert u['eb'] == r.eb and abs(u['nu_lo_GHz'] - s.nu_lo_GHz) < 1e-5
    p = wp.loc[i] if i in wp.index else None
    stem = '' if p is None or not isinstance(p['stem'], str) else p['stem']
    if p is not None and p['host'] == 'climate' and stem:
        stem = os.path.join(CLROOT, stem.lstrip('/'))
    b = sl[sl.system == r.system]
    best = bool(len(b) and b.iloc[0].best_eb == r.eb and abs(b.iloc[0].nu_lo_GHz - s.nu_lo_GHz) < 1e-5)
    key = '%s|%s|%.6f' % (s.target_id, r.eb, s.nu_lo_GHz)
    out[key] = dict(
        i=int(i), key=key, star=r.star, system=r.system, target_id=s.target_id, eb=r.eb,
        nu_lo_GHz=float(s.nu_lo_GHz), nu_hi_GHz=float(s.nu_hi_GHz), array=s['array'], band=int(s.band),
        chan_width_Hz=float(s.chan_width_Hz), dist_pc=float(s.dist_pc), window_use=r.window_use,
        included=int(r.included), response_at_star=float(r.response_at_star) if np.isfinite(r.response_at_star) else None,
        eirp_p90_W_dsign=float(r.eirp_p90_W) if np.isfinite(r.eirp_p90_W) else None,
        eirp_p90_W_cat=float(c.eirp_p90_W), p90_mult_adopted=float(c.p90_mult_adopted),
        eta_px=float(c.eta_px_retained), eta_smear=float(c.eta_smear_adopted), eta_beam=float(c.eta_beam_retained),
        eta_decor=float(c.eta_decor_retained), decor_basis=c.decor_basis, completeness_basis=c.completeness_basis,
        unmasked_fraction_cat=float(c.unmasked_fraction), N=int(q.iloc[0].n_chan_avg or 1),
        v_bary_kms=u.get('v_bary_kms'), v_sys_kms=u.get('v_sys_kms'),
        stem=stem, product_host=(str(p['host']) if p is not None else ''), product_reason=(p['reason'] if p is not None and isinstance(p['reason'], str) else ''),
        rms_ratio=(float(p['rms_ratio']) if p is not None and np.isfinite(p['rms_ratio']) else None),
        best_window=best, position_conditional=int(b.iloc[0].position_conditional) if len(b) else None,
        system_window_use=(b.iloc[0].window_use if len(b) else None))
def _d(o):
    if hasattr(o, 'item') and getattr(o, 'size', 1) == 1:
        return o.item()
    raise TypeError('%r %s' % (type(o), str(o)[:200]))


json.dump(dict(windows=out, mask_intervals=um['mask_intervals']), open(OUT, 'w'), indent=0, default=_d)
W = pd.DataFrame(out.values())
print(len(W), 'Class A windows;', W.groupby(['window_use']).size().to_dict())
print('N:', W.N.value_counts().to_dict(), '; no stem:', int((W.stem == '').sum()), '; best windows:', int(W.best_window.sum()))
print('no frame:', int(W.v_bary_kms.isna().sum()), W[W.v_bary_kms.isna()][['star', 'eb', 'window_use']].to_string())
