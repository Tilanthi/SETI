#!/usr/bin/env python3
"""P1 r42: collect one host's lane products into (1) the processing manifest (one row per EB job) and (2) the per-window
table at the star (one row per window x star read), with every T >= 5 event of the star's profile (topocentric
frequency, T, drift, channel) for the line check, which is done in the chain (both masks, stellar frame).

   p1_collect.py ROOT HOST OUTDIR        (ROOT = /data/work/astra-pa/SETI/r42/P1 or /dev/shm/p1_r42)

Events: maximal runs of channels with T >= 5 in best_src[0] (the star's per-channel maximum over drifts), the event's
cell = its largest T -- the survey's grouping rule.  T_max = the profile maximum.  Each row is mapped to its freeze a3
row: same EB, same catalogue target_id (spectral_windows.csv row = a3 row), a3 lower edge inside the window."""
import csv
import glob
import json
import os
import sys

import numpy as np

ROOT, HOST, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
q = json.load(open(ROOT + '/queue.json'))
a3 = list(csv.DictReader(open(ROOT + '/in/a3_windows.csv')))
SW = list(csv.DictReader(open(ROOT + '/in/spectral_windows.csv')))     # deposit catalogue; a3 'row' = its 0-based row
for a in a3:
    a['target_id'] = SW[int(a['row'])]['target_id']
    assert SW[int(a['row'])]['eb'] == a['eb'] and abs(float(SW[int(a['row'])]['nu_lo_GHz']) - float(a['nu_lo_GHz'])) < 1e-5
VERS = dict(casatools='6.7.0-31', casatasks='6.7.0.31', numpy='2.2.6', astropy='6.1.7', python='3.11.18',
            extractor='seti_extract_t7.py T7_SIGN=+1 (= code/pipeline_signfix/extraction/seti_extract_generic.py)',
            search='seti_drift_search_generic.py (deposit code/pipeline/search)', calibration='delivered (calapply or scriptForCalibration replay), lean chain')


def events(T, trig=5.0):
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
    return [(x[int(np.argmax(T[x]))], len(x)) for x in g]


