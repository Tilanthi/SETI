#!/usr/bin/env python3
"""T5 r39: per-window and per-system limits for the stars without a Gaia DR3 parallax, from the collected products
(t5_collect.py on hyd -> results/T5/collect_t5.json), with the SAME per-window terms as the main sample's adopted
EIRP_90 (adopted_e90.py, v4.38 chain), and the clean-threshold limit (T4: x k6/k5).

  EIRP_nominal = 4 pi d^2 x (5 rms / A_pipe) x channel width            (the pipeline's EIRP_min_W)
  EIRP_90      = EIRP_nominal x m_class x rho[class, N] / eta_beam / eta_smear x (1 + o_decor)
     m_A = sens_r11.json p90 (2.992), m_B = \\EirpNinetyMultB (4.17); rho = inject_r29.json (class, online averaging N);
     N from the measured lag-1 channel correlation of the control spectra (0.667/0.300/0.115 for N = 1/2/4,
     crespkey_v406); eta_beam = A_1.13(off)/A_pipe(off) (documented ALMA beam vs the pipeline's 1.22 lambda/D);
     eta_smear = respint_r20.eta(q90 x drift_max x dt / chan, N) (smear_r15 q90); o_decor = decor_r13.optimism of
     the median QA0 path of the blocks matched in longest baseline (the 'matched' basis; no QA0 report kept).
     The parallax term is applied by the extractor itself (SETI_PX), so eta_px = 1.
  EIRP_clean   = EIRP_90 x k6/k5 (t4_clean_r39.json: 1.1675)
A system's limit is its deepest window (as Table 3).  Crossings (star cell T >= 5) are listed with the survey's line
mask (maskcat_v412 rule, re-queried for these windows: results/T5/mask_t5.json; +-50 km/s in the star's frame)."""
import json, math, sys, os, csv, collections
CH = '/workspace/SETI/paper_20pc/v4.38/chain'
sys.path.insert(0, CH)
import decor_r13
import respint_r20 as ri
R = '/workspace/SETI/referee_r39/results/T5/'
C_KMS = 299792.458
D = json.load(open(R + 'collect_t5.json'))
SENS = json.load(open(os.path.join(CH, 'sens_r11.json')))
RHO = json.load(open(os.path.join(CH, 'inject_r29.json')))['rho']
M_A, M_B = SENS['p90'], 4.17
Q90 = json.load(open(os.path.join(CH, 'smear_r15.json')))['q90']
K65 = json.load(open('/workspace/SETI/referee_r39/results/T4/t4_clean_r39.json'))['k6_over_k5']
MASK = json.load(open(R + 'mask_t5.json'))
MATCH = decor_r13.Matcher(CH)
NAME = {'aCenA': 'alpha Cen A', 'aCenB': 'alpha Cen B', 'SiriusA': 'Sirius A', 'Vega': 'Vega', 'Fomalhaut': 'Fomalhaut',
        'betLeo': 'beta Leo', 'MCC124': 'MCC 124'}
SYSTEM = {'aCenA': 'alpha Cen', 'aCenB': 'alpha Cen', 'SiriusA': 'Sirius', 'Vega': 'Vega', 'Fomalhaut': 'Fomalhaut',
          'betLeo': 'beta Leo', 'MCC124': 'MCC 124'}


def navg_from_lag1(r1):
    if r1 is None:
        return None
    return min(((abs(r1 - 0.667), 1), (abs(r1 - 0.300), 2), (abs(r1 - 0.115), 4)))[1]


def gauss(off, fwhm):
    return math.exp(-4 * math.log(2) * (off / fwhm) ** 2)


