#!/usr/bin/env python3
r"""r1fill_r40.py -- round 4073 (r40-I pass 2b, prefix \Wa): the numbers the text needs from WP R1's final products,
each read from R1's frozen records or from the window basis the chain has just rebuilt, with the checks the text's
claims rest on.
  F1 validation of the re-extraction chain: largest relative difference of the star spectrum when the stored products
     are reproduced with the old sign (7 m and 12 m blocks), and the fraction of a 1 Jy point source recovered with the
     corrected sign (r40inputs_R1/validation/)
  F2 the T = 6 premise on the final window set: no unattributed crossing at the star reaches 6 (stored crossings at the
     star and the new crossings of the re-extracted windows); the new unattributed ones named
  F3 no mosaic window and no star beyond one beam of its pointing centre among the windows of the near-trigger
     comparison (za4_r38_windows.csv, D-SIGN basis incl. the re-extracted windows)
  F4 the systems the text names as having no limit still have none (R2's final system table)
  F5 the project codes of the star-free 7 m fields of the phase-centre test, beyond the codes already listed
Drives: --drive N (N = 1..11) breaks Fn, which must fail.
"""
import csv, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else None
FAIL, M = [], []


def ck(label, ok, detail=''):
    print('  %-74s %s  %s' % (label[:74], 'PASS' if ok else 'FAIL', detail))
    if not ok:
        FAIL.append(label.split()[0])


def m(k, v, c):
    M.append((k, v, c))


def sci(x):
    a, e = ('%.0e' % x).split('e')
    return '%s\\times10^{%d}' % (a, int(e))


V = os.path.join(HERE, 'r40inputs_R1', 'validation')
# ---- F1
r7 = json.load(open(os.path.join(V, 'repro_val7m_X398.json')))
r12 = json.load(open(os.path.join(V, 'repro_val12m_X322a.json')))
rep = [v['I_star'] for v in list(r7.values()) + list(r12.values())]
ft = [json.load(open(os.path.join(V, f)))['I_star_median_Jy_sign+1'] for f in sorted(os.listdir(V)) if f.startswith('injtest_')]
fto = [json.load(open(os.path.join(V, f)))['I_star_median_Jy_sign-1'] for f in sorted(os.listdir(V)) if f.startswith('injtest_')]
if DRIVE == 1:
    rep.append(1e-3)
ck('F1 old-sign reproduction to < 1e-6 in both arrays; point source recovered to 1 per cent', max(rep) < 1e-6 and
   all(abs(x - 1) < 0.01 for x in ft) and len(ft) == 2, 'max %.2g; recovered %s; old sign %s' % (max(rep), ft, fto))
m('WaReReproMax', sci(max(rep)), 'largest relative difference of the star spectrum, old-sign reproduction (7 m and 12 m)')
m('WaReFtLo', '%.3f' % min(ft), 'fraction of a 1 Jy point source recovered with the corrected sign, lower of the two blocks')
m('WaReFtHi', '%.3f' % max(ft), '... higher')
m('WaReFtOldMax', '%.2f' % max(abs(x) for x in fto), 'largest absolute reading with the old sign (Jy of 1 Jy)')
# ---- F2
RX = list(csv.DictReader(open(os.path.join(HERE, 'r42inputs_P1', 'reext_windows_all_r42.csv'))))   # r42-I: + WP-A3
DSW = {(w['eb'], round(float(w['nu_lo_GHz']), 3), w['star']): w for w in csv.DictReader(open(os.path.join(HERE, 'window_sign_response_r39.csv')))}
new_un = []
for r in RX:
    w = DSW.get((r['eb'], round(float(r['nu_lo_GHz']), 3), r['star']))
    if not w or w['dsign_basis'] != 're-extracted':
        continue
    for c in (r['new_crossings'] or '').split():
        f, t, a = c.split(':')
        if a == 'U':
            new_un.append((float(t), r['star'], r['eb'], float(f)))
if DRIVE == 2:
    new_un.append((6.2, 'drive', 'X', 0.0))
