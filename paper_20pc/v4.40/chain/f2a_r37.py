#!/usr/bin/env python3
r"""Round 3780 (r37-F2a, fresh review E2 M1): two cheap checks on the background model behind the one departure
from chance, each from products already in the chain.  -> numbers/survey_numbers_round3780.tex, f2a_r37.json.

(A) THE CELL RULES PER WINDOW, AND THE COMPARISON SPLIT BY ARRAY (E2 M3(a), M1(a); rulings (a) and M3).
    anycell_r36.py's own source is EXECUTED up to its macro section twice -- the adopted mask, and without SO with
    anycellgrid_r37.py's six substitutions -- and every window whose spectra were kept is tallied with its own
    functions (mask, screen): control exceedances, counted weaker cells and window extras at the controls; counted
    largest cell, weaker cells and window extra at the star.  That table is what zdeposit.py deposits as
    statistics/cell_rule_windows.csv, and the DEPOSITED program zdeposit_code/cell_rules.py (code/cell_rules.py,
    run by reproduce.py) is used here for every number:
    F1a the per-window table sums to anycell_r36's totals in both readings;
    F1b cell_rules.rules() on it gives anycell_r36's any-cell / every-cell / stellar-rate / weaker-cell / largest-cell
        probabilities bit for bit in both readings;
    F1  cell_rules.production_bv() rebuilds the production per-block realisations (the production bootstrap bit for
        bit); the array split is a block bootstrap over one array's own blocks (a block is one array), each window at
        its own share, the every-cell extra being that array's own control weaker-cell rate per exceedance;
    F2  the two arrays close (windows, blocks, counts, expectations, control tallies add up to the census);
    F3  the largest-cell split reproduces bkg_r28.py's own array subsets (expectation to 1e-9, count; P to 0.03).
(B) CROSS-STAR COINCIDENCES WITHOUT EDGE AND CENTRE CHANNELS (E2 M1(c), ruling (b)).  The all-window peak sample of
    coinc_r37.py (freqocc_v405.py's 3,027 rows, its source executed up to its RNG, as coinc_r37 does): the peaks pile up
    in the outermost 2 per cent of channels of a window and in the central 2 per cent (the histogram is written to the
    record).  A window whose peak lies in the first or last ceil(EDGE_FRAC n) channels, or within ceil(CEN_FRAC n / 2)
    channels of the centre, is dropped; the null redraws every remaining peak uniformly on its window's ALLOWED
    channels.  Same pair statistic as coinc_r37 (unordered pairs toward different stars within 5 MHz).  Reported for all
    windows and for the fine (Class A) windows alone.
    F4 with no channel cut the code reproduces coinc_r37.json's all-window pair count (1366) exactly, and its null mean
       within its own Monte Carlo error;
    F5 the cut removes exactly the windows whose peak lies in the excluded channels, and no allowed peak is excluded.

(C) BLOCK EPOCHS (E2 M3(c)).  r37inputs/F2a/block_first_integration_f2a.csv (frozen; made on hyd-astra by
    r37inputs/F2a/epochs_f2a.py from every *_srcspec.npz): each block's first integration at the star, and the
    largest difference between the stored extraction position and Gaia DR3 propagated to the block's own median
    integration time.  F6 it covers every main-sample block and its old-date columns are project_codes_v413.csv's;
    F7 every checkable position agrees to 5 mas.  zdeposit.py deposits the dates.
(D) EPS ERI'S BEAM RESPONSE (E2 m4, compliance C5): \FhEpsResp, the documented-beam response in the window that
    sets its limit (pb_atten x eta_beam_retained of per_target_results_v3.99.csv).  F8 that window's EIRP90 is the
    printed \YcEpsEirp and the response lies below \OffAcut.

Drives (each must print FAILED and write nothing):  1 one 7 m window relabelled 12 m (F2 control tallies / F3);
2 the production stream started one draw late (F1); 3 the cut keeps the centre channels (F5); 4 one 12 m weaker
cell dropped (F2).

    python3 f2a_r37.py [--drive N]
"""
import collections
import json
import math
import os
import sys

import numpy as np
from scipy.special import gammainc

