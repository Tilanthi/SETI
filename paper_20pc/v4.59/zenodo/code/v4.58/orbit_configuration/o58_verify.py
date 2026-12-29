#!/usr/bin/env python3
"""r58-O O58-2 / O58-3 (compare) / O58-4: independent verification of the SAVED repeat-test orbits (record files, read only).
usage: o58_verify.py OUT.json   (run on hyd from <data>/SETI)
Independent of the record generator except for the stored inputs (M, D, step, fd0, vtp, t_first, dur, N) and v_sys from the plan."""
import glob
import json
import math
import sys

import numpy as np

G, MSUN, CMS, CK, AU, RSUN = 6.674e-11, 1.989e30, 299792458.0, 299792.458, 1.495978707e11, 6.957e8
RSTAR = {'Vega': 2.9, '61 Vir': 1.0, 'HD 23484': 0.9, 'HD 14055': 2.6, 'HD 172555': 1.6, 'HD 10647': 1.2, 'HD 161868': 2.4}
SRC = {s: ('r53/V/trans', 'r53/V/out', 'r58/o/regen/main') for s in
       ['61 Vir', 'HD 23484', 'HD 14055', 'HD 172555', 'HD 10647', 'HD 161868']}
SRC['Vega'] = ('r56/v/vega/trans', 'r56/v/vega/out', 'r58/o/regen/vega')
PLANS = ['r46/v/p2/plan_r46_main.json', 'r46/v/p2/plan_r46_near.json', 'r56/v/vega/plan_vega.json']


def vsys_of(eb, f):
    for p in PLANS:
        for x in json.load(open(p))['plan']:
            if x['eb'] == eb and abs(float(x['f_star_GHz']) - f / 1e9) < 2e-3:
                return float(x['v_sys'])
    raise KeyError(eb)


def ks_uniform(x):
    x = np.sort(np.asarray(x, float))
    n = x.size
    d = max(np.max(np.arange(1, n + 1) / n - x), np.max(x - np.arange(n) / n))
    # asymptotic Kolmogorov p
    lam = (math.sqrt(n) + 0.12 + 0.11 / math.sqrt(n)) * d
    p = 2 * sum((-1) ** (k - 1) * math.exp(-2 * k * k * lam * lam) for k in range(1, 101))
    return float(d), float(min(max(p, 0.0), 1.0))


def cdf_fn(ref):   # record o52_sum.py rule (copied)
    x = np.sort(np.asarray(ref, float))
    n = x.size
    Fx = (np.arange(1, n + 1) - 0.5) / n
    top = 1.0 - 1.0 / (2 * (n + 1))
    xs = np.concatenate([x, [x[-1] + 0.5]])
    Fs = np.concatenate([np.minimum(Fx, top), [1.0]])
    Fs[-2] = top
    return lambda t: 0.0 if t < xs[0] else float(np.interp(t, xs, Fs))


