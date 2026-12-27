#!/usr/bin/env python3
"""r55-C: Table 6 rows (Eq. 2 inputs) for HIP 10679 (coarse-only) and van Maanen's Star (best of 4 windows), r54 L conventions
(l_r54.py l.464-473): E_trig = 4 pi d^2 x 5 sigma x dnu; m_w = m6 c6; K = UL A C / (E_trig m_w); UL = Table 6 coherence rule (c_coh_r55)."""
import csv, gzip, math
import pandas as pd
B = '<work>/SETI/review_r55/results/C/'
PC = 3.0856775814913673e16
CO = pd.read_csv(B + 'coarse61_coh_windows.csv').set_index('key')
W = pd.read_csv(B + 'hyd/coarse_window_limits_c55.csv.gz').set_index('key')
V = pd.read_csv(B + 'hyd/vma_window_limits_c55.csv').set_index('key')
# product values (hyd result.json of each window: distance_pc, rms_combined_mJy, primary_beam_atten; copied 27 Dec)
P = {'HIP10679|A002_Xa95c04_X14cd|232.136361': dict(system='HIP 10679', d=39.634362087368274, rms=0.48616621643304825, A=0.9997590714928782, row=W, cokey='HIP10679|A002_Xa95c04_X14cd|232.136361'),
     'Wolf 28|A002_X9f2ff8_X25b0|225.132812': dict(system="van Maanen's Star (Wolf 28)", d=4.314436111908938, rms=0.3515707212500274, A=0.9999877136581806, row=V, cokey='Wolf 28|A002_X9f2ff8_X25b0|225.132812|vma')}
out, bad = [], []
for k, p in P.items():
    r = p['row'].loc[k]; c = CO.loc[p['cokey']]
    dnu = abs(float(r.chan_width_Hz))
    et = 4 * math.pi * (p['d'] * PC) ** 2 * 5 * p['rms'] * 1e-29 * dnu
    mw = r.m6 * r.c6
    K = c.ul * p['A'] * c.C / (et * mw)
    row = dict(system=p['system'], d_pc=round(p['d'], 2), nu_GHz=round((r.nu_lo_GHz + r.nu_hi_GHz) / 2, 2), sigma_mJy=round(p['rms'], 3),
               m_w=round(mw, 2), K=round(K, 2), A_beam=round(p['A'], 3), coherence=round(c.C, 2), coh_class=c.cls, ul_table_W='%.2g' % c.ul)
    # check: Eq. (2) from the PRINTED inputs
    e2 = 4 * math.pi * (row['d_pc'] * PC) ** 2 * 5 * row['sigma_mJy'] * 1e-29 * dnu * row['m_w'] * row['K'] / (row['A_beam'] * row['coherence'])
    row['eq2_printed_W'] = '%.3g' % e2; row['eq2_over_ul'] = round(e2 / c.ul, 3)
    print(row)
    if abs(e2 / c.ul - 1) > 0.03:
        bad.append(k)
    out.append(row)
with open(B + 'tab_coarse_rows_c55.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
print('FAIL' if bad else 'ok: Eq.(2) from printed inputs within 3 % of ul_table_W', bad)
