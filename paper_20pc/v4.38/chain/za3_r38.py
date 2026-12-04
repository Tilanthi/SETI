#!/usr/bin/env python3
r"""Round 3810 (r38-S1, plan A3/A4(2)/A5): THE WEAKER-CELL AND EVERY-CELL CALIBRATION WITH THE CONTROL CELL RATE
RE-ESTIMATED INSIDE EVERY BLOCK RESAMPLING; THE STELLAR-RATE ROWS APPLIED PER ARRAY; THE COMPARISON SPLIT BY
MOSAIC / SINGLE FIELD.  -> numbers/survey_numbers_round3810.tex, za3_r38.json, za3_r38_table6.csv

WHAT THE v4.37 COMPUTATION DOES (code/cell_rules.py, anycell_r36.py; documented here because the referees asked):
  * Largest cell (adopted).  Execution blocks are resampled with replacement; inside each realisation every window's
    control trigger rate is redrawn as a binomial on its own 512 positions and its attributed share is drawn from its
    posterior (code/chance_expectation.py).  A block carries all its windows, so windows of one block stay together.
  * Every cell / weaker cells.  The extra cells are the expected number of star exceedances at the trigger E_trig
    (sum over all 405 windows of n_ctrl_trig / n_ctrl, a FIXED point value) times the control positions' weaker cells per
    control exceedance, 8 / 286, the ratio redrawn as a BINOMIAL on the 286 exceedances in every realisation.  The rate
    is therefore not fixed, but its draw ignores which block the 8 cells sit in, and E_trig is not resampled.  The 6
    windows without kept control spectra (no profiles; 399 of 405 have them) contribute their trigger rate to E_trig and
    take the pooled rate; they contribute nothing to the rate itself.
WHAT IS NEW HERE (A3(3)):
  * In every block resampling the SAME picked blocks give (i) the largest-cell expectation (the production per-block
    realisations, rebuilt bit for bit by cell_rules.production_bv), (ii) E_trig, rescaled to the 405 windows as the
    production expectation is, and (iii) the control cell rate = sum of the picked blocks' control weaker cells / sum of
    their control exceedances.  Cells, exceedances and windows of one block therefore move together.  A count is drawn
    from each resampled expectation (Poisson), so the tail is also reported as exceedances among simulations.
  * The conditional binomial (Claude's check): given 6 + 8 cells, the star's share under the null is
    E_trig / (E_trig + 286).
  * The two weaker cells whose window primary is an attributed molecular line (beta Pic X32f1, HD 161868 X10ca8) are
    removed with their windows from BOTH sides (A3(4)).
A4(2): the stellar-rate reading applies to each window the star-to-control ratio measured in ITS OWN array's windows
(4 <= T < 5; bkg_r28's near ratios, which za4_r38 Y2 recomputes), instead of the census-wide 1.102 to every window; also 7 m only scaled.
A5: the largest-cell and every-cell comparison for the windows of single-field blocks and of recombined mosaics apart
(the field type of bkg_r28's configuration split, read from the fieldsel record).

ASSERTIONS (each driven by --drive N, which writes nothing):
  Z1 the production rows rebuilt from the chain's own records equal anycell_r36's (P, expectation) bit for bit and the
     macro layer's \AcStarSecN, \AcCtrlSecN, \AcCtrlExc, \AcSecExp, \AcProbSec, \AcProbCell (drive 1: one control cell lost)
  Z2 the per-block tallies close on the census totals (exceedances, cells, star cells, E_trig) (drive 2: one block's
     exceedances doubled)
  Z3 the per-window realisations sum to the production per-block realisations bit for bit (drive 3: one window dropped)
  Z4 the two excluded windows are the line-primary windows of the six-cell record, and nothing else changes (drive 4)
  Z5 each array's scaled expectation is its largest-cell expectation times its own ratio, and the two add up (drive 5)
  Z6 the field split closes on the census (drive 6)
    python3 za3_r38.py [--drive N]
"""
import collections
import csv
import json
import math
import os
import re
import sys

import numpy as np
from scipy.special import gammainc
from scipy.stats import binom

HERE = os.path.dirname(os.path.abspath(__file__))
CHAIN = os.environ.get('ZA_CHAIN', HERE)
OUTD = os.environ.get('ZA_OUT', CHAIN)
ROUND = 3810
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else None
J = lambda p: json.load(open(os.path.join(CHAIN, p)))  # noqa: E731
sys.path.insert(0, os.path.join(CHAIN, 'zdeposit_code'))
import chance_expectation as CE  # noqa: E402
import cell_rules as CR  # noqa: E402

FAIL, M, REC = [], {}, {}
SEED = 3810
NSIM = 1000000          # block resamplings (and one Poisson count drawn from each)
CHUNK = 50000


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


def pfmt(p, se):
    return CR.pfmt(p, se)


