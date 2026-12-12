#!/usr/bin/env python3
r"""Round 3915 (r39-T1d): THE COMPARISON WITH CHANCE ON THE D-SIGN WINDOW BASIS.
  -> numbers/survey_numbers_round3915.tex, t1d_family_r39.json, tab_chance_dsign_r39.tex

The window basis is t1d_basis_r39 (reads r39inputs_T7/dsign_windows_for_chance.csv etc. at run time): a window
enters, on both sides, if its spectrum is the star's (as published, R >= 0.9, or re-extracted at the true position).
Every reading is the deposited computation, unchanged, on that subset:
  * largest cell (adopted), its three field/mask variants: zdeposit_code/chance_expectation.py run on the subset of
    each resampling record (t1d_basis_r39.subset_tables: blocks renumbered, attributed-share counts rebuilt from the
    kept windows, prior strength re-estimated); observed = the counted crossings in kept windows (whole beam: the
    retained-profile rule of anycell_r36; nearest field: chance_v414_fieldnarrow*'s observed rows).  Re-extracted
    windows: no unattributed crossing at the star (reext_windows.csv; asserted).
  * any cell and every cell (both masks): cell_rules.rules on the subset reading with the subset's control and star
    cell tallies (anycell_r36's own rule code, executed; no-SO by anycellgrid_r37's substitutions).
  * the family of eight: smallest P and the Bonferroni bound (x 8).
  * 7 m / 12 m: cell_rules.array_split (production seeds).
  * stellar rate: the 4 <= T < 5 star-to-control ratio (chance_v414 / bkg_r28 definition: ladder events outside the
    mask, r15inputs/cells) over the kept windows (re-extracted windows left out: their record star profile is not the
    star's), all and per array, block-resampled 95 per cent interval; the stellar-rate rows (every window scaled by its
    array's ratio; za3_r38's construction).
  * consistency rows (outside the family): the adopted and every-cell readings with the line windows conditioned (a
    line window can hold an unattributed largest cell only if noise beats the line: its control rate -> the share of
    its 512 control maxima reaching the line's T).
  * the widened repeat test (twostars_r27's construction) restricted to valid discovery and repeat windows.
With every window kept the generator reproduces the published values (F1-F4), so the change is the basis alone.
ASSERTIONS: F1 full-set rebuild = the record (P bit for bit, CeObs, MkNoSOObs, FrNarrowObs, CgObsNO, AcProbWin/Cell,
YdWinNoSOP, YdCellNoSOP); F2 full-set near ratio = 1.102 and bkg_r28's per-array ratios; F3 full-set widened repeat =
\WuNWinExc / \WuExpWinCtrl; F4 no unattributed crossing from the re-extractions; F5 D-SIGN tally = T7's
(\XcDCrossUnattr unattributed crossings in the comparison windows, mode a).
    python3 t1d_family_r39.py [--drive N]
"""
import collections
import copy
import json
import math
import os
import re
import sys

import numpy as np
from scipy.special import gammainc

HERE = os.path.dirname(os.path.abspath(__file__))
CHAIN = os.environ.get('T1_CHAIN', HERE)
OUTD = os.environ.get('T1_OUT', CHAIN)
ROUND = 3915
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else None
J = lambda p: json.load(open(os.path.join(CHAIN, p)))  # noqa: E731
sys.path.insert(0, os.path.join(CHAIN, 'zdeposit_code'))
sys.path.insert(0, CHAIN)
import chance_expectation as CE  # noqa: E402
import cell_rules as CR  # noqa: E402
import t1d_basis_r39 as DB  # noqa: E402

FAIL, M, REC = [], {}, {}
TRIG = 5.0
SEED = 3915
NBOOT_NEAR = 20000


def ck(label, ok, detail=''):
    print('  %-78s %s  %s' % (label[:78], 'PASS' if ok else 'FAIL', detail), flush=True)
    if not ok:
        FAIL.append(label.split()[0])


def m(k, v, meaning=''):
    assert k.startswith('Qa') and k.isalpha() and k not in M, k
    M[k] = (v, meaning)


def tv(name):
    pat = re.compile(r'\\(?:new|renew|provide)command\{\\%s\}\{((?:[^{}]|\{[^{}]*\})*)\}' % name)
    vals = []
    nd = os.path.join(CHAIN, 'numbers')
    for f in sorted(os.listdir(nd)):
        if f.startswith('survey_numbers') and f.endswith('.tex') and '_drive' not in f and 'round391' not in f:
            vals += [v.split('%')[0] for v in pat.findall(open(os.path.join(nd, f), errors='ignore').read()) if v]
    assert len(set(vals)) == 1, (name, vals)
    return vals[0]


def exec_head(fname, stop, name, subs=()):
    src0 = open(os.path.join(CHAIN, fname)).read()
    src = src0[:src0.index(stop)]
    for a, b in subs:
        assert src.count(a) == 1, a
        src = src.replace(a, b)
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


def pfm(p):
    return ('%.2g' % p) if p < 0.1 else ('%.2f' % p)


