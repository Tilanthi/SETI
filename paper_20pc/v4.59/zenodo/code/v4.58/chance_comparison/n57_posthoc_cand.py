#!/usr/bin/env python3
"""POSTHOC (r57-N, labelled): is the record star-candidate list (kin_r46 cands: every off-short-list feature T>=5 at the star) complete?
Test on the 285 windows with full peak lists: windows whose star peak list has an off-short-list channel with T>=5 vs windows with a
listed candidate. Reads cntd.pkl dumped by n_r57.py (N57_DUMP) and the record LOBO files. Prints counts only."""
import json, os, pickle, sys
import numpy as np
os.environ.setdefault('N_CHAIN', '<work>/SETI/r51build/i51/chain')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import n48_core as NC
D = pickle.load(open(sys.argv[1], 'rb'))
K = pickle.load(open('<work>/SETI/review_r47/results/N/base46/kin_r46.pkl', 'rb'))
cw = {}
for c in K['cands']:
    cw.setdefault(c['eb'], []).append(c)
both = only_sp = only_c = 0
rows = []
for w in D['cntd']:
    if w['T'] is None:
        continue
    d = json.load(open(os.path.join(D['lobo_dir'], D['st_files'][w['key']])))
    sp = d['sp_lobo'][0]
    ch = np.array([x[0] for x in sp], float); tt = np.array([x[1] for x in sp], float)
    if ch.size:
        f = NC.chanfreq(d, ch)
        off = ~NC.vetoed(f, w['vb'], w['vs'], 'pre')
        a = bool((tt[off] >= 5).any())
        tmax = float(tt[off].max()) if off.any() else 0.0
    else:
        a, tmax = False, 0.0
    cs = [c for c in cw.get(w['eb'], []) if w['lo'] - 0.011 <= c['f_topo'] <= w['hi'] + 0.011]
    b = any(c['T'] >= 5 for c in cs)
    both += a and b; only_sp += a and not b; only_c += b and not a
    if a != b:
        rows.append((w['star'], w['eb'], round(w['lo'], 3), round(tmax, 3), [round(c['T'], 3) for c in cs]))
print('285 windows: off-short-list star peak T>=5 in peak list AND candidate listed %d; peak list only %d; candidate only %d' % (both, only_sp, only_c))
for r in rows:
    print('  differ:', r)
