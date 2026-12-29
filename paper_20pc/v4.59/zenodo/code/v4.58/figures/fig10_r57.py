#!/usr/bin/env python3
r"""fig10_r57.py -- r57 FIG (note order): fig10_r54 with the y label "EIRP at the detection threshold (W)" -> "threshold power (W)" (§6.2 wording); argv check = old label/name. Was: r54-FIG (FIG54-2; C54-BL, C54-12): fig10_r53.py with
  (1) every Breakthrough Listen threshold divided by s_bar = mean of sinc^2(u) over u ~ U(-1/2, 1/2) (Choza et al. 2024 Eq. 5:
      unwindowed fine channels), so both sides count the power left in the peak channel averaged over the carrier's position;
  (2) our 51 Eri point x 0.73 / g4 (its limit window averages N = 4 native channels; g4 = L kernel_L54.json peak_mean_uniform).
Every other input as fig10_r53 (blresp_r53.csv, record BL rows).  Check: median ratio = REIMPL median_new (within 0.1 per cent).
Run in the fig_r54 shadow (CHAIN_DIR).  Writes figures/bl_threshold_v54.pdf."""
import csv, json, os, sys
import numpy as np
CHAIN = os.environ.get('CHAIN_DIR', os.getcwd())
sys.path.insert(0, CHAIN)
import figs_r38 as F                         # noqa: E402
import matplotlib.pyplot as plt              # noqa: E402
R54 = '<work>/SETI/review_r54'
ROWS = list(csv.DictReader(open('<work>/SETI/review_r48/results/L/bl_threshold_L.csv')))
RESP = {r['system']: r for r in csv.DictReader(open(os.environ['R53_BLRESP']))}
KER = json.load(open(os.path.join(R54, 'results', 'L', 'kernel_L54.json')))
REI = json.load(open(os.path.join(R54, 'results', 'REIMPL', 'reimpl_kernel_bl_r54.json')))
G4 = float(KER['per_N']['4']['peak_mean_uniform'])
u = np.linspace(-0.5, 0.5, 200001)
SBAR = float(np.trapezoid(np.sinc(u) ** 2, u))   # np.sinc(x) = sin(pi x)/(pi x)
OLD51 = 0.73
ARE = F.numval(F.tv('AreciboW'))
F.style()
CEN = {'GBT_L': 1.5, 'GBT_S': 2.3, 'Parkes_10cm': 3.0}
assert {r['system'] for r in ROWS} == set(RESP), 'blresp and record BL rows differ'
assert abs(SBAR - 0.7737) < 5e-4 and abs(G4 - 0.8634) < 5e-4, (SBAR, G4)
fig, a = plt.subplots(figsize=(3.4, 3.0))
ratios, out = [], []
for r in ROWS:
    q = RESP[r['system']]
    ours = float(q['ours_thr_resp_W'])
    if r['system'] == '51 Eri':
        ours *= OLD51 / G4
    bl = {b: v / SBAR for b, v in json.loads(r['bl_thr_by_band']).items()}
    xb = [CEN[b] for b in sorted(bl)]; yb = [bl[b] for b in sorted(bl)]
    nu = float(q['nu_GHz_r53']) if q.get('nu_GHz_r53') else float(r['nu_GHz'])
    a.plot([min(xb), nu], [min(yb), ours], color=F.LGREY, lw=0.5, zorder=1)
    a.plot(xb, yb, 'o', mfc='white', mec=F.BLACK, ms=3, mew=0.6, zorder=2)
    a.plot([nu], [ours], 'o', color=F.BLUE, ms=3.2, zorder=3)
    ratios.append(ours / min(yb))
    out.append(dict(system=r['system'], nu_GHz=nu, ours_W=ours, bl_lowest_W=min(yb), ratio=ours / min(yb)))
med = float(np.median(ratios))
F.ck('R54 median ratio = REIMPL median_new %.6g (got %.6g)' % (REI['BL']['median_new'], med),
     abs(med / REI['BL']['median_new'] - 1) < 1e-3, '%.6g' % med)
rei = {x['system']: x['new'] for x in REI['BL']['per_star']}
for x in out:
    F.ck('R54 per-star ratio %s' % x['system'], abs(x['ratio'] / rei[x['system']] - 1) < 2e-3, '%.5g/%.5g' % (x['ratio'], rei[x['system']]))
a.plot([], [], 'o', mfc='white', mec=F.BLACK, ms=3, label='Breakthrough Listen (Price+20)')
a.plot([], [], 'o', color=F.BLUE, ms=3, label='this survey')
a.axhline(ARE, color=F.BLACK, ls=':', lw=0.7)
a.text(1.1, ARE * 1.25, 'Arecibo radar', fontsize=6.8, ha='left', va='bottom')
a.set_xscale('log'); a.set_yscale('log'); a.set_xlim(1.0, 600)
a.set_xlabel('frequency (GHz)')
CHECK = 'check' in sys.argv[1:]
a.set_ylabel('EIRP at the detection threshold (W)' if CHECK else 'threshold power (W)')
a.legend(loc='upper left', fontsize=6.8)
fig.tight_layout()
F.save(fig, 'bl_threshold_check_v54.pdf' if CHECK else 'bl_threshold_v57.pdf', width='col')
json.dump(dict(sbar=SBAR, g4=G4, median=med, rows=out), open(os.path.join('<work>/SETI/review_r57/results/FIG', 'fig10_r57%s.json' % ('_check' if CHECK else '')), 'w'), indent=1)
print('fig10_r54: %d stars, s_bar %.5f, g4 %.5f, median ratio %.6g' % (len(ROWS), SBAR, G4, med), 'FAIL' if F.FAIL else 'OK', F.FAIL)
sys.exit(1 if F.FAIL else 0)
