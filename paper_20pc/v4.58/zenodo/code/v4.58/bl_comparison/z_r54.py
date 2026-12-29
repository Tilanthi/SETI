#!/usr/bin/env python3
r"""r54-Z generator (prefix \Az, run 5480; rules_r54 Z block GAIN + CONVENTION). ONE command:
GAIN: fixed dish, same aperture efficiency: G = (pi D nu / c)^2 * eta  ->  G(nu1)/G(nu2) = (nu1/nu2)^2.
  BL frequency per star = centre of the Price et al. (2020) receiver band giving that star's LOWEST threshold (the comparator in the
  ratio). Band edges from Price 2020 Table 1: GBT L 1.10-1.90, GBT S 1.80-2.80, Parkes 10-cm 2.60-3.45 GHz.
CONVENTION: Price 2020 Eq. 6 / Enriquez 2017 Eq. 4 put the whole tone power in one channel (delta nu_t = channel width B).
  Choza et al. 2024 Sec. 3.1.3 Eq. 5: BL fine channels are an unwindowed FFT -> response I_d = I sinc^2(df/Df); full power only for a
  channel-centred tone. Mean of sinc^2 over a uniform offset in [-1/2, 1/2] computed here (POSTHOC diagnostic: ratio if BL thresholds
  were averaged over offsets in the same way as ours).
Writes results/Z/{survey_numbers_round5480.tex, macros_Z.json, bl_gain_Z.csv, bl_gain_Z.json}.
"""
import csv, json, math, os, re, statistics as st
import numpy as np

R54 = '<work>/SETI/review_r54'
OUT = os.path.join(R54, 'results', 'Z')
BLZ53 = '<work>/SETI/review_r53/results/Z/bl_Z.json'
BL48 = '<work>/SETI/review_r48/results/L/bl_threshold_L.csv'
BANDS = {'GBT_L': (1.10, 1.90), 'GBT_S': (1.80, 2.80), 'Parkes_10cm': (2.60, 3.45)}   # Price et al. 2020 Table 1 (GHz)
BANDNAME = {'GBT_L': 'Green Bank L band', 'GBT_S': 'Green Bank S band', 'Parkes_10cm': 'Parkes 10-cm'}
NU_REF = 230.0     # GHz, the paper's reference ALMA frequency (Band 6)
MAC, FAIL = {}, []


def m(k, v, meaning, source):
    assert re.fullmatch(r'Az[A-Za-z]+', k), k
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
    return ('%.*f\\times10^{%d}' % (nd, mnt, e))


Z = json.load(open(BLZ53))
rows53 = Z['rows']
B48 = {r['system']: r for r in csv.DictReader(open(BL48))}
ck('19 rows', len(rows53) == 19 and len(B48) == 19, '%d/%d' % (len(rows53), len(B48)))
ck('r53 median ratio reproduces', abs(st.median(r['ratio_like'] for r in rows53) - Z['ratio_like']) < 1e-6 * Z['ratio_like'],
   '%.1f' % Z['ratio_like'])

# fine-channel response of BL data: unwindowed FFT -> sinc^2 (Choza 2024 Eq. 5); numpy sinc(x) = sin(pi x)/(pi x)
x = np.linspace(-0.5, 0.5, 200001)
sinc_mean = float(np.trapezoid(np.sinc(x) ** 2, x))
sinc_half = float(np.sinc(0.5) ** 2)

out = []
for r in rows53:
    b = B48[r['system']]
    byb = json.loads(b['bl_thr_by_band'])
    band = min(byb, key=byb.get)
    ck('comparator = lowest band ' + r['system'][:12], abs(byb[band] - r['bl_s5_W']) < 1e-6 * r['bl_s5_W'], band)
    lo, hi = BANDS[band]
    nu_bl = 0.5 * (lo + hi)
    nu_alma = float(b['nu_GHz'])
    g230 = (NU_REF / nu_bl) ** 2
    gown = (nu_alma / nu_bl) ** 2
    out.append(dict(system=r['system'], bl_band=band, nu_bl_GHz=nu_bl, nu_alma_GHz=nu_alma, gain_ratio_230=g230,
                    gain_ratio_own=gown, gain_lo_230=(NU_REF / hi) ** 2, gain_hi_230=(NU_REF / lo) ** 2,
                    ratio_like=r['ratio_like'], gain_over_ratio_own=gown / r['ratio_like'], peak_frac_ours=r['peak_frac'],
                    ratio_bl_offset_avg=r['ratio_like'] * sinc_mean))
