#!/usr/bin/env python3
"""v4.55 X46 generator (run 4610, macros \\Kx..., letters only). Based on r45 x45_gen.py (S4 + sign check + R2 parts).
Record = tree i45 (READ-ONLY) = v4.45: window maxima T_star_narrow_field of the deposit, Table 3/5 candidates
x46_build.py from the hyd lane products).  Writes results/X46/: survey_numbers_round4610.tex, macros_X46.json, x46_dT_windows.csv,
x46_candidates.csv (record candidates in X46 EBs: kept/below; new features >= 5 outside the lines), x46_window_products.csv (N/LOBO),
r2_window_m6.csv (R2 new/record), x46_mirrored_status.csv (the 468 F1 windows: read at the star or not).
usage: python3 x46_gen.py  (env source <work>/SETI/r43build/env.sh)"""
import csv, json, os
import numpy as np
CH = '<work>/SETI/r45build/i45/chain'; DEP = CH + '/ALMA_Technosignatures_40pc'
R45 = '<work>/SETI/review_r45'; R46 = '<work>/SETI/review_r46'; RX = R46 + '/results/X46'; XIN = RX + '/r46inputs'
rows = lambda p: list(csv.DictReader(open(p))) if os.path.exists(p) else []
M = {}


def m(name, value, meaning, source):
    assert name.isalpha() and name.startswith('Kx'), name
    M[name] = dict(value=value, meaning=meaning, source=source)


def f2(x): return '%.2f' % x


SW = rows(DEP + '/catalogues/spectral_windows.csv'); WSR = rows(DEP + '/catalogues/window_sign_response.csv')
KEY = {(r['eb'], round(float(r['nu_lo_GHz']), 3)): i for i, r in enumerate(SW)}
RE = rows(XIN + '/reext_windows_r46.csv'); MAN = rows(XIN + '/x46_manifest.csv')
WNEW = {(r['eb'], round(float(SW[int(r['a3_row'])]['nu_lo_GHz']), 3)): r for r in rows(XIN + '/x46_windows.csv')}
RECC = rows(R45 + '/results/V/candidates_v45.csv')            # the 35 candidates of v4.45 (Table 5), T >= 5.5: the seven
QUEUE = {r['eb']: r for r in rows(R46 + '/results/X46/x46_queue_v2.csv')}
RP = json.load(open(XIN + '/read_positions.json')) if os.path.exists(XIN + '/read_positions.json') else {}


def evs(r):
    """features outside the expanded line list in a reext row: [(nu_topo_GHz, T)]"""
    out = []
    if r['new_crossings']:
        f, t, a = r['new_crossings'].split(':')
        if a == 'U':
            out.append((float(f), float(t)))
    for e in filter(None, r['weaker_unattributed'].split(';')):
        f, t = e.split(':'); out.append((float(f), float(t)))
    return out


done_ebs = {x['eb'] for x in MAN if x['status'] == 'processed'}
CR = {}   # off-star window maxima per (eb, a3_row): the 512 positions of the same reading
_cr = json.load(open(XIN + '/control_rows_r46.json'))['rows'] if os.path.exists(XIN + '/control_rows_r46.json') else []
for c in _cr:
    if c.get('ctrl_all'):
        CR[(c['eb'], int(c['a3_row']))] = np.array([x for x in c['ctrl_all'] if x is not None], float)
