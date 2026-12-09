#!/usr/bin/env python3
"""r37-A2: P90(continuous) / P90(on-grid) from a2_dynsim outputs.

Estimator = completeness.py's: pooled fraction reaching the trigger per rung of
the ladder, ninety-per-cent point = first crossing of 0.9, linearly interpolated.
Bootstrap: windows resampled with replacement (random.Random(1800)), 4000.
Usage: a2_dynfit.py <rundir> <out.json> [<out_trials.csv>]
"""
import csv, json, glob, os, random, sys
import numpy as np

AMPS = [0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0, 6.0, 8.0]
SNR = 5.0


def cross(amps, fr, want=0.9):
    prev = None
    for a, f in zip(amps, fr):
        if f is None:
            continue
        if f >= want:
            if prev is None:
                return a
            pa, pf = prev
            return pa + (want - pf) * (a - pa) / (f - pf) if f > pf else a
        prev = (a, f)
    return None


def curve(W, wins, key, mfilter=None):
    out = []
    for a in AMPS:
        k = n = 0
        for w in wins:
            for t in W[w]['by'][a]:
                if mfilter and not mfilter(t['m']):
                    continue
                n += 1
                k += t[key] >= SNR
        out.append(k / n if n else None)
    return out


def main():
    rundir, outp = sys.argv[1], sys.argv[2]
    W = {}
    for f in sorted(glob.glob(os.path.join(rundir, '*.json'))):
        d = json.load(open(f))
        by = {a: [] for a in AMPS}
        nulls = []
        for t in d['trials']:
            if t['f'] == 0:
                nulls.append(t)
            else:
                by[t['f']].append(t)
        W[d['tag']] = dict(N=d['N'], by=by, nulls=nulls, chk=d['chk'], span=d['span'], step=d['step'])
    wins = sorted(W)
    keys = [f'{arm}_{mod}_{c}' for arm in ('grid', 'cont') for mod in ('k399', 'own') for c in ('T0', 'T1')]
    res = dict(n_windows=len(wins), n_trials_per_arm=sum(len(W[w]['by'][a]) for w in wins for a in AMPS),
               chk_all_match=all(W[w]['chk']['n_drift'] == W[w]['chk']['n_drift_json'] and
                                 W[w]['chk']['n_int'] == W[w]['chk']['n_int_json'] for w in wins))
    P = {}
    for k in keys:
        c = curve(W, wins, k)
        P[k] = cross(AMPS, c)
        res['curve_' + k] = c
        res['p90_' + k] = P[k]
    comp = {}
    for mod in ('k399', 'own'):
        for c in ('T0', 'T1'):
            comp[f'{mod}_{c}'] = P[f'cont_{mod}_{c}'] / P[f'grid_{mod}_{c}']
    res['ratio_cont_over_grid'] = comp
    res['ratio_own_over_k399'] = {a + '_' + c: P[f'{a}_own_{c}'] / P[f'{a}_k399_{c}'] for a in ('grid', 'cont') for c in ('T0', 'T1')}
    # per averaging mode
    for N in sorted({W[w]['N'] for w in wins}):
        ws = [w for w in wins if W[w]['N'] == N]
        r = {}
        for mod in ('k399', 'own'):
            for c in ('T0', 'T1'):
                g, q = cross(AMPS, curve(W, ws, f'grid_{mod}_{c}')), cross(AMPS, curve(W, ws, f'cont_{mod}_{c}'))
                r[f'{mod}_{c}'] = dict(grid=g, cont=q, ratio=(q / g) if g and q else None)
        res[f'byN_{N}'] = dict(n_windows=len(ws), **r)
    # per window (k399 T0)
    pw = {}
    for w in wins:
        g = cross(AMPS, curve(W, [w], 'grid_k399_T0')); q = cross(AMPS, curve(W, [w], 'cont_k399_T0'))
        g1 = cross(AMPS, curve(W, [w], 'grid_k399_T1')); q1 = cross(AMPS, curve(W, [w], 'cont_k399_T1'))
        pw[w] = dict(N=W[w]['N'], grid=g, cont=q, ratio=(q / g) if g and q else None,
                     grid_T1=g1, cont_T1=q1, ratio_T1=(q1 / g1) if g1 and q1 else None, span=W[w]['span'],
                     n_drift=W[w]['chk']['n_drift'])
    res['per_window_k399'] = pw
    rr = [v['ratio'] for v in pw.values() if v['ratio']]
    res['per_window_ratio_quantiles'] = dict(zip(['min', 'p16', 'p50', 'p84', 'max'],
                                                 np.percentile(rr, [0, 16, 50, 84, 100]).tolist()))
    # bootstrap by window
    rng = random.Random(1800)
    B = {k: [] for k in comp}
    Bown = []
    Bg = []
    for _ in range(4000):
        s = [wins[rng.randrange(len(wins))] for _ in wins]
        for k in comp:
            mod, c = k.split('_')
            g = cross(AMPS, curve(W, s, f'grid_{mod}_{c}')); q = cross(AMPS, curve(W, s, f'cont_{mod}_{c}'))
            if g and q:
                B[k].append(q / g)
                if k == 'k399_T0':
                    Bg.append(g)
    for k, v in B.items():
        v = np.array(v)
        res['boot_ratio_' + k] = dict(n=len(v), p2_5=float(np.percentile(v, 2.5)), p16=float(np.percentile(v, 16)),
                                     p50=float(np.percentile(v, 50)), p84=float(np.percentile(v, 84)),
                                     p97_5=float(np.percentile(v, 97.5)), sd=float(v.std()))
    res['boot_p90_grid_k399_T0'] = dict(p16=float(np.percentile(Bg, 16)), p84=float(np.percentile(Bg, 84)))
    # null (noise only) false-success rate of each rule in the matched cell set
    nn = [t for w in wins for t in W[w]['nulls']]
    res['null'] = dict(n=len(nn), T0_rate=float(np.mean([t['grid_k399_T0'] >= SNR for t in nn])),
                       T1_rate=float(np.mean([t['grid_k399_T1'] >= SNR for t in nn])))
    # where the campaign rule's best cell sits relative to the injected track, at P90-ish rungs
    for arm in ('grid', 'cont'):
        dk = [t[f'{arm}_k399_dk'] for w in wins for a in (3.0, 3.5) for t in W[w]['by'][a] if t[f'{arm}_k399_T0'] >= SNR]
        dc = [t[f'{arm}_k399_dc'] for w in wins for a in (3.0, 3.5) for t in W[w]['by'][a] if t[f'{arm}_k399_T0'] >= SNR]
        res[f'bestcell_{arm}'] = dict(frac_dk_le1=float(np.mean(np.abs(dk) <= 1)), frac_dc_le1=float(np.mean(np.abs(dc) <= 1)),
                                      n=len(dk))
    # recovery vs grid offset m (cont arm, k399, T0) at rungs 2.5-3.5
    ed = np.linspace(0, 0.5, 6)
    res['cont_recovery_by_m'] = {str(a): [float(np.mean([t['cont_k399_T0'] >= SNR for w in wins for t in W[w]['by'][a]
                                                        if lo <= t['m'] < hi + 1e-9])) for lo, hi in zip(ed[:-1], ed[1:])]
                                  for a in (2.0, 2.5, 3.0, 3.5)}
    json.dump(res, open(outp, 'w'), indent=1)
    if len(sys.argv) > 3:
        with open(sys.argv[3], 'w', newline='') as fh:
            wr = csv.writer(fh)
            cols = ['f', 'p', 'c0', 'u', 'dc', 'dg', 'm', 'k'] + [k for k in keys]
            wr.writerow(['window_tag', 'N'] + cols)
            for w in wins:
                for a in AMPS:
                    for t in W[w]['by'][a]:
                        wr.writerow([w, W[w]['N']] + [t.get(c) for c in cols])
    for k in ('n_windows', 'n_trials_per_arm', 'chk_all_match', 'ratio_cont_over_grid', 'ratio_own_over_k399', 'null',
              'per_window_ratio_quantiles', 'bestcell_grid', 'bestcell_cont', 'boot_p90_grid_k399_T0'):
        print(k, res[k])
    for k in P:
        print('p90', k, P[k])
    for k in comp:
        print('boot', k, res['boot_ratio_' + k])
    for N in (1, 2):
        if f'byN_{N}' in res:
            print('N', N, res[f'byN_{N}'])
    print('cont_recovery_by_m', res['cont_recovery_by_m'])


if __name__ == '__main__':
    main()
