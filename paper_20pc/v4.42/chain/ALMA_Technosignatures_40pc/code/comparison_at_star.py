#!/usr/bin/env python3
"""Rebuild every comparison with chance that the article prints, on the windows whose spectrum was read at the star.

    python3 comparison_at_star.py [--data DIR] [--json OUT] [--n-sim N]

A window enters, at the star and at its control positions alike, when its spectrum was read at the star as stored
(response at least 0.9) or re-read there (catalogues/window_sign_response.csv).  On those windows this program
rebuilds, from the statistics/at_star_* tables alone:

  * the largest-cell reading (adopted) and its three field and mask variants: chance_expectation.py's own resampling,
    unchanged, on statistics/at_star_resampling_{windows,blocks,parameters}.csv (field readings whole_beam,
    whole_beam_without_SO, narrow_field, narrow_field_without_SO);
  * the any-cell and every-cell readings under both masks: cell_rules.py's rules on statistics/at_star_cell_rule_windows.csv;
  * the eight readings together: their smallest P, the number of distinct readings, and the Bonferroni bound;
  * the 7 m and 12 m windows alone: cell_rules.py's array split (statistics/at_star_block_arrays.csv);
  * the star-to-control ratio of near-trigger events (4 <= T < 5, outside the line mask) over all windows and per
    array, with a 95 per cent interval from resampling execution blocks (statistics/at_star_stellar_rate_windows.csv);
    and the readings at the stellar rate: each block's expectation times its array's ratio, and the same with the
    7 m factor measured at positions near the phase centre (parameter factor_7m_phase_centre);
  * the weaker cells at the stars (cells above the trigger other than a window's largest) against realised null counts
    (statistics/at_star_weaker_star_windows.csv, at_star_weaker_control_windows.csv), all windows, without the two
    line-primary windows that hold weaker cells, and per array; and the weaker cells at the stellar rate, and with
    the 7 m factor measured near the phase centre;
  * the windows whose crossing at the star is unattributed that hold a second unattributed group, against the control
    exceedances that do (statistics/at_star_second_group.csv; one-sided Fisher exact test);
  * the readings with the line windows conditioned (field reading whole_beam_lines_conditioned: a line window can hold
    an unattributed largest cell only where a noise maximum beats the line);
  * observed against expected at several trigger levels T (statistics/at_star_level_trigger_counts.csv,
    at_star_level_windows.csv, at_star_level_shares.csv, at_star_level_telluric.csv): the adopted, every-cell and
    weaker-cell readings with every term evaluated at T in place of the trigger -- the control counts, the recorded
    control exceedances and those inside the line mask (so the attributed share and its prior strength), and the
    telluric-only count -- all windows and each array.  At a level where every recorded control exceedance lies inside
    the mask the share is bounded, not measured (unattributed share below 1 - 0.05**(1/N), one-sided 95 per cent):
    the expectations are then upper bounds and nothing may be found at the star;
  * the widened repeat test: the windows of other sessions covering the frequency of a discovery, the number that reach
    the trigger, against the sum of their control trigger rates (statistics/at_star_repeat_windows.csv), and the
    same for the windows of the one star the article quotes (parameter repeat_star_quoted).

Seeds and simulation sizes are in statistics/at_star_parameters.csv; with them every value is the draw of the
computation reported.  --n-sim reduces the weaker-cell simulations (default: the deposited 1 000 000);
--seed-offset K adds K to every seed (the resampling's, the cell rules' and the simulations'), so that the size of the
Monte Carlo error can be seen.
Needs Python 3, numpy and scipy; imports chance_expectation.py and cell_rules.py from this directory.
"""
import argparse
import collections
import json
import math
import os
import sys

import numpy as np
from scipy.special import gammainc

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import chance_expectation as CE  # noqa: E402
import cell_rules as CR  # noqa: E402

AP = argparse.ArgumentParser(description=__doc__.split('\n')[0])
AP.add_argument('--data', default=os.path.join(HERE, '..'))
AP.add_argument('--json', default=None)
AP.add_argument('--n-sim', type=int, default=None)
AP.add_argument('--seed-offset', type=int, default=0, help='add K to every seed, to see the size of the Monte Carlo error')
MAP = {'chance_resampling_windows.csv': 'at_star_resampling_windows.csv',
       'chance_resampling_blocks.csv': 'at_star_resampling_blocks.csv',
       'chance_resampling_parameters.csv': 'at_star_resampling_parameters.csv'}
FAMILY = (('largest cell | whole beam | with SO', 'whole_beam', None),
          ('largest cell | whole beam | without SO', 'whole_beam_without_SO', None),
          ('largest cell | nearest field | with SO', 'narrow_field', None),
          ('largest cell | nearest field | without SO', 'narrow_field_without_SO', None),
          ('any cell | whole beam | with SO', 'whole_beam', 'win'),
          ('any cell | whole beam | without SO', 'whole_beam_without_SO', 'win'),
          ('every cell | whole beam | with SO', 'whole_beam', 'cell'),
          ('every cell | whole beam | without SO', 'whole_beam_without_SO', 'cell'))


SEED_OFFSET = [0]


def _offset_seed(rows):
    if not SEED_OFFSET[0]:
        return rows
    out = []
    for r in rows:
        if r.get('parameter') == 'seed':
            r = dict(r, value=str(int(r['value']) + SEED_OFFSET[0]))
        out.append(r)
    return out


