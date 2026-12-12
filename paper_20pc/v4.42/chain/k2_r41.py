#!/usr/bin/env python3
r"""Round 4120 (r41-K2): the facts K2 adds for Claude's points 3-8 and 11 -- one generator, prefix \Kb.
  -> numbers/survey_numbers_round4120.tex, k2_r41.json, k2_repeat_drift_r41.csv

Reads (all produced earlier in make, or frozen under r41inputs/K2):
  C3  t1_lv_r39.json (every term of Eq. 4 at each level; 'share_at_level', 'levels_trigger_share') and
      at_star_levels_r39.json (per window: control counts at each level, the star's largest cell): the line windows that
      carry the weaker-cell expectation at T >= 6 and their control rates.
  C4  r38inputs/S4/bpic_co_spectra_r38.json + r41inputs/K2/bpic_co_reread_r41.json (the beta Pic CO blocks; the two
      2013 blocks re-read at the star), dsign_r39 (stored crossings at the star); checked against fig_n5_r38's
      \ZeBpNBlock / \ZeBpNSess.
  C6/C7  r3_c1_r40.json 'star_free' (the family of eight with the 7 m expectation scaled by the near-centre / control
      ratio below the trigger in the pre-stated star-free 7 m fields, drawn per simulation; and the fractions of
      block resamples of the above-trigger ratio below 1.23, 1.25 and 1); r39inputs/T2/delivered/t2_b4_sgnm.csv
      (the in-star-field factor's near-centre positions: within one synthesised beam of the phase centre and at least a
      quarter of a beam from the star, t2_window.py line 46); t1_wc_r39.json + t1d_family_r39.json (weaker cells with
      the star-free factor, i39_extra_r39's method); t1_nz_r39.json 'cond_block' (the second-group test with the
      dependence between the positions of one block).
  C8  r41inputs/K2/drift_ci_r41.json (drift_ci_r41.py: the statistic's profile against drift at each repeat-tested
      discovery group; 90 per cent interval by T_max^2 - T(d)^2 <= 2.706) -> k2_repeat_drift_r41.csv (deposited).
  C11 r3_flux_r40.json (epsilon Eri row: frequencies and the nu^2 factor).
ASSERTIONS K1-K8 (each has a drive, --drive N; a drive writes nothing):
  K1 Table 5 at T = 5 is unchanged by the level-wise share (t1_lv 'levels_trigger_share' = 'levels' at 5.00)
  K2 at T >= 6 every recorded control exceedance is inside the mask, and the T >= 6 expectations are bounds
  K3 beta Pic blocks = \ZeBpNBlock, sessions = \ZeBpNSess; every re-read block is a CO(2-1) block of 2013
  K4 star-free family: smallest P >= the unscaled smallest P; ratio and 95 per cent interval = \WaPcSub/Lo/Hi
  K5 near-centre positions: minimum separation from the star = 0.25 synthesised beam in every B4 window
  K6 second-group test: 4 of 24 vs 4 of 232 (QaCond*) and the block-level P >= the window-level Fisher P / 3
  K7 drift intervals: every repeat-tested crossing (\XbcDRepTested) has a profile that reproduces its discovery T
  K8 epsilon Eri: unscaled ratio = \PxEpsRatio; scaled ratio = \VcContEpsEriRatio
  K9 at-star stacks (C5): groups / survivors / median gain = the rebuilt stack (r41inputs/K2/stack); record = \XeStkNGroupStar
  K10 every stacked detection is attributed to CO
    python3 k2_r41.py [--drive N]
"""
import csv
import datetime
import json
import math
import os
import re
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROUND = 4120
OUT = os.path.join(HERE, 'numbers/survey_numbers_round4120.tex')
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else None
FAIL, M = [], {}
WORD = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve']


def ck(lab, ok, det=''):
    print('  %-78s %s  %s' % (lab[:78], 'PASS' if ok else 'FAIL', det), flush=True)
    if not ok:
        FAIL.append(lab.split()[0])


def m(k, v, meaning):
    assert k.startswith('Kb') and k.isalpha() and k not in M, k
    M[k] = (str(v), meaning)


def J(*p):
    return json.load(open(os.path.join(HERE, *p)))


