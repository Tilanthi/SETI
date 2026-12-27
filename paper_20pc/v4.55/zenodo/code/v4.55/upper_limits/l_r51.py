#!/usr/bin/env python3
r"""l_r51.py -- r51-L (limits, occurrence, calibration facts), run 5140, macro prefix \Hl (letters only). rules_r51 L51-1..7, 2b.

Reads (read-only): r50 L/P results (macros_L.json, slices_P.csv, zero_P.csv), record window catalogue
(r50build/i50/chain/ALMA_Technosignatures_40pc/catalogues/{spectral_windows,window_sign_response}.csv), record literature file
(r39inputs/T4/literature_T4.json), hyd outputs pulled to results/L/hyd/ (geom51.json = l51_geom_hyd.py; strong51_*.json =
l51_strong_hyd.py), s14 further_window_limits.csv (noise, on-source time from the products' result files are quoted in ARRAY).
Writes results/L/: survey_numbers_round5140.tex, macros_L.json, array_L.csv, occ_L.json.
"""
import csv, json, math, os, re, glob
from scipy.optimize import brentq

S = '<work>/SETI'
OUT = os.path.join(S, 'review_r51/results/L')
R50 = os.path.join(S, 'review_r50/results')
CH = os.path.join(S, 'r50build/i50/chain')
MAC, FAIL = {}, []


def m(k, v, meaning, source):
    assert re.fullmatch(r'Hl[A-Za-z]+', k), k
    assert k not in MAC, k
    MAC[k] = dict(value=str(v), meaning=meaning, source=source)


def ck(label, ok, detail=''):
    print('  %-88s %s  %s' % (label[:88], 'PASS' if ok else 'FAIL', detail))
    if not ok:
        FAIL.append(label)


def rows(p):
    return list(csv.DictReader(open(p, encoding='utf-8-sig')))


def sci(x, nd=1):
    e = int(math.floor(math.log10(abs(x)))); mm = x / 10 ** e
    if round(mm, nd) >= 10:
        mm /= 10; e += 1
    return ('%.' + str(nd) + 'f\\times10^{%d}') % (mm, e)


L50 = json.load(open(os.path.join(R50, 'L/macros_L.json')))
SL = rows(os.path.join(R50, 'P/slices_P.csv'))
ZE = rows(os.path.join(R50, 'P/zero_P.csv'))

# ---------------------------------------------------------------- L51-1 SELRULE (record code evidence; numbers from zero_P)
allmax = max(float(z['T_max']) for z in ZE)
limmax = max(float(r['T_max_off_list']) for r in SL)
nwin = sum(int(z['n_windows']) for z in ZE)
n6 = sum(int(z['n_ge6']) for z in ZE)
ck('SELRULE: no window able to set a limit has T >= 6 away from the line list (all layers)', n6 == 0, 'max %.2f' % allmax)
m('HlSelAnswer', 'yes', 'limit search on the real data examined every unmasked start channel irrespective of stronger features; same T>=6 criterion as injections',
  'r43 occ_audit_features.py:56-66, occ_r43.py:312-330; r42 P2 r2_inj.py:24-25,221-261,297; r44 s14_assemble.py:47,68')
m('HlSelTmaxAll', '%.2f' % allmax, 'largest T away from the longer line list in any window able to set a limit (61 Vir, not a limit window)', 'zero_P.csv (r50 P)')
m('HlSelTmaxLim', '%.2f' % limmax, 'largest T away from the longer line list in the 60 limit windows (HD 172555)', 'slices_P.csv')
m('HlSelThresh', '6', 'recovery threshold for injections and for the real-data limit check', 'r2_inj.py CLEAN = 6.0')
m('HlSelAssoc', '2', 'injection matched if the feature lies within this many channels of the start', 'r2_inj.py ASSOC = 2')

# ---------------------------------------------------------------- L51-2 ARRAY (+2b)
G = json.load(open(os.path.join(OUT, 'hyd/geom51.json')))
FW = {r['eb']: r for r in rows(os.path.join(CH, 'r44inputs/R44/results/L/s14/further_window_limits.csv'))}
ONS = {'A002_X126d12f_X259f': 2933.2801628112793, 'A002_X1268362_X812d': 2237.760124206543}   # on_source_s, product result json (hyd)
arr = []
mism = []
for r in G['scan']:
    d, dp = r.get('dish_asdm'), r.get('dish_from_pb')
    if d is not None and dp is not None and abs(d - dp) > 1:
        mism.append(r)
