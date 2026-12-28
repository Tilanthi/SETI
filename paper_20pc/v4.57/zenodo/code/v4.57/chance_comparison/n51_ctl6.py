#!/usr/bin/env python3
"""N51-6 POSTHOC: (a) bias of the simpler (control) estimate on the 287 windows; like-for-like controls. (b) the 99 windows outside."""
import collections, contextlib, io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
R51 = '<work>/SETI/review_r51'
os.environ['N50_OUT'] = R51 + '/tmpN/n50out'; os.environ['N50LIB_TMP'] = R51 + '/tmpN/n49lib_out'
import numpy as np
from scipy.stats import poisson
with contextlib.redirect_stdout(io.StringIO()):
    import n50lib as N
L = N.L
out = {}


def ctl_rate(f, cv, arr, th):
    Rr = L.R(arr, th, 'R_record')
    return 0.5 * (min(1, f * (1 - cv) / Rr) + min(1, f / Rr))


for th in (5.0, 5.5):
    Ec = Ea = Ead = 0.0
    for w in N.SUB:
        f = float((w['vrec_'] >= th).mean())
        Ec += ctl_rate(f, w['cov']['pre'], w['array'], th)
        Ea += L.wrate(w, th, 'pre', 'A')
        Ead += L.wrate(w, th, 'pre', 'B')
    o = N.TAB['sub|pre|%.2f' % th]['found']
    out['a|%.2f' % th] = dict(found=o, adopted=Ead, ctl_recipe=Ec, alt_A=Ea, ratio=Ec / Ead, P_stars_ctl=float(poisson.sf(o - 1, Ec)))
r5 = out['a|5.00']['ratio']
ce = 0.5 * (N.CTL['lo']['ctl_feat_exp'] + N.CTL['hi']['ctl_feat_exp'])
co = N.CTL['lo']['ctl_feat_obs']
out['a|controls'] = dict(obs=co, exp=ce, exp_like=ce / r5, P_le=float(poisson.cdf(co, ce)), P_le_like=float(poisson.cdf(co, ce / r5)),
                         ratio_raw=co / ce, ratio_like=co / (ce / r5))
r55 = out['a|5.50']['ratio']
cp = 0.5 * (N.CTL['lo']['ctl_peak_exp'] + N.CTL['hi']['ctl_peak_exp'])
out['a|controls_peaks'] = dict(obs=N.CTL['lo']['ctl_peak_obs'], exp=cp, exp_like=cp / r55, P0_like=float(np.exp(-cp / r55)))
# (b) the 99 windows outside the sample
kinds = collections.Counter((w['adkind'], w['array']) for w in N.NOCH)
B = dict(n=len(N.NOCH), kinds={'%s|%s' % k: v for k, v in kinds.items()})
for th in (5.0, 5.5):
    o = sum(1 for k, x in L.OBSW.items() if x['T'] >= th - 1e-9 and k in {w['k'] for w in N.NOCH})
    e_sib = sum(L.wrate(w, th, 'pre', 'B', 'sib') for w in N.NOCH)
    e_ctl = sum(ctl_rate(float((w['vrec_'] >= th).mean()), w['cov']['pre'], w['array'], th) for w in N.NOCH)
    byk = collections.defaultdict(float)
    for w in N.NOCH:
        byk[w['adkind'] + '|' + w['array']] += ctl_rate(float((w['vrec_'] >= th).mean()), w['cov']['pre'], w['array'], th)
    B['%.2f' % th] = dict(found=o, exp_adopted_sib=e_sib, exp_ctl=e_ctl, P_le_ctl=float(poisson.cdf(o, e_ctl)),
                          P_le_sib=float(poisson.cdf(o, e_sib)), exp_ctl_by_kind=dict(byk))
# context: per-array found/expected in the 287 (adopted) and per-window means
ctx = {}
for arr in ('7m', '12m'):
    ws = [w for w in N.SUB if w['array'] == arr]
    ks = {w['k'] for w in ws}
    ctx[arr] = dict(n=len(ws), found=sum(1 for k, x in L.OBSW.items() if x['T'] >= 5 - 1e-9 and k in ks),
                    exp=sum(L.wrate(w, 5.0, 'pre', 'B') for w in ws),
                    exp_ctl=sum(ctl_rate(float((w['vrec_'] >= 5).mean()), w['cov']['pre'], w['array'], 5.0) for w in ws),
                    cov_mean=float(np.mean([w['cov']['pre'] for w in ws])),
                    rec_share_mean=float(np.mean([(w['vrec_'] >= 5).mean() for w in ws])))
    wn = [w for w in N.NOCH if w['array'] == arr]
    ctx[arr + '|outside'] = dict(n=len(wn), cov_mean=float(np.mean([w['cov']['pre'] for w in wn])) if wn else None,
                                 rec_share_mean=float(np.mean([(w['vrec_'] >= 5).mean() for w in wn])) if wn else None,
                                 adopted_share_mean=float(np.mean([(w['vad'] >= 5).mean() for w in wn])) if wn else None)
    ctx[arr]['adopted_share_mean'] = float(np.mean([(w['vad'] >= 5).mean() for w in ws]))
B['context'] = ctx
out['b'] = B
json.dump(out, open(R51 + '/results/N/ctl6_n51.json', 'w'), indent=1, default=float)
print(json.dumps(out, indent=1, default=float))
