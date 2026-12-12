#!/usr/bin/env python3
"""r37-A5: for the four unattributed crossings toward Gaia DR3 6015967739554000768,
the CH3OH / DCO+ / N2H+ transitions (E_u <= 150 K, from the frozen query of
ch3oh_a5.py) that a radial velocity within the mask-free interval
(rv_intervals_a5.json) would bring within 50 km/s.  Report only; mask unchanged.
"""
import json, os
C = 299792.458
D = '/workspace/SETI/referee_r37/results/A5'
RV = json.load(open(os.path.join(D, 'rv_intervals_a5.json')))['rows']
FZ = json.load(open(os.path.join(D, 'splat_ch3oh_frozen_a5.json')))['lines']
L = {}
for x in FZ:
    if x['eu'] <= 150:
        L[(x['name'].split()[0], round(x['f'], 6))] = x
out = []
for r in RV:
    fb = r['nu_bary_GHz']
    for (sp, f), x in sorted(L.items(), key=lambda kv: kv[0][1]):
        # star-frame offset at RV v: c (fb (1+v/c) - f)/f ; within 50 for v in [a, b]
        a = (f * (1 - 50 / C) / fb - 1) * C
        b = (f * (1 + 50 / C) / fb - 1) * C
        if b < -600 or a > 600:
            continue
        out.append(dict(nu_topo_GHz=r['nu_topo_GHz'], species=sp, qn=x['qn'], nu_rest_GHz=round(f, 6),
                        Eu_K=round(x['eu'], 1), log_aij=round(x['aij'], 2),
                        dv_at_rv0_kms=round(C * (fb - f) / f, 1),
                        rv_coincident_lo=round(a, 1), rv_coincident_hi=round(b, 1),
                        overlaps_mask_free_interval=(b > r['rv_lo_kms'] and a < r['rv_hi_kms'])))
json.dump(out, open(os.path.join(D, 'rv_denseline_a5.json'), 'w'), indent=1)
for o in out:
    print(o)
