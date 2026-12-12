#!/usr/bin/env python3
r"""Round 3740 (v4.37, r37-I/A24; DECISIONS D4): the \Yd macros of r37-A4 -- visibility compactness, the six weaker
cells and the counting-rule grid, the ten-noisiest-windows comparison, the interference / coincidence tests -- plus
Table 5 (tab_chance_v437.tex, every probability reading) and Table 6 (tab_sixcells_v437.tex, the six weaker cells).
r37-A4's make_macros_A4.py installed in the chain.

Reads: vis_r37.json (vis_r37.py), anycellgrid_r37.json (anycellgrid_r37.py), coinc_r37.json (coinc_r37.py),
chancegrid_r34.json, bkg_r28.json, rfi_v399.json, the macro layer (numbers/*.tex), and the frozen r37-A4 record of the
six weaker cells r37inputs/A4/six_cells_A4.json (made on the SETI host from each window's own search product and the
retained drift profiles; r37inputs/A4/code/six_cells_A4.py + dump_secondaries.py).
Writes numbers/survey_numbers_round3740.tex, tab_chance_v437.tex, tab_sixcells_v437.tex, rulegrid_r37.json.

Where an r37-A4 number is a quantity the chain already prints, the value is READ from the chain and the macro is
asserted equal to the chain macro (D1-D14 below), never printed as a second derivation.
Not generated (DECISIONS D4 drops the sentence): r37-A4's \YdRfiGreedyObs/Exp/P -- the greedy 569/554/0.14
reproduction of the v4.36 "569 against 550 (p = 0.1)"; coinc_r37.py keeps the reproduction as a check (C1), and R1
below asserts that no v4.37 source uses the macros of that sentence (\RfiOccObs, \RfiOccNull, \RfiOccNullSd,
\RfiOccZ, \RfiOccP, \RfiOccExcessPct).

Assertions: D1-D14 chain equalities; T1 the six cells of the frozen record are anycell_r36's own counted secondary
cells (block and frequency); T2 the eight dagger rows of Table 5 print, by macro, the eight entries of the rule grid
(each printed value is the grid value to its printed precision) and \YdGridMinP / \YdGridBonf are their minimum and
x8; T3 every macro Table 5 prints is defined in the macro layer or here; R1 retired-sentence macros unused;
X1 cross-part twins: \YbSysMed / \YbSysMedNonExtrap (round 3720) print as A3's \YcSysMedFiftySeven /
\YcSysMedFiftyOne (round 3730) and \EirpNinetySysMedA (skipped, with a printed SKIP, where round 3730 is absent).
"""
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROUND = 3740
OUT = os.path.join(HERE, 'numbers/survey_numbers_round%d.tex' % ROUND)
J = lambda p: json.load(open(os.path.join(HERE, p)))  # noqa: E731
VIS, GR, CO = J('vis_r37.json'), J('anycellgrid_r37.json'), J('coinc_r37.json')
CG, BK, RF = J('chancegrid_r34.json'), J('bkg_r28.json'), J('rfi_v399.json')
SIX = J('r37inputs/A4/six_cells_A4.json')
FAIL = []
M = {}


def ck(label, ok, detail=''):
    print('  %-72s %s  %s' % (label[:72], 'PASS' if ok else 'FAIL', detail))
    if not ok:
        FAIL.append(label.split()[0])


_LAYER = None


def tv(name):
    """the value of \\name in the macro layer (every numbers/survey_numbers_round*.tex but this round's)."""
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
    assert k.startswith('Yd') and k.isalpha() and k not in M, k
    M[k] = (v, meaning)


def chain_eq(label, ours, name):
    ck(label, ours == tv(name), '%s = \\%s %s' % (ours, name, tv(name)))


f2 = lambda x: '%.2f' % x  # noqa: E731


def sci(x, nd=0):
    e = int(np.floor(np.log10(abs(x))))
    mant = round(x / 10 ** e, nd)
    if mant >= 10:
        mant, e = mant / 10, e + 1
    return ('%.*f\\times10^{%d}' % (nd, mant, e))


