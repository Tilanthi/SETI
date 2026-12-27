#!/usr/bin/env python3
"""r51-L L51-2b (copy of r50 L50-12, seed base 5140) (server): strong-carrier safety of the search (noise scale, sidelobes at blank-sky positions, window-drop rule).
usage: l50_strong_hyd.py strong_in.json.gz i0 i1 out.json      (windows i0..i1-1; one process per slice)"""
import sys, os, json, gzip, math, zlib
import numpy as np
T7 = '<data>/SETI/r39/T7'
sys.path.insert(0, os.path.join(T7, 'code'))
from asdm_uvw import load, target_times, uvw_tracks
ROOTS = [os.path.join(T7, 'asdm', '%s'), '<data>/SETI/r44/L/s14/asdm/%s', '<data>/SETI/r45/F/asdm/%s',
         '<data>/SETI/r45/v/asdm/%s', '<data>/SETI/r41/K4/asdm/%s/%s']
AS = math.pi / 180 / 3600; C = 299792458.0
LEVELS = [1, 3, 10, 30, 100, 300, 1000]
NTR = 200; NCAL = 400; MADF = 1.4826; NCH = 24


def adir(eb):
    for p in ROOTS:
        d = p % ((eb,) * p.count('%s'))
        if os.path.exists(d + '/Antenna.xml'):
            return d
    return None


def beamvec(w):
    ants, scans, fields, sub = load(adir(w['eb']))
    tot = {}
    for s in (sub or []):
        if (s['intent'] or '').startswith('ON_SOURCE'):
            tot[s['field']] = tot.get(s['field'], 0) + s['t1'] - s['t0']
    fn = max(tot, key=tot.get)
    fdir = [f[1] for f in fields if f[0] == fn][0]
    ts = target_times(scans, sub, 30.0, field=fn)
    U, V, _, _ = uvw_tracks(ants, ts, fdir[0], fdir[1], dish=w['dish'])
    k = 2 * np.pi * w['nu'] * 1e9 / C * AS
    dl = np.array(w['dl']); dm = np.array(w['dm']); B = np.empty(dl.size)
    for i0 in range(0, dl.size, 64):
        B[i0:i0 + 64] = np.cos(k * (np.outer(dl[i0:i0 + 64], U) + np.outer(dm[i0:i0 + 64], V))).mean(axis=1)
    return B


def trial(rng, w, B, amp, nmax):
    nint = w['nint']; dt = w['seconds'] / nint; t = np.arange(nint)
    drift = rng.uniform(-w['drift_max'], w['drift_max'])
    c0 = rng.uniform(NCH / 2 - 3, NCH / 2 + 1)
    pos = c0 + drift * t * dt / w['chanw']                         # channel of the tone in each integration
    pos = np.clip(pos, 0, NCH - 1.001)
    ci = np.floor(pos).astype(int); fr = pos - ci
    tone = np.zeros((nint, NCH), np.float32)
    tone[t, ci] += amp * (1 - fr); tone[t, ci + 1] += amp * fr
    npb = B.size
    probes = rng.standard_normal((nint, npb, NCH)).astype(np.float32) + B[None, :, None].astype(np.float32) * tone[:, None, :]
    star = rng.standard_normal((nint, NCH)).astype(np.float32) + tone
    med = np.median(probes, axis=1)
    sig = MADF * np.median(np.abs(probes - med[:, None, :]), axis=1)      # record noise scale (nint, NCH)
    iv = 1.0 / sig ** 2
    # star: 7 drift trials around the true one, best start channel
    best = -np.inf
    for kk in range(-3, 4):
        d = drift + kk * w['drift_step']
        sh = np.round(d * t * dt / w['chanw']).astype(int)
        for cs in range(int(c0) - 2, int(c0) + 3):
            cc = cs + sh
            ok = (cc >= 0) & (cc < NCH)
            num = (star[t[ok], cc[ok]] * iv[t[ok], cc[ok]]).sum(); den = iv[t[ok], cc[ok]].sum()
            best = max(best, num / math.sqrt(den))
    # probes: T along the true track (best start channel of 3), then window maximum with the real noise-only maximum
    sh = np.round(drift * t * dt / w['chanw']).astype(int)
    Tp = np.full(npb, -np.inf)
    for cs in range(int(round(c0)) - 1, int(round(c0)) + 2):
        cc = cs + sh; ok = (cc >= 0) & (cc < NCH)
        num = (probes[t[ok], :, cc[ok]] * iv[t[ok], cc[ok]][:, None]).sum(axis=0); den = iv[t[ok], cc[ok]].sum()
        Tp = np.maximum(Tp, num / math.sqrt(den))
    pmax = np.maximum(Tp, nmax)
    frac6 = float((pmax >= 6.0).mean())
    sig_inflate = float(np.median(sig[t, ci]))                      # noise scale along the track (unit noise = 1)
    return best, frac6, sig_inflate


W = json.load(gzip.open(sys.argv[1], 'rt'))[int(sys.argv[2]):int(sys.argv[3])]
out = []
for w in W:
    rng = np.random.default_rng(5140 + zlib.crc32(w['file'].encode()) % 100000)
    try:
        B = beamvec(w)
    except Exception as e:
        out.append(dict(file=w['file'], status='beam error %s' % e)); continue
    nmax = np.array(w['noise_max'], float)
    # calibrate 1x: 90 % recovery (T >= 6) by bisection on amplitude
    lo, hi = 0.0, 2.0
    for _ in range(10):
        a = (lo + hi) / 2
        r = np.mean([trial(rng, w, B, a, nmax)[0] >= 6.0 for _ in range(60)])
        if r >= 0.9:
            hi = a
        else:
            lo = a
    a1 = hi
    res = dict(file=w['file'], system=w['system'], kind=w['kind'], dish=w['dish'], absmaxB=float(np.abs(B).max()),
               fracBpos=float((B > 0).mean()), medB=float(np.median(B)), a1=a1, nint=w['nint'], frac_noise6=float((nmax >= 6).mean()), levels={})
    for L in LEVELS:
        Ts, fs, sg = [], [], []
        for _ in range(NTR):
            T_, f_, s_ = trial(rng, w, B, a1 * L, nmax)
            Ts.append(T_); fs.append(f_); sg.append(s_)
        Ts = np.array(Ts); fs = np.array(fs)
        res['levels'][str(L)] = dict(rec_T6=float((Ts >= 6).mean()), dropped=float((fs > 0.5).mean()),
                                     recovered=float(((Ts >= 6) & (fs <= 0.5)).mean()), frac6_med=float(np.median(fs)),
                                     frac6_max=float(fs.max()), Tstar_med=float(np.median(Ts)), sig_med=float(np.median(sg)))
    out.append(res)
    print(w['file'], w['kind'], 'a1 %.3f' % a1, {L: (round(v['recovered'], 3), round(v['frac6_med'], 3)) for L, v in res['levels'].items()}, flush=True)
json.dump(out, open(sys.argv[4], 'w'), indent=1)
print('DONE')
