#!/usr/bin/env python3
"""r37-A4: collect every number of the A4 report into results/A4/macros_A4.json ({macro: {value, meaning, source}}),
write the six-cell table (six_cells_A4.csv + tab_sixcells_A4.tex) and the joint-correction record.
Inputs: results/A4/{compactness_A4.json, six_cells_A4.json, anycell_grid_A4.json, coincidence_A4.json,
coinc_decomp_A4.json, unattributed_30.json} + v4.36 chain JSONs (chancegrid_r34.json, bkg_r28.json, rfi_v399.json)."""
import csv, json, math, os
import numpy as np
R = '/workspace/SETI/referee_r37/results/A4'
CH = '/workspace/SETI/paper_20pc/v4.36/chain'
J = lambda p: json.load(open(p))  # noqa: E731
CP, SIX, GR = J(f'{R}/compactness_A4.json'), J(f'{R}/six_cells_A4.json'), J(f'{R}/anycell_grid_A4.json')
CO, DE, UN = J(f'{R}/coincidence_A4.json'), J(f'{R}/coinc_decomp_A4.json'), J(f'{R}/unattributed_30.json')
CG, BK, RF = J(f'{CH}/chancegrid_r34.json'), J(f'{CH}/bkg_r28.json'), J(f'{CH}/rfi_v399.json')
INJ = [r for r in J(f'{R}/inj_tones_A4.json') if r['res_class'] == 'A']
M = {}


def m(k, v, meaning, src):
    assert k.startswith('Yd') and k.isalpha() and k not in M, k
    M[k] = dict(value=v, meaning=meaning, source=src)