# ------------------------------------------------------------------ the production readings, from the chain records
def reading(rs_file):
    RS = J(rs_file)
    _s = lambda v: '' if v is None else v  # noqa: E731
    tab = {
        'chance_resampling_windows.csv': [dict(field_reading='whole_beam', block_order=w['block_order'],
                                               window_order=w['window_order'], n_ctrl=w['n_ctrl'],
                                               n_ctrl_trig=w['n_ctrl_trig'], attribution=w['attribution'],
                                               grid_mask_share=w['grid_mask_share'],
                                               n_exc_recorded=_s(w['n_exc_recorded']),
                                               n_exc_in_mask=_s(w['n_exc_in_mask'])) for w in RS['windows']],
        'chance_resampling_blocks.csv': [dict(field_reading='whole_beam', **b) for b in RS['attr_blocks']],
        'chance_resampling_parameters.csv': [dict(field_reading='whole_beam', parameter=k, value=v) for k, v in [
            ('seed', RS['seed']), ('n_realisations', RS['n_realisations']), ('n_batches', RS['n_batches']),
            ('n_boot', RS['n_boot']), ('n_observed', RS['n_observed']),
            ('n_reference_windows', RS['n_reference_windows']),
            ('scale', RS['scale']), ('alpha', RS['alpha']), ('coverage_pct', RS['coverage_pct']),
            ('n_exc_recorded', RS['n_exc_recorded']), ('n_exc_in_mask', RS['n_exc_in_mask']),
            ('n_exc_survive_mask', RS['n_exc_survive_mask']), ('n_exc_telluric_only', RS['n_exc_telluric_only']),
            ('n_holdout_blocks', RS['n_holdout_blocks']), ('transfer_band_lo', RS['transfer_band'][0]),
            ('transfer_band_hi', RS['transfer_band'][1]), ('near_n_star_events', RS['near_n_star_events']),
            ('near_n_windows', RS['near_n_windows']), ('near_n_control_events', RS['near_n_control_events']),
            ('near_n_control_positions', RS['near_n_control_positions']), ('max_ext_chunks', RS['max_ext_chunks']),
            ('a_share_estimator', RS['a_estimator']), ('shrink_prior_strength', RS['shrink_prior_strength'])]]}
    _old = CE.read
    CE.read = lambda path: tab[os.path.basename(path)]
    try:
        rd = CE.Reading('-', 'whole_beam').run()
    finally:
        CE.read = _old
    return RS, rd


def production_bw(rd):
    """cell_rules.production_bv with the per-WINDOW realisations kept (same stream, same draws)."""
    g = np.random.default_rng(rd.seed)
    nak = len(rd.AA)
    pk = g.integers(0, nak, size=(rd.NREAL, nak))
    a_draw = rd.AA[pk].sum(axis=1) / rd.AB[pk].sum(axis=1)
    sh = rd._shares(rd.seed, a_draw)
    g.binomial(rd.N_EXC, rd.A_MEAS, rd.NREAL)
    tl = (1.0 - g.binomial(rd.SURV, 1.0 - rd.TL_FAC, rd.NREAL) / float(rd.SURV) if rd.SURV else np.ones(rd.NREAL))
    bw = []
    for j, b in enumerate(rd.blocks):
        row = []
        for k, w in enumerate(b):
            n, p = w['n'], w['nt'] / float(w['n'])
            att_p = a_draw if w['measured'] else np.full(rd.NREAL, w['grid'])
            att = sh[j][k] if (sh is not None and w['measured']) else att_p
            row.append((g.binomial(n, p, rd.NREAL) / float(n) * (1.0 - att) * tl).astype(np.float64))
        bw.append(row)
    return bw


def win_points(rd):
    """per window (block j, window k): trigger rate and chance rate (Reading.point, window by window)."""
    out = []
    for j, b in enumerate(rd.blocks):
        for k, w in enumerate(b):
            p = w['nt'] / float(w['n'])
            att = (w['a'] if rd.EST == 'shrink' else rd.A_MEAS) if w['measured'] else w['grid']
            out.append((j, k, p * rd.SCALE, p * (1.0 - att) * rd.TL_FAC * rd.SCALE))
    return out


