#!/usr/bin/env python3
"""Rebuild the weaker-cell rows with the control cell rate re-estimated inside every block resampling.

    python3 block_rates.py [--data DIR] [--json FILE] [--nsim N]

code/cell_rules.py draws the control positions' weaker cells per control exceedance as a binomial on the pooled
counts, with the expectation at the trigger held at its point value.  This program resamples execution blocks
instead, and in every resampling the SAME picked blocks give

  * the largest-cell expectation (the per-block realisations of the chance comparison, the same draws as
    code/chance_expectation.py on the deposited seed),
  * the expectation at the trigger, rescaled to the windows of the reading, and
  * the control cell rate: the picked blocks' control weaker cells over their control exceedances,

so cells, exceedances and windows of one block move together.  One count is drawn (Poisson) from each resampled
expectation; the probability of the observed count or more is the mean Poisson tail over the resamplings, and the
number of simulated counts at or above it is reported beside it.

Also the largest-cell and every-cell readings with each block's expectation scaled by the stellar rate of its own
array (statistics/stellar_rate_by_array.csv: star events per window over control events per control position just
below the trigger, 4 <= T < 5), by code/cell_rules.py's method (seed 3821 for the cell share).
Readings, all with the adopted line mask (with SO): the weaker cells of all windows (with the 90 per cent range of
their resampled expectation); the same without the two windows whose primary crossing is a molecular line
(statistics/weaker_cells.csv, primary_status 'attributed (line mask)'), removed from both sides; and the windows of the 7 m array and
of the 12 m array alone, each with its own control rate.  Seeds: 3810 (all windows and the reduced set), 3811 (7 m),
3812 (12 m); 1,000,000 resamplings in chunks of 50,000, so the printed values are those of the computation reported.

INPUTS.  statistics/chance_resampling_{windows,blocks,parameters}.csv (whole_beam), statistics/cell_rule_windows.csv,
statistics/weaker_cells.csv, statistics/stellar_rate_by_array.csv, catalogues/spectral_windows.csv (the array of each block).
Needs Python 3, numpy and scipy; imports chance_expectation.py and cell_rules.py from this directory.
"""
import argparse
import csv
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

SEED = 3810
NSIM = 1000000
CHUNK = 50000


def production_bw(rd):
    """The per-WINDOW realisations of the resampling (the same stream and draws as cell_rules.production_bv)."""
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
    """Per window (block j, window k): the expectation at the trigger and the chance expectation."""
    out = []
    for j, b in enumerate(rd.blocks):
        for k, w in enumerate(b):
            p = w['nt'] / float(w['n'])
            att = (w['a'] if rd.EST == 'shrink' else rd.A_MEAS) if w['measured'] else w['grid']
            out.append((j, k, p * rd.SCALE, p * (1.0 - att) * rd.TL_FAC * rd.SCALE))
    return out


def boot(rd, bw, wins, rows_by_win, excl=frozenset(), blocks=None, nsim=NSIM, seed=SEED, mask='with_SO'):
    """Block resampling with the control weaker-cell rate re-estimated inside each resampling."""
    NB = rd.NB
    S = np.arange(NB) if blocks is None else np.asarray(blocks)
    nreal = rd.NREAL
    bv = np.zeros((NB, nreal))
    nw, et, ec, exc, sec = (np.zeros(NB) for _ in range(5))
    ssec = slarg = 0
    sset = set(S.tolist())
    for (j, k, e_t, e_c) in wins:
        if (j, k) in excl:
            continue
        bv[j] += bw[j][k]
        nw[j] += 1
        et[j] += e_t
        ec[j] += e_c
        r = rows_by_win.get((j, k))
        if r is not None:
            exc[j] += int(r['ctrl_exceedances'])
            sec[j] += int(r['ctrl_weaker_cells_' + mask])
            if j in sset:
                ssec += int(r['star_weaker_cells_' + mask])
                slarg += int(r['star_largest_counted_' + mask])
    S = np.array([j for j in S if nw[j] > 0])
    n_ref = int(nw[S].sum())
    e_trig = float(et[S].sum())
    x_pt = float(sec[S].sum() / exc[S].sum())
    g = np.random.default_rng(seed)
    rpb = nreal // rd.NBATCH
    lam_s, lam_c, cnt_s, cnt_c, bt = [], [], [], [], []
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
        lam_c.append(lamL + ls)
        cnt_s.append(g.poisson(ls))
        cnt_c.append(g.poisson(lamL + ls))
        bt.append(bidx)
        done += n
    lam_s = np.concatenate(lam_s)
    cnt_s, bt = np.concatenate(cnt_s), np.concatenate(bt)
    pt = gammainc(ssec, lam_s) if ssec > 0 else np.ones(lam_s.size)
    bm = np.array([pt[bt == q].mean() for q in range(rd.NBATCH)])
    return dict(n_windows=n_ref, n_blocks=int(len(S)), e_trig=e_trig, ctrl_exc=int(exc[S].sum()),
                ctrl_sec=int(sec[S].sum()), obs=int(ssec), exp=e_trig * x_pt, p=float(pt.mean()),
                se=float(bm.std(ddof=1) / math.sqrt(rd.NBATCH)), n_sim=int(lam_s.size),
                n_tail=int((cnt_s >= ssec).sum()), exp_lo90=float(np.percentile(lam_s, 5)),
                exp_hi90=float(np.percentile(lam_s, 95)))


