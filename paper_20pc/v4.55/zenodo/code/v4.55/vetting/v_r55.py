#!/usr/bin/env python3
"""r55-V generator (\\Bv, run 5510). rules_r55 V55-1..3 (C55-ORB, C55-TWA2). No new simulation.
ORBDOC: documents the record orbit/repeat simulation behind Table 4 'Repeats' from its stored outputs:
  r52 o52_trans.py (orbit draws; trans_o_summary_r53.json = hyd r53/V/trans summary, md5 7d03bf2f, identical to r52 rec),
  r53 o53_orbit.py + o52_sum.py (later-epoch injection/search/threshold; sum_o53.json, post_o53.json), amp_scale.json, peaks7.csv,
  r55 frame check (framecheck.json from code/V/v55_framecheck.py on hyd), r54 table7_v54.csv (printed Table 4).
TWA2: cofeat_v49.csv (Table 2 rows), r49 zero-drift spectra at the star (spec npz, Sraw), dates from srcspec times (hyd, below).
Writes results/V/{survey_numbers_round5510.tex, macros_V.json}. Exits 1 on a failed check."""
import csv, json, math, os, sys
import numpy as np

B = '<work>/SETI/review_r55/results/V'
REC = B + '/rec'
CK = 299792.458
REO = ['61 Vir', 'HD 23484', 'HD 14055', 'HD 172555', 'HD 10647']          # Table 4 stars observed again (HD 61005 not)
FOUR = [s for s in REO if s != 'HD 23484']
NAME = {'61 Vir': 'Vir', 'HD 23484': 'HdTwoThree', 'HD 14055': 'HdOneFour', 'HD 172555': 'HdOneSevenTwo', 'HD 10647': 'HdOneZeroSix'}
WORDS = 'zero one two three four five six seven eight nine ten eleven twelve'.split()
M, FAIL = {}, []


def m(k, v, meaning, source):
    k = 'Bv' + k
    assert k.isalpha(), k
    assert k not in M, k
    M[k] = dict(value=str(v), meaning=meaning, source=source)


def check(c, msg):
    if not c:
        FAIL.append(msg)


def J(n):
    return json.load(open(os.path.join(REC, n)))


def pct(x):
    return int(math.floor(100 * x + 0.5))


def tm(x):
    return str(x).replace('-', '$-$')   # TeX minus


TR = J('trans_o_summary_r53.json')
SUM = J('sum_o53.json')
POST = J('post_o53.json')
AMP = J('amp_scale.json')
FC = J('framecheck.json')
PK = {r['star']: r for r in csv.DictReader(open(REC + '/peaks7.csv'))}
T4 = {r['star']: r for r in csv.DictReader(open(REC + '/table7_v54.csv'))}

