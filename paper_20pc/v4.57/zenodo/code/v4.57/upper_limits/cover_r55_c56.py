#!/usr/bin/env python3
r"""r53-L COVER (copy of r52 cover_r52.py, unchanged machinery; rules_r52 L52-1..5, rules_r53 L53-1): union fine-channel coverage per system with q(nu) = MAX over windows (no double counting).
  source <work>/SETI/r43build/env.sh; TMPDIR=$PWD/tmpL python3 -B code/L/cover_r52.py
"""
import csv, json, math, os, sys, statistics as st
import numpy as np
from scipy.stats import norm

R52 = '<work>/SETI/review_r57'
OUT = os.path.join(R52, 'results', 'L', 'base')
sys.path.insert(0, os.path.join(R52, 'code', 'L', 'r48copy'))
import run_head  # noqa: E402

g = run_head.load()
G = g['G']; F = g['F']; rows = g['rows']
MAINSYS, BYS, ul, unit, best_window = g['MAINSYS'], g['BYS'], g['ul'], g['G']['unit'], g['best_window']
FOLD, L5K, q_primary = g['FOLD'], g['L5K'], g['q_primary']
NEWMEAS, NEW45, K45, c46_trans, ARGS = g['NEWMEAS'], g['NEW45'], g['K45'], g['c46_trans'], g['ARGS']
MASK, CHN, BIN = G['MASK'], G['CH'], G['BIN']
assert abs(BIN - 0.001) < 1e-12
CHAIN = '<work>/SETI/r51build/i51/chain'
S14 = os.path.join(CHAIN, 'r44inputs/R44/results/L/s14')
FAIL = []


def ck(label, ok, detail=''):
    print('  [%s] %s %s' % ('ok' if ok else 'FAIL', label, detail))
    if not ok:
        FAIL.append(label)


L5EB = {r['eb']: float(r['factor']) for r in rows('<work>/SETI/review_r48/results/L/l5k_L.csv')}
SW = {}
for r in rows(os.path.join(CHAIN, 'ALMA_Technosignatures_40pc', 'catalogues', 'spectral_windows.csv')):
    SW[(r['eb'], round(min(F(r['nu_lo_GHz']), F(r['nu_hi_GHz'])), 2))] = r


def is_fine(w):
    sw = SW.get((w['eb'], round(min(F(w['nu_lo_GHz']), F(w['nu_hi_GHz'])), 2)))
    return (sw['search_class'] == 'A') if sw else (abs(F(w['chan_width_Hz'])) <= 2.0e6)


def masked(cen):
    mk = np.zeros(cen.size, bool)
    for a, b in MASK:
        mk |= (cen >= a) & (cen <= b)
    return mk


def main_bins(w):
    """record grid1 (occ_r43) but returning global 1 MHz bin ids with the per-bin ploc"""
    nu, mk, pl = (np.array(x) for x in CHN[w['key']])
    o = np.argsort(nu); nu, mk, pl = nu[o], mk[o], pl[o]
    cw = abs(F(w['chan_width_Hz'])) / 1e9
    lo, hi = nu[0], nu[-1]
    cen = lo + (np.arange(int(math.ceil((hi - lo) / BIN))) + 0.5) * BIN
    j = np.clip(np.searchsorted(nu, cen), 1, nu.size - 1)
    j = np.where(np.abs(nu[j - 1] - cen) < np.abs(nu[j] - cen), j - 1, j)
    keep = (np.abs(nu[j] - cen) <= 0.5 * cw + 1e-12) & ~mk[j] & np.isfinite(pl[j]) & ~masked(cen)
    return np.floor(cen[keep] / BIN).astype(np.int64), pl[j][keep]


def q_main_bins(w, E):
    ids, pl = main_bins(w)
    fac = L5EB.get(w['eb'], 1.0)
    x = (E / fac) / (unit(w, 'nom') * pl)
    q = F(w['A_l']) * norm.cdf((np.log(np.maximum(x, 1e-300)) - F(w['mu_l'])) / F(w['s_l']))
    return ids, q


def q_window_mean(w, E):
    """record q_window (window mean over its unmasked bins), nominal coherence"""
    return float(np.mean(q_main_bins(w, E)[1])) if main_bins(w)[0].size else 0.0


