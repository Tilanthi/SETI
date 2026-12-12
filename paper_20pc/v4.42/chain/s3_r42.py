#!/usr/bin/env python3
r"""s3_r42.py -- round 4250 (r42-S3, WP-B4): the main-text candidate table, generated from the chain's records.

WHAT IT WRITES
  tab_candidates_r42.tex              the table body (rows + block headings), \input by the table float in Results
  numbers/survey_numbers_round4250.tex  \Ss... macros (counts the text and caption print)
  candidates_r42.csv                  the candidate catalogue for the data deposit (every row, every column, full EB ids)
  s3_r42.json                         the same rows + the check log
WHAT IT READS (no network call; every input is in the chain tree)
  s3_core.py (same directory): window set window_sign_response_r39.csv; events r36inputs/anycell_r36.json and
    r40inputs_R1/r1_windows.csv (and r39inputs_T7/reext_windows.csv); masks maskframe_v411 (full, 111 entries) +
    calib_r15 telluric screen, r11inputs/linelist_v412.json (pre-inspection M1, FREEZE_r42 section 2); drifts
    r10inputs/recur_v411.json, r37inputs/A4/six_cells_A4.json, r41inputs/F1/reext_weaker_F1.json,
    r39inputs/T6/outside_windows_T6.json, r42inputs/S3/drift_extra_s3.json; repeat readings
    r37inputs/A1/recurrence_tests_stationary.csv (Fig. 11's record) + archrefresh_r39.json; visibility vis_r37.json,
    t2_cells_r39.csv; crossings_by_data_set_r37.csv; r42inputs/S3/array_extra_s3.json
  r42inputs/S3/lines_query_s3.json.gz  the frozen Splatalogue query (s3_splat_query.py), one target per row
  r21inputs/r21_lines_harvest.json     species with a published detection (the common-species rule of lines_r38.py)
  lines_r38.json, r41inputs/F1/cell_lines_F1.json   (check only: the rows they share must give the same common species)
  the macro layer numbers/*.tex        (record-mode checks against the printed counts)
TABLE BLOCKS (decision r42-S3, stated in the caption)
  1 candidates outside the full mask (main sample, read at the star)        = \XcDCrossUnattr of the record
  2 candidates outside the pre-inspection mask only (the full mask attributes them; all to SO)
  3 secondary peaks (outside either mask)
  4 HD 14055 in blocks outside the main sample: the two blocks added last (repeat-tested, Fig. 11) and the two
    refresh blocks (repeat readings) -- so that the largest repeat reading in the paper is in the table.
  The check data (reserved / added later) and the control stars are in candidates_r42.csv only (data_set column).
P1 RERUN (one command, see s3_rerun.sh):  bash s3_rerun.sh r42inputs/P1/p1_windows.csv
  = s3_splat_query.py for the new candidates only (network) + s3_r42.py --p1 FILE.  In P1 mode the comparisons with
  the record's macros are REPORTED (record -> new) instead of asserted; every internal check still fails the run.
Checks S1-S12 (record mode); drives: python3 s3_r42.py --drive N (N = 1..5) perturbs one input in memory, writes
nothing, prints FAILED and exits 1.
"""
import csv
import gzip
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import s3_core as S  # noqa: E402

ROUND = 4250
AIJ_CUT = -6.0
FAR_KMS = 2000.0          # a masked line farther than this is printed as 'none within 2000 km/s'
ARGV = sys.argv[1:]
DRIVE = int(ARGV[ARGV.index('--drive') + 1]) if '--drive' in ARGV else None
P1 = ARGV[ARGV.index('--p1') + 1] if '--p1' in ARGV else None
if P1 is None and os.environ.get('S3_P1'):
    P1 = os.environ['S3_P1']
XD = os.path.join(HERE, 'r42inputs', 'S3')
FAIL, LOG, M = [], [], {}


def ck(tag, ok, detail=''):
    line = '  %-78s %s  %s' % (tag[:78], 'PASS' if ok else 'FAIL', detail)
    print(line)
    LOG.append(line)
    if not ok:
        FAIL.append(tag.split()[0])


