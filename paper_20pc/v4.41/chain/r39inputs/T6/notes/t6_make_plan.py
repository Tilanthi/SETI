#!/usr/bin/env python3
"""T6: build stationary-reader plans (r37 A1 format) for
  (A) crossings in blocks outside every data set (ledger row 'searched, no window reached an export'):
      HD 172555 X128d3 spw1, X84bc spw2; HD 14055 X1663b spw2, X17039 spw3  -> read in every other fine window
      of the same star held on hyd (main, check data, outside);
  (B) the four Lupus-star crossings U04-U07 -> read in the NEW 2016 block A002_Xb12f3b_X22bf (T6 products),
      using the r37-A1 discovery entries unchanged (plan_lupus) and, separately, all repeats (old + new).
usage: t6_make_plan.py A|B"""
import json, glob, os, sys, numpy as np
SETI='/data/work/astra-pa/SETI'; T6=SETI+'/r39/T6'
mode=sys.argv[1]
def stems(pattern):
    out=[]
    for f in sorted(glob.glob(pattern)):
        st=f[:-len('_result.json')]
        r=json.load(open(f))
        if float(r['chanwidth_Hz'])>1.953125e6+1: continue
        if not os.path.exists(st+'_srcspec.npz') or not os.path.exists(st+'_search.npz'): continue
        out.append((r['eb'],st,r))
    return out
def disc_entry(cid,star,stem,r):
    z=np.load(stem+'_srcspec.npz',allow_pickle=True)
    return dict(cid=cid,star=star,display=star,eb=r['eb'],freq_GHz=float(r['star_peak_freq_GHz']),tstar=float(r['star_peak_snr']),
        status='ok',attributed=None,source='T6 outside block',
        discovery=dict(stem=stem,spw=stem.split('_')[-1],chanw_Hz=float(r['chanwidth_Hz']),star_peak_snr=float(r['star_peak_snr']),
                       star_peak_freq_GHz=float(r['star_peak_freq_GHz']),star_peak_drift_Hz_s=float(r['star_peak_drift_Hz_s']),
                       ra_deg=float(z['t1_ra']),dec_deg=float(z['t1_dec'])))
plan=[]
if mode=='A':
    groups={'HD 172555':SETI+'/targets/*172555*/products/*_result.json',
            'HD 172555 (Gaia)':SETI+'/targets/GaiaDR3_6438274350302427776_B7*/products/*_result.json',
            'HD14055':SETI+'/targets/HD14055*/products/*_result.json'}
    pool172=stems(groups['HD 172555'])+stems(groups['HD 172555 (Gaia)'])
    pool140=stems(groups['HD14055'])
    # r37-A1 copies of the HD 14055 census products (reflag layer) are added to the pool
    pool140+= [(json.load(open(f))['eb'],f[:-len('_result.json')],json.load(open(f)))
               for f in glob.glob(SETI+'/r37/a1/data/data/paper_build/reflag_r27/*/HD14055*/products/*_result.json')
               if float(json.load(open(f))['chanwidth_Hz'])<=1.953125e6+1]
    D=[('N1','HD 172555','A002_X107fa96_X128d3','spw1',pool172),('N2','HD 172555','A002_X107fa96_X84bc','spw2',pool172),
       ('N3','HD14055','A002_X117d38c_X1663b','spw2',pool140),('N4','HD14055','A002_X117d38c_X17039','spw3',pool140)]
    for cid,star,eb,spw,pool in D:
        hit=[p for p in pool if p[0]==eb and p[1].endswith('_'+spw)]
        st,r=hit[0][1],hit[0][2]
        c=disc_entry(cid,star,st,r)
        seen=set(); reps=[]
        for e2,s2,r2 in pool:
            if e2==eb or s2 in seen: continue
            lo,hi=sorted((r2['freq_lo_GHz'],r2['freq_hi_GHz']))
            if not (lo-0.2<=c['freq_GHz']<=hi+0.2): continue
            seen.add(s2)
            reps.append(dict(eb=e2,stem=s2,spw=s2.split('_')[-1],in_released_catalogue=False,chanw_Hz=float(r2['chanwidth_Hz'])))
        c['repeats']=reps; plan.append(c)
        print(cid,star,eb,spw,c['freq_GHz'],c['tstar'],'repeats',len(reps),sorted({x['eb'] for x in reps}))
    json.dump(dict(report='T6 plan A',plan=plan),open(T6+'/out/plan_A.json','w'),indent=1)
else:
    # B: the 2016 block read at the TRUE star (sign-corrected extractor, stems *_spwN) and at the MIRROR point
    # (deposited extractor, stems *_spwNmir, where the published Lupus features were measured)
    P=json.load(open(SETI+'/r37/a1/inputs/recur_plan_v411.json'))['plan']
    allnew=stems(T6+'/targets/Lupus_star_B6_EB_X22bf/products/*_result.json')
    for tag,sel in (('sign',lambda st: not st.endswith(('mir','m22'))),('mir',lambda st: st.endswith('mir')),('m22',lambda st: st.endswith('m22'))):
        new=[x for x in allnew if sel(x[1])]
        plan=[]
        for c in P:
            if c['cid'] not in ('U04','U05','U06','U07'): continue
            c=json.loads(json.dumps(c))
            c['repeats']=[dict(eb=e2,stem=s2,spw=s2.split('_')[-1],in_released_catalogue=False,chanw_Hz=float(r2['chanwidth_Hz']),pm_joined=True) for e2,s2,r2 in new]
            plan.append(c)
        json.dump(dict(report='T6 plan B '+tag,plan=plan),open(T6+'/out/plan_B_%s.json'%tag,'w'),indent=1)
        print(tag,[(c['cid'],len(c['repeats'])) for c in plan])
