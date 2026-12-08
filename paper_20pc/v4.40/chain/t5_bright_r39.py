#!/usr/bin/env python3
r"""t5_bright_r39.py -- round 3950.  r39 T5 / PLAN N3: THE BRIGHT STARS THE GAIA DR3 REQUIREMENT EXCLUDES.

A separate data set ("stars without a Gaia DR3 parallax, Hipparcos/orbit astrometry"), outside every main-sample
expectation.  Frozen inputs in r39inputs/T5/ (made by referee_r39/code/T5: ALMA TAP probe of 2026-12-04, the hyd-astra
processing with the deposited chain, t5_limits.py):
  t5_record.json   gap counts, per-star block/window/volume accounting, EB fates, per-window and per-system limits,
                   crossings with the line-mask check, the per-block frame decisions, the DFT sign test.
Astrometry: alpha Cen A/B from Akeson et al. (2021) orbit + barycentre; Sirius A from the Bond et al. (2017) orbit
anchored on Gaia DR3 Sirius B; others Hipparcos-2 (van Leeuwen 2007).
Processing: the deposited chain (reflag_calib_one_eb -> select_finest_spw -> extract -> search) with ONE declared
change, the extractor's DFT sign (the deposited sign evaluates the sky at the point reflected through the phase
centre; S1 below), and the parallax switched off in blocks whose own visibilities put the star at its barycentric
position (the observatory tracked the parallax; S3).
Limits: EIRP_90 with the main sample's per-window terms (class factor x rho_N, beam, smearing, decorrelation 'matched');
clean-threshold limit = EIRP_90 x k6/k5 (t4_clean_r39).

    python3 t5_bright_r39.py [--drive N]     N in 1..7
  S1 the CASA ft() point source is recovered at <5 % by the deposited sign and to 1e-3 by the corrected one (drive 1)
  S2 the sign-corrected extraction reads alpha Cen A's photosphere at > 5 control s.d. in every window of the test
     block, the deposited one does not (drive 2)
  S3 every processed block carries a frame decision; a 'barycentric' one rests on S/N >= 8 and a fit closer to the
     barycentric than the apparent prediction (drive 3)
  S4 every one of the 83 EBs has exactly one fate (searched / no calibration delivered / too large / not reached /
     extraction failed),
     and the gap counts are the r17 ones (4227, 257, 7 stars) (drive 4)
  S5 each system's limit is the minimum over its own searched windows; clean = EIRP_90 x k6/k5 (drive 5)
  S6 every crossing (star cell T >= 5) is listed with its line-mask verdict and its field-wide flag (>= 5 % of the
     window's 512 control positions reach the same T: a bandpass/atmosphere feature, not the star); any T >= 6 is
     reported (drive 6)
  S7 every star-specific unattributed crossing has a repeat reading on every other searched epoch covering its
     star-frame frequency, and none reaches the trigger there (drive 7)
"""
import csv
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
# r39-I (macrosyn R2-M2): this program writes numbers/survey_numbers_round3950.tex
ROUND = 3950
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else None
SUF = '' if DRIVE is None else '_drive%d' % DRIVE
OUT_TEX = os.path.join(HERE, 'numbers/survey_numbers_round%d%s.tex' % (ROUND, SUF))
OUT_TAB = os.path.join(HERE, 'tab_bright_r39%s.tex' % SUF)
R = json.load(open(os.path.join(HERE, 'r39inputs', 'T5', 't5_record.json')))
OUT, FAIL = [], []


def m(k, v):
    assert k.isalpha() and k.startswith('Qh'), k
    assert not any(x.startswith('\\newcommand{\\%s}' % k) for x in OUT), k
    OUT.append('\\newcommand{\\%s}{%s}' % (k, v))


def ck(label, ok, detail=''):
    print('  %-74s %s  %s' % (label[:74], 'PASS' if ok else 'FAIL', detail))
    if not ok:
        FAIL.append(label.split()[0])


def sci(x, nd=1):
    e = int(math.floor(math.log10(x))); mnt = x / 10.0 ** e
    if round(mnt, nd) >= 10:
        mnt, e = mnt / 10.0, e + 1
    return '%.*f\\times10^{%d}' % (nd, mnt, e)


S = R['signtest']
if DRIVE == 1:
    S['deposit_sign_recovered_Jy'] = 0.5