ck('ARRAY: exactly two limit windows have 7 m data with 12 m extraction geometry (HD 45184, HD 377)',
   sorted(x['system'] for x in mism) == ['HD 45184', 'HD377'], ', '.join(x['system'] for x in mism))
for eb, nm, key in (('A002_X126d12f_X259f', 'HD 45184', 'FourFive'), ('A002_X1268362_X812d', 'HD 377', 'Three')):
    g = [x for x in G['scan'] if x['eb'] == eb][0]
    e1 = [x for x in G['e1'] if x['eb'] == eb][0]
    f = FW[eb]
    sig = float(f['sigma_mJy']); cw = float(f['chan_width_Hz'])
    s1h = sig * math.sqrt(cw / 488281.25) * math.sqrt(ONS[eb] / 3600.0)
    ck('ARRAY %s: ASDM dish 7.0 m, 10 antennas' % nm, g['dish_asdm'] == 7.0 and g['n_ant'] == 10, str(g['ant_prefix']))
    m('HlArr%sDish' % key, '7', '%s limit EB: dish diameter (m) from ASDM Antenna.xml' % nm, 'r44/L/s14/asdm/%s/Antenna.xml' % eb)
    m('HlArr%sNoiseOneHour' % key, '%.1f' % s1h, '%s: noise scaled to 488 kHz and 1 h (mJy)' % nm, 'further_window_limits.csv sigma_mJy x sqrt(dnu/488kHz) x sqrt(t_on/1h)')
    m('HlArr%sBeamsLo' % key, '%.1f' % e1['beams_min'], '%s: innermost blank-sky position (synthesised beams) in the as-run geometry' % nm, 'geom51.json')
    m('HlArr%sBeamsHi' % key, '%.1f' % e1['beams_max'], '%s: outermost blank-sky position (synthesised beams)' % nm, 'geom51.json')
    m('HlArr%sInOnePct' % key, '%.0f' % (100 * e1['frac_lt1']), '%s: blank-sky positions within one synthesised beam (per cent)' % nm, 'geom51.json')
    m('HlArr%sInTwoPct' % key, '%.0f' % (100 * e1['frac_lt2']), '%s: blank-sky positions within two synthesised beams (per cent)' % nm, 'geom51.json')
    arr.append(dict(system=nm, eb=eb, project='2024.1.00595.S', dish_asdm=g['dish_asdm'], n_ant=g['n_ant'], antennas=','.join(g['ant_prefix']),
                    bmax_m=f['bmax_m'], pb_used_arcsec=g['pb'], pb_7m_arcsec=e1['pb7'], syn_arcsec=e1['syn'], sigma_mJy=sig,
                    chan_kHz=cw / 1e3, t_on_s=ONS[eb], sigma_488k_1h_mJy=s1h, ul_W=f['ul_W'], blank_beams_min=e1['beams_min'],
                    blank_beams_max=e1['beams_max'], frac_in_1beam=e1['frac_lt1'], frac_in_2beam=e1['frac_lt2'],
                    fixed_geometry_beams='%.1f-%.1f' % (e1['fixed_lo_beams'], e1['fixed_hi_beams'])))