# ---------------------------------------------------------------- Part 1: compactness
S, rows = VIS['summary'], VIS['rows']
P = [r for r in rows if r.get('positive_response')]
b5 = S['inj_bins']['4.5-6']
m('YdVisNFit', '%d' % S['n_fitted'], 'census crossings with a visibility fit')
m('YdVisNPass', '%d' % S['n_pass'], 'positive visibility response at the tested stellar coordinate')
m('YdVisNCompact', '%d' % S['n_compact'], 'passes as compact as an injected point source (rho >= 5th percentile)')
m('YdVisNWeak', '%d' % S['n_weaker'], 'passes weaker than a point source')
m('YdVisNPassUn', '%d' % S['n_pass_unattr'], 'unattributed passes')
# r38-I (review E2 m9): the denominator of \\YdVisNPassUn -- unattributed crossings with a visibility fit (localised or
# not; 'no fit' and 'untested' have none), asserted to close on the census count of fits
_fit = [r for r in rows if r['fit_status'] in ('localised', 'not localised')]
assert len(_fit) == S['n_fitted'], (len(_fit), S['n_fitted'])
m('YdVisNFitUn', '%d' % sum(1 for r in _fit if not r['attributed']), 'unattributed crossings with a visibility fit')
m('YdVisNCompactUn', '%d' % S['n_compact_unattr'], 'unattributed compact passes')
m('YdVisNWeakUn', '%d' % S['n_weaker_unattr'], 'unattributed weaker passes')
m('YdVisNResolved', '%d' % S['n_resolved'], 'passes with rho < 0.5 (clearly resolved)')
m('YdVisInjN', '%d' % b5['n'], 'injected Class A point sources with recovered T* in [4.5, 6)')
m('YdVisInjReMean', f2(b5['re_mean']), 'their mean Re/sigma')
m('YdVisInjReSd', f2(b5['re_sd']), 'their sd of Re/sigma')
m('YdVisRhoInjMed', f2(b5['rho_p'][2]), 'median rho of those injections')
m('YdVisRhoInjLo', f2(b5['rho_p'][0]), '5th percentile of rho: the compactness cut')
m('YdVisRhoInjHi', f2(b5['rho_p'][4]), '95th percentile of rho')
m('YdVisNCompactLoose', '%d' % S['n_compact_p2_5'], 'compact count with the 2.5th-percentile cut')
m('YdVisNCompactStrict', '%d' % S['n_compact_p10'], 'compact count with the 10th-percentile cut')
m('YdVisRhoObsMed', f2(S['rho_obs_low_median']), 'median rho of the %d passes with T* < 6' % S['n_low_pass'])
m('YdVisRhoKsP', sci(S['rho_ks_p']), 'KS p, those passes vs injected rho')
chain_eq('D1 \\YdVisNFit = census fitted (counts_r15)', M['YdVisNFit'][0], 'CsNVisFit')
chain_eq('D2 \\YdVisNPass = census positive responses (counts_r15)', M['YdVisNPass'][0], 'CsNVisLocal')
chain_eq('D3 \\YdVisInjReMean = the printed 6.58 (sens record)', M['YdVisInjReMean'][0], 'TwReInjMean')
chain_eq('D4 \\YdVisInjReSd = the printed 1.97', M['YdVisInjReSd'][0], 'TwReInjSd')
v = [r for r in rows if r['star'] == '61 Vir' and abs(r['f_topo_GHz'] - 346.313811) < 1e-5]
assert len(v) == 1, '61 Vir field leader row not found once'
v = v[0]
m('YdVirRe', f2(v['re_sigma']), '61 Vir field leader Re/sigma')
m('YdVirIm', ('$-%s$' % f2(-v['im_sigma'])) if v['im_sigma'] < 0 else f2(v['im_sigma']),
  '61 Vir Im/sigma (negative values in the paper\'s $-x$ macro convention)')
m('YdVirT', f2(v['tstar']), '61 Vir T*')
m('YdVirRho', f2(v['rho']), '61 Vir rho')
m('YdVirReExp', '%.1f' % v['re_expected_p50'], '61 Vir: median Re/sigma of a point source of its T*')
m('YdVirReExpLo', '%.1f' % v['re_expected_p05'], '61 Vir: its 5th percentile')
m('YdVirReExpHi', '%.1f' % v['re_expected_p95'], '61 Vir: its 95th percentile')
lupall = sorted([r for r in rows if 'J1537' in r['star'] and r.get('positive_response')], key=lambda r: r['f_topo_GHz'])
lup = [r for r in lupall if not r['attributed']]
m('YdLupNCompact', '%d' % sum(r['compact'] for r in lup), 'Lupus star: unattributed compact')
m('YdLupNWeak', '%d' % sum(not r['compact'] for r in lup), 'Lupus star: unattributed weaker')
m('YdLupRhoLo', f2(min(r['rho'] for r in lup)), 'Lupus star: lowest rho')
m('YdLupRhoHi', f2(max(r['rho'] for r in lup)), 'Lupus star: highest rho')
ck('D5 Lupus star: 5 positive responses (4 unattributed + CO(2-1))', len(lupall) == 5 and len(lup) == 4,
   '%d/%d' % (len(lupall), len(lup)))
