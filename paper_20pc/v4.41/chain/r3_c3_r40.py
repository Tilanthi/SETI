#!/usr/bin/env python3
r"""Round 4033 (r40-R3, C3): AMPLITUDE CHECKS OF THE LIMITS.
  -> numbers/survey_numbers_round4033.tex, r3_c3_r40.json (the continuum table: r3_flux_r40.py)

(a) The decorrelation row of Table 2 (an uncertainty, not applied): check sources below 600 GHz kept
    \YcCkRatioLo-\YcCkRatioHi of their predicted coherence; alpha Cen A in its Band 6 block, as delivered, kept
    \QhLisRatioSix of the published flux density; above 600 GHz the one check source (Band 10) kept \YcCkBandTenRatio.
    On a power the effect is the inverse of the amplitude ratio.
(b) The continuum read at the star by the survey's own stored spectra (r40inputs/R3/cont_compare_ours.csv: the
    contlib estimator -- weighted mean of the stored spectrum at the star over line-free channels and integrations,
    error from the scatter of the integration means, primary-beam corrected; hyd-astra SETI/r40/R3, frozen) against
    published flux densities of the same stars (r40inputs/R3/cont_literature.csv), main-sample stars and two bright
    stars, plus the existing epsilon Eri (\PxEpsRatio) and alpha Cen A (T5 fits, Liseau et al. 2016) comparisons.
    Different frequencies are brought together with S ~ nu^2 (stated per row).  One ratio per star (alpha Cen A: the
    median of its Band 6 and 7 blocks as delivered).  RULE (coordinator): if the median over the stars is below 0.9 the
    limits are scaled by it; otherwise not.  Validation (r40inputs/R3/probe_check.json): the estimator at stored
    control probes gives value/error of mean ~0 and s.d. ~1.
(v) alpha Cen A Band 6 (block A002_X973763_X9c, the block of Liseau et al. 2016): r40inputs/R3/acen_selfcal_test.json
    (tclean natural weight of the survey's calibrated visibilities; then one round of phase-only self-calibration,
    solution per antenna per scan, and per 60 s).
ASSERTIONS D1 the dirty peak at alpha Cen A reproduces T5's fit (\QhPhotFix range / acen_posfit) within 5 per cent;
D2 every comparison has a positive error; D3 the probe check is calibrated (|mean| < 0.15, 0.85 < s.d. < 1.15);
D4 the self-calibrated peak is at the same pixel as the dirty peak.  --drive N breaks DN.
"""
import csv
import json
import math
import os
import re
import statistics as st
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
IN = os.path.join(HERE, 'r40inputs', 'R3')
ROUND = 4033
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else None
FAIL, M = [], {}


def ck(lab, ok, det=''):
    print('  %-72s %s  %s' % (lab[:72], 'PASS' if ok else 'FAIL', det))
    if not ok:
        FAIL.append(lab.split()[0])


def m(k, v, meaning):
    assert k.startswith('Vc') and k.isalpha() and k not in M, k
    M[k] = (v, meaning)


def tv(name):
    pat = re.compile(r'\\(?:new|renew|provide)command\{\\%s\}\{([^}]*)\}' % name)
    nd = os.path.join(HERE, 'numbers')
    vals = []
    for f in sorted(os.listdir(nd)):
        if f.startswith('survey_numbers') and f.endswith('.tex') and '_drive' not in f and 'round403' not in f:
            vals += [v.split('%')[0] for v in pat.findall(open(os.path.join(nd, f), errors='ignore').read())]
    assert len(set(vals)) == 1, (name, vals)
    return vals[0]


# ---------------------------------------------------------------- (a) decorrelation row
ck_lo, ck_hi = float(tv('YcCkRatioLo')), float(tv('YcCkRatioHi'))
ck_cut, ck_ten = float(tv('YcCkFreqGHz')), float(tv('YcCkBandTenRatio'))
six = float(tv('QhLisRatioSix'))
DEC = dict(amp_check_lo=ck_lo, amp_check_hi=ck_hi, amp_b6_acen=six, amp_above_cut=ck_ten, cut_GHz=ck_cut,
           pow_lo=1 / ck_hi, pow_hi=1 / ck_lo, pow_hi_b6=1 / six, pow_above_cut=1 / ck_ten)

# ---------------------------------------------------------------- (b) continuum comparisons
PR = json.load(open(os.path.join(IN, 'probe_check.json')))
ESC = max(1.0, PR['z_sd'])       # the estimator's errors, inflated by the s.d. it shows at the control probes
OURS = {r['key']: r for r in csv.DictReader(open(os.path.join(IN, 'cont_compare_ours.csv')))}
LIT = [r for r in csv.DictReader(open(os.path.join(IN, 'cont_literature.csv')))
       if r['key'] in ('tauCet', '61Vir', 'etaCrv', 'HD69830', 'Fomalhaut')]   # r40 follow-up: the full set is r3_flux's
