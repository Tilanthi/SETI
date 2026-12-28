#!/usr/bin/env python3
"""r56-V generator (\\Yv, run 5610). Reads record and r56 products copied into review_r56/results/V/rec and writes
survey_numbers_round5610.tex, macros_V.json, table4_r56.csv, table4_r56.tex. Every number that can reach the paper comes from here.
Rules: rules_r56.md C56-TWA3, C56-HD14055, V56-1..5.  Run: python3 v_r56.py"""
import csv
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
R56 = os.path.abspath(os.path.join(HERE, '..', '..'))
RES = os.path.join(R56, 'results', 'V')
REC = os.path.join(RES, 'rec')
R55REC = os.path.join(R56, '..', 'review_r55', 'results', 'V', 'rec')
MAC, FAIL = {}, []


def m(name, value, meaning, source):
    assert name.startswith('Yv') and name.isalpha(), name
    assert name not in MAC, name
    MAC[name] = dict(value=str(value), meaning=meaning, source=source)


def check(ok, what):
    if not ok:
        FAIL.append(what)
    print(('ok   ' if ok else 'FAIL ') + what)


WORDS = {0: 'none', 1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten',
         11: 'eleven', 12: 'twelve', 13: 'thirteen', 14: 'fourteen', 15: 'fifteen', 16: 'sixteen', 20: 'twenty', 28: 'twenty-eight'}


def word(n):
    return WORDS.get(n, str(n))


def minus(s):
    return s.replace('-', '$-$') if s.startswith('-') else s


def thou(x):
    """integer with a thin space as thousands separator (MNRAS), sign as $-$"""
    s = ('{:+,}' if abs(x) >= 10000 else '{:+d}').format(int(round(x))).replace(',', '\\,')   # MNRAS: separator from 5 digits
    return minus(s)


# ---------------------------------------------------------------- TWA3 (V56-1, C56-TWA3)
TW = json.load(open(os.path.join(REC, 'twa56_count.json')))
G, K = TW['G'], TW['K']
check(G['gate_pass'] and K['gate_pass'] and G['n'] == 400 and K['n'] == 400, 'TWA rerun reproduces r54 record per realisation (gate)')
check(G['pri']['T_only'] == 144, 'strength-only count = record 144/400')
n3 = G['pri']['n3_either']
bin_ = 'ge20' if n3 >= 20 else ('one_to_19' if n3 >= 1 else 'zero')
binlit = 'ge20' if G['lit']['n3_either'] >= 20 else ('one_to_19' if G['lit']['n3_either'] >= 1 else 'zero')
check(bin_ == binlit, 'TWA verdict bin identical with rounded thresholds (%s/%s)' % (bin_, binlit))
src = 'hyd r56/v/twa/twa56_count.json (v56_twa.py rerun of r54 v54_twa.py, seed 5312, + v56_twa_count.py)'
m('YvTwaNThree', n3, 'disc+noise simulations (smooth-source model, of 400) with a CO-band feature matching all three properties of the '
  'TWA 3A feature: T >= 6.33, |slope| >= 492 Hz/s, T0 <= 2.55', src)
