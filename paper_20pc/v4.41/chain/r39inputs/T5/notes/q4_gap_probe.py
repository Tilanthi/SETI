"""T5 r39: regenerate the bright-star gap (Hipparcos-2 stars within 40 pc with no Gaia DR3 match) and probe the
ALMA archive (ObsCore TAP, live, Dec 2026) for every public science row whose field holds the star at the block's
epoch with primary-beam response >= 0.22 (survey floor, Gaussian FWHM 1.13 lambda/D)."""
import json, sys, time, re
import numpy as np, pyvo
from astropy.table import Table
from astropy.coordinates import SkyCoord
from astropy.time import Time
import astropy.units as u
R = '/workspace/SETI/referee_r39/results/T5/'
H = Table.read(R + 'hip2_plx25.ecsv')
H = H[(np.array(H['e_Plx']) / np.array(H['Plx'])) <= 0.20]
G = Table.read(R + 'gdr3_plx20.ecsv')
ch = SkyCoord(np.array(H['RArad']) * u.deg, np.array(H['DErad']) * u.deg,
              pm_ra_cosdec=np.array(H['pmRA']) * u.mas / u.yr, pm_dec=np.array(H['pmDE']) * u.mas / u.yr,
              distance=(1000.0 / np.array(H['Plx'])) * u.pc, obstime=Time(1991.25, format='jyear'))
c16 = ch.apply_space_motion(new_obstime=Time(2016.0, format='jyear'))
cg = SkyCoord(np.array(G['ra']) * u.deg, np.array(G['dec']) * u.deg)
_, sep, _ = c16.match_to_catalog_sky(cg)
miss = np.where(sep.arcsec > 3.0)[0]
print('volume', len(H), 'missing', len(miss))
svc = pyvo.dal.TAPService('https://almascience.eso.org/tap')
cols = ('obs_id, member_ous_uid, proposal_id, target_name, s_ra, s_dec, s_fov, t_min, t_exptime, band_list, '
        'frequency_support, data_rights, obs_release_date, is_mosaic, antenna_arrays, science_observation, '
        'spatial_resolution, em_min, em_max')
out = []
for k, i in enumerate(miss):
    c = c16[i]
    rad = 0.12; cd = max(np.cos(np.radians(c.dec.deg)), 0.02)
    q = ("SELECT %s FROM ivoa.obscore WHERE s_dec BETWEEN %.6f AND %.6f AND s_ra BETWEEN %.6f AND %.6f"
         % (cols, c.dec.deg - rad, c.dec.deg + rad, c.ra.deg - rad / cd, c.ra.deg + rad / cd))
    for att in range(5):
        try:
            t = svc.run_sync(q, maxrec=100000).to_table(); break
        except Exception as e:
            print('retry', e); time.sleep(10)
    for r in t:
        if str(r['data_rights']) != 'Public' or str(r['science_observation']) != 'T':
            continue
        ep = Time(float(r['t_min']), format='mjd')
        cs = ch[i].apply_space_motion(new_obstime=ep)
        off = cs.separation(SkyCoord(float(r['s_ra']) * u.deg, float(r['s_dec']) * u.deg)).arcsec
        arr = str(r['antenna_arrays'])
        names = re.findall(r':(\w\w)\d\d', arr)
        if names and all(n == 'PM' for n in names):
            continue  # total power
        d = 7.0 if names and all(n in ('CM',) for n in [x for x in names if x != 'PM']) else 12.0
        for (lo, hi, res) in re.findall(r'\[([\d.]+)\.\.([\d.]+)GHz,([\d.]+)kHz', str(r['frequency_support'])):
            f = 0.5 * (float(lo) + float(hi)) * 1e9
            fwhm = 1.13 * (2.998e8 / f) / d * 206264.806
            pb = float(np.exp(-4 * np.log(2) * (off / fwhm) ** 2))
            out.append(dict(hip=int(H['HIP'][i]), hp=float(H['Hpmag'][i]), plx=float(H['Plx'][i]),
                            obs_id=str(r['obs_id']), mous=str(r['member_ous_uid']), proj=str(r['proposal_id']),
                            target=str(r['target_name']), t_min=float(r['t_min']), band=str(r['band_list']),
                            flo_ghz=float(lo), fhi_ghz=float(hi), chanw_hz=float(res) * 1e3, dish=d,
                            sep_arcsec=round(off, 3), fov_arcsec=float(r['s_fov']) * 3600, pb_resp=round(pb, 4),
                            inside_fov=bool(off <= float(r['s_fov']) * 3600 / 2), mosaic=str(r['is_mosaic']),
                            release=str(r['obs_release_date']), texp=float(r['t_exptime'])))
    if k % 20 == 0:
        print(k, len(miss), len(out), flush=True)
json.dump(out, open(R + 'gap_probe_r39.json', 'w'), indent=0)
Table(H[miss]).write(R + 'hip_no_dr3_r39.ecsv', overwrite=True)
print('rows', len(out))
