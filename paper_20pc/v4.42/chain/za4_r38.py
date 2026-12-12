#!/usr/bin/env python3
r"""Round 3811 (r38-S1, plan A4(1), A4(3), A5): THE STAR-TO-CONTROL RATIO BELOW THE TRIGGER (the "x1.102"), DEFINED
AND SPLIT; WHETHER THE STAR-MINUS-CONTROL EXCESS TRACKS THE CONTINUUM AT THE STAR, THE STAR'S OFFSET FROM THE PHASE
CENTRE OR THE ARRAY (= CORRELATOR); THE SAME RATIO IN MOSAICS.  -> numbers/survey_numbers_round3811.tex, za4_r38.json,
za4_r38_n7_cumulative.csv, za4_r38_n7_covariates.csv, za4_r38_windows.csv (Fig. N7 data).

THE QUANTITY (chance_v414.py, NEAR_*): over the 399 carrier-search windows whose star and control spectra were kept
(cells_extract; 8 control positions each), count the EVENTS (maximal runs of adjacent channels of the drift-maximised
profile, outside the full line mask) whose statistic lies in 4 <= T < 5, at the star and at the 8 controls:
    ratio = (star events / windows) / (control events / control positions).
A band count is a difference of two cumulative counts, so no above-trigger cell enters it.  The interval resamples
execution blocks (the windows of a block together) -- the device the expectation uses.  Here the same ratio is
computed for the 7 m and the 12 m windows apart (an execution block is one array, and the array fixes the correlator:
the 7 m array is processed by the ACA correlator, the 12 m array by the 64-input baseline correlator; no block in the
sample is later than ALMA Cycle 11, before any new correlator -- asserted from the project codes), and in bins of
  (a) continuum S/N at the star: the time- and frequency-averaged phase-rotated amplitude at the star over its
      error (r21inputs/contmeas_r21.json, the survey's own extractor output; line channels of CO masked),
  (b) the star's offset from the phase centre, in synthesised beams (catalogue pb_offset_arcsec / archive
      s_resolution_arcsec) and in primary beams,
  (c) the array.
For each bin also: the weaker cells found at the stars against E_trig(bin) x the pooled control rate (8 / 286).
A5: the same ratio for the windows of mosaics (several pointings at different positions combined) and of single
pointings.

ASSERTIONS (--drive N breaks one; a drive writes nothing):
  Y1 census-wide counts and ratio = chance_v414 (\CeNearNStar, \CeNearNWin, \CeNear; control events/positions =
     chance_resample_r30.json near_*) (drive 1: one control event lost)
  Y2 the two arrays partition the windows, events and positions; each array ratio = bkg_r28's (drive 2: labels swapped)
  Y3 the block-resampled census interval agrees with \CeNearIntLo/Hi within 0.01 (drive 3: a 90 per cent interval)
  Y4 every covariate join is complete (continuum for every window; offset and beam for every window) (drive 4)
  Y5 every bin partition closes on the census (drive 5)
  Y6 no block later than Cycle 11 (project code year <= 2024) (drive 6)
    python3 za4_r38.py [--drive N]
"""
import ast
import collections
import csv
import json
import math
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CHAIN = os.environ.get('ZA_CHAIN', HERE)
OUTD = os.environ.get('ZA_OUT', CHAIN)
ROUND = 3811
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else None
J = lambda p: json.load(open(os.path.join(CHAIN, p)))  # noqa: E731
FAIL, M, REC = [], {}, {}
SEED = 3811
NBOOT = 20000
LEVELS = ('3.00', '3.50', '4.00', '4.50', '5.00', '5.50', '6.00')
BLO, BHI = '4.00', '5.00'


def ck(label, ok, detail=''):
    print('  %-80s %s  %s' % (label[:80], 'PASS' if ok else 'FAIL', detail))
    if not ok:
        FAIL.append(label.split()[0])


def m(k, v, meaning=''):
    assert k.startswith('Za') and k.isalpha() and k not in M, k
    M[k] = (v, meaning)


_LAYER = None


