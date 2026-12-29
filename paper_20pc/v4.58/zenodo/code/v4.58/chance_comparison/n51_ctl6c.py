#!/usr/bin/env python3
"""N51-6c POSTHOC: array-matched like-for-like control comparison."""
import contextlib, io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
R51 = '<work>/SETI/review_r51'
os.environ['N50_OUT'] = R51 + '/tmpN/n50out'; os.environ['N50LIB_TMP'] = R51 + '/tmpN/n49lib_out'
import numpy as np
from scipy.stats import poisson
with contextlib.redirect_stdout(io.StringIO()):
    import n50lib as N
L = N.L


def ctl_rate(f, cv, arr, th):
    Rr = L.R(arr, th, 'R_record')
    return 0.5 * (min(1, f * (1 - cv) / Rr) + min(1, f / Rr))


out = {}
for th in (5.0, 5.5):
    ratio = {}
    for arr in ('7m', '12m'):
        ws = [w for w in N.SUB if w['array'] == arr]
        ratio[arr] = sum(ctl_rate(float((w['vrec_'] >= th).mean()), w['cov']['pre'], arr, th) for w in ws) / \
            sum(L.wrate(w, th, 'pre', 'B') for w in ws)
    eo = {'7m': 0.0, '12m': 0.0}
    for r in N.OWR:
        f = float(r['ctrl_frac_%.2f' % th]); cv = float(r['cov_short'])
        eo[r['array']] += ctl_rate(f, cv, r['array'], th)
    ecs = N.cs_['e5'] if th == 5.0 else N.cs_['e55']
    tot = eo['7m'] + eo['12m'] + ecs
    like = eo['7m'] / ratio['7m'] + (eo['12m'] + ecs) / ratio['12m']
    obs = N.CTL['lo']['ctl_feat_obs'] if th == 5.0 else N.CTL['lo']['ctl_peak_obs']
    out['%.2f' % th] = dict(ratio=ratio, other_by_array=eo, comparison=ecs, exp=tot, exp_like=like, obs=obs,
                            P_le=float(poisson.cdf(obs, tot)), P_le_like=float(poisson.cdf(obs, like)))
json.dump(out, open(R51 + '/results/N/ctl6c_n51.json', 'w'), indent=1, default=float)
print(json.dumps(out, indent=1, default=float))
