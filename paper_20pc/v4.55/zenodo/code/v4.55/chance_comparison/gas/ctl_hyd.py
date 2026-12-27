#!/usr/bin/env python3
"""N52-GAS on hyd: zero-drift T0 at the star near every line of the longer list, anywhere in each window (rules_r52 N52-GAS).
usage: gas_hyd.py gas_in.json out.json [i0 i1]"""
import json, os, sys, glob, re
import numpy as np
SETI = '<data>/SETI'
sys.path.insert(0, SETI + '/r8')
import r8_window as R8  # noqa
CK = 299792.458
IN = json.load(open(sys.argv[1]))
LINES = np.array(sorted(IN['lines'].values())) * 1e9
NAMES = {v * 1e9: k for k, v in IN['lines'].items()}
HALF = IN['half_kms']
idx_f = SETI + '/r52/n/search_index_ctl.json'
if os.path.exists(idx_f):
    IDX = json.load(open(idx_f))
else:
    IDX = {}
    for root in [SETI + '/' + d for d in sorted(os.listdir(SETI)) if re.match(r'r[45]\d$', d)] + [SETI + '/targets']:
        for dp, dn, fn in os.walk(root):
            for f in fn:
                if f.endswith('_search.npz'):
                    eb = f.split('_spw')[0]
                    IDX.setdefault(eb, []).append(os.path.join(dp, f)[:-len('_search.npz')])
    os.makedirs(os.path.dirname(idx_f), exist_ok=True)
    json.dump(IDX, open(idx_f, 'w'))
W = IN['windows']
i0, i1 = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, len(W))
res = []
for w in W[i0:i1]:
    out = dict(key=w['key'], eb=w['eb'], lo=w['lo'], star=w['star'])
    cands = []
    for stem in IDX.get(w['eb'], []):
        try:
            s = np.load(stem + '_search.npz', allow_pickle=True)
            fq = np.asarray(s['freqs'], float) / 1e9
        except Exception:
            continue
        a, b = min(fq), max(fq)
        ov = max(0.0, min(b, w['hi']) - max(a, w['lo'])) / max(w['hi'] - w['lo'], 1e-9)
        if ov < 0.8:
            continue
        smax = float(np.max(np.asarray(s['best_src'][0], float)))
        d = abs(smax - w['star_T']) if w['star_T'] is not None else (0 if '/r4' in stem else 1)
        cands.append((d, stem, smax))
    if not cands:
        out['status'] = 'no product'; res.append(out); print(json.dumps(out), flush=True); continue
    cands.sort()
    d, stem, smax = cands[0]
    out.update(stem=stem, star_max_product=smax, d_match=d, n_cands=len(cands))
    try:
        z = np.load(stem + '_srcspec.npz', allow_pickle=True)
        tm = np.asarray(z['times'], float)
        Wn = R8.Window(stem)
        if np.asarray(Wn.sigma).shape[0] != len(Wn.times):
            keep = (np.asarray(z['W']) > 0).any(axis=1)
            Wn.times = Wn.times[keep]; Wn.I = Wn.I[keep]; tm = tm[keep] if len(tm) != len(Wn.times) else tm
        vc = R8.bary_kms(float(z['t1_ra']), float(z['t1_dec']), np.asarray(Wn.times))
        fq = np.asarray(Wn.freqs, float)
        fs = fq / (1.0 - (w['vs'] - np.mean(vc)) / CK)
        b0, _ = R8.drift_stat(Wn.I[:, :1, :], Wn.sigma, Wn.times, Wn.chanw, Wn.freqs, np.array([0.0]))
        T0 = np.asarray(b0[0], float)
        j = np.clip(np.searchsorted(LINES, fs), 1, len(LINES) - 1)
        dl = np.minimum(np.abs(LINES[j] - fs), np.abs(LINES[j - 1] - fs))
        near = dl <= fs * HALF / CK
        out['n_near'] = int(near.sum())
        if near.any():
            c = int(np.flatnonzero(near)[np.argmax(T0[near])])
            ln = LINES[j[c]] if abs(LINES[j[c]] - fs[c]) < abs(LINES[j[c] - 1] - fs[c]) else LINES[j[c] - 1]
            out.update(T0max_line=float(T0[c]), chan=c, f_star_GHz=float(fs[c] / 1e9), line=NAMES[ln], dv_kms=float((fs[c] - ln) / ln * CK))
        out['T0max_any'] = float(np.max(T0))
        out['status'] = 'ok'
    except Exception as ex:
        out['status'] = 'error ' + repr(ex)[:200]
    res.append(out)
    print(json.dumps(out), flush=True)
json.dump(res, open(sys.argv[2], 'w'), indent=1)
