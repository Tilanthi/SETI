#!/usr/bin/env python3
r"""v4.58 N generator (run 4830, prefix \Jn).  ONE command:  python3 n_r48.py
Runs n48_n1.py (matched rule, copies, tail bound, calibration factors) and n48_pc.py (star-free phase centres), computes the
phase-centre offsets, folds in the per-antenna (hyd) and doubled-drift (hyd) results when present, and writes
results/N/{survey_numbers_round4830.tex, macros_N.json, tab_counts_v48.tex, table2_full_v48.csv, offsets_seven_r48.csv,
far_windows_r48.csv, n_r48.json}."""
import collections
import csv
import glob
import json
import math
import os
import runpy
import sys

import numpy as np
from scipy.stats import poisson

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('N48_OUT', '<work>/SETI/review_r48/results/N')
os.environ['N48_OUT'] = OUT
sys.path.insert(0, HERE)
G1 = runpy.run_path(os.path.join(HERE, 'n48_n1.py'), run_name='n48_n1')
runpy.run_path(os.path.join(HERE, 'n48_pc.py'), run_name='n48_pc')
N1 = json.load(open(os.path.join(OUT, 'n1_r48.json')))
PC = json.load(open(os.path.join(OUT, 'pc_starfree_r48.json')))
NC = G1['NC']
W = G1['W']
MAC = collections.OrderedDict()
FAIL = []
ROUND = 4830


def m(k, v, meaning, source='n_r48.py'):
    k = 'Jn' + k
    assert k.isalpha() and k not in MAC, k
    MAC[k] = dict(value=v, meaning=meaning, source=source)


def ck(label, ok, detail=''):
    print('  %-90s %s  %s' % (label[:90], 'PASS' if ok else 'FAIL', detail), flush=True)
    if not ok:
        FAIL.append(label.split()[0])


def f1(x):
    return '%.1f' % x


def f2(x):
    return '%.2f' % x


def p2(p):
    """P to two decimals (one significant figure below 0.1 is too coarse here: P is ~0.1)"""
    return '%.2f' % p if p >= 0.01 else '%.3f' % p


NCV = N1['N1_nochannel_variants']
RW = {(r['list'], r['threshold']): r for r in N1['N1_rows']}
# -------------------------------------------------------------- Table 2 rows (matched rule; no-channel windows as sibling share)
for L, th in (('A', 5.0), ('B', 5.25), ('C', 5.5), ('D', 5.75)):
    r = RW[('short', th)]
    m('Thr%sObs' % L, '%d' % r['found'], 'unmatched features at T >= %.2f (largest feature in each window, away from the short list), found' % th)
    m('Thr%sExp' % L, f1(r['matched']), '... expected from noise, matched rule (each off-star position\'s own maximum, same line veto as at the star, no runner-up)')
    m('Thr%sExpLo' % L, f1(r['matched_lo']), '... 95 % range from resampling the EBs, lower')
    m('Thr%sExpHi' % L, f1(r['matched_hi']), '... upper')
    m('Thr%sP' % L, p2(r['matched_P']), '... P(>= found), Poisson averaged over the EB resampling, windows independent')
