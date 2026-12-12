#!/usr/bin/env python3
r"""Round 3912 (r39-T1, extra A3): EACH CROSSING WINDOW'S OWN NOISE AT THE STAR.
  -> numbers/survey_numbers_round3912.tex, t1_nz_r39.json, t1_nz_r39.csv

For every window holding an unattributed crossing or a weaker cell (28 + 2 = 30), the statistic over all its channels
(the per-channel maximum over drift, the profile the search reads) EXCLUDING +-5 channels around every group at T >= 5,
at the star and at each of the 8 retained control positions (r39inputs/T1/prof_T1.json):
  rate  share of channels with 4 <= T < 5;  sd  standard deviation of T.
Star against the window's own controls (pooled 8): rate ratio and sd ratio.  Significance per window is CALIBRATED ON
THE CONTROLS THEMSELVES: each control position is compared, in the same way, with the other 7 of its window, in all
399 windows; the star is 'broadened at 95 per cent' if its z-score exceeds the 95th percentile of those
leave-one-out control z-scores of the same array (z = (k - n r) / sqrt(n r (1-r)) for the rate; z = ln(sd_s/sd_o) /
(1/sqrt(2 n)) for the sd).  So the false-positive rate is 5 per cent by construction whatever the channel correlation.
Then: is P(>= 2 groups | >= 1) higher at the stars than at the controls?  Star windows whose largest cell is an
unattributed crossing vs control exceedances; unattributed weaker groups (Fisher's exact test, one-sided); and any
group (attributed included).
D-SIGN basis (t1d_basis_r39): windows whose record spectrum is the star's (re-extracted windows left out).
ASSERTIONS: N1 the windows are t1_wc_r39's D-SIGN crossing windows (unattributed + line windows with weaker cells); N2 the leave-one-out
control z-scores exceed their own 95th percentile in 5 per cent of cases (by construction, checked); N3 control
exceedances 286 with 8 unattributed weaker groups (anycell_r36).
    python3 t1_nz_r39.py [--drive N]
"""
import collections
import csv
import json
import math
import os
import sys

import numpy as np
from scipy.stats import fisher_exact, binom

HERE = os.path.dirname(os.path.abspath(__file__))
CHAIN = os.environ.get('T1_CHAIN', HERE)
OUTD = os.environ.get('T1_OUT', CHAIN)
ROUND = 3912
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else None
J = lambda p: json.load(open(os.path.join(CHAIN, p)))  # noqa: E731
sys.path.insert(0, CHAIN)
import t1d_basis_r39 as DB  # noqa: E402  (the D-SIGN window basis, read at run time)
FAIL, M, REC = [], {}, {}


def ck(label, ok, detail=''):
    print('  %-78s %s  %s' % (label[:78], 'PASS' if ok else 'FAIL', detail), flush=True)
    if not ok:
        FAIL.append(label.split()[0])


def m(k, v, meaning=''):
    assert k.startswith('Qa') and k.isalpha() and k not in M, k
    M[k] = (v, meaning)


def exec_head(fname, stop, name):
    src0 = open(os.path.join(CHAIN, fname)).read()
    src = src0[:src0.index(stop)]
    ns = {'__file__': os.path.join(CHAIN, fname), '__name__': name}
    cwd, argv, so = os.getcwd(), sys.argv, sys.stdout
    os.chdir(CHAIN)
    sys.argv = [fname]
    sys.stdout = open(os.devnull, 'w')
    try:
        exec(compile(src, name, 'exec'), ns)
    finally:
        sys.argv, sys.stdout = argv, so
        os.chdir(cwd)
    return ns


print('N  the noise at the star in the crossing windows (A3)', flush=True)
NS = exec_head('anycell_r36.py', "m('AcRulePrimary'", 'anycell_nz')
AC = NS['AC']
META = J('archive_meta_v381.json')['ebs']
PROF = {w['key']: w for w in J('r39inputs/T1/prof_T1.json')['windows']}
PRIM = {id(w) for w, e in NS['S_PRIM']}
SECW = collections.Counter(id(w) for w, e in NS['S_SECN'])


