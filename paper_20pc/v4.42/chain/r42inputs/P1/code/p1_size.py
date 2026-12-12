#!/usr/bin/env python3
"""P1 r42: size one EB before any processing: ASDM tar size, aux tar size, kept target-BDF fraction (target scans of
fields within the lean chain's field radius of the star).  Writes in/sizes/<EB>.json.  Network only, no CASA."""
import json, os, sys, shutil, math, re, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asdm_fetch as AF
from astroquery.alma import Alma
Alma.archive_url = 'https://almascience.eso.org'
P1 = '/data/work/astra-pa/SETI/r42/P1'
ebl = {e['eb']: e for e in json.load(open(P1 + '/in/eb_list.json'))}
eb = sys.argv[1]
e = ebl[eb]
out = '%s/in/sizes/%s.json' % (P1, eb)
job = json.load(open(e['r1_job']))
rec = dict(eb=eb, mous=e['mous'], t0=time.time())
info = Alma.get_data_info(e['mous'], expand_tarfiles=False)
files = []
for row in info:
    u = str(row['access_url']); fn = u.split('/')[-1]
    try:
        sz = int(row['content_length'])
    except Exception:
        sz = None
    files.append((fn, sz))
rec['files'] = files
asdm = [f for f in files if f[0].endswith('.asdm.sdm.tar') and eb in f[0]]
aux = [f for f in files if f[0].endswith('_auxiliary.tar')]
rec['asdm'] = asdm; rec['aux'] = aux
if not asdm:
    rec['error'] = 'no asdm tar for this EB in the MOUS'
    json.dump(rec, open(out, 'w'), indent=1); sys.exit(0)
tmp = '%s/tmp/size_%s' % (P1, eb)
shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
try:
    F = AF.Fetcher(asdm[0][0], tmp)
    F.head(); F.tail()
    # target fields from Scan.xml OBSERVE_TARGET rows (as calibrate_lean without calapply names)
    fx = open(tmp + '/Field.xml').read()
    fid = {}
    for m in re.finditer(r'<row>(.*?)</row>', fx, re.S):
        r = m.group(1)
        i = int(re.search(r'<fieldId>\s*Field_(\d+)\s*</fieldId>', r).group(1))
        nm = re.search(r'<fieldName>\s*(.*?)\s*</fieldName>', r).group(1)
        rd = [float(x) for x in re.search(r'<referenceDir>\s*(.*?)\s*</referenceDir>', r, re.S).group(1).split()[3:5]]
        fid[i] = (nm, rd)
    pl0 = F.plan([str(i) for i in fid])           # all target-intent rows of every field
    tgt_fids = sorted({int(r['fid'].split('_')[1]) for r in F.rows if 'OBSERVE_TARGET' in r['intent']})
    numin = min(job.get('spw_freqs') or [84.0])
    rad = 1.6 * 1.22 * 299792458.0 / (numin * 1e9) / 7.0 * 206264.806
    sa, sd = math.radians(job['star']['ra']), math.radians(job['star']['dec'])
    def sep(rd):
        return math.degrees(math.acos(max(-1, min(1, math.sin(sd) * math.sin(rd[1]) + math.cos(sd) * math.cos(rd[1]) * math.cos(rd[0] - sa))))) * 3600
    near = [i for i in tgt_fids if sep(fid[i][1]) <= rad]
    pl = F.plan([str(i) for i in near]) if near else dict(n_keep=0, kept_frac=0)
    rec.update(size_GB=F.size / 1e9, all_target_frac=pl0['kept_frac'], n_target_fields=len(tgt_fids),
               near_fields=near, near_names=[fid[i][0] for i in near], field_radius_arcsec=rad,
               min_sep_arcsec=min(sep(fid[i][1]) for i in tgt_fids) if tgt_fids else None,
               kept_frac=pl['kept_frac'], kept_GB=F.size / 1e9 * pl['kept_frac'], n_keep=pl['n_keep'],
               n_rows=len(F.rows))
except Exception as ex:  # noqa
    rec['error'] = repr(ex)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
rec['seconds'] = round(time.time() - rec.pop('t0'))
json.dump(rec, open(out, 'w'), indent=1)
print(json.dumps({k: rec.get(k) for k in ('eb', 'size_GB', 'kept_GB', 'kept_frac', 'near_names', 'error', 'seconds')}))