for L, r in zip('ABCDE', lupall):   # for Table 8 (tab_lupus_v437, built by the A5 part by macro name)
    m('YdLupFreq' + L, '%.4f' % r['f_topo_GHz'], 'Lupus star crossing %s: sky frequency (GHz), row key of Table 8' % L)
    m('YdLupRho' + L, f2(r['rho']), 'Lupus star crossing %s: Re/sigma / T*' % L)
    m('YdLupCompact' + L, 'yes' if r['compact'] else 'no', 'Lupus star crossing %s: compact?' % L)
h = [r for r in P if r['star'] == 'HD 48370']
assert len(h) == 1
m('YdHdRho', f2(h[0]['rho']), 'HD 48370 CO(2-1) rho')
m('YdHdReExp', '%.0f' % h[0]['re_expected_p50'], 'HD 48370: Re/sigma a point source of its T* would give')
bp = [r for r in P if r['star'] == 'bet Pic']
m('YdBpNPass', '%d' % len(bp), 'beta Pic CO passes')
m('YdBpNCompact', '%d' % sum(r['compact'] for r in bp), 'beta Pic compact (CO(2-1))')
m('YdBpNWeak', '%d' % sum(not r['compact'] for r in bp), 'beta Pic weaker (CO(1-0))')
chain_eq('D6 \\YdBpNPass = beta Pic positive responses (anycell_r36)', M['YdBpNPass'][0], 'AcBpNLocal')

# ---------------------------------------------------------------- Part 2: six cells and the rule grid
A, N = GR['withSO'], GR['noSO']
cells = sorted((c[1], round(c[2], 4)) for c in A['sec_cells'])
six = sorted((x['eb'], round(x['f_topo_GHz'], 4)) for x in SIX)
ck('T1 the six frozen cells are anycell_r36\'s counted secondary cells', cells == six, str(six))
m('YdSixN', '%d' % len(SIX), 'unattributed, unscreened weaker cells at the stars')
m('YdSixWithUnPrim', '%d' % sum(x['primary_status'].startswith('unattributed') for x in SIX),
  'in a window whose primary crossing is unattributed')
m('YdSixLineWin', '%d' % sum(x['primary_status'].startswith('attributed') for x in SIX),
  'in a window whose primary is an attributed line')
m('YdSixHD', '%d' % sum(x['star'].replace(' ', '') == 'HD14055' for x in SIX), 'toward HD 14055')
m('YdSixLup', '%d' % sum('J1537' in x['star'] for x in SIX), 'toward the Lupus star')
m('YdSixOffChLo', '%d' % min(abs(x['offset_chan']) for x in SIX), 'smallest channel offset from the primary')
m('YdSixOffChHi', '%d' % max(abs(x['offset_chan']) for x in SIX), 'largest channel offset')
m('YdSixExcHi', '%.0f' % max(x['primary_track_excursion_chan'] for x in SIX), 'largest primary-track excursion')
m('YdSixSame', '%d' % sum(x['tracks_overlap_in_channel'] for x in SIX), 'secondaries overlapping the primary track')
m('YdSixAdjTrial', '%d' % sum(abs(x['offset_trials']) <= 1 for x in SIX), 'secondaries within one drift trial')
chain_eq('D7 \\YdSixN = anycell_r36 star secondary cells', M['YdSixN'][0], 'AcStarSecN')
ck('D8 \\YdSixLineWin = anycell_r36 window extras', M['YdSixLineWin'][0] == tv('AcStarWinX') == '%d' % A['star_win_extra'])
m('YdCellObs', '%d' % A['cell']['obs'], 'every-cell rule, adopted mask: observed')
m('YdCellExp', '%.1f' % A['cell']['exp'], 'every-cell rule, adopted mask: expected')
m('YdCellP', '%.3f' % A['cell']['p'], 'every-cell rule, adopted mask: P')
m('YdSecP', '%.4f' % A['sec_p'], 'weaker cells alone: P')
m('YdSecExp', '%.1f' % A['sec_exp'], 'weaker cells alone: expected')
for nm, ch in (('YdCellObs', 'AcObsCell'), ('YdCellExp', 'AcExpCell'), ('YdCellP', 'AcProbCell'),
               ('YdSecP', 'AcProbSec'), ('YdSecExp', 'AcSecExp')):
    chain_eq('D9 \\%s = \\%s (anycell_r36)' % (nm, ch), M[nm][0], ch)
