#!/usr/bin/env python3
"""r55-G species count: line list actually used (maskcat_v412.MASK in the v4.54 record tree, read-only).
Run: source <work>/SETI/r43build/env.sh; python3 -B code/G/g_species_r55.py -> results/G/species_r55.json"""
import collections, json, sys
CHAIN = '<work>/SETI/r54build/i54/chain'
sys.path.insert(0, CHAIN)
import maskcat_v412 as mc  # noqa: E402
M = mc.MASK
sp = collections.Counter(v['spec'] for v in M.values())
ll = collections.Counter(v['ll'] for v in M.values())
mol = {k: n for k, n in sp.items() if k != 'H'}
R = dict(n_transitions=len(M), by_species=dict(sp), catalogues=dict(ll), n_species_named=len(mol),
         n_trans_named=sum(mol.values()), n_recomb=sp.get('H', 0), eu_max_K=max(v['eu'] for v in M.values()), EU_MAX=mc.EU_MAX)
json.dump(R, open('<work>/SETI/review_r55/results/G/species_r55.json', 'w'), indent=1)
print(json.dumps(R))