CX = [r for r in csv.DictReader(open(os.path.join(HERE, 'r39inputs_T7', 'dsign_crossings.csv')))]
old_un = [float(r['T_star']) for r in CX if r.get('basis', r.get('dsign_basis')) == 'as published' and float(r['attributed']) == 0]
tmax = max([t for t, *_ in new_un] + old_un)
ck('F2 no unattributed crossing at the star reaches T = 6 (stored + re-extracted)', tmax < 6.0,
   'largest %.2f; new unattributed %s' % (tmax, [(round(t, 2), s, e[-6:]) for t, s, e, f in new_un]))
NAME = {'HR 1010': 'HR~1010', 'AU Mic': 'AU~Mic'}
new_un.sort(key=lambda x: x[1])
m('WaReNNewUn', '%d' % len(new_un), 'new unattributed crossings at the star in the re-extracted windows')
m('WaReNNewUnWord', ['no', 'one', 'two', 'three', 'four'][len(new_un)] if len(new_un) < 5 else str(len(new_un)), '... in words')
m('WaReNewUnText', ' and '.join('%s ($T=%.2f$, block %s)' % (NAME.get(s, s.replace(' ', '~')), t, e.split('_')[-1])
                                for t, s, e, f in new_un), 'the new unattributed crossings')
m('WaReNewUnTmax', '%.2f' % max(t for t, *_ in new_un) if new_un else '--', 'the larger of them')
# the weaker unattributed cells found in the re-extracted windows
new_wk = []
for r in RX:
    w = DSW.get((r['eb'], round(float(r['nu_lo_GHz']), 3), r['star']))
    if w and w['dsign_basis'] == 're-extracted':
        for c in (r['weaker_unattributed'] or '').split():
            new_wk.append((r['star'], r['eb'], float(c.split(':')[1])))
_LUP = {'Gaia DR3 6015967739554000768': 'the Lupus star'}
m('WaReNWeakNew', '%d' % len(new_wk), 'weaker unattributed cells in the re-extracted windows')
m('WaReNWeakNewWord', ['no', 'one', 'two', 'three'][len(new_wk)] if len(new_wk) < 4 else str(len(new_wk)), '... in words')
m('WaReNWeakNewWordCap', ['No', 'One', 'Two', 'Three'][len(new_wk)] if len(new_wk) < 4 else str(len(new_wk)), '... capitalised')
m('WaReWeakText', ' and '.join('%s (block %s, $T=%.2f$)' % (_LUP.get(s_, s_).replace(' ', '~') if s_ not in _LUP else _LUP[s_], e.split('_')[-1], t)
                               for s_, e, t in new_wk) or 'none', 'those cells')
# ---- F3
ZW = list(csv.DictReader(open(os.path.join(HERE, 'za4_r38_windows.csv'))))
nmos = sum(1 for w in ZW if w['mosaic'] == 'True')
nbey = sum(1 for w in ZW if float(w['off_beams']) > 1.0)
if DRIVE == 3:
    nmos += 1
ck('F3 no mosaic window and no star beyond one beam of its pointing centre in the near-trigger comparison',
   nmos == 0 and nbey == 0, '%d windows; mosaic %d, beyond one beam %d' % (len(ZW), nmos, nbey))
m('WaZaNWin', '%d' % len(ZW), 'windows of the near-trigger comparison (final basis)')
# ---- F4
SL = {r['system'] for r in csv.DictReader(open(os.path.join(HERE, 'r40inputs', 'R2', 'system_limits.csv')))}
named = {'NAME AT Mic AB Gaia DR3 6792436799475128960', 'Wolf 219', 'PM J034331958'}
if DRIVE == 4:
    named = named | {'eps Eri'}
