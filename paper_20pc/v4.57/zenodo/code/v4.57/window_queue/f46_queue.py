# r46 Phase F queue: (1) all 468 still-mirrored windows (EB-granular), (2) every 12 m fine window with scaled noise, (3) early-cycle EBs carrying the parallax factor
import pandas as pd, json, csv
S='<work>/SETI/'
am=json.load(open(S+'r43build/i43/chain/archive_meta_v381.json'))
size={e:b/1e9 for v in am['mous'].values() for e,b in v.get('sizes',{}).items()}
f=pd.read_csv(S+'review_r45/results/F/f_windows.csv'); r=f[~f.reread]
w=pd.read_csv(S+'review_r45/results/N/window_inventory_r45.csv'); sc=w[w.adkind=='scaled']
c4=[x for x in csv.DictReader(open(S+'r45build/i45/chain/r2c4/window_limits.csv')) if x.get('c4_response')]
C4={x['eb']:x['system'] for x in c4}
arr={**dict(zip(r.eb,r.array)),**dict(zip(sc.eb,sc.array))}
star={**dict(zip(r.eb,r.star)),**dict(zip(sc.eb,sc.star))}
rows=[]
for e in sorted(set(r.eb)|set(sc.eb)|set(C4)):
    why=[]
    if e in set(r.eb): why.append('mirrored')
    if e in set(sc.eb): why.append('noise12m')
    if e in C4: why.append('earlycycle')
    rows.append(dict(eb=e,star=star.get(e,C4.get(e)),array=arr.get(e,'?'),asdm_GB=size.get(e),reason='+'.join(why),
        n_mirrored_windows=int((r.eb==e).sum()),n_mirrored_fine=int(((r.eb==e)&(r.search_class=='A')).sum()),n_scaled_fine=int((sc.eb==e).sum())))
q=pd.DataFrame(rows)
q['prio']=q.reason.map(lambda s: 0 if 'mirrored' in s and 'noise' not in s else (1 if 'early' in s else 2))
q=q.sort_values(['prio','asdm_GB']).reset_index(drop=True)
q.to_csv(S+'review_r46/results/F/x46_queue_v1.csv',index=False)
print(q.reason.value_counts().to_dict()); print('EBs',len(q),'GB',round(q.asdm_GB.sum()),'unsized',q.asdm_GB.isna().sum())
print(q.groupby('prio').agg(n=('eb','size'),GB=('asdm_GB','sum'),mx=('asdm_GB','max')))
print(q.groupby('array').agg(n=('eb','size'),GB=('asdm_GB','sum')))
print(q[q.asdm_GB.isna()]); print(q[q.reason.str.contains('early')])