def tv(name):
    global _LAYER
    if _LAYER is None:
        _LAYER = {}
        pat = re.compile(r'\\(?:new|renew|provide)command\{\\([A-Za-z]+)\}\{((?:[^{}]|\{[^{}]*\})*)\}')
        nd = os.path.join(CHAIN, 'numbers')
        for f in sorted(os.listdir(nd)):
            if f.startswith('survey_numbers') and f.endswith('.tex') and '_drive' not in f \
                    and 'round381' not in f and 'draft' not in f:
                for k, v in pat.findall(open(os.path.join(nd, f), errors='ignore').read()):
                    if v:
                        _LAYER.setdefault(k, set()).add(v)
    vals = _LAYER.get(name, set())
    assert len(vals) == 1, (name, vals)
    return next(iter(vals))


def lad(w):
    L = w['ladder']
    return ast.literal_eval(L) if isinstance(L, str) else L


# ====================================================================== the windows
CELLS = J('r15inputs/cells/cells_extract_result.json')['windows']
A = [w for w in CELLS if w['cls'] == 'A' and w['stratum'] != 'archival_tail']
META = J('archive_meta_v381.json')['ebs']
CAT = list(csv.DictReader(open(os.path.join(CHAIN, 'per_target_results_v3.99.csv'))))
_catk = collections.defaultdict(list)
for r in CAT:
    if r['search_class'] == 'A':
        lo, hi = sorted((float(r['flo_GHz']), float(r['fhi_GHz'])))
        _catk[(r['eb'], round(lo, 3), round(hi, 3))].append(r)
CM = J('r21inputs/contmeas_r21.json')['rows']
_cm = collections.defaultdict(list)
for r in CM:
    _cm[(r['targetdir'], r['eb'], r['spw'])].append(r)
F2 = {r['key']: r for r in J('f2a_r37.json')['per_window']}
RS = J('chance_resample_r30.json')
_rsk = {(w['eb'], w['flo_GHz'], w['fhi_GHz'], w['star_name']): w for w in RS['windows']}
FFX = J('r8inputs/v409/fieldfix_v409.json')
_ffk = collections.defaultdict(list)
for r in FFX:
    _ffk[(r['eb'], round(min(r['flo'], r['fhi']), 3), round(max(r['flo'], r['fhi']), 3))].append(r)

W = []
for w in A:
    L = lad(w)
    td = w['key'].rsplit('__', 1)[0]
    lo, hi = sorted((float(w['lo']), float(w['hi'])))
    cat = _catk.get((w['eb'], round(lo, 3), round(hi, 3)), [])
    cat = [r for r in cat if abs(float(r['star_snr']) - float(w.get('adopted', r['star_snr']))) < 1e-3] or cat
    cmr = _cm.get((td, w['eb'], w['spw']), [])
    f2 = F2.get(w['key'])
    rsw = _rsk.get((f2['eb'], f2['rs_flo_GHz'], f2['rs_fhi_GHz'], f2['rs_star_name'])) if f2 else None
    ff = _ffk.get((w['eb'], round(lo, 3), round(hi, 3)), [])
    mos = any(int(r['n_fields']) > 1 and float(r['retained_eff_s']) < 0.99 * float(r['retained_s']) for r in ff)
    d = dict(key=w['key'], eb=w['eb'], star=w['star'], array=META[w['eb']]['array'], n_ctrl=int(w['n_ctrl']),
             lo=lo, hi=hi,
             lad={lv: L[lv] for lv in LEVELS},
             s_band=L[BLO]['star_out'] - L[BHI]['star_out'], c_band=L[BLO]['ctrl_out'] - L[BHI]['ctrl_out'],
             mosaic=mos)
    if cat:
        d['offset_arcsec'] = float(cat[0]['pb_offset_arcsec'])
        d['theta_pb'] = float(cat[0]['theta_pb_arcsec'])
    d['beam'] = float(META[w['eb']]['s_resolution_arcsec'])
    if cmr:
        lm = cmr[0]['line_masked'] or cmr[0]['all_channels']
        d['cont_mJy'] = 1e3 * lm['mean']
        d['cont_snr'] = lm['mean'] / lm['err'] if lm['err'] > 0 else None
        # per channel: err = channel scatter / sqrt(n_chan), so continuum / channel scatter = S/N / sqrt(n_chan)
        d['cont_snr_chan'] = d['cont_snr'] / math.sqrt(lm['n_chan']) if d['cont_snr'] is not None else None
    if f2 and rsw:
        d['p_trig'] = rsw['n_ctrl_trig'] / float(rsw['n_ctrl'])
        d['star_sec'] = int(f2['star_weaker_cells_with_SO'])
        d['ctrl_sec'] = int(f2['ctrl_weaker_cells_with_SO'])
        d['ctrl_exc'] = int(f2['ctrl_exceedances'])
    W.append(d)