def pfm(p):
    return ('%.2g' % p) if p < 0.1 else ('%.2f' % p)


def pf_sim(p):
    if p < 0.001:
        return '%.1g' % p
    return pfm(p)


def table(st, name):
    return CE.read(os.path.join(st, name))


# ------------------------------------------------------------------ the near-trigger ratio
def near(rows, seed, nboot):
    s = sum(int(r['star_events']) for r in rows)
    c = sum(int(r['ctrl_events']) for r in rows)
    nc = sum(int(r['n_ctrl']) for r in rows)
    by = collections.OrderedDict()
    for r in rows:
        by.setdefault(r['eb'], []).append(r)
    a = np.array([[sum(int(r['star_events']) for r in v), sum(int(r['ctrl_events']) for r in v), len(v),
                   sum(int(r['n_ctrl']) for r in v)] for v in by.values()], float)
    g = np.random.default_rng(seed)
    pk = g.integers(0, len(a), size=(nboot, len(a)))
    with np.errstate(divide='ignore', invalid='ignore'):
        bt = (a[:, 0][pk].sum(1) / a[:, 2][pk].sum(1)) / (a[:, 1][pk].sum(1) / a[:, 3][pk].sum(1))
    bt = bt[np.isfinite(bt)]
    return dict(ratio=(s / float(len(rows))) / (c / float(nc)), lo95=float(np.percentile(bt, 2.5)),
                hi95=float(np.percentile(bt, 97.5)), n_win=len(rows))


# ------------------------------------------------------------------ readings at the stellar rate
def scaled(rd, bv, c, fac, seed):
    """Each block's expectation times its array's ratio, on the reading's own block resampling."""
    g = np.random.default_rng(seed)
    gg = np.random.default_rng(rd.seed)
    nak = len(rd.AA)
    pk = gg.integers(0, nak, size=(rd.NREAL, nak))
    _a = rd.AA[pk].sum(axis=1) / rd.AB[pk].sum(axis=1)
    rd._shares(rd.seed, _a)
    gg.binomial(rd.N_EXC, rd.A_MEAS, rd.NREAL)
    if rd.SURV:
        gg.binomial(rd.SURV, 1.0 - rd.TL_FAC, rd.NREAL)
    for b in rd.blocks:
        for w in b:
            gg.binomial(w['n'], w['nt'] / float(w['n']), rd.NREAL)
    pick = gg.integers(0, rd.NB, size=(rd.NBOOT, rd.NB))
    rpb = rd.NREAL // rd.NBATCH
    real = rd.BATCH[:, None] * rpb + gg.integers(0, rpb, size=(rd.NBOOT, rd.NB))
    base = (bv[pick, real].sum(axis=1) / rd.NW[pick].sum(axis=1)) * rd.N_REF
    assert np.array_equal(base, rd.boot), 'the block resampling is not the reading\'s own'
    lamL = ((bv * fac[:, None])[pick, real].sum(axis=1) / rd.NW[pick].sum(axis=1)) * rd.N_REF
    et, ec = CR.block_points(rd)
    xs = g.binomial(c['ctrl_exc'], c['ctrl_sec'] / float(c['ctrl_exc']), lamL.size) / float(c['ctrl_exc'])
    e_trig_f, e_cen_f = float((et * fac).sum()), float((ec * fac).sum())
    out = {}
    for nm, obs, lam, ex in (('largest', c['star_largest'], lamL, e_cen_f),
                             ('cell', c['star_largest'] + c['star_sec'], lamL + e_trig_f * xs,
                              e_cen_f + e_trig_f * c['ctrl_sec'] / float(c['ctrl_exc']))):
        out[nm] = dict(obs=int(obs), exp=float(ex), p=float(gammainc(obs, lam).mean()))
    return out


