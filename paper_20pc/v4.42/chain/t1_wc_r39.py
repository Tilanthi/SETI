#!/usr/bin/env python3
r"""Round 3910 (r39-T1, G4 + C1): THE WEAKER-CELL COMPARISON REBUILT WITH REALISED NULL COUNTS, AND CONDITIONED ON
THE STAR WINDOWS THAT ACTUALLY HOLD A CROSSING.  -> numbers/survey_numbers_round3910.tex, t1_wc_r39.json

WHAT THE PRINTED VALUE (\ZaSecP = 0.0016, 1,598 of 10^6; za3_r38.py, seed 3810) DOES
  For each of 10^6 realisations: draw the resampled blocks with replacement; the expectation is
      lambda_b = E_trig,b * x_b,   E_trig,b = (sum over the picked blocks' windows of the control trigger rate p_w)
                                              rescaled to the 405 windows,
                                   x_b      = (control weaker cells) / (control exceedances) in the picked blocks;
  one Poisson integer is drawn from lambda_b and compared with 6; P is the mean Poisson tail of lambda_b (0.00161)
  and 1,598 draws reach 6.  So the integer is a Poisson draw on a resampled EXPECTATION: a simulated star never
  acquires a primary and weaker cells window by window, and E_trig = sum_w p_w = 36.3 counts exceedances that a
  star window would make (attributed or not) at the control rate, not the 51 windows that hold a crossing.

G4  (realised counts, the same unconditional expectation): in every realisation each of the 405 windows gets an
    integer: an exceedance with probability p_w (the window's own binomial redraw on its 512 positions, production
    realisation), and then a number of weaker cells drawn from the picked blocks' control exceedances (an empirical
    draw of a control exceedance's own count of unattributed weaker cells).  The sum is compared with 6.
C1  (conditioned on the 51 star windows holding a crossing; the counts are realised the same way):
      line-attributed (or screened) primary -> unattributed noise groups the window would hold anyway: an exceedance
          with probability p_w * (1 - f_adj) [f_adj = the 3 channels at and beside the primary, which would have
          merged with it], its largest group counting if unattributed (probability (1-a_w) tau, the production share
          realisation) plus its weaker cells drawn as above;
      unattributed primary -> weaker cells drawn as above (a control exceedance's count: P(>=2 | >=1) per window).
    E = sum_L p_w (1-f_adj) [(1-a_w) tau + x] + N_U x.   Rows: all 51; without the two line-primary windows that hold
    weaker cells (beta Pic X32f1, HD 161868 X10ca8); unattributed-primary windows only; 7 m and 12 m windows (each
    with its own array's control exceedances).  Variant (labelled): a per-window P(>=2 | >=1) from a Poisson model of
    the window's own group rate (mu_w = -ln(1-p_w)), normalised to the controls' weaker cells.
Blocks are resampled with replacement in every realisation: they supply the control exceedances from which weaker
cells are drawn (cells, exceedances and windows of one block together) and, for each block, the production
realisation of its windows' trigger rates and shares.  The star windows themselves are held fixed (they are
the condition).  Windows without kept control spectra (6, none holding a crossing) supply no control exceedances.

    python3 t1_wc_r39.py [--drive N] [--nsim N]
ASSERTIONS: W1 rebuild of the printed method reproduces 1,598 / 0.0016 with seed 3810 (only with --full);
W2 51 crossing windows = 28 counted + 23 attributed/screened, the six weaker cells sit in them (2 line-primary);
W3 per-window control tallies close on 286 exceedances / 8 cells; W4 expectations equal the closed-form sums.
"""
import collections
import json
import math
import os
import sys

import numpy as np
from scipy.special import gammainc