# ================================================================ ORBDOC: record code facts (file:line in V.md)
m('OrbN', TR['61 Vir']['N'], 'accepted orbits per feature (first N survivors; o52_trans.py l.47, l.81, l.115)', 'o52_trans.py')
check(all(TR[s]['N'] == 400 and TR[s]['n_survivors_found'] >= 400 for s in REO), 'N=400 survivors per star')
check(all(SUM[s]['N'] == 400 for s in REO), 'sum N=400')
m('OrbSeed', TR['61 Vir']['seed'], 'seed (per star: seed + sum of character codes of the name; o52_trans.py l.53)', 'o52_trans.py')
m('OrbPmin', '0.5', 'shortest orbit drawn (days; o52_trans.py l.89)', 'o52_trans.py')
m('OrbMarginPct', '20', 'widest orbit drawn = 1.2 x radius where the circular acceleration equals the measured one minus half a step (o52_trans.py l.79, l.90)', 'o52_trans.py')
m('OrbMassPct', '10', 'stellar mass spread: lognormal, sigma 0.10 in ln M about the catalogue mass (peaks7.csv M_msun; o52_trans.py l.84)', 'o52_trans.py')
m('OrbStraightCh', 'one', 'straightness: max deviation from a least-squares line over the discovery integrations < 1 channel (o52_trans.py l.102-106)', 'o52_trans.py')
m('OrbAssocCh', '2', 'found = strongest feature in the searched range within +-2 channels of the injected path (o53_orbit.py l.63, l.280-290; o52_sum.py l.58)', 'o53_orbit.py')
m('OrbFalseWord', 'one time in twenty', 'threshold T_fw: noise passes it in at least one of the star\'s other observations 5 % of the time (o52_sum.py l.45-51)', 'o52_sum.py')
# slope tolerance = +- half the trial step
tol_rel = [FC[s]['tol_rel'] for s in REO]
tol_hz = [FC[s]['half_step'] for s in REO]
m('OrbTolHzLo', '%.0f' % min(tol_hz), 'slope acceptance: +- half the trial step (Hz/s), smallest (o52_trans.py l.65, l.99)', 'framecheck')
m('OrbTolHzHi', '%.0f' % max(tol_hz), '... largest', 'framecheck')
m('OrbTolPctLo', '%.1f' % (100 * min(tol_rel)), 'slope acceptance as per cent of the measured slope, smallest', 'framecheck')
m('OrbTolPctHi', '%.1f' % (100 * max(tol_rel)), '... largest (HD 23484)', 'framecheck')
# frame
obs_rel = [abs(FC[s]['obs_term_rel']) for s in REO]
m('OrbObsPctLo', '%.1f' % (100 * min(obs_rel)), 'observatory acceleration term in the data-frame slope, per cent of the slope, smallest (included; o52_trans.py l.74-77, l.98; o53_orbit.py l.127, l.230)', 'framecheck')
m('OrbObsPctHi', '%.1f' % (100 * max(obs_rel)), '... largest', 'framecheck')
m('OrbObsHalfLo', '%.2f' % min(abs(FC[s]['obs_term_over_halfstep']) for s in REO), 'observatory term / half step, smallest', 'framecheck')
m('OrbObsHalfHi', '%.2f' % max(abs(FC[s]['obs_term_over_halfstep']) for s in REO), '... largest', 'framecheck')
check(all(FC[s]['n_inside_with'] == 400 for s in REO), 'all stored orbits inside tolerance with observatory term')
check(all(abs(FC[s]['obs_term_Hz_s'] - FC[s]['obs_term_record']) < 1e-6 for s in REO), 'framecheck term = record vtp term')
m('OrbInsideWithoutLo', min(FC[s]['n_inside_without'] for s in REO), 'stored orbits that would stay inside the tolerance if the observatory term were dropped, smallest (of 400)', 'framecheck')
m('OrbInsideWithoutHi', max(FC[s]['n_inside_without'] for s in REO), '... largest', 'framecheck')
m('OrbFrameVerdict', 'intended frame', 'C55-ORB verdict: data channels topocentric (MS MEAS_FREQ_REF=5, raw CHAN_FREQ; search de-drifts on the raw grid); model slope includes the observatory term; later epochs converted per integration', 'V55-1')
# survivor periods and acceptance
pmin = min(TR[s]['P_days_q'][0] for s in REO); pmax = max(TR[s]['P_days_q'][4] for s in REO)
m('OrbPkeptLo', '%.1f' % pmin, 'shortest period among accepted orbits (days)', 'trans summary')
m('OrbPkeptHi', '%.1f' % pmax, 'longest period among accepted orbits (days)', 'trans summary')
m('OrbPmedLo', '%.1f' % min(TR[s]['P_days_q'][2] for s in REO), 'median period of accepted orbits, smallest (days)', 'trans summary')
m('OrbPmedHi', '%.1f' % max(TR[s]['P_days_q'][2] for s in REO), '... largest', 'trans summary')
check(abs(pmin - 0.56) < 0.01 and abs(pmax - 5.01) < 0.01, 'period range 0.56-5.01 d')
m('OrbKeptPermilLo', '%.1f' % (1000 * min(TR[s]['frac_kept'] for s in REO)), 'drawn orbits kept (per thousand), smallest', 'trans summary')
m('OrbKeptPermilHi', '%.1f' % (1000 * max(TR[s]['frac_kept'] for s in REO)), '... largest', 'trans summary')
m('OrbStraightPctLo', pct(min(TR[s]['straight_given_drift'] for s in REO)), 'slope-matched orbits that are also straight (%), smallest', 'trans summary')
m('OrbStraightPctHi', pct(max(TR[s]['straight_given_drift'] for s in REO)), '... largest', 'trans summary')
m('OrbHalfLo', '%.0f' % min(SUM[s]['halfwidth_MHz'] for s in REO), 'searched half-width at later epochs (MHz), smallest', 'sum_o53')
m('OrbHalfHi', '%.0f' % max(SUM[s]['halfwidth_MHz'] for s in REO), '... largest', 'sum_o53')
m('OrbAmpLo', '%.2f' % min(AMP[s] for s in REO), 'adopted strength / measured strength, smallest (threshold strength, r53 V53-2)', 'amp_scale')
m('OrbAmpHi', '%.2f' % max(AMP[s] for s in REO), '... largest', 'amp_scale')
m('OrbOutGridPctLo', pct(min(POST[s]['share_outside_grid'] for s in REO)), '(carrier, later observation) pairs drifting faster than that window\'s largest trial slope (%), smallest', 'post_o53')
m('OrbOutGridPctHi', pct(max(POST[s]['share_outside_grid'] for s in REO)), '... largest', 'post_o53')
# Table 4 repeats: unchanged, reproduced from record
for s in REO:
    p = pct(SUM[s]['P'])
    check(str(p) == T4[s]['repeats_pct'], 'Table 4 %s %s vs %s' % (s, p, T4[s]['repeats_pct']))
    check(abs(SUM[s]['P'] - POST[s]['P_uncond']) < 1e-9, 'post/sum %s' % s)
    m('Rep' + NAME[s], p, '%s: carriers found again (%%), unchanged' % s, 'sum_o53')
    m('Tfw' + NAME[s], '%.2f' % SUM[s]['T_fw'], '%s: repeat threshold' % s, 'sum_o53')
    check(not SUM[s]['repeat'], '%s no repeat' % s)