r = RW[('full', 5.0)]
m('FullAObs', '%d' % r['found'], 'T >= 5, away from the full list as well, found')
m('FullAExp', f1(r['matched']), '... expected (matched rule, full list + atmospheric screen)')
m('FullAP', p2(r['matched_P']), '... P')
r = RW[('full', 5.5)]
m('FullCObs', '%d' % r['found'], 'T >= 5.5, away from the full list as well, found')
m('FullCExp', f1(r['matched']), '... expected')
m('FullCExpLo', f1(r['matched_lo']), '... 95 % range, lower')
m('FullCExpHi', f1(r['matched_hi']), '... upper')
m('FullCP', p2(r['matched_P']), '... P')
# without HD 14055 (T >= 5, short list)
G1['NCMODE']['mode'] = 'sib'
e_ex, d_ex = G1['nbar'](5.0, 'pre', 'B', False, sel=lambda w: NC.norm(w['star']) != 'hd14055')
o_ex = sum(1 for o in G1['OBSW'].values() if o['T'] >= 5.0 and NC.norm(o['star']) != 'hd14055')
from scipy.special import gammainc  # noqa: E402
p_ex = float(gammainc(o_ex, d_ex).mean())
m('ExHdObs', '%d' % o_ex, 'T >= 5 without HD 14055 (the star with the most features), found')
m('ExHdExp', f1(e_ex), '... expected (matched rule)')
m('ExHdP', p2(p_ex), '... P')
# strong-peak variants (one sentence of the Analysis plan / deposit)
c = RW[('short', 5.5)]
m('TailExpA', f1(c['matched_allpos']), 'T >= 5.5 expected with the noise from all off-star positions (record estimate), corrected by its simulated factor')
m('TailPA', p2(c['matched_allpos_P']), '... P')
m('TailExpCond', f1(c['matched_cond']), 'T >= 5.5 expected leaving out windows where a catalogued line wins at the star')
m('TailPCond', p2(c['matched_cond_P']), '... P')
lo_ = min(NCV['v447|pre|5.50']['exp'], NCV['none|pre|5.50']['exp'], NCV['cov|pre|5.50']['exp'])
hi_ = max(NCV['v447|pre|5.50']['exp'], NCV['none|pre|5.50']['exp'], NCV['cov|pre|5.50']['exp'])
plo = min(NCV[k]['P'] for k in ('v447|pre|5.50', 'none|pre|5.50', 'cov|pre|5.50', 'sib|pre|5.50'))
phi = max(NCV[k]['P'] for k in ('v447|pre|5.50', 'none|pre|5.50', 'cov|pre|5.50', 'sib|pre|5.50', ))
phi = max(phi, c['matched_allpos_P'])
plo = min(plo, c['matched_cond_P'])
m('TailExpNcLo', f1(lo_), 'T >= 5.5 expected: lowest over the treatments of the 103 windows without per-position channels')
m('TailExpNcHi', f1(hi_), '... highest')
m('TailPLo', p2(plo), 'T >= 5.5: smallest P over the variants (no-channel treatments, conditional, all positions)')
m('TailPHi', p2(phi), '... largest P')
m('TailExpOld', '1.9', 'v4.47 value (one pooled line share for every window) -- CHANGELOG only, not for the paper')
m('NoChanWin', '%d' % (N1['inputs']['n_scaled'] + N1['inputs']['n_summary']), 'windows without saved per-position channels (86 scaled 12 m + 17 summary)')
m('ChanWin', '%d' % N1['inputs']['n_channels'], 'windows with saved per-position maxima and channels')
m('NoChanShareC', '%.0f' % (100 * N1['no_channel_share_5.50']['frac']), 'per cent of the T >= 5.5 expectation carried by the windows without channels')
cv = N1['coverage_pre']
m('MaskShareMax', '%.0f' % (100 * cv['masked_share_of_maxima_T5']), 'per cent of off-star window maxima >= 5 that fall inside the short-list mask')
m('MaskShareChan', '%.0f' % (100 * cv['mean_cov_weighted']), 'per cent of channels inside the short-list mask (same windows)')
m('LineWinC', '%d' % len(N1['cond_windows']['5.50']), 'windows where a catalogued line wins at the star at T >= 5.5')
# copies
cp = N1['copies']['pre']
m('CopFrac', p2(cp['frac']), 'share of the noise-only copies (matched rule) with >= 7 strong peaks')
m('CopK', '%d' % cp['ge_obs'], '... number of copies')
m('CopN', '{,}'.join([str(cp['n'])[:-3], str(cp['n'])[-3:]]), '... copies in all (512 position sets x 20 draws)')
m('CopSets', '%d' % cp['distinct_sets'], '... distinct position sets among them')
m('CopMean', f1(cp['mean']), 'mean strong-peak count in the copies')
m('CopOver', f2(cp['overdispersion']), 'variance of the copy counts / Poisson-binomial variance (overdispersion)')
m('CopFloor', p2(cp['floor']), 'smallest share the copies resolve (about 51 independent position sets)')
m('VirSurv', p2(cp['loudest_ge_588']), 'share of copies whose strongest UNMATCHED feature reaches 5.88 (61 Vir), matched veto')
cpf = N1['copies']['full']
m('CopFullFrac', p2(cpf['frac']), 'full list: share of copies with >= 6 strong peaks')
# tail bound (N3)
t3 = N1['N3']
m('CsTailF', '%.1f' % t3['f95'], 'largest tail enhancement at the stars NOT excluded by the comparison stars (0 found vs 1.2; 95 %)')
m('CsTailPred', '%.0f' % t3['pred'], 'strong peaks expected in the main sample at that enhancement')
m('CsTailPredP', p2(t3['p_ge7']), '... chance of >= 7 at that enhancement')
# calibration factors
for arr, A in (('7m', 'Sev'), ('12m', 'Twl')):
    for th, L in (('5.00', 'A'), ('5.50', 'C')):
        x = N1['calibration']['%s|%s' % (arr, th)]
        m('Cal%s%s' % (A, L), f2(x['point']), 'simulated false-alarm rate of the adopted estimate / true rate, %s, T >= %s' % (arr, th))
        m('Cal%s%sLo' % (A, L), f2(x['lo']), '... 95 %, lower')
        m('Cal%s%sHi' % (A, L), f2(x['hi']), '... upper')