# ------------------------------------------------------------------ the block bootstrap with the rate inside it
def boot(rd, bw, wins, rows_by_win, star_obs_largest, mask, excl=frozenset(), blocks=None, nsim=NSIM, seed=SEED,
         factor_by_block=None):
    """Block resampling with the control weaker-cell rate re-estimated inside each resample.
    wins: list of (j, k, et, ec) for the windows of the reading; rows_by_win: (j,k) -> per-window cell row or None.
    excl: set of (j,k) removed from both sides.  blocks: subset of block indices (array / field split)."""
    NB = rd.NB
    S = np.arange(NB) if blocks is None else np.asarray(blocks)
    fac = np.ones(NB) if factor_by_block is None else np.asarray(factor_by_block, float)
    nreal = rd.NREAL
    bv = np.zeros((NB, nreal))
    nw = np.zeros(NB)
    et = np.zeros(NB)
    ec = np.zeros(NB)
    exc = np.zeros(NB)
    sec = np.zeros(NB)
    ssec = 0
    slarg = 0
    sset = set(S.tolist())
    for (j, k, e_t, e_c) in wins:
        if (j, k) in excl:
            continue
        bv[j] += bw[j][k] * fac[j]
        nw[j] += 1
        et[j] += e_t * fac[j]
        ec[j] += e_c * fac[j]
        r = rows_by_win.get((j, k))
        if r is not None:
            exc[j] += int(r['ctrl_exceedances'])
            sec[j] += int(r['ctrl_weaker_cells_' + mask])
            if j in sset:
                ssec += int(r['star_weaker_cells_' + mask])
                slarg += int(r['star_largest_counted_' + mask])
    S = np.array([j for j in S if nw[j] > 0])
    n_ref = int(nw[S].sum())
    e_trig, e_cen = float(et[S].sum()), float(ec[S].sum())
    x_pt = float(sec[S].sum() / exc[S].sum())
    g = np.random.default_rng(seed)
    rpb = nreal // rd.NBATCH
    lam_s, lam_c, cnt_s, cnt_c, bt, lam_f = [], [], [], [], [], []
    done = 0
    while done < nsim:
        n = min(CHUNK, nsim - done)
        pick = S[g.integers(0, len(S), size=(n, len(S)))]
        bidx = (np.arange(done, done + n) % rd.NBATCH)
        real = bidx[:, None] * rpb + g.integers(0, rpb, size=(n, len(S)))
        den = nw[pick].sum(axis=1)
        lamL = bv[pick, real].sum(axis=1) / den * n_ref
        etb = et[pick].sum(axis=1) / den * n_ref
        eb = exc[pick].sum(axis=1)
        xb = np.where(eb > 0, sec[pick].sum(axis=1) / np.maximum(eb, 1), 0.0)
        ls = etb * xb
        lam_s.append(ls)
        lam_f.append(e_trig * xb)
        lam_c.append(lamL + ls)
        cnt_s.append(g.poisson(ls))
        cnt_c.append(g.poisson(lamL + ls))
        bt.append(bidx)
        done += n
    lam_s, lam_c = np.concatenate(lam_s), np.concatenate(lam_c)
    cnt_s, cnt_c, bt = np.concatenate(cnt_s), np.concatenate(cnt_c), np.concatenate(bt)

    def tail(obs, lam, cnt):
        pt = gammainc(obs, lam) if obs > 0 else np.ones(lam.size)
        bm = np.array([pt[bt == q].mean() for q in range(rd.NBATCH)])
        return dict(obs=int(obs), p=float(pt.mean()), se=float(bm.std(ddof=1) / math.sqrt(rd.NBATCH)),
                    n_sim=int(lam.size), n_tail=int((cnt >= obs).sum()),
                    exp_mean=float(lam.mean()), exp_lo90=float(np.percentile(lam, 5)),
                    exp_hi90=float(np.percentile(lam, 95)), exp_lo95=float(np.percentile(lam, 2.5)),
                    exp_hi95=float(np.percentile(lam, 97.5)))
    res = dict(n_windows=n_ref, n_blocks=int(len(S)), e_trig=e_trig, e_cen=e_cen, ctrl_exc=int(exc[S].sum()),
               ctrl_sec=int(sec[S].sum()), rate=x_pt, star_sec=int(ssec), star_largest=int(slarg),
               frac_rate_zero=float(np.mean(lam_s == 0)))
    res['sec'] = tail(ssec, lam_s, cnt_s)
    res['sec']['exp'] = e_trig * x_pt
    res['cell'] = tail(slarg + ssec, lam_c, cnt_c)
    _lamL = lam_c - lam_s
    _pl = gammainc(slarg, _lamL) if slarg > 0 else np.ones(_lamL.size)
    res['largest_p'] = float(_pl.mean())
    res['cell']['exp'] = e_cen + e_trig * x_pt
    # the same, E_trig held at its point value (only the rate resampled by block)
    lf = np.concatenate(lam_f)
    pf = gammainc(ssec, lf) if ssec > 0 else np.ones(lf.size)
    res['sec_fixed_etrig'] = dict(p=float(pf.mean()), exp_lo90=float(np.percentile(lf, 5)),
                                  exp_hi90=float(np.percentile(lf, 95)))
    return res


def cond_binom(k_star, k_ctrl, e_trig, n_exc):
    p = e_trig / (e_trig + n_exc)
    n = k_star + k_ctrl
    return dict(n=n, k=k_star, share=p, p=float(binom.sf(k_star - 1, n, p)))


# ====================================================================== main
print('Z  the weaker-cell calibration with the control rate re-estimated inside every block resampling')
RS, RD = reading('chance_resample_r30.json')
RSN, RDN = reading('chance_resample_r30_masknoso.json')
AC = J('anycell_r36.json')['anycell']
F2 = J('f2a_r37.json')
RL = [dict(r) for r in F2['per_window']]
if DRIVE == 1:
    _r = next(r for r in RL if int(r['ctrl_weaker_cells_with_SO']) > 0)
    _r['ctrl_weaker_cells_with_SO'] = int(_r['ctrl_weaker_cells_with_SO']) - 1
C0 = CR.counts(RL, 'with_SO')
R0 = CR.rules(RD, C0)
ck('Z1 production rows rebuilt from the chain records = anycell_r36 and the macro layer',
   R0['sec']['p'] == AC['p_sec'] and R0['cell']['p'] == AC['res']['cell']['p']
   and abs(R0['cell']['exp'] - AC['res']['cell']['exp']) < 1e-12
   and C0['star_sec'] == int(tv('AcStarSecN')) and C0['ctrl_sec'] == int(tv('AcCtrlSecN'))
   and C0['ctrl_exc'] == int(tv('AcCtrlExc')) and '%.1f' % R0['sec']['exp'] == tv('AcSecExp')
   and pfmt(R0['sec']['p'], R0['sec']['se']) == tv('AcProbSec') and '%.3f' % R0['cell']['p'] == tv('AcProbCell'),
   'sec %d/%.3f P %.5f; cell %d/%.2f P %.5f; ctrl %d cells / %d exc'
   % (R0['sec']['obs'], R0['sec']['exp'], R0['sec']['p'], R0['cell']['obs'], R0['cell']['exp'], R0['cell']['p'],
      C0['ctrl_sec'], C0['ctrl_exc']))

