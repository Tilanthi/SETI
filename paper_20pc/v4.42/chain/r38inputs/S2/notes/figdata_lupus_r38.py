#!/usr/bin/env python3
r"""figdata_lupus_r38.py -- HOST-SIDE extraction for Fig. N9 (r38-S2): the Lupus star's unattributed crossings.

Read-only on the products.  For each crossing listed in the plan (block, sky frequency, published T*), it re-runs the
survey's own estimator -- the inverse-variance de-drifted stack of r8_window.py (the same `Prep.at` path as
figdata_events_r11.py) -- at the crossing's fitted drift (the search product's best_drift at the crossing channel)
over +-HALF channels, at the star and at every retained control position.  A gate requires the reconstructed
statistic at the crossing channel to reproduce the published one (best_src) to 1e-6 relative and the ledger's T* to
5e-4, before anything is written.

Writes OUTDIR/figdata_lupus_r38.npz (T_star_<k>, T_ctrl_<k>, freqs_<k> for k = 0..n-1) and figdata_lupus_r38.json.
Usage: figdata_lupus_r38.py <plan.json> <outdir>
"""
import glob
import json
import math
import os
import sys

for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[_v] = '4'
import numpy as np

SETI = '/data/work/astra-pa/SETI'
sys.path.insert(0, os.path.join(SETI, 'r8'))
from r8_window import Window, spectral_baseline, MEDWIN      # noqa: E402

PLANP, OUTDIR = sys.argv[1], sys.argv[2]
HALF = 220


class Prep:
    def __init__(self, stem):
        self.w = w = Window(stem)
        I = np.nan_to_num(np.asarray(w.I, dtype=np.float32))
        self.I = I - spectral_baseline(I, MEDWIN)
        iv = 1.0 / np.asarray(w.sigma, dtype=np.float64) ** 2
        iv[~np.isfinite(iv)] = 0.0
        self.iv = iv
        self.dt = w.times - w.times[0]
        self.sign = 1.0 if w.freqs[-1] >= w.freqs[0] else -1.0

    def shifts(self, drift):
        return np.rint(self.sign * drift * self.dt / self.w.chanw).astype(np.int64)

    def band(self, ch, drift, half):
        sh = self.shifts(drift)
        nt, nr, nch = self.I.shape
        T = np.full((nr, 2 * half + 1), np.nan)
        for c in range(ch - half, ch + half + 1):
            if not 0 <= c < nch:
                continue
            num = np.zeros(nr)
            den = 0.0
            for t in range(nt):
                j = c + int(sh[t])
                if 0 <= j < nch:
                    num += self.I[t, :, j] * self.iv[t, j]
                    den += self.iv[t, j]
            if den > 0:
                T[:, c - ch + half] = num / den * math.sqrt(den)
        return T


def main():
    P = json.load(open(PLANP))
    os.makedirs(OUTDIR, exist_ok=True)
    out, meta = {}, []
    for k, c in enumerate(P['crossings']):
        sfx = c['eb'].split('_')[-1]
        # the products of record: the re-flagged extraction (reflag_r27, copied by r37-A1) where it exists, else the
        # original targets/ products -- the gate below decides, by reproducing the ledger's T*
        stems = []
        for root in (os.path.join(SETI, 'r37/a1/data/data/paper_build/reflag_r27/targets_D'),
                     os.path.join(SETI, 'targets')):
            stems = sorted(glob.glob(os.path.join(root, '*_EB_%s' % sfx, 'products', '%s_spw*_search.npz' % c['eb'])))
            if stems:
                break
        hit = []
        for s in stems:
            st = s[:-len('_search.npz')]
            f = np.load(s, allow_pickle=True)['freqs']
            if min(f[0], f[-1]) - 1e3 <= c['f_topo_GHz'] * 1e9 <= max(f[0], f[-1]) + 1e3:
                hit.append(st)
        assert len(hit) == 1, (c, hit)
        p = Prep(hit[0])
        ch = int(np.argmin(np.abs(p.w.freqs - c['f_topo_GHz'] * 1e9)))
        s = np.load(hit[0] + '_search.npz', allow_pickle=True)
        drift = float(s['best_drift'][0, ch])
        T = p.band(ch, drift, HALF)
        tpub = float(p.w.best_src_pub[0, ch])
        rel = abs(T[0, HALF] - tpub) / abs(tpub)
        print('%d %s %.6f GHz ch %d drift %+.1f  T recon %.6f pub %.6f ledger %.4f rel %.1e'
              % (k, c['eb'], c['f_topo_GHz'], ch, drift, T[0, HALF], tpub, c['tstar'], rel), flush=True)
        assert rel < 1e-6 and abs(tpub - c['tstar']) < 5e-4, (rel, tpub, c['tstar'])
        lo, hi = ch - HALF, ch + HALF + 1
        fr = np.full(2 * HALF + 1, np.nan)
        ok = np.arange(lo, hi)
        m = (ok >= 0) & (ok < len(p.w.freqs))
        fr[m] = p.w.freqs[ok[m]]
        out['T_star_%d' % k] = T[0].astype(np.float32)
        out['T_ctrl_%d' % k] = T[1:].astype(np.float32)
        out['freqs_%d' % k] = fr
        meta.append(dict(k=k, eb=c['eb'], stem=os.path.relpath(hit[0], SETI), f_topo_GHz=c['f_topo_GHz'], chan=ch,
                         drift_Hz_s=drift, chanw_Hz=float(p.w.chanw), T_recon=float(T[0, HALF]), T_pub=tpub,
                         tstar_ledger=c['tstar'], n_ctrl_retained=int(T.shape[0] - 1),
                         n_ctrl=int(p.w.res['n_control']), half=HALF, ctrl_max_max=float(np.max(p.w.ctrl_max_pub))))
        del p
    np.savez_compressed(os.path.join(OUTDIR, 'figdata_lupus_r38.npz'), **out)
    json.dump(dict(generator='figdata_lupus_r38.py', estimator='r8_window.py inverse-variance de-drifted stack '
                   '(figdata_events_r11.Prep path)', crossings=meta),
              open(os.path.join(OUTDIR, 'figdata_lupus_r38.json'), 'w'), indent=1)
    print('wrote', OUTDIR)


main()
