# load occ_r43 machinery (read-only on the chain; outputs to OCC_OUT scratch)
import os, sys, runpy
CH='<work>/SETI/r51build/i51/chain'
os.environ['CHAIN_DIR']=CH; os.environ.setdefault('OCC_OUT','/tmp/Locc')
os.makedirs(os.path.join(os.environ['OCC_OUT'],'numbers'),exist_ok=True)
def load(coh=CH+'/r43inputs/CAL/coh_windows_r43.csv', handoff=None):
    argv=['occ_r43.py','--coherence',coh,'--nofig']
    if handoff: argv+=['--handoff',handoff]
    old=sys.argv; sys.argv=argv; cwd=os.getcwd(); os.chdir(CH)
    try: g=runpy.run_path(CH+'/occ_r43.py', run_name='occ')
    finally: sys.argv=old; os.chdir(cwd)
    return g
if __name__=='__main__':
    g=load(); print(g['N'], g['REC']['B1'] if 'B1' in g['REC'] else '')
