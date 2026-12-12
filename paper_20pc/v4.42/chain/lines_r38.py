#!/usr/bin/env python3
r"""Round 3820 (v4.38, r38-S2, plan A8 + A3(5)): the full-catalogue line check of the crossings that the paper
discusses one by one -- the four unattributed crossings toward the Lupus star (and its attributed CO(2-1), for
reference), the 61 Vir field leader, the six HD 14055 crossings of the ledger and the six weaker cells of Table 7.

WHAT IT READS (no network call; the query is frozen):
  r38inputs/S2/lines_query_r38.json.gz -- ONE Splatalogue query per crossing (s2_splat_query.py, run by hand on the
      date it records): line lists CDMS + JPL, ALL species, E_u < 150 K, over the stellar-frame frequency +- 500 km/s.
      Every returned row is kept; the intensity cut below is applied HERE, so the raw record stays complete.
  ledger.json (the crossings, their stellar-frame frequency and the masked nearest line the paper prints),
  r37inputs/A4/six_cells_A4.json (the six weaker cells), repeat_r37_deposit.json (the repeat test of the OCS crossing), masklsr_v520.json (each crossing's LSR frequency and the
  Sun's LSR projection used by the paper), maskcat_v412.json (the adopted 12-species mask, to reproduce the printed
  masked offsets), r21inputs/r21_lines_harvest.json (the species with a published interstellar or circumstellar
  detection, the dated query the paper's mask cross-check used), and the macro layer (\MaskHalfKms, \LsLupVco,
  \JqLineMinDv, \JqLineNList).

THE RULE IS NOT CHANGED.  The paper's attribution rule is the adopted 12-species mask, applied identically at the star
and at the control positions.  A full-catalogue match is reported as a POSSIBLE identification and never moves a
crossing between the counted sets.  The one consequence the coordinator's decision rule draws: if OCS J=18-17 lies
within the mask half-width of a Lupus crossing both at v_r = 0 and at the cloud velocity, that crossing is described
as a plausible OCS line, and the Lupus star is presented as having \ZbLupNUnexpl{} unexplained crossings.

SIGN CONVENTION (the paper's, maskcat_v412): dv = c (nu_star - nu_0) / nu_0, positive where the crossing lies ABOVE
the transition.  An emitter of that line would need radial velocity -dv.  At the cloud velocity V (LSR) the offset is
dv_cloud = c (nu_lsr - nu_0) / nu_0 + V, i.e. the crossing's offset from the line as emitted by gas at V.

Writes numbers/survey_numbers_round3820.tex, lines_r38.json (per-crossing rows: nearest transition of any species,
of a detected species, of each candidate species, counts within the half-width), tab_lines_lupus_r38.tex and
tab_lines_cells_r38.tex (column fragments for Tables 9 and 7; the integrator merges them into ye/yd's tables).

Assertions A1-A7; drives 1-8 (python3 lines_r38.py --drive N perturbs one input in memory, prints FAILED, exits 1).
"""
import gzip
import html
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROUND = 3820
C = 299792.458
AIJ_CUT = -6.0            # log10(A_ul / s^-1) >= -6: the stated intensity cut (E_u < 150 K is server-side)
DRIVE = None
for _i, _a in enumerate(sys.argv):
    if _a == '--drive':
        DRIVE = int(sys.argv[_i + 1])
SUF = '' if DRIVE is None else '_drive%d' % DRIVE
OUT = os.path.join(HERE, 'numbers/survey_numbers_round3820.tex' if DRIVE is None
                   else 'numbers/survey_numbers_round3820%s.tex' % SUF)
OUT_JSON = os.path.join(HERE, 'lines_r38%s.json' % SUF)
OUT_TAB_L = os.path.join(HERE, 'tab_lines_lupus_r38%s.tex' % SUF)
OUT_TAB_C = os.path.join(HERE, 'tab_lines_cells_r38%s.tex' % SUF)
J = lambda p: json.load(open(os.path.join(HERE, p)))  # noqa: E731
Q = json.load(gzip.open(os.path.join(HERE, 'r38inputs/S2/lines_query_r38.json.gz'), 'rt'))
LED = J('ledger.json')['rows']
SIX = J('r37inputs/A4/six_cells_A4.json')
LSR = J('masklsr_v520.json')
MCAT = J('maskcat_v412.json')
HARV = J('r21inputs/r21_lines_harvest.json')
FAIL, M = [], {}


def ck(label, ok, detail=''):
    print('  %-74s %s  %s' % (label[:74], 'PASS' if ok else 'FAIL', detail))
    if not ok:
        FAIL.append(label.split()[0])


_LAYER = None


def tv(name):
    global _LAYER
    if _LAYER is None:
        _LAYER = {}
        pat = re.compile(r'\\(?:new|renew|provide)command\{\\([A-Za-z]+)\}\{((?:[^{}]|\{[^{}]*\})*)\}')
        for f in sorted(os.listdir(os.path.join(HERE, 'numbers'))):
            if f.startswith('survey_numbers') and f.endswith('.tex') and '_drive' not in f \
                    and 'round%d' % ROUND not in f and 'draft' not in f:
                for k, v in pat.findall(open(os.path.join(HERE, 'numbers', f), errors='ignore').read()):
                    if v:
                        _LAYER.setdefault(k, set()).add(v)
    vals = _LAYER.get(name, set())
    assert len(vals) == 1, ('macro %s defined %d times in the layer: %s' % (name, len(vals), sorted(vals)[:3]))
    return next(iter(vals))


