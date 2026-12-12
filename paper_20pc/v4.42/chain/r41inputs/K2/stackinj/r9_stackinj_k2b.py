#!/usr/bin/env python3
"""R9: injection calibration of the stellar-frame multi-epoch STACKED limit.

Why this exists.  The published stacked limit (Proxima 4.50e12 W) is a NOMINAL
5 sigma threshold on a stacked spectrum.  Every other sensitivity in the paper
is a measured 90 per cent completeness point of an injection campaign.  A
nominal threshold and a completeness are not the same quantity and may not be
compared, so the stacked limit is re-expressed here on the completeness
convention: artificial carriers are injected into the retained per-integration
spectra of EVERY epoch of a group, at one stellar-frame frequency, zero
inter-epoch drift, and recovered through the UNMODIFIED stacking path
(stack2.stack_group) under its own PRE-REGISTERED criterion (criterion.py).

What is and is not charged for.  The injection enters at the retained
`*_srcspec.npz` per-integration spectrum, which is where the stack itself
starts.  It therefore charges for: the channel response of an unresolved
carrier at a random sub-channel position (the validated hann_lag_window_v401
response, the same injector the single-epoch campaign used), baseline removal,
the stellar-frame registration of every epoch, the inverse-variance
combination, the Z >= 6 threshold, the epoch-dominance and jackknife clauses,
and the eight control positions.  It does NOT charge for calibration or
imaging losses upstream of the stored spectrum; the number is therefore a
LOWER BOUND on the total loss and is reported as such.

Discipline.  Production code is imported and not modified.  Nothing here
writes any path the stack reads: all output goes to this directory under
`r9stackinj_*`.  np.load is replaced ONLY inside the `stack` module namespace,
by a proxy that serves cached real arrays with the carrier added.

Run:  python3 r9_stackinj.py --mode base      # reproduce the published record
      python3 r9_stackinj.py --mode ladder --group 0 --trials 60
"""
import argparse
import json
import math
import os
import sys
import time

import numpy as np

# r41-K2b: the SAME program, pointed at the stack behind the printed Proxima limit: the census blocks only (25, all
#   read at the star), on the products the census search read (r29-inject-recomb pxfinal: merge29_r61/run_b's stack2.py
#   verbatim, groups_census.json + windows_final.json), and the validated response from the chain's copy of
#   inject_vis_v401.py (resp/KHALF identical to the as-run copy; only the visibility phase sign differs, unused here).
R8 = os.environ.get('K2B_STACK', '/data/paper_build/r29_inject/recomb/out/pxfinal')
BIN = os.environ.get('K2B_BIN', '/data/paper_build/r41/sbx_K2b/chain/r39inputs/I/pipeline_r39/injection')
HERE = os.environ.get('K2B_OUT', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, R8)
sys.path.insert(0, BIN)

import criterion as CR            # noqa: E402  pre-registered thresholds
import pbterm as PB               # noqa: E402
import stack as ST                # noqa: E402  epoch_spectra lives here
import stack2 as ST2              # noqa: E402  the production stacking path
from frame import C_KMS           # noqa: E402
from inject_vis_v401 import resp as RESP, KHALF   # noqa: E402  validated response

GROUPS = os.path.join(R8, os.environ.get('K2B_GROUPS', 'groups_census.json'))
WINDOWS = os.path.join(R8, os.environ.get('K2B_WINDOWS', 'windows_final.json'))
BADW = os.path.join(R8, 'badweight.json')

# the response must be the single-epoch campaign's, and it must be the one
# whose centre value the campaign recorded (0.5), or the two completeness
# numbers are not on one convention
assert abs(float(RESP(0.0)) - 0.5) < 1e-3, RESP(0.0)
assert abs(float(RESP(2.0))) < 1e-9, RESP(2.0)


# --------------------------------------------------------------------------
# the carrier, and a numpy proxy that serves it
# --------------------------------------------------------------------------
class _Shim(object):
    """Stands in for an NpzFile, with I_star carrying an injected carrier."""

    def __init__(self, arrays, files):
        self._a = arrays
        self.files = files

    def __getitem__(self, k):
        return self._a[k]

    def __contains__(self, k):
        return k in self._a

    def close(self):
        pass