ck('S1 CASA ft source: deposited sign recovers <5 %, corrected sign recovers 1 to 1e-3',
   abs(S['deposit_sign_recovered_Jy']) < 0.05 and abs(S['corrected_sign_recovered_Jy'] - 1) < 1e-3,
   '%.4f / %.4f Jy' % (S['deposit_sign_recovered_Jy'], S['corrected_sign_recovered_Jy']))
ph = [p for p in S['photospheres'] if p['star'] == 'aCenA']
if DRIVE == 2:
    ph = [dict(p, star_mean_mJy=0.0) for p in ph]
fix = [p for p in ph if p['extractor'] == 'sign-corrected']
dep = [p for p in ph if p['extractor'] == 'deposited']
ck('S2 corrected extraction sees alpha Cen A (>5 sd) in every window; deposited does not',
   fix and dep and all(p['star_mean_mJy'] > p['ctrl_mean_mJy'] + 5 * p['ctrl_sd_mJy'] for p in fix)
   and not any(p['star_mean_mJy'] > p['ctrl_mean_mJy'] + 5 * p['ctrl_sd_mJy'] for p in dep),
   'fix %s / dep %s mJy' % ([round(p['star_mean_mJy'], 1) for p in fix], [round(p['star_mean_mJy'], 1) for p in dep]))
FR = R['frames']
if DRIVE == 3:
    FR = dict(FR); k0 = next(iter(FR)); FR[k0] = dict(FR[k0], block_frame='barycentric', snr=3.0)
okf = True
for eb, f in FR.items():
    if f['block_frame'] == 'barycentric':
        okf &= (f.get('snr') or 0) >= 8 and f['d_bary'] < f['d_app']
ck('S3 every searched block has a frame decision; barycentric ones are measured', okf and
   set(FR) == {w['eb'] for w in R['windows']}, '%d blocks, %d barycentric' % (len(FR), sum(1 for f in FR.values() if f['block_frame'] == 'barycentric')))
FATE = R['eb_fates']
G = R['gap']
if DRIVE == 4:
    FATE = dict(FATE); FATE.popitem()
ck('S4 83 EBs, one fate each; gap 4227/257/7', len(FATE) == G['n_eb'] == 83 and G['n_volume'] == 4227 and G['n_missing'] == 257
   and G['n_covered'] == 7, '%s' % {k: sum(1 for v in FATE.values() if v == k) for k in set(FATE.values())})
W = R['windows']
K65 = R['k65']
sysl = {}
for w in W:
    s = w['star']
    if s not in sysl or w['eirp90_W'] < sysl[s]['eirp90_W']:
        sysl[s] = w
if DRIVE == 5:
    W[0] = dict(W[0], eirp_clean_W=W[0]['eirp90_W'])
ck('S5 system limit = deepest window; clean = EIRP90 x k6/k5',
   all(abs(w['eirp_clean_W'] / w['eirp90_W'] / K65 - 1) < 1e-9 for w in W)
   and all(sysl[s]['eirp90_W'] == min(x['eirp90_W'] for x in W if x['star'] == s) for s in sysl), '%d windows' % len(W))
CR = R['crossings']
if DRIVE == 6:
    CR = CR + [dict(T=7.0, attributed=False, field_wide=False, reported=False, nu_star_GHz=0.0, eb='drive')]
ck('S6 crossings listed with mask verdict + field-wide flag; any T>=6 reported', all('attributed' in c and 'field_wide' in c for c in CR)
   and all(c.get('reported', True) for c in CR if c['T'] >= 6), '%d crossings' % len(CR))
STAR_CR = [c for c in CR if not c.get('field_wide') and not c['attributed']]
REP = R.get('repeats', {})
if DRIVE == 7:
    REP = {}
def _rep(c):
    return [k for k in REP if abs(float(k.split('|')[1]) - c['nu_star_GHz']) < 1e-3]
ck('S7 every star-specific unattributed crossing has repeat readings; none repeats at the trigger',
   all(_rep(c) for c in STAR_CR) and all(x['T_pm2'] < 5.0 for c in STAR_CR for k in _rep(c) for x in REP[k] if x['eb'] != c['eb']),
   '%d crossings, %d repeat sets' % (len(STAR_CR), len(REP)))
if FAIL:
    print('FAILED: ' + ' '.join(FAIL)); raise SystemExit(1)
