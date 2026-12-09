#!/usr/bin/env python3
r"""r38-S3 (round 3830; referee A7 = G4): the cross-star coincidence test RECONCILED with Table 2.

WHAT WAS WRONG.  v4.37's "highest peak of every one of the 3027 windows toward 133 stars" (coinc_r37.py / f2a_r37.py)
is freqocc_v405.py's frozen extract occupancy_windows.csv: one row per stored *_result.json of the host, whatever data
set it belongs to.  It is NOT the population of Table 2 (2,671 star-window records), and three things in it are not
independent windows:
  * the same visibilities toward the same star stored twice -- under a second directory (<star>_B6 and
    <star>_B6_EB_<block>), a legacy file without spw id beside the spw file, or under the star's Gaia DR3 id
    (GaiaDR3_5853498713190525696 = Proxima Cen ...).  freqocc's key merges only four duplicate ids, so an alias
    counts as a DIFFERENT star and its identical peak forms a cross-star pair at 0 MHz;
  * one physical star under two keys in different blocks: its own repeated line/artefact counts as cross-star;
  * windows in no data set of Table 2 (the 32 eps Eri Band 6 later-archival windows the census withholds, blocks
    outside every set), while the 32 searched-last windows are missing.
This generator (1) reproduces the published 1366 pairs and splits them into those classes; (2) rebuilds the
population from the five Table 2 data sets themselves (tab_datasets_v437.py's own inputs), each star-window record
joined to its stored product (block, spw id, peak, star position: r38inputs/S3/products_s3.csv, frozen from every
*_result.json + *_srcspec.npz on the data host by r38inputs/S3/scan_products_s3.py); (3) identifies physical stars
(names merged where the stored star positions agree to < ALIAS_ARCSEC within a year) and windows shared by two stars;
(4) re-runs the test: a pair = two peaks toward DIFFERENT physical stars from DIFFERENT execution blocks within
5 MHz; null = every distinct window (block, spw) moved by one random cyclic channel shift, so records that share
visibilities move together; full, edge/centre-trimmed (f2a_r37's rule), fine, fine-trimmed, coarse-trimmed.

Checks: Z1 reproduces coinc_r37's 1366 and its null within MC error (old rule, old rows); Z2 the five sets recount to
Table 2's macros; Z3 every Table 2 record joins one product on its own grid; Z4 the 3,027 rows are fully classified
and the arithmetic 3027 = 2671 + dup + withheld + outside - missing closes; Z5 no counted pair is same-star or
same-block; Z6 trimmed populations obey f2a's rule.
Drives (each must FAIL and write nothing): 1 alias merge off (Z5); 2 one Table 2 record dropped (Z2); 3 shared windows
redrawn independently (Z7).
-> numbers/survey_numbers_round3830.tex, coinc_s3_r38.json, coinc_s3_r38_ledger.csv
"""
import collections, csv, glob, hashlib, json, math, os, re, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import census_rule  # noqa: E402
ROUND = 3830
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else None
SUF = '' if DRIVE is None else '_drive%d' % DRIVE
OUT = os.path.join(HERE, 'numbers/survey_numbers_round3830%s.tex' % SUF)
JOUT = os.path.join(HERE, 'coinc_s3_r38%s.json' % SUF)
LOUT = os.path.join(HERE, 'coinc_s3_r38_ledger%s.csv' % SUF)
PRODS = [os.path.join(HERE, 'r38inputs', 'S3', f) for f in ('products_hyd_s3.csv', 'products_climate_s3.csv')]
TOL = 5.0                       # MHz, the module's tolerance (strict <)
ALIAS_ARCSEC, ALIAS_YR = 1.0, 1.0
EDGE_FRAC, CEN_FRAC = 0.02, 0.02  # f2a_r37's cut
NDRAW, SEED = 10000, 3830
FINE_MAX_HZ = 1e6
FAIL = []


def ck(label, ok, detail=''):
    print('  %-78s %s  %s' % (label[:78], 'PASS' if ok else 'FAIL', detail))
    if not ok:
        FAIL.append(label.split()[0])


def _texval(name):
    main = [f for f in sorted(os.listdir(HERE)) if f.startswith('technosignatures_') and f.endswith('.tex')]
    order = []
    if len(main) == 1:
        order = [m + '.tex' for m in re.findall(r'\\input\{(?:numbers/)?(survey_numbers[A-Za-z0-9_]*)\}',
                                                 open(os.path.join(HERE, main[0]), errors='ignore').read())]
    have = {os.path.basename(p) for p in glob.glob(os.path.join(HERE, 'numbers/survey_numbers*.tex'))
            if '_drive' not in p and not p.endswith('_round%d.tex' % ROUND)}
    files = [f for f in order if f in have] + sorted(have - set(order))
    pat = re.compile(r'\\(?:new|renew|provide)command\{\\%s\}\{((?:[^{}]|\{[^{}]*\})*)\}' % re.escape(name))
    out = None
    for f in files:
        for mm in pat.finditer(open(os.path.join(HERE, 'numbers', f), errors='ignore').read()):
            if mm.group(1).strip():
                out = mm.group(1).strip()
    return out


def iv(name):
    v = _texval(name)
    assert v is not None, name
    return int(v.replace('\\,', '').replace(',', ''))


def mm(a, b):
    a, b = float(a), float(b)
    return min(a, b), max(a, b)


# ====================================================================== (1) the published population
_so, _cwd = sys.stdout, os.getcwd()
fsrc = open(os.path.join(HERE, 'freqocc_v405.py')).read()
ns = {'__file__': os.path.join(HERE, 'freqocc_v405.py'), '__name__': 'freqocc_s3'}
os.chdir(HERE); sys.stdout = open(os.devnull, 'w')
try:
    exec(compile(fsrc[:fsrc.index('rng = random.Random(SEED)')], 'freqocc_s3', 'exec'), ns)
finally:
    sys.stdout = _so; os.chdir(_cwd)
