#!/usr/bin/env python3
"""v4.57 X45 copy of v4.57 X x_build.py (labels x45). v4.57 X: hand-off builder = r43 RAW-A rawb_build_k1.py (= RAW-B rawb_build.py = P1 r42 p1_build.py) with r44 paths/labels.
Run at the chain root (read-only). env XB_OUT (outputs + a3_windows_x46.csv + read_positions.json), XB_RAW (p1_collect outputs)."""
"""RAW-B r43 (rawb_build.py = P1 r42's p1_build.py with the R10 window list in place of the A3 list): build the chain
Differences from p1_build.py: window list = r43inputs/RAWB/a3_windows_r10.csv (same schema, rows of
catalogues/spectral_windows.csv); outputs r43inputs/RAWB/{reext_windows_r43.csv, rawb_windows.csv, control_rows_r43.json,
rawb_manifest.csv, rawb_secondary_reads.csv}; 'frame_read'/'source' carry the read position of each EB (apparent, or the
fitted continuum position where Amendment B1 applied); eta_px_published (the omitted-parallax factor inside the published
limit, to be removed after a re-read, Amendment B1 c) is carried per row.
--- P1 r42 docstring follows ---
of i42, so that the chain's own frame and mask modules are used).

Inputs  (r42inputs/P1/raw/): p1_windows_<host>.csv, p1_results_<host>.jsonl, p1_manifest_<host>.csv (p1_collect.py).
Outputs (r42inputs/P1/):
  reext_windows_r42.csv  star side, r40inputs_R1/reext_windows_r40.csv columns (+ target_id, a3_row, pre-inspection /
                         full-mask attribution, screen flag): read by t7_dsign_r39.py (patched by install_p1.sh) -> the
                         window table rows of the included A3 windows become 're-extracted'.
  p1_windows.csv         S3's format (r40inputs_R1/r1_windows.csv columns + array, p1_status); crossings = EVERY group with
                         T >= 5 at the star {nu_topo_GHz, T, drift_Hz_s, attributed [full mask], attributed_pre, screened}.
  control_rows_r42.json  control side, corrected_export_v399.json 'rows' schema (one row per A3 window x star read).
  p1_manifest.csv        every EB of freeze_r42/a3_windows.csv: status, reason, sizes, route, software, read position.
  p1_secondary_reads.csv the barycentric-frame secondary reads (proposal; not used by any generator).
Frame and masks: f* = f_topo (1 - v_bary/c)(1 + v_sys/c) with v_bary, v_sys of the window (unmask_r26.json, row-aligned
with spectral_windows.csv); FULL mask = maskframe_v411.TRANS_ALL (+-50 km/s); PRE-INSPECTION = premask_r42.PRE (F0-D1);
screen (M5) = the chance code's telluric radius, topocentric (calib_r15 telluric lines, 2 x Tsys resolution).
Groups = maximal channel runs with T >= 5 of the star's per-channel maximum over drift; primary = the largest.
"""
import csv, glob, json, os, sys, bisect
import numpy as np

HERE = os.getcwd()
sys.path.insert(0, HERE)
import maskframe_v411 as mf          # noqa: E402
import premask_r42 as pm             # noqa: E402
import calib_r15 as c15              # noqa: E402

R = os.environ['XB_OUT']      # outputs (+ a3_windows_r10.csv, read_positions.json)
RAW = os.environ.get('XB_RAW', os.path.join(R, 'raw'))
C = mf.C_KMS
HALF = mf.MASK_HALF_KMS
FULL = np.array(sorted(v[0] for v in mf.TRANS_ALL.values()))
PRE = np.array(sorted(v[0] for v in pm.PRE.values()))
TLSPEC = json.load(open(os.path.join(HERE, 'r15inputs/calib/calspec_r15.json')))
TL_RAD = 2 * float(TLSPEC['tsys_resolution_MHz'])
TL = sorted(x[0] for x in c15.telluric_lines(float(TLSPEC['t_atmosphere_K']), 80.0, 1000.0)[1])
UM = json.load(open(os.path.join(HERE, 'unmask_r26.json')))['windows']
DEP = os.environ.get('P1_DEP') or (os.path.join(HERE, 'ALMA_Technosignatures_40pc') if os.path.exists(os.path.join(HERE, 'ALMA_Technosignatures_40pc/catalogues/spectral_windows.csv'))
                                    else '<data>/r42/work/chain/ALMA_Technosignatures_40pc')     # deposit tables (made by make)