def rec(tag, ok, detail=''):
    """record-mode assertion; in P1 mode a report line (except the target check of drives 1 and 5, r42-I)."""
    if P1 and tag.split()[0] != {1: 'S2', 5: 'S6'}.get(DRIVE):
        line = '  %-78s %s  %s' % (tag[:78], 'same' if ok else 'CHANGED', detail)
        print(line)
        LOG.append(line)
    else:
        ck(tag, ok, detail)


def m(k, v, meaning):
    assert k.startswith('Ss') and k.isalpha() and k not in M, k
    M[k] = (str(v), meaning)


_LAYER = None


def tv(name):
    global _LAYER
    if _LAYER is None:
        _LAYER = {}
        pat = re.compile(r'\\(?:new|renew|provide)command\{\\([A-Za-z]+)\}\{((?:[^{}]|\{[^{}]*\})*)\}')
        for f in sorted(os.listdir(os.path.join(HERE, 'numbers'))):
            if f.endswith('.tex') and 'drive' not in f and 'round4250' not in f:
                for k, v in pat.findall(open(os.path.join(HERE, 'numbers', f), errors='ignore').read()):
                    _LAYER[k] = v
    return _LAYER.get(name)


def num(s):
    s = re.sub(r'\\ensuremath\{|\}|\$', '', str(s)).replace('{-}', '-').replace('\\,', '')
    return float(s)


# ---------------------------------------------------------------- common species (the rule of lines_r38.py)
def molecule(name):
    s = html.unescape(re.sub(r'<[^>]*>', '', str(name)))
    s = re.sub(r'\s+', ' ', s).strip()
    s = re.sub(r'\s*,?\s*vt?[a-z0-9]*\s*(=|<|>|\u2264|<=)\s*.*$', '', s, flags=re.I)
    s = re.sub(r'\s+v\d+\s*,.*$', '', s)
    s = re.sub(r'\s*,?\s*D\s*v\s*[<>]\s*\S+$', '', s, flags=re.I)
    return s.strip().rstrip(',').strip()


def n_atoms(sp):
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
    core = re.sub(r'^(c|l|t|g|a|s|n|i|cis|trans)-', '', sp)
    return bool(re.match(r'^\d', core) or 'D' in core.replace('Delta', '') or
                re.search(r'(13C|18O|17O|15N|34S|33S|36S|29Si|30Si|37Cl|25Mg|26Mg|41K)', core))


TEXNAME = {'c-HCCCH': 'c-C$_3$H$_2$', 'l-H2CCC': 'l-C$_3$H$_2$', 'SO 3\u03a3': 'SO', 'HNCS a-type': 'HNCS',
           'KCN, KNC': 'KCN', 'NaCN/NaNC': 'NaCN', 'SiCN 2\u03a01/2': 'SiCN', 'SiNC 2\u03a01/2': 'SiNC',
           't-HCOOH': 'HCOOH', 'C3N-': 'C$_3$N$^-$', 'C4H-': 'C$_4$H$^-$'}


def mol_tex(sp):
    if sp in TEXNAME:
        return TEXNAME[sp]
    t = re.sub(r'(?<=[A-Za-z\)])(\d+)', r'$_{\1}$', sp)
    t = re.sub(r'\+$', '$^+$', t)
    return t.replace('$$', '')


def lines_of(t, eu_max):
    out = []
    for x in t['raw']:
        if x['f'] is None or x['aij'] is None:
            continue
        if x['eu'] is not None and x['eu'] >= eu_max:
            continue
        if x['aij'] < AIJ_CUT:
            continue
        out.append(dict(f=x['f'], mol=molecule(x['name']), qn=x['qn']))
    seen, uniq = set(), []
    for x in sorted(out, key=lambda z: z['f']):
        k = (x['mol'], round(x['f'], 4))
        if k not in seen:
            seen.add(k)
            uniq.append(x)
    return uniq