m('CalWin', '%d' % N1['calibration']['7m|5.50']['n_windows'], 'simulated windows per array (Gaussian noise)')
# star-free phase centres (N4 A)
cp_ = PC['combined_primary']
m('PcWin', '%d' % cp_['n_windows'], 'star-free fields: windows (7 m + 12 m, phase-centre continuum <= 20 mJy)')
m('PcEbs', '%d' % cp_['n_ebs'], '... EBs')
m('PcAObs', '%d' % cp_['ge5']['pc'], 'events at the phase centre, T >= 5')
m('PcAExp', f1(cp_['ge5']['pc_exp']), '... expected from the annulus controls')
m('PcCObs', '%d' % cp_['ge5.5']['pc'], 'events at the phase centre, T >= 5.5')
m('PcCExp', f1(cp_['ge5.5']['pc_exp']), '... expected')
m('PcDiscA', f2(cp_['ge5']['cen_ratio']), 'within one beam of the phase centre: event rate / annulus rate, T >= 5')
m('PcDiscALo', f2(cp_['ge5']['cen_ratio_lo']), '... 95 % (EB resampling), lower')
m('PcDiscAHi', f2(cp_['ge5']['cen_ratio_hi']), '... upper')
m('PcDiscC', f1(cp_['ge5.5']['cen_ratio']), '... T >= 5.5')
m('PcDiscCLo', f1(cp_['ge5.5']['cen_ratio_lo']), '... lower')
m('PcDiscCHi', f1(cp_['ge5.5']['cen_ratio_hi']), '... upper')
m('ExcessRatio', f1(RW[('short', 5.5)]['found'] / RW[('short', 5.5)]['matched']), 'found / expected for the strong peaks')

# -------------------------------------------------------------- phase-centre offsets: the seven and the far windows
PB = json.load(open(os.path.join(NC.CHAIN, 'pbaudit_v408/pbgeom.json')))
AMETA = json.load(open(os.path.join(NC.CHAIN, 'archive_meta_v381.json')))['ebs']
RG = {(r['eb'], round(r['lo'], 2)): r for r in json.load(open(os.path.join(NC.CHAIN, 'ringgeom_r27.json')))['rows']}
byeb = collections.defaultdict(list)
for r in PB:
    byeb[r['_stem'].rsplit('_spw', 1)[0]].append(r)


def offset(eb, star, fGHz):
    c = byeb.get(eb, [])
    c2 = [r for r in c if NC.norm(r['star_name'])[:6] == NC.norm(star)[:6]] or c
    if not c2:
        return None
    r = min(c2, key=lambda r: abs(r['freqmed'] / 1e9 - fGHz))
    return float(np.hypot(r['l_star'], r['m_star']) * 206264.806)


def syn_of(w):
    if w.get('syn'):
        return w['syn'], 'products'
    g = RG.get((w['eb'], round(w['lo'], 2)))
    if g and g.get('syn_arcsec'):
        return float(g['syn_arcsec']), 'ringgeom'
    sib = [x for x in W if x['eb'] == w['eb'] and x.get('syn')]
    if sib:
        return float(np.median([x['syn'] for x in sib])), 'same EB'
    sib = [x for x in W if x['star'] == w['star'] and x['array'] == w['array'] and x.get('syn')]
    if sib:
        return float(np.median([x['syn'] for x in sib])), 'same star'
    a = AMETA.get(w['eb'], {}).get('s_resolution_arcsec')
    if a:
        return float(a), 'archive resolution'
    return float('nan'), 'none'


FAR = []
for w in W:
    off = offset(w['eb'], w['star'], 0.5 * (w['lo'] + w['hi']))
    s, src = syn_of(w)
    w['off_arcsec'], w['off_beams'] = off, (off / s if off is not None and s > 0 else float('nan'))
    if np.isfinite(w['off_beams']) and w['off_beams'] >= 3:
        FAR.append(dict(eb=w['eb'], star=w['star'], array=w['array'], lo=w['lo'], off_arcsec=off, syn_arcsec=s, syn_src=src,
                        off_beams=w['off_beams'], kind=w['adkind']))