MSM = {(w['eb'], w['stem']): w['msmeta'] for w in D['rows'] if w.get('msmeta')}
rows, crossings = [], []
for w in D['rows']:
    if w.get('T_star') is None or w.get('EIRP_min_W') is None:
        continue
    key = w['star_key']
    cw = float(w['chanwidth_Hz'])
    cls = 'A' if cw <= 2.0e6 else 'B'
    N = navg_from_lag1(w.get('ctrl_lag1')) or 1
    rk = '%s%d' % (cls, N)
    rho = RHO.get(rk)
    if rho is None:
        rho = RHO['%s1' % cls]
    f = 0.5 * (w['freq_lo_GHz'] + w['freq_hi_GHz'])
    mm = w.get('msmeta') or MSM.get((w['eb'], w['stem'])) or {}
    dish = (mm.get('dish_m') or [12.0])[0]
    off = float(w['primary_beam_offset_arcsec'] or 0.0)
    a_pipe = float(w['primary_beam_atten'])
    fwhm_doc = 1.13 * (299792458.0 / (f * 1e9)) / dish * 206264.806
    eta_beam = min(gauss(off, fwhm_doc) / a_pipe, 1.0)
    dt = mm.get('int_s_median') or (w['on_source_s'] / max(w['n_int'], 1))
    eta_smear = ri.eta(Q90 * float(w['drift_max_Hz_s']) * dt / cw, N)
    b = mm.get('bmax_ant_m')
    mt = MATCH.matched(b) if b else []
    o = decor_r13.optimism(sorted(mt)[len(mt) // 2], f) if mt else 0.0
    mult = (M_A if cls == 'A' else M_B) * rho
    e90 = float(w['EIRP_min_W']) * mult / eta_beam / eta_smear * (1.0 + o)
    row = dict(star=NAME[key], system=SYSTEM[key], star_key=key, eb=w['eb'], stem=w['stem'], f_lo_GHz=w['freq_lo_GHz'],
               f_hi_GHz=w['freq_hi_GHz'], chan_Hz=cw, search_class=cls, n_chan_avg=N, ctrl_lag1=w.get('ctrl_lag1'),
               n_int=w['n_int'], on_source_s=w['on_source_s'], int_s=dt, dist_pc=w['distance_pc'], rms_mJy=w['rms_combined_mJy'],
               pb_offset_arcsec=off, pb_atten_pipe=a_pipe, eta_beam=eta_beam, eta_smear=eta_smear, decor_o=o,
               bmax_m=b, frame_px=w.get('seti_px'), eirp_nominal_W=float(w['EIRP_min_W']), mult=mult,
               eirp90_W=e90, eirp_clean_W=e90 * K65, T_star=w['T_star'], T_ctrl_max=w['T_ctrl_max'], n_ctrl=w.get('n_ctrl'),
               n_ctrl_ge5=w.get('n_ctrl_ge5'), n_ctrl_ge6=w.get('n_ctrl_ge6'), n_cross=len(w.get('crossings') or []),
               band=w.get('alma_band_inferred'), array='7m' if dish < 10 else '12m', drift_max_Hz_s=w['drift_max_Hz_s'])
    rows.append(row)
    for c in w.get('crossings') or []:
        # star frame: nu_star = nu_topo (1 + (v_sys - v_bary)/c), the catalogue's convention (threshold_crossings.csv)
        vb = w.get('v_bary_kms') or 0.0
        vs = w.get('v_sys_kms') or 0.0
        nus = c['nu_topo_GHz'] * (1 + (vs - vb) / C_KMS)
        near = min(((abs(C_KMS * (nus - m['f']) / m['f']), k, C_KMS * (nus - m['f']) / m['f']) for k, m in MASK.items()),
                   default=(None, None, None))
        crossings.append(dict(star=NAME[key], eb=w['eb'], stem=w['stem'], nu_topo_GHz=c['nu_topo_GHz'], nu_star_GHz=nus,
                              T=c['T'], drift_Hz_s=c['drift_Hz_s'], chan=c['chan'], T_ctrl_max=w['T_ctrl_max'],
                              n_ctrl_ge_T=sum(1 for x in (w.get('ctrl_max_all') or []) if x >= c['T']),
                              nearest_mask=near[1], dv_kms=near[2],
                              attributed=bool(near[0] is not None and near[0] <= 50.0),
                              ctrl_frac_ge_T=sum(1 for x in (w.get('ctrl_max_all') or []) if x >= c['T']) / max(1, len(w.get('ctrl_max_all') or [])),
                              window_lag1=w.get('ctrl_lag1')))
        cc = crossings[-1]
        # a crossing that most of the window's 512 control positions also reach is a field-wide feature (bandpass/
        # atmosphere), not a property of the star's position: the survey's rank would put it nowhere near first
        cc['field_wide'] = cc['ctrl_frac_ge_T'] >= 0.05
        cc['reported'] = True
best = {}
for r in rows:
    s = r['star']
    if s not in best or r['eirp90_W'] < best[s]['eirp90_W']:
        best[s] = r
json.dump(dict(rows=rows, crossings=crossings, best=best, k65=K65, m_a=M_A, m_b=M_B, q90=Q90), open(R + 'limits_t5.json', 'w'), indent=1)
with open(R + 'limits_t5_windows.csv', 'w', newline='') as fh:
    wr = csv.DictWriter(fh, fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)
print('%d windows, %d crossings' % (len(rows), len(crossings)))
for s, r in sorted(best.items()):
    n = [x for x in rows if x['star'] == s]
    print('%-12s %3d win  best %s %.1f GHz %s  EIRP90 %.2e W  clean %.2e W  (median window %.2e)  Tmax %.2f' % (
        s, len(n), r['eb'], r['f_lo_GHz'], r['search_class'], r['eirp90_W'], r['eirp_clean_W'],
        sorted(x['eirp90_W'] for x in n)[len(n) // 2], max(x['T_star'] for x in n)))
for c in crossings:
    print('CROSSING %s %s T=%.2f nu=%.4f ctrlfrac=%.2f fieldwide=%s attributed=%s' % (c['star'], c['stem'], c['T'], c['nu_topo_GHz'], c['ctrl_frac_ge_T'], c['field_wide'], c['attributed']))