HERE = os.path.dirname(os.path.abspath(__file__))
CHAIN = os.environ.get('T1_CHAIN', HERE)
OUTD = os.environ.get('T1_OUT', CHAIN)
ROUND = 3910
SEED = 3910
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else None
NSIM = int(sys.argv[sys.argv.index('--nsim') + 1]) if '--nsim' in sys.argv else 1000000
CHUNK = 20000
TRIG = 5.0
F_ADJ_CH = 3
J = lambda p: json.load(open(os.path.join(CHAIN, p)))  # noqa: E731
sys.path.insert(0, os.path.join(CHAIN, 'zdeposit_code'))
sys.path.insert(0, CHAIN)
import chance_expectation as CE  # noqa: E402
import cell_rules as CR  # noqa: E402
import t1d_basis_r39 as DB  # noqa: E402  (the D-SIGN window basis, read at run time)
import copy  # noqa: E402

FAIL, M, REC = [], {}, {}


def ck(label, ok, detail=''):
    print('  %-78s %s  %s' % (label[:78], 'PASS' if ok else 'FAIL', detail), flush=True)
    if not ok:
        FAIL.append(label.split()[0])


def m(k, v, meaning=''):
    assert k.startswith('Qa') and k.isalpha() and k not in M, k
    M[k] = (v, meaning)


# ---------------------------------------------------------------- star-side classification (anycell_r36's own code)
def run_anycell():
    src0 = open(os.path.join(CHAIN, 'anycell_r36.py')).read()
    src = src0[:src0.index("m('AcRulePrimary'")]
    ns = {'__file__': os.path.join(CHAIN, 'anycell_r36.py'), '__name__': 'anycell_t1'}
    cwd, argv, so = os.getcwd(), sys.argv, sys.stdout
    os.chdir(CHAIN)
    sys.argv = ['anycell_r36.py']
    sys.stdout = open(os.devnull, 'w')
    try:
        exec(compile(src, 'anycell_t1', 'exec'), ns)
    finally:
        sys.argv, sys.stdout = argv, so
        os.chdir(cwd)
    return ns


print('T1  weaker cells: realised null counts (G4) and the 51 crossing windows (C1)', flush=True)
NS = run_anycell()
ck('W0 anycell_r36\'s own checks pass', not NS['FAIL'], str(NS['FAIL']))
RD = NS['RD']
RS = NS['RS']
AC = NS['AC']
META = J('archive_meta_v381.json')['ebs']

# per AC window -> resampling (block, window)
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


# control exceedances per window: list of counted (unattributed, unscreened) weaker cells per exceedance
CTL = {}
for w in AC['windows']:
    jk = rs_match(w)
    lst = []
    for c in w['ctrl']:
        if c['win_max'] < TRIG:
            continue
        ev = {e[0]: e for e in c['events']}
        lst.append(sum(1 for k_, e in ev.items() if k_ != c['max_chan']
                       and not NS['ctrl_masked'](w, e[2]) and not NS['screened'](e[2])))
    CTL[jk] = dict(key=w['key'], eb=w['eb'], star=w['star'], array=META[w['eb']]['array'], exc=lst, nch=w['nch'],
                   use=DB.use(w['eb'], w['lo'], w['hi'], w['star']))
if DRIVE == 3:
    _k = next(k for k, v in CTL.items() if sum(v['exc']))
    CTL[_k]['exc'] = [0] * len(CTL[_k]['exc'])
_nexc = sum(len(v['exc']) for v in CTL.values())
_nsec = sum(sum(v['exc']) for v in CTL.values())
ck('W3 per-window control tallies close on the census (286 exceedances, 8 weaker cells)',
   _nexc == NS['C_EXC'] == 286 and _nsec == NS['C_SECN'] == 8, '%d exc, %d cells' % (_nexc, _nsec))

# the 51 star windows with a crossing
PRIM = {id(w) for w, e in NS['S_PRIM']}
SECW = collections.Counter(id(w) for w, e in NS['S_SECN'])
STAR = []
for w in AC['windows']:
    if w['star_peak'] < TRIG or w['eb'] == NS['FLAG_EB'] or w['star'] in NS['UNCAT']:
        continue
    STAR.append(dict(w=w, jk=rs_match(w), kind='U' if id(w) in PRIM else 'L', nsec=SECW.get(id(w), 0),
                     array=META[w['eb']]['array']))
