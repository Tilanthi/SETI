#!/usr/bin/env python3
"""r53-N LINES (a)(b) + SO (d): line list facts from code, mask bands per best window, HD 161868 Table 7 window (rules_r53 N block).
Output results/N/lines/lines_ab_r53.json. Run: source <work>/SETI/r43build/env.sh; TMPDIR=.../tmpN OCC_OUT=.../tmpN/Locc python3 -B lines_r53.py"""
import collections, json, math, os, sys
import numpy as np
OUT = '<work>/SETI/review_r53/results/N/lines'
CHAIN = '<work>/SETI/r51build/i51/chain'
sys.path.insert(0, CHAIN)
import maskcat_v412 as mc   # noqa: E402
import calib_r15 as c15     # noqa: E402
R = collections.OrderedDict()
# (a) mask list
M = mc.MASK
R['n_transitions'] = len(M)
R['by_species'] = dict(collections.Counter(v['spec'] for v in M.values()))
R['catalogues'] = dict(collections.Counter(v['ll'] for v in M.values()))
R['eu_max_K'] = max(v['eu'] for v in M.values())
R['rule'] = 'twelve named species; Eu <= %.0f K; Einstein A within two orders of magnitude of the strongest transition of the same species inside the searched intervals; complete H n-alpha series; Splatalogue CDMS+JPL (Recomb for H), frozen r11inputs/linelist_v412.json' % mc.EU_MAX
um = json.load(open(os.path.join(CHAIN, 'unmask_r26.json')))
R['n_bands_merged'] = len(um['mask_intervals'])
R['band_width_MHz_median'] = float(np.median([1e3 * (b - a) for a, b in um['mask_intervals']]))
# atmospheric screen
tls = json.load(open(os.path.join(CHAIN, 'r15inputs/calib/calspec_r15.json')))
allr, sel = c15.telluric_lines(float(tls['t_atmosphere_K']), 80.0, 960.0)
R['telluric'] = dict(n_selected_80_960=len(sel), by_species=dict(collections.Counter(x[1] for x in sel)),
                     radius_MHz=2 * float(tls['tsys_resolution_MHz']), t_atm_K=float(tls['t_atmosphere_K']),
                     rule='JPL catalogue (tags 32001 O2, 18003 H2O, 48004 O3): every O2 and H2O transition, O3 within 3 dex of its strongest; observatory frame; radius 2x Tsys spectral resolution')
# (b) per best window: line bands overlapping, share removed (record frac_removed), via the limit machinery
sys.path.insert(0, '<work>/SETI/review_r52/code/L/r48copy')
import run_head  # noqa: E402
g = run_head.load()
G = g['G']; F = g['F']
MAINSYS, best_window = g['MAINSYS'], g['best_window']
MASK, CHG = G['MASK'], G['CH']


def frac_removed(w):        # record l_r48.py S19, unchanged
    nu, mk, pl = (np.array(x) for x in CHG[w['key']])
    o = np.argsort(nu); nu, mk = nu[o], mk[o]
    cw = abs(F(w['chan_width_Hz'])) / 1e9
    cen = nu[0] + (np.arange(int(math.ceil((nu[-1] - nu[0]) / 0.001))) + 0.5) * 0.001
    msk = np.zeros(cen.size, bool)
    for a, b in MASK:
        msk |= (cen >= a) & (cen <= b)
    j = np.clip(np.searchsorted(nu, cen), 1, nu.size - 1)
    j = np.where(np.abs(nu[j - 1] - cen) < np.abs(nu[j] - cen), j - 1, j)
    cover = np.abs(nu[j] - cen) <= 0.5 * cw + 1e-12
    nb = sum(1 for a, b in MASK if (cen[cover] >= a).any() and (cen[cover] <= b).any() and ((cen[cover] >= a) & (cen[cover] <= b)).any())
    return float(np.mean((msk | mk[j])[cover])), float(np.mean(mk[j][cover])), float(np.mean(msk[cover])), nb, float(nu[0]), float(nu[-1])


rows = []
for s in MAINSYS:
    w = best_window(s, 'nom')
    u_, k_, l_, nb, lo, hi = frac_removed(w)
    rows.append(dict(system=s, key=w['key'], eb=w.get('eb'), lo=lo, hi=hi, removed=u_, flagged=k_, line_bands=l_, n_bands=nb))
R['best_windows'] = rows
R['n_systems'] = len(rows)
R['median_removed_pct'] = 100 * float(np.median([r['removed'] for r in rows]))
R['median_line_pct'] = 100 * float(np.median([r['line_bands'] for r in rows]))
R['median_flag_pct'] = 100 * float(np.median([r['flagged'] for r in rows]))
R['median_n_bands'] = float(np.median([r['n_bands'] for r in rows]))
R['n_bands_dist'] = dict(collections.Counter(r['n_bands'] for r in rows))
R['n_zero_line'] = sum(1 for r in rows if r['line_bands'] == 0)
print({k: v for k, v in R.items() if k != 'best_windows'})
# (d) HD 161868
hd = [r for r in rows if 'hd161868' in r['system'].lower().replace(' ', '')]
print('HD161868 best window', hd)
SO = mc.MASK['SO(2(3)-2(1))']['f']
iv = [(a, b) for a, b in MASK if a <= SO <= b]
R['hd161868'] = dict(best=hd, so_rest_GHz=SO, so_interval=iv)
if hd:
    w = best_window(hd[0]['system'], 'nom')
    nu, mk, pl = (np.array(x) for x in CHG[w['key']])
    inside = [(a, b) for a, b in iv]
    sel = np.zeros(nu.size, bool)
    for a, b in inside:
        sel |= (nu >= a) & (nu <= b)
    R['hd161868']['channels_in_SO_band'] = int(sel.sum())
    R['hd161868']['window_key'] = w['key']
    R['hd161868']['feature_f_star_in_window'] = bool(nu.min() <= 345.64908 <= nu.max())
    print('HD161868 SO band', iv, 'channels of best window inside', int(sel.sum()), 'window key', w['key'])
json.dump(R, open(os.path.join(OUT, 'lines_ab_r53.json'), 'w'), indent=1, default=float)
