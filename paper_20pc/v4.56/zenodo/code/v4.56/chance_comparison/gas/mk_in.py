import contextlib, io, os, sys, json
sys.path.insert(0, '<work>/SETI/review_r52/code/N')
os.environ['N50_OUT']='<work>/SETI/review_r52/tmpN/n50out'; os.environ['N50LIB_TMP']='<work>/SETI/review_r52/tmpN/n49lib_out'
os.environ['N_CHAIN']='<work>/SETI/r51build/i51/chain'
with contextlib.redirect_stdout(io.StringIO()):
    import n50lib as N
import maskframe_v411 as mf
L=N.L
out=[]
for w in N.W:
    o=[x['T'] for k,x in L.OBSW.items() if k==w['k']]
    out.append(dict(key=w['key'], eb=w['eb'], lo=w['lo'], hi=w['hi'], star=w['star'], array=w['array'], adkind=w['adkind'],
                    vs=w['vs'], vb=w['vb'], star_T=(w.get('star_T') if w['T'] is not None else None), e1=w['key'] in L.EXC['E1']))
json.dump(dict(lines={k:v[0] for k,v in mf.TRANS.items()}, half_kms=mf.MASK_HALF_KMS, windows=out), open('<work>/SETI/review_r52/code/N/gas/gas_in.json','w'))
print(len(out))
