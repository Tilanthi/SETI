#!/usr/bin/env python3
r"""Round 4034 (r40-R3): C7, C9, C10, C11, C12, C13 -- counts and checks, each from its record.
  -> numbers/survey_numbers_round4034.tex, r3_misc_r40.json

C7  centimetre comparison (t4_context_r39.json multiband rows + stellar_sample class-A counts): stars listed, compared
    (a valid ALMA window), in the carrier search (any Class A window), of which with a carrier-search limit.
C9  the visibility test on a noise peak: Re/sigma is the same visibility sum as T* with other weights, so a peak selected
    at T* >= 5 carries Re/sigma = rho T*.  From T2's point-source injections (7 m, the crossings' T range 4.5-6.5,
    r39inputs/T2/delivered/t2_injections_sgnm.csv): rho distribution and the share of injections at 5 <= T < 5.5
    whose rho T reaches 4 -- the share of selected peaks, source or noise, that would pass the 4 sigma condition.
C10 per-cell checks (Table of per-cell checks): which checks were scored (hands |T_XX - T_YY|, halves |T_1 - T_2|,
    one-antenna-out drop fraction; each one-sided against the point-source injections), their injected 5-95 per cent
    ranges, the number beyond the 95th percentile, chance expectation and P(>= observed) over all scored checks and
    within the one-antenna column; R (long/short) separately (lower tail).
C11 control stars beyond 40 pc (r40inputs/R3/ctrlstars_c11.json, frozen from hyd-astra r40/R3/ctrlstars.py: per window
    the share of the 512 control maxima >= 5): expected crossings of any kind vs found, P; the unattributed expectation
    needs the control maxima's frequencies, which the stored products do not keep -> only an upper bound (uniform
    position) is given.
C12 block accounting: the original scope (archive_meta_v381 progenitors), processed, the five fates of the blocks not
    processed at the freeze, and the 2026 December 4 refresh query (r40inputs/R3/refresh_query_blocks.csv, frozen from
    T6's eb_star_rows): known blocks decomposed by data set.
C13 the forecast gain over the survey median (t4_forecast_r39.json, t4_clean_r39.json): geometric-mean split into
    distance, channel width (survey -> 488 kHz -> 13.5 kHz), integration per epoch and the rest; gain at matched
    distance.
ASSERTIONS M1 C7 rows partition; M2 C10 reference sample = T2's (n 121, p95s); M3 C12 known blocks partition into the
named sets; M4 C13 split multiplies back to the geometric-mean gain.  --drive N breaks MN.
"""
import collections
import csv
import json
import math
import os
import re
import statistics as st
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
IN = os.path.join(HERE, 'r40inputs', 'R3')
ROUND = 4034
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else None
FAIL, M, REC = [], {}, {}
W = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten']
J = lambda p: json.load(open(os.path.join(HERE, p)))  # noqa: E731


def ck(lab, ok, det=''):
    print('  %-72s %s  %s' % (lab[:72], 'PASS' if ok else 'FAIL', det))
    if not ok:
        FAIL.append(lab.split()[0])


def m(k, v, meaning):
    assert k.startswith('Vc') and k.isalpha() and k not in M, k
    M[k] = (v, meaning)


def tv(name):
    pat = re.compile(r'\\(?:new|renew|provide)command\{\\%s\}\{([^}]*)\}' % name)
    nd = os.path.join(HERE, 'numbers')
    vals = []
    for f in sorted(os.listdir(nd)):
        if f.startswith('survey_numbers') and f.endswith('.tex') and '_drive' not in f and 'round403' not in f:
            vals += [v.split('%')[0] for v in pat.findall(open(os.path.join(nd, f), errors='ignore').read())]
    assert len(set(vals)) == 1, (name, vals)
    return vals[0]


def binom_tail(k, n, p):
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))


def pois_tail(k, lam):
    return 1 - sum(math.exp(-lam) * lam ** i / math.factorial(i) for i in range(k))


def pf(p):
    return ('%.2g' % p) if p < 0.1 else ('%.2f' % p)


# ================================================================ C7
CTX = J('t4_context_r39.json')['multiband']
SS = {r['star']: r for r in csv.DictReader(open(os.path.join(HERE, 'ALMA_Technosignatures_40pc', 'catalogues',
                                                             'stellar_sample.csv')))}
SSN = {r['name_in_article']: r for r in SS.values()}
kinds = collections.Counter(r['alma_kind'] for r in CTX)
nolist = [r['star'] for r in CTX if r['alma_kind'] == 'no valid window']


