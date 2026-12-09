#!/usr/bin/env python3
"""T6: confirmability of the 61 Class A systems on the ENLARGED dataset (main + reserved + later archival
+ searched last), with the confirm_r20 'day' rule (two fine-channel blocks > 1 d apart covering one common
frequency).  Uses epochs_r14.apart via confirm_r20's helpers is not portable; we use first-integration MJDs
where catalogued and MOUS t_min otherwise (flagged)."""
import json, csv, collections, re, itertools, sys, os
sys.path.insert(0,'/workspace/SETI/paper_20pc/v4.38/chain'); os.chdir('/workspace/SETI/paper_20pc/v4.38/chain')
import epochs_r14 as EP
D='/workspace/SETI/paper_20pc/v4.38/chain/'
T6='/workspace/SETI/referee_r39/results/T6/'
def norm(s): return ''.join(c for c in s.lower() if c.isalnum())
CAT=list(csv.DictReader(open(D+'per_target_results_v3.99.csv')))
CLA=[r for r in CAT if r['search_class']=='A']
SYS=sorted({r['system_id'] for r in CLA})
name2sys={}
for r in CAT:
    name2sys[norm(r['star_name'])]=r['system_id']; name2sys[norm(r['system_id'])]=r['system_id']
ALIAS={'almaj15370265333192492':'ALMA J153702653-33192492'}
def sysof(n):
    k=norm(re.sub(r'\(Gaia DR3 \d+\)','',n))
    if k in name2sys: return name2sys[k]
    for kk,v in name2sys.items():
        if k and (k in kk or kk in k) and len(k)>4: return v
    return None
W=[]
for r in CLA: W.append((r['system_id'],r['eb'],float(r['flo_GHz']),float(r['fhi_GHz']),float(r['chanw_Hz']),'main'))
H=json.load(open(D+'holdout_export_v381.json'))['rows']
E=json.load(open(D+'export_extension.json'))['rows']
unm=collections.Counter()
for src,rows in (('reserved',H),('later archival',E)):
    for r in rows:
        if float(r['chanw'])>1.953125e6+1: continue
        s=sysof(r['star_name'])
        if s is None: unm[(src,r['star_name'])]+=1; continue
        W.append((s,r['eb'],min(r['flo'],r['fhi']),max(r['flo'],r['fhi']),float(r['chanw']),src))
print('unmatched',unm)
# block times: first integration mjd from any source
EBT={}
for r in csv.DictReader(open(D+'ALMA_Technosignatures_40pc/catalogues/execution_blocks.csv')):
    EBT[r['eb']]=float(r['first_integration_mjd'])
meta=json.load(open(D+'archive_meta_v381.json'))['ebs']
for e,v in meta.items():
    if e not in EBT and v.get('t_min'): EBT[e]=min(float(x) for x in v['t_min'])
miss={w[1] for w in W if w[1] not in EP.MS and w[1] not in EP.MJD and w[1] not in EP.VB}
print('blocks without time',len(miss),sorted(miss)[:10])
def confirmable(iv):
    pts=sorted({x for a,b,_ in iv for x in (a,b)})
    for i in range(len(pts)-1):
        mid=0.5*(pts[i]+pts[i+1])
        ebs=sorted({e for a,b,e in iv if a<=mid<=b})
        for x,y in itertools.combinations(ebs,2):
            if EP.apart(x,y): return (x,y)
    return None
res={}
for s in SYS:
    ivm=[(a,b,e) for (ss,e,a,b,cw,src) in W if ss==s and src=='main']
    iva=[(a,b,e) for (ss,e,a,b,cw,src) in W if ss==s]
    res[s]=dict(main=confirmable(ivm),all=confirmable(iva),
                sets=sorted({src for (ss,e,a,b,cw,src) in W if ss==s}))
no20=json.load(open(T6+'norepeat20_systems.json'))
nm=[s for s in SYS if not res[s]['main']]; na=[s for s in SYS if not res[s]['all']]
print('Class A systems',len(SYS),'no repeat main(fine-only, mjd rule)',len(nm),'all sets',len(na))
print('published 20 vs main here: only-pub',sorted(set(no20)-set(nm)),'only-here',sorted(set(nm)-set(no20)))
gained=[s for s in no20 if res[s]['all']]
print('gained on enlarged dataset:',[(s,res[s]['all']) for s in gained])
json.dump(dict(res=res,no_main=nm,no_all=na,gained=gained),open(T6+'confirm_allsets_T6.json','w'),indent=1)
print('--- windows of the 20 by set')
for s in no20:
    ws=[(e,src,round(a,3),round(b,3)) for (ss,e,a,b,cw,src) in W if ss==s]
    eb=sorted({w[0] for w in ws})
    print(s, len(ws), [(e,{w[1] for w in ws if w[0]==e}, EP.epoch(e) if hasattr(EP,'epoch') else None) for e in eb])
