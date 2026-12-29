#!/usr/bin/env python3
"""r57-L SEARCHCOV (rule L57-S2; server, 1 process, READ-ONLY on record products).
For every window of the record search configurations (main fine r43 RAW-A R2, s14 further, coarse B, bright T5) and the
three-plus-one van Maanen (VMA) stems, read the STORED no-injection search product at the star (<stem>_search.npz:
freqs = searched (edge-trimmed) channels, best_src[0] = largest T over the full drift grid per start channel) and write:
- the searched 1 MHz bin set (bins whose centre lies within half a channel width + 1e-6 GHz of a finite searched channel),
  run-length encoded, in the topocentric frame and in the star frame (config v_bary/v_sys, same formula as coverchk r55);
- linearity of the channel axis, channel count vs the config window width, npz keys (restriction check), drift range;
- every channel outside the config mask (star frame) with T >= 6 (nu_star, T), and the largest such T.
Usage: scov_hyd.py OUT.json.gz"""
import gzip, json, math, os, sys
for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_v, '1')
import numpy as np

S = '<data>/SETI'
CFGS = [('main', S + '/r43/rawa/R2/out/windows_config.json'),
        ('further', S + '/r44/L/s14/out/config.json'),
        ('coarseB', S + '/r43/rawa/R2/rb/out/windows_config_B.json'),
        ('t5', S + '/r43/rawa/R2/rb/out/windows_config_t5.json'),
        ('vma', S + '/r55/c/X/vma_config.json')]
C_KMS = 299792.458
BIN = 0.001
MAINMASK = json.load(open(S + '/r43/rawa/R2/out/windows_config.json'))['mask_intervals']


def star_nu(f, cfg):
    vb = cfg.get('v_bary_kms') or 0.0
    vs = cfg.get('v_sys_kms') or 0.0
    return f * (1.0 - vb / C_KMS) * (1.0 + vs / C_KMS)


def binset(nu, cw):
    lo = np.ceil((nu - 0.5 * cw - 1e-6) / BIN - 0.5).astype(np.int64)
    hi = np.floor((nu + 0.5 * cw + 1e-6) / BIN - 0.5).astype(np.int64)
    ids = set()
    for a, b in zip(lo.tolist(), hi.tolist()):
        ids.update(range(a, b + 1))
    return rle(np.array(sorted(ids), np.int64))


def rle(ids):
    if ids.size == 0:
        return []
    br = np.flatnonzero(np.diff(ids) != 1)
    st = np.concatenate([[0], br + 1]); en = np.concatenate([br, [ids.size - 1]])
    return [[int(ids[a]), int(ids[b])] for a, b in zip(st, en)]


out = {}
for tag, p in CFGS:
    d = json.load(open(p))
    ws = d['windows']; ws = list(ws.values()) if isinstance(ws, dict) else ws
    ints = d.get('mask_intervals') or MAINMASK
    for w in ws:
        k = w['key']
        r = dict(cfg=tag, key=k, eb=w.get('eb'), system=w.get('system'), star=w.get('star'), set=w.get('set', ''),
                 stem=w['stem'], n_mask_int=len(ints), nu_lo_cfg=w.get('nu_lo_GHz', w.get('nu_lo')), nu_hi_cfg=w.get('nu_hi_GHz', w.get('nu_hi')),
                 chan_cfg_Hz=w.get('chan_width_Hz'))
        try:
            zr = np.load(w['stem'] + '_search.npz', allow_pickle=True)
            r['npz_keys'] = sorted(zr.files)
            f = np.asarray(zr['freqs'], float) / 1e9
            bs = np.asarray(zr['best_src'])
            M0 = bs[0].astype(float)
            df = np.diff(f)
            cw = float(abs(np.median(df))) if f.size > 1 else abs(float(w.get('chan_width_Hz') or 0)) / 1e9
            fin = np.isfinite(M0)
            nu = star_nu(f, w)
            mk = np.zeros(nu.size, bool)
            for a, b in ints:
                mk |= (nu >= a) & (nu <= b)
            um = fin & ~mk
            r.update(ok=True, n_ch=int(f.size), n_finite=int(fin.sum()), cw_GHz=cw, lin_dev=float(np.max(np.abs(np.abs(df) - cw)) / cw) if df.size else 0.0,
                     f_lo=float(f.min()), f_hi=float(f.max()), nu_star_lo=float(nu.min()), nu_star_hi=float(nu.max()),
                     best_src_shape=list(bs.shape), bins_topo=binset(f[fin], cw), bins_star=binset(nu[fin], cw),
                     Tmax_unmasked=float(M0[um].max()) if um.any() else None, Tmax_masked=float(M0[fin & mk].max()) if (fin & mk).any() else None,
                     n_ge6_unmasked=int((M0[um] >= 6).sum()), ge6=[[float(a), float(b)] for a, b in zip(nu[um][M0[um] >= 6], M0[um][M0[um] >= 6])][:200],
                     n_ge55_unmasked=int((M0[um] >= 5.5).sum()), n_ge5_unmasked=int((M0[um] >= 5).sum()))
            rj = w['stem'] + '_result.json'
            if os.path.exists(rj):
                res = json.load(open(rj))
                r.update(drift_max_Hz_s=res.get('drift_max_Hz_s'), n_drift_trials=res.get('n_drift_trials'), n_int=res.get('n_int'),
                         res_restrict_keys=[x for x in res if any(t in x.lower() for t in ('restrict', 'fwin', 'freq_win', 'predict', 'target_freq', 'subband'))])
            else:
                r['no_result_json'] = True
        except Exception as e:  # noqa
            r.update(ok=False, err=repr(e)[:300])
        out[tag + '|' + k] = r
    print(tag, len(ws), flush=True)
json.dump(out, gzip.open(sys.argv[1], 'wt'))
print('done', len(out))
