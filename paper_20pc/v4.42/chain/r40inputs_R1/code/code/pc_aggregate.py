#!/usr/bin/env python3
"""R1 r40 (a): phase-centre test, aggregate per PRESTATED_R1a.md.

Rate per position of unmasked events (T >= 5, 5.25, 5.5, 6; 4 <= T < 5) in each position group, summed over windows;
ratio = rate(group) / rate(512 annulus controls); interval by block bootstrap (5,000 draws, seed 4010).
Primary: near-centre disc ('cen'), windows with phase-centre continuum <= 20 mJy.  Secondary: all windows; the phase
centre itself ('pc'); the one-beam ring ('ring'); the search rings ('src'); the matched clusters ('clus*', null check).
Also the (b) off-centre blocks' phase centres (pseudo-star reads), as a separate row.

    pc_aggregate.py OUT.json [glob of pc jsons for (a)] [glob for (b)]
"""
import glob
import json
import sys

import numpy as np

OUT = sys.argv[1]
GA = sys.argv[2] if len(sys.argv) > 2 else '/data/work/astra-pa/SETI/r40/R1/targets/PC_*/pc/*_pc.json'
GB = sys.argv[3] if len(sys.argv) > 3 else None
BANDS = ['n_45', 'n_ge5', 'n_ge5.25', 'n_ge5.5', 'n_ge6']
GROUPS = ['pc', 'src', 'ring', 'cen', 'clus']


def load(pattern):
    rows = []
    for f in sorted(glob.glob(pattern)):
        d = json.load(open(f))
        blk = d['eb']
        g = d['groups']
        clus = {k: sum(v[k] for gg, v in g.items() if gg.startswith('clus')) for k in BANDS + ['n_pos']}
        rec = dict(eb=blk, file=f, cont=d['cont_pc_mJy'], chanw=d['chanw_Hz'], nu=d['freq_lo_GHz'])
        for gg in ['pc', 'src', 'ctrl', 'ring', 'cen']:
            rec[gg] = {k: g[gg][k] for k in BANDS + ['n_pos']}
        rec['clus'] = clus
        rows.append(rec)
    return rows


def ratios(rows, seed=4010, ndraw=5000):
    blocks = sorted({r['eb'] for r in rows})
    by = {b: [r for r in rows if r['eb'] == b] for b in blocks}

    def tot(sel):
        t = {}
        for gg in GROUPS + ['ctrl']:
            t[gg] = {k: sum(r[gg][k] for r in sel) for k in BANDS + ['n_pos']}
        return t

    def rat(t):
        out = {}
        for gg in GROUPS:
            out[gg] = {}
            for k in BANDS:
                rc = t['ctrl'][k] / max(t['ctrl']['n_pos'], 1)
                rg = t[gg][k] / max(t[gg]['n_pos'], 1)
                out[gg][k] = rg / rc if rc > 0 else float('nan')
        return out

    T0 = tot(rows)
    R0 = rat(T0)
    rng = np.random.default_rng(seed)
    draws = {gg: {k: [] for k in BANDS} for gg in GROUPS}
    for _ in range(ndraw):
        pick = rng.integers(0, len(blocks), len(blocks))
        sel = [r for i in pick for r in by[blocks[i]]]
        Rb = rat(tot(sel))
        for gg in GROUPS:
            for k in BANDS:
                draws[gg][k].append(Rb[gg][k])
    res = dict(n_blocks=len(blocks), n_windows=len(rows), totals=T0, ratio=R0, interval68={}, interval90={}, p_le_1={},
               draws_cen={k: [float(v) for v in draws['cen'][k]] for k in BANDS})
    for gg in GROUPS:
        res['interval68'][gg] = {}; res['interval90'][gg] = {}; res['p_le_1'][gg] = {}
        for k in BANDS:
            a = np.array(draws[gg][k], float)
            a = a[np.isfinite(a)]
            if len(a):
                res['interval68'][gg][k] = [float(np.percentile(a, 16)), float(np.percentile(a, 84))]
                res['interval90'][gg][k] = [float(np.percentile(a, 5)), float(np.percentile(a, 95))]
                res['p_le_1'][gg][k] = float(np.mean(a <= 1.0))
    return res


A = load(GA)
# the pre-stated sample = the 45 smallest eligible fields (queue category 'a'); the 28 others ('a2') are the disclosed
# extension (Amendment 2)
q = json.load(open('/data/work/astra-pa/SETI/r40/R1/queue.json'))
PRIM = {x['eb'] for x in q if x['cat'] == 'a'}
A45 = [r for r in A if r['eb'] in PRIM]
out = dict(rule='PRESTATED_R1a.md',
           primary=ratios([r for r in A45 if abs(r['cont']) <= 20.0]) if A45 else None,
           all45=ratios(A45) if A45 else None,
           ext_cont20=ratios([r for r in A if abs(r['cont']) <= 20.0]) if A else None,
           ext_all=ratios(A) if A else None,
           n_fields_processed={'a': len({r['eb'] for r in A45}), 'a+a2': len({r['eb'] for r in A})},
           excluded_continuum=[(r['eb'], r['nu'], r['cont']) for r in A if abs(r['cont']) > 20.0],
           windows=[dict(eb=r['eb'], nu=r['nu'], chanw=r['chanw'], cont_mJy=r['cont'], primary=r['eb'] in PRIM,
                         **{g + '_' + k: r[g][k] for g in ('pc', 'cen', 'ctrl', 'ring', 'clus') for k in BANDS + ['n_pos']})
                    for r in A])
if GB:
    B = load(GB)
    out['b_offcentre_phase_centres'] = ratios(B) if B else None
json.dump(out, open(OUT, 'w'), indent=1)
p = out['primary']
if p:
    print('primary: %d blocks, %d windows' % (p['n_blocks'], p['n_windows']))
    for k in BANDS:
        print(k, 'cen %.3f (68%% %s) pc %.3f ring %.3f clus %.3f  [ctrl events %d, cen events %d]' % (
            p['ratio']['cen'][k], ['%.2f' % x for x in p['interval68']['cen'].get(k, [np.nan, np.nan])],
            p['ratio']['pc'][k], p['ratio']['ring'][k], p['ratio']['clus'][k], p['totals']['ctrl'][k], p['totals']['cen'][k]))