if DRIVE == 2:
    STAR = STAR[1:]
_nl = sum(s['kind'] == 'L' for s in STAR)
_nu = sum(s['kind'] == 'U' for s in STAR)
_lp = sorted(s['w']['eb'][-5:] for s in STAR if s['kind'] == 'L' and s['nsec'])
ck('W2 51 crossing windows = 28 counted + 23 attributed/screened; the six weaker cells lie in them, two in '
   'line-primary windows (X32f1, 10ca8)',
   len(STAR) == 51 and _nu == 28 and _nl == 23 and sum(s['nsec'] for s in STAR) == 6 and _lp == ['10ca8', 'X32f1'],
   '%d windows: %d U, %d L; cells %d; line-primary with cells %s' % (len(STAR), _nu, _nl,
                                                                    sum(s['nsec'] for s in STAR), _lp))
# ---- THE D-SIGN BASIS (t1d_basis_r39): windows whose spectrum is the star's, both sides; re-extracted windows take
# the re-extraction's star side (no unattributed cell; a new attributed crossing is a line window, no weaker cell)
CTL = {jk: v for jk, v in CTL.items() if v['use']}
_STAR_REC = STAR
STAR = [s_ for s_ in _STAR_REC if DB.use(s_['w']['eb'], s_['w']['lo'], s_['w']['hi'], s_['w']['star'])
        and not DB.reext(s_['w']['eb'], s_['w']['lo'], s_['w']['hi'], s_['w']['star'])]
for w in AC['windows']:
    if DB.use(w['eb'], w['lo'], w['hi'], w['star']) and DB.reext(w['eb'], w['lo'], w['hi'], w['star']):
        tn = DB.reext_tmax(w['eb'], min(w['lo'], w['hi']))
        if tn is not None and tn >= TRIG:
            w2 = dict(w, star_peak=tn)
            # r40-I pass 2b: the re-extraction's own star side (t1d_basis.reext_star): largest unattributed -> 'U'
            _rs = DB.reext_star(w['eb'], min(w['lo'], w['hi']))
            STAR.append(dict(w=w2, jk=rs_match(w), kind='U' if _rs[0] else 'L', nsec=_rs[1], array=META[w['eb']]['array']))
NOBS = sum(s_['nsec'] for s_ in STAR)
_nl = sum(s_['kind'] == 'L' for s_ in STAR)
_nu = sum(s_['kind'] == 'U' for s_ in STAR)
_nexc = sum(len(v['exc']) for v in CTL.values())
_nsec = sum(sum(v['exc']) for v in CTL.values())
print('    D-SIGN (mode %s): %d crossing windows (%d unattributed, %d line), %d weaker cells; controls %d exceedances, '
      '%d weaker groups' % (DB.MODE, len(STAR), _nu, _nl, NOBS, _nexc, _nsec), flush=True)
REC['basis'] = DB.describe()
REC['star_windows'] = [dict(key=s['w']['key'], eb=s['w']['eb'], star=s['w']['star'], kind=s['kind'],
                            n_weaker=s['nsec'], array=s['array'], block=s['jk'][0], window=s['jk'][1])
                       for s in STAR]

# ---- the deposited resampling on the D-SIGN windows (t1d_basis_r39.subset_tables): the same reading
# t1d_family_r39.py uses, so shares, trigger rates and block structure are those of the comparison itself
_TL = 0
for w in AC['windows']:
    if DB.use(w['eb'], w['lo'], w['hi'], w['star']):
        _TL += sum(1 for c in w['ctrl'] if c['win_max'] >= TRIG and not NS['ctrl_masked'](w, c['f_max'])
                   and NS['screened'](c['f_max']))
RD, _WS, _BEB = DB.subset_reading(CE, RS, lambda w: DB.use(w['eb'], w['flo_GHz'], w['fhi_GHz'], w['star_name']), 0, _TL)
_ob = sorted({w['block_order'] for w in _WS})
_bm = {b: i for i, b in enumerate(_ob)}
POS, _cnt = {}, collections.Counter()
for w in sorted(_WS, key=lambda x: (x['block_order'], x['window_order'])):
    j = _bm[w['block_order']]
    POS[(w['block_order'], w['window_order'])] = (j, _cnt[j])
    _cnt[j] += 1
