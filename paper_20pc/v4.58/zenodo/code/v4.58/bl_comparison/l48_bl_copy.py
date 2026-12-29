#!/usr/bin/env python3
"""v4.58 L L48-8: Breakthrough Listen like for like. Threshold power against threshold power at a common S/N of 5 (this survey's
detection threshold; Fig. 1 already rescales other searches to it). Ours = power of a steady tone filling one channel of the
limit-setting window that just reaches T = 5 at the star, after the primary-beam response and the coherence:
    E_thr = 4 pi d^2 * 5 * sigma_bar * dnu / (A * C)        (no m_w, no K)
Breakthrough Listen = Price et al. (2020) EIRP_min (S/N 10, 50 pc) scaled to the star's distance (t4_context_r39 cm_best,
the deepest receiver) times 5/10. Factor = median over the main-sample stars with a fine-channel limit.
Writes results/L/bl_threshold_L.csv and bl_threshold_L.json. Also draws Fig. 8 on that basis (code/L/l48_fig8.py)."""
import csv, json, math, os
import numpy as np
R48 = '<work>/SETI/review_r48'
OUT = os.path.join(R48, 'results', 'L')
CH = '<work>/SETI/r47build/i47/chain'
PC = 3.0856775814913673e16
SNR_OURS, SNR_BL, SNR_COMMON = 5.0, 10.0, 5.0
BLCH = 2.79                                     # Price et al. 2020 channel width (Hz)
T6 = {r['system']: r for r in csv.DictReader(open(os.path.join(OUT, 'table6_extra_L.csv')))}
SL = {r['system']: r for r in csv.DictReader(open(os.path.join(OUT, 'system_limits_L.csv')))}
CX = json.load(open(os.path.join(CH, 't4_context_r39.json')))
rows = []
for r in CX['multiband']:
    if r['alma_kind'] != 'carrier':
        continue
    t = T6.get(r['system'])
    assert t is not None, r['system']
    d = 1.0 / float(t['au_arcsec'])
    etrig = 4 * math.pi * (d * PC) ** 2 * SNR_OURS * float(t['sigma_mJy']) * 1e-29 * float(t['dnu_kHz']) * 1e3
    ethr = etrig / (min(float(t['A']), 1.0) * float(t['C'])) * SNR_COMMON / SNR_OURS
    bl = {b: v * SNR_COMMON / SNR_BL for b, v in r['cm_eirp'].items()}
    blb = min(bl.values())
    ul = float(SL[r['system']]['ul_nom_W'])
    chw = float(t['dnu_kHz']) * 1e3
    rows.append(dict(star=r['star'], system=r['system'], dist_pc=d, nu_GHz=float(t['nu_GHz']), chan_Hz=chw,
                     ours_thr_W=ethr, ours_ul_W=ul, ul_over_thr=ul / ethr, bl_thr_W=blb, bl_bands=';'.join(sorted(bl)),
                     bl_thr_by_band=json.dumps(bl), ratio_thr=ethr / blb, ratio_old=ul / (2 * blb),
                     chan_ratio=chw / BLCH, resid=(ethr / blb) / math.sqrt(chw / BLCH)))
with open(os.path.join(OUT, 'bl_threshold_L.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, list(rows[0])); w.writeheader(); w.writerows(rows)
rt = np.array([x['ratio_thr'] for x in rows]); ro = np.array([x['ratio_old'] for x in rows])
rs = np.array([x['resid'] for x in rows]); cr = np.array([x['chan_ratio'] for x in rows])
J = dict(n=len(rows), common_snr=SNR_COMMON, ratio_thr_med=float(np.median(rt)), ratio_thr_min=float(rt.min()), ratio_thr_max=float(rt.max()),
         ratio_old_med=float(np.median(ro)), ul_over_thr_med=float(np.median([x['ul_over_thr'] for x in rows])),
         sqrt_chan_med=float(np.median(np.sqrt(cr))), chan_ratio_med=float(np.median(cr)), resid_med=float(np.median(rs)),
         resid_min=float(rs.min()), resid_max=float(rs.max()))
json.dump(J, open(os.path.join(OUT, 'bl_threshold_L.json'), 'w'), indent=1)
print(json.dumps(J, indent=1))