if DRIVE == 1:
    W[0]['c_band'] -= 1 if W[0]['c_band'] > 0 else -1
if DRIVE == 4:
    W[0].pop('cont_snr', None)


def ratio(ws):
    s = sum(x['s_band'] for x in ws)
    c = sum(x['c_band'] for x in ws)
    nc = sum(x['n_ctrl'] for x in ws)
    return ((s / float(len(ws))) / (c / float(nc))) if c else float('nan'), s, c, nc


def bootstrap(ws, fn, seed, nboot=NBOOT, singly=False):
    """block bootstrap of fn over the windows ws; fn(list of window dicts) -> float"""
    by = collections.defaultdict(list)
    for i, x in enumerate(ws):
        by[x['eb'] if not singly else i].append(x)
    ks = sorted(by, key=str)
    # vectorised for the ratio: per-block sums
    sb = np.array([sum(x['s_band'] for x in by[k]) for k in ks], float)
    cb = np.array([sum(x['c_band'] for x in by[k]) for k in ks], float)
    nb = np.array([len(by[k]) for k in ks], float)
    ncb = np.array([sum(x['n_ctrl'] for x in by[k]) for k in ks], float)
    g = np.random.default_rng(seed)
    pk = g.integers(0, len(ks), size=(nboot, len(ks)))
    return (sb[pk].sum(1) / nb[pk].sum(1)) / (cb[pk].sum(1) / ncb[pk].sum(1)), len(ks)


def summarise(ws, seed, label):
    r, s, c, nc = ratio(ws)
    bt, nblk = bootstrap(ws, None, seed)
    out = dict(label=label, ratio=r, star_events=int(s), ctrl_events=int(c), n_windows=len(ws), n_ctrl_pos=int(nc),
               n_blocks=nblk, lo95=float(np.percentile(bt, 2.5)), hi95=float(np.percentile(bt, 97.5)),
               lo90=float(np.percentile(bt, 5)), hi90=float(np.percentile(bt, 95)),
               p_le_1=float(np.mean(bt <= 1.0)))
    # weaker cells in this subset: found at the stars vs E_trig(subset) x pooled control rate
    if all('p_trig' in x for x in ws):
        out['star_sec'] = sum(x['star_sec'] for x in ws)
        out['sec_exp'] = sum(x['p_trig'] for x in ws) * RATE
    return out, bt


# ====================================================================== Y1 census
RATE = sum(x.get('ctrl_sec', 0) for x in W) / float(sum(x.get('ctrl_exc', 0) for x in W))
ALL, BT_ALL = summarise(W, SEED, 'all')
ck('Y1 census counts and ratio = chance_v414 / the resampling export',
   ALL['star_events'] == int(tv('CeNearNStar').replace('\\,', '')) and ALL['n_windows'] == int(tv('CeNearNWin'))
   and ALL['ctrl_events'] == RS['near_n_control_events'] and ALL['n_ctrl_pos'] == RS['near_n_control_positions']
   and '%.3f' % ALL['ratio'] == tv('CeNear'),
   'star %d events / %d windows; controls %d events / %d positions; ratio %.4f'
   % (ALL['star_events'], ALL['n_windows'], ALL['ctrl_events'], ALL['n_ctrl_pos'], ALL['ratio']))
