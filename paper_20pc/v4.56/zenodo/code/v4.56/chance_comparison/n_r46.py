#!/usr/bin/env python3
r"""v4.56 N (run 4630, prefix \Kn): n_r45 (rules_r45 N1-N8) + rules_r46 N46-1..8 (section K46 in k_r46.py).
  -> results/N/survey_numbers_round4530.tex (\Rn macros), macros_N.json, n_r46.json, eight_readings.csv, ladder.csv,
     tab_chance_r45.tex (new five-row chance table), cand_fap_r45.csv (per-window false-alarm probability of each
     candidate), window_inventory_r45.csv (adopted noise measured / scaled, per window), text_N.md is hand-written prose
     on these macros.
Environment: N_CHAIN (integrated tree), N_LOBO_DIR (flat dir of *.lobo.json + manifest.json), N_WINPROD (':'-list of
window-product csvs), N_XDIR (':'-list of X hand-off r44inputs-style dirs; later dirs override earlier ones per window),
N_XLAYER (1 = apply the true-position re-reads as a layer), N_CAND, N_NULLSIM, N_OUT.
    python3 n_r45.py
"""
import collections
import csv
import glob
import io
import json
import math
import os
import sys
import time

import numpy as np
from scipy.special import gammainc
from scipy.stats import poisson

T0 = time.time()
CHAIN = os.environ.get('N_CHAIN', os.environ.get('I44_CHAIN', '<work>/SETI/r43build/i43/chain'))
OUT = os.environ.get('N_OUT', '<work>/SETI/review_r46/results/N')
WORK = os.path.join(OUT, 'r43run')
os.makedirs(os.path.join(WORK, 'numbers'), exist_ok=True)
ROUND = 4630
MAC = collections.OrderedDict()
FAIL = []
REC = collections.OrderedDict()


def log(s):
    print('[%6.0fs] %s' % (time.time() - T0, s), flush=True)


def ck(label, ok, detail=''):
    print('  %-90s %s  %s' % (label[:90], 'PASS' if ok else 'FAIL', detail), flush=True)
    if not ok:
        FAIL.append(label.split()[0])


def m(k, v, meaning, source='n_r46.py'):
    k = 'Kn' + k[2:] if k.startswith('Rn') else k            # r46: prefix \Kn (generator keeps the r45 names internally)
    assert k.startswith('Kn') and k.isalpha() and k not in MAC, k
    MAC[k] = dict(value=v, meaning=meaning, source=source)


def pfm(p):
    """house P format: 2 s.f. below 0.1, 2 d.p. above; below 0.001 four decimals."""
    if p < 0.001:                     # two significant figures throughout (data-publication rule A3)
        return '%#.2g' % p if p >= 1e-4 else '%.1e' % p
    return ('%#.2g' % p) if p < 0.1 else ('%.2f' % p)


def f1(x):
    return '%.1f' % x


# ====================================================================== A: the record machinery (null_r43 in memory)
log('A: null_r43.py executed in memory on %s (record head through its step 4)' % CHAIN)
src = open(os.path.join(CHAIN, 'null_r43.py')).read()
STOP_OLD = "_stop = \"log('step 2: %d joint simulations, factor 1 (seed %d)' % (NSIM, SEED_MINP))\""
STOP_NEW = "_stop = '# ====================================================================== step 5: the additional observations'"
EXEC_OLD = "exec(compile(_src[:_src.index(_stop)], 's2_head', 'exec'), S2)"
EXEC_NEW = "exec(compile(_src[:_src.index(_stop)].replace(__LVA__, __LVB__), 's2_head', 'exec'), S2)"
LVA = "        LV[mk]['%.2f' % Tl] = res\n"
LVB = ("        res['_s7'], res['_s12'], res['_e7'], res['_e12'] = s7, s12, e7, e12\n"
       "        LV[mk]['%.2f' % Tl] = res\n")
CUT = '# ====================================================================== output'
for a in (STOP_OLD, EXEC_OLD, CUT):
    assert src.count(a) == 1, a
s2src = open(os.path.join(CHAIN, 's2_r42.py')).read()
assert s2src.count(LVA) == 1 and s2src.count(STOP_NEW.split("'")[1]) == 1
src = src.replace(STOP_OLD, STOP_NEW).replace(EXEC_OLD, EXEC_NEW)
src = src[:src.index(CUT)]
os.environ['NULL_CHAIN'] = CHAIN
os.environ['NULL_OUT'] = WORK
os.environ.setdefault('NULL_REGEN', os.path.join(CHAIN, 'r43inputs/RAWA/p50/control_rows_regen_r43.json'))
if os.environ.get('N_LOBO_DIR'):
    os.environ['NULL_LOBO_DIR'] = os.environ['N_LOBO_DIR']
NS = {'__file__': os.path.join(CHAIN, 'null_r43.py'), '__name__': 'null_in_n44', '__LVA__': LVA, '__LVB__': LVB}
_argv = sys.argv
sys.argv = ['null_r43.py']
_so = sys.stdout
_buf = io.StringIO()
sys.stdout = _buf
try:
    exec(compile(src, 'null_r43_in_n44', 'exec'), NS)
finally:
    sys.stdout = _so
    sys.argv = _argv
open(os.path.join(WORK, 'null_r43_stdout.log'), 'w').write(_buf.getvalue())
S2, FAM, ORDER = NS['S2'], NS['FAM'], NS['ORDER']
SCALED, PMIN, RHO = NS['SCALED'], NS['PMIN'], NS['RHO']
r7, r12 = NS['r7'], NS['r12']
WIN = NS['WIN']
NDRAW_FAM = 20
MASKS = ('pre', 'full')
LAB = {'pre': 'original', 'full': 'expanded'}
ck('A0 the record NULL generator runs (its failed checks only C1 = retired record macros, and A0 = the head\'s S4 '
   'tolerance at 20,000 joint simulations, a step whose output is not used here)',
   set(NS['FAIL']) <= {'C1', 'A0'} and set(S2['FAIL']) <= {'S4'}, '%s / head %s' % (NS['FAIL'], S2['FAIL']))
# phase-1 identity: with the record tree and no extra LOBO the v4.43 \Yn macros are reproduced exactly
_recm = os.path.join(CHAIN, 'macros_NULL.json')
if os.path.exists(_recm) and not os.environ.get('N_LOBO_DIR'):
    R0 = json.load(open(_recm))
    dif = [k for k in R0 if NS['MAC'].get(k, {}).get('value') != R0[k]['value']]
    ck('A1 (information on the record tree) every v4.43 \\Yn macro is reproduced', not dif or CHAIN != os.environ.get('I44_CHAIN', '<work>/SETI/r43build/i43/chain'),
       '%d of %d differ %s' % (len(dif), len(R0), dif[:5]))
    REC['yn_differences'] = dif
json.dump(NS['MAC'], open(os.path.join(WORK, 'macros_NULL_rerun.json'), 'w'), indent=0)

# Windows re-read at the star's true position (online flags applied): their star features (T, line attribution by both lists)
# and their 512 control maxima replace the record values.  Applied here (N_XLAYER=1, default while the chain does not yet
# contain r44inputs/X); once I's make has folded the re-reads into the chain, set N_XLAYER=0.
log('X0: true-position re-reads (star features + control maxima) as a layer on the comparison basis')
XL = os.environ.get('N_XLAYER', '0' if os.path.isdir(os.path.join(CHAIN, 'r44inputs', 'X')) else '1') == '1'
XDIR = os.environ.get('N_XDIR', '<work>/SETI/review_r44/results/X/r44inputs')
XWIN, XSH, XVEC = {}, {}, {}
LEVS = (5.0, 5.25, 5.5)
if XL:
    _xc = {}
    _xrows = collections.OrderedDict()
    for _xd in [d for d in XDIR.split(':') if d]:
        for r in json.load(open(sorted(glob.glob(os.path.join(_xd, 'control_rows_r4*.json')))[0]))['rows']:
            v = r['ctrl_all']
            v = np.asarray(json.loads(v) if isinstance(v, str) else v, float)
            _xc[(r['eb'], round(min(float(r['flo']), float(r['fhi'])), 3))] = v
        for r in csv.DictReader(open(sorted(glob.glob(os.path.join(_xd, 'x4*_windows.csv')))[0])):
            _xrows[(r['eb'], round(min(float(r['nu_lo_GHz']), float(r['nu_hi_GHz'])), 3), r.get('target_id') or r.get('star'))] = r
    _nx = _nm = 0
    for r in _xrows.values():
        lo = min(float(r['nu_lo_GHz']), float(r['nu_hi_GHz']))
        cand = [key for key, t in WIN.items() if t['eb'] == r['eb'] and abs(key[0][1] - lo) < 0.01]
        _nx += 1
        if len(cand) > 1 and r.get('target_id'):          # r46: two catalogue entries of one star in one window (TWA 3A)
            cand = [key for key in cand if key[1] == NS['canon'](r['target_id'])] or cand
        if len(cand) != 1:
            continue
        _nm += 1
        key = cand[0]
        XWIN[key] = dict(feats=json.loads(r['crossings'] or '[]'), T=float(r['T_max_all'] or 'nan'), eb=r['eb'], lo=key[0][1], hi=key[0][2])
        v = _xc.get((r['eb'], round(lo, 3)))
        if v is not None and v.size == 512:
            XVEC[key] = v
            XSH[key] = {th: float((v >= th).mean()) for th in LEVS}
    print('    %d re-read windows; %d on the comparison basis (fine windows); %d with their 512 control maxima' % (_nx, _nm, len(XVEC)))
REC['x_layer'] = dict(applied=XL, n_windows=len(XWIN), n_controls=len(XVEC))


def _att(f, mk):
    return bool(f.get('attributed_pre')) if mk == 'pre' else bool(f.get('attributed') or f.get('screened'))


def newcounts(feats, mk, thr=5.0):
    fs = [f for f in feats if float(f['T']) >= thr]
    if not fs:
        return 0, 0, 0
    prim = max(fs, key=lambda f: float(f['T']))
    ok = not _att(prim, mk)
    sec = sum(1 for f in fs if f is not prim and not _att(f, mk))
    return int(ok), sec, int((not ok) and sec > 0)


