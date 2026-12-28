#!/usr/bin/env python3
"""r55-N: input list of the 144 bright-star (record set T5) windows -> hyd55/br_in_r55.json (N55-BR; all 144, selection applied later)"""
import csv, json, math
CH = '<work>/SETI/r51build/i51/chain/r43inputs/RAWB/R2/coarse_window_limits.csv'
def f(x):
    try: return float(x)
    except Exception: return float('nan')
sel = [r for r in csv.DictReader(open(CH)) if r['set'] == 'T5']
assert len(sel) == 144
json.dump([dict(key=r['key'], star=r['star'], system=r['system'], array=r['array'], band=r['band'], chan_width_Hz=f(r['chan_width_Hz']),
                nu_lo_GHz=f(r['nu_lo_GHz']), nu_hi_GHz=f(r['nu_hi_GHz']), masked_frac=f(r['masked_frac']), M0=f(r['M0_max_unmasked']),
                premise=r['premise'], ul6_W=f(r['ul6_W']), ul6_nodecor_W=f(r['ul6_nodecor_W']), null_rec6=f(r['null_rec6']))
           for r in sel], open('hyd55/br_in_r55.json', 'w'))
print(len(sel))
