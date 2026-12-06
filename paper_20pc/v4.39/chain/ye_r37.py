#!/usr/bin/env python3
r"""ye_r37.py -- round 3750 (r37-I/A5): the \Ye... macros of the v4.37 text, Table tab:lupus
(tab_lupus_v437.tex), Table tab:pairs (tab_pairs_v437.tex) and three deposit inputs.

Referee items (round 37): C8 / Glenn A5 (the Lupus star renamed Gaia DR3 6015967739554000768; radial-velocity
interval of its four unattributed crossings; the +-50 km/s mask half-width = Keplerian + RV margin), C12 (CH3OH /
DCO+ / N2H+ near every unattributed crossing), C7 (blocks on the delivered calibration), C5 (one beam-agreement
value), C10 (kappa and rho_1 to enough figures), C11 (the daggered limits), C15 (16 supported attributed crossings
by route), C13 (every crossing of every searched set, with its set).  DECISIONS_r37 D5.

WHAT IS COMPUTED HERE (live, from the chain's own records) and WHAT IS READ FROZEN (r37inputs/A5/):
  live   the name (\BkAlmaGaia, bookkeep_r13's checked Gaia record) + star_alias.RENAME agreement;
         every crossing of every set (ledger.json, r11inputs/events/cross_holdout.json + maskframe_v411,
         export_extension.json, r11inputs/events/cross_oos.json -- the A5 crossings_a5.py recipe);
         the RV intervals (maskcat_v412.MASK, \MaskHalfKms, the frame chain's barycentric frequencies);
         the CH3OH/DCO+/N2H+ offsets (against the FROZEN Splatalogue query of A5);
         kappa, rho and the rho groups (sens_r11.json, inject_r29.json; kappa*rho_1 == \IjFacNOne);
         the daggered systems and the own-point median/count (sens_r28_systems.csv, posflag_r31);
         the supported attributed crossings (linesupport_r18.json);
         the Lupus table (jx_r35.json fits, the compactness cut \YdVisRhoInjLo of round 3740).
  frozen the Splatalogue query (splat_ch3oh_frozen_a5.json), the beam comparison (beam_agree_a5.json:
         pbgate_v408.airy_casa against the Gaussian; asserted against \BmCensusWorstPct), the delivered-
         calibration record (calib_*_a5.*, built by A5 from the deposit's recalibration tables and
         r29inputs/reflag/reflag_decl_r29.json), and A5's own outputs for comparison (crossings_all_a5.csv,
         rv_intervals_a5.json, ch3oh_summary_a5.json, daggers_a5.json, support_a5.json).

Assertions (E1..E14; each drivable with --drive N, which writes nothing and must print FAILED):
  E1  the printed name is star_alias.display() of the archive name, and = 'Gaia DR3 ' + \BkAlmaGaia
  E2  the crossings re-assembled here are A5's 75 (set, eb, frequency), and the census+tail ones are the
      ledger's \EvNCrossRaw rows
  E3  the RV intervals re-computed here equal A5's (to 0.05 km/s), and the overall interval contains 0
  E4  the margin is \MaskHalfKms - \EcKepVKms and positive
  E5  the CH3OH/DCO+/N2H+ counts re-computed here equal A5's
  E6  kappa (3 d.p.) x rho_1 (4 d.p.) prints \IjFacNOne; the rho groups sum to \IjNWinA windows (Class A)
  E7  the beam value is \BmCensusWorstPct rounded, and the 12 m worst case is that census window's
  E8  the daggered systems all use the class factor (frozen A5 check), and the adopted-factor count at 1e15 W
      reproduces \NSysEfifteen
  E9  supported crossings by route from linesupport_r18.json, and their sum over exclusive routes = supported
  E10 the delivered-calibration record names every census/tail crossing block once, consistently
  E11 the Lupus table rows are the four unattributed crossings + the attributed one; rho min/max print the
      A4 values \YdLupRhoLo/\YdLupRhoHi and the compact count \YdLupNCompact, and no rho lies within 0.005 of
      the cut (so the yes/no does not depend on the cut's rounding)
  E12 tab_pairs_v437 carries no archive designation of the Lupus star (no 'J1537', no 'ALMA J')
  E13 no deposit cell carries TeX
  E14 the round file defines every \Ye macro of A5's proposal (macros_A5.json) and nothing else \Ye

    python3 ye_r37.py [--drive N]
"""
import csv
import glob
import json
import math
import os
import re
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
sys.path.insert(0, HERE)
ROUND = 3750
IN = os.path.join(HERE, 'r37inputs', 'A5')
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else None
C = 299792.458
TRIG = 5.0
ALMA = 'ALMA J153702653-33192492'

import star_alias  # noqa: E402
import maskcat_v412 as mc  # noqa: E402
import maskframe_v411 as mf  # noqa: E402
import posflag_r31  # noqa: E402

OUT, FAIL, WARN = {}, [], []


def m(k, v):
    assert k.startswith('Ye') and k.isalpha() and k not in OUT, k
    OUT[k] = v


def ck(name, cond, detail=''):
    print('%s %s  [%s]' % ('ok  ' if cond else 'FAIL', name, detail))
    if not cond:
        FAIL.append(name.split()[0])


def J(f):
    return json.load(open(os.path.join(IN, f)))


# ------------------------------------------------------------------ the macro layer
_MAC = re.compile(r'\\(?:providecommand|renewcommand|newcommand)\{?\\([A-Za-z]+)\}?\{((?:[^{}]|\{[^{}]*\})*)\}')


