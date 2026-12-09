#!/usr/bin/env python3
r"""Round 4030 (r40-R3, C1): THE FAMILY OF EIGHT WITH THE PHASE-CENTRE RATIO, RESAMPLED.
  -> numbers/survey_numbers_round4030.tex, r3_c1_r40.json

The eight ways of counting of Table 5 (marked with a dagger) are recomputed with every 7 m window's expectation
scaled by the rate ratio of near-trigger noise peaks measured at non-star positions near the 7 m phase centre
(T2 B4: discs within one synthesised beam of the phase centre against the 512 annulus controls, 4 <= T < 5,
r39inputs/T2/delivered/t2_b4_sgnm.csv).  The ratio is NOT held at its point value: in every simulation of the block
resampling a fresh value is drawn from its own block-resampled distribution (the 7 blocks of the test drawn with
replacement, T2's construction), so its uncertainty is carried into P.  12 m windows keep the stars' own 12 m
near-trigger ratio (the existing 'phase-centre ratio' row of Table 5); variant: 12 m ratio also block-resampled.
The family reading is then the smallest of the eight scaled P times 8 (Bonferroni).

Each reading is t1d_family_r39's own computation, executed (its source up to the macro section, so the basis, the
resampling tables and the cell rules are the record's); the scaling multiplies each block's per-realisation
expectation (cell_rules.production_bv) by its array's factor, and the any/every-cell extra cells by the scaled
expectation at the trigger, exactly as t1d_family_r39.scaled() does for the every-cell row.

Optional input (R1's direct test ABOVE the trigger): r40inputs/R1/pc_above_trigger.csv with per-window rows
  eb, array, cen_events, cen_npos, ctrl_events, ctrl_npos [, level]
(events at T >= level at the near-centre positions and at the annulus controls).  If present, the whole family is
recomputed with that ratio (same resampling) as a second set of macros (\VcAt...).

ASSERTIONS:  C0 t1d_family's own checks pass;  C1 with every factor = 1 the eight P are t1d_family's bit for bit;
C2 with the factors fixed at the point values the every-cell expectation is \QaDSrPcCellExp;  C3 the T2 ratio and its
interval rebuild \QdBfourCenRatio/Lo/Hi;  C4 scaled P never below the unscaled P of the same reading.
    python3 r3_c1_r40.py [--drive N]
"""
import csv
import json
import math
import os
import sys

import numpy as np
from scipy.special import gammainc

HERE = os.path.dirname(os.path.abspath(__file__))
CHAIN = os.environ.get('T1_CHAIN', HERE)
ROUND = 4030
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else None
SEED = 4030
B4 = os.path.join(CHAIN, 'r39inputs', 'T2', 'delivered', 't2_b4_sgnm.csv')
ABOVE = os.path.join(CHAIN, 'r40inputs', 'R1', 'pc_above_trigger.csv')
FAIL, M = [], {}


def ck(label, ok, detail=''):
    print('  %-78s %s  %s' % (label[:78], 'PASS' if ok else 'FAIL', detail), flush=True)
    if not ok:
        FAIL.append(label.split()[0])


def m(k, v, meaning=''):
    assert k.startswith('Vc') and k.isalpha() and k not in M, k
    M[k] = (v, meaning)


def pfm(p):
    return ('%.2g' % p) if p < 0.1 else ('%.2f' % p)


# ------------------------------------------------------------------ t1d_family's computation, executed
src0 = open(os.path.join(CHAIN, 't1d_family_r39.py')).read()
stop = '# ------------------------------------------------------------------ macros + table rows'
src = src0[:src0.index(stop)]
for a, b in (("json.dump(DUMP, open(os.path.join(HERE, 'at_star_record_r39.json'), 'w'), indent=0, default=float)",
              "pass  # r3_c1: no record dump"),
             ("if DRIVE is not None:\n    print('drive %d did not fire' % DRIVE)\n    sys.exit(0)", "pass")):
    assert src.count(a) == 1, a[:60]
    src = src.replace(a, b)
NS = {'__file__': os.path.join(CHAIN, 't1d_family_r39.py'), '__name__': 't1d_r3c1'}
_argv, _so, _cwd = sys.argv, sys.stdout, os.getcwd()
sys.argv = ['t1d_family_r39.py']
sys.stdout = open(os.devnull, 'w')
os.environ['T1_CHAIN'] = CHAIN
os.environ['T1_OUT'] = os.environ.get('T1_OUT', CHAIN)
try:
    exec(compile(src, 't1d_r3c1', 'exec'), NS)
    ok0 = not NS['FAIL']
