#!/usr/bin/env python3
"""r58-O ORBCFG generator (\\Ub, run 5815). Input: results/O/rec/verify_o58.json (hyd r58/o/o58_verify.py on the SAVED record
orbits: r53/V/trans = r52/v/trans md5-identical; Vega r56/v/vega/trans) and the record mass inputs (quoted below with their files).
Outputs: results/O/survey_numbers_round5815.tex, macros_O.json, orbcfg_table_O.csv. Exits 1 on a failed check."""
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, '..', '..', 'results', 'O')
V = json.load(open(os.path.join(RES, 'rec', 'verify_o58.json')))
TAB4 = ['61 Vir', 'HD 23484', 'HD 14055', 'HD 172555', 'HD 10647', 'Vega']       # Table 4 rows with other observations
KEY = {'61 Vir': 'Vir', 'HD 23484': 'Hdb', 'HD 14055': 'Hdc', 'HD 172555': 'Hdd', 'HD 10647': 'Hde', 'Vega': 'Vega'}
PRINTED = {'61 Vir': 385, 'HD 23484': 205, 'HD 14055': 400, 'HD 172555': 298, 'HD 10647': 345, 'Vega': 385}  # v4.57 Table 4
# (NASA Exoplanet Archive PS st_mass, 2026-09-20) then masses_r18.json (Pawellek et al. 2014 Table 2) else Pecaut & Mamajek dwarf
# table by SIMBAD type; Vega r56 vega_setup.py MASS = 2.15, rules_r56 l.150-151 Yoon et al. 2010)
MSRC = {'61 Vir': 'NASA Exoplanet Archive (st_mass)', 'HD 23484': 'Pawellek et al. 2014, Table 2',
        'HD 14055': 'Pawellek et al. 2014, Table 2 (from luminosity)', 'HD 172555': 'spectral type A7V (Pecaut & Mamajek dwarf table)',
        'HD 10647': 'NASA Exoplanet Archive (st_mass)', 'Vega': 'Yoon et al. 2010', 'HD 161868': 'Pawellek et al. 2014, Table 2'}
fails = []


def chk(c, msg):
    if not c:
        fails.append(msg)


M = {}


def m(name, value, meaning, source='verify_o58.json'):
    assert name.startswith('Ub') and name.isalpha(), name
    M[name] = dict(value=str(value), meaning=meaning, source=source)


for s, o in V.items():
    chk(o['PASS_O58_2'], s + ' O58-2')
    chk(o['regen'].get('identical'), s + ' regen')
    chk(all(o['prior_ks'][k][1] >= 0.01 for k in o['prior_ks']), s + ' prior KS')
for s in TAB4:
    chk(V[s]['denominator']['found_again'] == PRINTED[s], s + ' recount')
    chk(V[s]['denominator']['denominator'] == 400, s + ' denominator')

rows = []
for s in TAB4 + ['HD 161868']:
    o = V[s]
    rows.append(dict(star=s, in_table4=s in TAB4, M_cat_msun=o['M_cat'], M_src=MSRC[s], M_draw='lognormal sigma 0.10 in ln M',
                     r_prior_lo_au=round(o['prior_rmin_at_Mcat_au'], 4), r_prior_hi_au=round(o['prior_rmax_at_Mcat_au'], 4),
                     r_accepted_min_au=round(o['r_accepted_au'][0], 4), r_accepted_med_au=round(o['r_accepted_au'][1], 4),
                     r_accepted_max_au=round(o['r_accepted_au'][2], 4), P_days_min=round(o['P_days_q'][0], 2),
                     P_days_max=round(o['P_days_q'][4], 2), slope_Hz_s=round(o['D'], 1), tol_Hz_s=round(0.5 * o['step'], 1),
                     tol_pct=round(100 * o['tol_frac'], 1), t0='mid-time of the discovery integrations', seed=o['seed'],
                     n_drawn=o['n_drawn'], frac_kept=round(o['frac_kept'], 5), frac_receding=o['frac_receding'],
                     pairs=o['denominator']['pairs'], pairs_outside=o['denominator']['pairs_unsearchable'],
                     orbits_outside_all=o['denominator']['orbits_unsearchable_everywhere'], found_again=o['denominator']['found_again'],
                     T_fw=round(o['denominator']['T_fw'], 3), regen_identical=o['regen'].get('identical'),
                     ks_cosi_accepted_p=round(o['ks_cosi_accepted'][1], 4), ks_phase_accepted_p=o['ks_phase_accepted'][1]))