# ------------------------------------------------------------------ the weaker cells
class Weaker(object):
    """Realised null counts of weaker cells in the star windows that hold a crossing.  For each simulation the
    blocks are resampled; each star window takes one production realisation of its trigger rate and unattributed
    share (the draws of chance_expectation.py's resampling, window by window), and a control exceedance drawn from the
    resampled blocks supplies its number of weaker cells."""

    def __init__(self, rd, star, ctl, blk_arr, chunk, f_adj):
        self.rd, self.chunk, self.f_adj = rd, chunk, f_adj
        RD = rd
        g0 = np.random.default_rng(RD.seed)
        nak = len(RD.AA)
        pk = g0.integers(0, nak, size=(RD.NREAL, nak))
        a_draw = RD.AA[pk].sum(axis=1) / RD.AB[pk].sum(axis=1)
        sh = RD._shares(RD.seed, a_draw)
        g0.binomial(RD.N_EXC, RD.A_MEAS, RD.NREAL)
        tl = (1.0 - g0.binomial(RD.SURV, 1.0 - RD.TL_FAC, RD.NREAL) / float(RD.SURV) if RD.SURV else np.ones(RD.NREAL))
        self.PW, self.UW = {}, {}
        for j, b in enumerate(RD.blocks):
            for k, w in enumerate(b):
                n, p = w['n'], w['nt'] / float(w['n'])
                att_p = a_draw if w['measured'] else np.full(RD.NREAL, w['grid'])
                att = sh[j][k] if (sh is not None and w['measured']) else att_p
                self.PW[(j, k)] = (g0.binomial(n, p, RD.NREAL) / float(n)).astype(np.float32)
                self.UW[(j, k)] = ((1.0 - att) * tl).astype(np.float32)
        bv = np.array([np.sum([self.PW[(j, k)].astype(np.float64) * self.UW[(j, k)] for k in range(len(b))], axis=0)
                       for j, b in enumerate(RD.blocks)])
        bvp, _ = CR.production_bv(RD)
        assert np.allclose(bv, bvp, rtol=1e-6, atol=1e-6), 'per-window realisations do not rebuild the resampling'
        self.PPT = {(j, k): w['nt'] / float(w['n']) for j, b in enumerate(RD.blocks) for k, w in enumerate(b)}
        self.star, self.ctl, self.blk_arr = star, ctl, blk_arr
        NB = RD.NB
        exc_by_blk = [[] for _ in range(NB)]
        for jk, v in ctl.items():
            exc_by_blk[jk[0]].extend(v['exc'])
        self.EXC_N = np.array([len(x) for x in exc_by_blk])
        self.SEC_N = np.array([sum(x) for x in exc_by_blk])
        flat = np.concatenate([np.asarray(x) for x in exc_by_blk if x]).astype(int)
        self.KCNT = np.zeros((NB, int(flat.max()) + 1))
        for j, x in enumerate(exc_by_blk):
            for v in x:
                self.KCNT[j, v] += 1
        self.n_exc, self.n_sec = int(self.EXC_N.sum()), int(self.SEC_N.sum())

    def simulate(self, star, blocks_ctrl, nsim, seed):
        RD = self.rd
        S = np.asarray(blocks_ctrl)
        g = np.random.default_rng(seed)
        rpb = RD.NREAL // RD.NBATCH
        tot, lam_all, bt = [], [], []
        done = 0
        wins = [s['jk'] for s in star]
        kinds = [s['kind'] for s in star]
        blk_of = np.array([jk[0] for jk in wins])
        fadj = np.array([self.f_adj / float(s['n_chan']) for s in star])
        isL = np.array([k == 'L' for k in kinds])
        isX = np.zeros(len(wins), bool)
        Pw = np.stack([self.PW[jk] for jk in wins])
        Uw = np.stack([self.UW[jk] for jk in wins])
        ublk = np.unique(blk_of)
        while done < nsim:
            n = min(self.chunk, nsim - done)
            pick = S[g.integers(0, len(S), size=(n, len(S)))]
            bidx = (np.arange(done, done + n) % RD.NBATCH)
            realb = bidx[:, None] * rpb + g.integers(0, rpb, size=(n, len(ublk)))
            col = np.searchsorted(ublk, blk_of)
            real = realb[:, col]
            p = Pw[np.arange(len(wins))[None, :], real]
            u = Uw[np.arange(len(wins))[None, :], real]
            exc = self.EXC_N[pick].sum(axis=1)
            sec = self.SEC_N[pick].sum(axis=1)
            x = np.where(exc > 0, sec / np.maximum(exc, 1), 0.0)
            xw = np.repeat(x[:, None], len(wins), axis=1)
            pe = p * (1.0 - fadj[None, :])
            lam = np.where(isL[None, :], pe * (u + xw), np.where(isX[None, :], p * xw, xw)).sum(axis=1)
            hasexc = np.where(isL[None, :] | isX[None, :], g.random((n, len(wins))) < pe, True)
            pik = self.KCNT[pick].sum(axis=1)
            cdf = np.cumsum(pik, axis=1) / np.maximum(pik.sum(axis=1, keepdims=True), 1)
            r = g.random((n, len(wins)))
            nsec = (r[:, :, None] >= cdf[:, None, :-1]).sum(axis=2) * (exc[:, None] > 0)
            lead = np.where(isL[None, :], (g.random((n, len(wins))) < u).astype(int), 0)
            cnt = (hasexc * (lead + nsec)).sum(axis=1)
            tot.append(cnt)
            lam_all.append(lam)
            bt.append(bidx)
            done += n
        cnt, lam = np.concatenate(tot), np.concatenate(lam_all)
        obs = sum(s['n_weaker'] for s in star)
        return dict(obs=int(obs), n_sim=int(cnt.size), p=float((cnt >= obs).mean()), exp=float(lam.mean()),
                    exp_lo90=float(np.percentile(lam, 5)), exp_hi90=float(np.percentile(lam, 95)))