HERE = os.path.dirname(os.path.abspath(__file__))
ROUND = 3780
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else None
OUT, FAIL, REC = collections.OrderedDict(), [], {}
EDGE_FRAC, CEN_FRAC = 0.02, 0.02
NDRAW_CO, SEED_CO = 4000, 3780


def m(k, v, meaning):
    assert k.isalpha() and k not in OUT, k
    OUT[k] = (v, meaning)


def ck(label, ok, detail=''):
    print('  %-74s %s  %s' % (label[:74], 'PASS' if ok else 'FAIL', detail))
    if not ok:
        FAIL.append(label.split()[0])


def edge_fmt(p, se, dp=2):
    """chancegrid_r34's / anycell_r36's printing rule: fewer places where two Monte Carlo errors cross a boundary."""
    while dp > 0 and not (se < 0.25 * 10.0 ** (-dp)
                          and ('%.*f' % (dp, p - 2 * se) == '%.*f' % (dp, p) == '%.*f' % (dp, p + 2 * se))):
        dp -= 1
    return '%.*f' % (dp, p)


def pfmt(p, se):
    return edge_fmt(p, se, 4 if p < 0.01 else (3 if p < 0.1 else 2))


# ====================================================================== (A) the array split
print('A  the cell rules per window (both masks), rebuilt by the deposited code; the comparison split by array')
sys.path.insert(0, os.path.join(HERE, 'zdeposit_code'))
import cell_rules as CR  # noqa: E402  the deposited implementation (code/cell_rules.py), used here and in reproduce.py

SUBS_NOSO = [("RS = J('chance_resample_r30.json')", "RS = J('chance_resample_r30_masknoso.json')"),
             ("CV = J('chance_v414.json')", "CV = J('chance_v414_masknoso.json')"),
             ("REST = np.array(sorted(v[0] for v in mf.TRANS.values()))",
              "NOSO = {k: v for k, v in mf.TRANS.items() if mf.species(k) != 'SO'}\n"
              "REST = np.array(sorted(v[0] for v in NOSO.values()))"),
             ("nm, _f0, dv = mf.nearest(fstar(w, f_topo))", "nm, _f0, dv = mf.nearest(fstar(w, f_topo), NOSO)"),
             ("len(S_PRIM) == CV['observed'] == int(tv('CeObs'))", "len(S_PRIM) == CV['observed']"),
             ("N_SEC_STAR == int(tv('CkNSecondary')) and len(S_SECN) == int(tv('CkNSecUnattr'))", "True")]


def run_anycell(reading):
    """anycell_r36.py's own source up to its macro section; for the no-SO reading anycellgrid_r37.py's six
    substitutions (and nothing else)."""
    src0 = open(os.path.join(HERE, 'anycell_r36.py')).read()
    src = src0[:src0.index("m('AcRulePrimary'")]
    if reading == 'without_SO':
        for x, y in SUBS_NOSO:
            assert src.count(x) == 1, x
            src = src.replace(x, y)
    ns = {'__file__': os.path.join(HERE, 'anycell_r36.py'), '__name__': 'anycell_f2a_' + reading}
    cwd, argv, so = os.getcwd(), sys.argv, sys.stdout
    os.chdir(HERE)
    sys.path.insert(0, HERE)
    sys.argv = ['anycell_r36.py']
    sys.stdout = open(os.devnull, 'w')
    try:
        exec(compile(src, 'anycell_f2a_' + reading, 'exec'), ns)
    finally:
        sys.argv, sys.stdout = argv, so
        os.chdir(cwd)
    return ns


NS = {r: run_anycell(r) for r in ('with_SO', 'without_SO')}
ck('F0 anycell_r36\'s own checks pass in both executed readings', not NS['with_SO']['FAIL'] and not NS['without_SO']['FAIL'],
   str([NS[r]['FAIL'] for r in NS]))
_so = sys.stdout
_cwd = os.getcwd()
META = json.load(open(os.path.join(HERE, 'archive_meta_v381.json')))['ebs']
ARR = lambda eb: META[eb]['array']  # noqa: E731
RS0 = NS['with_SO']['RS']
_rsw = collections.defaultdict(list)
for r in RS0['windows']:
    lo, hi = sorted((float(r['flo_GHz']), float(r['fhi_GHz'])))
    _rsw[(r['eb'], round(lo, 3), round(hi, 3))].append(r)