# old per-window star counts (record) and the change from the re-reads, per reading and array
_rows = {mk: {r['key']: r for r in NS['D']['whole|' + mk]['rows']} for mk in MASKS}
DLT = collections.defaultdict(int)
XCH = []
for key, xw in XWIN.items():
    t = WIN[key]
    ak = t['ac']['key'] if t.get('ac') else None
    for mk in MASKS:
        r = _rows[mk].get(ak, {}) if ak else {}
        o_l = int(r.get('star_largest_counted_' + mk, 0))
        o_s = int(r.get('star_weaker_cells_' + mk, 0))
        o_w = int(r.get('star_window_extra_' + mk, 0))
        n_l, n_s, n_w = newcounts(xw['feats'], mk)
        for arr in ('both', t['array']):
            DLT[('largest', mk, arr)] += n_l - o_l
            DLT[('nearest', mk, arr)] += n_l - o_l
            DLT[('any', mk, arr)] += (n_l + n_w) - (o_l + o_w)
            DLT[('every', mk, arr)] += (n_l + n_s) - (o_l + o_s)
        if (n_l, n_s, n_w) != (o_l, o_s, o_w):
            XCH.append(dict(star=t['star'], eb=t['eb'], lo=key[0][1], list=LAB[mk], old=[o_l, o_s, o_w], new=[n_l, n_s, n_w],
                            T_new=xw['T']))
# levels: old star_lrg per window from the level rows
for mk in MASKS:
    LVN = S2['LVNS'][mk]
    ak2key = {t['ac']['key']: key for key, t in WIN.items() if t.get('ac')}
    for rec in LVN['WROWS'].values():
        key = ak2key.get(rec['ac']['key'])
        if key not in XWIN:
            continue
        for th in (5.25, 5.5):
            n_l = newcounts(XWIN[key]['feats'], mk, th)[0]
            for arr in ('both', WIN[key]['array']):
                DLT[('lv%.2f' % th, mk, arr)] += n_l - int(rec['lv'][th]['star_lrg'])
print('    change of the star counts from the re-reads: ' + ', '.join('%s/%s %+d' % (k[0], LAB[k[1]], v) for k, v in sorted(DLT.items())
                                                                     if k[2] == 'both'))
REC['x_count_changes'] = {'%s|%s|%s' % k: v for k, v in DLT.items()}
REC['x_window_changes'] = XCH

# ====================================================================== E: S9 measured windows + scaled rest, shrinkage
log('E: S9 -- measured leave-one-beam-out windows in place, the rest scaled; with and without the shrinkage')
LOBOW = [x for x in NS['REC']['lobo_windows'] if x['set'] in ('S1', 'S3')]
WP = {}
for _wp in [os.path.join(CHAIN, 'r43inputs/RAWA/R2/window_products.csv')] + [x for x in os.environ.get('N_WINPROD', '').split(':') if x]:
    for r in csv.DictReader(open(_wp)):
        WP[os.path.basename(r['stem'])] = r
match, unmatched = {}, []
for x in LOBOW:
    stem = x['file'].replace('.lobo.json', '')
    r = WP.get(stem)
    cand = [] if r is None else [key for key, t in WIN.items() if t['eb'] == x['eb']
                                 and abs(key[0][1] - min(float(r['nu_lo_GHz']), float(r['nu_hi_GHz']))) < 0.01]
    if len(cand) >= 1 and all(c_ not in match for c_ in cand) and len({WIN[c_]['star'].split(' ')[0] + WIN[c_]['star'].split(' ')[1] if ' ' in WIN[c_]['star'] else WIN[c_]['star'] for c_ in cand}) == 1:
        for c_ in cand:                                     # r46: the same window read for duplicate catalogue entries of one star
            match[c_] = x
    else:
        unmatched.append((x['file'], len(cand)))
_nx_meas = sum(1 for k in match if k in XWIN)
print('    %d data-blind measured windows; %d matched to the comparison basis (%d of them re-read windows); unmatched %d %s'
      % (len(LOBOW), len(match), _nx_meas, len(unmatched), unmatched[:6]))
_d = [abs(x['rec'][5.0] - (XSH[k][5.0] if k in XSH else WIN[k]['nt'] / WIN[k]['n'])) for k, x in match.items()]
print('    measured windows: record-estimate share >= 5 in the LOBO file vs the basis used here: median |d| %.4f, max %.4f'
      % (float(np.median(_d)) if _d else float('nan'), max(_d) if _d else float('nan')))
NMEAS = len(match)
REC['hybrid_matched'] = sorted('%s %.3f-%.3f' % (k[0][0], k[0][1], k[0][2]) for k in match)
REC['hybrid_unmatched'] = unmatched
BOOT = NS['BOOT']


def p_rec(key, th, t_share):
    return XSH[key][th] if key in XSH else t_share


# ---- E2: per array, ratios of the new record and of the adopted expectation to the v4.43 record terms (T >= 5, 5.25, 5.5)
WKEYS = {}
for mk in MASKS:
    _Ws = sorted(NS['D']['whole|' + mk]['W'], key=lambda x: (x['block_order'], x['window_order']))
    WKEYS[mk] = [(NS['wk'](w['eb'], w['flo_GHz'], w['fhi_GHz']), NS['canon'](w['star_name'])) for w in _Ws]


def win_terms(mk, th, shrink=True):
    if th == 5.0:
        out = {}
        for key, t in WIN.items():
            a_ = t['a_' + mk] if shrink else (t['na_' + mk] / t['ne_' + mk] if (t['meas'] and t['ne_' + mk]) else t['grid_' + mk])
            out[key] = (t['nt'] / t['n'], (1 - a_) * t['tl_' + mk])
        return out
    rd = S2['LVNS'][mk]['reading_at'](th, True)
    flat = [w for b in rd.blocks for w in b]
    return {key: (w['nt'] / w['n'], (1 - ((w['a'] if rd.EST == 'shrink' else rd.A_MEAS) if w['measured'] else w['grid']))
                  * rd.TL_FAC) for key, w in zip(WKEYS[mk], flat)}


RREC, RHOEFF, RUNS = {}, {}, {}
for mk in MASKS:
    for th in LEVS:
        for shrink in ((True, False) if th == 5.0 else (True,)):
            wt = win_terms(mk, th, shrink)
            for arr in ('7m', '12m'):
                den = sum(p_ * f_ for key, (p_, f_) in wt.items() if WIN[key]['array'] == arr)
                nrec = sum(p_rec(key, th, p_) * f_ for key, (p_, f_) in wt.items() if WIN[key]['array'] == arr)
                for tg in ('point', 'lo', 'hi'):
                    nad = sum((match[key]['lobo'][th] if key in match else p_rec(key, th, p_) * RHO[('blind', arr)][th][tg]) * f_
                              for key, (p_, f_) in wt.items() if WIN[key]['array'] == arr)
                    if shrink:
                        RHOEFF[(mk, th, tg, arr)] = nad / den if den > 0 else RHO[('blind', arr)][th][tg]
                    else:
                        RUNS[(mk, tg, arr)] = (nad, nrec, den)
                if shrink:
                    RREC[(mk, th, arr)] = nrec / den if den > 0 else 1.0
for mk in MASKS:
    print('    ratios to the v4.43 record terms (%s): ' % LAB[mk] + '; '.join(
        'T>=%.2f record 7 m %.3f 12 m %.3f | adopted 7 m %.3f (%.3f-%.3f) 12 m %.3f (%.3f-%.3f)' % (
            th, RREC[(mk, th, '7m')], RREC[(mk, th, '12m')], RHOEFF[(mk, th, 'point', '7m')], RHOEFF[(mk, th, 'lo', '7m')],
            RHOEFF[(mk, th, 'hi', '7m')], RHOEFF[(mk, th, 'point', '12m')], RHOEFF[(mk, th, 'lo', '12m')],
            RHOEFF[(mk, th, 'hi', '12m')]) for th in LEVS))
REC['rho_effective'] = {'%s|%.2f|%s|%s' % k: v for k, v in RHOEFF.items()}
REC['record_ratio'] = {'%s|%.2f|%s' % k: v for k, v in RREC.items()}


def reading(k, f7, f12, arr='both'):
    """reading k with the 7 m / 12 m terms x f7 / f12 and the observed count after the re-reads: (obs, exp, P, lam)."""
    q = S2['_parts'](k[0], k[1])
    if arr == 'both':
        o_, e_, _p, lam = S2['scaled'](k[0], k[1], f7, f12)
    else:
        lam = q['s7'] * f7 if arr == '7m' else q['s12'] * f12
        e_ = q['ec7'] * f7 if arr == '7m' else q['ec12'] * f12
        o_ = S2['SPLIT'][k[1]][arr]['largest']['obs']
    obs = int(o_ + DLT[(k[0], k[1], arr)])
    return obs, float(e_), float(gammainc(obs, lam).mean()) if obs > 0 else 1.0, lam


FAM_V443 = FAM
FAM = {}
SCE = {}
for k in ORDER:
    o_, e_, p_, _l = reading(k, RREC[(k[1], 5.0, '7m')], RREC[(k[1], 5.0, '12m')])
    FAM[k] = dict(obs=o_, exp=e_, p=p_)
    for tg, tgr in (('pt', 'point'), ('lo', 'lo'), ('hi', 'hi')):
        o_, e_, p_, _l = reading(k, RHOEFF[(k[1], 5.0, tgr, '7m')], RHOEFF[(k[1], 5.0, tgr, '12m')])
        SCE[(k, tg)] = dict(obs=o_, exp=e_, p=p_, f7=RHOEFF[(k[1], 5.0, tgr, '7m')], f12=RHOEFF[(k[1], 5.0, tgr, '12m')])
SCALED_V443 = SCALED
SCALED = SCE
# shrinkage with / without (A10): main reading
HYB = {}
for mk in MASKS:
    obs = FAM[('largest', mk)]['obs']
    E_rec = FAM_V443[('largest', mk)]['exp']
    for tg in ('point', 'lo', 'hi'):
        nad = sum(RUNS[(mk, tg, a)][0] for a in ('7m', '12m'))
        nrec = sum(RUNS[(mk, tg, a)][1] for a in ('7m', '12m'))
        HYB[(mk, tg, False)] = dict(obs=obs, exp=nad, p=float(gammainc(obs, BOOT[mk] * nad / E_rec).mean()),
                                     exp_record_basis=nrec, p_record_basis=float(gammainc(obs, BOOT[mk] * nrec / E_rec).mean()))
        HYB[(mk, tg, True)] = dict(obs=obs, exp=SCE[(('largest', mk), {'point': 'pt'}.get(tg, tg))]['exp'],
                                    p=SCE[(('largest', mk), {'point': 'pt'}.get(tg, tg))]['p'],
                                    exp_record_basis=FAM[('largest', mk)]['exp'], p_record_basis=FAM[('largest', mk)]['p'])
    print('    %-9s without the pull to the pooled line share: adopted %.2f P %.3f | record %.2f P %.3f'
          % (LAB[mk], HYB[(mk, 'point', False)]['exp'], HYB[(mk, 'point', False)]['p'], HYB[(mk, 'point', False)]['exp_record_basis'],
             HYB[(mk, 'point', False)]['p_record_basis']))
