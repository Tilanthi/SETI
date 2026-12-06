#!/usr/bin/env python3
r"""r37-I/A24 (round 3740 input; DECISIONS D4, ChatGPT R1-5 / Glenn A6): the cross-star coincidence test traced to
its input, reproduced, and re-run on the candidates with an explicit pair rule.  r37-A4's coincidence_A4.py installed
in the chain (inputs from this tree; population of the candidate test from vis_r37.json).

(1) REPRODUCTION.  v4.36's "569 against 550 expected (p = 0.1)" is freqocc_v405.py, subset 'all_windows', greedy
    statistic, over the peaks of ALL 3,027 searched windows (any peak value).  This EXECUTES freqocc_v405.py's own
    source up to its RNG and consumes the same random.Random(SEED) stream in the same order for that first subset, so
    the null mean and p are reproduced bit for bit (C1).  DECISIONS D4 DROPS that sentence from the paper (it tested
    all window peaks with an order-dependent group count, not the candidates); the reproduction stays as a check.
    On the same peaks and draws it counts the plain statistic: UNORDERED pairs of windows toward DIFFERENT stars whose
    peaks lie within 5 MHz -- the cross-star excess the paper mentions in one sentence (D4).
(2) THE CANDIDATES.  The 30 unattributed quality-passing crossings (vis_r37.json: 28 main sample + 2 later archival),
    unordered cross-star pairs within 5 MHz of sky frequency; null: each crossing redrawn uniformly on its own
    window's channel grid; 2e5 draws.  Also the 28 main-sample crossings alone.
Writes coinc_r37.json (read by yd_r37.py and zdeposit.py: statistics/coincidence_window_peaks.csv and
statistics/coincidence_candidates.csv).  No macros of its own.

Assertions: C1 greedy reproduction = freqocc_v405.json (569, null mean, p); C2 the order-independent count equals
freqocc_v405.json's own 'coincident' statistic (\RfiOccCoObs); C3 everything reproduces the frozen r37-A4 record
r37inputs/A4/coincidence_A4.json; C4 the pair count over the candidates is <= the eligible cross-star pairs, and the
eligible pairs = C(30,2) less the same-star pairs.
"""
import csv, json, math, os, random, sys, itertools
import numpy as np
CHAIN = os.path.dirname(os.path.abspath(__file__))
FAIL = []


def ck(label, ok, detail=''):
    print('  %-70s %s  %s' % (label[:70], 'PASS' if ok else 'FAIL', detail))
    if not ok:
        FAIL.append(label.split()[0])


src = open(os.path.join(CHAIN, 'freqocc_v405.py')).read()
cut = src.index('rng = random.Random(SEED)')
ns = {'__file__': os.path.join(CHAIN, 'freqocc_v405.py'), '__name__': 'freqocc_partial'}
sys.path.insert(0, CHAIN); _cwd = os.getcwd(); os.chdir(CHAIN)
_so = sys.stdout
sys.stdout = open(os.devnull, 'w')
try:
    exec(compile(src[:cut], 'freqocc_partial', 'exec'), ns)
finally:
    sys.stdout = _so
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
ck('C1 greedy statistic reproduces freqocc_v405.json bit for bit',
   rep['observed'] == pub['observed'] and round(rep['null_mean'], 1) == pub['null_mean']
   and rep['p_ge_obs'] == pub['p_ge_obs'], '%d / %.1f / %.5f' % (rep['observed'], rep['null_mean'], rep['p_ge_obs']))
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
LEDGER = [dict(target_dir=r['dir'], star_key=r['star'], flo_GHz=r['lo'], fhi_GHz=r['hi'], nchan=r['n'],
               chanw_Hz=r['chanw'], peak_f_GHz=r['f'], peak_snr=r['snr'], search_class=r['cls'],
               greedy_group=gid[i][0], group_size=gid[i][2], group_spans_two_or_more_stars=int(gid[i][1]),
               within_50kms_of_bright_line=int(r['masked'])) for i, r in enumerate(rows)]