res = {}
for star, (td, od, rd) in SRC.items():
    tag = star.replace(' ', '')
    TR = json.load(open('%s/trans_o_%s.json' % (td, tag)))
    S = TR['cases']['o']
    M0, D, step, fd0, vtp = TR['M_msun'], TR['drift_obs'], TR['drift_step'], TR['fd0_Hz'], TR['vtp_kms2']
    vs = vsys_of(TR['disc_eb'], TR['f0_Hz'])
    # vt0 at t0 is not stored; recover it from the anchor: fd0 = fd_first + D (t0 - t_first), fd_first = f0 (1 - (vs - vt0)/c)
    fd_first = fd0 - D * TR['t0_minus_tfirst_s']
    vt0 = vs - CK * (1.0 - fd_first / TR['f0_Hz'])
    fac0 = 1.0 - (vs - vt0) / CK
    a_min = CMS * max(abs(D) - 0.5 * step, 1.0) / fd0
    fails = {k: 0 for k in 'radius kepler slope rstar fd0'.split()}
    slope_off, rr, ra, Ms = [], [], [], []
    for s in S:
        GM = G * s['M'] * MSUN
        rmin = (GM * (0.5 * 86400.0) ** 2 / (4 * math.pi ** 2)) ** (1 / 3)
        rmax = 1.2 * math.sqrt(GM / a_min)
        if not (rmin * (1 - 1e-9) <= s['r'] <= rmax * (1 + 1e-9)) or abs(rmin / s['rmin'] - 1) > 1e-6 or abs(rmax / s['rmax'] - 1) > 1e-6:
            fails['radius'] += 1
        v = math.sqrt(GM / s['r'])
        sini = math.sqrt(1 - s['cosi'] ** 2)
        if (abs(v / s['v_orb'] - 1) > 1e-6 or abs((v / s['r']) / s['omega'] - 1) > 1e-6 or abs(v * sini / s['v'] - 1) > 1e-6
                or abs(2 * math.pi / s['omega'] / 86400 / s['P_days'] - 1) > 1e-6):
            fails['kepler'] += 1
        K, om, ph = s['v'], s['omega'], s['phi0']
        vlos0 = K * math.sin(ph)
        nur = fd0 / ((1 - vlos0 / CMS) * fac0)
        if abs(nur / s['f_rest'] - 1) > 1e-9:
            fails['fd0'] += 1
        sl = nur * (-(K * om * math.cos(ph)) / CMS * fac0 + (1 - vlos0 / CMS) * vtp / CK)
        slope_off.append((sl - D) / (0.5 * step))
        if abs(sl - D) > 0.5 * step * (1 + 1e-9):
            fails['slope'] += 1
        if s['rmin'] <= RSTAR[star] * RSUN:
            fails['rstar'] += 1
        rr.append(s['r'] / AU)
        ra.append(s['rmin'] / AU), ra.append(s['rmax'] / AU)
        Ms.append(s['M'])
    tc_ok = abs(TR['t_c'] - (TR['t_first'] + 0.5 * TR['dur_s'])) <= 1.0
    kc = ks_uniform([s['cosi'] for s in S])
    kp = ks_uniform([s['phi0'] / (2 * math.pi) for s in S])
    out = dict(star=star, N=len(S), N_ok=len(S) == 400, M_cat=M0, M_drawn_med=float(np.median(Ms)),
               M_drawn_range=[float(min(Ms)), float(max(Ms))], v_sys=vs, t0_mid_ok=bool(tc_ok), seed=TR['seed'],
               step=step, D=D, tol_frac=0.5 * step / abs(D), fd0_GHz=fd0 / 1e9,
               a_min_ms2=a_min, r_accepted_au=[float(min(rr)), float(np.median(rr)), float(max(rr))],
               prior_rmin_au_range=[float(min(ra[0::2])), float(max(ra[0::2]))],
               prior_rmax_au_range=[float(min(ra[1::2])), float(max(ra[1::2]))],
               prior_rmin_at_Mcat_au=((G * M0 * MSUN * 43200.0 ** 2 / (4 * math.pi ** 2)) ** (1 / 3)) / AU,
               prior_rmax_at_Mcat_au=1.2 * math.sqrt(G * M0 * MSUN / a_min) / AU,
               P_days_q=TR['P_days_q'], slope_off_halfsteps_max=float(np.max(np.abs(slope_off))),
               curv_dev_max_ch=float(max(s['curv_dev_ch'] for s in S)), fails=fails,
               ks_cosi_accepted=kc, ks_phase_accepted=kp, frac_receding=TR['frac_receding'],
               n_drawn=TR['n_drawn'], frac_kept=TR['frac_kept'], interval_halfwidth_MHz=TR['interval_halfwidth_MHz'])
    out['PASS_O58_2'] = bool(out['N_ok'] and tc_ok and all(v == 0 for v in fails.values())
                             and out['curv_dev_max_ch'] < 1.0)
    # O58-3 compare regenerated
    rf = '%s/trans_o_%s.json' % (rd, tag)
    try:
        RG = json.load(open(rf))['cases']['o']
        md = 0.0
        for a, b in zip(S, RG):
            for k in ('M', 'cosi', 'r', 'phi0', 'f_rest'):
                md = max(md, abs(a[k] - b[k]) / max(abs(a[k]), 1e-30))
        out['regen'] = dict(n=len(RG), max_rel_diff=md, identical=bool(len(RG) == len(S) and md <= 1e-9))
    except FileNotFoundError:
        out['regen'] = dict(status='not available')
    # prior batch KS (first batch of the record RNG sequence, order as in o52_trans.py l.84-91)
    rng = np.random.default_rng(TR['seed'] + sum(map(ord, star)))
    B = 200000
    _ = rng.standard_normal(B)
    ci = rng.uniform(0.0, 1.0, B)
    ph = rng.uniform(0.0, 2 * math.pi, B)
    u = rng.uniform(0.0, 1.0, B)   # ln r = ln rmin + u (ln rmax - ln rmin): u is the normalised log radius
    out['prior_ks'] = dict(cosi=ks_uniform(ci[:20000]), phase=ks_uniform(ph[:20000] / (2 * math.pi)), lnr=ks_uniform(u[:20000]))
    # O58-4 denominator + recount
    fs = sorted(glob.glob('%s/%s_*_o.json' % (od, tag)))
    Dd = [json.load(open(f)) for f in fs]
    ok = [d for d in Dd if d['status'] == 'ok']
    Fs = [cdf_fn(d['refA'] if d['refA'] is not None else d['refB']) for d in ok]
    lo, hi = 3.0, 12.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        p = math.prod(F(mid) for F in Fs)
        lo, hi = (mid, hi) if p < 0.95 else (lo, mid)
    Tfw = hi
    hit = np.zeros(len(S), bool)
    srch_any = np.zeros(len(S), bool)
    n_pairs = n_unsearch = 0
    for d in ok:
        for t in d['tones']:
            n_pairs += 1
            if not t['searchable']:
                n_unsearch += 1
            else:
                srch_any[t['k']] = True
            if t['at_tone'] and t['T_interval_max'] is not None and t['T_interval_max'] >= Tfw:
                hit[t['k']] = True
    out['denominator'] = dict(n_obs=len(Dd), n_obs_ok=len(ok), status_other=[d['status'] for d in Dd if d['status'] != 'ok'],
                              pairs=n_pairs, pairs_unsearchable=n_unsearch,
                              orbits_unsearchable_everywhere=int((~srch_any).sum()), denominator=len(S),
                              T_fw=Tfw, found_again=int(hit.sum()))
    res[star] = out
    print(star, 'PASS2', out['PASS_O58_2'], 'regen', out['regen'], 'found', int(hit.sum()), 'Tfw %.3f' % Tfw,
          'unsearch pairs %d/%d everywhere %d' % (n_unsearch, n_pairs, int((~srch_any).sum())), flush=True)
json.dump(res, open(sys.argv[1], 'w'), indent=1)