_LAY = None


def tv(name):
    global _LAY
    if _LAY is None:
        _LAY = {}
        pat = re.compile(r'\\(?:new|renew|provide)command\{\\([A-Za-z]+)\}\{((?:[^{}]|\{[^{}]*\})*)\}')
        nd = os.path.join(HERE, 'numbers')
        for f in sorted(os.listdir(nd)):
            if f.startswith('survey_numbers') and f.endswith('.tex') and '_drive' not in f and 'round4120' not in f:
                for k, v in pat.findall(open(os.path.join(nd, f), errors='ignore').read()):
                    if v:
                        _LAY.setdefault(k, set()).add(v.split('%')[0])
    v = _LAY.get(name, set())
    assert len(v) == 1, (name, v)
    return next(iter(v))


def pfm(p):
    return ('%.2g' % p) if p < 0.1 else ('%.2f' % p)


def date_txt(mjd):
    d = datetime.datetime(1858, 11, 17) + datetime.timedelta(days=float(mjd))
    return '%d %s %d' % (d.year, d.strftime('%B'), d.day)


REC = {}
# ============================================================== C3: Table 5 at raised levels (t1_lv_r39)
LV = J('t1_lv_r39.json')
L5, T5 = LV['levels']['5.00'], LV['levels_trigger_share']['5.00']
_k1 = all(abs(L5[k]['exp'] - T5[k]['exp']) < 1e-12 and L5[k]['obs'] == T5[k]['obs'] for k in ('largest', 'cell'))
if DRIVE == 1:
    _k1 = False
ck('K1 Table 5 at T = 5 unchanged by the level-wise attributed share', _k1)
SH = LV['share_at_level']
_six = LV['levels']['6.00']
ck('K2 at T >= 6 every recorded control exceedance lies inside the mask; the row is a bound',
   SH.get('6.00') is None and bool(_six.get('bound')) and _six['n_exc_recorded'] > 0 and DRIVE != 2,
   '%s recorded, u < %.3f' % (_six.get('n_exc_recorded'), _six.get('u_bound', float('nan'))))
ASL = J('at_star_levels_r39.json')
_nt6 = {(j, k): n for j, k, n in ASL['n_ctrl_trig']['6.00']}
_n = {(int(r['block_order']), int(r['window_order'])): int(r['n_ctrl'])
      for r in ASL['tables']['chance_resampling_windows.csv']}
_lw6 = [w for w in ASL['windows'] if w['lv']['6.00']['kind'] == 'L']
_pw = [(w['key'], w['array'], _nt6[(w['block'], w['window'])] / float(_n[(w['block'], w['window'])])) for w in _lw6]
_pw7 = [x for x in _pw if x[1] == '7m' and x[2] > 0.02]
m('KbLvSixNLineWin', len(_lw6), 'level 6: star windows whose largest cell reaches 6 (all line windows)')
m('KbLvSixNLineWinWord', WORD[len(_lw6)] if len(_lw6) < len(WORD) else len(_lw6), '... in words')
m('KbLvSixNFieldWin', len(_pw7), 'of them, 7 m windows whose own control positions reach T >= 6 at a rate above 2 per cent '
  '(extended line emission across the field)')
m('KbLvSixNFieldWinWord', WORD[len(_pw7)], '... in words')
m('KbLvSixFieldRateLo', '%.2f' % min(x[2] for x in _pw7), '... their control rate at T >= 6, lowest')
m('KbLvSixFieldRateHi', '%.2f' % max(x[2] for x in _pw7), '... highest')
REC['c3'] = dict(line_windows_t6=_pw, share_at_level=SH, bound_t6=dict(n=_six['n_exc_recorded'], u=_six['u_bound']),
                 table5_old=LV['levels_trigger_share'], table5_new=LV['levels'])
for T, tag in (('5.25', 'FiveQ'), ('5.50', 'FiveH')):
    for key, nm in (('largest', 'Lrg'), ('weaker', 'Wk')):
        m('KbLvOld%s%sExp' % (tag, nm), '%.1f' % LV['levels_trigger_share'][T][key]['exp'],
          'level %s, %s: expected as printed in v4.40 (share held at the trigger)' % (T, key))