OROWS, base_key, star_key = ns['rows'], ns['base_key'], ns['star_key']
OCC = list(csv.DictReader(open(os.path.join(HERE, 'occupancy_windows.csv'))))
assert len(OROWS) == len(OCC)
for r, o in zip(OROWS, OCC):          # freqocc keeps every row in file order (asserted 3027); attach the block
    assert r['dir'] == o['target'] and abs(r['f'] - float(o['peakf'])) < 1e-9
    r['eb'] = o['eb']
CO37 = json.load(open(os.path.join(HERE, 'coinc_r37.json')))

# ---------------------------------------------------------------------- products and physical stars
P = [p for f in PRODS for p in csv.DictReader(open(f))]
PROD_MD5 = {os.path.basename(f): hashlib.md5(open(f, 'rb').read()).hexdigest() for f in PRODS}
for p in P:
    p['lo'], p['hi'] = mm(p['flo'], p['fhi'])
    p['bk'] = star_key(p['target'])
pos = collections.defaultdict(list)
for p in P:
    if p['has_srcspec'] == '1':
        pos[p['bk']].append((float(p['star_ra']), float(p['star_dec']), float(p['t_first_mjd'])))


def sep(a, b):
    dd = math.radians(b[1] - a[1]); dr = math.radians(b[0] - a[0]) * math.cos(math.radians(0.5 * (a[1] + b[1])))
    return math.degrees(math.hypot(dd, dr)) * 3600.0


parent = {}


def find(x):
    parent.setdefault(x, x)
    while parent[x] != x:
        parent[x] = parent[parent[x]]; x = parent[x]
    return x


def union(a, b):
    ra, rb = find(a), find(b)
    if ra != rb:
        lo_, hi_ = sorted((ra, rb), key=lambda k: (k.startswith('GaiaDR3'), k.lower(), k))
        parent[hi_] = lo_


ALIASES = []
keys = sorted(pos)
for i, a in enumerate(keys):
    find(a)
    for b in keys[i + 1:]:
        best = min(((sep(x, y), abs(x[2] - y[2]) / 365.25) for x in pos[a] for y in pos[b]
                    if abs(x[2] - y[2]) / 365.25 < ALIAS_YR), default=None)
        if best is not None and best[0] < ALIAS_ARCSEC:
            ALIASES.append(dict(a=a, b=b, sep_arcsec=round(best[0], 3), dt_yr=round(best[1], 3)))
            if DRIVE != 1:
                union(a, b)


def phys(bk):
    return find(bk)


# ====================================================================== (2) the Table 2 records
CAT = list(csv.DictReader(open(os.path.join(HERE, 'per_target_results_v3.99.csv'))))
HOLD = json.load(open(os.path.join(HERE, 'holdout_export_v381.json')))['rows']
OOS = json.load(open(os.path.join(HERE, 'outofsample_v381.json')))['rows']
EXTR = json.load(open(os.path.join(HERE, 'export_extension.json')))['rows']
EXTALL = [r for r in EXTR if r.get('star_snr') is not None]
WITHHELD = census_rule.withheld_extension(EXTALL)
EXT = [r for r in EXTALL if r not in WITHHELD]
TW = json.load(open(os.path.join(HERE, 'r28inputs', 'tail_windows_r28.json')))['rows']
if DRIVE == 2:
    HOLD = HOLD[1:]
REC = []
for r in CAT:
    REC.append(dict(set='main', eb=r['eb'], lo=mm(r['flo_GHz'], r['fhi_GHz'])[0], hi=mm(r['flo_GHz'], r['fhi_GHz'])[1],
                    star=r['star_name'], target=None, snr=float(r['star_snr'])))
for nm, L in (('reserved', HOLD), ('later', EXT), ('control', OOS)):
    for r in L:
        REC.append(dict(set=nm, eb=r['eb'], lo=mm(r['flo'], r['fhi'])[0], hi=mm(r['flo'], r['fhi'])[1],
                        star=r['star_name'], target=r['target'], snr=float(r['star_snr'])))
for r in TW:
    REC.append(dict(set='last', eb=r['eb'], lo=mm(r['freq_lo_GHz'], r['freq_hi_GHz'])[0],
                    hi=mm(r['freq_lo_GHz'], r['freq_hi_GHz'])[1], star=r['tail_collect_star'], target=r['target_dir'],
                    snr=float(r['star_peak_snr'])))
WREC = [dict(set='withheld', eb=r['eb'], lo=mm(r['flo'], r['fhi'])[0], hi=mm(r['flo'], r['fhi'])[1],
             star=r['star_name'], target=r['target'], snr=float(r['star_snr'])) for r in WITHHELD]
SETS = ('main', 'reserved', 'later', 'last', 'control')
T2 = dict(main=iv('NWinA') + iv('NWinB'), reserved=iv('HoNFine') + iv('TdsHoCoarse'), later=iv('ExtFine') + iv('ExtCoarse'),
          last=iv('LdgTailWinA') + iv('TdsTailCoarse'), control=iv('OosNFine') + iv('TdsOosCoarse'))
T2B = dict(main=iv('NEB'), reserved=iv('HoNBlock'), later=iv('ExtBlocks'), last=iv('LdgExtTail'), control=iv('OosNBlock'))
cnt = collections.Counter(r['set'] for r in REC)
ck('Z2 the five data sets recount to Table 2 (windows and blocks per set; total)',
   all(cnt[s] == T2[s] for s in SETS) and all(len({r['eb'] for r in REC if r['set'] == s}) == T2B[s] for s in SETS),
   ', '.join('%s %d/%d' % (s, cnt[s], T2[s]) for s in SETS) + '; total %d' % len(REC))

# join every record (and the withheld eps Eri ones) to its stored product
PBY = collections.defaultdict(list)
for i, p in enumerate(P):
    PBY[p['eb']].append(i)


