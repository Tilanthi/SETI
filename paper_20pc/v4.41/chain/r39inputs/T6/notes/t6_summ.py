import json, sys, math, numpy as np
R=json.load(open(sys.argv[1]))
def sess(eb): return eb.split('_')[1]
for cid,c in R['crossings'].items():
    d=c['discovery']; S=d['amp_mJy']
    rows=[r for r in R['rows'] if r['cid']==cid and r.get('status')=='ok']
    byeb={}
    for r in rows:
        o=byeb.get(r['eb'])
        if o is None or r['chanw_Hz']<o['chanw_Hz']: byeb[r['eb']]=r
    use=sorted(byeb.values(),key=lambda r:r['t_start_mjdsec'])
    sep=[r for r in use if abs(r['sep_from_discovery_h'])>24 and sess(r['eb'])!=sess(c['eb'])]
    def comb(rs):
        if not rs: return None
        w=np.array([1/r['sig_mJy']**2 for r in rs]); a=np.array([r['amp_mJy'] for r in rs])
        sb=1/math.sqrt(w.sum()); ab=(a*w).sum()/w.sum()
        return dict(n=len(rs),T_rep=ab/sb,T_pers=S/sb,frac=(ab+5*sb)/S,Tmax=max(r['T_matched'] for r in rs))
    print(cid,c['star'],c['eb'],round(c['freq_GHz'],5),'T*',round(c['tstar'],3),'S',round(S,2),'mJy')
    print('   all  ',comb(use)); print('   sep  ',comb(sep))
    for r in use: print('      ',r['eb'],r['spw'],round(r['sep_from_discovery_h']/24,2),'d T=%.2f'%r['T_matched'],'sig %.2f'%r['sig_mJy'], 'ctrlmax %.2f'%r['ctrl_T_max'])