def m(k, v, meaning=''):
    assert k.startswith('Zb') and k.isalpha() and k not in M, k
    M[k] = (v, meaning)


def molecule(name):
    """species key: tags and entities removed, vibrational/torsional state label dropped (as r21_splat.molecule)."""
    s = html.unescape(re.sub(r'<[^>]*>', '', str(name)))
    s = re.sub(r'\s+', ' ', s).strip()
    s = re.sub(r'\s*,?\s*vt?[a-z0-9]*\s*(=|<|>|\u2264|<=)\s*.*$', '', s, flags=re.I)
    s = re.sub(r'\s+v\d+\s*,.*$', '', s)
    s = re.sub(r'\s*,?\s*D\s*v\s*[<>]\s*\S+$', '', s, flags=re.I)
    return s.strip().rstrip(',').strip()


def n_atoms(sp):
    """atoms in a species formula (prefixes c-/l-/t-/... and charges, state labels ignored)."""
    s = re.sub(r'^(c|l|t|g|a|s|n|i|cis|trans)-', '', sp)
    s = re.sub(r'\s.*$', '', s)
    s = re.sub(r'(&#150;|[+\-])$', '', s)
    s = re.sub(r'^\d+', '', s)
    el = lambda z: sum(int(c) if c else 1 for _, c in re.findall(r'([A-Z][a-z]?)(\d*)', z))  # noqa: E731
    n = el(re.sub(r'\(([^)]*)\)\d*', '', s))
    for g, k in re.findall(r'\(([^)]*)\)(\d*)', s):
        n += el(g) * (int(k) if k else 1)
    return n


def rare_isotopologue(sp):
    """deuterated or carrying a minor isotope (13C, 18O, 17O, 15N, 34S, 33S, 36S, 29Si, 30Si, 37Cl, 25/26Mg, 41K)."""
    core = re.sub(r'^(c|l|t|g|a|s|n|i|cis|trans)-', '', sp)
    return bool(re.match(r'^\d', core) or 'D' in core.replace('Delta', '') or
                re.search(r'(13C|18O|17O|15N|34S|33S|36S|29Si|30Si|37Cl|25Mg|26Mg|41K)', core))


def sgn(x, nd=0):
    s = '%+.*f' % (nd, x)
    return s.replace('-', '$-$') if s.startswith('-') else s


TEXNAME = {'c-HCCCH': 'c-C$_3$H$_2$', 'l-H2CCC': 'l-C$_3$H$_2$', 'SO 3\u03a3': 'SO', 'HNCS a-type': 'HNCS',
           'KCN, KNC': 'KCN', 'NaCN/NaNC': 'NaCN', 'SiCN 2\u03a01/2': 'SiCN', 'SiNC 2\u03a01/2': 'SiNC',
           't-HCOOH': 'HCOOH', 'C3N-': 'C$_3$N$^-$', 'C4H-': 'C$_4$H$^-$'}


def mol_tex(sp):
    """TeX for a main-isotopologue species name (the only names printed)."""
    if sp in TEXNAME:
        return TEXNAME[sp]
    assert not rare_isotopologue(sp), sp
    t = re.sub(r'(?<=[A-Za-z\)])(\d+)', r'$_{\1}$', sp)
    t = re.sub(r'\+$', '$^+$', t)
    return t.replace('$$', '')


DETECTED = {molecule(k) for k in HARV['species']}
#: THE 'COMMON SPECIES' TIER: main isotopologues with a published detection and at most six atoms.  An objective
#: rule chosen to keep the printed nearest line physically plausible toward a star or a cold cloud (the full
#: catalogue, and even the detected-species list, put an exotic or complex organic within a few km/s of anything).
SMALL = {sp for sp in DETECTED if n_atoms(sp) <= 6 and not rare_isotopologue(sp)}
# ---------------------------------------------------------------- drives
if DRIVE == 1:                       # A1: a ledger stellar frequency moved by 1 MHz after the query
    [r for r in LED if r['eb'].endswith('X398') and abs(r['freq'] - 218.8729083) < 1e-6][0]['freq_stellar'] += 1e-3
if DRIVE == 2:                       # A2: a truncated query (upper half of one target lost)
    _t = Q['targets'][3]
    _t['raw'] = [x for x in _t['raw'] if x['f'] < _t['f_star']]
if DRIVE == 3:                       # A3: a masked transition missing -> the printed masked offsets not reproduced
    MCAT['transitions'] = {k: v for k, v in MCAT['transitions'].items() if not k.startswith('H2CO(3(2,1)')}
if DRIVE == 4:                       # A4: the Sun's LSR projection of the Lupus rows altered
    for r in LSR['rows']:
        if 'J1537' in r['star']:
            r['f_lsr'] *= (1 + 3.0 / C)
if DRIVE == 5:                       # A5: OCS dropped from the frozen query
    for t in Q['targets'] + Q['windows']:
        t['raw'] = [x for x in t['raw'] if molecule(x['name']) != 'OCS']
