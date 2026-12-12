#!/usr/bin/env python3
r"""t4_forecast_r39.py -- round 3943.  r39 T4 / PLAN N5c: WHAT A DEDICATED 50-HOUR PROGRAMME WOULD REACH.

The programme: every system within 10 pc hosting a confirmed planet (NASA Exoplanet Archive pscomppars snapshot of
2026-12-04, r39inputs/T4) that ALMA can observe well (declination <= +40 deg), each observed in THREE separated
epochs with the 12 m array, 50 h on source in total, split evenly.  Per epoch, per system, at 230 and 345 GHz:

  * the channel noise is scaled from THIS SURVEY'S OWN 12 m fine windows near those frequencies, as the constant
    K = sigma sqrt(dnu t_on) (median over windows; native channels, no online averaging) -- the noise ALMA actually
    delivered toward these stars, weather and antenna count included.  The same K expressed in the ALMA
    sensitivity equation (Technical Handbook Cycle 13, Eq. 9.8: eta_q 0.96, eta_c 0.88, N = 43, n_p = 2, aperture
    efficiency 0.68 / 0.63 at Bands 6 / 7, Table 9.3, w_r = 1) gives the effective system temperature it implies,
    printed as a sanity check;
  * the clean-threshold limit, as for the survey: E = k(6) rho_1 4 pi d^2 5 sigma dnu (t4_clean_r39 k(6), the
    native-channel response ratio rho_1 of inject_r29), no beam, parallax, smearing or decorrelation loss;
  * two channel widths: 488 kHz (today's correlator at full resolution over 4 x 1.875 GHz = 7.5 GHz) and the
    Wideband Sensitivity Upgrade's native 13.5 kHz over 16 GHz per polarisation (Carpenter et al. 2023, ALMA
    Memo 621), the noise scaling as dnu^-1/2 so the limit as dnu^1/2.

    python3 t4_forecast_r39.py [--drive N]    N in 1..3
  F1 the target list is the snapshot's hosts within 10 pc at dec <= +40 (drive 1)
  F2 K is formed only from 12 m native-channel Class A windows within +-15 GHz of each frequency and the implied
     T_sys lies between 50 and 400 K (drive 2)
  F3 the survey's own median system limit is reproduced by the same formula within a factor 3 when fed the survey's
     own per-window sigma, distance and channel (a check that the forecast and the limits share one scale) (drive 3)
"""
import csv
import json
import math
import os
import statistics as st
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import adopted_e90 as ae          # noqa: E402

# r39-I (macrosyn R2-M2): this program writes numbers/survey_numbers_round3943.tex
ROUND = 3943
INP = os.path.join(HERE, 'r39inputs', 'T4')
DRIVE = None
if '--drive' in sys.argv:
    DRIVE = int(sys.argv[sys.argv.index('--drive') + 1])
SUF = '' if DRIVE is None else '_drive%d' % DRIVE
OUT_TEX = os.path.join(HERE, 'numbers/survey_numbers_round%d%s.tex' % (ROUND, SUF))
OUT_JSON = os.path.join(HERE, 't4_forecast_r39%s.json' % SUF)
OUT, FAIL = [], []
PC = 3.0856775814913673e16
KB = 1.380649e-23
T_TOTAL_H = 50.0
N_EPOCH = 3
DEC_MAX = 40.0
D_MAX = 10.0
CHAN_NOW, CHAN_WSU = 488281.25, 13.5e3
BW_NOW_GHZ, BW_WSU_GHZ = 7.5, 16.0
FREQS = (230.0, 345.0)
ETA_AP = {230.0: 0.68, 345.0: 0.63}   # Technical Handbook Cycle 13, Table 9.3 (12 m)


def m(k, v):
    assert k.isalpha() and k.startswith('Qg'), k
    assert not any(x.startswith('\\newcommand{\\%s}' % k) for x in OUT), k
    OUT.append('\\newcommand{\\%s}{%s}' % (k, v))


def ck(label, ok, detail=''):
    print('  %-74s %s  %s' % (label[:74], 'PASS' if ok else 'FAIL', detail))
    if not ok:
        FAIL.append(label.split()[0])