REC['hybrid'] = {'%s|%s|%s' % (mk, tg, 'shrunk' if sh else 'unshrunk'): v for (mk, tg, sh), v in HYB.items()}

# ---- the control surveys on the same basis: re-read windows carry their new control maxima (no retained attribution)
PT, DELTA = NS['PT'], NS['DELTA']
# r45 N3 (matched processing): every window enters the noise-only surveys with ADOPTED per-position maxima:
#   (i) measured with per-position values (lobo json max_lobo) -> those values;
#   (ii) measured, summary only (r43 sets whose json was lost) -> record maxima + the window's own shift reproducing its
#        measured adopted share at T >= 5;
#   (iii) unmeasured -> record maxima + one per-array shift calibrated on the unmeasured windows only.
_LD = os.environ.get('N_LOBO_DIR', '')
MLOBO = {}
for key, x in match.items():
    f_ = os.path.join(_LD, x['file']) if _LD else ''
    if f_ and os.path.exists(f_):
        o_ = json.load(open(f_))
        v_ = np.array([y[0] for y in o_['max_lobo'][1:]], float)
        if v_.size == 512:
            MLOBO[key] = v_


def _shift_to(V, target_count, thr=5.0):
    lo_, hi_ = -1.0, 1.5
    for _ in range(50):
        mid = 0.5 * (lo_ + hi_)
        if (V + mid >= thr).sum() < target_count:
            lo_ = mid
        else:
            hi_ = mid
    return hi_


for q in PT:
    a_ = q['t']['array']
    if q['key'] in XVEC:
        q['vrec'] = XVEC[q['key']].copy()
        q['ret'] = {}
    else:
        q['vrec'] = q['vw'] - DELTA[a_]
    if q['key'] in MLOBO:
        q['vad'], q['adkind'] = MLOBO[q['key']].copy(), 'measured'
    elif q['key'] in match:
        q['vad'] = q['vrec'] + _shift_to(q['vrec'], match[q['key']]['lobo'][5.0] * 512)
        q['adkind'] = 'measured_summary'
    else:
        q['adkind'] = 'scaled'
D_EFF = {}
for arr in ('7m', '12m'):
    V = np.concatenate([q['vrec'] for q in PT if q['t']['array'] == arr and q['adkind'] == 'scaled'] or [np.zeros(0)])
    D_EFF[arr] = _shift_to(V, RHO[('blind', arr)][5.0]['point'] * (V >= 5.0).sum()) if V.size else 0.0
for q in PT:
    if q['adkind'] == 'scaled':
        q['vad'] = q['vrec'] + D_EFF[q['t']['array']]
_kc = collections.Counter((q['t']['array'], q['adkind']) for q in PT)
print('    noise-only surveys, adopted maxima per window: %s; shift for the scaled windows 7 m %+.4f, 12 m %+.4f (v4.44 single shift '
      '7 m +0.0950, 12 m +0.0250)' % (dict(_kc), D_EFF['7m'], D_EFF['12m']))
_chk = [abs((q['vad'] >= 5).mean() - match[q['key']]['lobo'][5.0]) for q in PT if q['adkind'] == 'measured']
ck('K0 per-position adopted maxima reproduce the measured adopted share at T >= 5 (|d| < 0.003)', max(_chk or [0]) < 0.003,
   'n %d, max |d| %.4f' % (len(_chk), max(_chk or [0])))
REC['shift'] = dict(scaled_windows=D_EFF, kinds={'%s|%s' % k: v for k, v in _kc.items()})
RAT = NS['RAT']


def set_basis(adopted):
    for q in PT:
        q['vw'] = q['vad'].copy() if adopted else q['vrec'].copy()
        q['vn'] = q['vw']
        q['pk'] = (q['keep'] & (q['vw'] >= 5)[None, :]).sum(1) / np.maximum(q['keep'].sum(1), 1)
        q['pkn'] = q['pk']
    for mk in MASKS:
        num = np.zeros(512); den = 0.0
        for q in PT:
            f = (1 - q['t']['a_' + mk]) * q['t']['tl_' + mk]
            num += q['pk'] * f
            den += (q['vw'] >= 5).mean() * f
        RAT[mk] = num / den
        RAT['n' + mk] = num / den


