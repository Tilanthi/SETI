#!/usr/bin/env python3
r"""s2_splat_query.py -- r38-S2 (A8): ONE Splatalogue query per crossing, frozen to json.

Run by hand (network); nothing in the paper build makes a network call.  The output
`lines_query_r38.json` is the dated, raw record read by lines_r38.py.

Query, per crossing: Splatalogue (splatalogue.online, via astroquery) line lists CDMS + JPL,
ALL species, upper-state energy E_u < 150 K (server-side), over the stellar-frame frequency
nu_star * (1 -/+ HALFWIDTH_KMS / c).  Every returned row is stored (raw); the intensity cut
(log10 A_ul >= AIJ_CUT) is applied by lines_r38.py, not here, so the raw record is complete.

Targets (from the tree's own ledger.json and r37inputs/A4/six_cells_A4.json):
  the 5 crossings toward the Lupus star (4 unattributed + the attributed CO(2-1), for reference),
  the 61 Vir field leader, the 6 HD 14055 crossings of the ledger, and the 6 weaker cells (Table 7).

Also, for the Lupus star only, the WHOLE fine window holding each unattributed crossing is queried (0.5 GHz
chunks, same lists and E_u cut, padded by 300 km/s), so the v4.37 sentence about the dense-gas transitions 'in these
windows' can be recomputed over every transition of those species.

Usage: s2_splat_query.py LEDGER_JSON SIX_CELLS_JSON PER_TARGET_CSV OUT_JSON
"""
import json
import re
import subprocess
import sys
import time

import astropy.units as u
from astroquery.splatalogue import Splatalogue

C = 299792.458
HALFWIDTH_KMS = 500.0
EU_MAX = 150.0
LEDGER, SIX, CATCSV, OUT = sys.argv[1:5]
import csv


def clean(s):
    s = re.sub(r'<[^>]*>', '', str(s))
    s = s.replace('&Delta;', 'D').replace('&nbsp;', ' ').replace('&Sigma;', 'Sigma').replace('&Pi;', 'Pi')
    return re.sub(r'\s+', ' ', s).strip()


def num(v):
    try:
        x = float(v)
        return x
    except (TypeError, ValueError):
        m = re.search(r'-?\d+\.?\d*', clean(v))
        return float(m.group()) if m else None


def freq_ghz(r):
    for k in ('orderedfreq',):
        try:
            f = float(r[k])
            if f == f and f > 0:
                return f / 1000.0
        except (TypeError, ValueError, KeyError):
            pass
    f = num(r['measFreq'])
    return f / 1000.0 if f and f > 1000 else f


def query(a, b):
    for att in range(6):
        try:
            return Splatalogue.query_lines(a * u.GHz, b * u.GHz, line_lists=['CDMS', 'JPL'],
                                           energy_max=EU_MAX, energy_type='eu_k', cache=False)
        except Exception as e:  # noqa: BLE001
            print('  retry %d %.4f-%.4f %s' % (att, a, b, e), flush=True)
            time.sleep(3 + 5 * att)
    raise SystemExit('QUERYFAIL %.4f-%.4f' % (a, b))


L = json.load(open(LEDGER))['rows']
T = []
for r in L:
    s = r['star'].replace(' ', '')
    grp = None
    if s.startswith('ALMAJ1537'):
        grp = 'lupus'
    elif s.startswith('61Vir') and r['eb'].endswith('X82f'):
        grp = '61vir_leader'
    elif s.startswith('HD14055') or s.startswith('HD~14055'):
        grp = 'hd14055'
    if grp:
        T.append(dict(group=grp, star=r['display'].replace('~', ' '), eb=r['eb'], f_topo=r['freq'],
                      f_star=r['freq_stellar'], tstar=r['tstar'], attributed=r['attributed'],
                      v_bary=r['frame']['v_bary'], v_sys=r['frame']['v_sys'],
                      mask_line=r['line'], mask_dv=r['dv_stellar']))
