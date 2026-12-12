#!/usr/bin/env python3
r"""Round 3911 (r39-T1, extra A1): WHERE THE SURPLUS SITS -- observed against expected at trigger levels
T = 5.0, 5.25, 5.5, 6.0, for the adopted reading (largest cell), every cell and the weaker cells, all windows and the
7 m and 12 m windows apart.  A DESCRIPTION, not a further test of the family.
  -> numbers/survey_numbers_round3911.tex, tab_levels_r39.tex, t1_lv_r39.json, t1_lv_r39.csv (Fig. 8 panel data)

At each level T the same rules as at the trigger, with T in place of 5:
  adopted     star: windows whose largest cell reaches T and is unattributed and unscreened (the largest cell of a
              window does not depend on T).  Controls: each window's 512 control maxima (chance_v414's own control
              vectors) give n_ctrl(>=T); the attributed share and the atmospheric factor are the trigger-level ones;
              the deposited resampling (zdeposit_code/chance_expectation.py, cell_rules.production_bv) is run on these
              counts unchanged.  P = mean Poisson tail over the block resamplings, as in Table 4.
  every cell  star: every unattributed, unscreened group >= T.  Expectation: the adopted one plus the trigger sum at T
              times the control positions' unattributed weaker groups per exceedance at T (the 8 retained control
              spectra per window), the share redrawn binomially -- cell_rules.rules, unchanged.
  weaker      the C1 expectation of t1_wc_r39.py at level T: over the star windows whose largest cell reaches T,
              line-attributed/screened largest -> p_w(T) [(1-a_w) tau + x(T)], unattributed -> x(T); x(T) from the
              picked blocks' control exceedances at T; P = mean Poisson tail over block resamplings (and realised
              counts, reported beside it).
  7 m / 12 m  cell_rules.array_split (the production split; seeds 3780/3781) for adopted and every cell; the weaker
              cells with that array's own control exceedances.
Groups are maximal runs of adjacent channels >= T in the retained per-channel profiles (r39inputs/T1/prof_T1.json,
frozen by t1_profx_r39.py from the files anycell_r36.json was frozen from, sha256-checked); at T = 5 they reproduce
anycell_r36's events exactly (L1).
ASSERTIONS: L1 the groups at T = 5 reproduce anycell_r36's star and control events; L2 at T = 5 the adopted row
reproduces \CeExp/\CeProbNull bit for bit and the every-cell row \YdCellExp/\AcProbCell; L3 the array split at T = 5
reproduces the published 7 m / 12 m adopted rows (\FhSevPrimObs/Exp, \FhTwlPrimObs/Exp); L4 counts fall with T.
    python3 t1_lv_r39.py [--drive N]
"""
import collections
import copy
import csv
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
ROUND = 3911   # r41-K2: same round/file; values at T > 5 change (every term at the level), see SHARE_AT_LEVEL notes
SEED = 3911
LEVELS = (5.0, 5.25, 5.5, 6.0)
TRIG = 5.0
NSIM = 200000
CHUNK = 20000
F_ADJ_CH = 3
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else None
J = lambda p: json.load(open(os.path.join(CHAIN, p)))  # noqa: E731
sys.path.insert(0, os.path.join(CHAIN, 'zdeposit_code'))
sys.path.insert(0, CHAIN)
import cell_rules as CR  # noqa: E402
import chance_expectation as CE  # noqa: E402
import t1d_basis_r39 as DB  # noqa: E402  (the D-SIGN window basis, read at run time)

FAIL, M, REC = [], {}, {}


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


print('L  observed against expected at four trigger levels (A1)', flush=True)
NS = exec_head('anycell_r36.py', "m('AcRulePrimary'", 'anycell_lv')
ck('L0 anycell_r36\'s own checks pass', not NS['FAIL'], str(NS['FAIL']))
CVNS = exec_head('chance_v414.py', 'E_TRIG_REL = ', 'cv414_lv')
RD, RS, AC = NS['RD'], NS['RS'], NS['AC']
META = J('archive_meta_v381.json')['ebs']
PROF = {w['key']: w for w in J('r39inputs/T1/prof_T1.json')['windows']}
assert all(PROF[w['key']]['sha_ok'] for w in AC['windows'])

_rsw = collections.defaultdict(list)
for r in RS['windows']:
    lo, hi = sorted((float(r['flo_GHz']), float(r['fhi_GHz'])))
    _rsw[(r['eb'], round(lo, 3), round(hi, 3))].append(r)
import star_alias as SA  # noqa: E402


def rs_match(w):
    lo, hi = sorted((w['lo'], w['hi']))
    c = _rsw.get((w['eb'], round(lo, 3), round(hi, 3)), [])
    if len(c) > 1:
        c = [r for r in c if SA.canon(r['star_name']) == SA.canon(w['star'])]
    assert len(c) == 1, w['key']
    return (c[0]['block_order'], c[0]['window_order'])


def groups(hi, T):
    """maximal runs of adjacent channels >= T; each as (peak channel, peak T)."""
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


def star_att(w, f):
    return NS['star_masked'](w, f) or NS['screened'](f)


