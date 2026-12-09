# r41-K4: natural-weight dirty-beam value of the Band 3 alpha Cen block (A002_X85dcf7_X69d) at the A-B separation,
# from ASDM metadata (asdm_uvw.py of r39 T7), and the main-lobe width.
import json, sys, numpy as np
sys.path.insert(0, '.')
import asdm_uvw as U
d = 'asdm/A002_X85dcf7_X69d/A002_X85dcf7_X69d'
ants, scans, fields, sub = U.load(d)
fd = {n: p for n, p in fields}
ra, dec = fd['alpha_centauri_A']
ts = U.target_times(scans, sub, dt=10.0, field='alpha_centauri_A')
if ts.size == 0:
    ts = U.target_times(scans, sub, dt=10.0)
u, v, w, na = U.uvw_tracks(ants, ts, ra, dec, dish=12.0)
nu = 90.4945750e9
# star offsets from the phase centre (srcspec l_star/m_star, arcsec)
lA, mA = -2.25572711, -2.28632118
lB, mB = -6.36110165, -1.37510581
dl, dm = lB - lA, mB - mA
sep = float(np.hypot(dl, dm))
b_sep = U.beam(u, v, nu, dl, dm)
# main lobe: half power radius along the A-B direction and azimuthal average
rs = np.arange(0.0, 6.01, 0.02)
prof = [U.beam(u, v, nu, r * dl / sep, r * dm / sep) for r in rs]
hp = float(rs[np.argmax(np.array(prof) < 0.5)])
# largest |beam| over a ring at the separation (all position angles) and in an annulus 3-6 arcsec
pa = np.linspace(0, 2 * np.pi, 181)
ring = [U.beam(u, v, nu, sep * np.cos(a), sep * np.sin(a)) for a in pa]
ann = [abs(U.beam(u, v, nu, r * np.cos(a), r * np.sin(a))) for r in np.arange(3.0, 6.01, 0.25) for a in pa[::3]]
out = dict(eb='A002_X85dcf7_X69d', n_ant=int(na), n_times=int(ts.size), nu_GHz=nu / 1e9,
           sep_arcsec=sep, dl_arcsec=dl, dm_arcsec=dm, beam_at_sep=b_sep,
           fwhm_along_sep_arcsec=2 * hp, ring_abs_max=float(np.max(np.abs(ring))), ring_abs_med=float(np.median(np.abs(ring))),
           annulus3_6_abs_max=float(np.max(ann)), bmax_m=float(np.max(np.hypot(u, v))),
           t0_mjd=float(ts.min() / 86400), t1_mjd=float(ts.max() / 86400))
print(json.dumps(out, indent=1))
json.dump(out, open('acen_beam_k4.json', 'w'), indent=1)