for s_ in STAR:
    s_['jk'] = POS[s_['jk']]
CTL = {POS[jk]: v for jk, v in CTL.items()}
for x in REC['star_windows']:
    x['block'], x['window'] = POS[(x['block'], x['window'])]

# ---------------------------------------------------------------- production per-window realisations (p and share)
g0 = np.random.default_rng(RD.seed)
nak = len(RD.AA)
pk = g0.integers(0, nak, size=(RD.NREAL, nak))
a_draw = RD.AA[pk].sum(axis=1) / RD.AB[pk].sum(axis=1)
sh = RD._shares(RD.seed, a_draw)
g0.binomial(RD.N_EXC, RD.A_MEAS, RD.NREAL)
tl = (1.0 - g0.binomial(RD.SURV, 1.0 - RD.TL_FAC, RD.NREAL) / float(RD.SURV) if RD.SURV else np.ones(RD.NREAL))
PW, UW = {}, {}           # (j,k) -> realised trigger rate p, realised unattributed share (1-a) tau
for j, b in enumerate(RD.blocks):
    for k, w in enumerate(b):
        n, p = w['n'], w['nt'] / float(w['n'])
        att_p = a_draw if w['measured'] else np.full(RD.NREAL, w['grid'])
        att = sh[j][k] if (sh is not None and w['measured']) else att_p
        PW[(j, k)] = (g0.binomial(n, p, RD.NREAL) / float(n)).astype(np.float32)
        UW[(j, k)] = ((1.0 - att) * tl).astype(np.float32)
_bv = np.array([np.sum([PW[(j, k)].astype(np.float64) * UW[(j, k)] for k in range(len(b))], axis=0)
                for j, b in enumerate(RD.blocks)])
BVP, _ = CR.production_bv(RD)
ck('W1a per-window realisations rebuild the production per-block realisations',
   np.allclose(_bv, BVP, rtol=1e-6, atol=1e-6), 'max |diff| %.2g' % float(np.max(np.abs(_bv - BVP))))
if FAIL:                      # a fired check stops before the simulations
    print('FAILED: %s' % FAIL)
    sys.exit(1)
# point values
PPT = {(j, k): w['nt'] / float(w['n']) for j, b in enumerate(RD.blocks) for k, w in enumerate(b)}
UPT = {(j, k): (1.0 - ((w['a'] if RD.EST == 'shrink' else RD.A_MEAS) if w['measured'] else w['grid'])) * RD.TL_FAC
       for j, b in enumerate(RD.blocks) for k, w in enumerate(b)}
E_TRIG = sum(PPT.values()) * RD.SCALE
REC['e_trig'] = E_TRIG

# ---------------------------------------------------------------- block structure of the control exceedances
NB = RD.NB
BLK_ARR = [None] * NB
for (j, k), v in CTL.items():
    BLK_ARR[j] = v['array']
for (j, k) in PPT:
    if BLK_ARR[j] is None:
        BLK_ARR[j] = META[_BEB[j]]['array']
EXC_BY_BLK = [[] for _ in range(NB)]
for (j, k), v in CTL.items():
    EXC_BY_BLK[j].extend(v['exc'])
EXC_N = np.array([len(x) for x in EXC_BY_BLK])
SEC_N = np.array([sum(x) for x in EXC_BY_BLK])
# a flat table of control exceedances with their block, for the empirical draw
FLAT_B = np.concatenate([np.full(len(x), j) for j, x in enumerate(EXC_BY_BLK) if x]).astype(int)
FLAT_S = np.concatenate([np.asarray(x) for x in EXC_BY_BLK if x]).astype(int)
KMAX = int(FLAT_S.max())
KCNT = np.zeros((NB, KMAX + 1))
for j, x in enumerate(EXC_BY_BLK):
    for v in x:
        KCNT[j, v] += 1