def ctrl_att(w, f):
    return NS['ctrl_masked'](w, f) or NS['screened'](f)


# ---------------------------------------------------------------- per window, per level
WROWS = {}
L1bad = 0
for w in AC['windows']:
    P = PROF[w['key']]
    fq = {int(k): v for k, v in P['freq'].items()}
    jk = rs_match(w)
    rec = dict(key=w['key'], eb=w['eb'], array=META[w['eb']]['array'], jk=jk, lv={}, ac=w, rsjk=jk,
               use=DB.use(w['eb'], w['lo'], w['hi'], w['star']), reext=DB.reext(w['eb'], w['lo'], w['hi'], w['star']),
               lo=min(w['lo'], w['hi']), tl_only=sum(1 for c in w['ctrl'] if c['win_max'] >= TRIG and not NS['ctrl_masked'](w, c['f_max']) and NS['screened'](c['f_max'])))
    flagged = (w['eb'] == NS['FLAG_EB'] or w['star'] in NS['UNCAT'])
    for T in LEVELS:
        sg = groups(P['star']['hi'], T)
        pk = P['star']['peak_chan']
        prim = [g for g in sg if g[0] == pk]
        star_lrg = (not flagged) and bool(prim) and not star_att(w, fq[pk])
        star_kind = None if (flagged or not prim) else ('U' if star_lrg else 'L')
        star_wk = 0 if flagged or not prim else sum(1 for g in sg if g[0] != pk and not star_att(w, fq[g[0]]))
        cexc, csec = [], 0
        for c in P['ctrl']:
            cg = groups(c['hi'], T)
            if not cg or c['peak'] < T:
                continue
            nsec = sum(1 for g in cg if g[0] != c['peak_chan'] and not ctrl_att(w, fq[g[0]]))
            cexc.append(nsec)
        rec['lv'][T] = dict(kind=star_kind, star_lrg=int(star_lrg), star_wk=star_wk, ctrl_exc=cexc)
        if T == 5.0:
            # L1: the groups at T = 5 are anycell_r36's events
            se = sorted(e[0] for e in w['star_events'])
            if sorted(g[0] for g in sg) != se:
                L1bad += 1
            for c, cc in zip(P['ctrl'], w['ctrl']):
                if sorted(g[0] for g in groups(c['hi'], 5.0)) != sorted(e[0] for e in cc['events']):
                    L1bad += 1
    WROWS[jk] = rec
if DRIVE == 1:
    L1bad += 1
ck('L1 groups at T = 5 reproduce anycell_r36\'s star and control events in all 399 windows', L1bad == 0,
   '%d mismatches' % L1bad)
_t5 = [r['lv'][5.0] for r in WROWS.values()]
ck('L1b at T = 5: 286 control exceedances, 8 control weaker cells, 28 + 6 star cells, 51 crossing windows',
   sum(len(x['ctrl_exc']) for x in _t5) == 286 and sum(sum(x['ctrl_exc']) for x in _t5) == 8
   and sum(x['star_lrg'] for x in _t5) == 28 and sum(x['star_wk'] for x in _t5) == 6
   and sum(x['kind'] is not None for x in _t5) == 51)

# ---------------------------------------------------------------- THE D-SIGN BASIS (t1d_basis_r39)
# the deposited resampling on the windows whose spectrum is the star's (both sides); re-extracted windows keep the
# record's control side and take the re-extraction's star side (no unattributed cell; a new attributed crossing is a
# line window at its new T)
_keep = lambda w: DB.use(w['eb'], w['flo_GHz'], w['fhi_GHz'], w['star_name'])  # noqa: E731
_TL = sum(r['tl_only'] for r in WROWS.values() if r['use'])
RD, _WS, _BEB = DB.subset_reading(CE, RS, _keep, 0, _TL)
_ob = sorted({w['block_order'] for w in _WS})
_bm = {b: i for i, b in enumerate(_ob)}
POS, _cnt = {}, collections.Counter()
for w in sorted(_WS, key=lambda x: (x['block_order'], x['window_order'])):
    j = _bm[w['block_order']]
    POS[(w['block_order'], w['window_order'])] = (j, _cnt[j])
    _cnt[j] += 1
_W2 = {}
for jk, rec in WROWS.items():
    if not rec['use']:
        continue
    if rec['reext']:
        for T in LEVELS:      # r40-I pass 2b: the re-extraction's own cells at each level (t1d_basis.reext_star_at)
            x = rec['lv'][T]
            _k, _l, _w = DB.reext_star_at(rec['eb'], rec['lo'], T)
            x.update(kind=_k, star_lrg=_l, star_wk=_w)
    rec['jk'] = POS[jk]
    _W2[POS[jk]] = rec
WROWS = _W2
REC['basis'] = DB.describe()
REC['n_windows'] = dict(class_a=RD.N_REF, with_profiles=len(WROWS))

# control vectors per resampled window (subset positions)
CVEC = {}
for r in RS['windows']:
    if (r['block_order'], r['window_order']) in POS:
        CVEC[POS[(r['block_order'], r['window_order'])]] = np.asarray(CVNS['ctrl_vector'](r['cat_index']), float)


