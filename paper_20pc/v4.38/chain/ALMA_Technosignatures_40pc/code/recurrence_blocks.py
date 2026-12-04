#!/usr/bin/env python3
"""Rebuild the Lupus star's widened-repeat probability and the look-elsewhere chance with whole blocks resampled.

    python3 recurrence_blocks.py [--data DIR] [--json FILE]

code/recurrence_expectation.py sums the widened repeat test window by window, each fine-channel covering window an
independent trial at its own control trigger rate.  Windows of one execution block share calibration, weather and
sky position, so here every block is drawn whole: a pseudo-star is one of the 512 seeded control positions, the same
sky offset in every window of a block.  For each covering block the number of its windows at or above the trigger is
counted at every control position (each position is one draw of the whole block); the blocks of an object are
convolved, and the upper tail at the object's observed count is its local probability.  The look-elsewhere chance
draws every object's count from its own distribution 200,000 times (seed 3813; objects in draw_order, each drawn
from its whole-block and then from its window-by-window distribution) and records how often the smallest
per-object tail is as small as the named object's.  Split into single windows, the whole-block distribution gives
back the window-by-window probability of code/recurrence_expectation.py.

INPUT.  statistics/recurrence_control_triggers.csv: one row per fine-channel covering window, in the order the
computation reported read them, with its object, block, whether the star reaches the trigger there, and the
512-character pattern of the control positions that do (1) or do not (0); named_object marks the object whose
probability is reported, draw_order the order in which the simulation draws the objects.
Needs Python 3 and numpy.
"""
import argparse
import collections
import csv
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SEED = 3813
NSIM = 200000


def conv(pmfs):
    d = np.array([1.0])
    for p in pmfs:
        d = np.convolve(d, p)
    return d


def block_pmf(vecs):
    cnt = np.sum(np.vstack(vecs), axis=0).astype(int)
    return np.bincount(cnt, minlength=len(vecs) + 1) / float(cnt.size)


def tail(d, k):
    return float(d[k:].sum()) if k < len(d) else 0.0


def run(data):
    with open(os.path.join(data, 'statistics', 'recurrence_control_triggers.csv'), newline='') as fh:
        rows = list(csv.DictReader(fh))
    obj = collections.OrderedDict()
    obs = collections.Counter()
    order = {}
    named = {r['object'] for r in rows if r['named_object'] == '1'}
    assert len(named) == 1, 'exactly one named object'
    jx = named.pop()
    for r in rows:
        obj.setdefault(r['object'], collections.OrderedDict()).setdefault(r['eb'], []).append(
            np.array([c == '1' for c in r['triggered_positions']]))
        obs[r['object']] += int(r['star_at_or_above_trigger'])
        order[r['object']] = int(r['draw_order'])
    pmf = {nm: conv([block_pmf(vs) for vs in b.values()]) for nm, b in obj.items()}
    pmf_ind = {nm: conv([block_pmf([v]) for vs in b.values() for v in vs]) for nm, b in obj.items()}
    p_blk, p_ind = tail(pmf[jx], obs[jx]), tail(pmf_ind[jx], obs[jx])
    rng = np.random.default_rng(SEED)
    names = sorted(pmf, key=lambda nm: order[nm])
    mins, mins_ind = np.ones(NSIM), np.ones(NSIM)
    for nm in names:
        for D, arr in ((pmf[nm], mins), (pmf_ind[nm], mins_ind)):
            t = np.cumsum(D[::-1])[::-1]
            draw = rng.choice(len(D), size=NSIM, p=D / D.sum())
            np.minimum(arr, t[draw], out=arr)
    p_look = float(np.mean(mins <= p_blk + 1e-15))
    se = math.sqrt(p_look * (1 - p_look) / NSIM)
    exp = sum(float(np.mean(v)) for vs in obj[jx].values() for v in vs)
    return dict(object=jx, n_windows=sum(len(v) for v in obj[jx].values()), n_blocks=len(obj[jx]), observed=obs[jx],
                expected=exp, p_whole_blocks=p_blk, p_window_by_window=p_ind, n_objects=len(names),
                look_elsewhere=p_look, look_elsewhere_se=se,
                look_elsewhere_window_by_window=float(np.mean(mins_ind <= p_ind + 1e-15)))


def quantities(R):
    pc = round(100 * R['look_elsewhere'])
    se = R['look_elsewhere_se']
    stable = round(100 * (R['look_elsewhere'] - 2 * se)) == pc == round(100 * (R['look_elsewhere'] + 2 * se))
    p = R['p_whole_blocks']
    return [('named object: covering windows', '%d' % R['n_windows']),
            ('named object: their blocks', '%d' % R['n_blocks']),
            ('named object: windows at or above the trigger', '%d' % R['observed']),
            ('named object: expected from the control positions', '%.1f' % R['expected']),
            ('named object: P(count >= observed), whole blocks', '%.3f' % p if p >= 0.01 else '%.4f' % p),
            ('objects with covering windows', '%d' % R['n_objects']),
            ('look-elsewhere chance, per cent, whole blocks',
             '%d' % pc if stable else '%.1f' % (100 * R['look_elsewhere']))]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--data', default=os.path.join(HERE, '..'))
    ap.add_argument('--json', default=None)
    a = ap.parse_args()
    R = run(os.path.abspath(a.data))
    Q = quantities(R)
    for q, v in Q:
        print('  %-58s %s' % (q, v))
    if a.json:
        with open(a.json, 'w') as fh:
            json.dump(dict(results=[dict(quantity=q, printed=v) for q, v in Q], detail=R), fh, indent=1)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