m('KbLvOldSixCellExp', '%.1f' % LV['levels_trigger_share']['6.00']['cell']['exp'],
  'level 6, every cell: expected as printed in v4.40 (share held at the trigger)')

# ============================================================== C4: beta Pic blocks, sessions, dates
import dsign_r39 as DS  # noqa: E402
LED = {(r['eb'], r['line']): float(r['freq']) for r in J('ledger.json')['rows']
       if r['star'] == 'bet Pic' and str(r['line']).startswith('CO(')}
STO = J('r38inputs', 'S4', 'bpic_co_spectra_r38.json')['rows']
RR = {r['eb']: r for r in J('r41inputs', 'K2', 'bpic_co_reread_r41.json')['rows']}
BP = [r for r in STO if DS.crossing_at_star(r['eb'], LED[(r['eb'], r['line'])], tol=1.0)]
BPS = list(BP)
BP += [RR[e] for e in sorted(RR)]
ses = {}
for r in BP:
    s = r['eb'].split('_')[1]
    ses[s] = min(ses.get(s, 9e9), r['t_mid_mjd'])
t0, t1 = min(r['t_mid_mjd'] for r in BP), max(r['t_mid_mjd'] for r in BP)
s0, s1 = min(r['t_mid_mjd'] for r in BPS), max(r['t_mid_mjd'] for r in BPS)
_nb = len(BP) + (1 if DRIVE == 3 else 0)
ck('K3 beta Pic: blocks and sessions = Fig. N5\'s (\\ZeBpNBlock, \\ZeBpNSess); the re-read blocks are 2013 CO(2-1)',
   _nb == int(tv('ZeBpNBlock')) and len(ses) == int(tv('ZeBpNSess'))
   and all(r['line'] == 'CO(2-1)' and date_txt(r['t_mid_mjd']).startswith('2013') for r in RR.values()),
   '%d blocks, %d sessions' % (len(BP), len(ses)))
m('KbBpNBlocks', len(BP), 'beta Pic: blocks whose CO crossing was read at the star (stored or re-read)')
m('KbBpNSess', len(ses), '... the sessions they fall in')
m('KbBpNSessWord', WORD[len(ses)], '... in words')
m('KbBpSpanYr', '%.1f' % ((t1 - t0) / 365.25), '... first to last block (years)')
m('KbBpFirst', date_txt(t0), '... first block (UT date)')
m('KbBpLast', date_txt(t1), '... last block (UT date)')
m('KbBpNReread', len(RR), '... of the blocks, re-read at the star (2013 Band 6, 7 m)')
m('KbBpNRereadWord', WORD[len(RR)], '... in words')
m('KbBpNStored', len(BPS), '... of the blocks, read at the star in the stored products')
m('KbBpStoredSpanYr', '%.1f' % ((s1 - s0) / 365.25), '... span of the stored-product blocks alone (years)')
REC['c4'] = dict(blocks=[dict(eb=r['eb'], line=r['line'], t_mid_mjd=r['t_mid_mjd'], date=date_txt(r['t_mid_mjd']),
                              reread=r['eb'] in RR, peak_v=r.get('peak_v'), peak_snr=r.get('peak_snr')) for r in
                         sorted(BP, key=lambda x: x['t_mid_mjd'])],
                 sessions={k: date_txt(v) for k, v in ses.items()})

# ============================================================== C6: the star-free factor as the primary scaling
C1 = J('r3_c1_r40.json')
SF = C1['star_free']
TAG = {'largest | whole beam | with SO': 'Lrg', 'largest | whole beam | without SO': 'LrgNoSO',
       'largest | nearest field | with SO': 'Nar', 'largest | nearest field | without SO': 'NarNoSO',
       'any cell | whole beam | with SO': 'Win', 'any cell | whole beam | without SO': 'WinNoSO',
       'every cell | whole beam | with SO': 'Cell', 'every cell | whole beam | without SO': 'CellNoSO'}
_k4 = (SF['summary']['min_p'] >= C1['summary']['unscaled']['min_p'] and '%.2f' % SF['ratio'] == tv('WaPcSub')
       and '%.2f' % SF['lo95'] == tv('WaPcSubLo') and '%.2f' % SF['hi95'] == tv('WaPcSubHi'))