poff = lambda eb, row, t: float(np.mean(CR[(eb, row)] >= t)) if (eb, row) in CR else float('nan')
cmed = lambda eb, row: float(np.median(CR[(eb, row)])) if (eb, row) in CR else float('nan')
dT, newf = [], []
by_eb = {}
for r in RE:
    k = (r['eb'], round(float(r['nu_lo_GHz']), 3)); i = int(r['a3_row']); s_ = SW[i]
    tn_a = float(WNEW[k]['T_max_all']) if k in WNEW else float('nan')
    tn_u = float(r['T_max_new']) if r['T_max_new'] else float('nan')
    tc = float(s_['T_star_narrow_field'] or 'nan')
    dT.append(dict(eb=r['eb'], nu_lo_GHz=r['nu_lo_GHz'], star=r['star'], array=s_['array'], search_class=s_['search_class'],
                   prio=QUEUE.get(r['eb'], {}).get('prio', ''), frame_read=RP.get(r['eb'], {}).get('frame_read', ''),
                   response_record=WSR[i]['response_at_star'], T_record=tc, T_all_new=tn_a, dT=tn_a - tc, T_out_new=tn_u,
                   line_dominated=int(tc >= 8 or tn_a >= 8),
                   cross=('lost' if tc >= 5 > tn_a else ('gained' if tn_a >= 5 > tc else '')) if max(tc, tn_a) < 8 else '',
                   noise_ratio=r['noise_ratio'], offstar_median=cmed(r['eb'], i), field_elevated=int(cmed(r['eb'], i) >= 5)))
    by_eb.setdefault(r['eb'], []).append((r, evs(r), float(s_['chan_width_Hz']), i))
# record candidates (v4.45) in EBs read by X46
cands, used = [], set()
for c in RECC:
    if c['eb'] not in done_ebs:
        continue
    f = float(c['f_topo_GHz']); hit = None
    for (r, ev, cw, _i) in by_eb.get(c['eb'], []):
        for j, (fn, t) in enumerate(ev):
            if abs(fn - f) <= 2.5 * cw / 1e9 and (hit is None or t > hit[2]):
                hit = (r['eb'], j, t, fn, r['nu_lo_GHz'])
    if hit:
        used.add((hit[0], hit[4], hit[1]))
    cands.append(dict(star=c['star'], eb=c['eb'], nu_topo_GHz=c['f_topo_GHz'], record=1, seven=int(float(c['T']) >= 5.5),
                      T_record=c['T'], T_new='%.3f' % hit[2] if hit else '', status='kept (T >= 5)' if hit else 'below T = 5 at the star'))
for eb, L in by_eb.items():
    for (r, ev, cw, i) in L:
        for j, (fn, t) in enumerate(ev):
            if (eb, r['nu_lo_GHz'], j) in used:
                continue
            po = poff(eb, i, t)
            cands.append(dict(star=r['star'], eb=eb, nu_topo_GHz='%.6f' % fn, record=0, seven=0, T_record='', T_new='%.3f' % t,
                              status='new feature >= 5 outside the lines' + (' (off-star positions as high: field-wide excess)' if (po >= 0.05 or cmed(eb, i) >= 5) else ''),
                              frac_offstar_ge=po))
for name, rr_ in (('x46_dT_windows.csv', dT), ('x46_candidates.csv', cands)):
    if rr_:
        ks = list(dict.fromkeys(k for x in rr_ for k in x))
        with open(RX + '/' + name, 'w', newline='') as fh:
            wr = csv.DictWriter(fh, ks); wr.writeheader(); wr.writerows(rr_)
m('KxNebQueued', str(len(QUEUE)), 'EBs queued for the reading at the star', 'x46_queue_v1.csv')
m('KxNebDone', str(len(done_ebs)), 'EBs read at the star', 'x46_manifest.csv')
m('KxNwin', str(len(dT)), 'windows read at the star', 'reext_windows_r46.csv')
m('KxNwinFine', str(sum(1 for x in dT if x['search_class'] == 'A')), 'fine-channel windows read at the star', 'reext_windows_r46.csv')
m('KxNebEarly', str(sum(1 for e in done_ebs if RP.get(e, {}).get('frame_read') == 'barycentric')), 'early-cycle EBs read at the barycentric position', 'read_positions.json')
d = np.array([x['dT'] for x in dT if np.isfinite(x['dT']) and not x['line_dominated']])
if len(d) > 1:
    m('KxdTsd', f2(float(np.std(d, ddof=1))), 's.d. of the change of the window maximum T (v4.45 value -> reading at the star)', 'x46_dT_windows.csv')
    m('KxdTmed', f2(float(np.median(d))), 'median change of the window maximum T', 'x46_dT_windows.csv')
    m('KxdTmax', f2(float(np.max(np.abs(d)))), 'largest change of a window maximum T', 'x46_dT_windows.csv')
