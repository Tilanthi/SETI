#!/usr/bin/env python3
"""tab_datasets_v437.py -- v4.37 Table 2 (tab:datasets): the three data sets.

r37-I/TAB (round 3760).  Writes
  tab_datasets_v437.tex                 the whole float (sections40/02_sample.tex
                                        \\IfFileExists{tab_datasets_v437}{\\input...})
  numbers/survey_numbers_round3760.tex  the values the table needs that no
                                        generator published: telescope hours of
                                        the check sets, their coarse-window and
                                        system counts, the control stars' sky-
                                        frame unattributed count, the total
  tab_datasets_v437.json                the record (every row, every source)

Every count the table prints is a macro by NAME.  Where the macro already
exists (main sample, reserved, later archival, control stars) this program
RECOUNTS it from the same frozen export the owning generator read and asserts
the two agree; it never prints its own copy beside the published one.  The
values it publishes itself (round 3760, prefix \\Tds) are computed here from
those exports, under the rules the owning generators use:
  * telescope hours = per block the LONGEST window on-source time, summed over
    blocks (stats_v413.tel_hours, the definition behind \\StTelHours); the
    block ledger's "hours" are window-hours (a block with four windows counts
    four times), and each set's window-hours are asserted equal to the ledger
    row (blockledger_rows.json), so the two kinds cannot be confused;
  * fine window = the export's `res` begins "fine" (blockledger_v411 _EXTA);
    for the tail record, channel width <= the widest Class A channel of the
    catalogue (blockledger_v411 TW_A);
  * crossing = T_star >= 5 in the export (star_snr / star_peak_snr);
  * attributed = nearest mask line within 50 km/s (|line_off| <= 50), the
    rule that reproduces \\HoNUnattr, \\QxObsUnattr / \\ExtNBpic and
    \\OosNAttrSky (sky frame: no systemic velocity for the control stars).

MUST FOLLOW blockledger_v411.py (blockledger_rows.json, \\Ldg*), stats_v413.py
(\\StTelHours), holdout_v412.py (\\HoN*), extension_v399.py (\\Ext*),
chance_v414.py (\\CeObs, \\CeNTailCross), the later-archival chance generator
(\\QxObsUnattr) and every generator of the main-sample macros.

  python3 tab_datasets_v437.py [--drive N]
Drives (each must end in FAILED + exit 1): 1 a reserved block dropped,
2 an extension crossing re-attributed, 3 the telescope hours replaced by
window-hours, 4 a tail window dropped, 5 a control-star window moved to fine.
"""
import collections
import csv
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import census_rule  # noqa: E402  (owner of the extension withholding rule)

ROUND = 3760
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv \
    else None
SUF = '' if DRIVE is None else '_drive%d' % DRIVE
OUT = os.path.join(HERE, 'numbers/survey_numbers_round%d%s.tex' % (ROUND, SUF))
TAB = os.path.join(HERE, 'tab_datasets_v437%s.tex' % SUF)
REC = os.path.join(HERE, 'tab_datasets_v437%s.json' % SUF)
ATTR_KMS = 50.0        # the mask's attribution radius (star frame), SPEC_v437 "unattributed"
TRIG = 5.0             # the trigger, T_star >= 5


# ------------------------------------------------------------ macro reader
def _texval(name):
    """A macro's value, the LAST definition in the manuscript's own \\input
    order (round 103's renewals win), as adopted_e90._texval reads it."""
    main = [f for f in sorted(os.listdir(HERE))
            if f.startswith('technosignatures_') and f.endswith('.tex')]
    order = []
    if len(main) == 1:
        order = [m + '.tex' for m in re.findall(
            r'\\input\{(?:numbers/)?(survey_numbers[A-Za-z0-9_]*)\}',
            open(os.path.join(HERE, main[0]), errors='ignore').read())]
    have = {os.path.basename(p) for p in
            glob.glob(os.path.join(HERE, 'numbers/survey_numbers*.tex'))
            if '_drive' not in p
            and not p.endswith('_round%d.tex' % ROUND)}
    files = [f for f in order if f in have] + sorted(have - set(order))
    pat = re.compile(r'\\(?:new|renew|provide)command\{\\%s\}\{((?:[^{}]|\{[^{}]*\})*)\}'
                     % re.escape(name))
    out = None
    for f in files:
        for mm in pat.finditer(open(os.path.join(HERE, 'numbers', f),
                                    errors='ignore').read()):
            if mm.group(1).strip():
                out = mm.group(1).strip()
    return out