if DRIVE == 6:                       # A6: the old 7-line minimum no longer reproduced (one listed line dropped)
    for t in Q['targets'] + Q['windows']:
        t['raw'] = [x for x in t['raw'] if not (molecule(x['name']) == 'DCO+')]
if DRIVE == 7:                       # A7: a row above the E_u cut in the raw record (server-side cut not applied)
    Q['targets'][0]['raw'][0]['eu'] = 200.0
if DRIVE == 8:                       # A8: a weaker cell's stellar frequency differs from the A4 record
    SIX[2]['f_star_GHz'] += 1e-3

HALF = float(tv('MaskHalfKms'))
VC = float(tv('LsLupVco'))

# ---------------------------------------------------------------- A1: targets = ledger / six-cell record
T = Q['targets']
ok1 = True
for t in T:
    if t['group'] == 'weaker_cell':
        s = [x for x in SIX if x['eb'] == t['eb'] and abs(x['f_topo_GHz'] - t['f_topo']) < 1e-6]
        ok1 &= len(s) == 1 and abs(s[0]['f_star_GHz'] - t['f_star']) < 1e-7
    else:
        s = [r for r in LED if r['eb'] == t['eb'] and abs(r['freq'] - t['f_topo']) < 1e-6]
        ok1 &= len(s) == 1 and abs(s[0]['freq_stellar'] - t['f_star']) < 1e-7
        if s:
            t['ledger_attributed'] = s[0]['attributed']
_lupL = [r for r in LED if r['star'].replace(' ', '').startswith('ALMAJ1537')]
_hdL = [r for r in LED if r['star'].replace(' ', '').replace('~', '').startswith('HD14055')]
ok1 &= (sum(t['group'] == 'lupus' for t in T) == len(_lupL) == 5 and sum(t['group'] == 'hd14055' for t in T)
        == len(_hdL) == int(tv('LrHdNCross')) and sum(t['group'] == 'weaker_cell' for t in T) == len(SIX) == 6)
ck('A1 the queried crossings are the ledger\'s (Lupus 5, HD 14055 \\LrHdNCross, 61 Vir leader) and the six cells, '
   'at the stellar-frame frequency the paper uses', ok1, '%d targets, query %s' % (len(T), Q['query_date']))

# ---------------------------------------------------------------- A2: query complete over +-500 km/s
cov = []
for t in T:
    f = np.array([x['f'] for x in t['raw'] if x['f']])
    cov.append(max(f.min() - t['q_lo'], t['q_hi'] - f.max()) / t['f_star'] * C if f.size else 1e9)
ck('A2 every query returns rows to within 20 km/s of both ends of its +-%.0f km/s window (no truncation)'
   % Q['halfwidth_kms'], max(cov) < 20.0, 'worst end gap %.1f km/s' % max(cov))


# ---------------------------------------------------------------- the line list per target
def lines_of(t):
    out = []
    for x in t['raw']:
        if x['f'] is None or x['aij'] is None:
            continue
        if x['eu'] is not None and x['eu'] >= Q['eu_max_K']:
            continue
        if x['aij'] < AIJ_CUT:
            continue
        out.append(dict(f=x['f'], mol=molecule(x['name']), qn=x['qn'], eu=x['eu'], aij=x['aij'], ll=x['ll']))
    # one row per (species, frequency to 0.1 MHz): CDMS and JPL duplicates (which can differ by ~1 kHz) collapse
    seen, uniq = set(), []
    for x in sorted(out, key=lambda z: (z['f'], z['ll'] != 'CDMS')):
        k = (x['mol'], round(x['f'], 4))
        if k not in seen:
            seen.add(k)
            uniq.append(x)
    return uniq


def dv(fstar, f0):
    return C * (fstar - f0) / f0