def weaker_level(rd, PW, UW, star, kc, blocks, seed, nsim, chunk, f_adj):
    """The weaker cells at one level T: realised null counts over the star windows whose largest cell reaches T."""
    S = np.asarray(blocks)
    sset = set(S.tolist())
    star = [x for x in star if x['jk'][0] in sset]
    obs = sum(x['n_weaker'] for x in star)
    EXC = kc.sum(axis=1)
    SEC = (kc * np.arange(kc.shape[1])[None, :]).sum(axis=1)
    if not star:
        return dict(obs=0, exp=0.0, p=1.0)
    g = np.random.default_rng(seed)
    rpb = rd.NREAL // rd.NBATCH
    wins = [x['jk'] for x in star]
    isL = np.array([x['kind'] == 'L' for x in star])
    fadj = np.array([f_adj / float(x['n_chan']) for x in star])
    Pw = np.stack([PW[jk] for jk in wins])
    Uw = np.stack([UW[jk] for jk in wins])
    blk_of = np.array([jk[0] for jk in wins])
    ublk = np.unique(blk_of)
    col = np.searchsorted(ublk, blk_of)
    lam_all, tail_cnt = [], 0
    done = 0
    while done < nsim:
        n = min(chunk, nsim - done)
        pick = S[g.integers(0, len(S), size=(n, len(S)))]
        bidx = np.arange(done, done + n) % rd.NBATCH
        real = (bidx[:, None] * rpb + g.integers(0, rpb, size=(n, len(ublk))))[:, col]
        p = Pw[np.arange(len(wins))[None, :], real]
        u = Uw[np.arange(len(wins))[None, :], real]
        exc = EXC[pick].sum(axis=1)
        x = np.where(exc > 0, SEC[pick].sum(axis=1) / np.maximum(exc, 1), 0.0)
        pe = p * (1.0 - fadj[None, :])
        lam = np.where(isL[None, :], pe * (u + x[:, None]), x[:, None]).sum(axis=1)
        pik = kc[pick].sum(axis=1)
        cdf = np.cumsum(pik, axis=1) / np.maximum(pik.sum(axis=1, keepdims=True), 1)
        r = g.random((n, len(wins)))
        nsec = (r[:, :, None] >= cdf[:, None, :-1]).sum(axis=2) * (exc[:, None] > 0)
        has = np.where(isL[None, :], g.random((n, len(wins))) < pe, True)
        lead = np.where(isL[None, :], (g.random((n, len(wins))) < u).astype(int), 0)
        tail_cnt += int(((has * (lead + nsec)).sum(axis=1) >= obs).sum())
        lam_all.append(lam)
        done += n
    return dict(obs=int(obs), exp=float(np.concatenate(lam_all).mean()), p=tail_cnt / float(nsim))


def per_window(rd):
    """The production per-window realisations of the trigger rate and the unattributed share."""
    g0 = np.random.default_rng(rd.seed)
    nak = len(rd.AA)
    pk = g0.integers(0, nak, size=(rd.NREAL, nak))
    a_draw = rd.AA[pk].sum(axis=1) / rd.AB[pk].sum(axis=1)
    sh = rd._shares(rd.seed, a_draw)
    g0.binomial(rd.N_EXC, rd.A_MEAS, rd.NREAL)
    tl = (1.0 - g0.binomial(rd.SURV, 1.0 - rd.TL_FAC, rd.NREAL) / float(rd.SURV) if rd.SURV else np.ones(rd.NREAL))
    PW, UW = {}, {}
    for j, b in enumerate(rd.blocks):
        for k, w in enumerate(b):
            n, p = w['n'], w['nt'] / float(w['n'])
            att_p = a_draw if w['measured'] else np.full(rd.NREAL, w['grid'])
            att = sh[j][k] if (sh is not None and w['measured']) else att_p
            PW[(j, k)] = (g0.binomial(n, p, rd.NREAL) / float(n)).astype(np.float32)
            UW[(j, k)] = ((1.0 - att) * tl).astype(np.float32)
    return PW, UW