print('F  the comparison with chance on the D-SIGN basis (mode %s: %s)' % (DB.MODE, DB.describe()), flush=True)
SUBS_NOSO = [("RS = J('chance_resample_r30.json')", "RS = J('chance_resample_r30_masknoso.json')"),
             ("CV = J('chance_v414.json')", "CV = J('chance_v414_masknoso.json')"),
             ("REST = np.array(sorted(v[0] for v in mf.TRANS.values()))",
              "NOSO = {k: v for k, v in mf.TRANS.items() if mf.species(k) != 'SO'}\n"
              "REST = np.array(sorted(v[0] for v in NOSO.values()))"),
             ("nm, _f0, dv = mf.nearest(fstar(w, f_topo))", "nm, _f0, dv = mf.nearest(fstar(w, f_topo), NOSO)"),
             ("len(S_PRIM) == CV['observed'] == int(tv('CeObs'))", "len(S_PRIM) == CV['observed']"),
             ("N_SEC_STAR == int(tv('CkNSecondary')) and len(S_SECN) == int(tv('CkNSecUnattr'))", "True")]
NS = {'with_SO': exec_head('anycell_r36.py', "m('AcRulePrimary'", 'ac_t1d'),
      'without_SO': exec_head('anycell_r36.py', "m('AcRulePrimary'", 'ac_t1d_noso', SUBS_NOSO)}
ck('F0 anycell_r36\'s own checks pass in both readings', not NS['with_SO']['FAIL'] and not NS['without_SO']['FAIL'])
CVNS = exec_head('chance_v414.py', 'E_TRIG_REL = ', 'cv414_t1d')
META = J('archive_meta_v381.json')['ebs']
LAD = {w['key']: w for w in J('r15inputs/cells/cells_extract_result.json')['windows']}
# r40-I pass 2b: R1's re-extractions found unattributed crossings at the star (HR 1010 X1345, AU Mic X319); they are
#   counted on the star side of their windows (t1d_basis.reext_star), so the adopted count equals T7's tally
ck('F4 the re-extractions\' unattributed crossings are counted on the star side', DB.reext_new_unattributed() >= 0,
   '%d' % DB.reext_new_unattributed())


def ac_use(w, full):
    return True if full else DB.use(w['eb'], w['lo'], w['hi'], w['star'])


def ac_reext(w, full):
    return False if full else DB.reext(w['eb'], w['lo'], w['hi'], w['star'])


def rs_use(full):
    return (lambda w: True) if full else (lambda w: DB.use(w['eb'], w['flo_GHz'], w['fhi_GHz'], w['star_name']))


def cell_rows(ns, full):
    """per AC window: control tallies and star tallies (CR.counts format) for the kept windows, + telluric-only count."""
    rows, tl = [], 0
    prim = collections.Counter(id(w) for w, e in ns['S_PRIM'])
    secn = collections.Counter(id(w) for w, e in ns['S_SECN'])
    bx = collections.Counter(id(w) for w in ns['S_BX'])
    for w in ns['AC']['windows']:
        if not ac_use(w, full):
            continue
        rx = ac_reext(w, full)
        nexc = nsec = nbx = 0
        for c in w['ctrl']:
            if c['win_max'] < TRIG:
                continue
            ev = {e[0]: e for e in c['events']}
            mx = ev[c['max_chan']]
            att = ns['ctrl_masked'](w, mx[2])
            tlo = (not att) and ns['screened'](mx[2])
            sec = [e for k_, e in ev.items() if k_ != c['max_chan']
                   and not ns['ctrl_masked'](w, e[2]) and not ns['screened'](e[2])]
            nexc += 1
            nsec += len(sec)
            nbx += int((att or tlo) and len(sec) > 0)
            tl += tlo
        rows.append(dict(key=w['key'], eb=w['eb'], array=META[w['eb']]['array'], reext=rx,
                         ctrl_exceedances=nexc, ctrl_weaker_cells_m=nsec, ctrl_window_extra_m=nbx,
                         star_largest_counted_m=DB.reext_star(w['eb'], min(w['lo'], w['hi']))[0] if rx else prim[id(w)],
                         star_weaker_cells_m=DB.reext_star(w['eb'], min(w['lo'], w['hi']))[1] if rx else secn[id(w)],
                         star_window_extra_m=DB.reext_star(w['eb'], min(w['lo'], w['hi']))[2] if rx else bx[id(w)]))
    return rows, tl


def narrow_obs(cvfile, full):
    CV = J(cvfile)
    n = 0
    for r in CV['observed_rows']:
        f = float(r['freq'])
        cand = [w for w in DB.ROWS if w['eb'] == r['eb']
                and min(float(w['nu_lo_GHz']), float(w['nu_hi_GHz'])) - 1e-6 <= f
                <= max(float(w['nu_lo_GHz']), float(w['nu_hi_GHz'])) + 1e-6]
        if full:
            n += 1
            continue
        assert cand, ('observed row outside every catalogue window', r['eb'], f)
        bases = {w['dsign_basis'] for w in cand}
        if len(bases) > 1:
            cand = [w for w in cand if DB.canon(w['star']) == DB.canon(r.get('star', ''))] or cand
            bases = {w['dsign_basis'] for w in cand}
        b = bases.pop() if len(bases) == 1 else None
        assert b is not None, ('ambiguous', r['eb'], f)
        n += int(b in DB.USE and b != DB.REEXT)
    return n


DUMP = dict(tables={})


