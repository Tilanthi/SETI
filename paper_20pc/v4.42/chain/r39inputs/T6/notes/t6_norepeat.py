#!/usr/bin/env python3
"""T6 (b): for the 20 Class A systems without a separated same-frequency repeat, list every public block
(xmatch) with a fine-channel window, its data-set status, and whether it overlaps in frequency an existing
Class A window of that system from a block > 1 d away (session rule as confirm_r20)."""
import pandas as pd, json, csv, collections
D='/workspace/SETI/paper_20pc/v4.38/chain/'
T6='/workspace/SETI/referee_r39/results/T6/'
J=pd.read_csv(T6+'hyd_out/eb_star_rows.csv'); J['spws']=J.spws.apply(json.loads)
main=json.load(open(T6+'main_gaia.json'))
no=json.load(open(T6+'norepeat20_systems.json'))
CAT=list(csv.DictReader(open(D+'per_target_results_v3.99.csv')))
sysof={}
for r in CAT: sysof.setdefault(r['star_name'],r['system_id'])
gid_sys=collections.defaultdict(set)
for star,system,gid,d in main: gid_sys[system].add(gid)
# map per_target system_id -> gaia ids via star_name match to stellar_sample star
S=list(csv.DictReader(open(D+'ALMA_Technosignatures_40pc/catalogues/stellar_sample.csv')))
star_gid={x[0]:x[2] for x in main}; tid_gid={}
for s,x in zip(S,main): tid_gid[s['target_id']]=x[2]
EBC={r['eb']:r for r in csv.DictReader(open(D+'ALMA_Technosignatures_40pc/catalogues/execution_blocks.csv'))}
SW=list(csv.DictReader(open(D+'ALMA_Technosignatures_40pc/catalogues/spectral_windows.csv')))
out=[]
for sysid in no:
    rows=[r for r in CAT if r['system_id']==sysid and r['search_class']=='A']
    names={r['star_name'] for r in rows}
    gids=set()
    for s,x in zip(S,main):
        if s['system']==sysid or s['star'] in names or s['target_id'] in names: gids.add(x[2])
    ebsA=collections.defaultdict(list)
    for r in rows: ebsA[r['eb']].append((float(r['flo_GHz']),float(r['fhi_GHz'])))
    sub=J[J.source_id.isin(gids)]
    for eb,g in sub.groupby('eb'):
        b=g.iloc[0]
        fine=[(a,z,res) for sp in g.spws for (a,z,res) in sp if res<=3.91e6]
        fine=sorted(set(map(tuple,fine)))
        ov=[]
        for e2,iv in ebsA.items():
            if e2==eb: continue
            for (a,z,_) in fine:
                for (p,q) in iv:
                    if a<q and p<z: ov.append(e2)
        out.append(dict(system=sysid,gids=';'.join(map(str,sorted(gids))),eb=eb,known=bool(b.known),in_classA=eb in ebsA,
                        in_catalogue=eb in EBC, n_fine=len(fine),overlaps_classA_of=';'.join(sorted(set(ov))),
                        mous_tmin=b.t_min,mous_tmax=b.t_max,size_GB=round(b.size_GB,2),proposal=b.proposal_id,band=b.band_list))
O=pd.DataFrame(out)
O.to_csv(T6+'norepeat20_blocks_T6.csv',index=False)
print(O.to_string())
print(O.groupby('system').agg(n=('eb','nunique'),nA=('in_classA','sum'),cand=('overlaps_classA_of',lambda s:(s!='').sum())))
