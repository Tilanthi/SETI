#!/usr/bin/env python3
r"""T2 (r39) summary generator: B1 (hands), B2 (leave-one-antenna-out; time halves), B3 (short/long baselines),
B4 (phase-centre controls), C2 (rho and the baseline ratio for point and Gaussian injections), from the per-window
results of t2_window.py (results/T2/windows/t2_<EB>_spw<N>.json).

Writes, in RESULTS_DIR:
  t2_cells.csv          one row per re-processed cell (Tables 6/7 columns)
  t2_injections.csv     one row per injection trial
  t2_calibration.json   reference distributions (point / Gaussian 0.5, 1, 2 synthesised beams) per array
  t2_b4.csv, t2_b4.json phase-centre controls per window and pooled, block-resampled
  macros_T2.json        proposed macros (prefix \Qd), {name: {value, meaning, source}}
  survey_numbers_round3920.tex   the same macros as LaTeX (for the chain)
    python3 t2_summary.py RESULTS_DIR
Seeds: 3921 (B4 block resampling).
"""
import csv
import glob
import json
import math
import os
import sys

import numpy as np

R = sys.argv[1]
SFX = sys.argv[2] if len(sys.argv) > 2 else ''          # '' = the survey's extractor; '_sgnm' = sign-corrected
W = sorted(f for f in glob.glob(os.path.join(R, 'windows', 't2_A002_*_spw*%s.json' % SFX))
           if (SFX or not f.endswith('_sgnm.json')))
ARRAY = {}       # eb -> array (from the deposit's cell_rule_windows.csv, copied beside the code)
for r in csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cell_rule_windows.csv'))):
    ARRAY[r['eb']] = r['array']
NAMES = {'A002_Xfe62c1_X398': 'Lupus star', 'A002_Xf8f6a9_X10359': 'Lupus star', 'A002_Xc079b5_X82f': '61 Vir',
         'A002_Xff294f_Xaf70': 'HD 10647', 'A002_Xff45a6_X10ca8': 'HD 161868', 'A002_Xfff3d8_Xd46': 'HD 14055',
         'A002_Xfffde1_X3835': 'HD 14055', 'A002_Xf5d76d_X32f1': 'beta Pic'}
KINDS = ['point', '0.5', '1.0', '2.0']
TLO, THI = 4.5, 6.5           # injections used as the reference: recovered T in this range (the crossings' range)

wins = [json.load(open(f)) for f in W]
cells, inj = [], []
for d in wins:
    arr = ARRAY.get(d['eb'], '?')
    for c in d['cells']:
        vf = c['visfit']
        cells.append(dict(
            star=NAMES.get(d['eb'], d['eb']), eb=d['eb'], spw=d['spw'], array=arr, cell=c['label'],
            nu_GHz=c['nu_GHz'], T=c['T_cell'], T_pub=c['T_pub'],
            T_XX=c['T_pol'][0], T_YY=c['T_pol'][1] if len(c['T_pol']) > 1 else None,
            T_half1=c['T_halves'][0], T_half2=c['T_halves'][1],
            loo_ant=c['loo_min']['ant'], T_loo_min=c['loo_min']['T'], loo_drop=c['loo_min']['drop'],
            n_ant=len(d['ants']), T_short=c['T_uv']['short'], T_long=c['T_uv']['long'],
            re_sigma=vf['all']['snr_re'], im_sigma=vf['all']['snr_im'], rho=c['rho'],
            re_short_mJy=1e3 * vf['uv:short']['re'], re_long_mJy=1e3 * vf['uv:long']['re'],
            R=c['re_ratio_long_short'], uv_median_m=d['uv_median_m']))
    for r in d.get('injections', []):
        row = dict(eb=d['eb'], spw=d['spw'], array=arr, kind=r['kind'], n=r['n'], loo=r['n'] >= 1000,
                   T=r['T_all'], T_target=r['T_target'], rho=r['rho'], R=r['re_ratio_long_short'],
                   T_short=r['T_uv:short'], T_long=r['T_uv:long'], half1=r['T_halves'][0], half2=r['T_halves'][1],
                   fwhm_arcsec=r['fwhm_arcsec'], gbar=r['gbar'], exact=r.get('exact_window', True))
        if r['n'] >= 1000:
            row['T_XX'] = r.get('T_pol:0')
            row['T_YY'] = r.get('T_pol:1')
            lo = min(r['T_noant:%d' % a] for a in d['ants'])
            row['loo_drop'] = r['T_all'] - lo
        inj.append(row)