def poisson_model_weights():
    """Per-window extra-group factor of a Poisson group-rate model: E[N-1 | N>=1] with mu = -ln(1-p)."""
    out = {}
    for jk, p in PPT.items():
        p = min(max(p, 1e-6), 0.999)
        mu = -math.log(1.0 - p)
        out[jk] = mu / (1.0 - math.exp(-mu)) - 1.0
    return out


PMW = poisson_model_weights()


def simulate(star, blocks_ctrl, nsim, seed, model=False, uncond=False):
    """Realised null counts.  star: list of star-window dicts (fixed); blocks_ctrl: blocks whose control exceedances
    may be drawn.  model: per-window Poisson-model weaker-cell mean, normalised to the picked controls.
    uncond: G4 -- every window of `uncond` (list of (j,k)) gets an exceedance with probability p_w and weaker cells."""
    S = np.asarray(blocks_ctrl)
    g = np.random.default_rng(seed)
    rpb = RD.NREAL // RD.NBATCH
    tot, lam_all, bt = [], [], []
    done = 0
    wins = uncond if uncond else [s['jk'] for s in star]
    kinds = ['X'] * len(wins) if uncond else [s['kind'] for s in star]
    blk_of = np.array([jk[0] for jk in wins])
    fadj = np.array([0.0 if uncond else F_ADJ_CH / float(s['w']['nch']) for s in (star if not uncond else wins)]) \
        if not uncond else np.zeros(len(wins))
    isL = np.array([k == 'L' for k in kinds])
    isX = np.array([k == 'X' for k in kinds])
    Pw = np.stack([PW[jk] for jk in wins])            # (nw, NREAL)
    Uw = np.stack([UW[jk] for jk in wins])
    mw = np.array([PMW[jk] for jk in wins])
    # model normaliser: control exceedances' model weights per block
    ctl_mw = np.zeros(NB)
    for (j, k), v in CTL.items():
        ctl_mw[j] += PMW[(j, k)] * len(v['exc'])
    ublk = np.unique(blk_of)
    while done < nsim:
        n = min(CHUNK, nsim - done)
        pick = S[g.integers(0, len(S), size=(n, len(S)))]
        bidx = (np.arange(done, done + n) % RD.NBATCH)
        # one production realisation per star block per simulation
        realb = bidx[:, None] * rpb + g.integers(0, rpb, size=(n, len(ublk)))
        col = np.searchsorted(ublk, blk_of)
        real = realb[:, col]                           # (n, nw)
        p = Pw[np.arange(len(wins))[None, :], real]    # (n, nw)
        u = Uw[np.arange(len(wins))[None, :], real]
        exc = EXC_N[pick].sum(axis=1)
        sec = SEC_N[pick].sum(axis=1)
        x = np.where(exc > 0, sec / np.maximum(exc, 1), 0.0)
        if model:
            kap = np.where(exc > 0, sec / np.maximum(ctl_mw[pick].sum(axis=1), 1e-12), 0.0)
            xw = kap[:, None] * mw[None, :]
        else:
            xw = np.repeat(x[:, None], len(wins), axis=1)
        # expectation
        pe = p * (1.0 - fadj[None, :])
        lam = np.where(isL[None, :], pe * (u + xw), np.where(isX[None, :], p * xw, xw)).sum(axis=1)
        # realised: weaker-cell counts by drawing a control exceedance from the picked blocks (empirical), or,
        # for the model variant, Poisson with the window's own mean
        hasexc = np.where(isL[None, :] | isX[None, :], g.random((n, len(wins))) < pe, True)
        if model:
            nsec = g.poisson(xw)
        else:
            # a control exceedance drawn at random from the picked blocks (multiset): its count of weaker cells
            pik = KCNT[pick].sum(axis=1)                      # (n, K+1) exceedances by their weaker-cell count
            cdf = np.cumsum(pik, axis=1) / np.maximum(pik.sum(axis=1, keepdims=True), 1)
            r = g.random((n, len(wins)))
            nsec = (r[:, :, None] >= cdf[:, None, :-1]).sum(axis=2) * (exc[:, None] > 0)
        lead = np.where(isL[None, :], (g.random((n, len(wins))) < u).astype(int), 0)
        cnt = (hasexc * (lead + nsec)).sum(axis=1)
        tot.append(cnt)
        lam_all.append(lam)
        bt.append(bidx)
        done += n
    return np.concatenate(tot), np.concatenate(lam_all), np.concatenate(bt)


