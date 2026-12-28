#!/usr/bin/env python3
r"""r52-L generator (prefix \Ql, run 5240; rules_r52 L52-1..6). ONE command:
Runs cover_r52.py (COVER, union coverage, q(nu)=max over windows) and adds BLRESP (peak-channel response in threshold powers and
the Breakthrough Listen ratio), COH (facts + the 0.59 scenario), LUPUS (frame and mask check), LOWRES and SMALL facts.
Writes results/L/{survey_numbers_round5240.tex, macros_L.json, blresp_L.csv, cover_L.json, cover_systems_L.csv}.
"""
import csv, gzip, json, math, os, re, runpy, statistics as st, sys
import numpy as np

R52 = '<work>/SETI/review_r52'
OUT = os.path.join(R52, 'results', 'L')
CHAIN = '<work>/SETI/r51build/i51/chain'
R48L = '<work>/SETI/review_r48/results/L'
MAC, FAIL = {}, []


def m(k, v, meaning, source):
    assert re.fullmatch(r'Ql[A-Za-z]+', k), k
    assert k not in MAC, k
    MAC[k] = dict(value=str(v), meaning=meaning, source=source)


def ck(label, ok, detail=''):
    print('  [%s] %s %s' % ('ok' if ok else 'FAIL', label, detail))
    if not ok:
        FAIL.append(label)


def rows(p):
    return list(csv.DictReader(open(p, encoding='utf-8-sig')))


def sci(x, nd=1):
    e = int(math.floor(math.log10(abs(x))))
    mnt = round(x / 10 ** e, nd)
    if mnt >= 10:
        mnt /= 10; e += 1
    return '%.*f\\times10^{%d}' % (nd, mnt, e)


def recmac(name):
    for f in sorted(os.listdir(os.path.join(CHAIN, 'numbers'))):
        if f.endswith('.tex'):
            mm = re.search(r'\\(?:re|provide)?newcommand\{\\%s\}\{([^}%%\n]*)\}' % name, open(os.path.join(CHAIN, 'numbers', f), errors='ignore').read())
            if mm:
                return mm.group(1).strip()
    raise KeyError(name)


# ================================================================ COVER (cover_r52.py, pre-registered L52-1..5)
g = runpy.run_path(os.path.join(R52, 'code', 'L', 'cover_r52.py'), run_name='cover')
C = json.load(open(os.path.join(OUT, 'cover_L.json')))
ck('COVER checks all pass', not C['checks_failed'], C['checks_failed'])
m('QlCovExpSix', '%.2f' % C['lam6_union'], 'expected detections, 1e15 W transmitter at a uniform frequency in Band 6 in every system, union coverage (q = max over windows)', 'cover_L.json')
m('QlCovNonePct', '%.0f' % (100 * C['P6_union']), 'chance of no detection in that case (per cent)', 'cover_L.json')
m('QlCovExpSixSingle', '%.2f' % C['lam6_single'], 'same with only the most sensitive window per system (v4.51 value, check)', 'cover_L.json')
m('QlCovNoneSinglePct', '%.0f' % (100 * C['P6_single']), 'chance of none, most sensitive window only (v4.51, check)', 'cover_L.json')
m('QlCovNSysSix', int(C['n_sys_B6_union']), 'systems with any searched fine-channel frequency in Band 6', 'cover_L.json')
m('QlCovNSysSixSingle', int(C['n_sys_B6_single']), 'systems whose most sensitive window is in Band 6 (v4.51)', 'cover_L.json')
m('QlCovWidthMed', '%.1f' % C['median_width_union_GHz'], 'median total width searched per system, all fine-channel windows with a limit, lines masked (GHz)', 'cover_L.json')
m('QlCovWidthSum', '%.0f' % C['total_width_union_GHz'], 'total width searched summed over the 60 systems (GHz)', 'cover_L.json')
m('QlCovSliceMed', '%.1f' % C['median_slice_GHz'], 'median width of the most sensitive window outside the line bands (GHz)', 'slices_P.csv')
m('QlCovExpAll', '%.2f' % C['lamAll_union'], 'expected detections, transmitter uniform over ALMA Bands 3-10 (676 GHz)', 'cover_L.json')
m('QlCovNoneAllPct', '%.0f' % (100 * C['PAll_union']), 'chance of none in that case (per cent)', 'cover_L.json')
m('QlCovAllGHz', '%d' % C['all_bands_GHz'], 'total width of ALMA Bands 3-10 used (GHz)', 'band edges L52-4')
m('QlPerGHz', '%.2g' % C['n95_per_GHz_union'], '95 per cent upper limit at 1e15 W: transmitters per system per GHz (3/sum of q x width)', 'cover_L.json')
m('QlPerGHzSingle', '%.2g' % C['n95_per_GHz_single'], 'same with only the most sensitive window (check only)', 'cover_L.json')
m('QlPerBandSix', '%.1f' % C['n95_B6_per_system_union'], 'that limit times 64 GHz: transmitters per system allowed across Band 6', 'cover_L.json')
m('QlPerBandSixWord', 'about %s' % ['zero', 'one', 'two', 'three', 'four', 'five', 'six'][int(round(C['n95_B6_per_system_union']))], 'same in words', 'cover_L.json')
m('QlSumQW', '%.0f' % C['sum_intq_union_GHz'], 'sum over systems of q x width at 1e15 W (GHz)', 'cover_L.json')
m('QlFUnion', '%.1f' % (100 * C['f95_union']), 'f95 at 1e15 W on union coverage (per cent; L.md only)', 'cover_L.json')
m('QlCovExpSixSixteen', '%.2f' % C['lam6_union_1e16'], 'expected Band-6 detections at 1e16 W, union coverage', 'cover_L.json')
m('QlCovNoneSixteenPct', '%.0f' % (100 * C['P6_union_1e16']), 'chance of none at 1e16 W (per cent)', 'cover_L.json')
m('QlCovNOtherWin', int(C['n_other_obs_windows_used']), 'other-observation fine windows with a limit in the union', 'cover_L.json')
m('QlCovNMainWin', int(C['n_fine_main_windows']), 'main-observation fine windows with a limit in the union', 'cover_L.json')
ck('C52-3: expected Band-6 detections < 0.69 ("probably found nothing" survives)', C['lam6_union'] < 0.69, '%.3f' % C['lam6_union'])