class _NpProxy(object):
    def __init__(self, mod, loader):
        self._m = mod
        self.load = loader

    def __getattr__(self, k):
        return getattr(self._m, k)


CACHE = {}


def _real(path):
    if path not in CACHE:
        d = np.load(path, allow_pickle=True)
        CACHE[path] = ({k: d[k] for k in d.files}, list(d.files))
    return CACHE[path]


STATE = {'nu_star': None, 'amp_jy': 0.0, 'dv': {}, 'log': []}


def _loader(path, allow_pickle=False):
    arrays, files = _real(path)
    if not STATE['nu_star'] or STATE['amp_jy'] == 0.0:
        return _Shim(arrays, files)
    a = dict(arrays)
    f = np.asarray(a['freqs'], float)
    dv = STATE['dv'][path]
    nu_topo = STATE['nu_star'] * (1.0 - dv / C_KMS)
    cw = abs(float(np.median(np.diff(np.sort(f)))))
    x = (f - nu_topo) / cw
    g = np.zeros_like(f)
    near = np.abs(x) <= KHALF
    if near.any():
        g[near] = np.asarray(RESP(x[near]), float)
    # apparent flux: epoch_spectra divides every row by the primary-beam
    # response at the star, so inject the APPARENT amplitude A_true * A_pb
    pb = PB.geometry(_Shim(arrays, files))
    amp_app = STATE['amp_jy'] * float(pb['A'])
    I = np.array(a['I_star'], float)
    I = I + (amp_app * g)[None, :]
    a['I_star'] = I
    STATE['log'].append((os.path.basename(path), float(g.max()),
                         float(np.abs(x).min())))
    return _Shim(a, files)


ST.np = _NpProxy(np, _loader)


# --------------------------------------------------------------------------
def load_groups():
    W = {w['path']: w for w in json.load(open(WINDOWS))}
    STATE['dv'] = {p: w['dv'] for p, w in W.items()}
    G = [g for g in json.load(open(GROUPS))
         if g['n_block'] >= CR.MIN_BLOCKS and g['common_chan'] >= CR.MIN_COMMON_CHAN]
    seen, uniq = set(), []
    for g in G:
        k = (g['skey'], round(g['chanw']), round(g['sf_common_lo'] / 1e6, 1),
             round(g['sf_common_hi'] / 1e6, 1))
        if k not in seen:
            seen.add(k)
            uniq.append(g)
    ST2.EXCLUDE = set(json.load(open(BADW)))
    return uniq, W


def run(g, W):
    return ST2.stack_group(g, W, 'nearest')


def select(uniq, star):
    return [g for g in uniq if g['star'].startswith(star)
            or g['skey'].startswith(star)]


