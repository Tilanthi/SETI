"""P2 r42: Gaia DR3 astrometry for the P2 stars + ALMA datalink file sizes per EB (archive identifiers only)."""
import csv, json, sys
from astroquery.gaia import Gaia
from astroquery.alma import Alma
Alma.archive_url = 'https://almascience.eso.org'
D = sys.argv[1]
jobs = json.load(open(D + '/p2_jobs_base.json'))
ids = list(csv.DictReader(open(D + '/gaia_ids.csv')))
src = sorted({r['source_id'] for r in ids})
q = ('SELECT source_id, ra, dec, pmra, pmdec, parallax, parallax_error, radial_velocity, ref_epoch, phot_g_mean_mag '
     'FROM gaiadr3.gaia_source WHERE source_id IN (%s)' % ','.join(src))
t = Gaia.launch_job(q).get_results()
g = {str(r['source_id']): {k: (None if hasattr(r[k], 'mask') and r[k] is __import__('numpy').ma.masked else float(r[k])) for k in t.colnames if k != 'source_id'} for r in t}
eb2 = {r['eb']: r for r in ids}
for j in jobs:
    r = eb2.get(j['eb'])
    j['gaia_source_id'] = r['source_id']; j['star_name'] = r['star']
    j['gaia'] = g.get(r['source_id'])
    try:
        info = Alma.get_data_info(j['mous'], expand_tarfiles=False)
        fl = []
        for row in info:
            u = str(row['access_url']); n = u.split('/')[-1]
            try:
                sz = int(row['content_length'])
            except Exception:
                sz = None
            fl.append((n, sz))
        j['asdm'] = [(n, s) for n, s in fl if n.endswith('.asdm.sdm.tar') and j['eb'] in n.replace('___', '_').replace('uid_', '')]
        j['all_asdm'] = [(n, s) for n, s in fl if n.endswith('.asdm.sdm.tar')]
        j['aux'] = [(n, s) for n, s in fl if n.endswith('_auxiliary.tar')]
        j['n_files'] = len(fl)
    except Exception as e:
        j['datalink_error'] = repr(e)
    print(j['order'], j['system'], j['eb'], j.get('asdm'), j.get('datalink_error'), flush=True)
json.dump(jobs, open(D + '/p2_jobs_meta.json', 'w'), indent=1)