LSRK = {(r['eb'], round(r['freq'], 4)): r for r in LSR['rows']}
CAND = ['OCS', 'H2CO', 'c-HCCCH', 'DCO+', 'SiO', 'DCN', 'CH3OH', 'HC3N']
DENSE5 = ['DCO+', 'DCN', 'c-HCCCH', 'CH3OH', 'HC3N']       # the species of the v4.37 sentence
ROWS = []
for t in T:
    Lt = lines_of(t)
    if t['group'] == 'lupus':
        q = LSRK[(t['eb'], round(t['f_topo'], 4))]
        t['f_lsr'], t['v_sun'] = q['f_lsr'], q['v_sun']
    for x in Lt:
        x['dv'] = dv(t['f_star'], x['f'])
        if 'f_lsr' in t:
            x['dv_cloud'] = dv(t['f_lsr'], x['f']) + VC
    near = min(Lt, key=lambda x: abs(x['dv']))
    det = [x for x in Lt if x['mol'] in DETECTED]
    neard = min(det, key=lambda x: abs(x['dv'])) if det else None
    sm = [x for x in Lt if x['mol'] in SMALL]
    nears = min(sm, key=lambda x: abs(x['dv']))
    win = [x for x in Lt if abs(x['dv']) <= HALF]
    row = dict(group=t['group'], star=t['star'], eb=t['eb'], f_topo=t['f_topo'], f_star=t['f_star'],
               tstar=t['tstar'], attributed=t['attributed'], mask_line=t['mask_line'], mask_dv=t['mask_dv'],
               n_lines_cut=len(Lt), n_within_half=len(win), n_species_within_half=len({x['mol'] for x in win}),
               n_det_within_half=len([x for x in win if x['mol'] in DETECTED]),
               n_small_within_half=len([x for x in win if x['mol'] in SMALL]),
               nearest_small=dict(mol=nears['mol'], qn=nears['qn'], f=nears['f'], eu=nears['eu'], aij=nears['aij'],
                                  dv=nears['dv']),
               nearest=dict(mol=near['mol'], qn=near['qn'], f=near['f'], eu=near['eu'], aij=near['aij'],
                            dv=near['dv']),
               nearest_detected=None if neard is None else dict(mol=neard['mol'], qn=neard['qn'], f=neard['f'],
                                                                eu=neard['eu'], aij=neard['aij'], dv=neard['dv']))
    if 'f_lsr' in t:
        row['f_lsr'], row['v_sun'] = t['f_lsr'], t['v_sun']
        row['v_cloud_star'] = VC - t['v_sun']
        nc = min(Lt, key=lambda x: abs(x['dv_cloud']))
        row['nearest_cloud'] = dict(mol=nc['mol'], qn=nc['qn'], f=nc['f'], eu=nc['eu'], dv_cloud=nc['dv_cloud'])
        dc = [x for x in det]
        ndc = min(dc, key=lambda x: abs(x['dv_cloud']))
        row['nearest_detected_cloud'] = dict(mol=ndc['mol'], qn=ndc['qn'], f=ndc['f'], eu=ndc['eu'],
                                             dv_cloud=ndc['dv_cloud'])
        nsc = min(sm, key=lambda x: abs(x['dv_cloud']))
        row['nearest_small_cloud'] = dict(mol=nsc['mol'], qn=nsc['qn'], f=nsc['f'], eu=nsc['eu'],
                                          dv_cloud=nsc['dv_cloud'])
        row['n_within_half_cloud'] = sum(abs(x['dv_cloud']) <= HALF for x in Lt)
        row['n_small_within_half_cloud'] = sum(abs(x['dv_cloud']) <= HALF for x in sm)
        row['n_det_within_half_cloud'] = sum(abs(x['dv_cloud']) <= HALF for x in det)
        row['candidates'] = {}
        if not t['attributed']:
            _w = [w for w in Q['windows'] if w['eb'] == t['eb'] and w['sky'][0] - 1e-6 <= t['f_topo']
                  <= w['sky'][1] + 1e-6]
            assert len(_w) == 1
            WLt = lines_of(_w[0])
            for x in WLt:
                x['dv'] = dv(t['f_star'], x['f'])
                x['dv_cloud'] = dv(t['f_lsr'], x['f']) + VC
        else:
            WLt = Lt
        row['cand_lines'] = sorted([dict(mol=x['mol'], qn=x['qn'], f=x['f'], eu=x['eu'], aij=x['aij'], dv=x['dv'],
                                         dv_cloud=x['dv_cloud']) for x in WLt
                                    if x['mol'] in CAND and abs(x['dv']) <= 160.0], key=lambda z: z['f'])
        for sp in CAND:
            c = [x for x in WLt if x['mol'] == sp]
            if c:
                b = min(c, key=lambda x: abs(x['dv']))
                bc = min(c, key=lambda x: abs(x['dv_cloud']))
                row['candidates'][sp] = dict(f=b['f'], qn=b['qn'], eu=b['eu'], aij=b['aij'], dv=b['dv'],
                                             f_cloud=bc['f'], qn_cloud=bc['qn'], dv_cloud=bc['dv_cloud'])
            else:
                row['candidates'][sp] = None
    t['_lines'] = Lt
    ROWS.append(row)

# ---------------------------------------------------------------- A3: the printed masked offsets reproduced
MT = [(v['f'], k) for k, v in MCAT['transitions'].items()]
okm, worst = True, 0.0
for r in ROWS:
    if r['group'] == 'weaker_cell':
        continue
    f0, k = min(MT, key=lambda z: abs(dv(r['f_star'], z[0])))
    d = dv(r['f_star'], f0)
    worst = max(worst, abs(d - r['mask_dv']))
    okm &= k == r['mask_line'] and abs(d - r['mask_dv']) < 0.05
ck('A3 the 12-species mask (maskcat_v412) reproduces the nearest masked line and offset the paper prints for every '
   'ledger crossing checked here', okm, 'worst |dv| difference %.3f km/s' % worst)

# ---------------------------------------------------------------- A4: the Lupus frames
lup = sorted([r for r in ROWS if r['group'] == 'lupus'], key=lambda r: r['f_topo'])
lupU = [r for r in lup if not r['attributed']]
vsun = [r['v_sun'] for r in lup]
okf = all(abs(dv(r['f_star'], r['f_lsr']) - r['v_sun']) < 0.01 for r in lup) and max(vsun) - min(vsun) < 1e-6
ck('A4 the Lupus rows\' LSR frequency is the stellar-frame one shifted by the Sun\'s LSR projection (one value, '
   'v_r = 0); cloud velocity \\LsLupVco LSR', okf and len(lupU) == 4,
   'v_sun %.2f km/s -> cloud %+.2f km/s in the star frame' % (vsun[0], VC - vsun[0]))