m('YvTwaNThreeWord', word(n3), '... in words', src)
m('YvTwaN', G['n'], 'number of disc+noise simulations', src)
m('YvTwaNThreeSame', G['pri']['n3_same'], '... of them with the slope of the same sign (positive)', src)
m('YvTwaNThreeStrongest', G['pri']['n3_bandmax_either'], '... where the strongest feature of the CO band itself matches all three', src)
m('YvTwaNThreeRounded', G['lit']['n3_either'], 'all-three count with the rounded table values T >= 6.3, |slope| >= 492, T0 <= 2.5', src)
m('YvTwaNStrength', G['pri']['T_only'], 'simulations with a feature at least as strong on a drifting path (record 144)', src)
m('YvTwaNStrengthSlope', G['pri']['TS'], 'simulations with a feature at least as strong and at least as steep (either sign)', src)
m('YvTwaNStrengthWeak', G['pri']['TZ'], 'simulations with a feature at least as strong and at least as weak at zero drift', src)
m('YvTwaNThreeKep', K['pri']['n3_either'], 'all-three count with the Keplerian disc model (failed peak check; deposit only)', src)
m('YvTwaTObs', '%.1f' % 6.3265767, 'T of the TWA 3A feature', 'r53 obs.json')
m('YvTwaTzeroObs', '%.1f' % 2.5482395, 'T0 of the TWA 3A feature (largest zero-drift T within +-2 channels)', 'r53 obs.json')
m('YvTwaSlopeObs', '+492', 'slope of the trial path with the largest T, TWA 3A feature (Hz/s)', 'r49 cofeat_rows.json')
m('YvTwaNoiselessT', '%.1f' % G['noiseless']['T_max'], 'largest T of the noiseless disc model in the CO band', src)
m('YvTwaVerdict', {'ge20': 'abstract may keep the clause', 'one_to_19': 'abstract drops the natural-explanation clause',
                   'zero': 'abstract drops TWA 3A or says not reproduced'}[bin_], 'C56-TWA3 verdict', 'rules_r56 C56-TWA3')
m('YvTwaPerCentThree', '%.1f' % (100.0 * n3 / G['n']), 'all-three share in per cent', src)

# ---------------------------------------------------------------- TWADV (V56-5)
prof = json.load(open(os.path.join(R55REC, 'twa_profile_r55.json')))
VDISC = 1.22   # Czekala et al. 2021, LSRK, disc systemic velocity
dv1 = prof[0]['v_feat'] - VDISC
dv2 = prof[1]['v_feat'] - VDISC
check(prof[0]['eb'] == 'A002_Xd40be0_X749c', 'first profile row = counted feature')
m('YvTwaDv', minus('%+.1f' % dv1), 'TWA 3A counted feature: velocity relative to the disc centre (km/s, radio LSRK)',
  'r55 twa_profile_r55.json v_feat - 1.22 (Czekala+2021)')
m('YvTwaDvSecond', minus('%+.1f' % dv2), 'TWA 3A second-observation feature relative to the disc centre (km/s)', 'same')
m('YvTwaVlsr', minus('%+.1f' % prof[0]['v_feat']), 'vLSR of the counted feature (km/s)', 'same')
m('YvTwaDisc', '+1.2', 'disc-centre vLSR (km/s), Czekala et al. 2021', 'literature')
check(abs(dv1 + 2.5) < 0.05, 'TWA 3A dv from disc centre = -2.5 (review value)')