import star_alias as SA  # noqa: E402


def rs_match(w):
    lo, hi = sorted((w['lo'], w['hi']))
    c = _rsw.get((w['eb'], round(lo, 3), round(hi, 3)), [])
    if len(c) > 1:
        c = [r for r in c if SA.canon(r['star_name']) == SA.canon(w['star'])]
    assert len(c) == 1, ('window not placed in the resampling list', w['key'], len(c))
    return c[0]


ROWS = collections.OrderedDict()
for reading, ns in NS.items():
    for w in ns['AC']['windows']:
        if w['key'] not in ROWS:
            rm = rs_match(w)
            ROWS[w['key']] = dict(key=w['key'], eb=w['eb'], star=w['star'], rs_star_name=rm['star_name'],
                                  rs_flo_GHz=rm['flo_GHz'], rs_fhi_GHz=rm['fhi_GHz'], array=ARR(w['eb']),
                                  n_ctrl_retained=len(w['ctrl']), ctrl_exceedances=0)
        t = ROWS[w['key']]
        nexc = nsec = nbx = 0
        for c in w['ctrl']:
            if c['win_max'] < ns['TRIG']:
                continue
            ev = {e[0]: e for e in c['events']}
            mx = ev[c['max_chan']]
            att = ns['ctrl_masked'](w, mx[2])
            tl = (not att) and ns['screened'](mx[2])
            sec = [e for k_, e in ev.items() if k_ != c['max_chan']
                   and not ns['ctrl_masked'](w, e[2]) and not ns['screened'](e[2])]
            nexc += 1
            nsec += len(sec)
            nbx += int((att or tl) and len(sec) > 0)
        if reading == 'with_SO':
            t['ctrl_exceedances'] = nexc
        else:
            assert t['ctrl_exceedances'] == nexc, 'control exceedances depend on the mask'
        t['ctrl_weaker_cells_' + reading] = nsec
        t['ctrl_window_extra_' + reading] = nbx
        t['star_largest_counted_' + reading] = 0
        t['star_weaker_cells_' + reading] = 0
        t['star_window_extra_' + reading] = 0
    for w, e in ns['S_PRIM']:
        ROWS[w['key']]['star_largest_counted_' + reading] += 1
    for w, e in ns['S_SECN']:
        ROWS[w['key']]['star_weaker_cells_' + reading] += 1
    for w in ns['S_BX']:
        ROWS[w['key']]['star_window_extra_' + reading] += 1
if DRIVE == 1:
    _k = next(k for k, t in ROWS.items() if t['array'] == '7m' and t['ctrl_exceedances'])
    ROWS[_k]['array'] = '12m'
if DRIVE == 4:
    _k = next(k for k, t in ROWS.items() if t['array'] == '12m' and t['star_weaker_cells_with_SO'])
    ROWS[_k]['star_weaker_cells_with_SO'] -= 1
RL = list(ROWS.values())
_ok1 = True
for reading, ns in NS.items():
    c = CR.counts(RL, reading)
    _ok1 &= (c['ctrl_exc'], c['ctrl_sec'], c['ctrl_win_extra'], c['star_largest'], c['star_sec'], c['star_win_extra']) \
        == (ns['C_EXC'], ns['C_SECN'], ns['C_BX'], len(ns['S_PRIM']), len(ns['S_SECN']), len(ns['S_BX']))
ck('F1a the per-window table sums to anycell_r36\'s totals in both readings (control exceedances, weaker cells, '
   'window extras; star maxima, weaker cells, window extras)', _ok1,
   str({r: CR.counts(RL, r) for r in NS}))
# the deposited rule code, on the production resampling, gives anycell_r36's results bit for bit
_ok2, _det = True, []
for reading, ns in NS.items():
    R = CR.rules(ns['RD'], CR.counts(RL, reading))
    for nm in ('win', 'cell'):
        _ok2 &= R[nm]['p'] == ns['RES'][nm]['p'] and R[nm]['exp'] == ns['RES'][nm]['exp'] \
            and R[nm]['p_near'] == ns['RES'][nm]['p_near'] and R[nm]['obs'] == ns['RES'][nm]['obs']
    _ok2 &= R['sec']['p'] == ns['P_SEC'] and R['largest']['p'] == ns['P_PRIM']
    _det.append('%s cell %d/%.2f P %.6f' % (reading, R['cell']['obs'], R['cell']['exp'], R['cell']['p']))