except SystemExit:
    ok0 = False
finally:
    sys.argv, sys.stdout = _argv, _so
    os.chdir(_cwd)
ck('C0 t1d_family_r39\'s own checks pass (executed)', ok0)
CR, CE, DB, J = NS['CR'], NS['CE'], NS['DB'], NS['J']
D, FAM, NEAR, META = NS['D'], NS['FAM'], NS['NEAR'], NS['META']


def TV(name):
    import re as _re
    pat = _re.compile(r'\\(?:new|renew|provide)command\{\\%s\}\{((?:[^{}]|\{[^{}]*\})*)\}' % name)
    vals = []
    nd = os.path.join(CHAIN, 'numbers')
    for f in sorted(os.listdir(nd)):
        if f.startswith('survey_numbers') and f.endswith('.tex') and '_drive' not in f and 'round403' not in f:
            vals += [v.split('%')[0] for v in pat.findall(open(os.path.join(nd, f), errors='ignore').read()) if v]
    assert len(set(vals)) == 1, (name, vals)
    return vals[0]


# ------------------------------------------------------------------ the phase-centre ratio and its resampled distribution
def pc_blocks(path, cols):
    by = {}
    for r in csv.DictReader(open(path)):
        if r.get('array', '7m') != '7m':
            continue
        a = by.setdefault(r['eb'], np.zeros(4))
        a += [float(r[c]) for c in cols]
    return np.array([by[k] for k in sorted(by)]), sorted(by)


def pc_draws(a, n, seed):
    ratio = (a[:, 0].sum() / a[:, 1].sum()) / (a[:, 2].sum() / a[:, 3].sum())
    g = np.random.default_rng(seed)
    pk = g.integers(0, len(a), size=(n, len(a)))
    bt = (a[:, 0][pk].sum(1) / a[:, 1][pk].sum(1)) / (a[:, 2][pk].sum(1) / a[:, 3][pk].sum(1))
    return float(ratio), bt


B4A, B4EB = pc_blocks(B4, ('cen_45', 'cen_n', 'probe_45', 'n_probe'))
_r, _bt = pc_draws(B4A, 100000, 3921)
ck('C3 the T2 phase-centre ratio and its 95 per cent interval rebuild \\QdBfourCenRatio/Lo/Hi',
   '%.2f' % _r == TV('QdBfourCenRatio') and '%.2f' % np.percentile(_bt, 2.5) == TV('QdBfourCenLo')
   and '%.2f' % np.percentile(_bt, 97.5) == TV('QdBfourCenHi'),
   '%.3f (%.3f-%.3f), %d blocks' % (_r, np.percentile(_bt, 2.5), np.percentile(_bt, 97.5), len(B4A)))


# ------------------------------------------------------------------ one reading, scaled per simulation
def reading_parts(key):
    """rd, bv, per-block array list, counts (whole-beam readings) for a family key."""
    rule, field, mask = [s.strip() for s in key.split('|')]
    mk = mask.replace(' ', '_')
    if field == 'whole beam':
        d = D['whole|' + mk]
        rd, blk_eb, c = d['rd'], d['blk_eb'], d['counts']
    else:
        rsf = 'chance_resample_r30_fieldnarrow.json' if mk == 'with_SO' else \
            'chance_resample_r30_fieldnarrow_masknoso.json'
        rd0 = D['narrow|' + mk]['rd']
        rd, _W, blk_eb = DB.subset_reading(CE, J(rsf), NS['rs_use'](False), D['narrow|' + mk]['largest']['obs'], None)
        assert np.array_equal(rd.boot, rd0.boot)
        c = None
    bv, boot = CR.production_bv(rd)
    assert np.array_equal(boot, rd.boot)
    arr = np.array([META[e]['array'] for e in blk_eb])
    return rule, mk, rd, bv, arr, c


