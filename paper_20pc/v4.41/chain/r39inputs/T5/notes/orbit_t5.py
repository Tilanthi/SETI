"""T5 r39: apparent barycentric positions of alpha Cen A/B (Akeson et al. 2021 Tables 8-9) and Sirius A
(Bond et al. 2017 orbit + Hipparcos-2 photocentre), for the block epochs. Positions are BARYCENTRIC directions at
epoch (the extractor adds the annual parallax itself)."""
import numpy as np
from astropy.coordinates import SkyCoord
from astropy.time import Time
import astropy.units as u


def kepler_E(M, e):
    E = M.copy() if np.ndim(M) else np.array(M, float)
    for _ in range(60):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return E


def rel_orbit(t_yr, a, i, om, Om, P, T0, e):
    """Relative position (dEast, dNorth) arcsec of the secondary w.r.t. the primary (Campbell elements, deg)."""
    t = np.atleast_1d(np.asarray(t_yr, float))
    M = 2 * np.pi * (t - T0) / P
    E = kepler_E(np.mod(M, 2 * np.pi), e)
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    r = a * (1 - e * np.cos(E))
    i, om, Om = np.radians(i), np.radians(om), np.radians(Om)
    x = r * (np.cos(om + nu) * np.cos(Om) - np.sin(om + nu) * np.sin(Om) * np.cos(i))  # North
    y = r * (np.cos(om + nu) * np.sin(Om) + np.sin(om + nu) * np.cos(Om) * np.cos(i))  # East
    return y, x


# Akeson et al. 2021 (AJ 162, 14) Table 8 (present work) and Table 9 (barycentre J2019.5)
ACEN = dict(a=17.4930, i=79.2430, om=231.519, Om=205.073, P=79.762, T0=1955.564, e=0.51947, fA=0.54266,
            plx=750.81, rv=-22.3796, ra0=219.85892215, dec0=-60.83163195, pmra=-3639.95, pmdec=700.40, ep0=2019.5)


def acen_bary(t_yr):
    c = SkyCoord(ACEN['ra0'] * u.deg, ACEN['dec0'] * u.deg, distance=(1000 / ACEN['plx']) * u.pc,
                 pm_ra_cosdec=ACEN['pmra'] * u.mas / u.yr, pm_dec=ACEN['pmdec'] * u.mas / u.yr,
                 radial_velocity=ACEN['rv'] * u.km / u.s, obstime=Time(ACEN['ep0'], format='jyear'))
    return c.apply_space_motion(new_obstime=Time(t_yr, format='jyear'))


def offset(c, de_arcsec, dn_arcsec):
    return c.spherical_offsets_by(de_arcsec * u.arcsec, dn_arcsec * u.arcsec)


# Sign convention: the standard Thiele-Innes projection of the Table 8 elements as printed gives B-A = (E -1.53,
# N +4.99) arcsec at 2019.548, which is what Akeson's own ABSOLUTE positions (Table 2: B is 4.99" NORTH of A) show.
# Their Table 4 prints the N-S column with the opposite sign (orbit_check.py), so it is not used here.
def acen_rel(t_yr):
    return rel_orbit(t_yr, ACEN['a'], ACEN['i'], ACEN['om'], ACEN['Om'], ACEN['P'], ACEN['T0'], ACEN['e'])


def acen(t_yr, comp):
    b = acen_bary(t_yr)
    de, dn = acen_rel(t_yr)
    de, dn = float(de[0]), float(dn[0])
    fA = ACEN['fA']
    if comp == 'A':
        return offset(b, -(1 - fA) * de, -(1 - fA) * dn)
    return offset(b, fA * de, fA * dn)



# Sirius: Bond et al. 2017 (ApJ 840, 70) Table 4 relative orbit (B - A, J2000) and Table 5 a_A (A's share)
SIR = dict(P=50.1284, a=7.4957, i=136.336, Om=45.400, T0=1994.5715, e=0.59142, om=149.161, aA=2.4761, plx=378.9)
SIR['qA'] = SIR['aA'] / SIR['a']        # A's reflex = qA * rel
# anchors: Hipparcos-2 (A, 1991.25) and Gaia DR3 2947050466531873024 (B, 2016.0)
HIPA = dict(ra=101.28854105, dec=-16.71314306, pmra=-546.01, pmdec=-1223.07, ep=1991.25)
GAIAB = dict(ra=101.28662547305618, dec=-16.72093250564587, pmra=-461.571, pmdec=-914.52, ep=2016.0)


def sirius_rel(t):
    de, dn = rel_orbit(t, SIR['a'], SIR['i'], SIR['om'], SIR['Om'], SIR['P'], SIR['T0'], SIR['e'])
    return float(de[0]), float(dn[0])


def _bary_from(anchor, share):
    """barycentre position and pm at the anchor epoch from a component (share = +qB for B, -qA for A)."""
    t = anchor['ep']; h = 0.01
    de, dn = sirius_rel(t)
    d1 = np.array(sirius_rel(t + h)); d0 = np.array(sirius_rel(t - h))
    vel = (d1 - d0) / (2 * h) * 1000.0      # mas/yr
    c = SkyCoord(anchor['ra'] * u.deg, anchor['dec'] * u.deg)
    b = c.spherical_offsets_by(-share * de * u.arcsec, -share * dn * u.arcsec)
    return b.ra.deg, b.dec.deg, anchor['pmra'] - share * vel[0], anchor['pmdec'] - share * vel[1], t


def sirius(t, comp='A', anchor='hip'):
    if anchor == 'hip':
        ra, dec, pa, pd, t0 = _bary_from(HIPA, -SIR['qA'])
    else:
        ra, dec, pa, pd, t0 = _bary_from(GAIAB, 1 - SIR['qA'])
    b = SkyCoord(ra * u.deg, dec * u.deg, distance=(1000 / SIR['plx']) * u.pc, pm_ra_cosdec=pa * u.mas / u.yr,
                 pm_dec=pd * u.mas / u.yr, radial_velocity=-5.5 * u.km / u.s,
                 obstime=Time(t0, format='jyear')).apply_space_motion(new_obstime=Time(t, format='jyear'))
    de, dn = sirius_rel(t)
    s = -SIR['qA'] if comp == 'A' else (1 - SIR['qA'])
    return b.spherical_offsets_by(s * de * u.arcsec, s * dn * u.arcsec)
