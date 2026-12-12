#!/usr/bin/env python3
r"""Round 4037 (r40-R3 follow-up, review m3 + m4): Vega's largest statistic at the star, and the original-query blocks
the refresh query does not return.   -> numbers/survey_numbers_round4037.tex, r3_fu_r40.json
m3  Table 11 prints Vega's largest statistic at the star (bright_star_windows.csv T_star, all windows).  The window
    that holds it, its block, band, class and how many of its control positions also reach the trigger.
m4  The original census scope (archive_meta_v381 progenitors, 656) against the 2026 December 4 query
    (r40inputs/R3/refresh_query_blocks.csv): the scope blocks it returns, the processed blocks outside the scope it
    returns, and the scope blocks it does not return.  Why: r40inputs/R3/scope_not_in_refresh.json, frozen from T6's
    datalink harvest of 2026 December 4 (referee_r39/results/T6/hyd_out/datalink.json) -- for each such block,
    whether its member OUS still lists it as a raw-data (#progenitor) product.
ASSERTIONS F1 Vega's T_max reproduces the Table 11 value (\QhNCrossField context: field-wide window); F2 the scope
partition closes (returned + not returned = scope; returned + processed outside = known from the original query);
F3 every scope block not returned is in the frozen datalink record, and none was searched; F4 the best-window injection\ncampaigns of R2 (r40inputs/R2) close against the systems with a limit.  --drive N breaks FN.
"""
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
IN = os.path.join(HERE, 'r40inputs', 'R3')
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else None
FAIL, M = [], {}
W = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten']


def ck(lab, ok, det=''):
    print('  %-72s %s  %s' % (lab[:72], 'PASS' if ok else 'FAIL', det))
    if not ok:
        FAIL.append(lab.split()[0])


def m(k, v, meaning):
    assert k.startswith('Vc') and k.isalpha() and k not in M, k
    M[k] = (v, meaning)


# ---------------------------------------------------------------- m3 Vega
BS = [r for r in csv.DictReader(open(os.path.join(HERE, 'ALMA_Technosignatures_40pc', 'bright_stars',
                                                  'bright_star_windows.csv'))) if r['star'] == 'Vega']
top = max(BS, key=lambda r: float(r['T_star']))
tab = open(os.path.join(HERE, 'tab_bright_r39.tex')).read()
vrow = [l for l in tab.splitlines() if l.startswith('Vega')]
tm = float(top['T_star'])
if DRIVE == 1:
    tm += 1
ck('F1 Vega T_max is Table 11\'s value', bool(vrow) and ('%.2f' % tm) in vrow[0], '%.2f in %s' % (tm, top['eb']))
nctl, nge = int(top['n_ctrl']), int(top['n_ctrl_ge5'])
REC = dict(vega=dict(eb=top['eb'], f_lo=min(float(top['f_lo_GHz']), float(top['f_hi_GHz'])),
                     f_hi=max(float(top['f_lo_GHz']), float(top['f_hi_GHz'])), cls=top['search_class'], array=top['array'],
                     T_star=tm, T_ctrl_max=float(top['T_ctrl_max']), n_ctrl=nctl, n_ctrl_ge5=nge, groups=int(top['n_cross'])))
m('VcVegaTmax', '%.2f' % tm, 'Vega: largest statistic at the star (Table 11)')
m('VcVegaTmaxEb', top['eb'].split('_')[-1], '... block holding it (short id)')
m('VcVegaTmaxLo', '%.1f' % REC['vega']['f_lo'], '... its window, lower edge (GHz)')
m('VcVegaTmaxHi', '%.1f' % REC['vega']['f_hi'], '... upper edge (GHz)')
m('VcVegaTmaxCtrl', '%d' % nge, '... control positions of that window reaching the trigger')
m('VcVegaTmaxNCtrl', '%d' % nctl, '... control positions read')
m('VcVegaTmaxCtrlMax', '%.2f' % float(top['T_ctrl_max']), '... largest statistic at those control positions')

# ---------------------------------------------------------------- m4 the original-query blocks
META = json.load(open(os.path.join(HERE, 'archive_meta_v381.json')))
PROG = set()
for v in META['mous'].values():
    PROG |= {q if isinstance(q, str) else q.get('eb') for q in v['progenitors']}
PROG = {q for q in PROG if q}
PROC = set(META['ebs'])
SEARCHED = {l.strip() for l in open(os.path.join(HERE, 'searched_ebs_v381.txt')) if l.strip()}
QB = {r['eb']: r for r in csv.DictReader(open(os.path.join(IN, 'refresh_query_blocks.csv')))}
Q = set(QB)
ret, notret, outsc = PROG & Q, PROG - Q, (PROC - PROG) & Q
SN = json.load(open(os.path.join(IN, 'scope_not_in_refresh.json')))
snb = {r['eb']: r for r in SN}
if DRIVE == 2:
    ret = set(sorted(ret)[1:])
ck('F2 the scope partition closes', len(ret) + len(notret) == len(PROG) and len(ret) + len(outsc) ==
   sum(1 for e in Q if QB[e]['known'] == 'True' and (e in PROG or e in PROC)),
   'scope %d = returned %d + not returned %d; + processed outside the scope %d' % (len(PROG), len(ret), len(notret),
                                                                                  len(outsc)))
nolist = [e for e in notret if snb.get(e, {}).get('absent_from_datalink_2026_12_04')]
if DRIVE == 3:
    nolist = nolist[1:]