def cands(r):
    """products of the record's window: same block, edges within 2 MHz or one channel (a re-extraction may drop an
    edge channel)"""
    out = []
    for i in PBY.get(r['eb'], []):
        tol = max(2e-3, 1.01 * float(P[i]['chanw']) / 1e9)
        if abs(P[i]['lo'] - r['lo']) < tol and abs(P[i]['hi'] - r['hi']) < tol:
            out.append(i)
    return out


def pick(c):
    """several files of one product (a legacy file without spw id beside the spw file): the spw file"""
    c = sorted(c, key=lambda i: (P[i]['spw'] == '', P[i]['target']))
    return c[0]


NOPROD, JOINKIND = [], collections.Counter()
_nrm = lambda t: re.sub(r'[^a-z0-9]', '', t.lower())   # noqa: E731


def name_phys(r, c):
    """the physical star a catalogue name denotes among the products of its window (main sample: no directory)"""
    ph = sorted({phys(P[i]['bk']) for i in c})
    if len(ph) == 1:
        return ph[0]
    nm = _nrm(r['star'])
    score = {q: max(len(os.path.commonprefix([nm, _nrm(P[i]['bk'])])) for i in c if phys(P[i]['bk']) == q) for q in ph}
    best = max(score.values())
    assert list(score.values()).count(best) == 1, (r['star'], score)
    return max(score, key=score.get)


for r in REC + WREC:
    c = cands(r)
    if r['target'] is not None:
        c = [i for i in c if P[i]['target'] == r['target']]
    if not c:
        NOPROD.append(r); r['f'] = None; JOINKIND['no stored product'] += 1
        continue
    ex = [i for i in c if abs(float(P[i]['peaksnr']) - r['snr']) < 5e-4]
    if ex and r['target'] is None and len({phys(P[i]['bk']) for i in ex}) > 1:
        q = name_phys(r, ex); ex = [i for i in ex if phys(P[i]['bk']) == q]
    if ex:     # the product the record's own T comes from (recalibrated products first)
        i = sorted(ex, key=lambda i: (P[i]['host'] != 'climate', P[i]['spw'] == '', P[i]['path']))[0]
        r['join'] = 'exact'
    else:      # its own product is not stored: the stored product of the same block, window and star, nearest T
        q = name_phys(r, c) if r['target'] is None else phys(P[c[0]]['bk'])
        c = [i for i in c if phys(P[i]['bk']) == q]
        i = sorted(c, key=lambda i: (abs(float(P[i]['peaksnr']) - r['snr']), P[i]['spw'] == '', P[i]['path']))[0]
        r['join'] = 'same window, other extraction'
    JOINKIND[r['join']] += 1
    r['prod'] = i
    p = P[i]
    r.update(spw=p['spw'], n=int(p['nchan']), f0=float(p['flo']), dw=(float(p['fhi']) - float(p['flo'])) / (int(p['nchan']) - 1),
             f=float(p['peakf']), T=float(p['peaksnr']), chanw=float(p['chanw']), phys=phys(p['bk']), bk=p['bk'],
             dir=p['target'], host=p['host'])
    r['k'] = int(round((r['f'] - r['f0']) / r['dw']))
    r['grid_ok'] = abs((r['f'] - r['f0']) / r['dw'] - r['k']) < 1e-3 and 0 <= r['k'] < r['n']
ck('Z3 every Table 2 record with a stored product joins one, its peak on its own channel grid; the rest are listed',
   all(r['grid_ok'] for r in REC + WREC if r['f'] is not None) and sum(JOINKIND.values()) == len(REC) + len(WREC)
   and len(NOPROD) < 20, '%s; no product: %s' % (dict(JOINKIND), sorted({(r['set'], r['star'], r['eb']) for r in NOPROD})))
for r in NOPROD:   # identity from the name (directory name for the target-keyed sets, catalogue name otherwise)
    r.update(phys=phys(star_key(r['target'])) if r['target'] else _nrm(r['star']), bk=None, dir=None, spw='', win=None,
             host=None, chanw=None, n=None)
# spw id: the product file's; legacy files (no id) take the id of the spw file of the same window
for r in [x for x in REC + WREC if x['f'] is not None]:
    if r['spw'] == '':
        sib = [i for i in cands(r) if P[i]['spw'] != '']
        r['spw'] = P[sib[0]]['spw'] if sib else 'w%.3f' % r['lo']
    r['win'] = (r['eb'], r['spw'])

# ====================================================================== (3) reconciliation of the 3,027 rows
# each extract row -> the product file it was read from (directory, block, window)
OKEY = collections.defaultdict(list)
for i, p in enumerate(P):
    OKEY[(p['target'], p['eb'], round(p['lo'], 3), round(p['hi'], 3))].append(i)
REC_BY_WIN = collections.defaultdict(list)
for j, r in enumerate(REC):
    REC_BY_WIN[(r['eb'], round(r['lo'], 3), round(r['hi'], 3))].append(j)
WIN_W = {(r['eb'], round(r['lo'], 3), round(r['hi'], 3)) for r in WREC}
EB_SET = {r['eb']: r['set'] for r in REC}
used = set()
OCLS = []
for k, (o, r) in enumerate(zip(OCC, OROWS)):
    lo, hi = mm(o['flo'], o['fhi'])
    w = (o['eb'], round(lo, 3), round(hi, 3))
    ph = phys(star_key(o['target']))
    hits = [j for j in REC_BY_WIN.get(w, []) if REC[j]['phys'] == ph]
    if hits:
        j = hits[0]
        if j not in used:
            used.add(j); cl = 'record'
        else:
            cl = 'duplicate'      # same block, window and physical star as a record already counted
        OCLS.append((cl, REC[j]['set'], j))
    elif w in WIN_W:
        OCLS.append(('withheld', 'withheld', None))
    elif o['eb'] in EB_SET:
        OCLS.append(('superseded', EB_SET[o['eb']], None))   # a block of a set, window edges of an older extraction
    else:
        OCLS.append(('outside', None, None))
