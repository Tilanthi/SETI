#!/usr/bin/env python3
"""S3 (r38 A7) hyd-astra: one row per stored per-window product (*_result.json) with spw id, window, peak,
primary-beam offset and the star position recorded in the matching *_srcspec.npz (t1_ra/t1_dec, phase centre).
Read-only over /data/work/astra-pa/SETI/targets.  -> products_s3.csv"""
import csv, glob, json, os, re, sys
import numpy as np
ROOT = sys.argv[1] if len(sys.argv) > 1 else '/data/work/astra-pa/SETI/targets'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'products_s3.csv'
HOST = sys.argv[3] if len(sys.argv) > 3 else 'hyd'
# ROOT is a directory (<ROOT>/*/products/*_result.json) or a text file listing result.json paths
FILES = (sorted(glob.glob(os.path.join(ROOT, '*', 'products', '*_result.json'))) if os.path.isdir(ROOT)
         else [l.strip() for l in open(ROOT) if l.strip()])
cols = ['host', 'path', 'target', 'eb', 'spw', 'flo', 'fhi', 'nchan', 'chanw', 'peakf', 'peaksnr', 'peakchan', 'rescls', 'pb_offset_arcsec',
        'pb_fwhm_arcsec', 'pb_atten', 'on_source_s', 'n_int', 't_first_mjd', 'star_ra', 'star_dec', 'phase_ra_deg',
        'phase_dec_deg', 'star_name_npz', 'has_srcspec', 'mtime']
with open(OUT, 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(cols)
    for f in FILES:
        tdir = f.split('/')[-3]
        try:
            d = json.load(open(f))
        except Exception:  # noqa
            continue
        if not isinstance(d, dict) or 'freq_lo_GHz' not in d:
            continue
        m = re.search(r'_spw(\d+)_result\.json$', f)
        spw = m.group(1) if m else ''
        sp = f.replace('_result.json', '_srcspec.npz')
        ra = dec = pra = pdec = t0 = ''; nm = ''; has = 0
        if os.path.exists(sp):
            try:
                z = np.load(sp, allow_pickle=True)
                ra, dec = float(z['t1_ra']), float(z['t1_dec'])
                pra, pdec = float(np.degrees(z['phase_ra'])) % 360, float(np.degrees(z['phase_dec']))
                t = z['times']; t0 = float(t.min()) / 86400.0 if t.size else ''
                nm = str(z['star_name']); has = 1
            except Exception as e:  # noqa
                nm = 'ERR ' + repr(e)[:60]
        w.writerow([HOST, os.path.relpath(f, ROOT) if os.path.isdir(ROOT) else f, tdir, d.get('eb'), spw, d.get('freq_lo_GHz'), d.get('freq_hi_GHz'), d.get('n_chan'),
                    d.get('chanwidth_Hz'), d.get('star_peak_freq_GHz'), d.get('star_peak_snr'), d.get('star_peak_chan'),
                    d.get('resolution_class'), d.get('primary_beam_offset_arcsec'), d.get('primary_beam_fwhm_arcsec'),
                    d.get('primary_beam_atten'), d.get('on_source_s'), d.get('n_int'), t0, ra, dec, pra, pdec, nm, has,
                    int(os.path.getmtime(f))])
print('wrote', OUT)
