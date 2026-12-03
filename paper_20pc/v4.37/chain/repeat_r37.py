#!/usr/bin/env python3
r"""repeat_r37.py -- round 3710: THE REPEAT TEST ON THE STATIONARY TRACK (r37 A1; DECISIONS D1).

v4.36's repeat reader followed the discovery's fitted topocentric drift.  r37-A1 re-read every repeat block on the
STATIONARY track (labelled frequency fixed in the star's frame at the discovery's first integration, converted to the
telescope frame at every repeat integration) and validated it with stationary tones injected into the stored repeat
spectra.  The four stationary records are installed as the chain's inputs (r10inputs/recur_v411.json,
r11inputs/events/recur_holdout.json, r20inputs/recur_lines_r20.json.gz, r8inputs/v409/hd14055_recur.json), so the
chain's own generators (recur_v411, recurnull_v413, holdout_v412, twostars_r27, ...) regenerate the readings.

This generator writes the \Ya... macros the v4.37 text uses (names as in r37 A1's macros_A1.json):
  * where the chain regenerates the same quantity, the value is READ from the chain (macro layer or recurcols_v411.json)
    and asserted equal to A1's Phase-A value (r37inputs/A1/macros_A1.json) -- one number, two derivations;
  * quantities the chain does not have (the injection campaign on hyd-astra, the track geometry per block, the
    sensitivity variants a/b, the v4.36 discovery-drift readings) come from A1's FROZEN outputs in r37inputs/A1/
    (A1's scripts are copied to r37inputs/A1/code/ for provenance), recomputed here by A1's own formulae
    (r37_macros.py) and asserted equal to macros_A1.json;
  * \YaNFracBelowSd is NEW: the number of the tested crossings still bounded below the discovery amplitude when the
    trigger added in the bound (T_rep + 5)/T_pers is scaled by the measured null width (5 x \NuNullSd), computed from
    the chain's recurcols_v411.json and recurnull_v413.json over the set recur_v411 counts (\RcNExcl);
  * \YaSxMeasS is NEW: 61 Vir's measured recovery of stationary tones at the full amplitude S (tab:leader brackets).
It also writes `repeat_r37_deposit.json`, the rows zdeposit.py deposits as candidates/recurrence_tests.csv and
candidates/repeat_epoch_readings.csv (stationary reading, with the old reading in columns labelled "read along the
discovery drift").

Checks (fail the build): R1 chain/Phase-A agreement; R2 Phase-A recomputation = macros_A1.json; R3 the frozen
per-crossing CSV is the installed record (tested set, T_rep, f5); R4 \YaNFracBelowSd at unit width reproduces
\RcNFracBelow; R5 no v4.37 section uses a retired macro (the discovery-drift injection numbers \HjMeasSx/\HjNPowerLo,
round 940's registration-tolerance macros); R6 every draft \Ya name is generated.
Drives: --drive 1 (a chain value moved), 2 (a crossing dropped from the tested set), 3 (a retired macro used),
4 (the frozen CSV disagrees with the record).  A drive writes *_driveN outputs only.
Usage: python3 repeat_r37.py [--out DIR] [--drive N]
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
OUTD = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else HERE
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else 0
SFX = '' if DRIVE == 0 else '_drive%d' % DRIVE
ROUND = 3710
INP = os.path.join(HERE, 'r37inputs', 'A1')
TRIG = 5.0
PROB = []


def ck(desc, cond, detail=''):
    print('  %-4s %s  [%s]' % ('PASS' if cond else 'FAIL', desc, detail))
    if not cond:
        PROB.append(desc.split()[0])


def jl(*p):
    return json.load(open(os.path.join(HERE, *p)))


# ------------------------------------------------------------------ the macro layer (last definition, input order)
def _layer():
    mains = [f for f in sorted(os.listdir(HERE)) if f.startswith('technosignatures_') and f.endswith('.tex')]
    order = []
    if len(mains) == 1:
        order = [x + '.tex' for x in re.findall(r'\\input\{(?:numbers/)?(survey_numbers[A-Za-z0-9_]*)\}',
                                                open(os.path.join(HERE, mains[0]), errors='ignore').read())]
    have = {os.path.basename(p) for p in glob.glob(os.path.join(HERE, 'numbers/survey_numbers*.tex'))
            if '_drive' not in p and 'round37draft' not in p and 'round%d' % ROUND not in p}
    files = [f for f in order if f in have] + sorted(have - set(order))
    pat = re.compile(r'\\(?:new|renew|provide)command\{\\([A-Za-z]+)\}\{((?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*)\}')
    L = {}
    for f in files:
        for mm in pat.finditer(open(os.path.join(HERE, 'numbers', f), errors='ignore').read()):
            L[mm.group(1)] = mm.group(2)
    return L


LAY = _layer()


def chain(name):
    if name not in LAY:
        raise KeyError('macro \\%s is not in the macro layer' % name)
    return LAY[name]


def numval(v):
    """A printed number back to a float ('\\ensuremath{-}0.8', '+3.32', '$0.0\\pm1.0$' -> first number)."""
    t = v.replace('\\ensuremath{-}', '-').replace('$', '').replace('\\,', '')
    mm = re.search(r'[-+]?\d+(?:\.\d+)?', t)
    return float(mm.group(0)) if mm else None


def thin(n):
    """Thousands with the paper's thin space for >= 10,000."""
    s = '%d' % n
    if abs(n) < 10000:
        return s
    out = ''
    while len(s) > 3:
        out = '\\,' + s[-3:] + out
        s = s[:-3]
    return s + out