def groups(hi, T=5.0):
    ch = sorted((int(x[0]), float(x[1])) for x in hi if float(x[1]) >= T)
    out, cur = [], []
    for c, t in ch:
        if cur and c - cur[-1][0] > 1:
            out.append(max(cur, key=lambda z: z[1]))
            cur = []
        cur.append((c, t))
    if cur:
        out.append(max(cur, key=lambda z: z[1]))
    return out


def zr(k, n, r):
    r = min(max(r, 1e-9), 1 - 1e-9)
    return (k - n * r) / math.sqrt(n * r * (1 - r)) if n > 0 else 0.0


def zs(st, others):
    n = st['n']
    if n < 3:
        return 0.0
    sd = math.sqrt(max(st['ss'] / n - (st['s'] / n) ** 2, 1e-12))
    no = sum(o['n'] for o in others)
    so = sum(o['s'] for o in others)
    sso = sum(o['ss'] for o in others)
    sdo = math.sqrt(max(sso / no - (so / no) ** 2, 1e-12))
    return math.log(sd / sdo) * math.sqrt(2 * n)


def sdv(sts):
    n = sum(o['n'] for o in sts)
    s = sum(o['s'] for o in sts)
    ss = sum(o['ss'] for o in sts)
    return math.sqrt(max(ss / n - (s / n) ** 2, 1e-12))


# leave-one-out control calibration, per array
LOO = collections.defaultdict(lambda: dict(r=[], s=[]))
ROWS = []
for w in AC['windows']:
    # D-SIGN: windows whose record spectrum is the star's (re-extracted windows' record profiles are not)
    if not DB.use(w['eb'], w['lo'], w['hi'], w['star']) or DB.reext(w['eb'], w['lo'], w['hi'], w['star']):
        continue
    P = PROF[w['key']]
    arr = META[w['eb']]['array']
    cst = [c['st'] for c in P['ctrl']]
    for k in range(len(cst)):
        oth = cst[:k] + cst[k + 1:]
        ro = sum(o['n45'] for o in oth) / float(sum(o['n'] for o in oth))
        LOO[arr]['r'].append(zr(cst[k]['n45'], cst[k]['n'], ro))
        LOO[arr]['s'].append(zs(cst[k], oth))
    flagged = (w['eb'] == NS['FLAG_EB'] or w['star'] in NS['UNCAT'])
    sel = (not flagged) and w['star_peak'] >= 5.0 and (id(w) in PRIM or SECW.get(id(w), 0) > 0)
    ss = P['star']['st']
    rc = sum(c['n45'] for c in cst) / float(sum(c['n'] for c in cst))
    ROWS.append(dict(key=w['key'], star=w['star'], eb=w['eb'], array=arr, selected=bool(sel),
                     kind=('U' if id(w) in PRIM else 'L'), n_weaker=SECW.get(id(w), 0),
                     n=ss['n'], rate_star=ss['n45'] / float(ss['n']), rate_ctrl=rc,
                     rate_ratio=(ss['n45'] / float(ss['n'])) / rc if rc > 0 else float('nan'),
                     sd_star=sdv([ss]), sd_ctrl=sdv(cst), z_rate=zr(ss['n45'], ss['n'], rc), z_sd=zs(ss, cst)))
if DRIVE == 1:                       # one selected window lost
    ROWS.remove(next(r for r in ROWS if r['selected']))
Q95 = {a: dict(r=float(np.percentile(v['r'], 95)), s=float(np.percentile(v['s'], 95))) for a, v in LOO.items()}
_fp = {a: (float(np.mean(np.array(v['r']) > Q95[a]['r'])), float(np.mean(np.array(v['s']) > Q95[a]['s'])))
       for a, v in LOO.items()}
ck('N2 leave-one-out control z-scores exceed their 95th percentile in ~5 per cent (by construction)',
   all(abs(x - 0.05) < 0.01 and abs(y - 0.05) < 0.01 for x, y in _fp.values()), str(_fp))