SW = list(csv.DictReader(open(os.path.join(DEP, 'catalogues/spectral_windows.csv'))))
WSR = list(csv.DictReader(open(os.path.join(DEP, 'catalogues/window_sign_response.csv'))))
A3 = list(csv.DictReader(open(os.path.join(R, 'a3_windows_x46.csv'))))
RDPOS = json.load(open(os.path.join(R, 'read_positions.json')))     # eb -> {'frame_read': ..., 'source': ...}
PXF = {}
for _c in 'AB':
    for _r in csv.DictReader(open(os.path.join(DEP, 'sensitivity/class_%s_limits.csv' % _c))):
        PXF[(_r['eb'], round(float(_r['nu_lo_GHz']), 4))] = float(_r['eta_px_retained'] or 1)
assert len(UM) == len(SW) == len(WSR)


def inmask(fs, rest):
    fs = np.atleast_1d(fs)
    m = np.zeros(fs.shape, bool)
    for fr in rest:
        m |= (fs >= fr * (1 - HALF / C)) & (fs <= fr * (1 + HALF / C))
    return m


def screened(f_topo):
    x = f_topo * 1e3
    j = bisect.bisect_left(TL, x)
    return any(abs(x - TL[k]) <= TL_RAD for k in (j - 1, j) if 0 <= k < len(TL))


def groups(T, trig=5.0):
    a = np.flatnonzero(T >= trig)
    if not a.size:
        return []
    g = [[int(a[0])]]
    for c in a[1:]:
        (g[-1].append(int(c)) if c - g[-1][-1] <= 1 else g.append([int(c)]))
    return [x[int(np.argmax(T[x]))] for x in g]


wins, res, man = [], {}, []
for f in sorted(glob.glob(os.path.join(RAW, 'p1_windows_*.csv'))):
    wins += list(csv.DictReader(open(f)))
for f in sorted(glob.glob(os.path.join(RAW, 'p1_results_*.jsonl'))):
    for line in open(f):
        x = json.loads(line)
        res[(x['eb'], x['read'], int(x['spw']))] = x
for f in sorted(glob.glob(os.path.join(RAW, 'p1_manifest_*.csv'))):
    man += list(csv.DictReader(open(f)))