# ================================================================== build
ch = S.Chain(HERE, p1=P1)
if DRIVE == 3:                                   # a pre-inspection dictionary frequency moved by 2 MHz
    S.M1_DICT[1] = ('CO', 'CO(2-1)', 230.540000)
ch.masks()
W = ch.windows()
if DRIVE == 1:                                   # one window's events lost
    for w in W:
        if w['eb'] == 'A002_Xc079b5_X82f' and w['events']:
            w['events'] = []                     # r42-I: the window has one candidate now; all its events lost
CL = ch.classify(W)
A = S.Assemble(ch, XD)
A.lookups()
if DRIVE == 4:                                   # a drift record lost
    A.DRIFT.pop(('A002_X11d9ce7_X5257', 871.0674), None)
if DRIVE == 5:                                   # a repeat reading altered
    for v in A.REP.values():
        if v['cid'] == 'U19':
            v['T_rep'] = 1.30
try:
    ROWS = A.rows(CL)
except AssertionError as e:
    print('FAILED: row assembly: %s' % (e,))
    sys.exit(1)

# ---------------------------------------------------------------- S1 the M1 list (freeze: < 1 MHz)
ok = all(x[3] is None or x[3] < 1.0 for x in ch.M1_CHECK)
ck('S1 every in-island pre-inspection dictionary line matches its strongest catalogue entry to < 1 MHz', ok,
   '; '.join('%s %s' % (x[0], 'out' if x[3] is None else '%.3f MHz' % x[3]) for x in ch.M1_CHECK))

# ---------------------------------------------------------------- S2-S4 the counts against the record
cand = [r for r in CL if r['kind'] == 'candidate']
secf = [r for r in CL if r['kind'] == 'secondary' and r['out_full']]
secp = [r for r in CL if r['kind'] == 'secondary' and r['out_pre']]
nfull = sum(r['out_full'] for r in cand)
npre = sum(r['out_pre'] for r in cand)
rec('S2 candidates at the stars = \\XcDCross; outside the full mask = \\XcDCrossUnattr',
    str(len(cand)) == tv('XcDCross') and str(nfull) == tv('XcDCrossUnattr'),
    '%d/%d vs %s/%s' % (len(cand), nfull, tv('XcDCross'), tv('XcDCrossUnattr')))
rec('S3 secondary peaks outside the full mask = \\QaObs', str(len(secf)) == tv('QaObs'),
    '%d vs %s' % (len(secf), tv('QaObs')))
# the full-mask attribution recomputed here agrees with the record's flag on every re-read event (R1 attributed)
bad = [r for r in CL if r['r1_attr'] is not None and bool(r['r1_attr']) != bool(r['full_attr'])]
ck('S4 the full mask recomputed here attributes every re-read event as the R1 record does', not bad,
   '%d disagree' % len(bad))
two = {(r['eb'], r['win_lo']) for r in secf} & {(r['eb'], r['win_lo']) for r in cand if r['out_full']}
rec('S5 windows with two candidates outside the full mask = \\QaCondStarK', str(len(two)) == tv('QaCondStarK'),
    '%d vs %s' % (len(two), tv('QaCondStarK')))

# ---------------------------------------------------------------- S6 repeat (Fig. 11) and refresh
A_ = [r for r in ROWS if r['block'] == 'A']
D_ = [r for r in ROWS if r['block'] == 'D']
tested = [r for r in ROWS if r['rep_status'] == 'tested']
tmain = [r for r in tested if r['block'] == 'A']
maxfig = max(r['T_rep'] for r in tested)
rec('S6 repeat-tested = \\XbcDRepTested (main \\XbcDRepTestedMain); largest = \\XbcDRepTRepMax (Fig. 11)',
    str(len(tested)) == tv('XbcDRepTested') and str(len(tmain)) == tv('XbcDRepTestedMain')
    and '%+.2f' % maxfig == tv('XbcDRepTRepMax'),
    '%d/%d/%+.2f vs %s/%s/%s' % (len(tested), len(tmain), maxfig, tv('XbcDRepTested'), tv('XbcDRepTestedMain'),
                                  tv('XbcDRepTRepMax')))