def family_run(label, fac, adopted):
    set_basis(adopted)
    for k in ORDER:
        lamk = reading(k, fac[(k[1], '7m')], fac[(k[1], '12m')])[3]
        NS['LSUB'][k] = lamk[::max(1, lamk.size // 4000)]
    base = SCE if label == 'E512' else {(k, 'pt'): FAM[k] for k in ORDER}
    pobs = min(base[(k, 'pt')]['p'] for k in ORDER)
    _b = io.StringIO()
    sys.stdout = _b
    try:
        R_ = NS['run_pseudo'](np.arange(512), NDRAW_FAM, label, pobs=pobs, expb={k: base[(k, 'pt')]['exp'] for k in ORDER})
    finally:
        sys.stdout = _so
    print(_b.getvalue().rstrip())
    return R_


PMIN['J512v443'] = PMIN['J512'].copy()
PS_R = family_run('J512', {(mk, a): RREC[(mk, 5.0, a)] for mk in MASKS for a in ('7m', '12m')}, False)
PS_E = family_run('E512', {(mk, a): RHOEFF[(mk, 5.0, 'point', a)] for mk in MASKS for a in ('7m', '12m')}, True)
REC['pseudo_effective'] = PS_E
REC['pseudo_record'] = PS_R

# ====================================================================== B: S5 the eight readings, both estimators
log('B: S5 -- the eight readings under both noise estimates, the minimising reading, the family count')
RULE = {'largest': 'largest feature in each window', 'nearest': 'largest feature, nearest field',
        'any': 'any feature, by window', 'every': 'every feature'}
EIGHT = []
for k in ORDER:
    sc = {tg: SCALED[(k, tg)] for tg in ('pt', 'lo', 'hi')}
    EIGHT.append(dict(rule=k[0], list=LAB[k[1]], obs=FAM[k]['obs'], exp_rec=FAM[k]['exp'], p_rec=FAM[k]['p'],
                      exp_lobo=sc['pt']['exp'], p_lobo=sc['pt']['p'], exp_lobo_lo=sc['lo']['exp'], exp_lobo_hi=sc['hi']['exp'],
                      p_lobo_at_lo=sc['lo']['p'], p_lobo_at_hi=sc['hi']['p']))
    print('    %-8s %-9s %2d | record %5.2f P %.4f | adopted %5.2f P %.4f (%.4f-%.4f)' % (
        k[0], LAB[k[1]], FAM[k]['obs'], FAM[k]['exp'], FAM[k]['p'], sc['pt']['exp'], sc['pt']['p'], sc['lo']['p'], sc['hi']['p']))
with open(os.path.join(OUT, 'eight_readings.csv'), 'w', newline='') as fh:
    wr = csv.DictWriter(fh, fieldnames=list(EIGHT[0]))
    wr.writeheader()
    wr.writerows(EIGHT)
kmin_rec = min(ORDER, key=lambda k: FAM[k]['p'])
kmin_lobo = min(ORDER, key=lambda k: SCALED[(k, 'pt')]['p'])
pobs_rec = FAM[kmin_rec]['p']
pobs_lobo = SCALED[(kmin_lobo, 'pt')]['p']
print('    (information) smallest adopted P vs v4.43 \\YnLoboMinP:', pfm(pobs_lobo) == NS['MAC']['YnLoboMinP']['value'],
   '%s %s %.4f vs %s' % (kmin_lobo[0], kmin_lobo[1], pobs_lobo, NS['MAC']['YnLoboMinP']['value']))


def family_count(lab, pobs):
    pm = PMIN[lab]                                     # (512 control indices, 20 attribution draws) smallest-of-eight P
    le = pm <= pobs + 1e-15
    share = le.mean(axis=1)
    return dict(n_index=int(pm.shape[0]), n_draw=int(pm.shape[1]), K=int(le.sum()), N=int(le.size),
                k_half=int((share >= 0.5).sum()), k_any=int((share > 0).sum()),
                family_p=float((1.0 + share.sum()) / (1.0 + pm.shape[0])), plain_share=float(le.mean()))


FC = {'record': family_count('J512', pobs_rec), 'adopted': family_count('E512', pobs_lobo),
      'adopted_v443': family_count('L512', NS['REC']['pseudo_L512']['min_p_obs'])}
ck('B2 the family count rebuilds the v4.43 0.027 (all-scaled basis) and the record family value',
   pfm(FC['adopted_v443']['family_p']) == NS['MAC']['YnLoboFamP']['value']
   and pfm(family_count('J512v443', min(FAM_V443[k]['p'] for k in ORDER))['family_p']) == NS['MAC']['YnPsAllFamPRec']['value'],
   '%.4f vs %s; %.4f vs %s' % (FC['adopted_v443']['family_p'], NS['MAC']['YnLoboFamP']['value'], family_count('J512v443', min(FAM_V443[k]['p'] for k in ORDER))['family_p'],
                               NS['MAC']['YnPsAllFamPRec']['value']))
for b, v in FC.items():
    print('    family (%s): smallest P %.4f; %d of %d control-index surveys (x%d draws) at or below it: K = %d of %d '
          '(%.4f); indices with share >= 0.5: %d; with any: %d; reported (1 + sum)/(1 + 512) = %.4f'
          % (b, pobs_rec if b == 'record' else (pobs_lobo if b == 'adopted' else NS['REC']['pseudo_L512']['min_p_obs']), v['k_any'], v['n_index'], v['n_draw'], v['K'], v['N'],
             v['plain_share'], v['k_half'], v['k_any'], v['family_p']))
REC['eight'] = EIGHT
REC['minimiser'] = dict(record='%s|%s' % kmin_rec, adopted='%s|%s' % kmin_lobo, p_record=pobs_rec, p_adopted=pobs_lobo)
REC['family_count'] = FC
# the joint-simulation family value of the record head (independent simulation of the eight counts)
REC['joint_sim_family_record'] = {k: S2['FAM1'][k] for k in ('min_p', 'min_reading', 'family_p', 'family_p_se', 'nsim',
                                                             'bonferroni')}

# ====================================================================== C: S7 expected counts at raised thresholds
log('C: S7 -- expected counts at T >= 5, 5.25, 5.5 and the loudest feature, from the same control-index surveys')
_cf = os.environ.get('N_CAND', os.path.join(CHAIN, 'candidates_r42.csv'))
_c = [r for r in csv.DictReader(open(_cf)) if r['block'] == 'A' and r['kind'] == 'candidate' and r['out_pre'] == 'True']
_c = [r for r in _c if not any(r['eb'] == x['eb'] and x['lo'] - 0.01 <= float(r['f_topo']) <= x['hi'] + 0.01
                               for x in XWIN.values())]
for key, xw in XWIN.items():
    for f in xw['feats']:
        if float(f['T']) >= 5.0 and not f.get('attributed_pre'):
            _c.append(dict(star=WIN[key]['star'], eb=xw['eb'], T=f['T'], f_topo=f['nu_topo_GHz'], src='re-read',
                           out_full=str(not (f.get('attributed') or f.get('screened'))), drift=f.get('drift_Hz_s')))
TLOUD_ROW = max(_c, key=lambda r: float(r['T']))
TLOUD = round(float(TLOUD_ROW['T']), 2)
print('    loudest feature outside the original list: %s %s T %.4f -> threshold %.2f' % (TLOUD_ROW['star'], TLOUD_ROW['eb'],
                                                                                    float(TLOUD_ROW['T']), TLOUD))
THR = (5.0, 5.25, 5.5, TLOUD)
PT, DELTA, TLX = NS['PT'], NS['DELTA'], S2['TL']
NDRAW = NDRAW_FAM
TAILSHARE = 0.02


def surveys(basis, seed, level_share=False):
    """per control index (512) x draw (20): number of windows whose largest feature outside the list reaches each
    threshold; loudest such feature; with and without tail windows.  basis 'record' = control maxima without the
    LOBO shift, 'adopted' = with the shift of the record's section L."""
    rng = np.random.default_rng(seed)
    cnt = {mk: {th: np.zeros((512, NDRAW)) for th in THR} for mk in MASKS}
    loud = {mk: np.zeros((512, NDRAW)) for mk in MASKS}
    loud_nt = {mk: np.zeros((512, NDRAW)) for mk in MASKS}
    perwin = []
    for q in PT:
        t = q['t']
        x = q['vrec'] if basis == 'record' else q['vad']
        xr = q['vrec']
        X = np.repeat(x[:, None], NDRAW, axis=1)
        u1, u2 = rng.random((512, NDRAW)), rng.random((512, NDRAW))
        row = dict(eb=t['eb'], star=t['star'], array=t['array'], lo=q['key'][0][1], hi=q['key'][0][2])
        for mk in MASKS:
            okt = {}
            for th in THR:
                a_ = ALEV[(mk, th)][q['key']] if level_share else t['a_' + mk]
                tl_ = TLEV[(mk, th)] if level_share else TLX['whole'][mk]
                att = u1 < a_
                scr = (u2 >= tl_) & ~att
                for kk, r in q['ret'].items():
                    att[kk, :] = r[mk]['att']
                    scr[kk, :] = r[mk]['scr']
                okt[th] = ~att & ~scr
            for th in THR:
                c = (X >= th) & okt[th]
                cnt[mk][th] += c
                row['e_%s_%.2f' % (mk, th)] = float(c.mean())
            v = np.where(okt[TLOUD], X, 0.0)
            loud[mk] = np.maximum(loud[mk], v)
            tail = float((xr >= TLOUD).mean() * (1 - t['a_' + mk])) >= TAILSHARE
            row['tail_' + mk] = tail
            if not tail:
                loud_nt[mk] = np.maximum(loud_nt[mk], v)
        perwin.append(row)
    out = {}
    for mk in MASKS:
        out[mk] = dict(ge={'%.2f' % th: [int((cnt[mk][th] >= kk).sum()) for kk in range(16)] for th in THR}, ntrial=int(cnt[mk][5.0].size),
                       mean={'%.2f' % th: float(cnt[mk][th].mean()) for th in THR},
                       idx_any={'%.2f' % th: [int((cnt[mk][th] >= kk).any(1).sum()) for kk in range(16)] for th in THR},
                       idx_maxshare={'%.2f' % th: [float((cnt[mk][th] >= kk).mean(1).max()) for kk in range(16)] for th in THR},
                       share_loud=float((loud[mk] >= TLOUD).mean()), median_loud=float(np.median(loud[mk])),
                       share_loud_no_tail=float((loud_nt[mk] >= TLOUD).mean()),
                       n_tail=int(sum(r['tail_' + mk] for r in perwin)),
                       mean_no_tail={'%.2f' % th: float(sum(r['e_%s_%.2f' % (mk, th)] for r in perwin if not r['tail_' + mk]))
                                     for th in THR})
    return out, perwin


WKEYS = {}
for mk in MASKS:
    _Ws = sorted(NS['D']['whole|' + mk]['W'], key=lambda x: (x['block_order'], x['window_order']))
    WKEYS[mk] = [(NS['wk'](w['eb'], w['flo_GHz'], w['fhi_GHz']), NS['canon'](w['star_name'])) for w in _Ws]
ALEV, TLEV, DEGEN = {}, {}, {}
for mk in MASKS:
    LVN = S2['LVNS'][mk]
    for th in THR:
        DEGEN[(mk, th)] = bool(LVN['degenerate'](th))
        try:
            rd = LVN['reading_at'](th, True)
        except Exception as ex:                     # no recorded exceedance outside the list at this level
            print('    level reading at %.2f (%s) not computable (%s): the %.2f shares are used' % (th, mk, ex, THR[-2]))
            DEGEN[(mk, th)] = 'fallback'
            rd = LVN['reading_at'](THR[-2], True)
        flat = [w for b in rd.blocks for w in b]
        assert len(flat) == len(WKEYS[mk])
        ALEV[(mk, th)] = {key: ((w['a'] if rd.EST == 'shrink' else rd.A_MEAS) if w['measured'] else w['grid'])
                          for key, w in zip(WKEYS[mk], flat)}
        TLEV[(mk, th)] = rd.TL_FAC
        if th == 5.0:
            _nt = {key: w['nt'] for key, w in zip(WKEYS[mk], flat)}
            ck('C0 (%s) at T >= 5 the level reading has the comparison windows and their control counts' % LAB[mk],
               all(_nt[k] == WIN[k]['nt'] for k in WIN) and all(abs(ALEV[(mk, th)][k] - WIN[k]['a_' + mk]) < 1e-12 for k in WIN), '')
    print('    %-9s pooled attributed share by threshold: %s; degenerate: %s' % (
        LAB[mk], ', '.join('%.2f: %.2f' % (th, float(np.mean(list(ALEV[(mk, th)].values())))) for th in THR),
        [th for th in THR if DEGEN[(mk, th)]]))
REC['attribution_by_threshold'] = {'%s|%.2f' % (mk, th): dict(mean_share=float(np.mean(list(ALEV[(mk, th)].values()))),
                                                              telluric=TLEV[(mk, th)], degenerate=DEGEN[(mk, th)])
                                   for mk in MASKS for th in THR}
LAD = {}
TAILW = {}
for b, sd, lv in (('record', 4432, False), ('adopted', 4433, False), ('record_level', 4432, True), ('adopted_level', 4433, True)):
    LAD[b], pw = surveys(b.replace('_level', ''), sd, lv)
    TAILW[b] = pw
    for mk in MASKS:
        o = LAD[b][mk]
        mu = o['mean']
        ext = mu['5.50'] * (mu['5.50'] / mu['5.25']) ** ((TLOUD - 5.5) / 0.25) if mu['5.25'] > 0 else float('nan')
        o['extrap_595'] = ext
        o['p_ge1_poisson'] = 1 - math.exp(-mu['%.2f' % TLOUD])
        print('    %-7s %-9s mean count T>=5 %.2f, 5.25 %.2f, 5.5 %.2f, %.2f %.3f (Poisson P(>=1) %.2f); extrapolated from '
              '5.25->5.5: %.3f; share with loudest >= %.2f: %.3f (median loudest %.2f); %d tail windows -> without them: '
              'share %.3f, mean at %.2f %.3f'
              % (b, LAB[mk], mu['5.00'], mu['5.25'], mu['5.50'], TLOUD, mu['%.2f' % TLOUD], o['p_ge1_poisson'], ext,
                 TLOUD, o['share_loud'], o['median_loud'], o['n_tail'], o['share_loud_no_tail'], TLOUD,
                 o['mean_no_tail']['%.2f' % TLOUD]))
print('    (information) C1 the adopted-basis share of surveys with loudest >= the 61 Vir value matches v4.43 (0.55; independent draws, +-0.02)',
   abs(LAD['adopted']['pre']['share_loud'] - float(NS['MAC']['YnPsAllLoud']['value'])) < 0.02,
   '%.3f vs %s' % (LAD['adopted']['pre']['share_loud'], NS['MAC']['YnPsAllLoud']['value']))
print('    (information) C2 the record-basis mean count at T >= 5 matches the pseudo-target mean (v4.43 \\YnPsAllMeanObsRec, +-0.3)',
   abs(LAD['record']['pre']['mean']['5.00'] - float(NS['MAC']['YnPsAllMeanObsRec']['value'])) < 0.3,
   '%.2f vs %s' % (LAD['record']['pre']['mean']['5.00'], NS['MAC']['YnPsAllMeanObsRec']['value']))
# tail windows: who
_tl = [r for r in TAILW['record'] if r['tail_pre']]
_tot = sum(r['e_pre_%.2f' % TLOUD] for r in TAILW['record'])
REC['tail_windows'] = dict(rule='own share of control maxima >= %.2f outside the original list >= %.2f (record)' % (TLOUD, TAILSHARE),
                           windows=sorted(({k: r[k] for k in ('eb', 'star', 'array')} | {'e_loud': r['e_pre_%.2f' % TLOUD]}
                                           for r in _tl), key=lambda r: -r['e_loud']),
                           share_of_expected_at_loud=float(sum(r['e_pre_%.2f' % TLOUD] for r in _tl) / _tot) if _tot else None)
print('    tail windows (original list): %d, carrying %.0f %% of the expected number at T >= %.2f; top: %s'
      % (len(_tl), 100 * (REC['tail_windows']['share_of_expected_at_loud'] or 0), TLOUD,
         ', '.join('%s %s %.3f' % (r['star'], r['eb'][-6:], r['e_loud']) for r in REC['tail_windows']['windows'][:6])))
# where are the recorded (retained-spectrum) control features at the 61 Vir level, and do they lie on a catalogued line?
RETX = {}
for mk in MASKS:
    LVN = S2['LVNS'][mk]
    _rd5 = LVN['reading_at'](5.0, True)
    _flat_jk = [(j, k) for j, b in enumerate(_rd5.blocks) for k, _w in enumerate(b)]
    jk2key = dict(zip(_flat_jk, WKEYS[mk]))
    tails = {r_['eb'] + '|' + r_['star'] for r_ in TAILW['record'] if r_['tail_' + mk]}
    for th in (5.5, TLOUD):
        sc, _tl = LVN['share_counts'](th)
        agg = dict(tail=[0, 0], other=[0, 0])
        for jk, (n_ex, n_in) in sc.items():
            key = jk2key.get(jk)
            t = WIN.get(key) if key else None
            grp = 'tail' if (t is not None and t['eb'] + '|' + t['star'] in tails) else 'other'
            agg[grp][0] += n_ex
            agg[grp][1] += n_in
        RETX['%s|%.2f' % (mk, th)] = agg
        print('    %-9s retained control features T >= %.2f: tail windows %d (%d on a listed line), other windows %d (%d on a line)'
              % (LAB[mk], th, agg['tail'][0], agg['tail'][1], agg['other'][0], agg['other'][1]))
REC['retained_by_level'] = RETX
REC['loudest'] = dict(star=TLOUD_ROW['star'], eb=TLOUD_ROW['eb'], T=float(TLOUD_ROW['T']), threshold=TLOUD)
REC['surveys_ladder'] = LAD

# ====================================================================== D: S8 the threshold ladder, both estimators
log('D: S8 -- the threshold ladder (T >= 5, 5.25, 5.5) with the record and the adopted noise estimate')
LV = S2['LV']
LADDER = []
for mk in MASKS:
    # T >= 5 from the eight-reading machinery
    q_ = S2['_parts']('largest', mk)
    for arr in ('both', '12m', '7m'):
        if arr == 'both':
            obs, er, pr = FAM[('largest', mk)]['obs'], FAM[('largest', mk)]['exp'], FAM[('largest', mk)]['p']
            ea, pa = SCALED[(('largest', mk), 'pt')]['exp'], SCALED[(('largest', mk), 'pt')]['p']
            pal, pah = SCALED[(('largest', mk), 'lo')]['p'], SCALED[(('largest', mk), 'hi')]['p']
        else:
            obs, er, pr, _l = reading(('largest', mk), RREC[(mk, 5.0, '7m')], RREC[(mk, 5.0, '12m')], arr)
            lam = q_['s12'] if arr == '12m' else q_['s7']
            ec = q_['ec12'] if arr == '12m' else q_['ec7']
            rr = {tg: RHOEFF[(mk, 5.0, tg, arr)] for tg in ('point', 'lo', 'hi')}
            ea = ec * rr['point']
            pa = float(gammainc(obs, lam * rr['point']).mean()) if obs else 1.0
            pal = float(gammainc(obs, lam * rr['lo']).mean()) if obs else 1.0
            pah = float(gammainc(obs, lam * rr['hi']).mean()) if obs else 1.0
        LADDER.append(dict(thr=5.0, list=LAB[mk], arrays=arr, obs=obs, exp_rec=er, p_rec=pr, exp_lobo=ea, p_lobo=pa,
                           p_lobo_lo=pal, p_lobo_hi=pah))
    for tl in ('5.25', '5.50'):
        L_ = LV[mk][tl]
        s7, s12, e7, e12 = L_['_s7'], L_['_s12'], L_['_e7'], L_['_e12']
        R7 = {tg: RHOEFF[(mk, float(tl), tg, '7m')] for tg in ('point', 'lo', 'hi')}
        R12 = {tg: RHOEFF[(mk, float(tl), tg, '12m')] for tg in ('point', 'lo', 'hi')}
        for arr in ('both', '12m', '7m'):
            obs0 = L_['all']['obs'] if arr == 'both' else L_[arr]['obs']
            obs = int(obs0 + DLT[('lv' + tl, mk, arr)])

            def lamf(f7, f12):
                return (s7 * f7 + s12 * f12) if arr == 'both' else (s12 * f12 if arr == '12m' else s7 * f7)
            RR7, RR12 = RREC[(mk, float(tl), '7m')], RREC[(mk, float(tl), '12m')]
            er = (e7 * RR7 + e12 * RR12) if arr == 'both' else (e12 * RR12 if arr == '12m' else e7 * RR7)
            pr = float(gammainc(obs, lamf(RR7, RR12)).mean()) if obs else 1.0
            pr_v443 = L_['all']['p'] if arr == 'both' else L_[arr]['p']
            ea = (e7 * R7['point'] + e12 * R12['point']) if arr == 'both' else (e12 * R12['point'] if arr == '12m' else e7 * R7['point'])
            pa = float(gammainc(obs, lamf(R7['point'], R12['point'])).mean()) if obs else 1.0
            pal = float(gammainc(obs, lamf(R7['lo'], R12['lo'])).mean()) if obs else 1.0
            pah = float(gammainc(obs, lamf(R7['hi'], R12['hi'])).mean()) if obs else 1.0
            p1 = (float(gammainc(obs0, lamf(1.0, 1.0)).mean()) if obs0 else 1.0) - pr_v443
            LADDER.append(dict(thr=float(tl), list=LAB[mk], arrays=arr, obs=obs, exp_rec=er, p_rec=pr, exp_lobo=ea, p_lobo=pa,
                               p_lobo_lo=pal, p_lobo_hi=pah, p_rec_from_terms=p1, rho7=R7['point'], rho12=R12['point']))
for r in LADDER:
    print('    T>=%.2f %-9s %-4s %2d | record %5.2f P %.4f | adopted %5.2f P %.4f (%.4f-%.4f) | obs/exp %.2f -> %.2f'
          % (r['thr'], r['list'], r['arrays'], r['obs'], r['exp_rec'], r['p_rec'], r['exp_lobo'], r['p_lobo'], r['p_lobo_lo'],
             r['p_lobo_hi'], r['obs'] / r['exp_rec'] if r['exp_rec'] else float('nan'),
             r['obs'] / r['exp_lobo'] if r['exp_lobo'] else float('nan')))
_chk = [r for r in LADDER if r['thr'] > 5 and r['arrays'] == 'both']
ck('C3 the level terms rebuild the record P of the combined arrays (Poisson over the resampled 7 m + 12 m terms, 1e-9)',
   all(abs(r['p_rec_from_terms']) < 1e-9 for r in _chk), str([round(r['p_rec_from_terms'], 12) for r in _chk]))
with open(os.path.join(OUT, 'ladder.csv'), 'w', newline='') as fh:
    keys = sorted({k for r in LADDER for k in r}, key=lambda k: list(LADDER[-1]).index(k) if k in LADDER[-1] else 99)
    wr = csv.DictWriter(fh, fieldnames=keys)
    wr.writeheader()
    wr.writerows(LADDER)
REC['ladder'] = LADDER

# ====================================================================== F: S6 star-free fields: power, own-factor rows
log('F: S6 -- the power of the star-free comparison to see the excess found at the stars')
PCW = NS['_PCW']
PCX = NS['PCX']


def power(SW, f, nsim=2000, nres=2000, seed=4434):
    SW = [w for w in SW if abs(float(w.get('cont_mJy', 0))) <= 20.0]
    bl = sorted({w['eb'] for w in SW})
    cen_pos = np.array([sum(float(w['cen_n_pos']) for w in SW if w['eb'] == e) for e in bl])
    ctl_pos = np.array([sum(float(w['ctrl_n_pos']) for w in SW if w['eb'] == e) for e in bl])
    ctl_ev = np.array([sum(float(w['ctrl_n_ge5']) for w in SW if w['eb'] == e) for e in bl])
    g = np.random.default_rng(seed)
    pk = g.integers(0, len(bl), (nres, len(bl)))
    lam = f * ctl_ev / ctl_pos * cen_pos
    lo2, lo1 = np.empty(nsim), np.empty(nsim)
    for s in range(nsim):
        cen = g.poisson(lam)
        with np.errstate(divide='ignore', invalid='ignore'):
            d = (cen[pk].sum(1) / cen_pos[pk].sum(1)) / (ctl_ev[pk].sum(1) / ctl_pos[pk].sum(1))
        d = d[np.isfinite(d)]
        lo2[s], lo1[s] = np.percentile(d, 2.5), np.percentile(d, 5)
    return dict(f=f, n_fields=len(bl), n_cen_expected=float(lam.sum()), power_two_sided=float((lo2 > 1).mean()),
                power_one_sided=float((lo1 > 1).mean()), median_lo=float(np.median(lo2)))


POW = {}
for nm, arr in (('SF12', '12m'), ('S5', '7m')):
    if nm not in PCW:
        continue
    for f in (1.0, 1.4, 1.5):
        POW[(arr, f)] = power(PCW[nm], f, seed=4434 + int(10 * f) + (0 if arr == '12m' else 100))
        print('    %-4s f %.1f: %d fields, near-centre events expected %.1f; power (2.5 %% point > 1) %.2f, (5 %% point > 1) %.2f; '
              'median 2.5 %% point %.2f' % (arr, f, POW[(arr, f)]['n_fields'], POW[(arr, f)]['n_cen_expected'],
                                           POW[(arr, f)]['power_two_sided'], POW[(arr, f)]['power_one_sided'], POW[(arr, f)]['median_lo']))
REC['starfree_power'] = {'%s|%.1f' % k: v for k, v in POW.items()}
# offset split: power of the > 1 beam group (expected 2.35 record / adopted)
_off = NS['REC']['lobo_basis_offset']['pre|out']
_crit = int(poisson.isf(0.05, _off['exp'])) + 1
while poisson.sf(_crit - 1, _off['exp']) > 0.05:
    _crit += 1
POW_OFF = dict(exp=_off['exp'], crit=_crit, power=float(poisson.sf(_crit - 1, 1.45 * _off['exp'])))
print('    offset group > 1 beam: expected %.2f, P <= 0.05 needs >= %d; chance of that if the excess were x1.45: %.2f'
      % (_off['exp'], _crit, POW_OFF['power']))
REC['offset_power'] = POW_OFF
# each array x its effective ratio x its own star-free factor drawn per resampling (the record's P20 construction, seed 4344)
_n = S2['_parts']('largest', 'pre')['nboot']
_g = np.random.default_rng(4344)
_fd = {}
for nm, arr in (('S5', '7m'), ('SF12', '12m')):
    v = PCX.get(nm, {}).get('lobo')
    _fd[arr] = v['bands']['n_ge5']['draws'][_g.integers(0, v['bands']['n_ge5']['draws'].size, _n)] if v else np.ones(_n)
OWN, OWNR = {}, {}
_fdr = {}
for nm, arr in (('S5', '7m'), ('SF12', '12m')):
    v = PCX.get(nm, {}).get('rec')
    _fdr[arr] = v['bands']['n_ge5']['draws'][_g.integers(0, v['bands']['n_ge5']['draws'].size, _n)] if v else np.ones(_n)
for mk in MASKS:
    o_, e_, p_, _l = reading(('largest', mk), RHOEFF[(mk, 5.0, 'point', '7m')] * _fd['7m'], RHOEFF[(mk, 5.0, 'point', '12m')] * _fd['12m'])
    OWN[mk] = dict(obs=o_, exp=e_, p=p_)
    o_, e_, p_, _l = reading(('largest', mk), RREC[(mk, 5.0, '7m')] * _fdr['7m'], RREC[(mk, 5.0, '12m')] * _fdr['12m'])
    OWNR[mk] = dict(obs=o_, exp=e_, p=p_)
    print('    each array x its star-free factor (%s): %d vs %.1f P %.3f (record %.1f P %.3f; v4.43 %.1f P %.3f)'
          % (LAB[mk], OWN[mk]['obs'], OWN[mk]['exp'], OWN[mk]['p'], OWNR[mk]['exp'], OWNR[mk]['p'],
             NS['REC']['own_factor_%s' % mk]['exp'], NS['REC']['own_factor_%s' % mk]['p']))
SF = {arr: PCX[nm]['lobo']['bands']['n_ge5'] for nm, arr in (('SF12', '12m'), ('S5', '7m')) if nm in PCX}

# ====================================================================== G: secondary peaks (one sentence, post hoc)
SEC = NS['REC'].get('secondary_lobo')
if SEC:
    _dsec = (DLT[('every', 'full', 'both')] - DLT[('largest', 'full', 'both')])
    SEC['obs_v443'], SEC['exp_v443'] = SEC['obs'], SEC['exp_lobo']
    SEC['obs'] = '%d' % (int(SEC['obs']) + _dsec)
    SEC['exp_lobo'] = SEC['exp_lobo'] * SCE[(('largest', 'full'), 'pt')]['exp'] / SCALED_V443[(('largest', 'full'), 'pt')]['exp']
    SEC['p_poisson_descriptive'] = float(poisson.sf(int(SEC['obs']) - 1, SEC['exp_lobo']))
    print('    secondary peaks: %s found, %.1f expected (adopted), Poisson tail %.3f (descriptive only)'
          % (SEC['obs'], SEC['exp_lobo'], SEC['p_poisson_descriptive']))
REC['secondary'] = SEC

# ====================================================================== H: the null simulation (synthetic data)
log('H: null simulation (synthetic waterfalls, known truth)')
NSD = os.environ.get('N_NULLSIM', os.path.join(OUT, 'nullsim'))
NSIMR = {}
for arr in ('7m', '12m'):
    fs = sorted(glob.glob(os.path.join(NSD, '%s_*.json' % arr)))
    if not fs:
        continue
    W_ = [json.load(open(f)) for f in fs]
    res = dict(n_windows=len(W_), n_excl_median=float(np.median(np.concatenate([w['n_excl'] for w in W_]))))
    g = np.random.default_rng(4431)
    pk = g.integers(0, len(W_), (4000, len(W_)))
    for th in (4.5, 5.0, 5.25, 5.5):
        A = np.array([[np.sum(np.array(w['T_rec']) >= th), np.sum(np.array(w['T_lobo']) >= th),
                       np.sum(np.array(w['T_star']) >= th), np.sum(np.array(w['T_true']) >= th),
                       np.sum(np.array(w['Ts_true']) >= th), len(w['T_rec']), len(w['T_star'])] for w in W_], float)

        def ratios(X):
            rc, rl = X[..., 0].sum(-1) / X[..., 5].sum(-1), X[..., 1].sum(-1) / X[..., 5].sum(-1)
            rs = X[..., 2].sum(-1) / X[..., 6].sum(-1)
            with np.errstate(divide='ignore', invalid='ignore'):
                return rc / rs, rl / rs, rl / rc, rc, rl, rs
        pt = ratios(A)
        bs = ratios(A[pk])
        out = {}
        for i, nm in enumerate(('R_record', 'R_lobo', 'lobo_over_record')):
            d = bs[i][np.isfinite(bs[i])]
            out[nm] = dict(point=float(pt[i]), lo=float(np.percentile(d, 2.5)), hi=float(np.percentile(d, 97.5)))
        out.update(rate_ctrl_record=float(pt[3]), rate_ctrl_lobo=float(pt[4]), rate_star=float(pt[5]),
                   n_ctrl=int(A[:, 5].sum()), n_star=int(A[:, 6].sum()),
                   rate_ctrl_true_sigma=float(A[:, 3].sum() / A[:, 5].sum()), rate_star_true_sigma=float(A[:, 4].sum() / A[:, 6].sum()))
        res['%.2f' % th] = out
        if th == 5.0:
            res['A5'] = A.tolist()                      # r46 N46-3: per synthetic window counts for the joint bootstrap
    r5 = res['5.00']
    res['pass_record'] = bool(r5['R_record']['lo'] <= 1 <= r5['R_record']['hi'])
    res['pass_lobo'] = bool(r5['R_lobo']['lo'] <= 1 <= r5['R_lobo']['hi'])
    NSIMR[arr] = res
    print('    %-4s %d synthetic windows (median %d controls excluded): T>=5 rate star-like %.3f; controls record %.3f, LOBO %.3f; '
          'R_record %.2f (%.2f-%.2f) %s, R_lobo %.2f (%.2f-%.2f) %s; LOBO/record %.2f (measured in the data: %.2f)'
          % (arr, res['n_windows'], res['n_excl_median'], r5['rate_star'], r5['rate_ctrl_record'], r5['rate_ctrl_lobo'],
             r5['R_record']['point'], r5['R_record']['lo'], r5['R_record']['hi'], 'PASS' if res['pass_record'] else 'FAIL',
             r5['R_lobo']['point'], r5['R_lobo']['lo'], r5['R_lobo']['hi'], 'PASS' if res['pass_lobo'] else 'FAIL',
             r5['lobo_over_record']['point'], RHO[('blind', arr)][5.0]['point']))
REC['null_simulation'] = NSIMR

# ====================================================================== K: r45 items (rules_r45 N1-N8) -> k_r45.py
log('K: r45 items (inventory, range, per-window false-alarm probabilities, HD 14055, membership, five-row table)')
NSF = {a: NSIMR[a]['5.00']['R_lobo']['point'] for a in NSIMR}
N2 = {}
for mk in MASKS:
    k_ = ('largest', mk)
    f7h, f12h = RHOEFF[(mk, 5.0, 'hi', '7m')] / NSF['7m'], RHOEFF[(mk, 5.0, 'hi', '12m')] / NSF['12m']
    o_, e_, p_, l_ = reading(k_, f7h, f12h)
    N2[mk] = dict(obs=o_, exp_hi=e_, p_hi=p_, f7_hi=f7h, f12_hi=f12h)
    o_, e_, p_, l_ = reading(k_, RHOEFF[(mk, 5.0, 'point', '7m')], RHOEFF[(mk, 5.0, 'point', '12m')])
    N2[mk].update(exp_pt=e_, p_pt=p_, lam_pt=l_[::max(1, l_.size // 4000)].tolist())
    o_, e_, p_, l_ = reading(k_, RHOEFF[(mk, 5.0, 'lo', '7m')], RHOEFF[(mk, 5.0, 'lo', '12m')])
    N2[mk].update(exp_lo=e_, p_lo=p_)
    for arr in ('7m', '12m'):
        q_ = S2['_parts']('largest', mk)
        N2[mk]['ec_' + arr] = float(q_['ec7'] if arr == '7m' else q_['ec12'])
_rows_pre = {mk: {r['key']: r for r in NS['D']['whole|' + mk]['rows']} for mk in MASKS}
KW = []
for q in PT:
    key, t = q['key'], q['t']
    d = dict(eb=t['eb'], star=t['star'], array=t['array'], lo=key[0][1], hi=key[0][2], adkind=q['adkind'],
             n=t['n'], nt=t['nt'], cat=t['cat'], vad=q['vad'].tolist(), vrec=q['vrec'].tolist(),
             lobo_share=(match[key]['lobo'][5.0] if key in match else None), x_reread=key in XWIN,
             has_ac=bool(t.get('ac')), ac_key=(str(t['ac']['key']) if t.get('ac') else None))
    for mk in MASKS:
        wt = win_terms(mk, 5.0, True)[key]
        d['p_' + mk], d['f_' + mk] = wt
        d['prec_' + mk] = p_rec(key, 5.0, wt[0])
        d['a_' + mk] = t['a_' + mk]
        if key in XWIN:
            d['obs_' + mk] = newcounts(XWIN[key]['feats'], mk)[0]
        else:
            r_ = _rows_pre[mk].get(t['ac']['key']) if t.get('ac') else None
            d['obs_' + mk] = int(r_.get('star_largest_counted_' + mk, 0)) if r_ else 0
    KW.append(d)
KIN = dict(windows=KW, rho={'%s|%s' % (a, tg): RHO[('blind', a)][5.0][tg] for a in ('7m', '12m') for tg in ('point', 'lo', 'hi')},
           rhoeff={'%s|%s|%s' % (mk, tg, a): RHOEFF[(mk, 5.0, tg, a)] for mk in MASKS for tg in ('point', 'lo', 'hi') for a in ('7m', '12m')},
           n2=N2, nsf=NSF, nsim=NSIMR, fam=FC, ps_e=PS_E, ps_r=PS_R, lad=LAD, ladder=LADDER, own=OWN, ownr=OWNR,
           own_fac={a: [float(np.median(_fd[a])), float(np.median(_fdr[a]))] for a in ('7m', '12m')},
           cands=[dict(star=r['star'], eb=r['eb'], T=float(r['T']), f_topo=float(r['f_topo']), out_full=(str(r.get('out_full')) == 'True'),
                       src=r.get('src', 'record'), drift=(float(r['drift']) if r.get('drift') not in (None, '') else float('nan'))) for r in _c],
           tloud=dict(star=TLOUD_ROW['star'], eb=TLOUD_ROW['eb'], T=float(TLOUD_ROW['T']), thr=TLOUD),
           eight=EIGHT, fam_main=dict((('%s|%s' % k), v) for k, v in FAM.items()),
           sce={'%s|%s|%s' % (k[0][0], k[0][1], k[1]): dict(obs=v['obs'], exp=v['exp'], p=v['p']) for k, v in SCE.items()},
           kmin=dict(record='%s|%s' % kmin_rec, adopted='%s|%s' % kmin_lobo, p_record=pobs_rec, p_adopted=pobs_lobo),
           chain=CHAIN, ndraw=NDRAW_FAM,
           tailw={b: TAILW[b] for b in ('adopted_level', 'adopted')},
           rho_all={'%s|%.2f|%s' % (a, th, tg): RHO[('blind', a)][th][tg] for a in ('7m', '12m') for th in (5.0,) for tg in ('point', 'lo', 'hi')},
           row_keys_example=sorted(next(iter(_rows_pre['pre'].values())).keys()) if _rows_pre['pre'] else [],
           rows_pre={mk: {str(k): {kk: v for kk, v in r.items() if isinstance(v, (int, float, str, bool))} for k, r in _rows_pre[mk].items()} for mk in MASKS},
           xwin={'%s|%.3f' % (k[0][0], k[0][1]): dict(T=v['T'], feats=v['feats']) for k, v in XWIN.items()})
import pickle
pickle.dump(KIN, open(os.path.join(OUT, 'kin_r46.pkl'), 'wb'))
_K = {'KIN': KIN, 'm': m, 'ck': ck, 'log': log, 'pfm': pfm, 'OUT': OUT, 'REC': REC, 'MAC': MAC, '__name__': 'k_in_n46'}
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'k_r46.py')).read(), 'k_r46.py', 'exec'), _K)

# ====================================================================== I: macros
log('I: macros')
EX = {('largest', 'pre'): 'LrgOrig', ('largest', 'full'): 'LrgExp', ('nearest', 'pre'): 'NearOrig',
      ('nearest', 'full'): 'NearExp', ('any', 'pre'): 'AnyOrig', ('any', 'full'): 'AnyExp', ('every', 'pre'): 'EveryOrig',
      ('every', 'full'): 'EveryExp'}
for k in ORDER:
    t = EX[k]
    m('Rn%sObs' % t, '%d' % FAM[k]['obs'], '%s, %s line list: found' % (RULE[k[0]], LAB[k[1]]))
    m('Rn%sExpRec' % t, f1(FAM[k]['exp']), '... expected, noise estimated from all control positions')
    m('Rn%sPRec' % t, pfm(FAM[k]['p']), '... P (Poisson tail averaged over the EB-resampled expectation)')
    m('Rn%sExp' % t, f1(SCALED[(k, 'pt')]['exp']), '... expected, adopted noise estimate (each position without its own beam)')
    m('Rn%sP' % t, pfm(SCALED[(k, 'pt')]['p']), '... P, adopted estimate')
    m('Rn%sExpLo' % t, f1(SCALED[(k, 'lo')]['exp']), '... expected at the lower end of the measured ratio interval')
    m('Rn%sExpHi' % t, f1(SCALED[(k, 'hi')]['exp']), '... expected at the upper end')
    m('Rn%sPLo' % t, pfm(SCALED[(k, 'lo')]['p']), '... P at the lower end of the ratio interval')
    m('Rn%sPHi' % t, pfm(SCALED[(k, 'hi')]['p']), '... P at the upper end of the ratio interval')
for mk, L_ in (('pre', 'Orig'), ('full', 'Exp')):
    for arr, A_ in (('7m', 'Sev'), ('12m', 'Twl')):
        r = [x for x in LADDER if x['thr'] == 5.0 and x['list'] == LAB[mk] and x['arrays'] == arr][0]
        m('Rn%s%sObs' % (A_, L_), '%d' % r['obs'], '%s windows, largest feature, %s list: found' % (arr, LAB[mk]))
        m('Rn%s%sExpRec' % (A_, L_), f1(r['exp_rec']), '... expected, record noise estimate')
        m('Rn%s%sPRec' % (A_, L_), pfm(r['p_rec']), '... P, record estimate')
        m('Rn%s%sExp' % (A_, L_), f1(r['exp_lobo']), '... expected, adopted estimate')
        m('Rn%s%sP' % (A_, L_), pfm(r['p_lobo']), '... P, adopted estimate')
    for tl, T_ in ((5.25, 'Q'), (5.5, 'H')):
        for arr, A_ in (('both', 'Both'), ('12m', 'Twl'), ('7m', 'Sev')):
            r = [x for x in LADDER if x['thr'] == tl and x['list'] == LAB[mk] and x['arrays'] == arr][0]
            m('RnLv%s%s%sObs' % (T_, A_, L_), '%d' % r['obs'], 'T >= %.2f, %s, %s list: found' % (tl, arr, LAB[mk]))
            m('RnLv%s%s%sExpRec' % (T_, A_, L_), f1(r['exp_rec']), '... expected, record estimate')
            m('RnLv%s%s%sPRec' % (T_, A_, L_), pfm(r['p_rec']), '... P, record estimate')
            m('RnLv%s%s%sExp' % (T_, A_, L_), f1(r['exp_lobo']), '... expected, adopted estimate (ratio measured at this threshold)')
            m('RnLv%s%s%sP' % (T_, A_, L_), pfm(r['p_lobo']), '... P, adopted estimate')
            m('RnLv%s%s%sPLo' % (T_, A_, L_), pfm(r['p_lobo_lo']), '... P at the lower end of the ratio interval')
            m('RnLv%s%s%sPHi' % (T_, A_, L_), pfm(r['p_lobo_hi']), '... P at the upper end of the ratio interval')
_ratio = {(r['thr'], r['list'], r['arrays']): r for r in LADDER}
for tl, T_ in ((5.0, 'F'), (5.25, 'Q'), (5.5, 'H')):
    r = _ratio[(tl, 'original', 'both')]
    m('RnRatio%sRec' % T_, '%.1f' % (r['obs'] / r['exp_rec']), 'found / expected, T >= %.2f, both arrays, original list, record' % tl)
    m('RnRatio%s' % T_, '%.1f' % (r['obs'] / r['exp_lobo']), '... adopted estimate')
# minimiser and family
_mn = {'every': 'every feature', 'any': 'any feature in a window', 'largest': 'largest feature in each window',
       'nearest': 'largest feature in the nearest field'}
m('RnMinRule', _mn[kmin_lobo[0]], 'the way of counting with the smallest P (adopted estimate)')
m('RnMinList', LAB[kmin_lobo[1]], '... its line list')
m('RnMinListPaper', {'pre': 'short', 'full': 'full'}[kmin_lobo[1]], '... its line list, paper vocabulary')
m('RnMinObs', '%d' % FAM[kmin_lobo]['obs'], '... found')
m('RnMinExp', f1(SCALED[(kmin_lobo, 'pt')]['exp']), '... expected (adopted)')
m('RnMinP', pfm(pobs_lobo), '... its P (adopted): the smallest of the eight')
m('RnMinRuleRec', _mn[kmin_rec[0]], 'the way of counting with the smallest P (record estimate)')
m('RnMinListRec', LAB[kmin_rec[1]], '... its line list')
m('RnMinPRec', pfm(pobs_rec), '... its P (record)')
for b, B_ in (('adopted', ''), ('record', 'Rec')):
    v = FC[b]
    m('RnFamP%s' % B_, pfm(v['family_p']), 'chance that the smallest of the eight P is this small when noise alone acts (%s)' % b)
    m('RnFamK%s' % B_, '{:,}'.format(v['K']).replace(',', '{,}'), 'trials (control positions x attribution draws) with a smallest P at or below the observed (%s)' % b)
    m('RnFamN%s' % B_, '{:,}'.format(v['N']).replace(',', '{,}'), 'trials in all (512 control positions x 20 draws)')
    m('RnFamKpos%s' % B_, '%d' % v['k_any'], 'control positions (of 512) giving such a smallest P in at least one draw (%s)' % b)
    m('RnFamKhalf%s' % B_, '%d' % v['k_half'], 'control positions (of 512) giving it in at least half of the draws (%s)' % b)
m('RnNCtrl', '512', 'control positions per window')
# S7 (plain: attribution share at T >= 5 for every threshold, as v4.43; Lev: the share at each threshold, as the level rows)
for b, B_ in (('adopted', ''), ('record', 'Rec'), ('adopted_level', 'Lev'), ('record_level', 'LevRec')):
    for mk, L_ in (('pre', 'Orig'), ('full', 'Exp')):
        o = LAD[b][mk]
        for th, T_ in ((5.0, 'F'), (5.25, 'Q'), (5.5, 'H'), (TLOUD, 'Loud')):
            m('RnNoise%s%s%s' % (T_, L_, B_), '%.2f' % o['mean']['%.2f' % th] if th >= 5.5 else f1(o['mean']['%.2f' % th]),
              'noise alone: mean number of windows whose largest feature outside the %s list reaches T >= %.2f (%s)' % (LAB[mk], th, b))
        m('RnLoudShare%s%s' % (L_, B_), '%.2f' % o['share_loud'], 'share of noise-only surveys whose loudest feature reaches the 61 Vir value (%s, %s list)' % (b, LAB[mk]))
        m('RnLoudShareNoTail%s%s' % (L_, B_), '%.2f' % o['share_loud_no_tail'], '... without the tail windows')
        m('RnLoudMedian%s%s' % (L_, B_), '%.2f' % o['median_loud'], 'median loudest feature of a noise-only survey')
        m('RnTailN%s%s' % (L_, B_), '%d' % o['n_tail'], 'tail windows (own control share >= %.2f at the 61 Vir value)' % TAILSHARE)
        m('RnExtrap%s%s' % (L_, B_), '%.2f' % o['extrap_595'], 'mean at the 61 Vir value extrapolated geometrically from 5.25 and 5.5')
for mk, L_ in (('pre', 'Orig'), ('full', 'Exp')):
    for th, T_ in ((5.5, 'H'), (TLOUD, 'Loud')):
        a_ = RETX['%s|%.2f' % (mk, th)]
        m('RnRet%s%sTail' % (T_, L_), '%d' % a_['tail'][0], 'recorded control features at T >= %.2f in the tail windows (%s list)' % (th, LAB[mk]))
        m('RnRet%s%sTailLine' % (T_, L_), '%d' % a_['tail'][1], '... of them on a listed line')
        m('RnRet%s%sOther' % (T_, L_), '%d' % a_['other'][0], 'recorded control features at T >= %.2f in the other windows' % th)
        m('RnRet%s%sOtherLine' % (T_, L_), '%d' % a_['other'][1], '... of them on a listed line')
m('RnLoudT', '%.2f' % TLOUD, 'the loudest feature outside the original list (61 Vir)')
m('RnTailFrac', '%.0f' % (100 * (REC['tail_windows']['share_of_expected_at_loud'] or 0)),
  'per cent of the noise expectation at the 61 Vir value carried by the tail windows (original list, record)')
# S9
for mk, L_ in (('pre', 'Orig'), ('full', 'Exp')):
    h, hl, hh = (HYB[(mk, tg, True)] for tg in ('point', 'lo', 'hi'))
    u, ul, uh = (HYB[(mk, tg, False)] for tg in ('point', 'lo', 'hi'))
    m('RnMix%sExp' % L_, f1(h['exp']), 'expected, adopted estimate: measured windows with their own value, the rest scaled (%s)' % LAB[mk])
    m('RnMix%sP' % L_, pfm(h['p']), '... P')
    m('RnMix%sExpLo' % L_, f1(hl['exp']), '... at the lower end of the scaling ratio')
    m('RnMix%sExpHi' % L_, f1(hh['exp']), '... at the upper end')
    m('RnMix%sPLo' % L_, pfm(hl['p']), '... P lower end')
    m('RnMix%sPHi' % L_, pfm(hh['p']), '... P upper end')
    m('RnUnshrunk%sExp' % L_, f1(u['exp']), 'adopted estimate with each window its own attributed share (no pull to the pooled share)')
    m('RnUnshrunk%sP' % L_, pfm(u['p']), '... P')
    m('RnUnshrunk%sExpRec' % L_, f1(u['exp_record_basis']), 'record estimate with each window its own attributed share')
    m('RnUnshrunk%sPRec' % L_, pfm(u['p_record_basis']), '... P')
for arr, A_ in (('7m', 'Sev'), ('12m', 'Twl')):
    m('RnRhoEff%s' % A_, '%.2f' % RHOEFF[('pre', 5.0, 'point', arr)], '%s: effective adopted / record ratio (measured windows in place, the rest scaled)' % arr)
m('RnFamPAllScaled', pfm(FC['adopted_v443']['family_p']), 'the family value on the all-scaled basis (v4.43 construction), for the changelog')
m('RnNMeasured', '%d' % NMEAS, 'windows in which the adopted noise estimate is measured directly')
m('RnNWindows', '%d' % len(WIN), 'windows in the comparison')
for arr, A_ in (('7m', 'Sev'), ('12m', 'Twl')):
    rr = RHO[('blind', arr)][5.0]
    m('RnRho%s' % A_, '%.2f' % rr['point'], '%s: rate of control features at T >= 5, adopted / record estimate' % arr)
    m('RnRho%sLo' % A_, '%.2f' % rr['lo'], '... 2.5 per cent point')
    m('RnRho%sHi' % A_, '%.2f' % rr['hi'], '... 97.5 per cent point')
    m('RnRho%sNWin' % A_, '%d' % rr['n_win'], '... windows measured')
# S6
for arr, A_ in (('12m', 'Twl'), ('7m', 'Sev')):
    if arr in SF:
        m('RnSf%s' % A_, '%.2f' % SF[arr]['point'], '%s star-free fields: rate of features near the phase centre / at control positions (T >= 5)' % arr)
        m('RnSf%sLo' % A_, '%.2f' % SF[arr]['lo'], '... 2.5 per cent point')
        m('RnSf%sHi' % A_, '%.2f' % SF[arr]['hi'], '... 97.5 per cent point')
    for f, F_ in ((1.4, 'A'), (1.5, 'B')):
        if (arr, f) in POW:
            m('RnPow%s%s' % (A_, F_), '%.2f' % POW[(arr, f)]['power_two_sided'], 'chance the %s star-free fields would show a near-centre excess of x%.1f (interval above 1)' % (arr, f))
            m('RnPow%s%sOne' % (A_, F_), '%.2f' % POW[(arr, f)]['power_one_sided'], '... one-sided 95 per cent')
m('RnPowOff', '%.2f' % POW_OFF['power'], 'chance the offset group (> 1 beam) would show P <= 0.05 for a x1.45 excess')
m('RnTwlExcess', '%.1f' % (_ratio[(5.0, 'original', '12m')]['obs'] / _ratio[(5.0, 'original', '12m')]['exp_lobo']), '12 m found / expected (adopted)')
for mk, L_ in (('pre', 'Orig'), ('full', 'Exp')):
    m('RnOwn%sExp' % L_, f1(OWN[mk]['exp']), 'expected with each array scaled by its star-free factor (adopted estimate)')
    m('RnOwn%sP' % L_, pfm(OWN[mk]['p']), '... P')
    m('RnOwn%sExpRec' % L_, f1(OWNR[mk]['exp']), '... record estimate')
    m('RnOwn%sPRec' % L_, pfm(OWNR[mk]['p']), '... P, record estimate')
if SEC:
    m('RnSecObs', '%s' % SEC['obs'], 'second features above threshold in a window, outside the expanded list: found')
    m('RnSecExp', f1(SEC['exp_lobo']), '... expected (adopted)')
    m('RnSecP', pfm(SEC['p_poisson_descriptive']), '... Poisson tail (descriptive; the class was defined after inspection)')
for arr, A_ in (('7m', 'Sev'), ('12m', 'Twl')):
    if arr in NSIMR:
        r5 = NSIMR[arr]['5.00']
        m('RnSim%sN' % A_, '%d' % NSIMR[arr]['n_windows'], 'synthetic noise-only windows with the %s control geometry' % arr)
        for nm, N_ in (('R_record', 'Rec'), ('R_lobo', 'Lobo'), ('lobo_over_record', 'Ratio')):
            m('RnSim%s%s' % (A_, N_), '%.2f' % r5[nm]['point'], '%s synthetic: %s at T >= 5' % (arr, nm))
            m('RnSim%s%sLo' % (A_, N_), '%.2f' % r5[nm]['lo'], '... 2.5 per cent point')
            m('RnSim%s%sHi' % (A_, N_), '%.2f' % r5[nm]['hi'], '... 97.5 per cent point')

# ====================================================================== J: Table 4 fragment
log('J: Table 4 fragment (compact; every reading under both noise estimates)')


def cell(k, mk):
    return k + mk


ROWS = [('Largest feature in each window, both arrays', 'Lrg'), ('\\quad 7\\,m windows', 'Sev'), ('\\quad 12\\,m windows', 'Twl'),
        ('Largest feature, mosaic pointing nearest the star', 'Near'), ('Any feature in a window', 'Any'), ('Every feature in a window', 'Every')]
L = []
L.append('%% GENERATED by n_r46.py (v4.56 N) -- do not hand-edit.')
L.append('\\begin{table*}\n\\centering\n\\footnotesize')
L.append('\\caption{Comparison of the candidates with noise. $N$ is the number of windows whose feature passes the detection '
         'threshold $T$ at the star and lies near no line of the short or the full line list; $\\bar N$ is the number '
         'expected from noise alone, estimated from the 512 control positions of each window, and $P$ is the chance of at least '
         '$N$ from noise alone. $\\bar N_{\\rm all}$ takes the noise at each position from all control positions; $\\bar N$ '
         'leaves out the control positions within one synthesized beam of the position tested, the estimate we adopt. '
         '$\\bar N$ is given to 0.1 and $P$ to two significant figures. The last three rows give the smallest $P$ of the four '
         'ways of counting with both line lists (both arrays together), the chance that noise alone gives one as small, and the '
         'main count with each array\'s expectation scaled by the rate measured near the phase centre of fields without a star.}')
L.append('\\label{tab:chance}\n\\setlength{\\tabcolsep}{3.5pt}')
L.append('\\begin{tabular}{@{}lrrrrrcrrrrr@{}}\n\\hline')
L.append(' & \\multicolumn{5}{c}{Short line list} & & \\multicolumn{5}{c}{Full line list} \\\\')
L.append('\\cline{2-6}\\cline{8-12}')
L.append('Way of counting & $N$ & $\\bar N_{\\rm all}$ & $P$ & $\\bar N$ & $P$ & & $N$ & $\\bar N_{\\rm all}$ & $P$ & $\\bar N$ & $P$ \\\\\n\\hline')
L.append('\\multicolumn{12}{@{}l}{\\emph{Detection threshold $T\\ge5$}} \\\\')
for lab, key in ROWS:
    cells = []
    for L_ in ('Orig', 'Exp'):
        if key in ('Sev', 'Twl'):
            b = 'Rn%s%s' % (key, L_)
        else:
            b = 'Rn%s%s' % (key, L_)
        cells.append('\\%sObs & \\%sExpRec & \\%sPRec & \\%sExp & \\%sP' % ((b,) * 5))
    L.append('%s & %s & & %s \\\\' % (lab, cells[0], cells[1]))
L.append('\\multicolumn{12}{@{}l}{\\emph{Raised thresholds, largest feature in each window}} \\\\')
for tl, T_, TL_ in ((5.25, 'Q', '5.25'), (5.5, 'H', '5.5')):
    for A_, al in (('Both', 'both arrays'), ('Twl', '12\\,m windows')):
        cells = ['\\%s & \\%s & \\%s & \\%s & \\%s' % tuple('RnLv%s%s%s%s' % (T_, A_, L_, s) for s in ('Obs', 'ExpRec', 'PRec', 'Exp', 'P'))
                 for L_ in ('Orig', 'Exp')]
        L.append('$T\\ge%s$, %s & %s & & %s \\\\' % (TL_, al, cells[0], cells[1]))
L.append('\\hline')
L.append('\\multicolumn{12}{@{}l}{Smallest of the eight $P$ above: \\RnMinPRec\\ '
         '(all positions); \\RnMinP\\ (adopted; \\RnMinRule, \\RnMinListPaper\\ list)} \\\\')
L.append('\\multicolumn{12}{@{}l}{Chance that noise alone gives so small a smallest $P$: \\RnFamPRec\\ (all positions); '
         '\\RnFamP\\ (adopted)} \\\\')
L.append('Each array scaled by the rate in fields without a star & \\RnLrgOrigObs & \\RnOwnOrigExpRec & \\RnOwnOrigPRec & \\RnOwnOrigExp & '
         '\\RnOwnOrigP & & \\RnLrgExpObs & \\RnOwnExpExpRec & \\RnOwnExpPRec & \\RnOwnExpExp & \\RnOwnExpP \\\\')
L.append('\\hline\n\\end{tabular}\n\\end{table*}')
TAB = '\n'.join(L) + '\n'
TAB = TAB.replace('\\Rn', '\\Kn')
open(os.path.join(OUT, 'tab_chance_all_r46.tex'), 'w').write(TAB)
import re as _re
_used = set(_re.findall(r'\\(Kn[A-Za-z]+)', TAB))
ck('J1 every Table 4 cell is an n_r44 macro', _used <= set(MAC), str(sorted(_used - set(MAC))))

# ====================================================================== output
with open(os.path.join(OUT, 'survey_numbers_round%d.tex' % ROUND), 'w') as fh:
    fh.write('%% GENERATED by n_r46.py (v4.56 N, round %d) -- do not hand-edit\n' % ROUND)
    for k, v in MAC.items():
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, v['value'], v['meaning'][:150]))
json.dump(MAC, open(os.path.join(OUT, 'macros_N.json'), 'w'), indent=1)
json.dump(REC, open(os.path.join(OUT, 'n_r46.json'), 'w'), indent=1,
          default=lambda o: o.tolist() if hasattr(o, 'tolist') else (bool(o) if isinstance(o, np.bool_) else str(o)))
print('n_r46: %d macros; checks %s; %.0f s' % (len(MAC), 'ALL PASS' if not FAIL else 'FAILED: %s' % FAIL, time.time() - T0), flush=True)
sys.exit(1 if FAIL else 0)