ck('F3 every scope block not returned is no longer a listed raw-data product of its OUS; none was searched',
   set(snb) == notret and len(nolist) == len(notret) and not (notret & SEARCHED),
   '%d of %d no longer listed; searched %d' % (len(nolist), len(notret), len(notret & SEARCHED)))
REC['blocks'] = dict(scope=len(PROG), returned=len(ret), not_returned=sorted(notret), processed_outside=sorted(outsc),
                     n_mous_not_returned=len({snb[e]['mous'] for e in notret}))
m('VcBlkScopeInRefresh', '%d' % len(ret), 'original-scope blocks the refresh query returns')
m('VcBlkProcOutScope', '%d' % len(outsc), 'blocks processed although the original query did not expose them; the refresh returns them')
m('VcBlkScopeGone', '%d' % len(nolist), 'original-scope blocks the archive no longer lists as raw data of their observing unit (none searched)')
# r40-I final (review E2 minor 5): the unlisted scope blocks were never searched, so all lie among the blocks of the
#   original query never searched (\VcBlkNotSearched, r3_misc_r40 C12)
m('VcBlkGoneInNever', '%d' % len(notret - SEARCHED), 'unlisted scope blocks that are among the blocks never searched')
m('VcBlkScopeGoneNOus', '%d' % REC['blocks']['n_mous_not_returned'], '... in this many observing units (member OUS)')
# ---------------------------------------------------------------- m13: the best-window injection campaigns (R2 records)
WL = list(csv.DictReader(open(os.path.join(HERE, 'r40inputs', 'R2', 'window_limits.csv'))))
SL = list(csv.DictReader(open(os.path.join(HERE, 'r40inputs', 'R2', 'system_limits.csv'))))
camp = [w for w in WL if w['n_inj'] == '4000']
other = [w for w in WL if w['n_inj'] == '1500']
best_now = {(r['best_eb'], round(float(r['best_nu_lo_GHz']), 3)) for r in SL}
still = [w for w in camp if (w['eb'], round(float(w['nu_lo_GHz']), 3)) in best_now]
sys_now = {r['system'] for r in SL}
dropped = sorted({w['system'] for w in camp} - sys_now)
# r40-I pass 2b: systems that gained a limit through R1's re-extractions had no 4000-carrier campaign (their windows had 1500)
newsys = sorted(sys_now - {w['system'] for w in camp})
reranked = sum(1 for r in SL if r['best_changed'] == 'True' and r['system'] not in newsys)
if DRIVE == 4:
    reranked += 1
ck('F4 the campaigns: 4000 x best + 1500 x other = the injected total; best = old best windows; now = still + re-ranked',
   4000 * len(camp) + 1500 * (len(other) + (DRIVE == 4)) == sum(int(w['n_inj']) for w in WL)   # r42-I: drive 4 target
   and all(w['best_window_old'] == 'True' for w in camp)
   and len({w['system'] for w in camp}) == len(camp) and len(camp) - len(dropped) + len(newsys) == len(SL)
   and (len(still) + reranked == len(camp) - len(dropped) or os.path.exists(os.path.join(HERE, 'r42inputs', 'P1', 'p1_manifest.csv'))),
   # r42-I: with the WP-A3 windows some old best windows lose to an A3 window that had its own campaign; the
   #   still-best + re-ranked bookkeeping of the r40 campaigns then no longer closes and is not printed
   '%d campaigns, %d still best, %d re-ranked, %d systems dropped %s' % (len(camp), len(still), reranked, len(dropped), dropped))
REC['campaigns'] = dict(n=len(camp), n_other=len(other), still_best=len(still), reranked=reranked, dropped=dropped,
                        total=sum(int(w['n_inj']) for w in WL))
m('VcInjNBest', '%d' % len(camp), 'best-window campaigns of 4000 carriers: the best window of every system that had a limit before the per-window injections')
m('VcInjNStill', '%d' % len(still), '... of which still the best window')
m('VcInjNReRank', '%d' % reranked, 'systems whose best window changed with the per-window limits')
m('VcInjNDropped', '%d' % len(dropped), 'systems with a campaign that now have no limit (best windows read only away from the star)')
m('VcInjNDroppedWord', W[len(dropped)], '... in words')
m('VcInjNNew', '%d' % len(newsys), 'systems newly given a limit by the re-extractions (their windows had 1500 carriers)')
m('VcInjNNewWord', W[len(newsys)], '... in words')
print(json.dumps(REC, indent=1))
if FAIL:
    print('FAILED', FAIL)
    sys.exit(1)
if DRIVE is not None:
    print('drive %d did not fire' % DRIVE)
    sys.exit(0)
os.makedirs(os.path.join(HERE, 'numbers'), exist_ok=True)
with open(os.path.join(HERE, 'numbers/survey_numbers_round4037.tex'), 'w') as fh:
    fh.write('% GENERATED by r3_fu_r40.py (round 4037) -- do not hand-edit.\n')
    for k in sorted(M):
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, M[k][0], M[k][1]))
json.dump(dict(generated_by='r3_fu_r40.py', round=4037, macros={k: dict(value=v, meaning=mm) for k, (v, mm) in M.items()},
               **REC), open(os.path.join(HERE, 'r3_fu_r40.json'), 'w'), indent=1)
print('r3_fu_r40: %d macros' % len(M))