_bt1, _ = bootstrap(W, None, SEED + 99)
_q = (5.0, 95.0) if DRIVE == 3 else (2.5, 97.5)        # drive 3: a 90 per cent interval printed as the 95
_lo, _hi = float(np.percentile(_bt1, _q[0])), float(np.percentile(_bt1, _q[1]))
ck('Y3 the block-resampled 95 per cent interval reproduces \\CeNearIntLo-\\CeNearIntHi within 0.01',
   abs(_lo - float(tv('CeNearIntLo'))) < 0.01 and abs(_hi - float(tv('CeNearIntHi'))) < 0.01,
   '%.3f-%.3f vs %s-%s' % (_lo, _hi, tv('CeNearIntLo'), tv('CeNearIntHi')))

# ====================================================================== Y2 arrays
ARR = {}
BT = {}
if DRIVE == 2:
    for x in W:
        x['array'] = '12m' if x['array'] == '7m' else '7m'
for i, a in enumerate(('7m', '12m')):
    ARR[a], BT[a] = summarise([x for x in W if x['array'] == a], SEED + 1 + i, a)
BK = J('bkg_r28.json')['configurations']['array']
ck('Y2 the arrays partition windows, events, positions; each ratio = bkg_r28\'s',
   ARR['7m']['n_windows'] + ARR['12m']['n_windows'] == ALL['n_windows']
   and ARR['7m']['star_events'] + ARR['12m']['star_events'] == ALL['star_events']
   and ARR['7m']['ctrl_events'] + ARR['12m']['ctrl_events'] == ALL['ctrl_events']
   and all(abs(ARR[a]['ratio'] - BK[a]['near'][0]) < 1e-12 and ARR[a]['star_events'] == BK[a]['near'][3]
           for a in ARR),
   '; '.join('%s %.3f (%.3f-%.3f) %d/%d vs %d/%d' % (a, v['ratio'], v['lo95'], v['hi95'], v['star_events'],
                                                    v['n_windows'], v['ctrl_events'], v['n_ctrl_pos'])
             for a, v in ARR.items()))
_n = min(BT['7m'].size, BT['12m'].size)
DIFF = BT['7m'][:_n] - BT['12m'][:_n]
REC['array_difference'] = dict(lo95=float(np.percentile(DIFF, 2.5)), hi95=float(np.percentile(DIFF, 97.5)),
                               p_le_0=float(np.mean(DIFF <= 0)))
# ====================================================================== r39-I: decision D-SIGN
# Y1-Y3 above pin the record (every census window).  From here on every number, the json and Fig. N7 use only the
# windows whose spectrum is the star's as published (t1d_basis_r39.py, the chance comparison's basis; re-extracted
# windows left out, as in T1d's near ratio, because the record's star profiles are not theirs).  Y7: the census and
# per-array ratios equal t1d_family_r39.json's near ratios (the same windows, the same events).
import t1d_basis_r39 as _TB  # noqa: E402
W_FULL, ARR_FULL = W, dict(ARR)
W = [x for x in W if _TB.basis(x['eb'], x['lo'], x['hi'], x['star']) == _TB.PUB]
RATE = sum(x.get('ctrl_sec', 0) for x in W) / float(sum(x.get('ctrl_exc', 0) for x in W))
ALL, BT_ALL = summarise(W, SEED, 'all')
for i, a in enumerate(('7m', '12m')):
    ARR[a], BT[a] = summarise([x for x in W if x['array'] == a], SEED + 1 + i, a)
_T1N = J('t1d_family_r39.json')['near']
ck('Y7 D-SIGN windows: census and per-array ratios and window counts = t1d_family_r39.json near',
   all(abs(v['ratio'] - _T1N[k]['ratio']) < 1e-9 and v['n_windows'] == _T1N[k]['n_win']
       for k, v in (('all', ALL), ('7m', ARR['7m']), ('12m', ARR['12m']))),
   '; '.join('%s %.4f/%d vs %.4f/%d' % (k, v['ratio'], v['n_windows'], _T1N[k]['ratio'], _T1N[k]['n_win'])
             for k, v in (('all', ALL), ('7m', ARR['7m']), ('12m', ARR['12m']))))