# ---------------------------------------------------------------- REPEATMAX (V56-2) + Vega orbit (V56-4)
S53 = json.load(open(os.path.join(R55REC, 'sum_o53.json')))
AMP = json.load(open(os.path.join(R55REC, 'amp_scale.json')))
PK = {r['star']: r for r in csv.DictReader(open(os.path.join(R55REC, 'peaks7.csv')))}
T7 = {r['star']: r for r in csv.DictReader(open(os.path.join(R55REC, 'table7_v54.csv')))}
SV = json.load(open(os.path.join(REC, 'sum_vega.json')))['Vega']
THV = json.load(open(os.path.join(REC, 'thr_vega.json')))
REPV = json.load(open(os.path.join(REC, 'rep_VEGA.json')))
TRV = json.load(open(os.path.join(REC, 'trans_o_summary_vega.json')))
check(abs(THV['f50'] - 1.0227) < 1e-3 and THV['gate'], 'Vega threshold strength f50 computed with gate pass')
check(abs(REPV['discovery']['T_matched'] - 5.6675) < 1e-3, 'Vega discovery T rebuilt along its path = 5.67')
check(SV['n_ok'] == SV['n_obs'] == 11 and SV['N'] == 400, 'Vega orbit test: 11/11 observations ok, 400 orbits')
STARS = ['61 Vir', 'HD 61005', 'HD 23484', 'HD 14055', 'HD 172555', 'HD 10647']
TAG = {'61 Vir': 'Vir', 'HD 23484': 'Hdb', 'HD 14055': 'Hdc', 'HD 172555': 'Hdd', 'HD 10647': 'Hde', 'Vega': 'Vega', 'HD 61005': 'Hda'}
rows = []
for s in STARS + ['Vega']:
    if s == 'Vega':
        g = REPV['discovery']
        nu = 230.70265998983692
        row = dict(star='Vega', nu_star_GHz='%.4f' % nu, T='%.2f' % g['T_matched'], slope=thou(g['drift_Hz_s']),
                   other_obs=SV['n_obs'], largest_T='%.2f' % SV['star_max_T'], threshold='%.2f' % SV['T_fw'],
                   n_found=int(round(SV['P'] * SV['N'])), N=SV['N'], f50=THV['f50'], halfwidth_MHz=SV['halfwidth_MHz'],
                   outcome='not seen again', sample='bright star, outside the statistical sample')
    elif s == 'HD 61005':
        r = T7[s]
        row = dict(star=s, nu_star_GHz=r['nu_star_GHz'], T=r['T'], slope=thou(float(r['slope_Hz_s'])), other_obs=0, largest_T='–',
                   threshold='–', n_found=None, N=None, f50=AMP.get(s), halfwidth_MHz=None, outcome='not observed again', sample='main')
    else:
        r, x = T7[s], S53[s]
        n = x['P'] * x['N']
        check(abs(n - round(n)) < 1e-9, '%s recovered count integer (%g)' % (s, n))
        check(x['star_max_T'] < x['T_fw'] and not x['repeat'], '%s: largest T below threshold (no repeat)' % s)
        row = dict(star=s, nu_star_GHz=r['nu_star_GHz'], T=r['T'], slope=thou(float(r['slope_Hz_s'])), other_obs=x['n_obs'],
                   largest_T='%.2f' % x['star_max_T'], threshold='%.2f' % x['T_fw'], n_found=int(round(n)), N=x['N'], f50=AMP[s],
                   halfwidth_MHz=x['halfwidth_MHz'], outcome='not seen again', sample='main')
    rows.append(row)
    t = TAG[s]
    if row['n_found'] is not None:
        m('YvRep%sN' % t, row['n_found'], '%s: simulated carriers found again (of 400)' % s, 'r53 sum_o53.json / r56 sum_vega.json')
        m('YvRep%sPct' % t, '%.0f' % math.floor(100.0 * row['n_found'] / row['N'] + 0.5), '%s: per cent found again' % s, 'same')
        m('YvRep%sTmax' % t, row['largest_T'], '%s: largest T in the searched range of the other observations' % s, 'same')
        m('YvRep%sThr' % t, row['threshold'], '%s: threshold (noise passes in any other observation 1 time in 20)' % s, 'same')
        m('YvRep%sNobs' % t, row['other_obs'], '%s: number of other observations' % s, 'same')
