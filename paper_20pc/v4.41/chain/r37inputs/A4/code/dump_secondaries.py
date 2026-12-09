#!/usr/bin/env python3
"""r37-A4 Part 2: execute anycell_r36.py (v4.36 chain, read-only) up to its counting and dump the star's primary
(counted) maxima and the unattributed, unscreened secondary cells (S_SECN, the 'six'), plus every star secondary."""
import json, os, sys
CHAIN = '/workspace/SETI/paper_20pc/v4.36/chain'
src = open(os.path.join(CHAIN, 'anycell_r36.py')).read().split('\n')
cut = next(i for i, l in enumerate(src) if l.startswith('rng = np.random.default_rng(ROUND)'))
ns = {'__file__': os.path.join(CHAIN, 'anycell_r36.py'), '__name__': 'anycell_partial'}
os.chdir(CHAIN); sys.path.insert(0, CHAIN); sys.argv = ['anycell_r36.py']
exec(compile('\n'.join(src[:cut]), 'anycell_partial', 'exec'), ns)
CELLS = ns['CELLS']
out = dict(primary=[], secondary_all=[], secondary_counted=[], window_extras=[w['key'] for w in ns['S_BX']],
           ctrl_exc=ns['C_EXC'], ctrl_sec_counted=ns['C_SECN'], ctrl_window_extras=ns['C_BX'])
prim_keys = {w['key']: e for w, e in ns['S_PRIM']}
for w, e in ns['S_PRIM']:
    out['primary'].append(dict(key=w['key'], eb=w['eb'], star=w['star'], chan=e[0], T=e[1], f_topo=e[2]))
for tag, L in (('secondary_all', ns['S_SEC']), ('secondary_counted', ns['S_SECN'])):
    for w, e in L:
        pk = [x for x in w['star_events'] if x[0] == w['star_peak_chan']][0]
        out[tag].append(dict(key=w['key'], eb=w['eb'], star=w['star'], chan=e[0], T=e[1], f_topo=e[2],
                             f_star=ns['fstar'](w, e[2]), masked=ns['star_masked'](w, e[2]),
                             screened=ns['screened'](e[2]), nearest=list(ns['mf'].nearest(ns['fstar'](w, e[2]))),
                             peak_chan=pk[0], peak_T=pk[1], peak_f_topo=pk[2], peak_f_star=ns['fstar'](w, pk[2]),
                             peak_counted=w['key'] in prim_keys,
                             peak_masked=ns['star_masked'](w, pk[2]), peak_screened=ns['screened'](pk[2]),
                             profile_path=CELLS[w['key']].get('profile_path'), lo=w['lo'], hi=w['hi'],
                             v_bary=w['v_bary'], v_sys=w['v_sys'], nch=w['nch'],
                             n_star_events=len(w['star_events'])))
json.dump(out, open(sys.argv[1] if len(sys.argv) > 1 else '/workspace/SETI/referee_r37/results/A4/secondaries_raw.json', 'w'), indent=1, default=str)
print(len(out['primary']), len(out['secondary_all']), len(out['secondary_counted']), out['window_extras'], out['ctrl_exc'], out['ctrl_sec_counted'], out['ctrl_window_extras'])
