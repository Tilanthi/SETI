#!/usr/bin/env python3
r"""r37-A1: analyse the stationary-tone injections (r37_inject_stat.py).

Per realisation the per-block readings are combined (inverse variance) over the
crossing's SEPARATED, weight-sound repeat blocks -- the set the bound uses --
for the stationary reader and for the frozen (discovery-drift) reader, on the
injected and on the uninjected (null) data at the same cell.  Recovery = the
combined reading reaches the trigger (T_rep >= 5), the paper's criterion.
Prediction = Phi(A/sigmabar - 5), the paper's calculated power.
Usage: r37_inj_analyse.py <sepblocks.json> <inj_dir> <out.json>
"""
import glob
import json
import math
import os
import sys
from collections import defaultdict

import numpy as np

SEP = json.load(open(sys.argv[1]))
OUT = sys.argv[3]
TRIG = 5.0


def phi(x):
    return 0.5 * math.erfc(-x / math.sqrt(2.0))


def comb(bl, key):
    v = [b[key] for b in bl]
    if any(x is None for x in v):
        return None
    w = np.array([1.0 / x[1] ** 2 for x in v])
    a = np.array([x[0] for x in v])
    sb = 1.0 / math.sqrt(w.sum())
    return float((a * w).sum() / w.sum() / sb), sb


per = {}
pool = defaultdict(lambda: dict(n=0, stat=0, frozen=0, pred=0.0, Tst=[], Tfr=[]))
nulls = dict(stat=[], frozen=[])
for p in sorted(glob.glob(os.path.join(sys.argv[2], 'inj_U*.json'))):
    R = json.load(open(p))
    cid = R['cid']
    if 'error' in R or cid not in SEP or not SEP[cid]['sep']:
        continue
    sep = set(SEP[cid]['sep'])
    lv = defaultdict(lambda: dict(n=0, stat=0, frozen=0, pred=[], Tst=[], Tfr=[]))
    nst, nfr = [], []
    for q in R['realisations']:
        inj = [b for b in q['blocks'] if b['variant'] == 'inj' and b['eb'] in sep]
        nul = [b for b in q['blocks'] if b['variant'] == 'null' and b['eb'] in sep]
        if len(inj) != len(sep):
            continue
        cs, cf = comb(inj, 'stat'), comb(inj, 'frozen')
        ns, nf = comb(nul, 'stat'), comb(nul, 'frozen')
        if cs is None or cf is None:
            continue
        A = q['A_Jy']
        pr = phi(A / cs[1] - TRIG)
        L = lv[q['level']]
        L['n'] += 1
        L['stat'] += cs[0] >= TRIG
        L['frozen'] += cf[0] >= TRIG
        L['pred'].append(pr)
        L['Tst'].append(cs[0] - (A / cs[1]))      # residual about the expected reading
        L['Tfr'].append(cf[0])
        if ns:
            nst.append(ns[0])
        if nf:
            nfr.append(nf[0])
        if q['level'].startswith('x'):
            P = pool[q['level']]
            P['n'] += 1
            P['stat'] += cs[0] >= TRIG
            P['frozen'] += cf[0] >= TRIG
            P['pred'] += pr
            P['Tst'].append(cs[0] - A / cs[1])
            P['Tfr'].append(cf[0] / (A / cs[1]))
    nulls['stat'] += nst
    nulls['frozen'] += nfr
    per[cid] = dict(star=SEP[cid]['star'], freq=SEP[cid]['freq'], unattributed=SEP[cid]['unattributed'],
                    n_sep=len(sep), gbar=R['gbar'],
                    null_stat_mean=float(np.mean(nst)) if nst else None,
                    null_stat_sd=float(np.std(nst, ddof=1)) if len(nst) > 1 else None,
                    null_frozen_mean=float(np.mean(nfr)) if nfr else None,
                    null_frozen_sd=float(np.std(nfr, ddof=1)) if len(nfr) > 1 else None,
                    levels={k: dict(n=v['n'], rec_stat=v['stat'] / v['n'], rec_frozen=v['frozen'] / v['n'],
                                    pred=float(np.mean(v['pred'])),
                                    resid_mean=float(np.mean(v['Tst'])),
                                    resid_sd=float(np.std(v['Tst'], ddof=1)) if v['n'] > 1 else None,
                                    frozen_T_median=float(np.median(v['Tfr'])))
                            for k, v in sorted(lv.items())})
pooled = {k: dict(n=v['n'], rec_stat=v['stat'] / v['n'], rec_frozen=v['frozen'] / v['n'],
                  pred=v['pred'] / v['n'], resid_mean=float(np.mean(v['Tst'])),
                  resid_sd=float(np.std(v['Tst'], ddof=1)),
                  frozen_frac_of_expected_median=float(np.median(v['Tfr'])))
          for k, v in sorted(pool.items(), key=lambda z: float(z[0][1:]))}
res = dict(per_crossing=per, pooled_by_level=pooled,
           null=dict(stat_n=len(nulls['stat']), stat_mean=float(np.mean(nulls['stat'])),
                     stat_sd=float(np.std(nulls['stat'], ddof=1)),
                     frozen_mean=float(np.mean(nulls['frozen'])), frozen_sd=float(np.std(nulls['frozen'], ddof=1))))
U = {k: v for k, v in per.items() if v['unattributed']}
for lab in ('S', 'S5T'):
    vals = [(k, v['levels'][lab]) for k, v in U.items() if lab in v['levels']]
    res['unattr_' + lab] = dict(
        n_cross=len(vals),
        n_meas_below90=sum(1 for _, x in vals if x['rec_stat'] < 0.9),
        n_pred_below90=sum(1 for _, x in vals if x['pred'] < 0.9),
        n_frozen_below90=sum(1 for _, x in vals if x['rec_frozen'] < 0.9),
        rows={k: x for k, x in vals})
json.dump(res, open(OUT, 'w'), indent=1)
print(json.dumps(dict(pooled=pooled, null=res['null'],
                      S={k: res['unattr_S'][k] for k in res['unattr_S'] if k != 'rows'},
                      S5T={k: res['unattr_S5T'][k] for k in res['unattr_S5T'] if k != 'rows'}), indent=1))