def levels(data, st, par, blk_arr, q, K=0):
    """Observed against expected at trigger levels T: the adopted, every-cell and weaker-cell readings, all windows
    and each array, with the control counts at T in place of those at the trigger."""
    trig_rows = table(st, 'at_star_level_trigger_counts.csv')
    cell_rows = table(st, 'at_star_level_windows.csv')
    lvls = sorted({r['level'] for r in trig_rows}, key=float)
    seed, nsim = int(par['level_seed']), int(par['level_n_sim'])
    chunk, f_adj = int(par['weaker_chunk']), int(par['weaker_adjacent_channels'])

    def fmt(p):
        return '%.4f' % p if p < 0.01 else ('%.3f' % p if p < 0.1 else '%.2f' % p)
    share_rows = table(st, 'at_star_level_shares.csv')
    tel = {r['level']: int(r['n_exc_telluric_only']) for r in table(st, 'at_star_level_telluric.csv')}
    _read = CE.read
    for i, lv in enumerate(lvls):
        nt = {(r['block_order'], r['window_order']): r['n_ctrl_trig'] for r in trig_rows if r['level'] == lv}
        rows = [r for r in cell_rows if r['level'] == lv]
        obs = sum(int(r['star_largest_counted']) for r in rows)
        shr = {(r['block_order'], r['window_order']): r for r in share_rows if r['level'] == lv}
        n_rec = sum(int(r['n_exc_recorded']) for r in shr.values())
        n_in = sum(int(r['n_exc_in_mask']) for r in shr.values())
        if n_rec > 0 and n_in == n_rec:
            level_bound(st, lv, nt, rows, blk_arr, n_rec, f_adj, q)
            continue

        def rd_read(path):
            b = os.path.basename(path)
            out = []
            raw = [dict(r) for r in _read(os.path.join(os.path.dirname(path), MAP.get(b, b)))
                   if r['field_reading'] == 'whole_beam']
            if b == 'chance_resampling_blocks.csv':
                # the attributed-share counts per block, summed over its windows at this level; blocks with no
                # recorded exceedance at this level drop out, the rest keep their order
                agg = {}
                for r in shr.values():
                    a_ = agg.setdefault(r['eb'], [0, 0])
                    a_[0] += int(r['n_exc_in_mask'])
                    a_[1] += int(r['n_exc_recorded'])
                for r in sorted(raw, key=lambda x: int(x['attr_order'])):
                    if r['eb'] in agg and agg[r['eb']][1] > 0:
                        out.append(dict(r, attr_order=str(len(out)), n_exc_in_mask=str(agg[r['eb']][0]),
                                        n_exc_recorded=str(agg[r['eb']][1])))
                return out
            for r in raw:
                if b == 'chance_resampling_windows.csv':
                    jk = (r['block_order'], r['window_order'])
                    r['n_ctrl_trig'] = nt[jk]
                    if r['attribution'] == 'measured':
                        r['n_exc_recorded'] = shr[jk]['n_exc_recorded']
                        r['n_exc_in_mask'] = shr[jk]['n_exc_in_mask']
                if b == 'chance_resampling_parameters.csv':
                    if r['parameter'] == 'shrink_prior_strength':
                        continue          # re-estimated at the level
                    r['value'] = {'n_observed': str(obs), 'n_exc_recorded': str(n_rec), 'n_exc_in_mask': str(n_in),
                                  'n_exc_survive_mask': str(n_rec - n_in),
                                  'n_exc_telluric_only': str(tel[lv])}.get(r['parameter'], r['value'])
                out.append(r)
            return _offset_seed(out)
        CE.read = rd_read
        try:
            rd = CE.Reading(data, 'whole_beam').run()
        finally:
            CE.read = _read
        bv, boot = CR.production_bv(rd)
        assert np.array_equal(boot, rd.boot)
        e_cen = float(rd.point()[1])
        crow = [dict(array=r['array'], ctrl_exceedances=len(r['ctrl_weaker_cells'].split()),
                     ctrl_weaker_cells_with_SO=sum(int(v) for v in r['ctrl_weaker_cells'].split()),
                     ctrl_window_extra_with_SO=0, star_largest_counted_with_SO=int(r['star_largest_counted']),
                     star_weaker_cells_with_SO=int(r['star_weaker_cells']), star_window_extra_with_SO=0) for r in rows]
        R = CR.rules(rd, CR.counts(crow, 'with_SO'), seed=CR.SEED_SHARE + K)
        _cc = CR.counts(crow, 'with_SO')
        _g = np.random.default_rng(CR.SEED_SHARE + K)
        _g.binomial(_cc['ctrl_exc'], _cc['ctrl_win_extra'] / float(_cc['ctrl_exc']), rd.boot.size)
        lamc = rd.boot + rd.point()[0] * (_g.binomial(_cc['ctrl_exc'], _cc['ctrl_sec'] / float(_cc['ctrl_exc']),
                                                      rd.boot.size) / float(_cc['ctrl_exc']))
        rg = 'level T >= %s | all' % lv
        q(rg, 'every cell: expected, 90 per cent low', '%.1f' % np.percentile(lamc, 5), float(np.percentile(lamc, 5)))
        q(rg, 'every cell: expected, 90 per cent high', '%.1f' % np.percentile(lamc, 95), float(np.percentile(lamc, 95)))
        q(rg, 'every cell: chance of one or more', '%.2f' % (1.0 - np.exp(-lamc)).mean(),
          float((1.0 - np.exp(-lamc)).mean()))
        PW, UW = per_window(rd)
        star = [dict(jk=(int(r['block_order']), int(r['window_order'])), kind=r['largest_cell'],
                     n_weaker=int(r['star_weaker_cells']), n_chan=int(r['n_chan'])) for r in rows if r['largest_cell']]
        kmax = max([int(v) for r in rows for v in r['ctrl_weaker_cells'].split()] + [0])
        kc = np.zeros((rd.NB, kmax + 1))
        for r in rows:
            for v in r['ctrl_weaker_cells'].split():
                kc[int(r['block_order']), int(v)] += 1
        res = {'all': dict(largest=dict(obs=obs, exp=e_cen, p=float(gammainc(obs, boot).mean()) if obs else 1.0),
                           cell=dict(obs=R['cell']['obs'], exp=R['cell']['exp'], p=R['cell']['p']),
                           weaker=weaker_level(rd, PW, UW, star, kc, np.arange(rd.NB), seed + 10 * i, nsim, chunk,
                                               f_adj))}
        for a in ('7m', '12m'):
            if not sum(r_['ctrl_exceedances'] for r_ in crow if r_['array'] == a):
                crow.append(dict(array=a, ctrl_exceedances=1, ctrl_weaker_cells_with_SO=0, ctrl_window_extra_with_SO=0,
                                 star_largest_counted_with_SO=0, star_weaker_cells_with_SO=0,
                                 star_window_extra_with_SO=0))
        SPL = CR.array_split(rd, bv, blk_arr, crow, seed0=CR.SEED_ARRAY + K)
        for a_i, a in enumerate(('7m', '12m')):
            s = SPL[a]
            res[a] = dict(largest=s['largest'], cell=s['cell'],
                          weaker=weaker_level(rd, PW, UW, star, kc, [j for j in range(rd.NB) if blk_arr[j] == a],
                                              seed + 10 * i + 1 + a_i, nsim, chunk, f_adj))
        for a in ('all', '7m', '12m'):
            for key, lab in (('largest', 'largest cell'), ('cell', 'every cell'), ('weaker', 'weaker cells')):
                x = res[a][key]
                rg = 'level T >= %s | %s' % (lv, a)
                q(rg, '%s: observed' % lab, '%d' % x['obs'], x['obs'])
                q(rg, '%s: expected' % lab, '%.1f' % x['exp'], x['exp'])
                q(rg, '%s: P(count >= observed)' % lab, fmt(x['p']), x['p'])