# Vega-specific
m('YvVegaT', '%.2f' % REPV['discovery']['T_matched'], 'Vega feature T', 'rep_VEGA.json')
m('YvVegaFreq', '230.703', 'Vega feature frequency in the star frame (GHz)', 'r50 gas_v50.json')
m('YvVegaSlope', thou(REPV['discovery']['drift_Hz_s']), 'Vega feature: slope of the trial path with the largest T (Hz/s)', 'same')
m('YvVegaFfifty', '%.2f' % THV['f50'], 'Vega: threshold strength / measured strength (pick out half the time)', 'thr_vega.json')
m('YvVegaMass', '2.15', 'Vega mass used for its orbits (Msun; Yoon et al. 2010)', 'pre-registered rule V56-4')
dts = [p['dt_days'] for p in SV['per']]
m('YvVegaDtMin', minus('%+.0f' % min(dts)), 'Vega other observations: earliest (days from discovery)', 'sum_vega.json')
m('YvVegaDtMax', minus('%+.0f' % max(dts)), 'Vega other observations: latest (days)', 'sum_vega.json')
m('YvVegaHalfMHz', '%.0f' % SV['halfwidth_MHz'], 'Vega: half-width of the searched frequency range (MHz)', 'sum_vega.json')
m('YvVegaPdayLo', '%.1f' % SV['P_days_q'][0], 'Vega accepted orbits: shortest period (d)', 'sum_vega.json')
m('YvVegaPdayHi', '%.1f' % SV['P_days_q'][-1], 'Vega accepted orbits: longest period (d)', 'sum_vega.json')
# ranges over the five tested stars (main sample)
five = [r for r in rows if r['star'] not in ('HD 61005', 'Vega')]
m('YvRepTmaxLo', min(r['largest_T'] for r in five), 'largest T in the repeats, lowest of the five stars', 'sum_o53')
m('YvRepTmaxHi', max(r['largest_T'] for r in five), 'largest T in the repeats, highest of the five stars', 'sum_o53')
m('YvRepThrLo', min(r['threshold'] for r in five), 'repeat thresholds, lowest', 'sum_o53')
m('YvRepThrHi', max(r['threshold'] for r in five), 'repeat thresholds, highest', 'sum_o53')
gaps = [float(r['threshold']) - float(r['largest_T']) for r in five + [rows[-1]]]
m('YvRepGapMin', '%.2f' % min(gaps), 'smallest margin threshold - largest T (all tested stars incl. Vega)', 'sum_o53/sum_vega')
fifties = [AMP[s] for s in AMP if s != 'HD 161868' and s in PK] + [THV['f50']]
m('YvPickLo', '%.2f' % min(fifties), 'threshold strength / measured strength, lowest (six + Vega)', 'amp_scale.json/thr_vega.json')
m('YvPickHi', '%.2f' % max(fifties), 'threshold strength / measured strength, highest', 'same')
m('YvPickT', '5.5', 'T a carrier must reach to be picked out in the discovery observation', 'r53 v53_thr.py TSEL')
m('YvPickChan', '2', 'picked out / found again: strongest value within this many channels of the carrier path', 'v53_thr/o53_orbit ASSOC')
m('YvPickNper', '200', 'carriers per strength level in the pick-out calibration', 'v53_thr.py NPER')
m('YvPickNlev', '15', 'strength levels 0.50-1.20 of the measured strength', 'rules_r53 V53-2')
check(rows[3]['star'] == 'HD 14055' and rows[3]['n_found'] == 400, 'HD 14055: 400 of 400 found again (complete, not rounding)')

# ---------------------------------------------------------------- HD14055 (V56-3, C56-HD14055)
H = json.load(open(os.path.join(REC, 'hd14055_ext.json')))
check(H['gate_pass'], 'HD 14055 record grid reproduces published T at the feature channel (gate %.1e)' % H['gate_dT'])
allp = H['per_old'] + H['per_ext']
imax = max(range(len(allp)), key=lambda i: allp[i][1])
Tstar, Dstar = allp[imax][1], allp[imax][0]
moved = abs(Tstar - 5.6912) >= 0.05 or abs(Dstar - (-3857.3247)) > H['step']
check(not moved, 'HD 14055 maximum unchanged by the extended slope range (T %.3f at %.1f)' % (Tstar, Dstar))
edge = -H['dmax']
beyond = [p for p in H['per_old'] if p[0] < Dstar - 1e-6]
m('YvHdcTstar', '%.2f' % Tstar, 'HD 14055: largest T over the extended slope range', 'hd14055_ext.json')
m('YvHdcSlopeStar', thou(Dstar), 'HD 14055: slope at that maximum (Hz/s)', 'hd14055_ext.json')
m('YvHdcOldEdge', thou(edge), 'HD 14055 discovery observation: steepest trial slope of the survey grid (Hz/s)', 'result.json')
m('YvHdcStep', '%.0f' % H['step'], 'trial slope step (Hz/s)', 'result.json')
m('YvHdcStepsInside', '%d' % round((Dstar - edge) / H['step']), 'grid steps between the maximum and the grid edge', 'derived')
m('YvHdcExtEnd', thou(H['per_ext'][-1][0]), 'extended search reached this slope (Hz/s)', 'hd14055_ext.json')
m('YvHdcTbeyondOne', '%.2f' % sorted(beyond, key=lambda p: -p[0])[0][1], 'T one grid step steeper than the maximum', 'hd14055_ext.json')
m('YvHdcTextMax', '%.2f' % max(p[1] for p in H['per_ext']), 'largest T over the extension beyond the old grid', 'hd14055_ext.json')
m('YvHdcVerdict', 'maximum unchanged; 400 of 400 found again stands; edge note removed', 'C56-HD14055', 'rules_r56')

