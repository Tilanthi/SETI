import numpy as np, json
from astropy.time import Time
from astropy.coordinates import SkyCoord
import astropy.units as u
import orbit_t5 as O
from orbit_check import plxoff
for t, sep, pa in [(2016.6361, 10.6960, 74.630), (2010.6697, 9.0212, 88.950)]:
    de, dn = O.sirius_rel(t); print(t, 'model sep %.4f PA %.3f' % (np.hypot(de, dn), np.degrees(np.arctan2(de, dn)) % 360), 'pub', sep, pa)
F = json.load(open('/workspace/SETI/paper_20pc/v4.38/chain/r17inputs/siriusfield_r17.json'))
for b in F['blocks']:
    t = Time(b['date_obs']).jyear
    m = SkyCoord(b['cen_ra'] * u.deg, b['cen_dec'] * u.deg)
    for anc in ('hip', 'gaia'):
        c = O.sirius(t, 'A', anc)
        de, dn = plxoff(c.ra.deg, c.dec.deg, t, O.SIR['plx'])
        ca = c.spherical_offsets_by(de * u.arcsec, dn * u.arcsec)
        print(b['eb'], b['band'], anc, 'ALMA continuum centroid vs orbit-A apparent: %.3f"  (beam %.2f, S/N %.0f)' % (ca.separation(m).arcsec, b['bmin_arcsec'], b['snr']))
    print('   gaia vs hip anchor %.3f"' % O.sirius(t, 'A', 'hip').separation(O.sirius(t, 'A', 'gaia')).arcsec)