f2 = lambda x: '%.2f' % x  # noqa: E731
# ------------------------------------------------------------------ Part 1
S, rows = CP['summary'], CP['rows']
P = [r for r in rows if r.get('pass_v436')]
src1 = 'code/A4/compactness_A4.py -> results/A4/compactness_A4.json'
m('YdVisNFit', '%d' % S['n_fitted'], 'census crossings with a visibility fit', src1)
m('YdVisNPass', '%d' % S['n_pass'], 'fits meeting the v4.36 criterion (Re/sig>=4, |Im/sig|<3, above every control): positive response at the tested coordinate', src1)
m('YdVisNCompact', '%d' % S['n_compact'], 'of the passes, compact: Re/sig / T* >= 5th percentile of injected point sources in the same recovered-T* bin', src1)
m('YdVisNWeak', '%d' % S['n_weaker'], 'of the passes, positive response weaker than a point source (ratio below that percentile)', src1)
m('YdVisNPassUn', '%d' % S['n_pass_unattr'], 'unattributed crossings among the passes', src1)
m('YdVisNCompactUn', '%d' % S['n_compact_unattr'], 'unattributed compact passes', src1)
m('YdVisNWeakUn', '%d' % S['n_weaker_unattr'], 'unattributed weaker-than-point-source passes', src1)
res = [r for r in P if r['rho'] < 0.5]
m('YdVisNResolved', '%d' % len(res), 'passes with ratio < 0.5 (clearly resolved emission: beta Pic CO(1-0) x2, HD 48370 CO(2-1))', src1)
b5 = S['inj_bins']['4.5-6']
m('YdVisInjN', '%d' % b5['n'], 'injected Class A point sources with recovered T* in [4.5, 6) (round-7 P90 campaign)', src1)
m('YdVisInjReMean', f2(b5['re_mean']), 'their mean Re/sig (= v4.36 6.58)', src1)
m('YdVisInjReSd', f2(b5['re_sd']), 'their sd of Re/sig (= v4.36 1.97)', src1)
m('YdVisRhoInjMed', f2(b5['rho_p'][2]), 'median Re/sig / T* of those injections', src1)
m('YdVisRhoInjLo', f2(b5['rho_p'][0]), '5th percentile of Re/sig / T* (the compactness cut in that bin)', src1)
m('YdVisRhoInjHi', f2(b5['rho_p'][4]), '95th percentile of Re/sig / T*', src1)
t = np.array([r['tstar'] for r in INJ]); s = np.array([r['snr_re'] for r in INJ]); mm = (t >= 4.5) & (t < 6); rho = (s / t)[mm]
lowP = [r for r in P if r['tstar'] < 6]
cnt = lambda q: sum(1 for r in P if r['rho'] >= (np.percentile(rho, q) if r['tstar'] < 6 else r['rho_inj_p05']))  # noqa: E731
m('YdVisNCompactLoose', '%d' % cnt(2.5), 'compact count if the cut is the 2.5th percentile', src1 + ' (make_macros_A4)')
m('YdVisNCompactStrict', '%d' % cnt(10), 'compact count if the cut is the 10th percentile', src1 + ' (make_macros_A4)')
obs_rho = np.array([r['rho_raw'] for r in lowP])
from scipy.stats import ks_2samp
m('YdVisRhoObsMed', f2(np.median(obs_rho)), 'median ratio of the %d passes with T* < 6' % len(lowP), src1)
m('YdVisRhoKsP', '%.0e' % ks_2samp(obs_rho, rho).pvalue, 'KS p, observed passes (T*<6) vs injected ratios: the passes are as a group weaker than injected point sources', src1)
v = [r for r in rows if r['star'] == '61 Vir' and abs(r['f_topo_GHz'] - 346.313811) < 1e-5][0]
m('YdVirRe', f2(v['re_sigma']), '61 Vir field leader: observed Re/sig (for Table 6)', src1)
m('YdVirIm', f2(v['im_sigma']), '61 Vir: observed Im/sig', src1)
m('YdVirT', f2(v['tstar']), '61 Vir: T*', src1)
m('YdVirRho', f2(v['rho_raw']), '61 Vir: Re/sig / T* (compact, just above the 5th-percentile cut %.2f)' % v['rho_inj_p05'], src1)
m('YdVirReExp', '%.1f' % v['re_expected_p50'], '61 Vir: median Re/sig a point source of its T* returns', src1)
m('YdVirReExpLo', '%.1f' % v['re_expected_p05'], '61 Vir: 5th percentile', src1)
m('YdVirReExpHi', '%.1f' % v['re_expected_p95'], '61 Vir: 95th percentile', src1)
lup = [r for r in P if r['star'].startswith('ALMA J1537') and not r['attributed']]
m('YdLupNCompact', '%d' % sum(r['compact'] for r in lup), 'Lupus star (Gaia DR3 6015967739554000768): unattributed crossings classed compact', src1)
m('YdLupNWeak', '%d' % sum(not r['compact'] for r in lup), 'Lupus star: unattributed crossings weaker than a point source', src1)
m('YdLupRhoLo', f2(min(r['rho_raw'] for r in lup)), 'Lupus star: lowest ratio', src1)
m('YdLupRhoHi', f2(max(r['rho_raw'] for r in lup)), 'Lupus star: highest ratio', src1)
h = [r for r in P if r['star'] == 'HD 48370'][0]
m('YdHdRho', f2(h['rho_raw']), 'HD 48370 CO(2-1): ratio', src1)
m('YdHdReExp', '%.0f' % h['re_expected_p50'], 'HD 48370: Re/sig a point source of its T* would give (top injected bin extrapolated; v4.36 "about 35")', src1)
bp = [r for r in P if r['star'] == 'bet Pic']
m('YdBpNPass', '%d' % len(bp), 'beta Pic CO passes', src1)
m('YdBpNCompact', '%d' % sum(r['compact'] for r in bp), 'of them compact (CO(2-1))', src1)
m('YdBpNWeak', '%d' % sum(not r['compact'] for r in bp), 'of them weaker than a point source (CO(1-0), ratio 0.22-0.24)', src1)
# ------------------------------------------------------------------ Part 2
src2 = 'code/A4/six_cells_A4.py (hyd) + dump_secondaries.py -> results/A4/six_cells_A4.json'
m('YdSixN', '%d' % len(SIX), 'unattributed, unscreened secondary cells at the stars', src2)
m('YdSixWithUnPrim', '%d' % sum(1 for x in SIX if x['primary_status'].startswith('unattributed')), 'of them in a window whose primary crossing is unattributed', src2)
m('YdSixLineWin', '%d' % sum(1 for x in SIX if x['primary_status'].startswith('attributed')), 'of them in a window whose primary is an attributed line (window extras: beta Pic X32f1, HD 161868 X10ca8)', src2)
m('YdSixHD', '%d' % sum(1 for x in SIX if x['star'].replace(' ', '') == 'HD14055'), 'toward HD 14055', src2)
m('YdSixLup', '%d' % sum(1 for x in SIX if 'J1537' in x['star']), 'toward the Lupus star', src2)
m('YdSixOffChLo', '%d' % min(abs(x['offset_chan']) for x in SIX), 'smallest channel offset from the window primary', src2)
m('YdSixOffChHi', '%d' % max(abs(x['offset_chan']) for x in SIX), 'largest channel offset', src2)
m('YdSixExcHi', '%.0f' % max(x['primary_track_excursion_chan'] for x in SIX), 'largest channel excursion of a primary track over its block', src2)
m('YdSixSame', '%d' % sum(x['tracks_overlap_in_channel'] for x in SIX), 'secondaries whose track overlaps the primary track in channel (same feature)', src2)
m('YdSixAdjTrial', '%d' % sum(abs(x['offset_trials']) <= 1 for x in SIX), 'secondaries within one drift trial of the primary (HD 14055 X3835, 175 channels away)', src2)
src2b = 'code/A4/anycell_grid_A4.py -> results/A4/anycell_grid_A4.json'
A, N = GR['withSO'], GR['noSO']
m('YdCellObs', '%d' % A['cell']['obs'], 'every-cell rule, adopted mask: observed', src2b)
m('YdCellExp', '%.1f' % A['cell']['exp'], 'every-cell rule, adopted mask: expected', src2b)
m('YdCellP', '%.3f' % A['cell']['p'], 'every-cell rule, adopted mask: P', src2b)
m('YdSecP', '%.4f' % A['sec_p'], 'secondary cells alone: P(>=6 | 1.0)', src2b)
m('YdSecExp', '%.1f' % A['sec_exp'], 'secondary cells alone: expected', src2b)
m('YdCellNoSOObs', '%d' % N['cell']['obs'], 'every-cell rule, mask without SO: observed', src2b)
m('YdCellNoSOExp', '%.1f' % N['cell']['exp'], 'every-cell rule, mask without SO: expected', src2b)
m('YdCellNoSOP', '%.3f' % N['cell']['p'], 'every-cell rule, mask without SO: P', src2b)
m('YdWinNoSOObs', '%d' % N['win']['obs'], 'any-cell window rule, mask without SO: observed', src2b)
m('YdWinNoSOExp', '%.1f' % N['win']['exp'], 'any-cell window rule, mask without SO: expected', src2b)
m('YdWinNoSOP', '%.3f' % N['win']['p'], 'any-cell window rule, mask without SO: P', src2b)
m('YdSecNoSOExp', '%.1f' % N['sec_exp'], 'secondary cells alone, mask without SO: expected (observed %d)' % N['sec_obs'], src2b)
m('YdSecNoSOP', '%.4f' % N['sec_p'], 'secondary cells alone, mask without SO: P', src2b)
grid = {'largest cell | whole beam | with SO': (CG['cells'].get('WS_1', {}).get('p', A['primary_p']), A['primary_obs'], A['primary_exp']),
        'largest cell | whole beam | without SO': (CG['cells']['WO_1']['p'], CG['cells']['WO_1']['obs'], CG['cells']['WO_1']['exp']),
        'largest cell | nearest field | with SO': (CG['cells']['NS_1']['p'], CG['cells']['NS_1']['obs'], CG['cells']['NS_1']['exp']),
        'largest cell | nearest field | without SO': (CG['cells']['NO_1']['p'], CG['cells']['NO_1']['obs'], CG['cells']['NO_1']['exp']),
        'any cell, by window | whole beam | with SO': (A['win']['p'], A['win']['obs'], A['win']['exp']),
        'any cell, by window | whole beam | without SO': (N['win']['p'], N['win']['obs'], N['win']['exp']),
        'every cell | whole beam | with SO': (A['cell']['p'], A['cell']['obs'], A['cell']['exp']),
        'every cell | whole beam | without SO': (N['cell']['p'], N['cell']['obs'], N['cell']['exp'])}