# ---------------------------------------------------------------- Vega instrument tests (V56-4)
import random
R45 = os.path.join(R56, '..', 'review_r45', 'results', 'V')
DRL = {(r['eb'], round(r['f_topo_GHz'], 4)): r for r in json.load(open(os.path.join(R45, 'drift_p2.json')))}
IFR = list(csv.DictReader(open(os.path.join(R45, 'if_p2.csv'))))
IFV = list(csv.DictReader(open(os.path.join(REC, 'if_vega.csv'))))[0]
ANT = json.load(open(os.path.join(REC, 'ant_vega.json')))
VF = json.load(open(os.path.join(REC, 'visfit_vega.json')))
VF = VF if 'status' in VF else list(VF.values())[0]
VFT = os.path.join(R55REC, '..', 'macros_V.json')
B55 = json.load(open(VFT))
FV, DV, SPANV, WV = 230.70634008187463e9, REPV['discovery']['drift_Hz_s'], 2705.76, 488281.25   # srcspec span (msmeta span_s)


def swept(f0, drift, span, w):
    a, b = f0, f0 + drift * span
    return min(a, b) - w, max(a, b) + w


vs = swept(FV, DV, SPANV, WV)
sky_hits, sky_gap = [], []
for r in DRL.values():
    k = swept(r['f_topo_GHz'] * 1e9, r.get('drift_best', r['drift_table']), r['span_s'], r['chanw_Hz'])
    ov = k[0] <= vs[1] and vs[0] <= k[1]
    if ov:
        sky_hits.append(r['star'])
    sky_gap.append((0.0 if ov else min(abs(k[0] - vs[1]), abs(vs[0] - k[1])) / 1e6, r['star']))
sky_gap.sort()
check(len(DRL) == 35 and not sky_hits, 'Vega path shares no sky frequency with the 35 record features')
m('YvVegaSkyN', len(DRL), 'record features whose sky-frequency paths were compared with Vega\'s', 'review_r45 drift_p2.json')
m('YvVegaSkyNearMHz', '%.0f' % sky_gap[0][0], 'gap to the nearest other feature path in sky frequency (MHz)', 'derived')
m('YvVegaSkyNearStar', sky_gap[0][1], '... its star', 'derived')
m('YvVegaTellMHz', B55['BvVegaTellMHz']['value'], 'offset from the nearest selected telluric line (MHz; record r55)', 'r55 \\BvVegaTellMHz')
lo1 = float(IFV['LO1_GHz'])
fimg = 2 * lo1 - FV / 1e9
CO_ISO = {'CO(2-1)': 230.538, '13CO(2-1)': 220.3986842, 'C18O(2-1)': 219.5603541, 'C17O(2-1)': 224.714199}
img_gap = min(abs(fimg - f * (1 + 13.5 / 299792.458)) * 1e3 for f in CO_ISO.values())   # at the star's velocity (v = -13.5 km/s)
check(IFV['sideband'] == 'USB' and img_gap > 100, 'Vega image-sideband frequency far from every CO isotopologue line')
m('YvVegaLOone', '%.3f' % lo1, 'first local oscillator of the Vega observation (GHz, ASDM)', 'if_vega.csv (r45 if_r45.py)')
m('YvVegaImageGHz', '%.3f' % fimg, 'image-sideband frequency of the Vega feature (GHz)', 'derived')
m('YvVegaImageGapMHz', '%.0f' % img_gap, 'gap from the image frequency to the nearest CO isotopologue line at the star velocity (MHz)', 'derived')