def summarise(obs, cnt, lam, bt, label):
    ntail = int((cnt >= obs).sum())
    bm = np.array([(cnt[bt == q] >= obs).mean() for q in range(RD.NBATCH)])
    se = float(bm.std(ddof=1) / math.sqrt(RD.NBATCH))
    pt = gammainc(obs, lam) if obs > 0 else np.ones(lam.size)
    r = dict(label=label, obs=int(obs), n_sim=int(cnt.size), n_tail=ntail, p=ntail / float(cnt.size), se=se,
             exp_mean=float(lam.mean()), exp_lo90=float(np.percentile(lam, 5)), exp_hi90=float(np.percentile(lam, 95)),
             cnt_mean=float(cnt.mean()), p_poisson_on_exp=float(pt.mean()))
    print('    %-52s obs %d  E %.2f (90%% %.2f-%.2f)  P %.4f (%d of %d; Poisson-on-E %.4f)'
          % (label[:52], obs, r['exp_mean'], r['exp_lo90'], r['exp_hi90'], r['p'], ntail, cnt.size,
             r['p_poisson_on_exp']), flush=True)
    return r


UNC = sorted(PPT)          # every window of the D-SIGN reading
ALLB = np.array(sorted({jk[0] for jk in UNC}))   # blocks holding a kept window
ARRB = {a: np.array([j for j in ALLB if BLK_ARR[j] == a]) for a in ('7m', '12m')}
RES = collections.OrderedDict()

# G4: realised counts, unconditional (the printed expectation, 405 windows)
c, l, b = simulate(None, ALLB, NSIM, SEED, uncond=UNC)
l = l * RD.SCALE
RES['g4_uncond'] = summarise(NOBS, c, l, b, 'G4 realised counts, 405 windows (printed expectation)')

# C1 main
c, l, b = simulate(STAR, ALLB, NSIM, SEED + 1)
RES['c1_all'] = summarise(NOBS, c, l, b, 'C1 all 51 crossing windows')
LAM_C1 = l.copy()
_pt_exp = sum(PPT[s['jk']] * (1 - F_ADJ_CH / float(s['w']['nch'])) * (UPT[s['jk']] + _nsec / float(_nexc))
              if s['kind'] == 'L' else _nsec / float(_nexc) for s in STAR)
RES['c1_all']['exp_point'] = _pt_exp
RES['c1_all']['exp_point_L'] = sum(PPT[s['jk']] * (1 - F_ADJ_CH / float(s['w']['nch']))
                                   * (UPT[s['jk']] + _nsec / float(_nexc)) for s in STAR if s['kind'] == 'L')
RES['c1_all']['exp_point_U'] = _nu * _nsec / float(_nexc)
ck('W4 point expectation within the resampled spread', RES['c1_all']['exp_lo90'] <= _pt_exp <= RES['c1_all']['exp_hi90'],
   'point %.3f (L %.3f + U %.3f)' % (_pt_exp, RES['c1_all']['exp_point_L'], RES['c1_all']['exp_point_U']))
REC['star_window_expectation'] = [dict(key=s['w']['key'], kind=s['kind'], array=s['array'], p_trig=PPT[s['jk']],
                                       unattr_share=UPT[s['jk']], n_weaker=s['nsec'],
                                       expected=(PPT[s['jk']] * (1 - F_ADJ_CH / float(s['w']['nch']))
                                                 * (UPT[s['jk']] + _nsec / float(_nexc)))
                                       if s['kind'] == 'L' else _nsec / float(_nexc)) for s in STAR]
