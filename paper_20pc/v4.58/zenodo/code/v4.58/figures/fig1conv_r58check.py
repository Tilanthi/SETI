#!/usr/bin/env python3
r"""fig1conv_r57.py -- r57 FIG (\Zo 5770), FIG57-1/2: convention factor between Fig. 1(a) points (90 % limits) and nominal
S/N thresholds (Margot+23 S/N 10, Mason+25 S/N 5).  Inputs: printed v4.56 Tables 6 and 7 (m_w, K) in r56build/push_v456 (read-only);
Usage: python3 fig1conv_r57.py   (writes results/FIG/fig1conv_r58check.json, fig1conv_rows_r58check.csv, survey_numbers_round5770.tex, macros_FIG.json)
"""
import csv, json, os, re, statistics as st
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(HERE)); RES = os.path.join(R, 'results', 'FIG')
PUSH = '<work>/SETI/r56build/push_v456'
def rows(fn, ncol_mw, ncol_k, ncol_a, ncol_c):
    out = []
    for ln in open(os.path.join(PUSH, fn)):
        if '&' not in ln or ln.lstrip().startswith(('System', 'Star', ' &', '&')) or '\\multicolumn' in ln: continue
        c = [x.strip() for x in ln.split('\\\\')[0].split('&')]
        try: out.append(dict(name=c[0], mw=float(c[ncol_mw]), K=float(c[ncol_k]), A=float(c[ncol_a]), C=float(c[ncol_c])))
        except ValueError: pass
    return out
fine = rows('tab_persys_v56w_a.tex', 7, 8, 9, 10) + rows('tab_persys_v56w_b.tex', 7, 8, 9, 10)
coarse = rows('tab_coarse_v56w.tex', 4, 5, 6, 7)
L57 = os.path.join(R, 'results', 'L', 'tab_coarse_rows_L58.csv')
if os.path.exists(L57):   # r57: coarse m_w, K, A, C from L's recomputed Table 7 rows (C57-AVG-B, C57-G272)
    coarse = [dict(name=r['system'], mw=float(r['m_w']), K=float(r['K']), A=float(r['A_beam']), C=float(r['coherence'])) for r in csv.DictReader(open(L57))]
    assert len(coarse) == 27, len(coarse)
assert len(fine) == 60, len(fine)
for r in fine: r['cls'] = 'fine'
for r in coarse: r['cls'] = 'coarse'
allr = fine + coarse
def summ(v):
    v = np.array(v); return dict(n=len(v), median=float(np.median(v)), min=float(v.min()), max=float(v.max()),
                                 p05=float(np.percentile(v, 5)), p95=float(np.percentile(v, 95)))
out = {}
for lab, rr in (('fine', fine), ('coarse', coarse), ('all', allr)):
    km = [r['K'] * r['mw'] for r in rr]
    out[lab] = {'Kmw_vs_SN5': summ(km), 'Kmw_over2_vs_SN10': summ([x / 2 for x in km]),
                'full_vs_SN5_KmwoverAC': summ([r['K'] * r['mw'] / (r['A'] * r['C']) for r in rr]),
                'n_mw_lt_2.5': sum(r['mw'] < 2.5 for r in rr)}
# cross-check with record thresholds (fine): thr_ideal * K mw /(A C) should be the limit; check ratio thr_resp/thr_ideal
thr = {r['system']: r for r in csv.DictReader(open('<work>/SETI/review_r56/results/FIG/fig1a_thr_resp_r53.csv'))}
out['record_peakchannel_factor'] = sorted(set(round(float(r['factor']), 4) for r in thr.values()))
out['note'] = 'K*m_w = convention part (A, C are physical losses any search of the same data carries).'
json.dump(out, open(os.path.join(RES, 'fig1conv_r58check.json'), 'w'), indent=1)
with open(os.path.join(RES, 'fig1conv_rows_r58check.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=['cls', 'name', 'mw', 'K', 'A', 'C']); w.writeheader(); w.writerows(allr)
print(json.dumps(out, indent=1))
# group split by averaging (m_w < 2.5 = the averaged-channel windows, CL-R1.2 '15 systems m_w 1.9-2.4')
g2 = [r['K'] * r['mw'] for r in allr if r['mw'] < 2.5]; g1 = [r['K'] * r['mw'] for r in allr if r['mw'] >= 2.5]
out['groups'] = {'avg_mw_lt_2.5': summ(g2), 'unavg_mw_ge_2.5': summ(g1),
                 'avg_names': [r['name'] for r in allr if r['mw'] < 2.5]}
json.dump(out, open(os.path.join(RES, 'fig1conv_r58check.json'), 'w'), indent=1)
f = lambda x: '%.1f' % x
print({k:(out['all']['Kmw_vs_SN5']['median'], out['groups']) for k in ['all']})
