#!/usr/bin/env python3
r"""Round 4240 (r42-S2, WP-B2): THE SURPLUS OF WEAK CANDIDATES UNDER THE FROZEN RULES (FREEZE_r42.md).
  -> numbers/survey_numbers_round4240.tex (\Sr macros), s2_r42.json, s2_family_r42.csv, s2_pcgrid_r42.csv,
     tab_chance_full_r42.tex (every reading; drawn by fig_n4_r38.py), tab_chance_r42.tex (the essential readings)

Every P here is EXPLORATORY (FREEZE_r42 section 3/11: the counting rules, the 7 m / 12 m split and the phase-centre
model were chosen after the data were seen).

INPUTS (all produced earlier in make; nothing typed):
  chance_resample_r30.json, chance_v414.json, *_fieldnarrow.json            the full mask (FREEZE M1-M5, R1-R3)
  chance_resample_r30_maskpre.json, chance_v414_maskpre.json,
  chance_resample_r30_fieldnarrow_maskpre.json, chance_v414_fieldnarrow_maskpre.json
                                       the PRE-INSPECTION mask (F0-D1): written by `chance_v414.py --mask pre` and
                                       `chance_v414.py --field narrow --mask pre` (premask_r42.PRE, no screen)
  r15inputs/cells, r36inputs/anycell_r36.json, r39inputs/T1/prof_T1.json   retained profiles (t1d/t1_lv/t1_nz inputs)
  r39inputs_T7/ (t1d_basis_r39)        the window basis: every window read at the star
  r40inputs_R1/pc_test.json            the star-free 7 m fields (PRESTATED_R1a primary set)
  t1d_family_r39.json, t1_lv_r39.json, t1_nz_r39.json   the record's full-mask values (checks S0, S5, S9)
  holdout_export_v381.json + chancegrid_r34.json / quality_r19.json macros   the additional observations (step 5)

STEPS (INSTRUCTIONS_r42 WP-B2):
  1  the four counting rules x {pre-inspection mask (main), full mask (alternative)}: observed, expected, P
     (t1d_family_r39's computation executed with the masks swapped; anycell_r36's head with the pre list, no screen).
  2  the family of eight by MINIMUM P inside 10^6 joint null simulations (seed 4242): per window one uniform deciding
     the exceedance (shared by the two field readings), one deciding attribution under both nested masks, one the
     screen (full mask only), one the secondary groups; per-simulation expectation multiplier drawn from the main
     reading's block resampling.  Family P = share of simulations whose smallest P (each reading's own P function)
     is at or below the observed smallest P.  Also with the empirical tails of the simulation itself.
  3  the phase-centre factor in the star-free 7 m fields BELOW (4 <= T < 5) and ABOVE (T >= 5; also >= 5.25, >= 5.5)
     the threshold, block resampling (20,000 draws, seed 4243); P of the main / alternative reading and of the family
     over the supported range (2.5-97.5 per cent of the above-threshold factor, and 1.0), and with the factor drawn per
     simulation (seed 4244); the uncorrected P beside it.  The freeze's extra-field rule (section 5) is evaluated.
  4  12 m alone at T >= 5.25 and >= 5.5, no factor (t1_lv_r39's level computation, every term at the level), both
     masks; combined 7 m + 12 m with the factor on the 7 m term only (factor at the same level; at T >= 5 as variant).
  5  the additional observations (reserved blocks; blocks added later): reported separately (the freeze fixes the
     window set of the comparison) and, for information, pooled with the main count under the full mask.
  6  clustering of secondary peaks: uniform-rate model (Fisher, t1_nz_r39) and two window-dependent noise models
     (seed 4246): (a) per window, shrunk to the pooled share (beta-binomial, as the attributed share); (b) the chance
     of a second group grows with the position's own count of near-threshold noise peaks (4 <= T < 5), fitted on the
     control exceedances and applied to each star window; (c) the same with the window's control exceedance rate
     (share of its 512 control maxima at T >= 5) as the covariate.
ASSERTIONS S0-S9 (drives: 1 S0, 2 S1, 10 S2, 3 S3, 4 S4, 5 S5, 6 S6, 7 S7, 8 S8, 9 S9; --drive N runs with 20,000
simulations unless --nsim is given, and writes nothing).
RERUN (e.g. on WP-A3's windows once integrated): s2_rerun_r42.sh (the two chance_v414 pre-inspection runs, this
generator, fig_n4_r38.py).  Further star-free fields (freeze section 5): env S2_EXTRA_FIELDS=<json>.
    python3 s2_r42.py [--drive N] [--nsim N]
"""
import collections
import copy
import csv
import json
import math
import os
import re
import sys
import time

import numpy as np
from scipy.special import gammainc
from scipy.stats import binom, fisher_exact, poisson

HERE = os.path.dirname(os.path.abspath(__file__))
CHAIN = os.environ.get('T1_CHAIN', HERE)
ROUND = 4240
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else None
NSIM = int(sys.argv[sys.argv.index('--nsim') + 1]) if '--nsim' in sys.argv else (1000000 if DRIVE is None else 20000)
CHUNK = 20000
SEED_MINP, SEED_PC, SEED_PCDRAW, SEED_CLUS = 4242, 4243, 4244, 4246
NPC = 20000
J = lambda p: json.load(open(os.path.join(CHAIN, p)))  # noqa: E731
FAIL, M, REC = [], {}, {}
T0 = time.time()


def ck(label, ok, detail=''):
    print('  %-78s %s  %s' % (label[:78], 'PASS' if ok else 'FAIL', detail), flush=True)
    if not ok:
        FAIL.append(label.split()[0])


def m(k, v, meaning=''):
    assert k.startswith('Sr') and k.isalpha() and k not in M, k
    M[k] = (v, meaning)


def pfm(p):
    if p < 0.001:
        return '%.4f' % max(p, 1e-4)      # Monte Carlo resolution; printed as 0.0001 at the floor
    return ('%.2g' % p) if p < 0.1 else ('%.2f' % p)


def log(s):
    print('[%5.0fs] %s' % (time.time() - T0, s), flush=True)


def exec_src(fname, stop, name, subs=(), inject=None):
    src0 = open(os.path.join(CHAIN, fname)).read()
    src = src0[:src0.index(stop)] if stop else src0
    for a, b in subs:
        assert src.count(a) == 1, (fname, a[:70], src.count(a))
        src = src.replace(a, b)
    ns = {'__file__': os.path.join(CHAIN, fname), '__name__': name}
    ns.update(inject or {})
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


for f in ('chance_resample_r30_maskpre.json', 'chance_v414_maskpre.json',
          'chance_resample_r30_fieldnarrow_maskpre.json', 'chance_v414_fieldnarrow_maskpre.json'):
    assert os.path.exists(os.path.join(CHAIN, f)), ('run chance_v414.py --mask pre [--field narrow] first', f)
import premask_r42 as PM  # noqa: E402

# ====================================================================== step 1: the readings under the two masks
log('step 1: t1d_family_r39 head (record basis, full mask), anycell_r36 head with the pre-inspection list')
T = exec_src('t1d_family_r39.py', '# ------------------------------------------------------------------ F1:', 't1d_s2')
ck('S0a t1d_family_r39\'s own head checks pass (anycell in both record readings)', not T['FAIL'], str(T['FAIL']))
CE, CR, DB, META = T['CE'], T['CR'], T['DB'], T['META']
SUBS_PRE = [("RS = J('chance_resample_r30.json')", "RS = J('chance_resample_r30_maskpre.json')"),
            ("CV = J('chance_v414.json')", "CV = J('chance_v414_maskpre.json')"),
            ("REST = np.array(sorted(v[0] for v in mf.TRANS.values()))",
             "import premask_r42 as _pm\nPRE = dict(_pm.PRE)\nREST = np.array(sorted(v[0] for v in PRE.values()))"),
            ("nm, _f0, dv = mf.nearest(fstar(w, f_topo))", "nm, _f0, dv = mf.nearest(fstar(w, f_topo), PRE)"),
            ("    return bool(np.min(np.abs(TL_ARR - f_topo * 1e3)) <= TL_RAD)",
             "    return False   # r42-S2: no atmospheric screen in the pre-inspection reading"),
            ("len(S_PRIM) == CV['observed'] == int(tv('CeObs'))", "len(S_PRIM) == CV['observed']"),
            ("N_SEC_STAR == int(tv('CkNSecondary')) and len(S_SECN) == int(tv('CkNSecUnattr'))",
             "N_SEC_STAR == int(tv('CkNSecondary'))")]
NSM = {'full': T['NS']['with_SO'], 'pre': T['exec_head']('anycell_r36.py', "m('AcRulePrimary'", 'ac_pre', SUBS_PRE)}
ck('S0b anycell_r36 with the pre-inspection list: its own checks pass (X1 vs the --mask pre export, X1b bit for bit)',
   not NSM['pre']['FAIL'], str(NSM['pre']['FAIL']))
FILES = {'full': ('chance_resample_r30.json', 'chance_resample_r30_fieldnarrow.json', 'chance_v414_fieldnarrow.json'),
         'pre': ('chance_resample_r30_maskpre.json', 'chance_resample_r30_fieldnarrow_maskpre.json',
                 'chance_v414_fieldnarrow_maskpre.json')}
MASKS = ('pre', 'full')


