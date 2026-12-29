#!/usr/bin/env python3
"""r58-V generator (\\Ut, run 5810; prefix ruling note 20:36Z: \\Ut not \\Uv). Reads hyd products copied into
and r57 V macros (instrument facts, read-only). Writes survey_numbers_round5810.tex + macros_V.json.
Rules: rules_r58.md C58-TWANULL, V58-1, V58-1b, V58-2.  Run: python3 v_r58.py"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
R58 = os.path.abspath(os.path.join(HERE, '..', '..'))
RES = os.path.join(R58, 'results', 'V')
REC = os.path.join(RES, 'rec')
R57V = os.path.join(R58, '..', 'review_r57', 'results', 'V', 'macros_V.json')
MAC, FAIL = {}, []


def m(name, value, meaning, source):
    assert name.startswith('Ut') and name.isalpha(), name
    assert name not in MAC, name
    MAC[name] = dict(value=str(value), meaning=meaning, source=source)


def check(ok, what):
    if not ok:
        FAIL.append(what)


def f1(x):
    return '%.1f' % x


def pct(x):
    return '%d' % round(100 * x)


C = json.load(open(os.path.join(REC, 'twa58_count.json')))
F = json.load(open(os.path.join(REC, 'twa58_facts.json')))
Z = json.load(open(R57V))
SC = 'hyd r58/v/twa/twa58_count.json (v58_twa_count.py)'
SF = 'hyd r58/v/twa/facts_*.json (v58_twa.py FACTS=1)'

# ---------------- V58-1 TWANULL
n = C['A']['n']
check(all(C[k]['n'] == 400 for k in ('A', 'B', 'C', 'C2')), 'n = 400 each')
check(C['A']['n_band'] == 173 and C['B']['n_band'] == 144, 'A/B reproduce r57/r56 strength counts 173/144')
check(abs(C['B']['noiseless_T_max'] - 4.502472606072656) < 1e-9, 'B arr[0] = noiseless (twa_G.json)')
m('UtNullN', n, 'simulations per model', SC)
lab = dict(A='R', B='G', C='C', C2='Ctwo')
desc = dict(A='rotating Keplerian disc (Czekala+21), r57 model R', B='smooth 0.46 arcsec source with Gaussian profile, record model G',
            C='smooth source with the observed zero-drift profile (feature +-2 ch interpolated, Hann-7), r58 model C',
            C2='model C with the second baseline subtraction undone (POSTHOC-V1 secondary)')
for k, L in lab.items():
    r = C[k]
    m('UtNull%sN' % L, r['n_band'], 'simulations with T >= 6.33 anywhere in the CO band, %s' % desc[k], SC)
    m('UtNull%sPct' % L, pct(r['P_band']), 'per cent of simulations with T >= 6.33 anywhere in the CO band, %s' % desc[k], SC)
    m('UtFeat%sN' % L, r['n_feat'], 'simulations with T >= 6.33 within +-2 channels of the feature channel, %s' % desc[k], SC)
    m('UtZero%sN' % L, r['nZ_any_band'], 'of the band passes, simulations with a T >= 6.33 channel whose zero-drift T0 <= 2.55, %s' % desc[k], SC)
    m('UtZero%sPct' % L, pct(r['fZ_any_band']), 'per cent of the band passes with T0 <= 2.55 at a T >= 6.33 channel, %s' % desc[k], SC)
three = [C[k]['P_band'] for k in ('A', 'B', 'C')]
m('UtNullLoPct', pct(min(three)), 'smallest of the three primary band fractions (A, B, C)', SC)
m('UtNullHiPct', pct(max(three)), 'largest of the three primary band fractions (A, B, C)', SC)
pf = max(C[k]['P_feat'] for k in ('A', 'B', 'C'))
m('UtFeatMaxPct', '%.1f' % (100 * pf), 'largest per cent (A, B, C) of simulations reaching T >= 6.33 within +-2 channels of the feature channel', SC)
zf = [C[k]['fZ_any_band'] for k in ('A', 'B', 'C')]
m('UtZeroLoPct', pct(min(zf)), 'smallest fraction (per cent) of band passes that also have the weak zero-drift response', SC)
m('UtZeroHiPct', pct(max(zf)), 'largest fraction (per cent) of band passes that also have the weak zero-drift response', SC)
verdict = all(x >= 0.2 for x in three)
check(verdict == C['verdict_attribute'], 'verdict consistent')
m('UtVerdictAttribute', 'no' if not verdict else 'yes', 'C58-TWANULL verdict (P_band >= 0.2 in A, B and C)', SC)
m('UtThrT', '6.3', 'observed T of the feature (record 6.3266)', SC)
m('UtThrTzero', '2.5', 'observed zero-drift T0 of the feature (record 2.548)', SC)

# ---------------- V58-2 facts
fG, fC, fC2, fR = (F[k]['facts'] for k in ('G', 'C', 'C2', 'RF'))
check(abs(fG['T_obs_path'] - 6.3265767) < 1e-4, 'observed path T reproduces record 6.3266')
check(fG['sig_path_mJy'] == fC['sig_path_mJy'] == fR['sig_path_mJy'], 'same sigma_path in all runs')
sp, s0, obs = fG['sig_path_mJy'], fG['sig0_mJy'], fG['obs_path_mean_mJy']
m('UtSigPath', f1(sp), 'noise of the mean flux along the feature path (mJy), 1/sqrt(sum inverse variance)', SF)
m('UtSigZero', f1(s0), 'noise of the zero-drift spectrum at the feature channel (mJy); Table 6 sigma 2.46', SF)
m('UtObsPathMean', f1(obs), 'observed mean flux along the feature path above the search baseline (mJy) = T x sigma_path', SF)
lp = {'R': fR['model_path_mean_mJy'], 'G': fG['model_path_mean_mJy'], 'C': fC['model_path_mean_mJy'], 'Ctwo': fC2['model_path_mean_mJy']}
for k, v in lp.items():
    m('UtLinePath%s' % k, f1(v), 'noiseless model line flux along the feature path after the search baseline (mJy), model %s' % k, SF)
lo, hi = min(lp.values()), max(lp.values())
m('UtLinePathLo', f1(lo), 'smallest model line flux along the feature path (mJy)', SF)
m('UtLinePathHi', f1(hi), 'largest model line flux along the feature path (mJy)', SF)
m('UtExcessLo', f1((obs - hi) / sp), 'observed path flux minus the largest model line, in units of sigma_path', SF)
m('UtExcessHi', f1((obs - lo) / sp), 'observed path flux minus the smallest model line, in units of sigma_path', SF)
lc = {'R': fR['tmean_c_mJy'], 'G': fG['tmean_c_mJy'], 'C': fC['tmean_c_mJy'], 'Ctwo': fC2['tmean_c_mJy']}
m('UtLineChanLo', f1(min(lc.values())), 'smallest model zero-drift line flux at the feature channel after the search baseline (mJy)', SF)
m('UtLineChanHi', f1(max(lc.values())), 'largest model zero-drift line flux at the feature channel after the search baseline (mJy)', SF)
m('UtLineChanSigLo', f1(min(lc.values()) / s0), 'smallest zero-drift model line at the feature channel / sigma0', SF)
m('UtLineChanSigHi', f1(max(lc.values()) / s0), 'largest zero-drift model line at the feature channel / sigma0', SF)
m('UtTemplateChan', f1(F['C']['C_template']['at897_mJy']), 'smoothed observed line at the feature channel before the search baseline (mJy)', SF)
m('UtLinePeakObs', f1(F['G']['obs_peak_mJy']), 'observed zero-drift line peak (mJy)', SF)
off = fG['tmean_peak_vrec'] - fG['vrec_c']
check(abs(fG['path_vrec'][1] - fG['tmean_peak_vrec']) < 0.01, 'path ends at the line peak channel')
m('UtPeakOffset', f1(off), 'feature channel below the line peak (km/s)', SF)
m('UtPathKms', f1(fG['path_vrec'][1] - fG['path_vrec'][0]), 'velocity span of the feature path over the observation (km/s)', SF)
m('UtFwhm', f1(F['G']['G_fit']['fwhm']), 'FWHM of the zero-drift line (Gaussian fit, km/s)', SF)
m('UtLineZeroT', f1(min(F[k]['facts']['T_model_path'] for k in ('G', 'C', 'RF'))), 'smallest noiseless model T along the feature path', SF)
m('UtLineZeroTHi', f1(max(F[k]['facts']['T_model_path'] for k in ('G', 'C', 'RF'))), 'largest noiseless model T along the feature path', SF)
check(F['C']['peak_ratio'] >= 0.70 and F['C']['intensity_scale'] == 1.0, 'C gate passed unscaled')
m('UtCGateRatio', '%.2f' % F['C']['peak_ratio'], 'model C zero-drift peak / observed peak (record check |r-1|<=0.30)', SF)
W = F['where']
m('UtWhereLinePeakN', W['B']['near_peak_905_918'], 'B band passes whose strongest channel lies at the line peak (ch 905-918) [deposit]', 'twa58_where.json (POSTHOC-V2)')
m('UtSteepRN', W['A']['abs_slope_ge_492'], 'A band passes whose strongest channel has |slope| >= 492 Hz/s [deposit]', 'twa58_where.json (POSTHOC-V2)')

# ---------------- instrument facts (r57 record values, unchanged)
for new, old, mean in (('UtTellMHz', 'ZrTwaTellMHz', 'MHz from the nearest selected telluric line'),
                       ('UtImageGapMHz', 'ZrTwaImageGapMHz', 'MHz between the image frequency and 13CO(2-1) at the disc velocity'),
                       ('UtPcBeams', 'ZrTwaPcBeams', 'star offset from the phase centre in synthesized beams'),
                       ('UtCoWin', 'ZrCoWin', 'searched fine-channel windows covering a 12CO line at a star')):
    m(new, Z[old]['value'], mean, 'r57 V macro %s (unchanged)' % old)

with open(os.path.join(RES, 'survey_numbers_round5810.tex'), 'w') as fh:
    fh.write('%% r58-V survey numbers (\\Ut, run 5810), generated by code/V/v_r58.py\n')
    for k, v in MAC.items():
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, v['value'], v['meaning']))
json.dump(MAC, open(os.path.join(RES, 'macros_V.json'), 'w'), indent=1)
print(len(MAC), 'macros;', len(FAIL), 'checks failed', FAIL)
for k, v in MAC.items():
    print(k, v['value'])
