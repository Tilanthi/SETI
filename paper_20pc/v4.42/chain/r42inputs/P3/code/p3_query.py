#!/usr/bin/env python3
"""P3 r42 (FREEZE_r42 §5, WP-B2 step 7): the ONE fresh ALMA obscore query, taken before any field is read.
Server-side pre-filter = criterion 1 parts that are pure string tests (CM antennas, Band 6/7); every criterion is then
applied client-side with the code of R1's a_query.py / a_select.py (p3_select.py).  Output: obscore_p3_<date>.xml (VOTable)
+ its sha256 + query text + UTC time."""
import sys, json, time, hashlib
from astroquery.alma import Alma
OUT = sys.argv[1]
Alma.archive_url = 'https://almascience.eso.org'
Q = ("SELECT * FROM ivoa.obscore WHERE antenna_arrays LIKE '%CM%' AND (band_list = '6' OR band_list = '7')")
t0 = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
for att in range(4):
    try:
        r = Alma.query_tap(Q, maxrec=2000000).to_table(); break
    except Exception as e:
        print('retry', e, flush=True); time.sleep(30)
t1 = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
r.write(OUT, format='votable', overwrite=True)
df = r
sha = hashlib.sha256(open(OUT, 'rb').read()).hexdigest()
meta = dict(query=Q, service='https://almascience.eso.org/tap (astroquery Alma.query_tap)', start_utc=t0, end_utc=t1,
            n_rows=len(df), file=OUT, sha256=sha)
json.dump(meta, open(OUT + '.meta.json', 'w'), indent=1)
print(json.dumps(meta, indent=1))