# ================================================================ BLRESP (L52-6): peak-channel response
PN = {1: float(recmac('RlPeakFracNOne')), 2: float(recmac('RlPeakFracNTwo'))}
WL = {r['key']: r for r in rows(os.path.join(CHAIN, 'r2c4', 'window_limits.csv'))}
S14 = rows(os.path.join(CHAIN, 'r44inputs/R44/results/L/s14/further_window_limits.csv'))
SL = {r['system']: r for r in rows(os.path.join(R48L, 'system_limits_L.csv'))}
NOFS = {}
for s, r in SL.items():
    k = r['best_window']
    if k in WL:
        NOFS[s] = int(float(WL[k]['N']))
    else:
        eb = k.split('|')[1]; nu = float(k.split('|')[2].split()[0])
        x = [f for f in S14 if f['eb'] == eb and abs(min(float(f['nu_lo']), float(f['nu_hi'])) - nu) < 0.01]
        NOFS[s] = int(float(x[0]['N'])) if x and x[0]['N'] else -1
# POSTHOC (L.md): eps Eri limit EB A002_Xe59f51_X1822 has no N in s14; its MOUS sibling A002_Xe539c7_X12189 (same set-up, 976.6 kHz) has N = 2.
# 51 Eri limit window has N = 4 (no stored share): the N = 2 share is used, an upper bound on its factor (more averaging keeps more in one channel).
if NOFS.get('eps Eri') == -1:
    NOFS['eps Eri'] = int(float(WL['eps Eri|A002_Xe539c7_X12189|229.112260']['N']))
NOFS = {k: (2 if v == 4 else v) for k, v in NOFS.items()}
ck('every limit window has N = 1 or 2 (peak fraction known)', all(v in (1, 2) for v in NOFS.values()), {s: v for s, v in NOFS.items() if v not in (1, 2)})
BL = rows(os.path.join(R48L, 'bl_threshold_L.csv'))
out = []
for r in BL:
    p = PN.get(NOFS.get(r['system'], 1), PN[1])
    out.append(dict(system=r['system'], N=NOFS.get(r['system']), peak_frac=p, ours_thr_ideal_W=float(r['ours_thr_W']),
                    ours_thr_resp_W=float(r['ours_thr_W']) / p, bl_thr_W=float(r['bl_thr_W']), ratio_ideal=float(r['ratio_thr']),
                    ratio_resp=float(r['ratio_thr']) / p))
