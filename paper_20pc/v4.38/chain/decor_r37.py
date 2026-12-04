#!/usr/bin/env python3
r"""decor_r37.py -- round 3730 (r37-I/A3; ChatGPT R1-3, Claude C2, DECISIONS D3).

THE DECORRELATION CORRECTION AS AN ESTIMATE: what the QA0 value is, how the imputation and the check
sources test it, and the systems it moves by more than a tenth.  Writes
numbers/survey_numbers_round3730.tex (every \Yc macro of referee_r37/results/A3/macros_A3.json, plus
\YcCkFreqGHz) and tab_decor_v437.tex (Table tab:decor: the tabular only; the float, caption and label
are in sections38/04_results.tex).

Sources -- the chain wherever the chain has the quantity, the frozen r37 A3 output where it does not:
  * decor_r13 (record r13inputs/decor_r13.json, 282 blocks after the r37 old-format patch; Matcher
    with the r37 baseline fallback), adopted_e90 (the adopted per-window limits, best window per
    system, with and without the correction), posflag_r31 (position-conditional systems),
    sens_r28_systems.csv (calibration label: extrapolated systems), the macro layer (asserted equal);
  * r37inputs/A3/qa0_parsed_A3.json (all 407 catalogue blocks' QA0 reports as re-fetched by A3:
    served or not, which form printed the value), r37inputs/A3/qa0txt/ (the frozen report text of the
    blocks quoted), r37inputs/A3/checksource_A3.csv via decorck_r37 (check-source coherences),
    r37inputs/A3/qa0_parsed_A3_plus_check.json (projects of the check-source blocks).
The imputation test (each measured block withheld and predicted from the others by decor_r13's rule)
and the sigma-scale scan are RECOMPUTED here on the chain's record and limits (A3 ran them on the v4.36
record; r37inputs/A3/{loo_impute,kscan}_A3.json are kept for provenance and compared, not read).

Clauses (each FAILs the build; --drive N breaks clause N and must fail):
  C1 the block counts close: report served + not = catalogue = \NEB; the record's catalogue blocks =
     A3's re-harvest with a value (both forms) = \SensDecorNBlk; old-form blocks = A3's
  C2 the headline is the chain's: deepest = \EirpNinetySysLoA = eps Eri (imputed, basis 'matched' via
     the baseline fallback); median/count over the printed population = \EirpNinetySysMedA /
     \NSysEfifteen; the median over the non-extrapolated ones = \NgSysMedInterp over \NgNSysInterpSum
  C3 no system with a limit is left without a decorrelation estimate (\NmDecNNoRec = 0)
  C4 the HD 172555 values: the window's sigma reproduces the QA0 report's printed degrees (<1 %), the
     predicted coherence is 1/(1+o) of the adopted factor, and the block's own check source is the
     one decorck_r37 returns
  C5 the check-source range: frozen C_pred/ratios reproduce from their own path and frequency
     (decorck_r37.self_check < 1e-3); the >50 deg blocks all exceed 1 and the 20-50 deg ones (below
     the cut) all fall below 1, as the text says
  C6 Table tab:decor names exactly the systems with o > 0.10 (= \DcNBigTab), each at its adopted
     limit and its limit / (1+o), and the range brackets [before, ...] never below the uncorrected
  C7 every Phase-A value that is the same quantity agrees with A3's macro (macros_A3.json) to the
     printed digits; the recomputed ones (imputation test, sigma scan, eps Eri match count) are
     listed with A3's value beside them
MUST FOLLOW sens_r11.py, sens_r18.py, persys_r17.py, sens_r28.py, rankcharge_r33.py, decorhl_r34.py
(macros read back) and PRECEDE macrosource.py / retire_macros.py.
"""
import collections
import json
import math
import os
import re
import statistics as st
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(HERE)
import adopted_e90 as ae          # noqa: E402
import decor_r13 as dc            # noqa: E402
import decorck_r37 as ck37        # noqa: E402
import posflag_r31 as pf          # noqa: E402
import star_alias as sa           # noqa: E402

ROUND = 3730
BIG = 0.10                        # "more than ten per cent": sens_r18's / decorhl's threshold
UNIT_EXP = 14                     # the table's unit, as Table persys (persys_r17.UNIT_EXP)
IN = os.path.join(HERE, 'r37inputs', 'A3')
DRIVE = None
if '--drive' in sys.argv:
    DRIVE = int(sys.argv[sys.argv.index('--drive') + 1])
