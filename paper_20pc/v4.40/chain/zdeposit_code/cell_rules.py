#!/usr/bin/env python3
"""Rebuild the cell-rule rows of the chance comparison from the deposited tables alone.

    python3 cell_rules.py [--data DIR] [--json FILE]

The article counts a window once, by its largest cell (code/chance_expectation.py rebuilds that reading).  Its
table of every comparison with chance also counts two other ways, at the star and at the control
positions alike:

  any cell      a window counts if ANY of its cells above the trigger is unattributed and unscreened
  every cell    every unattributed, unscreened cell above the trigger counts
  weaker cells  the every-cell count less the largest-cell count: the cells other than a window's largest

This program rebuilds, from the deposited tables,

  * those three readings under both line masks (with SO, the adopted mask; without SO), with the stellar-rate
    scaling of the every-cell reading;
  * the largest-cell reading under the two masks and the two extraction fields;
  * the joint correction over the 8 computable combinations of counting rule, field and mask (the cell rules exist
    for the whole-beam field only): the smallest P times 8 (a Bonferroni bound);
  * the adopted mask's three readings for the windows of the 7 m array alone and of the 12 m array alone.

INPUTS.  statistics/chance_resampling_{windows,blocks,parameters}.csv (all four readings: whole_beam,
narrow_field, whole_beam_without_SO, narrow_field_without_SO), statistics/cell_rule_windows.csv (one row per window
whose star and control spectra were kept in full: the control exceedances, their counted weaker cells and window
extras, and the star's counted cells, for each mask) and catalogues/spectral_windows.csv (the array of each block).

THE EXPECTATION.  Largest cell: the block resampling of code/chance_expectation.py, unchanged.  The cell rules add,
to each resampled largest-cell expectation, the expectation at the trigger times the control positions' extra cells
per control exceedance, the extra share redrawn as a binomial on the control exceedances in every resampling (for
the weaker cells alone, the expectation at the trigger times that share).  Draws: the deposited seed for the
resampling, seed 3640 for the binomial shares (any cell, then every cell, then the weaker cells), so the printed
values are those of the computation reported.

THE ARRAY SPLIT.  An execution block is observed by one array.  The per-block realisations of the resampling (the
same draws) are re-sampled over the blocks of one array only (seed 3780 for the 7 m array, 3781 for the 12 m array),
each window at its own share; the extra cells are that array's own control weaker cells per control exceedance.

Needs Python 3, numpy and scipy; imports chance_expectation.py from this directory.
"""
import argparse
import collections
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

SEED_SHARE = 3640
SEED_ARRAY = 3780
MASKS = (('with_SO', 'whole_beam', 'narrow_field'),
         ('without_SO', 'whole_beam_without_SO', 'narrow_field_without_SO'))


def edge_fmt(p, se, dp=2):
    """Fewer places while two Monte Carlo errors either side cross a rounding boundary."""
    while dp > 0 and not (se < 0.25 * 10.0 ** (-dp)
                          and ('%.*f' % (dp, p - 2 * se) == '%.*f' % (dp, p) == '%.*f' % (dp, p + 2 * se))):
        dp -= 1
    return '%.*f' % (dp, p)


def pfmt(p, se):
    return edge_fmt(p, se, 4 if p < 0.01 else (3 if p < 0.1 else 2))


def batch_se(rd, a):
    bm = np.array([a[rd.BATCH == k].mean() for k in range(rd.NBATCH)])
    return float(bm.std(ddof=1) / math.sqrt(rd.NBATCH))


# ------------------------------------------------------------------ the counts
def counts(rows, mask):
    """Sums over the per-window table for one mask ('with_SO' or 'without_SO')."""
    g = lambda r, c: int(r['%s_%s' % (c, mask)])  # noqa: E731
    return dict(ctrl_exc=sum(int(r['ctrl_exceedances']) for r in rows),
                ctrl_sec=sum(g(r, 'ctrl_weaker_cells') for r in rows),
                ctrl_win_extra=sum(g(r, 'ctrl_window_extra') for r in rows),
                star_largest=sum(g(r, 'star_largest_counted') for r in rows),
                star_sec=sum(g(r, 'star_weaker_cells') for r in rows),
                star_win_extra=sum(g(r, 'star_window_extra') for r in rows))