def _layer():
    main = sorted(f for f in os.listdir(HERE) if re.match(r'technosignatures_40pc_v[\d.]+\.tex$', f))
    assert len(main) == 1, main
    out = {}
    for ln in open(main[0], errors='ignore'):
        if ln.lstrip().startswith('%'):
            continue
        mm = re.match(r'\s*\\input\{(?:numbers/)?(survey_numbers[A-Za-z0-9_]*)\}', ln)
        if mm and not mm.group(1).endswith('_round%d' % ROUND):
            p = os.path.join(HERE, 'numbers', mm.group(1) + '.tex')
            if os.path.exists(p):
                for l2 in open(p, errors='ignore'):
                    for nm, vv in _MAC.findall(l2):
                        out[nm] = vv.strip()
    return out


LAYER = _layer()


def tv(name):
    return LAYER[name]


def tv_round(name, rnd):
    """A macro of a round this generator FOLLOWS in make_v437.sh (round 3740, A4).  ★ Until the A4 branch is
    merged the value exists only in the writers' draft file (numbers/survey_numbers_round37draft.tex); it is
    read from there with a WARNING, and the draft is deleted at integration, so the fallback cannot survive into
    the record build."""
    if name in LAYER:
        return LAYER[name]
    p = os.path.join(HERE, 'numbers/survey_numbers_round37draft.tex')
    if os.path.exists(p):
        for ln in open(p, errors='ignore'):
            for nm, vv in _MAC.findall(ln):
                if nm == name:
                    WARN.append('%s read from the DRAFT file (round %d not in the layer)' % (name, rnd))
                    return vv.strip()
    raise KeyError('%s (round %d) is not defined: ye_r37.py MUST FOLLOW the round-%d generator' % (name, rnd, rnd))


def sgn(x, fmt='%.0f'):
    s = fmt % abs(x)
    if float(s) == 0:
        return s
    return ('$+$' if x > 0 else '$-$') + s


_MARKER = re.compile(r'^(?:NAME|V\s*star|V\*|\*\*|\*)\s+')


def plain(n):
    """the name the article prints, as plain text (deposit)"""
    return star_alias.designation(_MARKER.sub('', str(n)), tex=False)


# =========================================================== 1 the name (E1)
GID = tv('BkAlmaGaia')
_disp = star_alias.display(ALMA)
if DRIVE == 1:
    _disp = 'ALMA J153702653-33192492'
ck('E1 the printed name is star_alias.display(archive name) = Gaia DR3 + bookkeep_r13 source id',
   _disp == 'Gaia DR3 %s' % GID and star_alias.canon(ALMA) == ALMA
   and star_alias.designation(ALMA, tex=False) == _disp,
   '%s / Gaia DR3 %s' % (_disp, GID))
if FAIL:                                   # nothing below is meaningful without the name
    print('\nFAILED: %s' % '; '.join(FAIL))
    raise SystemExit(1)
m('YeLupName', _disp.replace(' ', '~'))
m('YeLupTab', '\\shortstack[l]{%s\\\\%s}' % (' '.join(_disp.split(' ')[:2]), _disp.split(' ')[2]))

# =========================================================== 2 every crossing of every set (E2)
EV = os.path.join(HERE, 'r11inputs', 'events')
LED = json.load(open('ledger.json'))['rows']
_cat = [ln for ln in open('si_catalogue.txt') if not ln.startswith('#')]
_hdr = _cat[0].rstrip('\n').split('\t')
_ie = _hdr.index('eb')
_CATEB = {ln.rstrip('\n').split('\t')[_ie] for ln in _cat[1:]}
X = []
for r in LED:
    fr = r['frame']
    X.append(dict(set='archival tail' if r['eb'] not in _CATEB else 'primary census',
                  star=r['star'], eb=r['eb'], nu_topo=fr['f_topo'], v_bary=fr['v_bary'], v_sys=fr['v_sys'],
                  nu_star=r['freq_stellar'], tstar=r['tstar'], attributed=bool(r['attributed']),
                  mask_line=r['line'], mask_dv=r['dv_stellar']))
for c in json.load(open(os.path.join(EV, 'cross_holdout.json'))):
    vc, vs = mf.holdout_inputs(c)
    att, line, dv, _note = mf.crossing_attributed(c['freq_GHz'], vc, vs)
    _fb, fs = mf.to_stellar(c['freq_GHz'], vc, vs)
    X.append(dict(set='reserved hold-out', star=c['star'], eb=c['eb'], nu_topo=c['freq_GHz'], v_bary=vc,
                  v_sys=vs, nu_star=fs, tstar=c.get('tstar') or c.get('snr'), attributed=bool(att),
                  mask_line=line, mask_dv=dv))
EXTEXP = json.load(open('export_extension.json'))['rows']
_all = {r['eb'] for r in EXTEXP if r.get('star_snr') is not None}
_eps = {r['eb'] for r in EXTEXP if r['star_name'] == 'eps Eri' and int(r.get('band') or 0) == 6}
_REST = {k: v[0] for k, v in mf.TRANS.items() if mf.species(k) not in mf.NOTED_SPECIES}
for r in EXTEXP:
    if r['eb'] not in (_all - _eps) or r.get('star_snr') is None or float(r['star_snr']) < TRIG:
        continue
    f = r.get('_star_peak_freq')
    vb, _ = mf.vbary(r['eb'], r['flo'])
    vs, _s, _b = mf.vsys(r['star_name'])
    fs = None if f is None else f * (1 - (vb or 0) / C) * (1 + (vs or 0) / C)
    k = min(_REST, key=lambda q: abs(fs - _REST[q]) / _REST[q]) if fs is not None else None
    dv = C * (fs - _REST[k]) / _REST[k] if fs is not None else None
    X.append(dict(set='archival extension', star=r['star_name'], eb=r['eb'], nu_topo=f, v_bary=vb, v_sys=vs,
                  nu_star=fs, tstar=float(r['star_snr']), attributed=(dv is not None and abs(dv) <= 50.0),
                  mask_line=k, mask_dv=dv))