# ------------------------------------------------------------------ A1's frozen outputs
SUM = json.load(open(os.path.join(INP, 'summary_A1.json')))
HDF = json.load(open(os.path.join(INP, 'hd14055_followup_stationary.json')))
LH = json.load(open(os.path.join(INP, 'lines_holdout_stationary.json')))
INJ = json.load(open(os.path.join(INP, 'inj_analysis_A1.json')))
NUL = json.load(open(os.path.join(INP, 'null_A1.json')))
PHA = json.load(open(os.path.join(INP, 'macros_A1.json')))
BLKALL = list(csv.DictReader(open(os.path.join(INP, 'repeat_epoch_readings_stationary.csv'))))
BLK = [r for r in BLKALL if r['separated'] == 'True' and r['bad_weight'] == 'False']
RTS = list(csv.DictReader(open(os.path.join(INP, 'recurrence_tests_stationary.csv'))))

M = {}          # name -> value (ordered)
SRC = {}        # name -> where the value comes from


def m(k, v, src):
    assert re.fullmatch(r'Ya[A-Za-z]+', k), k
    assert k not in M, 'duplicate %s' % k
    M[k] = v
    SRC[k] = src


# ---- (a) A1's own formulae on A1's frozen outputs (r37inputs/A1/code/r37_macros.py, reproduced)
dr = [abs(float(r['stat_track_drift_Hz_s'])) for r in BLK]
sp = [abs(float(r['stat_track_chan_span'])) for r in BLK]
od = [abs(float(r['old_drift_Hz_s'])) for r in BLK]
osp = [abs(float(r['old_chan_span'])) for r in BLK]
F = 'r37inputs/A1'
m('YaNSepBlockRead', '%d' % len(BLK), F + '/repeat_epoch_readings_stationary.csv')
m('YaTrkDriftLo', '%.0f' % min(dr), F + '/repeat_epoch_readings_stationary.csv')
m('YaTrkDriftHi', '%.0f' % max(dr), F + '/repeat_epoch_readings_stationary.csv')
m('YaTrkSpanMax', '%.1f' % max(sp), F + '/repeat_epoch_readings_stationary.csv')
m('YaTrkNOneChan', '%d' % sum(1 for r in BLK if r['n_chan_visited'] == '1'), F + '/repeat_epoch_readings_stationary.csv')
m('YaOldDriftLo', '%.0f' % min(od), F + '/repeat_epoch_readings_stationary.csv')
m('YaOldDriftHi', '%.0f' % max(od), F + '/repeat_epoch_readings_stationary.csv')
m('YaOldSpanLo', '%.1f' % min(osp), F + '/repeat_epoch_readings_stationary.csv')
m('YaOldSpanHi', '%.1f' % max(osp), F + '/repeat_epoch_readings_stationary.csv')
m('YaOldSpanMed', '%.0f' % sorted(osp)[len(osp) // 2], F + '/repeat_epoch_readings_stationary.csv')
n_, o_ = SUM['new'], SUM['old']
m('YaOldTMax', '%.2f' % o_['T_max_block'], F + '/summary_A1.json (v4.36 reader)')
m('YaOldTRepMax', '%+.2f' % o_['T_rep_max'], F + '/summary_A1.json (v4.36 reader)')
CHAIN_EQ = {}   # Ya name -> chain source; value taken from the chain after the R1 assertion


def mc(k, a1val, chainval, csrc):
    """Chain equivalent: print the chain's value, remember A1's for R1."""
    CHAIN_EQ[k] = (a1val, chainval, csrc)
    m(k, chainval, 'chain ' + csrc)


RCOL = jl('recurcols_v411.json')
LED = jl('ledger.json')
LUNATTR = {(r['eb'], round(float(r['freq']), 4)) for r in LED['rows'] if not r['attributed']}
LDQ = {(r['eb'], round(float(r['freq']), 4)) for r in LED['rows'] if r.get('dq')}


REC = jl('r10inputs', 'recur_v411.json')['crossings']
# recurcols_v411.json is keyed '%s|%.6f' on the record's crossing; membership is decided, as recur_v411.py decides it,
# on the record's FULL-precision frequency rounded to 4 decimals (the 6-decimal key can round differently).
K2CID = {'%s|%.6f' % (c['eb'], c['freq_GHz']): cid for cid, c in REC.items()}


def _rkey(k):
    c = REC[K2CID[k]]
    return (c['eb'], round(float(c['freq_GHz']), 4))


QU = sorted(k for k, v in RCOL.items() if k != '_doc' and isinstance(v, dict) and v.get('T_rep') is not None
            and _rkey(k) in LUNATTR and _rkey(k) not in LDQ)
if DRIVE == 2:
    QU = QU[:-1]
# 61 Vir's crossing: the field leader, keyed on its delivered frequency (\RcSxFreq) in the record
SXKEY = [k for k in QU if '%.6f' % float(k.split('|')[1]) == chain('RcSxFreq')]
assert len(SXKEY) == 1, SXKEY
SX = RCOL[SXKEY[0]]

mc('YaNewTMax', '%.2f' % n_['T_max_block'], chain('RcTMatched'), '\\RcTMatched (round 120)')
mc('YaNewTRepMax', '%+.2f' % n_['T_rep_max'], chain('RcTRepMax'), '\\RcTRepMax (round 120)')
mc('YaNFracBelow', '%d' % n_['n_f5_below1'], chain('RcNFracBelow'), '\\RcNFracBelow (round 120)')
mc('YaFracMed', '%.2f' % n_['median_f5'], chain('RcFracMed'), '\\RcFracMed (round 120)')
mc('YaNPowerLoCalc', '%d' % n_['n_ptrig_below90'], chain('RcNPowerLoTrig'), '\\RcNPowerLoTrig (round 120)')
m('YaMidFracMed', '%.2f' % SUM['mid']['median_f5'], F + '/summary_A1.json (check a)')
m('YaMidNBelow', '%d' % SUM['mid']['n_f5_below1'], F + '/summary_A1.json (check a)')
m('YaMidTRepMax', '%+.2f' % SUM['mid']['T_rep_max'], F + '/summary_A1.json (check a)')
m('YaSweptTMax', '%.2f' % SUM['swept']['maxabs_T_rep'], F + '/summary_A1.json (check b)')
m('YaSweptNTrig', '%d' % SUM['swept']['n_reach_trig'], F + '/summary_A1.json (check b)')
m('YaSweptNBelow', '%d' % SUM['swept']['n_swept_f5_below1'], F + '/summary_A1.json (check b)')
v = SUM['61Vir']
mc('YaSxTPers', '%.2f' % v['new_T_pers'], chain('RcSxTPers'), '\\RcSxTPers (round 120)')
mc('YaSxTRep', '%+.2f' % v['new_T_rep'], '%+.2f' % SX['T_rep'], 'recurcols_v411.json T_rep (61 Vir)')
mc('YaSxFive', '%.2f' % v['new_f5'], chain('RcSxFive'), '\\RcSxFive (round 120)')
m('YaSxOldTRep', '%+.2f' % v['old_T_rep'], F + '/summary_A1.json (v4.36 reader)')
m('YaSxOldFive', '%.2f' % v['old_f5'], F + '/summary_A1.json (v4.36 reader)')
m('YaSxMidFive', '%.2f' % v['mid_f5'], F + '/summary_A1.json (check a)')
m('YaSxSweptFive', '%.2f' % v['swept_max_f5'], F + '/summary_A1.json (check b)')
m('YaSxTrkDriftLo', '%.0f' % abs(v['stat_track_drift_Hz_s_hi']), F + '/summary_A1.json')
m('YaSxTrkDriftHi', '%.0f' % abs(v['stat_track_drift_Hz_s_lo']), F + '/summary_A1.json')
m('YaSxOldSpan', '%.0f' % v['old_track_chan_span_maxabs'], F + '/summary_A1.json (v4.36 reader)')
# r37-I: literal macro names, so retire_macros sees the reads (a concatenated name was retired out from under the drives)
_TWHD = {'First': chain('TwHDFracFirst'), 'Second': chain('TwHDFracSecond')}
_TWREP = {'First': chain('TwHDRepFirst'), 'Second': chain('TwHDRepSecond')}
for e, w in (('A', 'First'), ('B', 'Second')):
    x = HDF[e]['stationary']
    mc('YaHD' + w + 'Frac', '%.2f' % x['f5'], _TWHD[w], '\\TwHDFrac%s (round 992)' % w)
    a = '%.1f' % x['abar_mJy']
    if float(a) == 0.0:
        a = a.lstrip('-')
    mc('YaHD' + w + 'Rep', '$%s\\pm%.1f$' % (a.replace('-', '\\ensuremath{-}'), x['sbar_mJy']),
       _TWREP[w], '\\TwHDRep%s (round 992)' % w)
mc('YaHoRecTRep', '%+.2f' % LH['holdout']['H01']['new_sep']['T_rep'], chain('HoRecTRep'), '\\HoRecTRep (round 191)')
LL = LH['lines']
m('YaLinesNRecOld', '%d' % sum(1 for c in LL.values() if c['old_sep'] and c['old_sep']['T_rep'] >= TRIG),
  F + '/lines_holdout_stationary.json (v4.36 reader)')
m('YaLinesNRecNew', '%d' % sum(1 for c in LL.values() if c['new_sep'] and c['new_sep']['T_rep'] >= TRIG),
  F + '/lines_holdout_stationary.json')
m('YaLinesNBlockOld', '%d' % sum(1 for c in LL.values() if c['old_sep'] and c['old_sep']['T_max_block'] >= TRIG),
  F + '/lines_holdout_stationary.json (v4.36 reader)')
m('YaLinesNBlockNew', '%d' % sum(1 for c in LL.values() if c['new_sep'] and c['new_sep']['T_max_block'] >= TRIG),
  F + '/lines_holdout_stationary.json')
mc('YaNullN', '%d' % NUL['n'], chain('NuNullN'), '\\NuNullN (round 220)')
mc('YaNullMean', '%+.3f' % NUL['mean'], chain('NuNullMean'), '\\NuNullMean (round 220)')
mc('YaNullSd', '%.3f' % NUL['sd'], chain('NuNullSd'), '\\NuNullSd (round 220)')
P = INJ['pooled_by_level']
for x, w in (('x5', 'Five'), ('x6', 'Six'), ('x8', 'Eight'), ('x3', 'Three')):
    m('YaInjRecPooled' + w, '%.2f' % P[x]['rec_stat'], F + '/inj_analysis_A1.json')
    m('YaInjPredPooled' + w, '%.2f' % P[x]['pred'], F + '/inj_analysis_A1.json')
    m('YaInjOldRecPooled' + w, '%.2f' % P[x]['rec_frozen'], F + '/inj_analysis_A1.json (v4.36 reader)')
NINJ = sum(q['n'] for q in P.values())
m('YaInjN', thin(NINJ), F + '/inj_analysis_A1.json')
m('YaInjResidSd', '%.2f' % (sum(q['resid_sd'] * q['n'] for q in P.values()) / NINJ), F + '/inj_analysis_A1.json')
SXI = INJ['per_crossing']['U02']['levels']
assert INJ['per_crossing']['U02']['star'] == chain('RcSxStar'), INJ['per_crossing']['U02']['star']
m('YaSxMeasTrig', '%.2f' % SXI['S5T']['rec_stat'], F + '/inj_analysis_A1.json (61 Vir, 5S/T*)')
m('YaSxMeasS', '%.2f' % SXI['S']['rec_stat'], F + '/inj_analysis_A1.json (61 Vir, S) [new r37-I]')
m('YaSxOldMeasTrig', '%.2f' % SXI['S5T']['rec_frozen'], F + '/inj_analysis_A1.json (v4.36 reader)')
m('YaNPowerLoMeas', '%d' % INJ['unattr_S5T']['n_meas_below90'], F + '/inj_analysis_A1.json')
m('YaNPowerLoMeasOld', '%d' % INJ['unattr_S5T']['n_frozen_below90'], F + '/inj_analysis_A1.json (v4.36 reader)')

# ---- (b) NEW: the bound with the trigger scaled by the measured null width
NULJ = jl('recurnull_v413.json')['null']
SD = float(NULJ['sd'])
assert '%.3f' % SD == chain('NuNullSd'), (SD, chain('NuNullSd'))


def nbelow(scale):
    return sum(1 for k in QU if (RCOL[k]['T_rep'] + TRIG * scale) / RCOL[k]['T_pers_full'] < 1.0)


NB1, NBSD = nbelow(1.0), nbelow(SD)
WORST = max(((RCOL[k]['T_rep'] + TRIG * SD) / RCOL[k]['T_pers_full'], k) for k in QU
            if (RCOL[k]['T_rep'] + TRIG * SD) / RCOL[k]['T_pers_full'] < 1.0)
m('YaNFracBelowSd', '%d' % NBSD, 'recurcols_v411.json + recurnull_v413.json (new r37-I): (T_rep + 5 sd)/T_pers < 1')

# ================================================================== checks
print('repeat_r37 (round %d)%s' % (ROUND, ' DRIVE %d' % DRIVE if DRIVE else ''))
# R1 chain = Phase A
bad = []
for k, (a1, cv, cs) in CHAIN_EQ.items():
    if DRIVE == 1 and k == 'YaSxFive':
        cv = '0.06'
    na, nc = numval(a1), numval(cv)
    if na is None or nc is None or abs(na - nc) > 1e-9:
        bad.append('%s: A1 %s vs chain %s (%s)' % (k, a1, cv, cs))
ck('R1 every \\Ya value the chain regenerates is the chain\'s, and equals A1\'s Phase-A value', not bad,
   '%d chain-owned, disagreements: %s' % (len(CHAIN_EQ), bad or 'none'))
# R2 recomputation = macros_A1.json (A1's own JSON); differences must be deliberate and listed
DELIB = {'YaInjN': 'thin-space thousands', 'YaNullMean': 'chain minus sign (\\ensuremath{-})'}
diff = []
for k, d in PHA.items():
    if k not in M:
        diff.append('%s missing' % k)
        continue
    a, b = d['value'], M[k]
    if a == b:
        continue
    na, nb = numval(a), numval(b)
    if k in DELIB and na is not None and nb is not None and abs(na - nb) < 1e-9:
        continue
    diff.append('%s: macros_A1 %s vs %s' % (k, a, b))
new = sorted(set(M) - set(PHA))
ck('R2 every macro of macros_A1.json is generated, with the same value (format differences named: %s)'
   % ', '.join(sorted(DELIB)), not diff, 'differences: %s; new names: %s' % (diff or 'none', new))
# R3 the frozen per-crossing CSV is the installed record
rts = {r['cid']: r for r in RTS if r['status'] == 'ok' and r['unattributed'] == 'True' and r['new_T_rep'] != ''}
mis = []
for k in QU:
    r = rts.get(K2CID[k])
    if r is None:
        mis.append('%s not in the A1 CSV' % k)
        continue
    trep, f5 = float(r['new_T_rep']), float(r['new_f5'])
    if DRIVE == 4 and k == QU[0]:
        trep += 0.5
    if abs(round(trep, 2) - RCOL[k]['T_rep']) > 0.0051 or abs(round(f5, 3) - RCOL[k]['f5']) > 0.00051:
        mis.append('%s T_rep %.3f/%s f5 %.4f/%s' % (k, trep, RCOL[k]['T_rep'], f5, RCOL[k]['f5']))
ck('R3 A1\'s frozen per-crossing readings (deposit source) are the installed record\'s, crossing by crossing, over '
   'the %d crossings round 120 counts' % len(QU),
   not mis and len(QU) == int(chain('RcNExcl')) and len(rts) == len(QU), '%d in the CSV; %s'
   % (len(rts), mis or 'all agree'))
# R4 the new count reproduces the chain at unit width, and A1's full-precision readings agree on the count
nb_a1 = sum(1 for r in rts.values()
            if (float(r['new_T_rep']) + TRIG * SD) / float(r['new_T_pers']) < 1.0)
margin = min(abs((RCOL[k]['T_rep'] + TRIG * SD) / RCOL[k]['T_pers_full'] - 1.0) for k in QU)
ck('R4 the bound with 5 x null sd is counted over the same set and rule as \\RcNFracBelow (which it reproduces at '
   'unit width), and the full-precision readings give the same count',
   NB1 == int(chain('RcNFracBelow')) and nb_a1 == NBSD and margin > 0.01,
   'unit width %d (\\RcNFracBelow %s); sd %.4f -> %d (A1 full precision %d); weakest still bounded %.3f (%s); '
   'closest to 1 by %.3f' % (NB1, chain('RcNFracBelow'), SD, NBSD, nb_a1, WORST[0], WORST[1], margin))
# R5 retired macros are not printed
RETIRED = {'HjMeasSx', 'HjNPowerLo'}
p940 = os.path.join(HERE, 'numbers/survey_numbers_round940.tex')
if os.path.exists(p940):
    RETIRED |= set(re.findall(r'\\newcommand\{\\([A-Za-z]+)\}', open(p940).read()))
SECS = {f: open(f, errors='ignore').read() for f in sorted(glob.glob(os.path.join(HERE, 'sections37', '*.tex')))}
if DRIVE == 3:
    SECS['drive3'] = '\\HjMeasSx'
used = sorted({(os.path.basename(f), r) for f, s in SECS.items() for r in RETIRED
               if re.search(r'\\' + r + r'(?![A-Za-z])', s)})
ck('R5 no v4.37 section prints a retired repeat-test macro (discovery-drift injection numbers; the registration-'
   'tolerance claim of round 940)', not used, '%d retired names checked; used: %s' % (len(RETIRED), used or 'none'))
# R6 every \Ya the draft defines is generated here
dr_ = os.path.join(HERE, 'numbers/survey_numbers_round37draft.tex')
dn = set(re.findall(r'\\(?:new|provide)command\{\\(Ya[A-Za-z]+)\}', open(dr_).read())) if os.path.exists(dr_) else set()
secused = {x for s in SECS.values() for x in re.findall(r'\\(Ya[A-Za-z]+)', s)}
ck('R6 every \\Ya name of the draft layer and of the v4.37 sections is generated here',
   not (dn - set(M)) and not (secused - set(M)),
   'draft %d, sections use %d; missing: %s' % (len(dn), len(secused), sorted((dn | secused) - set(M)) or 'none'))

# ================================================================== deposit rows
INJC = INJ['per_crossing']
dep_tests, dep_blocks = [], []


def fx(x, nd):
    return '' if x in (None, '') else ('%.*f' % (nd, float(x)))


for r in RTS:
    c = REC.get(r['cid'])
    if c is None:
        continue
    lev = (INJC.get(r['cid']) or {}).get('levels', {}).get('S5T', {})
    dep_tests.append(dict(
        cid=r['cid'], star=c['display'], eb=c['eb'], nu_topo_GHz='%.6f' % float(c['freq_GHz']),
        nu_star_GHz=fx(r['f_stellar_GHz'], 6), unattributed='1' if r['unattributed'] == 'True' else '0',
        status=r['status'], T_star=fx(r['T_star'], 3), S_mJy=fx(r['S_mJy'], 2), sigma_S_mJy=fx(r['sig_disc_mJy'], 2),
        n_rep_separated=r['new_n'], sigmabar_mJy=fx(r['new_sbar'], 4), abar_mJy=fx(r['new_abar'], 4),
        T_pers=fx(r['new_T_pers'], 3), T_rep=fx(r['new_T_rep'], 3), f5=fx(r['new_f5'], 4),
        sigma_excl=fx(r['new_excl'], 2), p_calc_S=fx(r['new_p_S'], 3), p_calc_trigger=fx(r['new_p_trig'], 3),
        T_max_block=fx(r['new_T_max_block'], 3), T_anydrift_max=fx(r['new_T_anydrift_max'], 3),
        p_meas_trigger=fx(lev.get('rec_stat'), 3), n_injected=('%d' % lev['n']) if lev else '',
        checka_T_rep=fx(r['mid_T_rep'], 3), checka_f5=fx(r['mid_f5'], 4),
        checkb_n_freq=r['swept_n'], checkb_maxabs_T_rep=fx(r['swept_maxabs_T_rep'], 3),
        checkb_max_f5=fx(r['swept_max_f5'], 4),
        discdrift_T_pers=fx(r['old_T_pers'], 3), discdrift_T_rep=fx(r['old_T_rep'], 3), discdrift_f5=fx(r['old_f5'], 4),
        discdrift_T_max_block=fx(r['old_T_max_block'], 3), discdrift_p_meas_trigger=fx(lev.get('rec_frozen'), 3)))
# the per-block rows come from the INSTALLED record (full precision); A1's CSV supplies only what the record does not
# carry (the separation flag of recur_v411's rule, check a's reading) and is asserted to agree with the record.
CSVB = {(r['cid'], r['eb'], str(r['spw'])): r for r in BLKALL}
SUBST = {('U38', 'A002_Xdb3eb4_X899')}
bmis = []
for cid in sorted(REC):
    c = REC[cid]
    for bk in c.get('blocks', []):
        if bk.get('status') != 'ok':
            continue
        r = CSVB.get((cid, bk['eb'], str(bk['spw'])))
        if r is None:
            bmis.append('%s %s not in the A1 CSV' % (cid, bk['eb']))
            continue
        tr = bk['T_matched'] + (0.5 if DRIVE == 4 and not bmis and not dep_blocks else 0.0)
        # A1 section 2: GL 3379 U38's block A002_Xdb3eb4_X899 spw3 -- its product of record (/tmp/r29_extract on
        # astra-climate) no longer exists, so A1 read the SETI/targets extraction of the same block: A1's re-reading
        # along the discovery drift is -0.688 against the published -0.759 (same sigma).  The record keeps the
        # published value under frozen_*, which is what is deposited; the stationary reading is of the substitute.
        _subst = (cid, bk['eb']) in SUBST
        if abs(float(r['T']) - tr) > 5e-6 * max(1.0, abs(tr)) or (not _subst and abs(
                float(r['old_T']) - bk['frozen_T_matched']) > 5e-6 * max(1.0, abs(bk['frozen_T_matched']))):
            bmis.append('%s %s T %s/%.6f old %s/%.6f' % (cid, bk['eb'], r['T'], tr, r['old_T'], bk['frozen_T_matched']))
        dep_blocks.append(dict(
            cid=cid, star=c['display'], disc_eb=c['eb'], nu_topo_GHz='%.6f' % float(c['freq_GHz']), eb=bk['eb'],
            spw=str(bk['spw']), separated='1' if r['separated'] == 'True' else '0',
            bad_weight='1' if bk.get('bad_weight_product') else '0',
            sep_from_discovery_h=fx(bk['sep_from_discovery_h'], 4), chanw_Hz=fx(bk['chanw_Hz'], 1),
            n_int='%d' % bk['n_int'], dur_s=fx(bk['t_end_mjdsec'] - bk['t_start_mjdsec'], 2),
            f_here_first_GHz=fx(bk['f_here_GHz'], 7), f_here_last_GHz=fx(bk['f_here_last_GHz'], 7),
            chan_first='%d' % bk['chan'], chan_last='%d' % bk['chan_last'], n_chan_visited='%d' % bk['n_chan_visited'],
            track_drift_Hz_s=fx(bk['drift_Hz_s'], 2), track_chan_span=fx(bk['track_chan_span'], 3),
            n_int_used='%d' % bk['n_int_used'], amp_mJy=fx(bk['amp_mJy'], 4), sig_mJy=fx(bk['sig_mJy'], 4),
            T=fx(bk['T_matched'], 4), ctrl_T_max=fx(bk['ctrl_T_matched_max'], 4),
            T_anydrift_at_cell=fx(bk['T_bestdrift_pub'], 4), checka_T=fx(r['mid_T'], 3),
            discdrift_chan='%d' % bk['frozen_chan'], discdrift_drift_Hz_s=fx(bk['frozen_drift_Hz_s'], 1),
            discdrift_chan_span=fx(r['old_chan_span'], 2), discdrift_amp_mJy=fx(bk['frozen_amp_mJy'], 4),
            discdrift_sig_mJy=fx(bk['frozen_sig_mJy'], 4), discdrift_T=fx(bk['frozen_T_matched'], 4)))
        if str(r['bad_weight']) != ('True' if bk.get('bad_weight_product') else 'False'):
            bmis.append('%s %s bad_weight flag' % (cid, bk['eb']))
ck('R8 A1\'s frozen per-block readings are the installed record\'s, block by block (stationary and discovery-drift '
   'readings, weight flags)', not bmis, '%d blocks; %s' % (len(dep_blocks), bmis[:3] or 'all agree'))
# the injected stationary tones, per crossing and amplitude level (A1 section 5; per-realisation records stay on the
# analysis host, ~20 MB -- these are the recovery summaries the text quotes)
dep_inj = []
_LEVDOC = {'S': 'S', 'S5T': '5S/T_star'}
for cid in sorted(INJC):
    q = INJC[cid]
    c = REC.get(cid)
    if c is None:
        continue
    for lev in sorted(q['levels'], key=lambda x: (x[0] != 'x', x)):
        z = q['levels'][lev]
        dep_inj.append(dict(
            cid=cid, star=c['display'], disc_eb=c['eb'], nu_topo_GHz='%.6f' % float(c['freq_GHz']),
            level=(lev[1:] + ' sigmabar') if lev.startswith('x') else _LEVDOC[lev], n_realisations='%d' % z['n'],
            recovered=fx(z['rec_stat'], 4), predicted=fx(z['pred'], 4), discdrift_recovered=fx(z['rec_frozen'], 4),
            resid_mean=fx(z['resid_mean'], 3), resid_sd=fx(z['resid_sd'], 3)))
_ngrid = sum(int(r['n_realisations']) for r in dep_inj if r['level'].endswith('sigmabar'))
ck('R9 the injection summary covers every crossing the campaign read, and its sigmabar-grid rows add up to the pooled '
   'grid count \\YaInjN', _ngrid == NINJ and len({r['cid'] for r in dep_inj}) == len(INJC),
   '%d rows over %d crossings; grid realisations %d against %d' % (len(dep_inj), len({r['cid'] for r in dep_inj}),
                                                                   _ngrid, NINJ))
ck('R7 the deposit rows cover every crossing and block of A1\'s frozen tables',
   len(dep_tests) == len(RTS) and len(dep_blocks) == len(BLKALL),
   '%d/%d crossings, %d/%d block readings' % (len(dep_tests), len(RTS), len(dep_blocks), len(BLKALL)))

# ================================================================== write
os.makedirs(os.path.join(OUTD, 'numbers'), exist_ok=True)
outtex = os.path.join(OUTD, 'numbers/survey_numbers_round3710%s.tex' % SFX)
with open(outtex, 'w') as fh:
    fh.write('%% GENERATED by repeat_r37.py (round %d) -- do not hand-edit.\n' % ROUND)
    fh.write('%% r37 A1: the repeat test on the STATIONARY track (DECISIONS D1).  Chain-owned values are read from the\n')
    fh.write('%% macro layer / recurcols_v411.json and asserted equal to A1\'s; the rest from r37inputs/A1/ (frozen).\n')
    for k, val in M.items():
        fh.write('\\newcommand{\\%s}{%s}\n' % (k, val))
json.dump(dict(generator='repeat_r37.py', round=ROUND,
               doc='Rows deposited by zdeposit.py as candidates/recurrence_tests.csv and '
                   'candidates/repeat_epoch_readings.csv (r37 A1 stationary track; discdrift_* = the v4.36 reading '
                   'along the discovery drift).',
               recurrence_tests=dep_tests, repeat_epoch_readings=dep_blocks, repeat_injections=dep_inj,
               macros={k: dict(value=M[k], source=SRC[k]) for k in M}),
          open(os.path.join(OUTD, 'repeat_r37_deposit%s.json' % SFX), 'w'), indent=1)
print('%d macros -> %s; %d + %d deposit rows' % (len(M), os.path.basename(outtex), len(dep_tests), len(dep_blocks)))
if DRIVE:
    print('  drive %d: %d assertion(s) fired %s' % (DRIVE, len(PROB), PROB))
    sys.exit(1 if PROB else 0)
if PROB:
    print('repeat_r37: %d check(s) FAILED: %s' % (len(PROB), PROB))
    sys.exit(1)
