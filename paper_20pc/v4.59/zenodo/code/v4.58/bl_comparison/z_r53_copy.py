#!/usr/bin/env python3
r"""r53-Z generator (prefix \Pz, run 5340; rules_r53 Z53-1..3). ONE command:
Breakthrough Listen comparison under the Choza et al. (2024) turboSETI correction (f = 3.3: nominal S/N 10 = 33 true sigma).
r52build/i52/chain/make_fig_context_v410.py LIT (Enriquez 2017 5.2e12 W at S/N 25; Price 2020 2.1e12 / 9.1e12 W at S/N 10).
Z53-2: like-for-like (common true S/N 5) uses published x 5/snr, which is unchanged by the correction (published x f x 5/(snr f)).
Searches 'as run' = published x f. Writes results/Z/{survey_numbers_round5340.tex, macros_Z.json, bl_points_Z.csv, bl_Z.json}.
"""
import csv, json, math, os, re, statistics as st

R53 = '<work>/SETI/review_r53'
OUT = os.path.join(R53, 'results', 'Z')
BL48 = '<work>/SETI/review_r48/results/L/bl_threshold_L.csv'
RESP52 = '<work>/SETI/review_r52/results/L/blresp_L.csv'
F = 3.3            # Choza et al. 2024: rho_tseti = 10 corresponds to 33 x true noise (mode factor 3.25 over 1280 X-band coarse channels)
SNR_COMMON = 5.0
LIT = {  # (label, distance pc, published EIRP W, nominal S/N, turboSETI?) -- values as in make_fig_context_v410.py LIT
    'Enriquez2017': [('Enriquez+17 GBT', 50.0, 5.2e12, 25.0, True)],
    'Price2020': [('Price+20 GBT', 50.0, 2.1e12, 10.0, True), ('Price+20 Parkes', 50.0, 9.1e12, 10.0, True)],
    'Margot2023': [('Margot+23 100 pc', 100.0, 1.35e13, 10.0, False), ('Margot+23 6132 pc', 6132.0, 5.08e16, 10.0, False)],
    'Mason2025': [('Mason+25', 1010.0, 6.91e17, 5.0, False)],
}
MAC, FAIL = {}, []


def m(k, v, meaning, source):
    assert re.fullmatch(r'Pz[A-Za-z]+', k), k
    assert k not in MAC, k
    MAC[k] = dict(value=str(v), meaning=meaning, source=source)


def ck(label, ok, detail=''):
    print('  [%s] %s %s' % ('ok' if ok else 'FAIL', label, detail))
    if not ok:
        FAIL.append(label)


def sci(x, nd=1):
    e = int(math.floor(math.log10(abs(x))))
    mnt = round(x / 10 ** e, nd)
    if mnt >= 10:
        mnt /= 10; e += 1
    return '%.*f\\times10^{%d}' % (nd, mnt, e)


B = {r['system']: r for r in csv.DictReader(open(BL48))}
PC = 3.0856775814913673e16
KAP = json.load(open(os.path.join(R53, 'results', 'L', 'kapcrb_L53.json')))
assert KAP['adopted'].startswith('A'), KAP['adopted']
FIGR = {r['system']: r for r in csv.DictReader(open(os.path.join(R53, 'results', 'FIG', 'blresp_r53.csv')))}
R = {r['system']: r for r in csv.DictReader(open(RESP52))}
ck('same 19 stars in r48 BL and r52 BLRESP', set(B) == set(R) and len(B) == 19, len(B))

rows = []
for s in sorted(B):
    b, r = B[s], R[s]
    bl5 = float(b['bl_thr_W'])                      # Price EIRP_min (S/N 10) x 5/10, scaled to the star
    pub = bl5 * 10.0 / SNR_COMMON                   # published-basis value at this star (nominal S/N 10)
    bl5_corr = pub * F * SNR_COMMON / (10.0 * F)    # Z53-2(b): 5 true sigma after the correction
    asrun = pub * F                                 # Z53-2(a): the search as run (33 true sigma)
    thr = float(r['ours_thr_resp_W']); ul = float(b['ours_ul_W']); chan = float(b['chan_Hz'])
    rec_thr = thr
    if s == 'kap CrB':   # C53-11 option A (L kapcrb_L53.json): r48 l48_bl.py formula on the option-A window, / r52 peak share
        a = KAP['A_row_inputs']
        et = 4 * math.pi * (float(a['d_pc']) * PC) ** 2 * SNR_COMMON * float(a['sigma_mJy']) * 1e-29 * float(a['chan_width_Hz'])
        thr = et / (min(float(a['A_response']), 1.0) * float(a['coh_adopted_C'])) / float(r['peak_frac'])
        ul = float(KAP['A_ul_W']); chan = float(a['chan_width_Hz'])
        ck('kap CrB option-A threshold = FIG blresp_r53 9.74e14', abs(thr / float(FIGR['kap CrB']['ours_thr_resp_W']) - 1) < 1e-6, '%.4g' % thr)
    rows.append(dict(system=s, dist_pc=float(b['dist_pc']), chan_Hz=chan, peak_frac=float(r['peak_frac']), rec_thr_W=rec_thr,
                     ours_thr_resp_W=thr, ours_ul_W=ul, bl_pub_W=pub, bl_s5_W=bl5, bl_s5_corr_W=bl5_corr, bl_asrun_W=asrun,
                     ratio_like=thr / bl5_corr, ratio_like_rec=float(r['ratio_resp']), ratio_like_r52=rec_thr / bl5_corr, ratio_asrun_ul=ul / asrun,
                     ratio_asrun_thr=thr / asrun, sqrt_chan=math.sqrt(chan / 2.79), factor_resp=1 / float(r['peak_frac'])))