for c in json.load(open(os.path.join(EV, 'cross_oos.json'))):
    X.append(dict(set='control beyond 40 pc', star=c.get('star'), eb=c.get('eb'), nu_topo=c.get('freq_GHz'),
                  v_bary=None, v_sys=None, nu_star=None, tstar=c.get('tstar') or c.get('snr'), attributed=None,
                  mask_line=None, mask_dv=None))
if DRIVE == 2:
    X = X[:-1]
_SETMAP = {'census_or_tail': None, 'holdout': 'reserved hold-out', 'extension': 'archival extension',
           'beyond40pc': 'control beyond 40 pc'}
_A5X = list(csv.DictReader(open(os.path.join(IN, 'crossings_all_a5.csv'))))


def _key(s, eb, nu):
    return (s, eb, round(float(nu), 5))


_mine = sorted(_key('main' if x['set'] in ('primary census', 'archival tail') else x['set'], x['eb'], x['nu_topo'])
               for x in X)
_theirs = sorted(_key('main' if r['set'] == 'census_or_tail' else _SETMAP[r['set']], r['eb'], r['nu_topo'])
                 for r in _A5X)
_nled = sum(1 for x in X if x['set'] in ('primary census', 'archival tail'))
ck('E2 the crossings of every set are A5\'s, and the census+tail ones are the ledger\'s EvNCrossRaw rows',
   _mine == _theirs and _nled == int(tv('EvNCrossRaw')) and len(LED) == _nled,
   '%d crossings (%s); ledger %d = EvNCrossRaw %s'
   % (len(X), ', '.join('%s %d' % (s, sum(1 for x in X if x['set'] == s))
                        for s in ('primary census', 'archival tail', 'reserved hold-out', 'archival extension',
                                  'control beyond 40 pc')), _nled, tv('EvNCrossRaw')))
m('YeNCrossAll', '%d' % len(X))
m('YeLedgerRows', '%d' % _nled)

# =========================================================== 3 the RV intervals (E3)
HALF = float(tv('MaskHalfKms'))
_lines = sorted((v['f'], k) for k, v in mc.MASK.items())
NU0 = [x[0] for x in _lines]
LUPR = sorted([r for r in LED if r['star'] == ALMA and not r['attributed']], key=lambda r: r['freq'])


def rv_interval(fb):
    """(lo, hi): the RV interval around 0 over which nu_bary (1 + v/c) stays more than HALF km/s from every
    mask transition (the chain's convention, line_mask.py).  Exact: the forbidden intervals are
    [(nu0 (1 - H/c)/fb - 1) c, (nu0 (1 + H/c)/fb - 1) c]; the answer is bounded by the nearest one each side."""
    lo, hi = -1500.0, 1500.0
    for nu0 in NU0:
        a = (nu0 * (1 - HALF / C) / fb - 1) * C
        b = (nu0 * (1 + HALF / C) / fb - 1) * C
        assert not (a <= 0 <= b), 'the crossing is attributed at RV 0'
        if b < 0:
            lo = max(lo, b)
        else:
            hi = min(hi, a)
    return lo, hi


_A5RV = {round(r['nu_topo_GHz'], 4): r for r in J('rv_intervals_a5.json')['rows']}
RV = []
for r in LUPR:
    fb = r['frame']['f_bary']
    assert abs(r['frame']['v_sys']) < 1e-9
    lo, hi = rv_interval(fb)
    d0 = [C * (fb - nu0) / nu0 for nu0 in NU0]
    j = min(range(len(NU0)), key=lambda q: abs(d0[q]))
    RV.append(dict(eb=r['eb'], nu_topo=r['frame']['f_topo'], fb=fb, lo=lo, hi=hi, near=_lines[j][1],
                   neardv=d0[j]))
if DRIVE == 3:
    RV[0]['lo'] -= 1.0
_ok = len(RV) == 4
for x in RV:
    a = _A5RV.get(round(x['nu_topo'], 4))
    _ok &= (a is not None and abs(a['rv_lo_kms'] - x['lo']) < 0.05 and abs(a['rv_hi_kms'] - x['hi']) < 0.05
            and a['nearest_at_rv0'] == x['near'])
LO, HI = max(x['lo'] for x in RV), min(x['hi'] for x in RV)
ck('E3 the RV intervals recomputed exactly equal A5\'s grid scan (0.05 km/s) and the common interval holds 0',
   _ok and LO < 0 < HI, '; '.join('%.3f %+.1f..%+.1f' % (x['nu_topo'], x['lo'], x['hi']) for x in RV))
m('YeLupRvLo', sgn(math.ceil(LO)))
m('YeLupRvHi', sgn(math.floor(HI)))
for L, x in zip('ABCD', RV):
    m('YeLupFreq' + L, '%.3f' % x['nu_topo'])
    m('YeLupRvLo' + L, sgn(math.ceil(x['lo'])))
    m('YeLupRvHi' + L, sgn(math.floor(x['hi'])))
    # ★ the transition as the mask table typesets it (maskcat_v412 'short'), not its catalogue key
    m('YeLupNear' + L, mc.MASK[x['near']]['short'])
    m('YeLupNearDv' + L, sgn(x['neardv']))

