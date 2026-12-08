import sys,time,json; sys.path.insert(0,'/data/work/astra-pa/SETI/r40/R1/bin'); import asdm_fetch as A
t0=time.time(); F=A.Fetcher(sys.argv[1],sys.argv[2]); F.head(); F.tail(); p=F.plan(sys.argv[3].split(',')); print(json.dumps(p)[:300],flush=True)
st,off=F.stream(F.first_bdf_off,None); print(st,off,F.stats,round(time.time()-t0),flush=True)