OUT_TEX = os.path.join(HERE, 'numbers/survey_numbers_round%d%s.tex'
                       % (ROUND, '' if DRIVE is None else '_drive%d' % DRIVE))
OUT_TAB = os.path.join(HERE, 'tab_decor_v437%s.tex' % ('' if DRIVE is None else '_drive%d' % DRIVE))
OUT, FAIL, NAMES = [], [], set()


def m(k, v):
    assert k.isalpha() and k.startswith('Yc') and k not in NAMES, k
    NAMES.add(k)
    OUT.append('\\newcommand{\\%s}{%s}' % (k, v))


def ck(label, ok, detail=''):
    print('  %-74s %s  %s' % (label[:74], 'PASS' if ok else 'FAIL', detail))
    if not ok:
        FAIL.append(label.split()[0])


def tv(name):
    v = ae._texval(name, HERE)
    assert v is not None, 'macro \\%s is not in the layer' % name
    return v


def sci(x, nd=1):
    """a.b x 10^n, halves up (as A3's make_macros_A3.e2)."""
    e = int(math.floor(math.log10(x)))
    a = math.floor(x / 10.0 ** e * 10 ** nd + 0.5) / 10 ** nd
    if a >= 10:
        a /= 10
        e += 1
    return r'%.*f\times10^{%d}' % (nd, a, e)


def f2(x):
    return '%.2f' % (math.floor(x * 100 + 0.5) / 100)


def two_sf(x):
    """two significant figures, halves up (persys_r17.two_sf / A3 make_table_A3.e)."""
    import decimal
    d = decimal.Decimal(repr(float(x)))
    exp = d.adjusted()
    v = d.quantize(decimal.Decimal(1).scaleb(exp - 1), rounding=decimal.ROUND_HALF_UP)
    return '%.*f' % (max(0, 1 - exp), v)


def q(v, x):
    v = sorted(v)
    i = x * (len(v) - 1)
    lo = int(math.floor(i))
    hi = min(lo + 1, len(v) - 1)
    return v[lo] + (v[hi] - v[lo]) * (i - lo)


A3 = {k.lstrip('\\'): v['value'] for k, v in json.load(open(os.path.join(IN, 'macros_A3.json'))).items()}
QA = json.load(open(os.path.join(IN, 'qa0_parsed_A3.json')))
QAX = json.load(open(os.path.join(IN, 'qa0_parsed_A3_plus_check.json')))

# ======================================================== the chain's limits
CAT = ae.catalogue(HERE)
E = ae.per_window(CAT, HERE)
BEST, _lost = ae.best_by_system(CAT, E)
MATCH = dc.Matcher(HERE)
SYS = {}
for s, (r, v) in BEST.items():
    o, basis, _hi = MATCH.correction(r)
    fct, _b = ae.decor_factor(r, HERE)
    SYS[s] = dict(r=r, v=v, o=o, basis=basis, f=fct, before=v / fct, cond=pf.is_cond(s),
                  fghz=0.5 * (float(r['flo_GHz']) + float(r['fhi_GHz'])))
import csv                                                     # noqa: E402
_S28 = {d['system']: d for d in csv.DictReader(open(os.path.join(HERE, 'sens_r28_systems.csv')))}
for s in SYS:
    SYS[s]['extrap'] = _S28[s]['basis'] == 'extrapolated'
POP = {s: d for s, d in SYS.items() if not d['cond']}
if DRIVE == 2:
    POP = dict(SYS)

# ================================================= C1 coverage of the record
CATEB = sorted({r['eb'] for r in CAT})
REC = MATCH.blocks
n_rep = sum(1 for e in CATEB if QA.get(e, {}).get('report'))
n_404 = sum(1 for e in CATEB if not QA.get(e, {}).get('report'))
a3_val = {e for e in CATEB if QA.get(e, {}).get('path_um_summary') or QA.get(e, {}).get('path_um_aoscheck')}
rec_cat = {e for e in CATEB if e in REC}
old = sorted(e for e in rec_cat if REC[e].get('format') == 'old_aoscheck')
a3_old = sorted(e for e in CATEB if not QA.get(e, {}).get('path_um_summary') and QA.get(e, {}).get('path_um_aoscheck'))
if DRIVE == 1:
    rec_cat = set(list(rec_cat)[1:])
