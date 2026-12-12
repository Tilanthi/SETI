#!/usr/bin/env python3
"""P2 r42 WP-A5: compare the clean-environment regeneration with the main run at the FREEZE §10 tolerances.
usage: a5_compare.py A5_OUT_DIR A5REC_DIR OUT_DIR
Tolerances: per-window median de-drifted noise and P_trig within 5 %; window UL within 10 % (or inside the record's
5-95 % bootstrap range); crossing T within +-0.2 and frequency within 1 channel (beta Pic CO(1-0), 61 Vir); 99th
percentile of control T within +-0.1.
UL_new = UL_record x (P_trig_new / P_trig_record) x (m6_new / m6_record): the conversion to watts (distance, channel
width, primary-beam and other applied terms, c_vis) is the record's; the data-dependent parts are regenerated.
Output: a5_windows.csv (per-window sensitivity catalogue for S3), a5_summary.json."""
import csv, glob, json, os, sys
A5, REC, OUT = sys.argv[1:4]
os.makedirs(OUT, exist_ok=True)
WR = json.load(open(REC + '/a5_windows_record.json'))
WL = {r['key']: r for r in csv.DictReader(open(REC + '/window_limits_A.csv'))}
CROSS = {'A002_Xf5d76d_Xeb8': (30.765357971191406, 115.26032551364654), 'A002_Xc079b5_X82f': (5.946630001068115, 346.31381148008694)}
rows = []
for d in sorted(glob.glob(A5 + '/A002_*/a5_state.json')):
    s = json.load(open(d))
    for key, w in s['windows'].items():
        rc = WR[key]
        rr = json.load(open(REC + '/%s_%s_result.json' % (rc['class'], os.path.basename(rc['stem']))))
        r = dict(eb=s['eb'], key=key, cls=rc['class'], nu_lo_GHz=rc['nu_lo_GHz'], chan_width_Hz=rc['chan_width_Hz'],
                 status=w.get('error') or 'regenerated')
        if 'S_min_measured_Jy' in w:
            p_new, p_rec = w['S_min_measured_Jy'], rr['S_min_measured_Jy']
            c_new, c_rec = w['ctrl_pct_50_90_99_100'][2], rr['control_snr_percentiles_50_90_99_100'][2]
            r.update(n_int_new=w['n_int'], n_int_rec=rr['n_int'], ptrig_new_Jy=p_new, ptrig_rec_Jy=p_rec,
                     noise_new_Jy=p_new / 5, noise_rec_Jy=p_rec / 5, ptrig_ratio=p_new / p_rec,
                     ptrig_ok=abs(p_new / p_rec - 1) <= 0.05, ctrl99_new=c_new, ctrl99_rec=c_rec,
                     ctrl99_diff=c_new - c_rec, ctrl99_ok=abs(c_new - c_rec) <= 0.1,
                     Tstar_new=w['star_peak_snr'], Tstar_rec=rr['star_peak_snr'])
            if s['eb'] in CROSS and rc['class'] == 'A':
                T0, f0 = CROSS[s['eb']]
                dch = abs(w['star_peak_freq_GHz'] - f0) * 1e9 / rc['chan_width_Hz']
                r.update(cross_T_new=w['star_peak_snr'], cross_T_rec=T0, cross_f_new_GHz=w['star_peak_freq_GHz'],
                         cross_f_rec_GHz=f0, cross_dT=w['star_peak_snr'] - T0, cross_dchan=dch,
                         cross_ok=abs(w['star_peak_snr'] - T0) <= 0.2 and dch <= 1.0)
            fit = w.get('fit') or {}
            if rc['class'] == 'A' and 'm6' in fit and key in WL:
                wl = WL[key]
                m6r, ulr = float(wl['m6']), float(wl['ul6_W'])
                ul = ulr * (p_new / p_rec) * (fit['m6'] / m6r)
                r.update(m6_new=fit['m6'], m6_rec=m6r, m6_new_lo=fit.get('m6_lo'), m6_new_hi=fit.get('m6_hi'),
                         ul_new_W=ul, ul_rec_W=ulr, ul_rec_lo_W=float(wl['ul6_lo_W']), ul_rec_hi_W=float(wl['ul6_hi_W']),
                         ul_ratio=ul / ulr, ul_ok=(abs(ul / ulr - 1) <= 0.10) or (float(wl['ul6_lo_W']) <= ul <= float(wl['ul6_hi_W'])),
                         n_inj=w['inj']['n'], seed=w['inj']['seed'])
        rows.append(r)
keys = []
for r in rows:
    for k in r:
        if k not in keys:
            keys.append(k)
with open(OUT + '/a5_windows.csv', 'w', newline='') as fh:
    wr = csv.DictWriter(fh, keys); wr.writeheader(); wr.writerows(rows)
reg = [r for r in rows if r['status'] == 'regenerated']
S = dict(n_eb=len({r['eb'] for r in rows}), n_windows=len(rows), n_regenerated=len(reg),
         ptrig_ok=sum(r['ptrig_ok'] for r in reg), ctrl99_ok=sum(r['ctrl99_ok'] for r in reg),
         n_ul=sum(1 for r in reg if 'ul_ok' in r), ul_ok=sum(r.get('ul_ok', False) for r in reg),
         max_abs_ptrig_dev=max(abs(r['ptrig_ratio'] - 1) for r in reg) if reg else None,
         max_abs_ctrl99_diff=max(abs(r['ctrl99_diff']) for r in reg) if reg else None,
         ul_ratio_range=[min(r['ul_ratio'] for r in reg if 'ul_ratio' in r), max(r['ul_ratio'] for r in reg if 'ul_ratio' in r)] if any('ul_ratio' in r for r in reg) else None,
         crossings=[{k: r[k] for k in r if k.startswith('cross') or k == 'eb'} for r in reg if 'cross_T_new' in r],
         disagreements=[{k: r.get(k) for k in ('eb', 'key', 'ptrig_ratio', 'ctrl99_diff', 'ul_ratio', 'cross_dT', 'cross_dchan')}
                        for r in reg if not (r['ptrig_ok'] and r['ctrl99_ok'] and r.get('ul_ok', True) and r.get('cross_ok', True))],
         not_regenerated=[{'eb': r['eb'], 'key': r['key'], 'status': r['status']} for r in rows if r['status'] != 'regenerated'])
json.dump(S, open(OUT + '/a5_summary.json', 'w'), indent=1, default=float)
print(json.dumps(S, indent=1, default=float))
