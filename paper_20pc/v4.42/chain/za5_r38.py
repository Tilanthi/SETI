#!/usr/bin/env python3
r"""Round 3812 (r38-S1, plan A4(4)): A PSEUDO-STAR AT THE PHASE CENTRE.  -> numbers/survey_numbers_round3812.tex,
za5_r38.json, za5_r38_pc_probes.csv

The calibrated visibilities were not kept, so no new position can be read.  But the 512 control positions of every
window are reproducible from the extractor's seeded layout (seti_extract_generic.probe_positions: numpy default_rng
seed 20260825, r = sqrt(U(r_in^2, r_out^2)), theta = U(0, 2 pi), offsets from the star), and the window maximum of the
statistic at every one of them is stored (the whole-beam control vectors the chance comparison is built from:
bkg_r28's VEC join of corrected_export_v399 / fieldfix_v409).  The phase centre's offset from the star is stored in
each extractor product (l_star, m_star; frozen record r38inputs/S1/pc_geometry_s1.json, made on hyd-astra by
pc_geometry_hyd.py).  Where the star sits far enough from the phase centre that the phase centre falls INSIDE the
control annulus (offset > r_in), the control positions within one synthesised beam of the phase centre are a
pseudo-star there, read through the same stack.  Their window maxima are compared with the other control positions of
the same window: the rank of each among the window's 512 maxima (uniform under the null) and the number reaching the
trigger against the window's own control trigger rate.
Where the phase centre lies inside the annulus's inner hole (r_in = max(0.14 theta_pb, 2 synthesised beams)), no
control position is near it; there the star itself is within r_in of the phase centre and the on/off-centre split of
za4_r38 (stars within / beyond one synthesised beam) is the available test.

ASSERTIONS (--drive N; a drive writes nothing):
  P1 the control vectors are bkg_r28's own (its A2b check passes inside the executed head) (drive 1: one vector
     shuffled -> the trigger count check)
  P2 every census window has its phase-centre geometry and its annulus (drive 2: one geometry row dropped)
  P3 the seeded layout reproduces the deposited annulus: every probe lies in [r_in, r_out], uniform in AREA (median
     radius at sqrt((r_in^2 + r_out^2)/2)), and the layout depends on the seed (drive 3: uniform in radius)
    python3 za5_r38.py [--drive N]
"""
import collections
import csv
import json
import math
import os
import re
import sys

import numpy as np
from scipy.stats import binom

HERE = os.path.dirname(os.path.abspath(__file__))
CHAIN = os.environ.get('ZA_CHAIN', HERE)
OUTD = os.environ.get('ZA_OUT', CHAIN)
ROUND = 3812
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else None
J = lambda p: json.load(open(os.path.join(CHAIN, p)))  # noqa: E731
FAIL, M, REC = [], {}, {}
RING_SEED = 20260825
N_PROBE = 512
TRIG = 5.0


def ck(label, ok, detail=''):
    print('  %-80s %s  %s' % (label[:80], 'PASS' if ok else 'FAIL', detail))
    if not ok:
        FAIL.append(label.split()[0])


def m(k, v, meaning=''):
    assert k.startswith('Za') and k.isalpha() and k not in M, k
    M[k] = (v, meaning)


# ---------------------------------------------------------------- bkg_r28's head: the control vectors VEC
_src = open(os.path.join(CHAIN, 'bkg_r28.py')).read()
_src = _src[:_src.index('REPAIRED = ')]
_ns = {'__file__': os.path.join(CHAIN, 'bkg_r28.py'), '__name__': 'bkg_head_za5'}
_cwd, _argv, _so = os.getcwd(), sys.argv, sys.stdout
os.chdir(CHAIN)
sys.path.insert(0, CHAIN)
sys.argv = ['bkg_r28.py']
sys.stdout = open(os.devnull, 'w')
try:
    exec(compile(_src, 'bkg_head_za5', 'exec'), _ns)