for x in json.load(open(SIX)):
    T.append(dict(group='weaker_cell', star=x['star'], eb=x['eb'], f_topo=x['f_topo_GHz'], f_star=x['f_star_GHz'],
                  tstar=x['T'], attributed=False, mask_line=x['nearest_line'], mask_dv=x['nearest_line_offset_kms'],
                  window=x['window']))
assert sum(t['group'] == 'lupus' for t in T) == 5 and sum(t['group'] == 'hd14055' for t in T) == 6
assert sum(t['group'] == '61vir_leader' for t in T) == 1 and sum(t['group'] == 'weaker_cell' for t in T) == 6

CAT = list(csv.DictReader(open(CATCSV)))
WIN = []
for t in T:
    if t['group'] != 'lupus' or t['attributed']:
        continue
    w = [r for r in CAT if r['eb'] == t['eb'] and min(float(r['flo_GHz']), float(r['fhi_GHz'])) - 1e-6 <= t['f_topo']
         <= max(float(r['flo_GHz']), float(r['fhi_GHz'])) + 1e-6]
    assert len(w) == 1, (t['eb'], t['f_topo'], len(w))
    lo, hi = sorted((float(w[0]['flo_GHz']), float(w[0]['fhi_GHz'])))
    t['window_sky'] = [lo, hi]
    key = (t['eb'], round(lo, 6))
    if key not in [(x['eb'], round(x['sky'][0], 6)) for x in WIN]:
        WIN.append(dict(eb=t['eb'], sky=[lo, hi]))

qdate = subprocess.check_output(['date', '-u', '+%Y-%m-%dT%H:%M:%SZ']).decode().strip()
for t in T:
    a = t['f_star'] * (1 - HALFWIDTH_KMS / C)
    b = t['f_star'] * (1 + HALFWIDTH_KMS / C)
    tab = query(a, b)
    rows = []
    for r in tab:
        rows.append(dict(f=freq_ghz(r), name=clean(r['name']), chem=clean(r['chemical_name']),
                         qn=clean(r['resolved_QNs']), ll=clean(r['linelist']), eu=num(r['upper_state_energy_K']),
                         aij=num(r['aij']), sijmu2=num(r['sijmu2']), in_space=clean(r['transition_in_space']),
                         tag=clean(r['moleculeTag'])))
    t.update(q_lo=a, q_hi=b, n_raw=len(rows), raw=rows)
    print('%-14s %-28s %10.5f  %4d rows' % (t['group'], t['star'][:28], t['f_star'], len(rows)), flush=True)

for w in WIN:
    a, b = w['sky'][0] * (1 - 300.0 / C), w['sky'][1] * (1 + 300.0 / C)
    rows, x = [], a
    while x < b - 1e-9:
        y = min(x + 0.5, b)
        for r in query(x, y):
            f = freq_ghz(r)
            if f is not None and x - 1e-9 <= f < y:
                rows.append(dict(f=f, name=clean(r['name']), chem=clean(r['chemical_name']),
                                 qn=clean(r['resolved_QNs']), ll=clean(r['linelist']),
                                 eu=num(r['upper_state_energy_K']), aij=num(r['aij']), sijmu2=num(r['sijmu2']),
                                 in_space=clean(r['transition_in_space']), tag=clean(r['moleculeTag'])))
        x = y
    w.update(q_lo=a, q_hi=b, n_raw=len(rows), raw=rows)
    print('window %s %.4f-%.4f  %d rows' % (w['eb'], a, b, len(rows)), flush=True)

json.dump(dict(windows=WIN, generator='s2_splat_query.py', service='splatalogue.online via astroquery %s'
               % __import__('astroquery').__version__, query_date=qdate, line_lists=['CDMS', 'JPL'],
               eu_max_K=EU_MAX, halfwidth_kms=HALFWIDTH_KMS, frame='stellar (ledger f_stellar: v_r = 0 where '
               'no RV)', targets=T), open(OUT, 'w'), indent=0)
print('wrote', OUT, qdate)