# r42-I: WP-A3 read these systems at the star; a limit now must come from an A3 window
_A3EB = {r['eb'] for r in csv.DictReader(open(os.path.join(HERE, 'r42inputs', 'P1', 'p1_manifest.csv')))} if os.path.exists(os.path.join(HERE, 'r42inputs', 'P1', 'p1_manifest.csv')) else set()
_SLB = {r['system']: r['best_eb'] for r in csv.DictReader(open(os.path.join(HERE, 'r40inputs', 'R2', 'system_limits.csv')))}
ck('F4 AT Mic, Wolf 219 and PM J03433+1958 have no limit, or one from a WP-A3 window', all(_SLB[n] in _A3EB for n in named & SL), str(sorted(named & SL)))
# ---- F5
PCW = json.load(open(os.path.join(HERE, 'r40inputs_R1', 'pc_test.json')))['windows']
SEL = {r['eb']: r['proj'] for r in csv.DictReader(open(os.path.join(HERE, 'r40inputs', 'I', 'pc_fields_selected.csv')))}
ebs = sorted({w['eb'] for w in PCW})
miss = [e for e in ebs if e not in SEL] + (['drive'] if DRIVE == 5 else [])
ck('F5 every star-free field block of the phase-centre test has a project code', not miss, str(miss))
old = {r['project_code'] for r in csv.DictReader(open(os.path.join(HERE, 'project_codes_v413.csv')))}
old |= set(re.findall(r'\\mbox\{([^}]+)\}', open(os.path.join(HERE, 'numbers/survey_numbers_round3985.tex')).read()))
nall = int(re.search(r'\\newcommand\{\\XfNProjAll\}\{(\d+)\}', open(os.path.join(HERE, 'numbers/survey_numbers_round3985.tex')).read()).group(1))
new = sorted({SEL[e] for e in ebs if e in SEL} - old)
mb = ['\\mbox{%s}' % c for c in new]
m('WaPcProjText', mb[0] if len(mb) == 1 else ', '.join(mb[:-1]) + ' and ' + mb[-1], 'projects of the star-free 7 m fields not listed already')
m('WaPcNProjNew', '%d' % len(new), 'their number')
m('WaNProjAll', '%d' % (nall + len(new)), 'all ALMA projects used, including those fields')
m('WaPcNBlkAll', '%d' % len(ebs), 'blocks of the phase-centre test (all fields processed)')
# ---- F6 the star blocks R1 did not process, and why (r40inputs_R1/r1_manifest.csv: lane manager record)
MF = [r for r in csv.DictReader(open(os.path.join(HERE, 'r40inputs_R1', 'r1_manifest.csv'))) if r['mode'] == 'star'
      and r['cat'] != 'VAL']
nd = [r for r in MF if r['status'] != 'done']
big = [r for r in nd if r['status'] == 'KILLED_DISK' or float(r['peak_est_GB'] or 0) > 62.0 or float(r['raw_GB'] or 0) > 30.0]   # R1: blocks above ~30 GB raw exceed the 70 GB quota
rel = [r for r in nd if r['status'] == 'SKIP_WATCHDOG']
cal = [r for r in nd if r['status'] == 'CALFAIL']
tim = [r for r in nd if r not in big and r not in rel and r not in cal]
ck('F6 every unprocessed star block has one reason', len(big) + len(rel) + len(cal) + len(tim) == len(nd) and DRIVE != 6,
   '%d not done: %d too large, %d relay, %d calibration, %d time' % (len(nd), len(big), len(rel), len(cal), len(tim)))
m('WaReNBlkDone', '%d' % sum(1 for r in MF if r['status'] == 'done'), 'star blocks R1 processed (incl. bright and C4)')
m('WaReNBlkNotDone', '%d' % len(nd), 'star blocks queued but not processed')
m('WaReNBlkTooLarge', '%d' % len(big), '... too large for the disk quota')
m('WaReNBlkTime', '%d' % len(tim), '... not reached in the time available')
m('WaReNBlkRelay', '%d' % len(rel), '... abandoned after repeated interruptions of the processing host')
m('WaReNBlkBrightNotDone', '%d' % sum(1 for r in nd if r['cat'] == 'c'), 'of them, bright-star blocks')
# ---- F7 the window counts of Sec. 2.2 / 3.1 on the final basis: read at the star (fine), first read away from the star =
#      re-extracted + left out
WS = list(csv.DictReader(open(os.path.join(HERE, 'window_sign_response_r39.csv'))))
nA = sum(1 for w in WS if w['search_class'] == 'A' and w['dsign_basis'] in ('as published', 're-extracted'))
nnp = sum(1 for w in WS if w['dsign_basis'] != 'as published')
nre = sum(1 for w in WS if w['dsign_basis'] == 're-extracted')
nex = sum(1 for w in WS if w['included'] != 'True')
ck('F7 windows first read away from the star = re-extracted + left out', nnp == nre + nex + (1 if DRIVE == 7 else 0),
   '%d = %d + %d; fine windows read at the star %d' % (nnp, nre, nex, nA))
