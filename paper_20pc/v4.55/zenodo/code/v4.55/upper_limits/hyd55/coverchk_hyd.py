#!/usr/bin/env python3
"""r55-L COVERCHK (server, 1 process, read-only on record products).
For every window of the record search configurations (main fine r43 RAW-A R2 config, the s14 further-window config,
the coarse B config and the bright-star T5 config) read the STORED fixed-rule search product at the star
(<stem>_search.npz best_src[0] = largest T over the full drift grid for each start channel; freqs = the searched,
edge-trimmed channels) and record: searched channel range (topocentric and star frame), non-finite channels, the largest
T outside the record attribution mask (star frame, r2_inj.mask_channels rule, config mask_intervals), its frequency,
counts of unmasked channels with T >= 5 / 5.5 / 6, and the drift range of the search (result.json).
Usage: coverchk_hyd.py OUT.json.gz"""
import gzip, json, os, sys
for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_v, '1')
import numpy as np

S = '<data>/SETI'
CFGS = [('main', S + '/r43/rawa/R2/out/windows_config.json'),
        ('further', S + '/r44/L/s14/out/config.json'),
        ('coarseB', S + '/r43/rawa/R2/rb/out/windows_config_B.json'),
        ('t5', S + '/r43/rawa/R2/rb/out/windows_config_t5.json')]
C_KMS = 299792.458


def star_nu(f, cfg):
    vb = cfg.get('v_bary_kms') or 0.0
    vs = cfg.get('v_sys_kms') or 0.0
    return f * (1.0 - vb / C_KMS) * (1.0 + vs / C_KMS)


out = {}
for tag, p in CFGS:
    d = json.load(open(p))
    ws = d['windows']; ws = list(ws.values()) if isinstance(ws, dict) else ws
    ints = d['mask_intervals']
    for w in ws:
        k = w['key']
        r = dict(cfg=tag, key=k, eb=w.get('eb'), system=w.get('system'), star=w.get('star'), set=w.get('set', ''),
                 window_use=w.get('window_use', ''), response_at_star=w.get('response_at_star'), stem=w['stem'])
        try:
            zr = np.load(w['stem'] + '_search.npz', allow_pickle=True)
            f = np.asarray(zr['freqs'], float) / 1e9
            bs = np.asarray(zr['best_src'])
            M0 = bs[0].astype(float)
            nu = star_nu(f, w)
            mk = np.zeros(nu.size, bool)
            for a, b in ints:
                mk |= (nu >= a) & (nu <= b)
            fin = np.isfinite(M0)
            um = fin & ~mk
            r.update(ok=True, n_ch=int(f.size), best_src_shape=list(bs.shape), f_lo=float(f.min()), f_hi=float(f.max()),
                     f_first=float(f[0]), f_last=float(f[-1]),
                     nu_star_lo=float(nu.min()), nu_star_hi=float(nu.max()), chanw_GHz=float(abs(np.median(np.diff(f)))),
                     n_nonfinite=int((~fin).sum()), nonfinite_idx=np.flatnonzero(~fin).tolist()[:5000],
                     n_masked=int(mk.sum()), Tmax_unmasked=float(M0[um].max()) if um.any() else None,
                     nu_star_at_max=float(nu[um][np.argmax(M0[um])]) if um.any() else None,
                     n_ge5=int((M0[um] >= 5).sum()), n_ge55=int((M0[um] >= 5.5).sum()), n_ge6=int((M0[um] >= 6).sum()),
                     Tmax_masked=float(M0[fin & mk].max()) if (fin & mk).any() else None)
            if r['n_ge6']:
                r['ge6_nu_star'] = nu[um][M0[um] >= 6].tolist()[:50]
            rj = w['stem'] + '_result.json'
            if os.path.exists(rj):
                res = json.load(open(rj))
                r.update(drift_max_Hz_s=res.get('drift_max_Hz_s'), n_drift_trials=res.get('n_drift_trials'), n_int=res.get('n_int'),
                         l_rec=res.get('l_arcsec', res.get('src_l_arcsec')), m_rec=res.get('m_arcsec', res.get('src_m_arcsec')),
                         res_keys=sorted(res)[:80])
        except Exception as e:  # noqa
            r.update(ok=False, err=repr(e)[:300])
        out[tag + '|' + k] = r
    print(tag, len(ws), flush=True)
json.dump(out, gzip.open(sys.argv[1], 'wt'))
print('done', len(out))