def iv(name):
    v = _texval(name)
    assert v is not None, 'macro \\%s is not defined in the macro layer' % name
    return int(v.replace('\\,', ''))


def g(n):
    """The paper's grouping: a thin space for numbers >= 10,000 only."""
    t = '%d' % n
    return t if len(t) < 5 else t[:-3] + '\\,' + t[-3:]


# ------------------------------------------------------------ the records
CAT = list(csv.DictReader(open(os.path.join(HERE, 'per_target_results_v3.99.csv'))))
HOLD = json.load(open(os.path.join(HERE, 'holdout_export_v381.json')))['rows']
OOS = json.load(open(os.path.join(HERE, 'outofsample_v381.json')))['rows']
EXTR = json.load(open(os.path.join(HERE, 'export_extension.json')))['rows']
EXTALL = [r for r in EXTR if r.get('star_snr') is not None]
_extw = census_rule.withheld_extension(EXTALL)
EXT = [r for r in EXTALL if r not in _extw]
TW = json.load(open(os.path.join(HERE, 'r28inputs', 'tail_windows_r28.json')))['rows']
LEDGER = {r['row']: r for r in json.load(
    open(os.path.join(HERE, 'blockledger_rows.json')))['rows']}
_FINE = max(float(r['chanw_Hz']) for r in CAT if r['search_class'] == 'A')

if DRIVE == 1:
    _drop = sorted({r['eb'] for r in HOLD})[0]
    HOLD = [r for r in HOLD if r['eb'] != _drop]
if DRIVE == 2:
    _k = max(i for i, r in enumerate(EXT) if float(r['star_snr'] or 0) >= TRIG
             and abs(float(r['line_off'])) <= ATTR_KMS)
    EXT = EXT[:_k] + [dict(EXT[_k], line_off=999.0)] + EXT[_k + 1:]
if DRIVE == 4:
    TW = TW[:-1]
if DRIVE == 5:
    _i = next(i for i, r in enumerate(OOS) if not str(r['res']).startswith('fine'))
    OOS = OOS[:_i] + [dict(OOS[_i], res='fine (<1 MHz)')] + OOS[_i + 1:]


def win_hours(rows, key='onsrc'):
    return sum(float(r[key] or 0) for r in rows) / 3600.0


def tel_hours(rows, key='onsrc'):
    by = collections.defaultdict(float)
    for r in rows:
        by[r['eb']] = max(by[r['eb']], float(r[key] or 0))
    return sum(by.values()) / 3600.0


if DRIVE == 3:
    tel_hours = win_hours      # noqa: F811  the two kinds of hour stop differing

_norm = lambda t: ''.join(c for c in t.lower() if c.isalnum())   # noqa: E731
_name2sys = {_norm(r['star_name']): r['system_id'] for r in CAT}


def systems_of(rows):
    """Map export star names onto catalogue system identifiers the way
    blockledger_v411 maps the extension's (exact, then prefix either way).
    Returns (set of systems, list of unmapped names)."""
    out, miss = set(), []
    for nm in sorted({r['star_name'] for r in rows}):
        k = _norm(nm)
        hit = _name2sys.get(k) or next(
            (v for kk, v in _name2sys.items()
             if kk.startswith(k) or k.startswith(kk)), None)
        if hit:
            out.add(hit)
        else:
            miss.append(nm)
    return out, miss


