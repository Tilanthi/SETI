#!/usr/bin/env python3
"""P1 r42: job JSONs + queue for the 60 EBs of freeze_r42/a3_windows.csv.
stars = every Gaia component (star_table.csv) of every a3 star name in the EB (pairs that share a name are both read; the
a3 row is matched to its component afterwards by the primary-beam offset); windows = the a3 lower edges only;
read position = apparent (freeze Sec. 8); TRAPPIST-1 drift coefficient 13.34 Hz/s/GHz (targets/drift_coeffs.json).
usage: p1_jobs.py ROOT HOST(hyd|climate) [EB ...]   -> ROOT/jobs/<EB>.json, prints queue rows as JSON lines"""
import csv, json, os, sys, collections
ROOT, HOST = sys.argv[1], sys.argv[2]
only = set(sys.argv[3:])
a3 = list(csv.DictReader(open(ROOT + '/in/a3_windows.csv')))
st = list(csv.DictReader(open(ROOT + '/in/star_table.csv')))
ebl = {e['eb']: e for e in json.load(open(ROOT + '/in/eb_list.json'))}
by = collections.OrderedDict()
for r in a3:
    by.setdefault(r['eb'], []).append(r)
os.makedirs(ROOT + '/jobs', exist_ok=True)
for eb, rows in by.items():
    if only and eb not in only:
        continue
    e = ebl[eb]
    r1 = json.load(open(e['r1_job'])) if os.path.exists(e['r1_job']) else dict(mous=e['mous'], label=e['label'], rec_dir=None)
    names = sorted({r['star'] for r in rows})
    stars = []
    for n in names:
        comps = [s for s in st if s['star'] == n]
        assert comps, n
        for k, s in enumerate(comps):
            nm = n if len(comps) == 1 else '%s [%s]' % (n, s['gaia_source_id'][-6:])
            stars.append(dict(name=nm, star=n, target_id=s['target_id'], gaia_source_id=s['gaia_source_id'],
                              ra=float(s['ra']), dec=float(s['dec']), pmra=float(s['pmra']), pmdec=float(s['pmdec']),
                              plx=float(s['plx']), rv=float(s['rv'] or 0), px_on=True))
    sz = {}
    p = ROOT + '/in/sizes/%s.json' % eb
    if os.path.exists(p):
        sz = json.load(open(p))
    freqs = sorted({round(float(r['nu_lo_GHz']), 4) for r in rows})
    job = dict(eb=eb, mous=r1['mous'], label=r1['label'], mode='star', star=stars[0], stars=stars, spw_freqs=freqs,
               a3_rows=[int(r['row']) for r in rows], rec_dir=r1.get('rec_dir'), repro=False, pc=False, posfit=True,
               posfit_apply=False, np=4, segment='auto', fetch_k=2,
               drift_coeff=(13.34 if 'TRAPPIST-1' in names else None),
               raw_GB=sz.get('size_GB', e['raw_GB']), kept_GB=sz.get('kept_GB'), host=HOST)
    json.dump(job, open(ROOT + '/jobs/%s.json' % eb, 'w'), indent=1)
    print(json.dumps(dict(id=eb, job=ROOT + '/jobs/%s.json' % eb, eb=eb, raw_GB=job['raw_GB'], kept_GB=job['kept_GB'],
                          n_stars=len(stars), n_windows=len(freqs))))
