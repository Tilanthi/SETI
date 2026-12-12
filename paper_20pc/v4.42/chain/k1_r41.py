#!/usr/bin/env python3
r"""k1_r41.py -- round 4110 (macro prefix \Ka).  r41 WP K1: coarse windows and the channel response.

Referee points answered (numbers only; the tables and Fig. 13 themselves are written by t4_context_r39.py /
t4_figs_r39.py, which on this branch take the coarse T >= 6 upper limits from r40_limits.coarse()['ul']):

  C1a  the largest group statistic at the star in EVERY coarse window read at the star (main sample: the Class B
       windows as published or re-extracted) and in every bright-star window, by the survey's own grouping and line
       mask (r41inputs/K1/tstar_windows.csv, made on hyd-astra by r41inputs/K1/code/k1_tstar.py from the stored
       search products and the r40-R2 window configurations).  Whole-field windows are identified by the fraction of
       the block's control positions that reach the trigger.
  C1b  the T >= 6 upper limit of the best coarse window of every coarse-only system and every bright star (best =
       smallest upper limit among the windows where the premise holds; r40inputs/R2/coarse_*.csv through
       r40_limits.coarse(), which drops the G 272-61 B windows exactly as r40-I did), its statistical 5-95 per cent
       range and the range of upper limits over the system's windows.
  C2   the coarse T >= 6 multiple and the trigger multiple on one basis: per window, the T >= 6 upper limit over the
       trigger power of the SAME window (same E_unit, same injections), with the visibility ties measured at each
       threshold (c6 and c5) and also with one tie for both (the dynamic-spectrum ratio m6/m5); the injection count by
       window type; the bright-star ratios of Table 11 unrounded.
  G3.4 (ChatGPT 3.4) the visibility tie split by online channel averaging N (r41inputs/K1/cvis_by_N.json, made on
       hyd-astra by r41inputs/K1/code/k1_cvis.py from the r40-R2 validation injections and 10 new ladder runs):
       (i) the 49-window tie with the campaign profile on both sides, per N; (ii) the own-response tie in every
       Class A window of the channel-response campaign (own response on both sides), per N; (iii) the channel
       response rho_N measured in both domains.  Where the channel response enters: r2_inj.py profile() (the own
       response = the Hann lag-window response G summed over the N online-averaged channels) used by inject_one();
       Eq. 3 divides the window table's EIRP_90 by p90_mult_adopted (which carries kappa x rho_N and the old T_obs /
       crossing factors) before multiplying by m_w and c_vis, so rho_N is applied once (asserted K6 below against the
       deposited class_A_limits.csv: E_unit = eirp_nominal / (eta_px eta_smear eta_beam eta_decor)).

Writes numbers/survey_numbers_round4110.tex.  Checks (each driven, --drive N):
  K1 no coarse window read at the star in the main sample holds an unattributed group at T >= 6 (and the count of
     groups at the trigger is what is printed); in the bright-star data every window with an unattributed group at
     T >= 6 is a whole-field window (more than half the control positions cross) -- the premise exceptions
  K2 the premise flag of every injected window agrees with the statistic at the star
  K3 every coarse-only system and bright star has a finite T >= 6 upper limit, the smallest over its premise windows
  K4 in every coarse-channel window the T >= 6 upper limit exceeds the trigger power of the same window
  K5 the injection count is 4,000 x (best windows) + 800 x (other windows) = the recorded total
  K6 E_unit carries no channel-response factor (|E_unit x eta / eirp_nominal - 1| < 1e-4, windows as published)
  K7 one visibility tie is justified: the per-N fine ties (campaign profile) lie within 3 per cent of c_vis and the
     own-response ties within 6 per cent (a failure means per-N factors are needed: stop and regenerate the limits)
"""
import csv, json, math, os, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import r40_limits as R40                       # noqa: E402

DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else 0
SUF = '' if not DRIVE else '_drive%d' % DRIVE
IN = os.path.join(HERE, 'r41inputs', 'K1')
R2 = os.path.join(HERE, 'r40inputs', 'R2')
OUT_TEX = os.path.join(HERE, 'numbers/survey_numbers_round4110%s.tex' % SUF)
MAC, FAIL = {}, []


def m(k, v, meaning=''):
    assert k.startswith('Ka') and k.isalpha() and k not in MAC, k
    MAC[k] = (str(v), meaning)