def rules(rd, c, seed=SEED_SHARE):
    """The any-cell, every-cell and weaker-cell readings on one resampled largest-cell expectation `rd.boot`."""
    e_trig, e_cen = rd.point()
    lam0 = rd.boot
    rng = np.random.default_rng(seed)
    out = {}
    for nm, obs, nx in (('win', c['star_largest'] + c['star_win_extra'], c['ctrl_win_extra']),
                        ('cell', c['star_largest'] + c['star_sec'], c['ctrl_sec'])):
        xs = rng.binomial(c['ctrl_exc'], nx / float(c['ctrl_exc']), lam0.size) / float(c['ctrl_exc'])
        lam = lam0 + e_trig * xs
        pt = gammainc(obs, lam)
        ptn = gammainc(obs, lam * rd.NEAR)
        out[nm] = dict(obs=obs, exp=float(e_cen + e_trig * nx / float(c['ctrl_exc'])), p=float(pt.mean()),
                       se=batch_se(rd, pt), p_near=float(ptn.mean()), se_near=batch_se(rd, ptn),
                       exp_near=float((e_cen + e_trig * nx / float(c['ctrl_exc'])) * rd.NEAR))
    xs = rng.binomial(c['ctrl_exc'], c['ctrl_sec'] / float(c['ctrl_exc']), lam0.size) / float(c['ctrl_exc'])
    ps = gammainc(c['star_sec'], e_trig * xs) if c['star_sec'] else np.ones(lam0.size)
    out['sec'] = dict(obs=c['star_sec'], exp=float(e_trig * c['ctrl_sec'] / float(c['ctrl_exc'])),
                      p=float(ps.mean()), se=batch_se(rd, ps))
    out['largest'] = dict(obs=rd.N_OBS, exp=float(e_cen), p=float(gammainc(rd.N_OBS, lam0).mean()),
                          se=batch_se(rd, gammainc(rd.N_OBS, lam0)))
    return out


# ------------------------------------------------------------------ the array split
def production_bv(rd):
    """The per-block realisations of Reading._bv on the reading's own seed, and the bootstrap they give
    (which is rd.boot exactly)."""
    g = np.random.default_rng(rd.seed)
    nak = len(rd.AA)
    pk = g.integers(0, nak, size=(rd.NREAL, nak))
    a_draw = rd.AA[pk].sum(axis=1) / rd.AB[pk].sum(axis=1)
    sh = rd._shares(rd.seed, a_draw)
    g.binomial(rd.N_EXC, rd.A_MEAS, rd.NREAL)
    tl = (1.0 - g.binomial(rd.SURV, 1.0 - rd.TL_FAC, rd.NREAL) / float(rd.SURV) if rd.SURV else np.ones(rd.NREAL))
    bv = np.empty((rd.NB, rd.NREAL))
    for j, b in enumerate(rd.blocks):
        acc = np.zeros(rd.NREAL)
        for k, w in enumerate(b):
            n, p = w['n'], w['nt'] / float(w['n'])
            att_p = a_draw if w['measured'] else np.full(rd.NREAL, w['grid'])
            att = sh[j][k] if (sh is not None and w['measured']) else att_p
            acc += g.binomial(n, p, rd.NREAL) / float(n) * (1.0 - att)
        bv[j] = acc * tl
    pick = g.integers(0, rd.NB, size=(rd.NBOOT, rd.NB))
    rpb = rd.NREAL // rd.NBATCH
    real = rd.BATCH[:, None] * rpb + g.integers(0, rpb, size=(rd.NBOOT, rd.NB))
    return bv, (bv[pick, real].sum(axis=1) / rd.NW[pick].sum(axis=1)) * rd.N_REF


def block_points(rd):
    """Per block: the expectation at the trigger and the chance expectation (Reading.point, block by block)."""
    et, ec = np.zeros(rd.NB), np.zeros(rd.NB)
    for j, b in enumerate(rd.blocks):
        for w in b:
            p = w['nt'] / float(w['n'])
            att = (w['a'] if rd.EST == 'shrink' else rd.A_MEAS) if w['measured'] else w['grid']
            et[j] += p
            ec[j] += p * (1.0 - att) * rd.TL_FAC
    return et * rd.SCALE, ec * rd.SCALE