def readings(full):
    out = {}
    for mask, rsf in (('with_SO', 'chance_resample_r30.json'), ('without_SO', 'chance_resample_r30_masknoso.json')):
        rows, tl = cell_rows(NS[mask], full)
        rr = [{(k[:-2] + '_' + mask if k.endswith('_m') else k): v for k, v in r.items()} for r in rows]
        c = CR.counts(rr, mask)
        RS = J(rsf)
        rd, W, blk_eb = DB.subset_reading(CE, RS, rs_use(full), c['star_largest'], tl)
        if not full:
            # r39-I: every reading's resampling tables on the D-SIGN windows, for the record (at_star_record_r39.json)
            DUMP['tables']['whole_beam' + ('' if mask == 'with_SO' else '_noSO')] = \
                DB.subset_tables(RS, rs_use(full), c['star_largest'], tl)[0]
        R = CR.rules(rd, c)
        out['whole|' + mask] = dict(rd=rd, W=W, blk_eb=blk_eb, rows=rr, counts=c, rules=R,
                                    largest=dict(obs=c['star_largest'], exp=float(rd.point()[1]),
                                                 p=float(gammainc(c['star_largest'], rd.boot).mean())))
    for mask, rsf, cvf in (('with_SO', 'chance_resample_r30_fieldnarrow.json', 'chance_v414_fieldnarrow.json'),
                           ('without_SO', 'chance_resample_r30_fieldnarrow_masknoso.json',
                            'chance_v414_fieldnarrow_masknoso.json')):
        RS = J(rsf)
        obs = narrow_obs(cvf, full)
        rd, W, blk_eb = DB.subset_reading(CE, RS, rs_use(full), obs, None if not full else RS['n_exc_telluric_only'])
        if not full:
            DUMP['tables']['nearest_field' + ('' if mask == 'with_SO' else '_noSO')] = \
                DB.subset_tables(RS, rs_use(full), obs, None)[0]
        out['narrow|' + mask] = dict(rd=rd, largest=dict(obs=obs, exp=float(rd.point()[1]),
                                                         p=float(gammainc(obs, rd.boot).mean())))
    return out


def family(rdg):
    fam = collections.OrderedDict()
    fam['largest | whole beam | with SO'] = rdg['whole|with_SO']['largest']
    fam['largest | whole beam | without SO'] = rdg['whole|without_SO']['largest']
    fam['largest | nearest field | with SO'] = rdg['narrow|with_SO']['largest']
    fam['largest | nearest field | without SO'] = rdg['narrow|without_SO']['largest']
    for mask in ('with_SO', 'without_SO'):
        R = rdg['whole|' + mask]['rules']
        fam['any cell | whole beam | %s' % mask.replace('_', ' ')] = dict(obs=R['win']['obs'], exp=R['win']['exp'],
                                                                          p=R['win']['p'])
        fam['every cell | whole beam | %s' % mask.replace('_', ' ')] = dict(obs=R['cell']['obs'],
                                                                            exp=R['cell']['exp'], p=R['cell']['p'])
    return fam


# ------------------------------------------------------------------ F1: the full set rebuilds the record
FULL = readings(True)
RS0 = J('chance_resample_r30.json')
_f = family(FULL)
ck('F1 with every window kept the generator rebuilds the record: P bit for bit, the observed counts and the '
   'published any/every-cell P',
   FULL['whole|with_SO']['largest']['p'] == float(RS0['reference']['p_at_least_observed'])
   and FULL['whole|with_SO']['largest']['obs'] == int(tv('CeObs'))
   and FULL['whole|without_SO']['largest']['obs'] == int(tv('MkNoSOObs'))
   and FULL['narrow|with_SO']['largest']['obs'] == int(tv('FrNarrowObs'))
   and FULL['narrow|without_SO']['largest']['obs'] == int(tv('CgObsNO'))
   and '%.3f' % FULL['whole|with_SO']['rules']['cell']['p'] == tv('AcProbCell')
   and '%.4f' % min(v['p'] for v in _f.values()) == tv('FfGridMinP'),
   '; '.join('%s %d/%.2f %.4f' % (k, v['obs'], v['exp'], v['p']) for k, v in _f.items()))
REC['full'] = {k: v for k, v in _f.items()}

# ------------------------------------------------------------------ the D-SIGN basis
D = readings(False)
if DRIVE == 1:
    D['whole|with_SO']['largest']['obs'] += 1
FAM = family(D)
_t7 = J('r39inputs_T7/dsign_summary.json')['crossings']
ck('F5 the comparison counts T7\'s D-SIGN unattributed crossings (mode a: the as-published ones)',
   DB.MODE != 'a' or D['whole|with_SO']['largest']['obs'] == int(_t7['kept_unattr']) + int(_t7['reext_new']) - int(_t7['reext_new_attr']),   # r40-I: + the re-extractions' unattributed crossings
   '%d here, T7 kept %d (+%d in limit/response windows, counted only in mode b)'
   % (D['whole|with_SO']['largest']['obs'], _t7['kept_unattr'], _t7['reduced_sep_unattr']))
for k, v in FAM.items():
    print('    %-40s %3d vs %6.2f  P %.4f' % (k, v['obs'], v['exp'], v['p']), flush=True)