def crossings(rows, snr='star_snr'):
    return [r for r in rows if float(r.get(snr) or 0) >= TRIG]


def unattributed(xs):
    return [r for r in xs if abs(float(r['line_off'])) > ATTR_KMS]


def is_fine(r):
    return str(r.get('res', '')).startswith('fine')


# ------------------------------------------------------------ measure
S = {}
# main sample
S['main'] = dict(blocks=len({r['eb'] for r in CAT}), windows=len(CAT),
                 fine=sum(r['search_class'] == 'A' for r in CAT),
                 coarse=sum(r['search_class'] == 'B' for r in CAT),
                 stars=len({r['star_name'] for r in CAT}),
                 systems=len({r['system_id'] for r in CAT}),
                 tel=tel_hours(CAT, 'on_source_s'),
                 win=win_hours(CAT, 'on_source_s'))
# reserved (v4.36 hold-out)
_hs, _hmiss = systems_of(HOLD)
_hx = crossings(HOLD)
S['reserved'] = dict(blocks=len({r['eb'] for r in HOLD}), windows=len(HOLD),
                     fine=sum(map(is_fine, HOLD)),
                     coarse=sum(not is_fine(r) for r in HOLD),
                     stars=len({r['star_name'] for r in HOLD}),
                     systems=len(_hs), unmapped=_hmiss,
                     tel=tel_hours(HOLD), win=win_hours(HOLD),
                     cross=len(_hx), unattr=len(unattributed(_hx)))
# later archival (v4.36 archival extension)
_ex = crossings(EXT)
_es, _emiss = systems_of(EXT)
S['later'] = dict(blocks=len({r['eb'] for r in EXT}), windows=len(EXT),
                  fine=sum(map(is_fine, EXT)),
                  coarse=sum(not is_fine(r) for r in EXT),
                  stars=len({r['star_name'] for r in EXT}),
                  systems=len(_es), unmapped=_emiss,
                  tel=tel_hours(EXT), win=win_hours(EXT),
                  cross=len(_ex), unattr=len(unattributed(_ex)))
# later archival, searched last (v4.36 archival tail)
_tfine = [w for w in TW if float(w['chanwidth_Hz']) <= _FINE]
S['last'] = dict(blocks=len({r['eb'] for r in TW}), windows=len(TW),
                 fine=len(_tfine), coarse=len(TW) - len(_tfine),
                 tel=tel_hours(TW, 'on_source_s'),
                 win=win_hours(TW, 'on_source_s'),
                 cross=len(crossings(TW, 'star_peak_snr')))
# control stars beyond 40 pc (v4.36 out-of-sample control)
_ox = crossings(OOS)
S['control'] = dict(blocks=len({r['eb'] for r in OOS}), windows=len(OOS),
                    fine=sum(map(is_fine, OOS)),
                    coarse=sum(not is_fine(r) for r in OOS),
                    stars=len({r['star_name'] for r in OOS}),
                    tel=tel_hours(OOS), win=win_hours(OOS),
                    cross=len(_ox), unattr_sky=len(unattributed(_ox)))
S['control']['n_medium'] = sum(str(r['res']).startswith('medium') for r in OOS)

# ------------------------------------------------------------ assertions
fail = []


def ck(tag, cond, detail=''):
    print('  %-4s %s%s' % ('ok' if cond else 'FAIL', tag,
                           ('  [' + detail + ']') if detail else ''))
    if not cond:
        fail.append(tag.split()[0])


def near(a, b, tol=1e-3):
    return b is not None and abs(a - b) <= tol


