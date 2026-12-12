"""P2 r42: tier-3 jobs (best coarse window EB of each of the 23 coarse-limit stars, freeze §7) -> p2_jobs_tier3.json.
Star astrometry: Gaia DR3 by source id; stars too bright for Gaia DR3 (alpha Cen A, Sirius A, Vega, Fomalhaut): SIMBAD
(Hipparcos-based) propagated to epoch 2016.0."""
import json, math
from astroquery.gaia import Gaia
from astroquery.simbad import Simbad
L = [  # system, eb, nu_lo, mous, gaia id or SIMBAD name
 ('alpha Cen A', 'A002_X85dcf7_X69d', 89.6273875, 'uid://A001/X11e/X28', 'S:alf Cen A'),
 ('G 272-61A', 'A002_X877e41_X14c1', 89.627387, 'uid://A002/X7fb989/Xae', '5140693571158739840'),
 ('Proxima Cen', 'A002_X1077d5b_Xa63d', 225.085939, 'uid://A001/X2d1f/X30f', '5853498713190525696'),
 ('Sirius A', 'A002_Xcc626d_X579', 144.0648875, 'uid://A001/X129e/X1ba', 'S:alf CMa'),
 ('alf CMa B', 'A002_Xd0fb35_X90dc', 197.064887, 'uid://A001/X129e/X1be', '2947050466531873024'),
 ('Wolf 28', 'A002_X9f2ff8_X25b0', 223.132812, 'uid://A001/X147/X1e3', '2552928187080872832'),
 ('Barnards star', 'A002_Xfdf45f_X478e', 223.085939, 'uid://A001/X2df9/X4f', '4472832130942575872'),
 ('Wolf 359', 'A002_Xfddca6_Xcf25', 223.085939, 'uid://A001/X15bf/X140', '3864972938605115520'),
 ('gam Lep', 'A002_Xd28a9e_Xbcdf', 225.085938, 'uid://A001/X129e/X1c6', '2964000159821218432'),
 ('CD-23 14742', 'A002_Xfec857_X6b2', 225.085939, 'uid://A001/X2dfa/X197', '4075141768785646848'),
 ('HD 33793', 'A002_Xd12f5c_X5deb', 225.085939, 'uid://A001/X1284/X1128', '4810594479418041856'),
 ('BD05 1668', 'A002_Xc74b5b_X7c16', 225.132814, 'uid://A001/X1284/X1124', '3139847906307949696'),
 ('GJ 674', 'A002_X108c378_X26b3', 225.085939, 'uid://A001/X2d1f/X317', '5951824121022278144'),
 ('Vega', 'A002_Xb83979_X761', 229.62540511880923, 'uid://A001/X2fb/Xae9', 'S:alf Lyr'),
 ('Fomalhaut', 'A002_X828760_Xe46', 349.0805125, 'uid://A002/X7fb989/Xe', 'S:alf PsA'),
 ('GJ 581', 'A002_Xd248b5_X2fa', 225.085939, 'uid://A001/X1284/X1130', '6322070093095493504'),
 ('CD-38 10980', 'A002_Xe5808e_X80a1', 225.085938, 'uid://A001/X1465/X538', '6018034958869558912'),
 ('eta Cru', 'A002_Xbe7502_X2047', 225.132812, 'uid://A001/X87c/X6de', '6053245135154609280'),
 ('WD2039-202', 'A002_Xe539c7_X113b1', 225.085938, 'uid://A001/X146d/X4c', '6857939315643803776'),
 ('WD0346-011', 'A002_Xe50c9e_X17ab', 225.085938, 'uid://A001/X1465/X544', '3251244858154433536'),
 ('TRAPPIST-1', 'A002_X12a8fc8_X10b8', 225.078125, 'uid://A001/X3819/X1e6', '2635476908753563008'),
 ('HR 2562', 'A002_Xcd64ec_X9149', 337.564887, 'uid://A001/X87a/X76b', '5480006192386819456')]
ids = [x[4] for x in L if not x[4].startswith('S:')]
t = Gaia.launch_job('SELECT source_id, ra, dec, pmra, pmdec, parallax, radial_velocity FROM gaiadr3.gaia_source WHERE source_id IN (%s)' % ','.join(ids)).get_results()
G = {str(r['source_id']): dict(ra=float(r['ra']), dec=float(r['dec']), pmra=float(r['pmra']), pmdec=float(r['pmdec']),
                               parallax=float(r['parallax']), radial_velocity=None if str(r['radial_velocity']) == '--' else float(r['radial_velocity'])) for r in t}
# SIMBAD (CDS) was unreachable on 2026-12-10; the four bright stars use their SIMBAD/Hipparcos-2 J2000 values
HIP = {'alf Cen A': (219.902066, -60.833975, -3679.25, 473.67, 754.81, -21.4),
       'alf CMa': (101.287155, -16.716116, -546.01, -1223.07, 379.21, -5.5),
       'alf Lyr': (279.234735, 38.783689, 200.94, 286.23, 130.23, -13.9),
       'alf PsA': (344.412693, -29.622237, 328.95, -164.67, 129.81, 6.5)}
jobs = []
for k, (sysn, eb, nu, mous, sid) in enumerate(L):
    if sid.startswith('S:'):
        ra, dec, pmra, pmdec, plx, rv = HIP[sid[2:]]
        dt = 16.0
        g = dict(ra=ra + pmra * dt / 3.6e6 / math.cos(math.radians(dec)), dec=dec + pmdec * dt / 3.6e6, pmra=pmra, pmdec=pmdec,
                 parallax=plx, radial_velocity=rv, source='SIMBAD/Hipparcos-2 J2000 -> 2016.0 (linear)')
    else:
        g = G[sid]
    jobs.append(dict(order=300 + k, tier='3', system=sysn, eb=eb, mous=mous, nu_lo=nu, nu_hi=nu + 1.8, gaia=g, gaia_source_id=sid))
    print(sysn, eb, round(g['ra'], 5), round(g['dec'], 5), flush=True)
json.dump(jobs, open('p2_jobs_tier3.json', 'w'), indent=1)
