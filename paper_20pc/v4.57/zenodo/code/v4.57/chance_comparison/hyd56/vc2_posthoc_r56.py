# POSTHOC (r56-N): does the step amplitude at each position follow its continuum level? where are the steps in original channels?
import json, os, sys
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'): os.environ[v]='1'
import numpy as np
sys.path.insert(0, '<data>/SETI/r43/rawb/R2/code')
import r2_inj
C = json.load(open('<data>/SETI/r43/rawb/R2/rb/out/windows_config_t5.json'))
W, IV = C['windows'], C['mask_intervals']
out={}
for sp in ('spw22','spw18'):
    k='T5|Vega|A002_Xb825df_X5c1f|A002_Xb825df_X5c1f_'+sp; cfg=W[k]
    zs=np.load(cfg['stem']+'_srcspec.npz',allow_pickle=True)
    nch0=np.asarray(zs['I_star']).shape[1]
    Ds=[r2_inj.prepare(cfg,IV,mode='star')]+[r2_inj.prepare(cfg,IV,mode='ctrl',ctrl=j) for j in range(8)]
    f=np.asarray(zs['freqs']); fz=Ds[0]['freqs']; lo=int(np.argmin(np.abs(f-fz[0])))
    rows=[]
    for D in Ds:
        R=D['X0']-r2_inj.baseline_cols(D['med'],D['cen'],np.arange(D['nch']))
        tm=R.mean(0); cont=float(np.median(D['X0']))
        mid=float(tm[25:80].mean()); out_=float(np.r_[tm[:18],tm[90:]].mean())
        rows.append(dict(cont_mJy=cont*1e3, step_mJy=(mid-out_)*1e3, ratio=(mid-out_)/cont if cont else None))
    tmall=np.mean([ (D['X0']-r2_inj.baseline_cols(D['med'],D['cen'],np.arange(D['nch']))).mean(0) for D in Ds],0)
    d=np.diff(tmall); jj=np.argsort(-np.abs(d))[:4]
    out[sp]=dict(nch_orig=int(nch0), trim_lo=lo, rows=rows, corr=float(np.corrcoef([r['cont_mJy'] for r in rows],[r['step_mJy'] for r in rows])[0,1]),
                 largest_steps_trimmed_chan=[int(j) for j in jj], largest_steps_orig_chan=[int(j+lo) for j in jj])
json.dump(out,open('vc2_out_r56.json','w'),indent=1); print(json.dumps(out,indent=0))
