#!/usr/bin/env python3
"""r58-G generator (\\Ug, run 5860): DRIFT range vs known planets (C58-DRIFT, G58-D1/D2) + literature/CODE facts.

Inputs (all saved under results/G/):
  record_drift_coef.csv  per-window drift_max / centre frequency from the record result files (hyd r46/X/targets, 505 files)
  nea/nea_r58.csv        NASA Exoplanet Archive pscomppars, one query (nea/query.txt, nea/access_utc.txt) for the record 53 planets
Outputs: results/G/survey_numbers_round5860.tex, macros_G.json, planet_accel_r58.csv, g58.json
"""
import csv, json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.normpath(os.path.join(HERE, '..', '..', 'results', 'G'))
REC56 = '<work>/SETI/review_r56/results/G/planets_r56.csv'
C = 2.99792458e8
GM_SUN = 1.32712440018e20
AU = 1.495978707e11

# ---- G58-D1: searched maximum from the record windows
W = list(csv.DictReader(open(os.path.join(R, 'record_drift_coef.csv'))))
coefs = sorted({round(float(w['coef']), 4) for w in W})
assert len(W) == 505, len(W)
assert coefs == [12.0], coefs          # every record window uses 12 Hz s^-1 per GHz (TRAPPIST-1 included)
COEF = 12.0
A_SEARCH = COEF * 1e-9 * C              # m s^-2

# ---- G58-D2: planets
REC = list(csv.DictReader(open(REC56)))
names = [r['planet'] for r in REC]
assert len(names) == 53 and len(set(names)) == 53
sysof = {r['planet']: r['system'] for r in REC}
sample = {r['planet']: r['sample'] for r in REC}
NEA = {r['pl_name']: r for r in csv.DictReader(open(os.path.join(R, 'nea', 'nea_r58.csv')))}
missing = [n for n in names if n not in NEA]
assert not missing, missing


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


rows = []
for n in names:
    q = NEA[n]
    P, ap, e, M = f(q['pl_orbper']), f(q['pl_orbsmax']), f(q['pl_orbeccen']), f(q['st_mass'])
    if P and M:
        a_m = (GM_SUN * M * (P * 86400.0) ** 2 / (4 * math.pi ** 2)) ** (1 / 3.)
        basis = 'Kepler from P and Mstar'
    else:
        a_m = ap * AU
        basis = 'pl_orbsmax'
    acc = GM_SUN * M / a_m ** 2
    ee = e if e is not None else 0.0
    acc_p = GM_SUN * M / (a_m * (1 - ee)) ** 2
    frac = (2 / math.pi) * math.acos(A_SEARCH / acc) if acc > A_SEARCH else 0.0
    rows.append(dict(system=sysof[n], sample=sample[n], planet=n, P_d=P, a_au=a_m / AU, e=e, Mstar=M, basis=basis,
                     acc_circ=acc, acc_peri=acc_p, ratio_circ=acc / A_SEARCH, ratio_peri=acc_p / A_SEARCH,
                     frac_phase_outside_edgeon=frac, controv=q['pl_controv_flag']))
rows.sort(key=lambda r: -r['acc_peri'])
with open(os.path.join(R, 'planet_accel_r58.csv'), 'w', newline='') as fh:
    wr = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    wr.writeheader()
    for r in rows:
        wr.writerow(r)

above_c = [r for r in rows if r['acc_circ'] > A_SEARCH]
above_p = [r for r in rows if r['acc_peri'] > A_SEARCH]
t1b = next(r for r in rows if r['planet'] == 'TRAPPIST-1 b')
second = rows[1] if rows[0]['planet'] == 'TRAPPIST-1 b' else rows[0]
out = dict(coef=COEF, a_search=A_SEARCH, n_windows=len(W), n_planets=len(rows),
           above_circ=[(r['planet'], round(r['acc_circ'], 3)) for r in above_c],
           above_peri=[(r['planet'], round(r['acc_peri'], 3), r['e']) for r in above_p],
           top5=[(r['planet'], round(r['acc_circ'], 3), round(r['acc_peri'], 3), r['e']) for r in rows[:5]],
           t1b=t1b, sheikh_nHz=200.0, sheikh_over_ours=200.0 / COEF)
json.dump(out, open(os.path.join(R, 'g58.json'), 'w'), indent=1, default=str)

# ---- macros (letters only, \Ug prefix)
M = {}


def mac(k, v, meaning, src):
    M['Ug' + k] = dict(value=v, meaning=meaning, source=src)


mac('GridCoef', '%.0f' % COEF, 'largest trial drift, Hz s^-1 per GHz (every one of 505 record windows)', 'record_drift_coef.csv')
mac('GridAccel', '%.1f' % A_SEARCH, 'acceleration of the largest drift, m s^-2', 'coef x 1e-9 x c')
mac('NPlanets', '%d' % len(rows), 'known planets in systems with limits (record list)', 'planets_r56.csv')
mac('NAbove', '%d' % len(above_p), 'known planets whose edge-on max line-of-sight acceleration exceeds the searched maximum (periastron if e listed)', 'planet_accel_r58.csv')
mac('NAboveCirc', '%d' % len(above_c), 'same, circular orbit', 'planet_accel_r58.csv')
mac('TrapbAccel', '%.1f' % t1b['acc_circ'], 'TRAPPIST-1 b max line-of-sight acceleration, edge-on circular, m s^-2', 'NEA P, M*')
mac('TrapbRatioPct', '%.0f' % (100 * (t1b['acc_circ'] / A_SEARCH - 1)), 'TRAPPIST-1 b excess over the searched maximum, circular, per cent', 'planet_accel_r58.csv')
mac('TrapbPhasePct', '%.0f' % (100 * t1b['frac_phase_outside_edgeon']), 'share of TRAPPIST-1 b orbital phase outside the range, edge-on circular, per cent', 'planet_accel_r58.csv')
mac('TrapbAccelPeri', '%.2f' % t1b['acc_peri'], 'TRAPPIST-1 b at periastron (e listed), m s^-2', 'planet_accel_r58.csv')
mac('SecondName', second['planet'], 'planet with the next-largest acceleration', 'planet_accel_r58.csv')
mac('SecondAccel', '%.1f' % second['acc_peri'], 'its max line-of-sight acceleration at periastron, edge-on, m s^-2', 'planet_accel_r58.csv')
mac('SheikhNHz', '200', 'Sheikh et al. 2019 recommended maximum normalised drift, nHz (200 Hz s^-1 at 1 GHz)', 'ApJ 884, 14 abstract')
mac('SheikhFactor', '%.0f' % (200.0 / COEF), 'ratio of the Sheikh et al. recommendation to our maximum', '200/12')
mac('MasonOneGHz', '4', 'maximum drift at 1 GHz assumed by Mason et al. 2025 (Eq. 7, after Price et al. 2020), Hz s^-1', 'arXiv:2411.19827 s2.2')
mac('GridMargin', '3', 'margin applied to the Mason et al. value to give 12 Hz s^-1 per GHz', 'seti_drift_search_generic.py l.49-51')
json.dump(M, open(os.path.join(R, 'macros_G.json'), 'w'), indent=1)
with open(os.path.join(R, 'survey_numbers_round5860.tex'), 'w') as fh:
    fh.write('% r58-G generated by code/G/g_r58.py (run 5860)\n')
    for k, d in M.items():
        fh.write('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%%\n' % (k, k, d['value']))
print(json.dumps(out, indent=1, default=str)[:3000])
