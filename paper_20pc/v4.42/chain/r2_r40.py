#!/usr/bin/env python3
r"""r2_r40.py -- round 4020 (macro prefix \Vb).  r40 WP R2: per-window injection-recovery at T = 6 (referee points
G1, G6, G3): the per-window 90 per cent powers, each system's upper limit with its own calibration (best windows
re-ranked), the prevalence bound, and their validation against the visibility-domain class campaign.

THE COMPUTATION (hyd-astra, referee_r40/code/R2, one command: run_all.sh) injects continuous drifting carriers into
the stored dynamic spectrum at the star of EVERY Class A window (real noise, the window's own time sampling and
channel response with its online averaging), start frequency uniform over the window's unmasked channels (so the
draws reach mask boundaries and window edges), drift uniform over the searched range, sub-channel phase uniform; runs
the survey's statistic; groups cells as the paper does; screens the group's frequency with the line mask in the
star's frame; and scores RECOVERED = an unattributed group with T >= 6 holding a channel within 2 of the carrier's
start.  4,000 carriers in each system's best window, 1,500 in every other window.  Each window's curve (probit in
log power with a ceiling, maximum likelihood; 5-95 per cent from bootstrap) gives its 90 per cent power.  The
dynamic-spectrum injection is tied to the visibility-domain campaign on its 49 windows (its profile and rungs):
c_vis = vis/dyn at T >= 6, applied to every limit.

THIS GENERATOR reads the frozen hand-off r40inputs/R2/ (window_limits.csv, system_limits.csv, prevalence.json,
prevalence_curve.csv, validation.json, criteria.json, decor_range.json) and writes
  numbers/survey_numbers_round4020.tex   the \Vb macros
  tab_r2_persys_r40.tex                  rows for Table 3 (system, best window, multiple, upper limit and range)
  figures/r2_limits_r40.pdf              Fig. 7: (a) systems vs EIRP, (b) prevalence, decorrelation range shaded
Checks (each driven: --drive N prints FAILED and writes nothing):
  V1 the dynamic-spectrum injection reproduces the visibility-domain campaign (pooled 90 per cent power, T >= 5 and
     T >= 6) to within 5 per cent
  V2 every system in the summaries takes its limit from a window read at the star (as published or re-extracted),
     never from a window whose power was divided by a modelled response or that was left out
  V3 each system's limit is the smallest of its windows' limits (re-ranked best window)
  V4 at the largest power every system is fully covered and f95 reaches the floor 1 - 0.05^(1/N)
  V5 no two windows of one block overlap in frequency within a system (no joint same-block recovery needed)
"""
import csv
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROUND = 4020
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else 0
SUF = '' if not DRIVE else '_drive%d' % DRIVE
IN = os.path.join(HERE, 'r40inputs', 'R2')
OUT_TEX = os.path.join(HERE, 'numbers/survey_numbers_round4020%s.tex' % SUF)
OUT_TAB = os.path.join(HERE, 'tab_r2_persys_r40%s.tex' % SUF)
MAC, FAIL = {}, []


def m(k, v, meaning=''):
    assert k.startswith('Vb') and k.isalpha() and k not in MAC, k
    MAC[k] = (str(v), meaning)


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


def pct(x, nd=None):
    v = 100.0 * x
    if nd is None:
        nd = 1 if v < 10 else 0
    return '%.*f' % (nd, v)


# r40-I pass 2b: the early-cycle frame fallback (c4_r40.py, round 4072) writes adjusted copies of the window and
#   system tables and of the prevalence bound in r2c4/; read them where present
C4DIR = os.path.join(HERE, 'r2c4')


def _inp(name):
    p = os.path.join(C4DIR, name)
    return p if name in ('window_limits.csv', 'system_limits.csv', 'prevalence.json', 'prevalence_curve.csv') and os.path.exists(p) \
        else os.path.join(IN, name)


