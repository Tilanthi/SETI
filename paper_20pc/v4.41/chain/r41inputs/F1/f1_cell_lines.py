#!/usr/bin/env python3
"""r41-F1 (A1): nearest common-species transition (lines_r38.py rules, frozen Splatalogue query) for the weaker cell
found in the R1 re-extraction of the Lupus star's block X8392 (reext_weaker_F1.json).  The frozen query of that
block's CO(2-1) crossing spans the cell's stellar-frame frequency.  Reads the chain read-only; writes to cwd."""
import json, sys, os
CHAIN = sys.argv[1]
cell = json.load(open(sys.argv[2]))[0]
src = open(os.path.join(CHAIN, 'lines_r38.py')).read()
head = src.split('# ---------------------------------------------------------------- A1')[0]
body = src.split('# ---------------------------------------------------------------- the line list per target')[1].split('LSRK =')[0]
ns = {'__file__': os.path.join(CHAIN, 'lines_r38.py'), '__name__': 'f1'}
sys.argv = ['lines_r38.py']
exec(compile(head, 'lines_r38_head', 'exec'), ns)
exec(compile(body, 'lines_r38_body', 'exec'), ns)
T = ns['Q']['targets']
t = [x for x in T if x['eb'] == cell['eb'] and x['group'] == 'lupus'][0]
Lt = ns['lines_of'](t)
fs = cell['f_star_GHz']
for x in Lt:
    x['dv'] = ns['dv'](fs, x['f'])
fl = [x['f'] for x in Lt]
sm = [x for x in Lt if x['mol'] in ns['SMALL']]
nears = min(sm, key=lambda x: abs(x['dv']))
near = min(Lt, key=lambda x: abs(x['dv']))
HALF = float(ns['tv']('MaskHalfKms'))
win = [x for x in Lt if abs(x['dv']) <= HALF]
C = ns['C']
out = dict(cell=cell, query_eb=t['eb'], query_lo=t['q_lo'], query_hi=t['q_hi'],
           coverage_kms_below=C * (fs - t['q_lo']) / fs, coverage_kms_above=C * (t['q_hi'] - fs) / fs,
           nearest_small=dict(mol=nears['mol'], mol_tex=ns['mol_tex'](nears['mol']), qn=nears['qn'], f=nears['f'], dv=nears['dv']),
           nearest_any=dict(mol=near['mol'], qn=near['qn'], f=near['f'], dv=near['dv']),
           n_within_half=len(win), n_small_within_half=len([x for x in win if x['mol'] in ns['SMALL']]),
           primary_CO21_dv_star=ns['dv'](cell['primary_f_star_GHz'], 230.538))
json.dump(out, open('cell_lines_F1.json', 'w'), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))
