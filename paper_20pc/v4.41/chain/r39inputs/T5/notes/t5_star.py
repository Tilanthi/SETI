#!/usr/bin/env python3
"""T5 r39: the extractor's star astrometry for a star WITHOUT a Gaia DR3 parallax, at one block epoch.

The survey's extractor (seti_extract_generic.py + star_lm_apparent.py) takes a J2016.0 catalogue position, proper
motion, parallax and RV and propagates them with astropy apply_space_motion to each integration, then adds the annual
parallax.  For a binary component the 2016 position + LINEAR motion is wrong (alpha Cen: arcsec; Sirius A: 3.1-3.7").
So for each block we evaluate the orbit model at the block's mid-time, take the component's INSTANTANEOUS proper motion
there (finite difference of the same model, +-0.5 d), and back-propagate that state to J2016.0 with the same
apply_space_motion.  The extractor's forward propagation then reproduces the orbit position at the block (asserted
< 0.5 mas) and follows the orbit to < 0.1 mas over a block of a few hours.

usage: t5_star.py <star_key> <mjd_mid>   -> prints `export SETI_STAR_...=` lines (and a JSON record to stderr)
star keys: aCenA aCenB SiriusA Vega Fomalhaut betLeo MCC124
"""
import sys, json
import numpy as np
from astropy.coordinates import SkyCoord
from astropy.time import Time
import astropy.units as u
sys.path.insert(0, __import__('os').path.dirname(__file__))
import orbit_t5 as O

# Hipparcos-2 (van Leeuwen 2007; I/311/hip2, epoch J1991.25) for the single stars; RV (km/s) only labels the
# pipeline's in-search line check and enters the space motion (negligible over a block).
HIP2 = {'Vega': (91262, 279.23410825, 38.78299326, 200.94, 286.23, 130.23, 0.36, -13.5),
        'Fomalhaut': (113368, 344.41177299, -29.6218368, 328.95, -164.67, 129.81, 0.47, 6.5),
        'betLeo': (57632, 177.2661596, 14.57233678, -497.68, -114.67, 90.91, 0.52, -0.2),
        'MCC124': (50156, 153.5802779, 21.07525246, -144.06, -154.79, 43.32, 1.80, 0.0)}
NAMES = {'aCenA': 'alf Cen A', 'aCenB': 'alf Cen B', 'SiriusA': 'Sirius A', 'Vega': 'Vega', 'Fomalhaut': 'Fomalhaut',
         'betLeo': 'bet Leo', 'MCC124': 'MCC 124'}


def model(key, t_jyr):
    """barycentric (BCRS) direction of the star at epoch t (Julian year), plus parallax (mas), parallax error, RV."""
    if key in ('aCenA', 'aCenB'):
        return O.acen(t_jyr, key[-1]), O.ACEN['plx'], 0.38, O.ACEN['rv']
    if key == 'SiriusA':
        return O.sirius(t_jyr, 'A', 'gaia'), O.SIR['plx'], 1.4, -5.5
    hip, ra, dec, pa, pd, plx, eplx, rv = HIP2[key]
    c = SkyCoord(ra * u.deg, dec * u.deg, distance=(1000 / plx) * u.pc, pm_ra_cosdec=pa * u.mas / u.yr,
                 pm_dec=pd * u.mas / u.yr, radial_velocity=rv * u.km / u.s, obstime=Time(1991.25, format='jyear'))
    return c.apply_space_motion(new_obstime=Time(t_jyr, format='jyear')), plx, eplx, rv


def state(key, mjd):
    t = Time(mjd, format='mjd').jyear
    c, plx, eplx, rv = model(key, t)
    h = 0.5 / 365.25
    c1, c0 = model(key, t + h)[0], model(key, t - h)[0]
    c0 = SkyCoord(c0.ra, c0.dec); c1 = SkyCoord(c1.ra, c1.dec)
    de, dn = c0.spherical_offsets_to(c1)
    pmra, pmdec = de.to(u.mas).value / (2 * h), dn.to(u.mas).value / (2 * h)
    st = SkyCoord(c.ra, c.dec, distance=(1000 / plx) * u.pc, pm_ra_cosdec=pmra * u.mas / u.yr, pm_dec=pmdec * u.mas / u.yr,
                  radial_velocity=rv * u.km / u.s, obstime=Time(t, format='jyear'))
    s16 = st.apply_space_motion(new_obstime=Time(2016.0, format='jyear'))
    # round trip exactly as the extractor does it (star_lm_apparent.py: SkyCoord(... obstime J2016) -> apply_space_motion)
    back = SkyCoord(s16.ra, s16.dec, distance=(1000 / plx) * u.pc, pm_ra_cosdec=s16.pm_ra_cosdec, pm_dec=s16.pm_dec,
                    radial_velocity=rv * u.km / u.s, obstime=Time(2016.0, format='jyear')).apply_space_motion(
                        new_obstime=Time(mjd, format='mjd'))
    err = SkyCoord(back.ra, back.dec).separation(SkyCoord(c.ra, c.dec)).to(u.mas).value
    assert err < 0.5, ('round trip', err)
    return dict(key=key, name=NAMES[key], mjd=mjd, ra_at_epoch=c.ra.deg, dec_at_epoch=c.dec.deg,
                ra2016=s16.ra.deg, dec2016=s16.dec.deg, pmra=float(s16.pm_ra_cosdec.to(u.mas / u.yr).value),
                pmdec=float(s16.pm_dec.to(u.mas / u.yr).value), plx=plx, eplx=eplx, rv=rv, roundtrip_mas=err)


if __name__ == '__main__':
    s = state(sys.argv[1], float(sys.argv[2]))
    for k, v in (('SETI_STAR_NAME', s['name']), ('SETI_STAR_RA', '%.10f' % s['ra2016']), ('SETI_STAR_DEC', '%.10f' % s['dec2016']),
                 ('SETI_STAR_PMRA', '%.4f' % s['pmra']), ('SETI_STAR_PMDEC', '%.4f' % s['pmdec']),
                 ('SETI_STAR_PARALLAX', '%.3f' % s['plx']), ('SETI_STAR_PARALLAX_ERR', '%.3f' % s['eplx']),
                 ('SETI_STAR_RV_KMS', '%.2f' % s['rv'])):
        print('export %s="%s"' % (k, v))
    sys.stderr.write(json.dumps(s) + '\n')
