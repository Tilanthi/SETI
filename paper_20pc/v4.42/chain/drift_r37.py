#!/usr/bin/env python3
r"""Round 3720 (v4.37, r37-I/A2; DECISIONS D2, Claude C6 / C11, ChatGPT R1-2): the \Yb macros of r37-A2 -- what the
drift grid leaves (a quarter channel over the searched track), that the injections behind the class factor ALREADY
drew continuous drifts, the controlled dynamic-spectrum test (continuous / on-grid P90 = 1.000: NO factor applied),
the recovery fractions below and above EIRP90, and the class-factor treatment of the daggered systems.
r37-A2's a2_macros.py installed in the chain.

Reads: inject_trials_r30.json (this tree: the Class A injection trials behind the class factor, deposited as
sensitivity/injection_trials.csv), localnull_code/validate_tstar.py (the extraction code's DRIFT_STEP_DIV), the macro
layer, and the frozen r37-A2 records r37inputs/A2/*.json (computed on the SETI host from the search products and the
retained spectra, which this tree does not hold; scripts in r37inputs/A2/code/, run recipe run_hyd.sh):
  win49_meta.json     each injected window's search grid (drift step, ceiling, searched span) from its _result.json
  gridmismatch.json   the end-to-end grid mismatch in every Class A / B search product (a2_gridmismatch.py)
  gridsplit.json      the injected drifts against the grid (a2_gridsplit.py)
  dynfit_49.json, dynfit_extrap5.json   the paired dynamic-spectrum calibration (a2_dynsim.py, a2_dynfit.py)
  gridlogit.json      the post-hoc split of the deposited visibility trials (a2_gridlogit.py)
  recovery_vs_power.json   recovery fraction against power / EIRP90 (a2_recovery.py)
  systems_variants.json    per-system propagation and the daggered systems (a2_systems.py)
Writes numbers/survey_numbers_round3720.tex and drift_r37.json (per-trial grid offsets, deposited by zdeposit.py as
sensitivity/injection_grid_offsets.csv).

Recomputed HERE from this tree (not copied): the trial count, the distinct drifts, each trial's offset from the
nearest drift trial of its window's own grid and their median (asserted equal to gridsplit.json, B1-B3), and the
quarter channel itself = 1 / (2 DRIFT_STEP_DIV) (asserted equal to the measured min and max over every product, B4).

Assertions: B1-B4 as above; B5 no injected drift lies outside its window's grid range; B6 the dynamic-spectrum ratio
is consistent with 1 (|ratio - 1| < 3 sd) -- the premise of "no factor"; B7 the 57-system median and the count at
1e15 W of r37-A2's reproduction (V0) print as the chain's \EirpNinetySysMedA and \NSysEfifteen; B8 the daggered
systems' own/class ratios bracket 1 or lie within 0.8-1.25 (the dispersion the text applies to them); R1
\DriftGridFineHalf, \DriftGridCoarseHalf and \DriftGridSpanHalf (retired, v343_calc.py) are used by no v4.37 source.
"""
import json
import math
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROUND = 3720
OUT = os.path.join(HERE, 'numbers/survey_numbers_round%d.tex' % ROUND)
IN = os.path.join(HERE, 'r37inputs', 'A2')
L = lambda f: json.load(open(os.path.join(IN, f)))  # noqa: E731
gs, gm, dy, dx, gl, rc, sv, meta = (L('gridsplit.json'), L('gridmismatch.json'), L('dynfit_49.json'),
                                    L('dynfit_extrap5.json'), L('gridlogit.json'), L('recovery_vs_power.json'),
                                    L('systems_variants.json'), L('win49_meta.json'))
FAIL = []
M = {}


def ck(label, ok, detail=''):
    print('  %-72s %s  %s' % (label[:72], 'PASS' if ok else 'FAIL', detail))
    if not ok:
        FAIL.append(label.split()[0])


_LAYER = None


def tv(name):
    global _LAYER
    if _LAYER is None:
        _LAYER = {}
        pat = re.compile(r'\\(?:new|renew|provide)command\{\\([A-Za-z]+)\}\{((?:[^{}]|\{[^{}]*\})*)\}')
        for f in sorted(os.listdir(os.path.join(HERE, 'numbers'))):
            if f.startswith('survey_numbers') and f.endswith('.tex') and '_drive' not in f \
                    and 'round%d' % ROUND not in f and 'draft' not in f:
                for k, v in pat.findall(open(os.path.join(HERE, 'numbers', f), errors='ignore').read()):
                    if v:
                        _LAYER.setdefault(k, set()).add(v)
    vals = _LAYER.get(name, set())
    assert len(vals) == 1, ('macro %s defined %d times in the layer: %s' % (name, len(vals), sorted(vals)[:3]))
    return next(iter(vals))


