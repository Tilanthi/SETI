#!/usr/bin/env python3
r"""Round 4032 (r40-R3, C2): CROSSING COUNTS BY THE ARTICLE'S OWN DEFINITION, THE HD 14055 CROSSINGS, THE LEDGER
TOTAL, AND VEGA.   -> numbers/survey_numbers_round4032.tex, r3_c2_r40.json, r3_c2_hd14055.csv

Definitions (Section 3): a window's crossing is its largest group at the star above the trigger, so a window holds at
most one; any other group above the trigger in the same window is a weaker cell (group).
1. Bright stars (deposit bright_stars/bright_star_windows.csv, n_cross = groups at the star with T >= 5): crossings =
   windows with n_cross >= 1; weaker groups = the rest.  Field-wide windows: those in which a majority of the 512
   control positions reach the trigger (n_ctrl_ge5 > n_ctrl/2) or >= 5 % do (reported both).
2. HD 14055: every crossing toward it outside the main sample, with its block and data set -- 'searched last'
   (candidates/crossings_by_data_set.csv) and 'not exported' (refresh crossings with their response,
   r39inputs/I/r4_refresh_R.json, R >= 0.9 counted).
3. Ledger: crossings_by_data_set.csv rows by data set and 'at the star'; Table 1 crossings column (main sample at the
   star + check parts + controls + bright stars + refresh) and its sum, before and after item 1.
4. Vega: the fine window of the 90 per cent recovery power the article quotes (smallest eirp90 of Vega's Class A
   windows), its largest statistic at the star (T_star = the window maximum), hence groups >= 5 and >= 6 there; the
   window that holds the T* = 5.67 crossing; Vega's upper limit from its best window (eirp_upper_limit_W, the
   deposit's clean-threshold value), offered if the window is clean.
ASSERTIONS  K1 bright groups = the article's 65 (\QhNCrossTot if defined); K2 75 ledger rows; K3 Vega best window
EIRP90 rounds to the article's 7.2e14; K4 the T = 5.67 crossing window is unique.  --drive N breaks KN.
"""
import collections
import csv
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEP = os.environ.get('R3_DEPOSIT', os.path.join(HERE, 'ALMA_Technosignatures_40pc'))
ROUND = 4032
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else None
FAIL, M = [], {}
W = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten']


def ck(lab, ok, det=''):
    print('  %-70s %s  %s' % (lab[:70], 'PASS' if ok else 'FAIL', det))
    if not ok:
        FAIL.append(lab.split()[0])


def m(k, v, meaning):
    assert k.startswith('Vc') and k.isalpha() and k not in M, k
    M[k] = (v, meaning)


def sci(x):
    e = int(('%e' % x).split('e')[1])
    return '%.1f\\times10^{%d}' % (x / 10 ** e, e)


def tv(name):
    pat = re.compile(r'\\(?:new|renew|provide)command\{\\%s\}\{([^}]*)\}' % name)
    nd = os.path.join(HERE, 'numbers')
    for f in sorted(os.listdir(nd)) if os.path.isdir(nd) else []:
        if f.startswith('survey_numbers') and f.endswith('.tex') and '_drive' not in f:
            mm = pat.search(open(os.path.join(nd, f), errors='ignore').read())
            if mm:
                return mm.group(1)
    return None


R = lambda p: list(csv.DictReader(open(os.path.join(DEP, p))))  # noqa: E731
# ---------------------------------------------------------------- 1. bright stars
BS = R('bright_stars/bright_star_windows.csv')
win = [r for r in BS if int(r['n_cross'] or 0) > 0]
groups = sum(int(r['n_cross']) for r in win)
if DRIVE == 1:
    groups += 1
ck('K1 bright-star groups = the article\'s 65', groups == 65, '%d groups in %d windows' % (groups, len(win)))
field_major = [r for r in win if int(r['n_ctrl_ge5']) > int(r['n_ctrl']) / 2]
field_5pc = [r for r in win if int(r['n_ctrl_ge5']) >= 0.05 * int(r['n_ctrl'])]
bright = dict(windows_with_groups=[dict(star=r['star'], eb=r['eb'], f_lo=float(r['f_lo_GHz']), f_hi=float(r['f_hi_GHz']),
                                        cls=r['search_class'], T_star=float(r['T_star']), T_ctrl_max=float(r['T_ctrl_max']),
                                        n_ctrl_ge5=int(r['n_ctrl_ge5']), groups=int(r['n_cross'])) for r in win],
              crossings=len(win), weaker_groups=groups - len(win), groups=groups)
