#!/usr/bin/env python3
r"""Round 3813 (r38-S1, plan A9): THE LUPUS STAR'S LOCAL P AND THE LOOK-ELSEWHERE FRACTION WITH WHOLE BLOCKS
RESAMPLED.  -> numbers/survey_numbers_round3813.tex, za6_r38.json

v4.37 (twostars_r27.py): in the widened repeat test the Lupus star (ALMA J153702653-33192492, Gaia DR3
6015967739554000768) has 4 covering windows at or above the trigger where its control positions predict 1.0; "summed
window by window, each at its own control rate" = a Poisson-binomial over its covering windows, each window an
independent Bernoulli at its own control trigger rate: P = 0.013; and "some object [of 16] is that far out in 7 per
cent of simulated surveys" = the same independent-window model for every object.  The four crossings lie in TWO blocks,
and windows of one block share calibration, weather and sky position, so the independence is not given.
HERE: the null keeps every block whole.  A pseudo-star is one control position, i.e. one index k of the 512 seeded
positions, which is the same sky offset (same angle, radius scaled with the beam) in every window of a block -- the
device bkg_r28.py already uses for the census count.  For each of an object's covering blocks the distribution of
the number of its windows reaching the trigger is read EXACTLY over the 512 indices (each index is one draw of the
whole block), and the blocks are convolved: that is the object's null count distribution, and its upper tail at the
observed count is the local P.  The look-elsewhere fraction draws every object's count from its own block-resampled
distribution, NSIM times, and records how often the smallest per-object tail is as small as the Lupus star's.
Method in one clause: "each of its blocks is drawn whole, as one control position read through all of that block's
windows".

ASSERTIONS (--drive N; a drive writes nothing):
  L1 the executed twostars_r27 head reproduces its own printed values (\TwNExcJx, \TwExpCtrlJx, \TwProbCtrlJxRaw,
     \TwLookNStarCtrl) (drive 1: one Lupus window's rate halved)
  L2 every Class A covering window has its 512-position control vector, whose trigger fraction is the rate
     twostars used (drive 2: one vector replaced)
  L3 with every block split into single windows the block method gives back the independent-window P exactly
     (Poisson-binomial at the empirical rates) (drive 3: the split is not made)
    python3 za6_r38.py [--drive N]
"""
import collections
import json
import math
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CHAIN = os.environ.get('ZA_CHAIN', HERE)
OUTD = os.environ.get('ZA_OUT', CHAIN)
ROUND = 3813
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else None
FAIL, M, REC = [], {}, {}
TRIG = 5.0
NSIM = 200000


def ck(label, ok, detail=''):
    print('  %-80s %s  %s' % (label[:80], 'PASS' if ok else 'FAIL', detail))
    if not ok:
        FAIL.append(label.split()[0])


def m(k, v, meaning=''):
    assert k.startswith('Za') and k.isalpha() and k not in M, k
    M[k] = (v, meaning)


def run_head(fname, marker, extra_argv=()):
    src = open(os.path.join(CHAIN, fname)).read()
    src = src[:src.index(marker)]
    ns = {'__file__': os.path.join(CHAIN, fname), '__name__': 'head_' + fname}
    cwd, argv, so = os.getcwd(), sys.argv, sys.stdout
    os.chdir(CHAIN)
    sys.path.insert(0, CHAIN)
    sys.argv = [fname] + list(extra_argv)
    sys.stdout = open(os.devnull, 'w')
    try:
        exec(compile(src, 'head_' + fname, 'exec'), ns)
    finally:
        sys.argv, sys.stdout = argv, so
        os.chdir(cwd)
    return ns


TW = run_head('twostars_r27.py', "m('TwCtrlRateHD'")
BK = run_head('bkg_r28.py', 'REPAIRED = ')
JX, HD = TW['JX'], TW['HD']
WIN, LEDNAME, CFS = TW['WIN'], TW['LEDNAME'], TW['CFS']
star_exc = TW['star_exc']
_frozen = TW['FROZEN'] if 'FROZEN' in TW else {}


def tvl(name):
    pat = re.compile(r'\\(?:new|renew|provide)command\{\\%s\}\{((?:[^{}]|\{[^{}]*\})*)\}' % name)
    vals = set()
    nd = os.path.join(CHAIN, 'numbers')
    for f in sorted(os.listdir(nd)):
        if f.startswith('survey_numbers') and f.endswith('.tex') and '_drive' not in f and 'round381' not in f:
            vals |= set(v for v in pat.findall(open(os.path.join(nd, f), errors='ignore').read()) if v)
    assert len(vals) == 1, (name, vals)
    return next(iter(vals))