m('YdCellNoSOObs', '%d' % N['cell']['obs'], 'every-cell rule, no SO: observed')
m('YdCellNoSOExp', '%.1f' % N['cell']['exp'], 'every-cell rule, no SO: expected')
m('YdCellNoSOP', '%.3f' % N['cell']['p'], 'every-cell rule, no SO: P')
m('YdWinNoSOObs', '%d' % N['win']['obs'], 'any-cell rule, no SO: observed')
m('YdWinNoSOExp', '%.1f' % N['win']['exp'], 'any-cell rule, no SO: expected')
m('YdWinNoSOP', '%.3f' % N['win']['p'], 'any-cell rule, no SO: P')
m('YdSecNoSOExp', '%.1f' % N['sec_exp'], 'weaker cells alone, no SO: expected (observed %d)' % N['sec_obs'])
m('YdSecNoSOP', '%.4f' % N['sec_p'], 'weaker cells alone, no SO: P')
C = CG['cells']
ck('D10 anycellgrid adopted / no-SO primary = chancegrid_r34 WS_1 / WO_1',
   abs(C['WS_1']['p'] - A['primary_p']) < 1e-12 and abs(C['WO_1']['p'] - N['primary_p']) < 1e-12
   and C['WS_1']['obs'] == A['primary_obs'] and C['WO_1']['obs'] == N['primary_obs'])
# the grid: (label, rule, field, mask) -> (p, obs, exp, macro triple printed in Table 5)
GRID = [
    ('largest cell | whole beam | with SO', C['WS_1'], ('CeObs', 'CeExp', 'CeProbNull')),
    ('largest cell | whole beam | without SO', C['WO_1'], ('MkNoSOObs', 'MkNoSOExp', 'MkNoSOProb')),
    ('largest cell | nearest field | with SO', C['NS_1'], ('FrNarrowObs', 'FrNarrowExp', 'FrNarrowProb')),
    ('largest cell | nearest field | without SO', C['NO_1'], ('CgObsNO', 'CgExpNO', 'CgMinProb')),
    ('any cell, by window | whole beam | with SO', A['win'], ('AcObsWin', 'AcExpWin', 'AcProbWin')),
    ('any cell, by window | whole beam | without SO', N['win'], ('YdWinNoSOObs', 'YdWinNoSOExp', 'YdWinNoSOP')),
    ('every cell | whole beam | with SO', A['cell'], ('YdCellObs', 'YdCellExp', 'YdCellP')),
    ('every cell | whole beam | without SO', N['cell'], ('YdCellNoSOObs', 'YdCellNoSOExp', 'YdCellNoSOP'))]
kmin, gmin, _ = min(GRID, key=lambda g: g[1]['p'])
pmin = gmin['p']
m('YdGridN', '%d' % len(GRID), 'rule x field x mask combinations that can be computed')
m('YdGridMinP', '%.3f' % pmin, 'smallest P of the grid (%s)' % kmin)
m('YdGridBonf', '%.2f' % min(1, len(GRID) * pmin), 'Bonferroni over the %d combinations' % len(GRID))
m('YdRuleBonf', '%.2f' % min(1, 3 * A['cell']['p']), 'every-cell P x 3 for the three rules alone')
chain_eq('D11 \\YdRuleBonf = \\AcProbCellThree (v4.36 x3 product)', M['YdRuleBonf'][0], 'AcProbCellThree')


def val(name):
    return M[name][0] if name in M else tv(name)


def agrees(printed, x):
    """printed decimal string agrees with x to its printed precision (half a unit in the last place)"""
    s = printed.strip('$')
    d = len(s.split('.')[1]) if '.' in s else 0
    return abs(float(s) - x) <= 0.5 * 10 ** -d + 1e-12


t2 = True
for lab, g, (mo, me, mp) in GRID:
    ok = val(mo) == '%d' % g['obs'] and agrees(val(me), g['exp']) and agrees(val(mp), g['p'])
    t2 &= ok
    print('      %-46s %s %s %s  grid %d %.3f %.4f %s' % (lab, val(mo), val(me), val(mp), g['obs'], g['exp'], g['p'],
                                                       'ok' if ok else 'MISMATCH'))
t2 &= M['YdGridMinP'][0] == '%.3f' % min(g['p'] for _, g, _ in GRID)
ck('T2 Table 5 dagger rows print the 8 grid entries; min and x8 are theirs', t2,
   'min %s (%s) x%d -> %s' % (M['YdGridMinP'][0], kmin, len(GRID), M['YdGridBonf'][0]))
d10 = BK['drop_top_windows']['10']
m('YdDropTenIn', '%d' % (BK['whole']['obs'] - d10['obs']), 'unattributed crossings inside the ten noisiest windows')
m('YdDropTenP', '%.2f' % d10['p_ge'], 'P(>= obs) over the remaining windows')
chain_eq('D12 \\YdDropTenP = \\BgDropTenP (bkg_r28)', M['YdDropTenP'][0], 'BgDropTenP')
ck('D12b ten-noisiest: obs unchanged = \\BgDropTenObs = \\CeObs', '%d' % d10['obs'] == tv('BgDropTenObs') == tv('CeObs'))

