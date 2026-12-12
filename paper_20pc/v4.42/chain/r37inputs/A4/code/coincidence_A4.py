#!/usr/bin/env python3
"""r37-A4 Part 3 (ChatGPT R1-5, Glenn A6): the cross-star coincidence test traced to its input ledger,
reproduced, and re-run on the candidates with an explicit pair rule.

(1) REPRODUCTION.  The v4.36 sentence "Coincidences between different stars within 5 MHz number 569 against 550
    expected (p = 0.1)" is freqocc_v405.py, subset 'all_windows', greedy statistic.  This script executes
    freqocc_v405.py's own source up to its RNG (inputs, keys, functions -- nothing re-typed) and then consumes the
    SAME random.Random(20260926) stream in the same order for that first subset (per draw: one grid draw per window,
    then one continuous draw per window), so the null mean and p are reproduced bit for bit.
    It also counts, on the same observed peaks and the same null draws, the plain pair statistic: UNORDERED pairs of
    windows toward DIFFERENT stars whose peaks lie within 5 MHz in sky frequency.
(2) THE CANDIDATES.  The 30 unattributed quality-passing crossings (28 census + 2 archival tail; dump_unattr.py),
    unordered cross-star pairs within 5 MHz of topocentric (sky) frequency; null: each crossing's frequency redrawn
    uniformly on its OWN window's channel grid (preserves each event's window coverage, its star, and which pairs
    can overlap at all).  Also the 28 census crossings alone.
Writes results/A4/coincidence_A4.json, coincidence_ledger.csv (the 3,027-window input with group membership) and
coincidence_candidates.csv (the 30 crossings and their eligible cross-star pairs).
"""
import csv, json, math, os, random, sys, itertools
import numpy as np
CHAIN = '/workspace/SETI/paper_20pc/v4.36/chain'
OUT = '/workspace/SETI/referee_r37/results/A4'
src = open(os.path.join(CHAIN, 'freqocc_v405.py')).read()
cut = src.index('rng = random.Random(SEED)')
ns = {'__file__': os.path.join(CHAIN, 'freqocc_v405.py'), '__name__': 'freqocc_partial'}
sys.path.insert(0, CHAIN); _cwd = os.getcwd(); os.chdir(CHAIN)
exec(compile(src[:cut], 'freqocc_partial', 'exec'), ns)
os.chdir(_cwd)
rows, TOL, NDRAW, SEED = ns['rows'], ns['TOL_MHZ'], ns['NDRAW'], ns['SEED']
greedy, coinc = ns['greedy_clusters'], ns['coincident_windows']


def xpairs(pairs, tol_mhz=TOL):
    """unordered pairs with different keys and |df| < tol (same strict '<' as the module)."""
    p = sorted(pairs); n = len(p); k = 0
    for i in range(n):
        j = i + 1
        while j < n and (p[j][0] - p[i][0]) * 1e3 < tol_mhz:
            k += p[j][1] != p[i][1]
            j += 1
    return k


key = 'star'
obs_pts = [(r['f'], r[key]) for r in rows]
obs_g, obs_c, obs_p = greedy(obs_pts), coinc(obs_pts), xpairs(obs_pts)
rng = random.Random(SEED)
ng, npair, ncw = [], [], []
for _ in range(NDRAW):
    pg = [(r['f0'] + rng.randrange(r['n']) * r['dw'], r[key]) for r in rows]
    ng.append(greedy(pg)); npair.append(xpairs(pg)); ncw.append(coinc(pg))
    _pc = [(rng.uniform(r['lo'], r['hi']), r[key]) for r in rows]   # consumed to keep the stream identical
pub = json.load(open(os.path.join(CHAIN, 'freqocc_v405.json')))['subsets']['all_windows']['greedy']
rep = dict(observed=obs_g, null_mean=float(np.mean(ng)), null_sd=float(np.std(ng)),
           p_ge_obs=sum(v >= obs_g for v in ng) / NDRAW)
assert rep['observed'] == pub['observed'] == 569 and round(rep['null_mean'], 1) == pub['null_mean'] \
    and rep['p_ge_obs'] == pub['p_ge_obs'], (rep, pub)
stars = sorted({r['star'] for r in rows})
n_pairs_xstar = len(rows) * (len(rows) - 1) // 2 - sum(
    c * (c - 1) // 2 for c in __import__('collections').Counter(r['star'] for r in rows).values())
cls = __import__('collections').Counter(r['cls'] for r in rows)
pop = dict(n_windows=len(rows), n_stars=len(stars), n_class_A_fine=cls['A'], n_class_B=cls['B'],
           n_peak_ge_5=sum(r['snr'] >= 5 for r in rows), n_peak_gt_5=sum(r['snr'] > 5 for r in rows),
           median_peak_snr=float(np.median([r['snr'] for r in rows])),
           n_eligible_cross_star_pairs=n_pairs_xstar,
           input='occupancy_windows.csv (md5 6bfb854eac137ed9f9ee13757b9602cb): one row per searched window of the '
                 'host extract (3,027 *_result.json), its peak = the largest per-channel statistic at the star, '
                 'whatever its value',
           statistic='greedy: sort peaks by sky frequency; walk forward, absorbing every later peak within 5 MHz of '
                     'the GROUP HEAD; count groups holding >= 2 distinct stars (a count of groups, not of pairs)',
           null='each window\'s peak redrawn uniformly on that window\'s own channel grid (keeps every window, its star '
                'and its tuning; randomises only the position in the window); 4000 draws, seed 20260926')
pairs_all = dict(observed=obs_p, null_mean=float(np.mean(npair)), null_sd=float(np.std(npair)),
                 p_ge_obs=sum(v >= obs_p for v in npair) / NDRAW)
