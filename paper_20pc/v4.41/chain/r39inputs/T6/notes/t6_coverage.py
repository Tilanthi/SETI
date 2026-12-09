#!/usr/bin/env python3
"""T6 step 2: which public blocks (known or new) cover each tested crossing's stellar-frame
frequency in a fine-channel window, and which are already read by the repeat test;
and which give the 20 systems without a separated repeat a same-frequency second epoch.
Inputs: hyd_out/eb_star_rows.csv (xmatch.py+newebs.py), the deposit catalogues."""
import pandas as pd, json, csv, collections, sys, os
D='/workspace/SETI/paper_20pc/v4.38/chain/ALMA_Technosignatures_40pc/'
T6='/workspace/SETI/referee_r39/results/T6/'
C=299792.458; VB=31.0
J=pd.read_csv(T6+'hyd_out/eb_star_rows.csv')
J['spws']=J.spws.apply(json.loads)
main=json.load(open(T6+'main_gaia.json'))
star2gid={x[0]:x[2] for x in main}; sys2gid=collections.defaultdict(set)
for x in main: sys2gid[x[1]].add(x[2])
# EB date: single-EB MOUS -> t_min; else MOUS t_min..t_max range
EBCAT={r['eb']:r for r in csv.DictReader(open(D+'catalogues/execution_blocks.csv'))}
XB=list(csv.DictReader(open(D+'candidates/crossings_by_data_set.csv')))
vsys={}
for r in XB:
    try: vsys[r['star']]=float(r['v_sys_kms'])
    except: pass
REC=list(csv.DictReader(open(D+'candidates/recurrence_tests.csv')))
READ=collections.defaultdict(set)
for r in csv.DictReader(open(D+'candidates/repeat_epoch_readings.csv')):
    READ[(r['star'],r['disc_eb'])].add(r['eb'])
# data-set membership by EB
SETS=collections.defaultdict(set)
for r in XB: SETS[r['eb']].add(r['data_set'])
for e,r in EBCAT.items(): SETS[e].add(r['set_name'])
out=[]
for r in REC:
    star=r['star']; gid=star2gid.get(star)
    if gid is None:
        gid=star2gid.get('Gaia DR3 6015967739554000768') if '6015967739554000768' in star else None
    nu=float(r['nu_star_GHz']); vs=vsys.get(star,0.0)
    lo=nu*(1-(vs+VB)/C); hi=nu*(1-(vs-VB)/C)
    disc=EBCAT.get(r['eb'],{}); tdisc=float(disc['first_integration_mjd']) if disc else None
    sub=J[J.source_id==gid]
    for _,b in sub.drop_duplicates(['eb','obs_id']).iterrows():
        if b.eb==r['eb']: continue
        for (a,z,res) in b.spws:
            if res>3.91e6: continue
            if a<=lo and hi<=z: cov='full'
            elif a<=hi and lo<=z: cov='edge'
            else: continue
            e=EBCAT.get(b.eb)
            t=float(e['first_integration_mjd']) if e else None
            out.append(dict(star=star,disc_eb=r['eb'],nu_star=nu,unattr=r['unattributed'],eb=b.eb,known=b.known,
                 sets=';'.join(sorted(SETS.get(b.eb,[]))) or ('known-unprocessed' if b.known else 'NEW'),
                 read=b.eb in READ[(star,r['eb'])],cov=cov,spw_lo=a,spw_hi=z,res_Hz=res,
                 dt_days=(t-tdisc) if (t and tdisc) else None,mous_tmin=b.t_min,mous_tmax=b.t_max,size_GB=b.size_GB,proposal=b.proposal_id))
O=pd.DataFrame(out).drop_duplicates(['star','disc_eb','nu_star','eb'])
O.to_csv(T6+'crossing_coverage_T6.csv',index=False)
print('rows',len(O))
print(O[~O.read].to_string())
