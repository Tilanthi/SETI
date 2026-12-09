#!/usr/bin/env python3
"""T5: repeat readings of a crossing in every other searched window of the same star that covers its star-frame
frequency: the star cell's T (best over the drift trials, as searched) in the channel holding the frequency, the
largest T within +-2 channels (a drift-tolerant reading), and how many of the window's 512 controls reach that value.
Frequencies are compared in the TOPOCENTRIC frame shifted by the difference of the blocks' barycentric corrections
(a stationary transmitter in the star frame).  usage: t5_repeat.py <targets dir> <star_key> <nu_star_GHz> <collect.json>"""
import sys, json, glob, os
import numpy as np
TD, key, nus, cj = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
C = json.load(open(cj))['rows']
CK = 299792.458
out = []
for r in C:
    if r['star_key'] != key or r.get('v_bary_kms') is None:
        continue
    vs = r.get('v_sys_kms') or 0.0
    nut = nus / (1 + (vs - r['v_bary_kms']) / CK)          # inverse of the catalogue's nu_star convention
    z = np.load(os.path.join(TD, r['target_dir'], 'products', r['stem'] + '_search.npz'), allow_pickle=True)
    fr = z['freqs'] / 1e9
    if not (min(fr) <= nut <= max(fr)):
        continue
    ch = int(np.argmin(np.abs(fr - nut)))
    s0 = z['best_src'][0]; cm = z['ctrl_max']
    lo, hi = max(0, ch - 2), min(len(fr), ch + 3)
    t1 = float(s0[ch]); t5 = float(np.nanmax(s0[lo:hi]))
    out.append(dict(eb=r['eb'], stem=r['stem'], nu_topo=nut, chan=ch, chan_Hz=r['chanwidth_Hz'], T_chan=t1, T_pm2=t5,
                    n_ctrl_ge_Tpm2=int((cm >= t5).sum()), mjd=r.get('msmeta', {}).get('t_mid_mjd')))
print(json.dumps(out, indent=1))