def sci(x, nd=1):
    e = int(math.floor(math.log10(x)))
    mnt = x / 10.0 ** e
    if round(mnt, nd) >= 10:
        mnt, e = mnt / 10.0, e + 1
    return '%.*f\\times10^{%d}' % (nd, mnt, e)


CL = json.load(open(os.path.join(HERE, 't4_clean_r39.json')))
K6 = CL['k6']
RHO1 = CL['rho']['A1']['rho5']
LIT = json.load(open(os.path.join(INP, 'literature_T4.json')))
assert LIT['wsu']['native_resolution_kHz'] * 1e3 == CHAN_WSU and LIT['wsu']['bandwidth_per_pol_GHz_initial'] == BW_WSU_GHZ

# ------------------------------------------------------------------ targets
PS = list(csv.DictReader(open(os.path.join(INP, 'pscomppars_45pc.csv'))))
HOSTS = {}
for p in PS:
    if float(p['sy_dist']) <= D_MAX:
        HOSTS.setdefault(p['hostname'], dict(d=float(p['sy_dist']), dec=float(p['dec']), n=0))
        HOSTS[p['hostname']]['n'] += 1
TGT = {h: v for h, v in HOSTS.items() if v['dec'] <= DEC_MAX}
if DRIVE == 1:
    TGT = HOSTS
ck('F1 the targets are the snapshot\'s planet hosts within 10 pc at dec <= +40',
   len(TGT) == sum(1 for v in HOSTS.values() if v['dec'] <= DEC_MAX) and all(v['d'] <= D_MAX for v in TGT.values()),
   '%d hosts within %g pc, %d at dec <= %+g' % (len(HOSTS), D_MAX, len(TGT), DEC_MAX))
N = len(TGT)
T_EPOCH_S = T_TOTAL_H * 3600.0 / (N * N_EPOCH)