m('KxNlost', str(sum(1 for x in dT if x['cross'] == 'lost')), 'windows whose maximum fell below T = 5', 'x46_dT_windows.csv')
m('KxNgained', str(sum(1 for x in dT if x['cross'] == 'gained')), 'windows whose maximum rose to T >= 5', 'x46_dT_windows.csv')
rc = [c for c in cands if c['record']]
m('KxCandIn', str(len(rc)), 'v4.45 candidates in windows read by X46', 'x46_candidates.csv')
m('KxCandKept', str(sum(1 for c in rc if c['status'].startswith('kept'))), 'of them still at T >= 5', 'x46_candidates.csv')
m('KxCandLost', str(sum(1 for c in rc if c['status'].startswith('below'))), 'of them below T = 5', 'x46_candidates.csv')
m('KxSevenIn', str(sum(c['seven'] for c in rc)), 'of the seven T >= 5.5 peaks in windows read by X46', 'x46_candidates.csv')
m('KxSevenChanged', str(sum(1 for c in rc if c['seven'] and (not c['T_new'] or float(c['T_new']) < 5.5))), 'of the seven now below 5.5', 'x46_candidates.csv')
m('KxCandNew', str(sum(1 for c in cands if not c['record'])), 'new features >= 5 outside the lines', 'x46_candidates.csv')
m('KxCandNewClean', str(sum(1 for c in cands if not c['record'] and not c['status'].endswith('excess)'))), 'of them NOT matched by >= 5 per cent of the off-star positions', 'x46_candidates.csv')
m('KxNwinElevated', str(sum(x['field_elevated'] for x in dT)), 'windows whose median off-star maximum is >= 5 (field-wide excess, not at the star)', 'x46_dT_windows.csv')
tout = [x['T_out_new'] for x in dT if np.isfinite(x['T_out_new']) and not x['field_elevated']]
if tout:
    m('KxTmaxOut', f2(max(tout)), 'largest T outside the full line list in the windows read by X46 (field-elevated windows excluded)', 'reext_windows_r46.csv')
F1W = [r for r in rows(R45 + '/results/F/f_windows.csv') if r['reread'] == 'False']
done_k = {(r['eb'], round(float(r['nu_lo_GHz']), 3)) for r in RE}
with open(RX + '/x46_mirrored_status.csv', 'w', newline='') as fh:
    wr = csv.writer(fh); wr.writerow(['eb', 'star', 'nu_lo_GHz', 'array', 'loss', 'read_at_star'])
    for r in F1W:
        wr.writerow([r['eb'], r['star'], r['nu_lo_GHz'], r['array'], r['loss'], int((r['eb'], round(float(r['nu_lo_GHz']), 3)) in done_k)])
m('KxMirNall', str(len(F1W)), 'windows read at the reflected point in v4.45', 'f_windows.csv')
m('KxMirLeft', str(sum(1 for r in F1W if (r['eb'], round(float(r['nu_lo_GHz']), 3)) not in done_k)), 'of them not yet read at the star', 'x46_mirrored_status.csv')
# N/LOBO: products of the fine windows
if RE:
    with open(RX + '/x46_window_products.csv', 'w', newline='') as fh:
        wr = csv.writer(fh); wr.writerow(['eb', 'nu_lo_GHz', 'nu_hi_GHz', 'stem', 'search_class', 'a3_row'])
        for r in RE:
            i = int(r['a3_row']); wr.writerow([r['eb'], SW[i]['nu_lo_GHz'], SW[i]['nu_hi_GHz'], os.path.basename(r['product_stem']), SW[i]['search_class'], i])