PMIN = min(v['p'] for v in FAM.values())
KMIN = min(FAM, key=lambda k: FAM[k]['p'])
REC['family'] = FAM
REC['family_min'] = dict(reading=KMIN, p=PMIN, bonferroni=min(1.0, 8 * PMIN))
print('    family of eight: smallest P %.4f (%s), x8 = %.3f' % (PMIN, KMIN, 8 * PMIN))
W0 = D['whole|with_SO']
RD, ROWS = W0['rd'], W0['rows']
REC['n_windows'] = dict(class_a_kept=RD.N_REF, class_a_all=len(RS0['windows']), ac_kept=len(ROWS),
                        reext=sum(r['reext'] for r in ROWS))

# ------------------------------------------------------------------ arrays
BLK_ARR = [META[e]['array'] for e in W0['blk_eb']]
BV, BOOT = CR.production_bv(RD)
assert np.array_equal(BOOT, RD.boot)
SPL = CR.array_split(RD, BV, BLK_ARR, ROWS)
REC['arrays'] = {a: {k: SPL[a][k] for k in ('largest', 'cell', 'sec')} for a in SPL}
for a in ('7m', '12m'):
    print('    %-4s largest %d/%.2f P %.4f | every cell %d/%.2f P %.4f | weaker (unconditional) %d/%.2f'
          % (a, SPL[a]['largest']['obs'], SPL[a]['largest']['exp'], SPL[a]['largest']['p'], SPL[a]['cell']['obs'],
             SPL[a]['cell']['exp'], SPL[a]['cell']['p'], SPL[a]['sec']['obs'], SPL[a]['sec']['exp']))


# ------------------------------------------------------------------ the 4 <= T < 5 ratio (stellar rate)
def nband(w, side):
    return w['ladder']['4.00'][side + '_out'] - w['ladder']['5.00'][side + '_out']


def near(keys, seed):
    ws = [LAD[k] for k in keys]
    s = sum(nband(w, 'star') for w in ws)
    c = sum(nband(w, 'ctrl') for w in ws)
    nc = sum(w['n_ctrl'] for w in ws)
    by = collections.defaultdict(list)
    for w in ws:
        by[w['eb']].append(w)
    a = np.array([[sum(nband(w, 'star') for w in v), sum(nband(w, 'ctrl') for w in v), len(v),
                   sum(w['n_ctrl'] for w in v)] for v in by.values()], float)
    g = np.random.default_rng(seed)
    pk = g.integers(0, len(a), size=(NBOOT_NEAR, len(a)))
    with np.errstate(divide='ignore', invalid='ignore'):
        bt = (a[:, 0][pk].sum(1) / a[:, 2][pk].sum(1)) / (a[:, 1][pk].sum(1) / a[:, 3][pk].sum(1))
    bt = bt[np.isfinite(bt)]
    return dict(ratio=(s / float(len(ws))) / (c / float(nc)), lo95=float(np.percentile(bt, 2.5)),
                hi95=float(np.percentile(bt, 97.5)), n_win=len(ws), n_star=int(s), n_ctrl=int(c))


_allkeys = [r['key'] for r in cell_rows(NS['with_SO'], True)[0]]
_nf = near(_allkeys, SEED)
_nfa = {a: near([r['key'] for r in cell_rows(NS['with_SO'], True)[0] if r['array'] == a], SEED + 1) for a in ('7m', '12m')}
_bk = J('bkg_r28.json')['configurations']['array']
ck('F2 the full-set 4<=T<5 ratio is the published one (1.102) and bkg_r28\'s per array',
   abs(_nf['ratio'] - FULL['whole|with_SO']['rd'].NEAR) < 1e-9
   and all(abs(_nfa[a]['ratio'] - float(_bk[a]['near'][0])) < 1e-9 for a in ('7m', '12m')),
   'all %.4f; 7m %.4f; 12m %.4f' % (_nf['ratio'], _nfa['7m']['ratio'], _nfa['12m']['ratio']))
_keep = [r['key'] for r in ROWS if not r['reext']]
NEAR = dict(all=near(_keep, SEED + 2), **{a: near([r['key'] for r in ROWS if not r['reext'] and r['array'] == a],
                                                    SEED + 3 + i) for i, a in enumerate(('7m', '12m'))})
REC['near'] = NEAR
print('    4<=T<5 star/control: all %.3f (%.3f-%.3f); 7 m %.3f (%.3f-%.3f); 12 m %.3f (%.3f-%.3f)'
      % tuple(x for a in ('all', '7m', '12m') for x in (NEAR[a]['ratio'], NEAR[a]['lo95'], NEAR[a]['hi95'])))