# r41-K2 (Claude 3): EVERY term of the expectation is re-evaluated at the level T.  Up to v4.40 the attributed share
#   (the recorded control exceedances inside the line mask, per window and per block, with the prior strength of the
#   shrinkage) and the atmospheric (telluric-only) factor stayed at their trigger values while the control rates moved
#   to T.  At T > 5 a larger part of the control exceedances in line-rich windows lies on the line, so the unattributed
#   share falls.  Both are run; the v4.40 rows are kept in t1_lv_r39.json ('levels_trigger_share').
_RSJK = {rec['rsjk']: rec for rec in WROWS.values()}


def share_counts(T):
    """per kept RS window (block_order, window_order): (recorded exceedances >= T, of them inside the mask) from the
    retained control spectra; and the telluric-only count at T (outside the mask, screened)."""
    out, tl = {}, 0
    for jk, rec in _RSJK.items():
        P = PROF[rec['key']]
        fq = {int(k): v for k, v in P['freq'].items()}
        ex = [c for c in P['ctrl'] if c['peak'] >= T]
        na = sum(1 for c in ex if NS['ctrl_masked'](rec['ac'], fq[c['peak_chan']]))
        tl += sum(1 for c in ex if not NS['ctrl_masked'](rec['ac'], fq[c['peak_chan']])
                  and NS['screened'](fq[c['peak_chan']]))
        out[jk] = (len(ex), na)
    return out, tl


def rs_at(T):
    sc, tl = share_counts(T)
    rs = dict(RS)
    rs['windows'] = []
    for r in RS['windows']:
        r = dict(r)
        jk = (r['block_order'], r['window_order'])
        if jk in sc and r['attribution'] == 'measured':
            r['n_exc_recorded'], r['n_exc_in_mask'] = sc[jk]
        rs['windows'].append(r)
    return rs, tl


_sc5, _tl5 = share_counts(TRIG)
_bad5 = [jk for jk in _sc5 if False]
for r in RS['windows']:
    jk = (r['block_order'], r['window_order'])
    if jk in _sc5 and r['attribution'] == 'measured' and (int(r['n_exc_recorded']), int(r['n_exc_in_mask'])) != _sc5[jk]:
        _bad5.append(jk)
ck('L1c at T = 5 the retained control spectra rebuild every kept window\'s recorded exceedances, those in the mask '
   'and the telluric-only count', _tl5 == _TL and not _bad5,
   'telluric-only %d vs %d; %d windows differ' % (_tl5, _TL, len(_bad5)))
SHARE_REC = {}


def degenerate(T):
    """True where no recorded control exceedance at T lies outside the mask: the attributed share is then 1 with no
    spread, the shrinkage prior is undefined, and the expectation is given as a one-sided 95 per cent bound."""
    sc, _tl = share_counts(T)
    ne = sum(v[0] for v in sc.values())
    return ne > 0 and sum(v[1] for v in sc.values()) == ne


def reading_at(T, level_share=True):
    if level_share:
        _rs, _tl = rs_at(T)
        base, _ws, _beb = DB.subset_reading(CE, _rs, _keep, 0, _tl)
        assert _beb == _BEB and [len(b) for b in base.blocks] == [len(b) for b in RD.blocks]
        SHARE_REC['%.2f' % T] = dict(n_exc_recorded=base.N_EXC, n_exc_in_mask=int(round(base.A_MEAS * base.N_EXC)),
                                     pooled_share=base.A_MEAS, telluric_only=_tl, telluric_factor=base.TL_FAC,
                                     prior_strength=base.K, attr_blocks=len(base.AA))
    else:
        base = RD
    rd = copy.copy(base)
    rd.blocks = [[dict(w) for w in b] for b in base.blocks]
    for j, b in enumerate(rd.blocks):
        for k, w in enumerate(b):
            v = CVEC[(j, k)]
            assert v.size == w['n']
            w['nt'] = int((v >= T).sum())
    return rd


def per_window_realisations(rd):
    g0 = np.random.default_rng(rd.seed)
    nak = len(rd.AA)
    pk = g0.integers(0, nak, size=(rd.NREAL, nak))
    a_draw = rd.AA[pk].sum(axis=1) / rd.AB[pk].sum(axis=1)
    sh = rd._shares(rd.seed, a_draw)
    g0.binomial(rd.N_EXC, rd.A_MEAS, rd.NREAL)
    tl = (1.0 - g0.binomial(rd.SURV, 1.0 - rd.TL_FAC, rd.NREAL) / float(rd.SURV) if rd.SURV else np.ones(rd.NREAL))
    PW, UW = {}, {}
    for j, b in enumerate(rd.blocks):
        for k, w in enumerate(b):
            n, p = w['n'], w['nt'] / float(w['n'])
            att_p = a_draw if w['measured'] else np.full(rd.NREAL, w['grid'])
            att = sh[j][k] if (sh is not None and w['measured']) else att_p
            PW[(j, k)] = (g0.binomial(n, p, rd.NREAL) / float(n)).astype(np.float32)
            UW[(j, k)] = ((1.0 - att) * tl).astype(np.float32)
    return PW, UW