man, wins, JL = [], [], []
for x in q:
    if x.get('cat') in ('SEGTEST', 'LEGTEST', 'R1CHK'):
        continue
    j = json.load(open(x['job']))
    td = '%s/targets/%s_%s' % (ROOT, j['label'], j['eb'])
    s = json.load(open(td + '/logs/r1_block.json')) if os.path.exists(td + '/logs/r1_block.json') else {}
    sl = json.load(open(td + '/logs/spw_list.json')) if os.path.exists(td + '/logs/spw_list.json') else {}
    pe = json.load(open(td + '/logs/peak_estimate.json')) if os.path.exists(td + '/logs/peak_estimate.json') else {}
    cs = json.load(open(td + '/logs/calibrate_status.json')) if os.path.exists(td + '/logs/calibrate_status.json') else {}
    pf = s.get('posfit', {})
    route = ('legacy (scriptForCalibration) lean' if sl.get('legacy_lean') else
             ('legacy (scriptForCalibration) full replay' if sl and not sl.get('lean') else ('lean (calapply)' if sl else '')))
    if sl.get('segmented'):
        route += ', segmented'
    a3r = [r for r in a3 if r['eb'] == j['eb']]
    man.append(dict(eb=j['eb'], host=HOST, project_code=a3r[0]['project_code'] if a3r else '', array=a3r[0]['array'] if a3r else '',
                    band=a3r[0]['band'] if a3r else '', date_utc=a3r[0]['date_utc'] if a3r else '', n_a3_windows=len(a3r),
                    stars=';'.join(st['name'] for st in (j.get('stars') or [j['star']])), status=x['status'],
                    reason='; '.join(cs.get('errors', [])[:3]) if x['status'] != 'done' else '',
                    raw_GB=x.get('raw_GB'), kept_GB=round((sl.get('fetch') or {}).get('bytes_kept', 0) / 1e9, 2) if sl else pe.get('kept_GB'),
                    peak_GB=x.get('peak_GB'), cap_GB=x.get('cap_GB'), minutes=x.get('minutes'), start=x.get('start'), end=x.get('end'),
                    n_restarts=x.get('n_restarts', 0), route=route, n_batches=sl.get('batches'),
                    posfit_detected=pf.get('detected'), posfit_snr=pf.get('snr'), block_frame=pf.get('block_frame'),
                    posfit_peak_minus_app=pf.get('peak_minus_app'), posfit_peak_minus_bary=pf.get('peak_minus_bary'),
                    read_position='apparent (Gaia DR3 propagated to the block epoch, with parallax)',
                    phase_convention='corrected sign (T7_SIGN=+1): sky evaluated at (l,m), V ~ exp(+2 pi i (ul+vm) nu/c)',
                    n_spw_done=sum(1 for v in s.get('spw', {}).values() if v.get('done')),
                    software=json.dumps(VERS)))
    if x['status'] != 'done':
        continue
    stars = j.get('stars') or [j['star']]
    if (pf.get('detected') and pf.get('block_frame') == 'barycentric'):
        stars = list(stars) + [dict(stars[0], name=stars[0]['name'] + ' [barycentric frame]', px_on=False, alt=True)]
    for k, st in enumerate(stars):
        sd = td if k == 0 else '%s/star%d' % (td, k)
        for f in sorted(glob.glob(sd + '/products/*_spw*_result.json')):
            r = json.load(open(f))
            sz = f.replace('_result.json', '_search.npz')
            sp = f.replace('_result.json', '_srcspec.npz')
            if not os.path.exists(sz):
                continue
            z = np.load(sz)
            prof = z['best_src'][0]
            dr = z['best_drift'][0]
            fq = z['freqs'] / 1e9
            lo, hi = sorted((float(r['freq_lo_GHz']), float(r['freq_hi_GHz'])))
            ev = events(prof)
            cr = [dict(nu_topo_GHz=round(float(fq[c]), 7), T=round(float(prof[c]), 4), drift_Hz_s=round(float(dr[c]), 3),
                       chan=int(c), width_ch=int(w)) for c, w in ev]
            seg = {}
            sc = f.replace('_result.json', '_segcheck.json')
            if os.path.exists(sc):
                seg = json.load(open(sc))
            pos = {}
            if os.path.exists(sp):
                zz = np.load(sp, allow_pickle=True)
                pos = dict(t1_ra_bary=float(zz['t1_ra']), t1_dec_bary=float(zz['t1_dec']), l_star_arcsec=float(zz['l_star']) * 206264.806,
                           m_star_arcsec=float(zz['m_star']) * 206264.806, phase_ra_deg=float(np.degrees(zz['phase_ra']) % 360),
                           phase_dec_deg=float(np.degrees(zz['phase_dec'])), pos_convention=str(zz['pos_convention']) if 'pos_convention' in zz else '',
                           plx_offset_arcsec=float(zz['plx_offset_arcsec']) if 'plx_offset_arcsec' in zz else None)
            sname = st.get('star', st['name'])
            cand = [a for a in a3 if a['eb'] == j['eb'] and a['target_id'] == st.get('target_id') and abs(float(a['nu_lo_GHz']) - lo) < 0.05]
            cand = sorted(cand, key=lambda a: abs(float(a['nu_lo_GHz']) - lo))[:1]      # overlapping spws: the matching lower edge
            spw = int(os.path.basename(f).split('_spw')[1].split('_')[0])
            JL.append(dict(eb=j['eb'], read=st['name'], target_id=st.get('target_id', ''), spw=spw, alt_read=bool(st.get('alt')),
                           result=r, prof=[round(float(x), 4) for x in prof], drift=[round(float(x), 2) for x in dr],
                           freqs_GHz=[float(x) for x in fq]))
            wins.append(dict(eb=j['eb'], host=HOST, star=sname, read=st['name'], gaia_source_id=st.get('gaia_source_id', ''),
                             target_id=st.get('target_id', ''), alt_read=bool(st.get('alt')), spw=spw,
                             nu_lo_GHz=lo, nu_hi_GHz=hi, chanwidth_Hz=r['chanwidth_Hz'], n_chan=r['n_chan'], n_int=r['n_int'],
                             on_source_s=r.get('on_source_s'), T_max_all=round(float(np.nanmax(prof)), 4), n_events_ge5=len(cr),
                             events=json.dumps(cr), rms_combined_mJy=r['rms_combined_mJy'], S_min_Jy=r['S_min_Jy'],
                             S_min_measured_Jy=r.get('S_min_measured_Jy'), EIRP_min_W=r['EIRP_min_W'],
                             pb_offset_arcsec=r['primary_beam_offset_arcsec'], pb_atten=r['primary_beam_atten'],
                             distance_pc=r.get('distance_pc'), drift_max_Hz_s=r.get('drift_max_Hz_s'),
                             segmented=bool(seg), annulus_identical=seg.get('annulus_identical') if seg else '',
                             n_segments=seg.get('n_segments', '') if seg else '',
                             a3_candidates=';'.join('%s:%s' % (a['row'], a['pb_offset_arcsec']) for a in cand),
                             product_stem=f.replace('_result.json', ''), **pos))
# map each window row to its a3 row (same EB, same catalogue target_id = Gaia component, a3 lower edge inside the window)
for w in wins:
    c = [x.split(':') for x in w['a3_candidates'].split(';') if x]
    assert len(c) <= 1, (w['eb'], w['read'], w['spw'], c)
    w['a3_row'] = '' if (w['alt_read'] or not c) else c[0][0]
fn = list(man[0].keys()) if man else []
with open('%s/p1_manifest_%s.csv' % (OUT, HOST), 'w', newline='') as fh:
    wr = csv.DictWriter(fh, fieldnames=fn); wr.writeheader(); wr.writerows(man)
if wins:
    fn = list(wins[0].keys())
    for w in wins:
        for k in fn:
            w.setdefault(k, '')
    with open('%s/p1_windows_%s.csv' % (OUT, HOST), 'w', newline='') as fh:
        wr = csv.DictWriter(fh, fieldnames=fn, extrasaction='ignore'); wr.writeheader(); wr.writerows(wins)
with open('%s/p1_results_%s.jsonl' % (OUT, HOST), 'w') as fh:
    for x in JL:
        fh.write(json.dumps(x) + '\n')
print(len(man), 'EB jobs;', sum(1 for m in man if m['status'] == 'done'), 'done;', len(wins), 'window reads')
