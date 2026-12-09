import pandas as pd, json, re, numpy as np
M=pd.read_parquet('out/xmatch_rows.parquet')
DL=json.load(open('out/datalink.json'))
known=set(open('data/known_ebs_chain.txt').read().split())|set(open('data/known_ebs_hydpaths.txt').read().split())
scope=json.load(open('data/scope_mous.json'))
for v in scope.values(): known|=set(v)
main=json.load(open('data/main_gaia.json')); mainid={x[2]:x for x in main}
G=pd.read_parquet('data/gaia40.parquet') if False else None
rows=[]
for m,files in DL.items():
    for f in files:
        if f['sem']=='#progenitor' and '.asdm.sdm.tar' in f['url']:
            eb=re.search(r'uid___(A00\d_X[0-9a-f]+_X[0-9a-f]+)',f['url']).group(1)
            rows.append(dict(member_ous_uid=m,eb=eb,size_GB=f['size']/1e9))
E=pd.DataFrame(rows)
print('progenitor EBs',len(E),'unique',E.eb.nunique())
E['known']=E.eb.isin(known)
print('known',E.known.sum(),'NEW',(~E.known).sum())
SOLAR=re.compile(r'^(sun|jupiter|saturn|mars|venus|uranus|neptune|moon|.*wirtanen|.*comet|.*io$|titan|ganymede|callisto|europa|ceres|pluto)',re.I)
M['solar']=M.target_name.str.match(SOLAR)|M.scientific_category.str.lower().str.contains('solar system')
def parse_fs(s):
    out=[]
    for m in re.finditer(r'\[(\d+\.?\d*)\.\.(\d+\.?\d*)GHz,(\d+\.?\d*)([kM]?Hz)',s):
        lo,hi,res,u=float(m.group(1)),float(m.group(2)),float(m.group(3)),m.group(4)
        res_hz=res*{'kHz':1e3,'MHz':1e6,'Hz':1}[u]
        out.append((lo,hi,res_hz))
    return out
M['spws']=M.frequency_support.apply(parse_fs)
M['n_fine']=M.spws.apply(lambda L: sum(1 for a in L if a[2]<=3.91e6))
M['n_spw']=M.spws.apply(len)
M['main']=M.source_id.isin(set(mainid))
J=E.merge(M,on='member_ous_uid',how='left')
J.to_pickle('out/eb_star_rows.pkl')
N=J[(~J.known)&(~J.solar)]
print('new EB-star rows (non-solar)',len(N),'EBs',N.eb.nunique(),'stars',N.source_id.nunique())
print(N.groupby(['member_ous_uid']).agg(n_eb=('eb','nunique'),GB=('size_GB','sum'),prop=('proposal_id','first'),tgt=('target_name','first'),
   band=('band_list','first'),main=('main','max'),nfine=('n_fine','max'),nspw=('n_spw','max'),resp=('resp_lowfreq','max'),mos=('mosaic','max'),
   arr=('array','first'),rel=('obs_release_date','first'),t=('t_min','min'),nstar=('source_id','nunique')).sort_values('rel').to_string())
K=J[(J.known)]
print('known EB rows',len(K))
