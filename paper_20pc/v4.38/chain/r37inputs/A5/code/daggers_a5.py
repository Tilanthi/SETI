#!/usr/bin/env python3
"""r37-A5 item 6 (Claude C11): do the daggered (best window injected) systems' limits
use their own injected point or the class factor?

Reads deposit sensitivity/system_limits.csv (basis, own_factor), class_A_limits.csv
(p90_mult_adopted of the best window), chain sens_r11.json (class level kappa) and
inject_r29.json (rho).  Recomputes the median and the count reaching 1e15 W over the
57 position-bounded systems with the adopted factors, and with the 7 (6 bounded)
injected systems re-scaled to their own injected point (eirp * own/kappa) -- the
alternative the referee asks to be reported if own points were to be used.
Writes results/A5/daggers_a5.json, daggers_a5.csv.
"""
import csv, json, os, statistics
CH = '/workspace/SETI/paper_20pc/v4.36/chain'
DEP = os.path.join(CH, 'ALMA_Technosignatures_40pc', 'sensitivity')
OUTD = '/workspace/SETI/referee_r37/results/A5'
POS_COND = ('Barta 161 12', 'HD 155555C', 'LHS 1140')   # posflag_r31.POS_COND
KAPPA = json.load(open(os.path.join(CH, 'sens_r11.json')))['p90']
RHO = json.load(open(os.path.join(CH, 'inject_r29.json')))['rho']
S = list(csv.DictReader(open(os.path.join(DEP, 'system_limits.csv'))))
L = list(csv.DictReader(open(os.path.join(DEP, 'class_A_limits.csv'))))
rows = []
for s in S:
    best = [r for r in L if r['eb'] == s['best_eb'] and abs(float(r['nu_lo_GHz']) - float(s['best_nu_lo_GHz'])) < 1e-3]
    mult = float(best[0]['p90_mult_adopted']) if best else None
    navg = None
    e = float(s['eirp90_W'])
    own = float(s['own_factor']) if s['own_factor'] else None
    rows.append(dict(system=s['designation'], basis=s['basis'], own_factor=own,
                     adopted_mult=mult, kappa=KAPPA,
                     uses_class_factor=(own is not None and mult is not None and
                                        min(abs(mult - KAPPA * RHO[k]) for k in ('A1', 'A2', 'A4')) < 1e-6),
                     eirp90_W=e, eirp90_own_W=(e * own / KAPPA) if own else e,
                     bounded=s['designation'] not in POS_COND))
inj = [r for r in rows if r['basis'] == 'measured']
B = [r for r in rows if r['bounded']]
med = statistics.median(r['eirp90_W'] for r in B)
med_own = statistics.median(r['eirp90_own_W'] for r in B)
n15 = sum(1 for r in B if r['eirp90_W'] <= 1e15)
n15_own = sum(1 for r in B if r['eirp90_own_W'] <= 1e15)
out = dict(generator='daggers_a5.py', kappa=KAPPA, rho=RHO, n_systems=len(rows), n_bounded=len(B),
           n_injected=len(inj), n_injected_bounded=sum(1 for r in inj if r['bounded']),
           all_injected_use_class_factor=all(r['uses_class_factor'] for r in inj),
           median_W=med, median_own_W=med_own, n_reach_1e15=n15, n_reach_1e15_own=n15_own,
           own_over_kappa={r['system']: round(r['own_factor'] / KAPPA, 4) for r in inj},
           n_transferred_inside=sum(1 for r in B if r['basis'] in ('interpolated', 'measured')),
           n_transferred_inside_excl_injected=sum(1 for r in B if r['basis'] == 'interpolated'),
           n_extrapolated=sum(1 for r in B if r['basis'] == 'extrapolated'))
json.dump(dict(out, rows=rows), open(os.path.join(OUTD, 'daggers_a5.json'), 'w'), indent=1)
with open(os.path.join(OUTD, 'daggers_a5.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(inj)
print(json.dumps(out, indent=1))