# ---------------------------------------------------------------- A5: OCS 18-17 and the decision rule
ocs = [r for r in lupU if r['candidates']['OCS'] is not None and abs(r['candidates']['OCS']['dv']) <= HALF]
ocs_c = [r for r in lupU if r['candidates']['OCS'] is not None and abs(r['candidates']['OCS']['dv_cloud']) <= HALF]
_o = ocs[0]['candidates']['OCS'] if ocs else None
okO = (len(ocs) == 1 and ocs == ocs_c and abs(_o['f'] - 218.9034) < 1e-3 and '18' in _o['qn']
       and 90 < _o['eu'] < 110)
ck('A5 OCS J=18-17 (218.903 GHz, E_u ~100 K) lies within the half-width of exactly one Lupus crossing, at v_r = 0 '
   'and at the cloud velocity', okO,
   ('%.4f GHz: %+.1f (v_r=0) / %+.1f (cloud) km/s' % (ocs[0]['f_topo'], _o['dv'], _o['dv_cloud'])) if ocs else
   'none')

# ---------------------------------------------------------------- A6: the v4.37 '7 dense-gas transitions' sentence
OLD = [('DCO+', 216.1126), ('DCN', 217.2385), ('c-HCCCH', 217.8221), ('c-HCCCH', 217.9400),
       ('c-HCCCH', 218.1604), ('CH3OH', 218.4401), ('HC3N', 218.3247)]
#: 'in these windows': each crossing against the transitions of the whole-window query of its OWN fine window (the
#: window padded by 300 km/s each side -- the v4.37 list itself held three lines just outside the windows' edges);
#: whether the nearest one lies inside the window (mapped to the LSR frame with the crossing's own ratio) is recorded
old_pairs, new_pairs, _seen_old = [], [], set()
for r in lupU:
    w = [x for x in Q['windows'] if x['eb'] == r['eb'] and x['sky'][0] - 1e-6 <= r['f_topo'] <= x['sky'][1] + 1e-6]
    assert len(w) == 1, ('window of', r['eb'], r['f_topo'])
    k = r['f_lsr'] / r['f_topo']
    lo, hi = w[0]['sky'][0] * k, w[0]['sky'][1] * k
    WL = lines_of(w[0])
    r['window_lsr'] = [lo, hi]
    for (sp, f0) in OLD:
        c = [x for x in WL if x['mol'] == sp and abs(x['f'] - f0) < 0.003]
        if c:
            _seen_old.add((sp, f0))
            old_pairs.append(min((abs(dv(r['f_lsr'], x['f']) + VC), r['f_topo'], sp, x['f']) for x in c))
    for x in WL:
        if x['mol'] in DENSE5:
            new_pairs.append((abs(dv(r['f_lsr'], x['f']) + VC), r['f_topo'], x['mol'], x['f'], x['qn'],
                              bool(lo <= x['f'] <= hi)))
old_min = min(old_pairs) if old_pairs else (float('nan'),)
new_min = min(new_pairs) if new_pairs else (float('nan'),)
_nl = len(_seen_old)
okD = new_min[5] and ('%.0f' % old_min[0] == tv('JqLineMinDv') and _nl == int(tv('JqLineNList')) and new_min[0] <= old_min[0])
ck('A6 the v4.37 sentence is reproduced from this query with its 7 listed lines (\\JqLineMinDv km/s), and the '
   'minimum over EVERY transition of those five species is found', okD,
   'old %.1f km/s (%s); all transitions of the 5 species: %.1f km/s (%s %.4f GHz vs %.3f crossing)'
   % (old_min[0], old_min[2] if len(old_min) > 2 else '-', new_min[0], new_min[2] if len(new_min) > 2 else '-',
      new_min[3] if len(new_min) > 3 else 0, new_min[1] if len(new_min) > 1 else 0))

# ---------------------------------------------------------------- A7: the server-side E_u cut held; the stated cut acts
_raw_n = sum(len(t['raw']) for t in T)
_cut_n = sum(len(t['_lines']) for t in T)
_eumax = max(x['eu'] for t in T + Q['windows'] for x in t['raw'] if x['eu'] is not None)
ck('A7 every raw row is below the E_u cut (server-side, %.0f K); the intensity cut log10 A_ul >= %.0f then applies'
   % (Q['eu_max_K'], AIJ_CUT), _eumax < Q['eu_max_K'] and _cut_n < _raw_n,
   'max raw E_u %.1f K; %d raw rows -> %d transitions kept' % (_eumax, _raw_n, _cut_n))

# ---------------------------------------------------------------- macros
m('ZbQueryDate', Q['query_date'][:10], 'date of the frozen Splatalogue query')
m('ZbEuMax', '%.0f' % Q['eu_max_K'], 'upper-state energy cut, K')
m('ZbAijCut', '\\ensuremath{%s}' % ('%.0f' % AIJ_CUT), 'intensity cut: log10(A_ul/s^-1) >= this')   # r38-I: \\ensuremath (usable in and out of math)
m('ZbHalfWin', '%.0f' % Q['halfwidth_kms'], 'query half-window around each crossing, km/s')
m('ZbNChecked', '%d' % len(ROWS), 'crossings checked (Lupus 5 incl. CO, 61 Vir leader, HD 14055 6, six cells)')
m('ZbNCheckedUn', '%d' % sum(not r['attributed'] for r in ROWS), 'of which unattributed')
nn = [r['n_within_half'] for r in ROWS if not r['attributed']]
m('ZbNWithinMin', '%d' % min(nn), 'fewest catalogued transitions (cut) within the half-width, unattributed checked')
m('ZbNWithinMed', '%.0f' % np.median(nn), 'median number within the half-width')
m('ZbNWithinMax', '%d' % max(nn), 'most within the half-width')
nd = [abs(r['nearest']['dv']) for r in ROWS if not r['attributed']]
m('ZbNearMax', '%.1f' % max(nd), 'largest |offset| of the nearest catalogued transition (any species), km/s')
ndd = [abs(r['nearest_detected']['dv']) for r in ROWS if not r['attributed']]
m('ZbNearDetMax', '%.0f' % max(ndd), 'largest |offset| of the nearest transition of a DETECTED species, km/s')
m('ZbNDetWithin', '%d' % sum(r['n_det_within_half'] > 0 for r in ROWS if not r['attributed']),
  'unattributed checked crossings with a detected-species transition within the half-width')
