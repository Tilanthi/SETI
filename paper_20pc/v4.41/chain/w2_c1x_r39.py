#!/usr/bin/env python3
r"""w2_c1x_r39.py -- C1x: the repeat bound relative to the TRIGGER amplitude (writer W2, r39; proposed round 3975).

The repeat test bounds a stationary emitter to (T_rep + 5)/T_pers of the measured discovery peak S (repeat_r37.py,
\YaNFracBelow).  C1x asks for the PRIMARY statement relative to the amplitude that would only just have triggered the
discovery, A_trig = 5 sigma_disc = S * 5/T_star.  An emitter at A_trig would read T_pers,trig = T_pers * 5/T_star in
the combined repeat sessions, so its bound is (T_rep + 5) * T_star / (5 T_pers); the repeat EXCLUDES an emitter at the
trigger amplitude where this is below one.  Same tested set as recur_v411 / repeat_r37 (\RcNExcl): crossings with a
stationary repeat reading, unattributed, not data-quality flagged.

Also: the one-sided confidence of the "+5" margin under the measured null scatter of T_rep (\NuNullSd): a reading
5 units above the observed one is reached by noise with probability 1 - Phi(5/sd).

Writes numbers/survey_numbers_round3975.tex (\Xbc...) into --out.  Read-only on the chain.
D-SIGN (r39 T7): with --rbycross FILE (T7 repeat_R_by_crossing.csv) the crossings whose discovery is not at the star
(every repeat reading lost, R<0.5: the Lupus star's four and HD 110411) are dropped, and the repeat numbers are
also written for the remaining set (\XbcD...).  --extra FILE adds macro files (e.g. T7 round 3981) to the layer, for
the Arecibo multiples of the D-SIGN medians.
Usage: python3 w2_c1x_r39.py --chain /data/paper_build/r39/work/chain --out DIR [--rbycross F] [--extra F ...] [--drive 1]
Drive 1: drop one crossing from the tested set -> the assertion against \RcNExcl fails.
"""
import json, math, os, re, statistics, sys, glob

HERE = os.path.dirname(os.path.abspath(__file__))
# r39-I: chain defaults (make_v437.sh runs it with no arguments): the chain is this directory, the D-SIGN inputs are T7's
CH = sys.argv[sys.argv.index('--chain') + 1] if '--chain' in sys.argv else HERE
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else HERE
for _o, _f in (('--rbycross', 'repeat_R_by_crossing.csv'), ('--dcross', 'dsign_crossings.csv')):
    if _o not in sys.argv:
        sys.argv += [_o, os.path.join(HERE, 'r39inputs_T7', _f)]
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else 0
TRIG = 5.0


def layer():
    L = {}
    pat = re.compile(r'\\(?:new|renew|provide)command\{\\([A-Za-z]+)\}\{((?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*)\}')
    for p in sorted(glob.glob(os.path.join(CH, 'numbers/survey_numbers*.tex'))):
        if '_drive' in p:
            continue
        for mm in pat.finditer(open(p, errors='ignore').read()):
            L.setdefault(mm.group(1), mm.group(2))
    return L


LAY = layer()
for i, a in enumerate(sys.argv):
    if a == '--extra':
        pat = re.compile(r'\\(?:new|renew|provide)command\{\\([A-Za-z]+)\}\{((?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*)\}')
        for mm in pat.finditer(open(sys.argv[i + 1]).read()):
            LAY[mm.group(1)] = mm.group(2)
jl = lambda *p: json.load(open(os.path.join(CH, *p)))
RCOL = jl('recurcols_v411.json')
LED = jl('ledger.json')
REC = jl('r10inputs', 'recur_v411.json')['crossings']
LUNATTR = {(r['eb'], round(float(r['freq']), 4)) for r in LED['rows'] if not r['attributed']}
LDQ = {(r['eb'], round(float(r['freq']), 4)) for r in LED['rows'] if r.get('dq')}
K2CID = {'%s|%.6f' % (c['eb'], c['freq_GHz']): cid for cid, c in REC.items()}