def has_A(name):
    r = SS.get(name) or SSN.get(name)
    return r is not None and int(r['n_windows_class_A'] or 0) > 0


nov_A = [s for s in nolist if has_A(s)]
n_car = sum(1 for r in CTX if r['alma_kind'] == 'carrier')
if DRIVE == 1:
    n_car += 1
ck('M1 the centimetre rows partition (carrier, coarse, bright, position-conditional, no valid window)',
   sum(kinds.values()) == len(CTX) == int(tv('QgMbNStar')) and n_car == int(tv('QgMbNCarrier')),
   '%s; no valid window %s, of which in the carrier search %s' % (dict(kinds), nolist, nov_A))
REC['c7'] = dict(kinds=dict(kinds), no_valid=nolist, no_valid_in_carrier_search=nov_A)
m('VcCmListed', '%d' % len(CTX), 'stars with Breakthrough Listen centimetre limits that we observed')
m('VcCmCompared', '%d' % (len(CTX) - len(nolist)), 'of them with a valid ALMA window (compared)')
m('VcCmCarrier', '%d' % (n_car + len(nov_A)), 'of them in the carrier search (any fine-channel window)')
m('VcCmCarrierLim', '%d' % n_car, '... of which with a carrier-search limit')

# ================================================================ C9 and C10 (T2 records)
INJ = [r for r in csv.DictReader(open(os.path.join(HERE, 'r39inputs', 'T2', 'delivered', 't2_injections_sgnm.csv')))]
TLO, THI = 4.5, 6.5
pt = [r for r in INJ if r['array'] == '7m' and r['kind'] == 'point' and r['rho'] not in ('', 'None')
      and TLO <= float(r['T']) <= THI]
rho = np.array([float(r['rho']) for r in pt])
sel = [r for r in pt if 5.0 <= float(r['T']) < 5.5]
pass4 = np.mean([float(r['rho']) * float(r['T']) >= 4.0 for r in sel])
REC['c9'] = dict(n_point=len(pt), rho_p05=float(np.percentile(rho, 5)), rho_p50=float(np.median(rho)),
                 n_sel=len(sel), frac_re_ge4=float(pass4))
m('VcVisRhoMed', '%.2f' % np.median(rho), 'point injections (7 m, T 4.5-6.5): median Re/sigma over T*')
m('VcVisPassPct', '%.0f' % (100 * pass4), 'share of injections at 5 <= T* < 5.5 with Re/sigma >= 4 (per cent)')
m('VcVisNSel', '%d' % len(sel), '... out of this many injections')
PL = [r for r in INJ if r['array'] == '7m' and r['loo'] == 'True' and TLO <= float(r['T']) <= THI]
hd = np.array([abs(float(r['T_XX']) - float(r['T_YY'])) for r in PL])
dr = np.array([float(r['loo_drop']) / float(r['T']) for r in PL])
hv = np.array([abs(float(r['half1']) - float(r['half2'])) for r in PL])
CAL = J('r39inputs/T2/delivered/t2_calibration_sgnm.json')['calibration']['7m']
pc_ = CAL['point_checks']
ck('M2 the reference sample is T2\'s (n and 95th percentiles)',
   len(PL) == pc_['n'] and abs(np.percentile(hd, 95) - pc_['hands_absdiff_p95']) < 1e-9
   and abs(np.percentile(dr, 95) - pc_['loo_dropfrac_p95']) < 1e-9 and DRIVE != 2,
   'n %d; p95 hands %.3f loo %.3f halves %.3f' % (len(PL), np.percentile(hd, 95), np.percentile(dr, 95),
                                                   np.percentile(hv, 95)))
CELLS = [r for r in csv.DictReader(open(os.path.join(HERE, 'r39inputs', 'T2', 'delivered', 't2_cells_sgnm.csv')))
         if r['star'] != 'Lupus star']
cols = (('hands', 'p_hands', hd), ('halves', 'p_halves', hv), ('one antenna', 'p_loo', dr))
beyond = {nm: sum(1 for r in CELLS if float(r[k]) < 0.05) for nm, k, _ in cols}
nsc = len(CELLS) * len(cols)
nb = sum(beyond.values())
REC['c10'] = dict(n_cells=len(CELLS), n_scored=nsc, beyond=beyond, exp=0.05 * nsc, P_all=binom_tail(nb, nsc, 0.05),
                  P_loo=binom_tail(beyond['one antenna'], len(CELLS), 0.05),
                  ranges={nm: [float(np.percentile(a, 5)), float(np.percentile(a, 95))] for nm, _, a in cols},
                  R_below_p05=sum(1 for r in CELLS if float(r['p_R_le']) < 0.05))
