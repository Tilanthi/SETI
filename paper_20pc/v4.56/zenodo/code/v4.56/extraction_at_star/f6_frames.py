#!/usr/bin/env python3
"""v4.56 X46 F6 / pre-registered rule X46.1: early-cycle frame decision from correct-sign continuum position fits (runs on server).
Pool = every *_posfit.json under <data>/SETI (excluding *_wrongsign*), block mid-time before 2015-10-01 (MJD 57296).
Qualifies = S/N >= 8, peak not on the grid edge, |apparent - barycentric| >= 0.25 beam.  r46 queue fits (r46/X/targets) are the
newest reading of an EB and replace older fits of the same EB and star.
usage: f6_frames.py QUEUE_EARLY_EBS(comma) OUT.csv     -> CSV one row per (EB, star) + decision lines on stdout."""
import csv, glob, json, os, subprocess, sys
S = '<data>/SETI'
EARLY_MJD = 57296.0
QE = set(x for x in sys.argv[1].split(',') if x)
OUT = sys.argv[2]
files = subprocess.run(['find', S, '-name', '*_posfit*.json', '-not', '-name', '*wrongsign*'], capture_output=True, text=True).stdout.split()
rows = {}
for f in sorted(files, key=lambda p: ('/r46/' in p, os.path.getmtime(p))):   # r46 fits last -> they win
    try:
        d = json.load(open(f))
    except Exception:
        continue
    eb = os.path.basename(f).split('_posfit')[0]
    for s in d.get('stars', []):
        mjd = s.get('mjd') or d.get('mjd')
        if mjd is None or mjd >= EARLY_MJD:
            continue
        snr = s.get('snr') or 0.0
        beam = s.get('beam_arcsec') or float('nan')
        sep = s.get('app_minus_bary_arcsec') or 0.0
        edge = bool(s.get('on_grid_edge'))
        q = snr >= 8 and not edge and sep >= 0.25 * beam
        pa, pb = s.get('peak_minus_apparent_arcsec'), s.get('peak_minus_bary_arcsec')
        fr = ('barycentric' if pb < pa else 'apparent') if q else 'undetermined'
        star = s.get('key')
        rows[(eb, star)] = dict(eb=eb, star=star, mjd=round(mjd, 3), source=f.replace(S + '/', ''), snr=round(snr, 1),
                                beam_arcsec=round(beam, 3), app_minus_bary_arcsec=round(sep, 3),
                                peak_minus_apparent_arcsec=round(pa, 3), peak_minus_bary_arcsec=round(pb, 3), on_grid_edge=edge,
                                qualifies=q, frame_fit=fr, in_x46_queue=eb in QE)
R = sorted(rows.values(), key=lambda r: r['mjd'])
qual = [r for r in R if r['qualifies']]
frames = sorted({r['frame_fit'] for r in qual})
qual_ebs = sorted({r['eb'] for r in qual})
pool = frames[0] if (len(frames) == 1 and len(qual_ebs) >= 3) else None
for r in R:
    r['frame_adopted'] = r['frame_fit'] if r['qualifies'] else (pool or 'undetermined (factor kept)')
    r['basis'] = 'own fit' if r['qualifies'] else ('pool rule X46.1 (%d qualifying EBs, all %s)' % (len(qual_ebs), pool) if pool else 'pool mixed/too small')
for eb in QE - {r['eb'] for r in R}:
    R.append(dict(eb=eb, star='', in_x46_queue=True, qualifies=False, frame_fit='no fit',
                  frame_adopted=pool or 'undetermined (factor kept)', basis='no fit; pool rule X46.1' if pool else 'no fit'))
with open(OUT, 'w', newline='') as fh:
    k = list(R[0].keys()) + [c for c in ('mjd', 'source', 'snr', 'beam_arcsec', 'app_minus_bary_arcsec', 'peak_minus_apparent_arcsec',
                                         'peak_minus_bary_arcsec', 'on_grid_edge') if c not in R[0]]
    w = csv.DictWriter(fh, k); w.writeheader(); w.writerows(R)
print('early-cycle fits', len(R), 'qualifying fits', len(qual), 'EBs', len(qual_ebs), 'frames', frames, '-> pool frame', pool)
for r in qual:
    print('  Q', r['eb'], r['star'], r['snr'], r['app_minus_bary_arcsec'], r['peak_minus_apparent_arcsec'], r['peak_minus_bary_arcsec'], r['frame_fit'])