def scaled_family(f7, f12, seed_pick=None):
    f7_, f12_ = f7, f12
    """f7, f12: arrays (NBOOT,) or scalars: the factor applied to 7 m and 12 m blocks in each simulation.
    The production picks (rd.seed) are replayed so that with f = 1 every P is t1d_family's exactly."""
    out = {}
    for key in FAM:
        rule, mk, rd, bv, arr, c = PARTS[key]
        g = np.random.default_rng(rd.seed)
        # replay production_bv's draws to reach its pick/real (same generator state)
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
        f7 = f7_(rd.NBOOT) if callable(f7_) else f7_
        f12 = f12_(rd.NBOOT) if callable(f12_) else f12_
        is7 = (arr == '7m')[pick]
        den = rd.NW[pick].sum(axis=1)
        s7 = np.where(is7, v, 0.0).sum(axis=1)
        s12 = np.where(is7, 0.0, v).sum(axis=1)
        assert np.allclose((s7 + s12) / den * rd.N_REF, rd.boot, rtol=1e-12, atol=0)
        lamL = (s7 * f7 + s12 * f12) / den * rd.N_REF
        et, ec = CR.block_points(rd)
        f7m = float(np.mean(f7))
        f12m = float(np.mean(f12))
        ec_f = float(ec[arr == '7m'].sum() * f7m + ec[arr != '7m'].sum() * f12m)
        if rule == 'largest':
            obs = rd.N_OBS
            lam, ex = lamL, ec_f
        else:
            e7, e12 = float(et[arr == '7m'].sum()), float(et[arr != '7m'].sum())
            et_sim = e7 * f7 + e12 * f12
            rng = np.random.default_rng(3640)          # cell_rules.rules: any cell first, then every cell
            for nm, nx_key, obs_key in (('any', 'ctrl_win_extra', 'star_win_extra'),
                                        ('every', 'ctrl_sec', 'star_sec')):
                xs = rng.binomial(c['ctrl_exc'], c[nx_key] / float(c['ctrl_exc']), rd.NBOOT) / float(c['ctrl_exc'])
                if rule.startswith(nm):
                    break
            obs = c['star_largest'] + c[obs_key]
            lam = lamL + et_sim * xs
            ex = ec_f + (e7 * f7m + e12 * f12m) * c[nx_key] / float(c['ctrl_exc'])
        pt = gammainc(obs, lam)
        out[key] = dict(obs=int(obs), exp=float(ex), p=float(pt.mean()), se=float(CR.batch_se(rd, pt)))
    return out


PARTS = {k: reading_parts(k) for k in FAM}
NB = max(PARTS[k][2].NBOOT for k in FAM)
print('    NBOOT per reading: %s' % sorted({PARTS[k][2].NBOOT for k in FAM}))

U = scaled_family(1.0, 1.0)
ck('C1 with every factor = 1 the eight P are t1d_family_r39\'s (to rounding of the summation order)',
   all(abs(U[k]['p'] - FAM[k]['p']) < 1e-12 and U[k]['obs'] == FAM[k]['obs'] for k in FAM),
   '; '.join('%.4f/%.4f' % (U[k]['p'], FAM[k]['p']) for k in FAM))
PC7 = float(TV('QdBfourCenRatio'))
R12 = float(NEAR['12m']['ratio'])
FX = scaled_family(PC7, R12)
ck('C2 factors fixed at the point values: every-cell expectation = \\QaDSrPcCellExp',
   '%.1f' % FX['every cell | whole beam | with SO']['exp'] == TV('QaDSrPcCellExp'),
   '%.2f vs %s' % (FX['every cell | whole beam | with SO']['exp'], TV('QaDSrPcCellExp')))

# the resampled factor: one draw per simulation from the block-resampled distribution
_r7, F7 = pc_draws(B4A, NB, SEED + 1)
F7f = lambda n: F7[:n]  # noqa: E731  (the same draws, first n, for every reading)
_keep12 = [r['key'] for r in NS['ROWS'] if not r['reext'] and r['array'] == '12m']
# 12 m stars' own ratio, block-resampled (variant)
_ws = [NS['LAD'][k] for k in _keep12]
_by = {}
for w in _ws:
    a = _by.setdefault(w['eb'], np.zeros(4))
    a += [NS['nband'](w, 'star'), 1.0, NS['nband'](w, 'ctrl'), w['n_ctrl']]
_a12 = np.array([_by[k] for k in sorted(_by)])
_r12b, F12 = pc_draws(_a12, NB, SEED + 2)
ck('C3b the 12 m stars\' own ratio rebuilt from its windows', abs(_r12b - R12) < 1e-9, '%.4f vs %.4f' % (_r12b, R12))
if DRIVE == 1:
    F7 = np.full(NB, 0.5)   # a factor below 1 must make C4 fire
F12f = lambda n: F12[:n]  # noqa: E731
SC = scaled_family(F7f, R12)
SC12 = scaled_family(F7f, F12f)
ck('C4 the scaled P never fall below the unscaled P of the same reading',
   all(SC[k]['p'] >= FAM[k]['p'] for k in FAM), '; '.join('%.4f' % SC[k]['p'] for k in FAM))