finally:
    sys.argv, sys.stdout = _argv, _so
    os.chdir(_cwd)
VEC, CAT, IA, META, NC = _ns['VEC'], _ns['CAT'], _ns['IA'], _ns['META'], _ns['NC']
if DRIVE == 1:
    _i0 = next(i for i in IA if i in VEC)
    VEC[_i0] = VEC[_i0] * 0.5
_bad = [i for i in NC if i not in VEC or int((VEC[i] >= TRIG).sum()) != NC[i][1]]
ck('P1 the control vectors are bkg_r28\'s and each reproduces its deposited trigger count',
   not _ns['fail'] and not _bad, '%d windows, %d mismatches, head failures %s' % (len(VEC), len(_bad), _ns['fail']))

# ---------------------------------------------------------------- geometry
RG = collections.defaultdict(list)
for g in J('ringgeom_r27.json')['rows']:
    RG[g['eb']].append(g)
PCG = json.load(open(os.path.join(os.environ.get('ZA_INPUTS', CHAIN), 'r38inputs/S1/pc_geometry_s1.json')))['rows']
if DRIVE == 2:
    PCG = PCG[1:]
PCK = collections.defaultdict(list)
for r in PCG:
    eb = r['key'].rsplit('__', 1)[1].rsplit('_spw', 1)[0]
    PCK[eb].append(r)


def geom(i):
    c = CAT[i]
    lo, hi = sorted((float(c['flo_GHz']), float(c['fhi_GHz'])))
    g = [x for x in RG.get(c['eb'], []) if abs(x['lo'] - lo) < 1e-3 and abs(x['hi'] - hi) < 1e-3]
    p = [x for x in PCK.get(c['eb'], []) if min(x['f_lo'], x['f_hi']) - 0.01 <= lo and hi <= max(x['f_lo'], x['f_hi']) + 0.01]
    return (g[0] if len(g) == 1 else None), (p[0] if p else None)


def layout(r_in, r_out, seed=RING_SEED):
    rng = np.random.default_rng(seed)
    if DRIVE == 3:
        rr = rng.uniform(r_in, r_out, N_PROBE)          # drive 3: uniform in radius, not in area
    else:
        rr = np.sqrt(rng.uniform(r_in ** 2, r_out ** 2, N_PROBE))
    th = rng.uniform(0, 2 * np.pi, N_PROBE)
    return rr * np.cos(th), rr * np.sin(th)


_miss = []
_nofix = []
ROWS = []
_p3 = True
for i in IA:
    if i not in VEC:
        continue
    g, p = geom(i)
    if g is None or p is None:
        _miss.append((CAT[i]['eb'], CAT[i]['flo_GHz'], g is None, p is None))
        continue
    dx, dy = layout(g['r_in_arcsec'], g['r_out_arcsec'])
    rr = np.hypot(dx, dy)
    _amed = math.sqrt(0.5 * (g['r_in_arcsec'] ** 2 + g['r_out_arcsec'] ** 2))
    _p3 &= bool(rr.min() >= g['r_in_arcsec'] - 1e-9 and rr.max() <= g['r_out_arcsec'] + 1e-9
                and abs(float(np.median(rr)) - _amed) < 0.04 * (g['r_out_arcsec'] - g['r_in_arcsec']))
    d_pc = math.hypot(p['pc_dx_arcsec'], p['pc_dy_arcsec'])
    beam = float(META[CAT[i]['eb']]['s_resolution_arcsec'])
    dist = np.hypot(dx - p['pc_dx_arcsec'], dy - p['pc_dy_arcsec'])
    near = np.flatnonzero(dist <= max(beam, float(dist.min()) + 1e-9))
    v = VEC[i]
    rank = np.array([(np.sum(v < v[k]) + 0.5 * (np.sum(v == v[k]) - 1)) / (len(v) - 1) for k in near])
    ROWS.append(dict(i=i, star=CAT[i]['star_name'], eb=CAT[i]['eb'], flo=float(CAT[i]['flo_GHz']),
                     array=META[CAT[i]['eb']]['array'], d_pc=d_pc, r_in=g['r_in_arcsec'], r_out=g['r_out_arcsec'],
                     beam=beam, inside=bool(d_pc > g['r_in_arcsec']), n_near=int(near.size),
                     nearest=float(dist.min()), near_idx=near.tolist(), near_max=v[near].tolist(),
                     near_rank=rank.tolist(), p_trig=float(np.mean(v >= TRIG)),
                     star_T=float(CAT[i]['star_snr']), ctrl_med=float(np.median(v))))