# --------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--mode', default='base')
    ap.add_argument('--star', default='Proxima')
    ap.add_argument('--gi', type=int, default=-1,
                    help='index into the star\'s groups; -1 = the deepest')
    ap.add_argument('--trials', type=int, default=60)
    ap.add_argument('--seed', type=int, default=20261004)
    ap.add_argument('--ladder', default='0.5,0.75,1.0,1.25,1.5,2.0,2.5,3.0,4.0,6.0')
    ap.add_argument('--out', default='')
    a = ap.parse_args()
    uniq, W = load_groups()
    gs = select(uniq, a.star)
    if not gs:
        raise SystemExit('no groups for %s' % a.star)

    if a.mode == 'base':
        out = []
        for g in gs:
            STATE['nu_star'], STATE['amp_jy'] = None, 0.0
            r = run(g, W)
            if r is None:
                continue
            out.append(r)
            print('%-14s %-3s cw=%.4g N=%2d smin=%.4f mJy eirp=%.4g Z*=%.3f '
                  'nch=%d/%d clause=%d'
                  % (r['star'], r['band'], r['chanw'], r['N'],
                     r['smin_stack_mjy'], r['eirp_stack_W'], r['z_star'],
                     r['nchan_full_cov'], r['nchan_common'], r['nchan_clause']),
                  flush=True)
        p = min(out, key=lambda x: x['eirp_stack_W'])
        print('DEEPEST: %s %s smin=%.4f mJy eirp=%.4g W d=%.4f pc'
              % (p['star'], p['band'], p['smin_stack_mjy'], p['eirp_stack_W'],
                 p['d_pc']))
        json.dump(out, open(os.path.join(
            HERE, 'r9stackinj_base_%s.json' % a.star.replace(' ', '')), 'w'),
            indent=1)
        return

    # ---- the ladder --------------------------------------------------------
    STATE['nu_star'], STATE['amp_jy'] = None, 0.0
    if a.gi >= 0:
        g = gs[a.gi]
        b = run(g, W)
    else:
        pairs = [(x, run(x, W)) for x in gs]
        pairs = [(x, r) for x, r in pairs if r is not None]
        g, b = min(pairs, key=lambda p: p[1]['eirp_stack_W'])
    smin_jy = b['smin_stack_mjy'] / 1e3
    lo, hi = b['sf_lo'], b['sf_hi']
    cw = abs(b['chanw'])
    guard = 8.0 * cw
    rng = np.random.default_rng(a.seed)
    rungs = [float(x) for x in a.ladder.split(',')]
    name = '%s_%s_%.0f' % (b['star'].replace(' ', ''), b['band'], cw / 1e3)
    outp = a.out or os.path.join(HERE, 'r9stackinj_ladder_%s.jsonl' % name)
    assert not os.path.abspath(outp).startswith(R8 + '/'), outp
    meta = dict(kind='meta', star=b['star'], band=b['band'], chanw=cw,
                N=b['N'], n_eff=b['n_eff'], d_pc=b['d_pc'],
                smin_nominal_mjy=b['smin_stack_mjy'],
                eirp_nominal_W=b['eirp_stack_W'],
                sigma_meas_mjy=b['sigma_stack_meas_mjy'],
                z_star_base=b['z_star'], z_ctrl_max_base=b['z_ctrl_max'],
                nchan_common=b['nchan_common'],
                nchan_full_cov=b['nchan_full_cov'],
                nchan_clause=b['nchan_clause'],
                kms_per_chan=cw / (0.5 * (lo + hi)) * C_KMS,
                ladder=rungs, trials=a.trials, seed=a.seed,
                z_min=CR.Z_STACK_MIN, dom_max=CR.EPOCH_DOM_MAX,
                jk_min=CR.JACKKNIFE_MIN, resp0=float(RESP(0.0)))
    with open(outp, 'w') as fh:
        fh.write(json.dumps(meta) + '\n')
        fh.flush()
        print(json.dumps(meta), flush=True)
        for amp in [0.0] + rungs:
            nrec = nz = 0
            t0 = time.time()
            for t in range(a.trials):
                nu = float(rng.uniform(lo + guard, hi - guard))
                STATE['nu_star'] = nu
                STATE['amp_jy'] = amp * smin_jy
                STATE['log'] = []
                r = run(g, W)
                if r is None:
                    continue
                # +-1 channel: with nearest-channel registration a carrier at
                # a random sub-channel position straddles two grid channels
                # (0.4244 of its amplitude in each), so the reported peak may
                # be either of them.  Measured max offset 0.91 channels over
                # 660 trials; the injection campaign's own tolerance is 4.
                at_inj = abs(r['z_chan_sf_hz'] - nu) <= 1.0 * cw
                rec = bool(r['pass_z'] and r['pass_ctrl'] and r['pass_clause']
                           and at_inj)
                nrec += int(rec)
                nz += int(r['pass_z'])
                fh.write(json.dumps(dict(
                    kind='trial', amp=amp, t=t, nu_star=nu,
                    z_star=r['z_star'], z_chan=r['z_chan_sf_hz'],
                    at_inj=bool(at_inj), pass_z=r['pass_z'],
                    pass_ctrl=r['pass_ctrl'], pass_clause=r['pass_clause'],
                    rec=rec, z_ctrl_max=r['z_ctrl_max'],
                    dom=r['dom_at_peak'], zjk=r['zjk_at_peak'],
                    smin=r['smin_stack_mjy'], nep=len(STATE['log']),
                    gmax=max([x[1] for x in STATE['log']] or [0.0]))) + '\n')
                fh.flush()
            print('amp %5.2f x nominal: recovered %3d/%3d  (pass_z %3d)  %.0fs'
                  % (amp, nrec, a.trials, nz, time.time() - t0), flush=True)
    print('wrote %s' % outp, flush=True)


if __name__ == '__main__':
    main()