def summarise(fam):
    k = min(fam, key=lambda x: fam[x]['p'])
    return dict(min_reading=k, min_p=fam[k]['p'], bonferroni=min(1.0, 8 * fam[k]['p']))


REC = dict(unscaled=FAM, fixed_point=FX, resampled=SC, resampled_12m_too=SC12,
           summary=dict(unscaled=summarise(FAM), fixed_point=summarise(FX), resampled=summarise(SC),
                        resampled_12m_too=summarise(SC12)),
           pc7=dict(point=PC7, draws_mean=float(F7.mean()), lo95=float(np.percentile(F7, 2.5)),
                    hi95=float(np.percentile(F7, 97.5)), n_blocks=len(B4A), blocks=B4EB),
           r12=dict(point=R12, lo95=float(np.percentile(F12, 2.5)), hi95=float(np.percentile(F12, 97.5))))
for k in FAM:
    print('    %-40s %3d | unscaled %5.2f P %.4f | fixed 1.23 %5.2f P %.4f | resampled %5.2f P %.4f | +12m %.4f'
          % (k, FAM[k]['obs'], FAM[k]['exp'], FAM[k]['p'], FX[k]['exp'], FX[k]['p'], SC[k]['exp'], SC[k]['p'],
             SC12[k]['p']))
for nm, s in REC['summary'].items():
    print('    %-18s min P %.4f (%s) x8 = %.3f' % (nm, s['min_p'], s['min_reading'], s['bonferroni']))

# ------------------------------------------------------------------ optional: R1's ratio above the trigger
AT = None
# r40-I pass 2b: R1's final test (r40inputs_R1/pc_test.json, pc_r40.py round 4011): the primary near-centre / annulus
#   ratio at T >= 5 in the pre-stated star-free 7 m fields and its block-bootstrap draws (primary.draws_cen.n_ge5).
#   One draw per simulation, resampled from those draws (seed SEED + 3), exactly as the below-trigger ratio is used.
PCJ = os.path.join(CHAIN, 'r40inputs_R1', 'pc_test.json')
if os.path.exists(PCJ) and not os.path.exists(ABOVE):
    _pj = json.load(open(PCJ))['primary']
    _dr = np.array(_pj['draws_cen']['n_ge5'], float)
    _ra = float(_pj['ratio']['cen']['n_ge5'])
    ck('C5 the above-trigger draws are R1\'s primary T>=5 bootstrap (median within 10 per cent of the point ratio)',
       len(_dr) >= 1000 and abs(np.median(_dr) / _ra - 1) < 0.10, '%d draws, median %.3f, point %.3f' % (len(_dr), np.median(_dr), _ra))
    FA = np.random.default_rng(SEED + 3).choice(_dr, NB)
    AT = scaled_family(lambda n: FA[:n], R12)
    REC['above_trigger'] = dict(ratio=_ra, lo95=float(np.percentile(_dr, 2.5)), hi95=float(np.percentile(_dr, 97.5)),
                                n_blocks=int(_pj['n_blocks']), family=AT, summary=summarise(AT), source='pc_test.json')
    print('    above-trigger ratio %.2f (%.2f-%.2f, %d blocks): min P %.4f x8 %.3f'
          % (_ra, REC['above_trigger']['lo95'], REC['above_trigger']['hi95'], _pj['n_blocks'], summarise(AT)['min_p'],
             summarise(AT)['bonferroni']))
if os.path.exists(ABOVE):
    AA, AEB = pc_blocks(ABOVE, ('cen_events', 'cen_npos', 'ctrl_events', 'ctrl_npos'))
    _ra, FA = pc_draws(AA, NB, SEED + 3)
    AT = scaled_family(lambda n: FA[:n], R12)
    REC['above_trigger'] = dict(ratio=_ra, lo95=float(np.percentile(FA, 2.5)), hi95=float(np.percentile(FA, 97.5)),
                                n_blocks=len(AA), family=AT, summary=summarise(AT))
    print('    above-trigger ratio %.2f (%.2f-%.2f, %d blocks): min P %.4f x8 %.3f'
          % (_ra, REC['above_trigger']['lo95'], REC['above_trigger']['hi95'], len(AA), summarise(AT)['min_p'],
             summarise(AT)['bonferroni']))