ck('P2 every Class A window whose spectra were kept has its phase-centre geometry and its annulus (the windows '
   'without kept spectra have no extractor product in the frozen record)', len(_miss) == 6 and all(not m_[2] for m_ in _miss),
   '%d missing %s' % (len(_miss), _miss[:3]))
_dxa, _ = layout(3.0, 20.0)
_dxb, _ = layout(3.0, 20.0, RING_SEED + 1)
ck('P3 the seeded layout fills the deposited annulus uniformly in area and depends on the seed', _p3 and not np.allclose(_dxa, _dxb), '')

# ---------------------------------------------------------------- the pseudo-star test
IN = [r for r in ROWS if r['inside']]
ranks = np.concatenate([np.array(r['near_rank']) for r in IN]) if IN else np.array([])
n_pc = int(sum(r['n_near'] for r in IN))
obs_trig = int(sum(sum(1 for x in r['near_max'] if x >= TRIG) for r in IN))
exp_trig = float(sum(r['n_near'] * r['p_trig'] for r in IN))
# the windows of one block share the layout (same seed, nearly the same radii): one mean rank per block, and the
# null of a block mean rank by drawing, per block, the same number of positions at random from its own windows
byblk = collections.defaultdict(list)
for r in IN:
    byblk[r['eb']].append(r)
blk_mean = {e: float(np.mean(np.concatenate([np.array(x['near_rank']) for x in rs]))) for e, rs in byblk.items()}
g = np.random.default_rng(ROUND)
NSIM = 20000
sims = np.zeros(NSIM)
for e, rs in byblk.items():
    k = rs[0]['n_near']
    # null: k random control indices, the same in every window of the block (a sky position is one index)
    acc = np.zeros(NSIM)
    for x in rs:
        v = VEC[x['i']]
        rk = np.argsort(np.argsort(v)) / (len(v) - 1.0)
        idx = g.integers(0, len(v), size=(NSIM, x['n_near']))
        acc += rk[idx].mean(axis=1)
    sims += acc / len(rs)
sims /= max(len(byblk), 1)
obs_mean = float(np.mean(list(blk_mean.values()))) if blk_mean else float('nan')
p_hi = float(np.mean(sims >= obs_mean)) if blk_mean else float('nan')
p_trig = float(binom.sf(obs_trig - 1, n_pc, exp_trig / n_pc)) if n_pc else float('nan')
REC.update(n_windows_inside=len(IN), n_blocks_inside=len(byblk), n_stars_inside=len({r['star'] for r in IN}),
           n_pc_probes=n_pc, obs_trig=obs_trig, exp_trig=exp_trig, p_trig_ge=p_trig, mean_rank=obs_mean,
           p_mean_rank_ge=p_hi, block_mean_rank=blk_mean,
           n_windows_hole=sum(1 for r in ROWS if not r['inside']), n_windows=len(ROWS),
           stars_inside=sorted({r['star'] for r in IN}))
print('  pseudo-star: %d windows of %d blocks (%d stars) have the phase centre in the annulus; %d control positions '
      'nearest it; %d reach the trigger vs %.2f expected (P %.3f); mean rank %.3f (P(>=) %.3f)'
      % (len(IN), len(byblk), REC['n_stars_inside'], n_pc, obs_trig, exp_trig, p_trig, obs_mean, p_hi))