# ---------------------------------------------------------------- Part 3: interference
pop, pa = CO['population'], CO['pairs_all_windows']
m('YdRfiNWin', '%d' % pop['n_windows'], 'windows whose peaks enter the all-window coincidence count')
m('YdRfiNStars', '%d' % pop['n_stars'], 'stars they belong to')
m('YdRfiNCoarse', '%d' % pop['n_class_B'], 'of them coarse windows')
m('YdRfiMedSnr', '%.1f' % pop['median_peak_snr'], 'median peak statistic of those windows')
m('YdRfiNTrig', '%d' % pop['n_peak_ge_5'], 'windows whose peak reaches the trigger')
for nm, ch in (('YdRfiNWin', 'RfiOccNWin'), ('YdRfiNStars', 'RfiOccNStars'), ('YdRfiNCoarse', 'RfiOccNCoarseDerived'),
               ('YdRfiMedSnr', 'RfiOccMedSnr'), ('YdRfiNTrig', 'RfiOccSigN')):
    chain_eq('D13 \\%s = \\%s (freqocc_v405)' % (nm, ch), M[nm][0], ch)
m('YdRfiPairObs', '%d' % pa['observed'], 'all-window peaks: unordered cross-star pairs within 5 MHz')
m('YdRfiPairExp', '%.0f' % pa['null_mean'], 'their null mean')
nd = int(tv('RfiOccNDraw'))
ck('D13b no null draw reaches the observed pair count (so P < 1/NDRAW)', pa['p_ge_obs'] == 0.0, 'NDRAW %d' % nd)
m('YdRfiPairP', '<%s' % ('%.1g' % (1.0 / nd) if '%.1g' % (1.0 / nd) == '%.4f' % (1.0 / nd) else '%.4f' % (1.0 / nd)),
  'their p (0 of %d draws)' % nd)
c30, c28 = CO['candidates_30'], CO['candidates_28']
m('YdCoNEv', '%d' % c30['n_events'], 'unattributed crossings in the candidate test')
m('YdCoNStars', '%d' % c30['n_stars'], 'stars they lie toward')
m('YdCoNPairs', '%d' % c30['n_cross_star_pairs'], 'eligible unordered cross-star pairs')
m('YdCoNPairsOv', '%d' % c30['n_cross_star_pairs_windows_overlap'], 'of them whose windows can coincide')
m('YdCoObs', '%d' % c30['observed'], 'observed cross-star pairs within 5 MHz')
m('YdCoExp', '%.2f' % c30['null_mean'], 'expected under the own-window redraw')
m('YdCoP', '%.2f' % c30['p_ge_obs'], 'P(>= observed)')
m('YdCoCenExp', '%.2f' % c28['null_mean'], 'main sample only: expected (observed %d)' % c28['observed'])
ck('D14 candidate test population = \\CeObs main-sample + 2 later archival', c28['n_events'] == int(tv('CeObs'))
   and c30['n_events'] - c28['n_events'] == int(tv('CeNTailCross')), '%d + %d' % (c28['n_events'], c30['n_events'] - c28['n_events']))
U = VIS['unattributed']
fr = [(u['f_topo_GHz'] - min(u['flo_GHz'], u['fhi_GHz'])) / abs(u['fhi_GHz'] - u['flo_GHz']) for u in U]
m('YdFracMedWin', '%.2f' % RF['frac_median'], 'median fractional position of the catalogue-window peaks')
m('YdFracKsP', '%.2f' % RF['frac_ks_p'], 'KS p of those positions against uniform')
chain_eq('D15 \\YdFracMedWin = \\RfiFracMed (rfi_v399)', M['YdFracMedWin'][0], 'RfiFracMed')
chain_eq('D15b \\YdFracKsP = \\RfiFracKsP (rfi_v399)', M['YdFracKsP'][0], 'RfiFracKsP')
m('YdFracMedCand', '%.2f' % float(np.median(fr)), 'median fractional position of the 30 unattributed crossings')
m('YdFracCandLo', '%.2f' % min(fr), 'smallest such position')
m('YdFracCandHi', '%.2f' % max(fr), 'largest such position')

# ---------------------------------------------------------------- X1: cross-part twins (r37 A2 vs A3)
# \YbSysMed(NonExtrap) (round 3720, A2's reproduction) and A3's \YcSysMedFiftySeven / \YcSysMedFiftyOne (round 3730,
# which runs before this round) are the same quantity: once both rounds are in the tree they must print alike.
_pat = re.compile(r'\\newcommand\{\\([A-Za-z]+)\}\{((?:[^{}]|\{[^{}]*\})*)\}')
_lay = {}
for _f in ('3720', '3730'):
    _p = os.path.join(HERE, 'numbers/survey_numbers_round%s.tex' % _f)
    if os.path.exists(_p):
        _lay.update(dict(_pat.findall(open(_p).read())))