# ------------------------------------------------------------------ r41-K2 (Claude 6/7 + ChatGPT): the STAR-FREE factor
# The primary scaling of the 7 m expectation is now the near-centre / annulus-control ratio below the trigger
# (4 <= T < 5) measured in the pre-stated star-free 7 m fields (R1's phase-centre test, primary set: 31 blocks, 35
# windows, continuum at the phase centre <= 20 mJy; \WaPcSub 1.25, 95 per cent 1.18-1.34).  It is measured at
# positions that are not stars, so it cannot absorb a genuine excess at the stars.  Its uncertainty is carried as the
# in-star-field ratio's was: R1's block bootstrap (blocks drawn with replacement, 5,000 draws, seed 4010 -- rebuilt here
# draw for draw, as r1fill_r40.py F9 does; C6 checks the T >= 5 draws equal R1's deposited ones), one draw per
# simulation (seed SEED + 4).  12 m windows keep the stars' own 12 m ratio, as before.
_PJ = json.load(open(PCJ))
_PW = [w for w in _PJ['windows'] if w['primary'] and abs(w['cont_mJy']) <= 20.0]
_BL = sorted({w['eb'] for w in _PW})
_BY = {b: [w for w in _PW if w['eb'] == b] for b in _BL}


def _sf_rat(sel, k):
    rc = sum(w['ctrl_' + k] for w in sel) / max(sum(w['ctrl_n_pos'] for w in sel), 1)
    rg = sum(w['cen_' + k] for w in sel) / max(sum(w['cen_n_pos'] for w in sel), 1)
    return rg / rc if rc > 0 else float('nan')


_rng = np.random.default_rng(4010)
_D45, _D5 = [], []
for _ in range(5000):
    _pk = _rng.integers(0, len(_BL), len(_BL))
    _sel = [w for i in _pk for w in _BY[_BL[i]]]
    _D45.append(_sf_rat(_sel, 'n_45'))
    _D5.append(_sf_rat(_sel, 'n_ge5'))
    _sf_rat(_sel, 'n_ge5.25')      # r1fill's third band (no draws of the generator are consumed by it)
_D45, _D5 = np.array(_D45), np.array(_D5)
SF0 = _sf_rat(_PW, 'n_45')
ck('C6 the star-free bootstrap is R1\'s: %d blocks, T >= 5 draws equal primary.draws_cen.n_ge5 value for value; '
   'point 4 <= T < 5 ratio = pc_test.json' % len(_BL),
   len(_BL) == _PJ['primary']['n_blocks'] and np.allclose(_D5, np.array(_PJ['primary']['draws_cen']['n_ge5'], float),
                                                         equal_nan=True, rtol=1e-12)
   and abs(SF0 - _PJ['primary']['ratio']['cen']['n_45']) < 1e-9, 'point %.4f, %d draws' % (SF0, len(_D45)))
FSF = np.random.default_rng(SEED + 4).choice(_D45[np.isfinite(_D45)], NB)
SFS = scaled_family(lambda n: FSF[:n], R12)
SFX = scaled_family(SF0, R12)
ck('C7 star-free scaled P never fall below the unscaled P', all(SFS[k]['p'] >= FAM[k]['p'] for k in FAM),
   '; '.join('%.4f' % SFS[k]['p'] for k in FAM))
_at = np.array(_PJ['primary']['draws_cen']['n_ge5'], float)
_at = _at[np.isfinite(_at)]
REC['star_free'] = dict(
    ratio=SF0, lo95=float(np.percentile(_D45, 2.5)), hi95=float(np.percentile(_D45, 97.5)),
    lo68=float(np.percentile(_D45, 16)), hi68=float(np.percentile(_D45, 84)), n_blocks=len(_BL),
    n_windows=len(_PW), family=SFS, summary=summarise(SFS), fixed_point=SFX, summary_fixed=summarise(SFX),
    # Claude 7: how often the above-trigger star-free ratio falls below the in-star-field factor, the star-free
    # below-trigger factor and 1 (R1's 5,000 block-bootstrap draws)
    above_trigger_frac_below=dict(pc7=float((_at < PC7).mean()), star_free=float((_at < SF0).mean()),
                                  one=float((_at < 1.0).mean()), n_draws=int(_at.size)))
for k in FAM:
    print('    star-free %-40s exp %5.2f P %.4f (fixed %.4f)' % (k, SFS[k]['exp'], SFS[k]['p'], SFX[k]['p']))