def ck(label, ok, detail=''):
    print('  %-78s %s  %s' % (label[:78], 'PASS' if ok else 'FAIL', detail))
    if not ok:
        FAIL.append(label.split()[0])


def F(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float('nan')


def sci(x, nd=1):
    e = int(math.floor(math.log10(x))); mnt = x / 10.0 ** e
    if round(mnt, nd) >= 10:
        mnt, e = mnt / 10.0, e + 1
    return '%.*f\\times10^{%d}' % (nd, mnt, e)


def thou(n):
    return '{:,}'.format(int(n)).replace(',', '\\,')


DROP = {'G 272-61B'}                           # as r40_limits.coarse(): B's re-read used A's position
TS = list(csv.DictReader(open(os.path.join(IN, 'tstar_windows.csv'))))
WL = [w for w in csv.DictReader(open(os.path.join(R2, 'coarse_window_limits.csv')))]
SM = json.load(open(os.path.join(R2, 'coarse_summary.json')))
CV = json.load(open(os.path.join(IN, 'cvis_by_N.json')))
VAL = json.load(open(os.path.join(R2, 'validation.json')))
CO = R40.coarse()

# ------------------------------------------------------------------ C1a: the statistic at the star
main = [r for r in TS if r['set'] == 'coarse' and r['star'] not in DROP]   # r41-F2 (E2 A2.6): G 272-61B's re-reads are at A's position
bright = [r for r in TS if r['set'] == 'T5']
n_grp_main = sum(int(r['n_groups']) for r in main)
tmax_main = max(F(r['T_unmasked_max']) for r in main)
tmax_row = max(main, key=lambda r: F(r['T_unmasked_max']))
bad_main = [r['key'] for r in main if F(r['T_unattr_max']) >= 6.0]
br6 = [r for r in bright if F(r['T_unattr_max']) >= 6.0]
br_notfield = [r['key'] for r in br6 if F(r['ctrl_frac_trig']) <= 0.5]
if DRIVE == 1:
    bad_main = ['x']
ck('K1 no main-sample coarse window at the star holds an unattributed group at T>=6; bright: whole-field only',
   not bad_main and not br_notfield, 'main %d windows, %d groups at the trigger, max T %.2f; bright T>=6: %s'
   % (len(main), n_grp_main, tmax_main, [(r['star'], r['eb'], round(F(r['T_unattr_max']), 2)) for r in br6]))
# K2: premise flags of the injected windows agree with the statistic at the star
tsk = {r['key']: r for r in TS}
# r42-I: the WP-A3 coarse windows read at the star are not in the frozen r41 statistic table; their statistic at the star
#   is P1's re-extraction (r42inputs_P1/reext_windows_all_r42.csv): the largest unattributed group (crossings 'f:T:U'
#   and weaker unattributed cells), else none
_RXA = {}
for _r in csv.DictReader(open(os.path.join(HERE, 'r42inputs_P1', 'reext_windows_all_r42.csv'))):
    _tu = [float(c.split(':')[1]) for c in (_r['new_crossings'] or '').split() if c.split(':')[2] == 'U'] + \
          [float(c.split(':')[1]) for c in (_r['weaker_unattributed'] or '').split()]
    _RXA[(_r['eb'], round(float(_r['nu_lo_GHz']), 3))] = max(_tu) if _tu else float('nan')
for _w in WL:
    if _w['key'] not in tsk:
        _k = (_w['eb'], round(float(_w['key'].split('|')[-1]), 3))
        if _k in _RXA:
            tsk[_w['key']] = dict(T_unattr_max=str(_RXA[_k]))
mism = [w['key'] for w in WL if w['key'] in tsk and
        ((w['premise'] == 'True') != (not F(tsk[w['key']]['T_unattr_max']) >= 6.0))]
miss = [w['key'] for w in WL if w['key'] not in tsk]
if DRIVE == 2:
    mism = ['x']
ck('K2 premise flag of every injected window agrees with the statistic at the star', not mism and not miss,
   '%d windows; mismatched %s; not in the statistic table %s' % (len(WL), mism[:3], miss[:3]))

# ------------------------------------------------------------------ C1b: the limits
NAMED = [  # (key in r40_limits.coarse(), macro stem)
    ('Proxima Cen', 'Prox'), ('NAME Barnards star', 'Barn'), ('Wolf 359', 'Wolf'), ('Wolf 28', 'WolfTwoEight'),
    ('BD05 1668', 'Luyten'), ('HD 33793', 'HDThreeThree'), ('GJ 674', 'GJSixSevenFour'), ('GJ 581', 'GJFiveEightOne'),
    ('G 272-61A', 'GTwoSevenTwo'), ('CD-23 14742', 'CDTwoThree'), ('gam Lep', 'GamLep'), ('TRAPPIST-1', 'Trap'),
    ('CD-38 10980', 'CDThreeEight'), ('HR 2562', 'HRTwoFive'), ('WD0346-011', 'WDZeroThree'),
    ('WD2039-202', 'WDTwoZero'), ('alf CMa B', 'SiriusB'), ('eta Cru', 'EtaCru'),
    ('alpha Cen A', 'ACenA'), ('alpha Cen B', 'ACenB'), ('Sirius A', 'Sirius'), ('Vega', 'Vega'), ('Fomalhaut', 'Fom')]


def wins_of(k):
    c = CO[k]
    if c['set'] == 'T5':
        return [w for w in WL if w['set'] == 'T5' and w['star'] == k]
    return [w for w in WL if w['set'] == 'coarse' and w['system'] == k and w['star'] not in DROP]


bad3 = [k for k, _ in NAMED if k not in CO]
# r42-I: coarse-only systems added by WP-A3 have limits but no macro of their own (the text names only the NAMED ones)
NEW_CO = [k for k in CO if k not in dict(NAMED)]
for k, stem in NAMED:
    if k not in CO:
        continue
    ws = wins_of(k)
    ok = [F(w['ul6_W']) for w in ws if w['premise'] == 'True' and math.isfinite(F(w['ul6_W']))]
    ul = CO[k]['ul']
    if not ok or not math.isfinite(ul) or abs(min(ok) / ul - 1) > 1e-9:
        bad3.append(k)
        continue
    m('Ka%sUL' % stem, sci(ul), '%s: T>=6 upper limit of the best window (W)' % k)
    m('Ka%sULLo' % stem, sci(CO[k]['ul_lo']), '%s: its 5 per cent point (injection statistics)' % k)
    m('Ka%sULHi' % stem, sci(CO[k]['ul_hi']), '%s: its 95 per cent point' % k)
    m('Ka%sTrig' % stem, sci(CO[k]['trig_same']), '%s: trigger power (90 per cent recovery at T>=5) of the same window (W)' % k)
    m('Ka%sNWin' % stem, len(ws), '%s: windows injected' % k)
    if len(ok) > 1:
        m('Ka%sULMax' % stem, sci(max(ok)), '%s: largest upper limit over its windows (W)' % k)
if DRIVE == 3:
    bad3 = ['x']
ck('K3 every coarse-only system and bright star has a finite T>=6 limit = smallest over premise windows',
   not bad3, '%d stars/systems; bad %s' % (len(CO), bad3))
coarse_sys = [k for k in CO if CO[k]['set'] == 'coarse']
m('KaCoNSys', len(coarse_sys), 'coarse-only systems of the main sample with a coarse T>=6 limit')
m('KaCoNSysNoLim', sum(1 for k in coarse_sys if not math.isfinite(CO[k]['ul'])), 'coarse-only systems with no limit')
# TRAPPIST-1: its windows are the only coarse windows with two channels averaged online; their T>=6 tie (c6, from the
#   campaign's 2 such windows) is larger than their trigger tie (c5).  The limit with the trigger tie instead, for
#   the record (sensitivity to the 2-window calibration)
_tw = [w for w in WL if w['key'] == CO['TRAPPIST-1']['key']][0]
m('KaTrapULTrigTie', sci(CO['TRAPPIST-1']['ul'] * F(_tw['c5']) / F(_tw['c6'])),
  'TRAPPIST-1: the upper limit if its windows took the trigger-level visibility tie (W)')
m('KaCoNWinNTwo', sum(1 for w in WL if w['set'] == 'coarse' and int(F(w['N'])) >= 2), 'coarse windows with online averaging (all TRAPPIST-1)')
m('KaCoProxGain', '%.2f' % (CO['Proxima Cen']['ul'] / CO['Proxima Cen']['trig_same']),
  'Proxima: upper limit over trigger power, same window')

# ------------------------------------------------------------------ C1a macros
m('KaCoNWinStar', thou(len(main)), 'coarse windows read at the star in the main sample (as published + re-extracted)')
m('KaCoNWinPub', sum(1 for r in main if r['window_use'] == 'as published'), 'of them as published')
m('KaCoNWinReext', sum(1 for r in main if r['window_use'] == 're-extracted'), 'of them re-extracted at the star')
m('KaCoNGrpTrig', n_grp_main, 'groups at or above the trigger at the star in those windows (attributed or not)')
m('KaCoTMax', '%.2f' % tmax_main, 'largest statistic at the star in any of them')
m('KaCoTMaxStar', tmax_row['star'].replace(' ', '~'), 'the star of that window')
m('KaBrNWin', len(bright), 'bright-star windows (fine and coarse) checked')
m('KaBrNWinSix', len(br6), 'bright-star windows with an unattributed group at T>=6 at the star')
vf = [r for r in br6]
if vf:
    v = max(vf, key=lambda r: F(r['T_unattr_max']))
    m('KaBrFieldT', '%.2f' % F(v['T_unattr_max']), 'the largest: Vega, coarse 7 m window (whole-field)')
    m('KaBrFieldCtrl', int(round(F(v['ctrl_frac_trig']) * int(v['n_ctrl']))), 'control positions of that block reaching the trigger')
    m('KaBrFieldNCtrl', v['n_ctrl'], 'control positions of that block')
nb5 = [r for r in bright if 5.0 <= F(r['T_unattr_max']) < 6.0]
m('KaBrNWinFive', len(nb5), 'bright-star windows whose largest unattributed group lies between the trigger and 6')
if nb5:
    m('KaBrFiveT', '%.2f' % max(F(r['T_unattr_max']) for r in nb5), 'its statistic (Vega, fine window)')
m('KaNoPremise', sum(1 for w in WL if w['premise'] != 'True'), 'injected windows without a T>=6 limit (premise fails)')

# ------------------------------------------------------------------ C2: one basis
cw_all = [w for w in WL if F(w['chan_width_Hz']) > 2.5e6]
# a window where no power reaches 90 per cent recovery at either level (the whole-field Vega window: the field feature
#   swallows the carriers, ceiling below 0.9) has neither a trigger power nor a limit and is left out of the ratio
cw = [w for w in cw_all if math.isfinite(F(w['eirp90_W'])) and math.isfinite(F(w['ul6_any_W']))]
m('KaCoNWinNoPow', len(cw_all) - len(cw), 'coarse-channel windows with no finite 90 per cent power at either level')
rat = [F(w['ul6_any_W']) / F(w['eirp90_W']) for w in cw]
rdyn = [F(w['m6']) / F(w['m5']) for w in cw]
below = sum(1 for x in rat if not x > 1.0) + (1 if DRIVE == 4 else 0)
ck('K4 T>=6 upper limit exceeds the trigger power of the same window in every coarse-channel window', below == 0,
   'n %d, min %.3f, median %.3f' % (len(rat), min(rat), statistics.median(rat)))


def pct(a, q):
    a = sorted(a); i = (len(a) - 1) * q; lo = int(math.floor(i)); hi = min(lo + 1, len(a) - 1)
    return a[lo] + (a[hi] - a[lo]) * (i - lo)


m('KaCoNWinRatio', len(cw), 'coarse-channel windows in the comparison')
m('KaCoRatio', '%.2f' % statistics.median(rat), 'median T>=6 limit / trigger power, same window, ties at each threshold')
m('KaCoRatioLo', '%.2f' % pct(rat, 0.05), '5th percentile')
m('KaCoRatioHi', '%.2f' % pct(rat, 0.95), '95th percentile')
m('KaCoRatioMin', '%.3f' % min(rat), 'smallest (three decimals: it is just above 1)')
m('KaCoRatioDyn', '%.2f' % statistics.median(rdyn), 'the same with one tie for both thresholds (m6/m5, dynamic spectra)')
m('KaCoRatioDynLo', '%.2f' % pct(rdyn, 0.05), '5th percentile')
m('KaCoRatioDynHi', '%.2f' % pct(rdyn, 0.95), '95th percentile')
m('KaCoMultTrig', '%.2f' % SM['applied_m5_median_B'], 'median calibrated TRIGGER multiple of P_trig, coarse windows (the 3.57 of v4.40)')
m('KaCoMultTrigLo', '%.2f' % SM['applied_m5_p05_B'], '5th percentile')
m('KaCoMultTrigHi', '%.2f' % SM['applied_m5_p95_B'], '95th percentile')
m('KaCoMultSix', '%.2f' % SM['applied_m6_median_B'], 'median calibrated T>=6 multiple of P_trig, coarse windows')
m6a = [F(w['m6']) * F(w['c6']) for w in cw]
m('KaCoMultSixLo', '%.2f' % pct(m6a, 0.05), '5th percentile')
m('KaCoMultSixHi', '%.2f' % pct(m6a, 0.95), '95th percentile')
m('KaCoMultOld', '%.2f' % SM['mult_old_B'], 'coarse class factor (trigger level) it is compared with')
V1, V2 = SM['validation_B_N1'], SM['validation_B_N2']
for nm, V in (('One', V1), ('Two', V2)):
    m('KaCoNVal%s' % nm, V['n_windows'], 'campaign coarse windows, N=%s' % nm)
    m('KaCoCFive%s' % nm, '%.2f' % V['c5'], 'coarse vis/dyn at T>=5, N=%s' % nm)
    m('KaCoCSix%s' % nm, '%.2f' % V['c6'], 'coarse vis/dyn at T>=6, N=%s' % nm)
    m('KaCoCSix%sLo' % nm, '%.2f' % V['c6_lo'], '5 per cent'); m('KaCoCSix%sHi' % nm, '%.2f' % V['c6_hi'], '95 per cent')
# injections per window
nbest = sum(1 for w in WL if int(F(w['n_inj'])) == 4000)
noth = sum(1 for w in WL if int(F(w['n_inj'])) == 800)
tot = sum(int(F(w['n_inj'])) for w in WL)
okc = (nbest + noth == len(WL)) and (4000 * nbest + 800 * noth == tot == int(SM['n_inj'])) and DRIVE != 5
ck('K5 injections = 4000 x best + 800 x other = recorded total', okc, '%d x 4000 + %d x 800 = %d (recorded %d)'
   % (nbest, noth, tot, SM['n_inj']))
m('KaCoNInj', thou(tot), 'carriers injected into coarse-only-system and bright-star windows')
m('KaCoNWin', len(WL), 'windows injected')
m('KaCoNWinMain', sum(1 for w in WL if w['set'] == 'coarse'), 'of them main-sample windows of coarse-only systems')
m('KaCoNWinBright', sum(1 for w in WL if w['set'] == 'T5'), 'of them bright-star windows')
m('KaCoNBest', nbest, 'windows with 4,000 carriers (the best window by the old trigger power, one per star)')
m('KaCoNOther', noth, 'windows with 800 carriers')
m('KaCoNInjBest', thou(4000), 'carriers per best window'); m('KaCoNInjOther', 800, 'carriers per other window')
ulbest800 = [k for k in CO if CO[k]['n_inj'] != 4000]
m('KaCoNLimEight', len(ulbest800), 'stars/systems whose limit comes from a window with 800 carriers')
# Table 11 ratios unrounded (same window)
br = [k for k, _ in NAMED if k in CO and CO[k]['set'] == 'T5']
brr = [CO[k]['ul'] / CO[k]['trig_same'] for k in br]
m('KaBrRatioLo', '%.2f' % min(brr), 'bright stars: smallest UL/trigger power, same window, unrounded')
m('KaBrRatioHi', '%.2f' % max(brr), 'largest')

# ------------------------------------------------------------------ G3.4: where the channel response enters, by N
A = list(csv.DictReader(open(os.path.join(HERE, 'ALMA_Technosignatures_40pc', 'sensitivity', 'class_A_limits.csv'))))
WLa = list(csv.DictReader(open(os.path.join(R2, 'window_limits.csv'))))
ia = {(r['eb'], round(F(r['nu_lo_GHz']), 3)): r for r in A}
dev = []
for w in WLa:
    if w['window_use'] != 'as published':
        continue
    a = ia.get((w['key'].split('|')[1], round(F(w['nu_lo_GHz']), 3)))
    if a is None:
        continue
    eta = F(a['eta_px_retained']) * F(a['eta_smear_adopted']) * F(a['eta_beam_retained']) * F(a['eta_decor_retained'])
    dev.append(abs(F(w['e_unit_W']) * eta / F(a['eirp_nominal_W']) - 1))
dev.append(1.0 if DRIVE == 6 else 0.0)
ck('K6 E_unit carries no channel-response factor (windows as published)', max(dev) < 1e-4,
   '%d windows, max deviation %.1e' % (len(dev) - 1, max(dev)))
fc = CV['fine_cvis_by_N']; ow = CV['own_response_by_N']
cvis = VAL['c_vis']
d7 = [abs(fc['N1_T6']['ratio'] / cvis - 1), abs(fc['N2_T6']['ratio'] / cvis - 1)]
o7 = [abs(ow['1_6']['ratio'] / cvis - 1), abs(ow['2_6']['ratio'] / cvis - 1)]
if DRIVE == 7:
    d7.append(1.0)
ck('K7 one visibility tie justified: per-N fine ties within 3 %, own-response ties within 6 % of c_vis',
   max(d7) < 0.03 and max(o7) < 0.06, 'fine N1 %.3f N2 %.3f; own N1 %.3f N2 %.3f; c_vis %.3f'
   % (fc['N1_T6']['ratio'], fc['N2_T6']['ratio'], ow['1_6']['ratio'], ow['2_6']['ratio'], cvis))
for nm, N in (('One', '1'), ('Two', '2')):
    r = fc['N%s_T6' % N]
    m('KaCvis%s' % nm, '%.2f' % r['ratio'], 'stored-to-visibility tie at T>=6, N=%s (campaign profile both sides)' % N)
    m('KaCvis%sLo' % nm, '%.2f' % r['lo'], '5 per cent (window bootstrap)')
    m('KaCvis%sHi' % nm, '%.2f' % r['hi'], '95 per cent')
    m('KaCvisNWin%s' % nm, r['n_windows'], 'windows')
    o = ow['%s_6' % N]
    m('KaOwn%s' % nm, '%.2f' % o['ratio'], 'own-response tie at T>=6, N=%s (own response both sides)' % N)
    m('KaOwn%sLo' % nm, '%.2f' % o['lo'], '5 per cent'); m('KaOwn%sHi' % nm, '%.2f' % o['hi'], '95 per cent')
    m('KaOwnNWin%s' % nm, o['n_windows'], 'response-campaign windows')
    m('KaRhoDyn%s' % nm, '%.2f' % ow['rhodyn_%s_6' % N]['ratio'], 'channel response in the stored spectra, N=%s' % N)
    m('KaRhoVis%s' % nm, '%.2f' % ow['rhovis_%s_6' % N]['ratio'], 'channel response in the visibilities, N=%s' % N)
m('KaOwnFour', '%.2f' % ow['4_6']['ratio'], 'own-response tie at T>=6 in the single N=4 window')
m('KaCvisPooled', '%.2f' % cvis, 'the single tie applied (unchanged)')
nN = {}
for w in WLa:
    if w['included'] == '1':
        nN[w['N']] = nN.get(w['N'], 0) + 1
m('KaNWinNOne', nN.get('1', 0), 'carrier-search windows in use without online averaging')
m('KaNWinNTwo', nN.get('2', 0), 'with two channels averaged online')
m('KaNWinNFour', nN.get('4', 0), 'with four')

if FAIL or DRIVE:
    print('FAILED: ' + ' '.join(FAIL))
    if DRIVE:
        print('drive %d %s' % (DRIVE, 'fired' if FAIL else 'did not fire'))
    sys.exit(1)
os.makedirs(os.path.dirname(OUT_TEX), exist_ok=True)
with open(OUT_TEX, 'w') as fh:
    fh.write('%% survey_numbers_round4110.tex: r41-K1 coarse windows and channel response -- GENERATED by k1_r41.py, '
             'do not hand-edit.\n')
    for k, (v, mean) in MAC.items():
        fh.write('\\newcommand{\\%s}{%s}%s\n' % (k, v, ('  % ' + mean) if mean else ''))
json.dump({k: dict(value=v, meaning=mm, source='k1_r41.py round 4110') for k, (v, mm) in MAC.items()},
          open(os.path.join(HERE, 'k1_r41.json'), 'w'), indent=1)
print('k1_r41: %d macros -> %s' % (len(MAC), OUT_TEX))
print('ALL CHECKS PASS')