for _a, _bs in (('YbSysMedNonExtrap', ('YcSysMedFiftyOne',)), ('YbSysMed', ('YcSysMedFiftySeven', 'EirpNinetySysMedA'))):
    _have = [b for b in _bs if b in _lay or b.startswith('Eirp')]
    _vals = [_lay.get(b) if b in _lay else tv(b) for b in _have]
    if _a in _lay and _have:
        ck('X1 \\%s = %s' % (_a, ' = '.join('\\' + b for b in _have)), all(v == _lay[_a] for v in _vals),
           '%s vs %s' % (_lay[_a], _vals))
    if not any(b in _lay for b in _bs if not b.startswith('Eirp')):
        print('  X1 %s: SKIP (round 3730 not in this tree)' % _a)

# ---------------------------------------------------------------- R1: the retired sentence is not printed
SRC = [os.path.join(HERE, 'technosignatures_40pc_v4.42.tex')] + sorted(
    os.path.join(HERE, 'sections42', f) for f in os.listdir(os.path.join(HERE, 'sections42')) if f.endswith('.tex'))
RET = ('RfiOccObs', 'RfiOccNull', 'RfiOccNullSd', 'RfiOccZ', 'RfiOccP', 'RfiOccExcessPct')
hits = []
for f in SRC:
    for i, line in enumerate(open(f, errors='ignore'), 1):
        code = re.sub(r'(?<!\\)%.*', '', line)
        for nm in RET:
            if re.search(r'\\%s(?![A-Za-z])' % nm, code):
                hits.append('%s:%d \\%s' % (os.path.basename(f), i, nm))
ck('R1 the greedy 569/550 statistic (D4: dropped) is used by no v4.37 source', not hits, '; '.join(hits[:4]))

# ---------------------------------------------------------------- Table 6: the six weaker cells
NAME = {'61 Vir': '61~Vir', 'HD 10647': 'HD~10647', 'bet Pic': '$\\beta$~Pic', 'HD161868': 'HD~161868',
        'HD14055': 'HD~14055'}
mn = lambda s: s.replace('-', '$-$')  # noqa: E731
T6 = ['% GENERATED by yd_r37.py (round 3740) -- do not hand-edit.  Rows: r37inputs/A4/six_cells_A4.json (T1).',
      '\\begin{tabular}{@{}lllrrrrrrllr@{}}', '\\hline',
      'Star & Block & Array & $\\nu_{\\rm sky}$ & $\\nu_\\star$ & $T_\\star$ & Drift & $\\Delta$ch & $\\Delta$trials & Primary'
      ' & Nearest transition & $\\Delta v$ \\\\',
      ' & & & GHz & GHz & & Hz\\,s$^{-1}$ & & & & & km\\,s$^{-1}$ \\\\', '\\hline']
#: r38-I (plan A3(5)/A8, Part B.5 "T7 keep + nearest transition column"): the nearest transition of a common species in
#: the full CDMS/JPL catalogue, by macro name (lines_r38.py round 3820, \\ZbCellSmallMol/Dv A-F, rows in the order of
#: r37inputs/A4/six_cells_A4.json, the order used here).
#: r37-F2a (E2 m12): the array of each cell's block (archive_meta_v381.json), because Sec. 4.2 relies on it
_META6 = json.load(open(os.path.join(HERE, 'archive_meta_v381.json')))['ebs']
#: r38-I round 3 (review E3 M1): an attributed primary is named by the line the LEDGER attributes it to, with its
#: stellar-frame offset (HD 161868's primary is SO(2_3-2_1) at -48 km/s, not the CO(3-2) the weaker cell lies near)
_LED6 = json.load(open(os.path.join(HERE, 'ledger.json')))['rows']


def _primrow(x):
    r = [q for q in _LED6 if q['eb'] == x['eb'] and abs(float(q['freq']) - float(x['primary_f_topo_GHz'])) < 1e-4]
    assert len(r) == 1 and r[0]['attributed'] and r[0]['line_tex'], (x['eb'], len(r))
    return r[0]


def _dv0(v):
    t = '%+.0f' % v
    return '0' if t in ('+0', '-0') else mn(t)


def _primline(x):
    r = _primrow(x)
    return '%s, %s' % (r['line_tex'], _dv0(r['dv_stellar']))


