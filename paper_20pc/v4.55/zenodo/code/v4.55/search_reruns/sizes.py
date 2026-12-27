import json, sys, time
sys.path.insert(0, '<data>/SETI/r46/X/bin')
from astroquery.alma import Alma
Alma.archive_url = 'https://almascience.eso.org'
ebs = sys.argv[1].split(',')
q = {j['eb']: j for j in json.load(open('<data>/SETI/r46/X/queue.json'))}
mous = {}
for e in ebs:
    if e in q:
        mous[e] = json.load(open(q[e]['job']))['mous']
extra = {'A002_X1018459_X73b0': 'uid://A001/X15aa/X152'}
mous.update(extra)
miss = [e for e in ebs if e not in mous]
for pc in ('2021.2.00097.S', '2013.1.01147.S'):
    if not miss: break
    t = Alma.query_tap("select distinct member_ous_uid from ivoa.obscore where proposal_id='%s'" % pc).to_table()
    for m in t['member_ous_uid']:
        try:
            info = Alma.get_data_info(str(m), expand_tarfiles=False)
        except Exception as ex:
            continue
        for row in info:
            u = str(row['access_url'])
            for e in miss:
                if e in u and u.endswith('.asdm.sdm.tar'):
                    mous[e] = str(m)
out = {}
cache = {}
for e in ebs:
    m = mous.get(e)
    if not m:
        out[e] = dict(error='no mous'); continue
    if m not in cache:
        try:
            cache[m] = Alma.get_data_info(m, expand_tarfiles=False)
        except Exception as ex:
            out[e] = dict(mous=m, error=repr(ex)); continue
    rows = [r for r in cache[m] if e in str(r['access_url']) and str(r['access_url']).endswith('.asdm.sdm.tar')]
    out[e] = dict(mous=m, files=[(str(r['access_url']).split('/')[-1], int(r['content_length'])) for r in rows])
    print(e, out[e], flush=True)
json.dump(out, open('sizes_w99.json', 'w'), indent=1)
