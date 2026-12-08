import glob, json, os
idx = {}
for f in glob.glob('/data/work/astra-pa/SETI/**/logs/calibrate_status.json', recursive=True):
    if '/r40/' in f:
        continue
    try:
        d = json.load(open(f))
    except Exception:
        continue
    ebs = d.get('ebs')
    ebs = list(ebs) if isinstance(ebs, dict) else (ebs or [])
    td = os.path.dirname(os.path.dirname(f))
    for e in ebs:
        prods = sorted(glob.glob(td + '/products/%s_spw*_srcspec.npz' % e))
        cur = idx.get(e)
        if cur is None or (prods and not cur['products']):
            idx[e] = dict(mous=d.get('mous'), tdir=td, products=len(prods))
json.dump(idx, open('r40/R1/tmp/eb_index.json', 'w'), indent=0)
print(len(idx))