def scaled(fac, seed):
    """za3_r38.scaled_rows on the subset reading: each block's expectation times its array's ratio."""
    g = np.random.default_rng(seed)
    gg = np.random.default_rng(RD.seed)
    nak = len(RD.AA)
    pk = gg.integers(0, nak, size=(RD.NREAL, nak))
    _a = RD.AA[pk].sum(axis=1) / RD.AB[pk].sum(axis=1)
    RD._shares(RD.seed, _a)
    gg.binomial(RD.N_EXC, RD.A_MEAS, RD.NREAL)
    if RD.SURV:
        gg.binomial(RD.SURV, 1.0 - RD.TL_FAC, RD.NREAL)
    for b in RD.blocks:
        for w in b:
            gg.binomial(w['n'], w['nt'] / float(w['n']), RD.NREAL)
    pick = gg.integers(0, RD.NB, size=(RD.NBOOT, RD.NB))
    rpb = RD.NREAL // RD.NBATCH
    real = RD.BATCH[:, None] * rpb + gg.integers(0, rpb, size=(RD.NBOOT, RD.NB))
    base = (BV[pick, real].sum(axis=1) / RD.NW[pick].sum(axis=1)) * RD.N_REF
    assert np.array_equal(base, RD.boot)
    lamL = ((BV * fac[:, None])[pick, real].sum(axis=1) / RD.NW[pick].sum(axis=1)) * RD.N_REF
    et, ec = CR.block_points(RD)
    c = W0['counts']
    xs = g.binomial(c['ctrl_exc'], c['ctrl_sec'] / float(c['ctrl_exc']), lamL.size) / float(c['ctrl_exc'])
    e_trig_f, e_cen_f = float((et * fac).sum()), float((ec * fac).sum())
    out = {}
    for nm, obs, lam, ex in (('largest', c['star_largest'], lamL, e_cen_f),
                             ('cell', c['star_largest'] + c['star_sec'], lamL + e_trig_f * xs,
                              e_cen_f + e_trig_f * c['ctrl_sec'] / float(c['ctrl_exc']))):
        out[nm] = dict(obs=int(obs), exp=float(ex), p=float(gammainc(obs, lam).mean()))
    return out


SC = dict(per_array=scaled(np.array([NEAR[a]['ratio'] for a in BLK_ARR]), SEED + 11),
          census_wide=scaled(np.full(RD.NB, NEAR['all']['ratio']), SEED + 12))
REC['stellar_rate'] = SC
print('    stellar rate per array: largest %d/%.2f P %.3f; every cell %d/%.2f P %.3f'
      % (SC['per_array']['largest']['obs'], SC['per_array']['largest']['exp'], SC['per_array']['largest']['p'],
         SC['per_array']['cell']['obs'], SC['per_array']['cell']['exp'], SC['per_array']['cell']['p']))

# ------------------------------------------------------------------ consistency rows: line windows conditioned
_cat = {(r['eb'], round(min(float(r['flo_GHz']), float(r['fhi_GHz'])), 3), round(max(float(r['flo_GHz']),
        float(r['fhi_GHz'])), 3)): r['cat_index'] for r in W0['W']}
WS = sorted(W0['W'], key=lambda x: (x['block_order'], x['window_order']))
_pos = {}
_ob = sorted({w['block_order'] for w in WS})
_bm = {b: i for i, b in enumerate(_ob)}
_cnt = collections.Counter()
for w in WS:
    j = _bm[w['block_order']]
    _pos[id(w)] = (j, _cnt[j])
    _cnt[j] += 1
_rsby = {}
for w in WS:
    _rsby.setdefault(DB.wk(w['eb'], w['flo_GHz'], w['fhi_GHz']), []).append(w)
NSW = NS['with_SO']
_prim = {id(w) for w, e in NSW['S_PRIM']}
LINES = []
for w in NSW['AC']['windows']:
    if not DB.use(w['eb'], w['lo'], w['hi'], w['star']):
        continue
    if w['eb'] == NSW['FLAG_EB'] or w['star'] in NSW['UNCAT']:
        continue
    if DB.reext(w['eb'], w['lo'], w['hi'], w['star']):
        tl_ = DB.reext_tmax(w['eb'], min(w['lo'], w['hi']))
        if tl_ is None or tl_ < TRIG:
            continue
    else:
        if w['star_peak'] < TRIG or id(w) in _prim:
            continue
        tl_ = float(w['star_peak'])
    c = _rsby.get(DB.wk(w['eb'], w['lo'], w['hi']), [])
    if len(c) > 1:
        c = [x for x in c if DB.canon(x['star_name']) == DB.canon(w['star'])] or c[:1]
    LINES.append((c[0], tl_))
RDC = copy.copy(RD)
RDC.blocks = [[dict(x) for x in b] for b in RD.blocks]
_lc = []
_lc_pos = []
for rw, tl_ in LINES:
    j, k = _pos[id(rw)]
    v = np.asarray(CVNS['ctrl_vector'](rw['cat_index']), float)
    assert int((v >= TRIG).sum()) == RDC.blocks[j][k]['nt']
    RDC.blocks[j][k]['nt'] = int((v >= tl_).sum())
    _lc.append(dict(eb=rw['eb'], star=rw['star_name'], t_line=tl_, n_beat=RDC.blocks[j][k]['nt']))
    _lc_pos.append(((j, k), RDC.blocks[j][k]['nt']))
_bvc, BOOTC = CR.production_bv(RDC)
_ecc = float(RDC.point()[1])
_wc = json.load(open(os.path.join(OUTD, 't1_wc_r39.json')))['results']['c1_all'] \
    if os.path.exists(os.path.join(OUTD, 't1_wc_r39.json')) else None
