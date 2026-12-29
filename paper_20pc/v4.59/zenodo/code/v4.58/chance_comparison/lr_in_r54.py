#!/usr/bin/env python3
"""r54-N: input list of the 528 coarse windows (N54-T6-W rule) -> hyd54/lr_in_r54.json"""
import csv, json, math
CH = '<work>/SETI/r51build/i51/chain/r43inputs/RAWB/R2/coarse_window_limits.csv'
S = [r['system'] for r in csv.DictReader(open('<work>/SETI/review_r53/results/L/cover_lowres_systems_L53.csv'))]
def f(x):
    try: return float(x)
    except Exception: return float('nan')
sel = [r for r in csv.DictReader(open(CH)) if r['premise'] in ('True', '1') and f(r['ul6_nodecor_W']) > 0 and math.isfinite(f(r['ul6_W']))
       and r['star'] != 'G 272-61B' and r['set'] != 'T5' and r['system'] in S]
assert len(sel) == 528
json.dump([dict(key=r['key'], system=r['system'], array=r['array'], band=r['band'], masked_frac=f(r['masked_frac']),
                M0=f(r['M0_max_unmasked'])) for r in sel], open('hyd54/lr_in_r54.json', 'w'))
print(len(sel))