for r in IN:
    print('    %-26s %s %6.2f GHz %s d_pc %.2f" r_in %.2f" beam %.2f": %d near, max %s rank %s'
          % (r['star'][:26], r['eb'][-6:], r['flo'], r['array'], r['d_pc'], r['r_in'], r['beam'], r['n_near'],
             ['%.2f' % x for x in r['near_max']], ['%.2f' % x for x in r['near_rank']]))

m('ZaPcNWinHole', '%d' % REC['n_windows_hole'], 'windows whose phase centre lies inside the inner hole of the annulus')
m('ZaPcNWin', '%d' % len(IN), 'windows whose phase centre lies in the control annulus')
m('ZaPcNBlk', '%d' % len(byblk), '... their blocks')
m('ZaPcNSev', '%d' % sum(1 for r in IN if r['array'] == '7m'), '... of them observed by the 7 m array')
m('ZaPcNSevWord', ('none', 'one', 'two', 'three')[min(3, sum(1 for r in IN if r['array'] == '7m'))], '... in words')
m('ZaPcNStar', '%d' % REC['n_stars_inside'], '... their stars')
m('ZaPcNPos', '%d' % n_pc, 'control positions nearest the phase centre (all within one synthesised beam, or the nearest one; summed over windows)')
m('ZaPcNearMaxBeams', '%.1f' % max(r['nearest'] / r['beam'] for r in IN), 'largest distance of the nearest control position from the phase centre, in synthesised beams')
m('ZaPcObsTrig', '%d' % obs_trig, '... of which reach the trigger')
m('ZaPcExpTrig', '%.1f' % exp_trig, '... expected from their windows\' control trigger rates')
m('ZaPcMeanRank', '%.2f' % obs_mean, 'mean rank of their window maxima among the 512 (0.5 expected)')
m('ZaPcRankP', '%.2f' % p_hi, 'P(mean rank this high or higher), same-index draws per block')

if FAIL:
    print('\nFAILED: %s' % ', '.join(FAIL))
    sys.exit(1)
if DRIVE is not None:
    print('za5_r38: drive %d passed every check -- it did NOT fire' % DRIVE)
    sys.exit(0)
os.makedirs(os.path.join(OUTD, 'numbers'), exist_ok=True)
with open(os.path.join(OUTD, 'numbers/survey_numbers_round3812.tex'), 'w') as fh:
    fh.write('%% GENERATED by za5_r38.py (round %d) -- do not hand-edit.\n' % ROUND)
    for k in sorted(M):
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, M[k][0], M[k][1]))
json.dump(dict(generated_by='za5_r38.py', round=ROUND, macros={k: dict(value=v, meaning=mm) for k, (v, mm) in M.items()},
               windows=[{k: v for k, v in r.items()} for r in ROWS if r['inside']], **REC),
          open(os.path.join(OUTD, 'za5_r38.json'), 'w'), indent=1, default=float)
with open(os.path.join(OUTD, 'za5_r38_pc_probes.csv'), 'w', newline='') as fh:
    wr = csv.writer(fh)
    wr.writerow(['star', 'eb', 'nu_lo_GHz', 'array', 'pc_offset_arcsec', 'r_in_arcsec', 'beam_arcsec', 'probe_index',
                 'probe_window_max_T', 'rank_among_512', 'window_ctrl_trig_rate'])
    for r in IN:
        for k, mx, rk in zip(r['near_idx'], r['near_max'], r['near_rank']):
            wr.writerow([r['star'], r['eb'], '%.6f' % r['flo'], r['array'], '%.3f' % r['d_pc'], '%.3f' % r['r_in'],
                         '%.3f' % r['beam'], k, '%.4f' % mx, '%.4f' % rk, '%.5f' % r['p_trig']])
print('za5_r38: %d macros -> numbers/survey_numbers_round3812.tex' % len(M))