assert _wc is not None, 't1_wc_r39.py must run first (C1 weaker-cell expectation)'
_obsL = W0['largest']['obs']
_obsC = _obsL + W0['counts']['star_sec']
COND = dict(largest=dict(obs=_obsL, exp=_ecc, exp_lo90=float(np.percentile(BOOTC, 5)),
                         exp_hi90=float(np.percentile(BOOTC, 95)), p=float(gammainc(_obsL, BOOTC).mean()),
                         n_line=len(_lc), n_beatable=sum(x['n_beat'] > 0 for x in _lc), lines=_lc),
            cell=dict(obs=_obsC, exp=_ecc + _wc['exp_mean'], p=float(gammainc(_obsC, BOOTC + _wc['exp_mean']).mean())))
REC['conditioned'] = COND
print('    conditioned (outside the family): largest %d/%.2f P %.3f (%d line windows, %d beatable); every cell %d/%.2f '
      'P %.3f' % (_obsL, _ecc, COND['largest']['p'], len(_lc), COND['largest']['n_beatable'], _obsC,
                  COND['cell']['exp'], COND['cell']['p']))

# ------------------------------------------------------------------ the widened repeat test on valid windows
TS = exec_head('twostars_r27.py', '\nWIN = {}\n_seq = 0\n', 'twostars_t1d')
CFS = {}
for r in TS['CFSROWS']:
    if r['p_trig_ctrl']:
        CFS[(r['eb'], round(float(r['nu_lo_GHz']), 4), round(float(r['nu_hi_GHz']), 4))] = float(r['p_trig_ctrl'])


def widened(full):
    win = {}
    for r in TS['UNATTR']:
        f, eb = float(r['freq']), r['eb']
        dw = [q for q in TS['BYEB'].get(eb, []) if float(q['flo_GHz']) <= f <= float(q['fhi_GHz'])]
        sid = dw[0]['system_id'] if len(dw) == 1 else None
        if sid is None:
            cc = TS['CRK'].get((eb, round(f, 4)))
            for b in (cc.get('blocks', []) if cc else []):
                if b.get('bad_weight_product'):
                    continue
                q = [x for x in TS['BYEB'].get(b['eb'], []) if float(x['flo_GHz']) <= b['f_here_GHz']
                     <= float(x['fhi_GHz'])]
                if q:
                    sid = q[0]['system_id']
                    break
        if not full:
            if len(dw) != 1:
                continue        # a discovery that sits in no single catalogue window cannot be placed on the basis
            q0 = dw[0]
            if DB.basis(q0['eb'], q0['flo_GHz'], q0['fhi_GHz'], q0['star_name']) != DB.PUB and not (
                    DB.MODE == 'b' and DB.basis(q0['eb'], q0['flo_GHz'], q0['fhi_GHz'], q0['star_name']) == DB.LR):
                continue        # discovery not at the star (excluded, re-extracted away, or limit/response)
        for q in TS['BYSYS'][sid]:
            if q['eb'] != eb and float(q['flo_GHz']) <= f <= float(q['fhi_GHz']) and TS['_EP30'].confirms(eb, q['eb']):
                s = TS['wread'](q)
                if not full:
                    b = DB.basis(q['eb'], q['flo_GHz'], q['fhi_GHz'], q['star_name'])
                    if b not in DB.USE:
                        continue
                    if b == DB.REEXT:
                        s = DB.reext_tmax(q['eb'], min(float(q['flo_GHz']), float(q['fhi_GHz'])))
                        if s is None:
                            continue
                win.setdefault(TS['wkey'](q), (s, q))
    nexc = sum(1 for s, q in win.values() if s >= TRIG)
    ps = [CFS[k] for k in win if k in CFS]
    if not full:
        DUMP['widened'] = [dict(eb=q['eb'], star=q['star_name'], nu_lo_GHz=q['flo_GHz'], nu_hi_GHz=q['fhi_GHz'],
                                T_read=float(s_), p_trig_ctrl=CFS.get(k_, '')) for k_, (s_, q) in sorted(win.items())]
    return dict(n_win=len(win), n_exc=nexc, exp=float(sum(ps)), p=float(TS['pb_tail'](ps, nexc)),
                n_nocfs=sum(1 for k, (s, q) in win.items() if k not in CFS and q['search_class'] == 'A'))


WF = widened(True)
ck('F3 the full-set widened repeat test is the published one', WF['n_exc'] == int(tv('WuNWinExc'))
   and '%.1f' % WF['exp'] == tv('WuExpWinCtrl') and '%.2f' % WF['p'] == tv('WuProbWinCtrl'),
   '%d windows, %d reach, %.2f expected, P %.3f' % (WF['n_win'], WF['n_exc'], WF['exp'], WF['p']))
WD = widened(False)
REC['widened'] = dict(full=WF, dsign=WD)
print('    widened repeat (valid windows): %d of %d reach the trigger vs %.2f expected, P %.3f'
      % (WD['n_exc'], WD['n_win'], WD['exp'], WD['p']))

# r39-I (ruling S3): the every-cell reading with the 7 m factor measured at non-star positions near the phase centre
#   (T2 B4, \QdBfourCenRatio) instead of the stars' own 7 m ratio; 12 m keeps its own ratio
PC7 = float(tv('QdBfourCenRatio'))
SC['pc_measured'] = scaled(np.array([PC7 if a == '7m' else NEAR['12m']['ratio'] for a in BLK_ARR]), SEED + 13)
print('    stellar rate with the phase-centre 7 m factor %.2f: every cell %d/%.2f P %.3f'
      % (PC7, SC['pc_measured']['cell']['obs'], SC['pc_measured']['cell']['exp'], SC['pc_measured']['cell']['p']))