# ---------------------------------------------------------------- reference distributions per array
cal = {}
for arr in sorted(set(x['array'] for x in inj)):
    cal[arr] = {}
    for k in KINDS:
        rr = [x for x in inj if x['array'] == arr and x['kind'] == k and TLO <= x['T'] <= THI and x['rho'] is not None]
        if not rr:
            continue
        rho = np.array([x['rho'] for x in rr])
        Rr = np.array([x['R'] for x in rr if x['R'] is not None])
        cal[arr][k] = dict(n=len(rr), rho_p05=float(np.percentile(rho, 5)), rho_p50=float(np.median(rho)),
                           rho_p95=float(np.percentile(rho, 95)), frac_rho_lt_088=float(np.mean(rho < 0.88)),
                           R_p05=float(np.percentile(Rr, 5)), R_p50=float(np.median(Rr)), R_p95=float(np.percentile(Rr, 95)))
    if 'point' in cal[arr]:
        r05 = cal[arr]['point']['R_p05']
        for k in KINDS:
            if k in cal[arr]:
                rr = [x for x in inj if x['array'] == arr and x['kind'] == k and TLO <= x['T'] <= THI and x['R'] is not None]
                cal[arr][k]['frac_R_below_point_p05'] = float(np.mean([x['R'] < r05 for x in rr]))
    pl = [x for x in inj if x['array'] == arr and x['loo'] and TLO <= x['T'] <= THI]
    if pl:
        hd = np.array([abs(x['T_XX'] - x['T_YY']) for x in pl])
        dr = np.array([x['loo_drop'] / x['T'] for x in pl])
        hv = np.array([abs(x['half1'] - x['half2']) for x in pl])
        hm = np.array([min(x['half1'], x['half2']) / x['T'] for x in pl])
        cal[arr]['point_checks'] = dict(n=len(pl), hands_absdiff_p95=float(np.percentile(hd, 95)),
                                        loo_dropfrac_p95=float(np.percentile(dr, 95)),
                                        halves_absdiff_p95=float(np.percentile(hv, 95)),
                                        halves_minfrac_p05=float(np.percentile(hm, 5)),
                                        hands_absdiff=hd.tolist(), loo_dropfrac=dr.tolist(), halves_absdiff=hv.tolist())


def pct_ge(val, ref):
    ref = np.asarray(ref)
    return float(np.mean(ref >= val)) if ref.size else None


for c in cells:
    pc = cal.get(c['array'], {}).get('point_checks')
    c['hands_absdiff'] = abs(c['T_XX'] - c['T_YY']) if c['T_YY'] is not None else None
    c['loo_dropfrac'] = c['loo_drop'] / c['T']
    c['halves_absdiff'] = abs(c['T_half1'] - c['T_half2'])
    if pc:
        c['p_hands'] = pct_ge(c['hands_absdiff'], pc['hands_absdiff'])
        c['p_loo'] = pct_ge(c['loo_dropfrac'], pc['loo_dropfrac'])
        c['p_halves'] = pct_ge(c['halves_absdiff'], pc['halves_absdiff'])
    pt = cal.get(c['array'], {}).get('point')
    if pt and c['R'] is not None:
        rr = [x['R'] for x in inj if x['array'] == c['array'] and x['kind'] == 'point' and TLO <= x['T'] <= THI and x['R'] is not None]
        c['p_R_le'] = float(np.mean(np.asarray(rr) <= c['R']))      # fraction of point sources this extended or more
        c['R_verdict'] = 'below the point-source 5th percentile' if c['R'] < pt['R_p05'] else 'within the point-source range'

# ---------------------------------------------------------------- B4
b4rows = []
for d in wins:
    b = d['b4']
    b4rows.append(dict(eb=d['eb'], spw=d['spw'], array=ARRAY.get(d['eb'], '?'), star_offset_arcsec=d['star_offset_arcsec'],
                       syn_arcsec=d['syn_arcsec'], ring_r_arcsec=d['ring_radius_arcsec'],
                       n_probe=b['probe']['n_pos'], probe_45=b['probe']['n_45'], ring_n=b['ring']['n_pos'],
                       ring_45=b['ring']['n_45'], cen_n=b['cen']['n_pos'], cen_45=b['cen']['n_45'], star_45=b['star']['n_45'],
                       probe_rate=b['probe']['per_pos_45'], ring_rate=b['ring']['per_pos_45'], cen_rate=b['cen']['per_pos_45'],
                       star_rate=b['star']['per_pos_45'],
                       clus_rates=[b[k]['per_pos_45'] for k in sorted(b) if k.startswith('clus')]))
    r_ = b4rows[-1]
    cr = np.array(r_['clus_rates'])
    if cr.size >= 3:
        r_['clus_mean'] = float(cr.mean())
        r_['clus_sd'] = float(cr.std(ddof=1))
        r_['z_cen'] = float((r_['cen_rate'] - cr.mean()) / cr.std(ddof=1)) if cr.std(ddof=1) > 0 else None
        r_['z_ring'] = float((r_['ring_rate'] - cr.mean()) / cr.std(ddof=1)) if cr.std(ddof=1) > 0 else None