# ---------------------------------------------------------------- other-observation windows (s14 'limit'), r48 fold coherence rule
FWL = rows(os.path.join(S14, 'further_window_limits.csv'))
FWE = {r['eb']: r for r in FWL}
FUR = []
for r in FWL:
    if r['status'] != 'limit' or r['system'] not in MAINSYS:
        continue
    ulf, eb, src = F(r['ul_W']), r['eb'], r['eta_coh_source']
    if eb in NEWMEAS or eb in NEW45:
        x = NEW45.get(eb) or NEWMEAS[eb]
        Cn = min(x['C'] ** ((F(r['nu_lo']) / x['nu']) ** 2), 1.0)
        if ARGS.coh46 and 'self' not in str(x['method']).lower():
            Cn = c46_trans(Cn)[0]
        ulf = ulf * F(FWE[eb]['eta_coh']) / Cn
    elif ARGS.r45 and src.startswith('calibrator estimate'):
        ulf = ulf / K45
    FUR.append(dict(system=r['system'], eb=eb, nu_lo=min(F(r['nu_lo']), F(r['nu_hi'])), nu_hi=max(F(r['nu_lo']), F(r['nu_hi'])),
                    ul=ulf * L5EB.get(eb, 1.0), mf=F(r['masked_fraction']), set=r['set'], chan=abs(F(r['chan_width_Hz']))))
# fold check: the winning further window reproduces FOLD ratio x main limit
for s, v in FOLD.items():
    cands = [f for f in FUR if f['system'] == s and f['eb'] == v['eb']]
    ub = ul(best_window(s, 'nom'), 'nom')
    ck('fold window %s reproduces the Table 6 ratio' % s, any(abs(f['ul'] / L5EB.get(f['eb'], 1.0) / ub - v['ratio']) < 1e-6 for f in cands),
       [round(f['ul'] / ub, 6) for f in cands] + [round(v['ratio'], 6)])


def fur_bins(f):
    cen = f['nu_lo'] + (np.arange(int(math.ceil((f['nu_hi'] - f['nu_lo']) / BIN))) + 0.5) * BIN
    k = ~masked(cen)
    return np.floor(cen[k] / BIN).astype(np.int64), 1 - k.mean()


# ---------------------------------------------------------------- per system union at E
B6 = (211.0, 275.0)
BANDS = [(84, 116), (125, 163), (163, 211), (211, 275), (275, 373), (385, 500), (602, 720), (787, 950)]
WALL = sum(b - a for a, b in BANDS)


def system_union(s, E, use_fur=True):
    best = {}
    fine_main = [w for w in BYS[s] if is_fine(w)]
    for w in fine_main:
        ids, q = q_main_bins(w, E)
        for i, x in zip(ids.tolist(), q.tolist()):
            if x > best.get(i, -1.0):
                best[i] = x
    bw = best_window(s, 'nom'); ubm = ul(bw, 'nom')
    for f in [f for f in FUR if f['system'] == s and use_fur]:
        qf = q_window_mean(bw, E * ubm * L5EB.get(bw['eb'], 1.0) / f['ul'])
        ids, _ = fur_bins(f)
        for i in ids.tolist():
            if qf > best.get(i, -1.0):
                best[i] = qf
    return best, len(fine_main), sum(f['system'] == s for f in FUR)


SL = {r['system']: r for r in rows('<work>/SETI/review_r50/results/P/slices_P.csv')}
E0 = 1e15
SYSROWS, REC = [], {}
mf_chk = []
for f in FUR:
    if np.isfinite(f['mf']):
        mf_chk.append(abs(fur_bins(f)[1] - f['mf']))
for s in MAINSYS:
    best, nmain, nfur = system_union(s, E0)
    ids = np.array(sorted(best), np.int64); q = np.array([best[i] for i in ids])
    nu = (ids + 0.5) * BIN
    in6 = (nu >= B6[0]) & (nu <= B6[1])
    inall = np.zeros(nu.size, bool)
    for a, b in BANDS:
        inall |= (nu >= a) & (nu <= b)
    single = q_primary(s, E0) * float(SL[s]['slice_GHz'])
    SYSROWS.append(dict(system=s, n_fine_main_windows=nmain, n_other_obs_windows=nfur, width_union_GHz=round(ids.size * BIN, 3),
                        width_union_B6_GHz=round(in6.sum() * BIN, 3), intq_union_GHz=round(q.sum() * BIN, 4),
                        intq_union_B6_GHz=round(q[in6].sum() * BIN, 4), intq_outside_bands_GHz=round(q[~inall].sum() * BIN, 4),
                        slice_GHz=float(SL[s]['slice_GHz']), q_single=round(q_primary(s, E0), 4), intq_single_GHz=round(single, 4),
                        single_band=int(SL[s]['band']), ul_W='%.3e' % float(SL[s]['ul_W'])))