def m(k, v, meaning=''):
    assert k.isalpha() and k.startswith('Yb') and k not in M, k
    M[k] = (v, meaning)


def thin(n):
    """integer with the paper's thin-space thousands separator for >= 10,000"""
    s = '%d' % n
    if n < 10000:
        return s
    out = ''
    while len(s) > 3:
        out = '\\,' + s[-3:] + out
        s = s[:-3]
    return s + out


def sci(x):
    e = int(math.floor(math.log10(x)))
    mant = round(x / 10 ** e, 1)
    if mant >= 10:
        mant, e = mant / 10, e + 1
    return r'%.1f\times10^{%d}' % (mant, e)


pct = lambda x: '%d' % round(100 * x)  # noqa: E731

# ---------------------------------------------------------------- the trials, recomputed from this tree
TR = json.load(open(os.path.join(HERE, 'inject_trials_r30.json')))
POS = TR['positive_control_amp']
rows, offs, outside = [], [], 0
for w in TR['windows']:
    g = meta[w['tag']]
    step, dmax = g['drift_step_Hz_s'], g['drift_max_Hz_s']
    grid = np.arange(-dmax, dmax + step, step)
    for i, t in enumerate(w['trials']):
        j = int(np.argmin(np.abs(grid - t['dr'])))
        off = abs(t['dr'] - grid[j]) / step
        inside = (t['dr'] >= -dmax - 1e-6) and (t['dr'] <= grid[-1] + 1e-6)
        outside += not inside
        rows.append(dict(window_tag=w['tag'], trial=i, amp_over_trigger=t['amp'], inj_drift_Hz_s=t['dr'],
                         drift_step_Hz_s=step, drift_max_Hz_s=dmax, nearest_trial_index=j,
                         nearest_trial_Hz_s=float(grid[j]), grid_offset_steps=float(off),
                         searched_span_s=g['time_span_s'], positive_control=(t['amp'] == POS)))
        if t['amp'] != POS:
            offs.append(off)
n_trials = len(rows)
# distinct at the precision the deposit prints them (sensitivity/injection_trials.csv, 4 decimals in Hz/s): the
# count a reader can verify.  At full precision all trials differ; the 30 coincidences at 4 decimals are trials of
# windows that share one random-number sequence (scaled by nearly equal drift ceilings) -- the 49 injected windows
# use N_SEQ distinct sequences of sub-channel phases (recorded in drift_r37.json; r37-I/A24 report, flag).
n_distinct = len({'%.4f' % t['inj_drift_Hz_s'] for t in rows})
n_distinct_full = len({t['inj_drift_Hz_s'] for t in rows})
N_SEQ = len({tuple(t['sub'] for t in w['trials']) for w in TR['windows']})
med = float(np.percentile(offs, 50))
ck('B1 trial count = r37-A2 (gridsplit n_trials)', n_trials == gs['n_trials'], '%d' % n_trials)
ck('B2 distinct injected drifts (deposit precision) = r37-A2', n_distinct == gs['n_unique_drifts'],
   '%d (full precision %d; %d random sequences over %d windows)' % (n_distinct, n_distinct_full, N_SEQ, len(TR['windows'])))
ck('B3 median grid offset (excl. positive control) = r37-A2', round(med, 4) == gs['m_quantiles']['p50'],
   '%.4f vs %s' % (med, gs['m_quantiles']['p50']))
ck('B5 no injected drift outside its window grid range', outside == 0 and gs['n_outside_grid_range'] == 0)
_VT = open(os.path.join(HERE, 'localnull_code', 'validate_tstar.py')).read()
DIV = float(re.search(r'^DRIFT_STEP_DIV\s*=\s*([0-9.]+)', _VT, re.M).group(1))
q = 0.5 / DIV
ck('B4 1/(2 DRIFT_STEP_DIV) = measured end-to-end mismatch in every A and B product (min = max)',
   all(abs(gm[c][k] - q) < 1e-12 for c in ('A', 'B') for k in ('e2e_mismatch_chan_min', 'e2e_mismatch_chan_max'))
   and gm['A']['n_tracks_longer_than_step_base'] == gm['B']['n_tracks_longer_than_step_base'] == 0,
   '%.4f channel' % q)

# ---------------------------------------------------------------- macros
m('YbGridEndChan', '%.2f' % q, 'channels a carrier midway between two drift trials moves from the nearer trial over the searched track')
m('YbGridNProdA', '%d' % gm['A']['n_matched_products'], 'Class A windows whose search product was checked')
m('YbGridNLonger', '%d' % (gm['A']['n_tracks_longer_than_step_base'] + gm['B']['n_tracks_longer_than_step_base']),
  'searched tracks longer than the time base of the drift step')