_n = min(BT['7m'].size, BT['12m'].size)
DIFF = BT['7m'][:_n] - BT['12m'][:_n]
REC['array_difference'] = dict(lo95=float(np.percentile(DIFF, 2.5)), hi95=float(np.percentile(DIFF, 97.5)),
                               p_le_0=float(np.mean(DIFF <= 0)))
REC['near_by_array_dsign'] = ARR
# Y6: cycles
_yrs = []
for e in {x['eb'] for x in W}:
    for p in META[e].get('project', []):
        mm = re.search(r'(\d{4})\.\d\.\d+', p)
        if mm:
            _yrs.append(int(mm.group(1)))
if DRIVE == 6:
    _yrs.append(2026)
ck('Y6 every block is from a project of Cycle 11 or earlier (code year <= 2024): one correlator per array',
   _yrs and max(_yrs) <= 2024, 'project years %d-%d' % (min(_yrs), max(_yrs)))

# ====================================================================== Y4/Y5 covariates
_miss = [x['key'] for x in W if x.get('cont_snr') is None or 'offset_arcsec' not in x or 'p_trig' not in x]
ck('Y4 every window has its continuum S/N, offset, beam and trigger rate', not _miss, '%d missing %s' % (len(_miss),
                                                                                                    _miss[:2]))
if FAIL:
    print('\nFAILED: %s' % ', '.join(FAIL))
    sys.exit(1)
for x in W:
    x['off_beams'] = x.get('offset_arcsec', 0.0) / x['beam']
    x['off_pb'] = x.get('offset_arcsec', 0.0) / x.get('theta_pb', 1.0)
SN_EDGES = (3.0, 10.0)          # continuum S/N: below 3 (none detected), 3-10, at least 10
OFF_EDGE = 1.0                  # synthesised beams (bkg_r28's phase-centre convention)


def snbin(x):
    s = x.get('cont_snr') or 0.0
    return 'S/N < 3' if s < SN_EDGES[0] else ('3 <= S/N < 10' if s < SN_EDGES[1] else 'S/N >= 10')


def offbin(x):
    return 'within 1 beam' if x['off_beams'] <= OFF_EDGE else 'beyond 1 beam'


COV = collections.OrderedDict()
_seed = SEED + 10
for cname, fn, labels in (('continuum', snbin, ('S/N < 3', '3 <= S/N < 10', 'S/N >= 10')),
                          ('offset', offbin, ('within 1 beam', 'beyond 1 beam')),
                          ('field', lambda x: 'mosaic' if x['mosaic'] else 'single pointing',
                           ('single pointing', 'mosaic'))):
    for arr in ('all', '7m', '12m'):
        ws_a = [x for x in W if arr == 'all' or x['array'] == arr]
        parts = []
        for lb in labels:
            ws = [x for x in ws_a if fn(x) == lb]
            if DRIVE == 5 and cname == 'continuum' and lb == labels[0] and ws:
                ws = ws[1:]
            if not ws:
                continue
            _seed += 1
            s_, _bt = summarise(ws, _seed, lb)
            s_.update(covariate=cname, array=arr)
            COV.setdefault(cname, []).append(s_)
            parts.append(s_)
        ck('Y5 %s / %s: the bins partition the windows and events' % (cname, arr),
           sum(p['n_windows'] for p in parts) == len(ws_a)
           and sum(p['star_events'] for p in parts) == sum(x['s_band'] for x in ws_a), '')