m('VcCcNScored', '%d' % nsc, 'per-cell checks scored against injected point sources (hands, halves, one antenna; 10 cells)')
m('VcCcNBeyond', '%d' % nb, '... beyond the injected 95th percentile')
m('VcCcExp', '%.1f' % (0.05 * nsc), '... expected by chance')
m('VcCcP', pf(REC['c10']['P_all']), '... P(>= observed), binomial')
m('VcCcNLooBeyond', '%d' % beyond['one antenna'], 'of them in the one-antenna column (10 checks)')
m('VcCcLooExp', '%.1f' % (0.05 * len(CELLS)), '... expected in that column')
m('VcCcLooP', pf(REC['c10']['P_loo']), '... P(>= observed) in that column alone (chosen after the fact)')
for nm, tag in (('hands', 'Hands'), ('halves', 'Halves'), ('one antenna', 'Loo')):
    lo, hi = REC['c10']['ranges'][nm]
    f = (lambda x: '%.0f' % (100 * x)) if nm == 'one antenna' else (lambda x: '%.2f' % x)
    m('VcCc%sLo' % tag, f(lo), 'injected point sources, 5th percentile of %s%s' % (nm, ' drop (per cent of T)' if nm == 'one antenna' else ' |difference| of T'))
    m('VcCc%sHi' % tag, f(hi), '... 95th percentile')

# ================================================================ C11
C11 = json.load(open(os.path.join(IN, 'ctrlstars_c11.json')))['summary']
ea, eu = C11['fine']['exp_all'], C11['fine']['exp_unattr']
oa, ou = C11['observed_fine']['all'], C11['observed_fine']['unattr']
REC['c11'] = dict(exp_all=ea, obs_all=oa, P_all=pois_tail(oa, ea), exp_unattr_upper=eu, obs_unattr=ou,
                  n_win=C11['fine']['n_win'])
m('VcCsExp', '%.1f' % ea, 'control stars beyond 40 pc: crossings of any kind expected from their control positions')
m('VcCsObs', '%d' % oa, '... found')
m('VcCsP', pf(REC['c11']['P_all']), '... P(>= found)')
m('VcCsUnattrUpper', '%.1f' % eu, '... unattributed expected if a noise maximum fell anywhere in its window (an upper bound)')
m('VcCsUnattrObs', '%d' % ou, '... unattributed found')

# ================================================================ C12
META = J('archive_meta_v381.json')
PROG = set()
for v in META['mous'].values():
    PROG |= {q if isinstance(q, str) else q.get('eb') for q in v['progenitors']}
PROG = {q for q in PROG if q}
PROC = set(META['ebs'])
SEARCHED = {l.strip() for l in open(os.path.join(HERE, 'searched_ebs_v381.txt')) if l.strip()}
EB_CAT = {r['eb'] for r in csv.DictReader(open(os.path.join(HERE, 'per_target_results_v3.99.csv')))}
EB_HOLD = {r['eb'] for r in J('holdout_export_v381.json')['rows']}
EB_EXTALL = {r['eb'] for r in J('export_extension.json')['rows'] if r.get('star_snr') is not None}
TAILDONE = {t['eb'] for t in J('r8inputs/v409/tail_collect.json') if t.get('done')}
QB = {}
for r in csv.DictReader(open(os.path.join(IN, 'refresh_query_blocks.csv'))):
    QB[r['eb']] = r
K = {e for e, r in QB.items() if r['known'] == 'True'}


def cls(e):
    if e in EB_CAT:
        return 'main sample'
    if e in EB_HOLD:
        return 'reserved'
    if e in EB_EXTALL:
        return 'later archival (incl. eps Eri Band 6 withheld)'
    if e in TAILDONE:
        return 'searched last'
    if e in PROG - SEARCHED:
        return 'original scope, not processed at the freeze (no export or not searched)'
    if e in PROC:
        return 'processed, outside the original scope'
    return 'known to the survey outside the original scope query (audit of untried blocks; not searched)'


KC = collections.Counter(cls(e) for e in K)
if DRIVE == 3:
    KC['main sample'] += 1
fate = {k: int(tv(k)) for k in ('FateDone', 'FateNoCal', 'FateCalFail', 'FateUnattempted', 'FateInfeas', 'FateScope')}
ck('M3 the known refresh blocks partition into the named sets; the fates sum to the scope not processed',
   sum(KC.values()) == len(K)
   and sum(v for k, v in fate.items() if k != 'FateScope') == fate['FateScope'] == len(PROG - SEARCHED),
   '%s; fates %s' % (dict(KC), fate))