# windows of the resampling, keyed (block, window) -- RS['windows'] carries block_order/window_order
WIN = {}
for w in RS['windows']:
    WIN[(w['block_order'], w['window_order'])] = w
_rsidx = {(w['eb'], w['flo_GHz'], w['fhi_GHz'], w['star_name']): (w['block_order'], w['window_order'])
          for w in RS['windows']}
assert len(_rsidx) == len(RS['windows'])
ROWS = {}
for r in RL:
    jk = _rsidx[(r['eb'], r['rs_flo_GHz'], r['rs_fhi_GHz'], r['rs_star_name'])]
    ROWS[jk] = r
NOCTL = sorted(jk for jk in WIN if jk not in ROWS)
BW = production_bw(RD)
_bv = np.array([np.sum(row, axis=0) for row in BW])
if DRIVE == 3:
    _bv[0] = _bv[0] - BW[0][0]
BV_PROD, BOOT_PROD = CR.production_bv(RD)
ck('Z3 the per-window realisations sum to the production per-block realisations bit for bit',
   np.allclose(_bv, BV_PROD, rtol=0, atol=1e-12) and np.array_equal(BOOT_PROD, RD.boot),
   'max |diff| %.2g' % float(np.max(np.abs(_bv - BV_PROD))))
WP = win_points(RD)
E_TRIG, E_CEN = RD.point()
_et = sum(x[2] for x in WP)
_exc = {}
if DRIVE == 2:
    _jj = next(jk for jk, r in ROWS.items() if int(r['ctrl_exceedances']) > 0)
    ROWS[_jj] = dict(ROWS[_jj], ctrl_exceedances=2 * int(ROWS[_jj]['ctrl_exceedances']))
ck('Z2 per-block tallies close on the census: control exceedances, control and star cells, E_trig, windows',
   sum(int(r['ctrl_exceedances']) for r in ROWS.values()) == C0['ctrl_exc']
   and sum(int(r['ctrl_weaker_cells_with_SO']) for r in ROWS.values()) == C0['ctrl_sec']
   and sum(int(r['star_weaker_cells_with_SO']) for r in ROWS.values()) == C0['star_sec']
   and abs(_et - E_TRIG) < 1e-9 and abs(_et - AC['e_trig']) < 1e-9 and len(ROWS) + len(NOCTL) == RD.N_REF,
   '%d windows with kept spectra + %d without; E_trig %.3f' % (len(ROWS), len(NOCTL), _et))
REC['windows_without_control_spectra'] = [dict(eb=WIN[jk]['eb'], star=WIN[jk]['star_name'], flo=WIN[jk]['flo_GHz'],
                                               p_trig=WIN[jk]['n_ctrl_trig'] / float(WIN[jk]['n_ctrl']))
                                          for jk in NOCTL]
_noctl_et = sum(x[2] for x in WP if (x[0], x[1]) in set(NOCTL))
m('ZaNoCtlNWin', '%d' % len(NOCTL), 'windows without kept control spectra (enter E_trig with the pooled cell rate)')
m('ZaNoCtlEtrigPct', '%.0f' % (100 * _noctl_et / E_TRIG), 'their share of E_trig, per cent')
m('ZaEtrig', '%.1f' % E_TRIG, 'expected star exceedances at the trigger from the control rates (sum over 405 windows)')
m('ZaCtlSecNBlk', '%d' % len({jk[0] for jk, r in ROWS.items() if int(r['ctrl_weaker_cells_with_SO'])}),
  'distinct blocks holding the control weaker cells')
m('ZaStarSecNBlk', '%d' % len({jk[0] for jk, r in ROWS.items() if int(r['star_weaker_cells_with_SO'])}),
  'distinct blocks holding the star weaker cells')

# ---- the new calibration, adopted mask
B = boot(RD, BW, WP, ROWS, None, 'with_SO')
REC['block_rate_with_SO'] = B
# E_trig held fixed, rate block-resampled (sensitivity): same picks, separate pass
print('  block resampling, adopted mask: weaker %d vs %.2f (90%% %.2f-%.2f) P %.5f (%d of %d simulated counts >= %d); '
      'every cell %d vs %.2f P %.5f'
      % (B['sec']['obs'], B['sec']['exp'], B['sec']['exp_lo90'], B['sec']['exp_hi90'], B['sec']['p'], B['sec']['n_tail'],
         B['sec']['n_sim'], B['sec']['obs'], B['cell']['obs'], B['cell']['exp'], B['cell']['p']))
# the same without SO (for the family-of-eight grid)
ROWSN = {}
_rsidxN = {(w['eb'], w['flo_GHz'], w['fhi_GHz'], w['star_name']): (w['block_order'], w['window_order'])
           for w in RSN['windows']}
for r in RL:
    ROWSN[_rsidxN[(r['eb'], r['rs_flo_GHz'], r['rs_fhi_GHz'], r['rs_star_name'])]] = r
BWN = production_bw(RDN)
BN = boot(RDN, BWN, win_points(RDN), ROWSN, None, 'without_SO')
REC['block_rate_without_SO'] = BN

# ---- conditional binomial
CB = cond_binom(C0['star_sec'], C0['ctrl_sec'], E_TRIG, C0['ctrl_exc'])
REC['cond_binom'] = CB

# ---- the two line-primary windows removed from both sides
SIX = J('r37inputs/A4/six_cells_A4.json')
_six = SIX['cells'] if isinstance(SIX, dict) and 'cells' in SIX else SIX
_lineprim = [c for c in _six if 'attributed' in str(c.get('primary_status', c.get('status', ''))).lower()
             and 'unattributed' not in str(c.get('primary_status', c.get('status', ''))).lower()]