allsys = [dict(system=s, N=NOFS[s], peak_frac=PN.get(NOFS[s], PN[1]), factor=1 / PN.get(NOFS[s], PN[1])) for s in sorted(SL)]
with open(os.path.join(OUT, 'blresp_L.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, list(out[0])); w.writeheader(); w.writerows(out)
with open(os.path.join(OUT, 'peakresp_systems_L.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, list(allsys[0])); w.writeheader(); w.writerows(allsys)
ri = st.median(x['ratio_ideal'] for x in out); rr = st.median(x['ratio_resp'] for x in out)
ck('ideal BL ratio reproduces v4.51 1.5e3', abs(ri - 1536.6) < 1, '%.1f' % ri)
m('QlBlRatioIdeal', sci(ri), 'median ratio of our threshold power (ideal, all power in one channel) to Breakthrough Listen (v4.51 value)', 'bl_threshold_L.csv')
m('QlBlRatioResp', sci(rr), 'same with the mean peak-channel share of a tone (0.47 or 0.73 by channel averaging)', 'blresp_L.csv')
m('QlBlN', len(out), 'stars in the Breakthrough Listen comparison', 'bl_threshold_L.csv')
m('QlPeakOne', '%.2f' % PN[1], 'mean share of a tone in its peak channel, no channel averaging', 'record \\RlPeakFracNOne')
m('QlPeakTwo', '%.2f' % PN[2], 'same with two channels averaged online', 'record \\RlPeakFracNTwo')
m('QlPeakNOneSys', sum(v == 1 for v in NOFS.values()), 'limit windows without channel averaging', 'window_limits N')
m('QlPeakFactorMed', '%.1f' % st.median(x['factor'] for x in allsys), 'median factor by which the threshold power rises with the response (60 limits)', 'peakresp_systems_L.csv')

# ================================================================ COH facts (r50 L macros = record) and the 0.59 scenario
R50L = json.load(open('<work>/SETI/review_r50/results/L/macros_L.json'))
R51L = json.load(open('<work>/SETI/review_r51/results/L/macros_L.json'))
v = lambda d, k: d[k]['value']
m('QlCohScatter', v(R50L, 'WlAcenBsixScatter'), 'alpha Cen B6: coherence predicted from the phase calibrator phase scatter alone', 'r50 L')
m('QlCohPredFactor', v(R50L, 'WlEstFactor'), 'median ratio transferred / scatter-predicted coherence over 28 EBs, applied to predictions', 'r50 L')
m('QlCohPred', v(R50L, 'WlAcenBsixEst'), 'alpha Cen B6 predicted coherence (= scatter prediction x factor)', 'r50 L')
m('QlCohSelf', v(R50L, 'WlAcenBsixSelf'), 'alpha Cen B6 coherence from self-calibration', 'r50 L')
m('QlCohAllow', v(R51L, 'HlCohAllow'), 'allowance subtracted at the upper end of each range', 'r51 L')
m('QlCohNPairs', v(R51L, 'HlCohNPairs'), 'observations with both transfer and self-calibration', 'r51 L')
m('QlCohRatioMax', v(R51L, 'HlCohRatioMax'), 'largest self-cal / transferred ratio', 'r51 L')
m('QlCohNBandSeven', v(R51L, 'HlLimNBandSeven'), 'limits set in Band 7 (no transfer test there)', 'r51 L')
m('QlCohNTrans', v(R51L, 'HlCohNTrans'), 'limits using a transferred coherence', 'r51 L')
U = [float(r['ul_nom_W']) for r in SL.values()]; CO = [float(r['coh_value']) for r in SL.values()]
cap = float(v(R50L, 'WlAcenBsixSelf'))
Uc = [a * c / min(c, cap) for a, c in zip(U, CO)]
m('QlCohCapMed', sci(st.median(Uc)), 'median limit if no coherence exceeded the alpha Cen self-calibrated value (W)', 'system_limits_L.csv')
m('QlCohCapN', sum(x <= 1e15 for x in Uc), 'systems at or below 1e15 W in that case', 'system_limits_L.csv')
m('QlCohNomN', sum(x <= 1e15 for x in U), 'systems at or below 1e15 W, adopted coherence', 'system_limits_L.csv')
m('QlCohCapNAffected', sum(c > cap for c in CO), 'limits whose coherence exceeds that value', 'system_limits_L.csv')

# ================================================================ LUPUS (frame, mask) -- facts verified in L.md
m('QlLupusFrameV', '0', 'velocity adopted for the Lupus star (barycentric, no catalogue value; record v_sys = 0)', 'crossings_by_data_set.csv v_sys_kms')
m('QlLupusLsrOfZero', '%.1f' % 6.1, 'LSR velocity of barycentric zero towards the Lupus star (km/s)', 'cloud_all.json v_sys_lsr')
m('QlMaskHalf', '50', 'line-mask half-width (km/s) around each transition in the adopted frame', 'unmask_r26.json')
m('QlLupusNObs', '4', 'Lupus-star observations whose strongest feature lies in the CO band (Table 2 N)', 'cofeat_v49.csv')
m('QlLupusNSame', '3', 'of them, with the cloud line as the strongest feature', 'cofeat_v49.csv')
SP = [x for x in json.load(open('<work>/SETI/review_r49/results/V/cofeat/spec.json')) if x.get('eb') == 'A002_Xf8f6a9_X10359'][0]
m('QlLupusFourthSnr', '%.0f' % SP['fit_snr'], 'fourth observation: S/N of the cloud CO line at the star at zero drift (time-averaged spectrum)', 'r49 V spec.json')
m('QlLupusFourthV', '%.1f' % -SP['fit_v0'], 'its velocity relative to barycentric zero (radio, km/s)', 'r49 V spec.json')

# ================================================================ LOWRES, SMALL facts (record)
CW = rows(os.path.join(CHAIN, 'r43inputs/RAWA/R2/coarse_window_limits.csv'))
CS = json.load(open(os.path.join(CHAIN, 'r43inputs/RAWA/R2/coarse_summary.json')))
m('QlLowNInjLo', min(int(r['n_inj']) for r in CW), 'carriers injected per low-resolution window, fewest', 'coarse_window_limits.csv')
m('QlLowNInjHi', max(int(r['n_inj']) for r in CW), 'most', 'coarse_window_limits.csv')
m('QlLowCvis', '%.2f' % CS['validation_B']['c6'], 'low-resolution windows: power needed when injected into the visibilities / into the spectrum', 'coarse_summary.json validation_B')
m('QlLowCvisN', CS['validation_B']['n_windows'], 'low-resolution windows of that visibility test', 'coarse_summary.json')
m('QlLowMultMed', '%.1f' % st.median(float(r['m6']) for r in CW), 'median multiple of the threshold power for nine in ten, low-resolution windows', 'coarse_window_limits.csv')
m('QlCvis', recmac('SqCvis'), 'fine windows: visibility-injected / spectrum-injected power for nine in ten (in K)', 'record')
m('QlCvisLo', recmac('SqCvisLo'), 'its 5 per cent point', 'record'); m('QlCvisHi', recmac('SqCvisHi'), 'its 95 per cent point', 'record')
m('QlCvisNAll', recmac('SqCvisNAll'), 'windows with carriers injected into the calibrated visibilities', 'record')
m('QlCvisNStar', recmac('SqCvisNWin'), 'of them read at the star', 'record')
NI = [float(r['n_inj']) for r in WL.values() if r['n_inj']]
m('QlInjPerWinLo', '%d' % min(NI), 'carriers injected per fine-channel window, fewest', 'window_limits.csv')
m('QlInjPerWinHi', '%d' % max(NI), 'most', 'window_limits.csv')
m('QlMedWin', '65', 'continuum baseline: median in blocks of this many channels, interpolated between block centres', 'seti_drift_search_generic.py MEDWIN')
m('QlHoldFrac', 'one in five', 'share of newly found blocks set aside for repeats by a fixed rule on their identifiers', 'apply_holdout_v381.py / holdout_rule_v371.py')

# ================================================================ write
with open(os.path.join(OUT, 'survey_numbers_round5240.tex'), 'w') as fh:
    fh.write('%% GENERATED by review_r52/code/L/l_r52.py (run 5240) -- do not hand-edit\n')
    for k, d in MAC.items():
        fh.write('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%% %s\n' % (k, k, d['value'], d['meaning'][:150]))
json.dump(MAC, open(os.path.join(OUT, 'macros_L.json'), 'w'), indent=1)
print('%d macros; checks failed: %s' % (len(MAC), FAIL or 'none'))
for k, d in MAC.items():
    print('  \\%s = %s' % (k, d['value']))