with open(os.path.join(OUT, 'array_L.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, list(arr[0])); w.writeheader(); w.writerows(arr)
ST = sorted(glob.glob(os.path.join(OUT, 'hyd/strong51_*.json')))
SR = [x for p in ST for x in json.load(open(p))]
if SR and all('levels' in x for x in SR):
    allrec = min(v['recovered'] for x in SR for L, v in x['levels'].items() if L != '1')
    maxf = max(v['frac6_max'] for x in SR for v in x['levels'].values())
    m('HlArrStrongRecMin', '%.2f' % allrec, 'two 7 m windows, as-run blank-sky geometry: smallest recovery of strong carriers (3-1000x the 90 per cent level)', 'strong51_*.json')
    m('HlArrStrongFracMaxPct', '%.0f' % (100 * maxf), 'largest share of blank-sky positions reaching T=6 (drop rule needs >50)', 'strong51_*.json')
else:
    print('  (strong-carrier results not yet present)')

# ---------------------------------------------------------------- L51-3 FINE
SW = rows(os.path.join(CH, 'ALMA_Technosignatures_40pc/catalogues/spectral_windows.csv'))
WS = rows(os.path.join(CH, 'ALMA_Technosignatures_40pc/catalogues/window_sign_response.csv'))
A = [float(s['chan_width_Hz']) for s, w in zip(SW, WS) if w['search_class'] == 'A']
B = [float(s['chan_width_Hz']) for s, w in zip(SW, WS) if w['search_class'] == 'B']
nA = len({w['system'] for w in WS if w['search_class'] == 'A'})
ck('FINE: class A = channels <= 2.0 MHz (t5_limits.py:55), gap to coarse', max(A) <= 2.0e6 < min(B), '%.0f / %.0f Hz' % (max(A), min(B)))
ck('FINE: 61 systems with a fine-channel window', nA == 61, str(nA))
m('HlFineMaxMHz', '2', 'fine-channel windows: channels no wider than this (MHz)', 'r39 T5 t5_limits.py:55 (cw <= 2.0e6); r17 CLASS_A_MAX_HZ')
m('HlFineWidestMHz', '%.2f' % (max(A) / 1e6), 'widest fine channel in the sample (MHz)', 'spectral_windows.csv')
m('HlFineNarrowestKHz', '%.0f' % (min(A) / 1e3), 'narrowest fine channel (kHz)', 'spectral_windows.csv')
m('HlCoarseMinMHz', '%.1f' % (min(B) / 1e6), 'narrowest low-resolution channel (MHz)', 'spectral_windows.csv')
m('HlCoarseMaxMHz', '%.0f' % (max(B) / 1e6), 'widest low-resolution channel (MHz)', 'spectral_windows.csv')
m('HlFineNSys', nA, 'systems with at least one fine-channel window', 'window_sign_response.csv')

# ---------------------------------------------------------------- L51-4 COH (facts from r50 L)
nb7 = sum(1 for r in SL if r['band'] == '7'); nb6 = sum(1 for r in SL if r['band'] == '6')
m('HlCohNPairs', '3', 'observations with both self-calibrated and transferred coherence', 'r50 L WlPair*')
m('HlCohNBandSix', '2', 'of them in Band 6 (51 Eri, gam Lep)', 'r50 L')
m('HlCohNBandThree', '1', 'of them in Band 3 (alpha Cen A)', 'r50 L')
m('HlCohNBandSeven', '0', 'of them in Band 7', 'r50 L')
m('HlLimNBandSeven', nb7, 'limits set in Band 7', 'slices_P.csv')
m('HlLimNBandSix', nb6, 'limits set in Band 6', 'slices_P.csv')
m('HlCohNTrans', L50['WlCohNLimTrans']['value'], 'limits using a transferred coherence', 'r50 L WlCohNLimTrans')
m('HlCohRatioMax', L50['WlCohRatioFiftyOneEri']['value'], 'largest self-cal / transferred ratio (51 Eri)', 'r50 L')
m('HlCohAllow', L50['WlShadeDown']['value'], 'downward allowance on a transferred coherence: adopted = largest overestimate in any direct check (alpha Cen B6 calibrator-scatter (e) estimate 0.82 vs self-cal 0.59), a different method; not measured for the transfer method', 'r50 L L50-11 (rules_r50:190)')
m('HlMed', L50['WlMedNom']['value'], 'median limit (W)', 'r50 L')
m('HlMedLo', L50['WlMedRangeLo']['value'], 'median of the low ends of the 60 limit ranges (W)', 'r50 L')
m('HlMedHi', L50['WlMedRangeHi']['value'], 'median of the high ends of the 60 limit ranges (W)', 'r50 L')
ck('COH: 0.23 = 0.82 - 0.59 (alpha Cen B6 (e) vs self-cal)', abs(0.82 - 0.59 - float(L50['WlShadeDown']['value'])) < 1e-9)

# ---------------------------------------------------------------- L51-5 PLANET
m('HlEpsBLimit', L50['WlEpsBLimit']['value'], 'eps Eri b: stellar limit divided by the mean synthesised-beam response (W); response-scaled, not a measured 90 per cent limit', 'r50 L')
m('HlEpsBLimitLo', L50['WlEpsBLimitLo']['value'], 'eps Eri b: best position angle (W)', 'r50 L')
m('HlEpsBLimitHi', L50['WlEpsBLimitHi']['value'], 'eps Eri b: worst position angle (W)', 'r50 L')
m('HlEpsBResp', L50['WlEpsBResp']['value'], 'eps Eri b: mean synthesised-beam response at 1.1 arcsec', 'r50 L')

# ---------------------------------------------------------------- L51-6 OCC
B6 = 275.0 - 211.0
b6 = [(float(r['q_1e15']), float(r['slice_GHz'])) for r in SL if r['band'] == '6']
e6 = sum(q * s for q, s in b6) / B6
pnone = math.prod(1 - q * s / B6 for q, s in b6)
pexp = math.exp(-e6)
q = [float(r['q_1e15']) for r in SL]
f95 = brentq(lambda f: math.prod(1 - f * x for x in q) - 0.05, 1e-5, 1.0)
ck('OCC: Band-6 expectation 0.36 reproduced', abs(e6 - 0.362) < 0.002, '%.4f' % e6)
ck('OCC: f95 11.39 per cent reproduced', abs(100 * f95 - 11.39) < 0.01, '%.3f' % (100 * f95))
m('HlBandSixExp', '%.2f' % e6, 'expected detections if every system had a 1e15 W transmitter somewhere in Band 6 (each system\'s limit slice only)', 'slices_P.csv, Band 6 = 211-275 GHz')
m('HlBandSixNothingPct', '%.0f' % (100 * pnone), 'chance of finding nothing in that case (per cent), product over systems of (1 - q_i s_i / 64 GHz)', 'slices_P.csv')
m('HlBandSixNothingWord', 'about %d' % (5 * round(20 * pnone)), 'the same in words (nearest 5 per cent)', 'slices_P.csv')
m('HlBandSixNothingExpPct', '%.0f' % (100 * pexp), 'exp(-expectation) (per cent), comparison only', 'slices_P.csv')
m('HlBandSixNSys', len(b6), 'systems whose limit slice is in Band 6', 'slices_P.csv')
m('HlFninefive', '%.1f' % (100 * f95), '95 per cent bound on the share of systems with a 1e15 W transmitter in the searched slice (per cent)', 'slices_P.csv q_1e15')
m('HlFninefiveUnrounded', '%.2f' % (100 * f95), 'same, two decimals', 'slices_P.csv')
json.dump(dict(e6=e6, p_nothing_product=pnone, p_nothing_exp=pexp, f95=f95, n_b6=len(b6), bw_b6_GHz=B6),
          open(os.path.join(OUT, 'occ_L.json'), 'w'), indent=1)

# ---------------------------------------------------------------- L51-7 Fig. 9b Price et al. points
LIT = json.load(open(os.path.join(CH, 'r39inputs/T4/literature_T4.json')))
pr = LIT['price2020']['prevalence']
m('HlPriceNPts', len(pr), 'Price et al. (2020) points plotted in Fig. 9b', 'r39inputs/T4/literature_T4.json, fig8_v50.py:103-105')

# ---------------------------------------------------------------- write
with open(os.path.join(OUT, 'survey_numbers_round5140.tex'), 'w') as fh:
    fh.write('% r51-L macros (run 5140), generated by code/L/l_r51.py; do not edit\n')
    for k, v in MAC.items():
        fh.write('\\newcommand{\\%s}{%s}\n' % (k, v['value']))
json.dump(MAC, open(os.path.join(OUT, 'macros_L.json'), 'w'), indent=1, ensure_ascii=False)
print('%d \\Hl macros, %d checks failed' % (len(MAC), len(FAIL)))
for k, v in MAC.items():
    print('  \\%s = %s' % (k, v['value']))
raise SystemExit(1 if FAIL else 0)
