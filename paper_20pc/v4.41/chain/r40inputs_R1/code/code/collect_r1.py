#!/usr/bin/env python3
"""R1 r40: collect the lane products into (1) a manifest of every block processed and (2) a per-window table of the
re-extracted windows at the star (for the r1 D-SIGN generator and for R2's injections).

Attribution of a new crossing uses the survey's line mask exactly as cells_extract does: the 111 transitions +-50 km/s,
in the star frame f_star = f_topo (1 - v_bary/c)(1 + v_sys/c) with the window's v_bary/v_sys from cells_jobs.json
(published windows); a crossing = an event (maximal run of channels >= 5, cells_extract rule) of the star profile.
"""
import csv
import glob
import json
import os
import sys

import numpy as np

R1 = '/data/work/astra-pa/SETI/r40/R1'
OUT = sys.argv[1] if len(sys.argv) > 1 else R1 + '/results'
os.makedirs(OUT, exist_ok=True)
jobsq = json.load(open(R1 + '/queue.json'))
cj = json.load(open('/data/work/astra-pa/SETI/r15cells/cells_jobs.json'))
HALF, CK = float(cj['half']), float(cj['c'])
REST = np.array(sorted(cj['trans'].values()), float)
NAMES = {v: k for k, v in cj['trans'].items()}
vb_by = {}
for w in cj['windows']:
    vb_by[(w['eb'], round(float(w['lo']), 3))] = (float(w['v_bary']), float(w['v_sys']))
win = list(csv.DictReader(open(R1 + '/inputs/window_sign_response.csv')))
sw = {}
for r in csv.DictReader(open('/data/work/astra-pa/SETI/r40/R1/inputs/spectral_windows.csv')) if os.path.exists(R1 + '/inputs/spectral_windows.csv') else []:
    sw[(r['eb'], round(float(r['nu_lo_GHz']), 3))] = r


def events(T, trig):
    above = np.flatnonzero(T >= trig)
    if above.size == 0:
        return []
    g = [[int(above[0])]]
    for c in above[1:]:
        c = int(c)
        if c - g[-1][-1] <= 1:
            g[-1].append(c)
        else:
            g.append([c])
    return [int(x[int(np.argmax(T[x]))]) for x in g]


def vb_for(eb, lo):
    best = None
    for (e, l), v in vb_by.items():
        if e == eb and abs(l - lo) < 0.05:
            best = v
    if best is None:
        for (e, l), v in vb_by.items():
            if e == eb:
                best = v
    return best