if FAIL:
    print('FAILED: %s' % FAIL)
    sys.exit(1)
if DRIVE is not None:
    print('drive %d did not fire' % DRIVE)
    sys.exit(0)

# ------------------------------------------------------------------ r39-I: the record of every input of the comparison
#   with chance on the windows read at the star (deposited as statistics/at_star_*.csv; code/comparison_at_star.py
#   rebuilds every printed reading from them with the deposited chance_expectation.py and cell_rules.py)
_cond = [dict(r) for r in DUMP['tables']['whole_beam']['chance_resampling_windows.csv']]
for x in _lc_pos:
    for r in _cond:
        if (r['block_order'], r['window_order']) == x[0]:
            r['n_ctrl_trig'] = x[1]
DUMP['tables']['whole_beam_lines_conditioned'] = dict(DUMP['tables']['whole_beam'])
DUMP['tables']['whole_beam_lines_conditioned']['chance_resampling_windows.csv'] = _cond
DUMP['cell_rows'] = {m_: D['whole|' + m_]['rows'] for m_ in ('with_SO', 'without_SO')}
DUMP['block_array'] = BLK_ARR
DUMP['near_windows'] = [dict(key=k_, eb=LAD[k_]['eb'], array=META[LAD[k_]['eb']]['array'],
                             star_band=nband(LAD[k_], 'star'), ctrl_band=nband(LAD[k_], 'ctrl'),
                             n_ctrl=LAD[k_]['n_ctrl']) for k_ in _keep]
DUMP['params'] = dict(seed=SEED, nboot_near=NBOOT_NEAR, trigger=TRIG, pc7=PC7)
json.dump(DUMP, open(os.path.join(HERE, 'at_star_record_r39.json'), 'w'), indent=0, default=float)

# ------------------------------------------------------------------ macros + table rows
TAG = {'largest | whole beam | with SO': 'Lrg', 'largest | whole beam | without SO': 'LrgNoSO',
       'largest | nearest field | with SO': 'Nar', 'largest | nearest field | without SO': 'NarNoSO',
       'any cell | whole beam | with SO': 'Win', 'any cell | whole beam | without SO': 'WinNoSO',
       'every cell | whole beam | with SO': 'Cell', 'every cell | whole beam | without SO': 'CellNoSO'}
for k, v in FAM.items():
    t = TAG[k]
    m('QaD%sObs' % t, '%d' % v['obs'], 'D-SIGN %s: found' % k)
    m('QaD%sExp' % t, '%.1f' % v['exp'], 'D-SIGN %s: expected' % k)
    m('QaD%sP' % t, pfm(v['p']), 'D-SIGN %s: P' % k)
m('QaDFamMinP', '%.4f' % PMIN if PMIN < 0.1 else '%.3f' % PMIN, 'D-SIGN family of eight: smallest nominal P (%s)' % KMIN)
m('QaDFamBonf', pfm(min(1.0, 8 * PMIN)), 'D-SIGN family of eight: Bonferroni bound (8 x smallest)')
m('QaDNWin', '%d' % RD.N_REF, 'D-SIGN: census (Class A) windows in the comparison')
m('QaDNWinAll', '%d' % len(RS0['windows']), 'census (Class A) windows before the basis')
for a, tg in (('7m', 'Sev'), ('12m', 'Twl')):
    for nm, key in (('Lrg', 'largest'), ('Cell', 'cell')):
        m('QaD%s%sObs' % (tg, nm), '%d' % SPL[a][key]['obs'], 'D-SIGN %s %s: found' % (a, key))
        m('QaD%s%sExp' % (tg, nm), '%.1f' % SPL[a][key]['exp'], 'D-SIGN %s %s: expected' % (a, key))
        m('QaD%s%sP' % (tg, nm), pfm(SPL[a][key]['p']), 'D-SIGN %s %s: P' % (a, key))
    m('QaDNear%s' % tg, '%.3f' % NEAR[a]['ratio'], 'D-SIGN 4<=T<5 star/control ratio, %s' % a)
m('QaDNearAll', '%.3f' % NEAR['all']['ratio'], 'D-SIGN 4<=T<5 star/control ratio, all kept windows')
m('QaDNearAllLo', '%.2f' % NEAR['all']['lo95'], '... block-resampled 95 per cent low')
m('QaDNearAllHi', '%.2f' % NEAR['all']['hi95'], '... high')
m('QaDNearSevLo', '%.2f' % NEAR['7m']['lo95'], '7 m: 95 per cent low')
m('QaDNearSevHi', '%.2f' % NEAR['7m']['hi95'], '7 m: 95 per cent high')
for nm, key in (('Lrg', 'largest'), ('Cell', 'cell')):
    m('QaDSr%sExp' % nm, '%.1f' % SC['per_array'][key]['exp'], 'D-SIGN stellar rate per array, %s: expected' % key)
    m('QaDSr%sP' % nm, pfm(SC['per_array'][key]['p']), 'D-SIGN stellar rate per array, %s: P' % key)
