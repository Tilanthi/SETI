"""EB lists and raw sizes for every MOUS that covers a gap star (from gap_probe_r39.json), via the ALMA datalink."""
import json, collections, time
from astroquery.alma import Alma
Alma.archive_url = 'https://almascience.eso.org'
R = '/workspace/SETI/referee_r39/results/T5/'
P = json.load(open(R + 'gap_probe_r39.json'))
mous = sorted({r['mous'] for r in P if r['inside_fov'] and r['pb_resp'] >= 0.22} |
              {r['mous'] for r in P if r['hip'] == 71681})   # alpha Cen B: re-tested with the orbit later
out = {}
for m in mous:
    for att in range(4):
        try:
            info = Alma.get_data_info(m, expand_tarfiles=False); break
        except Exception as e:
            print('retry', m, e); time.sleep(15)
    files = []
    for row in info:
        u = str(row['access_url']); fn = u.split('/')[-1]
        try: sz = int(row['content_length'])
        except Exception: sz = None
        files.append(dict(file=fn, url=u, size=sz))
    out[m] = files
    asdm = [f for f in files if f['file'].endswith('.asdm.sdm.tar')]
    print(m, len(asdm), round(sum(f['size'] or 0 for f in asdm) / 1e9, 1), 'GB', flush=True)
json.dump(out, open(R + 'mous_files_r39.json', 'w'), indent=0)
