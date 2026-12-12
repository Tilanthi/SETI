import pandas as pd, glob, re, numpy as np
fs=sorted(glob.glob('/data/work/astra-pa/SETI/r39/T6/data/chunks/obscore_*.parquet'))
d=pd.concat([pd.read_parquet(f) for f in fs],ignore_index=True)
print(len(d), d.columns.tolist())
a=d[(d.antenna_arrays.str.contains('CM'))&(~d.antenna_arrays.str.contains('DA|DV|PM'))]
a=a[a.band_list.astype(str).isin(['6','7'])]
a=a[a.is_mosaic.astype(str).isin(['F','False','0'])]
a=a[a.science_observation.astype(str).isin(['T','True','1'])]
def minres(fsup):
    r=[float(x) for x in re.findall(r',\s*([\d.]+)kHz',fsup)]
    return min(r) if r else np.nan
a=a.assign(minres_kHz=a.frequency_support.map(minres))
a=a[a.minres_kHz<=1000]
print(len(a), a.member_ous_uid.nunique())
print(a.groupby('scientific_category').member_ous_uid.nunique())
a.to_parquet('tmp/a_cand.parquet')