SEL = [r for r in ROWS if r['selected']]
_WC = json.load(open(os.path.join(OUTD, 't1_wc_r39.json')))
_wcu = sum(1 for x in _WC['star_windows'] if x['kind'] == 'U')
# r40-I pass 2b: the noise at the star is measured in the stored products, so the test covers the windows read at the
#   star as stored; the re-extracted windows' unattributed crossings and weaker cells are not in it
_wcu -= DB.reext_new_unattributed()
ck('N1 the windows are t1_wc_r39\'s D-SIGN ones: every unattributed-crossing window + the line windows with weaker '
   'cells; the weaker cells are its count',
   sum(r['kind'] == 'U' for r in SEL) == _wcu and sum(r['n_weaker'] for r in SEL) == int(_WC['macros']['QaObs']['value']) - DB.reext_new_weaker(),
   '%d (%d U)' % (len(SEL), sum(r['kind'] == 'U' for r in SEL)))
for r in ROWS:
    r['broad_rate95'] = bool(r['z_rate'] > Q95[r['array']]['r'])
    r['broad_sd95'] = bool(r['z_sd'] > Q95[r['array']]['s'])


def summ(rows):
    n = len(rows)
    br = sum(r['broad_rate95'] for r in rows)
    bs = sum(r['broad_sd95'] for r in rows)
    either = sum(r['broad_rate95'] or r['broad_sd95'] for r in rows)
    ns_ = sum(r['n'] * r['rate_star'] for r in rows)
    nn = sum(r['n'] for r in rows)
    pooled = (ns_ / nn) / (sum(r['n'] * r['rate_ctrl'] for r in rows) / nn) if nn else float('nan')
    return dict(n=n, broad_rate=br, broad_sd=bs, broad_either=either,
                p_rate=float(binom.sf(br - 1, n, 0.05)) if n else 1.0,
                p_sd=float(binom.sf(bs - 1, n, 0.05)) if n else 1.0,
                pooled_rate_ratio=pooled, median_rate_ratio=float(np.nanmedian([r['rate_ratio'] for r in rows])),
                median_sd_ratio=float(np.median([r['sd_star'] / r['sd_ctrl'] for r in rows])))


RES = dict(selected=summ(SEL), selected_7m=summ([r for r in SEL if r['array'] == '7m']),
           selected_12m=summ([r for r in SEL if r['array'] == '12m']),
           weaker_windows=summ([r for r in SEL if r['n_weaker'] > 0]),
           all_windows=summ([r for r in ROWS if not (r['eb'] == NS['FLAG_EB'])]),
           all_7m=summ([r for r in ROWS if r['array'] == '7m']), all_12m=summ([r for r in ROWS if r['array'] == '12m']))
for k, v in RES.items():
    print('    %-15s n %3d  rate-broadened %2d  sd-broadened %2d  (binomial P %.3f / %.3f)  pooled 4-5 ratio %.3f  '
          'median sd ratio %.3f' % (k, v['n'], v['broad_rate'], v['broad_sd'], v['p_rate'], v['p_sd'],
                                    v['pooled_rate_ratio'], v['median_sd_ratio']), flush=True)

# P(>=2 | >=1): star windows with an unattributed crossing vs control exceedances
c_exc = c_wk = c_any2 = 0
_CBLK = collections.defaultdict(lambda: [0, 0])
c_exc_arr = collections.Counter()
c_wk_arr = collections.Counter()
for w in AC['windows']:
    if not DB.use(w['eb'], w['lo'], w['hi'], w['star']):
        continue
    P = PROF[w['key']]
    arr = META[w['eb']]['array']
    for c in w['ctrl']:
        if c['win_max'] < 5.0:
            continue
        ev = {e[0]: e for e in c['events']}
        nsec = sum(1 for k_, e in ev.items() if k_ != c['max_chan'] and not NS['ctrl_masked'](w, e[2])
                   and not NS['screened'](e[2]))
        c_exc += 1
        c_exc_arr[arr] += 1
        _CBLK[w['eb']][0] += 1          # r41-K2: per-block tallies for the block-level test
        _CBLK[w['eb']][1] += int(nsec > 0)
        c_wk += nsec > 0
        c_wk_arr[arr] += nsec > 0
        c_any2 += len(ev) > 1