ck('C1 blocks: served + not served = catalogue = \\NEB; record = re-harvest = \\SensDecorNBlk; old form = A3',
   len(QA) == len(CATEB) == n_rep + n_404 == int(tv('NEB')) and set(QA) == set(CATEB)
   and rec_cat == a3_val and len(rec_cat) == int(tv('SensDecorNBlk')) and old == a3_old,
   '%d catalogue, %d served, %d not; %d with a value (\\SensDecorNBlk %s), %d old form'
   % (len(CATEB), n_rep, n_404, len(rec_cat), tv('SensDecorNBlk'), len(old)))
# the measured values agree with the re-harvest (both forms) to the precision printed
_dis = max(abs(REC[e]['path_rms_um'] - (QA[e].get('path_um_summary') or QA[e]['path_um_aoscheck']))
           / REC[e]['path_rms_um'] for e in rec_cat)
ck('C1b the record\'s path of every block equals the re-harvested report value (<1 %)', _dis < 0.01,
   'worst %.2g' % _dis)
m('YcNBlkCat', '%d' % len(CATEB))
m('YcNBlkReport', '%d' % n_rep)
m('YcNBlkNoReport', '%d' % n_404)
m('YcNBlkMeas', '%d' % len(rec_cat))
m('YcNBlkOldFmt', '%d' % len(old))
m('YcNBlkReportNoValue', '%d' % (n_rep - len(rec_cat)))

# ======================================================= C2 / C3 the headline
adop = sorted(d['v'] for d in POP.values())
interp = sorted(d['v'] for d in POP.values() if not d['extrap'])
deep = min(POP, key=lambda s: POP[s]['v'])
eps = deep
ck('C2 deepest = \\EirpNinetySysLoA (eps Eri, imputed via the r37 baseline fallback); median/count/51 = chain',
   sci(adop[0]) == tv('EirpNinetySysLoA') and POP[eps]['basis'] == 'matched'
   and sa.designation(eps, tex=False).lower().startswith('eps')
   and sci(st.median(adop)) == tv('EirpNinetySysMedA') and len(adop) == int(tv('NSysALimSum'))
   and sum(1 for v in adop if v <= 1e15) == int(tv('NSysEfifteen'))
   and sci(st.median(interp)) == tv('NgSysMedInterp') and len(interp) == int(tv('NgNSysInterpSum')),
   'deepest %s %.4g W (%s); median %s over %d; %d at 1e15; non-extrapolated median %s over %d'
   % (sa.designation(eps, tex=False), adop[0], POP[eps]['basis'], sci(st.median(adop)), len(adop),
      sum(1 for v in adop if v <= 1e15), sci(st.median(interp)), len(interp)))
none = [s for s, d in SYS.items() if d['o'] is None]
if DRIVE == 3:
    none = none + ['x']
ck('C3 every system with a limit carries a decorrelation estimate (\\NmDecNNoRec = 0)',
   not none and int(tv('NmDecNNoRec')) == 0, '%s; \\NmDecNNoRec %s' % (none or 'none', tv('NmDecNNoRec')))
m('YcSysMedFiftySeven', tv('EirpNinetySysMedA'))
m('YcSysMedFiftyOne', tv('NgSysMedInterp'))
m('YcNSysEfifteen', tv('NSysEfifteen'))

# eps Eri: the imputed correction of its best window
_e = SYS[eps]
_eb = _e['r']['eb']
_bm = MATCH.bmax(_eb)
_mm = MATCH.matched(_bm)
_ep = st.median(_mm)
m('YcEpsBmax', '%.0f' % _bm)
m('YcEpsNMatch', '%d' % len(_mm))
m('YcEpsSigmaDeg', '%.0f' % dc.phase_deg(_ep, _e['fghz']))
m('YcEpsCorrPct', '%.1f' % (100 * _e['o']))
m('YcEpsEirp', tv('EirpNinetySysLoA'))
ck('C2b eps Eri: its best block has no geometry row and no record; the fallback baseline is its QA0 report\'s',
   _eb not in REC and not MATCH._geom.get(_eb) and abs(_bm - QA[_eb]['bl_max_m']) < 0.5
   and abs(dc.optimism(_ep, _e['fghz']) - _e['o']) < 1e-12,
   '%s: %.0f m, %d matched, %.1f um, %.1f deg at %.1f GHz, +%.2f %%'
   % (_eb, _bm, len(_mm), _ep, dc.phase_deg(_ep, _e['fghz']), _e['fghz'], 100 * _e['o']))

