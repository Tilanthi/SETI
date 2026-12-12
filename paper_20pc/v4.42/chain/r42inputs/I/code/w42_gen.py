#!/usr/bin/env python3
r"""r42-I integrator generator, round 4270 (prefix \Wd): the integrator's own numbers for the round-42 paper.

Writes numbers/survey_numbers_round4270.tex (always) and, unless FINAL=1, numbers/survey_numbers_round4279.tex: the
PROVISIONAL macro set \WdProv... that stands in for quantities whose producers (P1: WP-A3 manifest / hand-off; P2:
WP-A1/A2/A5) have not delivered yet.  Each provisional macro is an ALIAS of an existing generated macro (or a sentence
built only from such aliases), so no number is typed here.  The FINAL build must not contain any \WdProv (gate
w42gate.py G1) and with FINAL=1 this program refuses to write round 4279 and fails if the slot map still points at a
provisional macro.

Quantities computed here (all from the macro layer, the freeze file or chain modules -- nothing typed):
  WdPreNTrans/WdPreNSpecies   pre-inspection mask dictionary (premask_r42.KNOWN_LINES_GHZ; FREEZE section 2 M1)
  WdAtwo*                     visibility-injection design parsed from FREEZE_r42.md section 4
  WdPcNSel                    star-free fields of the pre-stated rule ("first 45 (43 processed)", FREEZE section 5)
  WdChanLowMHz                modal low-resolution channel width (\ChanBModeMHz) to three figures
  WdDopV/WdDopLo/WdDopHi      Doppler shift (v/c) nu of a v = 30 km/s orbit at the survey's lowest/highest frequency
  WdNCandIn                   candidates inside the full mask (\SsNCand - \SsNOutFull)
  WdCmNLow                    compared stars with low-resolution windows only (\VcCmCompared - \VcCmCarrier)
  WdAroMult / WdAroMultAdv    median / adverse median upper limit as a multiple of the Arecibo EIRP (two figures)
  WdSixOcc / WdSixMed         sentences: effect of the windows at or above 600 GHz (s1_r42.json)
Checks I1-I6 below; drives: --drive N (N=1..3) must FAIL.
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
sys.path.insert(0, HERE)
OUT = 'numbers/survey_numbers_round4270.tex'
OUTP = 'numbers/survey_numbers_round4279.tex'
FINAL = os.environ.get('FINAL', '0') == '1'
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else 0
WORDS = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve']
C_KMS = 299792.458
#: orbital speed of the Doppler argument (instructions Part 1.2, G R2.2: "a 30 km/s orbit"); a definitional input
V_ORBIT_KMS = 30


def fail(msg):
    print('FAILED: ' + msg)
    raise SystemExit(1)


def macro_layer():
    """name -> last definition over every generated macro file except our own (the manuscript resolves the same way
    for every macro we read: none of them is redefined after its generator's file)."""
    vals = {}
    rx = re.compile(r'\\(?:newcommand|renewcommand|providecommand)\{\\([A-Za-z]+)\}\{((?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*)\}')
    files = sorted(f for f in os.listdir('numbers') if f.startswith('survey_numbers') and f.endswith('.tex')
                   and '_drive' not in f and f not in (os.path.basename(OUT), os.path.basename(OUTP)))
    for f in files:
        for line in open(os.path.join('numbers', f), encoding='utf-8', errors='ignore'):
            if line.lstrip().startswith('%'):
                continue
            for m in rx.finditer(line):
                if m.group(2) != '':
                    vals[m.group(1)] = m.group(2)
    return vals


def num(v):
    """'1.4\\times10^{15}' -> 1.4e15; '18' -> 18; '1\\,500' -> 1500."""
    s = v.replace('\\,', '').replace('{,}', '').replace('$', '').replace(' ', '')
    m = re.fullmatch(r'([+-]?[0-9.]+)(?:\\times10\^\{?([+-]?[0-9]+)\}?)?', s)
    if not m:
        raise ValueError('not a number: %r' % v)
    return float(m.group(1)) * (10.0 ** int(m.group(2)) if m.group(2) else 1.0)


def two_fig_int(x):
    """two significant figures, printed as an integer when >= 10 (70, 130, 1.2 -> '1.2')."""
    if x <= 0:
        raise ValueError(x)
    e = math.floor(math.log10(x))
    r = round(x, -(e - 1))
    return ('%d' % r) if r >= 10 else ('%.1f' % r)


M = []  # (name, value, meaning)


def m(name, value, meaning):
    assert re.fullmatch(r'Wd[A-Za-z]+', name), name
    M.append((name, str(value), meaning))


V = macro_layer()

# ---- pre-inspection mask (FREEZE section 2, M1) ---------------------------------------------------------------
import premask_r42 as pm  # noqa: E402
ntr = len(pm.KNOWN_LINES_GHZ)
nsp = len({pm._spec(k) for k in pm.KNOWN_LINES_GHZ})
if DRIVE == 1:
    ntr += 1
frz = open('FREEZE_r42.md', encoding='utf-8').read()
mm = re.search(r'\| M1 \| (\d+) transitions of (\d+) species', frz)
if not mm or (int(mm.group(1)), int(mm.group(2))) != (ntr, nsp):
    fail('I1 pre-inspection dictionary %d transitions / %d species differs from FREEZE_r42 M1 %s'
         % (ntr, nsp, mm.groups() if mm else None))
m('WdPreNTrans', ntr, 'transitions in the pre-inspection mask dictionary (FREEZE section 2, M1)')
m('WdPreNSpecies', WORDS[nsp], 'species of that dictionary, in words')

# ---- WP-A2 design (FREEZE section 4, visibility domain) --------------------------------------------------------
ma = re.search(r'\*\*(\d+) scored carriers at each of (\d+) powers ([0-9.]+), [0-9., ]+?([0-9.]+) [^*]*predicted P90\*\*', frz)
if not ma:
    fail('I2 the WP-A2 design sentence of FREEZE_r42 section 4 was not found')
pows = re.search(r'powers ([0-9., ]+?) [^0-9]', ma.group(0)).group(1).replace(',', ' ').split()
if DRIVE == 2:
    pows = pows[:-1]
if len(pows) != int(ma.group(2)):
    fail('I2 %d powers listed, %s stated' % (len(pows), ma.group(2)))
m('WdAtwoNCarr', ma.group(1), 'visibility injections: scored carriers per power (FREEZE section 4)')
m('WdAtwoNPowWord', WORDS[int(ma.group(2))], 'visibility injections: number of powers, in words')
m('WdAtwoPowLo', pows[0], 'lowest power, as a multiple of the predicted 90 per cent power')
m('WdAtwoPowHi', pows[-1], 'highest power, as a multiple of the predicted 90 per cent power')

# ---- star-free fields of the pre-stated rule (FREEZE section 5) -------------------------------------------------
ms = re.search(r'first (\d+) \((\d+) processed\)', frz)
if not ms or ms.group(2) != V.get('VaPcNFields'):
    fail('I3 FREEZE section 5 "first N (n processed)" not found or n differs from \\VaPcNFields %s'
         % V.get('VaPcNFields'))
m('WdPcNSel', ms.group(1), 'star-free 7 m fields selected by the pre-stated rule (of which \\VaPcNFields processed)')

# ---- low-resolution channel width to three figures ----------------------------------------------------------------
cw = num(V['ChanBModeMHz'])
m('WdChanLowMHz', '%.3g' % cw, 'modal low-resolution channel width (MHz), three figures (\\ChanBModeMHz)')

# ---- Doppler argument ---------------------------------------------------------------------------------------------
flo, fhi = num(V['SurvFreqLoA']), num(V['SurvFreqHiA'])
m('WdDopV', V_ORBIT_KMS, 'orbital speed of the Doppler argument (km/s)')
m('WdDopLo', '%.0f' % (V_ORBIT_KMS / C_KMS * flo * 1e3), 'Doppler shift (v/c) nu at \\SurvFreqLoA GHz (MHz)')
m('WdDopHi', '%.0f' % (V_ORBIT_KMS / C_KMS * fhi * 1e3), 'Doppler shift (v/c) nu at \\SurvFreqHiA GHz (MHz)')

# ---- simple differences ---------------------------------------------------------------------------------------------
nin = int(num(V['SsNCand'])) - int(num(V['SsNOutFull']))
m('WdNCandIn', nin, 'candidates of the main sample inside the full mask (\\SsNCand - \\SsNOutFull)')
ncl = int(num(V['VcCmCompared'])) - int(num(V['VcCmCarrier']))
m('WdCmNLow', ncl, 'stars of the centimetre comparison with low-resolution windows only')

# ---- the slot map decides which median feeds the Arecibo multiples --------------------------------------------------
SLOTMAP = json.load(open('r42inputs/I/slotmap_r42.json'))
med_src = SLOTMAP['derived']['median'].lstrip('\\')
adv_src = SLOTMAP['derived']['median_adverse'].lstrip('\\')
prov = json.load(open('r42inputs/I/provisional_r42.json'))
pv = {k: v for k, v in prov['alias'].items()}


def resolve(name):
    """value of a macro; a provisional macro resolves through its alias."""
    if name in pv:
        return resolve(pv[name].lstrip('\\'))
    if name not in V and os.environ.get('W42_PRE') == '1':
        # phase-2 install before the make (the make reruns this program after s1 has written the macro)
        print('WARNING: %s not in the macro layer yet (W42_PRE=1); placeholder value' % name)
        return '1'
    return V[name]


if FINAL and (med_src.startswith('WdProv') or adv_src.startswith('WdProv')):
    fail('I4 FINAL build but the median feeding the Arecibo multiples is provisional (%s, %s)' % (med_src, adv_src))
aro = num(V['AroEirp'])
m('WdAroMult', two_fig_int(num(resolve(med_src)) / aro), 'median upper limit / Arecibo EIRP (\\%s / \\AroEirp)' % med_src)
m('WdAroMultAdv', two_fig_int(num(resolve(adv_src)) / aro),
  'adverse median upper limit / Arecibo EIRP (\\%s / \\AroEirp)' % adv_src)

# ---- the >= 600 GHz sentences (WP-B1 step 6; s1_r42.json) ----------------------------------------------------------
s1 = json.load(open('s1_r42.json'))
mac = s1.get('macros', {})
nbest6 = int(num(V['SqNBestSixHundred']))
shift = float(num(V['SqSixHundredShift']))
nwin6 = int(num(V['SqNWinSixHundred']))
shift = 0.5 if DRIVE == 3 else shift
if nbest6 == 0 and shift == 0:
    m('WdSixOcc', r'Only \SqNWinSixHundred{} spectral windows lie above \YcCkFreqGHz\,GHz, none of them a most '
      r'sensitive window; removing them, or raising their coherence uncertainty to a factor \SqDecHiTen, leaves the '
      r'bound unchanged, inside the quoted range', 'sentence: >= 600 GHz windows and the occurrence bound')
    m('WdSixMed', r'No most sensitive window lies above \YcCkFreqGHz\,GHz, so removing the windows there, or raising '
      r'their uncertainty to a factor \SqDecHiTen, changes neither the median nor the count',
      'sentence: >= 600 GHz windows and the median/count')
else:
    fail('I5 the >= 600 GHz windows move the bound (shift %.3g, %d best windows above 600 GHz): write the sentence for '
         'that case (WdSixOcc/WdSixMed) before building' % (shift, nbest6))

# ---- P1-10/P1-11: the EBs of the frozen A3 list that could not be processed (pa_r42.py, \PaNEbDropped) ----------------
if 'PaNEbDropped' in V:
    _nd = int(num(V['PaNEbDropped']))
    if _nd == 0:
        m('WdDropSentence', r'Every EB of the windows not first read at the star (\PaNEbList{} EBs) could be processed; none '
          r'had to be dropped for missing raw data or calibration.', 'sentence: EBs that could not be processed (none)')
    else:
        m('WdDropSentence', r'\PaNEbDropped{} of the \PaNEbList{} EBs of the windows not first read at the star could not be '
          r'processed (missing raw data or calibration, as listed in the deposit).', 'sentence: EBs that could not be processed')

# ---- ruling R8: early script-calibrated EBs of the main sample kept without online flags, and the measured effect ------
#   count: census blocks recalibrated by their delivered scripts (r29 reflag record, how = legacy_*) not re-processed in
#   WP-A3 (r42inputs/P1/p1_manifest.csv); effect: the one script-calibrated test EB, chi01 Ori A002_X74deb6_Xff1, with
#   and without online flags (r42inputs/I/r8_chi01.json, made by r42inputs/I/code/r8_chi01.py on the P1 products)
import csv as _csv
if os.path.exists('r42inputs/P1/p1_manifest.csv'):
    _a3 = {r['eb'] for r in _csv.DictReader(open('r42inputs/P1/p1_manifest.csv'))}
    _leg = sorted({r['eb'] for r in _csv.DictReader(open('r29inputs/reflag/reflag_blocks_r29.csv'))
                   if r['how'].startswith('legacy') and r['set'] == 'census' and r['fate'] == 'recalibrated'} - _a3)
    _r8 = json.load(open('r42inputs/I/r8_chi01.json'))
    m('WdLegNoOF', WORDS[len(_leg)] if len(_leg) < len(WORDS) else len(_leg),
      'main-sample EBs calibrated by their delivered scripts and kept without online flags: %s' % ' '.join(_leg))
    m('WdLegDT', '%.1f' % _r8['max_dT'], 'largest change of T at the star with online flags, test EB %s' % _r8['eb'])
    m('WdLegNoisePct', '%.1f' % _r8['max_abs_noise_change_pct'], 'largest change of the noise with online flags (per cent)')

# ---- where the surplus sits (main reading, pre-inspection mask, by array; s2_r42 \SrSev/\SrTwl) -------------------------
if all(k in V for k in ('SrSevPreObs', 'SrSevPreExp', 'SrTwlPreObs', 'SrTwlPreExp')):
    _xs = num(V['SrSevPreObs']) - num(V['SrSevPreExp'])
    _xt = num(V['SrTwlPreObs']) - num(V['SrTwlPreExp'])
    if _xs >= 2 * max(_xt, 0):
        _w = 'The surplus sits mainly in the 7\\,m data (Table~\\ref{tab:chance}), but it is not confined to them'
    elif _xt > _xs:
        _w = ('The surplus is larger in the 12\\,m data than in the 7\\,m data (Table~\\ref{tab:chance}), so it is not '
              'confined to the 7\\,m array')
    else:
        _w = ('The surplus is shared by the 7\\,m and 12\\,m data (Table~\\ref{tab:chance}), so it is not confined to the '
              '7\\,m array')
    m('WdSurplusWhere', _w, 'sentence: where the main-reading surplus sits, by array (generated from the s2_r42 counts)')

# ---- I6: every name unique, letters only ----------------------------------------------------------------------------
names = [n for n, _, _ in M]
if len(set(names)) != len(names):
    fail('I6 duplicate macro names')

with open(OUT, 'w') as fh:
    fh.write('%% GENERATED by w42_gen.py (round 4270, r42-I) -- do not hand-edit.\n')
    for n, v, c in M:
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (n, v, c))
print('w42_gen: %s, %d macros' % (OUT, len(M)))