ck('N3 control exceedances = t1_wc_r39\'s D-SIGN control exceedances', c_exc == int(_WC['n_ctrl_exc']), '%d exc, %d with an unattributed weaker group, %d with >= 2 groups'
   % (c_exc, c_wk, c_any2))
s_u = [r for r in SEL if r['kind'] == 'U']
# r40-I final (review E2 M1, ruling Z1): ONE sample for the counts -- stored windows + windows read again at the star.
#   A re-read window whose largest group is unattributed enters with its own weaker cells (t1d_basis.reext_star); the
#   noise-broadening test below needs the stored noise maps and stays on the stored windows (QaNzNWin).
for w in AC['windows']:
    if DB.use(w['eb'], w['lo'], w['hi'], w['star']) and DB.reext(w['eb'], w['lo'], w['hi'], w['star']):
        _rs = DB.reext_star(w['eb'], min(w['lo'], w['hi']))
        if _rs[0]:
            s_u.append(dict(kind='U', n_weaker=_rs[1], array=META[w['eb']]['array'], star=w['star'], eb=w['eb'], reread=True))
s_wk = sum(r['n_weaker'] > 0 for r in s_u)
s_any2 = sum(1 for w in AC['windows'] if id(w) in PRIM and len(w['star_events']) > 1
             and DB.use(w['eb'], w['lo'], w['hi'], w['star']) and not DB.reext(w['eb'], w['lo'], w['hi'], w['star']))
FX = dict(star_n=len(s_u), star_k=s_wk, ctrl_n=c_exc, ctrl_k=c_wk,
          p=float(fisher_exact([[s_wk, len(s_u) - s_wk], [c_wk, c_exc - c_wk]], alternative='greater')[1]),
          star_any2=s_any2, ctrl_any2=c_any2,
          p_any2=float(fisher_exact([[s_any2, len(s_u) - s_any2], [c_any2, c_exc - c_any2]], alternative='greater')[1]))
for a in ('7m', '12m'):
    su = [r for r in s_u if r['array'] == a]
    k = sum(r['n_weaker'] > 0 for r in su)
    FX['star_n_' + a], FX['star_k_' + a] = len(su), k
    FX['ctrl_n_' + a], FX['ctrl_k_' + a] = c_exc_arr[a], c_wk_arr[a]
    FX['p_' + a] = float(fisher_exact([[k, len(su) - k], [c_wk_arr[a], c_exc_arr[a] - c_wk_arr[a]]],
                                      alternative='greater')[1])
# ---- r41-K2 (Claude 7 + ChatGPT 3.8): the same comparison with the dependence between the positions of one block.
#   The control exceedances of one execution block share its calibration and noise, and so may the star windows of one
#   block.  (a) BLOCK-RESAMPLED CONTROL RATE: blocks with control exceedances drawn with replacement (20,000 draws,
#   seed 4120); in each draw the control share q* = second-group exceedances / exceedances; P = mean binomial tail
#   P(>= k star windows of n | q*).  (b) BLOCK BOOTSTRAP OF BOTH SIDES: every block holding a star window or a control
#   exceedance drawn with replacement; P = fraction of draws whose star share does not exceed the control share
#   (one-sided).  (c) STAR SIDE BY BLOCK: a block counts once (does any of its unattributed-crossing windows hold a second
#   group?), against the control share by block; Fisher one-sided and (a)-type resampled binomial.
_SBLK = collections.defaultdict(lambda: [0, 0])
for r in s_u:
    _SBLK[r['eb']][0] += 1
    _SBLK[r['eb']][1] += int(r['n_weaker'] > 0)