refr = [r for r in D_ if r['rep_status'] == 'refresh reading']
rec('S7 the refresh readings are \\XaOutCTRep and \\XaOutDTRep',
    sorted('%+.2f' % r['T_rep'] for r in refr) == sorted('%+.2f' % num(tv(k)) for k in ('XaOutCTRep', 'XaOutDTRep')),
    ', '.join('%+.2f' % r['T_rep'] for r in refr))
allrep = [r for r in ROWS if r['T_rep'] is not None and r['block'] in ('A', 'D')]
mx = max(allrep, key=lambda r: r['T_rep'])

# ---------------------------------------------------------------- S8 visibility, S9 accelerations, S10 12 m at 5.25
vfit = [r for r in A_ if r['basis'] == 'as published' and r['vis'] in
        ('positive, point-like', 'positive, weaker than a point source', 'no response at the star')]
vpos = [r for r in vfit if r['vis'].startswith('positive')]
rec('S8 fitted / positive unattributed (read at the star as stored) = \\XbcDVisNFitUn / \\XbcDVisNPassUn',
    str(len(vfit)) == tv('XbcDVisNFitUn') and str(len(vpos)) == tv('XbcDVisNPassUn'),
    '%d/%d vs %s/%s' % (len(vfit), len(vpos), tv('XbcDVisNFitUn'), tv('XbcDVisNPassUn')))
alo = min(abs(r['a_los']) for r in A_)
ahi = max(abs(r['a_los']) for r in A_)
rec('S9 |line-of-sight acceleration| range of the candidates outside the full mask = \\ZtALosLo--\\ZtALosHi',
    '%.2f' % alo == tv('ZtALosLo') and '%.2f' % ahi == tv('ZtALosHi'),
    '%.2f-%.2f vs %s-%s' % (alo, ahi, tv('ZtALosLo'), tv('ZtALosHi')))
t12 = [r for r in A_ if r['array'] == '12m' and r['T'] >= 5.25]
t7 = [r for r in A_ if r['array'] == '7m' and r['T'] >= 5.25]
rec('S10 12 m / 7 m candidates at T >= 5.25 outside the full mask = Table 3 (\\QaLvFiveQTwlLrgObs/SevLrgObs)',
    str(len(t12)) == tv('QaLvFiveQTwlLrgObs') and str(len(t7)) == tv('QaLvFiveQSevLrgObs'),
    '%d/%d vs %s/%s' % (len(t12), len(t7), tv('QaLvFiveQTwlLrgObs'), tv('QaLvFiveQSevLrgObs')))

# ---------------------------------------------------------------- common species from the frozen query
Q = json.load(gzip.open(os.path.join(XD, 'lines_query_s3.json.gz'), 'rt'))
if DRIVE == 2:                                   # the query of one row truncated above its frequency
    Q['targets'][1]['raw'] = [x for x in Q['targets'][1]['raw'] if x['f'] and x['f'] < Q['targets'][1]['f_star']]
QT = {(t['eb'], round(t['f_star'], 6)): t for t in Q['targets']}
HARV = json.load(open(os.path.join(HERE, 'r21inputs', 'r21_lines_harvest.json')))
DETECTED = {molecule(k) for k in HARV['species']}
SMALL = {sp for sp in DETECTED if n_atoms(sp) <= 6 and not rare_isotopologue(sp)}
missing = []
for r in ROWS:
    t = QT.get((r['eb'], round(r['f_star'], 6)))
    if t is None:
        missing.append('%s %s %.6f' % (r['star'], r['eb'], r['f_star']))
        r['common'] = None
        continue
    Lt = [x for x in lines_of(t, Q['eu_max_K']) if x['mol'] in SMALL]
    for x in Lt:
        x['dv'] = S.dv(r['f_star'], x['f'])
    cov = min(r['f_star'] - t['q_lo'], t['q_hi'] - r['f_star']) / r['f_star'] * S.C_KMS
    near = min(Lt, key=lambda x: abs(x['dv'])) if Lt else None
    r['common_any'] = None if near is None else dict(mol=near['mol'], qn=near['qn'], f=near['f'], dv=near['dv'])
    r['common'] = r['common_any'] if near is not None and abs(near['dv']) <= S.HALF else None
    r['query_cov_kms'] = cov
