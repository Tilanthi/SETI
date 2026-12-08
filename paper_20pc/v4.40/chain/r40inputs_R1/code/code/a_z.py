import pandas as pd, json, warnings, time
warnings.filterwarnings('ignore')
from astroquery.simbad import Simbad
from astropy.coordinates import SkyCoord
import astropy.units as u
s = pd.read_csv('tmp/a_selected_all.csv')
S = Simbad(); S.add_votable_fields('rvz_redshift', 'rvz_radvel', 'otype')
out = {}
for _, r in s.iterrows():
    z = None; src = None
    for att in range(2):
        try:
            t = S.query_region(SkyCoord(r.ra * u.deg, r.dec * u.deg), radius=10 * u.arcsec)
            break
        except Exception as e:
            print('retry', e, flush=True); time.sleep(5); t = None
    if t is not None and len(t):
        cols = {c.lower(): c for c in t.colnames}
        zc = cols.get('rvz_redshift'); oc = cols.get('main_id')
        for row in t:
            try:
                v = float(row[zc])
                if v == v:
                    z = v; src = str(row[oc]); break
            except Exception:
                pass
    out[r.eb] = dict(target=r.tgt, z=z, simbad=src)
    print(r.eb, r.tgt, z, src, flush=True)
json.dump(out, open('tmp/a_redshift.json', 'w'), indent=1)