# a trend statistic that uses every window: block-resampled Spearman-like slope of the per-window excess on log S/N
#   per window e_w = s_w - c_w / n_ctrl (star events minus the control mean, in the band); the slope of e_w on the
#   covariate by least squares, its block-resampled interval
def slope_ci(ws, key, seed, transform=lambda v: v):
    by = collections.defaultdict(list)
    for x in ws:
        by[x['eb']].append(x)
    ks = sorted(by)
    xs = [np.array([transform(x[key]) for x in by[k]], float) for k in ks]
    es = [np.array([x['s_band'] - x['c_band'] / float(x['n_ctrl']) for x in by[k]], float) for k in ks]
    def fit(idx):
        X = np.concatenate([xs[i] for i in idx])
        E = np.concatenate([es[i] for i in idx])
        X = X - X.mean()
        return float((X * E).sum() / (X * X).sum())
    b0 = fit(range(len(ks)))
    g = np.random.default_rng(seed)
    bb = np.array([fit(g.integers(0, len(ks), len(ks))) for _ in range(2000)])
    return dict(slope=b0, lo95=float(np.percentile(bb, 2.5)), hi95=float(np.percentile(bb, 97.5)),
                p_le_0=float(np.mean(bb <= 0)), n_windows=len(ws), n_blocks=len(ks))


SLOPES = {}
for arr in ('all', '7m', '12m'):
    ws_a = [x for x in W if arr == 'all' or x['array'] == arr]
    SLOPES['continuum|' + arr] = slope_ci(ws_a, 'cont_snr', SEED + 200 + len(SLOPES),
                                          lambda v: math.asinh((v or 0.0) / 3.0))
    SLOPES['offset|' + arr] = slope_ci(ws_a, 'off_beams', SEED + 300 + len(SLOPES), lambda v: math.log1p(v))

# ====================================================================== Fig. N7 (a): cumulative ladder by array
CUM = []
for arr in ('7m', '12m'):
    ws = [x for x in W if x['array'] == arr]
    by = collections.defaultdict(list)
    for x in ws:
        by[x['eb']].append(x)
    ks = sorted(by)
    g = np.random.default_rng(SEED + 500 + len(CUM))
    pk = g.integers(0, len(ks), size=(4000, len(ks)))
    for lv in LEVELS:
        sb = np.array([sum(x['lad'][lv]['star_out'] for x in by[k]) for k in ks], float)
        cb = np.array([sum(x['lad'][lv]['ctrl_out'] for x in by[k]) for k in ks], float)
        nb = np.array([len(by[k]) for k in ks], float)
        ncb = np.array([sum(x['n_ctrl'] for x in by[k]) for k in ks], float)
        r0 = (sb.sum() / nb.sum()) / (cb.sum() / ncb.sum()) if cb.sum() else float('nan')
        rb = (sb[pk].sum(1) / nb[pk].sum(1)) / np.maximum(cb[pk].sum(1) / ncb[pk].sum(1), 1e-300)
        CUM.append(dict(array=arr, level=float(lv), star_per_window=sb.sum() / nb.sum(),
                        ctrl_per_position=cb.sum() / ncb.sum(), ratio=r0, ratio_lo95=float(np.percentile(rb, 2.5)),
                        ratio_hi95=float(np.percentile(rb, 97.5)), n_windows=int(nb.sum()),
                        n_ctrl_pos=int(ncb.sum()), star_events=int(sb.sum()), ctrl_events=int(cb.sum()),
                        includes_trigger_cells=float(lv) >= 5.0))

# ====================================================================== macros
f3 = lambda v: '%.3f' % v  # noqa: E731
f2 = lambda v: '%.2f' % v  # noqa: E731
m('ZaNearBandLo', '%g' % float(BLO), 'band of the star-to-control ratio: lower edge of T')
m('ZaNearBandHi', '%g' % float(BHI), 'band: upper edge (the trigger, excluded)')
for a, tag in (('all', 'All'), ('7m', 'Sev'), ('12m', 'Twl')):
    v = ALL if a == 'all' else ARR[a]
    # twins not re-emitted: census ratio/interval/star events/windows = chance_v414's \CeNear, \CeNearIntLo/Hi,
    # \CeNearNStar, \CeNearNWin; array ratios and intervals = bkg_r28's \BgArrSevenRatio(Lo/Hi),
    # \BgArrTwelveRatio(Lo/Hi) (Y2 asserts the values equal)
    if True:     # r39-I: the census counts are D-SIGN now (\CeNearNStar/\CeNearNWin stay the record's)
        m('ZaNr%sNStar' % tag, format(v['star_events'], ',').replace(',', '\\,'), '%s: star events in the band' % a)
        m('ZaNr%sNWin' % tag, '%d' % v['n_windows'], '%s: windows' % a)
    m('ZaNr%sNCtl' % tag, format(v['ctrl_events'], ',').replace(',', '\\,'), '%s: control events in the band' % a)
    m('ZaNr%sNPos' % tag, format(v['n_ctrl_pos'], ',').replace(',', '\\,'), '%s: control positions' % a)
    m('ZaNr%sNBlk' % tag, '%d' % v['n_blocks'], '%s: execution blocks' % a)
    if True:    # r39-I (E1 minor 6): the census interval too, so the text and Fig. 13 print one interval per ratio
        # r38-I round 3 (review E3 C6): the array interval at the precision Fig. 13 prints it (block resampling, 95 %)
        m('ZaNr%sLo' % tag, f2(v['lo95']), '%s: star-to-control ratio, 95 per cent interval, low' % a)
        m('ZaNr%sHi' % tag, f2(v['hi95']), '%s: star-to-control ratio, 95 per cent interval, high' % a)