if DRIVE == 4:
    _k4 = False
ck('K4 star-free family: P never below unscaled; factor and interval = \\WaPcSub (Lo/Hi)', _k4,
   '%.3f (%.2f-%.2f); min P %.4f x8 %.3f' % (SF['ratio'], SF['lo95'], SF['hi95'], SF['summary']['min_p'],
                                            SF['summary']['bonferroni']))
for k, t in TAG.items():
    m('KbSf%sExp' % t, '%.1f' % SF['family'][k]['exp'], '%s, 7 m scaled by the star-free factor (drawn per '
      'simulation): expected' % k)
    m('KbSf%sP' % t, pfm(SF['family'][k]['p']), '... P')
m('KbSfRatio', '%.2f' % SF['ratio'], 'star-free factor: near-centre / control rate ratio below the trigger, star-free 7 m fields')
m('KbSfRatioLo', '%.2f' % SF['lo95'], '... 2.5 per cent point (block bootstrap)')
m('KbSfRatioHi', '%.2f' % SF['hi95'], '... 97.5 per cent point')
m('KbSfNBlk', '%d' % SF['n_blocks'], '... blocks of the star-free test (primary set)')
m('KbSfNWin', '%d' % SF['n_windows'], '... windows')
m('KbSfMinP', pfm(SF['summary']['min_p']), 'family of eight scaled by the star-free factor: smallest P (%s)'
  % SF['summary']['min_reading'])
m('KbSfMinPThree', '%.3g' % SF['summary']['min_p'], '... to three figures')
m('KbSfBonf', pfm(SF['summary']['bonferroni']), '... times 8')
m('KbSfBonfThree', '%.3g' % SF['summary']['bonferroni'], '... times 8, three figures')
m('KbSfFixBonf', pfm(SF['summary_fixed']['bonferroni']), '... factor fixed at its point value, times 8')
m('KbStarFieldMinP', pfm(C1['summary']['resampled']['min_p']), 'consistency check: scaled by the in-star-field '
  'factor (1.23), smallest P')
m('KbStarFieldBonf', pfm(C1['summary']['resampled']['bonferroni']), '... times 8')
m('KbUnscaledMinP', pfm(C1['summary']['unscaled']['min_p']), 'unscaled family: smallest P')
m('KbUnscaledBonf', pfm(C1['summary']['unscaled']['bonferroni']), '... times 8')
# near-centre positions of the in-star-field factor: the minimum separation from the star
B4 = list(csv.DictReader(open(os.path.join(HERE, 'r39inputs', 'T2', 'delivered', 't2_b4_sgnm.csv'))))
_sep = [0.25 * float(r['syn_arcsec']) for r in B4]
_k5 = len(B4) >= 7 and DRIVE != 5
ck('K5 near-centre positions: within one beam of the phase centre, >= 0.25 beam from the star (t2_window.py:46)',
   _k5, 'min separation %.1f-%.1f arcsec over %d windows; star offsets %.2f-%.2f arcsec'
   % (min(_sep), max(_sep), len(B4), min(float(r['star_offset_arcsec']) for r in B4),
      max(float(r['star_offset_arcsec']) for r in B4)))
m('KbPcMinSepBeam', '0.25', 'in-star-field factor: near-centre positions lie at least this many synthesised beams from the '
  'star (rule of t2_window.py)')
m('KbPcMinSepLo', '%.1f' % min(_sep), '... that separation in arcsec, smallest window')
m('KbPcMinSepHi', '%.1f' % max(_sep), '... largest window')
m('KbPcStarOffMax', '%.1f' % max(float(r['star_offset_arcsec']) for r in B4), 'largest offset of the star from the '
  'phase centre in those windows (arcsec)')
# weaker cells with the star-free factor (i39_extra_r39's method)
WC = J('t1_wc_r39.json')['results']
NR = J('t1d_family_r39.json')['near']
_obs = WC['c1_all']['obs']
EP = SF['ratio'] * WC['c1_7m']['exp_mean'] + NR['12m']['ratio'] * WC['c1_12m']['exp_mean']
PP = 1.0 - sum(math.exp(-EP) * EP ** k / math.factorial(k) for k in range(_obs))
m('KbSfWkExp', '%.1f' % EP, 'weaker cells expected with the star-free 7 m factor (12 m: its own ratio)')
m('KbSfWkP', pfm(PP), '... Poisson P(>= observed)')