def readings(full):
    out = {}
    for mk in MASKS:
        rsf, rsn, cvn = FILES[mk]
        rows, tl = T['cell_rows'](NSM[mk], full)
        rr = [{(k[:-2] + '_' + mk if k.endswith('_m') else k): v for k, v in r.items()} for r in rows]
        c = CR.counts(rr, mk)
        RS = J(rsf)
        rd, W, blk_eb = DB.subset_reading(CE, RS, T['rs_use'](full), c['star_largest'], tl)
        R = CR.rules(rd, c)
        out['whole|' + mk] = dict(rd=rd, W=W, blk_eb=blk_eb, rows=rr, counts=c, rules=R,
                                  largest=dict(obs=c['star_largest'], exp=float(rd.point()[1]),
                                               p=float(gammainc(c['star_largest'], rd.boot).mean())))
        RSn = J(rsn)
        obs = T['narrow_obs'](cvn, full)
        rd, W, blk_eb = DB.subset_reading(CE, RSn, T['rs_use'](full), obs,
                                          None if not full else RSn['n_exc_telluric_only'])
        out['narrow|' + mk] = dict(rd=rd, W=W, blk_eb=blk_eb,
                                   largest=dict(obs=obs, exp=float(rd.point()[1]), p=float(gammainc(obs, rd.boot).mean())))
    return out


RULES = ('largest', 'nearest', 'any', 'every')
RULE_LAB = {'largest': 'largest cell | whole beam', 'nearest': 'largest cell | nearest field',
            'any': 'any cell, by window | whole beam', 'every': 'every cell | whole beam'}
MASK_LAB = {'pre': 'pre-inspection mask', 'full': 'full mask'}


def family(rdg):
    fam = collections.OrderedDict()
    for mk in MASKS:
        R = rdg['whole|' + mk]['rules']
        fam[('largest', mk)] = rdg['whole|' + mk]['largest']
        fam[('nearest', mk)] = rdg['narrow|' + mk]['largest']
        fam[('any', mk)] = dict(obs=R['win']['obs'], exp=R['win']['exp'], p=R['win']['p'])
        fam[('every', mk)] = dict(obs=R['cell']['obs'], exp=R['cell']['exp'], p=R['cell']['p'])
    return fam


log('step 1: readings on the window basis (every window read at the star)')
D = readings(False)
if DRIVE == 1:
    D['whole|full']['largest']['obs'] += 1
FAM = family(D)
_R = J('t1d_family_r39.json')['family']
_map = {('largest', 'full'): 'largest | whole beam | with SO', ('nearest', 'full'): 'largest | nearest field | with SO',
        ('any', 'full'): 'any cell | whole beam | with SO', ('every', 'full'): 'every cell | whole beam | with SO'}
ck('S0 the full-mask readings are t1d_family_r39\'s record values (observed exact, expected 1e-9, P 1e-12)',
   all(FAM[k]['obs'] == _R[v]['obs'] and abs(FAM[k]['exp'] - _R[v]['exp']) < 1e-9 and abs(FAM[k]['p'] - _R[v]['p']) < 1e-12
       for k, v in _map.items()),
   '; '.join('%s %d/%.2f %.4f' % (k[0], FAM[k]['obs'], FAM[k]['exp'], FAM[k]['p']) for k in _map))
_pre_nested = all(FAM[(r, 'pre')]['obs'] >= FAM[(r, 'full')]['obs'] and FAM[(r, 'pre')]['exp'] >= FAM[(r, 'full')]['exp'] - 1e-9
                  for r in RULES)
MF = NSM['full']['mf']
ck('S1 the pre-inspection mask is nested in the full one: no reading has fewer observed or expected under it',
   _pre_nested and set(PM.PRE) < set(MF.TRANS) and DRIVE != 2,
   '; '.join('%s %d/%.2f vs %d/%.2f' % (r, FAM[(r, 'pre')]['obs'], FAM[(r, 'pre')]['exp'], FAM[(r, 'full')]['obs'],
                                        FAM[(r, 'full')]['exp']) for r in RULES))
for k, v in FAM.items():
    print('    %-34s | %-20s %3d vs %6.2f  P %.4f' % (RULE_LAB[k[0]], MASK_LAB[k[1]], v['obs'], v['exp'], v['p']), flush=True)
REC['readings'] = {'%s | %s' % (RULE_LAB[k[0]], MASK_LAB[k[1]]): v for k, v in FAM.items()}
REC['premask'] = dict(entries=sorted(PM.PRE), n=len(PM.PRE), groups=PM.GROUPS)
_cv = {mk: J(FILES[mk][0].replace('chance_resample_r30', 'chance_v414')) for mk in MASKS}
REC['record_full_set'] = {mk: dict(observed=_cv[mk]['observed'], expected=_cv[mk]['e_chance']) for mk in MASKS}

# the 7 m / 12 m split at T = 5 under both masks (production seeds 3780/3781)
SPLIT = {}
for mk in MASKS:
    W0 = D['whole|' + mk]
    bv, boot = CR.production_bv(W0['rd'])
    assert np.array_equal(boot, W0['rd'].boot)
    W0['bv'] = bv
    W0['arr'] = np.array([META[e]['array'] for e in W0['blk_eb']])
    SPLIT[mk] = CR.array_split(W0['rd'], bv, list(W0['arr']), W0['rows'], mask=mk)
    for a in ('7m', '12m'):
        s = SPLIT[mk][a]
        print('    %-4s %-20s largest %d/%.2f P %.4f | every cell %d/%.2f P %.4f'
              % (a, MASK_LAB[mk], s['largest']['obs'], s['largest']['exp'], s['largest']['p'], s['cell']['obs'],
                 s['cell']['exp'], s['cell']['p']), flush=True)
REC['arrays_T5'] = {mk: {a: {k: SPLIT[mk][a][k] for k in ('largest', 'cell', 'sec')} for a in SPLIT[mk]} for mk in MASKS}
for mk in MASKS:
    W0 = D['narrow|' + mk]
    W0['bv'], _b = CR.production_bv(W0['rd'])
    assert np.array_equal(_b, W0['rd'].boot)
    W0['arr'] = np.array([META[e]['array'] for e in W0['blk_eb']])


# ====================================================================== scaled readings (7 m factor; r3_c1_r40's method)
SCACHE = {}


def _parts(rule, mk):
    """The production draws of one reading, replayed once (exactly as r3_c1_r40.scaled_family): the 7 m and 12 m parts
    of every resampled expectation, the per-array point sums and (cell rules) the binomial extra-share draws."""
    key = (rule, mk)
    if key in SCACHE:
        return SCACHE[key]
    P_ = D[('narrow|' if rule == 'nearest' else 'whole|') + mk]
    rd, bv, arr = P_['rd'], P_['bv'], P_['arr']
    g = np.random.default_rng(rd.seed)
    nak = len(rd.AA)
    pk = g.integers(0, nak, size=(rd.NREAL, nak))
    _a = rd.AA[pk].sum(axis=1) / rd.AB[pk].sum(axis=1)
    rd._shares(rd.seed, _a)
    g.binomial(rd.N_EXC, rd.A_MEAS, rd.NREAL)
    if rd.SURV:
        g.binomial(rd.SURV, 1.0 - rd.TL_FAC, rd.NREAL)
    for b in rd.blocks:
        for w in b:
            g.binomial(w['n'], w['nt'] / float(w['n']), rd.NREAL)
    pick = g.integers(0, rd.NB, size=(rd.NBOOT, rd.NB))
    rpb = rd.NREAL // rd.NBATCH
    real = rd.BATCH[:, None] * rpb + g.integers(0, rpb, size=(rd.NBOOT, rd.NB))
    v = bv[pick, real]
    is7 = (arr == '7m')[pick]
    den = rd.NW[pick].sum(axis=1)
    s7 = np.where(is7, v, 0.0).sum(axis=1) / den * rd.N_REF
    s12 = np.where(is7, 0.0, v).sum(axis=1) / den * rd.N_REF
    assert np.allclose(s7 + s12, rd.boot, rtol=1e-12, atol=0)
    et, ec = CR.block_points(rd)
    out = dict(s7=s7, s12=s12, ec7=float(ec[arr == '7m'].sum()), ec12=float(ec[arr != '7m'].sum()),
               e7=float(et[arr == '7m'].sum()), e12=float(et[arr != '7m'].sum()), obs=rd.N_OBS, nboot=rd.NBOOT)
    if rule in ('any', 'every'):
        c = P_['counts']
        rng = np.random.default_rng(CR.SEED_SHARE)          # cell_rules.rules: any cell first, then every cell
        for nm, nx_key, obs_key in (('any', 'ctrl_win_extra', 'star_win_extra'), ('every', 'ctrl_sec', 'star_sec')):
            xs = rng.binomial(c['ctrl_exc'], c[nx_key] / float(c['ctrl_exc']), rd.NBOOT) / float(c['ctrl_exc'])
            if rule == nm:
                break
        out.update(xs=xs, obs=c['star_largest'] + c[obs_key], xpt=c[nx_key] / float(c['ctrl_exc']))
    SCACHE[key] = out
    return out


def scaled(rule, mk, f7, f12=1.0):
    """One reading with every 7 m block's per-realisation expectation x f7 (scalar, or one value per block resampling)
    and every 12 m block's x f12.  Returns (obs, exp, P, lam array)."""
    q = _parts(rule, mk)
    n = q['nboot']
    f7 = f7[:n] if np.ndim(f7) else f7
    lam = q['s7'] * f7 + q['s12'] * f12
    f7m, f12m = float(np.mean(f7)), float(np.mean(f12))
    ex = q['ec7'] * f7m + q['ec12'] * f12m
    if 'xs' in q:
        lam = lam + (q['e7'] * f7 + q['e12'] * f12) * q['xs']
        ex = ex + (q['e7'] * f7m + q['e12'] * f12m) * q['xpt']
    obs = q['obs']
    pt = gammainc(obs, lam) if obs > 0 else np.ones(lam.size)
    return int(obs), float(ex), float(pt.mean()), lam