reext, s3, ctrl, sec = [], [], [], []
for w in wins:
    x = res[(w['eb'], w['read'], int(w['spw']))]
    T = np.array(x['prof']); fq = np.array(x['freqs_GHz']); dr = np.array(x['drift'])
    r = x['result']
    row = int(w['a3_row']) if w['a3_row'] else None
    if row is not None:
        u = UM[row]
        vb = float(u['v_bary_kms']) if u['v_bary_kms'] is not None else 0.0
        vs = float(u['v_sys_kms']) if u['v_sys_kms'] is not None else 0.0     # no catalogued v_sys: declared at zero
    else:      # secondary/extra reads: frame of the same EB window (first a3 row of the EB inside this window)
        cand = [a for a in A3 if a['eb'] == w['eb'] and float(w['nu_lo_GHz']) - 0.02 <= float(a['nu_lo_GHz']) <= float(w['nu_hi_GHz'])]
        u = UM[int(cand[0]['row'])] if cand else dict(v_bary_kms=0.0, v_sys_kms=0.0)
        vb, vs = float(u['v_bary_kms'] or 0), float(u['v_sys_kms'] or 0)
    fs = fq * (1 - vb / C) * (1 + vs / C)
    mfull, mpre = inmask(fs, FULL), inmask(fs, PRE)
    ev = [dict(nu_topo_GHz=round(float(fq[c]), 7), nu_star_GHz=round(float(fs[c]), 7), T=round(float(T[c]), 4),
               drift_Hz_s=round(float(dr[c]), 3), attributed=bool(mfull[c]), attributed_pre=bool(mpre[c]),
               screened=bool(screened(fq[c]))) for c in groups(T)]
    prim = max(ev, key=lambda e: e['T']) if ev else None
    tmu = float(np.max(np.where(mfull, -np.inf, T))) if (~mfull).any() else float('nan')
    if row is None:
        sec.append(dict(eb=w['eb'], read=w['read'], spw=w['spw'], nu_lo_GHz=w['nu_lo_GHz'], T_max_unmasked=tmu,
                        crossings=json.dumps(ev), rms_mJy=r['rms_combined_mJy'], product=w['product_stem']))
        continue
    s = SW[row]; a3 = [a for a in A3 if int(a['row']) == row][0]
    rms_pub = float(s['rms_mJy']) if s['rms_mJy'] not in ('', 'nan') else float('nan')
    weak = [e for e in ev if prim and e is not prim and not e['attributed']]
    reext.append(dict(eb=w['eb'], nu_lo_GHz=s['nu_lo_GHz'], spw=w['spw'], star=a3['star'],
                      source=RDPOS[w['eb']]['source'],
                      T_max_new='' if not np.isfinite(tmu) else '%.6f' % tmu, T_max_record=s.get('T_star_narrow_field', ''),
                      repro_T_reldiff='', noise_ratio='%.4f' % (float(r['rms_combined_mJy']) / rms_pub) if rms_pub == rms_pub else '',
                      n_new_crossings=1 if prim else 0,
                      new_crossings=('%.6f:%.2f:%s' % (prim['nu_topo_GHz'], prim['T'], 'A' if prim['attributed'] else 'U')) if prim else '',
                      n_new_attributed=int(bool(prim and prim['attributed'])), frame_read=RDPOS[w['eb']]['frame_read'], n_events_ge5=len(ev),
                      weaker_unattributed=';'.join('%.6f:%.2f' % (e['nu_topo_GHz'], e['T']) for e in weak),
                      published_basis='re-extracted', rms_new_mJy=r['rms_combined_mJy'], rms_published_mJy=rms_pub,
                      product_dir=w['product_stem'].rsplit('/', 1)[0], target_id=s['target_id'], a3_row=row,
                      a3_reason=a3['reason_not_read_at_star'], host=w['host'], product_stem=w['product_stem'],
                      v_bary_kms=vb, v_sys_kms=vs, primary_attributed_pre=int(bool(prim and prim['attributed_pre'])),
                      primary_screened=int(bool(prim and prim['screened'])), segmented=w['segmented'],
                      annulus_identical=w['annulus_identical'],
                      eta_px_published=PXF.get((w['eb'], round(float(s['nu_lo_GHz']), 4)), 1.0),
                      reason_r10=a3['reason_not_read_at_star']))
    s3.append(dict(eb=w['eb'], star=a3['star'], system=a3['system'], spw=w['spw'], nu_lo_GHz=w['nu_lo_GHz'],
                   nu_hi_GHz=w['nu_hi_GHz'], chanwidth_Hz=w['chanwidth_Hz'], n_int=w['n_int'], T_max_unmasked=tmu,
                   T_max_all=float(np.max(T)), n_cross=len(ev), n_cross_unattr=sum(1 for e in ev if not e['attributed']),
                   crossings=json.dumps(ev), rms_combined_mJy=r['rms_combined_mJy'], S_min_Jy=r['S_min_Jy'],
                   EIRP_min_W=r['EIRP_min_W'], pb_offset_arcsec=r['primary_beam_offset_arcsec'], pb_atten=r['primary_beam_atten'],
                   v_bary=vb, v_sys=vs, v_source='unmask_r26.json', frame_read=RDPOS[w['eb']]['frame_read'], published_window=True,
                   published_basis='re-extracted', published_eirp_p90_W=WSR[row]['eirp_p90_stored_W'],
                   product_dir=w['product_stem'].rsplit('/', 1)[0], job=w['eb'], cat='v4.57 X46', array=a3['array'],
                   p1_status='included', a3_row=row, target_id=s['target_id']))
    ctrl.append(dict(target=w['product_stem'].split('/')[-3], star_name=a3['star'], band=int(a3['band']), eb=w['eb'],
                     star_snr=r.get('star_peak_snr'), src_snr=r.get('src_region_peak_snr'), ctrl_max=r.get('control_peak_snr'),
                     ctrl_med=float(np.median(r['ctrl_all'])) if r.get('ctrl_all') else None,
                     ctrl_p90=float(np.percentile(r['ctrl_all'], 90)) if r.get('ctrl_all') else None,
                     n_ge_star=r.get('n_control_ge_star'), n_ctrl=r.get('n_control'), n_src=r.get('n_src_positions'),
                     dist_pc=r.get('distance_pc'), eirp=r.get('EIRP_min_W'), flo=r['freq_lo_GHz'], fhi=r['freq_hi_GHz'],
                     chanw=r['chanwidth_Hz'], bw=r.get('bandwidth_Hz'), drift_max=r.get('drift_max_Hz_s'),
                     ndrift=r.get('n_drift_trials'), onsrc=r.get('on_source_s'), rms=(r.get('rms_per_int_mJy') or 0) / 1e3,
                     smin=r.get('S_min_Jy'), res=r.get('resolution_class'), line=r.get('nearest_known_line'),
                     line_off=r.get('nearest_known_line_offset_MHz'), likely=r.get('likely_line_contamination'),
                     old_flag=r.get('legacy_src_gt_ctrl_flag'), ctrl_all=r.get('ctrl_all'), a3_row=row,
                     target_id=s['target_id'], source='v4.57 X46 read: ' + RDPOS[w['eb']]['frame_read']))