for _x in SIX:
    if not _x['primary_status'].startswith('unattr'):
        _tag = {'HD161868': 'Hd', 'bet Pic': 'Bp'}[_x['star']]
        m('YdPrimLine' + _tag, _primrow(_x)['line_tex'], 'weaker-cell window of %s: the masked line its primary crossing is attributed to' % _x['star'])
        m('YdPrimDv' + _tag, _dv0(_primrow(_x)['dv_stellar']), 'that primary: offset from the line, km/s (star frame)')
for x in SIX:
    assert x['star'] in NAME, x['star']
    _L6 = 'ABCDEF'[SIX.index(x)]
    T6.append('%s & %s & %s & %.4f & %.4f & %.2f & %s & %s & %s & %s & \\ZbCellSmallMol%s & \\ZbCellSmallDv%s \\\\' % (
        NAME[x['star']], x['eb'].split('_')[-1], _META6[x['eb']]['array'].replace('m', '\\,m'), x['f_topo_GHz'], x['f_star_GHz'], x['T'], mn('%+.0f' % x['drift_Hz_s']),
        mn('%+d' % x['offset_chan']), mn('%+d' % x['offset_trials']),
        'unattributed' if x['primary_status'].startswith('unattr') else _primline(x), _L6, _L6))
# r41-F1 (A1) / r41-I: the secondary peak found by the re-extractions at the star (counted in \QaObs through
#   t1d_basis_r39.reext_new_weaker): the Lupus star's 7 m block X8392 (r41inputs/F1/reext_weaker_F1.json, made by
#   r41inputs/F1/f1_seventh_cell.py from the R1 products); its nearest common transition is lines_r38.py's row G
_RX = json.load(open(os.path.join(HERE, 'r41inputs', 'F1', 'reext_weaker_F1.json')))
# r42-I: secondary peaks found in the WP-A3 windows read at the star are not in this (unprinted) table; they are in the
#   candidate table (s3_r42, block S) and counted in \QaObs
_A3W = sum(len((r['weaker_unattributed'] or '').split()) for r in __import__('csv').DictReader(open(os.path.join(HERE, 'r42inputs', 'P1', 'reext_windows_r42.csv')))) if os.path.exists(os.path.join(HERE, 'r42inputs', 'P1', 'reext_windows_r42.csv')) else 0
# r42-I: \QaObs is rewritten later in the make (t1_wc_r39): accept it with or without the A3 secondary peaks
assert int(tv('QaObs')) - len(SIX) in (len(_RX), len(_RX) + _A3W), ('secondary peaks: Table 5 rows vs \\QaObs', len(SIX), len(_RX), _A3W, tv('QaObs'))
for _L, x in zip('GHIJ', _RX):
    assert x['primary_attributed'], x
    T6.append('%s & %s & %s & %.4f & %.4f & %.2f & %s & %s & %s & %s & \\ZbCellSmallMol%s & \\ZbCellSmallDv%s \\\\' % (
        'Lupus star', x['eb'].split('_')[-1], _META6[x['eb']]['array'].replace('m', '\\,m'), x['f_topo_GHz'],
        x['f_star_GHz'], x['T'], mn('%+.0f' % x['drift_Hz_s']), mn('%+d' % x['offset_chan']), mn('%+d' % x['offset_trials']),
        'CO($2$--$1$), %s' % _dv0(299792.458 * (x['primary_f_star_GHz'] - 230.538) / 230.538), _L, _L))
T6 += ['\\hline', '\\end{tabular}']