man, wins = [], []
for x in jobsq:
    j = json.load(open(x['job']))
    td = '%s/targets/%s_%s' % (R1, j['label'], j['eb'])
    sp = td + '/logs/r1_block.json'
    s = json.load(open(sp)) if os.path.exists(sp) else {}
    cal = {}
    if os.path.exists(td + '/logs/spw_list.json'):
        sl = json.load(open(td + '/logs/spw_list.json'))
        cal = dict(route='lean' if sl.get('lean') else 'record (legacy replay)', fetch=sl.get('fetch'), batches=sl.get('batches'))
    pf = s.get('posfit', {})
    pw_ = [w for w in win if w['eb'] == j['eb']]
    rb = min((float(w['response_at_star']) for w in pw_ if w['response_at_star'] not in ('', 'nan')), default=float('nan'))
    tl = os.path.exists(td + '/logs/TOO_LARGE.json') and json.load(open(td + '/logs/TOO_LARGE.json')) or {}
    pe = os.path.exists(td + '/logs/peak_estimate.json') and json.load(open(td + '/logs/peak_estimate.json')) or {}
    m = dict(id=x['id'], cat=x['cat'], eb=j['eb'], label=j['label'], mode=j['mode'], status=x['status'],
             n_pub_windows=len(pw_), R_before_min=round(rb, 3) if rb == rb else '',
             R_after=1.0 if (j['mode'] == 'star' and x['status'] == 'done') else '',
             kept_est_GB=round(pe.get('kept_GB', tl.get('kept_GB', 0)) or 0, 2), peak_est_GB=round(tl.get('peak_batched_GB', pe.get('peak_GB', 0)) or 0, 1),
             n_restarts=x.get('n_restarts', 0),
             raw_GB=x['raw_GB'], cap_GB=x['cap_GB'], peak_GB=x.get('peak_GB'), minutes=x.get('minutes'),
             start=x.get('start'), end=x.get('end'), cal_route=cal.get('route'),
             kept_GB=round(cal['fetch']['bytes_kept'] / 1e9, 2) if cal.get('fetch') else None,
             frame_read=pf.get('read'), frame_block=pf.get('block_frame'), posfit_snr=pf.get('snr'),
             posfit_peak_minus_app=pf.get('peak_minus_app'), posfit_peak_minus_bary=pf.get('peak_minus_bary'),
             n_spw_done=sum(1 for v in s.get('spw', {}).values() if v.get('done')))
    man.append(m)
    if j['mode'] != 'star' or x['status'] != 'done':
        continue
    stars = j.get('stars') or [j['star']]
    for k, st in enumerate(stars):
        sd = td if k == 0 else '%s/star%d' % (td, k)
        for f in sorted(glob.glob(sd + '/products/*_spw*_result.json')):
            r = json.load(open(f))
            sz = f.replace('_result.json', '_search.npz')
            if not os.path.exists(sz):
                continue
            z = np.load(sz)
            prof = z['best_src'][0]
            dr = z['best_drift'][0]
            fq = z['freqs'] / 1e9
            lo, hi_ = sorted((float(r['freq_lo_GHz']), float(r['freq_hi_GHz'])))
            v = vb_for(j['eb'], lo)
            if v is None:
                vb, vs = 0.0, 0.0
                vsrc = 'none (v=0)'
            else:
                vb, vs = v
                vsrc = 'cells_jobs'
            fs = fq * (1 - vb / CK) * (1 + vs / CK)
            inmask = np.zeros(len(fq), bool)
            near = [''] * len(fq)
            for fr in REST:
                mm = (fs >= fr * (1 - HALF / CK)) & (fs <= fr * (1 + HALF / CK))
                inmask |= mm
            ev = events(prof, 5.0)
            cr = [dict(nu_topo_GHz=float(fq[c]), T=float(prof[c]), drift_Hz_s=float(dr[c]), attributed=bool(inmask[c]))
                  for c in ev]
            # the published window this belongs to (same block, overlapping band, same star)
            pub = [w for w in win if w['eb'] == j['eb'] and w['star'] == st['name']
                   and lo - 0.02 <= float(w['nu_lo_GHz']) <= hi_]
            pw = pub[0] if pub else None
            wins.append(dict(eb=j['eb'], star=st['name'], system=pw['system'] if pw else '', spw=int(f.split('_spw')[1].split('_')[0]),
                             nu_lo_GHz=lo, nu_hi_GHz=hi_, chanwidth_Hz=r['chanwidth_Hz'],
                             n_int=r['n_int'], T_max_unmasked=float(np.max(np.where(inmask, -np.inf, prof))),
                             T_max_all=float(prof.max()), n_cross=len(cr), n_cross_unattr=sum(1 for c in cr if not c['attributed']),
                             crossings=json.dumps(cr), rms_combined_mJy=r['rms_combined_mJy'], S_min_Jy=r['S_min_Jy'],
                             EIRP_min_W=r['EIRP_min_W'], pb_offset_arcsec=r['primary_beam_offset_arcsec'],
                             pb_atten=r['primary_beam_atten'], v_bary=vb, v_sys=vs, v_source=vsrc,
                             frame_read=pf.get('read') if k == 0 else ('barycentric' if not st.get('px_on', True) else 'apparent'),
                             published_window=bool(pw), published_basis=pw['window_use'] if pw else '',
                             published_eirp_p90_W=float(pw['eirp_p90_stored_W']) if pw else None,
                             product_dir=sd + '/products', job=x['id'], cat=x['cat']))

with open(OUT + '/r1_manifest.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(man[0].keys()))
    w.writeheader(); w.writerows(man)
if wins:
    with open(OUT + '/r1_windows.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(wins[0].keys()))
        w.writeheader(); w.writerows(wins)
st = {}
for m in man:
    st.setdefault((m['cat'], m['status']), 0)
    st[(m['cat'], m['status'])] += 1
print(json.dumps({'%s/%s' % k: v for k, v in sorted(st.items())}))
print('windows', len(wins))