rng = np.random.default_rng(3921)


def pooled(rows, key, nboot=100000):
    ebs = sorted(set(r['eb'] for r in rows))
    a = np.array([[sum(r[key + '_45'] for r in rows if r['eb'] == e), sum(r[key + '_n'] for r in rows if r['eb'] == e),
                   sum(r['probe_45'] for r in rows if r['eb'] == e), sum(r['n_probe'] for r in rows if r['eb'] == e)]
                  for e in ebs], float)
    ratio = (a[:, 0].sum() / a[:, 1].sum()) / (a[:, 2].sum() / a[:, 3].sum())
    pk = rng.integers(0, len(ebs), size=(nboot, len(ebs)))
    bt = (a[:, 0][pk].sum(1) / a[:, 1][pk].sum(1)) / (a[:, 2][pk].sum(1) / a[:, 3][pk].sum(1))
    return dict(ratio=float(ratio), lo=float(np.percentile(bt, 2.5)), hi=float(np.percentile(bt, 97.5)),
                n_windows=len(rows), n_blocks=len(ebs))


for r in b4rows:
    r['star_n'] = 1
b4 = {}
for arr in sorted(set(r['array'] for r in b4rows)):
    rr = [r for r in b4rows if r['array'] == arr]
    b4[arr] = dict(ring=pooled(rr, 'ring'), cen=pooled(rr, 'cen'), star=pooled(rr, 'star'))
    zc = [r['z_cen'] for r in rr if r.get('z_cen') is not None]
    zr = [r['z_ring'] for r in rr if r.get('z_ring') is not None]
    if zc:
        b4[arr]['matched_null'] = dict(n_windows=len(zc), z_cen_combined=float(np.sum(zc) / math.sqrt(len(zc))),
                                       z_ring_combined=float(np.sum(zr) / math.sqrt(len(zr))),
                                       clus_over_probe=float(np.mean([r['clus_mean'] / r['probe_rate'] for r in rr if 'clus_mean' in r])))

# ---------------------------------------------------------------- outputs
with open(os.path.join(R, 't2_cells.csv'.replace('.', SFX + '.')), 'w', newline='') as fh:
    keys = list(cells[0].keys())
    for c in cells:
        for k in c:
            if k not in keys:
                keys.append(k)
    w = csv.DictWriter(fh, fieldnames=keys)
    w.writeheader()
    for c in cells:
        w.writerow(c)
with open(os.path.join(R, 't2_injections.csv'.replace('.', SFX + '.')), 'w', newline='') as fh:
    keys = ['eb', 'spw', 'array', 'kind', 'n', 'loo', 'T', 'T_target', 'rho', 'R', 'T_short', 'T_long', 'half1', 'half2',
            'fwhm_arcsec', 'gbar', 'exact', 'T_XX', 'T_YY', 'loo_drop']
    w = csv.DictWriter(fh, fieldnames=keys)
    w.writeheader()
    for x in inj:
        w.writerow({k: x.get(k) for k in keys})
with open(os.path.join(R, 't2_b4.csv'.replace('.', SFX + '.')), 'w', newline='') as fh:
    keys = []
    for r in b4rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    w = csv.DictWriter(fh, fieldnames=keys)
    w.writeheader()
    for r in b4rows:
        w.writerow({k: (json.dumps(v) if isinstance(v, list) else v) for k, v in r.items()})
calout = {a: {k: {kk: vv for kk, vv in v.items() if not isinstance(vv, list)} for k, v in d.items()} for a, d in cal.items()}
json.dump(dict(calibration=calout, b4=b4, T_range=[TLO, THI]), open(os.path.join(R, 't2_calibration.json'.replace('.', SFX + '.')), 'w'), indent=1)
print(json.dumps(calout, indent=1))
print(json.dumps(b4, indent=1))
for c in cells:
    print('%-10s %-24s %-7s T %.2f XX %.2f YY %.2f p %.2f | h %.2f %.2f p %.2f | loo -%.2f (ant %d) p %.2f | S %.2f L %.2f | Re/s %.2f rho %.2f R %.2f p %.2f'
          % (c['star'], c['eb'], c['cell'], c['T'], c['T_XX'], c['T_YY'], c.get('p_hands', -1), c['T_half1'], c['T_half2'],
             c.get('p_halves', -1), c['loo_drop'], c['loo_ant'], c.get('p_loo', -1), c['T_short'], c['T_long'],
             c['re_sigma'], c['rho'], c['R'] if c['R'] is not None else float('nan'), c.get('p_R_le', -1)))

# ---------------------------------------------------------------- macros (prefix \Qd; written from the sign-corrected run
# when it exists, otherwise from this run; numbers that differ between the signs carry 'Orig'/'Corr' in their names)
def fmt(x, d=2):
    return ('%.' + str(d) + 'f') % x