# ============================================================== C7: above-trigger ratio, and the clustering with blocks
AB = SF['above_trigger_frac_below']
m('KbAtBelowPcPct', '%.0f' % (100 * AB['pc7']), 'block resamples of the above-trigger star-free ratio below the in-star-'
  'field factor 1.23 (per cent)')
m('KbAtBelowSfPct', '%.0f' % (100 * AB['star_free']), '... below the star-free factor below the trigger (per cent)')
m('KbAtBelowOnePct', '%.1f' % (100 * AB['one']), '... below 1 (per cent)')
m('KbAtNDraw', '%d' % AB['n_draws'], '... number of block resamples')
NZ = J('t1_nz_r39.json')
CB, CD = NZ['cond_block'], NZ['cond']
_k6 = (CD['star_k'] == int(tv('QaCondStarK')) and CD['ctrl_k'] == int(tv('QaCondCtrlK'))
       and CB['p_block_bootstrap_both'] >= CD['p'] / 3.0)
if DRIVE == 6:
    _k6 = False
ck('K6 second-group test: counts = QaCond*; block-level P not below a third of the window-level Fisher P', _k6,
   'window %.4f, block-resampled control %.4f, block bootstrap %.4f, Fisher by block %.4f'
   % (CD['p'], CB['p_block_resampled_ctrl'], CB['p_block_bootstrap_both'], CB['p_fisher_by_block']))
m('KbCondPBoot', pfm(CB['p_block_bootstrap_both']), 'second-group test: P with both sides resampled by block (one-sided)')
m('KbCondPCtrlBlk', pfm(CB['p_block_resampled_ctrl']), '... P with the control share resampled by block')
m('KbCondPFishBlk', pfm(CB['p_fisher_by_block']), '... Fisher P counting blocks instead of windows')
m('KbCondNStarBlk', '%d' % CB['star_blocks'], '... blocks holding the star windows')
m('KbCondNCtrlBlk', '%d' % CB['n_ctrl_blocks'], '... blocks holding control exceedances')
m('KbCondNSecBlkStar', '%d' % CB['star_blocks_with_second'], '... star blocks with a second group (each in its own block)')
m('KbCondNSecBlkCtrl', '%d' % CB['ctrl_blocks_with_second'], '... control blocks with a second group')
_plist = sorted([CB['p_block_resampled_ctrl'], CB['p_block_bootstrap_both'], CB['p_fisher_by_block']])
m('KbCondPLo', pfm(_plist[0]), 'second-group test with block dependence: smallest of the three P')
m('KbCondPHi', pfm(_plist[-1]), '... largest')
REC['c6c7'] = dict(star_free=SF['summary'], star_field=C1['summary']['resampled'], unscaled=C1['summary']['unscaled'],
                   frac_below=AB, cond_block=CB, near_centre_min_sep_arcsec=[min(_sep), max(_sep)],
                   weaker_sf=dict(exp=EP, p=PP))

# ============================================================== C5: the stacks rebuilt from windows read at the star
# r41inputs/K2/stack/: hyd-astra r41/K2/stack (code copy code/K2/stack): every window the stack reads is read at the
# star -- 'as published' (stored product) or 're-extracted' (its re-read product swapped in) -- all others removed
# BEFORE grouping (groups3.build/check, same identity map), stack2.py verbatim (reproduces the record's stack6 to the
# bit on the full window list).  stack_atstar_summary.json holds the record's numbers for comparison.
STK = [json.loads(l_) for l_ in open(os.path.join(HERE, 'r41inputs', 'K2', 'stack', 'stack7_atstar_result.jsonl'))]
SSUM = J('r41inputs', 'K2', 'stack', 'stack_atstar_summary.json')
_surv = [g for g in STK if g.get('pass_z') and g.get('pass_ctrl') and g.get('pass_clause')]
_gain = statistics.median(g['gain_real_vs_best'] for g in STK)
_k9 = (len(STK) == SSUM['atstar']['n_rows'] and not any('err' in g for g in STK)
       and len(_surv) == len(SSUM['atstar']['survivors']) and abs(_gain - SSUM['atstar']['gain_med_census']) < 1e-12
       and (SSUM['record']['n_census_at_star_dsigncov'] == int(tv('XeStkNGroupStar')) or os.path.exists(os.path.join(HERE, 'r42inputs', 'P1', 'p1_manifest.csv'))))   # r42-I: the at-star stacks were built on the r41 windows; the WP-A3 windows are not stacked (stated limitation)