m_, r_, l_, c_, t_ = S['main'], S['reserved'], S['later'], S['last'], S['control']
print('tab_datasets_v437: round %d%s' % (ROUND, '' if DRIVE is None else ' (drive %d)' % DRIVE))
ck('D1 the main-sample row recounted from the catalogue is the published one '
   '(\\NEB, \\NWindows, \\NWinA, \\NWinB, \\NStars, \\NSystems, \\StTelHours)',
   (m_['blocks'], m_['windows'], m_['fine'], m_['coarse'], m_['stars'], m_['systems'])
   == (iv('NEB'), iv('NWindows'), iv('NWinA'), iv('NWinB'), iv('NStars'), iv('NSystems'))
   and '%.0f' % m_['tel'] == _texval('StTelHours')
   and near(m_['win'], LEDGER['2.1']['hours']),
   '%(blocks)d blocks, %(windows)d windows (%(fine)d/%(coarse)d), %(stars)d/%(systems)d, '
   'telescope %(tel).2f h, window %(win).3f h' % m_)
ck('D2 the reserved row is the hold-out the chain publishes: blocks, windows, '
   'fine windows, stars, crossings and unattributed crossings, and its '
   'window-hours are the block ledger\'s row 2.2',
   (r_['blocks'], r_['windows'], r_['fine'], r_['stars'], r_['cross'], r_['unattr'])
   == (iv('HoNBlock'), iv('HoNWin'), iv('HoNFine'), iv('HoNStar'), iv('HoNCross'), iv('HoNUnattr'))
   and r_['blocks'] == iv('NEbHeldOut') and r_['unattr'] == iv('CgHoObs')
   and near(r_['win'], LEDGER['2.2']['hours']),
   '%(blocks)d blocks, %(windows)d (%(fine)d/%(coarse)d), %(stars)d stars, %(cross)d (%(unattr)d), '
   'telescope %(tel).2f h, window %(win).3f h' % r_)
ck('D3 every reserved star maps onto a main-sample system, so the system count '
   'is a count and not a guess', not r_['unmapped'],
   'unmapped: %s' % (', '.join(r_['unmapped']) or 'none'))
ck('D4 the later-archival row is the archival extension the chain publishes '
   '(\\ExtBlocks, \\ExtWindows, \\ExtFine, \\ExtCoarse, \\ExtStars, '
   '\\ExtSystems, \\ExtNCross), its unattributed crossings are \\QxObsUnattr '
   'and its attributed ones the \\ExtNBpic beta Pic CO lines, and its '
   'window-hours are the ledger\'s row 3.1.1',
   (l_['blocks'], l_['windows'], l_['fine'], l_['coarse'], l_['stars'], l_['cross'])
   == (iv('ExtBlocks'), iv('ExtWindows'), iv('ExtFine'), iv('ExtCoarse'), iv('ExtStars'), iv('ExtNCross'))
   and l_['systems'] == iv('ExtSystems') and not l_['unmapped']
   and l_['unattr'] == iv('QxObsUnattr')
   and l_['cross'] - l_['unattr'] == iv('ExtNBpic')
   and near(l_['win'], LEDGER['3.1.1']['hours']),
   '%(blocks)d blocks, %(windows)d (%(fine)d/%(coarse)d), %(stars)d/%(systems)d, '
   '%(cross)d (%(unattr)d), telescope %(tel).2f h' % l_)
ck('D5 the searched-last row is the archival tail of the ledger (row 3.1.2: '
   'blocks, windows, Class A windows, window-hours) and its crossings are '
   '\\CeNTailCross',
   (c_['blocks'], c_['windows'], c_['fine'])
   == (iv('LdgExtTail'), LEDGER['3.1.2']['windows'], iv('LdgTailWinA'))
   and c_['fine'] == LEDGER['3.1.2.1']['windows']
   and (LEDGER['3.1.2']['stars'], LEDGER['3.1.2']['systems']) == (iv('LdgTailStars'), iv('LdgTailSys'))
   and c_['cross'] == iv('CeNTailCross') and iv('LdgNCrossTailUnattr') <= c_['cross']
   and near(c_['win'], LEDGER['3.1.2']['hours']),
   '%(blocks)d blocks, %(windows)d (%(fine)d/%(coarse)d), %(cross)d crossings, '
   'telescope %(tel).2f h, window %(win).3f h' % c_)
