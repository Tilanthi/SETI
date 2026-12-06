import pandas as pd, json, time, sys, re
from astroquery.alma import Alma
Alma.archive_url='https://almascience.eso.org'
M=pd.read_parquet('out/xmatch_rows.parquet')
mous=sorted(set(M.member_ous_uid))
out={}
try: out=json.load(open('out/datalink.json'))
except Exception: pass
for i,m in enumerate(mous):
    if m in out: continue
    for att in range(4):
        try:
            t=Alma.get_data_info(m, expand_tarfiles=False)
            rows=[]
            for r in t:
                rows.append(dict(url=str(r['access_url']),size=int(r['content_length']) if str(r['content_length']).isdigit() else -1,
                                 sem=str(r['semantics']),ct=str(r['content_type'])))
            out[m]=rows; break
        except Exception as e:
            print('retry',m,e,flush=True); time.sleep(10)
    print(i,m,len(out.get(m,[])),flush=True)
    if i%10==0: json.dump(out,open('out/datalink.json','w'))
json.dump(out,open('out/datalink.json','w'))
print('done')