_cc = np.array([x['cont_snr_chan'] for x in W if x.get('cont_snr_chan') is not None])
m('ZaCnChanMax', '%.2f' % float(np.max(_cc)), 'largest continuum at the star in units of the per-channel scatter of '
  'the time-averaged spectrum (a multiplicative bandpass error delta adds about delta times this to T)')
m('ZaCnChanNinety', '%.2f' % float(np.percentile(_cc, 90)), '90th percentile of the same over the windows')
REC['cont_per_channel'] = dict(max=float(np.max(_cc)), p90=float(np.percentile(_cc, 90)),
                               median=float(np.median(_cc)))
# the weaker cells in the continuum bins: chance that >= the observed number land in the 3-10 bin, given its share
from scipy.stats import binom  # noqa: E402
_cm = {c['label']: c for c in COV['continuum'] if c['array'] == 'all'}
_tot_o = sum(c['star_sec'] for c in _cm.values())
_tot_e = sum(c['sec_exp'] for c in _cm.values())
_mid = _cm['3 <= S/N < 10']
REC['weaker_in_mid_continuum'] = dict(obs=_mid['star_sec'], of=_tot_o, share=_mid['sec_exp'] / _tot_e,
                                      p=float(binom.sf(_mid['star_sec'] - 1, _tot_o, _mid['sec_exp'] / _tot_e)))
m('ZaCnMidSecShare', '%.2f' % (_mid['sec_exp'] / _tot_e), 'expected share of the weaker cells in the 3<=S/N<10 bin')
m('ZaCnMidSecP', '%.2f' % REC['weaker_in_mid_continuum']['p'], 'binomial P of at least the observed weaker cells '
  'in that bin given that share')
for k_, v_ in SLOPES.items():
    tg = {'continuum|all': 'CnAll', 'continuum|7m': 'CnSev', 'continuum|12m': 'CnTwl', 'offset|all': 'OfAll',
          'offset|7m': 'OfSev', 'offset|12m': 'OfTwl'}[k_]
    m('ZaSl%sP' % tg, '%.2f' % v_['p_le_0'], 'block-resampled P(slope <= 0) of the per-window band excess on %s' % k_)
m('ZaNrDiffLo', f2(REC['array_difference']['lo95']), '7 m minus 12 m ratio, 95 per cent interval, low')
m('ZaNrDiffHi', f2(REC['array_difference']['hi95']), '7 m minus 12 m ratio, 95 per cent interval, high')
_cov = {(c['covariate'], c['array'], c['label']): c for v in COV.values() for c in v}
for (cn, arr, lb), c in _cov.items():
    tag = {'continuum': 'Cn', 'offset': 'Of', 'field': 'Fd'}[cn] + {'all': 'All', '7m': 'Sev', '12m': 'Twl'}[arr] + \
        {'S/N < 3': 'Lo', '3 <= S/N < 10': 'Mid', 'S/N >= 10': 'Hi', 'within 1 beam': 'On', 'beyond 1 beam': 'Off',
         'single pointing': 'Sgl', 'mosaic': 'Mos'}[lb]
    m('Za%sRatio' % tag, f2(c['ratio']), '%s, %s windows, %s: ratio 4<=T<5' % (cn, arr, lb))
    m('Za%sLo' % tag, f2(c['lo95']), '... 95 per cent low')
    m('Za%sHi' % tag, f2(c['hi95']), '... 95 per cent high')
    m('Za%sNWin' % tag, '%d' % c['n_windows'], '... windows')
    if 'star_sec' in c:
        m('Za%sSecObs' % tag, '%d' % c['star_sec'], '... weaker cells at the stars')
        m('Za%sSecExp' % tag, '%.1f' % c['sec_exp'], '... weaker cells expected')