ctrl_ps = TW['ctrl_ps']
if DRIVE == 1:
    ctrl_ps[JX][0] *= 0.5
_pjx = TW['pb_tail'](ctrl_ps[JX], star_exc[JX])
ck('L1 the executed twostars head reproduces its printed Lupus-star values',
   star_exc[JX] == int(tvl('TwNExcJx')) and '%.1f' % sum(ctrl_ps[JX]) == tvl('TwExpCtrlJx')
   and '%.3f' % _pjx == tvl('TwProbCtrlJxRaw') and len({k for k, v in ctrl_ps.items() if v}) == int(tvl('TwLookNStarCtrl')),
   '%d exceedances, %.2f expected, P %.4f, %d objects' % (star_exc[JX], sum(ctrl_ps[JX]), _pjx,
                                                         len({k for k, v in ctrl_ps.items() if v})))

# the control vectors, by window (eb, lo, hi)
VEC, CAT = BK['VEC'], BK['CAT']
VK = {}
for i, v in VEC.items():
    r = CAT[i]
    lo, hi = sorted((float(r['flo_GHz']), float(r['fhi_GHz'])))
    VK.setdefault((r['eb'], round(lo, 4), round(hi, 4)), []).append((r['star_name'], v))

OBJ = collections.defaultdict(lambda: collections.defaultdict(list))   # object -> block -> [vector]
OBS = collections.Counter()
WROWS = []
_l2 = []
for wk, (s_, e_, q_) in WIN.items():
    nm = LEDNAME.get(q_['star_name'], q_['star_name'])
    k = (wk[0], wk[1], wk[2])
    if k not in CFS:
        continue                           # a coarse window: no control rate (as twostars)
    c = VK.get(k, [])
    c = [v for sn, v in c if sn == q_['star_name']] or [v for sn, v in c]
    if not c:
        _l2.append(k)
        continue
    v = np.asarray(c[0], float)
    if DRIVE == 2 and nm == JX and not OBJ[nm]:
        v = np.full(v.size, 0.0)
    if abs(float(np.mean(v >= TRIG)) - CFS[k]) > 1e-6:
        _l2.append(k)
    OBJ[nm][wk[0]].append(v >= TRIG)
    if s_ >= TRIG:
        OBS[nm] += 1
    # r38-I (review E2 M3): the per-window control trigger pattern, for the data record (code/recurrence_blocks.py)
    WROWS.append(dict(object=nm, eb=wk[0], nu_lo_GHz=k[1], nu_hi_GHz=k[2], star_at_or_above_trigger=int(s_ >= TRIG),
                      triggered_positions=''.join('1' if x else '0' for x in (v >= TRIG))))
ck('L2 every Class A covering window has its control vector, and its trigger fraction is twostars\' rate',
   not _l2 and OBS[JX] == star_exc[JX], '%d problems %s' % (len(_l2), _l2[:2]))


def block_pmf(vecs):
    """exact distribution of the number of the block's windows at/above the trigger, one control index per draw"""
    cnt = np.sum(np.vstack(vecs), axis=0).astype(int)
    return np.bincount(cnt, minlength=len(vecs) + 1) / float(cnt.size)


def conv(pmfs):
    d = np.array([1.0])
    for p in pmfs:
        d = np.convolve(d, p)
    return d


def tail(d, k):
    return float(d[k:].sum()) if k < len(d) else 0.0


PMF = {}
PMF_IND = {}
for nm, blks in OBJ.items():
    PMF[nm] = conv([block_pmf(vs) for vs in blks.values()])
    PMF_IND[nm] = conv([block_pmf([v]) for vs in blks.values() for v in vs]) if DRIVE != 3 else PMF[nm]
p_blk = tail(PMF[JX], OBS[JX])
p_ind = tail(PMF_IND[JX], OBS[JX])
ck('L3 split into single windows, the block method gives back the independent-window (Poisson-binomial) P',
   abs(p_ind - _pjx) < 1e-9, 'independent %.5f vs twostars %.5f; whole blocks %.5f' % (p_ind, _pjx, p_blk))

# look-elsewhere: every object's count from its own block-resampled distribution
rng = np.random.default_rng(ROUND)
names = sorted(PMF)
mins = np.ones(NSIM)
mins_ind = np.ones(NSIM)
for nm in names:
    for D, arr in ((PMF[nm], mins), (PMF_IND[nm], mins_ind)):
        t = np.cumsum(D[::-1])[::-1]
        draw = rng.choice(len(D), size=NSIM, p=D / D.sum())
        np.minimum(arr, t[draw], out=arr)