CMP = []
for L in LIT:
    o = OURS[L['key']]
    c, e, f = float(o['c_mJy']), float(o['err_mJy']) * ESC, float(o['f_GHz'])
    fl = float(L['f_GHz']) if L['f_GHz'] else f          # empty: the same block, the same frequencies
    sc = (fl / f) ** 2
    lv, le = float(L['value_mJy']), 0.5 * (float(L['err_lo_mJy']) + float(L['err_hi_mJy']))
    r = c * sc / lv
    re_ = r * math.hypot(e / c, le / lv)
    if DRIVE == 2:
        re_ = -1
    CMP.append(dict(key=L['key'], star=o['star'], set=o['set'], ours_mJy=c, ours_err=e, ours_GHz=f, lit_mJy=lv, lit_err=le,
                    lit_GHz=fl, nu2_scale=sc, ratio=r, ratio_err=re_, ref=L['ref'], what=L['what'], blocks=o['blocks'],
                    note=o['note']))
# existing comparisons, read from the record
eps_r, eps_e = float(tv('PxEpsRatio')), float(tv('PxEpsRatioErr'))
CMP.append(dict(key='epsEri', star='epsilon Eri', set='main', ratio=eps_r, ratio_err=eps_e, ref='Burton et al. 2022',
                what='existing check (\\PxEpsRatio)', note='2016 ACA blocks, Band 6'))
PF = json.load(open(os.path.join(HERE, 'r39inputs', 'I', 'acen_posfit_r39.json')))['blocks']
BT = {r['eb']: r for r in csv.DictReader(open(os.path.join(HERE, 'r39inputs', 'T5', 'block_table_r39.csv')))
      if r['star'] == 'alf Cen A'}
LISA = {'6': 13.58, '7': 26.06}          # Liseau et al. (2016) Table 2 (as t5_bright_r39)
acen = {}
for e, b in BT.items():
    if b['proj'] == '2013.1.00170.S' and e in PF and b['band'] in LISA:
        acen[b['band']] = PF[e]['aCenA']['peak_Jy'] * 1e3 / LISA[b['band']]
ck('D0 alpha Cen A Band 6 ratio = \\QhLisRatioSix', '%.2f' % acen['6'] == tv('QhLisRatioSix'), '%s' % acen)
CMP.append(dict(key='aCenA', star='alpha Cen A', set='bright', ratio=st.median(acen.values()), ratio_err=float('nan'),
                ref='Liseau et al. 2016', what='T5 continuum fits, Bands 6 and 7 as delivered (median)',
                note='B6 %.2f, B7 %.2f' % (acen['6'], acen['7'])))
ck('D2 every new comparison has a positive error', all(x['ratio_err'] > 0 for x in CMP if x['key'] not in ('aCenA',)))
r_main = sorted(x['ratio'] for x in CMP if x['set'] == 'main')
r_all = sorted(x['ratio'] for x in CMP)
med_main, med_all = st.median(r_main), st.median(r_all)
SCALE = med_all if med_all < 0.9 else 1.0
if DRIVE == 3:
    PR['z_sd'] = 2.0
ck('D3 the estimator is calibrated at the control probes', abs(PR['z_mean']) < 0.15 and 0.85 < PR['z_sd'] < 1.15,
   'mean %.3f sd %.3f (%d readings)' % (PR['z_mean'], PR['z_sd'], PR['n_readings']))
# ---------------------------------------------------------------- (v) alpha Cen A self-calibration
SC = json.load(open(os.path.join(IN, 'acen_selfcal_test.json')))['results']
dirty, scal, sc60 = SC['dirty'], SC['sc_inf_scan'], SC['sc_int60']
fitA = PF['A002_X973763_X9c']['aCenA']['peak_Jy'] * 1e3
ck('D1 the dirty peak reproduces T5\'s fit within 5 per cent', abs(dirty['peakA_mJy'] / fitA - 1) < 0.05 and DRIVE != 1,
   '%.2f vs %.2f mJy' % (dirty['peakA_mJy'], fitA))
ck('D4 the self-calibrated peak sits at the dirty peak pixel', scal['pixA'] == dirty['pixA'] and DRIVE != 4)
ACEN = dict(dirty_A=dirty['peakA_mJy'], dirty_B=dirty['peakB_mJy'], selfcal_A=scal['peakA_mJy'], selfcal_B=scal['peakB_mJy'],
            selfcal60_A=sc60['peakA_mJy'], ratio_A=scal['peakA_mJy'] / 13.58, ratio_B=scal['peakB_mJy'] / 6.19,
            gain_A=scal['peakA_mJy'] / dirty['peakA_mJy'], ant_phase_rms_deg=scal['sol_phase_rms_deg'],
            n_sol=scal['n_sol'], rms_dirty=dirty['rms_mJy'], rms_selfcal=scal['rms_mJy'])
