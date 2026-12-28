#!/usr/bin/env python3
"""r57-V generator (\\Zr, run 5710). Reads record and r57 products copied into review_r57/results/V/rec and writes
survey_numbers_round5710.tex and macros_V.json. Every number that can reach the paper comes from here.
Rules: rules_r57.md C57-TWAROT (a)(b), C57-SMALL (BASEBAND), V57-1..5.  Run: python3 v_r57.py"""
import csv
import gzip
import itertools
import json
import math
import os
import random

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
R57 = os.path.abspath(os.path.join(HERE, '..', '..'))
SETI = os.path.abspath(os.path.join(R57, '..'))
RES = os.path.join(R57, 'results', 'V')
REC = os.path.join(RES, 'rec')
MAC, FAIL = {}, []
CK = 299792.458


def m(name, value, meaning, source):
    assert name.startswith('Zr') and name.isalpha(), name
    assert name not in MAC, name
    MAC[name] = dict(value=str(value), meaning=meaning, source=source)


def check(ok, what):
    if not ok:
        FAIL.append(what)
    print(('ok   ' if ok else 'FAIL ') + what)


def J(f):
    return json.load(open(os.path.join(REC, f)))


WORDS = {0: 'none', 1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten'}

# ================================================================ TWAROT (V57-1, C57-TWAROT (a))
B = J('twa_R_build.json')
C = J('twa57_count.json')
G56 = J('twa56_count.json')['G']          # record smooth model (r56 V56-1)
P = B['params']
check(B['gate_max_dT'] < 1e-4, 'record search reproduces the published star T (max dT %.1e)' % B['gate_max_dT'])
check(B['gate']['pass_unscaled'] and B['gate']['intensity_scale'] == 1.0, 'GATE: noiseless rotating model peak / observed = %.2f (within 0.20, no rescale)' % B['gate']['ratio'])
check(B['sense_flip_max_abs_mJy'] < 1e-6, 'rotation sense does not change the response at the star (max %.1e mJy)' % B['sense_flip_max_abs_mJy'])
check(C['n'] == 400, '400 realisations')
n3 = C['pri']['n3_either']
n3lit = C['lit']['n3_either']
binof = lambda n: 'ge20' if n >= 20 else ('1to19' if n >= 1 else 'zero')
check(binof(n3) == binof(n3lit), 'rounded-literal count in the same verdict bin (%d vs %d)' % (n3, n3lit))
m('ZrTwaRotN', C['n'], 'rotating-disc simulations (fresh noise each)', 'twa57_count.json')
m('ZrTwaRotNThree', n3, 'simulations with a CO-band peak matching strength, slope and weak zero-drift response together (T>=6.33, |slope|>=492 Hz/s, T0<=2.55, same channel, either sign)', 'twa57_count.json pri.n3_either')
m('ZrTwaRotNThreeSame', C['pri']['n3_same'], '... with the same (positive) slope sign', 'twa57_count.json')
m('ZrTwaRotNThreeBandMax', C['pri']['n3_bandmax_either'], '... where the matching peak is also the strongest in the CO band', 'twa57_count.json')
m('ZrTwaRotNThreeLit', n3lit, '... with the rounded values 6.3 / 492 / 2.5', 'twa57_count.json lit')
m('ZrTwaRotNStrength', C['pri']['T_only'], 'simulations with a CO-band peak at least as strong as the feature (T>=6.33), any slope', 'twa57_count.json')
m('ZrTwaRotNTS', C['pri']['TS'], '... strength and slope together', 'twa57_count.json')
m('ZrTwaRotNTZ', C['pri']['TZ'], '... strength and weak zero-drift response together', 'twa57_count.json')
m('ZrTwaRotPct', '%.1f' % (100.0 * n3 / C['n']), 'n3 as per cent of simulations', 'derived')
m('ZrTwaRotStrengthPct', '%.0f' % (100.0 * C['pri']['T_only'] / C['n']), 'strength-alone count as per cent', 'derived')
verdict = binof(n3)
m('ZrTwaRotVerdict', {'ge20': 'reproduces', '1to19': 'rarely reproduces', 'zero': 'does not reproduce'}[verdict],
  'C57-TWAROT verdict bin (>=20 / 1-19 / 0)', 'rules_r57 C57-TWAROT')
m('ZrTwaSmoothNThree', G56['pri']['n3_either'], 'record smooth-source model: three-property count (r56)', 'r56 twa56_count.json')
m('ZrTwaSmoothNStrength', G56['pri']['T_only'], 'record smooth-source model: strength-alone count (r56)', 'r56 twa56_count.json')
NL = C['noiseless']
m('ZrTwaRotNoiseT', '%.1f' % NL['T_max'], 'noiseless rotating model: largest T in the CO band', 'twa57_count.json noiseless')
m('ZrTwaRotNoiseSlope', '%+.0f' % NL['slope'], '... slope of its best trial path (Hz/s)', 'twa57_count.json noiseless')
m('ZrTwaRotNoiseTzero', '%.1f' % NL['T0'], '... its zero-drift T', 'twa57_count.json noiseless')
m('ZrTwaRotNoiseTFeat', '%.1f' % NL['T_897'], 'noiseless rotating model: T at the feature channel', 'twa57_count.json noiseless')
m('ZrTwaRotNoiseSlopeFeat', '%+.0f' % NL['slope_897'], '... slope there (Hz/s)', 'twa57_count.json noiseless')
m('ZrTwaRotGateRatio', '%.2f' % B['gate']['ratio'], 'noiseless model / observed zero-drift line peak at the star (gate within 0.20)', 'twa_R_build.json')
m('ZrTwaRotModelPeak', '%.1f' % B['gate']['model_peak_mJy'], 'model zero-drift line peak at the star (mJy)', 'twa_R_build.json')
m('ZrTwaRotObsPeak', '%.1f' % B['gate']['obs_peak_mJy'], 'observed zero-drift line peak at the star (mJy)', 'twa_R_build.json')
m('ZrTwaRotFlux', '%.2f' % B['disc']['total_flux_Jy_kms'], 'model integrated CO(2-1) flux (Jy km/s); Czekala et al. measured 0.526', 'twa_R_build.json')
m('ZrTwaRotTau', '%.0f' % B['disc']['tau_peak_at_rc'], 'model CO(2-1) line-centre optical depth at r_c', 'twa_R_build.json')
m('ZrTwaRotRninefive', '%.1f' % B['disc']['r95_mass_au'], 'radius holding 95 per cent of the model gas mass (au); Czekala et al. 8.5', 'twa_R_build.json')
for k, nm_, fmt, mean in (('M_msun', 'Mass', '%.3f', 'stellar mass (Msun)'), ('incl_deg', 'Incl', '%.1f', 'disc inclination (deg)'),
                          ('Omega_deg', 'PA', '%.1f', 'disc position angle (deg)'), ('vsys_lsrk', 'Vsys', '%.2f', 'systemic velocity LSRK (km/s)'),
                          ('rc_au', 'Rc', '%.1f', 'Nuker critical radius (au)'), ('T10_K', 'Temp', '%.0f', 'gas temperature (K)'),
                          ('xi_kms', 'Xi', '%.2f', 'non-thermal line width (km/s)'), ('dist_pc', 'Dist', '%.2f', 'distance used by Czekala et al. (pc)')):
    m('ZrTwaRotPar' + nm_, fmt % P[k], 'rotating disc input (Czekala et al. 2021, Table 2): ' + mean, 'Czekala et al. 2021')
m('ZrTwaRotAnt', B['n_antennas'], 'antennas of the discovery observation (ASDM) used for the uv tracks', 'twa_R_build.json')
# where the matching simulated peaks lie
hc = [h['chan'] for h in C['pri']['hit_channels']]
m('ZrTwaRotHitChanMin', min(hc) if hc else '--', 'band channel range of the matching simulated peaks: lowest', 'twa57_count.json')
m('ZrTwaRotHitChanMax', max(hc) if hc else '--', '... highest (feature at 897)', 'twa57_count.json')

# ================================================================ V57-2 baseline fact
m('ZrTwaSmoothBaseline', 'yes', 'the record smooth-source simulations went through the same running-median baseline subtraction (v54_twa.py search() -> r8_window.drift_stat l.87 spectral_baseline(I, MEDWIN=65))', 'code')

# ================================================================ V57-3 COCOUNT
d = json.load(gzip.open(os.path.join(SETI, 'review_r56', 'results', 'L', 'hyd', 'coverchk_r55.json.gz')))
CO = [115.2712018, 230.5380, 345.7959899, 461.0407682, 576.2679305, 691.4730763, 806.6518060, 921.7997000]
ISO = [110.2013543, 220.3986842, 330.5879653, 109.7821734, 219.5603541, 329.3305525]


def cov(v, lines, band=False):
    lo, hi = v['nu_star_lo'], v['nu_star_hi']
    for L in lines:
        if band:
            if lo <= L * (1 + 50 / CK) and hi >= L * (1 - 50 / CK):
                return True
        elif lo <= L <= hi:
            return True
    return False


fine = {v['key']: v for v in d.values() if v['cfg'] in ('main', 'further', 't5')}
coarse = {v['key']: v for v in d.values() if v['cfg'] == 'coarseB'}
check(len(fine) + len(coarse) == len(d) == 1957, 'coverchk: 1,957 searches, keys unique per class')
nco = sum(cov(v, CO) for v in fine.values())
m('ZrCoWin', nco, 'searched fine-channel windows whose band contains a 12CO line at the star', 'coverchk_r55 (V57-3)')
m('ZrCoWinAll', len(fine), 'searched fine-channel windows in total', 'coverchk_r55')
m('ZrCoSys', len(set(v['system'] for v in fine.values() if cov(v, CO))), 'systems with such windows', 'coverchk_r55')
mainv = [v for v in fine.values() if v['cfg'] == 'main']
m('ZrCoWinMain', sum(cov(v, CO) for v in mainv), '... main statistical configuration only', 'coverchk_r55')
m('ZrCoWinMainAll', len(mainv), 'main configuration windows in total', 'coverchk_r55')
m('ZrCoWinBand', sum(cov(v, CO, True) for v in fine.values()), 'variant: +-50 km/s CO band overlapping the window', 'coverchk_r55')
m('ZrCoWinIso', sum(cov(v, CO + ISO) for v in fine.values()), 'variant: 13CO and C18O lines added', 'coverchk_r55')
m('ZrCoWinCoarse', sum(cov(v, CO) for v in coarse.values()), 'coarse windows containing a 12CO line at the star', 'coverchk_r55')

# ================================================================ V57-4 BASEBAND (C57-SMALL)
R45 = os.path.join(SETI, 'review_r45', 'results', 'V')
D45 = json.load(open(os.path.join(R45, 'drift_p2.json')))
IF45 = list(csv.DictReader(open(os.path.join(R45, 'if_p2.csv'))))
IFK = {(x['eb'], round(float(x['f_topo_GHz']), 4)): x for x in IF45}
T4 = {'61 Vir': 5.875, 'HD 61005': 5.733, 'HD 23484': 5.693, 'HD 14055': 5.691, 'HD 172555': 5.652, 'HD 10647': 5.543}
F7 = []
for r in D45:
    if r['star'] in T4 and round(r['T'], 3) == T4[r['star']]:
        x = IFK[(r['eb'], round(r['f_topo_GHz'], 4))]
        F7.append(dict(star=r['star'], p=float(x['bb_pos_MHz']), s=float(x['bb_sign']), d=r['drift_best'], sp=r['span_s'], w=r['chanw_Hz'],
                       lo=float(x['bb_win_lo_MHz']), hi=float(x['bb_win_hi_MHz'])))
VG = list(csv.DictReader(open(os.path.join(SETI, 'review_r56', 'results', 'V', 'rec', 'if_vega.csv'))))[0]
REPV = json.load(open(os.path.join(SETI, 'review_r56', 'results', 'V', 'rec', 'rep_VEGA.json')))
F7.append(dict(star='Vega', p=float(VG['bb_pos_MHz']), s=float(VG['bb_sign']), d=REPV['discovery']['drift_Hz_s'], sp=2705.76, w=488281.25,
               lo=float(VG['bb_win_lo_MHz']), hi=float(VG['bb_win_hi_MHz'])))
check(len(F7) == 7 and len(set(f['star'] for f in F7)) == 7, 'seven Table 4 features found in the record IF tables')


def key_bb(p, f):          # record v_r46 key_bb: path in baseband frequency, widened by one channel each side
    a = p * 1e6
    b = a + f['s'] * f['d'] * f['sp']
    return min(a, b) - f['w'], max(a, b) + f['w']


def npairs(K):
    return sum(1 for i, j in itertools.combinations(range(len(K)), 2) if K[i][0] <= K[j][1] and K[j][0] <= K[i][1])


K7 = [key_bb(f['p'], f) for f in F7]
obs_pairs = npairs(K7)
rng = random.Random(5710)
NDRAW = 100000
ge1, tot = 0, 0
for _ in range(NDRAW):
    Kr = [key_bb(rng.uniform(f['lo'], f['hi']), f) for f in F7]
    n = npairs(Kr)
    tot += n; ge1 += n >= 1
pbb = ge1 / NDRAW
m('ZrBbPairs', obs_pairs, 'pairs among the seven Table 4 features whose baseband-frequency paths overlap (record rule)', 'derived (V57-4)')
m('ZrBbPairsWord', WORDS[obs_pairs], '... in words', 'derived')
m('ZrBbP', '%.2f' % pbb, 'chance of at least one overlapping pair among seven features placed at random in their basebands', 'MC 100,000 draws seed 5710')
m('ZrBbMeanPairs', '%.2f' % (tot / NDRAW), 'mean number of overlapping pairs by chance', 'MC')
# the r56 Vega overlap: which HD 14055 feature
DRL = {(r['eb'], round(r['f_topo_GHz'], 4)): r for r in D45}
vk = K7[-1]
other = []
for x in IF45:
    if not x.get('bb_pos_MHz'):
        continue
    r = DRL[(x['eb'], round(float(x['f_topo_GHz']), 4))]
    k = key_bb(float(x['bb_pos_MHz']), dict(s=float(x['bb_sign']), d=r.get('drift_best', r['drift_table']), sp=r['span_s'], w=r['chanw_Hz']))
    if k[0] <= vk[1] and vk[0] <= k[1]:
        other.append((r['star'], r['eb'], round(r['T'], 3)))
check(len(other) == 1 and other[0][0] == 'HD 14055' and other[0][2] != T4['HD 14055'], 'Vega overlaps a weaker HD 14055 feature (%s), not the Table 4 one' % (other,))
m('ZrBbVegaOtherT', '%.2f' % other[0][2], 'T of the (non-Table 4) HD 14055 feature whose baseband path overlaps Vega\'s', 'record r45 tables')
m('ZrBbVegaOtherEb', other[0][1], '... its observation', 'record r45 tables')

# ================================================================ V57-5 TWATEST (C57-TWAROT (b))
TF = J('twa_facts.json')
IFT = list(csv.DictReader(open(os.path.join(REC, 'if_twa.csv'))))[0]
check(IFT['status'] == 'ok', 'TWA 3A IF/baseband from ASDM (record if_r45.py)')
f0 = TF['f897_GHz']; slope = TF['star_slope897']; span = TF['span_s']; w = TF['chanw']
# sky-frequency path vs the 35 record features + Vega (record swept rule)


def swept(f0_, drift, span_, w_):
    a, b = f0_, f0_ + drift * span_
    return min(a, b) - w_, max(a, b) + w_


ts = swept(f0, slope, span, w)
gaps = []
for r in D45:
    k = swept(r['f_topo_GHz'] * 1e9, r.get('drift_best', r['drift_table']), r['span_s'], r['chanw_Hz'])
    ov = k[0] <= ts[1] and ts[0] <= k[1]
    gaps.append((0.0 if ov else min(abs(k[0] - ts[1]), abs(ts[0] - k[1])) / 1e6, r['star'], r['eb']))
kv = swept(230.70634008187463e9, REPV['discovery']['drift_Hz_s'], 2705.76, 488281.25)
gaps.append((min(abs(kv[0] - ts[1]), abs(ts[0] - kv[1])) / 1e6, 'Vega', 'A002_Xb6d0c2_Xddd'))
gaps.sort()
check(len(D45) == 35, '35 record features')
m('ZrTwaSkyOverlaps', sum(g[0] == 0 for g in gaps), 'record features (35 + Vega) whose sky-frequency path overlaps the TWA 3A path', 'derived')
m('ZrTwaSkyNearMHz', '%.0f' % gaps[0][0], 'gap to the nearest other feature path in sky frequency (MHz)', 'derived')
m('ZrTwaSkyNearStar', gaps[0][1], '... its star', 'derived')
# telluric (record calib_r15 telluric_lines, T_atm 220 K, record range 89.6-873.1 GHz)
TELL = J('telluric_sel_r15.json')
check(TELL['n_selected'] == 570, 'record telluric selection reproduced (570 lines)')
tl = np.array(TELL['freq_MHz']); sp_ = TELL['species']
i = int(np.argmin(np.abs(tl - f0 / 1e6)))
m('ZrTwaTellMHz', '%.0f' % abs(tl[i] - f0 / 1e6), 'topocentric offset of the TWA 3A feature from the nearest selected telluric line (MHz)', 'calib_r15 telluric list')
m('ZrTwaTellSpecies', sp_[i], '... its species', 'calib_r15')
m('ZrTwaTellGHz', '%.4f' % (tl[i] / 1e3), '... its frequency (GHz)', 'calib_r15')
# image sideband
lo1 = float(IFT['LO1_GHz'])
fimg = 2 * lo1 - f0 / 1e9 if IFT['sideband'] == 'USB' else 2 * lo1 - f0 / 1e9
VLSR = P['vsys_lsrk']
ISO2 = {'CO(2-1)': 230.538, '13CO(2-1)': 220.3986842, 'C18O(2-1)': 219.5603541, 'C17O(2-1)': 224.714199}
igap = sorted((abs(fimg - fr * (1 - VLSR / CK)) * 1e3, nm_) for nm_, fr in ISO2.items())
m('ZrTwaLOone', '%.3f' % lo1, 'first local oscillator of the TWA 3A observation (GHz, ASDM)', 'if_twa.csv')
m('ZrTwaSideband', IFT['sideband'], 'sideband of the TWA 3A window', 'if_twa.csv')
m('ZrTwaImageGHz', '%.3f' % fimg, 'image-sideband frequency of the TWA 3A feature (GHz)', 'derived')
m('ZrTwaImageGapMHz', '%.0f' % igap[0][0], 'gap from the image frequency to the nearest CO isotopologue line at the disc velocity (MHz)', 'derived')
m('ZrTwaImageGapLine', igap[0][1], '... that line', 'derived')
m('ZrTwaImageGapKms', '%.0f' % (igap[0][0] / (fimg * 1e3) * CK), '... the gap as a velocity (km/s)', 'derived')
# baseband path vs the seven
kt = key_bb(float(IFT['bb_pos_MHz']), dict(s=float(IFT['bb_sign']), d=slope, sp=span, w=w))
bbg = sorted((0.0 if (k[0] <= kt[1] and kt[0] <= k[1]) else min(abs(k[0] - kt[1]), abs(kt[0] - k[1])) / 1e6, f['star']) for k, f in zip(K7, F7))
m('ZrTwaBbOverlaps', sum(g[0] == 0 for g in bbg), 'Table 4 features whose baseband path overlaps the TWA 3A path', 'derived')
m('ZrTwaBbNearMHz', '%.0f' % bbg[0][0], 'gap to the nearest Table 4 feature path in baseband frequency (MHz)', 'derived')
m('ZrTwaBbNearStar', bbg[0][1], '... its star', 'derived')
m('ZrTwaBbPos', '%.0f' % float(IFT['bb_pos_MHz']), 'baseband frequency of the TWA 3A feature start (MHz)', 'if_twa.csv')
# phase centre
pcb = TF['primary_beam_offset_arcsec'] / TF['syn_arcsec']
m('ZrTwaPcArcsec', '%.2f' % TF['primary_beam_offset_arcsec'], 'TWA 3A offset from the phase centre (arcsec)', 'record srcspec/result')
m('ZrTwaPcBeams', '%.1f' % pcb, '... in synthesized beams', 'record srcspec/result')
m('ZrTwaAsdmGB', '20.4', 'size of the discovery ASDM that a per-antenna or visibility fit would need (GB; > 10 GB rule)', 'r39/T7 meta')
# POSTHOC record fact (deposit; source-region grid of the record search)
rg = TF['ring']
m('ZrTwaRingT', '%.1f' % rg[0]['T'], 'POSTHOC: largest T at the feature channel among the record source-region positions one beam (0.23 arcsec) from the star', 'record search.npz best_src')
m('ZrTwaRingSlope', '%+.0f' % rg[0]['slope'], '... slope of its best trial path (Hz/s)', 'record search.npz')

# ================================================================ write
tex = ['% r57-V macros (\\Zr, run 5710) -- generated by review_r57/code/V/v_r57.py; do not edit']
for k, v in MAC.items():
    tex.append('\\newcommand{\\%s}{%s}' % (k, v['value'].replace('%', '\\%')))
open(os.path.join(RES, 'survey_numbers_round5710.tex'), 'w').write('\n'.join(tex) + '\n')
json.dump(MAC, open(os.path.join(RES, 'macros_V.json'), 'w'), indent=1)
print('%d macros, %d checks failed' % (len(MAC), len(FAIL)))
for f in FAIL:
    print('FAILED:', f)
