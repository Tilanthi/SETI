#!/usr/bin/env python3
"""N51-5 POSTHOC: effect of excluding the three windows extracted with the 12 m blank-sky geometry on 7 m data."""
import contextlib, io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
R51 = '<work>/SETI/review_r51'
os.environ['N50_OUT'] = R51 + '/tmpN/n50out'; os.environ['N50LIB_TMP'] = R51 + '/tmpN/n49lib_out'
import numpy as np
from scipy.stats import poisson
with contextlib.redirect_stdout(io.StringIO()):
    import n50lib as N
L = N.L
BAD = {'A002_X126d12f_X259f', 'A002_X1268362_X812d', 'A002_Xb9c01c_X2004'}
out = {}
for th in (5.0, 5.5):
    ps, ei = [], []
    for w in N.SUB:
        if w['eb'] in BAD:
            continue
        ps.append(N.rate(w, th, 'pre', 'sub')); ei.append(L.EBI[w['eb']])
    o = sum(1 for k, x in L.OBSW.items() if x['T'] >= th - 1e-9 and k in N.INSUB and k[0] not in BAD)
    base = N.TAB['sub|pre|%.2f' % th]
    out['%.2f' % th] = dict(n=len(ps), found=o, exp=float(sum(ps)), P=L.pb_tail(ps, ei, o), base_exp=base['exp'], base_P=base['P'], base_found=base['found'])
c = np.zeros(512, int)
for w in N.CNT:
    if w['T'] is None or w['eb'] in BAD:
        continue
    c += (np.where(~w['veto']['pre'], w['T'], -np.inf) >= 5.5)
out['tail'] = dict(K=int((c >= out['5.50']['found']).sum()), base=N.TAIL['sub']['K'])
# controls: remove the two other-observation windows' expectation (same per-window recipe as n_r50 loop 14 UNIT, 'other')
d5 = d55 = 0.0; o5 = 0
for r in N.OWR:
    if r['eb'] in BAD:
        Rr5, Rr55 = L.R(r['array'], 5.0, 'R_record'), L.R(r['array'], 5.5, 'R_record')
        f5, f55, cv = float(r['ctrl_frac_5.00']), float(r['ctrl_frac_5.50']), float(r['cov_short'])
        d5 += 0.5 * (min(1, f5 * (1 - cv) / Rr5) + min(1, f5 / Rr5)); d55 += 0.5 * (min(1, f55 * (1 - cv) / Rr55) + min(1, f55 / Rr55))
        o5 += int((not r['star_max_line_short']) and float(r['star_max']) >= 5)
ce = 0.5 * (N.CTL['lo']['ctl_feat_exp'] + N.CTL['hi']['ctl_feat_exp'])
co = N.CTL['lo']['ctl_feat_obs']
out['controls'] = dict(n_removed=sum(r['eb'] in BAD for r in N.OWR), obs=co - o5, exp=ce - d5, P=float(poisson.cdf(co - o5, ce - d5)),
                       base_obs=co, base_exp=ce, base_P=float(poisson.cdf(co, ce)), d55=d55)
json.dump(out, open(R51 + '/results/N/geom5_n51.json', 'w'), indent=1, default=float)
print(json.dumps(out, indent=1, default=float))