if DRIVE is not None:
    print('drive %d did not fire' % DRIVE); raise SystemExit(1)

NUM = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten']
w_ = lambda n: NUM[n] if n < len(NUM) else '%d' % n
m('QhNVolume', '%d' % G['n_volume'])
m('QhNNoGaia', '%d' % G['n_missing'])
m('QhNCovered', w_(G['n_covered']))
m('QhNEb', '%d' % G['n_eb'])
m('QhRawTB', '%.1f' % (G['raw_gb'] / 1000))
fc = {k: sum(1 for v in FATE.values() if v == k) for k in ('searched', 'no_calibration', 'too_large', 'not_reached', 'extraction_failed')}
assert sum(fc.values()) == len(FATE), set(FATE.values())
m('QhNEbSearched', '%d' % fc['searched'])
m('QhNEbNoCal', '%d' % fc['no_calibration'])
m('QhNEbTooLarge', '%d' % fc['too_large'])
m('QhNEbNotReached', '%d' % fc['not_reached'])
m('QhNEbExtFail', w_(fc['extraction_failed']))
m('QhBigGB', '%d' % G['big_gb'])
m('QhNWin', '%d' % len(W))
m('QhNWinA', '%d' % sum(1 for w in W if w['search_class'] == 'A'))
m('QhNWinB', '%d' % sum(1 for w in W if w['search_class'] == 'B'))
m('QhNSys', w_(len({w['system'] for w in W})))
m('QhNStars', w_(len(sysl)))
m('QhNStarsNum', '%d' % len(sysl))   # r39-I (E1 cosmetic): numerals for Table 1
m('QhNSysNum', '%d' % len({w['system'] for w in W}))
TAG = {'alpha Cen A': 'ACenA', 'alpha Cen B': 'ACenB', 'Sirius A': 'Sirius', 'Vega': 'Vega', 'Fomalhaut': 'Fomalhaut',
       'beta Leo': 'BetLeo', 'MCC 124': 'MccOneTwoFour'}
# r39-I (E1 M8, ruling R3): the clean-threshold upper limit needs every statistic at the star below T = 6; a star whose
#   own windows reach it (Vega: field-wide events, T up to the record's maximum) has none -- EIRP90 only
CLEAN_T = 6.0
#   r40-I (R3 C2): the premise is tested where the limit is set -- the system's best window holds no statistic at the
#   star at or above T = 6 (Vega: its best fine window reads T 4.45; the field-wide events lie in other windows)
CLEAN_OK = {s_: sysl[s_]['T_star'] < CLEAN_T for s_ in sysl}
for s, w in sysl.items():
    t = TAG[s]
    m('Qh%sEirp' % t, sci(w['eirp90_W']))
    m('Qh%sClean' % t, sci(w['eirp_clean_W']) if CLEAN_OK[s] else '--')
    m('Qh%sNWin' % t, '%d' % sum(1 for x in W if x['star'] == s))
    m('Qh%sGHz' % t, '%.0f' % (0.5 * (w['f_lo_GHz'] + w['f_hi_GHz'])))   # r39-I: window centre, as Table 10
m('QhTMax', '%.2f' % max(w['T_star'] for w in W))
m('QhNCross', w_(len(CR)))
m('QhNCrossUn', w_(sum(1 for c in CR if not c['attributed'])))
m('QhNCrossField', w_(sum(1 for c in CR if c.get('field_wide'))))
m('QhNCrossFieldWin', w_(len({c['stem'] for c in CR if c.get('field_wide')})))
m('QhNCrossStar', w_(sum(1 for c in CR if not c.get('field_wide') and not c['attributed'])))
for c in STAR_CR:
    k = next(k for k in REP if abs(float(k.split('|')[1]) - c['nu_star_GHz']) < 1e-3)
    others = [x for x in REP[k] if x['eb'] != c['eb']]
    t0 = next(x['mjd'] for x in REP[k] if x['eb'] == c['eb'])
    tag = TAG[c['star']]
    m('Qh%sCrossT' % tag, '%.2f' % c['T'])
    m('Qh%sCrossGHz' % tag, '%.3f' % c['nu_star_GHz'])
    m('Qh%sCrossNCtrl' % tag, '%d' % c['n_ctrl_ge_T'])
    m('Qh%sCrossDvKms' % tag, '%.0f' % abs(c['dv_kms']))
    m('Qh%sRepN' % tag, '%d' % len(others))
    m('Qh%sRepTMax' % tag, '%.1f' % max(x['T_pm2'] for x in others))
    m('Qh%sRepDayMin' % tag, '%.0f' % min(abs(x['mjd'] - t0) for x in others))
    m('Qh%sRepDayMax' % tag, '%.0f' % max(abs(x['mjd'] - t0) for x in others))