EXCL = set()
for c in _lineprim:
    f = float(c['f_topo_GHz'])
    hit = [jk for jk, w in WIN.items() if w['eb'] == c['eb']
           and min(float(w['flo_GHz']), float(w['fhi_GHz'])) - 1e-6 <= f <= max(float(w['flo_GHz']), float(w['fhi_GHz'])) + 1e-6]
    assert len(hit) == 1, (c['eb'], f, hit)
    EXCL.add(hit[0])
if DRIVE == 4:
    EXCL.add(next(jk for jk in sorted(WIN) if jk not in EXCL))
_ex_sec = sum(int(ROWS[jk]['star_weaker_cells_with_SO']) for jk in EXCL if jk in ROWS)
_ex_lrg = sum(int(ROWS[jk]['star_largest_counted_with_SO']) for jk in EXCL if jk in ROWS)
ck('Z4 the excluded windows are the six-cell record\'s two line-primary windows, each holding one star cell and no '
   'counted largest cell',
   len(EXCL) == 2 and len(_lineprim) == 2 and _ex_sec == 2 and _ex_lrg == 0
   and {WIN[jk]['eb'][-5:] for jk in EXCL} == {'X32f1', '10ca8'},
   str(sorted((WIN[jk]['star_name'], WIN[jk]['eb']) for jk in EXCL)))
BX = boot(RD, BW, WP, ROWS, None, 'with_SO', excl=EXCL)
REC['block_rate_excl_lineprim'] = BX
CBX = cond_binom(BX['star_sec'], BX['ctrl_sec'], BX['e_trig'], BX['ctrl_exc'])
REC['cond_binom_excl_lineprim'] = CBX
# and the production (binomial) method on the reduced set, for the like-for-like comparison of methods
_c_x = dict(C0)
_c_x['star_sec'] -= _ex_sec
_c_x['ctrl_exc'] -= sum(int(ROWS[jk]['ctrl_exceedances']) for jk in EXCL if jk in ROWS)
_c_x['ctrl_sec'] -= sum(int(ROWS[jk]['ctrl_weaker_cells_with_SO']) for jk in EXCL if jk in ROWS)
_g = np.random.default_rng(SEED + 7)
_xs = _g.binomial(_c_x['ctrl_exc'], _c_x['ctrl_sec'] / float(_c_x['ctrl_exc']), RD.boot.size) / float(_c_x['ctrl_exc'])
_ps = gammainc(_c_x['star_sec'], BX['e_trig'] * _xs)
REC['binomial_method_excl_lineprim'] = dict(obs=_c_x['star_sec'], exp=BX['e_trig'] * _c_x['ctrl_sec'] / _c_x['ctrl_exc'],
                                            p=float(_ps.mean()))

# ---- arrays (block bootstrap with each array's own control rate)
META = J('archive_meta_v381.json')['ebs']
BLK_EB = [None] * RD.NB
for (j, k), w in WIN.items():
    BLK_EB[j] = w['eb']
BLK_ARR = [META[e]['array'] for e in BLK_EB]
ARRB = {}
for i, a in enumerate(('7m', '12m')):
    ARRB[a] = boot(RD, BW, WP, ROWS, None, 'with_SO', blocks=[j for j in range(RD.NB) if BLK_ARR[j] == a],
                   seed=SEED + 1 + i)
REC['block_rate_by_array'] = ARRB

# ---- A4(2): the stellar-rate reading applied per array (bkg_r28's per-array ratios; za4_r38 Y2 asserts them)
BK = J('bkg_r28.json')
NEAR_ARR = {a: float(BK['configurations']['array'][a]['near'][0]) for a in ('7m', '12m')}
NEAR_SRC = 'bkg_r28.json configurations/array near'
NEAR_ALL = float(RD.NEAR)
fac_both = np.array([NEAR_ARR[a] for a in BLK_ARR])
fac_7 = np.array([NEAR_ARR['7m'] if a == '7m' else 1.0 for a in BLK_ARR])
if DRIVE == 5:
    fac_both = fac_both * 1.01
_e7 = ARRB['7m']['e_cen']
_e12 = ARRB['12m']['e_cen']
ck('Z5 the per-array scaled largest-cell expectation = each array\'s own expectation times its own ratio, and the '
   'arrays add up to the census',
   abs(sum(x[3] * fac_both[x[0]] for x in WP) - (_e7 * NEAR_ARR['7m'] + _e12 * NEAR_ARR['12m'])) < 1e-9
   and abs(_e7 + _e12 - E_CEN) < 1e-9,
   '7m %.3f x %.3f + 12m %.3f x %.3f' % (_e7, NEAR_ARR['7m'], _e12, NEAR_ARR['12m']))


