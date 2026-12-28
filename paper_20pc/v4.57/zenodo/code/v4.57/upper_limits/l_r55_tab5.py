#!/usr/bin/env python3
r"""r55-L loop-1 (C55-R3): per-system 'all windows' Band 6 effective width and q for Table 5 (60 fine systems) + Table 6 rows
(coarse-only incl. van Maanen and HIP 10679); check that rounded printed values reproduce the all-83 numbers; coarse-window counts.
Reads results/L/cover_systems_L55.csv (l_r55.py) + results/L/base/cover_systems_L54.csv (fine-only per-system values) and C's window CSV.
Writes results/L/tab5_allwin_L55.csv, results/L/survey_numbers_round5541.tex, macros_L_tab5.json.
Run: python3 -B code/L/l_r55_tab5.py"""
import csv, gzip, json, math, collections
import numpy as np
from scipy.optimize import brentq
R = '<work>/SETI/review_r55/results/'
S = list(csv.DictReader(open(R + 'L/cover_systems_L55.csv')))
F0 = {r['system']: r for r in csv.DictReader(open(R + 'L/base/cover_systems_L54.csv'))}
LIM = {r['system']: r['ul_table_W'] for r in F0.values()}
J = json.load(open(R + 'L/l55.json'))
rows, MAC, FAIL = [], {}, []


def ck(l, ok, d=''):
    print('  [%s] %s %s' % ('ok' if ok else 'FAIL', l, d)); FAIL.extend([] if ok else [l])


def f95(q):
    q = np.array(q)
    g = lambda f: np.sum(np.log1p(-f * q)) - math.log(0.05)
    return brentq(g, 1e-9, 1 - 1e-12) if g(1 - 1e-12) < 0 else float('nan')


for r in S:
    I, I6, W = float(r['I']), float(r['I6']), float(r['W'])
    f = F0.get(r['system'])
    rows.append(dict(system=r['system'], sample=r['sample'], table='5' if r['sample'] == 'fine' else '6',
                     ul_table_W=LIM.get(r['system'], ''), all_GHz_fine_only=f['width_all_GHz'] if f else '', B6_fine_only=f['intq_B6_GHz'] if f else '',
                     q_fine_only=f['q_mean'] if f else '', all_GHz_allwin='%.2f' % W, B6_allwin='%.2f' % I6, q_allwin='%.2f' % (I / W if W else 0),
                     B6_allwin_exact=round(I6, 5), q_allwin_exact=round(I / W if W else 0, 5), B6_added_by_coarse=round(I6 - (float(f['intq_B6_GHz']) if f else 0), 4) if f else ''))
rows.sort(key=lambda x: (x['table'], float(x['ul_table_W']) if x['ul_table_W'] else 9e99))
with open(R + 'L/tab5_allwin_L55.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, list(rows[0])); w.writeheader(); w.writerows(rows)
P = J['pop55']['all']
for nd in (2, 3):
    I6r = [round(x['B6_allwin_exact'], nd) for x in rows]; qr = [round(x['q_allwin_exact'], nd) for x in rows]
    lam = sum(I6r) / 64; Pn = float(np.prod([1 - x / 64 for x in I6r])); fr = f95([x for x in qr if x > 0])
    print('  rounded %d dp: lam %.4f (exact %.4f) P %.4f (%.4f) f95 %.4f (%.4f)' % (nd, lam, P['lam6'], Pn, P['P6'], fr, P['f95']))
    if nd == 2:
        ck('2 dp printed values reproduce the printed all-83 numbers (2.0 / 12 %% / 12 %%)', '%.1f' % lam == '%.1f' % P['lam6'] and round(100 * Pn) == round(100 * P['P6']) and round(100 * fr) == round(100 * P['f95']),
           '%.1f %.0f %.0f' % (lam, 100 * Pn, 100 * fr))
        R2 = (lam, Pn, fr)
fine = [x for x in rows if x['table'] == '5']
add6 = sum(x['B6_added_by_coarse'] for x in fine)
ck('60 fine systems', len(fine) == 60, len(fine))
cs = P['coarse_share_lam6']
# ---- coarse window counts (Table 1 / Table 3)
C55 = list(csv.DictReader(gzip.open(R + 'C/hyd/coarse_window_limits_c55.csv.gz', 'rt')))
dupTWA = sum(1 for r in C55 if r['key'].startswith('TWA 3A [576064]'))   # r52 duplicate star entry (same EB/windows as TWA 3A 696000)
n_fine_sys = len(C55) - dupTWA          # TWA 3A listed twice in the record config (r52 duplicate rule)
n_low22, n_vma, n_g272b = 532, 3, 4
T1 = n_low22 + n_fine_sys + n_vma
T3 = (n_low22 - n_g272b) + n_fine_sys + n_vma
ck('record Table 1 v4.54 1,256 = 532 + 724 (C config 726 - 2 TWA 3A duplicate rows)', n_low22 + n_fine_sys == 1256, n_fine_sys)
fmt = lambda x: '{:,}'.format(x)
for k, v, mean in [('BlTabFiveBSixAdded', '%.0f' % add6, 'Band 6 effective width at 1e15 W added by the coarse windows of the 60 fine-channel systems (GHz)'),
                   ('BlTabFiveExpAdded', '%.2f' % (add6 / 64), 'expected Band 6 detections those windows add'),
                   ('BlAllCoarseShareWord', 'nearly three-quarters' if 0.70 <= cs < 0.75 else '%.0f per cent' % (100 * cs), 'share of the all-83 expectation from coarse windows, in words'),
                   ('BlTabRoundDp', 'two', 'decimal places of the Band 6 and q columns that reproduce the all-83 numbers'),
                   ('BlCoarseWinTabOne', fmt(T1), 'Table 1 first row, coarse windows: 532 (22 coarse-only systems) + 724 (fine-channel systems incl. HIP 10679) + 3 (van Maanen, newly extracted)'),
                   ('BlCoarseWinTabThree', fmt(T3), 'Table 3 coarse windows compared with blank sky: Table 1 minus the 4 G 272-61B windows read at the companion position'),
                   ('BlCoarseWinFineSys', fmt(n_fine_sys), 'coarse windows of the fine-channel systems (incl. HIP 10679)'),
                   ('BlCoarseWinVma', str(n_vma), "van Maanen's Star windows added"),
                   ('BlCoarseWinGTwo', str(n_g272b), 'G 272-61B windows (companion position, response < 0.5) not compared')]:
    MAC[k] = dict(value=v, meaning=mean, source='l_r55_tab5.py')
with open(R + 'L/survey_numbers_round5541.tex', 'w') as fh:
    fh.write('%% GENERATED by review_r55/code/L/l_r55_tab5.py (run 5541, C55-R3) -- do not hand-edit\n')
    for k, d in MAC.items():
        fh.write('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%% %s\n' % (k, k, d['value'], d['meaning'][:150]))
json.dump(MAC, open(R + 'L/macros_L_tab5.json', 'w'), indent=1)
print({k: d['value'] for k, d in MAC.items()}); print('checks failed:', FAIL or 'none')
