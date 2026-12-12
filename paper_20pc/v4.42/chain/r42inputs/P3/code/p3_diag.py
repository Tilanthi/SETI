import sys, re, gzip, warnings, numpy as np, pandas as pd
warnings.filterwarnings('ignore')
from astropy.table import Table
d = Table.read(gzip.open(sys.argv[1]), format='votable').to_pandas()
for c in d.columns:
    if d[c].dtype == object:
        d[c] = d[c].map(lambda x: x.decode() if isinstance(x, bytes) else x)
a = d[(d.antenna_arrays.astype(str).str.contains('CM')) & (~d.antenna_arrays.astype(str).str.contains('DA|DV|PM'))]
print('CM-only rows', len(a), a.member_ous_uid.nunique())
a = a[a.band_list.astype(str).isin(['6', '7'])]; print('band', a.member_ous_uid.nunique())
print('is_mosaic values', a.is_mosaic.astype(str).value_counts().to_dict())
a = a[a.is_mosaic.astype(str).isin(['F', 'False', '0'])]; print('single', a.member_ous_uid.nunique())
print('sci_obs', a.science_observation.astype(str).value_counts().to_dict())
a = a[a.science_observation.astype(str).isin(['T', 'True', '1'])]
mr = a.frequency_support.map(lambda f: min([float(x) for x in re.findall(r',\s*([\d.]+)kHz', str(f))] or [np.nan]))
print('minres NaN rows', int(mr.isna().sum()))
a = a[mr <= 1000]; print('fine', a.member_ous_uid.nunique())
print(a.groupby('scientific_category').member_ous_uid.nunique().to_dict())
print('data_rights', a.data_rights.astype(str).value_counts().to_dict())
e = a[a.scientific_category.isin(['Active galaxies', 'Galaxy evolution', 'Cosmology'])]
print('extragal MOUS', e.member_ous_uid.nunique())
p = e[e.data_rights.astype(str) == 'Public']; print('public', p.member_ous_uid.nunique())
nonpub = e[e.data_rights.astype(str) != 'Public']
print('non-public extragal MOUS', nonpub.member_ous_uid.nunique(), 'release dates', sorted(nonpub.obs_release_date.astype(str).unique())[:10])
t = p.groupby('member_ous_uid').t_exptime.max()
print('texp>=600', int((t >= 600).sum()), 'texp<600', int((t < 600).sum()))
r73 = set(pd.read_csv(sys.argv[2]).member_ous_uid)
el = set(t[t >= 600].index)
print('eligible == rows1-73 ?', el == r73, len(el - r73), len(r73 - el))
