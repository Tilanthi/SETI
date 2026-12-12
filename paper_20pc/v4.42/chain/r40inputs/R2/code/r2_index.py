#!/usr/bin/env python3
"""r40-R2: index every stored search product (<stem>_result.json with _srcspec.npz and _search.npz beside it)
under the given roots.  Output CSV: host, stem, eb, lo, hi, n_int, rms_mJy, smin_Jy, n_drift, chanw, peak, star_name
(star name from the directory).  Usage: r2_index.py HOST OUT.csv ROOT [ROOT ...]   (python3 stdlib only)"""
import csv, json, os, sys

host, out = sys.argv[1], sys.argv[2]
rows = []
for root in sys.argv[3:]:
    for dp, dn, fn in os.walk(root):
        if '/raw' in dp or dp.endswith('.ms') or '.ms/' in dp:
            dn[:] = []
            continue
        dn[:] = [d for d in dn if not d.endswith(('.ms', '.image', '.model', '.psf', '.residual', '.pb', '.sumwt',
                                                     '.flagversions', '.asdm', '.cal', '.tbl'))]
        for f in fn:
            if not f.endswith('_result.json'):
                continue
            stem = os.path.join(dp, f[:-len('_result.json')])
            if not (os.path.exists(stem + '_srcspec.npz') and os.path.exists(stem + '_search.npz')):
                continue
            try:
                r = json.load(open(stem + '_result.json'))
                lo, hi = sorted([float(r['freq_lo_GHz']), float(r['freq_hi_GHz'])])
            except Exception:
                continue
            rows.append(dict(host=host, stem=stem, eb=r.get('eb', ''), lo=lo, hi=hi, n_int=r.get('n_int'),
                             rms_mJy=r.get('rms_combined_mJy'), smin_Jy=r.get('S_min_measured_Jy'),
                             n_drift=r.get('n_drift_trials'), chanw=r.get('chanwidth_Hz'),
                             peak=r.get('star_peak_snr'), size=os.path.getsize(stem + '_srcspec.npz'),
                             mtime=int(os.path.getmtime(stem + '_result.json'))))
with open(out, 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
print(host, len(rows), 'products')
