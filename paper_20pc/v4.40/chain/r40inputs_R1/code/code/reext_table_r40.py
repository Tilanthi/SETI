#!/usr/bin/env python3
"""R1 r40: results/r1_windows.csv (collect_r1.py) -> results/reext_windows_r40.csv, the input of the r1 D-SIGN generator
(chain r40inputs_R1/reext_windows_r40.csv; same columns as r39inputs_T7/reext_windows.csv + star, frame_read).

One row per PUBLISHED window that was re-extracted this round at the star's true position (or, for early-cycle blocks
whose continuum fit detects the star, at the fitted position).  noise_ratio = re-extracted rms / published rms of the
same window (spectral_windows.csv rms_mJy); the generator floors it at 1.  New crossing = the window's primary (highest
event of the star profile with T >= 5; one per window, as the survey counts); attributed = inside the survey line mask in
the star frame (collect_r1.py); other unattributed events >= 5 are listed as weaker cells.
"""
import csv
import json
import sys

R1 = '/data/work/astra-pa/SETI/r40/R1'
rows = list(csv.DictReader(open(R1 + '/results/r1_windows.csv')))
sw = list(csv.DictReader(open(R1 + '/inputs/spectral_windows.csv')))
win = list(csv.DictReader(open(R1 + '/inputs/window_sign_response.csv')))
out = []
for r in rows:
    if r['published_window'] != 'True':
        continue
    lo, hi = float(r['nu_lo_GHz']), float(r['nu_hi_GHz'])
    pub = [w for w in win if w['eb'] == r['eb'] and w['star'] == r['star'] and lo - 0.02 <= float(w['nu_lo_GHz']) <= hi]
    if len(pub) != 1:
        print('ambiguous/missing published window', r['eb'], r['star'], lo, len(pub))
        continue
    p = pub[0]
    s = [x for x in sw if x['eb'] == r['eb'] and x['star'] == r['star'] and abs(float(x['nu_lo_GHz']) - float(p['nu_lo_GHz'])) < 1e-3]
    rms_pub = float(s[0]['rms_mJy']) if s else float('nan')
    ev = json.loads(r['crossings'])
    # the survey counts ONE crossing per window: its primary = the highest event with T >= 5 (attributed when it lies in
    # the line mask); the other events >= 5 are groups of that window (unattributed ones = 'weaker cells')
    cr = [max(ev, key=lambda c: c['T'])] if ev else []
    weak = [c for c in ev if cr and c is not cr[0] and not c['attributed']]
    fit = 'fitted' in (r['frame_read'] or '')
    out.append(dict(eb=r['eb'], nu_lo_GHz=p['nu_lo_GHz'], spw=r['spw'], star=r['star'],
                    source='R1 r40 lean re-extraction at the %s (%s)' % ('fitted position' if fit else 'true position',
                                                                       r['frame_read']),
                    T_max_new='' if r['T_max_unmasked'] in ('-inf', 'inf') else r['T_max_unmasked'], T_max_record=s[0].get('T_star_narrow_field', '') if s else '',
                    repro_T_reldiff='', noise_ratio='%.4f' % (float(r['rms_combined_mJy']) / rms_pub) if rms_pub == rms_pub else '',
                    n_new_crossings=len(cr), new_crossings=';'.join('%.6f:%.2f:%s' % (c['nu_topo_GHz'], c['T'], 'A' if c['attributed'] else 'U') for c in cr),
                    n_new_attributed=sum(1 for c in cr if c['attributed']), frame_read=r['frame_read'],
                    n_events_ge5=len(ev), weaker_unattributed=';'.join('%.6f:%.2f' % (c['nu_topo_GHz'], c['T']) for c in weak),
                    published_basis=p['window_use'], rms_new_mJy=r['rms_combined_mJy'], rms_published_mJy=rms_pub,
                    product_dir=r['product_dir']))
with open(R1 + '/results/reext_windows_r40.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0].keys()))
    w.writeheader(); w.writerows(out)
print(len(out), 'windows;', len({o['eb'] for o in out}), 'blocks')