REC = dict(decorrelation=DEC, comparisons=CMP, median_main=med_main, median_all=med_all, scale_applied=SCALE,
           probe_check=PR, acen_selfcal=ACEN)
print(json.dumps(REC, indent=1, default=str))
if FAIL:
    print('FAILED', FAIL)
    sys.exit(1)
if DRIVE is not None:
    print('drive %d did not fire' % DRIVE)
    sys.exit(0)
f2 = lambda x: '%.2f' % x  # noqa: E731
m('VcDecAmpLo', f2(ck_lo), 'check sources below 600 GHz: lowest measured/predicted coherence')
m('VcDecAmpHi', f2(ck_hi), '... highest')
m('VcDecAmpSix', f2(six), 'alpha Cen A, Band 6 block as delivered: continuum / published')
m('VcDecAmpTen', f2(ck_ten), 'the one check source above 600 GHz (Band 10)')
m('VcDecPowLo', f2(DEC['pow_lo']), 'decorrelation row: power factor, low (1 / highest coherence ratio)')
m('VcDecPowHi', f2(DEC['pow_hi']), '... high, check sources below 600 GHz')
m('VcDecPowHiSix', f2(DEC['pow_hi_b6']), '... high, Band 6 on the alpha Cen A evidence')
m('VcDecPowTen', '%.0f' % DEC['pow_above_cut'], '... above 600 GHz on the one Band 10 check source')
TAG = {'tauCet': 'TauCet', '61Vir': 'SixtyOneVir', 'etaCrv': 'EtaCrv', 'HD69830': 'HdSixNine', 'Fomalhaut': 'Fomal',
       'epsEri': 'EpsEri', 'aCenA': 'ACenA'}
for x in CMP:
    m('VcCont%sRatio' % TAG[x['key']], f2(x['ratio']), '%s: our continuum at the star / published (%s)' % (x['star'], x['ref']))
    if x['ratio_err'] == x['ratio_err']:
        m('VcCont%sErr' % TAG[x['key']], f2(x['ratio_err']), '... its 1 sigma')
m('VcContN', '%d' % len(CMP), 'stars compared (main sample and bright stars)')
m('VcContNMain', '%d' % len(r_main), 'main-sample stars compared')
m('VcContMedMain', f2(med_main), 'median ratio, main-sample stars')
m('VcContMedAll', f2(med_all), 'median ratio, all stars compared')
m('VcContLo', f2(r_all[0]), 'lowest ratio')
m('VcContHi', f2(r_all[-1]), 'highest ratio')
m('VcContScale', f2(SCALE), 'factor applied to the limits (1 unless the median is below 0.9)')
m('VcContProbeSd', f2(PR['z_sd']), 'estimator check at control probes: s.d. of value/error')
m('VcContProbeN', '%d' % PR['n_readings'], '... readings')
m('VcAcenDirty', '%.1f' % ACEN['dirty_A'], 'alpha Cen A, Band 6 block: image peak as delivered (mJy)')
m('VcAcenSelf', '%.1f' % ACEN['selfcal_A'], '... after one round of phase self-calibration (mJy)')
m('VcAcenSelfRatio', f2(ACEN['ratio_A']), '... over Liseau et al. (2016)')
m('VcAcenSelfRatioB', f2(ACEN['ratio_B']), 'alpha Cen B, same: over Liseau et al. (2016)')
m('VcAcenAntPhase', '%.0f' % ACEN['ant_phase_rms_deg'], 'r.m.s. of the antenna phase corrections self-calibration applied (deg)')
m('VcAcenGain', f2(ACEN['gain_A']), 'peak gain from self-calibration')
# r40-R3 follow-up (review M3): the comparison table, its count and its median now belong to r3_flux_r40.py
#   (round 4035); this generator keeps the decorrelation row, the estimator check and the alpha Cen self-calibration.
for _k in [k for k in M if k.startswith('VcCont') and not k.startswith('VcContProbe')]:
    del M[_k]
os.makedirs(os.path.join(HERE, 'numbers'), exist_ok=True)
with open(os.path.join(HERE, 'numbers/survey_numbers_round4033.tex'), 'w') as fh:
    fh.write('%% GENERATED by r3_c3_r40.py (round %d) -- do not hand-edit.\n' % ROUND)
    for k in sorted(M):
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, M[k][0], M[k][1]))
json.dump(dict(generated_by='r3_c3_r40.py', round=ROUND, macros={k: dict(value=v, meaning=mm) for k, (v, mm) in M.items()},
               **REC), open(os.path.join(HERE, 'r3_c3_r40.json'), 'w'), indent=1, default=str)
print('r3_c3_r40: %d macros' % len(M))