nan_ = [w['k'] for w in W if not np.isfinite(w['off_beams'])]
ck('N4-a every window has a phase-centre offset in beams', not nan_, str(nan_[:5]))
with open(os.path.join(OUT, 'far_windows_r48.csv'), 'w', newline='') as fh:
    wr = csv.DictWriter(fh, fieldnames=list(FAR[0].keys()))
    wr.writeheader()
    [wr.writerow(x) for x in FAR]
m('FarWin', '%d' % len(FAR), 'main-sample windows with the star >= 3 synthesised beams from its phase centre')
m('FarEbs', '%d' % len({x['eb'] for x in FAR}), '... EBs')
far_exp = sum(G1['rate'](w, 5.5, 'pre') / G1['R'](w['array'], 5.5) for w in W if np.isfinite(w['off_beams']) and w['off_beams'] >= 3)
m('FarExpC', '%.1f' % far_exp, 'T >= 5.5 expected from noise in those windows (why the main-sample phase-centre search has little power)')
SEV = [('61 Vir', 'A002_Xc079b5_X82f', 346.3138), ('HD 61005', 'A002_X11d9ce7_X5257', 871.0674), ('HD 23484', 'A002_X10b22d7_X2445', 230.7904),
       ('HD 14055', 'A002_Xfff3d8_Xd46', 331.7699), ('HD 172555', 'A002_X107376c_X4442', 341.5671), ('HD 10647', 'A002_X1171dca_X5df0', 344.5040),
       ('HD 161868', 'A002_Xff45a6_X10ca8', 345.6338)]
MEAS = json.load(open(os.path.join(OUT, 'ant', 'offsets_seven_measured.json'))) if os.path.exists(os.path.join(OUT, 'ant', 'offsets_seven_measured.json')) else {}
OFF7 = []
for star, eb, f in SEV:
    wm = [w for w in W if w['eb'] == eb and w['lo'] - 0.01 <= f <= w['hi'] + 0.01]
    ck('N4-b strong peak %s maps to one window' % star, len(wm) == 1, str(len(wm)))
    w = wm[0]
    if eb in MEAS:     # measured in the r48 re-extraction of this window (srcspec l_star, m_star, syn_arcsec)
        o_, s_, src_ = MEAS[eb]['off_arcsec'], MEAS[eb]['syn_arcsec'], 'r48 re-extraction'
    else:
        o_, s_, src_ = w['off_arcsec'], syn_of(w)[0], 'archive geometry'
    OFF7.append(dict(star=star, eb=eb, f_topo_GHz=f, off_arcsec=o_, syn_arcsec=s_, off_beams=o_ / s_, source=src_,
                     within_one_beam=bool(o_ / s_ < 1)))
with open(os.path.join(OUT, 'offsets_seven_r48.csv'), 'w', newline='') as fh:
    wr = csv.DictWriter(fh, fieldnames=list(OFF7[0].keys()))
    wr.writeheader()
    [wr.writerow(x) for x in OFF7]
mx = max(x['off_beams'] for x in OFF7)
m('OffSevMax', '%.1f' % mx, 'largest offset of a strong peak\'s star from its phase centre, in synthesised beams')
m('OffSevN', '%d' % sum(x['within_one_beam'] for x in OFF7), 'strong peaks with the star within one beam of the phase centre')
for x in OFF7:
    print('   %-10s %s offset %.4f" = %.3f beams (%s)' % (x['star'], x['eb'], x['off_arcsec'], x['off_beams'], x['source']))

# -------------------------------------------------------------- per-antenna test (hyd) and doubled drift (hyd), when present
ANT = sorted(glob.glob(os.path.join(OUT, 'ant', '*_ant_*.json')))
AR = [json.load(open(f)) for f in ANT]
if AR:
    m('AntN', '%d' % len(AR), 'strong peaks with the per-antenna test done')
    m('AntBased', '%d' % sum(a['verdict_antenna_based'] for a in AR), '... of them antenna-based by the prestated rule')
    m('AntInjFracMin', p2(min(a['inj']['frac_chi2_ge_peak'] for a in AR)), 'smallest share of injected star tones with an antenna spread at least the peak\'s')
    m('AntPower', '%.0f' % (100 * min(a['spur']['frac_beyond_inj_q99'] for a in AR)), 'per cent of one-antenna tones of the same strength flagged (lowest over the peaks)')
    m('AntTcheckDev', f2(max(abs(a['T_check'] - a['event']['T']) for a in AR)), 'largest |T rebuilt - T published| along the track')
