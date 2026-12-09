#!/usr/bin/env python3
"""r37-A1: the single-cell null (recurnull_v413.py section 1 rule, verbatim predicate) on frozen and stationary records.
Usage: r37_null.py <frozen census> <frozen holdout> <stat census> <stat holdout> <out.json>"""
import json, sys
import numpy as np
def null(pc, ph):
    v = []
    for src in (json.load(open(pc))['crossings'], json.load(open(ph))['crossings']):
        for cid, c in src.items():
            if c['status'] != 'ok':
                continue
            bl = [b for b in c.get('blocks', []) if not b.get('bad_weight_product')]
            if max([b['T_bestdrift_pub'] for b in bl] or [0.0]) >= 5.0:
                continue
            v += [b['T_matched'] for b in bl]
    a = np.array(v)
    return dict(n=len(a), mean=float(a.mean()), sd=float(a.std(ddof=1)), mad_sd=float(1.4826 * np.median(np.abs(a - np.median(a)))),
                n_abs_gt3=int((abs(a) > 3).sum()))
o, n = null(sys.argv[1], sys.argv[2]), null(sys.argv[3], sys.argv[4])
print('frozen', o); print('stationary', n)
json.dump(dict(n, frozen=o), open(sys.argv[5], 'w'), indent=1)
