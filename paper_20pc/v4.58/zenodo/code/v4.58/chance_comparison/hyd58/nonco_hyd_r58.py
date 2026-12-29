#!/usr/bin/env python3
"""r58-N NONCO (rules_r58 N58-5; server, 1 process, READ-ONLY on record products).
For every window of the record configurations used by r57 SCOV (main, further, coarseB, t5, vma): read the stored no-injection
search at the star (<stem>_search.npz best_src[0], best_drift[0]); features = runs of adjacent channels with T >= 5 (peak channel);
classify the peak in the star frame against the record line list (maskframe_v411.TRANS, +-50 km/s) and the topocentric atmospheric
screen (637 lines, +-62.5 MHz); for features outside the CO isotopologue bands, zero-drift S/N from the stored star waterfall
(_srcspec.npz I_star, W): weighted time mean per channel minus the median over channels, / (1.4826 MAD over channels); max within
+-2 channels of the matched transition's catalogue frequency (star frame) and at the peak channel.
Usage: nonco_hyd_r58.py LINES.json OUT.json"""
import json
import os
import sys
for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_v, '1')
import numpy as np

S = '<data>/SETI'
CFGS = [('main', S + '/r43/rawa/R2/out/windows_config.json'),
        ('further', S + '/r44/L/s14/out/config.json'),
        ('coarseB', S + '/r43/rawa/R2/rb/out/windows_config_B.json'),
        ('t5', S + '/r43/rawa/R2/rb/out/windows_config_t5.json'),
        ('vma', S + '/r55/c/X/vma_config.json')]
LN = json.load(open(sys.argv[1]))
C = LN['c_kms']
HALF = LN['half_kms']
TR = [(k, v[0]) for k, v in LN['trans'].items()]
TL = np.array(sorted(x[0] for x in LN['tl']))          # MHz
TLS = {round(x[0], 4): x[1] for x in LN['tl']}
TLR = LN['tl_rad_MHz']
COISO = ('CO(', '13CO(', 'C18O(')


def spec_of(k):
    return k.split('(')[0]


def cls_of(k):
    if k.startswith(COISO):
        return 'CO'
    if k.startswith('H(') or k.startswith('H ('):
        return 'recomb'
    return 'other_mol'


def star_nu(f, cfg):
    vb = float(cfg.get('v_bary_kms') or 0.0)
    vs = float(cfg.get('v_sys_kms') or 0.0)
    return f * (1.0 - vb / C) * (1.0 + vs / C)


def match(nu):
    return [(k, f0) for k, f0 in TR if abs(nu - f0) <= f0 * HALF / C]


def atmos(f_topo):
    fm = f_topo * 1e3
    i = int(np.clip(np.searchsorted(TL, fm), 1, len(TL) - 1))
    j = i if abs(TL[i] - fm) < abs(TL[i - 1] - fm) else i - 1
    return (abs(TL[j] - fm) <= TLR), float(TL[j]), TLS.get(round(float(TL[j]), 4), '?')


def zd_snr(stem, f_search_hz):
    p = stem + '_srcspec.npz'
    if not os.path.exists(p):
        return None
    z = np.load(p, allow_pickle=True)
    I = np.asarray(z['I_star'], float)
    W = np.asarray(z['W'], float)
    fr = np.asarray(z['freqs'], float)
    W = np.where(np.isfinite(I), W, 0.0)
    I = np.where(np.isfinite(I), I, 0.0)
    den = W.sum(0)
    sp = np.where(den > 0, (W * I).sum(0) / np.maximum(den, 1e-30), np.nan)
    ok = np.isfinite(sp)
    med = np.median(sp[ok])
    mad = 1.4826 * np.median(np.abs(sp[ok] - med))
    snr = (sp - med) / mad if mad > 0 else sp * np.nan
    return fr, snr


out = []
for tag, p in CFGS:
    d = json.load(open(p))
    ws = d['windows']
    ws = list(ws.values()) if isinstance(ws, dict) else ws
    n_ok = 0
    for w in ws:
        r = dict(cfg=tag, key=w['key'], eb=w.get('eb'), system=w.get('system'), star=w.get('star'), set=w.get('set', ''),
                 included=w.get('included'), array=w.get('array'), chan_Hz=w.get('chan_width_Hz'), feats=[])
        try:
            zr = np.load(w['stem'] + '_search.npz', allow_pickle=True)
            f = np.asarray(zr['freqs'], float)
            M0 = np.asarray(zr['best_src'][0], float)
            D0 = np.asarray(zr['best_drift'][0], float)
            r['ok'] = True
            n_ok += 1
        except Exception as e:  # noqa
            r.update(ok=False, err=repr(e)[:200])
            out.append(r)
            continue
        hit = np.isfinite(M0) & (M0 >= 5.0)
        idx = np.flatnonzero(hit)
        runs = []
        if idx.size:
            br = np.flatnonzero(np.diff(idx) != 1)
            st = np.concatenate([[0], br + 1])
            en = np.concatenate([br, [idx.size - 1]])
            runs = [idx[a:b + 1] for a, b in zip(st, en)]
        zs = None
        for run in runs:
            c = int(run[np.argmax(M0[run])])
            ft = f[c] / 1e9
            nu = star_nu(ft, w)
            mm = match(nu)
            at, tl_f, tl_sp = atmos(ft)
            if mm:
                cl = 'CO' if any(cls_of(k) == 'CO' for k, _ in mm) else ('recomb' if all(cls_of(k) == 'recomb' for k, _ in mm) else 'other_mol')
            elif at:
                cl = 'atmos'
            else:
                cl = 'unmasked'
            fe = dict(ch=c, n_ch=int(run.size), T=float(M0[c]), drift=float(D0[c]), f_topo=ft, nu_star=nu, cls=cl,
                      trans=[k for k, _ in mm], atm=[tl_f, tl_sp] if at else None)
            if cl in ('other_mol', 'recomb', 'atmos'):
                if zs is None:
                    zs = zd_snr(w['stem'], f) or False
                if zs:
                    fr, snr = zs
                    j = int(np.argmin(np.abs(fr - f[c])))
                    fe['zd_peak'] = float(np.nanmax(snr[max(0, j - 2):j + 3]))
                    best = None
                    for k, f0 in mm:
                        # catalogue frequency -> topocentric
                        vb = float(w.get('v_bary_kms') or 0.0)
                        vs = float(w.get('v_sys_kms') or 0.0)
                        ftopo0 = f0 / ((1.0 - vb / C) * (1.0 + vs / C)) * 1e9
                        jj = int(np.argmin(np.abs(fr - ftopo0)))
                        inside = fr.min() - 1e6 <= ftopo0 <= fr.max() + 1e6
                        v = float(np.nanmax(snr[max(0, jj - 2):jj + 3])) if inside else None
                        if v is not None and (best is None or v > best[1]):
                            best = (k, v)
                    fe['zd_cat'] = best
                else:
                    fe['zd_peak'] = None
                    fe['zd_cat'] = None
            r['feats'].append(fe)
        out.append(r)
    print(tag, len(ws), 'ok', n_ok, flush=True)
json.dump(out, open(sys.argv[2], 'w'))
print('done', len(out))