def level_bound(st, lv, nt, rows, blk_arr, n_rec, f_adj, q):
    """A level at which every recorded control exceedance lies inside the line mask: the unattributed share is below
    u = 1 - 0.05**(1/N) (one-sided 95 per cent, N recorded exceedances); expectations are upper bounds: largest cell =
    sum of p_w(T) u over the measured windows (grid windows keep their grid share), every cell = largest + e_trig x(T),
    weaker cells = Eq. 4 with u in every line window; nothing may be found at the star."""
    u = 1.0 - 0.05 ** (1.0 / n_rec)
    win = {(r['block_order'], r['window_order']): r for r in table(st, 'at_star_resampling_windows.csv')
           if r['field_reading'] == 'whole_beam'}
    for a in ('all', '7m', '12m'):
        def inb(j, a=a):
            return a == 'all' or blk_arr[int(j)] == a
        e_trig = e_l = 0.0
        for jk, w in win.items():
            if not inb(jk[0]):
                continue
            p = int(nt[jk]) / float(w['n_ctrl'])
            e_trig += p
            e_l += p * (u if w['attribution'] == 'measured' else 1.0 - float(w['grid_mask_share']))
        rs = [r for r in rows if inb(r['block_order'])]
        cw = [int(v) for r in rs for v in r['ctrl_weaker_cells'].split()]
        x = sum(cw) / float(len(cw)) if cw else 0.0
        e_w = 0.0
        for r in rs:
            if r['largest_cell'] == 'L':
                w = win[(r['block_order'], r['window_order'])]
                e_w += (int(nt[(r['block_order'], r['window_order'])]) / float(w['n_ctrl'])
                        * (1.0 - f_adj / float(r['n_chan'])) * (u + x))
            elif r['largest_cell'] == 'U':
                e_w += x
        found = sum(int(r['star_largest_counted']) + int(r['star_weaker_cells']) for r in rs)
        assert found == 0, ('a level with a bounded share must have nothing at the star', lv, a)
        rg = 'level T >= %s | %s' % (lv, a)
        for lab, e in (('largest cell', e_l), ('every cell', e_l + e_trig * x), ('weaker cells', e_w)):
            up = max(0.1, math.ceil(e * 10.0 - 1e-9) / 10.0)
            q(rg, '%s: observed' % lab, '0', 0)
            q(rg, '%s: expected, one-sided 95 per cent upper bound' % lab, '%.1f' % up, e)
            q(rg, '%s: P(count >= observed)' % lab, '1.00', 1.0)


def pb_tail(ps, k):
    """P(at least k of independent events with probabilities ps)."""
    d = np.zeros(len(ps) + 1)
    d[0] = 1.0
    for p in ps:
        d[1:] = d[1:] * (1.0 - p) + d[:-1] * p
        d[0] *= (1.0 - p)
    return float(d[k:].sum())