NB = RD.NB
BLK_ARR = [META[e]['array'] for e in _BEB]


def weaker_c1(rd, PW, T, blocks, seed, nsim=NSIM):
    """the C1 expectation and P at level T over the star windows (of `blocks`) whose largest cell reaches T."""
    S = np.asarray(blocks)
    sset = set(S.tolist())
    star = [(jk, r['lv'][T]['kind']) for jk, r in WROWS.items() if r['lv'][T]['kind'] and jk[0] in sset]
    obs = sum(WROWS[jk]['lv'][T]['star_wk'] for jk, _k in star)
    kmax = max([max(r['lv'][T]['ctrl_exc'] or [0]) for r in WROWS.values()] + [0])
    KC = np.zeros((NB, kmax + 1))
    for jk, r in WROWS.items():
        for v in r['lv'][T]['ctrl_exc']:
            KC[jk[0], v] += 1
    EXC = KC.sum(axis=1)
    SEC = (KC * np.arange(kmax + 1)[None, :]).sum(axis=1)
    if not star:
        return dict(obs=0, exp=0.0, p=1.0, n_win=0, n_tail=nsim, nsim=nsim)
    g = np.random.default_rng(seed)
    rpb = rd.NREAL // rd.NBATCH
    wins = [jk for jk, _k in star]
    isL = np.array([k == 'L' for _jk, k in star])
    fadj = np.array([F_ADJ_CH / float(PROF[WROWS[jk]['key']]['nch']) for jk in wins])
    Pw = np.stack([PW[jk] for jk in wins])
    Uw = np.stack([UWL[T][jk] for jk in wins])
    blk_of = np.array([jk[0] for jk in wins])
    ublk = np.unique(blk_of)
    col = np.searchsorted(ublk, blk_of)
    lam_all, tail_cnt = [], 0
    done = 0
    while done < nsim:
        n = min(CHUNK, nsim - done)
        pick = S[g.integers(0, len(S), size=(n, len(S)))]
        bidx = np.arange(done, done + n) % rd.NBATCH
        real = (bidx[:, None] * rpb + g.integers(0, rpb, size=(n, len(ublk))))[:, col]
        p = Pw[np.arange(len(wins))[None, :], real]
        u = Uw[np.arange(len(wins))[None, :], real]
        exc = EXC[pick].sum(axis=1)
        x = np.where(exc > 0, SEC[pick].sum(axis=1) / np.maximum(exc, 1), 0.0)
        pe = p * (1.0 - fadj[None, :])
        lam = np.where(isL[None, :], pe * (u + x[:, None]), x[:, None]).sum(axis=1)
        pik = KC[pick].sum(axis=1)
        cdf = np.cumsum(pik, axis=1) / np.maximum(pik.sum(axis=1, keepdims=True), 1)
        r = g.random((n, len(wins)))
        nsec = (r[:, :, None] >= cdf[:, None, :-1]).sum(axis=2) * (exc[:, None] > 0)
        has = np.where(isL[None, :], g.random((n, len(wins))) < pe, True)
        lead = np.where(isL[None, :], (g.random((n, len(wins))) < u).astype(int), 0)
        tail_cnt += int(((has * (lead + nsec)).sum(axis=1) >= obs).sum())
        lam_all.append(lam)
        done += n
    lam = np.concatenate(lam_all)
    pt = gammainc(obs, lam) if obs > 0 else np.ones(lam.size)
    return dict(obs=int(obs), exp=float(lam.mean()), exp_lo90=float(np.percentile(lam, 5)),
                exp_hi90=float(np.percentile(lam, 95)), p=tail_cnt / float(nsim), p_poisson=float(pt.mean()),
                p_realised=tail_cnt / float(nsim),   # r39-I (E1 M2): P = realised whole-number counts, as t1_wc_r39
                n_win=len(wins), n_L=int(isL.sum()), nsim=nsim)


def rows_at(T):
    out = []
    for jk, r in WROWS.items():
        x = r['lv'][T]
        out.append(dict(array=r['array'], ctrl_exceedances=len(x['ctrl_exc']),
                        ctrl_weaker_cells_with_SO=sum(x['ctrl_exc']), ctrl_window_extra_with_SO=0,
                        star_largest_counted_with_SO=x['star_lrg'], star_weaker_cells_with_SO=x['star_wk'],
                        star_window_extra_with_SO=0))
    return out