def bbkey(p, sgn, drift, span, w):
    a = p * 1e6
    b = a + sgn * drift * span
    return min(a, b) - w, max(a, b) + w


KB, KBn = [], []
for x in IFR:
    if not x.get('bb_pos_MHz'):
        continue
    r = DRL.get((x['eb'], round(float(x['f_topo_GHz']), 4)))
    KB.append(bbkey(float(x['bb_pos_MHz']), float(x['bb_sign']), r.get('drift_best', r['drift_table']), r['span_s'], r['chanw_Hz']))
    KBn.append(r['star'])
vb = bbkey(float(IFV['bb_pos_MHz']), float(IFV['bb_sign']), DV, SPANV, WV)
bb_hits = [n for k, n in zip(KB, KBn) if k[0] <= vb[1] and vb[0] <= k[1]]
rng = random.Random(5610)
nul = []
for _ in range(20000):    # record chance rule (v_r46 key_bb): redraw the start uniformly within the window's baseband span
    pp = rng.uniform(float(IFV['bb_win_lo_MHz']), float(IFV['bb_win_hi_MHz']))
    v_ = bbkey(pp, float(IFV['bb_sign']), DV, SPANV, WV)
    nul.append(sum(k[0] <= v_[1] and v_[0] <= k[1] for k in KB))
m('YvVegaBBHits', len(bb_hits), 'record features whose baseband-frequency path overlaps Vega\'s', 'derived (record key_bb rule)')
m('YvVegaBBHitStar', ', '.join(bb_hits), '... their stars', 'derived')
m('YvVegaBBExp', '%.2f' % (sum(nul) / len(nul)), 'overlaps expected by chance for one feature (start redrawn in its baseband window)', 'derived')
m('YvVegaBBPge', '%.2f' % (sum(x >= len(bb_hits) for x in nul) / len(nul)), '... chance of at least as many', 'derived')
m('YvVegaBBRecPairs', '4', 'record: baseband pairs among the strong features (r46 \\KvIntNBBPairs)', 'review_r46 results')
m('YvVegaBBRecExp', '4.5', 'record: expected by chance (r46 \\KvIntBBExp)', 'review_r46 results')
# per-antenna (record r48 ant_r48.py, rule N48-7)
check(abs(ANT['T_check'] - 5.6675) < 0.15, 'per-antenna: T rebuilt along the path reproduces the search (%.3f)' % ANT['T_check'])
check(not ANT['verdict_antenna_based'], 'per-antenna: Vega feature not antenna-based (N48-7 rule)')
m('YvVegaAntTcheck', '%.2f' % ANT['T_check'], 'per-antenna test: T rebuilt along the path from the re-fetched visibilities', 'ant_vega.json')
m('YvVegaAntChi', '%.1f' % ANT['chi2_peak'], 'antenna spread chi2 of the feature', 'ant_vega.json')
m('YvVegaAntDof', ANT['dof'], 'antennas used', 'ant_vega.json')
m('YvVegaAntInjMed', '%.1f' % ANT['inj']['chi2_median'], 'chi2 of carriers of the same strength injected at the star: median', 'ant_vega.json')
m('YvVegaAntInjQ', '%.1f' % ANT['inj']['chi2_q99'], '... 99th percentile', 'ant_vega.json')
m('YvVegaAntInjPct', '%.0f' % (100 * ANT['inj']['frac_chi2_ge_peak']), 'per cent of injected carriers with a spread at least as large', 'ant_vega.json')
m('YvVegaAntSpurPct', '%.0f' % (100 * ANT['spur']['frac_beyond_inj_q99']), 'per cent of one-antenna carriers of the same strength flagged', 'ant_vega.json')
# point-source fit (record visfit_r7y sign-fixed deposit copy; record rule Re/sigma >= 4, |Im/sigma| < 3, above all controls)
fs = VF['epoch']['first']['star']
nint0 = 34   # field 0 integrations (fieldsel.json; 34 of 182)
m('YvVegaFitRe', '%.1f' % fs['snr_re'], 'point-source fit at the star along the path (record fit, one field): Re/sigma', 'visfit_vega.json')
m('YvVegaFitIm', '%.1f' % fs['snr_im'], '... Im/sigma', 'visfit_vega.json')
m('YvVegaFitShare', '%d' % nint0, 'integrations in the single field the record fit uses (of 182)', 'fieldsel.json')
m('YvVegaFitExp', '%.1f' % (REPV['discovery']['T_matched'] * math.sqrt(nint0 / 182.0)), 'Re/sigma a steady carrier of the feature strength would give in that field (approx.)', 'derived')
m('YvVegaFitJointRe', '%.1f' % VF['joint_fields']['star']['snr_re'], 'all-field diagnostic fit (median-time convention, path offset ~7 channels): Re/sigma', 'visfit_vega.json')
m('YvVegaOffsetArcsec', '0.0004', 'Vega offset from the phase centre (arcsec)', 'srcspec l_star/m_star')

