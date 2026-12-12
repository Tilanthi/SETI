import itertools, numpy as np
from astropy.time import Time
from astropy.coordinates import SkyCoord, get_body_barycentric
import astropy.units as u
import orbit_t5 as O
A = O.ACEN
def plxoff(ra, dec, t, plx_mas):
    E = get_body_barycentric('earth', Time(t, format='jyear')).xyz.to(u.au).value
    a, d = np.radians(ra), np.radians(dec)
    # displacement of apparent position toward -Earth vector projected (Earth -> star parallax shift)
    de = plx_mas/1000 * (E[0]*np.sin(a) - E[1]*np.cos(a))
    dn = plx_mas/1000 * (E[0]*np.cos(a)*np.sin(d) + E[1]*np.sin(a)*np.sin(d) - E[2]*np.cos(d))
    return de, dn
tab4 = [(2018.78520, -1.9310, -4.3952), (2019.54796, -1.5295, -4.9884), (2019.65168, -1.4751, -5.0684)]
best=[]
for sOm, si, som in itertools.product([1,-1],[1,-1],[0,180]):
    for addOm in (0,180):
        res=[]
        for t,e_,n_ in tab4:
            de,dn = O.rel_orbit(t, A['a'], si*A['i'], A['om']+som, sOm*A['Om']+addOm, A['P'], A['T0'], A['e'])
            res.append(np.hypot(de[0]-e_, dn[0]-n_))
        best.append((max(res), sOm, si, som, addOm))
best.sort(); print(best[:4])
best=[]
for Om2 in [A['Om'], -A['Om'], 180+A['Om'], 180-A['Om']]:
  for om2 in [A['om'], -A['om'], 180+A['om'], 180-A['om']]:
    for i2 in [A['i'], -A['i'], 180-A['i']]:
        res=[]
        for t,e_,n_ in tab4:
            de,dn = O.rel_orbit(t, A['a'], i2, om2, Om2, A['P'], A['T0'], A['e'])
            res.append(np.hypot(de[0]-e_, dn[0]-n_))
        best.append((round(max(res),4), Om2, om2, i2))
best.sort(); print(best[:6])
tab2 = [('2019-07-19T23:31:14.5', 219.858829571, -60.832252293, 219.857957646, -60.830866720),
        ('2018-10-14T13:38:19', 219.860763250, -60.832171539, 219.859663542, -60.830951061),
        ('2019-08-26T20:07:30.6', 219.858613375, -60.832152358, 219.857772625, -60.830744378),
        ('2019-07-15T23:14:41.3',219.858859933,-60.832264944,219.857984904,-60.830881649)]
for d, ra, dec, rb, db in tab2:
    t = Time(d).jyear
    for comp, r0, d0 in (('A', ra, dec), ('B', rb, db)):
        c = O.acen(t, comp)
        de, dn = plxoff(c.ra.deg, c.dec.deg, t, A['plx'])
        ca = c.spherical_offsets_by(de*u.arcsec, dn*u.arcsec)
        print(d, comp, 'bary-vs-T2 %.3f"  apparent-vs-T2 %.4f"' % (c.separation(SkyCoord(r0*u.deg,d0*u.deg)).arcsec, ca.separation(SkyCoord(r0*u.deg,d0*u.deg)).arcsec))