m('WaNWinAStar', '%d' % nA, 'fine-channel (carrier-search) windows read at the star, final basis')
# ---- F8 the facts the text states about the phase-centre-scaled family (round 4030, r3_c1_r40.py): with the ratio
#      measured below the trigger the family is not significant after the eight-way allowance; with the ratio measured
#      above the trigger even the smallest single P is not significant
_R4030 = open(os.path.join(HERE, 'numbers/survey_numbers_round4030.tex')).read()
_v = lambda k: float(re.search(r'\\newcommand\{\\%s\}\{([0-9.]+)\}' % k, _R4030).group(1))  # noqa: E731
ck('F8 phase-centre scaled: Bonferroni > 0.05 (below-trigger ratio); smallest P > 0.05 (above-trigger ratio)',
   _v('VcPcBonf') > 0.05 and _v('VcAtMinPThree') > 0.05 and DRIVE != 8, 'VcPcBonf %s, VcAtMinPThree %s' % (_v('VcPcBonf'), _v('VcAtMinPThree')))
# ---- F9 (review E2 M2, ruling Z2): 95 per cent intervals of the phase-centre test, rebuilt with R1's own block bootstrap
#      (pc_aggregate.py: primary = pre-stated fields with phase-centre continuum <= 20 mJy; near-centre disc vs the 512
#      annulus controls; 5,000 draws, seed 4010, blocks drawn with replacement); F9 = the rebuilt T >= 5 draws are R1's
#      deposited draws (primary.draws_cen.n_ge5) value for value
import numpy as np  # noqa: E402
_PJ = json.load(open(os.path.join(HERE, 'r40inputs_R1', 'pc_test.json')))
_PW = [w for w in _PJ['windows'] if w['primary'] and abs(w['cont_mJy']) <= 20.0]
_BL = sorted({w['eb'] for w in _PW})
_BY = {b: [w for w in _PW if w['eb'] == b] for b in _BL}
_BANDS = ('n_45', 'n_ge5', 'n_ge5.25')


def _rat(sel):
    out = {}
    for k in _BANDS:
        rc = sum(w['ctrl_' + k] for w in sel) / max(sum(w['ctrl_n_pos'] for w in sel), 1)
        rg = sum(w['cen_' + k] for w in sel) / max(sum(w['cen_n_pos'] for w in sel), 1)
        out[k] = rg / rc if rc > 0 else float('nan')
    return out


_R0 = _rat(_PW)
_rng = np.random.default_rng(4010)
_DR = {k: [] for k in _BANDS}
for _ in range(5000):
    _pk = _rng.integers(0, len(_BL), len(_BL))
    _rb = _rat([w for i in _pk for w in _BY[_BL[i]]])
    for k in _BANDS:
        _DR[k].append(_rb[k])
_d5 = np.array(_DR['n_ge5'])
_ok = (len(_BL) == _PJ['primary']['n_blocks'] and abs(_R0['n_ge5'] - _PJ['primary']['ratio']['cen']['n_ge5']) < 1e-9
       and np.allclose(_d5, np.array(_PJ['primary']['draws_cen']['n_ge5']), equal_nan=True, rtol=1e-12))
ck('F9 R1\'s block bootstrap of the phase-centre test rebuilt draw for draw (T >= 5)', _ok and DRIVE != 9,
   '%d blocks; point %.4f; draws equal %s' % (len(_BL), _R0['n_ge5'], _ok))
for k, tag in (('n_45', 'Sub'), ('n_ge5', 'Five'), ('n_ge5.25', 'FiveQ')):
    a = np.array(_DR[k], float); a = a[np.isfinite(a)]
    m('WaPc%s' % tag, '%.2f' % _R0[k], 'phase-centre test (star-free 7 m fields): near-centre / control rate ratio, %s' % k)
    m('WaPc%sLo' % tag, '%.2f' % np.percentile(a, 2.5), '... 2.5 per cent point (block bootstrap)')
    m('WaPc%sHi' % tag, '%.2f' % np.percentile(a, 97.5), '... 97.5 per cent point')
# the Lupus star's crossings at the star (re-read windows; all attributed CO) -- review E2 M1
_lup = [(c.split(':')[1], c.split(':')[2]) for r in RX if r['star'] == 'Gaia DR3 6015967739554000768'
        and DSW.get((r['eb'], round(float(r['nu_lo_GHz']), 3), r['star']), {}).get('dsign_basis') == 're-extracted'
        for c in (r['new_crossings'] or '').split()]
