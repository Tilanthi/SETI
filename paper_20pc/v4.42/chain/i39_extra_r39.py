#!/usr/bin/env python3
r"""i39_extra_r39.py -- round 3986 (r39-I, \Xf): numbers the fresh review E1 asked for, each from one source.

1. Ruling R4: the response R of the star at the point the as-run extractor read, for the four refresh crossings in
   blocks searched but exported to no data set (T6 outside A-D).  R = B(2l, 2m), the natural-weight dirty beam of the
   block's target-scan uvw tracks rebuilt from the archive's ASDM tables (T7's asdm_uvw.py; hyd-astra
   SETI/r39/T7/code/r4_refresh_R.py), (l, m) the stored product's.  Frozen: r39inputs/I/r4_refresh_R.json.  A crossing
   counts only if R >= 0.9 (decision D-SIGN); R < 0.5 means it was not read at the star.
2. The weaker cells with each array's near-trigger star/control ratio applied to its expectation (the stellar-rate
   row the every-cell reading has): E = sum over arrays of ratio x E_array (t1d_family_r39.json near ratios,
   t1_wc_r39.json C1 expectations); P = the Poisson tail at that expectation (as t1_wc's p_poisson_on_exp).
3. The image-sideband test (T3 C4) on the crossings read at the stars: the unattributed main-sample crossings whose
   window is 'as published' (dsign_r39.crossing_at_star) plus the weaker cells (all six at response >= 0.99), from
   T3's per-item record r39inputs/T3/c4_lo1.csv (image line hit, its probability from the window's own image band).
X1 R4 classifies every refresh crossing; X2 the weaker cells' arrays partition \QaObs; X3 the image-test set has
\XcDCrossUnattr + \QaObs items; X4 the calibration-mix bound reproduces the frozen one (section 4); X5/X6 see
sections 4-5.  --drive N breaks clause XN (1-4).
"""
import csv
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dsign_r39 as DS  # noqa: E402

DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else 0
OUT = os.path.join(HERE, 'numbers/survey_numbers_round3986.tex')
FAIL, M = [], []
W = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten']


def lay(name):
    pat = re.compile(r'\\(?:new|renew|provide)command\{\\%s\}\{([^}]*)\}' % name)
    for f in sorted(os.listdir(os.path.join(HERE, 'numbers'))):
        if f.startswith('survey_numbers') and f.endswith('.tex') and '_drive' not in f:
            mm = pat.search(open(os.path.join(HERE, 'numbers', f), errors='ignore').read())
            if mm:
                return mm.group(1)
    return None


def ck(lab, ok, det=''):
    print('  %-6s %s  %s' % ('PASS' if ok else 'FAIL', lab, det))
    if not ok:
        FAIL.append(lab.split()[0])


# 1. R4
R4 = json.load(open(os.path.join(HERE, 'r39inputs', 'I', 'r4_refresh_R.json')))
if DRIVE == 1:
    R4 = R4[1:]
hd17 = [x for x in R4 if 'X107fa96' in x['eb']]
hd14 = [x for x in R4 if 'X117d38c' in x['eb']]
ck('X1 the four refresh crossings each have a response (two HD 172555, two HD 14055)',
   len(hd17) == 2 and len(hd14) == 2, '%s' % [(x['tag'], round(x['R'], 3)) for x in R4])
keep = [x for x in R4 if x['R'] >= 0.9]
drop = [x for x in R4 if x['R'] < 0.5]
import math as _m
M += [('XfRefOffHdSev', '%.2f' % max(_m.hypot(x['l_as'], x['m_as']) for x in hd17), 'offset of HD 172555 from the phase centre of its two refresh blocks, largest (arcsec)')]
M += [('XfRefRHdSevLo', '%.2f' % min(x['R'] for x in hd17), 'R at HD 172555 in its refresh blocks, lowest'),
      ('XfRefRHdSevHi', '%.2f' % max(x['R'] for x in hd17), '... highest'),
      ('XfRefRHdFourLo', '%.2f' % min(x['R'] for x in hd14), 'R at HD 14055 in its refresh blocks, lowest'),
      ('XfRefRHdFourHi', '%.2f' % max(x['R'] for x in hd14), '... highest'),
      ('XfRefNDrop', '%d' % len(drop), 'refresh crossings not read at the star (R < 0.5)'),
      ('XfRefNDropWord', W[len(drop)], '... in words'),
      ('XfRefNKeep', '%d' % len(keep), 'refresh crossings read at the star (R >= 0.9)'),
      ('XfRefNKeepWord', W[len(keep)], '... in words')]