# =========================================================== 4 the margin (E4)
_kep = int(tv('EcKepVKms'))
_margin = HALF - _kep if DRIVE != 4 else -1
ck('E4 the RV margin is MaskHalfKms - EcKepVKms and positive', _margin > 0 and _margin == int(_margin),
   '%s - %s = %s' % (tv('MaskHalfKms'), tv('EcKepVKms'), _margin))
m('YeRvMarginKms', '%d' % _margin)

# =========================================================== 5 CH3OH / DCO+ / N2H+ (E5)
FZ = J('splat_ch3oh_frozen_a5.json')
_uniq = {}
for Ln in FZ['lines']:
    k = (Ln['name'], round(Ln['f'], 6), round(Ln['eu'], 1))
    if k not in _uniq or Ln['ll'] == 'CDMS':
        _uniq[k] = Ln
SPL = sorted(_uniq.values(), key=lambda Ln: Ln['f'])
EUCUT = float(tv('McEuMax'))


def spec(nm):
    return 'CH3OH' if nm.startswith('CH3OH') else ('DCO+' if nm.startswith('DCO') else 'N2H+')


UNATT = [x for x in X if x['attributed'] is False and x['nu_star'] is not None]
WITHIN = []
for x in UNATT:
    for Ln in SPL:
        dv = C * (x['nu_star'] - Ln['f']) / Ln['f']
        if abs(dv) <= HALF:
            WITHIN.append(dict(x=x, L=Ln, dv=dv))
_low = [w for w in WITHIN if w['L']['eu'] <= EUCUT]
_kx = lambda w: (w['x']['set'], w['x']['eb'], round(w['x']['nu_star'], 6))  # noqa: E731
_nm, _nmc, _nany = len({_kx(w) for w in _low}), \
    len({_kx(w) for w in _low if w['x']['set'] in ('primary census', 'archival tail', 'reserved hold-out')}), \
    len({_kx(w) for w in WITHIN})
_S5 = J('ch3oh_summary_a5.json')
if DRIVE == 5:
    _nm += 1
ck('E5 CH3OH/DCO+/N2H+: unattributed examined, matches with E_u <= McEuMax, matches without a cut = A5\'s',
   len(UNATT) == _S5['n_unattributed'] and _nm == _S5['n_crossings_within50_Eu_le_150']
   and _nany == _S5['n_crossings_within50'] and EUCUT == _S5['eu_cut_K'],
   'examined %d, within %s km/s with E_u <= %s K %d (main+reserved %d), any E_u %d'
   % (len(UNATT), tv('MaskHalfKms'), tv('McEuMax'), _nm, _nmc, _nany))
m('YeMethNExam', '%d' % len(UNATT))
import dsign_r39 as _DS  # noqa: E402
# r39-I (decision D-SIGN): the unattributed crossings examined, without those not read at the star (main sample)
_kxd = {_kx(w) for w in _low if _DS.crossing_at_star(w['x']['eb'], w['x']['nu_star'])}
m('YeMethNExamD', '%d' % sum(1 for x in UNATT if _DS.crossing_at_star(x['eb'], x['nu_star'])))
m('YeMethNMatchD', '%d' % len(_kxd))
m('YeMethNMatch', '%d' % _nm)
m('YeMethNMatchCensus', '%d' % _nmc)
m('YeMethNMatchAnyEu', '%d' % _nany)
_bp = [w for w in _low if w['x']['star'] == 'bet Pic']
_bpb = min(_bp, key=lambda w: abs(w['dv']))
assert _bpb['L']['name'].startswith('CH3OH') and '5( 1, 5)- 4( 1, 4) E' in _bpb['L']['qn'], _bpb['L']
m('YeBpicStarGHz', '%.3f' % _bpb['x']['nu_star'])
m('YeBpicTopoGHz', '%.3f' % _bpb['x']['nu_topo'])
# the K-ladder label of the Splatalogue quantum numbers 5(1,5)-4(1,4) E is 5_{-1}-4_{-1} E (CH3OH E-species
# convention, K = -1 for the (1,5)/(1,4) asymmetric-top labels); asserted on the frozen record's string above
m('YeBpicMethTrans', 'CH$_3$OH($5_{-1}$--$4_{-1}$\\,E)')
m('YeBpicMethGHz', '%.3f' % _bpb['L']['f'])
m('YeBpicMethDv', sgn(_bpb['dv'], '%.1f'))
# DCO+(3-2) and the Lupus star's 216.18 GHz crossing (rv_dense_a5.py recipe)
_dco = [Ln for Ln in SPL if spec(Ln['name']) == 'DCO+' and Ln['eu'] <= EUCUT]
_dl = []
for x in RV:
    for Ln in _dco:
        a = (Ln['f'] * (1 - HALF / C) / x['fb'] - 1) * C
        b = (Ln['f'] * (1 + HALF / C) / x['fb'] - 1) * C
        if b > x['lo'] and a < x['hi']:
            _dl.append(dict(x=x, L=Ln, a=a, b=b, dv0=C * (x['fb'] - Ln['f']) / Ln['f']))