# ======================================================== C4 HD 172555
hd = [s for s in SYS if sa.designation(s, tex=False).replace(' ', '') == 'HD172555']
assert len(hd) == 1, hd
hd = hd[0]
H = SYS[hd]
heb = H['r']['eb']
hpath = REC[heb]['path_rms_um']
hdeg = dc.phase_deg(hpath, H['fghz'])
_txt = open(os.path.join(IN, 'qa0txt', heb + '.txt')).read()
_ant = re.search(r'([0-9]+)\s*/\s*([0-9]+)\s*antennas with scaled phase rms > 1 radian', _txt)
_stated = re.search(r'Antenna-based phase rms on phaseCal:\s*([0-9.]+)\s*degrees', _txt)
_stated_f = float(re.search(r'Repr\. frequency\s*([0-9.]+)\s*GHz', _txt).group(1))
cpred = 1.0 / H['f']
cmeas = ck37.check_coherence(heb)
_ins = [a / b for a, b in QA[heb]['inscan_warn_deg_over_mean']]
if DRIVE == 4:
    cpred *= 1.1
ck('C4 HD 172555: sigma reproduces the report\'s degrees; C_pred = 1/(1+o); its own check source',
   abs(dc.phase_deg(hpath, _stated_f) - float(_stated.group(1))) / float(_stated.group(1)) < 0.01
   and abs(cpred - math.exp(-math.radians(hdeg) ** 2 / 2)) < 1e-9 and cmeas is not None
   and H['basis'] == 'measured',
   '%s %.1f um: %.2f deg at %.1f GHz (report %s at %.1f), C_pred %.3f, check source %.3f'
   % (heb, hpath, hdeg, H['fghz'], _stated.group(1), _stated_f, cpred, cmeas or -1))
m('YcHdSigmaDeg', '%.0f' % hdeg)
m('YcHdPathUm', '%.0f' % hpath)
m('YcHdNAntHigh', _ant.group(1))
m('YcHdInscanDeg', '%.0f' % st.mean(_ins))
m('YcHdCkCoh', f2(cmeas))
m('YcHdPredCoh', f2(cpred))
m('YcHdCkEirp', sci(H['before'] / cmeas))
m('YcHdEirp', sci(H['v']))
m('YcHdEirpBefore', sci(H['before']))

# ====================================================== C5 the check sources
ok = ck37.usable()
okc = ck37.below_cut()
rat = [r['ratio_Cmeas_over_Cpred'] for r in okc]
hi = [r['ratio_Cmeas_over_Cpred'] for r in ok if r['sigma_qa0_deg'] > 50]
mid = [r['ratio_Cmeas_over_Cpred'] for r in okc if 20 < r['sigma_qa0_deg'] <= 50]
above = [r for r in ok if r['repr_freq_ghz'] >= ck37.CK_FREQ_CUT_GHZ]
if DRIVE == 5:
    hi = hi + [0.9]
ck('C5 check sources: frozen values self-consistent; >50 deg all above 1, 20-50 deg all below 1; one above the cut',
   ck37.self_check() < 1e-3 and min(hi) > 1 and max(mid) < 1 and len(above) == 1
   and (min(rat), max(rat)) == ck37.ratio_range(),
   '%d blocks, %d below %.0f GHz: %.3f-%.3f (median %.3f); >50 deg %d (%.2f-%.2f); 20-50 deg %d (%.2f-%.2f)'
   % (len(ok), len(okc), ck37.CK_FREQ_CUT_GHZ, min(rat), max(rat), st.median(rat), len(hi), min(hi), max(hi),
      len(mid), min(mid), max(mid)))