def scaled_rows(fac, seed):
    """the production method (binomial cell share, production block bootstrap) with each block's expectation
    multiplied by its own factor; largest cell and every cell."""
    g = np.random.default_rng(seed)
    nb = RD.NB
    # rebuild the production bootstrap with per-block factor: same picks as the production run
    gg = np.random.default_rng(RD.seed)
    # consume the production stream exactly as production_bv does, to get its picks
    nak = len(RD.AA)
    pk = gg.integers(0, nak, size=(RD.NREAL, nak))
    _a = RD.AA[pk].sum(axis=1) / RD.AB[pk].sum(axis=1)
    RD._shares(RD.seed, _a)
    gg.binomial(RD.N_EXC, RD.A_MEAS, RD.NREAL)
    if RD.SURV:
        gg.binomial(RD.SURV, 1.0 - RD.TL_FAC, RD.NREAL)
    for b in RD.blocks:
        for w in b:
            gg.binomial(w['n'], w['nt'] / float(w['n']), RD.NREAL)
    pick = gg.integers(0, nb, size=(RD.NBOOT, nb))
    rpb = RD.NREAL // RD.NBATCH
    real = RD.BATCH[:, None] * rpb + gg.integers(0, rpb, size=(RD.NBOOT, nb))
    base = (BV_PROD[pick, real].sum(axis=1) / RD.NW[pick].sum(axis=1)) * RD.N_REF
    assert np.array_equal(base, RD.boot)
    lamL = ((BV_PROD * fac[:, None])[pick, real].sum(axis=1) / RD.NW[pick].sum(axis=1)) * RD.N_REF
    e_trig_f = sum(x[2] * fac[x[0]] for x in WP)
    e_cen_f = sum(x[3] * fac[x[0]] for x in WP)
    xs = g.binomial(C0['ctrl_exc'], C0['ctrl_sec'] / float(C0['ctrl_exc']), lamL.size) / float(C0['ctrl_exc'])
    out = {}
    for nm, obs, lam, ex in (('largest', C0['star_largest'], lamL, e_cen_f),
                             ('cell', C0['star_largest'] + C0['star_sec'], lamL + e_trig_f * xs,
                              e_cen_f + e_trig_f * C0['ctrl_sec'] / float(C0['ctrl_exc']))):
        pt = gammainc(obs, lam)
        out[nm] = dict(obs=int(obs), exp=float(ex), p=float(pt.mean()), se=CR.batch_se(RD, pt))
    return out


SC_BOTH = scaled_rows(fac_both, SEED + 11)
SC_7 = scaled_rows(fac_7, SEED + 12)
SC_ALL = scaled_rows(np.full(RD.NB, NEAR_ALL), SEED + 13)
REC['stellar_rate'] = dict(near_by_array=NEAR_ARR, near_source=NEAR_SRC, near_all=NEAR_ALL, per_array=SC_BOTH,
                           seven_only=SC_7, census_wide=SC_ALL)
ck('Z5b the census-wide factor on every block reproduces the printed stellar-rate rows (x1.102: 25.5 / 0.07)',
   '%.1f' % SC_ALL['cell']['exp'] == tv('AcExpCellNear') and '%.2f' % SC_ALL['cell']['p'] == tv('AcProbCellNear'),
   'cell %.2f P %.4f; largest %.2f P %.4f' % (SC_ALL['cell']['exp'], SC_ALL['cell']['p'], SC_ALL['largest']['exp'],
                                              SC_ALL['largest']['p']))

# ---- A5: single field vs recombined mosaic (block field type from bkg_r28's split -- fieldsel n_fields > 1)
CAT = list(csv.DictReader(open(os.path.join(CHAIN, 'per_target_results_v3.99.csv'))))
FFX = J('r8inputs/v409/fieldfix_v409.json')


def _wk(eb, a, b):
    return (eb, round(min(float(a), float(b)), 3), round(max(float(a), float(b)), 3))


MOSAIC_EFF = 0.99      # retained effective time / retained time below this: the kept pointings are not one position
_ffk = {}
for r in FFX:
    _ffk.setdefault(_wk(r['eb'], r['flo'], r['fhi']), []).append(r)
WIN_FT = {}
for jk, w in WIN.items():
    rs = _ffk.get(_wk(w['eb'], w['flo_GHz'], w['fhi_GHz']), [])
    mos = any(int(r['n_fields']) > 1 and float(r['retained_eff_s']) < MOSAIC_EFF * float(r['retained_s']) for r in rs)
    WIN_FT[jk] = 'mosaic' if mos else 'single field'
FIELD = {}
for (j, k), t in WIN_FT.items():
    FIELD.setdefault(BLK_EB[j], set()).add(t)
assert all(len(v) == 1 for v in FIELD.values()), 'a block holds both a mosaic and a single-field window'
FIELD = {e: next(iter(v)) for e, v in FIELD.items()}
FSPLIT = {}
if FIELD is not None:
    BLK_FT = [FIELD.get(e) for e in BLK_EB]
    if DRIVE == 6:
        BLK_FT[0] = None
    for i, t in enumerate(('single field', 'mosaic')):
        FSPLIT[t] = boot(RD, BW, WP, ROWS, None, 'with_SO', blocks=[j for j in range(RD.NB) if BLK_FT[j] == t],
                         seed=SEED + 21 + i)
    ck('Z6 the field split closes on the census (windows, observed largest cells)',
       sum(v['n_windows'] for v in FSPLIT.values()) == RD.N_REF
       and sum(v['star_largest'] for v in FSPLIT.values()) == C0['star_largest'],
       '; '.join('%s %d win %d obs %.2f exp' % (t, v['n_windows'], v['star_largest'], v['e_cen'])
                 for t, v in FSPLIT.items()))
    REC['field_split'] = FSPLIT