p_look = float(np.mean(mins <= p_blk + 1e-15))
p_look_ind = float(np.mean(mins_ind <= p_ind + 1e-15))
se_look = math.sqrt(p_look * (1 - p_look) / NSIM)
_jxb = {e: len(v) for e, v in OBJ[JX].items()}
_jxe = {e: int(sum(int(x.any()) for x in [np.vstack(v).any(axis=0)])) for e, v in OBJ[JX].items()}
REC.update(lupus=dict(n_windows=sum(_jxb.values()), n_blocks=len(_jxb), windows_per_block=_jxb,
                      observed=OBS[JX], expected=float(sum(ctrl_ps[JX])), p_independent=p_ind,
                      p_whole_blocks=p_blk, pmf_whole_blocks=PMF[JX].tolist(), pmf_independent=PMF_IND[JX].tolist()),
           look_elsewhere=dict(n_objects=len(names), n_sim=NSIM, p_whole_blocks=p_look, se=se_look,
                               p_independent_rebuilt=p_look_ind, printed_v437=tvl('TwLookPctCtrl')),
           per_object={nm: dict(n_blocks=len(OBJ[nm]), n_windows=sum(len(v) for v in OBJ[nm].values()),
                                observed=OBS[nm], tail_whole_blocks=tail(PMF[nm], OBS[nm]),
                                tail_independent=tail(PMF_IND[nm], OBS[nm])) for nm in names})
print('  Lupus star: %d covering windows in %d blocks, %d at/above the trigger, %.2f expected; P independent %.4f, '
      'whole blocks %.4f; look-elsewhere (%d objects, %d sims) whole blocks %.3f +- %.4f (independent rebuilt %.3f)'
      % (sum(_jxb.values()), len(_jxb), OBS[JX], sum(ctrl_ps[JX]), p_ind, p_blk, len(names), NSIM, p_look, se_look,
         p_look_ind))
m('ZaLupNWin', '%d' % sum(_jxb.values()), 'Lupus star: covering windows in the widened repeat test (fine)')
m('ZaLupNBlk', '%d' % len(_jxb), 'Lupus star: their blocks')
m('ZaLupExp', '%.1f' % sum(ctrl_ps[JX]), 'Lupus star: expected from the control rates')
m('ZaLupObs', '%d' % OBS[JX], 'Lupus star: observed at/above the trigger')
m('ZaLupPInd', '%.3f' % p_ind, 'Lupus star: P window by window (v4.37 method, reproduced)')
m('ZaLupPBlk', '%.3f' % p_blk if p_blk >= 0.01 else '%.4f' % p_blk, 'Lupus star: P with whole blocks resampled')
_pc = round(100 * p_look)
_stable = round(100 * (p_look - 2 * se_look)) == _pc == round(100 * (p_look + 2 * se_look))
m('ZaLupLookPct', '%d' % _pc if _stable else '%.1f' % (100 * p_look), 'look-elsewhere: per cent of simulated surveys '
  'in which some object is that far out (whole blocks)')
m('ZaLupLookNObj', '%d' % len(names), 'objects with covering windows')

if FAIL:
    print('\nFAILED: %s' % ', '.join(FAIL))
    sys.exit(1)
if DRIVE is not None:
    print('za6_r38: drive %d passed every check -- it did NOT fire' % DRIVE)
    sys.exit(0)
os.makedirs(os.path.join(OUTD, 'numbers'), exist_ok=True)
with open(os.path.join(OUTD, 'numbers/survey_numbers_round3813.tex'), 'w') as fh:
    fh.write('%% GENERATED by za6_r38.py (round %d) -- do not hand-edit.\n' % ROUND)
    for k in sorted(M):
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, M[k][0], M[k][1]))
json.dump(dict(generated_by='za6_r38.py', round=ROUND, nsim=NSIM, trigger=TRIG, lupus_object=JX, windows=WROWS),
          open(os.path.join(OUTD, 'za6_r38_vectors.json'), 'w'))
json.dump(dict(generated_by='za6_r38.py', round=ROUND, macros={k: dict(value=v, meaning=mm) for k, (v, mm) in M.items()},
               **REC), open(os.path.join(OUTD, 'za6_r38.json'), 'w'), indent=1, default=float)
print('za6_r38: %d macros -> numbers/survey_numbers_round3813.tex' % len(M))