# ====================================================================== write
if FAIL:
    print('\nFAILED: %s' % ', '.join(FAIL))
    sys.exit(1)
if DRIVE is not None:
    print('za4_r38: drive %d passed every check -- it did NOT fire' % DRIVE)
    sys.exit(0)
for k, v in SLOPES.items():
    print('  slope %-16s %+.4f (%+.4f, %+.4f) P(<=0) %.3f' % (k, v['slope'], v['lo95'], v['hi95'], v['p_le_0']))
for cn, v in COV.items():
    for c in v:
        print('  %-9s %-4s %-16s %.3f (%.2f-%.2f) win %3d blk %3d  weaker %s/%s'
              % (cn, c['array'], c['label'], c['ratio'], c['lo95'], c['hi95'], c['n_windows'], c['n_blocks'],
                 c.get('star_sec'), '%.2f' % c.get('sec_exp', float('nan'))))
os.makedirs(os.path.join(OUTD, 'numbers'), exist_ok=True)
with open(os.path.join(OUTD, 'numbers/survey_numbers_round3811.tex'), 'w') as fh:
    fh.write('%% GENERATED by za4_r38.py (round %d) -- do not hand-edit.\n' % ROUND)
    for k in sorted(M):
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, M[k][0], M[k][1]))
json.dump(dict(generated_by='za4_r38.py', round=ROUND, seed=SEED, n_boot=NBOOT, rate_ctrl=RATE,
               near_all=ALL, near_by_array=ARR_FULL, covariates=COV, slopes=SLOPES, cumulative=CUM,
               macros={k: dict(value=v, meaning=mm) for k, (v, mm) in M.items()}, **REC),
          open(os.path.join(OUTD, 'za4_r38.json'), 'w'), indent=1, default=float)
with open(os.path.join(OUTD, 'za4_r38_n7_cumulative.csv'), 'w', newline='') as fh:
    wr = csv.DictWriter(fh, fieldnames=list(CUM[0].keys()))
    wr.writeheader()
    wr.writerows(CUM)
with open(os.path.join(OUTD, 'za4_r38_windows.csv'), 'w', newline='') as fh:
    cols = ['key', 'eb', 'star', 'array', 'mosaic', 'n_ctrl', 's_band', 'c_band', 'cont_mJy', 'cont_snr',
            'offset_arcsec', 'beam', 'theta_pb', 'off_beams', 'p_trig', 'star_sec', 'ctrl_sec', 'ctrl_exc']
    wr = csv.writer(fh)
    wr.writerow(cols)
    for x in W:
        wr.writerow([x.get(c, '') if not isinstance(x.get(c), float) else '%.6g' % x[c] for c in cols])
with open(os.path.join(OUTD, 'za4_r38_n7_covariates.csv'), 'w', newline='') as fh:
    cols = ['covariate', 'array', 'label', 'ratio', 'lo95', 'hi95', 'lo90', 'hi90', 'n_windows', 'n_blocks',
            'star_events', 'ctrl_events', 'n_ctrl_pos', 'star_sec', 'sec_exp']
    wr = csv.DictWriter(fh, fieldnames=cols, extrasaction='ignore')
    wr.writeheader()
    for v in COV.values():
        wr.writerows(v)
print('za4_r38: %d macros -> numbers/survey_numbers_round3811.tex' % len(M))
