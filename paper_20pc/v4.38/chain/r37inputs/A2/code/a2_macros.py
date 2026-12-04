#!/usr/bin/env python3
"""r37-A2: proposed macros (prefix Yb) from the A2 result files only.
Writes results/A2_drift/macros_A2_drift.json  {macro: {value, meaning, source}}"""
import json, math, os
R = '/workspace/SETI/referee_r37/results/A2_drift'
L = lambda f: json.load(open(os.path.join(R, f)))
gs, gm, dy, dx, gl, rc, sv = (L('gridsplit.json'), L('gridmismatch.json'), L('dynfit_49.json'), L('dynfit_extrap5.json'),
                              L('gridlogit.json'), L('recovery_vs_power.json'), L('systems_variants.json'))
M = {}


def m(k, v, meaning, src):
    assert k.isalpha() and k.startswith('Yb'), k
    M[k] = dict(value=v, meaning=meaning, source=src)


def sci(x):
    e = int(math.floor(math.log10(x)))
    return r'%.1f\times10^{%d}' % (x / 10 ** e, e)


def pct(x):
    return '%d' % round(100 * x)


# --- C6
m('YbGridEndChan', '%.2f' % gm['A']['e2e_mismatch_chan_max'], 'channels a carrier midway between two drift trials moves from the nearer trial over the searched track (first to last kept integration); identical in every Class A and B product', 'gridmismatch.json A/B e2e_mismatch_chan_max (a2_gridmismatch.py)')
m('YbGridNProdA', '%d' % gm['A']['n_matched_products'], 'Class A windows whose search product was checked', 'gridmismatch.json')
m('YbGridNLonger', '%d' % (gm['A']['n_tracks_longer_than_step_base'] + gm['B']['n_tracks_longer_than_step_base']), 'searched tracks longer than the time base of the drift step (zero by construction)', 'gridmismatch.json')
# --- injection design (deposited trials)
m('YbInjNTrial', '%d' % gs['n_trials'], 'Class A trials behind the class factor', 'gridsplit.json n_trials')
m('YbInjNDistinct', '%d' % gs['n_unique_drifts'], 'distinct injected drift rates among them (continuous draw)', 'gridsplit.json')
m('YbInjMedOffset', '%.2f' % gs['m_quantiles']['p50'], 'median offset of an injected drift from the nearest trial, in trial steps (uniform draw gives 0.25)', 'gridsplit.json m_quantiles.p50')
# --- dynamic-spectrum paired calibration
r = dy['ratio_cont_over_grid']['k399_T0']; b = dy['boot_ratio_k399_T0']
m('YbDynRatio', '%.3f' % r, 'P90(continuous slope)/P90(on-grid slope), paired, 49 injected windows, injected profile, campaign recovery rule', 'dynfit_49.json')
m('YbDynRatioSig', '%.3f' % b['sd'], 'its by-window bootstrap s.d.', 'dynfit_49.json boot_ratio_k399_T0.sd')
m('YbDynRatioHi', '%.3f' % b['p97_5'], 'upper 97.5 % bootstrap bound of the ratio', 'dynfit_49.json')
m('YbDynRatioMatched', '%.3f' % dy['ratio_cont_over_grid']['k399_T1'], 'same ratio with recovery matched to the injected cell (+-1 channel, +-1 trial)', 'dynfit_49.json')
m('YbDynRatioOwnOne', '%.3f' % dy['byN_1']['own_T0']['ratio'], 'ratio with the window own response, no online averaging (32 windows)', 'dynfit_49.json byN_1')
m('YbDynRatioOwnTwo', '%.3f' % dy['byN_2']['own_T0']['ratio'], 'ratio with the window own response, two-channel averaging (17 windows)', 'dynfit_49.json byN_2')
m('YbDynRatioExtrapLo', '%.2f' % min(v['ratio'] for v in dx['per_window_k399'].values()), 'lowest ratio over the best windows of the extrapolated systems (5 windows)', 'dynfit_extrap5.json')
m('YbDynRatioExtrapHi', '%.2f' % max(v['ratio'] for v in dx['per_window_k399'].values()), 'highest such ratio', 'dynfit_extrap5.json')
m('YbDynPninety', '%.2f' % dy['p90_grid_k399_T0'], 'class factor reproduced in the dynamic spectrum (on-grid arm; published 2.99 in visibilities)', 'dynfit_49.json')
m('YbDynRhoOne', '%.2f' % (dy['byN_1']['own_T0']['grid'] / dy['byN_1']['k399_T0']['grid']), 'own/injected response ratio N=1 reproduced (published 0.91)', 'dynfit_49.json')
m('YbDynRhoTwo', '%.2f' % (dy['byN_2']['own_T0']['grid'] / dy['byN_2']['k399_T0']['grid']), 'own/injected response ratio N=2 reproduced (published 0.64)', 'dynfit_49.json')
m('YbDynNull', '%.1e' % dy['null']['T0_rate'], 'noise-only rate at which the campaign rule is met in the +-4-channel match region', 'dynfit_49.json null')
# --- visibility trials, post hoc
v = gl['visibility_deposited']
m('YbVisMidFactor', '%.2f' % v['amp_factor_m05_vs_m0'], 'deposited visibility trials: power factor for a carrier midway between trials vs on a trial (logit with window terms)', 'gridlogit.json')
m('YbVisContFactor', '%.2f' % v['amp_factor_continuous_vs_m0'], 'same, averaged over continuous slopes vs on-grid', 'gridlogit.json')
m('YbVisZ', '%.1f' % abs(v['beta_z']), 'significance (sigma) of that dependence', 'gridlogit.json')
# --- recovery vs power (section 6)
m('YbRecHalf', pct(rc['recovery_at']['0.5']), 'per cent recovered at half EIRP90 (pooled)', 'recovery_vs_power.json')
m('YbRecTwoThirds', pct(rc['recovery_at']['0.67']), 'per cent recovered at two-thirds EIRP90', 'recovery_vs_power.json')
m('YbRecOneHalf', '%.1f' % (100 * rc['recovery_at']['1.5']), 'per cent recovered at 1.5 x EIRP90', 'recovery_vs_power.json')
m('YbRecTwo', pct(rc['recovery_at']['2.0']), 'per cent recovered at 2 x EIRP90', 'recovery_vs_power.json')
m('YbPowFifty', '%.2f' % rc['power_for_50pct_over_EIRP90'], 'power (x EIRP90) recovered half the time', 'recovery_vs_power.json')
m('YbRecWinLo', pct(rc['per_window_recovery_at_EIRP90']['min']), 'lowest per-window recovery at the class EIRP90 (per cent)', 'recovery_vs_power.json')
m('YbRecWinHi', pct(rc['per_window_recovery_at_EIRP90']['max']), 'highest', 'recovery_vs_power.json')
# --- propagation and C11
V0, Vo = sv['V0'], sv['V_own']
m('YbSysMed', sci(V0['median_W']), 'median over 57 systems (unchanged; reproduces v4.36)', 'systems_variants.json V0')
m('YbSysMedNonExtrap', sci(V0['median_nonextrap_W']), 'median over the 51 non-extrapolated systems', 'systems_variants.json V0')
m('YbSysNfifteen', '%d' % V0['n_le_1e15'], 'systems at or below 1e15 W (unchanged)', 'systems_variants.json V0')
m('YbSysNfifteenNonExtrap', '%d' % V0['n_le_1e15_nonextrap'], 'of which non-extrapolated', 'systems_variants.json V0')
m('YbOwnMed', sci(Vo['median_W']), 'median if the injected windows used their own measured points (C11)', 'systems_variants.json V_own')
m('YbOwnNfifteen', '%d' % Vo['n_le_1e15'], 'count at 1e15 W under that variant', 'systems_variants.json V_own')
d = sv['dagger_systems']
m('YbDagLo', '%.2f' % min(x['e90_own_bestwin'] / x['e90_class'] for x in d.values()), 'lowest own/class ratio of a daggered system limit', 'systems_variants.json')
m('YbDagHi', '%.2f' % max(x['e90_own_bestwin'] / x['e90_class'] for x in d.values()), 'highest', 'systems_variants.json')
json.dump(M, open(os.path.join(R, 'macros_A2_drift.json'), 'w'), indent=1)
for k, x in M.items():
    print('%-24s %-22s %s' % (k, x['value'], x['meaning'][:90]))