# 2. weaker cells, stellar rate per array
WC = json.load(open(os.path.join(HERE, 't1_wc_r39.json')))['results']
NR = json.load(open(os.path.join(HERE, 't1d_family_r39.json')))['near']
obs = WC['c1_all']['obs']
o7, o12 = WC['c1_7m']['obs'], WC['c1_12m']['obs'] + (1 if DRIVE == 2 else 0)
ck('X2 the 7 m and 12 m weaker cells partition the six', o7 + o12 == obs == int(lay('QaObs')), '%d + %d = %d' % (o7, o12, obs))
E = NR['7m']['ratio'] * WC['c1_7m']['exp_mean'] + NR['12m']['ratio'] * WC['c1_12m']['exp_mean']
P = 1.0 - sum(math.exp(-E) * E ** k / math.factorial(k) for k in range(obs))
M += [('XfWkSrExp', '%.1f' % E, 'weaker cells expected with each array\'s near-trigger ratio applied'),
      ('XfWkSrP', ('%.2g' % P) if P < 0.1 else '%.2f' % P, 'Poisson P(>= observed) at that expectation')]
# r39-I round 4 (ruling U1): the same with the 7 m factor measured at empty positions near the phase centre
#   (T2 B4, \QdBfourCenRatio) in place of the stars' own 7 m ratio (12 m keeps its own), as Table 5's every-cell row
PC7 = float(lay('QdBfourCenRatio'))
EP = PC7 * WC['c1_7m']['exp_mean'] + NR['12m']['ratio'] * WC['c1_12m']['exp_mean']
PP = 1.0 - sum(math.exp(-EP) * EP ** k / math.factorial(k) for k in range(obs))
M += [('XfWkPcExp', '%.1f' % EP, 'weaker cells expected with the 7 m phase-centre ratio applied'),
      ('XfWkPcP', ('%.2g' % PP) if PP < 0.1 else '%.2f' % PP, 'Poisson P(>= observed) at that expectation')]
# 3. image-sideband test on the crossings read at the stars
rows = [r for r in csv.DictReader(open(os.path.join(HERE, 'r39inputs', 'T3', 'c4_lo1.csv'))) if r['set'] == 'main sample']
it = [r for r in rows if r['status'] == 'ok' and r['attributed'] in ('False', '0', '')
      and (r['kind'] != 'crossing' or DS.crossing_at_star(r['eb'], float(r['nu'])))]
if DRIVE == 3:
    it = it[1:]
nx = sum(1 for r in it if r['kind'] == 'crossing')
import t1d_basis_r39 as _DB  # noqa: E402  r40-I pass 2b: the image test (T3) covers the windows read at the star as stored
ck('X3 the image test covers the unattributed crossings read at the stars and the weaker cells',
   nx == int(lay('XcDCrossUnattr')) - _DB.reext_new_unattributed() and len(it) - nx == int(lay('QaObs')) - _DB.reext_new_weaker(), '%d crossings + %d cells' % (nx, len(it) - nx))
M += [('XfImgNTest', '%d' % len(it), 'unattributed crossings read at the stars + weaker cells in the image test'),
      ('XfImgLineObs', '%d' % sum(1 for r in it if r['img_line']), 'of them with an image frequency near a masked/telluric line'),
      ('XfImgLineExp', '%.1f' % sum(float(r['p_img_line'] or 0) for r in it), '... expected from each window\'s image band')]
# 4. ruling S2 (review E2 M2a): the calibration mix on the windows read at the star.  reflag_decl_r29.json's chance
#    bound is the ratio of the control trigger rates after and before recalibration, block-resampled
#    (fold build_decl.py's bound(), verbatim), over the census Class A windows of the fold's changes table
#    (r39inputs/I/reflag_changes_r34xa.csv, the harvest that built the frozen declaration).  X4: on every window it
#    reproduces the frozen bound; the range printed is the adopted expectation (t1d_family_r39) times the bound on the
#    windows read at the star (dsign_r39 'use', as the comparison with chance).
import collections  # noqa: E402
import random  # noqa: E402
import t1d_basis_r39 as DB  # noqa: E402
_CH = list(csv.DictReader(open(os.path.join(HERE, 'r39inputs', 'I', 'reflag_changes_r34xa.csv'))))