with open(os.path.join(OUT, 'bl_gain_Z.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, list(out[0])); w.writeheader(); w.writerows(out)

nb = {k: sum(1 for o in out if o['bl_band'] == k) for k in BANDS}
g230 = [o['gain_ratio_230'] for o in out]
gown = [o['gain_ratio_own'] for o in out]
n_above = sum(1 for o in out if o['gain_over_ratio_own'] > 1)
gor = st.median(o['gain_over_ratio_own'] for o in out)
r_like = Z['ratio_like']
r_matched = st.median(o['ratio_bl_offset_avg'] for o in out)
pf = st.median(o['peak_frac_ours'] for o in out)
J = dict(n=len(out), bands=nb, gain_230_by_band={k: (NU_REF / (0.5 * (a + b))) ** 2 for k, (a, b) in BANDS.items()},
         gain_230_med=st.median(g230), gain_230_min=min(g230), gain_230_max=max(g230), gain_own_med=st.median(gown),
         gain_own_min=min(gown), gain_own_max=max(gown), n_gain_own_above_ratio=n_above, gain_over_ratio_own_med=gor,
         ratio_like=r_like, sinc2_mean=sinc_mean, sinc2_half=sinc_half, ratio_bl_offset_avg_med=r_matched, peak_frac_ours_med=pf)
json.dump(J, open(os.path.join(OUT, 'bl_gain_Z.json'), 'w'), indent=1)
print(json.dumps(J, indent=1))

ck('sinc^2 mean sane', abs(sinc_mean - 0.7737) < 2e-3, '%.4f' % sinc_mean)
ck('half-channel = (2/pi)^2', abs(sinc_half - (2 / math.pi) ** 2) < 1e-12)

S = 'bl_gain_Z.json'
m('AzBlN', len(out), 'stars shared with Breakthrough Listen (Price et al. 2020)', BLZ53)
m('AzBlSnr', 5, 'nominal S/N of the comparison (both searches)', 'r48 l48_bl / r53 z_r53')
m('AzBlRatio', sci(r_like), 'median ratio of our EIRP threshold (steady unresolved carrier, ALMA response) to the lowest BL threshold per star at nominal S/N 5 (= r53 PzBlRatio)', BLZ53)
m('AzBlRatioWord', '%s' % format(int(round(r_like, -2)), ','), 'same, in words for the conclusions ("about 3,000")', BLZ53)
m('AzBlLoGHz', '%.1f' % 1.1, 'lowest frequency of the BL receivers used (Price 2020)', 'Price 2020 Table 1')
m('AzBlHiGHz', '%.2f' % 3.45, 'highest frequency of the BL receivers used (Price 2020)', 'Price 2020 Table 1')
m('AzBlNL', nb['GBT_L'], 'shared stars whose lowest BL threshold is at Green Bank L band (1.1-1.9 GHz)', S)
m('AzBlNS', nb['GBT_S'], 'shared stars whose lowest BL threshold is at Green Bank S band (1.8-2.8 GHz)', S)
m('AzBlNP', nb['Parkes_10cm'], 'shared stars whose lowest BL threshold is at Parkes 10-cm (2.6-3.45 GHz)', S)
m('AzGainRefGHz', '%d' % NU_REF, 'reference ALMA frequency for the gain sentence (GHz)', 'paper')
m('AzGainMed', sci(st.median(g230)), 'median over the 19 stars of the gain ratio of a fixed dish, 230 GHz vs the centre of the BL band used', S)
m('AzGainMin', sci(min(g230)), 'smallest such ratio (Parkes 10-cm, centre 3.0 GHz)', S)
m('AzGainMax', sci(max(g230)), 'largest such ratio (GBT L band, centre 1.5 GHz)', S)
m('AzGainL', sci(J['gain_230_by_band']['GBT_L']), 'gain ratio 230 GHz / 1.5 GHz', S)
m('AzGainS', sci(J['gain_230_by_band']['GBT_S']), 'gain ratio 230 GHz / 2.3 GHz', S)
m('AzGainP', sci(J['gain_230_by_band']['Parkes_10cm']), 'gain ratio 230 GHz / 3.0 GHz', S)
m('AzGainOverRatio', '%.0f' % gor, 'median over stars of (gain ratio at the star\'s ALMA window frequency) / (EIRP threshold ratio)', S)
m('AzGainNAbove', n_above, 'stars where the fixed-dish gain ratio exceeds the EIRP threshold ratio', S)
m('AzBlChanHz', '2.79', 'BL fine channel width (Hz)', 'Price 2020')
m('AzBlSincMean', '%.2f' % sinc_mean, 'mean peak-channel share of a tone in BL fine channels (unwindowed FFT, sinc^2) over a uniform offset', S)
m('AzBlSincHalf', '%.2f' % sinc_half, 'peak-channel share of a tone halfway between two BL channels', S)
m('AzOurPeakMed', '%.2f' % pf, 'median peak-channel share used on our side for the 19 stars', BLZ53)
m('AzBlRatioOffset', sci(r_matched), 'POSTHOC diagnostic: median ratio if the BL thresholds were averaged over tone offsets like ours', S)

with open(os.path.join(OUT, 'survey_numbers_round5480.tex'), 'w') as fh:
    fh.write('%% r54-Z macros (\\Az, run 5480) generated by code/Z/z_r54.py -- do not edit\n')
    for k, v in MAC.items():
        fh.write('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%% %s\n' % (k, k, v['value'], v['meaning']))
json.dump(MAC, open(os.path.join(OUT, 'macros_Z.json'), 'w'), indent=1)
print('macros', len(MAC), 'FAIL', len(FAIL), FAIL)
