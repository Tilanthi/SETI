#!/usr/bin/env python3
r"""s3_splat_query.py -- r42-S3 (WP-B4): ONE Splatalogue query per row of the candidate table, frozen to json.gz.

Run by hand (network); the paper build makes no network call.  Same recipe as r38inputs/S2/notes/s2_splat_query.py
(the dated record lines_r38.py reads): splatalogue.online via astroquery, line lists CDMS + JPL, ALL species, upper-state
energy E_u < 150 K (server side), over the stellar-frame frequency nu_star (1 -/+ 500 km/s / c).  Every returned row is
stored; the intensity cut (log10 A_ul >= -6) and the common-species rule are applied by the generator (s3_r42.py).

Targets: every row of the candidate table as s3_core builds it from the chain (main-sample candidates outside either
mask, secondary peaks, HD 14055's additional observations), plus, with --p1 FILE, the WP-A3 windows' candidates.
Rows already in the output file (same eb and nu_star to 1e-6 GHz) are kept, not re-queried, so the P1 rerun only
queries new candidates (its own query date is recorded per target).

Usage: s3_splat_query.py CHAIN EXTRA_DIR OUT_JSON_GZ [--p1 P1_HANDOFF_CSV]
"""
import gzip
import json
import os
import re
import subprocess
import sys
import time

import astropy.units as u
from astroquery.splatalogue import Splatalogue

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s3_core as S  # noqa: E402

C = 299792.458
HALFWIDTH_KMS = 500.0
EU_MAX = 150.0
CH, XD, OUT = sys.argv[1:4]
P1 = sys.argv[sys.argv.index('--p1') + 1] if '--p1' in sys.argv else None


def clean(s):
    s = re.sub(r'<[^>]*>', '', str(s))
    s = s.replace('&Delta;', 'D').replace('&nbsp;', ' ').replace('&Sigma;', 'Sigma').replace('&Pi;', 'Pi')
    return re.sub(r'\s+', ' ', s).strip()


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        m = re.search(r'-?\d+\.?\d*', clean(v))
        return float(m.group()) if m else None


def freq_ghz(r):
    try:
        f = float(r['orderedfreq'])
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


ch = S.Chain(CH, p1=P1)
ch.masks()
A = S.Assemble(ch, XD)
A.lookups()
ROWS = A.rows(ch.classify(ch.windows()))
old = json.load(gzip.open(OUT, 'rt')) if os.path.exists(OUT) else dict(targets=[])
have = {(t['eb'], round(t['f_star'], 6)): t for t in old['targets']}
T = []
for r in ROWS:
    k = (r['eb'], round(r['f_star'], 6))
    if k in have:
        T.append(have[k])
        continue
    a, b = r['f_star'] * (1 - HALFWIDTH_KMS / C), r['f_star'] * (1 + HALFWIDTH_KMS / C)
    qd = subprocess.check_output(['date', '-u', '+%Y-%m-%dT%H:%M:%SZ']).decode().strip()
    rows = []
    for x in query(a, b):
        rows.append(dict(f=freq_ghz(x), name=clean(x['name']), chem=clean(x['chemical_name']),
                         qn=clean(x['resolved_QNs']), ll=clean(x['linelist']), eu=num(x['upper_state_energy_K']),
                         aij=num(x['aij']), in_space=clean(x['transition_in_space'])))
    T.append(dict(block=r['block'], star=r['star'], eb=r['eb'], f_topo=r['f_topo'], f_star=r['f_star'], T=r['T'],
                  q_lo=a, q_hi=b, query_date=qd, n_raw=len(rows), raw=rows))
    have[k] = T[-1]
    print('%s %-24s %-20s %10.5f %4d rows' % (r['block'], r['star'][:24], r['eb'], r['f_star'], len(rows)), flush=True)
json.dump(dict(generator='s3_splat_query.py', service='splatalogue.online via astroquery %s'
               % __import__('astroquery').__version__, line_lists=['CDMS', 'JPL'], eu_max_K=EU_MAX,
               halfwidth_kms=HALFWIDTH_KMS, frame='stellar (v_sys = 0 where none)', targets=T),
          gzip.open(OUT, 'wt'), indent=0)
print('wrote', OUT, len(T), 'targets')
