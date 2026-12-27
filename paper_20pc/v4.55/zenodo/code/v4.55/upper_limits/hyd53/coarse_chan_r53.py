# output: results/L/hyd/coarse_chan_rawb_r53.json.gz (md5 f0ec413e437afe753b419c1a740d96c2), 564 windows, 0 bad
#!/usr/bin/env python3
"""r53-L (L53-6): per-channel star-frame frequency, line mask and ploc for every record coarse injection window (read-only)."""
import glob, json, os, sys
import numpy as np
sys.path.insert(0, '<data>/SETI/r43/rawb/R2/code')
import r2_inj
RB = '<data>/SETI/r43/rawb/R2/rb/out'
C = json.load(open(os.path.join(RB, 'windows_config_B.json')))
W, IV = C['windows'], C['mask_intervals']
FC = {r['key']: r for r in json.load(open(os.path.join(RB, 'fit', 'fits_cache.json')))}
out, bad = {}, []
for p in sorted(glob.glob(os.path.join(RB, 'inj', 'coarse_*.npz'))):
    z = np.load(p, allow_pickle=True)
    meta = json.loads(str(z['meta'])); key = meta['key']; cfg = W[key]
    try:
        D = r2_inj.prepare(cfg, IV, mode='star')
    except Exception as e:
        bad.append((key, 'prepare: ' + str(e)[:80])); continue
    pl = np.asarray(z['ploc_over_ptrig'], float)
    plD = (D['ploc'] / D['ptrig'])[~D['masked']]
    if plD.size != pl.size or not np.allclose(plD[np.isfinite(plD)], pl[np.isfinite(pl)], rtol=1e-6):
        bad.append((key, 'ploc mismatch %d vs %d' % (plD.size, pl.size))); continue
    mk, nu = D['masked'], D['nu_star']
    f = FC.get(key, {})
    out[key] = dict(i=cfg['i'], system=cfg['system'], chanw=abs(float(cfg['chan_width_Hz'])), nu=np.round(nu, 7).tolist(),
                    mk=mk.astype(int).tolist(), pl=np.round(np.where(mk, np.nan, D['ploc'] / D['ptrig']), 5).tolist(), mu_l=f.get('mu_l'), s_l=f.get('s_l'), A_l=f.get('A_l'),
                    m6=f.get('m6'), masked_frac=meta['masked_frac'], n_unmasked=meta['n_unmasked'])
json.dump(dict(windows=out, bad=bad), open('<data>/SETI/r53/L/coarse_chan_rawb_r53.json', 'w'))
print('windows', len(out), 'bad', len(bad), bad[:5])