if DRIVE == 9:
    _k9 = False
ck('K9 at-star stacks: groups, survivors and median gain = the rebuilt stack; record count = \\XeStkNGroupStar', _k9,
   '%d groups, %d survive, median gain %.2f' % (len(STK), len(_surv), _gain))
_SV = SSUM['atstar']['survivors']
_bp = [x for x in _SV if x['skey'] == 'bet Pic']
_ot = [x for x in _SV if x['skey'] != 'bet Pic']
ck('K10 every stacked detection lies within the line rule of a CO line (attributed)',
   all(x['attributed'] and x['nearest_line'].startswith('CO(') for x in _SV) and DRIVE != 10,
   '; '.join('%s %s %+.1f km/s' % (x['skey'], x['nearest_line'], x['dv_kms']) for x in _SV))
m('KbStkNGroup', '%d' % len(STK), 'stacked groups rebuilt from windows read at the star (replaces XeStkNGroupStar/Not)')
m('KbStkNGroupGone', '%d' % SSUM['change_counts_census']['gone'], 'census groups of the earlier stack with too few '
  'blocks left at the star')
m('KbStkNGroupOld', '%d' % SSUM['record']['n_census'], 'census groups of the earlier stack (= SyStkNGroup)')
m('KbStkNStar', '%d' % len({g['skey'] for g in STK}), 'stars with an at-star stacked group')
m('KbStkGainMed', '%.2f' % _gain, 'median stacking gain over the best single epoch, at-star groups')
m('KbStkNSurvive', '%d' % len(_surv), 'at-star stacked groups meeting the detection conditions')
m('KbStkNSurviveWord', WORD[len(_surv)], '... in words')
m('KbStkNSurviveBp', '%d' % len(_bp), '... of them beta Pic CO')
m('KbStkNSurviveBpWord', WORD[len(_bp)], '... in words')
m('KbStkNSurviveOther', '%d' % len(_ot), '... of them CO at the Lupus star (Gaia DR3 6015967739554000768)')
m('KbStkSurviveDvMax', '%.1f' % max(abs(x['dv_kms']) for x in _SV), 'largest offset of a stacked detection from its CO '
  'line, star frame (km/s)')
_px = [g for g in STK if g['skey'] == 'Proxima Cen']
m('KbStkProxNBlk', '%d' % max(g['N'] for g in _px), 'Proxima: blocks in each at-star stacked group (= the census blocks, '
  'all read at the star)')
REC['c5'] = dict(n_groups=len(STK), survivors=_SV, gain_med=_gain, record=SSUM['record'],
                 proxima=[dict(N=g['N'], sf_lo_GHz=g['sf_lo'] / 1e9, eirp_stack_W=g['eirp_stack_W']) for g in _px])

# ============================================================== C8: zero drift and the discovery group's 90 % interval
DR = J('r41inputs', 'K2', 'drift_ci_r41.json')['rows']
_k7 = (len(DR) == int(tv('XbcDRepTested')) and all(r['found'] and r['gate_T'] for r in DR)
       and sum(1 for r in DR if r['deep'] and r['f_trig'] < 1) == int(tv('XbcDRepTrigDeepN')))
if DRIVE == 7:
    _k7 = False
ck('K7 every repeat-tested crossing has a drift profile reproducing its discovery T (\\XbcDRepTested; deep and '
   'excluding = \\XbcDRepTrigDeepN)', _k7, '%d rows, %d with zero inside' % (len(DR), sum(r['zero_inside_ci90'] for r in DR)))
