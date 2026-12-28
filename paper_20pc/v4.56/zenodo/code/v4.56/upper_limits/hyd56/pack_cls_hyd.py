#!/usr/bin/env python3
"""pack the r56-L FREQCHK class files (out/cls_*.npz) into one compact npz + meta json for transfer (no numbers changed)."""
import glob, json, sys
import numpy as np
OUTD = sys.argv[1]
fs = sorted(glob.glob(OUTD + '/cls_*.npz'))
meta, cols = [], {k: [] for k in ('w', 'f', 'pl', 'rec6', 'cls', 'nu', 'c0', 'ff')}
for i, p in enumerate(fs):
    z = np.load(p, allow_pickle=True)
    n = z['f'].size
    meta.append(dict(key=str(z['key']), npz=str(z['npz']), n=int(n), nch=int(z['nch']), chanw=float(z['chanw']), span=float(z['span']),
                     ptrig=float(z['ptrig']), dmax=float(z['dmax']), th_full=z['th_full'].tolist(), th_A=z['th_A'].tolist(),
                     masked_frac=float(z['masked_frac']), zero_frac=float(z['zero_frac']),
                     n_cls=[int((z['cls'] == k).sum()) for k in (0, 1, 2)]))
    cols['w'].append(np.full(n, i, np.int16)); cols['f'].append(z['f'].astype(np.float64)); cols['pl'].append(z['ploc_rel'].astype(np.float64))
    cols['rec6'].append(z['rec6'].astype(np.uint8)); cols['cls'].append(z['cls'].astype(np.uint8)); cols['nu'].append(z['nu_star'].astype(np.float64))
    cols['c0'].append(z['c0'].astype(np.int32)); cols['ff'].append(z['frac_flag'].astype(np.float32))
np.savez_compressed(OUTD + '/pack_r56.npz', meta=json.dumps(meta), **{k: np.concatenate(v) for k, v in cols.items()})
print(len(fs), sum(m['n'] for m in meta))