m('YbInjNTrial', thin(n_trials), 'Class A trials behind the class factor')
m('YbInjNDistinct', thin(n_distinct), 'distinct injected drift rates among them')
m('YbInjMedOffset', '%.2f' % med, 'median offset of an injected drift from the nearest trial, in trial steps')
r = dy['ratio_cont_over_grid']['k399_T0']
b = dy['boot_ratio_k399_T0']
ck('B6 dynamic-spectrum ratio consistent with 1 (no factor applied)', abs(r - 1) < 3 * b['sd'],
   '%.4f +- %.4f' % (r, b['sd']))
m('YbDynRatio', '%.3f' % r, 'P90(continuous)/P90(on-grid), paired, 49 windows')
m('YbDynRatioSig', '%.3f' % b['sd'], 'its by-window bootstrap sd')
m('YbDynRatioHi', '%.3f' % b['p97_5'], 'its upper 97.5 % bootstrap bound')
m('YbDynRatioMatched', '%.3f' % dy['ratio_cont_over_grid']['k399_T1'], 'same, recovery matched to the injected cell')
m('YbDynRatioOwnOne', '%.3f' % dy['byN_1']['own_T0']['ratio'], 'own response, no online averaging')
m('YbDynRatioOwnTwo', '%.3f' % dy['byN_2']['own_T0']['ratio'], 'own response, two-channel averaging')
m('YbDynRatioExtrapLo', '%.2f' % min(v['ratio'] for v in dx['per_window_k399'].values()), 'lowest ratio, extrapolated systems')
m('YbDynRatioExtrapHi', '%.2f' % max(v['ratio'] for v in dx['per_window_k399'].values()), 'highest ratio, extrapolated systems')
m('YbDynPninety', '%.2f' % dy['p90_grid_k399_T0'], 'class factor reproduced in the dynamic spectrum (on-grid arm)')
m('YbDynRhoOne', '%.2f' % (dy['byN_1']['own_T0']['grid'] / dy['byN_1']['k399_T0']['grid']), 'own/injected response N=1')
m('YbDynRhoTwo', '%.2f' % (dy['byN_2']['own_T0']['grid'] / dy['byN_2']['k399_T0']['grid']), 'own/injected response N=2')
_e = int(math.floor(math.log10(dy['null']['T0_rate'])))
m('YbDynNull', '%.1f\\times10^{%d}' % (dy['null']['T0_rate'] / 10 ** _e, _e), 'noise-only rate of the campaign rule')
v = gl['visibility_deposited']
m('YbVisMidFactor', '%.2f' % v['amp_factor_m05_vs_m0'], 'visibility trials: midway vs on-grid power factor (post hoc)')
m('YbVisContFactor', '%.2f' % v['amp_factor_continuous_vs_m0'], 'visibility trials: continuous vs on-grid')
m('YbVisZ', '%.1f' % abs(v['beta_z']), 'significance (sigma) of that dependence')
m('YbRecHalf', pct(rc['recovery_at']['0.5']), 'per cent recovered at half EIRP90')
m('YbRecTwoThirds', pct(rc['recovery_at']['0.67']), 'per cent recovered at two-thirds EIRP90')
m('YbRecOneHalf', '%.1f' % (100 * rc['recovery_at']['1.5']), 'per cent recovered at 1.5 x EIRP90')
m('YbRecTwo', pct(rc['recovery_at']['2.0']), 'per cent recovered at 2 x EIRP90')
m('YbPowFifty', '%.2f' % rc['power_for_50pct_over_EIRP90'], 'power (x EIRP90) recovered half the time')
m('YbRecWinLo', pct(rc['per_window_recovery_at_EIRP90']['min']), 'lowest per-window recovery at EIRP90 (per cent)')
m('YbRecWinHi', pct(rc['per_window_recovery_at_EIRP90']['max']), 'highest per-window recovery at EIRP90')
ck('B6b recovery rises with power and is 90 per cent at EIRP90 by construction',
   rc['recovery_at']['0.5'] < rc['recovery_at']['0.67'] < 0.9 < rc['recovery_at']['1.5'] <= rc['recovery_at']['2.0']
   and rc['power_for_50pct_over_EIRP90'] < 1)