# ---------------------------------------------------------------- Table 5: every probability reading
DAG = '$^\\dagger$'
T5ROWS = [
    ('Largest cell (adopted)' + DAG, 'whole beam', 'with SO', 'CeObs', 'CeExp', 'CeProbNull'),
    ('\\quad share of masked maxima pooled over windows', 'whole beam', 'with SO', 'CeObs', 'CeExpPool', 'CeProbNullPool'),
    ('\\quad stellar rate $\\times\\CeNear$', 'whole beam', 'with SO', 'CeObs', 'CeExpNear', 'CeProbNear'),
    # r37-F2a (E2 M1(a)): the same reading for the windows of each array alone (f2a_r37.py, round 3780)
    ('\\quad 7\\,m windows only', 'whole beam', 'with SO', 'FhSevPrimObs', 'FhSevPrimExp', 'FhSevPrimP'),
    ('\\quad 12\\,m windows only', 'whole beam', 'with SO', 'FhTwlPrimObs', 'FhTwlPrimExp', 'FhTwlPrimP'),
    ('Largest cell' + DAG, 'whole beam', 'without SO') + GRID[1][2],
    ('Largest cell' + DAG, 'nearest field', 'with SO') + GRID[2][2],
    ('Largest cell' + DAG, 'nearest field', 'without SO') + GRID[3][2],
    ('Any cell' + DAG, 'whole beam', 'with SO') + GRID[4][2],
    ('Any cell' + DAG, 'whole beam', 'without SO') + GRID[5][2],
    ('Every cell' + DAG, 'whole beam', 'with SO') + GRID[6][2],
    ('\\quad stellar rate $\\times\\CeNear$', 'whole beam', 'with SO', 'YdCellObs', 'AcExpCellNear', 'AcProbCellNear'),  # r37-F1 (E1 M2)
    ('\\quad 7\\,m windows only', 'whole beam', 'with SO', 'FhSevCellObs', 'FhSevCellExp', 'FhSevCellP'),  # r37-F2a
    ('\\quad 12\\,m windows only', 'whole beam', 'with SO', 'FhTwlCellObs', 'FhTwlCellExp', 'FhTwlCellP'),  # r37-F2a
    ('Every cell' + DAG, 'whole beam', 'without SO') + GRID[7][2],
    ('Weaker cells only', 'whole beam', 'with SO', 'YdSixN', 'YdSecExp', 'YdSecP'),
    ('\\quad 7\\,m windows only', 'whole beam', 'with SO', 'FhSevSecObs', 'FhSevSecExp', 'FhSevSecP'),  # r37-F2a
    ('\\quad 12\\,m windows only', 'whole beam', 'with SO', 'FhTwlSecObs', 'FhTwlSecExp', 'FhTwlSecP'),  # r37-F2a
    ('Largest cell, \\BgTopNWord{} noisiest windows removed', 'whole beam', 'with SO', 'BgDropTenObs', 'BgDropTenExp',
     'YdDropTenP'),
    ('Coarse windows', 'whole beam', 'with SO', None, 'CeExpB', None),
    None,
    ('Check data: reserved blocks', 'whole beam', 'with SO', 'CgHoObs', 'CgHoExp', 'CgHoProb'),
    ('Check data: later archival blocks', 'whole beam', 'with SO', 'QxObsUnattr', 'QxLam', 'QxPGe'),
    ('Repeat windows (any cell above trigger)', 'whole beam', '--', 'WuNWinExc', 'WuExpWinCtrl', 'WuProbWinCtrl')]
ck('T2b the dagger rows of Table 5 are exactly the %d grid combinations' % len(GRID),
   sum(1 for r in T5ROWS if r and DAG in r[0]) == len(GRID))
T5 = ['% GENERATED by yd_r37.py (round 3740) -- do not hand-edit.  Values by macro name; dagger rows = rulegrid_r37.json.',
      '\\begin{tabular}{@{}lllrrr@{}}', '\\hline',
      'Reading & Field & Mask & $N_{\\rm obs}$ & $\\bar N$ & $P$ \\\\', '\\hline']
t3 = []
for r in T5ROWS:
    if r is None:
        T5.append('\\hline')
        continue
    cells = []
    for nm in r[3:]:
        if nm is None:
            cells.append('--')
            continue
        try:
            val(nm)
        except AssertionError as e:
            t3.append(str(e))
        cells.append('\\' + nm)
    T5.append('%s & %s & %s & %s \\\\' % (r[0], r[1], r[2], ' & '.join(cells)))
T5 += ['\\hline', '\\end{tabular}']
ck('T3 every macro Table 5 prints is defined once', not t3, '; '.join(t3[:3]))
for nm in ('CeNear', 'BgTopNWord'):
    tv(nm)

if FAIL:
    raise SystemExit('yd_r37: FAIL %s' % FAIL)
with open(OUT, 'w') as fh:
    fh.write('%% GENERATED by yd_r37.py (round %d) -- do not hand-edit.\n' % ROUND)
    for k in sorted(M):
        fh.write('\\newcommand{\\%s}{%s}\n' % (k, M[k][0]))
open(os.path.join(HERE, 'tab_sixcells_v437.tex'), 'w').write('\n'.join(T6) + '\n')
# r38-I: tab_chance_v437.tex is now written by tab_chance_r38.py (after the round-38 generators whose rows it adds);
# T5ROWS above still checks (T2b, T3) that every v4.37 reading resolves.
json.dump(dict(_doc='r37-I/A24 yd_r37.py: the 8 computable rule x field x mask combinations (Table 5 dagger rows)',
               grid={lab: dict(p=g['p'], obs=g['obs'], exp=g['exp'], macros=list(mac)) for lab, g, mac in GRID},
               min=kmin, pmin=pmin, bonferroni=len(GRID) * pmin),
          open(os.path.join(HERE, 'rulegrid_r37.json'), 'w'), indent=1)
print('yd_r37: %d macros -> %s; tab_sixcells_v437.tex, rulegrid_r37.json'
      % (len(M), os.path.basename(OUT)))