m('ZbNDetSpecies', '%d' % len(HARV['species']), 'species with a published detection (dated r21 query)')
m('ZbNSmallSpecies', '%d' % len(SMALL), 'of which main isotopologues with at most six atoms (the common tier)')
m('ZbNSmallWithin', '%d' % sum(r['n_small_within_half'] > 0 for r in ROWS if not r['attributed']),
  'unattributed checked crossings with a common-species transition within the half-width')
# Lupus
m('ZbLupVsun', '%.1f' % vsun[0], 'Sun\'s LSR projection toward the Lupus star (v_LSR = v_star + this), km/s')
m('ZbLupCloudStar', sgn(VC - vsun[0], 1), 'the cloud velocity \\LsLupVco LSR in the star\'s frame (v_r = 0), km/s')
for L, r in zip('ABCD', lupU):
    m('ZbLupFreq' + L, '%.3f' % r['f_topo'], 'Lupus crossing %s: sky frequency, GHz (row key)' % L)
    m('ZbLupNearDv' + L, sgn(r['nearest']['dv'], 1), 'Lupus %s: offset of the nearest catalogued transition, any '
      'species, v_r = 0, km/s' % L)
    m('ZbLupNWithin' + L, '%d' % r['n_within_half'], 'Lupus %s: transitions (any species, cut) within the '
      'half-width at v_r = 0' % L)
    m('ZbLupSmallMol' + L, mol_tex(r['nearest_small']['mol']), 'Lupus %s: nearest common-species transition, '
      'v_r = 0' % L)
    m('ZbLupSmallDv' + L, sgn(r['nearest_small']['dv'], 0), 'Lupus %s: its offset, km/s' % L)
    m('ZbLupSmallCloudMol' + L, mol_tex(r['nearest_small_cloud']['mol']), 'Lupus %s: nearest common-species '
      'transition at the cloud velocity' % L)
    m('ZbLupSmallCloudDv' + L, sgn(r['nearest_small_cloud']['dv_cloud'], 0), 'Lupus %s: its offset from the cloud '
      'velocity, km/s' % L)
if ocs:
    o = ocs[0]
    m('ZbOcsCrossFreq', '%.3f' % o['f_topo'], 'the Lupus crossing next to OCS 18-17: sky frequency, GHz')
    m('ZbOcsCrossStar', '%.3f' % o['f_star'], 'its stellar-frame frequency at v_r = 0, GHz')
    m('ZbOcsFreq', '%.4f' % _o['f'], 'OCS J=18-17 rest frequency, GHz')
    m('ZbOcsEu', '%.0f' % _o['eu'], 'its upper-state energy, K')
    _qn = re.findall(r'\d+', _o['qn'])
    assert len(_qn) == 2 and int(_qn[0]) == int(_qn[1]) + 1, _o['qn']   # r38-I: a linear rotor J -> J-1
    m('ZbOcsTrans', '$J=%s$--%s' % (_qn[0], _qn[1]), 'the OCS transition, from the catalogue record\'s quantum numbers')
    m('ZbOcsDvStar', sgn(_o['dv'], 0), 'crossing minus OCS 18-17 at v_r = 0, km/s')
    m('ZbOcsDvCloud', sgn(_o['dv_cloud'], 0), 'crossing minus OCS 18-17 emitted at the cloud velocity, km/s')
    m('ZbOcsVem', sgn(-_o['dv'], 0), 'radial velocity an OCS emitter would need (star frame), km/s')
_oth = [(abs(c['dv']), sp, r['f_topo']) for r in lupU for sp, c in r['candidates'].items()
        if c is not None and sp != 'OCS']
_othc = [(abs(c['dv_cloud']), sp, r['f_topo']) for r in lupU for sp, c in r['candidates'].items()
         if c is not None and sp != 'OCS']
m('ZbCandNSpecies', '%d' % len(CAND), 'candidate species checked toward the Lupus star (OCS, H2CO, c-C3H2, DCO+, SiO, '
  'DCN, CH3OH, HC3N), every transition in the crossing\'s own window')
m('ZbCandOtherMinDv', '%.0f' % min(_oth)[0], 'smallest |offset| of any non-OCS candidate transition from a Lupus '
  'crossing at v_r = 0, km/s')