def array_split(rd, bv, blk_array, rows, mask='with_SO', arrays=('7m', '12m'), seed0=SEED_ARRAY):
    """The largest-cell, every-cell and weaker-cell readings for the windows of each array alone."""
    et_b, ec_b = block_points(rd)
    out = collections.OrderedDict()
    for i, arr in enumerate(arrays):
        S = np.flatnonzero(np.asarray(blk_array) == arr)
        g = np.random.default_rng(seed0 + i)
        pick = S[g.integers(0, len(S), size=(rd.NBOOT, len(S)))]
        rpb = rd.NREAL // rd.NBATCH
        real = rd.BATCH[:, None] * rpb + g.integers(0, rpb, size=(rd.NBOOT, len(S)))
        nwin = int(rd.NW[S].sum())
        lam = (bv[pick, real].sum(axis=1) / rd.NW[pick].sum(axis=1)) * nwin * rd.SCALE
        c = counts([r for r in rows if r['array'] == arr], mask)
        e_trig, e_cen = float(et_b[S].sum()), float(ec_b[S].sum())
        xs = g.binomial(c['ctrl_exc'], c['ctrl_sec'] / float(c['ctrl_exc']), lam.size) / float(c['ctrl_exc'])
        res = dict(array=arr, n_blocks=int(len(S)), n_windows=nwin, e_trig=e_trig, counts=c)
        extra = e_trig * c['ctrl_sec'] / float(c['ctrl_exc'])
        for nm, obs, lm, ex in (('largest', c['star_largest'], lam, e_cen),
                                ('cell', c['star_largest'] + c['star_sec'], lam + e_trig * xs, e_cen + extra),
                                ('sec', c['star_sec'], e_trig * xs, extra)):
            pt = gammainc(obs, lm) if obs > 0 else np.ones(lm.size)
            res[nm] = dict(obs=int(obs), exp=float(ex), p=float(pt.mean()), se=batch_se(rd, pt))
        out[arr] = res
    return out


def block_arrays(data, rd, field):
    """The array of every resampled block, in the resampling's block order."""
    st = os.path.join(data, 'statistics')
    win = [r for r in CE.read(os.path.join(st, 'chance_resampling_windows.csv')) if r['field_reading'] == field]
    arr = {r['eb']: r['array'] for r in CE.read(os.path.join(data, 'catalogues', 'spectral_windows.csv'))}
    eb = [None] * rd.NB
    for r in win:
        j = int(r['block_order'])
        assert eb[j] in (None, r['eb']), 'a resampled block holds two execution blocks'
        eb[j] = r['eb']
    return [arr[e] for e in eb]