# ---------------------------------------------------------------- (2) the candidates
U = json.load(open(os.path.join(CHAIN, 'vis_r37.json')))['unattributed']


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
C28 = cand_test([u for u in U if u['set'] == 'main sample'], 'unattributed, main sample (28)', seed=37005)
CAND = []
for a, u in enumerate(U):
    n = sum(1 for b, v in enumerate(U) if b != a and v['star_key'] != u['star_key']
            and abs(v['f_topo_GHz'] - u['f_topo_GHz']) * 1e3 < TOL)
    CAND.append(dict(star=u['star'], star_key=u['star_key'], eb=u['eb'], data_set=u['set'], f_topo_GHz=u['f_topo_GHz'],
                     flo_GHz=u['flo_GHz'], fhi_GHz=u['fhi_GHz'], chanw_Hz=u['chanw_Hz'], tstar=u['tstar'],
                     window_source=u['window_source'], n_cross_star_partners_within_5MHz=n))
res = dict(reproduction_greedy=rep, published=pub, population=pop, pairs_all_windows=pairs_all,
           coincident_windows_all=cw_all, candidates_30=C30, candidates_28=C28)
co_pub = json.load(open(os.path.join(CHAIN, 'freqocc_v405.json')))['subsets']['all_windows']['coincident']
ck('C2 order-independent count = freqocc_v405 coincident statistic', cw_all['observed'] == co_pub['observed'],
   '%d vs %d' % (cw_all['observed'], co_pub['observed']))
FR = json.load(open(os.path.join(CHAIN, 'r37inputs', 'A4', 'coincidence_A4.json')))
c3 = all(abs(res[k][q] - FR[k][q]) < 1e-12 for k, qs in (
    ('reproduction_greedy', ('observed', 'null_mean', 'p_ge_obs')), ('pairs_all_windows', ('observed', 'null_mean', 'p_ge_obs')),
    ('candidates_30', ('observed', 'null_mean', 'p_ge_obs', 'n_cross_star_pairs', 'n_cross_star_pairs_windows_overlap')),
    ('candidates_28', ('observed', 'null_mean', 'p_ge_obs'))) for q in qs) and all(
    res['population'][q] == FR['population'][q] for q in ('n_windows', 'n_stars', 'n_class_B', 'n_peak_ge_5', 'median_peak_snr'))
ck('C3 reproduces the frozen r37-A4 record (population, pairs, candidates)', c3)
ck('C4 candidate pairs: observed <= eligible = C(n,2) - same-star pairs',
   C30['observed'] <= C30['n_cross_star_pairs'] <= C30['n_unordered_pairs'] and C30['n_cross_star_pairs'] == len(U) * (len(U) - 1) // 2 - sum(
       c * (c - 1) // 2 for c in __import__('collections').Counter(u['star_key'] for u in U).values()),
   '%d <= %d <= %d' % (C30['observed'], C30['n_cross_star_pairs'], C30['n_unordered_pairs']))
if FAIL:
    raise SystemExit('coinc_r37: FAIL %s' % FAIL)
res.update(ledger=LEDGER, candidates=CAND,
           _doc='r37-I/A24 coinc_r37.py: coincidence test reproduction (dropped from print, D4), all-window pair count, '
                'candidate test; ledger + candidates deposited by zdeposit.py')
json.dump(res, open(os.path.join(CHAIN, 'coinc_r37.json'), 'w'), indent=1)
print('coinc_r37: greedy %d/%.1f p %.3f (not printed); pairs %d/%.0f; candidates %d vs %.2f -> coinc_r37.json'
      % (rep['observed'], rep['null_mean'], rep['p_ge_obs'], pairs_all['observed'], pairs_all['null_mean'],
         C30['observed'], C30['null_mean']))