_d = min(_dl, key=lambda q: abs(q['dv0']))
assert abs(_d['x']['nu_topo'] - RV[0]['nu_topo']) < 1e-9, 'the DCO+ coincidence is no longer the 216.18 GHz one'
m('YeLupDcoDv', sgn(_d['dv0']))
m('YeLupDcoRvLo', sgn(math.floor(_d['a'])))
m('YeLupDcoRvHi', sgn(math.ceil(_d['b'])))

# =========================================================== 6 delivered calibration (E10)
CS = J('calib_summary_a5.json')
SYSF = list(csv.DictReader(open(os.path.join(IN, 'calib_system_flags_a5.csv'))))
CRF = list(csv.DictReader(open(os.path.join(IN, 'calib_crossing_flags_a5.csv'))))
BLK = {}
_cons = True
for r in SYSF:
    v = (r['calibration'], r['extractor'])
    _cons &= BLK.setdefault(r['best_eb'], v) == v
for r in CRF:
    v = (r['calibration'], r['extractor'])
    _cons &= BLK.setdefault(r['eb'], v) == v


def crf_of(eb, nu_star):
    """the crossing's row of the frozen record: same block, star-frame frequency within 2 kHz (the record
    prints 6 decimals)"""
    q = [r for r in CRF if r['eb'] == eb and abs(float(r['nu_star_GHz']) - nu_star) < 2e-6]
    return q[0] if len(q) == 1 else None


_hits = [crf_of(r['eb'], r['freq_stellar']) for r in LED]
if DRIVE == 10:
    _hits[0] = None
ck('E10 the delivered-calibration record names every census/tail crossing once and every block consistently',
   _cons and None not in _hits and len({id(h) for h in _hits}) == len(LED) == len(CRF), '%d crossings, %d blocks with a record; delivered: %d crossing blocks, %d best blocks'
   % (len(CRF), len(BLK), len(CS['blocks_crossing_delivered']), len(CS['blocks_bestlimit_delivered'])))
m('YeCalNCrossBlk', '%d' % len(CS['blocks_crossing_delivered']))
m('YeCalNCrossBlkOut', '%d' % sum(1 for b in CS['blocks_crossing_delivered'] if not b[3]))
m('YeCalNBestBlk', '%d' % len(CS['blocks_bestlimit_delivered']))
m('YeCalNBestSys', '%d' % CS['n_systems_best_on_delivered'])
m('YeCalNBestSysPlan', '%d' % CS['n_systems_best_on_delivered_in_plan'])
m('YeCalNBestSysOut', '%d' % CS['n_systems_best_on_delivered_outside_plan'])
m('YeCalNOlderBlk', '%d' % CS['n_blocks_older_extractor'])
assert CS['n_systems_best_on_delivered'] == sum(1 for r in SYSF if r['calibration'] == 'delivered')
json.dump({eb: dict(calibration=v[0], extractor=v[1]) for eb, v in sorted(BLK.items())},
          open(os.path.join(HERE, 'calib_blocks_r37.json'), 'w'), indent=1)

# =========================================================== 7 beam (E7)
B = J('beam_agree_a5.json')
r12 = [r for r in B['rows'] if r['dish_m'] == 12.0 and r['c'] == 0.832][0]
_bw = float(tv('BmCensusWorstPct'))
ck('E7 one beam-agreement value: the census worst case BmCensusWorstPct, rounded; the A5 12 m row is that window',
   ('%.0f' % r12['dev_pct']) == ('%.0f' % _bw) and abs(r12['dev_pct'] - _bw) < 0.1 and DRIVE != 7,
   'A5 %.2f %% at 0.832 lambda/D (12 m); BmCensusWorstPct %s' % (r12['dev_pct'], tv('BmCensusWorstPct')))
m('YeBeamAgreePct', '%.0f' % _bw)
m('YeBeamGaussWorst', '%.3f' % r12['gauss'])
m('YeBeamCasaWorst', '%.3f' % r12['casa'])

# =========================================================== 8 kappa, rho (E6)
K = json.load(open('sens_r11.json'))['p90']
INJ = json.load(open('inject_r29.json'))
R1 = INJ['rho']['A1']
G = INJ['groups']
_nA = sum(G[k]['n_windows'] for k in G if k.startswith('A'))
_nB = sum(G[k]['n_windows'] for k in G if k.startswith('B'))
_kr = round(K, 3) * round(R1, 4) if DRIVE != 6 else round(K, 2) * round(R1, 2)
ck('E6 kappa (3 d.p.) x rho_1 (4 d.p.) prints IjFacNOne; Class A rho windows = IjNWinA',
   '%.2f' % _kr == tv('IjFacNOne') and '%.2f' % (K * R1) == tv('IjFacNOne') and _nA == int(tv('IjNWinA')),
   '%.3f x %.4f = %.4f -> %s; %d A + %d B windows (IjNWinA %s)'
   % (K, R1, _kr, tv('IjFacNOne'), _nA, _nB, tv('IjNWinA')))
m('YeKappaA', '%.3f' % K)
m('YeRhoOneA', '%.4f' % R1)
for k, nm in (('A1', 'AOne'), ('A2', 'ATwo'), ('A4', 'AFour'), ('B1', 'BOne'), ('B2', 'BTwo')):
    m('YeRhoNWin' + nm, '%d' % G[k]['n_windows'])
    _t = G[k]['n_tones']
    m('YeRhoNTone' + nm, ('{:,}'.format(_t) if _t < 10000 else '{:,}'.format(_t).replace(',', '\\,')))