def _bound(sel):
    R = [r for r in _CH if r['set'] == 'census' and r['cls'] == 'A' and sel(r)
         and r['n_ctrl_ge5_old'] not in ('', 'None') and r['n_ctrl_ge5_new'] not in ('', 'None')]
    fo = [float(r['n_ctrl_ge5_old']) / 512.0 for r in R]
    fn = [float(r['n_ctrl_ge5_new']) / float(r['n_ctrl_new'] or 512) for r in R]
    blocks = collections.defaultdict(list)
    for r, a_, b_ in zip(R, fo, fn):
        blocks[r['eb']].append((a_, b_))
    keys = sorted(blocks)
    rnd = random.Random(20261028)
    rat = []
    for _ in range(4000):
        s_ = [blocks[rnd.choice(keys)] for _ in keys]
        a_ = sum(x for bl in s_ for x, _ in bl)
        b_ = sum(y for bl in s_ for _, y in bl)
        if a_ > 0:
            rat.append(b_ / a_)
    rat.sort()
    return dict(n=len(R), ratio=sum(fn) / sum(fo), lo=rat[int(0.025 * len(rat))], hi=rat[int(0.975 * len(rat))])


_CB0 = json.load(open(os.path.join(HERE, 'r29inputs', 'reflag', 'reflag_decl_r29.json')))['chance_bound']['all']
_drop = next(r['eb'] for r in _CH if r['set'] == 'census') if DRIVE == 4 else None
_ba = _bound(lambda r: r['eb'] != _drop)
ck('X4 the calibration-mix bound on every window is the frozen declaration\'s',
   _ba['n'] == _CB0['n_windows'] and abs(_ba['lo'] - _CB0['lo']) < 1e-12 and abs(_ba['hi'] - _CB0['hi']) < 1e-12,
   '%d windows %.4f-%.4f vs %d %.4f-%.4f' % (_ba['n'], _ba['lo'], _ba['hi'], _CB0['n_windows'], _CB0['lo'], _CB0['hi']))
_bs = _bound(lambda r: DB.use(r['eb'], float(r['flo']), float(r['fhi']), r['star']))
_E = json.load(open(os.path.join(HERE, 't1d_family_r39.json')))['family']['largest | whole beam | with SO']['exp']
ck('X5 the at-star range brackets the adopted expectation', _E * _bs['lo'] <= _E <= _E * _bs['hi'],
   '%.2f-%.2f around %.2f (%d windows)' % (_E * _bs['lo'], _E * _bs['hi'], _E, _bs['n']))
M += [('XfRflCeLo', '%.1f' % (_E * _bs['lo']), 'calibration mix: adopted expectation x the low end of the bound, '
       'windows read at the star'),
      ('XfRflCeHi', '%.1f' % (_E * _bs['hi']), '... high end'),
      ('XfRflNWin', '%d' % _bs['n'], 'census windows read at the star in the bound')]
# 5. review E2 minor 3: the largest statistic of an unattributed crossing in the windows whose limit is divided by the
#    response (as stored, at the point first read; T7 dsign_crossings.csv): the clean threshold's premise there
_DCR = list(csv.DictReader(open(os.path.join(HERE, 'r39inputs_T7', 'dsign_crossings.csv'))))
_sc = [r for r in _DCR if r['basis'] == 'limit divided by response']
_scu = [float(r['T_star']) for r in _sc if float(r['attributed']) == 0]
# r40-I (re-extraction rule, t7_dsign_r39.py NO_DIVIDE): no window is divided by the response any more; the check is
#   then vacuous and the two macros say so
ck('X6 no unattributed crossing in a response-divided window reaches the clean threshold',
   (not _sc) or (_scu and max(_scu) < 6.0),
   'no response-divided window' if not _sc else 'max %.2f over %d unattributed of %d crossings' % (max(_scu), len(_scu), len(_sc)))
M += [('XfScaledTMaxUn', '%.2f' % max(_scu) if _scu else '--', 'largest unattributed crossing statistic in the response-divided windows'),
      ('XfScaledTMaxAll', '%.1f' % max(float(r['T_star']) for r in _sc) if _sc else '--',
       'largest crossing statistic there, attributed included (a masked line)')]