# ---------------------------------------------------------------- outputs
with open(os.path.join(RES, 'table4_r56.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['star', 'sample', 'nu_star_GHz', 'T', 'slope_Hz_s', 'other_obs', 'largest_T_found', 'threshold', 'found_again_of_400',
                'found_again_pct', 'pick_out_strength_ratio', 'searched_halfwidth_MHz', 'outcome'])
    for r in rows:
        w.writerow([r['star'], r['sample'], r['nu_star_GHz'], r['T'], r['slope'].replace('$-$', '-').replace('\\,', ''), r['other_obs'],
                    r['largest_T'], r['threshold'], '' if r['n_found'] is None else r['n_found'],
                    '' if r['n_found'] is None else '%.0f' % math.floor(100.0 * r['n_found'] / r['N'] + 0.5),
                    '' if r['f50'] is None else '%.3f' % r['f50'],
                    '' if r['halfwidth_MHz'] is None else '%.0f' % r['halfwidth_MHz'], r['outcome']])
with open(os.path.join(RES, 'table4_r56.tex'), 'w') as f:
    f.write('% r56-V Table 4 body (generated by code/V/v_r56.py). Columns: Star & nu* (GHz) & T & Slope (Hz s^-1) & Other obs. & '
            'Largest T & Threshold & Found again (of 400)\n')
    for r in rows:
        nf = '–' if r['n_found'] is None else str(r['n_found'])
        name = r['star'] + ('$^{a}$' if r['star'] == 'Vega' else '')
        f.write('%s & %s & %s & %s & %s & %s & %s & %s \\\\\n' % (name, r['nu_star_GHz'], r['T'], r['slope'], r['other_obs'],
                                                              r['largest_T'], r['threshold'], nf))
    f.write('% a: outside the statistical sample\n')
with open(os.path.join(RES, 'survey_numbers_round5610.tex'), 'w') as f:
    f.write('% r56-V macros (\\Yv, run 5610), generated by review_r56/code/V/v_r56.py — do not edit\n')
    for k, v in MAC.items():
        f.write('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%% %s\n' % (k, k, v['value'], v['meaning'][:120]))
json.dump(MAC, open(os.path.join(RES, 'macros_V.json'), 'w'), indent=1, ensure_ascii=False)
print('%d macros, %d checks failed' % (len(MAC), len(FAIL)))
if FAIL:
    print('FAILED:', FAIL)