m('YeRhoNWinA', '%d' % _nA)
m('YeRhoNWinB', '%d' % _nB)

# =========================================================== 9 daggers (E8)
SY = list(csv.DictReader(open('sens_r28_systems.csv')))
_inj = [r for r in SY if r['basis'] == 'measured']
_bnd = [r for r in SY if not posflag_r31.is_cond(r['system'])]
_own = []
for r in _bnd:
    e = float(r['eirp90_W'])
    _own.append(e * float(r['own_factor']) / K if r['basis'] == 'measured' else e)
_n15 = sum(1 for r in _bnd if float(r['eirp90_W']) <= 1e15)
_n15own = sum(1 for v in _own if v <= 1e15)
DG = J('daggers_a5.json')
if DRIVE == 8:
    _n15 += 1
ck('E8 the daggered systems use the class factor (A5 record, same systems), and the adopted count at 1e15 W '
   'reproduces NSysEfifteen',
   DG['all_injected_use_class_factor'] and sorted(DG['own_over_kappa']) == sorted(r['designation'] for r in _inj)
   and _n15 == int(tv('NSysEfifteen')),
   '%d daggered; count %d (NSysEfifteen %s); own points: median %.3g W, count %d (A5: %.3g, %d)'
   % (len(_inj), _n15, tv('NSysEfifteen'), statistics.median(_own), _n15own, DG['median_own_W'],
      DG['n_reach_1e15_own']))
m('YeDagNSys', '%d' % len(_inj))
m('YeDagUseClass', 'the class factor')
m('YeDispNSys', '%d' % sum(1 for r in _bnd if r['basis'] in ('interpolated', 'measured')))
_mo = statistics.median(_own) / 1e15
m('YeDagOwnMed', '%.1f' % _mo)
m('YeDagOwnNFifteen', '%d' % _n15own)

# =========================================================== 10 supported attributed crossings (E9)
LS = json.load(open('linesupport_r18.json'))['rows']
_sup = [r for r in LS if r['routes']]
_per = {q: sum(1 for r in _sup if q in r['routes']) for q in ('recurrence', 'transition', 'gas')}
_gasonly = sum(1 for r in _sup if r['routes'] == ['gas'] or sorted(r['routes']) == ['gas'])
_SP = J('support_a5.json')
if DRIVE == 9:
    _gasonly += 1
ck('E9 supported attributed crossings by route (linesupport_r18.json) = A5; transition never alone',
   _per == _SP['per_route_overlapping'] and _gasonly == _SP['exclusive_combinations'].get('gas', 0)
   and not [r for r in _sup if sorted(r['routes']) == ['transition']],
   '%d supported: %s, gas only %d' % (len(_sup), _per, _gasonly))
m('YeSuppNRecur', '%d' % _per['recurrence'])
import dsign_r39 as _DS  # noqa: E402   r39-I (D-SIGN): the same count over the crossings read at the star
m('YeSuppNRecurD', '%d' % sum(1 for r in _sup if 'recurrence' in r['routes'] and _DS.crossing_at_star(r['eb'], float(r['freq']))))
m('YeSuppNTrans', '%d' % _per['transition'])
m('YeSuppNGas', '%d' % _per['gas'])
m('YeSuppNGasOnly', '%d' % _gasonly)

# =========================================================== 11 Table tab:lupus (E11)
JX = json.load(open('jx_r35.json'))['crossings']
CUT = tv_round('YdVisRhoInjLo', 3740)
_cut = float(CUT)
_rows = sorted(JX, key=lambda x: (x['attributed'], x['f']))
_un = [x for x in _rows if not x['attributed']]
_rho = {id(x): x['re'] / x['tstar'] for x in _rows}
if DRIVE == 11:
    _rho[id(_un[0])] = _cut + 0.001
_ru = [_rho[id(x)] for x in _un]
_ncomp = sum(1 for v in _ru if v >= _cut)
_yd = {}
for nm in ('YdLupRhoLo', 'YdLupRhoHi', 'YdLupNCompact'):
    _yd[nm] = tv_round(nm, 3740)
ck('E11 tab:lupus rows = the 4 unattributed crossings (+ the attributed one); rho range and compact count '
   'are A4\'s; no rho within 0.005 of the cut',
   [round(x['f'], 4) for x in _un] == [round(x['nu_topo'], 4) for x in RV]
   and '%.2f' % min(_ru) == _yd['YdLupRhoLo'] and '%.2f' % max(_ru) == _yd['YdLupRhoHi']
   and '%d' % _ncomp == _yd['YdLupNCompact'] and all(abs(_rho[id(x)] - _cut) >= 0.005 for x in _rows),
   'rho %s; cut %s; compact %d (A4 %s)' % (', '.join('%.3f' % v for v in _ru), CUT, _ncomp,
                                            _yd['YdLupNCompact']))
_RVB = {round(x['nu_topo'], 4): x for x in RV}


def _sg(v, fmt='%.1f'):
    s = fmt % v
    if float(s) == 0:
        s = fmt % 0.0
    return s.replace('-', '$-$')


