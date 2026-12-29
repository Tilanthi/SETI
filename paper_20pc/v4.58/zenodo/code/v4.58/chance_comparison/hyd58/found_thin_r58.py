#!/usr/bin/env python3
"""r58-N N58-4 consequence: 'found again' (o52_sum rule: at tone and interval max >= T_fw in >= 1 later observation) recounted at the
thinned threshold for every star whose T_fw moved by > 0.1 (thr_thin_r58.json). Usage: found_thin_r58.py THR.json OUT.json"""
import glob
import json
import sys

S = '<data>/SETI'
OD = {'Vega': S + '/r56/v/vega/out'}
thr = json.load(open(sys.argv[1]))
out = {}
for s, v in thr.items():
    if abs(v['delta']) <= 0.1:
        continue
    od = OD.get(s, S + '/r53/V/out')
    res = {}
    for lab, t in (('all', v['T_fw_all']), ('thin', v['T_fw_thin'])):
        hit = None
        for f in sorted(glob.glob('%s/%s_*_o.json' % (od, s.replace(' ', '')))):
            d = json.load(open(f))
            if d['status'] != 'ok':
                continue
            r = [bool(x['at_tone'] and x['T_interval_max'] is not None and x['T_interval_max'] >= t) for x in d['tones']]
            hit = r if hit is None else [a or b for a, b in zip(hit, r)]
        res[lab] = dict(T_fw=t, found=sum(hit), N=len(hit))
    out[s] = res
    print(s, res)
json.dump(out, open(sys.argv[2], 'w'), indent=1)