def scaled_rows(rd, bv_prod, wp, c0, fac, seed):
    """The largest-cell and every-cell readings (code/cell_rules.py's method: the production block resampling and
    the binomial cell share) with each block's expectation multiplied by the stellar rate of its own array."""
    g = np.random.default_rng(seed)
    nb = rd.NB
    gg = np.random.default_rng(rd.seed)          # the production stream, consumed as production_bv does: its picks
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
    pick = gg.integers(0, nb, size=(rd.NBOOT, nb))
    rpb = rd.NREAL // rd.NBATCH
    real = rd.BATCH[:, None] * rpb + gg.integers(0, rpb, size=(rd.NBOOT, nb))
    base = (bv_prod[pick, real].sum(axis=1) / rd.NW[pick].sum(axis=1)) * rd.N_REF
    assert np.array_equal(base, rd.boot), 'the production picks are not reproduced'
    lamL = ((bv_prod * fac[:, None])[pick, real].sum(axis=1) / rd.NW[pick].sum(axis=1)) * rd.N_REF
    e_trig_f = sum(x[2] * fac[x[0]] for x in wp)
    e_cen_f = sum(x[3] * fac[x[0]] for x in wp)
    xs = g.binomial(c0['ctrl_exc'], c0['ctrl_sec'] / float(c0['ctrl_exc']), lamL.size) / float(c0['ctrl_exc'])
    out = {}
    for nm, obs, lam, ex in (('largest', c0['star_largest'], lamL, e_cen_f),
                             ('cell', c0['star_largest'] + c0['star_sec'], lamL + e_trig_f * xs,
                              e_cen_f + e_trig_f * c0['ctrl_sec'] / float(c0['ctrl_exc']))):
        pt = gammainc(obs, lam)
        out[nm] = dict(obs=int(obs), exp=float(ex), p=float(pt.mean()), se=CR.batch_se(rd, pt))
    return out