OC = collections.Counter(c[0] for c in OCLS)
MISSING = [j for j in range(len(REC)) if j not in used]
MISS_BY = collections.Counter(REC[j]['set'] for j in MISSING)
ck('Z4 every extract row classified; 3027 = records found + duplicates + withheld + superseded + outside, and '
   '2671 = records found + records missing',
   sum(OC.values()) == len(OCC) and OC['record'] + len(MISSING) == len(REC),
   '%s; missing %s' % (dict(OC), dict(MISS_BY)))
OUTSIDE_EB = sorted({OCC[k]['eb'] for k, c in enumerate(OCLS) if c[0] == 'outside'})
OUTSIDE_STARS = sorted({phys(star_key(OCC[k]['target'])) for k, c in enumerate(OCLS) if c[0] == 'outside'})
SUPER_EB = sorted({OCC[k]['eb'] for k, c in enumerate(OCLS) if c[0] == 'superseded'})
DUP_KIND = collections.Counter()
FIRST_DIR = {c[2]: OCC[k]['target'] for k, c in reversed(list(enumerate(OCLS))) if c[0] == 'record'}
for k, c in enumerate(OCLS):
    if c[0] == 'duplicate':
        d, d0 = OCC[k]['target'], FIRST_DIR[c[2]]
        DUP_KIND['other name' if star_key(d) != star_key(d0) else ('same directory' if d == d0 else 'second directory')] += 1

# the published 1366 pairs, split by what the two peaks are
OST = [phys(r['star']) for r in OROWS]
order = sorted(range(len(OROWS)), key=lambda i: OROWS[i]['f'])
SPLIT = collections.Counter()
for a_, i in enumerate(order):
    for j in order[a_ + 1:]:
        if (OROWS[j]['f'] - OROWS[i]['f']) * 1e3 >= TOL:
            break
        if OROWS[i]['star'] == OROWS[j]['star']:
            continue
        ri, rj = OROWS[i], OROWS[j]
        same_win = ri['eb'] == rj['eb'] and abs(ri['lo'] - rj['lo']) < 2e-3
        if OST[i] == OST[j]:
            SPLIT['same star, same window' if same_win else ('same star, other block' if ri['eb'] != rj['eb'] else 'same star, same block')] += 1
        elif ri['eb'] == rj['eb']:
            SPLIT['different stars, same block'] += 1
        else:
            SPLIT['different stars, different blocks'] += 1
SPLIT_FINE = collections.Counter()
_of = [i for i in order if OROWS[i]['cls'] == 'A']
for a_, i in enumerate(_of):
    for j in _of[a_ + 1:]:
        if (OROWS[j]['f'] - OROWS[i]['f']) * 1e3 >= TOL:
            break
        if OROWS[i]['star'] == OROWS[j]['star']:
            continue
        ri, rj = OROWS[i], OROWS[j]
        if OST[i] == OST[j]:
            SPLIT_FINE['same star, same window' if (ri['eb'] == rj['eb'] and abs(ri['lo'] - rj['lo']) < 2e-3) else 'same star, other window'] += 1
        else:
            SPLIT_FINE['different stars, same block' if ri['eb'] == rj['eb'] else 'different stars, different blocks'] += 1
ck('Z1a the published pair count is reproduced and fully split',
   sum(SPLIT.values()) == CO37['pairs_all_windows']['observed'], '%s = %d' % (dict(SPLIT), sum(SPLIT.values())))


# ====================================================================== (4) the test
def npairs(f, star, blk, same_block_ok=False):
    """unordered pairs within TOL (strict <) toward different stars [and from different blocks]; vectorised"""
    o = np.argsort(f, kind='mergesort')
    f, s, b = f[o], star[o], blk[o]
    n = len(f)
    jend = np.searchsorted(f, f + TOL * 1e-3 * (1 + 1e-6), side='right')   # a superset; the exact test follows
    c = jend - np.arange(n) - 1
    c[c < 0] = 0
    I = np.repeat(np.arange(n), c)
    J = I + 1 + (np.arange(c.sum()) - np.repeat(np.cumsum(c) - c, c))
    ok = ((f[J] - f[I]) * 1e3 < TOL) & (s[J] != s[I])
    if not same_block_ok:
        ok &= b[J] != b[I]
    return int(ok.sum())


def allowed(k, n):
    ne = int(math.ceil(EDGE_FRAC * n)); hc = int(math.ceil(CEN_FRAC * n / 2.0))
    k = np.asarray(k)
    return (k >= ne) & (k <= n - 1 - ne) & (np.abs(k - (n - 1) / 2.0) > hc - 0.5)