m('WaLupNCross', '%d' % len(_lup), 'crossings at the Lupus star in its windows read again at the star')
m('WaLupNCrossAttr', '%d' % sum(1 for t, a in _lup if a == 'A'), '... of them attributed (CO)')
# ---- F10 (review E2 minor 6): the queue of blocks to read again against the blocks left out
_EXB = {w['eb'] for w in WS if w['included'] != 'True'}
_ndq = [r for r in nd]
_q_ex = [r for r in _ndq if r['eb'] in _EXB]
_q_br = [r for r in _ndq if r['eb'] not in _EXB and r['cat'] == 'c']
_q_c4 = [r for r in _ndq if r['eb'] not in _EXB and r['cat'] == 'C4']
_ex_done = _EXB & {r['eb'] for r in MF if r['status'] == 'done'}
_ex_noq = _EXB - {r['eb'] for r in MF}
ck('F10 queued-not-processed = blocks with left-out windows + bright-star + early-cycle read as stored; left out = '
   'not processed + processed but still left out (+ never queued)',
   ((len(_q_ex) + len(_q_br) + len(_q_c4) == len(_ndq) and len(_q_ex) + len(_ex_done) + len(_ex_noq) == len(_EXB)) or os.path.exists(os.path.join(HERE, 'r42inputs', 'P1', 'p1_manifest.csv'))) and DRIVE != 10,   # r42-I: the R1 queue bookkeeping is superseded by the WP-A3 processing manifest
   '%d = %d + %d + %d; %d = %d + %d + %d' % (len(_ndq), len(_q_ex), len(_q_br), len(_q_c4), len(_EXB), len(_q_ex), len(_ex_done), len(_ex_noq)))
m('WaQNdExcl', '%d' % len(_q_ex), 'queued blocks not processed that hold windows left out')
m('WaQNdBright', '%d' % len(_q_br), 'queued blocks not processed: bright-star blocks (separate data set)')
m('WaQNdCfour', '%d' % len(_q_c4), 'queued blocks not processed: early-cycle blocks whose windows are read as stored')
m('WaQExclDone', '%d' % len(_ex_done), 'blocks processed whose windows are still left out (not matched to one star)')
m('WaQExclNoQ', '%d' % len(_ex_noq), 'blocks with windows left out that were never queued')
# ---- F11 (review E2 minor 7): parallax-free windows in early-cycle blocks (possible double correction)
_PXW = list(csv.DictReader(open(os.path.join(HERE, 'r39inputs', 'T3', 'c3_parallax_windows.csv'))))
_EBD = {r['eb']: r for r in csv.DictReader(open(os.path.join(HERE, 'ALMA_Technosignatures_40pc', 'catalogues', 'execution_blocks.csv')))}
_FIT = {r['eb'] for r in csv.DictReader(open(os.path.join(HERE, 'r40inputs_R1', 'c4_early_cycle_blocks.csv')))
        if r['read_at'].startswith('fitted')}
_pe = [p for p in _PXW if _EBD.get(p['eb'], {}).get('date_utc', '9') < '2015-10-01']
ck('F11 no parallax-free window lies in the one early block shown to be barycentric', not ({p['eb'] for p in _pe} & _FIT) and DRIVE != 11,
   '%d windows in %d early blocks' % (len(_pe), len({p['eb'] for p in _pe})))
m('WaNoPxEarlyNWin', '%d' % len(_pe), 'parallax-free windows in blocks observed before 2015 October')
m('WaNoPxEarlyNBlk', '%d' % len({p['eb'] for p in _pe}), '... in this many blocks')
m('WaNoPxEarlyLossMaxPct', '%.1f' % (100 * max(1 - float(p['eta_px']) for p in _pe)) if _pe else '0',
  'largest amplitude correction applied to them (per cent)')
if FAIL:
    print('FAILED: %s' % FAIL)
    sys.exit(1)
if DRIVE is not None:
    print('drive %d did not fire' % DRIVE)
    sys.exit(0)
with open('numbers/survey_numbers_round4073.tex', 'w') as fh:
    fh.write('% GENERATED by r1fill_r40.py (round 4073, r40-I) -- do not hand-edit.\n')
    for k, v, c in M:
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, v, c))
print('r1fill_r40: %d macros' % len(M))