_u = {k: scaled(k[0], k[1], 1.0) for k in FAM}
ck('S2 with factor 1 the scaled readings are the unscaled ones (P to 1e-12)',
   DRIVE != 10 and all(abs(_u[k][2] - FAM[k]['p']) < 1e-12 and _u[k][0] == FAM[k]['obs'] for k in FAM),
   '; '.join('%.4f' % _u[k][2] for k in FAM))
LAM1 = {k: _u[k][3] for k in FAM}

# ====================================================================== step 3: the star-free factor below / above
log('step 3: star-free phase-centre factor, block resampling (seed %d, %d draws)' % (SEED_PC, NPC))
PCJ = J('r40inputs_R1/pc_test.json')
BANDS = ('n_45', 'n_ge5', 'n_ge5.25', 'n_ge5.5')
BAND_LAB = {'n_45': 'below (4 <= T < 5)', 'n_ge5': 'above (T >= 5)', 'n_ge5.25': 'T >= 5.25', 'n_ge5.5': 'T >= 5.5'}


def pc_set(sel):
    W = [w for w in PCJ['windows'] if sel(w)]
    bl = sorted({w['eb'] for w in W})
    A = np.array([[sum(w[p + '_' + b] for w in W if w['eb'] == e) for p in ('cen', 'ctrl') for b in BANDS]
                  + [sum(w['cen_n_pos'] for w in W if w['eb'] == e), sum(w['ctrl_n_pos'] for w in W if w['eb'] == e)]
                  for e in bl], float)
    return W, bl, A


def pc_ratio(A):
    nb = len(BANDS)
    with np.errstate(divide='ignore', invalid='ignore'):
        return {b: (A[..., i].sum(-1) / A[..., 2 * nb].sum(-1)) / (A[..., nb + i].sum(-1) / A[..., 2 * nb + 1].sum(-1))
                for i, b in enumerate(BANDS)}


PCSETS = {'primary': lambda w: w['primary'] and abs(w['cont_mJy']) <= 20.0,     # R1a primary (record: 31 blocks)
          'all_selected': lambda w: w['primary'],                               # every pre-stated field processed
          'additional_46_73': lambda w: (not w['primary']) and abs(w['cont_mJy']) <= 20.0}   # rows 46-73 (Amendment 2)
#: FREEZE section 5 step 7: further star-free fields (when delivered) -- env S2_EXTRA_FIELDS = a JSON file whose
#: 'windows' have pc_test.json's per-window format; reported as their own row and pooled with rows 46-73.
_XF = os.environ.get('S2_EXTRA_FIELDS')
if _XF:
    _xw = json.load(open(_XF))['windows']
    for _w in _xw:
        _w['step7'] = True
    PCJ = dict(PCJ, windows=PCJ['windows'] + _xw)
    PCSETS['step7'] = lambda w: w.get('step7', False) and abs(w['cont_mJy']) <= 20.0
    PCSETS['additional_pooled'] = lambda w: (not w['primary']) and abs(w['cont_mJy']) <= 20.0
    PCSETS['additional_46_73'] = lambda w: (not w['primary']) and not w.get('step7') and abs(w['cont_mJy']) <= 20.0
PCF = {}
for nm, sel in PCSETS.items():
    W_, bl, A = pc_set(sel)
    pt = pc_ratio(A)
    g = np.random.default_rng(SEED_PC + (0 if nm == 'primary' else 100))
    pk = g.integers(0, len(bl), size=(NPC, len(bl)))
    dr = pc_ratio(A[pk])
    res = dict(n_blocks=len(bl), n_windows=len(W_), bands={})
    for b in BANDS:
        d = np.asarray(dr[b], float)
        fin = d[np.isfinite(d)]
        res['bands'][b] = dict(point=float(pt[b]), lo95=float(np.percentile(fin, 2.5)), hi95=float(np.percentile(fin, 97.5)),
                               lo68=float(np.percentile(fin, 16)), hi68=float(np.percentile(fin, 84)),
                               median=float(np.median(fin)), p_le1=float((fin <= 1.0).mean()), n_finite=int(fin.size),
                               events_cen=int(A[:, BANDS.index(b)].sum()), events_ctrl=int(A[:, len(BANDS) + BANDS.index(b)].sum()))
        res['bands'][b]['draws'] = fin
    PCF[nm] = res
P0 = PCF['primary']
ck('S3 the primary star-free set is the record\'s (blocks, windows and point ratios = pc_test.json primary)',
   DRIVE != 3 and P0['n_blocks'] == PCJ['primary']['n_blocks'] and P0['n_windows'] == PCJ['primary']['n_windows']
   and all(abs(P0['bands'][b]['point'] - PCJ['primary']['ratio']['cen'][b]) < 1e-9 for b in BANDS),
   '%d blocks %d windows; below %.3f above %.3f' % (P0['n_blocks'], P0['n_windows'], P0['bands']['n_45']['point'],
                                                     P0['bands']['n_ge5']['point']))
for nm, r in PCF.items():
    for b in BANDS:
        x = r['bands'][b]
        print('    %-12s %-20s %.3f (68 %% %.2f-%.2f; 95 %% %.2f-%.2f) P(<=1) %.3f  events %d/%d'
              % (nm, BAND_LAB[b], x['point'], x['lo68'], x['hi68'], x['lo95'], x['hi95'], x['p_le1'], x['events_cen'],
                 x['events_ctrl']), flush=True)
AB = P0['bands']['n_ge5']
EXTRA_RULE = bool(AB['lo95'] <= 1.0 <= AB['hi95'] and AB['hi95'] / AB['lo95'] > 2.0)
print('    freeze section 5 extra-field rule: 95 %% interval %.2f-%.2f contains 1: %s; upper/lower %.2f > 2: %s -> %s'
      % (AB['lo95'], AB['hi95'], AB['lo95'] <= 1.0 <= AB['hi95'], AB['hi95'] / AB['lo95'], AB['hi95'] / AB['lo95'] > 2,
         'RUN step 7' if EXTRA_RULE else 'do not run'), flush=True)
REC['phase_centre'] = {nm: dict(n_blocks=r['n_blocks'], n_windows=r['n_windows'],
                                bands={b: {k: v for k, v in x.items() if k != 'draws'} for b, x in r['bands'].items()})
                       for nm, r in PCF.items()}
REC['extra_field_rule'] = dict(fires=EXTRA_RULE, lo95=AB['lo95'], hi95=AB['hi95'], ratio=AB['hi95'] / AB['lo95'])