# ====================================================================== macros
f1 = lambda x: '%.1f' % x  # noqa: E731
# (twin of an existing chain macro, not re-emitted) m('ZaSecObs', '%d' % B['sec']['obs'], 'weaker cells at the stars (adopted mask)')
# (twin of an existing chain macro, not re-emitted) m('ZaSecExp', f1(B['sec']['exp']), 'weaker cells predicted (E_trig x control rate 8/286)')
m('ZaSecExpLo', '%.1f' % B['sec']['exp_lo90'], 'weaker-cell expectation, block-resampled 90 per cent interval, low')
m('ZaSecExpHi', '%.1f' % B['sec']['exp_hi90'], 'weaker-cell expectation, block-resampled 90 per cent interval, high')
m('ZaSecP', pfmt(B['sec']['p'], B['sec']['se']), 'P(>= 6 weaker cells), rate re-estimated in each block resampling')
m('ZaSecNSim', format(B['sec']['n_sim'], ',').replace(',', '\\,'), 'block resamplings (one simulated count each)')
m('ZaSecNTail', '%d' % B['sec']['n_tail'], 'simulated counts >= observed weaker cells')
# (twin of an existing chain macro, not re-emitted) m('ZaCellObs', '%d' % B['cell']['obs'], 'every unattributed cell at the stars')
# (twin of an existing chain macro, not re-emitted) m('ZaCellExp', f1(B['cell']['exp']), 'every cell predicted')
m('ZaCellP', pfmt(B['cell']['p'], B['cell']['se']), 'every cell P, rate re-estimated in each block resampling')
m('ZaCellNTail', '%d' % B['cell']['n_tail'], 'simulated every-cell counts >= observed')
# (twin of an existing chain macro, not re-emitted) m('ZaCellNoSOObs', '%d' % BN['cell']['obs'], 'every cell, without SO: found')
# (twin of an existing chain macro, not re-emitted) m('ZaCellNoSOExp', f1(BN['cell']['exp']), 'every cell, without SO: predicted')
m('ZaCellNoSOP', pfmt(BN['cell']['p'], BN['cell']['se']), 'every cell, without SO: P (block-resampled rate)')
m('ZaSecNoSOP', pfmt(BN['sec']['p'], BN['sec']['se']), 'weaker cells, without SO: P (block-resampled rate)')
m('ZaCbN', '%d' % CB['n'], 'conditional binomial: star + control weaker cells')
m('ZaCbShare', '%.3f' % CB['share'], 'expected star share E_trig / (E_trig + control exceedances)')
m('ZaCbP', '%.4f' % CB['p'] if CB['p'] < 0.01 else '%.3f' % CB['p'], 'conditional binomial P(>= 6 of 14)')
m('ZaXlSecObs', '%d' % BX['sec']['obs'], 'weaker cells without the two line-primary windows')
m('ZaXlSecExp', f1(BX['sec']['exp']), 'their expectation')
m('ZaXlSecP', pfmt(BX['sec']['p'], BX['sec']['se']), 'their P (block-resampled rate)')
m('ZaXlCellObs', '%d' % BX['cell']['obs'], 'every cell without the two line-primary windows')
m('ZaXlCellExp', f1(BX['cell']['exp']), 'its expectation')
m('ZaXlCellP', pfmt(BX['cell']['p'], BX['cell']['se']), 'its P')
m('ZaXlCbP', '%.3f' % CBX['p'], 'conditional binomial without the two line-primary windows')
for a, tag in (('7m', 'Sev'), ('12m', 'Twl')):
    s_ = ARRB[a]
# (twin of an existing chain macro, not re-emitted)     m('Za%sSecObs' % tag, '%d' % s_['sec']['obs'], '%s windows: weaker cells found' % a)
# (twin of an existing chain macro, not re-emitted)     m('Za%sSecExp' % tag, f1(s_['sec']['exp']), '%s windows: weaker cells predicted (own control rate)' % a)
    m('Za%sSecP' % tag, pfmt(s_['sec']['p'], s_['sec']['se']), '%s windows: weaker-cell P (block-resampled)' % a)
# (twin of an existing chain macro, not re-emitted)     m('Za%sCellObs' % tag, '%d' % s_['cell']['obs'], '%s windows: every cell found' % a)
# (twin of an existing chain macro, not re-emitted)     m('Za%sCellExp' % tag, f1(s_['cell']['exp']), '%s windows: every cell predicted' % a)
    m('Za%sCellP' % tag, pfmt(s_['cell']['p'], s_['cell']['se']), '%s windows: every-cell P (block-resampled)' % a)
    m('Za%sCtlSec' % tag, '%d' % s_['ctrl_sec'], '%s windows: control weaker cells' % a)
    m('Za%sCtlExc' % tag, '%d' % s_['ctrl_exc'], '%s windows: control exceedances' % a)
# (twin of an existing chain macro, not re-emitted) m('ZaNearSev', '%.3f' % NEAR_ARR['7m'], 'star-to-control ratio 4 <= T < 5, 7 m windows')
# (twin of an existing chain macro, not re-emitted) m('ZaNearTwl', '%.3f' % NEAR_ARR['12m'], 'star-to-control ratio 4 <= T < 5, 12 m windows')
for nm, sc, tag in (('per array', SC_BOTH, 'Arr'), ('7 m only', SC_7, 'SevOnly')):
    m('ZaSr%sLrgExp' % tag, f1(sc['largest']['exp']), 'largest cell, stellar rate %s: predicted' % nm)
    m('ZaSr%sLrgP' % tag, '%.2f' % sc['largest']['p'], 'largest cell, stellar rate %s: P' % nm)
    m('ZaSr%sCellExp' % tag, f1(sc['cell']['exp']), 'every cell, stellar rate %s: predicted' % nm)
    m('ZaSr%sCellP' % tag, pfmt(sc['cell']['p'], sc['cell']['se']), 'every cell, stellar rate %s: P' % nm)
