"""diagnose the lost BDF at a batch boundary: AU Mic X15c6 target BDFs fetched in two budget-limited streams."""
import sys, os, json, re
sys.path.insert(0, sys.argv[1])
import asdm_fetch as AF
out = sys.argv[2]; os.makedirs(out, exist_ok=True)
F = AF.Fetcher('2012.1.00198.S_uid___A002_X7d80c7_X15c6.asdm.sdm.tar', out, mirror='https://almascience.nao.ac.jp')
F.head(); F.tail()
pl = F.plan(['4'])
print('plan', pl['n_keep'], pl['scans'], flush=True)
st, off = F.stream(F.first_bdf_off, 3.93e9)
k0 = set(F.kept_bdf)
print('batch0', st, off, len(k0), flush=True)
# delete batch-0 BDFs to mimic the lean chain
for b in k0:
    try: os.remove(os.path.join(out, 'ASDMBinary', b))
    except OSError: pass
st, off2 = F.stream(off, None)
print('batch1', st, off2, len(F.kept_bdf), flush=True)
miss = sorted(F.want_bdf - F.kept_bdf)
print('missing', miss, [ (r['scan'], r['size']) for r in F.rows if r['bdf'] in miss])
json.dump(dict(missing=miss, off=off, stats=F.stats), open(out + '/../fetch_budget_test.json', 'w'))