def main():
    a = AP.parse_args()
    SEED_OFFSET[0] = a.seed_offset
    K = a.seed_offset
    st = os.path.join(os.path.abspath(a.data), 'statistics')
    par = {r['parameter']: r['value'] for r in table(st, 'at_star_parameters.csv')}
    for k_ in ('seed_comparison', 'seed_weaker', 'level_seed'):
        par[k_] = str(int(par[k_]) + K)
    seed = int(par['seed_comparison'])
    trig = float(par['trigger'])
    _read = CE.read
    CE.read = lambda path: _offset_seed(_read(os.path.join(os.path.dirname(path), MAP.get(os.path.basename(path),
                                                                                         os.path.basename(path)))))
    RDG = {f: CE.Reading(os.path.abspath(a.data), f).run()
           for f in ('whole_beam', 'whole_beam_without_SO', 'narrow_field', 'narrow_field_without_SO',
                     'whole_beam_lines_conditioned')}
    CE.read = _read
    rows = table(st, 'at_star_cell_rule_windows.csv')
    C = {m: CR.counts(rows, m) for m in ('with_SO', 'without_SO')}
    for m, f in (('with_SO', 'whole_beam'), ('without_SO', 'whole_beam_without_SO')):
        assert C[m]['star_largest'] == RDG[f].N_OBS, ('cell table and resampling disagree on the count', m)
    RULES = {'whole_beam': CR.rules(RDG['whole_beam'], C['with_SO'], seed=CR.SEED_SHARE + K),
             'whole_beam_without_SO': CR.rules(RDG['whole_beam_without_SO'], C['without_SO'], seed=CR.SEED_SHARE + K)}
    Q = []

    def q(reading, quantity, printed, value=None):
        Q.append(dict(reading=reading, quantity=quantity, printed=printed, value=value))

    FAM = collections.OrderedDict()
    for lab, f, rule in FAMILY:
        if rule is None:
            rd = RDG[f]
            FAM[lab] = dict(obs=rd.N_OBS, exp=float(rd.point()[1]), p=float(gammainc(rd.N_OBS, rd.boot).mean()))
        else:
            R = RULES[f][rule]
            FAM[lab] = dict(obs=int(R['obs']), exp=float(R['exp']), p=float(R['p']))
        v = FAM[lab]
        q(lab, 'observed', '%d' % v['obs'], v['obs'])
        q(lab, 'expected', '%.1f' % v['exp'], v['exp'])
        q(lab, 'P(count >= observed)', pfm(v['p']), v['p'])
    pmin = min(v['p'] for v in FAM.values())
    ndist = len({(v['obs'], round(v['exp'], 6), round(v['p'], 9)) for v in FAM.values()})
    q('family', 'distinct readings', '%d' % ndist, ndist)
    q('family', 'smallest P', '%.4f' % pmin if pmin < 0.1 else '%.3f' % pmin, pmin)
    q('family', 'smallest P times the distinct readings (Bonferroni)', pfm(min(1.0, ndist * pmin)), ndist * pmin)

    # arrays
    rd = RDG['whole_beam']
    blk_arr = [r['array'] for r in sorted(table(st, 'at_star_block_arrays.csv'), key=lambda r: int(r['block_order']))]
    assert len(blk_arr) == rd.NB
    bv, boot = CR.production_bv(rd)
    assert np.array_equal(boot, rd.boot)
    SPL = CR.array_split(rd, bv, blk_arr, rows, seed0=CR.SEED_ARRAY + K)
    for arr in ('7m', '12m'):
        for nm, lab in (('largest', 'largest cell'), ('cell', 'every cell')):
            s = SPL[arr][nm]
            q(arr, '%s: observed' % lab, '%d' % s['obs'], s['obs'])
            q(arr, '%s: expected' % lab, '%.1f' % s['exp'], s['exp'])
            q(arr, '%s: P(count >= observed)' % lab, pfm(s['p']), s['p'])

    # near-trigger ratios
    nrows = table(st, 'at_star_stellar_rate_windows.csv')
    nb = int(par['n_boot_ratio'])
    NEAR = dict(all=near(nrows, seed + 2, nb))
    for i, arr in enumerate(('7m', '12m')):
        NEAR[arr] = near([r for r in nrows if r['array'] == arr], seed + 3 + i, nb)
    for k in ('all', '7m', '12m'):
        q('stellar rate', 'star-to-control ratio of near-trigger events, %s' % k, '%.3f' % NEAR[k]['ratio'],
          NEAR[k]['ratio'])
        q('stellar rate', '%s: 95 per cent interval low' % k, '%.2f' % NEAR[k]['lo95'], NEAR[k]['lo95'])
        q('stellar rate', '%s: 95 per cent interval high' % k, '%.2f' % NEAR[k]['hi95'], NEAR[k]['hi95'])
    SC = scaled(rd, bv, C['with_SO'], np.array([NEAR[x]['ratio'] for x in blk_arr]), seed + 11)
    for nm, lab in (('largest', 'largest cell'), ('cell', 'every cell')):
        q('stellar rate', '%s: expected' % lab, '%.1f' % SC[nm]['exp'], SC[nm]['exp'])
        q('stellar rate', '%s: P(count >= observed)' % lab, pfm(SC[nm]['p']), SC[nm]['p'])
    pc7 = float(par['factor_7m_phase_centre'])
    SCP = scaled(rd, bv, C['with_SO'], np.array([pc7 if x == '7m' else NEAR['12m']['ratio'] for x in blk_arr]),
                 seed + 13)
    for nm, lab in (('largest', 'largest cell'), ('cell', 'every cell')):
        q('stellar rate, 7 m factor near the phase centre', '%s: expected' % lab, '%.1f' % SCP[nm]['exp'],
          SCP[nm]['exp'])
        q('stellar rate, 7 m factor near the phase centre', '%s: P(count >= observed)' % lab, pfm(SCP[nm]['p']),
          SCP[nm]['p'])

    # weaker cells
    star = [dict(jk=(int(r['block_order']), int(r['window_order'])), kind=r['largest_cell'], n_weaker=int(r['n_weaker']),
                 array=r['array'], n_chan=int(r['n_chan'])) for r in table(st, 'at_star_weaker_star_windows.csv')]
    ctl = {(int(r['block_order']), int(r['window_order'])): dict(array=r['array'],
                                                                  exc=[int(x) for x in r['weaker_cells'].split()])
           for r in table(st, 'at_star_weaker_control_windows.csv')}
    WK = Weaker(rd, star, ctl, blk_arr, int(par['weaker_chunk']), int(par['weaker_adjacent_channels']))
    nsim = a.n_sim or int(par['weaker_n_sim'])
    s0 = int(par['seed_weaker'])
    allb = np.array(sorted({jk[0] for jk in WK.PPT}))
    arrb = {x: np.array([j for j in allb if blk_arr[j] == x]) for x in ('7m', '12m')}
    WR = collections.OrderedDict()
    WR['all crossing windows'] = WK.simulate(star, allb, nsim, s0 + 1)
    WR['without the two line-primary windows with weaker cells'] = WK.simulate(
        [s for s in star if not (s['kind'] == 'L' and s['n_weaker'])], allb, nsim, s0 + 2)
    WR['unattributed-primary windows'] = WK.simulate([s for s in star if s['kind'] == 'U'], allb, nsim, s0 + 3)
    for i, x in enumerate(('7m', '12m')):
        WR[x] = WK.simulate([s for s in star if s['array'] == x], arrb[x], nsim, s0 + 5 + i)
    for lab, r in WR.items():
        q('weaker cells | %s' % lab, 'observed', '%d' % r['obs'], r['obs'])
        q('weaker cells | %s' % lab, 'expected', '%.1f' % r['exp'], r['exp'])
        q('weaker cells | %s' % lab, 'P(count >= observed)', pf_sim(r['p']), r['p'])
    r0 = WR['all crossing windows']
    q('weaker cells | all crossing windows', 'expected, 90 per cent low', '%.1f' % r0['exp_lo90'], r0['exp_lo90'])
    q('weaker cells | all crossing windows', 'expected, 90 per cent high', '%.1f' % r0['exp_hi90'], r0['exp_hi90'])
    e_sr = NEAR['7m']['ratio'] * WR['7m']['exp'] + NEAR['12m']['ratio'] * WR['12m']['exp']
    p_sr = 1.0 - sum(math.exp(-e_sr) * e_sr ** k / math.factorial(k) for k in range(r0['obs']))
    q('weaker cells | stellar rate', 'expected', '%.1f' % e_sr, e_sr)
    q('weaker cells | stellar rate', 'P(count >= observed)', pfm(p_sr), p_sr)
    e_pc = pc7 * WR['7m']['exp'] + NEAR['12m']['ratio'] * WR['12m']['exp']
    p_pc = 1.0 - sum(math.exp(-e_pc) * e_pc ** k / math.factorial(k) for k in range(r0['obs']))
    q('weaker cells | 7 m factor near the phase centre', 'expected', '%.1f' % e_pc, e_pc)
    q('weaker cells | 7 m factor near the phase centre', 'P(count >= observed)', pfm(p_pc), p_pc)

    # a second unattributed group in the windows whose crossing at the star is unattributed, against the control
    # exceedances (one-sided Fisher exact test)
    from scipy.stats import fisher_exact
    for r in table(st, 'at_star_second_group.csv'):
        sn, sk, cn, ck_ = (int(r[k]) for k in ('star_windows', 'star_with_second', 'ctrl_exceedances',
                                               'ctrl_with_second'))
        pf = float(fisher_exact([[sk, sn - sk], [ck_, cn - ck_]], alternative='greater')[1])
        rg = 'second unattributed group | %s' % r['array']
        q(rg, 'windows', '%d' % sn, sn)
        q(rg, 'with a second group', '%d' % sk, sk)
        q(rg, 'control exceedances', '%d' % cn, cn)
        q(rg, 'control exceedances with a second group', '%d' % ck_, ck_)
        q(rg, 'expected at the control share', '%.1f' % (sn * ck_ / float(cn)), sn * ck_ / float(cn))
        q(rg, 'P (one-sided Fisher)', '%.3f' % pf if pf >= 0.01 else '%.4f' % pf, pf)

    # line windows conditioned
    rdc = RDG['whole_beam_lines_conditioned']
    _, bootc = CR.production_bv(rdc)
    assert np.array_equal(bootc, rdc.boot)
    obs_l = rdc.N_OBS
    obs_c = obs_l + C['with_SO']['star_sec']
    e_l = float(rdc.point()[1])
    for lab, o, e, lam in (('largest cell', obs_l, e_l, bootc), ('every cell', obs_c, e_l + r0['exp'], bootc + r0['exp'])):
        p = float(gammainc(o, lam).mean())
        q('line windows conditioned', '%s: observed' % lab, '%d' % o, o)
        q('line windows conditioned', '%s: expected' % lab, '%.1f' % e, e)
        q('line windows conditioned', '%s: P(count >= observed)' % lab, pfm(p), p)

    # widened repeat test
    wr = table(st, 'at_star_repeat_windows.csv')
    nexc = sum(1 for r in wr if float(r['T_read']) >= trig)
    ps = [float(r['p_trig_ctrl']) for r in wr if r['p_trig_ctrl'] != '']
    p = pb_tail(ps, nexc)
    q('widened repeat test', 'windows read', '%d' % len(wr), len(wr))
    q('widened repeat test', 'windows at or above the trigger', '%d' % nexc, nexc)
    q('widened repeat test', 'expected from the control rates', '%.1f' % sum(ps), sum(ps))
    q('widened repeat test', 'P(count >= observed)', pfm(p), p)
    for nm in sorted({r['star'] for r in wr}):
        if nm != par['repeat_star_quoted']:
            continue
        h = [r for r in wr if r['star'] == nm]
        q('widened repeat test | %s' % nm, 'windows read', '%d' % len(h), len(h))
        q('widened repeat test | %s' % nm, 'windows at or above the trigger',
          '%d' % sum(1 for r in h if float(r['T_read']) >= trig))
        q('widened repeat test | %s' % nm, 'expected from the control rates',
          '%.1f' % sum(float(r['p_trig_ctrl']) for r in h if r['p_trig_ctrl'] != ''))

    levels(os.path.abspath(a.data), st, par, blk_arr, q, K)

    for x in Q:
        print('  %-58s %-52s %s' % (x['reading'][:58], x['quantity'][:52], x['printed']))
    if a.json:
        with open(a.json, 'w') as fh:
            json.dump(dict(results=Q), fh, indent=1, default=float)
    return 0


if __name__ == '__main__':
    sys.exit(main())