if FSPLIT:
    for t, tag in (('single field', 'Sgl'), ('mosaic', 'Mos')):
        s_ = FSPLIT[t]
        m('Za%sNWin' % tag, '%d' % s_['n_windows'], '%s windows' % t)
        m('Za%sLrgObs' % tag, '%d' % s_['star_largest'], '%s: largest cell found' % t)
        m('Za%sLrgExp' % tag, f1(s_['e_cen']), '%s: largest cell predicted' % t)
        m('Za%sCellObs' % tag, '%d' % s_['cell']['obs'], '%s: every cell found' % t)
        m('Za%sCellExp' % tag, f1(s_['cell']['exp']), '%s: every cell predicted' % t)
        m('Za%sCellP' % tag, pfmt(s_['cell']['p'], s_['cell']['se']), '%s: every-cell P' % t)
        m('Za%sLrgP' % tag, '%.2f' % s_['largest_p'], '%s: largest-cell P' % t)
        m('Za%sNBlk' % tag, '%d' % s_['n_blocks'], '%s blocks' % t)

# ====================================================================== write
if FAIL:
    print('\nFAILED: %s' % ', '.join(FAIL))
    sys.exit(1)
if DRIVE is not None:
    print('za3_r38: drive %d passed every check -- it did NOT fire' % DRIVE)
    sys.exit(0)
os.makedirs(os.path.join(OUTD, 'numbers'), exist_ok=True)
with open(os.path.join(OUTD, 'numbers/survey_numbers_round3810.tex'), 'w') as fh:
    fh.write('%% GENERATED by za3_r38.py (round %d) -- do not hand-edit.\n' % ROUND)
    for k in sorted(M):
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, M[k][0], M[k][1]))
json.dump(dict(generated_by='za3_r38.py', round=ROUND, seed=SEED, n_sim=NSIM,
               macros={k: dict(value=v, meaning=mm) for k, (v, mm) in M.items()}, **REC),
          open(os.path.join(OUTD, 'za3_r38.json'), 'w'), indent=1, default=float)
T6 = [('Weaker cells only (deposited method: binomial cell share)', 'with SO', R0['sec']['obs'], R0['sec']['exp'],
       R0['sec']['p']),
      ('Weaker cells only, cell rate re-estimated in each block resampling', 'with SO', B['sec']['obs'],
       B['sec']['exp'], B['sec']['p']),
      ('  conditional binomial (6 of 6+8)', 'with SO', CB['k'], CB['share'] * CB['n'], CB['p']),
      ('  without the two line-primary windows', 'with SO', BX['sec']['obs'], BX['sec']['exp'], BX['sec']['p']),
      ('  7 m windows only (block resampled)', 'with SO', ARRB['7m']['sec']['obs'], ARRB['7m']['sec']['exp'],
       ARRB['7m']['sec']['p']),
      ('  12 m windows only (block resampled)', 'with SO', ARRB['12m']['sec']['obs'], ARRB['12m']['sec']['exp'],
       ARRB['12m']['sec']['p']),
      ('Every cell, cell rate re-estimated in each block resampling', 'with SO', B['cell']['obs'], B['cell']['exp'],
       B['cell']['p']),
      ('  without the two line-primary windows', 'with SO', BX['cell']['obs'], BX['cell']['exp'], BX['cell']['p']),
      ('Every cell, cell rate re-estimated in each block resampling', 'without SO', BN['cell']['obs'],
       BN['cell']['exp'], BN['cell']['p']),
      ('Largest cell, stellar rate per array (7 m x%.3f, 12 m x%.3f)' % (NEAR_ARR['7m'], NEAR_ARR['12m']), 'with SO',
       SC_BOTH['largest']['obs'], SC_BOTH['largest']['exp'], SC_BOTH['largest']['p']),
      ('Every cell, stellar rate per array', 'with SO', SC_BOTH['cell']['obs'], SC_BOTH['cell']['exp'],
       SC_BOTH['cell']['p']),
      ('Largest cell, stellar rate on 7 m windows only', 'with SO', SC_7['largest']['obs'], SC_7['largest']['exp'],
       SC_7['largest']['p']),
      ('Every cell, stellar rate on 7 m windows only', 'with SO', SC_7['cell']['obs'], SC_7['cell']['exp'],
       SC_7['cell']['p'])]
for t in FSPLIT:
    T6 += [('Largest cell, %s windows only' % t, 'with SO', FSPLIT[t]['star_largest'], FSPLIT[t]['e_cen'],
            FSPLIT[t]['largest_p']),
           ('Every cell, %s windows only' % t, 'with SO', FSPLIT[t]['cell']['obs'], FSPLIT[t]['cell']['exp'],
            FSPLIT[t]['cell']['p'])]
with open(os.path.join(OUTD, 'za3_r38_table6.csv'), 'w', newline='') as fh:
    wr = csv.writer(fh)
    wr.writerow(['reading', 'mask', 'n_obs', 'n_expected', 'p_at_least'])
    for r in T6:
        wr.writerow([r[0], r[1], r[2], '%.3f' % r[3], '%.5f' % r[4]])
print('za3_r38: %d macros -> numbers/survey_numbers_round3810.tex' % len(M))