m('ZbCandOtherMinMol', mol_tex(min(_oth)[1]), 'its species')
m('ZbCandOtherMinCloudDv', '%.0f' % min(_othc)[0], 'the same at the cloud velocity, km/s')
# the repeat test of that crossing (r37-A1 stationary track, repeat_r37_deposit.json): a molecular line is at rest in
# the star's (barycentric) frame, so the separated repeat blocks bound a steady line at that frequency too
if ocs:
    _rt = [x for x in J('repeat_r37_deposit.json')['recurrence_tests'] if x['eb'] == ocs[0]['eb']
           and abs(float(x['nu_topo_GHz']) - ocs[0]['f_topo']) < 6e-4]
    assert len(_rt) == 1, ('repeat record of the OCS crossing', len(_rt))
    _rt = _rt[0]
    _f5 = (float(_rt['T_rep']) + 5.0) / float(_rt['T_pers'])
    assert abs(_f5 - float(_rt['f5'])) < 1e-3, (_f5, _rt['f5'])
    m('ZbOcsRepN', '%d' % int(_rt['n_rep_separated']), 'separated repeat blocks at the OCS crossing\'s stellar-frame '
      'frequency (r37-A1)')
    m('ZbOcsRepTpers', '%.1f' % float(_rt['T_pers']), 'T expected there from a steady emitter at the discovery '
      'amplitude')
    m('ZbOcsRepTrep', '%.1f' % float(_rt['T_rep']), 'T measured there')
    m('ZbOcsRepFrac', '%.2f' % _f5, '(T_rep + 5)/T_pers: a steady line is bounded to this fraction of the measured '
      'discovery amplitude')
    m('ZbOcsRepAbsMjy', '%.0f' % ((float(_rt['T_rep']) + 5.0) * float(_rt['sigmabar_mJy'])), 'the same bound in mJy')
    m('ZbOcsDiscMjy', '%.0f' % float(_rt['S_mJy']), 'the measured discovery amplitude, mJy')
nU = len(lupU) - len(ocs)
words = ['no', 'one', 'two', 'three', 'four', 'five']
m('ZbLupNUnexpl', '%d' % nU, 'Lupus crossings without a plausible line (adopted rule unchanged; OCS one removed)')
m('ZbLupNUnexplWord', words[nU], 'the same as a word')
cc = lupU[0]['candidates']['c-HCCCH']
m('ZbCthreeFreq', '%.4f' % cc['f'], 'c-C3H2 transition nearest the 216.184 GHz crossing, GHz')
m('ZbCthreeDvStar', sgn(cc['dv'], 0), '216.184 crossing minus that c-C3H2 line at v_r = 0, km/s')
m('ZbCthreeDvCloud', sgn(cc['dv_cloud'], 0), 'the same at the cloud velocity, km/s')
m('ZbDenseMinDv', '%.0f' % new_min[0], 'smallest |offset from the cloud velocity| of any transition of DCO+, DCN, '
  'c-C3H2, CH3OH, HC3N (cut) from any Lupus crossing, km/s (replaces \\JqLineMinDv)')
m('ZbDenseMinSpecies', mol_tex(new_min[2]), 'its species')
m('ZbDenseMinLine', '%.4f' % new_min[3], 'its rest frequency, GHz')
m('ZbDenseMinCross', '%.3f' % new_min[1], 'the crossing it is nearest (sky GHz)')
m('ZbDenseN', '%d' % len({(p[2], round(p[3], 6)) for p in new_pairs}),
  'transitions of those five species (cut) inside the fine windows of the four crossings')
m('ZbDenseNSpecies', '%d' % len({p[2] for p in new_pairs}), 'of how many of the five species')
m('ZbDenseOldDv', '%.0f' % old_min[0], 'v4.37 minimum over its 7 listed lines (= \\JqLineMinDv, reproduced)')
# 61 Vir, HD 14055
v = [r for r in ROWS if r['group'] == '61vir_leader'][0]
m('ZbVirNearDv', sgn(v['nearest']['dv'], 1), '61 Vir leader: offset of the nearest catalogued transition, km/s')
m('ZbVirNWithin', '%d' % v['n_within_half'], '61 Vir leader: transitions (any, cut) within the half-width')
m('ZbVirSmallMol', mol_tex(v['nearest_small']['mol']), '61 Vir leader: nearest common-species transition')
m('ZbVirSmallDv', sgn(v['nearest_small']['dv'], 0), 'its offset, km/s')
h = [r for r in ROWS if r['group'] == 'hd14055']
hs = sorted(h, key=lambda r: abs(r['nearest_small']['dv']))
m('ZbHdSmallLo', '%.0f' % abs(hs[0]['nearest_small']['dv']), 'HD 14055: smallest |offset| of the nearest '
  'common-species transition, km/s')
m('ZbHdSmallLoMol', mol_tex(hs[0]['nearest_small']['mol']), 'its species')
m('ZbHdSmallHi', '%.0f' % abs(hs[-1]['nearest_small']['dv']), 'HD 14055: largest')
m('ZbHdNSmallWithin', '%d' % sum(r['n_small_within_half'] > 0 for r in h), 'HD 14055 crossings with a '
  'common-species transition within the half-width')
m('ZbHdNWithinMin', '%d' % min(r['n_within_half'] for r in h), 'HD 14055: fewest transitions (any) within the '
  'half-width')