# ★ single column: with the transition labels the table was ~100 pt wider than the column (measured on the
#   sandbox PDF, r37-I/A5), with the species still 36 pt; so the column carries the OFFSET and note b names the
#   transition of each crossing.
_spt = {'SiO': 'SiO', 'H2CO': 'H$_2$CO', 'CO': 'CO'}
TL = ['%% GENERATED by ye_r37.py (round %d) -- do not hand-edit.' % ROUND,
      '%% the tabular and its notes; the float (caption, label, size) is the writer\'s (sections39/04_results.tex)',
      '\\setlength{\\tabcolsep}{1.5pt}',
      '\\begin{tabular}{@{}rrrrrrcrlr@{}}',
      '\\hline',
      '$\\nu$ & $T_\\star$ & Re/$\\sigma^{a}$ & Im/$\\sigma$ & ctrl & $\\rho$ & comp. & peak & $\\Delta v^{b}$ & '
      '$v_r$ range \\\\',
      'GHz & & & & & & & ($^{\\prime\\prime}$) & km\\,s$^{-1}$ & km\\,s$^{-1}$ \\\\',
      '\\hline']
for x in _rows:
    rv = _RVB.get(round(x['f'], 4))
    rho = _rho[id(x)]
    if rv is not None:
        key, dv0 = rv['near'], rv['neardv']
        vcell = '%s, %s' % (sgn(math.ceil(rv['lo'])), sgn(math.floor(rv['hi'])))
    else:
        assert x['attributed']
        _lr = [r for r in LED if r['star'] == ALMA and r['attributed'] and abs(r['frame']['f_topo'] - x['f']) < 1e-6]
        assert len(_lr) == 1, _lr
        key, dv0 = _lr[0]['line'], _lr[0]['dv_stellar']
        vcell = 'attributed'
    sp = mc.MASK[key]['spec']
    assert sp in _spt, sp
    lcell = sgn(dv0)
    TL.append('%.3f & %.2f & %s%s & %s & %s & %.2f & %s & %.1f & %s & %s \\\\'
              % (x['f'], x['tstar'], _sg(x['re']), '$^{c}$' if x.get('corrected') else '', _sg(x['im']),
                 _sg(x['cmax']), rho, 'yes' if rho >= _cut else 'no', x['peak_r'], lcell, vcell))
_tr_by = {}
for x in _rows:
    rv = _RVB.get(round(x['f'], 4))
    key = rv['near'] if rv is not None else [r for r in LED if r['star'] == ALMA and r['attributed']
                                              and abs(r['frame']['f_topo'] - x['f']) < 1e-6][0]['line']
    _tr_by.setdefault(mc.MASK[key]['short'], []).append('%.3f' % x['f'])
_lab = '; '.join('for the crossing%s at %s\\,GHz, %s' % ('s' if len(fs) > 1 else '', ' and '.join(fs), t) for t, fs in _tr_by.items())   # r38-I (E3 C2)
TL += ['\\hline', '\\end{tabular}',
       '\\par\\smallskip{\\footnotesize\\raggedright $\\rho$ = (Re/$\\sigma$)$/T_\\star$; comp.: compact, '
       '$\\rho\\ge%s$. '
       '$^{a}$A positive response: Re/$\\sigma\\ge4$, $|$Im/$\\sigma|<3$ and above every control; the test fits '
       'no position. $^{b}$Offset from the masked line nearest at $v_r=0$: %s. '
       # r38-I (F1 request 3, E1 minor 14): pipeline history dropped from note c
       '$^{c}$Fitted along the crossing\\textquoteright s own drift on the re-calibrated block.\\par}' % (CUT, _lab)]
_TLUP = '\n'.join(TL) + '\n'

# =========================================================== 12 Table tab:pairs (E12)
_pv = open('tab_pairs_v415.tex').read()
_tr = open('tab_triple_r30.tex').read()
_strip = lambda t: '\n'.join(ln for ln in t.splitlines() if not ln.startswith('%'))  # noqa: E731
# ★ the Lupus star's full name is wider than the first column allows in a single-column table (26 pt overfull
#   on the sandbox PDF as a two-line cell), so it is set as a SPANNING ROW above its pair (as tab_twostars_r27 does)
_spec = re.search(r'\\begin\{tabular\}\{((?:[^{}]|\{[^{}]*\})*)\}', _pv).group(1)
_ncol = len(re.sub(r'@\{[^{}]*\}', '', _spec))
assert _ncol == 9, (_spec, _ncol)
_pl = []
# r39-I (decision D-SIGN): a pair is listed only where both crossings were read at the star.  The Lupus star's
#   crossings were read at the point reflected through the phase centre and vanish at the star (T2/T7), so its pair is
#   dropped; every other listed block's crossings are 'as published' (asserted on dsign_crossings.csv).
import csv as _csv  # noqa: E402
_DCX = list(_csv.DictReader(open(os.path.join('r39inputs_T7', 'dsign_crossings.csv'))))
_nlup = 0
for ln in _strip(_pv).splitlines():
    if ln.startswith('\\YeLupTab &'):
        _nlup += 1
        continue
    for _code in re.findall(r'\b(X[0-9a-f]+)/(X[0-9a-f]+)\b', ln):
        for _c in _code:
            _bad = [r for r in _DCX if r['eb'].endswith('_' + _c) and r['basis'] != 'as published']
            assert not _bad, ('a listed pair has a crossing not read at the star', _c, _bad)
    _pl.append(ln)
assert _nlup == 1, 'the Lupus pair row is not in tab_pairs_v415.tex'
_TPAIR = ('%% GENERATED by ye_r37.py (round %d) from tab_pairs_v415.tex (pairs_v415.py) and tab_triple_r30.tex '
          '(triple_r30.py) -- do not hand-edit.\n' % ROUND
          + '\n'.join(_pl) + '\n\\par\\vspace{2pt}\n' + _strip(_tr) + '\n')