# 6. review E3 m15: 61 Vir's separated repeat sessions -- the nearest (-24.12 h) and its share of the inverse-variance
#    weight of the combined reading (r37inputs/A1/repeat_epoch_readings_stationary.csv, the crossing's separated rows)
_META = json.load(open(os.path.join(HERE, 'archive_meta_v381.json')))['ebs']
_RE = [r for r in csv.DictReader(open(os.path.join(HERE, 'r37inputs', 'A1', 'repeat_epoch_readings_stationary.csv')))
       if r['star'] == '61 Vir' and r['disc_eb'] == 'A002_Xc079b5_X82f' and r['separated'] == 'True' and r['bad_weight'] == 'False']
_w = {r['eb']: 1.0 / float(r['sig_mJy']) ** 2 for r in _RE}
_near = min(_RE, key=lambda r: abs(float(r['sep_from_discovery_h'])))
#    the array of a repeat block outside the census metadata from its primary beam (pbaudit_v408/pbgeom.json: FWHM in
#    arcsec at the block's median frequency; a 12 m dish gives about 19 arcsec at 345 GHz, a 7 m dish about 32)
_PB = {}
for _g in json.load(open(os.path.join(HERE, 'pbaudit_v408', 'pbgeom.json'))):
    _PB.setdefault(_g['_stem'].rsplit('_spw', 1)[0], set()).add('12m' if _g['pb_arcsec'] * _g['freqmed'] / 345e9 < 25
                                                                else '7m')
_arr = {r['eb']: (_META[r['eb']]['array'] if r['eb'] in _META else '/'.join(sorted(_PB.get(r['eb'], {'?'}))))
        for r in _RE}
ck('X8 every repeat block of 61 Vir has one array (census metadata, else a single primary-beam size)',
   all(v in ('7m', '12m') for v in _arr.values()), str(_arr))
_sh = {a_: sum(v for k, v in _w.items() if _arr[k] == a_) / sum(_w.values()) for a_ in set(_arr.values())}
ck('X7 61 Vir: the nearest separated session is the one Table 7 prints (-24.12 h)',
   abs(float(_near['sep_from_discovery_h']) + 24.12) < 0.01 and _near['eb'] in _META, '%s %.4f h' % (_near['eb'], float(_near['sep_from_discovery_h'])))
_AW = {'7m': '7\\,m', '12m': '12\\,m'}
M += [('XfVirNearArr', _AW[_arr[_near['eb']]], 'array of 61 Vir\'s nearest separated session'),
      ('XfVirNearSharePct', '%.1f' % (100 * _w[_near['eb']] / sum(_w.values())),
       'its share of the inverse-variance weight of the combined repeat reading (per cent)'),
      ('XfVirNSep', '%d' % len(_RE), 'separated sessions combined'),
      ('XfVirTwlSharePct', '%.1f' % (100 * _sh.get('12m', 0.0)), 'share of the weight in 12 m sessions (per cent)')]
# 7. review E3 m5: the synthesised beam of the HD 172555 blocks of 2022.1.00793.S (obscore s_resolution, frozen)
_BM = json.load(open(os.path.join(HERE, 'r39inputs', 'I', 'hd172555_beam.json')))['mous']
M += [('XfRefBeamHdSev', '%.2f' % (sum(_BM.values()) / len(_BM)), 'synthesised beam of HD 172555\'s Band 7 blocks (arcsec)')]
# 8. review E3 M3a: how much the response R of a response-divided window changes between its band edges, for a Gaussian
#    main lobe (ln R scales with frequency squared at a fixed offset): the largest relative change over those windows
_WR = [r for r in csv.DictReader(open(os.path.join(HERE, 'window_sign_response_r39.csv')))
       if r['dsign_basis'] == 'limit divided by response']
_dR = []
for r in _WR:
    R0 = float(r['response_at_star'])
    lo, hi = sorted((float(r['nu_lo_GHz']), float(r['nu_hi_GHz'])))
    c = 0.5 * (lo + hi)
    _dR.append(max(abs(R0 ** ((nu / c) ** 2) / R0 - 1.0) for nu in (lo, hi)))
M += [('XfRespEdgePctMax', '%.1f' % (100 * max(_dR)) if _dR else '--', 'largest change of R between a response-divided window\'s centre '
       'and its band edges, Gaussian main lobe (per cent)'),
      ('XfRespNWin', '%d' % len(_WR), 'response-divided windows')]