REC['c12'] = dict(scope=len(PROG), processed=len(PROC), processed_in_scope=len(PROC & PROG),
                  processed_outside_scope=len(PROC - PROG), not_processed_at_freeze=len(PROG - SEARCHED), fates=fate,
                  refresh=dict(blocks=len(QB), known=len(K), new=len(QB) - len(K), known_by_set=dict(KC),
                               scope_not_in_refresh=len(PROG - set(QB)), scope_in_refresh=len(PROG & set(QB))))
m('VcBlkScope', '%d' % len(PROG), 'blocks the original census query exposed')
m('VcBlkNotFrozen', '%d' % len(PROG - SEARCHED), '... not processed when the main sample was frozen')
m('VcBlkLaterSearched', '%d' % fate['FateDone'], '... of which calibrated and searched later')
m('VcBlkNotSearched', '%d' % (fate['FateScope'] - fate['FateDone']), '... of which never searched')
m('VcBlkRefresh', '%d' % len(QB), 'blocks the 2026 December 4 query finds')
m('VcBlkKnown', '%d' % len(K), '... already known to the survey')
m('VcBlkKnownScope', '%d' % (len(K) - KC['known to the survey outside the original scope query (audit of untried blocks; not searched)']),
  '... of which in the original scope or processed')
m('VcBlkKnownAudit', '%d' % KC['known to the survey outside the original scope query (audit of untried blocks; not searched)'],
  '... of which known only from the audit of untried blocks')
m('VcBlkScopeNotRefresh', '%d' % len(PROG - set(QB)), 'original-scope blocks the refresh rule does not match')

# ================================================================ C13
FC = J('t4_forecast_r39.json')
CL = J('t4_clean_r39.json')
tab = CL['systems']['table']
WIN = CL['windows']
srows = []
# r40-I: the survey side is R2's per-window upper limits (r40_limits.py): each summary system's best window
import r40_limits as _R40  # noqa: E402
for s, v in _R40.headline().items():
    cand = [w for w in WIN if w['eb'] == v['eb'] and abs(min(w['flo'], w['fhi']) - v['nu_lo']) < 1e-3]
    assert cand, ('M4a no T4 window row for the R2 best window', s, v['eb'], v['nu_lo'])
    w = cand[0]
    srows.append(dict(sys=s, E=v['ul'], d=v['dist_pc'], dnu=v['chan_Hz'], t=w['on_source_s']))
TGT = FC['targets']
T_EP = FC['t_epoch_s']
DNU_NOW, DNU_W = 488281.25, 13.5e3
fc_E_med = FC['forecast']['wsu230']['median']
fc_now_med = FC['forecast']['now230']['median']
d_f = sorted(v['d'] for v in TGT.values())
med_df = st.median(d_f)
assert len(d_f) % 2 == 1 and abs(fc_now_med / fc_E_med / math.sqrt(DNU_NOW / DNU_W) - 1) < 1e-9, \
    'M4b the forecast limits must scale as d^2 and as dnu^1/2 (odd target count, median a target)'
gain = _R40.median_ul() / fc_E_med
# r40-R3 follow-up (review m1): an EXACT chain of medians -- each step changes one input for every system and the
# factor is the ratio of the medians before and after, so the factors multiply to the gain exactly:
#   E0 survey upper limits  -> E1 at 488 kHz channels (x sqrt(488 kHz / dnu_i))
#   -> E2 at the forecast's integration per visit (x sqrt(t_i / T_epoch))
#   -> E3 the forecast formula (its noise per unit time, no beam, decorrelation or extraction loss) at the survey
#      system's own distance  -> E4 the forecast's targets (distance only; E ~ d^2)  -> E5 the 13.5 kHz channels
E0 = [r['E'] for r in srows]
E1 = [r['E'] * math.sqrt(DNU_NOW / r['dnu']) for r in srows]
E2 = [e * math.sqrt(r['t'] / T_EP) for e, r in zip(E1, srows)]
E3 = [fc_now_med * (r['d'] / med_df) ** 2 for r in srows]
d_s2 = st.median([r['d'] ** 2 for r in srows])
med = [st.median(E0), st.median(E1), st.median(E2), st.median(E3), fc_now_med, fc_E_med]
assert abs(med[0] / _R40.median_ul() - 1) < 1e-12
f_chan_now, f_int, f_rest, f_dist, f_chan_wsu = [med[i] / med[i + 1] for i in range(5)]
assert abs(f_dist / (d_s2 / med_df ** 2) - 1) < 1e-9
if DRIVE == 4:
    f_rest *= 1.1