# ---------------------------------------------------------------- 2. HD 14055 + ledger
CX = R('candidates/crossings_by_data_set.csv')
if DRIVE == 2:
    CX = CX[1:]
# r40-I pass 2b: + the rows of crossings found only by reading a window again at the star (stored-search columns empty)
import re as _re
_ym = _re.search(r'\\newcommand\{\\YeNCrossAll\}\{(\d+)\}', open(os.path.join(HERE, 'numbers/survey_numbers_round3750.tex')).read())
_ye = int(_ym.group(1)) if _ym else len(json.load(open(os.path.join(HERE, 'ye_r37.json'))).get('crossings_by_data_set', [])) if os.path.exists(os.path.join(HERE, 'ye_r37.json')) else 75
_nn = sum(1 for r in CX if r['window_use'] == 're-extracted' and r['calibration'] == '')
ck('K2 the crossing ledger = the stored crossings (YeNCrossAll) + those found only in re-read windows', len(CX) == _ye + _nn and DRIVE != 2, '%d = %d + %d' % (len(CX), _ye, _nn))
by = collections.Counter(r['data_set'] for r in CX)
main_at = sum(1 for r in CX if r['data_set'] == 'main sample' and r['at_star'] == '1')
main_at_un = sum(1 for r in CX if r['data_set'] == 'main sample' and r['at_star'] == '1' and r['attributed'] == '0')
R4 = json.load(open(os.path.join(HERE, 'r39inputs', 'I', 'r4_refresh_R.json')))
ref_keep = [x for x in R4 if x['R'] >= 0.9]
hd = [dict(block=r['eb'], data_set=r['data_set'], nu_topo_GHz=float(r['nu_topo_GHz']), T=float(r['T_star']),
           attributed=r['attributed'] == '1') for r in CX if r['name_in_article'] == 'HD 14055' and r['data_set'] == 'searched last']
hd += [dict(block=x['eb'], data_set='not exported (refresh)', nu_topo_GHz=x['nu_GHz'], T=None, R=x['R'], attributed=False)
       for x in R4 if 'X117d38c' in x['eb']]
hd_last = [x for x in hd if x['data_set'] == 'searched last']
hd_ref = [x for x in hd if x['data_set'].startswith('not exported')]
ck('K2b HD 14055: two crossings searched last and two not exported, in four different blocks',
   len(hd_last) == 2 and len(hd_ref) == 2 and len({x['block'] for x in hd}) == 4, '%s' % [(x['block'][-14:], x['data_set']) for x in hd])