r_like = st.median(x['ratio_like'] for x in rows)
r_rec = st.median(x['ratio_like_rec'] for x in rows)
r_52 = st.median(x['ratio_like_r52'] for x in rows)
ck('r52 rows: like-for-like reproduces r52 QlBlRatioResp 3269 and is unchanged by the correction', abs(r_52 - r_rec) < 1e-6 * r_rec and abs(r_52 - 3269.4) < 1, '%.1f' % r_52)
r_fig = st.median(float(FIGR[x['system']]['ours_thr_resp_W']) / x['bl_s5_corr_W'] for x in rows)
ck('r53 rows (kap CrB option A): median = FIG fig10_r53 2993', abs(r_like - r_fig) < 1e-6 * r_fig and abs(r_like - 2992.6) < 1, '%.1f' % r_like)
r_ul = st.median(x['ratio_asrun_ul'] for x in rows)
r_thr = st.median(x['ratio_asrun_thr'] for x in rows)
sq = st.median(x['sqrt_chan'] for x in rows)
fr = st.median(x['factor_resp'] for x in rows)
rest = r_like / (sq * fr)
rest_alt = st.median(x['ratio_like'] / (x['sqrt_chan'] * x['factor_resp']) for x in rows)
ck('decomposition: sqrt channel median 418', abs(sq - 418.3) < 0.5, '%.1f' % sq)
ck('decomposition: remaining factor (r53 rows)', 3.0 < rest < 4.0, '%.2f (per-star median %.2f)' % (rest, rest_alt))
ref_rest = (r_like / F) / (sq * fr)   # the review's arithmetic (BL threshold x f at a common S/N) -- reported, not adopted

with open(os.path.join(OUT, 'bl_points_Z.csv'), 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['figure', 'series', 'system_or_label', 'dist_pc', 'published_W', 'nominal_snr', 'common_s5_W_unchanged',
                'as_run_W_choza', 'note'])
    for k, pts in LIT.items():
        for lab, d, e, snr, ts in pts:
            w.writerow(['Fig1', k, lab, d, '%.4g' % e, snr, '%.4g' % (e * SNR_COMMON / snr),
                        '%.4g' % (e * F) if ts else '', 'open symbol x3.3 if plotted as the search as run' if ts else 'not turboSETI: no change'])
    for x in rows:
        w.writerow(['Fig10', 'Price2020', x['system'], '%.4f' % x['dist_pc'], '%.6g' % x['bl_pub_W'], 10, '%.6g' % x['bl_s5_corr_W'],
                    '%.6g' % x['bl_asrun_W'], 'Fig. 10 plots common S/N 5: unchanged'])
json.dump(dict(F=F, n=len(rows), ratio_like=r_like, ratio_asrun_ul=r_ul, ratio_asrun_thr=r_thr, sqrt_chan=sq, factor_resp=fr,
               rest=rest, rest_perstar=rest_alt, review_arith_ratio=r_like / F, review_arith_rest=ref_rest, rows=rows),
          open(os.path.join(OUT, 'bl_Z.json'), 'w'), indent=1)