ck('F1b code/cell_rules.py on the per-window table reproduces anycell_r36 (any cell, every cell, stellar rate, '
   'weaker cells, largest cell) bit for bit in both readings', _ok2, '; '.join(_det))
RD = NS['with_SO']['RD']
_win = sorted(RS0['windows'], key=lambda r: (r['block_order'], r['window_order']))
BLK_EB = [None] * RD.NB
for r in _win:
    assert BLK_EB[r['block_order']] in (None, r['eb'])
    BLK_EB[r['block_order']] = r['eb']
BLK_ARR = [ARR(e) for e in BLK_EB]
_seed0 = RD.seed
if DRIVE == 2:
    RD.seed += 1
BV, BOOT = CR.production_bv(RD)
RD.seed = _seed0
ck('F1 the per-block realisations rebuilt by cell_rules.py give the production bootstrap of the expectation bit for '
   'bit', np.array_equal(BOOT, RD.boot), 'max |diff| %.3g' % float(np.max(np.abs(BOOT - RD.boot))))
SPLIT = CR.array_split(RD, BV, BLK_ARR, RL)
S7, S12 = SPLIT['7m'], SPLIT['12m']
_n = NS['with_SO']
ck('F2 the two arrays close: windows, blocks, observed counts, expectations and control tallies add up to the census',
   S7['n_windows'] + S12['n_windows'] == RD.N_REF and S7['n_blocks'] + S12['n_blocks'] == RD.NB
   and S7['largest']['obs'] + S12['largest']['obs'] == len(_n['S_PRIM'])
   and S7['cell']['obs'] + S12['cell']['obs'] == len(_n['S_PRIM']) + len(_n['S_SECN'])
   and S7['sec']['obs'] + S12['sec']['obs'] == len(_n['S_SECN'])
   and abs(S7['largest']['exp'] + S12['largest']['exp'] - _n['E_CEN']) < 1e-9
   and S7['counts']['ctrl_exc'] + S12['counts']['ctrl_exc'] == _n['C_EXC']
   and S7['counts']['ctrl_sec'] + S12['counts']['ctrl_sec'] == _n['C_SECN']
   and S7['counts']['ctrl_exc'] > 0 and S12['counts']['ctrl_exc'] > 0
   and sum(1 for a in BLK_ARR if a == '7m') == S7['n_blocks']
   and all(ARR(t['eb']) == t['array'] for t in RL),
   '7 m: %d win, %d/%.2f largest, %d/%.2f cell, %d/%.2f sec; 12 m: %d win, %d/%.2f, %d/%.2f, %d/%.2f'
   % (S7['n_windows'], S7['largest']['obs'], S7['largest']['exp'], S7['cell']['obs'], S7['cell']['exp'],
      S7['sec']['obs'], S7['sec']['exp'], S12['n_windows'], S12['largest']['obs'], S12['largest']['exp'],
      S12['cell']['obs'], S12['cell']['exp'], S12['sec']['obs'], S12['sec']['exp']))
BK = json.load(open(os.path.join(HERE, 'bkg_r28.json')))
_bk = BK['configurations']['array']
ck('F3 the largest-cell split reproduces bkg_r28\'s array subsets (expectation, count; P to 0.03)',
   all(abs(SPLIT[a]['largest']['exp'] - _bk[a]['exp']) < 1e-9 and SPLIT[a]['largest']['obs'] == _bk[a]['obs']
       and abs(SPLIT[a]['largest']['p'] - _bk[a]['p_ge']) < 0.03 for a in ('7m', '12m')),
   '; '.join('%s bkg %s/%.3f P %.3f vs %.3f' % (a, _bk[a]['obs'], _bk[a]['exp'], _bk[a]['p_ge'],
                                                SPLIT[a]['largest']['p']) for a in ('7m', '12m')))