XL = [s for s in STAR if not (s['kind'] == 'L' and s['nsec'])]
c, l, b = simulate(XL, ALLB, NSIM, SEED + 2)
RES['c1_xl'] = summarise(sum(s['nsec'] for s in XL), c, l, b, 'C1 without the two line-primary windows with cells')
UO = [s for s in STAR if s['kind'] == 'U']
c, l, b = simulate(UO, ALLB, NSIM, SEED + 3)
RES['c1_u'] = summarise(sum(s['nsec'] for s in UO), c, l, b, 'C1 unattributed-primary windows only')
LO = [s for s in STAR if s['kind'] == 'L']
c, l, b = simulate(LO, ALLB, NSIM, SEED + 4)
RES['c1_l'] = summarise(sum(s['nsec'] for s in LO), c, l, b, 'C1 line-primary windows only')
for i, a in enumerate(('7m', '12m')):
    SA_ = [s for s in STAR if s['array'] == a]
    c, l, b = simulate(SA_, ARRB[a], NSIM, SEED + 5 + i)
    RES['c1_' + a] = summarise(sum(s['nsec'] for s in SA_), c, l, b, 'C1 %s windows (own control exceedances)' % a)
    RES['c1_' + a]['n_windows'] = len(SA_)
    RES['c1_' + a]['n_L'] = sum(s['kind'] == 'L' for s in SA_)
c, l, b = simulate(STAR, ALLB, NSIM, SEED + 8, model=True)
RES['c1_model'] = summarise(NOBS, c, l, b, 'C1 variant: per-window Poisson-model P(>=2|>=1)')

REC['results'] = RES
REC['n_ctrl_exc'] = _nexc
REC['n_ctrl_sec'] = _nsec
REC['f_adj_channels'] = F_ADJ_CH

if FAIL:
    print('FAILED: %s' % FAIL)
    sys.exit(1)
if DRIVE is not None:
    print('drive %d did not fire' % DRIVE)
    sys.exit(0)


# r39-I (ruling S1): every input of the weaker-cell simulation, for the record (statistics/at_star_weaker_*.csv;
#   code/comparison_at_star.py repeats the simulation from them with the deposited chance_expectation.py)
_wtab = DB.subset_tables(RS, lambda w: DB.use(w['eb'], w['flo_GHz'], w['fhi_GHz'], w['star_name']), 0, _TL)[0]
json.dump(dict(tables=_wtab,
               star=[dict(key=s['w']['key'], block=int(s['jk'][0]), window=int(s['jk'][1]), kind=s['kind'],
                          n_weaker=int(s['nsec']), array=s['array'], n_chan=int(s['w']['nch'])) for s in STAR],
               ctrl=[dict(key=v['key'], block=int(j), window=int(k), array=v['array'],
                          exc=' '.join('%d' % x for x in v['exc'])) for (j, k), v in sorted(CTL.items())],
               block_array=BLK_ARR,
               params=dict(seed=SEED, chunk=CHUNK, trigger=TRIG, f_adj_channels=F_ADJ_CH, n_sim=NSIM),
               results={k: dict(obs=v['obs'], exp=v['exp_mean'], p=v['p']) for k, v in RES.items()}),
          open(os.path.join(HERE, 'at_star_weaker_r39.json'), 'w'), indent=0, default=float)


def pf(r):
    """one significant figure below 0.001, two below 0.1, two decimals above (Monte Carlo errors in the JSON;
    simulations: asserted), two decimals above."""
    p = r['p']
    if p < 0.001:
        return '%.1g' % p
    return ('%.2g' % p) if p < 0.1 else ('%.2f' % p)