m('ZbHdNearMax', '%.1f' % max(abs(r['nearest']['dv']) for r in h), 'HD 14055: largest |offset| of the nearest '
  'transition (any species), km/s')
# six cells
S6 = [r for r in ROWS if r['group'] == 'weaker_cell']
for L, r in zip('ABCDEF', S6):
    m('ZbCellSmallMol' + L, mol_tex(r['nearest_small']['mol']), 'weaker cell %s (Table 7 order): nearest '
      'common-species transition' % L)
    m('ZbCellSmallDv' + L, sgn(r['nearest_small']['dv'], 0), 'weaker cell %s: its offset, km/s' % L)
    m('ZbCellNWithin' + L, '%d' % r['n_within_half'], 'weaker cell %s: transitions (any) within the half-width' % L)
# r41-F1 (A1) / r41-I: row G = the secondary peak of the Lupus star's re-extracted block X8392, from the same rules
#   on the frozen query of that block's CO(2-1) crossing (r41inputs/F1/cell_lines_F1.json, f1_cell_lines.py)
_CG = json.load(open(os.path.join(HERE, 'r41inputs', 'F1', 'cell_lines_F1.json')))
assert abs(_CG['nearest_small']['dv']) <= HALF and _CG['cell']['eb'].endswith('X8392'), _CG['nearest_small']
m('ZbCellSmallMolG', _CG['nearest_small']['mol_tex'], 'secondary peak G (Lupus star, X8392): nearest common-species transition')
m('ZbCellSmallDvG', sgn(_CG['nearest_small']['dv'], 0), 'secondary peak G: its offset, km/s')
m('ZbCellNWithinG', '%d' % _CG['n_within_half'], 'secondary peak G: transitions (any) within the half-width')
m('ZbCellNSmallWithin', '%d' % (sum(r['n_small_within_half'] > 0 for r in S6) + (_CG['n_small_within_half'] > 0)),
  'secondary peaks with a common-species transition within the half-width (seven, incl. G)')
hc = [r for r in S6 if r['eb'].endswith('X10ca8')][0]
co = [x for x in [t for t in T if t['eb'] == hc['eb'] and t['group'] == 'weaker_cell'][0]['_lines']
      if x['mol'] == 'CO']
m('ZbCellCoDv', sgn(min(co, key=lambda x: abs(x['dv']))['dv'], 0), 'HD 161868 cell minus CO(3-2), km/s')

# ---------------------------------------------------------------- tables (column fragments)
with open(OUT_TAB_L, 'w') as fh:
    fh.write('%% GENERATED by lines_r38.py (round 3820) -- do not hand-edit.  Splatalogue %s, CDMS+JPL, E_u<%s K, '
             'log A>=%s.  Columns for Table 9 (unattributed rows, sky-frequency order).\n'
             % (Q['query_date'][:10], M['ZbEuMax'][0], '%.0f' % AIJ_CUT))
    fh.write('\\begin{tabular}{@{}rrrlrlr@{}}\n\\hline\n$\\nu_{\\rm sky}$ & $\\Delta v_{\\rm any}$ & $N_{50}$ & '
             'Common species & $\\Delta v$ & at the cloud & $\\Delta v_{\\rm cl}$ \\\\\nGHz & km\\,s$^{-1}$ & & '
             '& km\\,s$^{-1}$ & & km\\,s$^{-1}$ \\\\\n\\hline\n')
    for L in 'ABCD':
        fh.write('\\ZbLupFreq%s & \\ZbLupNearDv%s & \\ZbLupNWithin%s & \\ZbLupSmallMol%s & \\ZbLupSmallDv%s & '
                 '\\ZbLupSmallCloudMol%s & \\ZbLupSmallCloudDv%s \\\\\n' % ((L,) * 7))
    fh.write('\\hline\n\\end{tabular}\n')
with open(OUT_TAB_C, 'w') as fh:
    fh.write('% GENERATED by lines_r38.py (round 3820) -- do not hand-edit.  Columns for Table 7, rows in its order.\n')
    fh.write('\\begin{tabular}{@{}lrr@{}}\n\\hline\nNearest common species & $\\Delta v$ & $N_{50}$ \\\\\n & '
             'km\\,s$^{-1}$ & \\\\\n\\hline\n')
    for L in 'ABCDEFG':
        fh.write('\\ZbCellSmallMol%s & \\ZbCellSmallDv%s & \\ZbCellNWithin%s \\\\\n' % ((L,) * 3))
    fh.write('\\hline\n\\end{tabular}\n')

json.dump(dict(generator='lines_r38.py', round=ROUND, query_date=Q['query_date'], aij_cut=AIJ_CUT,
               eu_max=Q['eu_max_K'], half_kms=HALF, cloud_vlsr=VC, sign='dv = c (nu_star - nu_0)/nu_0',
               rows=ROWS, macros={k: dict(value=v, meaning=mm) for k, (v, mm) in M.items()}),
          open(OUT_JSON, 'w'), indent=1, default=float)
with open(OUT, 'w') as fh:
    fh.write('% GENERATED by lines_r38.py (round 3820) -- do not hand-edit.\n')
    for k, (v, mm) in M.items():
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, v, mm))
print('%d macros -> %s' % (len(M), OUT))
if FAIL:
    print('FAILED: ' + ' '.join(FAIL))
    sys.exit(1)
print('ALL PASS')