cw_all = dict(observed=obs_c, null_mean=float(np.mean(ncw)), p_ge_obs=sum(v >= obs_c for v in ncw) / NDRAW)
# windows of the ledger: group membership in the observed greedy walk
srt = sorted(range(len(rows)), key=lambda i: (rows[i]['f'], rows[i]['star']))
gid, used, g = {}, set(), 0
for a, i in enumerate(srt):
    if i in used: continue
    grp = [i]; used.add(i); b = a + 1
    while b < len(srt) and (rows[srt[b]]['f'] - rows[i]['f']) * 1e3 < TOL:
        grp.append(srt[b]); used.add(srt[b]); b += 1
    multi = len({rows[k]['star'] for k in grp}) >= 2
    for k in grp: gid[k] = (g, multi, len(grp))
    g += 1
with open(os.path.join(OUT, 'coincidence_ledger.csv'), 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['target_dir', 'star_key', 'flo_GHz', 'fhi_GHz', 'nchan', 'chanw_Hz', 'peak_f_GHz', 'peak_snr',
                'class', 'greedy_group', 'group_size', 'group_spans_two_or_more_stars', 'within_50kms_of_bright_line'])
    for i, r in enumerate(rows):
        w.writerow([r['dir'], r['star'], r['lo'], r['hi'], r['n'], r['chanw'], r['f'], r['snr'], r['cls'],
                    gid[i][0], gid[i][2], int(gid[i][1]), int(r['masked'])])
# ---------------------------------------------------------------- (2) the candidates
U = json.load(open(os.path.join(OUT, 'unattributed_30.json')))


def cand_test(U, label, ndraw=200000, seed=37004):
    f = np.array([u['f_topo_GHz'] for u in U]); k = [u['star_key'] for u in U]
    lo = np.array([min(u['flo_GHz'], u['fhi_GHz']) for u in U]); hi = np.array([max(u['flo_GHz'], u['fhi_GHz']) for u in U])
    cw = np.array([u['chanw_Hz'] for u in U]) / 1e9
    nch = np.floor((hi - lo) / cw + 1e-6).astype(int) + 1
    I, J = np.triu_indices(len(U), 1)
    xs = np.array([k[a] != k[b] for a, b in zip(I, J)])
    I, J = I[xs], J[xs]
    # pairs that CAN coincide at all: windows overlapping within the tolerance
    can = (np.minimum(hi[I], hi[J]) - np.maximum(lo[I], lo[J])) * 1e3 > -TOL
    obs = int(np.sum(np.abs(f[I] - f[J]) * 1e3 < TOL))
    obs_list = [(U[a]['star'], U[a]['eb'], round(f[a], 6), U[b]['star'], U[b]['eb'], round(f[b], 6),
                 round(abs(f[a] - f[b]) * 1e3, 3)) for a, b in zip(I, J) if abs(f[a] - f[b]) * 1e3 < TOL]
    rg = np.random.default_rng(seed); cnt = np.zeros(ndraw, int); B = 20000
    for s in range(0, ndraw, B):
        d = lo[None, :] + rg.integers(0, nch[None, :], size=(B, len(U))) * cw[None, :]
        cnt[s:s + B] = np.sum(np.abs(d[:, I] - d[:, J]) * 1e3 < TOL, axis=1)
    p = float(np.mean(cnt >= obs))
    return dict(label=label, n_events=len(U), n_stars=len(set(k)), n_unordered_pairs=len(U) * (len(U) - 1) // 2,
                n_cross_star_pairs=int(len(I)), n_cross_star_pairs_windows_overlap=int(can.sum()),
                observed=obs, observed_pairs=obs_list, null_mean=float(cnt.mean()), null_sd=float(cnt.std()),
                p_ge_obs=p, p_se=math.sqrt(p * (1 - p) / ndraw), ndraw=ndraw, seed=seed,
                rule='unordered pairs of crossings toward different stars with |f_sky,a - f_sky,b| < 5 MHz; null: each '
                     'crossing redrawn uniformly on its own window\'s channel grid')


C30 = cand_test(U, 'unattributed, census + archival tail (30)')
C28 = cand_test([u for u in U if u['set'] == 'census'], 'unattributed, census (28)', seed=37005)
with open(os.path.join(OUT, 'coincidence_candidates.csv'), 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['star', 'star_key', 'eb', 'set', 'f_topo_GHz', 'flo_GHz', 'fhi_GHz', 'chanw_Hz', 'tstar', 'window_source',
                'n_cross_star_partners_within_5MHz'])
    for a, u in enumerate(U):
        n = sum(1 for b, v in enumerate(U) if b != a and v['star_key'] != u['star_key']
                and abs(v['f_topo_GHz'] - u['f_topo_GHz']) * 1e3 < TOL)
        w.writerow([u['star'], u['star_key'], u['eb'], u['set'], u['f_topo_GHz'], u['flo_GHz'], u['fhi_GHz'],
                    u['chanw_Hz'], u['tstar'], u['window_source'], n])
res = dict(reproduction_greedy=rep, published=pub, population=pop, pairs_all_windows=pairs_all,
           coincident_windows_all=cw_all, candidates_30=C30, candidates_28=C28)
json.dump(res, open(os.path.join(OUT, 'coincidence_A4.json'), 'w'), indent=1)
print(json.dumps(dict(rep=rep, pop={k: v for k, v in pop.items() if not isinstance(v, str)}, pairs_all=pairs_all,
                      cw_all=cw_all, C30={k: v for k, v in C30.items() if k != 'rule'},
                      C28={k: v for k, v in C28.items() if k not in ('rule', 'observed_pairs')}), indent=1))
