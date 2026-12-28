#!/usr/bin/env python3
r"""v4.57 N core: the MATCHED counting rule on the saved off-star window maxima (rules_r48 N48-1/2).
Loads the r47 state (405 windows), the per-position LOBO maxima (T, channel) of the windows with full products, the per-window
frame (v_bary, v_sys) and the short / full line lists; returns per-window arrays used by n_r48.py."""
import csv
import json
import os
import pickle
import re
import sys

import numpy as np

CHAIN = os.environ.get('N_CHAIN', '<work>/SETI/r49build/i49/chain')  # r49: i47 tree deleted; same modules
sys.path.insert(0, CHAIN)
import maskframe_v411 as mf  # noqa: E402
import premask_r42 as pm     # noqa: E402

R47 = '<work>/SETI/review_r47'
ST = pickle.load(open(os.environ.get('N47_STATE', R47 + '/tmpN/state47.pkl'), 'rb'))
KIN = pickle.load(open(R47 + '/results/N/base46/kin_r46.pkl', 'rb'))
LOBO = os.environ.get('N_LOBO_DIR', R47 + '/tmpN/lobo_merged')
C, HALF = mf.C_KMS, mf.MASK_HALF_KMS
REST = {'pre': np.array(sorted(v[0] for v in dict(pm.PRE).values())),
        'full': np.array(sorted(v[0] for v in mf.TRANS.values()))}
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())  # noqa: E731

# atmospheric screen of the full-list reading (anycell_r36 / chance_v414 definition)
import calib_r15 as c15  # noqa: E402
_TLS = json.load(open(os.path.join(CHAIN, 'r15inputs/calib/calspec_r15.json')))
TL_RAD = 2 * float(_TLS['tsys_resolution_MHz'])
TL_ARR = np.array(sorted(x[0] for x in c15.telluric_lines(float(_TLS['t_atmosphere_K']), 80.0, 960.0)[1]))


def screened(f_topo):
    f = np.atleast_1d(f_topo) * 1e3
    i = np.clip(np.searchsorted(TL_ARR, f), 1, len(TL_ARR) - 1)
    return np.minimum(np.abs(TL_ARR[i] - f), np.abs(TL_ARR[i - 1] - f)) <= TL_RAD


def _slow(fs, lo, hi):
    out = np.zeros(fs.size, bool)
    for a, b in zip(lo, hi):
        out |= (fs >= a) & (fs <= b)
    return out


def vetoed(f_topo, vb, vs, mk):
    v = _slow(np.atleast_1d(f_topo) * (1.0 - vb / C) * (1.0 + vs / C), REST[mk] * (1 - HALF / C), REST[mk] * (1 + HALF / C))
    if mk == 'full':
        v = v | screened(f_topo)
    return v


# ---------------------------------------------------------------- frames
_T4 = [r for r in json.load(open(os.path.join(CHAIN, 't4_clean_r39.json')))['windows']
       if r.get('v_bary_kms') is not None and r.get('v_sys_kms') is not None]
_AC = json.load(open(os.path.join(CHAIN, 'r36inputs/anycell_r36.json')))['windows']


def frame(w):
    c = [r for r in _T4 if r['eb'] == w['eb'] and abs(r['flo'] - w['lo']) < 0.01 and norm(r['star']) == norm(w['star'])]
    if c:
        return float(c[0]['v_bary_kms']), float(c[0]['v_sys_kms']), 't4_clean'
    a = [x for x in _AC if x['eb'] == w['eb'] and abs(min(x['lo'], x['hi']) - w['lo']) < 0.01 and norm(x['star']) == norm(w['star'])]
    if a:
        return float(a[0]['v_bary']), float(a[0]['v_sys']), 'anycell'
    raise KeyError(w['key'])


def chanfreq(d, ch):
    return d['f_first_GHz'] + (d['f_last_GHz'] - d['f_first_GHz']) * np.asarray(ch, float) / (d['nch'] - 1)


def build():
    """per-window dict: key, eb, star, array, adkind, vad (512), T (512 or None), veto[mk] (512 bool or None),
    cov[mk] (share of channels in the mask), star_T, star_veto[mk], frame."""
    out = []
    for w in ST['windows']:
        vb, vs, src = frame(w)
        r = dict(k=(w['eb'], round(w['lo'], 3)), key=w['key'], eb=w['eb'], star=w['star'], array=w['array'], adkind=w['adkind'],
                 lo=w['lo'], hi=w['hi'], vad=np.asarray(w['vad'], float), vb=vb, vs=vs, frame_src=src, T=None, veto=None,
                 a_pre=w['a_pre'], a_full=w['a_full'])
        fp = os.path.join(LOBO, w['lobo_file']) if w['lobo_file'] else None
        if fp and os.path.exists(fp):
            d = json.load(open(fp))
            ml = d['max_lobo']
            T = np.array([m_[0] for m_ in ml[1:]], float)
            ch = np.array([m_[1] for m_ in ml[1:]], float)
            f = chanfreq(d, ch)
            r['T'] = T
            r['f'] = f
            r['veto'] = {mk: vetoed(f, vb, vs, mk) for mk in ('pre', 'full')}
            r['vad_match'] = float(np.abs(T - r['vad']).max())
            fs = chanfreq(d, np.arange(d['nch']))
            r['star_T'] = float(ml[0][0])
            r['star_f'] = float(chanfreq(d, ml[0][1]))
            r['star_veto'] = {mk: bool(vetoed(r['star_f'], vb, vs, mk)[0]) for mk in ('pre', 'full')}
            r['syn'] = d['syn_arcsec']
        else:
            fs = np.linspace(w['lo'], w['hi'], 4000)
        r['cov'] = {mk: float(vetoed(fs, vb, vs, mk).mean()) for mk in ('pre', 'full')}
        out.append(r)
    return out


if __name__ == '__main__':
    import collections
    W = build()
    print(len(W), collections.Counter(r['frame_src'] for r in W), sum(r['T'] is not None for r in W))
    print('max |T - vad|', max(r['vad_match'] for r in W if r['T'] is not None))