V0, Vo = sv['V0'], sv['V_own']
m('YbSysMed', sci(V0['median_W']), 'median over 57 systems')
m('YbSysMedNonExtrap', sci(V0['median_nonextrap_W']), 'median over the 51 non-extrapolated systems')
m('YbSysNfifteen', '%d' % V0['n_le_1e15'], 'systems at or below 1e15 W')
m('YbSysNfifteenNonExtrap', '%d' % V0['n_le_1e15_nonextrap'], 'of which non-extrapolated')
m('YbOwnMed', sci(Vo['median_W']), 'median if injected windows used their own points')
m('YbOwnNfifteen', '%d' % Vo['n_le_1e15'], 'count at 1e15 W under that variant')
d = sv['dagger_systems']
lo = min(x['e90_own_bestwin'] / x['e90_class'] for x in d.values())
hi = max(x['e90_own_bestwin'] / x['e90_class'] for x in d.values())
m('YbDagLo', '%.2f' % lo, 'lowest own/class ratio of a daggered system')
m('YbDagHi', '%.2f' % hi, 'highest own/class ratio of a daggered system')
ck('B7 r37-A2 V0 median and count print as the chain \\EirpNinetySysMedA, \\NSysEfifteen',
   M['YbSysMed'][0] == tv('EirpNinetySysMedA') and M['YbSysNfifteen'][0] == tv('NSysEfifteen')
   and V0['n_sys'] == 57 and V0['n_nonextrap'] == 51,
   '%s / %s' % (M['YbSysMed'][0], M['YbSysNfifteen'][0]))
ck('B8 daggered own/class ratios within 0.8-1.25', 0.8 <= lo <= hi <= 1.25, '%.3f-%.3f' % (lo, hi))

# ---------------------------------------------------------------- R1 retired drift-grid macros
SRC = [os.path.join(HERE, 'technosignatures_40pc_v4.42.tex')] + sorted(
    os.path.join(HERE, 'sections42', f) for f in os.listdir(os.path.join(HERE, 'sections42')) if f.endswith('.tex'))
hits = [os.path.basename(f) + ':' + str(i) for f in SRC for i, line in enumerate(open(f, errors='ignore'), 1)
        if re.search(r'\\DriftGrid(Fine|Coarse|Span)Half(?![A-Za-z])', re.sub(r'(?<!\\)%.*', '', line))]
ck('R1 \\DriftGridFineHalf / CoarseHalf / SpanHalf (retired) used by no v4.37 source', not hits, ' '.join(hits[:4]))

# r37-I round 3 (E2 R1-2/m6 text): the recovery rule's tolerance, from the code that scored the class-factor
# injections -- campaign_p90_r7.py score_pass: a tone counts as recovered if T >= 5 anywhere within TOL_CHAN channels
# (plus the drift times any dropped leading time) of its injected start frequency, at any trial drift.
import tarfile as _tf
with _tf.open(os.path.join(HERE, 'r30inputs', '20261104', 'pipeline.tar')) as _T:
    _cp = _T.extractfile('injection/campaign_p90_r7.py').read().decode()
_tm = re.search(r"^TOL_CHAN\s*=\s*int\(os\.environ\.get\('P90R7_TOL_CHAN',\s*(\d+)\)\)", _cp, re.M)
_tol = int(_tm.group(1)) if _tm else -1
_WORD = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine'}
ck('R2 the recovery tolerance is read from the scoring code (TOL_CHAN default) and score_pass uses it',
   _tol in _WORD and 'def score_pass(npz_path, inj, result, tol_chan=TOL_CHAN)' in _cp
   and 'tol_hz = tol_chan * df' in _cp, 'TOL_CHAN %d' % _tol)
if _tol in _WORD:
    m('YbRecTolChanWord', _WORD[_tol], 'channels either side of the injected start frequency within which a recovery counts (campaign_p90_r7.py TOL_CHAN)')

if FAIL:
    raise SystemExit('drift_r37: FAIL %s' % FAIL)
with open(OUT, 'w') as fh:
    fh.write('%% GENERATED by drift_r37.py (round %d) -- do not hand-edit.\n' % ROUND)
    for k in sorted(M):
        fh.write('\\newcommand{\\%s}{%s}\n' % (k, M[k][0]))
json.dump(dict(_doc='r37-I/A2 drift_r37.py: per-trial offset of each injected drift (inject_trials_r30.json) from the '
                    'nearest trial of its window\'s own drift grid (r37inputs/A2/win49_meta.json); deposited as '
                    'sensitivity/injection_grid_offsets.csv',
               divisor=DIV, quarter_channel=q, n_trials=n_trials, n_distinct_4dp=n_distinct, n_distinct_full=n_distinct_full,
               n_random_sequences=N_SEQ, n_windows=len(TR['windows']), median_offset=med,
               trials=rows), open(os.path.join(HERE, 'drift_r37.json'), 'w'))
print('drift_r37: %d macros -> %s; drift_r37.json (%d trials)' % (len(M), os.path.basename(OUT), n_trials))