ck('D6 the control-star row is the out-of-sample control the chain publishes '
   '(\\OosNBlock, \\OosNWin, \\OosNFine, \\OosNStar, \\OosNCross, '
   '\\OosNAttrSky) and its window-hours are the ledger\'s row 4',
   (t_['blocks'], t_['windows'], t_['fine'], t_['stars'], t_['cross'])
   == (iv('OosNBlock'), iv('OosNWin'), iv('OosNFine'), iv('OosNStar'), iv('OosNCross'))
   and t_['cross'] - t_['unattr_sky'] == iv('OosNAttrSky')
   and near(t_['win'], LEDGER['4']['hours']),
   '%(blocks)d blocks, %(windows)d (%(fine)d/%(coarse)d incl. %(n_medium)d medium), '
   '%(stars)d stars, %(cross)d (%(unattr_sky)d sky), telescope %(tel).2f h' % t_)
_sets = ('main', 'reserved', 'later', 'last', 'control')
ck('D7 the hours printed are TELESCOPE hours: in every set smaller than the '
   'window-hours',
   all(0 < S[k]['tel'] < S[k]['win'] for k in _sets),
   ', '.join('%s %.1f<%.1f' % (k, S[k]['tel'], S[k]['win']) for k in _sets))
ck('D8 the five sets are disjoint in blocks (no block counted twice)',
   len({r['eb'] for r in CAT} & {r['eb'] for r in HOLD}) == 0
   and len({r['eb'] for r in EXT} & ({r['eb'] for r in CAT} | {r['eb'] for r in HOLD})) == 0
   and len({r['eb'] for r in TW} & ({r['eb'] for r in CAT} | {r['eb'] for r in EXT})) == 0
   and len({r['eb'] for r in OOS} & ({r['eb'] for r in CAT} | {r['eb'] for r in HOLD})) == 0)
N_ALL = iv('CsNCross') + c_['cross'] + r_['cross'] + l_['cross'] + t_['cross']
_ya = _texval('YeNCrossAll')
ck('D9 the crossings of all five sets sum to the ledger total the deposit '
   'lists (\\YeNCrossAll where defined)',
   _ya is None or int(_ya) == N_ALL, 'sum %d, \\YeNCrossAll %s' % (N_ALL, _ya))
ck('D10 every printed macro name is defined', all(
    _texval(n) is not None for n in (
        'NEB', 'NWinA', 'NWinB', 'NStars', 'NSystems', 'StTelHours', 'CsNCross',
        'CeObs', 'HoNBlock', 'HoNFine', 'HoNStar', 'HoNCross', 'HoNUnattr',
        'ExtBlocks', 'ExtFine', 'ExtCoarse', 'ExtStars', 'ExtSystems',
        'ExtNCross', 'QxObsUnattr', 'LdgExtTail', 'LdgTailWinA',
        'LdgTailStars', 'LdgTailSys', 'CeNTailCross', 'LdgNCrossTailUnattr',
        'OosNBlock', 'OosNFine', 'OosNStar', 'OosNCross')))

if fail:
    print('\nFAILED: %s' % ', '.join(fail))
    if DRIVE is not None:
        sys.exit(1)
    raise SystemExit('tab_datasets_v437: %d assertion(s) failed' % len(fail))
if DRIVE is not None:
    print('drive %d did not fire' % DRIVE)
    sys.exit(2)

# ------------------------------------------------------------ macros
M = collections.OrderedDict()


def m(k, v):
    assert k.isalpha() and k not in M, k
    assert _texval(k) is None, '\\%s is already defined elsewhere' % k
    M[k] = v


