#!/usr/bin/env python3
"""r40-R2 follow-up: configuration records for the bright-star windows of r39-T5 (alpha Cen A/B, Sirius A, Vega,
Fomalhaut; sign-corrected extraction at the orbit/Hipparcos position, products on hyd r39/T5/targets/<dir>/products),
in the format of r2_config.py, so that r2_inj.py / r2_fit.py run on them unchanged.

Inputs (r39-T5 records): collect_t5.json (per-window product record incl. v_bary, v_sys, target_dir),
limits_t5_windows.csv (the applied terms: eirp90_W = EIRP_min x mult / eta_beam / eta_smear x (1 + decor optimism)),
mask_t5.json (the survey's mask rule run over the bright-star islands: +-50 km/s about each transition, star frame).
E_unit = eirp90_W / mult; eta_decor = 1 / (1 + decor_o).
Usage: r2b_t5cfg.py COLLECT.json LIMITS.csv MASK.json HYD_T5_ROOT OUT.json
"""
import csv, json, sys

COL, LIM, MASK, ROOT, OUT = sys.argv[1:6]
C_KMS = 299792.458
rows = {(r['eb'], r['stem']): r for r in json.load(open(COL))['rows']}
lim = list(csv.DictReader(open(LIM)))
mask = json.load(open(MASK))
iv = sorted((m['f'] * (1 - 50.0 / C_KMS), m['f'] * (1 + 50.0 / C_KMS)) for m in mask.values())
merged = []
for a, b in iv:
    if merged and a <= merged[-1][1]:
        merged[-1][1] = max(merged[-1][1], b)
    else:
        merged.append([a, b])
best = {}
for r in lim:
    if r['star'] not in best or float(r['eirp90_W']) < float(best[r['star']]['eirp90_W']):
        best[r['star']] = r
out = {}
for j, r in enumerate(lim):
    c = rows[(r['eb'], r['stem'])]
    lo, hi = sorted([float(r['f_lo_GHz']), float(r['f_hi_GHz'])])
    key = 'T5|%s|%s|%s' % (r['star'], r['eb'], r['stem'])
    out[key] = dict(i=50000 + j, key=key, star=r['star'], system=r['system'], target_id=r['star_key'], eb=r['eb'],
                    nu_lo_GHz=lo, nu_hi_GHz=hi, array=r['array'], band=int(float(r['band'])),
                    chan_width_Hz=float(r['chan_Hz']), dist_pc=float(r['dist_pc']), window_use='T5 sign-corrected',
                    included=1, search_class=r['search_class'], response_at_star=1.0,
                    eirp_p90_W_dsign=float(r['eirp90_W']), eirp_p90_W_cat=float(r['eirp90_W']),
                    p90_mult_adopted=float(r['mult']), eta_px=1.0, eta_smear=float(r['eta_smear']),
                    eta_beam=float(r['eta_beam']), eta_decor=1.0 / (1.0 + float(r['decor_o'])), decor_basis='matched',
                    completeness_basis='class factor', unmasked_fraction_cat=None, N=int(float(r['n_chan_avg'] or 1)),
                    v_bary_kms=c['v_bary_kms'], v_sys_kms=c['v_sys_kms'],
                    stem='%s/%s/products/%s' % (ROOT, c['target_dir'], r['stem']), product_host='hyd',
                    product_reason='', rms_ratio=1.0, best_window=(best[r['star']] is r), position_conditional=0,
                    system_window_use='T5', T_star_record=float(r['T_star']), n_cross_record=int(float(r['n_cross'])))
json.dump(dict(windows=out, mask_intervals=merged), open(OUT, 'w'), indent=0)
print(len(out), 'T5 windows;', len(merged), 'mask intervals;', sum(w['best_window'] for w in out.values()), 'best')