_g = np.random.default_rng(4120)
_cb = np.array([_CBLK[e] for e in sorted(_CBLK)], float)
_pk = _g.integers(0, len(_cb), size=(20000, len(_cb)))
_q = _cb[:, 1][_pk].sum(1) / np.maximum(_cb[:, 0][_pk].sum(1), 1)
_pa = float(np.mean(binom.sf(s_wk - 1, len(s_u), _q)))
_allb = sorted(set(_CBLK) | set(_SBLK))
_sb = np.array([_SBLK[e] if e in _SBLK else [0, 0] for e in _allb], float)
_ab = np.array([_CBLK[e] if e in _CBLK else [0, 0] for e in _allb], float)
_pk2 = _g.integers(0, len(_allb), size=(20000, len(_allb)))
_ss = _sb[:, 1][_pk2].sum(1) / np.maximum(_sb[:, 0][_pk2].sum(1), 1)
_cs = _ab[:, 1][_pk2].sum(1) / np.maximum(_ab[:, 0][_pk2].sum(1), 1)
_ok2 = _sb[:, 0][_pk2].sum(1) > 0
_pb = float(np.mean((_ss <= _cs)[_ok2]))
_nsb = len(_SBLK)
_ksb = sum(1 for v in _SBLK.values() if v[1] > 0)
_ncb = len(_CBLK)
_kcb = sum(1 for v in _CBLK.values() if v[1] > 0)
_pc = float(fisher_exact([[_ksb, _nsb - _ksb], [_kcb, _ncb - _kcb]], alternative='greater')[1])
FXB = dict(n_ctrl_blocks=len(_CBLK), ctrl_blocks_with_second=_kcb,
           ctrl_second_by_block=sorted([[e] + v for e, v in _CBLK.items() if v[1] > 0]),
           star_blocks=_nsb, star_blocks_with_second=_ksb,
           star_second_by_block=sorted([[e] + v for e, v in _SBLK.items() if v[1] > 0]),
           p_block_resampled_ctrl=_pa, q_ctrl_lo95=float(np.percentile(_q, 2.5)), q_ctrl_hi95=float(np.percentile(_q, 97.5)),
           p_block_bootstrap_both=_pb, n_draws=20000, seed=4120, p_fisher_by_block=_pc,
           star_share_by_block=_ksb / float(_nsb), ctrl_share_by_block=_kcb / float(_ncb))
print('    r41-K2 block-level: control blocks %d (%d with a second group); star blocks %d (%d with one); '
      'P (block-resampled control rate) %.4f; P (block bootstrap, both sides) %.4f; Fisher by block %.4f'
      % (len(_CBLK), _kcb, _nsb, _ksb, _pa, _pb, _pc))
print('    P(>=2|>=1) unattributed weaker: star %d/%d vs controls %d/%d, Fisher P %.4f; any group: %d/%d vs %d/%d P %.3f'
      % (s_wk, len(s_u), c_wk, c_exc, FX['p'], s_any2, len(s_u), c_any2, c_exc, FX['p_any2']))
print('      7 m %d/%d vs %d/%d P %.4f; 12 m %d/%d vs %d/%d P %.3f'
      % (FX['star_k_7m'], FX['star_n_7m'], FX['ctrl_k_7m'], FX['ctrl_n_7m'], FX['p_7m'], FX['star_k_12m'],
         FX['star_n_12m'], FX['ctrl_k_12m'], FX['ctrl_n_12m'], FX['p_12m']))
# are the windows with weaker cells the broadened ones?
WB = [(r['star'], r['eb'][-5:], r['array'], r['kind'], r['n_weaker'], round(r['rate_ratio'], 2),
       round(r['sd_star'] / r['sd_ctrl'], 3), r['broad_rate95'], r['broad_sd95']) for r in SEL if r['n_weaker']]
print('    windows with weaker cells:', WB)
REC.update(q95=Q95, loo_false_positive=_fp, summary=RES, cond=FX, cond_block=FXB, weaker_windows=WB)

if FAIL:
    print('FAILED: %s' % FAIL)
    sys.exit(1)
if DRIVE is not None:
    print('drive %d did not fire' % DRIVE)
    sys.exit(0)
