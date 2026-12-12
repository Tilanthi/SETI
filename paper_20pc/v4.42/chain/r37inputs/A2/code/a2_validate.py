#!/usr/bin/env python3
"""r37-A2: validate a2_dynsim's region search against the pipeline's saved
per-channel star curve best_src[0] (search.npz), by running it on the STAR's
stored spectrum (I_star) in place of a control.  Also checks P_trig against
the result's S_min_measured_Jy.  Usage: a2_validate.py <tag> [<tag> ...]"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import a2_dynsim as S

meta = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'win49_meta_full.json')))
out = {}
for tag in sys.argv[1:]:
    stem = meta[tag]['path']
    D = S.prepare(stem)
    zs = np.load(stem + '_srcspec.npz', allow_pickle=True)
    zr = np.load(stem + '_search.npz', allow_pickle=True)
    I_star = np.asarray(zs['I_star']); W = np.asarray(zs['W'])
    nch0 = I_star.shape[1]
    e0 = int(S.EDGE_FRAC * nch0); ok = (W > 0).mean(axis=0) > 0.5
    lo = e0
    while lo < nch0 // 2 and not ok[lo]:
        lo += 1
    hi = nch0 - e0
    while hi > nch0 // 2 and not ok[hi - 1]:
        hi -= 1
    Is = I_star[:, lo:hi]; good = np.isfinite(Is).all(axis=1) & (W[:, lo:hi] > 0).all(axis=1)
    Is = np.nan_to_num(Is[good].astype(np.float64))
    # put the star in control slot 0 and recompute its medians
    D['Ic'] = Is[:, None, :]
    nb, edges, cen = D['nb'], D['edges'], D['cen']
    med = np.empty((Is.shape[0], 1, nb))
    for k in range(nb):
        med[:, 0, k] = np.median(Is[:, edges[k]:edges[k + 1]], axis=1)
    D['med'] = med
    ref = np.asarray(zr['best_src'])[0]
    rng = np.random.default_rng(7)
    devs = []
    starts = list(rng.integers(0, D['nch'] - 9, 12)) + [max(0, int(np.argmax(ref)) - 4)]
    for c in starts:
        T = S.search_region(D, 0, int(c), int(c) + 8)
        mine = T.max(axis=0)
        devs.append(float(np.max(np.abs(mine - ref[c:c + 9]))))
    out[tag] = dict(max_abs_dev=max(devs), median_dev=float(np.median(devs)), peak_ref=float(ref.max()),
                    ptrig=D['ptrig'], S_min_measured=D['res']['S_min_measured_Jy'],
                    ptrig_over_Smin=D['ptrig'] / D['res']['S_min_measured_Jy'], chk=D['chk'])
    print(tag, json.dumps(out[tag], default=float), flush=True)
json.dump(out, open('validate_out.json', 'w'), indent=1, default=float)