for a, pre in (('7m', 'FhSev'), ('12m', 'FhTwl')):
    s_, lab = SPLIT[a], a.replace('m', ' m')
    m(pre + 'NWin', '%d' % s_['n_windows'], 'carrier-search windows observed with the %s array' % lab)
    for nm, nmw in (('largest', 'Prim'), ('cell', 'Cell'), ('sec', 'Sec')):
        r = s_[nm]
        what = {'largest': 'largest cell (adopted rule)', 'cell': 'every unattributed cell',
                'sec': 'weaker cells only'}[nm]
        m(pre + nmw + 'Obs', '%d' % r['obs'], '%s, %s windows only: found at the stars' % (what, lab))
        m(pre + nmw + 'Exp', '%.1f' % r['exp'], '%s, %s windows only: predicted by the control positions' % (what, lab))
        m(pre + nmw + 'P', CR.pfmt(r['p'], r['se']), '%s, %s windows only: P(count >= found)' % (what, lab))
REC['array_split'] = SPLIT
REC['per_window'] = RL

# ====================================================================== (B) edge / centre channels
print('B  cross-star coincidences of window peaks, edge and centre channels removed')
import random  # noqa: E402
fsrc = open(os.path.join(HERE, 'freqocc_v405.py')).read()
cut = fsrc.index('rng = random.Random(SEED)')
fns = {'__file__': os.path.join(HERE, 'freqocc_v405.py'), '__name__': 'freqocc_f2a'}
os.chdir(HERE)
sys.stdout = open(os.devnull, 'w')
try:
    exec(compile(fsrc[:cut], 'freqocc_f2a', 'exec'), fns)
finally:
    sys.stdout = _so
    os.chdir(_cwd)
ROWS, TOL = fns['rows'], fns['TOL_MHZ']
CO = json.load(open(os.path.join(HERE, 'coinc_r37.json')))


def xpairs(f, key):
    o = np.argsort(f, kind='mergesort')
    f, key = f[o], key[o]
    k, n = 0, len(f)
    for i in range(n):
        j = i + 1
        while j < n and (f[j] - f[i]) * 1e3 < TOL:
            k += key[j] != key[i]
            j += 1
    return k


KCH = np.array([int(round((r['f'] - r['f0']) / r['dw'])) for r in ROWS])
NCH = np.array([r['n'] for r in ROWS])
F0 = np.array([r['f0'] for r in ROWS])
DW = np.array([r['dw'] for r in ROWS])
STAR = np.array([r['star'] for r in ROWS])
FINE = np.array([r['cls'] == 'A' for r in ROWS])
# the peak-position histogram the cut is chosen from (2 per cent bins, as the referee read it)
XPOS = KCH / (NCH - 1.0)
HIST = {lab: np.histogram(XPOS[s], bins=50, range=(0.0, 1.0 + 1e-9))[0].tolist()
        for lab, s in (('all', np.ones(len(ROWS), bool)), ('fine', FINE), ('coarse', ~FINE))}


def allowed(k, n, keep_centre=False):
    ne = np.ceil(EDGE_FRAC * n).astype(int)
    hc = np.ceil(CEN_FRAC * n / 2.0).astype(int)
    ok = (k >= ne) & (k <= n - 1 - ne)
    if not keep_centre:
        ok &= np.abs(k - (n - 1) / 2.0) > hc - 0.5
    return ok


KEEP = allowed(KCH, NCH, keep_centre=(DRIVE == 3))
_ref = allowed(KCH, NCH)
# F5: the cut removes exactly the peaks in the excluded channels (checked channel by channel on the reference rule)
_bad = [i for i in range(len(ROWS)) if KEEP[i] != _ref[i]]
ck('F5 the cut removes exactly the windows whose peak lies in the first/last %d %% or the central %d %% of channels'
   % (round(100 * EDGE_FRAC), round(100 * CEN_FRAC)), not _bad, '%d windows disagree with the rule' % len(_bad))