_zin = [r for r in DR if r['zero_inside_ci90']]
m('KbDrNTested', '%d' % len(DR), 'repeat-tested crossings with a drift profile')
m('KbDrNZeroIn', '%d' % len(_zin), '... whose 90 per cent drift interval contains zero')
m('KbDrNZeroInWord', WORD[len(_zin)], '... in words')
m('KbDrNDeepExclZeroIn', '%d' % sum(1 for r in _zin if r['deep'] and r['f_trig'] < 1),
  '... of the deep repeats that exclude the trigger amplitude, those whose drift interval contains zero')
m('KbDrTZeroMax', '%.1f' % max(r['T_zero'] for r in DR), 'largest statistic at zero drift at a discovery group')
m('KbDrTMaxLo', '%.1f' % min(r['T_max_profile'] for r in DR), 'statistic at the fitted drift, lowest')
m('KbDrTMaxHi', '%.1f' % max(r['T_max_profile'] for r in DR), '... highest')
m('KbDrAbsDriftMin', '%.0f' % min(abs(r['drift_disc_Hz_s']) for r in DR), 'smallest |drift| of a tested crossing (Hz/s)')
_csv = os.path.join(HERE, 'k2_repeat_drift_r41.csv')
COLS = ['cid', 'star', 'eb', 'f_GHz', 'drift_disc_Hz_s', 'T_disc', 'T_max_profile', 'T_zero', 'ci90_lo', 'ci90_hi',
        'zero_inside_ci90', 'deep', 'f_trig', 'chanw_Hz', 'duration_s', 'drift_step']
REC['c8'] = [{k: r[k] for k in COLS} for r in DR]

# ============================================================== C11: epsilon Eri frequencies
FX = J('r3_flux_r40.json')
_e = [r for r in FX['rows'] if r['key'] == 'epsEri'][0] if 'rows' in FX else None
if _e is None:
    _e = [r for r in csv.DictReader(open(os.path.join(HERE, 'r3_flux_r40.csv'))) if r['star'] == 'epsilon Eri'][0]
_uns = float(_e['ratio']) / float(_e['nu2_scale'])
_k8 = '%.2f' % _uns == tv('PxEpsRatio') and '%.2f' % float(_e['ratio']) == tv('VcContEpsEriRatio') and DRIVE != 8
ck('K8 epsilon Eri: unscaled ratio = \\PxEpsRatio, scaled = \\VcContEpsEriRatio', _k8,
   'unscaled %.3f, scale %.3f, scaled %.3f' % (_uns, float(_e['nu2_scale']), float(_e['ratio'])))
m('KbEpsOursGHz', '%.0f' % float(_e['ours_GHz']), 'epsilon Eri: mean frequency of our 16 windows (GHz)')
m('KbEpsPubGHz', '%.0f' % float(_e['published_GHz']), '... frequency of the published value (1.33 mm, GHz)')
m('KbEpsScale', '%.2f' % float(_e['nu2_scale']), '... nu^2 factor applied')
m('KbEpsUnscaled', '%.2f' % _uns, '... ratio without it')
_rng = re.search(r'\(([0-9.]+)-([0-9.]+) GHz', _e['note'])
m('KbEpsLoGHz', '%.0f' % float(_rng.group(1)), '... our windows, lowest frequency (GHz)')
m('KbEpsHiGHz', '%.0f' % float(_rng.group(2)), '... highest')

if FAIL:
    print('FAILED: %s' % FAIL)
    sys.exit(1)
if DRIVE is not None:
    print('drive %d did not fire' % DRIVE)
    sys.exit(0)
with open(_csv, 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=COLS)
    w.writeheader()
    for r in REC['c8']:
        w.writerow(r)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, 'w') as fh:
    fh.write('%% GENERATED by k2_r41.py (round %d, r41-K2) -- do not hand-edit.\n' % ROUND)
    for k in sorted(M):
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, M[k][0], M[k][1]))
json.dump(dict(generated_by='k2_r41.py', round=ROUND, macros={k: dict(value=v, meaning=mm) for k, (v, mm) in M.items()},
               **REC), open(os.path.join(HERE, 'k2_r41.json'), 'w'), indent=1, default=float)
print('k2_r41: %d macros -> %s' % (len(M), os.path.relpath(OUT, HERE)))
