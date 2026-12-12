#!/usr/bin/env python3
"""P3 r42 (FREEZE_r42 §5): candidate fields from the ONE fresh obscore query (p3_query.py), with the code of R1's
a_query.py (criteria 1-2) and a_select.py (criterion 3 + public + on-source >= 600 s; criterion 4's 'one EB per MOUS,
the smallest public ASDM') unchanged; size cap raised to <= 30 GB; every MOUS of R1 rows 1-73 excluded; order by ASDM
size ascending; at most 200 fields.  Criterion 6 (pipeline calapply delivery) is applied when the block is processed
(a block that fails calibration is recorded and skipped), as in R1.
usage: p3_select.py obscore.xml.gz rows73.csv OUTDIR"""
import sys, re, json, time, gzip, hashlib, warnings
import numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
warnings.filterwarnings('ignore')
from astropy.table import Table
from astroquery.alma import Alma
Alma.archive_url = 'https://almascience.eso.org'
SRC, R73, OUT = sys.argv[1:4]
d = Table.read(gzip.open(SRC), format='votable').to_pandas()
for c in d.columns:
    if d[c].dtype == object:
        d[c] = d[c].map(lambda x: x.decode() if isinstance(x, bytes) else x)
print('rows', len(d))
# ---- a_query.py (criteria 1-2), verbatim filters
a = d[(d.antenna_arrays.astype(str).str.contains('CM')) & (~d.antenna_arrays.astype(str).str.contains('DA|DV|PM'))]
a = a[a.band_list.astype(str).isin(['6', '7'])]
a = a[a.is_mosaic.astype(str).isin(['F', 'False', '0'])]
a = a[a.science_observation.astype(str).isin(['T', 'True', '1'])]
def minres(fsup):
    r = [float(x) for x in re.findall(r',\s*([\d.]+)kHz', str(fsup))]
    return min(r) if r else np.nan
a = a.assign(minres_kHz=a.frequency_support.map(minres))
a = a[a.minres_kHz <= 1000]
print('a_query', len(a), a.member_ous_uid.nunique())
N12 = a.member_ous_uid.nunique()
# ---- a_select.py (criterion 3, public, on-source >= 600 s), verbatim
a = a[a.scientific_category.isin(['Active galaxies', 'Galaxy evolution', 'Cosmology'])]
a = a[a.data_rights.astype(str) == 'Public']
g = a.groupby('member_ous_uid').agg(proj=('proposal_id', 'first'), cat=('scientific_category', 'first'),
                                     tgt=('target_name', 'first'), ntgt=('target_name', 'nunique'), band=('band_list', 'first'),
                                     res=('minres_kHz', 'min'), texp=('t_exptime', 'max'), ra=('s_ra', 'first'), dec=('s_dec', 'first')).reset_index()
g = g[g.texp >= 600]
N_EL_IN73 = int(g.member_ous_uid.isin(set(pd.read_csv(R73).member_ous_uid)).sum())
r73 = pd.read_csv(R73)
excl = set(r73.member_ous_uid)
n_all = len(g)
g = g[~g.member_ous_uid.isin(excl)].reset_index(drop=True)
print('eligible MOUS', n_all, 'minus rows 1-73 ->', len(g), flush=True)
g.to_csv(OUT + '/p3_mous_eligible.csv', index=False)

def info(r):
    for att in range(4):
        try:
            inf = Alma.get_data_info(r.member_ous_uid, expand_tarfiles=False); break
        except Exception as e:
            print('retry', r.member_ous_uid, e, flush=True); time.sleep(15); inf = None
    if inf is None:
        return dict(r, status='INFO_FAIL')
    asdm = []
    for row in inf:
        u = str(row['access_url'])
        if u.endswith('.asdm.sdm.tar'):
            try:
                sz = int(row['content_length'])
            except Exception:
                sz = None
            asdm.append((sz, u.split('/')[-1]))
    asdm = [x for x in asdm if x[0]]
    if not asdm:
        return dict(r, status='NO_ASDM')
    sz, fn = min(asdm)
    eb = re.search(r'uid___(A00\d_[^.]+)\.asdm', fn).group(1)
    return dict(r, eb=eb, asdm=fn, size_GB=sz / 1e9, n_eb=len(asdm), status='OK')

with ThreadPoolExecutor(6) as ex:
    rows = list(ex.map(lambda t: info(t[1]), g.iterrows()))
COLS = list(g.columns) + ['eb', 'asdm', 'size_GB', 'n_eb', 'status']
s = pd.DataFrame(rows, columns=COLS)          # (an empty candidate set still writes headed files)
s.to_csv(OUT + '/p3_mous_sizes.csv', index=False)
ok = s[s.status == 'OK']
sel = ok[ok.size_GB.astype(float) <= 30].sort_values(['size_GB', 'eb']).head(200).reset_index(drop=True)
sel.insert(0, 'p3_row', np.arange(1, len(sel) + 1))
sel.to_csv(OUT + '/p3_selected.csv', index=False)
meta = dict(utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), source=SRC,
            source_sha256=hashlib.sha256(open(SRC, 'rb').read()).hexdigest(),
            n_obscore_rows=len(d), n_crit12_mous=int(N12), n_eligible_mous_before_excl=n_all, n_after_excl=len(g), n_eligible_in_rows73=N_EL_IN73, n_rows73=int(len(r73)),
            n_info_fail=int((s.status == 'INFO_FAIL').sum()), n_no_asdm=int((s.status == 'NO_ASDM').sum()),
            n_le30=int((ok.size_GB.astype(float) <= 30).sum()), n_gt30=int((ok.size_GB.astype(float) > 30).sum()), n_selected=len(sel),
            files={f: hashlib.sha256(open(OUT + '/' + f, 'rb').read()).hexdigest()
                   for f in ('p3_mous_eligible.csv', 'p3_mous_sizes.csv', 'p3_selected.csv')})
json.dump(meta, open(OUT + '/p3_selected.meta.json', 'w'), indent=1)
print(json.dumps(meta, indent=1))
print(sel[['p3_row', 'eb', 'tgt', 'cat', 'band', 'res', 'texp', 'size_GB']].to_string())
