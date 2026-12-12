#!/usr/bin/env python3
"""r39-I (ruling R4): the response R = B(2l, 2m) of the star at the point the as-run extractor read, for the refresh
crossings in blocks searched but exported to no data set (T6 outside A-D), by T7's method (asdm_uvw.py: target-scan uvw
from the archive's ASDM tables, natural-weight dirty beam at the crossing frequency; (l, m) the stored product's)."""
import json, sys, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
from asdm_uvw import load, target_times, uvw_tracks, beam
X = [('A', 'A002_X107fa96_X128d3', 'spw1', 328.894587086005), ('B', 'A002_X107fa96_X84bc', 'spw2', 330.09032220856864),
     ('C', 'A002_X117d38c_X1663b', 'spw2', 331.10457411215344), ('D', 'A002_X117d38c_X17039', 'spw3', 344.9744484329926)]
idx = {}
for ln in open('srcspec_index.csv'):
    p = ln.rstrip('\n').split(',')
    if len(p) > 15:
        idx[(p[1], p[2])] = p
out = []
for tag, eb, spw, nu in X:
    p = idx[(eb, spw)]
    l, m, ra, dec = float(p[6]), float(p[7]), float(p[13]), float(p[14])
    d = 'asdm/%s' % eb
    if os.path.isdir(os.path.join(d, eb)):
        d = os.path.join(d, eb)
    ants, scans, fields, sub = load(d)
    ts = target_times(scans, sub)
    U, V, W, na = uvw_tracks(ants, ts, ra, dec)
    R = beam(U, V, nu * 1e9, 2 * l, 2 * m)
    out.append(dict(tag=tag, eb=eb, spw=spw, nu_GHz=nu, l_as=l, m_as=m, n_ant=na, n_t=len(ts), R=R))
    print(tag, eb, spw, 'offset %.3f"' % np.hypot(l, m), 'R %.3f' % R)
json.dump(out, open('r4_refresh_R.json', 'w'), indent=1)