if any(c.get('field_wide') for c in CR):
    m('QhFieldCtrlPctMin', '%.0f' % (100 * min(c['ctrl_frac_ge_T'] for c in CR if c.get('field_wide'))))
m('QhSignDepJy', '%.3f' % S['deposit_sign_recovered_Jy'])
m('QhSignFixJy', '%.3f' % S['corrected_sign_recovered_Jy'])
m('QhPhotFixLo', '%.1f' % min(p['star_mean_mJy'] for p in fix))
m('QhPhotFixHi', '%.1f' % max(p['star_mean_mJy'] for p in fix))
m('QhPhotDepAbsMax', '%.1f' % max(abs(p['star_mean_mJy']) for p in dep))
# r39-I round 5 (review E4 minor 2): the band of the photosphere check, alpha Cen B's values, and the comparison with
#   the published ALMA Band 6 flux densities of Liseau et al. (2016, A&A 594, A109, Table 2: 233 GHz, 2014 Dec 16,
#   A 13.58 +- 0.08 mJy, B 6.19 +- 0.05 mJy)
_LIS = {'aCenA': 13.58, 'aCenB': 6.19}
_fb = [p for p in S['photospheres'] if p['star'] == 'aCenB' and p['extractor'] == 'sign-corrected']
_TWp = [r for r in csv.DictReader(open(os.path.join(HERE, 'r39inputs', 'T5', 'limits_t5_windows.csv')))
        if r['eb'] == S['eb'] and r['star'] == 'alpha Cen A']
_nu = sorted(x for r in _TWp for x in (float(r['f_lo_GHz']), float(r['f_hi_GHz'])))
ck('S9 the photosphere block is one Band 6 block with four windows', len(_TWp) == 4 and {r['band'] for r in _TWp} == {'6'},
   '%s %d windows %.0f-%.0f GHz' % (S['eb'], len(_TWp), _nu[0], _nu[-1]))
m('QhPhotGHzLo', '%.0f' % _nu[0])
m('QhPhotGHzHi', '%.0f' % _nu[-1])
m('QhPhotBFixLo', '%.1f' % min(p['star_mean_mJy'] for p in _fb))
m('QhPhotBFixHi', '%.1f' % max(p['star_mean_mJy'] for p in _fb))
m('QhPhotLisA', '%.1f' % _LIS['aCenA'])
m('QhPhotLisB', '%.1f' % _LIS['aCenB'])
m('QhPhotRatioA', '%.2f' % (sum(p['star_mean_mJy'] for p in fix) / len(fix) / _LIS['aCenA']))
m('QhPhotRatioB', '%.2f' % (sum(p['star_mean_mJy'] for p in _fb) / len(_fb) / _LIS['aCenB']))
#   the photosphere check reads the orbit-predicted apparent position; this Cycle 2 block tracked the barycentric frame
#   (frames record: the continuum position fit lies d_bary from the barycentric and d_app from the apparent position), so
#   the point read lies d_app from the star; at the block's beam (r39inputs/I/acen_b6_beam.json) a Gaussian main lobe
#   gives the response there
_fr = R['frames'][S['eb']]
_bm = json.load(open(os.path.join(HERE, 'r39inputs', 'I', 'acen_b6_beam.json')))[S['eb']]
m('QhPhotOffArcsec', '%.1f' % _fr['d_app'])
m('QhPhotBeamArcsec', '%.1f' % _bm)
# the continuum peak at alpha Cen A in every block of the Liseau et al. (2015, 2016) programme 2013.1.00170.S (all six are
#   searched here; T5 position fits, frozen r39inputs/I/acen_posfit_r39.json) against their Table 2 (primary-beam
#   corrected, after phase self-calibration), band by band
_LISA = {'3': 3.37, '4': 6.33, '6': 13.58, '7': 26.06, '8': 35.32, '9': 107.2}
_PF = json.load(open(os.path.join(HERE, 'r39inputs', 'I', 'acen_posfit_r39.json')))['blocks']
_BT = {r['eb']: r for r in csv.DictReader(open(os.path.join(HERE, 'r39inputs', 'T5', 'block_table_r39.csv')))
       if r['star'] == 'alf Cen A'}
