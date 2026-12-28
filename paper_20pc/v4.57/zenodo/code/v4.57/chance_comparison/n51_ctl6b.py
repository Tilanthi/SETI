#!/usr/bin/env python3
"""N51-6(b) explanation (POSTHOC diagnostic): the 99 windows read like-for-like with the all-positions search at the star."""
import contextlib, io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
R51 = '<work>/SETI/review_r51'
os.environ['N50_OUT'] = R51 + '/tmpN/n50out'; os.environ['N50LIB_TMP'] = R51 + '/tmpN/n49lib_out'
import numpy as np
from scipy.stats import poisson
with contextlib.redirect_stdout(io.StringIO()):
    import n50lib as N
L, NC = N.L, N.NC
MF = {x['key']: x for x in json.load(open('<work>/SETI/review_r50/results/X/mf_extract.json'))}
res = dict(n=0, star_rec_ge5_off=0, star_rec_ge55_off=0, exp_rec_raw5=0.0, exp_rec_raw55=0.0, exp_ctl5=0.0, missing=0, rows=[])
for w in N.NOCH:
    x = MF.get(w['key'])
    if x is None or not x.get('ok'):
        res['missing'] += 1
        continue
    res['n'] += 1
    off = not bool(NC.vetoed(np.array([x['star_max_f']]), w['vb'], w['vs'], 'pre')[0])
    res['star_rec_ge5_off'] += int(off and x['star_max'] >= 5)
    res['star_rec_ge55_off'] += int(off and x['star_max'] >= 5.5)
    f5, f55 = float((w['vrec_'] >= 5).mean()), float((w['vrec_'] >= 5.5).mean())
    cv = w['cov']['pre']
    res['exp_rec_raw5'] += f5 * (1 - cv)
    res['exp_rec_raw55'] += f55 * (1 - cv)
    if off and x['star_max'] >= 5:
        res['rows'].append([w['star'], w['eb'], w['array'], w['adkind'], round(x['star_max'], 2)])
res['P_ge_obs5'] = float(poisson.sf(res['star_rec_ge5_off'] - 1, res['exp_rec_raw5']))
json.dump(res, open(R51 + '/results/N/ctl6b_n51.json', 'w'), indent=1, default=float)
print(json.dumps(res, indent=1, default=float))