if AR:
    with open(os.path.join(OUT, 'ant_seven_r48.csv'), 'w', newline='') as fh:
        wr = csv.writer(fh)
        wr.writerow(['star', 'eb', 'T_published', 'T_rebuilt', 'n_antennas', 'chi2_peak', 'chi2_injected_median', 'chi2_injected_q99',
                     'share_injected_ge_peak', 'maxz_peak', 'maxz_injected_q99', 'one_antenna_tones_flagged', 'antenna_based'])
        for a in AR:
            wr.writerow([a['event']['star'], a['event']['eb'], a['event']['T'], round(a['T_check'], 3), a['dof'], round(a['chi2_peak'], 1),
                         round(a['inj']['chi2_median'], 1), round(a['inj']['chi2_q99'], 1), round(a['inj']['frac_chi2_ge_peak'], 3),
                         round(a['maxz_peak'], 2), round(a['inj']['maxz_q99'], 2), round(a['spur']['frac_beyond_inj_q99'], 2), a['verdict_antenna_based']])
N5 = sorted(glob.glob(os.path.join(OUT, 'n5', '*.json')))
N5R = [json.load(open(f)) for f in N5]
for x in N5R:
    tag = 'Hd' + ('Fourteen' if '14055' in x['star'] else 'OneSixOne' if '161868' in x['star'] else 'X')
    m('Edge%sTOld' % tag, f2(x['T_old_grid']), '%s: largest T over the original drift grid (record noise)' % x['star'])
    m('Edge%sTNew' % tag, f2(x['T_new_grid']), '%s: largest T over the doubled drift grid' % x['star'])
    m('Edge%sDrift' % tag, '%.0f' % x['drift_new'], '%s: best-fitting trial drift on the doubled grid (Hz/s)' % x['star'])
    m('Edge%sRise' % tag, 'yes' if x['keeps_rising'] else 'no', '%s: does T keep rising beyond the old edge (prestated: +0.1)' % x['star'])
    sg = 1 if x['drift_old'] > 0 else -1
    ext = sorted([p for p in x['profile_new'] if sg * p[0] > sg * x['drift_old'] + 1e-6], key=lambda p: abs(p[0]))
    m('Edge%sTNext' % tag, f2(ext[0][1]), '%s: T one drift step beyond the best drift (falls off)' % x['star'])
    m('Edge%sTExtMax' % tag, f2(max(p[1] for p in ext)), '%s: largest T at drifts beyond the best one, out to the doubled range' % x['star'])
    m('Edge%sOldEdge' % tag, '%.0f' % x['old_edge'], '%s: nominal edge of the original drift range (Hz/s)' % x['star'])

