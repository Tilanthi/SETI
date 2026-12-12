#!/usr/bin/env python3
"""r37-A5 item 8 (Claude C15): the 16 attributed crossings 'with supporting evidence',
by type of evidence (recurrence / second transition / catalogued gas), read from the
chain's own record linesupport_r18.json (rows, routes).  Counts per route (overlapping)
and per exclusive combination.  Writes results/A5/support_a5.json and .csv.
Also (C13) the set composition of the 75 crossings, from crossings_all_a5.csv.
"""
import csv, json, os
from collections import Counter
CH = '/workspace/SETI/paper_20pc/v4.36/chain'
OUTD = '/workspace/SETI/referee_r37/results/A5'
D = json.load(open(os.path.join(CH, 'linesupport_r18.json')))
rows = D['rows']
sup = [r for r in rows if r['routes']]
per_route = Counter(q for r in sup for q in r['routes'])
combo = Counter('+'.join(sorted(r['routes'])) for r in sup)
first = Counter(('recurrence' if 'recurrence' in r['routes'] else
                 'transition' if 'transition' in r['routes'] else 'gas') for r in sup)
with open(os.path.join(OUTD, 'support_a5.csv'), 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['star', 'eb', 'freq_topo_GHz', 'line', 'dv_stellar_kms', 'tstar', 'routes'])
    for r in sorted(rows, key=lambda r: (r['display'], r['freq'])):
        w.writerow([r['display'], r['eb'], '%.4f' % r['freq'], r['line'], '%+.1f' % r['dv_stellar'],
                    '%.2f' % r['tstar'], '+'.join(r['routes']) or 'coincidence only'])
# C13: composition of the crossings by set
TAIL = {'A002_X1190de8_Xd526', 'A002_X11adad7_X25c5e'}
cs = Counter()
for r in csv.DictReader(open(os.path.join(OUTD, 'crossings_all_a5.csv'))):
    s = r['set']
    if s == 'census_or_tail':
        s = 'archival_tail' if r['eb'] in TAIL else 'census'
    cs[s] += 1
dep = sum(1 for _ in csv.DictReader(open(os.path.join(
    CH, 'ALMA_Technosignatures_40pc', 'candidates', 'threshold_crossings.csv'))))
out = dict(generator='support_a5.py', n_attributed=len(rows), n_supported=len(sup),
           per_route_overlapping=dict(per_route), exclusive_combinations=dict(combo),
           hierarchical_first_route=dict(first),
           chain_diagnostics={k: D['diagnostics'].get(k) for k in ('n_recurrence', 'n_second_transition', 'n_catalogued_gas')}
           if isinstance(D.get('diagnostics'), dict) else None,
           crossings_by_set=dict(cs), n_crossings_all_sets=sum(cs.values()),
           deposit_threshold_crossings_rows=dep, deposit_has_set_column=False)
json.dump(out, open(os.path.join(OUTD, 'support_a5.json'), 'w'), indent=1)
print(json.dumps(out, indent=1))