def rows(name):
    return list(csv.DictReader(open(_inp(name))))


def F(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float('nan')


WL = rows('window_limits.csv')
SL = rows('system_limits.csv')
PV = json.load(open(_inp('prevalence.json')))
CV = list(csv.DictReader(open(_inp('prevalence_curve.csv'))))
VA = json.load(open(os.path.join(IN, 'validation.json')))
CR = json.load(open(os.path.join(IN, 'criteria.json')))
DR = json.load(open(os.path.join(IN, 'decor_range.json')))
VAL = VA['validation']
USE = ('as published', 're-extracted')

# ---------------------------------------------------------------- V1 validation
r5 = VAL['vis_p90_loc5'] / VAL['dyn_k399_p90_loc5']
r6 = VAL['vis_p90_loc6'] / VAL['dyn_k399_p90_loc6']
if DRIVE == 1:
    r5 = 1.07
ck('V1 dynamic-spectrum vs visibility-domain campaign agree to 5 per cent (T>=5, T>=6)',
   abs(r5 - 1) < 0.05 and abs(r6 - 1) < 0.05, 'vis/dyn %.3f (T>=5), %.3f (T>=6)' % (r5, r6))

# ---------------------------------------------------------------- systems
MAIN = [s for s in SL if int(float(s['pos_cond'])) == 0]
POS = [s for s in SL if int(float(s['pos_cond'])) == 1]
_SL2 = [dict(s, best_window_use='limit divided by response') if (DRIVE == 2 and j == 0) else s for j, s in enumerate(SL)]
ck('V2 every system limit comes from a window read at the star',
   all(s['best_window_use'] in USE for s in _SL2), '%d systems (%d in the summaries)' % (len(SL), len(MAIN)))
bywin = {}
for w in WL:
    if w['window_use'] in USE and math.isfinite(F(w['ul6_W'])):
        bywin.setdefault(w['system'], []).append(F(w['ul6_W']))
bad = [s['system'] for s in SL if abs(min(bywin[s['system']]) / F(s['ul6_W']) - 1) > 1e-9]
if DRIVE == 3:
    bad = ['x']
ck('V3 each system limit is the smallest of its windows (re-ranked)', not bad, bad[:3])
N = PV['n_systems']
floor = 1 - 0.05 ** (1.0 / N)
f_last = F(CV[-1]['f95']) * (1.2 if DRIVE == 4 else 1.0)
ck('V4 f95 at the largest power is the floor for N systems', abs(f_last / floor - 1) < 1e-3 and N == len(MAIN),
   'N %d; f95 %.5f vs %.5f' % (N, f_last, floor))
ov = PV['checks']['A2_overlapping_same_block_pairs'] + (1 if DRIVE == 5 else 0)
# r42-I: two Gaia components of one system read in one EB give the same window twice; r2_prev (P1's hand-off) combines
#   them by max within the block, so those pairs need no joint recovery -- every other overlap still fails
_seen, _shared = {}, 0
for w in WL:
    if w['window_use'] in USE and math.isfinite(F(w['ul6_W'])):
        _k = (w['system'], w['key'].split('|')[1] if '|' in w['key'] else w.get('eb'), round(F(w['key'].split('|')[-1]), 3))
        _shared += _seen.get(_k, 0)
        _seen[_k] = _seen.get(_k, 0) + 1
ck('V5 no overlapping windows of one block within a system (other than one window read toward two components)',
   ov <= _shared, '%d pairs, %d of them one window read toward two components' % (ov, _shared))

if FAIL or DRIVE:
    print('FAILED: ' + ' '.join(FAIL))
    if DRIVE:
        print('drive %d %s' % (DRIVE, 'fired' if FAIL else 'did not fire'))
    sys.exit(1)

# ---------------------------------------------------------------- macros
ul = np.array([F(s['ul6_W']) for s in MAIN])
uln = np.array([F(s['ul6_nodecor_W']) for s in MAIN])
order = np.argsort(ul)
deep = MAIN[int(order[0])]
names = {'eps Eri': '$\\epsilon$~Eri', 'tau Cet': '$\\tau$~Cet', 'bet Pic': '$\\beta$~Pic',
         'kap CrB': '$\\kappa$~CrB', 'eta Crv': '$\\eta$~Crv', 'hd92945': 'HD~92945', 'HD170773': 'HD~170773',
         'HD14055': 'HD~14055', 'GJ14 Gaia DR3 383426372059603712': 'GJ~14', 'HD 69830': 'HD~69830',
         'HD 89452': 'HD~89452', 'LHS 1140': 'LHS~1140'}


def nm(s):
    return names.get(s, s.replace(' ', '~'))


m('VbValNWin', VAL['n_windows'], 'windows of the visibility-domain class campaign used for the validation')
m('VbVisFive', '%.2f' % VAL['vis_p90_loc5'], 'campaign pooled 90 per cent power (x P_trig), local rule T>=5')
m('VbDynFive', '%.2f' % VAL['dyn_k399_p90_loc5'], 'the same from dynamic-spectrum injection (campaign profile and rungs)')
m('VbVisSix', '%.2f' % VAL['vis_p90_loc6'], 'campaign, local rule at T>=6')
m('VbDynSix', '%.2f' % VAL['dyn_k399_p90_loc6'], 'dynamic spectrum, local rule at T>=6')
m('VbCvis', '%.2f' % VA['c_vis'], 'calibration factor vis/dyn at T>=6 applied to every limit')
m('VbCvisLo', '%.2f' % VA['c_vis_lo'], 'c_vis 5 per cent (window bootstrap)')
m('VbCvisHi', '%.2f' % VA['c_vis_hi'], 'c_vis 95 per cent')
m('VbValRatioFive', '%.2f' % r5, 'vis/dyn at T>=5')
m('VbPerWinLo', '%.2f' % VAL['perwin_ratio5_p10'], 'per-window vis/dyn ratio at T>=5, 10th percentile')
m('VbPerWinHi', '%.2f' % VAL['perwin_ratio5_p90'], '... 90th percentile')
m('VbNWinAll', len(WL), 'Class A windows injected (every use)')
m('VbNWinUsed', CR['n_windows'], 'windows read at the star with unmasked channels (entering the limits)')
m('VbNWinMasked', CR['n_fully_masked'], 'windows read at the star lying wholly inside the line mask (no limit)')
m('VbNInjBest', '4\\,000', 'carriers injected in each system best window')
m('VbNInjOther', '1\\,500', 'carriers injected in every other window')
m('VbNInjTot', '{:,}'.format(int(CR['n_inj_main'])).replace(',', '\\,'), 'carriers injected in all windows (main runs)')
m('VbAssocChan', '2', 'a group is associated with a carrier if it holds a channel within this many of its start')
m('VbThrRatio', '%.2f' % CR['r_thr_median'], 'median ratio of the 90 per cent powers at T>=6 and T>=5 (local rule)')
m('VbThrRatioLo', '%.2f' % CR['r_thr_p05'], '5th percentile over windows')
m('VbThrRatioHi', '%.2f' % CR['r_thr_p95'], '95th percentile')
m('VbGrpMaxPct', '%.0f' % (100 * (CR['r_grp_max'] - 1)), 'largest change (per cent) from grouping + line mask at T>=6')
m('VbMultOne', '%.2f' % CR['m6_median_N1'], 'median per-window 90 per cent multiple of P_trig at T>=6, no online averaging')
m('VbMultOneLo', '%.2f' % CR['m6_p05_N1'], '5th percentile')
m('VbMultOneHi', '%.2f' % CR['m6_p95_N1'], '95th percentile')
m('VbMultTwo', '%.2f' % CR['m6_median_N2'], 'the same, two channels averaged online')
m('VbMultTwoLo', '%.2f' % CR['m6_p05_N2'], '5th percentile')
m('VbMultTwoHi', '%.2f' % CR['m6_p95_N2'], '95th percentile')
m('VbCeilMinPct', '%.0f' % (100 * CR['ceiling_A_min']), 'lowest fitted ceiling of any window (per cent recovered at high power)')
m('VbOldRecLo', pct(CR['old_rec_min']), 'lowest recovery of a system best window at its pooled-calibration limit (per cent)')
m('VbOldRecHi', pct(CR['old_rec_max']), 'highest')
m('VbOldRecMed', pct(CR['old_rec_median']), 'median')
m('VbNSys', N, 'systems in the summaries')
m('VbULMed', sci(float(np.median(ul))), 'median upper limit (W), per-window calibration')
m('VbNLeFifteen', int((ul <= 1e15).sum()), 'systems with upper limit <= 1e15 W')
m('VbNLeSixteen', int((ul <= 1e16).sum()), 'systems with upper limit <= 1e16 W')
m('VbDeepName', nm(deep['system']), 'deepest system')
m('VbDeepW', sci(F(deep['ul6_W'])), 'its upper limit (W)')
m('VbWorstW', sci(float(ul.max())), 'shallowest system limit (W)')
m('VbRelUncPct', '%.0f' % (100 * CR['sys_relunc_median']), 'median half-width of a system limit 5-95 per cent range (per cent)')
m('VbRelUncMaxPct', '%.0f' % (100 * CR['sys_relunc_max']), 'largest such half-width')
m('VbULMedNoDec', sci(float(np.median(uln))), 'median upper limit without the decorrelation correction')
m('VbNLeFifteenNoDec', int((uln <= 1e15).sum()), 'systems <= 1e15 W without the decorrelation correction')
m('VbULMedDecLo', sci(PV['ul6_median_declo_W']), 'median limit at the low end of the decorrelation row')
m('VbULMedDecHi', sci(PV['ul6_median_dechi_W']), 'median limit at the high end of the decorrelation row')
m('VbNLeFifteenDecLo', PV['n_le_1e15_declo'], 'systems <= 1e15 W, low end')
m('VbNLeFifteenDecHi', PV['n_le_1e15_dechi'], 'systems <= 1e15 W, high end')
ch = [s for s in MAIN if s['best_changed'] == 'True']
m('VbNBestChanged', len(ch), 'systems whose best window changes when each window carries its own calibration')
m('VbBestChangedList', ', '.join(nm(s['system']) for s in ch), 'those systems')
rat = np.array([F(s['ul6_W']) / F(s['ul6_at_old_best_W']) for s in MAIN if math.isfinite(F(s['ul6_at_old_best_W']))])
m('VbSysRatioMed', '%.2f' % CR['sys_new_over_old']['50%'], 'median system limit, per-window over pooled calibration')
m('VbSysRatioLo', '%.2f' % CR['sys_new_over_old']['min'], 'smallest such ratio')
m('VbSysRatioHi', '%.2f' % CR['sys_new_over_old']['max'], 'largest')
POS = sorted(POS, key=lambda s: F(s['ul6_W']))
if POS:
    m('VbPosName', nm(POS[0]['system']), 'deepest position-conditional system with a limit')
    m('VbPosW', sci(F(POS[0]['ul6_W'])), 'its upper limit (W)')
m('VbNSysPos', len(POS), 'position-conditional systems with a limit (left out of the summaries)')
m('VbPosList', ', '.join('%s ($%s$\,W)' % (nm(s['system']), sci(F(s['ul6_W']))) for s in POS), 'those systems and their limits')
m('VbFFifteen', pct(PV['f95_1e15']), 'f95 (per cent) at 1e15 W')
m('VbFSixteen', pct(PV['f95_1e16']), 'f95 (per cent) at 1e16 W')
m('VbFloor', pct(PV['floor']), 'f95 floor for N systems (per cent)')
m('VbFFifteenNoDec', pct(PV['f95_1e15_nodecor']), 'f95 at 1e15 W without the decorrelation correction')
m('VbFFifteenDecLo', pct(PV['f95_1e15_declo']), 'f95 at 1e15 W, decorrelation row low end')
m('VbFFifteenDecHi', pct(PV['f95_1e15_dechi']), 'f95 at 1e15 W, high end')
m('VbFSixteenDecLo', pct(PV['f95_1e16_declo']), 'f95 at 1e16 W, low end')
m('VbFSixteenDecHi', pct(PV['f95_1e16_dechi']), 'f95 at 1e16 W, high end')
m('VbEHalf', sci(PV['E_f95_50']), 'EIRP at which f95 = 50 per cent')
m('VbETenth', sci(PV['E_f95_10']), 'EIRP at which f95 = 10 per cent')
m('VbBTotGHz', '%.0f' % PV['B_total_GHz'], 'summed unmasked stellar-frame band B_i over the systems (GHz)')
m('VbBMedGHz', '%.1f' % PV['B_median_GHz'], 'median B_i (GHz)')
m('VbNOverlap', PV['checks']['A2_overlapping_same_block_pairs'], 'overlapping window pairs of one block within a system')
m('VbDecLo', '%.2f' % DR['lo'], 'decorrelation row power factor, low')
m('VbDecHi', '%.2f' % DR['hi'], 'high (<600 GHz)')
m('VbDecHiSix', '%.2f' % DR['hi_band6'], 'high, Band 6')

os.makedirs(os.path.dirname(OUT_TEX), exist_ok=True)
with open(OUT_TEX, 'w') as fh:
    fh.write('%% survey_numbers_round4020.tex: r40-R2 per-window injections, limits, prevalence -- GENERATED by '
             'r2_r40.py, do not hand-edit.\n')
    for k, (v, mean) in MAC.items():
        fh.write('\\newcommand{\\%s}{%s}%s\n' % (k, v, ('  % ' + mean) if mean else ''))

# ---------------------------------------------------------------- Table 3 rows
with open(OUT_TAB, 'w') as fh:
    fh.write('%% tab_r2_persys_r40.tex -- GENERATED by r2_r40.py (round 4020): per-system upper limit with the best '
             'window\'s own injection calibration.\n%% columns: system & nu (GHz) & Delta nu (kHz) & array & kappa_w '
             '& UL (W) & 5--95 per cent & change\n%% kappa_w = the window\'s own 90 per cent multiple of P_trig at T>=6 (its injections) x c_vis; '
             'UL = E_unit x kappa_w; system names as in system_limits_at_star.csv (integrator: display names via persys)\n')
    for s in sorted(SL, key=lambda s: F(s['ul6_W'])):
        nu = 0.5 * (F(s['best_nu_lo_GHz']) + F(s['best_nu_hi_GHz']))
        flag = []
        if s['best_changed'] == 'True':
            flag.append('rr')
        if s['best_window_use'] == 're-extracted':
            flag.append('re')
        if int(float(s['pos_cond'])):
            flag.append('pos')
        fh.write('%s & %.1f & %.0f & %s & %.2f & $%s$ & $%s$--$%s$ & %s \\\\\n' % (
            nm(s['system']), nu, F(s['chan_width_Hz']) / 1e3, s['best_array'].replace('m', '\\,m'), F(s['m6']) * VA['c_vis'],
            sci(F(s['ul6_W'])), sci(F(s['ul6_lo_W'])), sci(F(s['ul6_hi_W'])), ', '.join(flag)))

# ---------------------------------------------------------------- Fig. 7
try:
    import figs_r38 as FG
    import matplotlib.pyplot as plt
    FG.style()
    ARE = FG.numval(FG.tv('AreciboW'))
    LIT = json.load(open(FG.path_in(os.path.join('r39inputs', 'T4', 'literature_T4.json'))))
    E = np.logspace(13, 17.3, 400)
    fig, ax = plt.subplots(1, 2, figsize=(7.0, 2.5))
    a = ax[0]
    srt = np.sort(ul)
    lo_ = np.sort(ul * DR['lo'])
    BAND = {w['key']: int(float(w['band'])) for w in WL}
    hi_ = np.sort([F(s['ul6_W']) * (DR['hi_above600'] if F(s['best_nu_lo_GHz']) > 600 else
                                     (DR['hi_band6'] if BAND[s['best_key']] == 6 else DR['hi'])) for s in MAIN])
    cnt = lambda v: np.searchsorted(np.sort(v), E, side='right')
    a.fill_between(E, cnt(hi_), cnt(lo_), step='post', color=FG.BLUE, alpha=0.18, lw=0,
                   label='decorrelation range')
    a.step(E, cnt(srt), where='post', color=FG.BLUE, label='upper limit, each window\'s own calibration')
    a.axvline(ARE, color=FG.BLACK, ls=':', lw=0.7)
    a.axvline(1e15, color=FG.BLACK, ls=':', lw=0.7)
    a.text(ARE * 1.15, 0.93 * N, 'Arecibo\nradar', fontsize=6.8, va='top')
    a.set_xscale('log'); a.set_xlim(1e13, 1e17); a.set_ylim(0, N + 2)
    a.set_xlabel('EIRP (W)'); a.set_ylabel('systems at or below this EIRP')
    a.legend(loc='lower right')
    a.set_title('(a) single-epoch upper limits, %d systems' % N, loc='left')
    b = ax[1]
    Ep = np.array([F(c['E']) for c in CV])
    f95 = np.array([F(c['f95']) for c in CV])
    if 'f95_dechi' in CV[0]:
        b.fill_between(Ep, np.minimum([F(c['f95_declo']) for c in CV], 1.0),
                       np.minimum([F(c['f95_dechi']) for c in CV], 1.0), color=FG.BLUE, alpha=0.18, lw=0,
                       label='decorrelation range')
    b.plot(Ep, np.minimum(f95, 1.0), color=FG.BLUE, label='this survey, within the band searched')
    b.axhline(PV['floor'], color=FG.GREY, ls=':', lw=0.8)
    b.text(8e16, PV['floor'] * 0.78, 'floor for %d systems' % N, fontsize=6.8, ha='right', va='top')
    for k, (f, e) in LIT['price2020']['prevalence'].items():
        b.plot([e], [f], {'GBT_L': 'o', 'GBT_S': 's', 'Parkes_10cm': '^'}[k], mfc='none', mec=FG.BLACK, ms=4,
               label='Price+20 %s' % k.replace('_', ' ').replace('10cm', '10 cm'))
    b.set_xscale('log'); b.set_yscale('log'); b.set_xlim(1e12, 1e17); b.set_ylim(2e-3, 1.0)
    b.set_xlabel('EIRP (W)'); b.set_ylabel('fraction of systems (95 per cent upper limit)')
    b.legend(loc='lower right')
    b.set_title('(b) how many systems could host one', loc='left')
    fig.tight_layout()
    FG.save(fig, 'r2_limits_r40.pdf', width='text')
    if FG.FAIL:
        print('FAILED: figure ' + ' '.join(FG.FAIL))
        sys.exit(1)
except ImportError as e:              # outside the chain (no figs_r38): numbers and table only
    print('  figure skipped:', e)
print('r2_r40: %d systems; median UL %s W; %d <= 1e15; f95 %s/%s per cent at 1e15/1e16 (floor %s); c_vis %.3f -> %s'
      % (N, MAC['VbULMed'][0], int((ul <= 1e15).sum()), MAC['VbFFifteen'][0], MAC['VbFSixteen'][0], MAC['VbFloor'][0],
         VA['c_vis'], OUT_TEX))
print('ALL CHECKS PASS')