def run(recs, cut, seed, same_block_ok=False, joint=True, ndraw=NDRAW, label=''):
    if cut:
        recs = [r for r in recs if allowed(r['k'], r['n'])]
    sid = {s: i for i, s in enumerate(sorted({r['phys'] for r in recs}))}
    bid = {s: i for i, s in enumerate(sorted({r['eb'] for r in recs}))}
    S = np.array([sid[r['phys']] for r in recs]); B = np.array([bid[r['eb']] for r in recs])
    F0 = np.array([r['f0'] for r in recs]); DW = np.array([r['dw'] for r in recs]); K = np.array([r['k'] for r in recs])
    N = np.array([r['n'] for r in recs])
    obs = npairs(F0 + K * DW, S, B, same_block_ok)
    # groups that share visibilities (one block, one spw): moved together by one cyclic channel shift
    grp = collections.defaultdict(list)
    for i, r in enumerate(recs):
        grp[r['win'] if joint else (r['win'], i)].append(i)
    G = list(grp.values())
    shifts = []
    for g in G:
        n = N[g[0]]; assert all(N[i] == n for i in g)
        sh = np.arange(n)
        if cut:
            ok = np.ones(n, bool)
            for i in g:
                ok &= allowed((K[i] + sh) % n, n)
            sh = sh[ok]
        assert len(sh) > 0
        shifts.append(sh)
    rg = np.random.default_rng(seed)
    null = np.empty(ndraw, int)
    gidx = np.empty(len(recs), int)
    for t, g in enumerate(G):
        gidx[g] = t
    nsh = np.array([len(x) for x in shifts]); off = np.concatenate([[0], np.cumsum(nsh)[:-1]]); flat = np.concatenate(shifts)
    _sh = flat[off + (np.random.default_rng(seed + 99).random(len(G)) * nsh).astype(int)]
    _k2 = (K + _sh[gidx]) % N
    preserved = all(((_k2[g[0]] - _k2[i]) % N[i]) == ((K[g[0]] - K[i]) % N[i]) for g in G for i in g)
    for d in range(ndraw):
        sh = flat[off + (rg.random(len(G)) * nsh).astype(int)]
        null[d] = npairs(F0 + ((K + sh[gidx]) % N) * DW, S, B, same_block_ok)
    nexc = int(np.sum(null >= obs))
    p = nexc / ndraw
    lo95, hi95 = np.percentile(null, [2.5, 97.5])
    return dict(label=label, n_records=len(recs), n_windows=len(G), n_stars=len(sid), n_blocks=len(bid), observed=int(obs),
                null_mean=float(null.mean()), null_sd=float(null.std()), null_95=[float(lo95), float(hi95)],
                n_sim=ndraw, n_exceed=nexc, p_ge_obs=p, p_se=math.sqrt(max(p, 1.0 / ndraw) * (1 - p) / ndraw), seed=seed,
                cut=cut, same_block_pairs_counted=same_block_ok, joint_shift=joint, shared_windows_move_together=bool(preserved))


# Z1: the old rule on the old rows reproduces coinc_r37 (independent redraws, star key, same-block allowed)
OLD = [dict(phys=r['star'], eb=r['eb'] + '|%d' % i, f0=r['f0'], dw=r['dw'], k=int(round((r['f'] - r['f0']) / r['dw'])),
            n=r['n'], win=('old', i)) for i, r in enumerate(OROWS)]
Z1 = run(OLD, False, 37001, same_block_ok=True, joint=False, ndraw=4000, label='published rows, published rule')
_p = CO37['pairs_all_windows']
ck('Z1 published rows + rule: pairs = coinc_r37 exactly, null mean within 4 MC errors',
   Z1['observed'] == _p['observed'] and abs(Z1['null_mean'] - _p['null_mean']) < 4 * _p['null_sd'] / math.sqrt(4000),
   '%d vs %d; %.1f vs %.1f' % (Z1['observed'], _p['observed'], Z1['null_mean'], _p['null_mean']))

OLDC, _seen = [], set()
for i, r in enumerate(OROWS):
    q = (r['eb'], round(r['lo'], 3), round(r['hi'], 3), phys(r['star']))
    if q in _seen:
        continue
    _seen.add(q)
    OLDC.append(dict(phys=q[3], eb=r['eb'], f0=r['f0'], dw=r['dw'], k=int(round((r['f'] - r['f0']) / r['dw'])), n=r['n'],
                     win=(r['eb'], q[1], q[2]), chanw=r['chanw'], f=r['f']))
FINE = lambda r: r['chanw'] is not None and r['chanw'] < FINE_MAX_HZ   # noqa: E731  (freqocc's derived class)
SB = False
JT = DRIVE != 3
RT = [r for r in REC if r['f'] is not None]           # records with a stored peak
RES = collections.OrderedDict()
RES['full'] = run(RT, False, SEED, SB, joint=JT, label='all Table 2 records')
RES['trim'] = run(RT, True, SEED + 1, SB, joint=JT, label='edge/centre channels removed')
RES['fine'] = run([r for r in RT if FINE(r)], False, SEED + 2, SB, joint=JT, label='fine windows')
RES['fine_trim'] = run([r for r in RT if FINE(r)], True, SEED + 3, SB, joint=JT, label='fine windows, trimmed')
RES['coarse_trim'] = run([r for r in RT if not FINE(r)], True, SEED + 4, SB, joint=JT, label='coarse windows, trimmed')
# sensitivity: the same population with same-block pairs counted (independent redraws), as v4.37 counted them
RES['full_sameblock'] = run(RT, False, SEED + 5, True, joint=False, ndraw=4000, label='same-block pairs counted, independent redraws')
RES['fine_trim_sameblock'] = run([r for r in RT if FINE(r)], True, SEED + 6, True, joint=False, ndraw=4000,
                                 label='fine trimmed, same-block pairs counted')
RES['v437_clean'] = run(OLDC, False, SEED + 9, SB, ndraw=4000, label='v4.37 input, duplicates and aliases removed, different blocks')
RES['v437_clean_fine'] = run([r for r in OLDC if FINE(r)], False, SEED + 10, SB, ndraw=4000, label='the same, fine windows')
RES['v437_clean_fine_trim'] = run([r for r in OLDC if FINE(r)], True, SEED + 11, SB, ndraw=4000, label='the same, fine windows, trimmed')
# Table 2 population, but each record's peak as the v4.37 input read it (pre-recalibration products) where it has one
_oldpk = {c[2]: k for k, c in enumerate(OCLS) if c[0] == 'record'}
RTO = []
for jr, r in enumerate(REC):
    if jr in _oldpk:
        o = OROWS[_oldpk[jr]]
        RTO.append(dict(r, f0=o['f0'], dw=o['dw'], n=o['n'], k=int(round((o['f'] - o['f0']) / o['dw'])), f=o['f'], chanw=o['chanw']))
RES['t2_oldpeaks_fine_trim'] = run([r for r in RTO if FINE(r)], True, SEED + 12, SB, ndraw=4000,
                                   label='Table 2 records in the v4.37 input, their v4.37 peaks, fine trimmed')