ck('S11 every row has a frozen line query covering +-50 km/s (run s3_splat_query.py for new rows)',
   not missing and all(r['query_cov_kms'] > 2 * S.HALF for r in ROWS if r.get('common_any') is not None or True),
   ('missing: ' + '; '.join(missing)) if missing else '%d rows' % len(ROWS))
if missing:
    print('FAILED: %s' % ' '.join(FAIL))
    sys.exit(1)
# the rows lines_r38 and F1 already examined give the same nearest common transition (same rule, older query)
L38 = json.load(open(os.path.join(HERE, 'lines_r38.json')))['rows']
CG = json.load(open(os.path.join(HERE, 'r41inputs', 'F1', 'cell_lines_F1.json')))
cmp_ = []
for x in L38:
    if x['group'] == 'lupus':
        continue
    fs = x['f_star']
    r = [y for y in ROWS if y['eb'] == x['eb'] and abs(y['f_star'] - fs) < 2e-5]
    if r:
        cmp_.append((x['eb'], x['nearest_small']['mol'], r[0]['common_any']['mol'],
                     abs(x['nearest_small']['dv'] - r[0]['common_any']['dv'])))
r = [y for y in ROWS if y['eb'] == CG['cell']['eb'] and abs(y['f_star'] - CG['cell']['f_star_GHz']) < 2e-5]
if r:
    cmp_.append((CG['cell']['eb'], CG['nearest_small']['mol'], r[0]['common_any']['mol'],
                 abs(CG['nearest_small']['dv'] - r[0]['common_any']['dv'])))
ok = bool(cmp_) and all(a == b and d < 0.5 for _, a, b, d in cmp_)
ck('S12 the nearest common transition agrees with lines_r38 / F1 on every row they share', ok,
   '%d rows; %s' % (len(cmp_), '; '.join('%s %s/%s %.2f' % c for c in cmp_ if not (c[1] == c[2] and c[3] < 0.5))))

if DRIVE is not None:
    print('drive %d: %s' % (DRIVE, 'FAILED' if FAIL else 'no check fired'))
    sys.exit(1 if FAIL else 2)

# ================================================================== macros
B = [r for r in ROWS if r['block'] == 'B']
SEC = [r for r in ROWS if r['block'] == 'S']
strong = max(A_, key=lambda r: r['T'])
import star_alias as sa  # noqa: E402


def sname(s, table=False):
    s = {'beta Pic': 'bet Pic'}.get(s, s)
    d = sa.designation(s)
    if table and len(d) > 16 and d.startswith('Gaia DR3 '):      # a Gaia-only designation on two lines
        d = '\\begin{tabular}[t]{@{}l@{}}Gaia DR3\\\\ %s\\end{tabular}' % d[len('Gaia DR3 '):]
    return d


