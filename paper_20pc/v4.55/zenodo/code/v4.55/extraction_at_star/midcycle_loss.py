#!/usr/bin/env python3
"""v4.55 X46 (note ruling 08:51Z): limit-setting and candidate windows in EBs dated 2015-10-01..2016-12-31 (frame switch date not
constrained by continuum fits) and their response loss if the block's frame were barycentric: offset = parallax displacement at the EB
epoch (Earth's barycentric position perpendicular to the star), loss = 1 - Gaussian beam response at that offset.
-> results/X46/midcycle_frame_loss.csv"""
import csv, json, glob, numpy as np
from astropy.time import Time
from astropy.coordinates import get_body_barycentric
R46 = '<work>/SETI/review_r46'
SW = list(csv.DictReader(open('<work>/SETI/r45build/i45/chain/ALMA_Technosignatures_40pc/catalogues/spectral_windows.csv')))
info = {}
for r in SW:
    info.setdefault(r['eb'], (r['star'], r['t_start_mjd'], float(r['ra_deg']), float(r['dec_deg']), r['date_utc']))
jobs = {json.load(open(f))['eb']: json.load(open(f))['star'] for f in glob.glob(R46 + '/code/X46/build/jobs/*.json')}
SD = json.load(open(R46 + '/code/X46/star_dicts.json'))
norm = lambda s: s.replace(' ', '').replace('-', '').lower()
def star(eb, *names):
    if eb in jobs: return jobs[eb]
    for nm in names:
        for k, v in SD.items():
            if norm(k) == norm(nm) or norm(v.get('name', '')) == norm(nm): return v
    return None
mid = lambda e: e in info and '2015-10-01' <= info[e][4] <= '2016-12-31'
items = [(r['system'], r['star'], r['eb'], float(r['beam_arcsec']), 'limit') for r in csv.DictReader(open(R46 + '/results/L/table6_extra_L.csv')) if mid(r['eb'])]
items += [(r['star'], r['star'], r['eb'], None, 'candidate') for r in csv.DictReader(open(R46 + '/results/V/candidates_v46.csv')) if mid(r['eb'])]
BEAM = {}
for (s_, st, eb, b, k) in items:
    if b: BEAM[eb] = b
for f in glob.glob(R46 + '/results/X46/posfit_beams.json'):
    BEAM.update(json.load(open(f)))
out = []
for sysn, stn, eb, beam, kind in items:
    nm, mjd, ra, de, date = info[eb]
    s = star(eb, nm, stn, sysn)
    plx = s.get('plx', s.get('parallax'))
    E = get_body_barycentric('earth', Time(float(mjd), format='mjd', scale='utc')).xyz.to('au').value
    a, d = np.radians(ra), np.radians(de); n = np.array([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)])
    off = plx / 1000 * np.linalg.norm(E - np.dot(E, n) * n)
    beam = beam or BEAM.get(eb)
    R = np.exp(-4 * np.log(2) * (off / beam) ** 2) if beam else None
    out.append(dict(kind=kind, system=sysn, eb=eb, date=date, plx_mas=round(plx, 2), offset_arcsec=round(off, 4), beam_arcsec=beam or '',
                    loss_if_bary=round(1 - R, 4) if R is not None else '', beam_giving_2pc_loss=round(off / 0.0855, 3)))
with open(R46 + '/results/X46/midcycle_frame_loss.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, list(out[0])); w.writeheader(); w.writerows(out)
for o in out: print(o)
