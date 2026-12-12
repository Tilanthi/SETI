#!/usr/bin/env python3
"""R1 r40 (a): phase-centre test for one window MS, with the survey's own extractor arithmetic and search
(T2's t2_core: imports seti_extract_generic / seti_drift_search_generic; T2_SIGN=-1 = sign-corrected DFT).

The 'star' is set to the PHASE CENTRE of the field (caller: SETI_STAR_RA/DEC = phase centre, PM 0, parallax 0,
SETI_PX=0), so the survey's own probe geometry (search rings + the 512-position control annulus) is centred on
the phase centre.  Extra positions as T2's B4: a near-centre disc (50 positions uniform within one synthesised
beam of the phase centre), a ring at one synthesised beam (50), and 6 matched-geometry clusters of 50 positions
(one-beam discs about points of the control annulus).

For every position: the survey's drift-maximised profile; events = maximal runs of channels >= threshold
(cells_extract rule), outside the survey line mask (111 transitions, +-50 km/s, evaluated at v = 0 in the frame
of the data's frequency axis [TOPO], since the fields have no stellar velocity).  Counts per group in the bands
4 <= T < 5 and T >= 5, 5.25, 5.5, 6.  Output: JSON (one per window).

    python pc_window.py OUT.json EB [nproc]
"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.environ.get('T2_CORE_DIR', '/data/work/astra-pa/SETI/r39/T2/code'))
import t2_core as T  # noqa: E402

OUT, EB = sys.argv[1], sys.argv[2]
NP = int(sys.argv[3]) if len(sys.argv) > 3 else 8
T0 = time.time()
THR = [5.0, 5.25, 5.5, 6.0]
JOBS = os.environ.get('R1_MASKJOBS', '/data/work/astra-pa/SETI/r15cells/cells_jobs.json')


def log(*a):
    print('[pc %s %6.0fs]' % (EB[-6:], time.time() - T0), *a, flush=True)


win = T.Window(EB)
ARC = T.ARCSEC
lsa, msa = win.l_star / ARC, win.m_star / ARC
rng = np.random.default_rng(int(os.environ.get('R1_PC_SEED', '4010')))
NX = 50
r_ring = win.syn
th = 2 * np.pi * (np.arange(NX) + 0.5) / NX
ring = np.stack([r_ring * np.cos(th) - lsa, r_ring * np.sin(th) - msa], 1)
rr = win.syn * np.sqrt(rng.uniform(0, 1, 4 * NX))
tt = rng.uniform(0, 2 * np.pi, 4 * NX)
cen = np.stack([rr * np.cos(tt), rr * np.sin(tt)], 1)
cen = cen[np.hypot(cen[:, 0] - lsa, cen[:, 1] - msa) > 0.25 * win.syn][:NX] - [lsa, msa]
NCL = 6
ann_lo = max(0.14 * win.pb, 2.0 * win.syn)
ann_hi = 0.78 * win.pb
rc = 0.5 * (ann_lo + ann_hi)
clus = []
for q in range(NCL):
    a = 2 * np.pi * (q + 0.25) / NCL
    cx, cy = rc * np.cos(a), rc * np.sin(a)
    r2 = win.syn * np.sqrt(rng.uniform(0, 1, NX))
    t2_ = rng.uniform(0, 2 * np.pi, NX)
    clus.append(np.stack([cx + r2 * np.cos(t2_), cy + r2 * np.sin(t2_)], 1))
clus = np.concatenate(clus)
extra = np.concatenate([ring, cen, clus])
win.names = (win.names[:win.n_std] + ['ring_%d' % k for k in range(len(ring))] + ['cen_%d' % k for k in range(len(cen))]
             + ['clus_%d' % k for k in range(len(clus))])
win.dl = np.concatenate([win.dl[:win.n_std], extra[:, 0]])
win.dm = np.concatenate([win.dm[:win.n_std], extra[:, 1]])
win.lpos = win.l_star + win.dl * ARC
win.mpos = win.m_star + win.dm * ARC
n0 = win.n_std
I_RING = np.arange(n0, n0 + len(ring))
I_CEN = np.arange(n0 + len(ring), n0 + len(ring) + len(cen))
I_CLUS = np.arange(n0 + len(ring) + len(cen), n0 + len(ring) + len(cen) + len(clus))
I_SRC = np.arange(1, win.n_src)
I_PROBE = np.arange(win.n_src, win.n_std)
log('pc offset %.2f" pb %.2f" syn %.2f" n_src %d n_ctrl %d' % (win.off_star, win.pb, win.syn, win.n_src, len(I_PROBE)))

I_all, W_all = win.cube('all')
cont = I_all[:, 0, :]
cont_mJy = float(np.nanmedian(cont) * 1e3)
SR = T.Search(win, I_all, W_all)
pos = np.concatenate([[0], I_SRC, I_PROBE, I_RING, I_CEN, I_CLUS]).astype(int)
prof, bdr = SR.profile(pos, nproc=NP)
log('profile', prof.shape, 'nint', SR.nint, 'drifts', len(SR.drifts))

jobs = json.load(open(JOBS))
HALF, CK = float(jobs['half']), float(jobs['c'])
REST = np.array(sorted(jobs['trans'].values()), float)
fs = SR.freqs / 1e9
inmask = np.zeros(SR.nch, bool)
for fr in REST:
    inmask |= (fs >= fr * (1.0 - HALF / CK)) & (fs <= fr * (1.0 + HALF / CK))
# (a) fields: the same transitions +-500 km/s at the target's catalogued systemic velocity (R1_VSYS_KMS, optical
# convention cz; relativistic redshift for z>0.03 via R1_Z)
VSYS = os.environ.get('R1_VSYS_KMS')
ZT = os.environ.get('R1_Z')
if ZT or VSYS:
    z = float(ZT) if ZT else float(VSYS) / CK
    for fr in REST:
        fo = fr / (1.0 + z)
        inmask |= (fs >= fo * (1.0 - 500.0 / CK)) & (fs <= fo * (1.0 + 500.0 / CK))


def counts(T_):
    ev = {}
    e4 = [c for c in T.events(T_, 4.0) if not inmask[c]]
    e5 = [c for c in T.events(T_, 5.0) if not inmask[c]]
    ev['n_45'] = len(e4) - len(e5)
    for t in THR:
        ev['n_ge%g' % t] = len([c for c in T.events(T_, t) if not inmask[c]])
    ev['max'] = float(np.nanmax(np.where(inmask, -np.inf, T_)))
    return ev


k = 0
groups = {}
spans = [('pc', 1), ('src', len(I_SRC)), ('ctrl', len(I_PROBE)), ('ring', len(I_RING)), ('cen', len(I_CEN))]
spans += [('clus%d' % q, NX) for q in range(NCL)]
per_pos = {}
for g, n in spans:
    rows = [counts(prof[i]) for i in range(k, k + n)]
    k += n
    groups[g] = dict(n_pos=n, **{key: int(sum(r[key] for r in rows)) for key in rows[0] if key != 'max'},
                     max=float(max(r['max'] for r in rows)))
    per_pos[g] = [[r['n_45']] + [r['n_ge%g' % t] for t in THR] for r in rows]
# the events at the phase centre itself (for the record)
ev_pc = [dict(chan=int(c), T=float(prof[0][c]), nu_GHz=float(SR.freqs[c]) / 1e9, drift_Hz_s=float(bdr[0][c]))
         for c in T.events(prof[0], 5.0) if not inmask[c]]
out = dict(eb=EB, ms=win.ms, pb_arcsec=win.pb, syn_arcsec=win.syn, pc_offset_arcsec=win.off_star,
           n_chan=int(SR.nch), n_chan_unmasked=int((~inmask).sum()), n_int=int(SR.nint), n_drift=int(len(SR.drifts)),
           chanw_Hz=float(win.chanw), freq_lo_GHz=float(fs.min()), freq_hi_GHz=float(fs.max()),
           cont_pc_mJy=cont_mJy, sign=T.SIGN, z_mask=(float(ZT) if ZT else (float(VSYS) / CK if VSYS else None)), groups=groups, events_pc=ev_pc, per_pos=per_pos,
           thresholds=THR, seconds=round(time.time() - T0, 1))
json.dump(out, open(OUT, 'w'))
log('done', json.dumps({g: (v['n_pos'], v['n_45'], v['n_ge5']) for g, v in groups.items()}))