m('PzChozaFactor', '3.3', 'turboSETI nominal S/N 10 corresponds to 33 times the true noise (Choza et al. 2024)', 'Choza et al. 2024 Sec. 3.1.5')
m('PzChozaTrueSnr', '33', 'true S/N of a nominal turboSETI threshold of 10', 'Choza et al. 2024 Sec. 3.1.5')
m('PzBlRatio', sci(r_like), 'median ratio of our threshold power (with response) to Breakthrough Listen at a common true S/N 5 (r53 rows, kap CrB option A); unchanged by the Choza correction', 'bl_points_Z.csv')
m('PzBlRest', '%.1f' % rest, 'remaining factor after sqrt(channel) and response (r53 rows)', 'bl_Z.json')
m('PzBlSqrtChan', '%.0f' % round(sq, -1), 'median sqrt of channel-width ratio (ours / 2.79 Hz)', 'bl_Z.json')
m('PzBlAsRun', sci(r_ul), 'median ratio of our 90 per cent limit to Breakthrough Listen published limit x 3.3 (the searches as run)', 'bl_Z.json')
m('PzEnrAsRun', sci(5.2e12 * F), 'Enriquez et al. 2017 limit at 50 pc x 3.3 (W)', 'LIT x F')
m('PzPriceGbtAsRun', sci(2.1e12 * F), 'Price et al. 2020 GBT limit at 50 pc x 3.3 (W)', 'LIT x F')
m('PzPriceParkesAsRun', sci(9.1e12 * F), 'Price et al. 2020 Parkes limit at 50 pc x 3.3 (W)', 'LIT x F')
m('PzAreciboEirp', '2\\times10^{13}', 'Arecibo planetary radar EIRP (W): "Arecibo\'s characteristic EIRP at S-band is 20 TW"', 'Sheikh et al. 2025 Sec. 2 p.4 (citing Ekers et al. 2002); record \\JlAreciboEirp')
m('PzMybDminPc', '234', 'nearest Myburgh et al. 2026 source (pc): "the sources range in distance between 234 and 90090 pc"', 'Myburgh et al. 2026 Sec. 4.1')
m('PzMybNStars', '45', 'stars observed by Myburgh et al. 2026', 'Myburgh et al. 2026 Sec. 6')
m('PzMybLoGHz', '25', 'Myburgh et al. 2026 lower frequency (GHz)', 'Myburgh et al. 2026 Sec. 1')
m('PzMybHiGHz', '50', 'Myburgh et al. 2026 upper frequency (GHz)', 'Myburgh et al. 2026 Sec. 1')
m('PzHaystack', '6\\times10^{-18}', 'Wright et al. 2018 summed haystack fraction 6.0e-18 of the searches they tabulate', 'Wright et al. 2018 Sec. 3.3')
# atmospheric screen used by the record (calib_r15.telluric_lines; JPL catalogue, Pickett et al. 1998)
import sys as _s; _s.path.insert(0, '<work>/SETI/r52build/i52/chain')
import calib_r15 as _c
_spec = json.load(open('<work>/SETI/r52build/i52/chain/r15inputs/calib/calspec_r15.json'))
_all, _sel = _c.telluric_lines(float(_spec['t_atmosphere_K']), 80.0, 960.0)
_n = {k: sum(x[1] == k for x in _sel) for k in ('O3', 'H2O', 'O2')}
ck('atmospheric list 637 = 565 O3 + 55 H2O + 17 O2', len(_sel) == 637 and _n == {'O3': 565, 'H2O': 55, 'O2': 17}, (len(_sel), _n))
m('PzAtmN', len(_sel), 'atmospheric transitions screened 80-960 GHz (JPL catalogue O3, H2O, O2)', 'calib_r15.telluric_lines')
m('PzAtmNOzone', _n['O3'], 'ozone transitions within 3 dex of the strongest ozone line', 'calib_r15.telluric_lines')
m('PzAtmNWater', _n['H2O'], 'water transitions (all)', 'calib_r15.telluric_lines')
m('PzAtmNOxygen', _n['O2'], 'oxygen transitions (all)', 'calib_r15.telluric_lines')
m('PzAtmRadMHz', '%.1f' % (2 * float(_spec['tsys_resolution_MHz'])), 'screen half-width in the observatory frame (MHz) = twice the 31.25 MHz Tsys resolution', 'n48_core TL_RAD')
m('PzCasaVer', '6.7.0.31', 'casatools/casatasks version used (hyd casavenv dist-info; = record ZqVerCasa)', 'hyd r39/T5/casavenv')
with open(os.path.join(OUT, 'survey_numbers_round5340.tex'), 'w') as fh:
    fh.write('%% r53-Z macros (\\Pz, run 5340) generated by code/Z/z_r53.py -- do not edit\n')
    for k, v in MAC.items():
        fh.write('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%% %s\n' % (k, k, v['value'], v['meaning']))
json.dump(MAC, open(os.path.join(OUT, 'macros_Z.json'), 'w'), indent=1)
print('r52-rows %.4g  ' % r_52 + 'like-for-like %.4g  as-run(ul) %.4g  as-run(thr) %.4g  sqrt %.1f  resp %.2f  rest %.2f (per-star %.2f)  review-arith %.4g rest %.2f'
      % (r_like, r_ul, r_thr, sq, fr, rest, rest_alt, r_like / F, ref_rest))
print('FAILED:', FAIL if FAIL else 0)