S = RES['selected']
m('QaNzNWin', '%d' % S['n'], 'windows with an unattributed crossing or weaker cell')
m('QaNzBroadRate', '%d' % S['broad_rate'], 'of them with the star\'s 4<=T<5 rate above its controls at 95 per cent')
m('QaNzBroadSd', '%d' % S['broad_sd'], 'of them with the star\'s s.d. of T above its controls at 95 per cent')
m('QaNzBroadEither', '%d' % S['broad_either'], 'either')
m('QaNzBroadExp', '%.1f' % (0.05 * S['n']), 'expected by chance at 95 per cent (each test)')
# r39-I round 5 (review E4 minor 6): one macro per test (each a one-sided 95 per cent criterion, so the same value)
m('QaNzSdExp', '%.1f' % (0.05 * S['n']), 'windows expected by chance to pass the s.d. test (star s.d. above its controls at 95 per cent)')
m('QaNzRateExp', '%.1f' % (0.05 * S['n']), 'windows expected by chance to pass the rate test (4<=T<5 rate above its controls at 95 per cent)')
m('QaNzCritPct', '95', 'the one-sided level of both window tests (per cent)')
m('QaNzRateRatio', '%.2f' % S['pooled_rate_ratio'], 'pooled star-to-control 4<=T<5 rate ratio in these windows')
m('QaNzSdRatio', '%.3f' % S['median_sd_ratio'], 'median star-to-control s.d. ratio in these windows')
for a, tag in (('7m', 'Sev'), ('12m', 'Twl')):
    s = RES['selected_' + a]
    m('QaNz%sNWin' % tag, '%d' % s['n'], '%s: windows' % a)
    m('QaNz%sBroadRate' % tag, '%d' % s['broad_rate'], '%s: rate-broadened at 95 per cent' % a)
    m('QaNz%sBroadSd' % tag, '%d' % s['broad_sd'], '%s: s.d.-broadened at 95 per cent' % a)
    m('QaNz%sRateRatio' % tag, '%.2f' % s['pooled_rate_ratio'], '%s: pooled 4<=T<5 rate ratio' % a)
m('QaCondStarK', '%d' % FX['star_k'], 'unattributed-crossing windows with an unattributed weaker group')
m('QaCondStarN', '%d' % FX['star_n'], 'unattributed-crossing windows (stored + read again at the star)')
m('QaCondStarNReread', '%d' % sum(1 for r in s_u if r.get('reread')), '... of them read again at the star')
m('QaCondCtrlK', '%d' % FX['ctrl_k'], 'control exceedances with an unattributed weaker group')
m('QaCondCtrlN', '%d' % FX['ctrl_n'], 'control exceedances')
m('QaCondP', '%.3f' % FX['p'] if FX['p'] >= 0.01 else '%.4f' % FX['p'], 'Fisher one-sided P, star share higher')
m('QaCondExp', '%.1f' % (FX['star_n'] * FX['ctrl_k'] / float(FX['ctrl_n'])),
  'windows expected to hold a second unattributed group at the control share (r39-I, Table 5 row)')
m('QaCondSevP', '%.3f' % FX['p_7m'] if FX['p_7m'] >= 0.01 else '%.4f' % FX['p_7m'], '7 m only')
os.makedirs(os.path.join(OUTD, 'numbers'), exist_ok=True)
with open(os.path.join(OUTD, 'numbers/survey_numbers_round3912.tex'), 'w') as fh:
    fh.write('%% GENERATED by t1_nz_r39.py (round %d) -- do not hand-edit.\n' % ROUND)
    for k in sorted(M):
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, M[k][0], M[k][1]))
with open(os.path.join(OUTD, 't1_nz_r39.csv'), 'w', newline='') as fh:
    keys = ['key', 'star', 'eb', 'array', 'selected', 'kind', 'n_weaker', 'n', 'rate_star', 'rate_ctrl', 'rate_ratio',
            'sd_star', 'sd_ctrl', 'z_rate', 'z_sd', 'broad_rate95', 'broad_sd95']
    wr = csv.DictWriter(fh, fieldnames=keys, extrasaction='ignore')
    wr.writeheader()
    for r in ROWS:
        wr.writerow(r)
json.dump(dict(generated_by='t1_nz_r39.py', round=ROUND,
               macros={k: dict(value=v, meaning=mm) for k, (v, mm) in M.items()}, **REC),
          open(os.path.join(OUTD, 't1_nz_r39.json'), 'w'), indent=1, default=float)
print('t1_nz_r39: %d macros' % len(M))