assert abs(grid['largest cell | whole beam | without SO'][0] - N['primary_p']) < 1e-12
kmin = min(grid, key=lambda k: grid[k][0]); pmin = grid[kmin][0]
m('YdGridN', '%d' % len(grid), 'rule x field x mask combinations that can be computed (every-cell and any-cell need per-channel profiles, which exist for the whole-beam field only)', src2b)
m('YdGridMinP', '%.3f' % pmin, 'smallest P of the grid (%s)' % kmin, src2b)
m('YdGridBonf', '%.2f' % min(1, len(grid) * pmin), 'Bonferroni over the %d combinations' % len(grid), src2b)
m('YdRuleBonf', '%.2f' % min(1, 3 * A['cell']['p']), 'every-cell P x 3 for the three rules alone (v4.36 "0.07")', src2b)
d10 = BK['drop_top_windows']['10']
m('YdDropTenIn', '%d' % (BK['whole']['obs'] - d10['obs']), 'of the 28 unattributed crossings, number inside the ten windows whose controls trigger most often', 'bkg_r28.json drop_top_windows[10]')
m('YdDropTenP', '%.2f' % d10['p_ge'], 'P(>=28 | 21.3) over the remaining 395 windows', 'bkg_r28.json')
# ------------------------------------------------------------------ Part 3
src3 = 'code/A4/coincidence_A4.py -> results/A4/coincidence_A4.json'
pop, rep = CO['population'], CO['reproduction_greedy']
m('YdRfiNWin', '%d' % pop['n_windows'], 'windows whose peaks enter the 569/550 test (every searched window, any peak value)', src3)
m('YdRfiNStars', '%d' % pop['n_stars'], 'stars they belong to', src3)
m('YdRfiNCoarse', '%d' % pop['n_class_B'], 'of them coarse (Class B) windows', src3)
m('YdRfiMedSnr', '%.1f' % pop['median_peak_snr'], 'median peak statistic of those windows', src3)
m('YdRfiNTrig', '%d' % pop['n_peak_ge_5'], 'windows whose peak reaches the trigger', src3)
m('YdRfiGreedyObs', '%d' % rep['observed'], 'greedy groups spanning >=2 stars (v4.36 "569")', src3)
m('YdRfiGreedyExp', '%.0f' % rep['null_mean'], 'their null mean (v4.36 printed "550" = 554.2 rounded to tens)', src3)
m('YdRfiGreedyP', '%.2f' % rep['p_ge_obs'], 'their p (v4.36 printed "0.1")', src3)
pa = CO['pairs_all_windows']
m('YdRfiPairObs', '%d' % pa['observed'], 'same windows: unordered cross-star pairs within 5 MHz', src3)
m('YdRfiPairExp', '%.0f' % pa['null_mean'], 'their null mean', src3)
m('YdRfiPairP', '<%.4f' % (1 / 4000.), 'their p (0 of 4000 draws)', src3)
c30, c28 = CO['candidates_30'], CO['candidates_28']
m('YdCoNEv', '%d' % c30['n_events'], 'unattributed crossings in the candidate test (28 census + 2 tail)', src3)
m('YdCoNStars', '%d' % c30['n_stars'], 'stars they lie toward', src3)
m('YdCoNPairs', '%d' % c30['n_cross_star_pairs'], 'eligible unordered cross-star pairs (of C(30,2)=435)', src3)
m('YdCoNPairsOv', '%d' % c30['n_cross_star_pairs_windows_overlap'], 'of them whose windows overlap within 5 MHz (can coincide at all)', src3)
m('YdCoObs', '%d' % c30['observed'], 'observed cross-star pairs within 5 MHz', src3)
m('YdCoExp', '%.2f' % c30['null_mean'], 'expected under the own-window grid redraw', src3)
m('YdCoP', '%.2f' % c30['p_ge_obs'], 'P(>= observed)', src3)
m('YdCoCenExp', '%.2f' % c28['null_mean'], 'census 28 only: expected (observed %d)' % c28['observed'], src3)
fr = [(u['f_topo_GHz'] - min(u['flo_GHz'], u['fhi_GHz'])) / abs(u['fhi_GHz'] - u['flo_GHz']) for u in UN]
m('YdFracMedWin', '%.2f' % RF['frac_median'], 'median fractional position of the %d catalogue-window peaks behind "median 0.51" (not the crossings)' % RF['n_frac'], 'rfi_v399.json')
m('YdFracKsP', '%.2f' % RF['frac_ks_p'], 'KS p of those positions against uniform (computed in v4.36, never printed)', 'rfi_v399.json')
m('YdFracMedCand', '%.2f' % float(np.median(fr)), 'median fractional position (in sky frequency, low edge = 0) of the 30 unattributed crossings', 'make_macros_A4 from unattributed_30.json')
m('YdFracCandLo', '%.2f' % min(fr), 'smallest such position', 'make_macros_A4')
m('YdFracCandHi', '%.2f' % max(fr), 'largest such position', 'make_macros_A4')
json.dump(M, open(f'{R}/macros_A4.json', 'w'), indent=1, ensure_ascii=False)
json.dump(dict(grid={k: dict(p=v[0], obs=v[1], exp=v[2]) for k, v in grid.items()}, min=kmin, pmin=pmin,
               bonferroni=len(grid) * pmin), open(f'{R}/rulegrid_A4.json', 'w'), indent=1)
