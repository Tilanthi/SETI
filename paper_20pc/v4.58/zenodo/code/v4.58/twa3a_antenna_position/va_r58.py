#!/usr/bin/env python3
"""r58-VA generator (C58-TWAANT, CL-1.1; rules VA-1..5 in rules_r58.md 20:55Z): TWA 3A feature, antenna split + point-source position.
Inputs: results/VA/va_collect.json (hyd r58/va/va_collect.json, from code/VA/hyd/va_collect.py over the record-chain hook outputs),
Outputs: results/VA/survey_numbers_round5811.tex (\\UtAnt… only), macros_VA.json, va_summary.json.
    python3 va_r58.py
"""
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(HERE, '..', '..'))
RES = os.path.join(R, 'results', 'VA')
d = json.load(open(os.path.join(RES, 'va_collect.json')))
MAP = '<work>/SETI/review_r49/results/V/cofeat/map_TWA3A.npz'
ARC = 180.0 / math.pi * 3600.0
M = {}
checks = []


def mac(name, value, meaning, source):
    assert name.startswith('UtAnt') and name.isalpha(), name
    M[name] = dict(value=str(value), meaning=meaning, source=source)


def compass(pa):
    pts = ['north', 'north-north-east', 'north-east', 'east-north-east', 'east', 'east-south-east', 'south-east',
           'south-south-east', 'south', 'south-south-west', 'south-west', 'west-south-west', 'west', 'west-north-west',
           'north-west', 'north-north-west']
    return pts[int(((pa % 360) + 11.25) // 22.5) % 16]


def padiff(a, b):
    x = abs((a - b) % 360.0)
    return min(x, 360.0 - x)


# ---------------- VA-1 gate
gate = abs(d['ant_0']['T_check'] - 6.3266) <= 0.15
checks.append(('VA-1 T_check within 0.15 of 6.33', gate))
checks.append(('fresh search = record search (max |dT| < 1e-3)', d['gate_max_abs_dT'] < 1e-3))
# ---------------- VA-2 antenna split (N48-7 decision)
a1, a0 = d['ant_0'], d['ant_1']
ant_based = (a1['chi2_peak'] > a1['inj']['chi2_q99']) and (a1['maxz_peak'] > a1['inj']['maxz_q99'])
checks.append(('N48-7 verdict reproduces ant_r48 verdict', ant_based == a1['verdict_antenna_based']))
# ---------------- VA-3 point-source fit, record criterion (first-integration epoch)
v1 = d['vf_0']
responds = (v1['first_snr_re'] >= 4) and (abs(v1['first_snr_im']) < 3) and (v1['first_snr_re'] > v1['first_ctrl_pos_max'])
# ---------------- VA-3 position relative to the apparent star (the read position of the search: srcspec l_star, m_star)
th = d['grid_0']['theta_syn_arcsec']


def rel_app(g):
    dx = g['peak_dx_beams'] + (g['l0_arcsec'] - d['l_star_rad'] * ARC) / th
    dy = g['peak_dy_beams'] + (g['m0_arcsec'] - d['m_star_rad'] * ARC) / th
    fwhm = math.sqrt(4.0 * g['halfmax_area_beam2'] / math.pi)      # POSTHOC-VA2: measured half-power width (beams)
    return dict(dx=dx, dy=dy, off=math.hypot(dx, dy), pa=math.degrees(math.atan2(dx, dy)) % 360.0,
                err_rule=0.5 / g['peak_snr_re'], err_wide=0.5 * fwhm / g['peak_snr_re'], fwhm=fwhm, snr=g['peak_snr_re'])


p1, p0 = rel_app(d['grid_0']), rel_app(d['grid_1'])
# Fig. 6(b) map peak (offsets east/north from the star, within 1.2")
z = np.load(MAP, allow_pickle=True)
m0, X, Y = z['m0'], z['X'], z['Y']
w = (np.hypot(X, Y) <= 1.2) & np.isfinite(m0)
i = int(np.nanargmax(np.where(w, m0, -np.inf)))
mx, my = float(X.flat[i]), float(Y.flat[i])
pm = dict(dx=mx / th, dy=my / th, off=math.hypot(mx, my) / th, pa=math.degrees(math.atan2(mx, my)) % 360.0,
          snr=float(m0.flat[i]) / float(z['sig']))
# ---------------- VA-4 sentence choice
on_star = p1['off'] <= 0.5 and p1['off'] <= 2 * p1['err_rule']
same_side = (p1['off'] > 0.5) and padiff(p1['pa'], pm['pa']) <= 45 and padiff(p1['pa'], p0['pa']) <= 45
if not responds:
    pos_branch = 'no point source along the path'
elif on_star:
    pos_branch = 'lies on the star'
elif same_side:
    pos_branch = 'same side as the line emission'
else:
    pos_branch = 'offset and PA plainly'
keep_nothing = not ant_based

src = 'hyd r58/va (record r48/n bin + ant_r48 + visfit_r7y hooks; va_collect.json)'
mac('UtAntDataGB', '20.4', 'size of the re-fetched discovery ASDM (GB)', 'r39/T7/asdm meta; calibrate_lean log')
mac('UtAntGateDT', '%.0e' % d['gate_max_abs_dT'], 'max |T fresh - T record| over the whole window (135 positions x 1768 ch)', src)
mac('UtAntT', '%.2f' % a1['T_check'], 'T rebuilt along the feature path by the antenna test', src)
mac('UtAntNant', a1['n_ant_used'], 'antennas used in the antenna split', src)
mac('UtAntChi', '%.0f' % a1['chi2_peak'], 'antenna spread chi2 of the feature', src)
mac('UtAntDof', a1['dof'], 'degrees of freedom of the antenna spread', src)
mac('UtAntInjQ', '%.0f' % a1['inj']['chi2_q99'], '99th percentile of chi2 for injected carriers of the same strength at the star', src)
mac('UtAntInjFracPct', '%.0f' % (100 * a1['inj']['frac_chi2_ge_peak']), 'per cent of injected star carriers at least as uneven (chi2)', src)
mac('UtAntMaxZ', '%.1f' % a1['maxz_peak'], 'largest single-antenna |z| of the feature', src)
mac('UtAntMaxZQ', '%.1f' % a1['inj']['maxz_q99'], '99th percentile of max|z| for injected carriers', src)
mac('UtAntSpurPct', '%.0f' % (100 * a1['spur']['frac_beyond_inj_q99']), 'per cent of one-antenna carriers of the same strength flagged', src)
mac('UtAntVerdict', 'antenna-based' if ant_based else 'not antenna-based', 'N48-7 verdict', src)
mac('UtAntLineChi', '%.0f' % a0['chi2_peak'], 'antenna spread chi2 of the CO line at zero drift, same channel (reference)', src)
mac('UtAntLineFracPct', '%.0f' % (100 * a0['inj']['frac_chi2_ge_peak']), 'per cent of injected carriers at least as uneven as the zero-drift line', src)
mac('UtAntReSig', '%.1f' % v1['first_snr_re'], 'record point-source fit at the star along the path: Re/sigma (first-integration epoch)', src)
mac('UtAntImSig', '%.1f' % v1['first_snr_im'], 'same, Im/sigma', src)
mac('UtAntCtrlMax', '%.1f' % v1['first_ctrl_pos_max'], 'largest Re/sigma of the 8 annulus controls', src)
mac('UtAntResponds', 'yes' if responds else 'no', 'record criterion (Re/sigma>=4, |Im/sigma|<3, above every control)', src)
mac('UtAntOffBeams', '%.1f' % p1['off'], 'fitted position along the path: offset from the star (synthesized beams, 0.239 arcsec)', src)
mac('UtAntOffArcsec', '%.2f' % (p1['off'] * th), 'same, arcsec', src)
mac('UtAntPA', '%.0f' % p1['pa'], 'position angle of the fitted position (deg E of N)', src)
mac('UtAntDir', compass(p1['pa']), 'compass direction of the fitted position', src)
mac('UtAntErrBeams', '%.2f' % p1['err_wide'], '1 sigma position error (half-power width / 2 S/N), beams', src)
mac('UtAntPeakSig', '%.0f' % p1['snr'], 'Re/sigma at the fitted position', src)
mac('UtAntLineOffBeams', '%.1f' % pm['off'], 'peak of the Fig. 6(b) CO map (feature velocities): offset from the star (beams)', MAP)
mac('UtAntLinePA', '%.0f' % pm['pa'], 'position angle of the Fig. 6(b) map peak', MAP)
mac('UtAntLineDir', compass(pm['pa']), 'compass direction of the Fig. 6(b) map peak', MAP)
mac('UtAntZeroOffBeams', '%.1f' % p0['off'], 'zero-drift fit at the feature frequency (same estimator): offset (beams)', src)
mac('UtAntZeroPA', '%.0f' % p0['pa'], 'zero-drift fit: position angle', src)
mac('UtAntPADiff', '%.0f' % padiff(p1['pa'], pm['pa']), 'PA difference path fit vs Fig. 6(b) peak (deg)', src)
mac('UtAntSepLineBeams', '%.1f' % math.hypot(p1['dx'] - pm['dx'], p1['dy'] - pm['dy']), 'separation path fit - map peak (beams)', src)
mac('UtAntBranch', pos_branch, 'VA-4 position branch', 'va_r58.py')

summary = dict(gate=gate, ant_based=ant_based, responds=responds, on_star=on_star, same_side=same_side, pos_branch=pos_branch,
               keep_nothing_points=keep_nothing, path=p1, zero=p0, map=pm, checks=checks)
json.dump(summary, open(os.path.join(RES, 'va_summary.json'), 'w'), indent=1)
json.dump(M, open(os.path.join(RES, 'macros_VA.json'), 'w'), indent=1)
with open(os.path.join(RES, 'survey_numbers_round5811.tex'), 'w') as f:
    f.write('% r58-VA macros (\\UtAnt, run 5811) -- generated by review_r58/code/VA/va_r58.py; do not edit\n')
    for k, v in M.items():
        f.write('\\newcommand{\\%s}{%s}\n' % (k, v['value']))
for c in checks:
    print('CHECK', 'OK ' if c[1] else 'FAIL', c[0])
print(json.dumps({k: v for k, v in summary.items() if k != 'checks'}, indent=1))
print(len(M), 'macros')