m('YcCkNBlk', '%d' % len(ok))
m('YcCkNProj', '%d' % len({QAX[r['eb']]['project'] for r in ok}))
m('YcCkNSub', '%d' % len(okc))
m('YcCkFreqGHz', '%.0f' % ck37.CK_FREQ_CUT_GHZ)
m('YcCkRatioMed', f2(st.median(rat)))
m('YcCkRatioLo', f2(min(rat)))
m('YcCkRatioHi', f2(max(rat)))
m('YcCkNHiSig', '%d' % len(hi))
m('YcCkHiLo', f2(min(hi)))
m('YcCkHiHi', f2(max(hi)))
m('YcCkNMidSig', '%d' % len(mid))
m('YcCkMidLo', f2(min(mid)))
m('YcCkMidHi', f2(max(mid)))
m('YcCkBandTenRatio', f2(above[0]['ratio_Cmeas_over_Cpred']))

# ====================================== the imputation test, on the chain's record
import collections as _co                                     # noqa: E402
_geom = json.load(open(os.path.join(HERE, 'r11inputs', 'window_geometry_r11.json')))['windows']
_fr = _co.defaultdict(list)
for w in _geom:
    _fr[w['eb']].append(w['fmed_GHz'])
_ref = [(MATCH.bmax(e), e, REC[e]['path_rms_um']) for e in sorted(REC) if MATCH.bmax(e) and _fr.get(e)]
LOO = []
for b, e, p in _ref:
    oth = [(bb, pp) for bb, ee, pp in _ref if ee != e]
    v = [pp for bb, pp in oth if b / dc.BL_MATCH <= bb <= b * dc.BL_MATCH]
    if len(v) < dc.BL_MATCH_MIN:
        v = [pp for bb, pp in oth if b / dc.BL_MATCH ** 2 <= bb <= b * dc.BL_MATCH ** 2]
    if not v:
        continue
    pred = st.median(v)
    fq = st.median(_fr[e])
    om, op = dc.optimism(p, fq), dc.optimism(pred, fq)
    LOO.append(dict(path=pred / p, corr=(1 + op) / (1 + om), under=op < om - 1e-12,
                    arr=REC[e].get('array_m'), big=om > BIG))
pr = [x['path'] for x in LOO]
tw = [x['corr'] for x in LOO if x['arr'] == 12.0]
bg = [x['corr'] for x in LOO if x['big']]
m('YcLooN', '%d' % len(LOO))
m('YcLooPathMed', f2(st.median(pr)))
m('YcLooPathLo', f2(q(pr, .16)))
m('YcLooPathHi', f2(q(pr, .84)))
m('YcLooUnderPct', '%d' % math.floor(100 * sum(x['under'] for x in LOO) / len(LOO) + 0.5))
m('YcLooTwelveN', '%d' % len(tw))
m('YcLooCorrLo', f2(q(tw, .16)))
m('YcLooCorrHi', f2(q(tw, .84)))
m('YcLooCorrFiveLo', f2(q(tw, .05)))
m('YcLooCorrFiveHi', f2(q(tw, .95)))
m('YcLooBigMed', f2(st.median(bg)))

# =========================== the sigma scale scan, k from the check sources (sigma_eff / sigma_QA0)
_keff = [r['sigma_eff_deg'] / r['sigma_qa0_deg'] for r in okc if r['sigma_qa0_deg'] > 20]
K_LO, K_HI = min(_keff), max(_keff)


def scan(k):
    v = sorted(d['before'] * d['f'] ** (k * k) for d in POP.values())
    return st.median(v), sum(1 for x in v if x <= 1e15)


_lo, _hi = scan(K_LO), scan(K_HI)
print('     sigma scale from the check sources above 20 deg below the cut: x%.2f-x%.2f -> median %s / %s, '
      'count %d / %d' % (K_LO, K_HI, sci(_lo[0]), sci(_hi[0]), _lo[1], _hi[1]))
m('YcKMedLo', sci(_lo[0]))
m('YcKMedHi', sci(_hi[0]))
m('YcKNLo', '%d' % _hi[1])
m('YcKNHi', '%d' % _lo[1])

# =============================================================== C6 the table
rows = sorted((s for s, d in SYS.items() if d['o'] is not None and d['o'] > BIG), key=lambda s: -SYS[s]['o'])
if DRIVE == 6:
    rows = rows[1:]
L = ['\\begin{tabular}{lcrrrrr}', '\\hline',
     'System & Basis & $\\sigma_\\phi$ & Corr. & Before & Adopted & Range \\\\',
     ' & & (deg) & (\\%%) & \\multicolumn{3}{c}{($10^{%d}$\\,W)} \\\\' % UNIT_EXP, '\\hline']