with open(os.path.join(HERE, 'r3_c2_hd14055.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=['block', 'data_set', 'nu_topo_GHz', 'T', 'R', 'attributed'])
    w.writeheader()
    for x in hd:
        w.writerow({k: x.get(k, '') for k in w.fieldnames})
tab1_old = dict(main=main_at, reserved=by['reserved'], later=by['later archival'], last=by['searched last'],
                control=by['control beyond 40 pc'], bright=groups, refresh=len(ref_keep))
tab1_new = dict(tab1_old, bright=len(win))
ledger = dict(rows=len(CX), by_set=dict(by), main_at_star=main_at, main_at_star_unattributed=main_at_un,
              main_not_at_star=by['main sample'] - main_at,
              table1_sum_old=sum(tab1_old.values()), table1_sum_new=sum(tab1_new.values()),
              reconcile_new='%d = %d (ledger) - %d (main sample, not read at the star) + %d (bright-star crossings) + %d '
                            '(refresh)' % (sum(tab1_new.values()), len(CX), by['main sample'] - main_at, len(win),
                                           len(ref_keep)))
assert ledger['table1_sum_new'] == len(CX) - ledger['main_not_at_star'] + len(win) + len(ref_keep)
# ---------------------------------------------------------------- 4. Vega
VA = [r for r in BS if r['star'] == 'Vega' and r['search_class'] == 'A']
best = min(VA, key=lambda r: float(r['eirp90_W']))
ck('K3 Vega best fine window EIRP90 = the article\'s 7.2e14 W', '%.1e' % float(best['eirp90_W']) == '7.2e+14' and DRIVE != 3,
   '%s %.3g' % (best['eb'], float(best['eirp90_W'])))
x567 = [r for r in VA if abs(float(r['T_star']) - 5.67) < 0.005 and int(r['n_cross']) > 0]
if DRIVE == 4:
    x567 = x567 * 2
ck('K4 one window holds the T = 5.67 crossing', len(x567) == 1, '%s' % [r['eb'] for r in x567])
tb = float(best['T_star'])
vega = dict(best_eb=best['eb'], best_band=[float(best['f_lo_GHz']), float(best['f_hi_GHz'])], best_T_star_max=tb,
            groups_ge5_at_star=int(best['n_cross']), groups_ge6_at_star=0 if tb < 6 else None,
            best_eirp90=float(best['eirp90_W']), best_ul=float(best['eirp_upper_limit_W']),
            ul_over_eirp90=float(best['eirp_upper_limit_W']) / float(best['eirp90_W']),
            best_ctrl_ge5=int(best['n_ctrl_ge5']), best_T_ctrl_max=float(best['T_ctrl_max']),
            x567_eb=x567[0]['eb'], x567_band=[float(x567[0]['f_lo_GHz']), float(x567[0]['f_hi_GHz'])],
            x567_groups=int(x567[0]['n_cross']), x567_same_as_best=x567[0]['eb'] == best['eb'],
            n_fine=len(VA), n_fine_with_group=sum(1 for r in VA if int(r['n_cross']) > 0),
            fine_max_T=max(float(r['T_star']) for r in VA))
REC = dict(bright=bright, field_major=[r['eb'] for r in field_major], field_5pc=[r['eb'] for r in field_5pc],
           hd14055=hd, ledger=ledger, table1_crossings_old=tab1_old, table1_crossings_new=tab1_new, vega=vega)
print(json.dumps(REC, indent=1, default=str))
if FAIL:
    print('FAILED', FAIL)
    sys.exit(1)
if DRIVE is not None:
    print('drive %d did not fire' % DRIVE)
    sys.exit(0)
m('VcBrCross', '%d' % len(win), 'bright stars: crossings, one per window (all unattributed)')
m('VcBrCrossWord', W[len(win)], '... in words')
m('VcBrWeak', '%d' % (groups - len(win)), 'bright stars: weaker groups at the star in those windows')
m('VcBrGroups', '%d' % groups, 'bright stars: all groups at the star above the trigger')
m('VcBrFieldWeak', '%d' % sum(int(r['n_cross']) - 1 for r in field_major),
  'weaker groups in the window where most control positions cross too')
m('VcLedgerRows', '%d' % len(CX), 'crossings in the deposited ledger (crossings_by_data_set.csv)')
m('VcLedgerMainNotStar', '%d' % ledger['main_not_at_star'], 'main-sample crossings in the ledger not read at the star')
m('VcTabOneSum', '%d' % ledger['table1_sum_new'], 'sum of the crossings column of Table 1 (one crossing per window)')
m('VcTabOneSumOld', '%d' % ledger['table1_sum_old'], 'the same sum with the bright-star groups (as printed in v4.39)')
m('VcHdLastA', hd_last[0]['block'].split('_')[-1], 'HD 14055 crossing searched last: block 1 (short id)')
m('VcHdLastB', hd_last[1]['block'].split('_')[-1], '... block 2')
m('VcHdRefA', hd_ref[0]['block'].split('_')[-1], 'HD 14055 crossing not exported: block 1 (short id)')
m('VcHdRefB', hd_ref[1]['block'].split('_')[-1], '... block 2')
m('VcVegaBestEb', best['eb'].split('_')[-1], 'Vega best fine window: block (short id)')
m('VcVegaBestTmax', '%.2f' % tb, 'Vega best fine window: largest statistic at the star')
m('VcVegaBestCtrlMax', '%.2f' % float(best['T_ctrl_max']), '... largest at the control positions')
m('VcVegaUL', sci(float(best['eirp_upper_limit_W'])), 'Vega upper limit (W) from its best fine window, at T >= 6')
m('VcVegaXEb', x567[0]['eb'].split('_')[-1], 'block whose fine window holds the T = 5.67 crossing (short id)')
m('VcVegaFineN', '%d' % len(VA), 'Vega fine windows')
m('VcVegaFineMaxT', '%.2f' % vega['fine_max_T'], 'largest statistic at Vega in any fine window')
os.makedirs(os.path.join(HERE, 'numbers'), exist_ok=True)
with open(os.path.join(HERE, 'numbers/survey_numbers_round4032.tex'), 'w') as fh:
    fh.write('%% GENERATED by r3_c2_r40.py (round %d) -- do not hand-edit.\n' % ROUND)
    for k in sorted(M):
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, M[k][0], M[k][1]))
json.dump(dict(generated_by='r3_c2_r40.py', round=ROUND, macros={k: dict(value=v, meaning=mm) for k, (v, mm) in M.items()},
               **REC), open(os.path.join(HERE, 'r3_c2_r40.json'), 'w'), indent=1, default=str)
print('r3_c2_r40: %d macros' % len(M))