# ---- provisional set -------------------------------------------------------------------------------------------------
if FINAL:
    if os.path.exists(OUTP):
        os.remove(OUTP)
    print('w42_gen: FINAL=1 -- no provisional file')
else:
    with open(OUTP, 'w') as fh:
        fh.write('%% GENERATED by w42_gen.py (round 4279, r42-I) -- PROVISIONAL stand-ins (\\WdProv...) for '
                 'quantities not yet delivered by P1/P2.\n%% Each is an alias of an existing generated macro; the '
                 'FINAL build must contain none of them (w42gate.py G1).\n')
        for n, a in sorted(prov['alias'].items()):
            if not re.fullmatch(r'WdProv[A-Za-z]+', n):
                fail('I7 provisional name %s' % n)
            # a single-macro alias is written as its VALUE (gates such as headline_v437 read values, not expansions)
            ma_ = re.fullmatch(r'\\([A-Za-z]+)', a)
            val = V[ma_.group(1)] if ma_ and ma_.group(1) in V else a
            if ma_ and ma_.group(1) not in V:
                fail('I8 provisional %s aliases %s, which no generated macro file defines' % (n, a))
            fh.write('\\newcommand{\\%s}{%s}%% PROVISIONAL (= %s): %s\n' % (n, val, a, prov['meaning'].get(n, '')))
    print('w42_gen: %s, %d provisional macros' % (OUTP, len(prov['alias'])))
