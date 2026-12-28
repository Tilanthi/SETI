#!/usr/bin/env python3
r"""r57-E generator (\Zh, run 5750): COH (Sirius transfer vs self-cal; predicted coherence tested on the self-calibrated EBs;
uncertainty facts), KBARN (Barnard K), G272 (G 272-61 B exclusion reason), VEGAROW (Vega Table 6 row).
  source <work>/SETI/r43build/env.sh; TMPDIR=$PWD/tmpE OMP_NUM_THREADS=1 python3 -B code/E/e_r57.py
Record inputs (read-only): r57build/i57/chain (= v4.56 record tree copy) r43inputs/RAWA/coh/rawa_coherence_eb.csv, r43inputs/RAWB/R2/
"""
import csv, json, math, os, re, sys, hashlib
import numpy as np

B = '<work>/SETI/review_r57'
CH = '<work>/SETI/r57build/i57/chain'
OUT = f'{B}/results/E'
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, '<work>/SETI/review_r56/code/L/r48copy')
import run_head  # noqa: E402  (record r48 limit machinery, read-only)

MAC, FAIL, J = {}, [], {}
rows = lambda p: list(csv.DictReader(open(p)))


def F(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float('nan')


def ck(label, ok, detail=''):
    print('  [%s] %s %s' % ('ok' if ok else 'FAIL', label, detail))
    if not ok:
        FAIL.append(label)


def m(k, v, meaning, source):
    assert re.fullmatch(r'Zh[A-Za-z]+', k) and k not in MAC, k
    MAC[k] = dict(value=str(v), meaning=meaning, source=source)


WORD = {2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten'}

# =============================================================== COH (a) Sirius: record transfer status
RA = rows(f'{CH}/r43inputs/RAWA/coh/rawa_coherence_eb.csv')
SELF = [r for r in RA if r['method'].startswith('self-calibration')]
ck('E57-a five self-calibrated EBs in the record', len(SELF) == 5, [r['system'] for r in SELF])
SIR = [r for r in SELF if r['system'] in ('Sirius A', 'alf CMa B')]
ck('E57-a both Sirius EBs have no transfer value and a record reason', len(SIR) == 2 and all(r['eta_pt'] == '' and 'no bracketed held-out scan' in r['notes'] for r in SIR),
   [(r['system'], r['notes'][:60]) for r in SIR])
PAIRS = [r for r in SELF if F(r['eta_pt']) > 0]
J['sirius'] = [dict(system=r['system'], eb=r['eb'], band=r['band'], freq=r['freq_GHz'], C_self=r['eta_meas'], notes=r['notes']) for r in SIR]
J['pairs'] = [dict(system=r['system'], band=r['band'], ratio=F(r['eta_meas']) / F(r['eta_pt'])) for r in PAIRS]
m('ZhSirNoTransfer', 'no held-out scan bracketed by phase-calibrator scans', 'record reason transfer could not be computed for Sirius A and B (rawa_coherence_eb notes, both folds)', 'rawa_coherence_eb.csv')
m('ZhTrN', len(PAIRS), 'observations with both transfer and self-calibration', 'rawa_coherence_eb.csv')
m('ZhTrNWord', WORD[len(PAIRS)], 'same, word', 'rawa_coherence_eb.csv')
m('ZhSelfN', len(SELF), 'self-calibrated observations in the record (incl. the two Sirius EBs)', 'rawa_coherence_eb.csv')
m('ZhSelfNWord', WORD[len(SELF)], 'same, word', 'rawa_coherence_eb.csv')
for r in PAIRS:
    tag = {'51 Eri': 'FiftyOneEri', 'alpha Cen A': 'AcenA', 'gam Lep': 'GamLep'}[r['system']]
    m('ZhTrRatio' + tag, '%.2f' % (F(r['eta_meas']) / F(r['eta_pt'])), 'self-cal / transferred coherence, %s (Band %s)' % (r['system'], r['band']), 'rawa_coherence_eb.csv')

# =============================================================== COH (b) predicted coherence (record 'e' rule) vs self-cal
g = run_head.load()
K45, MEDT45, D46, c46_est = g['K45'], g['MEDT45'], g['D46'], g['c46_est']
X45R, FOV, C4D = g['X45R'], g['FOV'], g['C4D']
CAP = MEDT45 - D46['s']
print('  rule: C_e = min(%.4f est, %.4f) (K45 %.4f, MEDT45 %.4f, s %.2f)' % (K45, CAP, K45, MEDT45, D46['s']))
CWL = rows(f'{CH}/r43inputs/RAWB/R2/coarse_window_limits.csv')
CWK = {w['key']: w for w in CWL}


def est_coarse(w):
    """record l_r48 coarse_eta 'estimated' branch: est = ul6_nodecor/ul6 after the record overlays"""
    kk = (w['eb'], round(F(w['nu_lo_GHz']), 2))
    nd = F(w['ul6_nodecor_W'])
    if kk in C4D:
        nd *= C4D[kk]
    if kk in X45R:
        nd *= X45R[kk]
    elif kk in FOV:
        nd /= FOV[kk]['R']
    return nd / F(w['ul6_W'])


# gate: every printed 'e' coherence of v4.56 (Table 7 + kappa CrB in Table 6)
T7 = rows('<work>/SETI/review_r56/results/L/tab_coarse_rows_L56.csv')
GATE = []
C55 = rows('<work>/SETI/review_r55/results/C/coarse61_coh_windows.csv')
for r in T7:
    if r['coh_class'] != 'e':
        continue
    if r['best_key_new'] in CWK:
        est = est_coarse(CWK[r['best_key_new']])
    else:                                   # HIP 10679 (coarse-only since r55): record r55-C product of the same rule (eta_rec)
        est = F([x for x in C55 if x['key'] == r['best_key_new']][0]['eta_rec'])
    ce = c46_est(est * K45)[0]
    GATE.append(dict(system=r['system'], printed=r['coherence'], est=round(est, 4), C_e=round(ce, 4), ok=('%.2f' % ce) == r['coherence']))
FW = rows(f'{CH}/r44inputs/R44/results/L/s14/further_window_limits.csv')
kap = [x for x in FW if x['star'] == 'kappa CrB' and x['status'] == 'limit' and abs(0.5 * (F(x['nu_lo']) + F(x['nu_hi'])) - 230.57) < 0.05]
kap_ce = [F(x['eta_coh']) * K45 for x in kap]           # record cover/l_r48: s14 calibrator estimate / K45 on the limit
GATE.append(dict(system='kappa CrB', printed='0.82', est=[round(F(x['eta_coh']), 4) for x in kap], C_e=[round(v, 4) for v in kap_ce],
                 ok=bool(kap_ce) and all('%.2f' % v == '0.82' for v in kap_ce)))
for x in GATE:
    print('   gate', x)
ck('E57-b GATE: the record e-rule reproduces all 7 printed predicted coherences (2 dp)', len(GATE) == 7 and all(x['ok'] for x in GATE),
   [x['system'] for x in GATE if not x['ok']])
J['gate'] = GATE

# per self-calibrated EB
WL = rows(f'{CH}/r43inputs/RAWB/R2/window_limits.csv')
STARKEY = {'51 Eri': None, 'alpha Cen A': ('T5', 'alpha Cen A'), 'gam Lep': ('coarse', 'gamma Lep'),
           'Sirius A': ('T5', 'Sirius A'), 'alf CMa B': ('coarse', 'alpha CMa B')}
TEST = []
for r in SELF:
    nus, cs = F(r['freq_GHz']), F(r['eta_meas'])
    if r['system'] == '51 Eri':
        cand = [w for w in WL if w['eb'] == r['eb'] and F(w['eta_decor']) > 0]
        w = min(cand, key=lambda w: abs(0.5 * (F(w['nu_lo_GHz']) + F(w['nu_hi_GHz'])) - nus))
        est = F(w['eta_decor']); src = 'window_limits eta_decor (%s)' % w['decor_basis']
    else:
        st, nm = STARKEY[r['system']]
        cand = [w for w in CWL if w['eb'] == r['eb'] and w['set'] == st and w['star'] == nm and F(w['ul6_W']) > 0 and math.isfinite(F(w['ul6_W']))]
        w = min(cand, key=lambda w: abs(0.5 * (F(w['nu_lo_GHz']) + F(w['nu_hi_GHz'])) - nus))
        est = est_coarse(w); src = 'coarse_window_limits ul6_nodecor/ul6 (%s set)' % st
    nuw = 0.5 * (F(w['nu_lo_GHz']) + F(w['nu_hi_GHz']))
    csw = min(cs ** ((nuw / nus) ** 2), 1.0)
    ce = c46_est(est * K45)[0]
    TEST.append(dict(system=r['system'], eb=r['eb'], band=r['band'], nu_self=nus, nu_window=round(nuw, 3), C_self=cs, C_self_at_window=round(csw, 4),
                     est=round(est, 4), est_source=src, C_pred=round(ce, 4), ratio=ce / csw, ratio_raw=est / csw))
for t in TEST:
    print('   test %-12s B%s est %.4f C_pred %.4f C_self %.4f ratio %.3f raw %.3f' % (t['system'], t['band'], t['est'], t['C_pred'], t['C_self_at_window'], t['ratio'], t['ratio_raw']))
J['test'] = TEST
rat = [t['ratio'] for t in TEST]
inside = all(0.8 <= x <= 1.25 for x in rat)
J['verdict_b'] = 'AGREE (all ratios within 0.8-1.25)' if inside else 'LESS SECURE (a ratio outside 0.8-1.25)'
m('ZhPredN', len(TEST), 'self-calibrated observations on which the predicted coherence was tested', 'E57-b')
m('ZhPredNWord', WORD[len(TEST)], 'same, word', 'E57-b')
m('ZhPredRatioLo', '%.2f' % min(rat), 'smallest predicted/self-calibrated coherence ratio', 'E57-b')
m('ZhPredRatioHi', '%.2f' % max(rat), 'largest predicted/self-calibrated coherence ratio', 'E57-b')
m('ZhPredLowPctLo', '%.0f' % (100 * (1 - max(rat))), 'predicted below self-calibrated by at least this (per cent)', 'E57-b')
m('ZhPredLowPctHi', '%.0f' % (100 * (1 - min(rat))), 'predicted below self-calibrated by at most this (per cent)', 'E57-b')
m('ZhPredAllLow', 'true' if all(x < 1 for x in rat) else 'false', 'predicted coherence below the self-calibrated value in every test', 'E57-b')
m('ZhPredVerdict', 'agree' if inside else 'less secure', 'C57-COH (b) verdict', 'E57-b')
m('ZhPredRawLo', '%.2f' % min(t['ratio_raw'] for t in TEST), 'report only: calibrator estimate without the 0.84 factor / self-cal, smallest', 'E57-b')
m('ZhPredRawHi', '%.2f' % max(t['ratio_raw'] for t in TEST), 'report only: same, largest', 'E57-b')
m('ZhPredK', '%.2f' % K45, 'factor applied to every calibrator estimate (median transferred/estimate of 28 EBs)', 'record r48 coherence_28_L')
m('ZhPredEN', len(GATE), 'limits in Tables 6-7 with predicted coherence (e)', 'v4.56 tables')
m('ZhPredENWord', WORD[len(GATE)], 'same, word', 'v4.56 tables')


# report only (no verdict): the record comparison of the calibrator estimate with the TRANSFERRED coherence (source of the 0.84 factor)
T28 = rows('<work>/SETI/review_r48/results/L/coherence_28_L.csv')
r28 = np.array([F(x['ratio']) for x in T28])
ck('record 28-EB comparison: median ratio = K45', abs(np.median(r28) - K45) < 1e-9 and len(r28) == 28)
kx = [x for x in T28 if x['eb'] == 'A002_Xe5808e_X68ec'][0]
J['t28'] = dict(n=len(r28), median=float(np.median(r28)), p16=float(np.percentile(r28, 16)), min=float(r28.min()), n_below_080=int((r28 < 0.8).sum()),
                n_below_050=int((r28 < 0.5).sum()), kap_crb_sibling=kx)
m('ZhTtwN', len(r28), 'report only: EBs with both a calibrator estimate and a transferred coherence', 'r48 coherence_28_L')
m('ZhTtwBelowEightN', int((r28 < 0.8).sum()), 'report only: of them, transferred/estimate below 0.8', 'r48 coherence_28_L')
m('ZhTtwBelowHalfN', int((r28 < 0.5).sum()), 'report only: of them, transferred/estimate below 0.5', 'r48 coherence_28_L')
m('ZhTtwAdoptBelowEightN', int((r28 / K45 < 0.8).sum()), 'report only: EBs where transferred / (0.84 x estimate) is below 0.8 (adopted prediction > 1.25 x transfer)', 'r48 coherence_28_L')
m('ZhTtwAdoptMin', '%.2f' % (r28.min() / K45), 'report only: smallest transferred / adopted prediction', 'r48 coherence_28_L')
m('ZhTtwMin', '%.2f' % r28.min(), 'report only: smallest transferred/estimate', 'r48 coherence_28_L')
m('ZhKapSibTr', '%.2f' % F(kx['transferred']), 'report only: transferred coherence of the kappa CrB sibling EB X68ec (same star, Band 6)', 'r48 coherence_28_L')
m('ZhKapSibEst', '%.2f' % F(kx['estimate']), 'report only: its calibrator estimate', 'r48 coherence_28_L')

# =============================================================== COH (c) facts for the uncertainty statement (record r55/r56 values re-exported)
P6 = open('<work>/SETI/review_r56/W/tables56/tab_persys_w56_a.tex').read() + open('<work>/SETI/review_r56/W/tables56/tab_persys_w56_b.tex').read()
fine = []
for ln in P6.split('\n'):
    c = [x.strip() for x in ln.replace('\\\\', '').split('&')]
    if len(c) == 16 and re.fullmatch(r'[0-9.]+', c[2] or 'x'):
        fine.append(dict(system=c[0], nu=float(c[2]), C=float(c[10]), cls=c[11]))
ck('60 fine-channel rows parsed from v4.56 Table 6', len(fine) == 60, len(fine))
b7 = [r for r in fine if 275 <= r['nu'] <= 373]
m('ZhBandSevenN', len(b7), 'fine-channel limits set in Band 7 (no Band 7 self-calibration test)', 'v4.56 Table 6')
m('ZhFineN', len(fine), 'fine-channel limits', 'v4.56 Table 6')
m('ZhFluxPctBSixSeven', '5', 'flux-scale standard error, Bands 6 and 7 (per cent; half the Handbook 2 sigma 10 per cent)', 'r55 E \\Bx')
m('ZhFluxPctBThree', '2.5', 'flux-scale standard error, Band 3 (per cent)', 'r55 E \\Bx')
m('ZhTrFactorLo', '1.15', 'transfer too low: limit too high by 1.15 (alpha Cen A, Band 3)', 'rawa_coherence_eb (r54 \\AeTrRatioList)')
m('ZhTrFactorMid', '1.18', 'same, gamma Lep Band 6', 'rawa_coherence_eb')
m('ZhTrFactorHi', '3.8', 'same, 51 Eri Band 6 (phase rms 96 deg)', 'rawa_coherence_eb')
for t in J['pairs']:
    pass
ck('E57-c record pair ratios are 1.15, 1.18, 3.78', sorted(round(t['ratio'], 2) for t in J['pairs']) == [1.15, 1.18, 3.78], [round(t['ratio'], 3) for t in J['pairs']])

# =============================================================== KBARN
KB = [r for r in T7 if r['system'] == "NAME Barnards star"][0]
X46 = [r for r in rows('<work>/SETI/review_r48/results/L/x46_ratio_L.csv') if r['eb'] == 'A002_Xfdf45f_X478e']
bk = KB['best_key_new'].split('|'); nu_b = float(bk[2])
xr = [r for r in X46 if abs(F(r['nu_lo_GHz']) - nu_b) < 0.01][0]
ck('E57-K Barnard K (Table 7) = 0.90', KB['K'] == '0.90', KB['K'])
ck('E57-K best-window re-read noise ratio rounds to the same K', '%.2f' % F(xr['noise_ratio']) == KB['K'] and F(xr['m6_ratio']) == 1.0, (xr['noise_ratio'], xr['m6_ratio']))
m('ZhBarnK', KB['K'], "K for Barnard's Star", 'tab_coarse_rows_L56')
m('ZhBarnNoiseRatio', '%.2f' % F(xr['noise_ratio']), "noise of the spectrum re-read at the star / tabulated sigma (Barnard's best window)", 'x46_ratio_L.csv')
m('ZhBarnNoisePct', '%.0f' % (100 * (1 - F(xr['noise_ratio']))), "per cent by which the re-read spectrum is quieter than the tabulated sigma", 'x46_ratio_L.csv')
m('ZhBarnSigReread', '%.2f' % (F(KB['sigma_mJy']) * F(xr['noise_ratio'])), "noise of the re-read spectrum (mJy) = tabulated 2.30 x ratio", 'x46 x tab_coarse')
J['barnard'] = dict(K=KB['K'], sigma_tab=KB['sigma_mJy'], reread=X46, best_key=KB['best_key_new'])

# =============================================================== G272
WS = [r for r in rows(f'{CH}/window_sign_response_r39.csv') if r['star'] in ('G 272-61B', 'G 272-61A')]
RX = [r for r in rows(f'{CH}/r42inputs/P1/reext_windows_r42.csv') if r['star'] == 'G 272-61B']
EF = [r for r in rows('<work>/SETI/review_r46/results/X46/earlycycle_frames.csv') if r['eb'] == 'A002_X877e41_X14c1']
ck('E57-G four G 272-61B windows, all one EB shared with G 272-61A', len([r for r in WS if r['star'] == 'G 272-61B']) == 4
   and {r['eb'] for r in WS} == {'A002_X877e41_X14c1'})
ef = EF[0]
off, beam = F(ef['peak_minus_apparent_arcsec']), F(ef['beam_arcsec'])
resp = math.exp(-4 * math.log(2) * (off / beam) ** 2)
J['g272'] = dict(reext_reason=sorted({r['a3_reason'] for r in RX}), reext_frame=sorted({r['frame_read'] for r in RX}), early_fit=ef,
                 gauss_response_at_seen_position=resp,
                 r40_reason='v4.57 I pass 2b / k1_r41: "B\'s re-read used A\'s position" (superseded: r42 P1 re-extracted B at its own apparent position)')
GH = json.load(open(f'{B}/code/E/g272_hdr.json'))
sepAB = math.hypot((GH['legacy_A_t1'][0] - GH['legacy_B_t1'][0]) * math.cos(math.radians(GH['legacy_A_t1'][1])), GH['legacy_A_t1'][1] - GH['legacy_B_t1'][1]) * 3600
dr40A = math.hypot((GH['r40R1_named_B_t1'][0] - GH['legacy_A_t1'][0]) * math.cos(math.radians(GH['legacy_A_t1'][1])), GH['r40R1_named_B_t1'][1] - GH['legacy_A_t1'][1]) * 3600
ck('E57-G r40 R1 product labelled B sits at A\'s position (<0.05 arcsec); r42 P1 product at B\'s', dr40A < 0.05 and
   math.hypot(GH['r42P1_B_t1'][0] - GH['legacy_B_t1'][0], GH['r42P1_B_t1'][1] - GH['legacy_B_t1'][1]) * 3600 < 0.05, (round(dr40A, 3), round(sepAB, 2)))
KA = [r for r in T7 if r['system'] == 'G 272-61A'][0]
J['g272'].update(sep_AB_arcsec=sepAB, r40_product_offset_from_A_arcsec=dr40A, A_row=KA, A_plx_loss=GH['r40R1_plx_loss_gaussian'],
                 A_ul_if_loss_applied_W=F(KA['ul_W']) / GH['r40R1_plx_loss_gaussian'])
m('ZhGtwoSepAB', '%.1f' % sepAB, 'G 272-61 A-B separation in the record target positions (arcsec)', 'legacy t1')
m('ZhGtwoALoss', '%.2f' % GH['r40R1_plx_loss_gaussian'], 'URGENT-flag: record plx_loss_gaussian of the G 272-61 A limit product (not applied)', 'hyd r40 R1 srcspec')
m('ZhGtwoAULIfLoss', '%.1f' % (F(KA['ul_W']) / GH['r40R1_plx_loss_gaussian'] / 1e14), 'URGENT-flag: G 272-61 A limit if that loss applied (1e14 W)', 'E57-G')
m('ZhGtwoNWin', 4, 'coarse windows of G 272-61 B', 'window_sign_response_r39')
m('ZhGtwoOffArcsec', '%.2f' % off, 'offset of the star as seen (barycentric frame) from the position read (apparent), arcsec', 'X46 earlycycle_frames (r42 fit, S/N 22)')
m('ZhGtwoBeamArcsec', '%.2f' % beam, 'synthesised beam (arcsec)', 'X46 earlycycle_frames')
m('ZhGtwoResp', '%.2f' % resp, 'Gaussian-beam response at the star as seen, for the position read', 'E57-G')

# =============================================================== VEGAROW
VB = [r for r in rows('<work>/SETI/review_r54/results/L/tab_bright_L54.csv') if r['star'] == 'Vega'][0]
VH = json.load(open(f'{B}/code/E/vega_hdr.json'))
PC = 3.0856775814913673e16
d = float(VB['d_pc']); sig = float(VB['sigma_mJy']); dnu = float(VB['chan_kHz']) * 1e3
etr = 4 * math.pi * (VH['distance_pc'] * PC) ** 2 * 5 * VH['rms_combined_mJy'] * 1e-29 * VH['chanwidth_Hz']
ul = float(VB['K']) * float(VB['m_w']) * etr / (float(VB['A']) * float(VB['C']))
ck('E57-V Eq.(2) K m_w E_trig/(A C) reproduces 9.9e14 W within 1 %', abs(ul / 9.9e14 - 1) < 0.01 and abs(ul / float(VB['UL_W']) - 1) < 0.01, '%.4g' % ul)
ck('E57-V E_trig from the product header = tab_bright E_trig', abs(etr / float(VB['E_trig_W']) - 1) < 0.002, '%.4g vs %s' % (etr, VB['E_trig_W']))
nu_c = 0.5 * (VH['freq_axis_lo_Hz'] + VH['freq_axis_hi_Hz']) / 1e9
VL = [r for r in rows('<work>/SETI/review_r48/results/L/coarse_limits_L.csv') if r['system'] == 'Vega'][0]
ck('E57-V record window centre = product axis centre (2 dp)', '%.2f' % F(VL['nu_GHz']) == '%.2f' % nu_c, (VL['nu_GHz'], nu_c))
ul_rec = F(VL['ul_W'])                       # printed limit (9.9e14) = record coarse_limits_L ul_W; Eq.(2) check above within 1 %
ck('E57-V record UL rounds to the printed 9.9e14', '%.1f' % (ul_rec / 1e14 + 1e-9) == '9.9', ul_rec)
row = (r'Vega$^{\circ}$ & %.1f & %.2f & %d & -- & -- & %.2f & %.2f & %.2f & %.2f & %.2f & t & %.1f & -- & -- & -- \\'
       % (d, nu_c, round(dnu / 1e3), sig, float(VB['m_w']), float(VB['K']), float(VB['A']), float(VB['C']), ul_rec / 1e14 + 1e-9))
note = (r'$^{\circ}$ Vega is outside the statistical sample (a bright star); it is not used in the coverage columns.')
open(f'{OUT}/tab_vega_row_E57.tex', 'w').write('% GENERATED by review_r57/code/E/e_r57.py (E57-V) -- Table 6 row + note for W/I\n' + row + '\n% note:\n% ' + note + '\n')
J['vega'] = dict(row=row, note=note, nu_c=nu_c, E_trig=etr, ul=ul, inputs=VB, hdr=VH)
for k, v, mn in (('ZhVegaD', '%.1f' % d, 'Vega distance (pc)'), ('ZhVegaNu', '%.2f' % nu_c, 'Vega limit window centre (GHz)'),
                 ('ZhVegaDnu', '%d' % round(dnu / 1e3), 'channel width (kHz)'), ('ZhVegaSig', '%.2f' % sig, 'sigma-bar (mJy)'),
                 ('ZhVegaMw', '%.2f' % float(VB['m_w']), 'm_w'), ('ZhVegaK', '%.2f' % float(VB['K']), 'K'), ('ZhVegaA', '%.2f' % float(VB['A']), 'A'),
                 ('ZhVegaC', '%.2f' % float(VB['C']), 'C (transferred)'), ('ZhVegaUL', '%.1f' % (ul_rec / 1e14 + 1e-9), 'UL (1e14 W)')):
    m(k, v, mn + ' [Table 6 Vega row]', 'tab_bright_L54 + hyd product header')

# =============================================================== write
tex = ['% r57-E \\Zh macros, run 5750 (review_r57/code/E/e_r57.py)']
for k, v in MAC.items():
    tex.append('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%% %s' % (k, k, v['value'], v['meaning']))
open(f'{OUT}/survey_numbers_round5750.tex', 'w').write('\n'.join(tex) + '\n')
json.dump(MAC, open(f'{OUT}/macros_E.json', 'w'), indent=1)
json.dump(J, open(f'{OUT}/e57_out.json', 'w'), indent=1, default=float)
with open(f'{OUT}/predcoh_test_E57.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, list(TEST[0])); w.writeheader(); w.writerows(TEST)
print('verdict (b):', J['verdict_b'])
print('macros %d, md5 %s, FAIL %d %s' % (len(MAC), hashlib.md5(open(f'{OUT}/survey_numbers_round5750.tex', 'rb').read()).hexdigest()[:8], len(FAIL), FAIL))
sys.exit(1 if FAIL else 0)