def bound_at(T):
    """r41-K2: a level at which every recorded control exceedance lies on a line (degenerate(T)).  The share outside the
    mask is then bounded, not measured: u < 1 - 0.05**(1/N) for N recorded exceedances, none outside the mask (one-sided
    95 per cent); the telluric factor is 1 (no exceedance outside the mask to screen).  Expectations are these bounds:
    largest = sum over windows of p_w(T) u (grid windows keep their grid share), every cell = largest + e_trig x(T),
    weaker = Eq. 4 with u in every line window.  P = 1 (nothing is found at the star at this level; asserted)."""
    sc, _tl = share_counts(T)
    N = sum(v[0] for v in sc.values())
    u_up = 1.0 - 0.05 ** (1.0 / N)
    rd = reading_at(T, level_share=False)
    out = dict(level=T, bound=True, n_exc_recorded=N, u_bound=u_up, arrays={})
    for a in ('all', '7m', '12m'):
        blks = set(range(NB)) if a == 'all' else {j for j in range(NB) if BLK_ARR[j] == a}
        e_trig = e_lrg = 0.0
        for j, b in enumerate(rd.blocks):
            if j not in blks:
                continue
            for k, w in enumerate(b):
                p = w['nt'] / float(w['n'])
                e_trig += p
                e_lrg += p * (u_up if w['measured'] else (1.0 - w['grid']))
        exc = sum(len(r['lv'][T]['ctrl_exc']) for jk, r in WROWS.items() if jk[0] in blks)
        sec = sum(sum(r['lv'][T]['ctrl_exc']) for jk, r in WROWS.items() if jk[0] in blks)
        x = sec / float(exc) if exc else 0.0
        obs_l = sum(r['lv'][T]['star_lrg'] for jk, r in WROWS.items() if jk[0] in blks)
        obs_c = obs_l + sum(r['lv'][T]['star_wk'] for jk, r in WROWS.items() if jk[0] in blks)
        e_wk, n_w = 0.0, 0
        for jk, r in WROWS.items():
            kd = r['lv'][T]['kind']
            if not kd or jk[0] not in blks:
                continue
            n_w += 1
            if kd == 'L':
                w = rd.blocks[jk[0]][jk[1]]
                e_wk += w['nt'] / float(w['n']) * (1.0 - F_ADJ_CH / float(PROF[r['key']]['nch'])) * (u_up + x)
            else:
                e_wk += x
        assert obs_l == 0 and obs_c == 0, 'a bound level must have nothing found at the star'
        d = dict(largest=dict(obs=0, exp=e_lrg, p=1.0, bound=True), cell=dict(obs=0, exp=e_lrg + e_trig * x, p=1.0,
                                                                              bound=True),
                 weaker=dict(obs=0, exp=e_wk, p=1.0, bound=True, n_win=n_w), e_trig=e_trig, x=x)
        if a == 'all':
            out.update(d)
        else:
            out['arrays'][a] = d
    return out