_RAT = {}
for _e, _b in _BT.items():
    if _b['proj'] == '2013.1.00170.S' and _e in _PF:
        _RAT[_b['band']] = _PF[_e]['aCenA']['peak_Jy'] * 1e3 / _LISA[_b['band']]
ck('S10 all six alpha Cen A blocks of Liseau et al. are searched and fitted', sorted(_RAT) == sorted(_LISA),
   ' '.join('B%s %.2f' % (k, v) for k, v in sorted(_RAT.items(), key=lambda kv: int(kv[0]))))
_mid = [v for k, v in _RAT.items() if k in ('3', '4', '7', '8')]
_le = sysl['alpha Cen A']['eb']            # the block of alpha Cen A's limit window
ck('S11 alpha Cen A\'s limit comes from a block of Liseau et al.', _le in _BT and _BT[_le]['proj'] == '2013.1.00170.S', _le)
m('QhLisRatioLimBand', '%s' % _BT[_le]['band'])
m('QhLisRatioLim', '%.2f' % _RAT[_BT[_le]['band']])
m('QhLisRatioMidLo', '%.2f' % min(_mid))
m('QhLisRatioMidHi', '%.2f' % max(_mid))
m('QhLisRatioSix', '%.2f' % _RAT['6'])
m('QhLisRatioNine', '%.2f' % _RAT['9'])
m('QhNBary', w_(sum(1 for f in FR.values() if f['block_frame'] == 'barycentric')))
m('QhNFrameBlocks', '%d' % len(FR))
# r39-I (ruling S5): the offsets of alpha Cen A/B and Sirius A from the pointing centre of the windows searched
# (T5's window record r39inputs/T5/limits_t5_windows.csv, pb_offset_arcsec = the orbit-predicted position)
_OFF = [float(r['pb_offset_arcsec']) for r in csv.DictReader(open(os.path.join(HERE, 'r39inputs', 'T5',
        'limits_t5_windows.csv'))) if r['star'] in ('alpha Cen A', 'alpha Cen B', 'Sirius A')]
ck('S8 every alpha Cen A/B and Sirius A window lies off its pointing centre', _OFF and min(_OFF) > 1.0,
   '%d windows, %.2f-%.2f arcsec' % (len(_OFF), min(_OFF), max(_OFF)))
m('QhOffLo', '%.1f' % min(_OFF))
_TW = list(csv.DictReader(open(os.path.join(HERE, 'r39inputs', 'T5', 'limits_t5_windows.csv'))))
# review E3 m8: the channel width of the coarse windows of alpha Cen A/B, Sirius A and Fomalhaut, and the largest drift
#   over one block at the searched drift ceiling, in channels
_CW = [r for r in _TW if r['star'] in ('alpha Cen A', 'alpha Cen B', 'Sirius A', 'Fomalhaut')]
_ch = sorted({float(r['chan_Hz']) for r in _CW})
_dch = max(float(r['drift_max_Hz_s']) * float(r['n_int']) * float(r['int_s']) / float(r['chan_Hz']) for r in _CW)
m('QhCoarseChanMHzLo', '%.1f' % (_ch[0] / 1e6))
m('QhCoarseChanMHzHi', '%.1f' % (_ch[-1] / 1e6))
m('QhCoarseDriftChanMax', '%.1f' % _dch)
m('QhOffHi', '%.1f' % max(_OFF))
m('QhKSixFive', '%.2f' % K65)
# r39-I: the orbit checks of section 2.3 (T5 orbit_check.py / sirius_check.py outputs, recorded in
# r39inputs/T5/orbit_checks_r39.json): alpha Cen A/B apparent positions from the Akeson et al. (2021) orbit vs their
# own ALMA positions; Sirius A from the Bond et al. (2017) relative orbit anchored on Gaia Sirius B vs the continuum
# centroids of the Sirius blocks.  And the blocks not processed (too large + not reached).
OC = json.load(open(os.path.join(HERE, 'r39inputs', 'T5', 'orbit_checks_r39.json')))
m('QhACenOrbitResMaxMas', '%.0f' % (1000 * max(OC['acen_apparent_vs_akeson2021_alma_arcsec'])))
m('QhSirOrbitOffLo', '%.2f' % min(OC['sirius_gaia_anchored_vs_continuum_arcsec']))
m('QhSirOrbitOffHi', '%.2f' % max(OC['sirius_gaia_anchored_vs_continuum_arcsec']))
m('QhNEbNotDone', '%d' % (fc['too_large'] + fc['not_reached']))
m('QhNEbNotDoneFail', '%d' % (fc['too_large'] + fc['not_reached'] + fc['extraction_failed']))   # r39-I (E1 minor 1): + the failed extraction, so searched + no calibration + this = all blocks
assert fc['searched'] + fc['no_calibration'] + fc['too_large'] + fc['not_reached'] + fc['extraction_failed'] == G['n_eb']
os.makedirs(os.path.dirname(OUT_TEX), exist_ok=True)
open(OUT_TEX, 'w').write('%% generated by t5_bright_r39.py, round %d -- r39 T5 N3 bright stars without a Gaia DR3 parallax\n' % ROUND
                         + '\n'.join(OUT) + '\n')