def rkey(k):
    c = REC[K2CID[k]]
    return (c['eb'], round(float(c['freq_GHz']), 4))


QU = sorted(k for k, v in RCOL.items() if k != '_doc' and isinstance(v, dict) and v.get('T_rep') is not None
            and rkey(k) in LUNATTR and rkey(k) not in LDQ)
if DRIVE == 1:
    QU = QU[:-1]
if str(len(QU)) != LAY['RcNExcl']:
    print('FAILED: C1 the tested set is not \\RcNExcl: %d vs %s' % (len(QU), LAY['RcNExcl']))
    sys.exit(1)

SD = float(LAY['NuNullSd'])
rows = []
for k in QU:
    ts = float(REC[K2CID[k]]['tstar'])
    trep, tp = float(RCOL[k]['T_rep']), float(RCOL[k]['T_pers_full'])
    f_S = (trep + TRIG) / tp
    f_trig = (trep + TRIG) * ts / (TRIG * tp)
    f_trig_sd = (trep + TRIG * SD) * ts / (TRIG * tp)
    rows.append(dict(key=k, star=REC[K2CID[k]]['star'], T_star=ts, T_rep=trep, T_pers=tp, f_S=f_S, f_trig=f_trig,
                     f_trig_sd=f_trig_sd))
# identity: the bound relative to S reproduces \YaNFracBelow
nS = sum(r['f_S'] < 1 for r in rows)
assert str(nS) == LAY['YaNFracBelow'], (nS, LAY['YaNFracBelow'])
nT = sum(r['f_trig'] < 1 for r in rows)
nTsd = sum(r['f_trig_sd'] < 1 for r in rows)
medT = statistics.median(r['f_trig'] for r in rows)
conf = 0.5 * math.erfc(TRIG / SD / math.sqrt(2))     # P(noise exceeds +5 in T_rep) one-sided
sig = TRIG / SD
M = {
    'XbcRepTrigN': ('%d' % nT, 'tested crossings whose repeat excludes a stationary emitter at the trigger amplitude'),
    'XbcRepTrigNSd': ('%d' % nTsd, 'same with the +5 margin scaled by the null scatter'),
    'XbcRepTrigMed': ('%.2f' % medT, 'median bound as a fraction of the trigger amplitude'),
    'XbcRepMarginSig': ('%.1f' % sig, 'the +5 margin in units of the null scatter of T_rep'),
    'XbcRepDeepN': ('%d' % (len(QU) - int(LAY['YaNPowerLoMeas'])),
                    'tested crossings whose repeats meet the injection depth criterion (RcNExcl - YaNPowerLoMeas)'),
    'XbcRepMarginTailExp': ('%d' % round(math.log10(conf)), 'log10 of the one-sided tail of the +5 margin'),
}
# G2/C12: the family of readings and its Bonferroni bound, at the printed smallest P (text: '8 x 0.0117 = 0.094')
WORDS = {6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten', 11: 'eleven', 12: 'twelve'}
NG = int(LAY['YdGridN'])
PMIN = float(LAY['FfGridMinP'])
BONF = NG * PMIN
assert 0 < BONF < 1
M['XbcGridNWord'] = (WORDS[NG], 'number of comparisons in the family (word)')
M['XbcGridBonf'] = ('%.3f' % BONF if BONF < 0.1 else '%.2f' % BONF,
                    'Bonferroni bound on the smallest nominal P of the family, YdGridN x FfGridMinP')
# ---- D-SIGN repeat numbers
if '--rbycross' in sys.argv:
    import csv
    RB = list(csv.DictReader(open(sys.argv[sys.argv.index('--rbycross') + 1])))
    GONE = {r['cid'] for r in RB if int(r['lost']) > 0 and int(r['lost']) == int(r['n'])}
    # r39-I: a crossing counts at the star only where its window was read at the star (D-SIGN: 'as published'); the
    #   'limit divided by response' (AU Mic), re-extracted (Lupus star) and excluded (HD 110411) windows' crossings are
    #   not the star's -- the same rule as T7's crossing tallies (dsign_crossings.csv)
    _DC = list(csv.DictReader(open(sys.argv[sys.argv.index('--dcross') + 1])))
    _NOT = {(r['eb'], round(float(r['nu_topo_GHz']), 3)) for r in _DC if r['basis'] != 'as published'}
    GONE |= {cid for cid, c in REC.items() if (c['eb'], round(float(c['freq_GHz']), 3)) in _NOT
             and (c['eb'], round(float(c['freq_GHz']), 4)) in LUNATTR}
    INJ = json.load(open(os.path.join(CH, 'r37inputs', 'A1', 'inj_analysis_A1.json')))['unattr_S5T']['rows']
    rd = [r for r in rows if K2CID[r['key']] not in GONE]
    assert len(rows) - len(rd) == len(GONE & {K2CID[r['key']] for r in rows}), GONE
    shallow = sum(1 for r in rd if INJ[K2CID[r['key']]]['rec_stat'] < 0.9)
    assert shallow <= int(LAY['YaNPowerLoMeas'])
    selected = int(LAY['RcNUnattr']) - len(GONE)
    M['XbcDRepSel'] = ('%d' % selected, 'selected unattributed crossings at the star (RcNUnattr minus those not at the star)')
    M['XbcDRepTested'] = ('%d' % len(rd), 'of them with a separated observation at the discovery frequency')
    M['XbcDRepDeepN'] = ('%d' % (len(rd) - shallow), 'of them meeting the injection depth criterion')
    M['XbcDRepShallowN'] = ('%d' % shallow, 'too shallow to test')
    M['XbcDRepTrigN'] = ('%d' % sum(r['f_trig'] < 1 for r in rd), 'repeat excludes a stationary emitter at the trigger amplitude')
    M['XbcDRepTrigNSd'] = ('%d' % sum(r['f_trig_sd'] < 1 for r in rd), 'same, margin scaled by the null scatter')
    M['XbcDRepTrigMed'] = ('%.2f' % statistics.median(r['f_trig'] for r in rd), 'median bound / trigger amplitude')
    M['XbcDRepSNBelow'] = ('%d' % sum(r['f_S'] < 1 for r in rd), 'bound below the measured discovery peak')
    M['XbcDRepSMed'] = ('%.2f' % statistics.median(r['f_S'] for r in rd), 'median bound / measured peak')
    M['XbcDRepTRepMax'] = ('%+.2f' % max(r['T_rep'] for r in rd), 'largest combined repeat reading')
    M['XbcDRepNGone'] = ('%d' % len(GONE), 'tested crossings dropped: discovery not at the star')
    # r39-I (E1 M3): the selected and tested sets split by data set -- main sample (dsign_crossings.csv, read at the star)
    #   and the blocks searched last (the archival tail, outside the main-sample window catalogue)
    sys.path.insert(0, CH)
    import dsign_r39 as _DSR
    _ismain = lambda k: _DSR.crossing_basis(rkey(k)[0], rkey(k)[1]) is not None  # noqa: E731
    _nmain_t = sum(1 for r in rd if _ismain(r['key']))
    # r40-I pass 2b: the re-extractions' new unattributed crossings (R1) were never in the repeat selection
    import t1d_basis_r39 as _T1DB
    _nsel_main = (int(LAY['XcDCrossUnattr']) - _T1DB.reext_new_unattributed()) if 'XcDCrossUnattr' in LAY else None
    M['XbcDRepTestedMain'] = ('%d' % _nmain_t, 'tested crossings of the main sample')
    M['XbcDRepTestedTail'] = ('%d' % (len(rd) - _nmain_t), 'tested crossings from the blocks searched last')
    if _nsel_main is not None:
        M['XbcDRepSelMain'] = ('%d' % _nsel_main, 'selected: the unattributed crossings at the stars of the main sample')
        M['XbcDRepSelTail'] = ('%d' % (selected - _nsel_main), 'selected: from the blocks searched last')
    M['XbcDRepSMedThree'] = ('%.3f' % statistics.median(r['f_S'] for r in rd), 'median bound / measured peak, 3 places')
    M['XbcDRepTrigMedThree'] = ('%.3f' % statistics.median(r['f_trig'] for r in rd), 'median bound / trigger amplitude, 3 places')
    # r39-I (review E2 minor 1): the repeats excluding the trigger amplitude split by the depth test; a shallow repeat
    #   can exclude it only through a negative combined reading (asserted)
    _sh = [r for r in rd if INJ[K2CID[r['key']]]['rec_stat'] < 0.9]
    _dp = [r for r in rd if INJ[K2CID[r['key']]]['rec_stat'] >= 0.9]
    _shx = [r for r in _sh if r['f_trig'] < 1]
    assert all(r['T_rep'] < 0 for r in _shx), ('a shallow repeat excludes with a non-negative reading',
                                               [(r['key'], r['T_rep']) for r in _shx if r['T_rep'] >= 0])
    M['XbcDRepTrigShallowN'] = ('%d' % len(_shx), 'repeats too shallow by the depth test that still fall below the '
                                'trigger amplitude (each with a negative combined reading)')
    M['XbcDRepTrigDeepN'] = ('%d' % sum(1 for r in _dp if r['f_trig'] < 1), 'deep repeats excluding the trigger amplitude')
# ---- D-SIGN visibility-test counts (vis_r37.json rows restricted to the crossings at the star, T7 dsign_crossings.csv)
if '--dcross' in sys.argv:
    import csv
    DC = list(csv.DictReader(open(sys.argv[sys.argv.index('--dcross') + 1])))
    DC = [r for r in DC if r['basis'] == 'as published']
    KEEP = {(r['eb'], round(float(r['nu_topo_GHz']), 3)) for r in DC}
    VR = json.load(open(os.path.join(CH, 'vis_r37.json')))['rows']
    vk = [r for r in VR if (r['eb'], round(float(r['f_topo_GHz']), 3)) in KEEP]
    assert len(vk) == len(DC), (len(vk), len(DC))
    fit = [r for r in vk if r['fit_status'] in ('localised', 'not localised')]
    M['XbcDVisNFit'] = ('%d' % len(fit), 'D-SIGN crossings with a visibility fit')
    M['XbcDVisNPass'] = ('%d' % sum(1 for r in vk if r.get('positive_response')), 'of them with a positive response')
    M['XbcDVisNFitUn'] = ('%d' % sum(1 for r in fit if not r['attributed']), 'unattributed, fitted')
    M['XbcDVisNPassUn'] = ('%d' % sum(1 for r in vk if r.get('positive_response') and not r['attributed']),
                          'unattributed, positive response')
os.makedirs(os.path.join(OUT, 'numbers'), exist_ok=True)
sfx = '' if DRIVE == 0 else '_drive%d' % DRIVE
with open(os.path.join(OUT, 'numbers/survey_numbers_round3975%s.tex' % sfx), 'w') as fh:
    fh.write('% GENERATED by w2_c1x_r39.py (round 3975) -- do not hand-edit.\n')
    for k, (v, d) in M.items():
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, v, d))
json.dump(dict(rows=rows, n_S=nS, n_trig=nT, n_trig_sd=nTsd, med_trig=medT, null_sd=SD, tail=conf),
          open(os.path.join(OUT, 'w2_c1x_r39%s.json' % sfx), 'w'), indent=1)
print('C1x: tested %d; bounded below S %d; exclude trigger amplitude %d (sd-scaled %d); median f_trig %.2f; '
      '+5 = %.1f sd, tail %.1e' % (len(rows), nS, nT, nTsd, medT, sig, conf))