RES['t2_newpeaks_fine_trim'] = run([r for r in RT if FINE(r) and REC.index(r) in _oldpk], True, SEED + 13, SB, ndraw=4000,
                                   label='the same records, their own products, fine trimmed')
RES['full_exact'] = run([r for r in RT if r['join'] == 'exact'], False, SEED + 7, SB, ndraw=4000,
                        label='records whose own product is stored')
RES['fine_trim_exact'] = run([r for r in RT if r['join'] == 'exact' and FINE(r)], True, SEED + 8, SB, ndraw=4000,
                             label='fine trimmed, records whose own product is stored')


def brute(recs):
    """independent brute-force count: different blocks and stored star positions more than ALIAS_ARCSEC apart"""
    f = np.array([r['f'] for r in recs]); o = np.argsort(f); n = 0
    for a_, i in enumerate(o):
        for j in o[a_ + 1:]:
            if (f[j] - f[i]) * 1e3 >= TOL:
                break
            ri, rj = recs[i], recs[j]
            if ri['eb'] != rj['eb'] and not any(sep(x, y) < ALIAS_ARCSEC and abs(x[2] - y[2]) / 365.25 < ALIAS_YR
                                                for x in ri['pos'] for y in rj['pos']) and ri['bk'] != rj['bk']:
                n += 1
    return n


for r in RT:
    r['pos'] = pos.get(r['bk'], [])
_bf = brute(RT)
ck('Z5 an independent brute-force count (different blocks, stored star positions apart) = the full-population count',
   _bf == RES['full']['observed'], '%d vs %d; %d aliases merged' % (_bf, RES['full']['observed'], len(ALIASES)))
ck('Z7 the null moves every record of a shared window (one block, one spw, two or more stars) by one common shift',
   all(RES[k]['shared_windows_move_together'] and RES[k]['n_windows'] < RES[k]['n_records'] for k in ('full', 'trim', 'fine', 'fine_trim')),
   ', '.join('%s %d/%d' % (k, RES[k]['n_windows'], RES[k]['n_records']) for k in ('full', 'trim', 'fine', 'fine_trim')))
ck('Z6 trimmed populations = records whose peak lies outside the first/last %d %% and the central %d %% of channels'
   % (round(100 * EDGE_FRAC), round(100 * CEN_FRAC)),
   RES['trim']['n_records'] == sum(bool(allowed(r['k'], r['n'])) for r in RT))

# ====================================================================== (D) A15: the Lupus star's beam response
LUPNAME = 'ALMA J153702653-33192492'          # the catalogue's name for the Lupus star (Gaia DR3 6015967739554000768)
META = json.load(open(os.path.join(HERE, 'archive_meta_v381.json')))['ebs']
LUP = [r for r in CAT if r['star_name'] == LUPNAME and r['search_class'] == 'A']
for r in LUP:
    r['_A'] = float(r['pb_atten']) * float(r['eta_beam_retained'])   # documented 1.13 lambda/D beam (as \FhEpsResp)
    lam = 299792458.0 / (0.5e9 * (float(r['flo_GHz']) + float(r['fhi_GHz'])))
    D = {'7m': 7.0, '12m': 12.0}[META[r['eb']]['array']]
    fw = math.degrees(1.13 * lam / D) * 3600.0
    r['_Agauss'] = math.exp(-4 * math.log(2) * (float(r['pb_offset_arcsec']) / fw) ** 2)
LBEST = min(LUP, key=lambda r: float(r['eirp_p90_adopted_W']))
LX = [r for r in LUP if r['crossing'] == 'True' and 215.0 < float(r['f_cross_GHz']) < 220.0]
ck('Z8 Lupus star: response = pb_atten x eta_beam agrees with a Gaussian 1.13 lambda/D beam of the block\'s own dish '
   '(to 0.005) in every window; best window and the four 216-219 GHz crossings identified',
   all(abs(r['_A'] - r['_Agauss']) < 0.005 for r in LUP) and len(LX) == 4,
   'best %s %.1f GHz %s A %.3f; crossings %s A %.3f-%.3f' % (
       LBEST['eb'], 0.5 * (float(LBEST['flo_GHz']) + float(LBEST['fhi_GHz'])), META[LBEST['eb']]['array'], LBEST['_A'],
       sorted({META[r['eb']]['array'] for r in LX}), min(r['_A'] for r in LX), max(r['_A'] for r in LX)))

# per data set: distinct windows and star-window records
BYSET = collections.OrderedDict()
for s in SETS + ('withheld',):
    L = [r for r in REC + WREC if r['set'] == s]
    wins = collections.Counter((r['eb'], round(r['lo'], 3), round(r['hi'], 3)) for r in L)   # the record's own edges
    BYSET[s] = dict(records=len(L), distinct_windows=len(wins), blocks=len({r['eb'] for r in L}),
                    windows_toward_two_or_more_stars=sum(v > 1 for v in wins.values()),
                    records_in_shared_windows=sum(v for v in wins.values() if v > 1),
                    stars=len({r['phys'] for r in L}), fine=sum(FINE(r) for r in L),
                    extract_rows_matched=sum(1 for c in OCLS if c[0] == 'record' and c[1] == s),
                    extract_rows_duplicate=sum(1 for c in OCLS if c[0] == 'duplicate' and c[1] == s),
                    records_missing_from_extract=MISS_BY.get(s, 0),
                    join=dict(collections.Counter(r.get('join', 'no stored product') for r in L)))
ALLW = collections.Counter(r['win'] for r in RT)
if FAIL:
    print('FAILED: %s' % FAIL)
    if DRIVE is not None:
        sys.exit(1)
    raise SystemExit('coinc_s3_r38: FAIL %s' % FAIL)
if DRIVE is not None:
    print('drive %d did not fire' % DRIVE)
    sys.exit(2)

# ====================================================================== (5) macros
M = collections.OrderedDict()