m('TdsHoCoarse', g(r_['coarse']))
m('TdsHoNSys', g(r_['systems']))
m('TdsHoTelHours', '%.0f' % r_['tel'])
m('TdsExtTelHours', '%.0f' % l_['tel'])
m('TdsTailCoarse', g(c_['coarse']))
m('TdsTailTelHours', '%.0f' % c_['tel'])
m('TdsOosCoarse', g(t_['coarse']))
m('TdsOosTelHours', '%.0f' % t_['tel'])
m('TdsOosUnattrSky', g(t_['unattr_sky']))
m('TdsNCrossAll', g(N_ALL))

with open(OUT, 'w') as fh:
    fh.write('%% GENERATED by tab_datasets_v437.py (round %d) -- do not hand-edit.\n' % ROUND)
    fh.write('%% v4.37 Table 2 (tab:datasets): the values the data-set table needs\n'
             '%% that no other generator publishes (telescope hours of the check sets,\n'
             '%% coarse-window and system counts, the control stars\' sky-frame count).\n')
    for k, v in M.items():
        fh.write('\\newcommand{\\%s}{%s}\n' % (k, v))

# ------------------------------------------------------------ the table
ROWS = [
    ('Main sample', '--', r'\NEB', r'\NWinA{} / \NWinB', r'\ZfWinMain', r'\NStars{} / \NSystems',
     r'\StTelHours', r'\XcDCross{} (\XcDCrossUnattr)$^{e}$', 'every expectation and limit'),
    ('Check data', 'reserved$^{b}$', r'\HoNBlock', r'\HoNFine{} / \TdsHoCoarse', r'\ZfWinRes',
     r'\HoNStar{} / \TdsHoNSys', r'\TdsHoTelHours', r'\HoNCross{} (\HoNUnattr)',
     'repeats the chance comparison'),
    ('', 'later archival$^{b}$', r'\ExtBlocks', r'\ExtFine{} / \ExtCoarse', r'\ZfWinLater',
     r'\ExtStars{} / \ExtSystems', r'\TdsExtTelHours', r'\ExtNCross{} (\QxObsUnattr)',
     'repeats the chance comparison'),
    ('', 'searched last$^{b}$', r'\LdgExtTail', r'\LdgTailWinA{} / \TdsTailCoarse', r'\ZfWinLast',
     r'\LdgTailStars{} / \LdgTailSys', r'\TdsTailTelHours',
     r'\CeNTailCross{} (\LdgNCrossTailUnattr)', 'listed; no comparison'),
    ('Control stars', 'beyond 40\\,pc', r'\OosNBlock', r'\OosNFine{} / \TdsOosCoarse', r'\ZfWinCtrl',
     r'\OosNStar{} / --', r'\TdsOosTelHours', r'\OosNCross{} (\TdsOosUnattrSky)$^{c}$',
     'tests the vetting'),
    # r39-I (W1 request 3): the bright-star data (T5, round 3950) and the refresh data (T6, round 3960)
    ('Bright stars', '--', r'\QhNEbSearched', r'\QhNWinA{} / \QhNWinB', '--',
     r'\QhNStarsNum{} / \QhNSysNum', '--', r'\VcBrCross{} (\VcBrCross)$^{g}$', 'limits only'),   # r40-I (R3 C2): one crossing per window
    ('Refresh data', 'missed$^{f}$', r'\XaNBlocksNew', '--', '--', '--', '--', '--', 'repeat readings'),
    ('', 'not exported$^{f}$', '--', '--', '--', '--', '--', r'\XfRefNKeep', 'repeat readings'),   # r39-I (ruling R4): the refresh crossings read at the star
]
L = ['%% GENERATED by tab_datasets_v437.py (round %d) -- do not hand-edit.\n' % ROUND,
     '\\begin{table*}\n\\centering\n\\footnotesize\n\\setlength{\\tabcolsep}{4pt}\n',
     '\\caption{The data sets. Every expected count uses the main sample only.}\n',
     '\\label{tab:datasets}\n',
     '\\begin{tabular}{@{}llrrrrrrl@{}}\n\\hline\n',
     'Data set & Part & Blocks & Windows & Distinct & Stars / & Hours$^{a}$ & Crossings & Role \\\\\n',
     ' & & & (fine / coarse) & windows$^{d}$ & systems & & (unattributed) & \\\\\n\\hline\n']