m('RepLo', min(pct(SUM[s]['P']) for s in FOUR), 'four stars other than HD 23484: lowest (%)', 'sum_o53')
m('RepHi', max(pct(SUM[s]['P']) for s in FOUR), '... highest', 'sum_o53')
m('NsimWord', WORDS[len(REO)], 'features simulated (stars observed again)', 'table7_v54')
m('NobsTot', sum(SUM[s]['n_obs'] for s in REO), 'later observations searched in total', 'sum_o53')

# ================================================================ TWA2
CO = [r for r in csv.DictReader(open(REC + '/cofeat_v49.csv')) if r['star'] == 'TWA 3A']
check(len(CO) == 2, 'TWA 3A two Table 2 rows')
a = [r for r in CO if r['eb'] == 'A002_Xd40be0_X749c'][0]
b = [r for r in CO if r['eb'] == 'A002_Xd3607d_X6487'][0]
check(float(b['T']) >= 5 and b['line'] == 'CO(2-1)', 'second row is a feature on CO(2-1)')
# dates from srcspec times on hyd (r55-V 13:18Z): X749c 2018-10-27 12:40-13:38 UTC; X6487 2018-10-16 14:53-15:51 UTC
dt_days = (27 + 13.15 / 24) - (16 + 15.37 / 24)
m('TwaNkept', 'two', 'Table 2 N for TWA 3A: unchanged (both observations have their strongest CO-band feature on the disc line)', 'cofeat_v49')
m('TwaFirstDate', '2018 October 27', 'counted feature: A002_Xd40be0_X749c (srcspec times)', 'hyd srcspec')
m('TwaSecDate', '2018 October 16', 'second Table 2 observation: A002_Xd3607d_X6487 (srcspec times)', 'hyd srcspec')
m('TwaSecDays', '%d' % round(dt_days), 'interval (days)', 'hyd srcspec')
m('TwaSecT', '%.1f' % float(b['T']), 'second: T', 'cofeat_v49')
m('TwaSecTzero', '%.1f' % float(b['T0']), 'second: T at zero drift', 'cofeat_v49')
m('TwaSecSlope', '%+d' % round(float(b['rate_Hz_s'])), 'second: slope of the trial path with the largest T (Hz/s)', 'cofeat_v49')
m('TwaSecDv', '%+.1f' % float(b['dv_radio_kms']), 'second: velocity relative to the binary catalogue velocity (radio, km/s)', 'cofeat_v49')
m('TwaSecVlsr', tm('%+.1f' % float(b['v_lsrk_kms'])), 'second: vLSR (LSRK, radio, km/s)', 'cofeat_v49')
m('TwaFirstVlsr', tm('%+.1f' % float(a['v_lsrk_kms'])), 'first: vLSR', 'cofeat_v49')
m('TwaFirstSlope', '%+d' % round(float(a['rate_Hz_s'])), 'first: slope', 'cofeat_v49')
m('TwaSep', '%.1f' % abs(float(a['v_lsrk_kms']) - float(b['v_lsrk_kms'])), 'velocity separation of the two features (km/s)', 'cofeat_v49')
VC = 1.22                                     # disc systemic vLSRK, Czekala et al. 2021 (ApJ 912, 6): 1.22 +- 0.02 km/s
m('TwaDiscCentre', '+1.2', 'disc systemic velocity vLSRK (Czekala et al. 2021)', 'literature')
VSYS_LSR = float(a['v_lsrk_kms']) - float(a['dv_radio_kms'])
rng = []
for r in (a, b):
    z = np.load(REC + '/%s_spec.npz' % r['eb'])
    vl = z['v_radio'] + VSYS_LSR
    S, e = z['Sraw'] * 1e3, z['e0'] * 1e3
    off = (np.abs(vl - VC) >= 12) & (np.abs(vl - VC) <= 40)
    base = float(np.median(S[off]))
    edges = np.arange(np.floor(VC - 15), np.ceil(VC + 15) + 1, 1.0)
    mu, er = [], []
    for lo in edges[:-1]:
        s = (vl >= lo) & (vl < lo + 1)
        mu.append(float((S[s] - base).mean())); er.append(float(np.sqrt((e[s] ** 2).sum()) / s.sum()))
    mu, er = np.array(mu), np.array(er)
    sig = mu > 3 * er
    k0 = int(np.flatnonzero((edges[:-1] <= VC) & (edges[1:] > VC))[0])
    check(sig[k0], 'disc centre bin significant %s' % r['eb'])
    i = k0
    while i - 1 >= 0 and sig[i - 1]:
        i -= 1
    j = k0
    while j + 1 < len(sig) and sig[j + 1]:
        j += 1
    lo_v, hi_v = edges[i], edges[j + 1]
    blue = edges[:-1][:k0 + 1][np.argmax(mu[:k0 + 1])] + 0.5
    red = edges[:-1][k0:][np.argmax(mu[k0:])] + 0.5
    inside = lo_v <= float(r['v_lsrk_kms']) <= hi_v
    rng.append(dict(eb=r['eb'], lo=float(lo_v), hi=float(hi_v), blue=float(blue), red=float(red), inside=bool(inside), base=base,
                    v_feat=float(r['v_lsrk_kms'])))
    check(inside, 'feature inside disc profile %s' % r['eb'])