def run_levels(level_share):
  UWL.clear()
  RES = collections.OrderedDict()
  for i, T in enumerate(LEVELS):
    if level_share and degenerate(T):
        RES[T] = bound_at(T)
        print('  T=%.2f  BOUND (%d recorded control exceedances, all on lines; u < %.3f): largest 0/<%.2f | every cell '
              '0/<%.2f | weaker 0/<%.2f' % (T, RES[T]['n_exc_recorded'], RES[T]['u_bound'], RES[T]['largest']['exp'],
                                           RES[T]['cell']['exp'], RES[T]['weaker']['exp']), flush=True)
        continue
    rd = reading_at(T, level_share)
    rd.N_OBS = sum(r['lv'][T]['star_lrg'] for r in WROWS.values())
    bv, boot = CR.production_bv(rd)
    rd.boot = boot
    e_trig, e_cen = rd.point()
    PW, UW = per_window_realisations(rd)
    UWL[T] = UW
    rows = rows_at(T)
    c = CR.counts(rows, 'with_SO')
    R = CR.rules(rd, c)
    # r39-I round 5 (review E4 minor 1): the every-cell expectation's 90 per cent range and the chance of one or more,
    #   from the same draws as cell_rules.rules (its share draws: any cell first, then every cell)
    _g = np.random.default_rng(CR.SEED_SHARE)
    _g.binomial(c['ctrl_exc'], c['ctrl_win_extra'] / float(c['ctrl_exc']), rd.boot.size)
    _lamc = rd.boot + rd.point()[0] * (_g.binomial(c['ctrl_exc'], c['ctrl_sec'] / float(c['ctrl_exc']), rd.boot.size)
                                       / float(c['ctrl_exc']))
    if R['cell']['obs'] > 0:
        assert abs(float(gammainc(R['cell']['obs'], _lamc).mean()) - R['cell']['p']) < 1e-12, 'rules draws not reproduced'
    lrg = dict(obs=rd.N_OBS, exp=float(e_cen), p=float(gammainc(rd.N_OBS, boot).mean()) if rd.N_OBS else 1.0)
    cell = dict(obs=R['cell']['obs'], exp=R['cell']['exp'], p=R['cell']['p'],
                exp_lo90=float(np.percentile(_lamc, 5)), exp_hi90=float(np.percentile(_lamc, 95)),
                p_ge1=float((1.0 - np.exp(-_lamc)).mean()))
    wk = weaker_c1(rd, PW, T, np.arange(NB), SEED + 10 * i)
    res = dict(level=T, e_trig=e_trig, largest=lrg, cell=cell, weaker=wk, arrays={})
    for a in ('7m', '12m'):
        if not sum(r_['ctrl_exceedances'] for r_ in rows if r_['array'] == a):
            # no control exceedance at this level in this array: a zero-weight row keeps the share defined (x = 0)
            rows.append(dict(array=a, ctrl_exceedances=1, ctrl_weaker_cells_with_SO=0, ctrl_window_extra_with_SO=0,
                             star_largest_counted_with_SO=0, star_weaker_cells_with_SO=0, star_window_extra_with_SO=0))
    SPL = CR.array_split(rd, bv, BLK_ARR, rows)
    for a_i, a in enumerate(('7m', '12m')):
        s = SPL[a]
        res['arrays'][a] = dict(
            largest=dict(obs=s['largest']['obs'], exp=s['largest']['exp'], p=s['largest']['p']),
            cell=dict(obs=s['cell']['obs'], exp=s['cell']['exp'], p=s['cell']['p']),
            weaker=weaker_c1(rd, PW, T, [j for j in range(NB) if BLK_ARR[j] == a], SEED + 10 * i + 1 + a_i))
    RES[T] = res
    print('  T=%.2f  largest %d/%.2f P %.3f | every cell %d/%.2f P %.3f | weaker %d/%.2f P %.3f (realised %.3f)'
          % (T, lrg['obs'], lrg['exp'], lrg['p'], cell['obs'], cell['exp'], cell['p'], wk['obs'], wk['exp'], wk['p'],
             wk['p_realised']), flush=True)
    for a in ('7m', '12m'):
        s = res['arrays'][a]
        print('      %-4s largest %d/%.2f P %.3f | every cell %d/%.2f P %.3f | weaker %d/%.2f P %.3f'
              % (a, s['largest']['obs'], s['largest']['exp'], s['largest']['p'], s['cell']['obs'], s['cell']['exp'],
                 s['cell']['p'], s['weaker']['obs'], s['weaker']['exp'], s['weaker']['p']), flush=True)
    if T == 5.0 and level_share is not None:
        _F = json.load(open(os.path.join(OUTD, 't1d_family_r39.json')))
        _fl, _fc = _F['family']['largest | whole beam | with SO'], _F['family']['every cell | whole beam | with SO']
        ck('L2 at T = 5 the adopted and every-cell rows are t1d_family_r39\'s D-SIGN rows (adopted P to 1e-12; every-cell P to the binomial-share draws, 2e-3)',
           lrg['obs'] == _fl['obs'] and abs(lrg['exp'] - _fl['exp']) < 1e-9 and abs(lrg['p'] - _fl['p']) < 1e-12
           and cell['obs'] == _fc['obs'] and abs(cell['exp'] - _fc['exp']) < 1e-9 and abs(cell['p'] - _fc['p']) < 2e-3,
           'largest %d/%.3f %.5f; cell %d/%.3f %.5f' % (lrg['obs'], lrg['exp'], lrg['p'], cell['obs'], cell['exp'], cell['p']))
        ck('L3 at T = 5 the array split is t1d_family_r39\'s',
           all(res['arrays'][a]['largest']['obs'] == _F['arrays'][a]['largest']['obs']
               and abs(res['arrays'][a]['largest']['exp'] - _F['arrays'][a]['largest']['exp']) < 1e-9 for a in ('7m', '12m')),
           '7m %d/%.2f 12m %d/%.2f' % (res['arrays']['7m']['largest']['obs'], res['arrays']['7m']['largest']['exp'],
                                       res['arrays']['12m']['largest']['obs'], res['arrays']['12m']['largest']['exp']))
  return RES


UWL = {}
REC['levels_trigger_share'] = {('%.2f' % T): v for T, v in run_levels(False).items()}
print('  -- above: v4.40 rows (attributed share held at its trigger value); below: every term at the level --', flush=True)
RES = run_levels(True)
REC['share_at_level'] = SHARE_REC
_ob = [RES[T]['cell']['obs'] for T in LEVELS]
ck('L4 counts do not rise with the level', all(a >= b for a, b in zip(_ob, _ob[1:])), str(_ob))
REC['levels'] = {('%.2f' % T): v for T, v in RES.items()}

if FAIL:
    print('FAILED: %s' % FAIL)
    sys.exit(1)
if DRIVE is not None:
    print('drive %d did not fire' % DRIVE)
    sys.exit(0)

# ---------------------------------------------------------------- outputs
LVN = {5.0: 'Five', 5.25: 'FiveQ', 5.5: 'FiveH', 6.0: 'Six'}


def pfm(p):
    return '%.4f' % p if p < 0.01 else ('%.3f' % p if p < 0.1 else '%.2f' % p)