print('    star-free ratio %.3f (%.2f-%.2f): min P %.4f x8 %.3f | above-trigger draws below 1.23 %.3f, below %.2f %.3f, '
      'below 1 %.3f' % (SF0, REC['star_free']['lo95'], REC['star_free']['hi95'], summarise(SFS)['min_p'],
                        summarise(SFS)['bonferroni'], REC['star_free']['above_trigger_frac_below']['pc7'], SF0,
                        REC['star_free']['above_trigger_frac_below']['star_free'],
                        REC['star_free']['above_trigger_frac_below']['one']))

if FAIL:
    print('FAILED: %s' % FAIL)
    sys.exit(1)
if DRIVE is not None:
    print('drive %d did not fire' % DRIVE)
    sys.exit(0)

# ------------------------------------------------------------------ macros
TAG = {'largest | whole beam | with SO': 'Lrg', 'largest | whole beam | without SO': 'LrgNoSO',
       'largest | nearest field | with SO': 'Nar', 'largest | nearest field | without SO': 'NarNoSO',
       'any cell | whole beam | with SO': 'Win', 'any cell | whole beam | without SO': 'WinNoSO',
       'every cell | whole beam | with SO': 'Cell', 'every cell | whole beam | without SO': 'CellNoSO'}
for k in FAM:
    t = TAG[k]
    m('VcPc%sExp' % t, '%.1f' % SC[k]['exp'], '%s, 7 m scaled by the resampled phase-centre ratio: expected' % k)
    m('VcPc%sP' % t, pfm(SC[k]['p']), '... P (ratio drawn afresh in every simulation)')
S = REC['summary']
m('VcPcMinP', pfm(S['resampled']['min_p']), 'family of eight, phase-centre scaled: smallest P (%s)'
  % S['resampled']['min_reading'])
m('VcPcMinPThree', '%.3g' % S['resampled']['min_p'], 'the same smallest P to three figures (so that x 8 is visible)')
m('VcPcBonfThree', '%.3g' % S['resampled']['bonferroni'], 'smallest P x 8 to three figures')
m('VcPcBonf', pfm(S['resampled']['bonferroni']), 'family of eight, phase-centre scaled: smallest P x 8')
m('VcPcFixBonf', pfm(S['fixed_point']['bonferroni']), '... with the ratio fixed at its point value')
m('VcPcTwlBonf', pfm(S['resampled_12m_too']['bonferroni']), '... with the 12 m ratio also resampled')
m('VcUnBonf', pfm(S['unscaled']['bonferroni']), 'family of eight, unscaled: smallest P x 8 (= \\QaDFamBonf)')
m('VcPcRatio', '%.2f' % PC7, 'the 7 m phase-centre ratio (point)')
m('VcPcRatioLo', '%.2f' % REC['pc7']['lo95'], '... 2.5 per cent point of the distribution drawn')
m('VcPcRatioHi', '%.2f' % REC['pc7']['hi95'], '... 97.5 per cent point')
if AT is not None:
    A = REC['above_trigger']
    m('VcAtRatio', '%.2f' % A['ratio'], 'phase-centre ratio measured above the trigger (R1)')
    m('VcAtRatioLo', '%.2f' % A['lo95'], '... 2.5 per cent')
    m('VcAtRatioHi', '%.2f' % A['hi95'], '... 97.5 per cent')
    m('VcAtMinP', pfm(A['summary']['min_p']), 'family of eight scaled by the above-trigger ratio: smallest P')
    m('VcAtBonf', pfm(A['summary']['bonferroni']), '... x 8')
    m('VcAtMinPThree', '%.3g' % A['summary']['min_p'], '... smallest P to three figures')
    m('VcAtBonfThree', '%.3g' % A['summary']['bonferroni'], '... x 8 to three figures')
    m('VcAtNBlk', '%d' % A['n_blocks'], 'blocks of the above-trigger test (primary)')
os.makedirs(os.path.join(HERE, 'numbers'), exist_ok=True)
with open(os.path.join(HERE, 'numbers/survey_numbers_round4030.tex'), 'w') as fh:
    fh.write('%% GENERATED by r3_c1_r40.py (round %d) -- do not hand-edit.\n' % ROUND)
    for k in sorted(M):
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, M[k][0], M[k][1]))
json.dump(dict(generated_by='r3_c1_r40.py', round=ROUND, macros={k: dict(value=v, meaning=mm) for k, (v, mm) in M.items()},
               **REC), open(os.path.join(HERE, 'r3_c1_r40.json'), 'w'), indent=1, default=float)
print('r3_c1_r40: %d macros' % len(M))