if DRIVE == 12:
    _TPAIR = _TPAIR + '\\YeLupName J1537$-$3319'
ck('E12 tab_pairs_v437 lists no Lupus-star pair (D-SIGN: not at the star) and never the archive designation',
   'J1537' not in _TPAIR and 'ALMA' not in _TPAIR and '\\YeLupName' not in _TPAIR, '')

# =========================================================== 13 deposit inputs (E13)
def _f(v, nd):
    return '' if v is None else '%.*f' % (nd, float(v))


DEPX = []
for x in X:
    cr = crf_of(x['eb'], x['nu_star']) if x['set'] in ('primary census', 'archival tail') else None
    assert cr is not None or x['set'] not in ('primary census', 'archival tail'), x
    DEPX.append(dict(
        data_set=x['set'], star=x['star'] or '', name_in_article=plain(x['star']) if x['star'] else '',
        eb=x['eb'] or '', nu_topo_GHz=_f(x['nu_topo'], 6), nu_star_GHz=_f(x['nu_star'], 6),
        v_bary_kms=_f(x['v_bary'], 3), v_sys_kms=_f(x['v_sys'], 3), T_star=_f(x['tstar'], 4),
        attributed='' if x['attributed'] is None else ('1' if x['attributed'] else '0'),
        masked_transition=x['mask_line'] or '', masked_dv_kms=_f(x['mask_dv'], 1),
        calibration=cr['calibration'] if cr else '', extractor=cr['extractor'] if cr else ''))
DEPM = []
for w in sorted(WITHIN, key=lambda w: (w['x']['set'], w['x']['eb'], w['x']['nu_star'], abs(w['dv']))):
    DEPM.append(dict(
        data_set=w['x']['set'], star=w['x']['star'], name_in_article=plain(w['x']['star']), eb=w['x']['eb'],
        nu_star_GHz=_f(w['x']['nu_star'], 6), species=spec(w['L']['name']), transition=w['L']['qn'],
        nu_rest_GHz=_f(w['L']['f'], 6), E_u_K=_f(w['L']['eu'], 1), log10_A_ul=_f(w['L']['aij'], 3),
        catalogue=w['L']['ll'], dv_kms=_f(w['dv'], 1), below_excitation_cut='1' if w['L']['eu'] <= EUCUT else '0'))
DEPS = []
for r in SYSF:
    DEPS.append(dict(system=r['system'], name_in_article=plain(r['system']), best_eb=r['best_eb'],
                     calibration=r['calibration'], extractor=r['extractor'], in_re_extraction_plan=r['in_52_plan'],
                     re_extraction_status=r['plan_status'], re_extraction_reason=r['plan_reason'],
                     recalibration_outcome=r['recal_fate'], recalibration_note=r['recal_how']))
if DRIVE == 13:
    DEPX[0]['name_in_article'] = '$\\beta$~Pic'
_tex = [(n, k) for n, T in (('X', DEPX), ('M', DEPM), ('S', DEPS)) for r in T for k, v in r.items()
        if '\\' in str(v) or '$' in str(v)]
ck('E13 no deposit cell carries TeX', not _tex, '%d / %d / %d rows; %s' % (len(DEPX), len(DEPM), len(DEPS), _tex[:3]))

# =========================================================== 14 completeness of the round (E14)
_prop = set(J('macros_A5.json')) | {'YeSuppNRecurD', 'YeMethNExamD', 'YeMethNMatchD'}   # r39-I: + the D-SIGN counts
_have = set(OUT)
if DRIVE == 14:
    _have.discard('YeKappaA')
ck('E14 the round defines exactly the \\Ye macros of the A5 proposal (+ r39-I D-SIGN counts)', _have == _prop,
   'missing %s, extra %s' % (sorted(_prop - _have), sorted(_have - _prop)))

# ------------------------------------------------------------------ write
for w in WARN:
    print('WARNING: ' + w)
if FAIL:
    print('\nFAILED: %s' % '; '.join(FAIL))
    raise SystemExit(1)
if DRIVE is not None:
    print('drive %d did not fire' % DRIVE)
    raise SystemExit(0)
open('tab_lupus_v437.tex', 'w').write(_TLUP)
open('tab_pairs_v437.tex', 'w').write(_TPAIR)
for fn, rows in (('crossings_by_data_set_r37.csv', DEPX), ('methanol_offsets_r37.csv', DEPM),
                 ('system_calibration_r37.csv', DEPS)):
    with open(fn, 'w', newline='') as fh:
        wr = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator='\n')
        wr.writeheader()
        wr.writerows(rows)
hdr = ['%% GENERATED by ye_r37.py (round %d) -- do not hand-edit.' % ROUND,
       '% r37 A5: the Lupus star\'s name and RV interval, CH3OH/DCO+/N2H+, delivered calibration, beam agreement, '
       'kappa/rho, daggers, supported crossings, crossing totals.']
open('numbers/survey_numbers_round%d.tex' % ROUND, 'w').write(
    '\n'.join(hdr + ['\\newcommand{\\%s}{%s}' % (k, v) for k, v in OUT.items()]) + '\n')
print('ye_r37: %d macros -> numbers/survey_numbers_round%d.tex; tab_lupus_v437.tex, tab_pairs_v437.tex; '
      'deposit inputs crossings_by_data_set_r37.csv (%d), methanol_offsets_r37.csv (%d), '
      'system_calibration_r37.csv (%d), calib_blocks_r37.json'
      % (len(OUT), ROUND, len(DEPX), len(DEPM), len(DEPS)))