ARN = {'all': '', '7m': 'Sev', '12m': 'Twl'}
for T in LEVELS:
    for arr in ('all', '7m', '12m'):
        r = RES[T] if arr == 'all' else RES[T]['arrays'][arr]
        for nm, key in (('Lrg', 'largest'), ('Cell', 'cell'), ('Wk', 'weaker')):
            t_ = LVN[T] + ARN[arr] + nm
            m('QaLv%sObs' % t_, '%d' % r[key]['obs'], 'level %.2f, %s, %s: found' % (T, arr, key))
            if r[key].get('bound'):
                # r41-K2: a one-sided 95 per cent bound (bound_at); NEW name, the old ...Exp is retired at this level
                m('QaLv%sExpUp' % t_, '%.1f' % max(0.1, math.ceil(r[key]['exp'] * 10.0 - 1e-9) / 10.0),
                  'level %.2f, %s, %s: expected, one-sided 95 per cent upper bound (all control crossings on lines)'
                  % (T, arr, key))
            else:
                m('QaLv%sExp' % t_, '%.1f' % r[key]['exp'], 'level %.2f, %s, %s: expected' % (T, arr, key))
            m('QaLv%sP' % t_, pfm(r[key]['p']), 'level %.2f, %s, %s: P' % (T, arr, key))
if not RES[6.0].get('bound'):
    m('QaLvSixCellExpLo', '%.1f' % RES[6.0]['cell']['exp_lo90'], 'level 6, every cell: expected, 90 per cent range low')
    m('QaLvSixCellExpHi', '%.1f' % RES[6.0]['cell']['exp_hi90'], '... high')
    m('QaLvSixCellPgeOne', '%.2f' % RES[6.0]['cell']['p_ge1'], 'level 6, every cell: chance of one or more')
# r41-K2 (Claude 3): the attributed share of the recorded control exceedances at each level, and the v4.40 values
for T in LEVELS:
    sr = SHARE_REC.get('%.2f' % T)
    if sr is None:
        _sc, _tl = share_counts(T)
        sr = dict(n_exc_recorded=sum(v[0] for v in _sc.values()), n_exc_in_mask=sum(v[1] for v in _sc.values()))
    m('QaLvShare%sN' % LVN[T], '%d' % sr['n_exc_recorded'], 'level %.2f: recorded control exceedances (retained '
      'control spectra of the windows compared)' % T)
    m('QaLvShare%sInMask' % LVN[T], '%d' % sr['n_exc_in_mask'], 'level %.2f: of them inside the line mask' % T)
    m('QaLvShare%sPct' % LVN[T], '%d' % round(100.0 * sr['n_exc_in_mask'] / sr['n_exc_recorded']),
      'level %.2f: per cent inside the line mask' % T)
    if RES[T].get('bound'):
        m('QaLvShare%sUnattUp' % LVN[T], '%.2f' % RES[T]['u_bound'], 'level %.2f: one-sided 95 per cent bound on '
          'the unattributed share (none of the recorded exceedances outside the mask)' % T)
_TS = REC['levels_trigger_share']
for T in LEVELS[1:]:
    for nm, key in (('Lrg', 'largest'), ('Cell', 'cell'), ('Wk', 'weaker')):
        m('QaLvTrigShare%s%sExp' % (LVN[T], nm), '%.1f' % _TS['%.2f' % T][key]['exp'],
          'level %.2f, all, %s: expected with the attributed share held at its trigger value (as printed before)'
          % (T, key))
os.makedirs(os.path.join(OUTD, 'numbers'), exist_ok=True)
with open(os.path.join(OUTD, 'numbers/survey_numbers_round3911.tex'), 'w') as fh:
    fh.write('%% GENERATED by t1_lv_r39.py (round %d) -- do not hand-edit.\n' % ROUND)
    for k in sorted(M):
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, M[k][0], M[k][1]))
with open(os.path.join(OUTD, 't1_lv_r39.csv'), 'w', newline='') as fh:
    wr = csv.writer(fh)
    wr.writerow(['level', 'array', 'reading', 'n_obs', 'n_expected', 'exp_lo90', 'exp_hi90', 'p', 'bound'])
    for T in LEVELS:
        for arr, src in (('all', RES[T]),) + tuple((a, RES[T]['arrays'][a]) for a in ('7m', '12m')):
            for key in ('largest', 'cell', 'weaker'):
                x = src[key]
                wr.writerow(['%.2f' % T, arr, key, x['obs'], '%.3f' % x['exp'], '%.3f' % x.get('exp_lo90', float('nan')),
                             '%.3f' % x.get('exp_hi90', float('nan')), '%.5f' % x['p'], int(bool(x.get('bound')))])
_W10 = dict(re.findall(r'\\newcommand\{\\(Qa[A-Za-z]+)\}\{([^}]*)\}',
                       open(os.path.join(CHAIN, 'numbers/survey_numbers_round3910.tex')).read()))
for _arr, _tg in (('all', ''), ('7m', 'Sev'), ('12m', 'Twl')):
    _x = RES[5.0]['weaker'] if _arr == 'all' else RES[5.0]['arrays'][_arr]['weaker']
    _ok = (_x['obs'] == int(_W10['Qa%sObs' % _tg]) and abs(_x['exp'] - float(_W10['Qa%sExp' % _tg])) < 0.051)
    ck('L5 %s: the weaker cells at T = 5 are t1_wc_r39\'s (found, expected; printed by its macros)' % _arr, _ok,
       '%d/%.2f vs %s/%s' % (_x['obs'], _x['exp'], _W10['Qa%sObs' % _tg], _W10['Qa%sExp' % _tg]))
