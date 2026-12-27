#!/usr/bin/env python3
r"""fig10_r53.py -- r53-FIG (FIG53-4): fig10_r52.py reading results/FIG/blresp_r53.csv (env R53_BLRESP): kappa CrB = option-A
window (threshold power and window-centre frequency); Breakthrough Listen points unchanged (Z: common S/N 5).
fig10_r52.py -- r52-FIG (FIG52-2, AS-6): Fig. 10 = record r48fig_l48_fig8.py with OUR filled points drawn WITH the
spectral response (the mean share of a carrier's power in its peak channel), values from r52-L results/L/blresp_L.csv
Run in the fig_r52 shadow (CHAIN_DIR) like the record script.  Writes figures/bl_threshold_v52.pdf.
No new number: check = median of ours_thr_resp_W / lowest BL threshold equals L's ratio_resp median (\QlBlRatioResp)."""
import csv, json, os, sys
import numpy as np
CHAIN = os.environ.get('CHAIN_DIR', os.getcwd())
sys.path.insert(0, CHAIN)
import figs_r38 as F                         # noqa: E402
import matplotlib.pyplot as plt              # noqa: E402
ROWS = list(csv.DictReader(open('<work>/SETI/review_r48/results/L/bl_threshold_L.csv')))
RESP = {r['system']: r for r in csv.DictReader(open(os.environ['R53_BLRESP']))}
ARE = F.numval(F.tv('AreciboW'))
F.style()
CEN = {'GBT_L': 1.5, 'GBT_S': 2.3, 'Parkes_10cm': 3.0}
assert {r['system'] for r in ROWS} == set(RESP), 'blresp and record BL rows differ'
fig, a = plt.subplots(figsize=(3.4, 3.0))
ratios = []
for r in ROWS:
    q = RESP[r['system']]
    if r['system'] != 'kap CrB':
        assert abs(float(q['ours_thr_ideal_W']) / float(r['ours_thr_W']) - 1) < 1e-9, r['system']   # same ideal power as record
    ours = float(q['ours_thr_resp_W'])
    bl = json.loads(r['bl_thr_by_band'])
    xb = [CEN[b] for b in sorted(bl)]; yb = [bl[b] for b in sorted(bl)]
    nu = float(q['nu_GHz_r53']) if q.get('nu_GHz_r53') else float(r['nu_GHz'])
    a.plot([min(xb), nu], [min(yb), ours], color=F.LGREY, lw=0.5, zorder=1)
    a.plot(xb, yb, 'o', mfc='white', mec=F.BLACK, ms=3, mew=0.6, zorder=2)
    a.plot([nu], [ours], 'o', color=F.BLUE, ms=3.2, zorder=3)
    ratios.append(ours / min(yb))
med = float(np.median(ratios))
F.ck('R53 median ratio with response = blresp_r53 ratio_resp median (%.4g)' % med,
     abs(med / float(np.median([float(q['ratio_resp']) for q in RESP.values()])) - 1) < 1e-9, '%.4g' % med)
a.plot([], [], 'o', mfc='white', mec=F.BLACK, ms=3, label='Breakthrough Listen (Price+20)')
a.plot([], [], 'o', color=F.BLUE, ms=3, label='this survey, with channel response')
a.axhline(ARE, color=F.BLACK, ls=':', lw=0.7)
a.text(1.1, ARE * 1.25, 'Arecibo radar', fontsize=6.8, ha='left', va='bottom')
a.set_xscale('log'); a.set_yscale('log'); a.set_xlim(1.0, 600)
a.set_xlabel('frequency (GHz)')
a.set_ylabel('EIRP at the detection threshold (W)')
a.legend(loc='upper left', fontsize=6.8)
fig.tight_layout()
F.save(fig, 'bl_threshold_v53.pdf', width='col')
print('fig10_r53: %d stars, median ratio %.4g' % (len(ROWS), med), 'FAIL' if F.FAIL else 'OK', F.FAIL)
sys.exit(1 if F.FAIL else 0)
