#!/usr/bin/env python3
"""T6: compact the stationary-reader outputs (hyd recur_A.json; recur_B_new/all.json when present) into
r39inputs/T6/recur_T6.json for archrefresh_r39.py.  Separated = different observing session AND > 1 d."""
import json, math, os, numpy as np
T6='/workspace/SETI/referee_r39/results/T6/'
TR=json.load(open('/workspace/SETI/paper_20pc/v4.38/chain/maskcat_v412.json'))['transitions']
C=299792.458
def sess(eb): return eb.split('_')[1]
def summarise(R, cid, only=None):
    c=R['crossings'][cid]; d=c['discovery']; S=d['amp_mJy']
    rows=[r for r in R['rows'] if r['cid']==cid and r.get('status')=='ok' and (only is None or r['eb'] in only)]
    byeb={}
    for r in rows:
        o=byeb.get(r['eb'])
        if o is None or r['chanw_Hz']<o['chanw_Hz']: byeb[r['eb']]=r
    use=sorted(byeb.values(),key=lambda r:r['t_start_mjdsec'])
    sep=[r for r in use if abs(r['sep_from_discovery_h'])>24 and sess(r['eb'])!=sess(c['eb'])]
    def comb(rs):
        if not rs: return None
        w=np.array([1/r['sig_mJy']**2 for r in rs]); a=np.array([r['amp_mJy'] for r in rs])
        sb=1/math.sqrt(w.sum()); ab=float((a*w).sum()/w.sum())
        return dict(n=len(rs),abar_mJy=ab,sbar_mJy=sb,T_rep=ab/sb,T_pers=S/sb,frac=(ab+5*sb)/S,T_max=max(r['T_matched'] for r in rs),
                    ebs=[r['eb'] for r in rs],days=[r['sep_from_discovery_h']/24 for r in rs],T=[r['T_matched'] for r in rs])
    fst=d['f_stel_first_Hz']/1e9
    nb=min(((C*(fst-v['f'])/v['f'],k) for k,v in TR.items()),key=lambda x:abs(x[0]))
    return dict(cid=cid,star=c['star'],eb=c['eb'],nu_topo_GHz=c['freq_GHz'],nu_star_GHz=fst,T_star=c['tstar'],S_mJy=S,
                gate_ok=d['gate_ok'],all=comb(use),sep=comb(sep),nearest_masked=nb[1],dv_nearest_kms=nb[0])
out=dict(generator='t6_make_recur_input.py', reader='r37_recur_stat.py (stationary track), T6 copy t6_recur_stat.py')
RA=json.load(open(T6+'hyd_out/recur_A.json'))
oc=[]
for tag,cid in (('A','N1'),('B','N2'),('C','N3'),('D','N4')):
    s=summarise(RA,cid); s['tag']=tag
    s['n_sep']=s['sep']['n']; s['T_rep_sep']=s['sep']['T_rep']; s['frac_sep']=s['sep']['frac']
    oc.append(s)
out['outside_crossings']=oc
pB=T6+'hyd_out/recur_B_sign.json'
if os.path.exists(pB):
    # the 2016 block (12 m, 211 s on source, 1.953 MHz channels) read on the stationary track at the TRUE star
    # (sign-corrected extractor), at the point the deposited extractor reads in this block (mirror through the
    # 2016 phase centre), and at the sky position the published features came from (the star mirrored through the
    # 2022 phase centre, 11.5 arcsec from the star) with the sign-corrected extractor.
    # chan_dilution: an unresolved carrier's channel-averaged flux density falls by dnu_disc/dnu_rep (0.488/1.953)
    new_eb='A002_Xb12f3b_X22bf'
    L={}
    for v in ('sign','mir','m22'):
        R=json.load(open(T6+'hyd_out/recur_B_%s.json'%v))
        L[v]=[]
        for cid in ('U04','U05','U06','U07'):
            x=summarise(R,cid); a=x['all']
            rep=[r for r in R['rows'] if r['cid']==cid and r.get('status')=='ok'][0]
            dil=R['crossings'][cid]['discovery']['chanw_Hz']/rep['chanw_Hz']
            x['chan_dilution']=dil; x['frac_diluted']=(a['abar_mJy']+5*a['sbar_mJy'])/(x['S_mJy']*dil)
            x['T_pers_diluted']=a['T_pers']*dil
            L[v].append(x)
    S=L['sign']
    out['lupus']=dict(eb=new_eb,date='2016 April 3',years_before_discovery=-S[0]['all']['days'][0]/365.25,
        n_crossings=len(S),per_crossing=L,
        T_rep_maxabs=max((x['all']['T_rep'] for x in S),key=abs),
        frac_min=min(x['frac_diluted'] for x in S),frac_max=max(x['frac_diluted'] for x in S),
        frac_all_max=max(x['frac_diluted'] for v in L for x in L[v]),
        T_rep_maxabs_mirror22=max((x['all']['T_rep'] for x in L['m22']),key=abs),
        T_rep_maxabs_mirror16=max((x['all']['T_rep'] for x in L['mir']),key=abs),
        n_below_S=sum(1 for x in S if x['frac_diluted']<1))
    for v in L:
        for x in L[v]: print('lupus',v,x['cid'],round(x['nu_topo_GHz'],3),'Trep %+.2f'%x['all']['T_rep'],'Tpers %.1f (diluted %.1f)'%(x['all']['T_pers'],x['T_pers_diluted']),'frac %.3f diluted %.3f'%(x['all']['frac'],x['frac_diluted']))
os.makedirs(T6+'r39inputs_T6',exist_ok=True)
json.dump(out,open(T6+'r39inputs_T6/recur_T6.json','w'),indent=1,default=float)
for s in oc: print(s['tag'],s['cid'],s['star'],round(s['nu_topo_GHz'],4),round(s['T_star'],2),s['nearest_masked'],round(s['dv_nearest_kms']),'sep n',s['n_sep'],'Trep %.2f frac %.2f'%(s['T_rep_sep'],s['frac_sep']))