with open(os.path.join(RES, 'orbcfg_table_O.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)

T = [r for r in rows if r['in_table4']]
m('UbNTargets', len(T), 'stars of Table 4 put through the repeat test (five statistical + Vega)', 'v4.57 Table 4')
m('UbNVerified', sum(V[s]['N'] for s in V), 'saved orbits verified (7 sets x 400, incl. HD 161868 deposit only)')
m('UbMassSigmaPct', 10, 'spread of the drawn stellar mass (lognormal, sigma 0.10 in ln M) in per cent', 'o52_trans.py l.84')
m('UbRmaxFactor', '1.2', 'outer radius = 1.2 x widest circular orbit able to give the slope', 'o52_trans.py l.79, l.90')
m('UbRadLo', '%.3f' % min(r['r_prior_lo_au'] for r in T), 'smallest inner radius (half-day orbit, catalogue mass), au')
m('UbRadHi', '%.3f' % max(r['r_prior_hi_au'] for r in T), 'largest outer radius (catalogue mass), au')
m('UbAccRadLo', '%.3f' % min(r['r_accepted_min_au'] for r in T), 'smallest radius among kept orbits, au')
m('UbAccRadHi', '%.3f' % max(r['r_accepted_max_au'] for r in T), 'largest radius among kept orbits, au')
m('UbPerLo', '%.1f' % min(r['P_days_min'] for r in T), 'shortest period of kept orbits, d')
m('UbPerHi', '%.1f' % max(r['P_days_max'] for r in T), 'longest period of kept orbits, d')
m('UbTolLo', '%.1f' % min(r['tol_pct'] for r in T), 'half a trial step as a percentage of the slope, lowest')
m('UbTolHi', '%.1f' % max(r['tol_pct'] for r in T), 'half a trial step as a percentage of the slope, highest (HD 23484)')
m('UbOutsideHdd', V['HD 172555']['denominator']['orbits_unsearchable_everywhere'],
  'HD 172555: kept orbits whose path misses every other observation (counted as not found)')
m('UbOutsideHdb', V['HD 23484']['denominator']['orbits_unsearchable_everywhere'],
  'HD 23484: kept orbits whose path misses its one other observation (counted as not found)')
m('UbOutsideAll', sum(V[s]['denominator']['orbits_unsearchable_everywhere'] for s in TAB4),
  'kept orbits (Table 4 stars) whose path misses every other observation, all counted as not found')
for s in TAB4:
    k = KEY[s]
    m('UbMass' + k, '%.2f' % V[s]['M_cat'], s + ': catalogue mass (Msun); source ' + MSRC[s])
    m('UbRin' + k, '%.3f' % V[s]['prior_rmin_at_Mcat_au'], s + ': inner radius (half-day orbit) at catalogue mass, au')
    m('UbRout' + k, '%.3f' % V[s]['prior_rmax_at_Mcat_au'], s + ': outer radius at catalogue mass, au')
    m('UbFound' + k, V[s]['denominator']['found_again'], s + ': found again of 400 (recount = v4.57 Table 4)')

if fails:
    print('FAILED:', fails)
    sys.exit(1)
with open(os.path.join(RES, 'survey_numbers_round5815.tex'), 'w') as f:
    f.write('% GENERATED by review_r58/code/O/o_r58.py -- do not hand-edit (r58-O ORBCFG)\n')
    for k, v in M.items():
        f.write('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%% %s [%s]\n' % (k, k, v['value'], v['meaning'], v['source']))
json.dump(M, open(os.path.join(RES, 'macros_O.json'), 'w'), indent=1)
print(len(M), 'macros, 0 checks failed')
for r in T:
    print(r['star'], r['M_cat_msun'], r['r_prior_lo_au'], r['r_prior_hi_au'], r['r_accepted_min_au'], r['r_accepted_max_au'],
          r['tol_pct'], r['orbits_outside_all'], r['pairs_outside'], r['pairs'], r['found_again'])