# -------------------------------------------------------------- tables
ck('N1-a observed counts unchanged (33 / 14 / 7 / 1)', [RW[('short', t)]['found'] for t in (5.0, 5.25, 5.5, 5.75)] == [33, 14, 7, 1])
ck('N1-b star side rebuilt from the same products agrees in every window', N1['star_side_check']['differ'] == 0)
TAB = r'''%% GENERATED by n_r48.py (v4.58 N, run 4830) -- the Table 2 body for the paper (W/I own the caption wording)
\begin{tabular}{@{}lrrr@{}}
\hline
Count & $N$ & $\bar N$ & $P$ \\
\hline
\multicolumn{4}{@{}l}{\emph{Unmatched features (largest feature in each window, away from the short list)}} \\
\quad $T\ge5$ & \JnThrAObs & \JnThrAExp\ (\JnThrAExpLo--\JnThrAExpHi) & \JnThrAP \\
\quad $T\ge5.25$ & \JnThrBObs & \JnThrBExp\ (\JnThrBExpLo--\JnThrBExpHi) & \JnThrBP \\
\quad $T\ge5.5$ (strong peaks) & \JnThrCObs & \JnThrCExp\ (\JnThrCExpLo--\JnThrCExpHi) & \JnThrCP \\
\quad $T\ge5.75$ & \JnThrDObs & \JnThrDExp\ (\JnThrDExpLo--\JnThrDExpHi) & \JnThrDP \\
\multicolumn{4}{@{}l}{\emph{Variants}} \\
\quad $T\ge5$, away from the full list as well & \JnFullAObs & \JnFullAExp & \JnFullAP \\
\quad $T\ge5.5$, away from the full list as well & \JnFullCObs & \JnFullCExp\ (\JnFullCExpLo--\JnFullCExpHi) & \JnFullCP \\
\multicolumn{4}{@{}l}{\emph{Controls}} \\
\quad distant comparison stars, $T\ge5$ & \GnCsObs & \GnCsExp & -- \\
\quad distant comparison stars, $T\ge5.5$ & \GnCsTailObs & \GnCsTailExp & -- \\
\quad phase centres of star-free fields, $T\ge5$ & \JnPcAObs & \JnPcAExp & -- \\
\quad phase centres of star-free fields, $T\ge5.5$ & \JnPcCObs & \JnPcCExp & -- \\
\quad noise-only copies with at least \JnThrCObs{} strong peaks & -- & -- & \JnCopFrac \\
\hline
\end{tabular}
'''
open(os.path.join(OUT, 'tab_counts_v48.tex'), 'w').write(TAB)
FULL = []
for r in N1['N1_rows']:
    FULL.append(dict(section='threshold ladder', threshold=r['threshold'], list=r['list'], found=r['found'], expected=round(r['matched'], 3),
                     lo=round(r['matched_lo'], 3), hi=round(r['matched_hi'], 3), P=round(r['matched_P'], 4), P_fixed_mean=round(r['matched_Pfix'], 4),
                     expected_all_positions=round(r['matched_allpos'], 3), P_all_positions=round(r['matched_allpos_P'], 4),
                     expected_conditional=round(r['matched_cond'], 3), P_conditional=round(r['matched_cond_P'], 4)))
for k, v in NCV.items():
    md, mk, th = k.split('|')
    FULL.append(dict(section='no-channel windows as ' + {'cov': 'channel share (prestated)', 'v447': 'v4.47 pooled share', 'none': 'no veto',
                                                          'sib': 'same-star measured share (adopted)'}[md],
                     threshold=float(th), list='short' if mk == 'pre' else 'full', expected=round(v['exp'], 3), lo=round(v['lo'], 3),
                     hi=round(v['hi'], 3), P=round(v['P'], 4), P_fixed_mean=round(v['Pfix'], 4)))
FULL.append(dict(section='without HD 14055', threshold=5.0, list='short', found=o_ex, expected=round(e_ex, 3), P=round(p_ex, 4)))
for lab in ('7m|primary', '12m|primary', '7m_ext|all'):
    for b in ('ge5', 'ge5.5'):
        x = PC[lab][b]
        FULL.append(dict(section='star-free phase centres %s' % lab, threshold=float(b[2:]), found=x['pc'], expected=round(x['pc_exp'], 3),
                         P=round(x['pc_P_ge'], 4), disc_ratio=round(x['cen_ratio'], 3)))
FULL.append(dict(section='comparison stars (r47)', threshold=5.0, found=2, expected=4.6))
FULL.append(dict(section='comparison stars (r47)', threshold=5.5, found=0, expected=1.2))
FULL.append(dict(section='noise-only copies (matched)', threshold=5.5, found=cp['ge_obs'], expected=cp['mean'], P=round(cp['frac'], 4)))
keys = []
for r in FULL:
    keys += [k for k in r if k not in keys]
with open(os.path.join(OUT, 'table2_full_v48.csv'), 'w', newline='') as fh:
    wr = csv.DictWriter(fh, fieldnames=keys)
    wr.writeheader()
    [wr.writerow(r) for r in FULL]

# -------------------------------------------------------------- outputs
with open(os.path.join(OUT, 'survey_numbers_round%d.tex' % ROUND), 'w') as fh:
    fh.write('%% GENERATED by n_r48.py (v4.58 N, round %d) -- do not hand-edit\n' % ROUND)
    for k, v in MAC.items():
        fh.write('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%% %s\n' % (k, k, v['value'], v['meaning'][:120]))
json.dump(MAC, open(os.path.join(OUT, 'macros_N.json'), 'w'), indent=1)
json.dump(dict(far=FAR, off7=OFF7, ant=AR, n5=N5R, fail=FAIL), open(os.path.join(OUT, 'n_r48.json'), 'w'), indent=1, default=float)
print('%d \\Jn macros; checks %s' % (len(MAC), 'ALL PASS' if not FAIL else 'FAIL %s' % FAIL))
sys.exit(1 if FAIL else 0)