json.dump(rng, open(REC + '/twa_profile_r55.json', 'w'), indent=1)
m('TwaDiscLo', tm('%+.0f' % max(x['lo'] for x in rng)), 'disc CO profile in our zero-drift spectra at the star: blue end (vLSR, km/s; narrower of the two observations)', 'V55-3')
m('TwaDiscHi', '%+.0f' % min(x['hi'] for x in rng), '... red end', 'V55-3')
m('TwaHornBlue', tm('%+.1f' % np.mean([x['blue'] for x in rng])), 'blue peak of the double-peaked profile (bin centre, vLSR)', 'V55-3')
m('TwaHornRed', '%+.1f' % np.mean([x['red'] for x in rng]), 'red peak (bin centre, vLSR)', 'V55-3')
m('TwaMatchWord', 'both', 'features inside the disc profile', 'V55-3')
m('TwaCatOffset', '%.1f' % (VC - VSYS_LSR), 'disc systemic minus the binary catalogue velocity used for Delta v (km/s) -- FLAG for Table 2 note c', 'cofeat_v49 + Czekala')

# Inputs: r50 gas_v50.json['vega'] (V50-6: T, frequencies, slope, nearest line, other EBs read at the star-frame frequency +-2 ch),
# r55-N br_out (512 blank-sky maxima of the same window), dates/array from hyd srcspec (r55-V read),
# nearest selected telluric line from the record calib_telluric_cols_r15.json (O3 231.2815 GHz).
VG = J('gas_v50.json')['vega']
VB = J('vega_blank_r55N.json')
cm = np.array(VB['ctrl_max'])
check(VG['eb'] == 'A002_Xb6d0c2_Xddd' and abs(VG['T'] - VB['star_max_unmasked']) < 1e-4, 'Vega record T = N reading')
check(len(cm) == 512, 'Vega 512 blank-sky positions')
m('VegaEb', 'A002_Xb6d0c2_Xddd', 'Vega feature: execution block (7 m array, six-field mosaic)', 'gas_v50 / srcspec')
m('VegaDate', '2016 August 16', 'date (srcspec times 01:11 UTC)', 'hyd srcspec')
m('VegaT', '%.2f' % VG['T'], 'T of the feature', 'gas_v50')
m('VegaFreq', '%.3f' % VG['f_star_GHz'], 'star-frame frequency (GHz)', 'gas_v50')
m('VegaSlope', tm('%+d' % round(VG['drift'])), 'slope of the trial path with the largest T (Hz/s)', 'gas_v50')
m('VegaAccel', '%.1f' % (abs(VG['drift']) * 299792458.0 / (VG['f_topo_GHz'] * 1e9)), 'implied line-of-sight acceleration (m s^-2)', 'D c / nu')
m('VegaCoMHz', '%.0f' % VG['line_off_MHz'], 'offset from CO(2-1), nearest molecular line (MHz), outside the line band', 'gas_v50')
tell_off = (231.281511 - VG['f_topo_GHz']) * 1e3
m('VegaTellMHz', '%.0f' % tell_off, 'offset (topocentric) from the nearest selected telluric line, O3 231.2815 GHz (MHz)', 'calib_telluric_cols_r15')
m('VegaBlankFive', int((cm >= 5).sum()), 'blank-sky positions of that window with maximum T >= 5 (of 512)', 'r55-N br_out')
m('VegaBlankFiveHalf', int((cm >= 5.5).sum()), '... >= 5.5', 'r55-N br_out')
m('VegaBlankAbove', int((cm >= VG['T']).sum()), '... >= the feature T', 'r55-N br_out')
m('VegaBlankMax', '%.2f' % cm.max(), 'strongest blank-sky position', 'r55-N br_out')
check(abs(cm.max() - VG['control_peak']) < 1e-4, 'blank max = r50 control peak')
oth = VG['others']
m('VegaNother', len(oth), 'other Vega observations covering the frequency (2016 Aug 14 - Sep 17)', 'gas_v50')
m('VegaNotherWord', WORDS[len(oth)], '... in words', 'gas_v50')
m('VegaOtherTmax', '%.1f' % max(o['T_at'] for o in oth), 'largest T at the feature frequency (fixed in the star frame, +-2 ch) in the other observations', 'gas_v50')
m('VegaOtherExpLo', '%.1f' % min(o['T_expect'] for o in oth), 'T expected there for a steady carrier of the feature flux, smallest', 'gas_v50')
m('VegaOtherExpHi', '%.1f' % max(o['T_expect'] for o in oth), '... largest', 'gas_v50')
m('VegaOtherExpMed', '%.1f' % float(np.median([o['T_expect'] for o in oth])), '... median', 'gas_v50')
m('VegaOrbit', 'not tested', 'no orbit/repeat simulation exists in the record for Vega', 'record search')
m('VegaInstr', 'none', 'single-antenna / shared-path / point-source checks done for the six strongest: none in the record for Vega', 'record search')

# ================================================================ write
if FAIL:
    print('FAILED:', FAIL); sys.exit(1)
json.dump(M, open(B + '/macros_V.json', 'w'), indent=1)
with open(B + '/survey_numbers_round5510.tex', 'w') as f:
    f.write('% r55-V macros (\\Bv, run 5510), generated by review_r55/code/V/v_r55.py -- do not edit\n')
    for k, v in M.items():
        f.write('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%% %s [%s]\n' % (k, k, v['value'], v['meaning'], v['source']))
print(len(M), 'macros, 0 checks failed')
print(json.dumps(rng))
for k, v in M.items():
    print(k, '=', v['value'])