# 9. review E4 minor 3: blocks of ALMA's first two cycles (observed before 2015 October) may record the phase centre
#    without the annual parallax (T5 found this for the alpha Cen, Sirius and Fomalhaut blocks).  For the carrier-search
#    windows of the main sample read at or near the star in such blocks: the response a star would keep if it sat a
#    full parallax from the point read (Gaussian main lobe at the block's archive resolution, archive_meta_v381.json)
import dsign_r39 as _DS9  # noqa: E402
_EB9 = {r['eb']: r for r in csv.DictReader(open(os.path.join(HERE, 'ALMA_Technosignatures_40pc', 'catalogues',
                                                             'execution_blocks.csv')))}
_E9 = []
for r in csv.DictReader(open(os.path.join(HERE, 'per_target_results_v3.99.csv'))):
    if r['search_class'] != 'A' or _DS9.row_factor(r) is None:
        continue
    dt = _EB9.get(r['eb'], {}).get('date_utc', '')
    if not dt or dt >= '2015-10-01':
        continue
    px = 1.0 / float(r['dist_pc'])
    bm = float(_META[r['eb']]['s_resolution_arcsec'])
    _E9.append((math.exp(-4.0 * math.log(2.0) * (px / bm) ** 2), r['star_name'], r['eb']))
_E9.sort()
ck('X9 the early-cycle carrier-search windows read at or near the star are found', len(_E9) > 0, '%d windows; worst %s'
   % (len(_E9), _E9[:2]))
M += [('XfEarlyNWin', '%d' % len(_E9), 'carrier-search windows read at or near the star in blocks before 2015 October'),
      ('XfEarlyNSys', '%d' % len({x[1] for x in _E9}), 'their stars'),
      ('XfEarlyRespMin', '%.2f' % _E9[0][0], 'lowest response if the star sat a full parallax from the point read'),
      ('XfEarlyRespMinStar', _E9[0][1].replace(' ', '~'), 'that star'),
      ('XfEarlyRespNext', '%.2f' % min(x[0] for x in _E9 if x[1] != _E9[0][1]), 'lowest among the other stars')]
# 10. review E4 minor 13: the uncertainty of eps Eri's deepest limit from the beam model and the pointing: the pointing
#     term of Table 2 for its window (offaxis_r36.pointing_frac: the beam slope at the star x the pointing accuracy),
#     and the beam-model term as the difference between the Gaussian beam the limits use and an Airy pattern of the
#     same FWHM at the star's offset; combined in quadrature
import offaxis_r36 as _OA  # noqa: E402
from scipy.special import j1 as _j1  # noqa: E402
_T4E = [r for r in csv.DictReader(open(os.path.join(HERE, 't4_clean_r39_systems.csv'))) if r['system'] == 'eps Eri'][0]
_er = [r for r in csv.DictReader(open(os.path.join(HERE, 'per_target_results_v3.99.csv')))
       if r['eb'] == _T4E['best_eb_clean'] and abs(min(float(r['flo_GHz']), float(r['fhi_GHz'])) - float(_T4E['nu_lo_GHz'])) < 1e-5]
_th, _fw, _A = _OA.pb_row(_er[0])
_pt = _OA.pointing_frac(_er[0])
_u = _th / _fw
_x = 3.2327 * _u                                  # Airy argument: half power at x = 1.6163 (u = 1/2)
_airy = (2.0 * _j1(_x) / _x) ** 2
_gau = math.exp(-4.0 * math.log(2.0) * _u ** 2)
_bmod = abs(_gau / _airy - 1.0)
ck('X10 eps Eri: one best window, offset beyond the injected range', len(_er) == 1 and _A < 0.4,
   '%s %.1f arcsec of FWHM %.1f: A %.2f, pointing %.0f %%, Gaussian/Airy %.3f' % (_er[0]['eb'], _th, _fw, _A, 100 * _pt, _gau / _airy))
M += [('XfEpsPtPct', '%.0f' % (100 * _pt), 'eps Eri best window: pointing term (per cent)'),
      ('XfEpsBeamPct', '%.0f' % (100 * _bmod), 'eps Eri best window: Gaussian vs Airy beam at its offset (per cent)'),
      ('XfEpsUncPct', '%.0f' % (100 * math.hypot(_pt, _bmod)), 'the two combined in quadrature (per cent)')]
if FAIL:
    print('FAILED: ' + ', '.join(FAIL))
    sys.exit(1)
if DRIVE:
    sys.exit(0)
with open(OUT, 'w') as fh:
    fh.write('%% round 3986 (r39-I) -- generated by i39_extra_r39.py; do not edit\n')
    for k, v, c in M:
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, v, c))
print('i39_extra_r39: %d macros -> %s' % (len(M), OUT))