def m(k, v, meaning):
    assert k.startswith('Zf') and k.isalpha() and k not in M, k
    assert _texval(k) is None, k
    M[k] = (v, meaning)


def pfmt(r):
    """two places (one where two Monte Carlo errors cross a boundary at p >= 0.1); an upper limit at no exceedance"""
    p, se, n = r['p_ge_obs'], r['p_se'], r['n_sim']
    if r['n_exceed'] == 0:
        return '<%s' % ('%.1g' % (1.0 / n))
    if p < 0.01:
        return '%.1g' % p
    # r38-I (review E2 m8): always two places (the second may move by its Monte Carlo error, printed beside it in
    # the json); v4.38 record build 1 printed 0.4 for 0.3616 under the old one-place rule
    return '%.2f' % p


def g(n):
    t = '%d' % n
    return t if len(t) < 5 else t[:-3] + '\\,' + t[-3:]


NOLD_STARS = len({r['star'] for r in OROWS}); NOLD_PHYS = len(set(OST))
m('ZfOldNRows', g(len(OCC)), 'rows of the v4.37 coincidence input (one per stored product file, all data sets)')
m('ZfOldNKeys', g(NOLD_STARS), 'star keys of the v4.37 input ("toward 133 stars")')
m('ZfOldNPhys', g(NOLD_PHYS), 'physical stars behind those keys (aliases merged by position)')
m('ZfNAlias', g(len(ALIASES)), 'pairs of names found to be one star (stored positions agree to < 1 arcsec)')
m('ZfOldRowsRec', g(OC['record']), 'v4.37 input rows that are Table 2 star-window records')
m('ZfOldRowsDup', g(OC['duplicate']), 'v4.37 input rows repeating a record (same block, window and star)')
m('ZfOldRowsDupName', g(DUP_KIND['other name']), 'of those, stored under another name of the star')
m('ZfOldRowsWithheld', g(OC['withheld']), 'v4.37 input rows from the eps Eri Band 6 later-archival windows Table 2 withholds')
m('ZfOldRowsSuper', g(OC['superseded']), 'v4.37 input rows from Table 2 blocks but window edges of an older extraction')
m('ZfOldRowsOutside', g(OC['outside']), 'v4.37 input rows from blocks in no data set of Table 2')
m('ZfOldNOutsideBlk', g(len(OUTSIDE_EB)), 'blocks in no data set behind those rows')
m('ZfRecMissing', g(len(MISSING)), 'Table 2 records absent from the v4.37 input')
m('ZfRecMissingLast', g(MISS_BY.get('last', 0)), 'of those, searched-last windows')
m('ZfDiff', g(len(OCC) - len(REC)), '3027 - 2671')
m('ZfOldPairs', g(sum(SPLIT.values())), 'v4.37 pairs (1366)')
m('ZfOldPairsSameWin', g(SPLIT['same star, same window']), 'v4.37 pairs that are one star\'s window counted twice (0 MHz)')
m('ZfOldPairsSelf', g(SPLIT['same star, other block'] + SPLIT['same star, same block']), 'v4.37 pairs joining one star under two names in different windows')
m('ZfOldPairsSameBlk', g(SPLIT['different stars, same block']), 'v4.37 pairs of two stars in one block')
m('ZfOldPairsIndep', g(SPLIT['different stars, different blocks']), 'v4.37 pairs of different stars in different blocks')
m('ZfNRecPeak', g(len(RT)), 'records with a stored peak (the tested population)')
m('ZfNRecExact', g(JOINKIND['exact']), 'records whose own product (same T) is stored')
m('ZfNRec', g(len(REC)), 'star-window records of Table 2 (the reconciled population)')
m('ZfNRecNoProd', g(len(REC) - len(RT)), 'records without a stored product (left out of the test)')   # r38-I (F1 request 6)
m('ZfNWin', g(len(ALLW)), 'distinct windows (block, spw) behind them')
m('ZfNShared', g(sum(v > 1 for v in ALLW.values())), 'windows toward two or more stars (shared visibilities)')
m('ZfNSharedRec', g(sum(v for v in ALLW.values() if v > 1)), 'records in those shared windows')
for _s, _t in (('main', 'Main'), ('reserved', 'Res'), ('later', 'Later'), ('last', 'Last'), ('control', 'Ctrl')):
    m('ZfWin%s' % _t, g(BYSET[_s]['distinct_windows']), 'distinct windows (block, edges) of the %s set' % _s)
    m('ZfShared%s' % _t, g(BYSET[_s]['windows_toward_two_or_more_stars']), 'windows of the %s set searched toward two or more stars' % _s)
m('ZfWinAll', g(sum(BYSET[s_]['distinct_windows'] for s_ in SETS)), 'distinct windows of the five sets')
m('ZfNPhys', g(len({r['phys'] for r in REC})), 'physical stars of the reconciled population')
m('ZfNBlk', g(len({r['eb'] for r in REC})), 'blocks of the reconciled population')
for key, tag in (('full', 'All'), ('trim', 'Trim'), ('fine', 'Fine'), ('fine_trim', 'FineTrim'), ('coarse_trim', 'CoarseTrim')):
    r = RES[key]
    m('ZfCo%sN' % tag, g(r['n_records']), '%s: records' % r['label'])
    m('ZfCo%sObs' % tag, g(r['observed']), '%s: pairs found' % r['label'])
    m('ZfCo%sExp' % tag, '%.0f' % r['null_mean'], '%s: pairs expected' % r['label'])
    m('ZfCo%sP' % tag, pfmt(r), '%s: P(pairs >= found), %d simulations, %d reach the count' % (r['label'], r['n_sim'], r['n_exceed']))
    m('ZfCo%sExc' % tag, g(r['n_exceed']), '%s: simulations reaching the count' % r['label'])