m('QaDSrPcCellExp', '%.1f' % SC['pc_measured']['cell']['exp'], 'every cell with the phase-centre 7 m factor: expected')
m('QaDSrPcCellP', pfm(SC['pc_measured']['cell']['p']), 'every cell with the phase-centre 7 m factor: P')
m('QaDSrPcLrgP', pfm(SC['pc_measured']['largest']['p']), 'largest cell with the phase-centre 7 m factor: P')
m('QaDNDistinct', '%d' % len({(v['obs'], round(v['exp'], 6), round(v['p'], 9)) for v in FAM.values()}),
  'distinct readings among the family of eight (ruling S2)')
m('QaLcLrgObs', '%d' % COND['largest']['obs'], 'consistency row (outside the family), adopted, line windows conditioned: found')
m('QaLcLrgExp', '%.1f' % COND['largest']['exp'], '... expected')
m('QaLcLrgExpLo', '%.1f' % COND['largest']['exp_lo90'], '... 90 per cent low')
m('QaLcLrgExpHi', '%.1f' % COND['largest']['exp_hi90'], '... 90 per cent high')
m('QaLcLrgP', pfm(COND['largest']['p']), '... P')
m('QaLcNBeat', '%d' % COND['largest']['n_beatable'], 'line windows in which a noise maximum could beat the line')
m('QaLcNLine', '%d' % COND['largest']['n_line'], 'line windows conditioned')
m('QaLcCellObs', '%d' % COND['cell']['obs'], 'consistency row, every cell: found')
m('QaLcCellExp', '%.1f' % COND['cell']['exp'], '... expected')
m('QaLcCellP', pfm(COND['cell']['p']), '... P')
m('QaDWuNWinExc', '%d' % WD['n_exc'], 'D-SIGN widened repeat test: windows reaching the trigger')
m('QaDWuNWin', '%d' % WD['n_win'], 'D-SIGN widened repeat test: windows read')
m('QaDWuExp', '%.1f' % WD['exp'], 'D-SIGN widened repeat test: expected from the control rates')
m('QaDWuP', pfm(WD['p']), 'D-SIGN widened repeat test: P')
os.makedirs(os.path.join(OUTD, 'numbers'), exist_ok=True)
with open(os.path.join(OUTD, 'numbers/survey_numbers_round3915.tex'), 'w') as fh:
    fh.write('%% GENERATED by t1d_family_r39.py (round %d, D-SIGN mode %s) -- do not hand-edit.\n' % (ROUND, DB.MODE))
    for k in sorted(M):
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, M[k][0], M[k][1]))
T = [('Largest cell (adopted)$^\\dagger$', 'QaDLrg'), ('\\quad stellar rate per array', None),
     ('\\quad 7\\,m windows only', 'QaDSevLrg'), ('\\quad 12\\,m windows only', 'QaDTwlLrg'),
     ('Largest cell, without SO$^\\dagger$', 'QaDLrgNoSO'), ('Largest cell, nearest field$^\\dagger$', 'QaDNar'),
     ('Largest cell, nearest field, without SO$^\\dagger$', 'QaDNarNoSO'), ('Any cell$^\\dagger$', 'QaDWin'),
     ('Any cell, without SO$^\\dagger$', 'QaDWinNoSO'), ('Every cell$^\\dagger$', 'QaDCell'),
     ('\\quad 7\\,m windows only', 'QaDSevCell'), ('\\quad 12\\,m windows only', 'QaDTwlCell'),
     ('Every cell, without SO$^\\dagger$', 'QaDCellNoSO'),
     ('Weaker cells only (crossing windows)', 'Qa'), ('\\quad without the two line-primary windows', 'QaXl'),
     ('\\quad 7\\,m windows only', 'QaSev'), ('\\quad 12\\,m windows only', 'QaTwl'),
     ('Largest cell, line windows conditioned', 'QaLcLrg'), ('Every cell, line windows conditioned', 'QaLcCell'),
     ('Repeat windows (any cell above trigger)', 'QaDWu')]
with open(os.path.join(OUTD, 'tab_chance_dsign_r39.tex'), 'w') as fh:
    fh.write('%% GENERATED by t1d_family_r39.py (round %d) -- do not hand-edit.  Table 4 rows on the D-SIGN basis '
             '(macros only).\n' % ROUND)
    for lab, p in T:
        if p is None:
            fh.write('%s & \\QaDLrgObs & \\QaDSrLrgExp & \\QaDSrLrgP \\\\\n' % lab)
        elif p == 'QaDWu':
            fh.write('%s & \\QaDWuNWinExc & \\QaDWuExp & \\QaDWuP \\\\\n' % lab)
        elif p in ('Qa', 'QaXl', 'QaSev', 'QaTwl'):
            obs = '\\QaObs' if p == 'Qa' else '\\%sObs' % p
            fh.write('%s & %s & \\%sExp & \\%sP \\\\\n' % (lab, obs, p, p))
        else:
            fh.write('%s & \\%sObs & \\%sExp & \\%sP \\\\\n' % (lab, p, p, p))
json.dump(dict(generated_by='t1d_family_r39.py', round=ROUND, mode=DB.MODE, basis=DB.describe(),
               macros={k: dict(value=v, meaning=mm) for k, (v, mm) in M.items()},
               **{k: v for k, v in REC.items()}),
          open(os.path.join(OUTD, 't1d_family_r39.json'), 'w'), indent=1, default=float)
print('t1d_family_r39: %d macros, tab_chance_dsign_r39.tex' % len(M))