# table: one row per star
NICE = {'alpha Cen A': r'$\alpha$~Cen~A', 'alpha Cen B': r'$\alpha$~Cen~B', 'Sirius A': 'Sirius~A', 'Vega': 'Vega',
        'Fomalhaut': 'Fomalhaut', 'beta Leo': r'$\beta$~Leo', 'MCC 124': 'MCC~124'}
# r40-I (R2 follow-up r2b): the table's 90 per cent recovery power and upper limit are the per-window calibrated ones
#   (injections into each star's own windows, r40inputs/R2/coarse_*), for the same best window (asserted)
import r40_limits as _R40  # noqa: E402
_CO = _R40.coarse()
assert all(_CO[s_]['key'].split('|')[2] == sysl[s_]['eb'] for s_ in sysl if s_ in _CO), 'S8 r2b best window differs from T5'
_E9 = {s_: (_CO[s_]['trig'] if s_ in _CO else sysl[s_]['eirp90_W']) for s_ in sysl}
_UL = {s_: (_CO[s_]['ul'] if s_ in _CO else sysl[s_]['eirp_clean_W']) for s_ in sysl}
rows = []
for s in sorted(sysl, key=lambda s: sysl[s]['dist_pc']):
    ws = [x for x in W if x['star'] == s]; b = sysl[s]
    _dn = float(b['chan_Hz']) / 1e6   # r39-I round 4 (review E3 m8): the channel width of the window of the limit
    rows.append('%s & %.2f & %d & %d/%d & %s & %.0f & %s & $%s$ & $%s$ & %.2f \\\\' % (
        NICE[s], b['dist_pc'], len({x['eb'] for x in ws}), sum(1 for x in ws if x['search_class'] == 'A'),
        sum(1 for x in ws if x['search_class'] == 'B'), ','.join(sorted({str(x['band']) for x in ws})),
        0.5 * (b['f_lo_GHz'] + b['f_hi_GHz']), ('%.1f' % _dn) if _dn >= 1 else ('%.3f' % _dn), sci(_E9[s]),
        (sci(_UL[s]) if CLEAN_OK[s] else '\\mbox{--}'), max(x['T_star'] for x in ws)))
open(OUT_TAB, 'w').write('% GENERATED by t5_bright_r39.py (round 3950) -- do not edit\n'
                         '\\begin{tabular}{lrrrlrrrrr}\n\\hline\nStar & $d$ (pc) & Blocks & Windows fine/coarse & Bands & '
                         '$\\nu$ (GHz) & $\\Delta\\nu$ (MHz) & EIRP$_{90}$ (W) & UL (W) & $T_{\\max}$ \\\\\n\\hline\n'
                         + '\n'.join(rows) + '\n\\hline\n\\end{tabular}\n')
json.dump(dict(generated_by='t5_bright_r39.py', round=ROUND, systems=sysl, eb_fates=fc), open(os.path.join(HERE, 't5_bright_r39%s.json' % SUF), 'w'), indent=1)
print('t5_bright_r39: -> %s (%d macros), %s' % (OUT_TEX, len(OUT), OUT_TAB))