# validation gate L52-3 (single-window reproduction of v4.51)
lam6_single = sum(r['intq_single_GHz'] for r in SYSROWS if r['single_band'] == 6) / 64.0
P6_single = float(np.prod([1 - r['intq_single_GHz'] / 64.0 for r in SYSROWS if r['single_band'] == 6]))
ck('L52-3 single-window Band-6 expectation reproduces 0.362', abs(lam6_single - 0.362) < 0.005, '%.4f' % lam6_single)
ck('L52-3 single-window chance of none reproduces 0.693', abs(P6_single - 0.693) < 0.005, '%.4f' % P6_single)
ck('union >= single window for every system (up to the further-window bin grid)',
   all(r['intq_union_GHz'] >= r['intq_single_GHz'] - 0.01 for r in SYSROWS),
   [(r['system'], r['intq_union_GHz'], r['intq_single_GHz']) for r in SYSROWS if r['intq_union_GHz'] < r['intq_single_GHz'] - 0.01])
ck('other-observation masked fraction (topocentric grid) vs record, median |diff| < 0.05', float(np.median(mf_chk)) < 0.05, '%.3f (n %d, max %.3f)' % (float(np.median(mf_chk)), len(mf_chk), max(mf_chk)))

if os.environ.get('GATE_ONLY'):
    print('GATE ONLY; failed:', FAIL or 'none'); sys.exit(0)
I6 = [r['intq_union_B6_GHz'] for r in SYSROWS]
IA = [r['intq_union_GHz'] - r['intq_outside_bands_GHz'] for r in SYSROWS]
lam6 = sum(I6) / 64.0
P6 = float(np.prod([1 - x / 64.0 for x in I6]))
lamA = sum(IA) / WALL
PA = float(np.prod([1 - x / WALL for x in IA]))
SUMI = sum(r['intq_union_GHz'] for r in SYSROWS)
SUMI_single = sum(r['intq_single_GHz'] for r in SYSROWS)
n95 = -math.log(0.05) / SUMI
n95_single = -math.log(0.05) / SUMI_single
qbar = [r['intq_union_GHz'] / r['width_union_GHz'] for r in SYSROWS if r['width_union_GHz'] > 0]
f95u = g['f95'](qbar)
REC = dict(E=E0, n_systems=len(SYSROWS), n_other_obs_windows_used=len(FUR),
           n_fine_main_windows=sum(r['n_fine_main_windows'] for r in SYSROWS),
           median_width_union_GHz=st.median(r['width_union_GHz'] for r in SYSROWS),
           median_slice_GHz=st.median(r['slice_GHz'] for r in SYSROWS),
           total_width_union_GHz=sum(r['width_union_GHz'] for r in SYSROWS), total_slice_GHz=sum(r['slice_GHz'] for r in SYSROWS),
           n_sys_B6_union=sum(r['width_union_B6_GHz'] > 0 for r in SYSROWS), n_sys_B6_single=sum(r['single_band'] == 6 for r in SYSROWS),
           lam6_single=lam6_single, P6_single=P6_single, lam6_union=lam6, P6_union=P6, lam6_union_poisson_P=math.exp(-lam6),
           lamAll_union=lamA, PAll_union=PA, all_bands_GHz=WALL, bands=BANDS,
           sum_intq_union_GHz=SUMI, sum_intq_single_GHz=SUMI_single, n95_per_GHz_union=n95, n95_per_GHz_single=n95_single,
           n95_B6_per_system_union=n95 * 64, f95_union=f95u, f95_single=g['f95']([q_primary(s, E0) for s in MAINSYS]),
           checks_failed=FAIL)
# same at 1e16 W (L.md only)
I6b, Ib = [], []
for s in MAINSYS:
    best, _, _ = system_union(s, 1e16)
    ids = np.array(sorted(best), np.int64); q = np.array([best[i] for i in ids]); nu = (ids + 0.5) * BIN
    I6b.append(q[(nu >= B6[0]) & (nu <= B6[1])].sum() * BIN); Ib.append(q.sum() * BIN)
I6c = []
for s in MAINSYS:
    best, _, _ = system_union(s, E0, use_fur=False)
    ids = np.array(sorted(best), np.int64); q = np.array([best[i] for i in ids]); nu = (ids + 0.5) * BIN
    I6c.append(q[(nu >= B6[0]) & (nu <= B6[1])].sum() * BIN)
REC['lam6_union_main_only'] = sum(I6c) / 64.0
REC['lam6_union_1e16'] = sum(I6b) / 64.0
REC['P6_union_1e16'] = float(np.prod([1 - x / 64.0 for x in I6b]))
REC['n95_per_GHz_union_1e16'] = -math.log(0.05) / sum(Ib)
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'cover_systems_raw_L54.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(SYSROWS[0])); w.writeheader(); w.writerows(SYSROWS)
json.dump(REC, open(os.path.join(OUT, 'cover_L54.json'), 'w'), indent=1, default=float)
print(json.dumps({k: v for k, v in REC.items() if k != 'bands'}, indent=1, default=float))
print('CHECKS FAILED:', FAIL or 'none')