SC = json.load(open(RX + '/signcheck_results.json')) if os.path.exists(RX + '/signcheck_results.json') else None
if SC:
    cs = {c['case']: c for c in SC['cases']}
    m('KxSignTrueMin', '%.4f' % min(c['recovered_sign+1'] for c in SC['cases']), 'point source injected off the phase centre: smallest fraction recovered at its position', 'signcheck_results.json')
    m('KxSignOffLo', '%.1f' % cs['OFF2']['sep_arcsec'], 'smaller injection offset (arcsec)', 'signcheck_results.json')
    m('KxSignOffHi', '%.1f' % cs['OFF1']['sep_arcsec'], 'larger injection offset (arcsec)', 'signcheck_results.json')
# R2: injections into the new products (seeds 46100000 + row) vs the record R2 fit of the same window
R2N = rows(RX + '/r2/window_limits.csv'); R2O = {r['key']: r for r in rows(CH + '/r40inputs/R2/window_limits.csv')}
if R2N:
    out = []
    fm = lambda v: float(v) if v not in ('', None) else float('nan')
    for r in R2N:
        o = R2O.get(r['key'], {})
        out.append(dict(key=r['key'], eb=r['eb'], nu_lo_GHz=r['nu_lo_GHz'], array=r['array'], n_inj=r['n_inj'], m6_new=r['m6'],
                        m6_new_lo=r['m6_lo'], m6_new_hi=r['m6_hi'], A_new=r['A'], m6_record=o.get('m6', ''),
                        ratio_new_over_record=fm(r['m6']) / fm(o.get('m6')) if o else float('nan')))
    with open(RX + '/r2_window_m6.csv', 'w', newline='') as fh:
        wr = csv.DictWriter(fh, list(out[0])); wr.writeheader(); wr.writerows(out)
    rr = np.array([x['ratio_new_over_record'] for x in out if np.isfinite(x['ratio_new_over_record'])])
    m('KxRtwoNwin', str(len(out)), 'fine windows read at the star with injections into the new product', 'r2_window_m6.csv')
    m('KxRtwoNinj', '{:,}'.format(sum(int(float(x['n_inj'])) for x in out)), 'carriers injected into those windows', 'r2/window_limits.csv')
    m('KxRtwoNinf', str(sum(1 for x in out if not np.isfinite(fm(x['m6_new'])))), 'of them without a finite 90 per cent power', 'r2_window_m6.csv')
    if len(rr):
        m('KxRtwoRatioMed', f2(float(np.median(rr))), 'median ratio of the 90 per cent recovery power, new / record, same window', 'r2_window_m6.csv')
        m('KxRtwoRatioLo', f2(float(np.percentile(rr, 10))), '10th percentile of that ratio', 'r2_window_m6.csv')
        m('KxRtwoRatioHi', f2(float(np.percentile(rr, 90))), '90th percentile of that ratio', 'r2_window_m6.csv')
EC = rows(RX + '/earlycycle_frames.csv')
if EC:
    q = [r for r in EC if r['qualifies'] == 'True']
    m('KxEarlyNq', str(len({r['eb'] for r in q})), 'early-cycle blocks whose continuum fit decides the frame', 'earlycycle_frames.csv')
    m('KxEarlyNbary', str(len({r['eb'] for r in q if r['frame_fit'] == 'barycentric'})), 'of them with the star at its barycentric position', 'earlycycle_frames.csv')
with open(RX + '/survey_numbers_round4610.tex', 'w') as fh:
    fh.write('% v4.55 X46 (run 4610) numbers -- generated by code/X46/x46_gen.py; do not edit\n')
    for k, v in M.items():
        fh.write('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%% %s\n' % (k, k, v['value'], v['meaning']))
json.dump(M, open(RX + '/macros_X46.json', 'w'), indent=1)
print(len(M), 'macros'); [print(' ', k, v['value']) for k, v in M.items()]