m('ZfCoNSim', g(NDRAW), 'simulations per test')
for key, tag in (('v437_clean', 'Cln'), ('v437_clean_fine_trim', 'ClnFineTrim')):
    r = RES[key]
    m('Zf%sObs' % tag, g(r['observed']), '%s: pairs found' % r['label'])
    m('Zf%sExp' % tag, '%.0f' % r['null_mean'], '%s: expected' % r['label'])
    m('Zf%sP' % tag, pfmt(r), '%s: P, %d simulations, %d reach the count' % (r['label'], r['n_sim'], r['n_exceed']))
m('ZfOldFinePairs', g(sum(SPLIT_FINE.values())), 'v4.37 fine-window pairs (356)')
m('ZfOldFinePairsDup', g(SPLIT_FINE['same star, same window'] + SPLIT_FINE['same star, other window']),
  'of those, one star counted under two names')
_gone = all(RES[k]['p_ge_obs'] >= 0.05 for k in ('full', 'trim', 'fine_trim'))
m('ZfCoVerdict', 'disappears' if _gone else 'remains',
  'the cross-star excess once duplicates and same-block pairs are removed (all of full, trimmed and fine-trimmed P >= 0.05 = disappears)')
_ax = sorted({'%.2f' % r['_A'] for r in LX})
m('ZfLupBestResp', '%.2f' % LBEST['_A'], 'Lupus star: primary-beam response in its best window (the limit-setting one)')
m('ZfLupBestGHz', '%.0f' % (0.5 * (float(LBEST['flo_GHz']) + float(LBEST['fhi_GHz']))), 'Lupus star: best window centre, GHz')
m('ZfLupBestArray', META[LBEST['eb']]['array'].replace('m', '\\,m'), 'Lupus star: array of the best window')
m('ZfLupCrossResp', _ax[0] if len(_ax) == 1 else '%s--%s' % (_ax[0], _ax[-1]),
  'Lupus star: response at its four 216-219 GHz crossings')
m('ZfLupCrossArray', ' and '.join(sorted({META[r['eb']]['array'] for r in LX})).replace('m', '\\,m'),
  'Lupus star: array of the crossing blocks')
m('ZfLupOffArcsec', '%.2f' % float(LBEST['pb_offset_arcsec']), 'Lupus star: offset from the pointing centre, arcsec')
m('ZfCoUnit', 'the highest channel of one window toward one star, one entry per star--window record of Table~\\ref{tab:datasets}; '
  'a pair is two such peaks within 5\\,MHz toward different stars observed in different blocks',
  'the counting unit, one generated clause')
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, 'w') as fh:
    fh.write('%% GENERATED by coinc_s3_r38.py (round %d) -- do not hand-edit.\n' % ROUND)
    for k, (v, mn) in M.items():
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, v, mn))
LED = []
IN_OCC = {c[2] for c in OCLS if c[0] == 'record'}
for jr, r in enumerate(REC):
    h = r['f'] is not None
    LED.append(dict(data_set=r['set'], star=r['star'], physical_star=r['phys'], product_dir=r['dir'] or '', product_host=r['host'] or '',
                    join=r.get('join', 'no stored product'), eb=r['eb'], spw=r['spw'], flo_GHz='%.9f' % r['lo'], fhi_GHz='%.9f' % r['hi'],
                    nchan=r['n'] or '', chanw_Hz='%.1f' % r['chanw'] if h else '', T_record='%.4f' % r['snr'],
                    peak_f_GHz='%.9f' % r['f'] if h else '', peak_chan=r['k'] if h else '', peak_T_product='%.4f' % r['T'] if h else '',
                    fine=int(FINE(r)) if h else '', shares_window=int(ALLW[r['win']] > 1) if h else '',
                    kept_after_trim=int(bool(allowed(r['k'], r['n']))) if h else '',
                    in_v437_input=int(jr in IN_OCC)))
with open(LOUT, 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(LED[0])); w.writeheader(); w.writerows(LED)
json.dump(dict(round=ROUND, products_md5=PROD_MD5, aliases=ALIASES, extract_classes=dict(OC), duplicate_kinds=dict(DUP_KIND),
               outside_blocks=OUTSIDE_EB, outside_stars=OUTSIDE_STARS, superseded_blocks=SUPER_EB,
               missing_by_set=dict(MISS_BY), by_set=BYSET, old_pair_split=dict(SPLIT), old_pair_split_fine=dict(SPLIT_FINE),
               join_kinds=dict(JOINKIND), no_product=sorted({(r['set'], r['star'], r['eb']) for r in NOPROD}), z1=Z1, tests=RES,
               lupus=dict(best=dict(eb=LBEST['eb'], array=META[LBEST['eb']]['array'], flo_GHz=float(LBEST['flo_GHz']),
                                    pb_atten=float(LBEST['pb_atten']), eta_beam=float(LBEST['eta_beam_retained']), A=LBEST['_A'],
                                    eirp90=float(LBEST['eirp_p90_adopted_W'])),
                          crossings=[dict(eb=r['eb'], array=META[r['eb']]['array'], f_GHz=float(r['f_cross_GHz']),
                                          offset_arcsec=float(r['pb_offset_arcsec']), pb_atten=float(r['pb_atten']),
                                          eta_beam=float(r['eta_beam_retained']), A=r['_A'], A_gauss=r['_Agauss'],
                                          theta_pb_catalogue=float(r['theta_pb_arcsec'])) for r in LX]),
               macros={k: dict(value=v, meaning=mn) for k, (v, mn) in M.items()}),
          open(JOUT, 'w'), indent=1)
print('coinc_s3_r38: %d macros; full %d/%.0f P %s; trim %d/%.0f P %s; fine %d/%.0f; fine trim %d/%.0f P %s'
      % (len(M), RES['full']['observed'], RES['full']['null_mean'], pfmt(RES['full']), RES['trim']['observed'],
         RES['trim']['null_mean'], pfmt(RES['trim']), RES['fine']['observed'], RES['fine']['null_mean'],
         RES['fine_trim']['observed'], RES['fine_trim']['null_mean'], pfmt(RES['fine_trim'])))