def coinc_test(sel, cutting, seed):
    idx = np.flatnonzero(sel & (KEEP if cutting else True))
    f = F0[idx] + KCH[idx] * DW[idx]
    obs = xpairs(f, STAR[idx])
    g = np.random.default_rng(seed)
    # each window's allowed channels, drawn uniformly
    allow = [np.flatnonzero(allowed(np.arange(NCH[i]), NCH[i])) if cutting else None for i in idx]
    null = np.empty(NDRAW_CO, int)
    for d in range(NDRAW_CO):
        if cutting:
            ch = np.array([a[g.integers(0, len(a))] for a in allow])
        else:
            ch = g.integers(0, NCH[idx])
        null[d] = xpairs(F0[idx] + ch * DW[idx], STAR[idx])
    p = float(np.mean(null >= obs))
    return dict(n_windows=int(len(idx)), n_stars=int(len(set(STAR[idx]))), observed=int(obs),
                null_mean=float(null.mean()), null_sd=float(null.std()), p_ge_obs=p,
                p_se=math.sqrt(max(p, 1.0 / NDRAW_CO) * (1 - p) / NDRAW_CO), ndraw=NDRAW_CO, seed=seed)


ALL = np.ones(len(ROWS), bool)
CO_UNCUT = coinc_test(ALL, False, SEED_CO)
_pub = CO['pairs_all_windows']
ck('F4 with no cut the pair count reproduces coinc_r37 exactly and its null mean within its Monte Carlo error',
   CO_UNCUT['observed'] == _pub['observed']
   and abs(CO_UNCUT['null_mean'] - _pub['null_mean']) < 4 * _pub['null_sd'] / math.sqrt(NDRAW_CO),
   '%d vs %d; null %.1f vs %.1f' % (CO_UNCUT['observed'], _pub['observed'], CO_UNCUT['null_mean'], _pub['null_mean']))
CO_CUT = coinc_test(ALL, True, SEED_CO + 1)
CO_FINE_UNCUT = coinc_test(FINE, False, SEED_CO + 2)
CO_FINE_CUT = coinc_test(FINE, True, SEED_CO + 3)
CO_COARSE_CUT = coinc_test(~FINE, True, SEED_CO + 4)


def pco(r):
    """P from NDRAW draws: an upper limit where no draw reaches the count; one significant figure below 0.01
    (a handful of draws), two places above (the record carries the Monte Carlo error)."""
    if r['p_ge_obs'] == 0.0:
        return '<%s' % ('%.1g' % (1.0 / NDRAW_CO))
    if r['p_ge_obs'] < 0.01:
        return '%.1g' % r['p_ge_obs']
    return '%.2f' % r['p_ge_obs']


_excess_left = CO_CUT['p_ge_obs'] < 0.05
m('FhEdgePct', '%d' % round(100 * EDGE_FRAC), 'per cent of channels removed at EACH edge of every window')
m('FhCenPct', '%d' % round(100 * CEN_FRAC), 'per cent of channels removed around the centre of every window')
m('FhCoNWin', '%d' % CO_CUT['n_windows'], 'windows (all classes) whose peak survives the edge/centre cut')
m('FhCoNWinAll', '%d' % len(ROWS), 'windows (all classes) in the peak sample before the cut')
m('FhCoObs', '%d' % CO_CUT['observed'], 'cross-star pairs of peaks within 5 MHz after the cut (all windows)')
m('FhCoExp', '%.0f' % CO_CUT['null_mean'], 'expected by chance after the cut (all windows)')
m('FhCoP', pco(CO_CUT), 'P(pairs >= found) after the cut (all windows)')
m('FhCoFineObs', '%d' % CO_FINE_CUT['observed'], 'the same, fine (carrier-search) windows only: found')
m('FhCoFineExp', '%.0f' % CO_FINE_CUT['null_mean'], 'fine windows only: expected')
m('FhCoFineP', pco(CO_FINE_CUT), 'fine windows only: P')
m('FhCoFineAllObs', '%d' % CO_FINE_UNCUT['observed'], 'fine windows only, no cut: found')
m('FhCoFineAllExp', '%.0f' % CO_FINE_UNCUT['null_mean'], 'fine windows only, no cut: expected')
m('FhCoFineNWin', '%d' % CO_FINE_CUT['n_windows'], 'fine windows whose peak survives the cut')
m('FhCoCoarseObs', '%d' % CO_COARSE_CUT['observed'], 'coarse windows only, after the cut: found')
m('FhCoCoarseExp', '%.0f' % CO_COARSE_CUT['null_mean'], 'coarse windows only, after the cut: expected')
m('FhCoCoarseP', pco(CO_COARSE_CUT), 'coarse windows only, after the cut: P')
m('FhCoVerdict', 'remains' if _excess_left else 'disappears',
  'what happens to the cross-star excess when edge and centre channels are removed (P < 0.05 after the cut = remains)')