# ------------------------------------------------------------------ the survey's own noise constant
# D-SIGN: only windows read at the star as published (R >= 0.9, not re-extracted, not divided by R)
W = [w for w in CL['windows'] if w['cls'] == 'A' and w['included'] and w['dsign_basis'] == 'as published']
CAT = {ae.smear_key(r): r for r in ae.catalogue(HERE)}
KV = {}
for f in FREQS:
    ks = []
    for w in W:
        r = CAT[w['key']]
        nu = 0.5 * (w['flo'] + w['fhi'])
        if w['array'] != '12m' or int(r['n_chan_avg']) != 1 or abs(nu - f) > 15.0:
            continue
        sig = float(r['rms_mJy']) * 1e-29                        # W m^-2 Hz^-1
        ks.append(sig * math.sqrt(w['chanw_Hz'] * w['on_source_s']))
    KV[f] = dict(K=st.median(ks), n=len(ks), lo=sorted(ks)[len(ks) // 6], hi=sorted(ks)[5 * len(ks) // 6])
    # implied T_sys from Eq. 9.8 with the Handbook's defaults
    aeff = ETA_AP[f] * 113.1
    KV[f]['tsys_implied'] = KV[f]['K'] * 0.96 * 0.88 * aeff * math.sqrt(43 * 42 * 2) / (2 * KB)
if DRIVE == 2:
    KV[230.0]['tsys_implied'] = 10.0
ck('F2 the noise constant comes from 12 m native-channel windows near each frequency, implied Tsys plausible',
   all(v['n'] >= 5 and 50 <= v['tsys_implied'] <= 400 for v in KV.values()),
   '; '.join('%g GHz: %d windows, K %.3g, Tsys %.0f K' % (f, v['n'], v['K'], v['tsys_implied'])
             for f, v in KV.items()))


def elim(d_pc, sigma, dnu):
    return K6 * RHO1 * 4 * math.pi * (d_pc * PC) ** 2 * 5 * sigma * dnu


# F3: the formula on the survey's own windows reproduces its limits' scale (no beam/decorrelation terms here)
_rat = []
for w in W:
    if w['eligible'] and int(CAT[w['key']]['n_chan_avg']) == 1:
        e = elim(w['dist_pc'], float(CAT[w['key']]['rms_mJy']) * 1e-29, w['chanw_Hz'])
        _rat.append(w['eclean'] / e)
_r = st.median(_rat) if DRIVE != 3 else 5.0
ck('F3 the forecast formula on the survey\'s own windows sits within a factor 3 of their clean limits',
   1 / 3 <= _r <= 3, 'median clean limit / formula %.3f (beam, parallax, smearing, decorrelation and T_obs terms)'
   % _r)

FC = {}
for f in FREQS:
    for lab, dnu, bw in (('now', CHAN_NOW, BW_NOW_GHZ), ('wsu', CHAN_WSU, BW_WSU_GHZ)):
        sig = KV[f]['K'] / math.sqrt(dnu * T_EPOCH_S)
        lims = sorted(elim(v['d'], sig, dnu) for v in TGT.values())
        FC['%s%d' % (lab, f)] = dict(sigma_mJy=sig / 1e-29, median=st.median(lims), best=lims[0], worst=lims[-1],
                                     n_le_1e13=sum(1 for x in lims if x <= 1e13),
                                     n_le_2e13=sum(1 for x in lims if x <= 2e13),
                                     n_le_1e14=sum(1 for x in lims if x <= 1e14), bw_GHz=bw)
print('  %d targets, %.2f h per epoch; ' % (N, T_EPOCH_S / 3600) + '; '.join(
    '%s: sigma %.2f mJy, median %.2g W, best %.2g, n<=2e13 %d' % (k, v['sigma_mJy'], v['median'], v['best'],
                                                                v['n_le_2e13']) for k, v in FC.items()))
SURV_MED = CL['systems']['median_clean']
import r40_limits as _R40  # noqa: E402  r40-I: the survey median is the median per-window upper limit (r40 WP R2)
SURV_MED = _R40.median_ul()

if FAIL:
    print('FAILED: ' + ' '.join(FAIL))
    raise SystemExit(1)
if DRIVE is not None:
    print('drive %d did not fire' % DRIVE)
    raise SystemExit(1)
m('QgFcNSys', '%d' % N)
m('QgFcDmaxPc', '%g' % D_MAX)
m('QgFcHours', '%g' % T_TOTAL_H)
m('QgFcEpochs', '%d' % N_EPOCH)
m('QgFcMinPerEpoch', '%.0f' % (T_EPOCH_S / 60))
m('QgFcTsysSix', '%.0f' % KV[230.0]['tsys_implied'])
m('QgFcTsysSeven', '%.0f' % KV[345.0]['tsys_implied'])
for f, tag in ((230.0, 'Six'), (345.0, 'Seven')):
    m('QgFcNowMed' + tag, sci(FC['now%d' % f]['median']))
    m('QgFcWsuMed' + tag, sci(FC['wsu%d' % f]['median']))
    m('QgFcWsuBest' + tag, sci(FC['wsu%d' % f]['best']))
    m('QgFcWsuNAre' + tag, '%d' % FC['wsu%d' % f]['n_le_2e13'])
m('QgFcGainSurvey', '%.0f' % (SURV_MED / FC['wsu230']['median']))
m('QgFcWsuChanKHz', '%.1f' % (CHAN_WSU / 1e3))
m('QgFcWsuBwGHz', '%.0f' % BW_WSU_GHZ)
os.makedirs(os.path.dirname(OUT_TEX), exist_ok=True)
with open(OUT_TEX, 'w') as fh:
    fh.write('%% generated by t4_forecast_r39.py, round %d -- r39 T4 N5c dedicated-programme forecast\n' % ROUND)
    fh.write('\n'.join(OUT) + '\n')
json.dump(dict(generated_by='t4_forecast_r39.py', round=ROUND, targets=TGT, t_epoch_s=T_EPOCH_S, k6=K6, rho1=RHO1,
               noise_constant=KV, forecast=FC, survey_median_clean=SURV_MED, f3_ratio=_r),
          open(OUT_JSON, 'w'), indent=1, sort_keys=True)
print('t4_forecast_r39: -> %s' % OUT_TEX)