if SFX == '_sgnm':
    mac = {}
    c7 = cal.get('7m', {})
    mac['QdNinjPerKind'] = (str(min(c7[k]['n'] for k in KINDS if k in c7)), 'fewest injections per source kind in the 4.5-6.5 range (7 m, sign-corrected)')
    for k, nm in (('point', 'Point'), ('0.5', 'GaussHalf'), ('1.0', 'GaussOne'), ('2.0', 'GaussTwo')):
        if k in c7:
            mac['QdRho%sMed' % nm] = (fmt(c7[k]['rho_p50']), 'median rho, %s injections' % k)
            mac['QdRho%sPfive' % nm] = (fmt(c7[k]['rho_p05']), '5th percentile rho, %s injections' % k)
            mac['QdRho%sFracLow' % nm] = (fmt(100 * c7[k]['frac_rho_lt_088'], 0), 'per cent of %s injections with rho < 0.88' % k)
            mac['QdR%sMed' % nm] = (fmt(c7[k]['R_p50']), 'median long/short baseline ratio R, %s injections' % k)
            mac['QdR%sPfive' % nm] = (fmt(c7[k]['R_p05']), '5th percentile of R, %s' % k)
            mac['QdR%sPninetyfive' % nm] = (fmt(c7[k]['R_p95']), '95th percentile of R, %s' % k)
            mac['QdR%sFracBelow' % nm] = (fmt(100 * c7[k].get('frac_R_below_point_p05', float('nan')), 0),
                                          'per cent of %s injections with R below the point-source 5th percentile' % k)
    bb = b4.get('7m', {})
    for g, nm in (('cen', 'Cen'), ('ring', 'Ring')):
        if g in bb:
            mac['QdBfour%sRatio' % nm] = (fmt(bb[g]['ratio']), 'near-phase-centre (%s) / annulus control rate of 4<=T<5 peaks, 7 m' % g)
            mac['QdBfour%sLo' % nm] = (fmt(bb[g]['lo']), 'its block-resampled 2.5 per cent point')
            mac['QdBfour%sHi' % nm] = (fmt(bb[g]['hi']), 'its block-resampled 97.5 per cent point')
    if 'cen' in bb:
        mac['QdBfourNwin'] = (str(bb['cen']['n_windows']), 'windows in the phase-centre control test')
        mac['QdBfourNblk'] = (str(bb['cen']['n_blocks']), 'blocks in the phase-centre control test')
    if 'matched_null' in bb:
        mac['QdBfourZcen'] = (fmt(bb['matched_null']['z_cen_combined'], 1), 'combined z of the near-centre disc against matched annulus clusters')
        mac['QdBfourClusRatio'] = (fmt(bb['matched_null']['clus_over_probe']), 'matched annulus clusters / annulus controls (should be 1)')
    lup = [c for c in cells if c['star'] == 'Lupus star']
    if lup:
        mac['QdLupCorrCellMax'] = (fmt(max(abs(c['T']) for c in lup)), 'largest |T| at the four published Lupus cells, sign-corrected')
    winmax = [d['star_profile_max']['T'] for d in wins if NAMES.get(d['eb']) == 'Lupus star']
    if winmax:
        mac['QdLupCorrWinMaxHi'] = (fmt(max(winmax)), 'largest window maximum at the Lupus star, sign-corrected')
        mac['QdLupCorrWinMaxLo'] = (fmt(min(winmax)), 'smallest window maximum at the Lupus star, sign-corrected')
    tested = [c for c in cells if c['star'] != 'Lupus star']
    n_out = sum(1 for c in tested for p in ('p_hands', 'p_loo', 'p_halves') if c.get(p) is not None and c[p] < 0.05)
    mac['QdNcellsTested'] = (str(len(tested)), 'cells (crossings and weaker cells) at near-centre stars re-processed')
    mac['QdNchecksOut'] = (str(n_out), 'of their 3 x N hand/antenna/half checks, the number outside the point-source 95 per cent range')
    mac['QdNRextended'] = (str(sum(1 for c in tested if c.get('R') is not None and c['R'] < c7['point']['R_p05'])),
                           'of them, the number with R below the point-source 5th percentile')
    json.dump({'\\' + k: dict(value=v[0], meaning=v[1], source='t2_summary.py (r39 T2, round 3920)') for k, v in mac.items()},
              open(os.path.join(R, 'macros_T2.json'), 'w'), indent=1)
    with open(os.path.join(R, 'survey_numbers_round3920.tex'), 'w') as fh:
        fh.write('%% generated by t2_summary.py (r39 T2); do not edit\n')
        for k, v in sorted(mac.items()):
            fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, v[0], v[1]))
    for k, v in sorted(mac.items()):
        print('\\' + k, v[0], '#', v[1])