# ====================================================================== step 2: min-P inside 10^6 joint simulations
def p_table(lam, nmax, nsub=50000):
    """P(N >= n | resampled expectation) for n = 0..nmax: the reading's own P function, on a fixed subsample of its
    block resamplings (every nboot/nsub-th; the observed and simulated counts are read off the same table)."""
    st = max(1, lam.size // nsub)
    ls = lam[::st]
    n = np.arange(1, nmax + 1, dtype=float)
    return np.concatenate([[1.0], gammainc(n[:, None], ls[None, :]).mean(axis=1)])


def window_tables():
    """per window (catalogue index), for each reading: exceedance rate p, attributed share a; screen factor per
    reading; extra rates per mask."""
    tab = collections.OrderedDict()
    for fld in ('whole', 'narrow'):
        for mk in MASKS:
            P_ = D['%s|%s' % (fld, mk)]
            rd, W = P_['rd'], sorted(P_['W'], key=lambda x: (x['block_order'], x['window_order']))
            flat = [w for b in rd.blocks for w in b]
            assert len(flat) == len(W)
            for wr, w in zip(W, flat):
                ci = int(wr['cat_index'])
                t = tab.setdefault(ci, dict(eb=wr['eb'], array=META[wr['eb']]['array']))
                t['p_' + fld] = w['nt'] / float(w['n']) * rd.SCALE
                t['a_%s_%s' % (fld, mk)] = (w['a'] if rd.EST == 'shrink' else rd.A_MEAS) if w['measured'] else w['grid']
    keys = list(tab)
    X = {}
    for f in ('p_whole', 'p_narrow', 'a_whole_pre', 'a_whole_full', 'a_narrow_pre', 'a_narrow_full'):
        X[f] = np.array([tab[k].get(f, 0.0) for k in keys])
    X['is7'] = np.array([tab[k]['array'] == '7m' for k in keys])
    return keys, X


KEYS, WX = window_tables()
TL = {fld: {mk: D['%s|%s' % (fld, mk)]['rd'].TL_FAC for mk in MASKS} for fld in ('whole', 'narrow')}
XW = {mk: D['whole|' + mk]['counts']['ctrl_win_extra'] / float(D['whole|' + mk]['counts']['ctrl_exc']) for mk in MASKS}
XS = {mk: D['whole|' + mk]['counts']['ctrl_sec'] / float(D['whole|' + mk]['counts']['ctrl_exc']) for mk in MASKS}
_nest = bool(np.all(WX['a_whole_pre'] <= WX['a_whole_full'] + 1e-12)) and XW['pre'] >= XW['full'] and XS['pre'] >= XS['full']
print('    joint simulation: %d windows (%d 7 m); a_pre <= a_full in %d of %d windows; screen factors %s; extras '
      'window %s cell %s' % (len(KEYS), int(WX['is7'].sum()), int((WX['a_whole_pre'] <= WX['a_whole_full'] + 1e-12).sum()),
                            len(KEYS), TL, XW, XS), flush=True)
REC['joint_sim_inputs'] = dict(n_windows=len(KEYS), n_7m=int(WX['is7'].sum()), screen=TL, x_window=XW, x_cell=XS,
                               a_nested_windows=int((WX['a_whole_pre'] <= WX['a_whole_full'] + 1e-12).sum()))
ORDER = list(FAM)
#: Poisson(x_cell) quantile thresholds: extra cells = number of cdf values the uniform exceeds
PCDF = {mk: poisson.cdf(np.arange(8), XS[mk]) for mk in MASKS}
OBS = np.array([FAM[k]['obs'] for k in ORDER])
NMAX = int(max(OBS) * 3 + 40)


def joint_sim(f7_draws=None, nsim=NSIM, seed=SEED_MINP, lam_by=LAM1):
    """counts of the eight readings in `nsim` joint null simulations.  f7_draws: None (factor 1) or an array of factor
    values, one drawn per simulation."""
    g = np.random.default_rng(seed)
    main = lam_by[('largest', 'pre')]
    gm = main / main.mean()
    nw = len(KEYS)
    out = np.zeros((nsim, len(ORDER)), np.int32)
    done = 0
    while done < nsim:
        n = min(CHUNK, nsim - done)
        mult = gm[g.integers(0, gm.size, n)][:, None]
        f = np.ones((n, nw))
        if f7_draws is not None:
            fd = f7_draws[g.integers(0, f7_draws.size, n)]
            f = np.where(WX['is7'][None, :], fd[:, None], 1.0)
        u1, u2, u3, u4 = (g.random((n, nw)) for _ in range(4))
        ex_w = u1 < np.clip(WX['p_whole'][None, :] * mult * f, 0, 1)
        ex_n = u1 < np.clip(WX['p_narrow'][None, :] * mult * f, 0, 1)
        res = {}
        for mk in MASKS:
            sc_w = (u3 >= TL['whole'][mk])           # screened (full mask only: TL = 1 for pre -> never)
            sc_n = (u3 >= TL['narrow'][mk])
            lw = ex_w & ~(u2 < WX['a_whole_' + mk][None, :]) & ~sc_w
            ln = ex_n & ~(u2 < WX['a_narrow_' + mk][None, :]) & ~sc_n
            L = lw.sum(1)
            res[('largest', mk)] = L
            res[('nearest', mk)] = ln.sum(1)
            res[('any', mk)] = L + (ex_w & (u4 > 1.0 - XW[mk])).sum(1)
            res[('every', mk)] = L + (ex_w * (u4[:, :, None] > PCDF[mk][None, None, :]).sum(2)).sum(1)
        for j, k in enumerate(ORDER):
            out[done:done + n, j] = res[k]
        done += n
    return out


def minp(counts, ptabs):
    """smallest of the eight P (each reading's own P function at its count)."""
    P = np.stack([ptabs[k][np.minimum(counts[:, j], NMAX)] for j, k in enumerate(ORDER)], axis=1)
    return P.min(axis=1)


def family_p(counts, lam_by):
    ptabs = {k: p_table(lam_by[k], NMAX) for k in ORDER}
    pobs = np.array([ptabs[k][o] for k, o in zip(ORDER, OBS)])
    pmin_obs = float(pobs.min())
    pm = minp(counts, ptabs)
    fam_p = float((pm <= pmin_obs + 1e-15).mean())
    # the simulation's own tails (Westfall-Young, internally calibrated)
    emp = {}
    for j, k in enumerate(ORDER):
        hist = np.bincount(np.minimum(counts[:, j], NMAX), minlength=NMAX + 1)
        emp[k] = np.concatenate([np.cumsum(hist[::-1])[::-1] / float(len(counts))])
    pobs_e = np.array([emp[k][o] for k, o in zip(ORDER, OBS)])
    pm_e = np.stack([emp[k][np.minimum(counts[:, j], NMAX)] for j, k in enumerate(ORDER)], axis=1).min(axis=1)
    fam_e = float((pm_e <= pobs_e.min() + 1e-15).mean())
    kmin = ORDER[int(np.argmin(pobs))]
    se = math.sqrt(fam_p * (1 - fam_p) / len(counts))
    return dict(p_each={'%s | %s' % k: float(p) for k, p in zip(ORDER, pobs)},
                p_each_sim_tail={'%s | %s' % k: float(p) for k, p in zip(ORDER, pobs_e)},
                min_reading='%s | %s' % kmin, min_p=pmin_obs, family_p=fam_p, family_p_se=se,
                family_p_empirical=fam_e, bonferroni=min(1.0, 8 * pmin_obs), nsim=len(counts),
                sim_mean={'%s | %s' % k: float(counts[:, j].mean()) for j, k in enumerate(ORDER)})


log('step 2: %d joint simulations, factor 1 (seed %d)' % (NSIM, SEED_MINP))
CNT1 = joint_sim()
FAM1 = family_p(CNT1, LAM1)
_cal = max(abs(FAM1['p_each'][k] - FAM1['p_each_sim_tail'][k]) / max(FAM1['p_each'][k], 1e-3) for k in FAM1['p_each'])
_mean_ok = all(abs(FAM1['sim_mean']['%s | %s' % k] - FAM[k]['exp']) / FAM[k]['exp'] < 0.08 for k in ORDER)
ck('S4 the joint simulation reproduces each reading\'s expectation (within 8 per cent) and its P (P >= 0.1 x '
   'tolerance: sim tail vs reading P within 35 per cent relative)', _mean_ok and _cal < 0.35 and DRIVE != 4,
   'max rel. P difference %.2f; means %s' % (_cal, ', '.join('%.1f/%.1f' % (FAM1['sim_mean']['%s | %s' % k], FAM[k]['exp'])
                                                              for k in ORDER)))
ck('S4b the smallest-P family P lies between the smallest P and the Bonferroni bound',
   FAM1['min_p'] - 3 * FAM1['family_p_se'] <= FAM1['family_p'] <= FAM1['bonferroni'] + 3 * FAM1['family_p_se'],
   'min P %.4f (%s) -> family %.4f (sim tails %.4f), x8 %.3f' % (FAM1['min_p'], FAM1['min_reading'], FAM1['family_p'],
                                                                FAM1['family_p_empirical'], FAM1['bonferroni']))
print('    family of eight (factor 1): smallest P %.4f (%s); min-P family P %.4f +- %.4f (sim tails %.4f); x8 %.3f'
      % (FAM1['min_p'], FAM1['min_reading'], FAM1['family_p'], FAM1['family_p_se'], FAM1['family_p_empirical'],
         FAM1['bonferroni']), flush=True)
REC['family_factor1'] = FAM1

# ---- step 3 (cont.): P over the supported range of the above-threshold factor, and drawn per simulation
log('step 3: P over the supported factor range')
GRID = sorted({1.0, round(AB['lo95'], 3), round(AB['lo68'], 3), round(AB['point'], 3), round(AB['hi68'], 3),
               round(AB['hi95'], 3), round(P0['bands']['n_45']['point'], 3)}
              | {round(x, 2) for x in np.arange(0.9, AB['hi95'] + 0.05, 0.1)})
PCGRID = []
for fv in GRID:
    lamf = {k: scaled(k[0], k[1], fv)[3] for k in ORDER}
    cnt = joint_sim(np.array([fv]), nsim=max(NSIM // 10, 20000), seed=SEED_MINP + 1)
    fp = family_p(cnt, lamf)
    PCGRID.append(dict(factor=fv, main_p=scaled('largest', 'pre', fv)[2], alt_p=scaled('largest', 'full', fv)[2],
                       main_exp=scaled('largest', 'pre', fv)[1], alt_exp=scaled('largest', 'full', fv)[1],
                       family_min_p=fp['min_p'], family_min_reading=fp['min_reading'], family_p=fp['family_p'],
                       family_p_empirical=fp['family_p_empirical'], nsim=fp['nsim']))
    print('    factor %.3f: main %d/%.2f P %.4f | alt %d/%.2f P %.4f | family min %.4f -> %.4f'
          % (fv, FAM[('largest', 'pre')]['obs'], PCGRID[-1]['main_exp'], PCGRID[-1]['main_p'],
             FAM[('largest', 'full')]['obs'], PCGRID[-1]['alt_exp'], PCGRID[-1]['alt_p'], fp['min_p'], fp['family_p']),
          flush=True)
_sup = [r for r in PCGRID if AB['lo95'] - 1e-3 <= r['factor'] <= AB['hi95'] + 1e-3 or r['factor'] == 1.0]
_mono = all(a['main_p'] <= b['main_p'] + 1e-12 for a, b in zip(PCGRID, PCGRID[1:]))
ck('S5 P rises with the factor (main reading) and the factor-1 row is the unscaled reading', DRIVE != 5 and _mono and abs(
    next(r for r in PCGRID if r['factor'] == 1.0)['main_p'] - FAM[('largest', 'pre')]['p']) < 1e-12, '')
REC['pc_grid'] = PCGRID
REC['pc_supported'] = dict(lo=AB['lo95'], hi=AB['hi95'],
                           main_p_range=[min(r['main_p'] for r in _sup), max(r['main_p'] for r in _sup)],
                           alt_p_range=[min(r['alt_p'] for r in _sup), max(r['alt_p'] for r in _sup)],
                           family_p_range=[min(r['family_p'] for r in _sup), max(r['family_p'] for r in _sup)])
# factor drawn per simulation from its above-threshold block-resampled distribution
_g = np.random.default_rng(SEED_PCDRAW)
FD = {}
_nbmax = max(D[x]['rd'].NBOOT for x in D)
for b in ('n_ge5', 'n_45'):
    _d = P0['bands'][b]['draws']
    FD[b] = _d[_g.integers(0, _d.size, _nbmax)]
DRAWN = {}
for b in ('n_ge5', 'n_45'):
    lamd = {k: scaled(k[0], k[1], FD[b])[3] for k in ORDER}
    cnt = joint_sim(P0['bands'][b]['draws'], seed=SEED_MINP + 2)
    fp = family_p(cnt, lamd)
    fp['exp_each'] = {'%s | %s' % k: scaled(k[0], k[1], FD[b])[1] for k in ORDER}
    DRAWN[b] = fp
    print('    factor drawn per simulation (%s): main P %.4f, alt P %.4f, family min %.4f -> %.4f (x8 %.3f)'
          % (BAND_LAB[b], fp['p_each']['largest | pre'], fp['p_each']['largest | full'], fp['min_p'], fp['family_p'],
             fp['bonferroni']), flush=True)
ck('S6 the drawn-factor P are never below the unscaled P of the same reading (factor >= 1 on average)',
   DRIVE != 6 and (all(DRAWN['n_ge5']['p_each'][k] >= FAM1['p_each'][k] - 1e-9 for k in FAM1['p_each'])
                   or AB['median'] < 1), '')
REC['family_factor_drawn'] = DRAWN

# ====================================================================== step 4: 12 m alone at 5.25 and 5.5; combined
log('step 4: levels (t1_lv_r39 head, every term at the level), both masks')
LV_STOP = "UWL = {}\nREC['levels_trigger_share']"
LVNS = {}
for mk in MASKS:
    subs = [("NS = exec_head('anycell_r36.py', \"m('AcRulePrimary'\", 'anycell_lv')", "NS = __S2_NS__")]
    LVNS[mk] = exec_src('t1_lv_r39.py', LV_STOP, 't1lv_' + mk, subs, inject={'__S2_NS__': NSM[mk]})
LEVELS2 = (5.25, 5.5)
LV = {}
for mk in MASKS:
    L_ = LVNS[mk]
    LV[mk] = {}
    for Tl in LEVELS2:
        if L_['degenerate'](Tl):
            LV[mk]['%.2f' % Tl] = dict(degenerate=True)
            continue
        rd = L_['reading_at'](Tl, True)
        rd.N_OBS = sum(r['lv'][Tl]['star_lrg'] for r in L_['WROWS'].values())
        bv, boot = CR.production_bv(rd)
        rd.boot = boot
        rows = L_['rows_at'](Tl)
        for a in ('7m', '12m'):
            if not sum(r_['ctrl_exceedances'] for r_ in rows if r_['array'] == a):
                rows.append(dict(array=a, ctrl_exceedances=1, ctrl_weaker_cells_with_SO=0, ctrl_window_extra_with_SO=0,
                                 star_largest_counted_with_SO=0, star_weaker_cells_with_SO=0, star_window_extra_with_SO=0))
        SPL = CR.array_split(rd, bv, L_['BLK_ARR'], rows)
        arr = np.array(L_['BLK_ARR'])
        # combined: 7 m term x factor (drawn per resampling from the star-free ratio at this level, and at T >= 5)
        g = np.random.default_rng(rd.seed)
        nak = len(rd.AA)
        pk = g.integers(0, nak, size=(rd.NREAL, nak))
        _a = rd.AA[pk].sum(axis=1) / rd.AB[pk].sum(axis=1)
        rd._shares(rd.seed, _a)
        g.binomial(rd.N_EXC, rd.A_MEAS, rd.NREAL)
        if rd.SURV:
            g.binomial(rd.SURV, 1.0 - rd.TL_FAC, rd.NREAL)
        for b_ in rd.blocks:
            for w in b_:
                g.binomial(w['n'], w['nt'] / float(w['n']), rd.NREAL)
        pick = g.integers(0, rd.NB, size=(rd.NBOOT, rd.NB))
        rpb = rd.NREAL // rd.NBATCH
        real = rd.BATCH[:, None] * rpb + g.integers(0, rpb, size=(rd.NBOOT, rd.NB))
        v = bv[pick, real]
        is7 = (arr == '7m')[pick]
        den = rd.NW[pick].sum(axis=1)
        s7 = np.where(is7, v, 0.0).sum(axis=1) / den * rd.N_REF
        s12 = np.where(is7, 0.0, v).sum(axis=1) / den * rd.N_REF
        assert np.allclose(s7 + s12, boot, rtol=1e-12)
        _et, ec = CR.block_points(rd)
        e7, e12 = float(ec[arr == '7m'].sum()), float(ec[arr != '7m'].sum())
        res = dict(all=dict(obs=rd.N_OBS, exp=e7 + e12, p=float(gammainc(rd.N_OBS, boot).mean()) if rd.N_OBS else 1.0),
                   **{a: dict(obs=SPL[a]['largest']['obs'], exp=SPL[a]['largest']['exp'], p=SPL[a]['largest']['p'])
                      for a in ('7m', '12m')})
        bk = 'n_ge%s' % ('5.25' if Tl == 5.25 else '5.5')
        for lab, dr in (('level', P0['bands'][bk]['draws']), ('T5', P0['bands']['n_ge5']['draws'])):
            fd = np.random.default_rng(SEED_PCDRAW + int(Tl * 100)).choice(dr, rd.NBOOT)
            lam = s7 * fd + s12
            res['combined_' + lab] = dict(obs=rd.N_OBS, exp=float(e7 * fd.mean() + e12),
                                          p=float(gammainc(rd.N_OBS, lam).mean()) if rd.N_OBS else 1.0,
                                          factor_point=P0['bands'][bk if lab == 'level' else 'n_ge5']['point'])
        LV[mk]['%.2f' % Tl] = res
        print('    %-20s T>=%.2f  all %d/%.2f P %.3f | 7 m %d/%.2f P %.3f | 12 m %d/%.2f P %.3f | combined (7 m x '
              'factor at level) P %.3f, (x T>=5 factor) P %.3f'
              % (MASK_LAB[mk], Tl, res['all']['obs'], res['all']['exp'], res['all']['p'], res['7m']['obs'],
                 res['7m']['exp'], res['7m']['p'], res['12m']['obs'], res['12m']['exp'], res['12m']['p'],
                 res['combined_level']['p'], res['combined_T5']['p']), flush=True)
_lv0 = J('t1_lv_r39.json')['levels']
ck('S7 full-mask levels = t1_lv_r39\'s record rows (all and per array: observed exact, expected and P to 1e-9)',
   all(LV['full'][t]['all']['obs'] == _lv0[t]['largest']['obs'] and abs(LV['full'][t]['all']['exp'] - _lv0[t]['largest']['exp']) < 1e-9
       and abs(LV['full'][t]['all']['p'] - _lv0[t]['largest']['p']) < 1e-9
       and all(LV['full'][t][a]['obs'] == _lv0[t]['arrays'][a]['largest']['obs']
               and abs(LV['full'][t][a]['p'] - _lv0[t]['arrays'][a]['largest']['p']) < 1e-9 for a in ('7m', '12m'))
       for t in ('5.25', '5.50') if not LV['full'][t].get('degenerate')) and DRIVE != 7,
   '; '.join('%s 12m %d/%.2f %.3f' % (t, LV['full'][t]['12m']['obs'], LV['full'][t]['12m']['exp'], LV['full'][t]['12m']['p'])
             for t in ('5.25', '5.50')))
REC['levels'] = LV

# ====================================================================== step 5: the additional observations
log('step 5: additional observations')


def tv(name):
    pat = re.compile(r'\\(?:new|renew|provide)command\{\\%s\}\{((?:[^{}]|\{[^{}]*\})*)\}' % name)
    vals = []
    nd = os.path.join(CHAIN, 'numbers')
    for f in sorted(os.listdir(nd)):
        if f.startswith('survey_numbers') and f.endswith('.tex') and '_drive' not in f and 'round424' not in f:
            vals += [v.split('%')[0] for v in pat.findall(open(os.path.join(nd, f), errors='ignore').read()) if v]
    assert len(set(vals)) == 1, (name, vals)
    return vals[0]


CG = J('chancegrid_r34.json')
HO = CG['holdout']
_ho_obs = int(tv('CgHoObs'))
# hold-out expectation as chancegrid prints it (\CgHoExp): trigger sum x (1 - effective share) x screen factor
RS0 = J('chance_resample_r30.json')
HO_EXP = HO['exp_trig'] * (1.0 - RS0['a_effective']) * RS0['telluric_factor']
X_OBS, X_LAM = int(tv('QxObsUnattr')), float(tv('QxLam'))
ck('S8 the additional observations are the record\'s: reserved %d vs %s (\\CgHoExp), added later %d vs %s (\\QxLam)'
   % (_ho_obs, tv('CgHoExp'), X_OBS, tv('QxLam')), '%.1f' % HO_EXP == tv('CgHoExp') and DRIVE != 8, '%.3f' % HO_EXP)
_lm = LAM1[('largest', 'full')]
POOL = dict(main=dict(obs=FAM[('largest', 'full')]['obs'], exp=FAM[('largest', 'full')]['exp']),
            reserved=dict(obs=_ho_obs, exp=HO_EXP, p=float(tv('CgHoProb'))),
            added_later=dict(obs=X_OBS, exp=X_LAM, p=float(tv('QxPGe'))))
_obs_pool = POOL['main']['obs'] + _ho_obs + X_OBS
POOL['pooled_full_mask'] = dict(obs=_obs_pool, exp=POOL['main']['exp'] + HO_EXP + X_LAM,
                                p=float(gammainc(_obs_pool, _lm + HO_EXP + X_LAM).mean()))
POOL['decision'] = ('separate: the freeze (section 3) fixes the comparison\'s window set as the main-sample windows read '
                    'at the star; the additional observations are not on that basis, their expectations use other '
                    'estimators (hold-out: effective share; added later: grid share x the control-to-star step) and '
                    'no pre-inspection reading exists for them; the pooled full-mask figure is reported for '
                    'information only')
print('    reserved %d/%.2f (P %s); added later %d/%.2f (P %s); pooled with the main full-mask count: %d/%.2f P %.3f'
      % (_ho_obs, HO_EXP, tv('CgHoProb'), X_OBS, X_LAM, tv('QxPGe'), _obs_pool, POOL['pooled_full_mask']['exp'],
         POOL['pooled_full_mask']['p']), flush=True)
REC['additional'] = POOL

# ====================================================================== step 6: clustering
log('step 6: clustering of secondary peaks (uniform vs window-dependent noise)')
PROF = {w['key']: w for w in J('r39inputs/T1/prof_T1.json')['windows']}
NZ = J('t1_nz_r39.json')
CLU = {}
_RSP = {}
for _r in J('chance_resample_r30.json')['windows']:
    _lo, _hi = sorted((float(_r['flo_GHz']), float(_r['fhi_GHz'])))
    _RSP.setdefault((_r['eb'], round(_lo, 3), round(_hi, 3)), []).append(_r['n_ctrl_trig'] / float(_r['n_ctrl']))


def PWIN(w):
    """the window's control exceedance rate (share of its 512 control maxima at T >= 5), chance_v414's p_w."""
    lo, hi = sorted((w['lo'], w['hi']))
    v = _RSP.get((w['eb'], round(lo, 3), round(hi, 3)))
    return float(np.mean(v)) if v else float('nan')


for mk in MASKS:
    ns = NSM[mk]
    prim = {id(w) for w, e in ns['S_PRIM']}
    secw = collections.Counter(id(w) for w, e in ns['S_SECN'])
    star, ctrl = [], []
    for w in ns['AC']['windows']:
        if not DB.use(w['eb'], w['lo'], w['hi'], w['star']):
            continue
        P_ = PROF[w['key']]
        arr = META[w['eb']]['array']
        rx = DB.reext(w['eb'], w['lo'], w['hi'], w['star'])
        cst = [c['st'] for c in P_['ctrl']]
        n45c = float(np.mean([s['n45'] for s in cst]))
        for c, s in zip(w['ctrl'], cst):
            if c['win_max'] < 5.0:
                continue
            ev = {e[0]: e for e in c['events']}
            nsec = sum(1 for k_, e in ev.items() if k_ != c['max_chan'] and not ns['ctrl_masked'](w, e[2])
                       and not ns['screened'](e[2]))
            ctrl.append(dict(eb=w['eb'], key=w['key'], array=arr, y=int(nsec > 0), n45=s['n45'], n=s['n'], pw=PWIN(w)))
        flagged = (w['eb'] == ns['FLAG_EB'] or w['star'] in ns['UNCAT'])
        if rx:
            rs_ = DB.reext_star(w['eb'], min(w['lo'], w['hi']))
            if rs_[0]:      # re-read windows: their own record of cells (t1d_basis.reext_star; attributions are CO)
                star.append(dict(eb=w['eb'], key=w['key'], array=arr, y=int(rs_[1] > 0), n45=n45c, reread=True, pw=PWIN(w)))
            continue
        if flagged or id(w) not in prim:
            continue
        star.append(dict(eb=w['eb'], key=w['key'], array=arr, y=int(secw.get(id(w), 0) > 0),
                         n45=P_['star']['st']['n45'], reread=False, pw=PWIN(w)))
    ks, ns_, kc, nc = sum(s['y'] for s in star), len(star), sum(c['y'] for c in ctrl), len(ctrl)
    p_unif = float(fisher_exact([[ks, ns_ - ks], [kc, nc - kc]], alternative='greater')[1])
    q0 = kc / float(nc)
    p_binom = float(binom.sf(ks - 1, ns_, q0))
    g = np.random.default_rng(SEED_CLUS + (0 if mk == 'pre' else 1))
    # (a) per window, shrunk: windows' own control second-group shares, beta-binomial prior strength by max. marg. lik.
    from scipy.special import betaln
    byw = collections.defaultdict(lambda: [0, 0])
    for c in ctrl:
        byw[c['key']][0] += c['y']
        byw[c['key']][1] += 1
    kw = np.array([v[0] for v in byw.values()], float)
    nw = np.array([v[1] for v in byw.values()], float)
    Kg = np.logspace(-2, 4, 601)
    ll = [float(np.sum(betaln(kw + K * q0, nw - kw + K * (1 - q0)) - betaln(K * q0, K * (1 - q0)))) for K in Kg]
    Kh = float(Kg[int(np.argmax(ll))])
    qa = np.array([(byw[s['key']][0] + Kh * q0) / (byw[s['key']][1] + Kh) if s['key'] in byw else q0 for s in star])
    # (b) chance of a second group = 1 - exp(-beta n45), beta by maximum likelihood on the control exceedances; its
    #     uncertainty by resampling the control blocks (seed 4246)
    BG = np.logspace(-6, 0.5, 1301)

    def fit_beta(cc, cov='n45'):
        """maximum-likelihood beta of P(second group) = 1 - exp(-beta x) over control exceedances cc."""
        y = np.array([c['y'] for c in cc], float)
        x = np.array([c[cov] for c in cc], float)
        if y.sum() == 0:
            return 0.0
        with np.errstate(divide='ignore', invalid='ignore'):
            L = np.where(y[:, None] > 0, np.log(-np.expm1(-BG[None, :] * x[:, None])), -BG[None, :] * x[:, None]).sum(0)
        L = np.where(np.isfinite(L), L, -np.inf)
        return float(BG[int(np.argmax(L))])
    beta = fit_beta(ctrl)
    xs_ = np.array([s['n45'] for s in star], float)
    gamma = fit_beta(ctrl, 'pw')
    ps_ = np.array([s['pw'] for s in star], float)
    cb = collections.defaultdict(list)
    for c in ctrl:
        cb[c['eb']].append(c)
    cbk = sorted(cb)
    NB_ = 2000
    tail_a = tail_b = tail_c = 0
    eb_, ec_ = [], []
    NSC = 200
    for i in range(NB_):
        pk = g.integers(0, len(cbk), len(cbk))
        cc = [c for j in pk for c in cb[cbk[j]]]
        b_ = fit_beta(cc)
        qb = 1.0 - np.exp(-b_ * xs_)
        eb_.append(float(qb.sum()))
        tail_b += int(((g.random((NSC, len(star))) < qb[None, :]).sum(1) >= ks).sum())
        tail_a += int(((g.random((NSC, len(star))) < qa[None, :]).sum(1) >= ks).sum())
        qc = 1.0 - np.exp(-fit_beta(cc, 'pw') * ps_)
        ec_.append(float(qc.sum()))
        tail_c += int(((g.random((NSC, len(star))) < qc[None, :]).sum(1) >= ks).sum())
    p_a = tail_a / float(NB_ * NSC)
    p_b = tail_b / float(NB_ * NSC)
    p_c = tail_c / float(NB_ * NSC)
    # how much higher the stars' near-threshold noise-peak counts are than their controls'
    ratio_n45 = float(np.mean(xs_) / np.mean([c['n45'] for c in ctrl]))
    CLU[mk] = dict(star_k=ks, star_n=ns_, ctrl_k=kc, ctrl_n=nc, p_uniform_fisher=p_unif, p_uniform_binomial=p_binom,
                   exp_uniform=ns_ * q0,
                   model_a=dict(prior_strength=Kh, exp=float(qa.sum()), p=p_a),
                   model_b=dict(beta=beta, exp=float((1.0 - np.exp(-beta * xs_)).sum()),
                                exp_lo95=float(np.percentile(eb_, 2.5)), exp_hi95=float(np.percentile(eb_, 97.5)), p=p_b,
                                star_n45_over_ctrl=ratio_n45),
                   model_c=dict(gamma=gamma, exp=float((1.0 - np.exp(-gamma * ps_)).sum()),
                                exp_lo95=float(np.percentile(ec_, 2.5)), exp_hi95=float(np.percentile(ec_, 97.5)), p=p_c,
                                star_pw_over_ctrl=float(np.mean(ps_) / np.mean([c['pw'] for c in ctrl]))),
                   n_reread=sum(s['reread'] for s in star))
    print('    %-20s star %d/%d vs controls %d/%d: uniform Fisher P %.4f (binomial %.4f, exp %.2f) | window-dependent '
          '(a) shrunk per window exp %.2f P %.4f | (b) noise-peak count exp %.2f (%.2f-%.2f) P %.4f; star/ctrl n45 %.2f'
          % (MASK_LAB[mk], ks, ns_, kc, nc, p_unif, p_binom, ns_ * q0, qa.sum(), p_a, CLU[mk]['model_b']['exp'],
             CLU[mk]['model_b']['exp_lo95'], CLU[mk]['model_b']['exp_hi95'], p_b, ratio_n45), flush=True)
    print('      (c) window control exceedance rate: exp %.2f (%.2f-%.2f) P %.4f; star/ctrl rate %.2f'
          % (CLU[mk]['model_c']['exp'], CLU[mk]['model_c']['exp_lo95'], CLU[mk]['model_c']['exp_hi95'], p_c,
             CLU[mk]['model_c']['star_pw_over_ctrl']), flush=True)
CD = NZ['cond']
ck('S9 full-mask clustering counts are t1_nz_r39\'s (star k/n, control k/n, Fisher P)',
   (CLU['full']['star_k'], CLU['full']['star_n'], CLU['full']['ctrl_k'], CLU['full']['ctrl_n'])
   == (CD['star_k'], CD['star_n'], CD['ctrl_k'], CD['ctrl_n']) and abs(CLU['full']['p_uniform_fisher'] - CD['p']) < 1e-12
   and DRIVE != 9,
   '%d/%d vs %d/%d P %.4f (record %d/%d vs %d/%d P %.4f)' % (CLU['full']['star_k'], CLU['full']['star_n'],
                                                            CLU['full']['ctrl_k'], CLU['full']['ctrl_n'],
                                                            CLU['full']['p_uniform_fisher'], CD['star_k'], CD['star_n'],
                                                            CD['ctrl_k'], CD['ctrl_n'], CD['p']))
REC['clustering'] = CLU

# ====================================================================== checks done
if FAIL:
    print('FAILED: %s' % FAIL)
    sys.exit(1)
if DRIVE is not None:
    print('drive %d did not fire' % DRIVE)
    sys.exit(0)

# ====================================================================== macros
TAGR = {'largest': 'Lrg', 'nearest': 'Nar', 'any': 'Win', 'every': 'Cell'}
TAGM = {'pre': 'Pre', 'full': 'Full'}
for k, v in FAM.items():
    t = TAGR[k[0]] + TAGM[k[1]]
    m('Sr%sObs' % t, '%d' % v['obs'], '%s, %s: unattributed groups found (exploratory)' % (RULE_LAB[k[0]], MASK_LAB[k[1]]))
    m('Sr%sExp' % t, '%.1f' % v['exp'], '... expected by chance')
    m('Sr%sP' % t, pfm(v['p']), '... P(count >= found), exploratory')
m('SrPreNLines', '%d' % sum(g_['in_island'] for g_ in PM.GROUPS.values()), 'pre-inspection mask: dictionary transitions '
  'inside the searched bands (of 15)')
m('SrPreNEntries', '%d' % len(PM.PRE), 'pre-inspection mask: catalogue entries (hyperfine components counted)')
m('SrFullNEntries', '%d' % len(MF.TRANS), 'full mask: catalogue entries')
for mk in MASKS:
    for a, A_ in (('7m', 'Sev'), ('12m', 'Twl')):
        s = SPLIT[mk][a]['largest']
        m('Sr%s%sObs' % (A_, TAGM[mk]), '%d' % s['obs'], '%s windows, %s, largest cell: found' % (a, MASK_LAB[mk]))
        m('Sr%s%sExp' % (A_, TAGM[mk]), '%.1f' % s['exp'], '... expected')
        m('Sr%s%sP' % (A_, TAGM[mk]), pfm(s['p']), '... P (exploratory)')
F1 = REC['family_factor1']
m('SrFamMinP', pfm(F1['min_p']), 'family of eight: smallest single P (%s)' % F1['min_reading'])
m('SrFamP', pfm(F1['family_p']), 'family of eight: P of the smallest P under the joint null (min-P, %d simulations)'
  % NSIM)
m('SrFamPEmp', pfm(F1['family_p_empirical']), '... with the simulation\'s own tails')
m('SrFamBonf', pfm(F1['bonferroni']), '... Bonferroni bound (smallest P x 8), for comparison')
m('SrFamNSim', '{:,}'.format(NSIM).replace(',', '{,}'), 'joint simulations')
_minr = F1['min_reading']
m('SrFamMinRule', RULE_LAB[_minr.split(' | ')[0]].split(' | ')[0], 'rule of the smallest P')
m('SrFamMinMask', MASK_LAB[_minr.split(' | ')[1]], 'mask of the smallest P')
for nm, tg in (('primary', ''), ):
    for b, B in (('n_45', 'Below'), ('n_ge5', 'Above'), ('n_ge5.25', 'AboveQ'), ('n_ge5.5', 'AboveH')):
        x = PCF[nm]['bands'][b]
        m('SrPc%s' % B, '%.2f' % x['point'], 'star-free 7 m phase-centre factor %s: near-centre / control rate ratio'
          % BAND_LAB[b])
        m('SrPc%sLo' % B, '%.2f' % x['lo95'], '... 2.5 per cent point (block resampling, %d draws)' % NPC)
        m('SrPc%sHi' % B, '%.2f' % x['hi95'], '... 97.5 per cent point')
        m('SrPc%sPleOne' % B, '%.2g' % x['p_le1'] if x['p_le1'] < 0.1 else '%.2f' % x['p_le1'],
          '... share of block resamples at or below 1')
for nm, tg in (('additional_46_73', 'Add'), ('step7', 'New'), ('additional_pooled', 'AddAll')):
    if nm not in PCF:
        continue
    for b, B in (('n_45', 'Below'), ('n_ge5', 'Above')):
        x = PCF[nm]['bands'][b]
        m('SrPc%s%s' % (tg, B), '%.2f' % x['point'], 'star-free factor %s, %s fields' % (BAND_LAB[b], nm))
        m('SrPc%s%sLo' % (tg, B), '%.2f' % x['lo95'], '... 2.5 per cent point')
        m('SrPc%s%sHi' % (tg, B), '%.2f' % x['hi95'], '... 97.5 per cent point')
    m('SrPc%sNBlk' % tg, '%d' % PCF[nm]['n_blocks'], '%s fields: execution blocks' % nm)
m('SrPcNBlk', '%d' % PCF['primary']['n_blocks'], 'star-free primary set: execution blocks')
m('SrPcNWin', '%d' % PCF['primary']['n_windows'], 'star-free primary set: windows')
m('SrPcRuleFires', 'yes' if EXTRA_RULE else 'no', 'freeze section 5 rule for extra star-free fields fires')
m('SrPcHiLoRatio', '%.1f' % (AB['hi95'] / AB['lo95']), 'above-threshold factor: upper/lower 95 per cent ratio')
S_ = REC['pc_supported']
m('SrPcMainPLo', pfm(S_['main_p_range'][0]), 'main reading P over the supported factor range (incl. 1): lowest')
m('SrPcMainPHi', pfm(S_['main_p_range'][1]), '... highest')
m('SrPcAltPLo', pfm(S_['alt_p_range'][0]), 'alternative (full mask) reading P over the supported range: lowest')
m('SrPcAltPHi', pfm(S_['alt_p_range'][1]), '... highest')
m('SrPcFamPLo', pfm(S_['family_p_range'][0]), 'family min-P P over the supported range: lowest')
m('SrPcFamPHi', pfm(S_['family_p_range'][1]), '... highest')
for b, B in (('n_ge5', 'Above'), ('n_45', 'Below')):
    d = DRAWN[b]
    m('SrDr%sMainP' % B, pfm(d['p_each']['largest | pre']), 'main reading, 7 m factor drawn per simulation from its %s '
      'distribution: P' % BAND_LAB[b])
    m('SrDr%sMainExp' % B, '%.1f' % d['exp_each']['largest | pre'], '... expected')
    m('SrDr%sAltP' % B, pfm(d['p_each']['largest | full']), '... alternative (full mask): P')
    m('SrDr%sFamP' % B, pfm(d['family_p']), '... family of eight, min-P')
for mk in MASKS:
    for t, Tw in (('5.25', 'Q'), ('5.50', 'H')):
        r = LV[mk][t]
        if r.get('degenerate'):
            continue
        pre = 'SrLv%s%s' % (Tw, TAGM[mk])
        m(pre + 'TwlObs', '%d' % r['12m']['obs'], '12 m windows alone, T >= %s, %s, no factor: found' % (t, MASK_LAB[mk]))
        m(pre + 'TwlExp', '%.1f' % r['12m']['exp'], '... expected')
        m(pre + 'TwlP', pfm(r['12m']['p']), '... P (exploratory)')
        m(pre + 'SevObs', '%d' % r['7m']['obs'], '7 m windows alone, T >= %s: found' % t)
        m(pre + 'SevExp', '%.1f' % r['7m']['exp'], '... expected (no factor)')
        m(pre + 'SevP', pfm(r['7m']['p']), '... P')
        m(pre + 'AllObs', '%d' % r['all']['obs'], 'both arrays, T >= %s: found' % t)
        m(pre + 'AllExp', '%.1f' % r['all']['exp'], '... expected (no factor)')
        m(pre + 'AllP', pfm(r['all']['p']), '... P (no factor)')
        m(pre + 'CombExp', '%.1f' % r['combined_level']['exp'], 'combined, 7 m term x the star-free factor at the same '
          'level (drawn per resampling): expected')
        m(pre + 'CombP', pfm(r['combined_level']['p']), '... P')
        m(pre + 'CombFiveP', pfm(r['combined_T5']['p']), '... with the T >= 5 factor instead: P')
m('SrAddResObs', '%d' % _ho_obs, 'reserved blocks: unattributed found (full mask)')
m('SrAddResExp', '%.1f' % HO_EXP, '... expected')
m('SrAddLatObs', '%d' % X_OBS, 'blocks added later: unattributed found')
m('SrAddLatExp', '%.1f' % X_LAM, '... expected')
m('SrPoolObs', '%d' % _obs_pool, 'main + additional observations pooled (full mask, information only): found')
m('SrPoolExp', '%.1f' % POOL['pooled_full_mask']['exp'], '... expected')
m('SrPoolP', pfm(POOL['pooled_full_mask']['p']), '... P')
for mk in MASKS:
    c = CLU[mk]
    pre = 'SrCl%s' % TAGM[mk]
    m(pre + 'StarK', '%d' % c['star_k'], 'windows with an unattributed largest group that hold a second (%s)' % MASK_LAB[mk])
    m(pre + 'StarN', '%d' % c['star_n'], '... windows with an unattributed largest group')
    m(pre + 'CtrlK', '%d' % c['ctrl_k'], '... control exceedances with a second unattributed group')
    m(pre + 'CtrlN', '%d' % c['ctrl_n'], '... control exceedances')
    m(pre + 'UnifExp', '%.1f' % c['exp_uniform'], 'uniform-rate model: expected windows with a second group')
    m(pre + 'UnifP', pfm(c['p_uniform_fisher']), '... Fisher one-sided P')
    m(pre + 'WinExp', '%.1f' % c['model_a']['exp'], 'window-dependent model (a, per-window shares shrunk): expected')
    m(pre + 'WinP', pfm(c['model_a']['p']), '... P')
    m(pre + 'NoiseExp', '%.1f' % c['model_b']['exp'], 'window-dependent model (b, own near-threshold noise-peak count): '
      'expected')
    m(pre + 'NoiseP', pfm(c['model_b']['p']), '... P')
    m(pre + 'NoiseRatio', '%.2f' % c['model_b']['star_n45_over_ctrl'], 'stars\' near-threshold noise-peak count / '
      'controls\' (exceedance positions)')
    m(pre + 'RateExp', '%.1f' % c['model_c']['exp'], 'window-dependent model (c, the window\'s control exceedance rate): '
      'expected')
    m(pre + 'RateP', pfm(c['model_c']['p']), '... P')

# per reading: 90 per cent range of the resampled expectation (the forest figure's bar), and the drawn-factor rows
DA = DRAWN['n_ge5']
_lamA = {k: scaled(k[0], k[1], FD['n_ge5'])[3] for k in ORDER}
for k in ORDER:
    t = TAGR[k[0]] + TAGM[k[1]]
    m('Sr%sExpLo' % t, '%.1f' % np.percentile(LAM1[k], 5), '%s, %s: 5 per cent point of the resampled expectation'
      % (RULE_LAB[k[0]], MASK_LAB[k[1]]))
    m('Sr%sExpHi' % t, '%.1f' % np.percentile(LAM1[k], 95), '... 95 per cent point')
    m('Sr%sDrExp' % t, '%.1f' % DA['exp_each']['%s | %s' % k], '... 7 m expectation x the above-threshold star-free '
      'factor drawn per simulation: expected')
    m('Sr%sDrExpLo' % t, '%.1f' % np.percentile(_lamA[k], 5), '... its 5 per cent point')
    m('Sr%sDrExpHi' % t, '%.1f' % np.percentile(_lamA[k], 95), '... its 95 per cent point')
    m('Sr%sDrP' % t, pfm(DA['p_each']['%s | %s' % k]), '... P (exploratory)')

# ------------------------------------------------------------------ the chance table (all readings, and compact)
DAG = '$^\\dagger$'
WBF, NFF = 'whole beam', 'nearest field'
TROWS = []
for mk in MASKS:
    ml = MASK_LAB[mk]
    for r_ in RULES:
        t = TAGR[r_] + TAGM[mk]
        lab = {'largest': 'Standard rule (largest group)', 'nearest': 'Largest group', 'any': 'Any group in a window',
               'every': 'Every group'}[r_]
        if r_ == 'largest' and mk == 'pre':
            lab += ', main reading'
        TROWS.append((lab + DAG, NFF if r_ == 'nearest' else WBF, ml, 'Sr%sObs' % t, 'Sr%sExp' % t, 'Sr%sP' % t))
        TROWS.append(('\\quad 7\\,m term $\\times$ star-free factor', NFF if r_ == 'nearest' else WBF, ml,
                      'Sr%sObs' % t, 'Sr%sDrExp' % t, 'Sr%sDrP' % t))
    for A_, al in (('Sev', '7\\,m'), ('Twl', '12\\,m')):
        TROWS.append(('\\quad %s windows only' % al, WBF, ml, 'Sr%s%sObs' % (A_, TAGM[mk]), 'Sr%s%sExp' % (A_, TAGM[mk]),
                      'Sr%s%sP' % (A_, TAGM[mk])))
TROWS.append(None)
for mk in MASKS:
    for t_, Tw in (('5.25', 'Q'), ('5.50', 'H')):
        if LV[mk][t_].get('degenerate'):
            continue
        pre = 'SrLv%s%s' % (Tw, TAGM[mk])
        _sx = ', full mask' if mk == 'full' else ''
        TROWS.append(('12\\,m windows only, $T\\ge%s$%s' % (t_.rstrip('0'), _sx), WBF, MASK_LAB[mk], pre + 'TwlObs',
                      pre + 'TwlExp', pre + 'TwlP'))
        TROWS.append(('Both arrays, $T\\ge%s$, 7\\,m term $\\times$ factor%s' % (t_.rstrip('0'), _sx), WBF, MASK_LAB[mk],
                      pre + 'AllObs', pre + 'CombExp', pre + 'CombP'))
TROWS.append(None)
TROWS.append(('Secondary peaks only', WBF, MASK_LAB['full'], 'QaObs', 'QaExp', None))
TROWS.append(('Second unattributed group, crossing windows', WBF, MASK_LAB['full'], 'SrClFullStarK', 'SrClFullUnifExp',
              'SrClFullUnifP'))
TROWS.append(('\\quad window-dependent noise rate', WBF, MASK_LAB['full'], 'SrClFullStarK', 'SrClFullRateExp',
              'SrClFullRateP'))
TROWS.append(None)
TROWS.append(('Additional observations: reserved blocks', WBF, MASK_LAB['full'], 'CgHoObs', 'CgHoExp', 'CgHoProb'))
TROWS.append(('Additional observations: blocks added later', WBF, MASK_LAB['full'], 'QxObsUnattr', 'QxLam', 'QxPGe'))
COMPACT = {('SrLrgPreObs', 'SrLrgPreExp'), ('SrLrgPreObs', 'SrLrgPreDrExp'), ('SrLrgFullObs', 'SrLrgFullExp'),
           ('SrLrgFullObs', 'SrLrgFullDrExp'), ('SrCellPreObs', 'SrCellPreExp'), ('SrCellFullObs', 'SrCellFullExp'),
           ('SrSevPreObs', 'SrSevPreExp'), ('SrTwlPreObs', 'SrTwlPreExp'),
           ('SrLvQPreTwlObs', 'SrLvQPreTwlExp'), ('SrLvQFullTwlObs', 'SrLvQFullTwlExp'), ('QaObs', 'QaExp'),
           ('SrClFullStarK', 'SrClFullUnifExp'), ('CgHoObs', 'CgHoExp'), ('QxObsUnattr', 'QxLam')}
_TF = ['% GENERATED by s2_r42.py (round 4240) -- do not hand-edit.  ALL readings (drawn by fig_n4_r38.py); every P '
       'exploratory; the secondary-peak row carries no P (selected after the surplus was seen).',
       '\\begin{tabular}{@{}lllrrr@{}}', '\\hline', 'Way of counting & Field & Mask & $N_{\\rm obs}$ & $\\bar N$ & $P$ \\\\',
       '\\hline']
_TC = ['% GENERATED by s2_r42.py (round 4240) -- do not hand-edit.  The essential readings (all in tab_chance_full_r42.tex).',
       '\\begin{tabular}{@{}lrrr@{}}', '\\hline', 'Way of counting & $N_{\\rm obs}$ & $\\bar N$ & $P$ \\\\', '\\hline']
_prev_main = None
for r_ in TROWS:
    if r_ is None:
        _TF.append('\\hline')
        if _TC[-1] != '\\hline':
            _TC.append('\\hline')
        continue
    pc = ('\\' + r_[5]) if r_[5] else '--'
    _TF.append('%s & %s & %s & \\%s & \\%s & %s \\\\' % (r_[0], r_[1], r_[2], r_[3], r_[4], pc))
    if not r_[0].startswith('\\quad'):
        _prev_main = r_
    if (r_[3], r_[4]) in COMPACT:
        lab = r_[0].replace(DAG, '')
        if not lab.startswith('\\quad'):
            lab += (', nearest field' if r_[1] == NFF else '') + (', full mask' if r_[2] == MASK_LAB['full']
                                                                    and 'full mask' not in lab else '')
        elif _prev_main is not None and _prev_main[2] == MASK_LAB['full'] and 'factor' in lab:
            lab += ' (full mask)'
        _TC.append('%s & \\%s & \\%s & %s \\\\' % (lab + (DAG if DAG in r_[0] else ''), r_[3], r_[4], pc))
_TF += ['\\hline', '\\end{tabular}']
_TC += ['\\hline', '\\end{tabular}']
open(os.path.join(HERE, 'tab_chance_full_r42.tex'), 'w').write('\n'.join(_TF) + '\n')
open(os.path.join(HERE, 'tab_chance_r42.tex'), 'w').write('\n'.join(_TC) + '\n')

os.makedirs(os.path.join(HERE, 'numbers'), exist_ok=True)
with open(os.path.join(HERE, 'numbers/survey_numbers_round4240.tex'), 'w') as fh:
    fh.write('%% GENERATED by s2_r42.py (round %d) -- do not hand-edit.  Every P is exploratory.\n' % ROUND)
    for k in sorted(M):
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, M[k][0], M[k][1]))
json.dump(dict(generated_by='s2_r42.py', round=ROUND, seeds=dict(minp=SEED_MINP, pc=SEED_PC, pc_draw=SEED_PCDRAW,
                                                                  clustering=SEED_CLUS), nsim=NSIM,
               macros={k: dict(value=v, meaning=mm) for k, (v, mm) in M.items()}, **REC),
          open(os.path.join(HERE, 's2_r42.json'), 'w'), indent=1, default=float)
with open(os.path.join(HERE, 's2_family_r42.csv'), 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['rule', 'mask', 'observed', 'expected', 'p_exploratory', 'p_factor_drawn_above', 'exp_factor_drawn_above'])
    for k, v in FAM.items():
        kk = '%s | %s' % k
        w.writerow([RULE_LAB[k[0]], MASK_LAB[k[1]], v['obs'], '%.3f' % v['exp'], '%.5f' % v['p'],
                    '%.5f' % DRAWN['n_ge5']['p_each'][kk], '%.3f' % DRAWN['n_ge5']['exp_each'][kk]])
with open(os.path.join(HERE, 's2_pcgrid_r42.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(PCGRID[0]))
    w.writeheader()
    for r in PCGRID:
        w.writerow(r)
print('s2_r42: %d macros (%.0f s)' % (len(M), time.time() - T0))