REC['coincidence'] = dict(edge_frac=EDGE_FRAC, cen_frac=CEN_FRAC, hist_2pct=HIST, uncut=CO_UNCUT, cut=CO_CUT,
                          fine_uncut=CO_FINE_UNCUT, fine_cut=CO_FINE_CUT, coarse_cut=CO_COARSE_CUT,
                          rule='a window is dropped when its peak lies in the first or last ceil(%.2f n) channels or '
                               'within ceil(%.2f n / 2) channels of the centre (|k - (n-1)/2| > that, kept); null: '
                               'each remaining peak redrawn uniformly on its window\'s allowed channels' %
                               (EDGE_FRAC, CEN_FRAC))
print('   cut: %d windows, %d vs %.1f, P %s; fine: %d vs %.1f (uncut %d vs %.1f), P %s; coarse cut %d vs %.1f'
      % (CO_CUT['n_windows'], CO_CUT['observed'], CO_CUT['null_mean'], pco(CO_CUT), CO_FINE_CUT['observed'],
         CO_FINE_CUT['null_mean'], CO_FINE_UNCUT['observed'], CO_FINE_UNCUT['null_mean'], pco(CO_FINE_CUT),
         CO_COARSE_CUT['observed'], CO_COARSE_CUT['null_mean']))


# ====================================================================== (C) block epochs (E2 M3(c))
print('C  block epochs: each block\'s own first integration, and the epoch the positions were propagated to')
import csv  # noqa: E402
FI = list(csv.DictReader(open(os.path.join(HERE, 'r37inputs', 'F2a', 'block_first_integration_f2a.csv'))))
PCV = {r['eb']: r for r in csv.DictReader(open(os.path.join(HERE, 'project_codes_v413.csv')))}
_main = [r for r in FI if r['eb'] in PCV]
ck('F6 the frozen first-integration record covers every main-sample block, and its old-date columns are '
   'project_codes_v413.csv\'s (the table the deposit printed)',
   len(_main) == len(PCV) and all(r['first_integration_mjd'] for r in _main)
   and all(abs(float(r['catalogue_epoch_mjd_v436']) - float(PCV[r['eb']]['epoch_mjd'])) < 1e-6
           and r['catalogue_epoch_source_v436'] == PCV[r['eb']]['epoch_source'] for r in _main),
   '%d of %d blocks' % (len(_main), len(PCV)))
_off = [abs(float(r['first_integration_mjd']) - float(r['catalogue_epoch_mjd_v436'])) for r in _main]
_pos = [float(r['extraction_position_resid_mas']) for r in _main if r['extraction_position_resid_mas']]
ck('F7 every checkable extraction position is Gaia propagated to the block\'s own median integration time (to 5 mas)',
   len(_pos) > 0.9 * len(_main) and max(_pos) < 5.0, '%d blocks, max %.2f mas' % (len(_pos), max(_pos)))
m('FhEpNBlk', '%d' % len(_main), 'main-sample execution blocks given their own first-integration time')
m('FhEpNOus', '%d' % sum(r['catalogue_epoch_source_v436'] == 'ous' for r in _main),
  'of them, blocks whose earlier deposited date was the observing unit\'s, not the block\'s')
m('FhEpNOff', '%d' % sum(d > 1.0 for d in _off), 'blocks whose earlier deposited date was more than a day from the '
  'block\'s own first integration')
m('FhEpMaxOffD', '%.0f' % max(_off), 'largest such difference, days')
m('FhEpNPosChk', '%d' % len(_pos), 'blocks whose stored extraction position could be checked against Gaia')
m('FhEpPosMaxMas', '%.0f' % math.ceil(max(_pos)), 'largest difference between the stored extraction position and Gaia '
  'propagated to the block\'s own median integration time, mas (rounded up)')
