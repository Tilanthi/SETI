#!/usr/bin/env python3
"""POSTHOC tier (labelled; not pre-registered): within +-50 km/s, species detected in space with <= 4 atoms, ground state, Eu <= 150 K,
log10 I(300 K) >= -5; main isotopologue vs rarer isotopologue listed separately. Reads lines/jplcdms_*_pm300.ecsv via lines_check_r53."""
import json, re
from collections import Counter
from astropy.table import Table
import importlib.util
spec = importlib.util.spec_from_file_location('lc', '<work>/SETI/review_r53/code/N/lines_check_r53.py')
OUT = '<work>/SETI/review_r53/results/N/lines'
src = open('<work>/SETI/review_r53/code/N/lines_check_r53.py').read().split('cells = re.findall')[0]
g = {}
exec(src, g)
canon, isotopic, excited = g['canon'], g['isotopic'], g['excited']
DET = dict(json.load(open(OUT + '/detected_species_canon.json')))
C = 299792.458
seven = json.load(open('<work>/SETI/review_r53/results/N/n_r53_so.json'))['seven']
res = []
for x in seven:
    tg = x['star'].split(' Gaia')[0].replace(' ', '')
    t = Table.read(OUT + '/jplcdms_%s_pm300.ecsv' % tg)
    f0 = x['f_star'] * 1e3
    hits = []
    for r in t:
        dv = -(r['f_MHz'] - f0) / f0 * C
        if abs(dv) > 50:
            continue
        cn = canon(r['name'])
        if not cn or cn not in DET:
            continue
        natoms = sum(int(n) for n in re.findall(r'[A-Z][a-z]?(\d+)', cn))
        eu = (r['elo_cm'] + r['f_MHz'] / 29979.2458) * 1.438777
        if natoms <= 4 and not excited(r['name']) and eu <= 150 and r['lgint'] >= -5:
            hits.append(dict(cat=str(r['cat']), name=str(r['name']), dv=round(dv, 1), eu=round(eu), lgint=round(float(r['lgint']), 2),
                             qn=str(r['qn']), iso=isotopic(r['name'])))
    hits.sort(key=lambda h: abs(h['dv']))
    res.append(dict(star=x['star'], f_star=x['f_star'], hits=hits))
    print(x['star'][:10], round(x['f_star'], 5), [(h['cat'], h['name'], h['dv'], h['eu'], h['lgint'], 'iso' if h['iso'] else 'main') for h in hits])
json.dump(res, open(OUT + '/lines_tier_posthoc_r53.json', 'w'), indent=1)