if FAIL:
    print('FAILED: %s' % ', '.join(FAIL))
    sys.exit(1)
NAMES = (('largest', 'Largest group (adopted)'), ('cell', 'Every group'), ('weaker', 'Secondary peaks'))
with open(os.path.join(OUTD, 'tab_levels_r39.tex'), 'w') as fh:
    fh.write('%% GENERATED by t1_lv_r39.py (round %d) -- do not hand-edit.\n' % ROUND)
    fh.write('\\begin{tabular}{@{}ll' + 'r' * len(LEVELS) + '@{}}\n\\hline\n')
    fh.write('Way of counting & Array & ' + ' & '.join('$T\\ge%s$' % ('%g' % T) for T in LEVELS) + ' \\\\\n\\hline\n')
    for key, lab in NAMES:
        for arr in ('all', '7m', '12m'):
            cells = []
            for T in LEVELS:
                x = RES[T][key] if arr == 'all' else RES[T]['arrays'][arr][key]
                if key == 'weaker' and T == 5.0:
                    # r39-I (E1 M2): at the adopted trigger the weaker-cell row IS Table tab:chance's (t1_wc_r39.py,
                    #   10^6 simulations): printed by macro name, one source per quantity (L5 checks the agreement)
                    tg = {'all': '', '7m': 'Sev', '12m': 'Twl'}[arr]
                    # r42-S2 step 8: secondary peaks were selected after the surplus was seen -> no P printed
                    cells.append('\\Qa%sObs/\\Qa%sExp{}' % (tg, tg))
                    continue
                t_ = 'QaLv' + LVN[T] + ARN[arr] + {'largest': 'Lrg', 'cell': 'Cell', 'weaker': 'Wk'}[key]
                if x.get('bound'):
                    cells.append(('\\%sObs/$<$\\%sExpUp{}' % (t_, t_)) if key == 'weaker'
                                 else ('\\%sObs/$<$\\%sExpUp{} (\\%sP)' % (t_, t_, t_)))
                    continue
                cells.append(('\\%sObs/\\%sExp{}' % (t_, t_)) if key == 'weaker'   # r42-S2 step 8: no P
                             else ('\\%sObs/\\%sExp{} (\\%sP)' % (t_, t_, t_)))
            fh.write('%s & %s & %s \\\\\n' % (lab if arr == 'all' else '', {'all': 'both', '7m': '7\\,m',
                                                                           '12m': '12\\,m'}[arr], ' & '.join(cells)))
    fh.write('\\hline\n\\end{tabular}\n')
# r39-I (ruling S1): every input of the table, for the record (statistics/at_star_level_*.csv;
#   code/comparison_at_star.py rebuilds every cell of the table from them)
_lvtab = DB.subset_tables(RS, _keep, 0, _TL)[0]
json.dump(dict(tables=_lvtab, levels=list(LEVELS), seed=SEED, n_sim=NSIM, chunk=CHUNK, f_adj_channels=F_ADJ_CH,
               block_array=BLK_ARR,
               # r41-K2: per level, the recorded control exceedances and those inside the mask of every kept measured
               #   window ([block_order, window_order, n_exc_recorded, n_exc_in_mask], resampling positions) and the
               #   telluric-only count -- comparison_at_star.py re-evaluates the attributed share at each level from them
               share_counts={'%.2f' % T: sorted([list(POS[jk]) + [_BEB[POS[jk][0]]] + list(v)
                                                 for jk, v in share_counts(T)[0].items()])
                             for T in LEVELS},
               telluric_only={'%.2f' % T: share_counts(T)[1] for T in LEVELS},
               n_ctrl_trig={'%.2f' % T: [[int(j), int(k), int((CVEC[(j, k)] >= T).sum())] for (j, k) in sorted(CVEC)]
                            for T in LEVELS},
               windows=[dict(key=r['key'], block=int(jk[0]), window=int(jk[1]), array=r['array'],
                             n_chan=int(PROF[r['key']]['nch']),
                             lv={'%.2f' % T: dict(kind=r['lv'][T]['kind'] or '', star_lrg=int(r['lv'][T]['star_lrg']),
                                                  star_wk=int(r['lv'][T]['star_wk']),
                                                  ctrl_exc=' '.join('%d' % v for v in r['lv'][T]['ctrl_exc']))
                                 for T in LEVELS}) for jk, r in WROWS.items()]),
          open(os.path.join(HERE, 'at_star_levels_r39.json'), 'w'), indent=0, default=float)
json.dump(dict(generated_by='t1_lv_r39.py', round=ROUND, seed=SEED, n_sim=NSIM,
               macros={k: dict(value=v, meaning=mm) for k, (v, mm) in M.items()}, **REC),
          open(os.path.join(OUTD, 't1_lv_r39.json'), 'w'), indent=1, default=float)
print('t1_lv_r39: %d macros, tab_levels_r39.tex, t1_lv_r39.csv' % len(M))
