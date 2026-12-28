#!/usr/bin/env python3
"""v4.57 N N46-11 (rules_r46 AMENDMENT N46c): matched drift comparison of the seven T >= 5.5 peaks with the noise-only maxima of the
same windows (LOBO max_lobo per off-star position = the maximum of noise-only survey k in that window).
    python3 drift_match_n46.py <kin_r46.pkl> <lobo dir> <out json>"""
import glob, json, os, pickle, sys
import numpy as np
K = pickle.load(open(sys.argv[1], 'rb'))
LD, OUTJ = sys.argv[2], sys.argv[3]
DTH = 1400.0
peaks = []
for c in K['cands']:
    if c['T'] >= 5.5:
        peaks.append(c)
lob = {}
for f in glob.glob(os.path.join(LD, '*.lobo.json')):
    o = json.load(open(f))
    eb = os.path.basename(f).split('_spw')[0]
    lo, hi = sorted([o['f_first_GHz'], o['f_last_GHz']])
    lob.setdefault(eb, []).append((lo, hi, f, o))
rows = []
for c in sorted(peaks, key=lambda c: -c['T']):
    cand = [x for x in lob.get(c['eb'], []) if x[0] - 0.01 <= c['f_topo'] <= x[1] + 0.01]
    r = dict(star=c['star'], eb=c['eb'], T=c['T'], f=c['f_topo'], drift=c['drift'], has_lobo=bool(cand))
    if cand:
        lo, hi, f, o = cand[0]
        M = np.array(o['max_lobo'][1:], float)          # (512, 3): T, channel, drift
        dm = float(o['drift_max'])
        thr = 5.5 if (M[:, 0] >= 5.5).sum() >= 20 else 5.0
        sel = M[:, 0] >= thr
        fw = float((np.abs(M[sel, 2]) >= DTH).mean()) if sel.any() else float('nan')
        dr = np.arange(-dm, dm + o['drift_step'], o['drift_step'])
        r.update(file=os.path.basename(f), drift_max=dm, thr=thr, n_sel=int(sel.sum()), f_w=fw,
                 f_all=float((np.abs(M[:, 2]) >= DTH).mean()), f_grid=float((np.abs(dr) >= DTH).mean()),
                 peak_frac_of_max=abs(c['drift']) / dm,
                 maxima_frac_q=[float(x) for x in np.percentile(np.abs(M[:, 2]) / dm, [10, 25, 50, 75, 90])],
                 maxima_at_edge=float((np.abs(M[:, 2]) >= dm - 1.01 * o['drift_step']).mean()),
                 peak_rank=float((np.abs(M[sel, 2]) >= abs(c['drift'])).mean()) if sel.any() else float('nan'))
    rows.append(r)
fws = [r['f_w'] for r in rows if r['has_lobo']]
P_all = float(np.prod(fws))
# Poisson-binomial
pmf = np.array([1.0])
for p in fws:
    pmf = np.convolve(pmf, [1 - p, p])
k_obs = sum(1 for r in rows if r['has_lobo'] and abs(r['drift']) >= DTH)
P_ge = float(pmf[k_obs:].sum())
out = dict(rows=rows, n_with=len(fws), P_all=P_all, k_obs=k_obs, P_ge=P_ge, pmf=pmf.tolist(),
           missing=[r['star'] for r in rows if not r['has_lobo']])
json.dump(out, open(OUTJ, 'w'), indent=1)
for r in rows:
    print(r['star'][:12], r['eb'], round(r['T'], 2), r['drift'], r.get('thr'), r.get('n_sel'), 'f_w %.2f f_all %.2f f_grid %.2f peak/max %.2f edge %.2f rank %.2f q %s'
          % (r.get('f_w', np.nan), r.get('f_all', np.nan), r.get('f_grid', np.nan), r.get('peak_frac_of_max', np.nan),
             r.get('maxima_at_edge', np.nan), r.get('peak_rank', np.nan), [round(x, 2) for x in r.get('maxima_frac_q', [])]))
print('matched P(all %d high) = %.3g; P(>= %d) = %.3g; missing %s' % (len(fws), P_all, k_obs, P_ge, out['missing']))
