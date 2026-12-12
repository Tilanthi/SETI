"""R1 (a) block selection per PRESTATED_R1a.md (rules 1-6)."""
import pandas as pd, json, re, time, warnings
warnings.filterwarnings('ignore')
from astroquery.alma import Alma
Alma.archive_url = 'https://almascience.eso.org'
a = pd.read_csv('tmp/a_cand.csv')
a = a[a.scientific_category.isin(['Active galaxies', 'Galaxy evolution', 'Cosmology'])]
a = a[a.data_rights.astype(str) == 'Public']
g = a.groupby('member_ous_uid').agg(proj=('proposal_id', 'first'), cat=('scientific_category', 'first'),
                                     tgt=('target_name', 'first'), ntgt=('target_name', 'nunique'), band=('band_list', 'first'),
                                     res=('minres_kHz', 'min'), texp=('t_exptime', 'max'), ra=('s_ra', 'first'), dec=('s_dec', 'first')).reset_index()
g = g[g.texp >= 600]
print(len(g), flush=True)
rows = []
for _, r in g.iterrows():
    for att in range(3):
        try:
            info = Alma.get_data_info(r.member_ous_uid, expand_tarfiles=False); break
        except Exception as e:
            print('retry', r.member_ous_uid, e, flush=True); time.sleep(10); info = None
    if info is None:
        continue
    asdm = []
    for row in info:
        u = str(row['access_url'])
        if u.endswith('.asdm.sdm.tar'):
            try:
                sz = int(row['content_length'])
            except Exception:
                sz = None
            asdm.append((sz, u.split('/')[-1]))
    asdm = [x for x in asdm if x[0]]
    if not asdm:
        continue
    sz, fn = min(asdm)
    eb = re.search(r'uid___(A00\d_[^.]+)\.asdm', fn).group(1)
    rows.append(dict(r, eb=eb, asdm=fn, size_GB=sz / 1e9, n_eb=len(asdm)))
    print(rows[-1]['member_ous_uid'], eb, round(sz / 1e9, 2), flush=True)
s = pd.DataFrame(rows)
s = s[s.size_GB <= 8].sort_values('size_GB')
s.to_csv('tmp/a_selected_all.csv', index=False)
print(len(s))