m('QaGfourP', pf(RES['g4_uncond']), 'G4: P(>=6 weaker cells), realised counts, unconditional 405-window expectation')
m('QaGfourExp', '%.1f' % RES['g4_uncond']['exp_mean'], 'G4: its mean expectation')
m('QaNSim', format(NSIM, ',').replace(',', '\\,'), 'simulations per row')
m('QaObs', '%d' % NOBS, 'weaker cells at the stars (D-SIGN basis)')
m('QaNWinCross', '%d' % len(STAR), 'star windows holding a crossing')
m('QaNWinLine', '%d' % _nl, 'of them with an attributed (or screened) primary')
m('QaExp', '%.1f' % RES['c1_all']['exp_mean'], 'C1: weaker cells expected over the 51 crossing windows')
m('QaExpLo', '%.1f' % RES['c1_all']['exp_lo90'], 'C1: 90 per cent interval low')
m('QaExpHi', '%.1f' % RES['c1_all']['exp_hi90'], 'C1: 90 per cent interval high')
m('QaExpLine', '%.1f' % RES['c1_all']['exp_point_L'], 'C1: of which from line-primary windows (point)')
m('QaExpUn', '%.1f' % RES['c1_all']['exp_point_U'], 'C1: of which from unattributed-primary windows (point)')
m('QaP', pf(RES['c1_all']), 'C1: P(>= 6), realised counts')
m('QaNTail', '%d' % RES['c1_all']['n_tail'], 'C1: simulations with >= 6')
m('QaXlObs', '%d' % RES['c1_xl']['obs'], 'C1 without the line-primary windows that hold weaker cells: found')
_LPW = [s for s in STAR if s['kind'] == 'L' and s['nsec']]
_W = ['no', 'one', 'two', 'three', 'four', 'five', 'six']
m('QaXlNWin', '%d' % len(_LPW), 'line-primary windows (crossing at the star attributed) holding weaker cells')
m('QaXlNWinWord', _W[len(_LPW)] if len(_LPW) < 7 else '%d' % len(_LPW), '... in words')
m('QaXlNCell', '%d' % sum(s['nsec'] for s in _LPW), 'weaker cells in them')
m('QaXlExp', '%.1f' % RES['c1_xl']['exp_mean'], '... expected')
m('QaXlP', pf(RES['c1_xl']), '... P')
m('QaUnObs', '%d' % RES['c1_u']['obs'], 'C1 unattributed-primary windows only: found')
m('QaUnExp', '%.1f' % RES['c1_u']['exp_mean'], '... expected')
m('QaUnP', pf(RES['c1_u']), '... P')
for a, tag in (('7m', 'Sev'), ('12m', 'Twl')):
    m('Qa%sObs' % tag, '%d' % RES['c1_' + a]['obs'], 'C1 %s windows: found' % a)
    m('Qa%sExp' % tag, '%.1f' % RES['c1_' + a]['exp_mean'], 'C1 %s windows: expected' % a)
    m('Qa%sP' % tag, pf(RES['c1_' + a]), 'C1 %s windows: P' % a)
    m('Qa%sNWin' % tag, '%d' % RES['c1_' + a]['n_windows'], 'C1 %s crossing windows' % a)
_lu = sum(PPT[s['jk']] * UPT[s['jk']] for s in STAR if s['kind'] == 'L')
REC['adopted_expectation_in_line_primary_windows'] = _lu
m('QaLineLrgExp', '%.1f' % _lu, 'part of the adopted largest-cell expectation from the line-primary windows (point)')
m('QaModP', pf(RES['c1_model']), 'C1 variant (per-window Poisson model): P')
m('QaModExp', '%.1f' % RES['c1_model']['exp_mean'], 'C1 variant: expected')
os.makedirs(os.path.join(OUTD, 'numbers'), exist_ok=True)
with open(os.path.join(OUTD, 'numbers/survey_numbers_round3910.tex'), 'w') as fh:
    fh.write('%% GENERATED by t1_wc_r39.py (round %d) -- do not hand-edit.\n' % ROUND)
    for k in sorted(M):
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, M[k][0], M[k][1]))
json.dump(dict(generated_by='t1_wc_r39.py', round=ROUND, seed=SEED, n_sim=NSIM,
               macros={k: dict(value=v, meaning=mm) for k, (v, mm) in M.items()}, **REC),
          open(os.path.join(OUTD, 't1_wc_r39.json'), 'w'), indent=1, default=float)
print('t1_wc_r39: %d macros' % len(M))