REC['epochs'] = dict(n_blocks=len(_main), n_off_1d=sum(d > 1.0 for d in _off), max_off_d=max(_off),
                     n_pos=len(_pos), pos_max_mas=max(_pos),
                     source='r37inputs/F2a/block_first_integration_f2a.csv, written by r37inputs/F2a/epochs_f2a.py '
                            'on hyd-astra from every *_srcspec.npz (times = the extracted integrations, t1_ra/t1_dec '
                            '= the stored barycentric position at the median integration time)')


# ====================================================================== (D) eps Eri's beam response (E2 m4 / C5)
print('D  eps Eri: the primary-beam response in the window that sets its limit')
import re  # noqa: E402
_pt = [r for r in csv.DictReader(open(os.path.join(HERE, 'per_target_results_v3.99.csv')))
       if r.get('search_class') == 'A' and r['star_name'].replace(' ', '').lower() == 'epseri']
_best = min(_pt, key=lambda r: float(r['eirp_p90_adopted_W']))
#: the response of the documented beam (Gaussian, FWHM 1.13 lambda/D): the catalogue's pb_atten is the code's 1.22
#: lambda/D response and eta_beam_retained carries it to the documented beam (zdeposit class_A_limits description)
EPS_A = float(_best['pb_atten']) * float(_best['eta_beam_retained'])


def _layer(name):
    pat = re.compile(r'\\newcommand\{\\%s\}\{((?:[^{}]|\{[^{}]*\})*)\}' % name)
    v = set()
    for fn in os.listdir(os.path.join(HERE, 'numbers')):
        if fn.startswith('survey_numbers') and fn.endswith('.tex') and '_drive' not in fn and 'round%d' % ROUND not in fn:
            v |= set(pat.findall(open(os.path.join(HERE, 'numbers', fn), errors='ignore').read()))
    assert len(v) == 1, (name, v)
    return v.pop()


_ye = _layer('YcEpsEirp').replace('\\times10^{', 'e').replace('}', '')
ck('F8 eps Eri\'s best carrier-search window is the one whose limit the paper prints (\\YcEpsEirp), and its response '
   'lies below the injected range (\\OffAcut)',
   '%.1e' % float(_best['eirp_p90_adopted_W']) == '%.1e' % float(_ye) and EPS_A < float(_layer('OffAcut'))
   and 0.0 < EPS_A < float(_best['pb_atten']),
   '%s: pb_atten %s x eta_beam %s = %.4f; EIRP90 %.3g vs \\YcEpsEirp %s' % (
       _best['eb'], _best['pb_atten'], _best['eta_beam_retained'], EPS_A, float(_best['eirp_p90_adopted_W']), _ye))
m('FhEpsResp', '%.2f' % EPS_A, 'primary-beam response (documented 1.13 lambda/D beam) at eps Eri in the window that '
  'sets its limit')
REC['eps_eri'] = dict(eb=_best['eb'], pb_atten_code=float(_best['pb_atten']),
                      eta_beam_retained=float(_best['eta_beam_retained']), response=EPS_A,
                      pb_offset_arcsec=float(_best['pb_offset_arcsec']))

# ====================================================================== write
if FAIL:
    print('\nFAILED: %s' % ', '.join(FAIL))
    sys.exit(1)
if DRIVE is not None:
    print('f2a_r37: drive %d passed every check -- it did NOT fire' % DRIVE)
    sys.exit(0)
assert ROUND == 3780
with open(os.path.join(HERE, 'numbers/survey_numbers_round3780.tex'), 'w') as fh:
    fh.write('%% GENERATED by f2a_r37.py (round %d) -- do not hand-edit.\n' % ROUND)
    for k, (v, _mn) in OUT.items():
        fh.write('\\newcommand{\\%s}{%s}\n' % (k, v))
json.dump(dict(generated_by='f2a_r37.py', round=ROUND, macros={k: dict(value=v, meaning=mn) for k, (v, mn) in OUT.items()},
               **REC), open(os.path.join(HERE, 'f2a_r37.json'), 'w'), indent=1, default=float)
print('f2a_r37: %d macros -> numbers/survey_numbers_round3780.tex' % len(OUT))
