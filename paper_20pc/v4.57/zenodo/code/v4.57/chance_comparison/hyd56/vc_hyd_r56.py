#!/usr/bin/env python3
"""r56-N N56-VC (rules_r56 N block): cause of the Vega 216 GHz coarse window failure (blank-sky median max T 11).
Read-only on record products. Star + 8 stored probes of the 216 GHz window and, for comparison, the other Vega spws of the same EB.
(i) time-mean residual (record baseline removed) per position, correlation between positions; (ii) robust per-channel std of the
residual over integrations / record sigma; (iii) record metadata; (iv) single-element tests with the record full_search:
T1 subtract the common-mode spectrum (median over the 9 stored positions, per integration and channel) before the search;
T2 replace the record sigma by the measured per-channel std of the residual (per channel, all integrations).
Usage: vc_hyd_r56.py OUT.json"""
import json, os, sys
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[v] = '1'
import numpy as np
sys.path.insert(0, '<data>/SETI/r43/rawb/R2/code')
import r2_inj
C = json.load(open('<data>/SETI/r43/rawb/R2/rb/out/windows_config_t5.json'))
W, IV = C['windows'], C['mask_intervals']
EB = 'A002_Xb825df_X5c1f'
keys = sorted(k for k in W if k.startswith('T5|Vega|%s|' % EB))
out = dict(keys=keys, windows={})


def resid(D):
    return D['X0'] - r2_inj.baseline_cols(D['med'], D['cen'], np.arange(D['nch']))


def search_with(D, X0=None, invvar=None):
    E = dict(D)
    if X0 is not None:
        E['X0'] = X0
        nb, edges = E['nb'], E['edges']
        med = np.empty((E['nint'], nb))
        for k in range(nb):
            med[:, k] = np.median(X0[:, edges[k]:edges[k + 1]], axis=1)
        E['med'] = med
    if invvar is not None:
        E['invvar'] = invvar
    return r2_inj.full_search(E)


def mstat(M, mk):
    u = M[~mk]
    return dict(max=float(u.max()), n_ge5=int((u >= 5).sum()), n_unmasked=int(u.size))


for k in keys:
    cfg = W[k]
    st = cfg['stem']
    zs = np.load(st + '_srcspec.npz', allow_pickle=True)
    zr = np.load(st + '_search.npz', allow_pickle=True)
    res = json.load(open(st + '_result.json'))
    names = [str(x) for x in zs['control_sample_names']]
    Ds = [r2_inj.prepare(cfg, IV, mode='star')] + [r2_inj.prepare(cfg, IV, mode='ctrl', ctrl=j) for j in range(len(names))]
    mk = Ds[0]['masked']
    R = np.stack([resid(D) for D in Ds])                         # (npos, nint, nch)
    sig = 1.0 / np.sqrt(np.where(Ds[0]['invvar'] > 0, Ds[0]['invvar'], np.nan))
    tm = np.nanmean(R, axis=1)                                     # time-mean residual per position (npos, nch)
    se = np.nanmedian(sig, axis=0) / np.sqrt(Ds[0]['nint'])         # expected error of a time-mean
    cc = np.corrcoef(tm)
    iu = np.triu_indices(len(Ds), 1)
    cm = np.median(R, axis=0)                                      # common mode over the 9 positions
    rstd = 1.4826 * np.median(np.abs(R - np.median(R, axis=1, keepdims=True)), axis=1)   # (npos, nch) over integrations
    o = dict(nu_lo=cfg['nu_lo_GHz'], nu_hi=cfg['nu_hi_GHz'], nint=int(Ds[0]['nint']), nch=int(Ds[0]['nch']), nb=int(Ds[0]['nb']),
             n_fields=res.get('n_fields'), rms_per_int_mJy=res.get('rms_per_int_mJy'), rms_theory_per_int_mJy=res.get('rms_theory_per_int_mJy'),
             time_span_s=res.get('time_span_s'), n_drift=int(len(Ds[0]['drifts'])),
             ctrl_median=float(np.median(np.asarray(zr['ctrl_max'], float))),
             ctrl_ge6=float((np.asarray(zr['ctrl_max'], float) >= 6).mean()),
             timemean_over_err_median_abs=[float(np.nanmedian(np.abs(t / se))) for t in tm],
             timemean_over_err_max=[float(np.nanmax(t / se)) for t in tm],
             corr_timemean_median=float(np.median(cc[iu])),
             commonmode_timemean_over_err=np.round(np.nanmean(cm, axis=0) / se, 2).tolist(),
             std_over_sigma_median=[float(np.nanmedian(rstd[i] / np.nanmedian(sig, axis=0))) for i in range(len(Ds))],
             freqs_GHz=np.round(Ds[0]['freqs'] / 1e9, 4).tolist())
    base = [mstat(D['M0'], mk) for D in Ds]
    t1 = []
    t2 = []
    iv2 = None
    for i, D in enumerate(Ds):
        t1.append(mstat(search_with(D, X0=D['X0'] - cm), mk))
        s2 = np.broadcast_to(rstd[i][None, :], D['invvar'].shape)
        iv2 = np.where(s2 > 0, 1.0 / s2 ** 2, 0.0)
        t2.append(mstat(search_with(D, invvar=iv2), mk))
    o['base'] = base
    o['T1_commonmode_removed'] = t1
    o['T2_measured_std'] = t2
    o['probe_names'] = names
    out['windows'][k] = o
    json.dump(out, open(sys.argv[1], 'w'), indent=1)
    print(k, 'base probes median max %.2f T1 %.2f T2 %.2f' % (np.median([b['max'] for b in base[1:]]), np.median([b['max'] for b in t1[1:]]),
                                                               np.median([b['max'] for b in t2[1:]])), flush=True)
print('done')