_okrng = True
for s in rows:
    d = SYS[s]
    eb = d['r']['eb']
    path = REC[eb]['path_rms_um'] if d['basis'] == 'measured' else st.median(MATCH.matched(MATCH.bmax(eb)))
    lo, hi_ = ck37.coherence_range(d['o'])
    rlo, rhi = d['before'] * lo, d['before'] * hi_
    _okrng &= d['before'] * (1 - 1e-12) <= rlo <= d['v'] * (1 + 1e-12) <= rhi
    u = 10.0 ** UNIT_EXP
    rng = '%s--%s' % (two_sf(rlo / u), two_sf(rhi / u))
    if ck37.check_coherence(eb) is not None:
        rng += '$^a$'
    if eb == heb:      # r38-I (Part B.5): Table 4 deleted; HD 172555's range goes to a Table tab:persys note
        m('YcHdRangeLo', two_sf(rlo / u))
        m('YcHdRangeHi', two_sf(rhi / u))
    nm = sa.designation(s) + ('\\,\\S' if d['cond'] else '')
    L.append('%s & %s & %.0f & %.0f & %s & %s & %s \\\\'
             % (nm, 'measured' if d['basis'] == 'measured' else 'imputed', dc.phase_deg(path, d['fghz']),
                100 * d['o'], two_sf(d['before'] / u), two_sf(d['v'] / u), rng))
L += ['\\hline', '\\end{tabular}']
ck('C6 table: exactly the systems with o > 0.10 (\\DcNBigTab); range from the uncorrected value up',
   len(rows) == int(tv('DcNBigTab')) and _okrng
   and sum(1 for s in rows if not SYS[s]['cond']) == int(tv('NmDecNBigSys')),
   '%d rows (\\DcNBigTab %s, \\NmDecNBigSys %s of the printed population)'
   % (len(rows), tv('DcNBigTab'), tv('NmDecNBigSys')))

# ===================================================== C7 against A3's own values
RECOMP = {'YcLooN', 'YcLooPathMed', 'YcLooPathLo', 'YcLooPathHi', 'YcLooUnderPct', 'YcLooTwelveN', 'YcLooCorrLo',
          'YcLooCorrHi', 'YcLooCorrFiveLo', 'YcLooCorrFiveHi', 'YcLooBigMed', 'YcEpsNMatch', 'YcKMedLo',
          'YcKMedHi', 'YcKNLo', 'YcKNHi', 'YcEpsSigmaDeg', 'YcEpsCorrPct'}
GEN = {ln.split('}')[0][13:]: ln[ln.index('}{') + 2:-1] for ln in OUT}
_bad = [k for k in GEN if k in A3 and k not in RECOMP and GEN[k] != A3[k]]
_miss = sorted(set(A3) - set(GEN))
if DRIVE == 7:
    _bad = _bad + ['YcHdEirp']
for k in sorted(GEN):
    if k in A3 and GEN[k] != A3[k]:
        print('     %-20s chain %-22s A3 %s%s' % (k, GEN[k], A3[k], '' if k in RECOMP else '   <-- MUST AGREE'))
ck('C7 every A3 macro generated; the same quantities agree with A3 to the printed digits',
   not _bad and not _miss, 'differ: %s; missing: %s' % (_bad or 'none', _miss or 'none'))

if FAIL:
    print('\nFAILED: %s' % '; '.join(FAIL))
    raise SystemExit(1)
with open(OUT_TEX, 'w') as fh:
    fh.write('%% GENERATED by decor_r37.py (round %d) -- do not hand-edit.\n' % ROUND)
    fh.write('% r37 A3 (R1-3, C2; D3): the decorrelation correction as an estimate -- QA0 provenance, '
             'imputation test, check sources, eps Eri, HD 172555.\n')
    fh.write('\n'.join(OUT) + '\n')
with open(OUT_TAB, 'w') as fh:
    fh.write('%% GENERATED by decor_r37.py (round %d) -- do not hand-edit.\n' % ROUND)
    fh.write('\n'.join(L) + '\n')
print('decor_r37: %d macros -> %s; %d rows -> %s' % (len(OUT), os.path.basename(OUT_TEX), len(rows),
                                                      os.path.basename(OUT_TAB)))