def run(data, nsim=NSIM):
    st = os.path.join(data, 'statistics')
    rd = CE.Reading(data, 'whole_beam').run()
    win = [r for r in CE.read(os.path.join(st, 'chance_resampling_windows.csv')) if r['field_reading'] == 'whole_beam']
    key = {(r['eb'], r['target_id'], r['nu_lo_GHz'], r['nu_hi_GHz']): (int(r['block_order']), int(r['window_order']))
           for r in win}
    rows = {}
    for r in CE.read(os.path.join(st, 'cell_rule_windows.csv')):
        rows[key[(r['eb'], r['target_id'], r['nu_lo_GHz'], r['nu_hi_GHz'])]] = r
    excl = set()
    for c in CE.read(os.path.join(st, 'weaker_cells.csv')):
        if not c['primary_status'].startswith('attributed'):
            continue
        f = float(c['nu_topo_GHz'])
        hit = [(int(r['block_order']), int(r['window_order'])) for r in win if r['eb'] == c['eb']
               and min(float(r['nu_lo_GHz']), float(r['nu_hi_GHz'])) - 1e-6 <= f
               <= max(float(r['nu_lo_GHz']), float(r['nu_hi_GHz'])) + 1e-6]
        assert len(hit) == 1, ('the window of a line-primary weaker cell', c['eb'], f, hit)
        excl.add(hit[0])
    bw = production_bw(rd)
    bv, _ = CR.production_bv(rd)
    assert np.allclose(np.array([np.sum(r, axis=0) for r in bw]), bv, rtol=0, atol=1e-12), \
        'the per-window realisations do not sum to the per-block ones'
    wp = win_points(rd)
    arr = CR.block_arrays(data, rd, 'whole_beam')
    out = dict(all=boot(rd, bw, wp, rows, nsim=nsim),
               without_line_primary=boot(rd, bw, wp, rows, excl=excl, nsim=nsim))
    for i, a in enumerate(('7m', '12m')):
        out[a] = boot(rd, bw, wp, rows, blocks=[j for j in range(rd.NB) if arr[j] == a], nsim=nsim, seed=SEED + 1 + i)
    out['n_excluded_windows'] = len(excl)
    # the stellar rate of each array: star events per window over control events per control position, 4 <= T < 5
    near = {r['array']: (int(r['star_events']) / float(r['star_windows']))
            / (int(r['control_events']) / float(r['control_positions']))
            for r in CE.read(os.path.join(st, 'stellar_rate_by_array.csv'))}
    fac = np.array([near[x] for x in arr])
    out['stellar_rate_by_array'] = near
    out['per_array'] = scaled_rows(rd, bv, wp, CR.counts(list(rows.values()), 'with_SO'), fac, SEED + 11)
    return out


def quantities(R):
    a, x = R['all'], R['without_line_primary']
    Q = [('all', 'weaker cells: observed', '%d' % a['obs']),
         ('all', 'weaker cells: expected', '%.1f' % a['exp']),
         ('all', 'weaker cells: expectation 90 per cent range, low', '%.1f' % a['exp_lo90']),
         ('all', 'weaker cells: expectation 90 per cent range, high', '%.1f' % a['exp_hi90']),
         ('all', 'weaker cells: P(count >= observed)', CR.pfmt(a['p'], a['se'])),
         ('all', 'block resamplings', '%d' % a['n_sim']),
         ('all', 'simulated counts >= observed', '%d' % a['n_tail']),
         ('without_line_primary', 'weaker cells: observed', '%d' % x['obs']),
         ('without_line_primary', 'weaker cells: expected', '%.1f' % x['exp']),
         ('without_line_primary', 'weaker cells: P(count >= observed)', CR.pfmt(x['p'], x['se']))]
    for arr in ('7m', '12m'):
        Q.append((arr, 'weaker cells: P(count >= observed)', CR.pfmt(R[arr]['p'], R[arr]['se'])))
    sc = R['per_array']
    for arr in ('7m', '12m'):
        Q.append((arr, 'stellar rate (4 <= T < 5)', '%.2f' % R['stellar_rate_by_array'][arr]))
    Q += [('stellar_rate_per_array', 'largest cell: expected', '%.1f' % sc['largest']['exp']),
          ('stellar_rate_per_array', 'largest cell: P(count >= observed)', '%.2f' % sc['largest']['p']),
          ('stellar_rate_per_array', 'every cell: expected', '%.1f' % sc['cell']['exp']),
          ('stellar_rate_per_array', 'every cell: P(count >= observed)', CR.pfmt(sc['cell']['p'], sc['cell']['se']))]
    return Q


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--data', default=os.path.join(HERE, '..'))
    ap.add_argument('--json', default=None)
    ap.add_argument('--nsim', type=int, default=NSIM)
    a = ap.parse_args()
    R = run(os.path.abspath(a.data), a.nsim)
    Q = quantities(R)
    for rd_, q, v in Q:
        print('  %-22s %-55s %s' % (rd_, q, v))
    if a.json:
        with open(a.json, 'w') as fh:
            json.dump(dict(results=[dict(reading=r, quantity=q, printed=v) for r, q, v in Q], detail=R), fh, indent=1)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