# six-cell table
cols = ['star', 'eb', 'window', 'f_topo_GHz', 'f_star_GHz', 'T', 'drift_Hz_s', 'drift_trial', 'n_trials',
        'primary_f_topo_GHz', 'primary_T', 'primary_drift_Hz_s', 'primary_drift_trial', 'offset_chan', 'offset_MHz',
        'offset_trials', 'primary_track_excursion_chan', 'tracks_overlap_in_channel', 'primary_status', 'nearest_line',
        'nearest_line_offset_kms']
with open(f'{R}/six_cells_A4.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=cols, extrasaction='ignore'); w.writeheader(); [w.writerow(x) for x in SIX]
NAME = {'61 Vir': '61~Vir', 'HD 10647': 'HD~10647', 'bet Pic': '$\\beta$~Pic', 'HD161868': 'HD~161868', 'HD14055': 'HD~14055'}
L = ['% GENERATED by code/A4/make_macros_A4.py (r37-A4) -- do not hand-edit.',
     '\\begin{tabular}{@{}llrrrrrrl@{}}', '\\hline',
     'star & block & $\\nu_{\\rm sky}$ & $\\nu_\\star$ & $T_\\star$ & drift & $\\Delta$ch & $\\Delta$trials & primary \\\\',
     ' & & GHz & GHz & & Hz\\,s$^{-1}$ & & & \\\\', '\\hline']
for x in SIX:
    L.append('%s & %s & %.4f & %.4f & %.2f & %+.0f & %+d & %+d & %s \\\\' % (
        NAME.get(x['star'], x['star']), x['eb'].split('_')[-1], x['f_topo_GHz'], x['f_star_GHz'], x['T'], x['drift_Hz_s'],
        x['offset_chan'], x['offset_trials'], 'unattributed' if x['primary_status'].startswith('unattr') else 'line'))
L += ['\\hline', '\\end{tabular}']
open(f'{R}/tab_sixcells_A4.tex', 'w').write('\n'.join(L) + '\n')
for k, v in M.items():
    print('%-22s %-10s %s' % (k, v['value'], v['meaning'][:90]))
print(json.dumps(dict(min=kmin, pmin=pmin, bonf=len(grid) * pmin)))