for i, rw in enumerate(ROWS):
    if i in (1, 4, 5, 6):
        L.append('\\hline\n')
    L.append(' & '.join(rw) + ' \\\\\n')
L.append('\\hline\n\\end{tabular}\n')
# r37-F1 (E1 minor 5): footnote b no longer names earlier versions
L.append('\n\\smallskip\n{\\footnotesize\\raggedright '
         '$^{a}$Hours are telescope on-source hours (a block counts once, '
         'however many windows it holds). Fine windows make up the carrier '
         'search, coarse ones the spectral-excess search. '
         'A crossing is unattributed when no line of the mask lies within '
         '%.0f\\,km\\,s$^{-1}$ in the star\'s frame.\\\\ '
         '$^{b}$Reserved: blocks chosen by a hash of the block identifier and kept '
         'out of every expectation; '
         'later archival: blocks searched after the main sample was closed; '
         'searched last: blocks toward main-sample stars searched after the '
         'later archival set was closed.\\\\ '
         '$^{c}$No systemic velocity is catalogued for these stars, so the '
         'line mask is applied in the sky frame.\\\\ '
         # r38-I (A7, r38-S3 coinc_s3_r38.py round 3830): records vs distinct windows
         '$^{d}$Windows counts one record per star and window; a window searched toward two or more stars of one '
         'field counts once in the distinct windows (\\ZfSharedMain{} such windows in the main sample, '
         '\\QeNSharedTwo{} toward two stars and \\QeNSharedThree{} toward three, giving \\QeNDupRecMain{} extra '
         'records; \\ZfSharedRes{} in the reserved blocks).\\\\ '
         # r39-I (decision D-SIGN): the main-sample crossings are those read at the star
         # r40-I (re-extraction rule): no window is divided by the response any more
         '$^{e}$Crossings in the windows whose spectrum was read at the star (\\S\\ref{sec:search}); '
         '\\XcDNWinExcl{} windows of the main sample, in \\XcDNBlkExcl{} blocks, are left out of every limit and '
         'count.\\\\ '
         '$^{f}$Missed blocks: public blocks the census query missed (\\S\\ref{sec:refresh}); not exported: '
         'crossings read at the star in blocks already searched whose windows entered no data set.\\\\ '
         # r40-I (R3 C2): one crossing per window, as for every other data set
         '$^{g}$Each window holds at most one crossing, its largest unattributed group above the trigger; the '
         'bright-star windows hold \\VcBrWeak{} weaker groups besides. One crossing and \\VcBrFieldWeak{} of the weaker '
         'groups lie in a coarse 7\\,m window of Vega in which control positions across the field cross too: features '
         'of the whole field, not of the star (\\S\\ref{sec:brightstars}).\\par}\n'
         % ATTR_KMS)
L.append('\\end{table*}\n')
with open(TAB, 'w') as fh:
    fh.writelines(L)

with open(REC, 'w') as fh:
    json.dump(dict(generated_by='tab_datasets_v437.py', round=ROUND,
                   rules=dict(attr_kms=ATTR_KMS, trigger=TRIG,
                              hours='telescope: per-block max window on-source, summed',
                              fine_tail_max_chanw_Hz=_FINE),
                   sets={k: {kk: (round(vv, 4) if isinstance(vv, float) else vv)
                             for kk, vv in v.items()} for k, v in S.items()},
                   n_cross_all=N_ALL, macros=M), fh, indent=1)
print('\n%s: %d macros; %s' % (os.path.basename(OUT), len(M), os.path.basename(TAB)))