WORD = {0: 'no', 1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine'}
m('SsNCand', len(cand), 'candidates at the stars of the main sample (one per spectrum with a group at T >= 5)')
m('SsNOutFull', nfull, 'of them outside the full mask')
m('SsNOutPre', npre, 'of them outside the pre-inspection mask')
m('SsNPreOnly', len(B), 'outside the pre-inspection mask only (the full mask attributes them)')
m('SsNPreOnlyWord', WORD.get(len(B), len(B)), 'the same in words')
m('SsPreOnlySpecies', ', '.join(sorted({re.sub(r'\(.*', '', r['full_line']) for r in B})) or 'none',
  'species of the full-mask lines that attribute them')
m('SsNSec', len(SEC), 'secondary peaks outside either mask')
m('SsNSecFull', len(secf), 'secondary peaks outside the full mask')
m('SsNSecPre', len(secp), 'secondary peaks outside the pre-inspection mask')
m('SsNTwoWin', len(two), 'spectral windows with two candidates outside the full mask')
m('SsNTwoWinWord', WORD.get(len(two), len(two)), 'the same in words')
m('SsNTwlFiveQ', len(t12), '12 m candidates outside the full mask at T >= 5.25')
m('SsNTwlFiveQPre', len([r for r in A_ + B if r['array'] == '12m' and r['T'] >= 5.25]),
  '12 m candidates outside the pre-inspection mask at T >= 5.25')
m('SsStrongT', '%.2f' % strong['T'], 'largest T of a candidate outside the full mask')
m('SsStrongStar', sname(strong['star']), 'its star')
m('SsALosLo', '%.2f' % alo, 'smallest |line-of-sight acceleration| of the candidates outside the full mask (m s^-2)')
m('SsALosHi', '%.2f' % ahi, 'largest (m s^-2)')
m('SsNRepTested', len(tested), 'candidates with a repeat reading in a separate session (Fig. 11)')
m('SsNRepTestedMain', len(tmain), 'of them in the main sample')
m('SsRepMaxFig', '%+.2f' % maxfig, 'largest repeat reading among them (Fig. 11)')
m('SsRepMaxAll', '%+.2f' % mx['T_rep'], 'largest repeat reading of any candidate in the table (incl. refresh)')
m('SsRepMaxAllStar', sname(mx['star']), 'its star')
m('SsNVisFit', len(vfit), 'candidates outside the full mask, read at the star as stored, with a visibility fit')
m('SsNVisPos', len(vpos), 'of them with a positive response at the star')
m('SsNCommonA', sum(1 for r in A_ if r['common']), 'candidates outside the full mask with a common-species '
  'transition within 50 km/s')
m('SsNCommonAll', sum(1 for r in ROWS if r['common']), 'rows of the table with a common-species transition within 50 km/s')
m('SsNRows', len(ROWS), 'rows of the candidate table')
m('SsFarKms', '{:,}'.format(int(FAR_KMS)).replace(',', '\\,'), 'a masked line farther than this (km/s) is printed as none')
m('SsQueryDate', min(t['query_date'] for t in Q['targets'])[:10], 'date of the frozen line query')

# ================================================================== the table
def fmt_eb(eb):
    return eb.replace('A002_', '').replace('_', '\\_')


def sgn(x, nd):
    s = '%+.*f' % (nd, x)
    if float(s) == 0:
        return '%.*f' % (nd, 0.0)
    return ('$-$' + s[1:]) if s.startswith('-') else s


def line_cell(r):
    if abs(r['full_dv']) > FAR_KMS:
        return 'none within %s' % '{:,}'.format(int(FAR_KMS)).replace(',', '\\,')
    return '%s, %s' % (r['full_tex'], sgn(r['full_dv'], 0))


def common_cell(r):
    c = r['common']
    return '--' if c is None else '%s, %s' % (mol_tex(c['mol']), sgn(c['dv'], 0))


def rep_cell(r):
    if r['T_rep'] is not None and r['rep_status'] in ('tested', 'refresh reading', 'reading (full mask attributes it)'):
        return sgn(r['T_rep'], 2)
    if r['rep_status'] == 'none':
        return 'none'
    return '--'


VISW = {'positive, point-like': 'point-like', 'positive, weaker than a point source': 'weaker',
        'no response at the star': 'none', 'not fitted': '--', 'point-like (baseline split)': 'point-like$^{s}$',
        'below point-source range': 'below$^{s}$', 'not tested': '--'}


def mark(r):
    s = ''
    if r['two']:
        s += '$^{\\dagger}$'
    if r['array'] == '12m' and r['T'] >= 5.25 and r['block'] in ('A', 'B'):
        s += '$^{\\ddagger}$'
    return s


HEAD = {'A': 'Candidates outside the full mask (main sample)',
        'B': 'Candidates outside the pre-inspection mask only',
        'S': 'Secondary peaks',
        'D': 'HD~14055 in additional observations'}
order = {'A': 0, 'B': 1, 'S': 2, 'D': 3}
ROWS.sort(key=lambda r: (order[r['block']], -r['T']))
lines = ['% GENERATED by s3_r42.py (round 4250) -- do not hand-edit.  Set in a table* at \\scriptsize.',
         '\\setlength{\\tabcolsep}{2.8pt}',
         '\\begin{tabular}{@{}llllrrrllll@{}}', '\\hline',
         'Star & Array & EB & $\\nu_\\star$ & $T$ & $\\dot\\nu$ & $a$ & Nearest masked line, & '
         'Common species, & $T_{\\rm rep}$ & Visibility \\\\',
         ' & & & (GHz) & & (Hz\\,s$^{-1}$) & (m\\,s$^{-2}$) & $\\Delta v$ (km\\,s$^{-1}$) & $\\Delta v$ (km\\,s$^{-1}$) & & \\\\',
         '\\hline']
cur = None
for r in ROWS:
    if r['block'] != cur:
        cur = r['block']
        if cur != 'A':
            lines.append('\\hline')
        lines.append('\\multicolumn{11}{@{}l}{\\emph{%s}} \\\\' % HEAD[cur])
    lines.append('%s%s & %s & %s & %.4f & %.2f & %s & %s & %s & %s & %s & %s \\\\' % (
        sname(r['star'], True), mark(r), r['array'].replace('m', '\\,m'), fmt_eb(r['eb']), r['f_star'], r['T'],
        sgn(r['drift'], 0), sgn(r['a_los'], 2), line_cell(r), common_cell(r), rep_cell(r), VISW[r['vis']]))
lines += ['\\hline', '\\end{tabular}']
OUTS = dict(tab=os.path.join(HERE, 'tab_candidates_r42.tex'),
            mac=os.path.join(HERE, 'numbers/survey_numbers_round4250.tex'),
            csv=os.path.join(HERE, 'candidates_r42.csv'), json=os.path.join(HERE, 's3_r42.json'))
if FAIL:
    print('FAILED: %s' % ' '.join(FAIL))
    sys.exit(1)
open(OUTS['tab'], 'w').write('\n'.join(lines) + '\n')
with open(OUTS['mac'], 'w') as fh:
    fh.write('%% GENERATED by s3_r42.py (round %d) -- do not hand-edit.%s\n'
             % (ROUND, '  P1 MODE: %s' % os.path.basename(P1) if P1 else ''))
    for k, (v, d) in M.items():
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, v, d))
COLS = ['block', 'kind', 'star', 'system', 'eb', 'array', 'basis', 'f_topo', 'f_star', 'T', 'drift', 'a_los',
        'full_line', 'full_dv', 'pre_line', 'pre_dv', 'out_full', 'out_pre', 'screened', 'common_mol', 'common_dv',
        'rep_status', 'T_rep', 'vis', 'two', 'drift_src']
with open(OUTS['csv'], 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(COLS)
    for r in ROWS:
        c = r['common'] or {}
        r2 = dict(r, common_mol=c.get('mol', ''), common_dv=('%.1f' % c['dv']) if c else '')
        w.writerow([('%.6f' % r2[k]) if k in ('f_topo', 'f_star') else
                    ('%.4f' % r2[k]) if k in ('T',) else
                    ('%.1f' % r2[k]) if k in ('drift', 'full_dv', 'pre_dv') else
                    ('%.3f' % r2[k]) if k == 'a_los' else
                    ('' if r2.get(k) is None else ('%.3f' % r2[k] if k == 'T_rep' else r2[k])) for k in COLS])
json.dump(dict(generator='s3_r42.py', round=ROUND, p1=P1, checks=LOG, macros=M,
               rows=[{k: v for k, v in r.items()} for r in ROWS]), open(OUTS['json'], 'w'), indent=1, default=str)
print('s3_r42: %d rows (A %d, B %d, S %d, D %d); %d macros; wrote %s' % (
    len(ROWS), len(A_), len(B), len(SEC), len(D_), len(M), ', '.join(os.path.basename(v) for v in OUTS.values())))