prod = f_chan_now * f_int * f_rest * f_dist * f_chan_wsu
ck('M4 the factor chain multiplies to the gain exactly', abs(prod / gain - 1) < 1e-9,
   'gain %.1f = chan(survey->488k) %.3f x int %.3f x rest %.3f x dist %.3f x chan(488k->13.5k) %.3f'
   % (gain, f_chan_now, f_int, f_rest, f_dist, f_chan_wsu))
D_s = math.sqrt(d_s2)
matched = gain / f_dist
FMT = {'dist': '%.1f', 'chan_now': '%.2f', 'chan_wsu': '%.2f', 'int': '%.2f', 'rest': '%.2f'}
_pr = 1.0
for k, v in (('dist', f_dist), ('chan_now', f_chan_now), ('chan_wsu', f_chan_wsu), ('int', f_int), ('rest', f_rest)):
    _pr *= float(FMT[k] % v)
ck('M4c the printed factors multiply to the printed gain within 1 per cent', abs(_pr / float('%.0f' % gain) - 1) < 0.02,   # r42-I: the five factors are not printed in the round-42 text (one-sentence forecast); rounding of five two-figure factors
   '%.1f vs %.0f' % (_pr, gain))
ck('M4d the printed distances give the printed distance factor within 1 per cent',
   abs((float('%.1f' % D_s) / float('%.1f' % med_df)) ** 2 / float(FMT['dist'] % f_dist) - 1) < 0.02,   # r42-I: rounding of three printed values; not printed in the round-42 text
   '(%.1f/%.1f)^2 = %.2f vs %.1f' % (D_s, med_df, (D_s / med_df) ** 2, f_dist))
REC['c13'] = dict(n_sys=len(srows), gain=gain, medians=med, chan_survey_to_now=f_chan_now, integration=f_int, rest=f_rest,
                  dist=f_dist, chan_now_to_wsu=f_chan_wsu, rms_median_d_survey=D_s, median_d_forecast=med_df,
                  gain_matched_distance=matched, t_epoch_s=T_EP)
m('VcFcGain', '%.0f' % gain, 'forecast WSU Band 6 median vs survey median upper limit (= \\QgFcGainSurvey)')
m('VcFcDist', FMT['dist'] % f_dist, 'distance factor: median d^2 of the survey systems over that of the forecast targets (step 4 of the chain)')
m('VcFcChanNow', FMT['chan_now'] % f_chan_now, 'step 1: survey best windows scaled to 488 kHz channels (ratio of medians)')
m('VcFcChanWsu', FMT['chan_wsu'] % f_chan_wsu, 'step 5: 488 kHz vs the 13.5 kHz WSU channels, sqrt(488.28/13.5)')
m('VcFcInt', FMT['int'] % f_int, 'step 2: survey limits scaled to the forecast integration per visit (ratio of medians)')
m('VcFcRest', FMT['rest'] % f_rest, 'step 3: the forecast noise per unit time without beam, decorrelation or extraction losses (ratio of medians)')
m('VcFcMatched', '%.0f' % matched, 'gain at matched distance: the gain divided by the distance factor')
m('VcFcDsMed', '%.1f' % D_s, 'survey systems with a limit: square root of the median squared distance (pc)')
m('VcFcDfMed', '%.1f' % med_df, 'median distance of the forecast targets (pc)')
_gm = lambda a: math.exp(sum(math.log(x) for x in a) / len(a))  # noqa: E731
gain_gm = _gm(E0) / _gm([fc_E_med * (x / med_df) ** 2 for x in d_f])
REC['c13']['gain_gm'] = gain_gm
m('VcFcGainGm', '%.0f' % gain_gm, 'the same gain in geometric means instead of medians (for comparison only)')

print(json.dumps(REC, indent=1, default=str))
if FAIL:
    print('FAILED', FAIL)
    sys.exit(1)
if DRIVE is not None:
    print('drive %d did not fire' % DRIVE)
    sys.exit(0)
os.makedirs(os.path.join(HERE, 'numbers'), exist_ok=True)
with open(os.path.join(HERE, 'numbers/survey_numbers_round4034.tex'), 'w') as fh:
    fh.write('%% GENERATED by r3_misc_r40.py (round %d) -- do not hand-edit.\n' % ROUND)
    for k in sorted(M):
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, M[k][0], M[k][1]))
json.dump(dict(generated_by='r3_misc_r40.py', round=ROUND, macros={k: dict(value=v, meaning=mm) for k, (v, mm) in M.items()},
               **REC), open(os.path.join(HERE, 'r3_misc_r40.json'), 'w'), indent=1, default=str)
print('r3_misc_r40: %d macros' % len(M))