# manifest: every a3 EB
done = {}
for m in man:            # one row per EB: a moved/requeued record never overrides the host that ran it
    if m['status'].startswith('moved'):
        continue
    if m['eb'] not in done or (m['status'] == 'done' and done[m['eb']]['status'] != 'done'):
        done[m['eb']] = m
mrows = []
for eb in sorted({a['eb'] for a in A3}):
    a = [x for x in A3 if x['eb'] == eb]
    m = done.get(eb, {})
    nread = sum(1 for x in reext if x['eb'] == eb)
    st = m.get('status', 'not run')
    mrows.append(dict(eb=eb, project_code=a[0]['project_code'], array=a[0]['array'], band=a[0]['band'], date_utc=a[0]['date_utc'],
                      systems=';'.join(sorted({x['system'] for x in a})), n_a3_windows=len(a), n_read_at_star=nread,
                      status='processed' if (st == 'done' and nread) else ('dropped' if st not in ('queued', 'running', 'not run') else st),
                      reason=m.get('reason', ''), raw_GB=m.get('raw_GB', ''), kept_GB=m.get('kept_GB', ''), peak_GB=m.get('peak_GB', ''),
                      minutes=m.get('minutes', ''), host=m.get('host', ''), route=m.get('route', ''),
                      read_position=RDPOS.get(eb, {}).get('frame_read', ''), phase_convention=m.get('phase_convention', ''),
                      block_frame_fit=m.get('block_frame', ''), posfit_snr=m.get('posfit_snr', ''), software=m.get('software', '')))


def wcsv(name, rows):
    if not rows:
        print('no rows for', name); return
    with open(os.path.join(R, name), 'w', newline='') as fh:
        wr = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); wr.writeheader(); wr.writerows(rows)


wcsv('reext_windows_r46.csv', sorted(reext, key=lambda r: r['a3_row']))
wcsv('x46_windows.csv', sorted(s3, key=lambda r: r['a3_row']))
wcsv('x46_manifest.csv', mrows)
wcsv('x46_secondary_reads.csv', sec)
json.dump(dict(rows=sorted(ctrl, key=lambda r: r['a3_row']), schema='corrected_export_v399.json rows',
               note='v4.57 X46 windows read at the star (apparent; early-cycle blocks barycentric, pre-registered rule X46.1); ctrl_all = the 512 control maxima of the at-star extraction'),
          open(os.path.join(R, 'control_rows_r46.json'), 'w'))
print('reext rows', len(reext), '| S3 rows', len(s3), '| control rows', len(ctrl), '| secondary', len(sec),
      '| EBs', len(mrows), {k: sum(1 for m in mrows if m['status'] == k) for k in {m['status'] for m in mrows}})
print('primary crossings', sum(r['n_new_crossings'] for r in reext), 'attributed(full)', sum(r['n_new_attributed'] for r in reext),
      'attributed(pre)', sum(r['primary_attributed_pre'] for r in reext))
