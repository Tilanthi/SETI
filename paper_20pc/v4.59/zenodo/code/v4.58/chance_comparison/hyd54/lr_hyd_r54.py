#!/usr/bin/env python3
"""r54-N LOWRES-BS on hyd (read-only on record products). Usage: lr_hyd_r54.py IN.json PART NPART OUT.json
Per coarse window: ctrl_max (512 record control probes, _search.npz), star best_src[0] unmasked max (check vs M0), and for the 8 stored
probes (I_control_sample) the record search r2_inj.prepare(mode='ctrl') + full_search: all-channel max (check vs ctrl_max at the probe index)
and the unmasked-channel max under the record mask."""
import json, os, sys, time
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[v] = '1'
import numpy as np
sys.path.insert(0, '<data>/SETI/r43/rawb/R2/code')
import r2_inj
RB = '<data>/SETI/r43/rawb/R2/rb/out'
C = json.load(open(os.path.join(RB, 'windows_config_B.json')))
W, IV = C['windows'], C['mask_intervals']
inp, part, npart, outp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
rows = json.load(open(inp))[part::npart]
out = []
for r in rows:
    t0 = time.time()
    k = r['key']; cfg = W[k]; st = cfg['stem']
    o = dict(key=k)
    try:
        zr = np.load(st + '_search.npz', allow_pickle=True)
        zs = np.load(st + '_srcspec.npz', allow_pickle=True)
        o['ctrl_max'] = np.round(np.asarray(zr['ctrl_max'], float), 4).tolist()
        names = [str(x) for x in zs['control_sample_names']]
        o['probe_names'] = names
        Ds = r2_inj.prepare(cfg, IV, mode='star')
        mk = Ds['masked']
        o['masked_frac_chan'] = float(mk.mean())
        o['star_max_unmasked'] = float(Ds['M0'][~mk].max()) if (~mk).any() else None
        o['star_max_all'] = float(Ds['M0'].max())
        pr = []
        for j in range(len(names)):
            D = r2_inj.prepare(cfg, IV, mode='ctrl', ctrl=j)
            M = D['M0']
            pr.append(dict(name=names[j], max_all=float(M.max()), max_unmasked=float(M[~D['masked']].max()) if (~D['masked']).any() else None))
        o['probes'] = pr
        o['status'] = 'ok'
    except Exception as e:
        o['status'] = 'error: %s' % str(e)[:160]
    o['t'] = round(time.time() - t0, 1)
    out.append(o)
    json.dump(out, open(outp, 'w'))
print('done', len(out), sum(x['status'] == 'ok' for x in out))