# ------------------------------------------------------------------ the printed quantities
def quantities(R, GRID, SPLIT):
    """(reading, quantity, value, printed) as the article prints each."""
    Q = []
    for mask in ('with_SO', 'without_SO'):
        r = R[mask]
        Q += [(mask, 'any cell: observed', r['win']['obs'], '%d' % r['win']['obs']),
              (mask, 'any cell: expected', r['win']['exp'], '%.1f' % r['win']['exp']),
              (mask, 'every cell: observed', r['cell']['obs'], '%d' % r['cell']['obs']),
              (mask, 'every cell: expected', r['cell']['exp'], '%.1f' % r['cell']['exp']),
              (mask, 'every cell: P(count >= observed)', r['cell']['p'], '%.3f' % r['cell']['p']),
              (mask, 'weaker cells: observed', r['sec']['obs'], '%d' % r['sec']['obs']),
              (mask, 'weaker cells: expected', r['sec']['exp'], '%.1f' % r['sec']['exp']),
              (mask, 'weaker cells: P(count >= observed)', r['sec']['p'], '%.4f' % r['sec']['p'])]
    w = R['with_SO']
    Q += [('with_SO', 'any cell: P(count >= observed)', w['win']['p'],
           edge_fmt(w['win']['p'], w['win']['se'], 3 if w['win']['p'] < 0.1 else 2)),
          ('with_SO', 'every cell at the stellar rate: expected', w['cell']['exp_near'], '%.1f' % w['cell']['exp_near']),
          ('with_SO', 'every cell at the stellar rate: P(count >= observed)', w['cell']['p_near'],
           edge_fmt(w['cell']['p_near'], w['cell']['se_near'], 2)),
          ('without_SO', 'any cell: P(count >= observed)', R['without_SO']['win']['p'],
           '%.3f' % R['without_SO']['win']['p'])]
    for fld, lab, dp in (('whole beam', 'largest cell, whole beam', 2), ('nearest field', 'largest cell, nearest field', 3)):
        g = GRID['largest cell | %s | without SO' % fld]
        Q += [('without_SO', '%s: observed' % lab, g['obs'], '%d' % g['obs']),
              ('without_SO', '%s: expected' % lab, g['exp'], '%.1f' % g['exp']),
              ('without_SO', '%s: P(count >= observed)' % lab, g['p'], edge_fmt(g['p'], g['se'], dp))]
    for key, g in GRID.items():
        Q.append(('grid', key + ': P', g['p'], '%.6f' % g['p']))
    pmin = min(g['p'] for g in GRID.values())
    Q += [('grid', 'combinations computed', len(GRID), '%d' % len(GRID)),
          ('grid', 'smallest P', pmin, '%.4f' % pmin),
          ('grid', 'smallest P times the combinations (Bonferroni)', min(1.0, len(GRID) * pmin),
           '%.2f' % min(1.0, len(GRID) * pmin))]
    for arr, s in SPLIT.items():
        Q.append((arr, 'windows', s['n_windows'], '%d' % s['n_windows']))
        for nm, lab in (('largest', 'largest cell'), ('cell', 'every cell'), ('sec', 'weaker cells')):
            Q += [(arr, '%s: observed' % lab, s[nm]['obs'], '%d' % s[nm]['obs']),
                  (arr, '%s: expected' % lab, s[nm]['exp'], '%.1f' % s[nm]['exp']),
                  (arr, '%s: P(count >= observed)' % lab, s[nm]['p'], pfmt(s[nm]['p'], s[nm]['se']))]
    return Q


def run(data):
    st = os.path.join(data, 'statistics')
    rows = CE.read(os.path.join(st, 'cell_rule_windows.csv'))
    R, GRID, RD = {}, collections.OrderedDict(), {}
    for mask, wb, nf in MASKS:
        for field in (wb, nf):
            RD[field] = CE.Reading(data, field).run()
        c = counts(rows, mask)
        R[mask] = rules(RD[wb], c)
        lab = mask.replace('_', ' ')
        GRID['largest cell | whole beam | %s' % lab] = R[mask]['largest']
        GRID['largest cell | nearest field | %s' % lab] = rules(RD[nf], c)['largest']
        GRID['any cell, by window | whole beam | %s' % lab] = R[mask]['win']
        GRID['every cell | whole beam | %s' % lab] = R[mask]['cell']
    rd = RD['whole_beam']
    bv, boot = production_bv(rd)
    assert np.array_equal(boot, rd.boot), 'the per-block realisations do not give the resampling back'
    SPLIT = array_split(rd, bv, block_arrays(data, rd, 'whole_beam'), rows)
    return R, GRID, SPLIT


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--data', default=os.path.join(HERE, '..'))
    ap.add_argument('--json', default=None)
    a = ap.parse_args()
    R, GRID, SPLIT = run(os.path.abspath(a.data))
    Q = quantities(R, GRID, SPLIT)
    print('numpy %s' % np.__version__)
    for rd_, q, v, pr in Q:
        print('  %-11s %-56s %s' % (rd_, q, pr))
    if a.json:
        with open(a.json, 'w') as fh:
            json.dump(dict(results=[dict(reading=r_, quantity=q, value=v, printed=pr) for r_, q, v, pr in Q]),
                      fh, indent=1)
    return 0


if __name__ == '__main__':
    sys.exit(main())
