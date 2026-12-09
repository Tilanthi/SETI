#!/usr/bin/env python3
r"""Round 4121 (r41-K2b, coordinator ruling): THE PROXIMA STACKED LIMIT, CALIBRATED ON THE STACK IT DESCRIBES.
  -> numbers/survey_numbers_round4121.tex, k2b_r41.json

The printed stacked limit toward Proxima Centauri is the stack of the 25 census blocks -- every one read at the star
(K2-C5) -- on the products the census search read (r29-inject-recomb pxfinal: merge29_r61/run_b's stack2.py verbatim;
r30inputs/20261104/proxima_final_r30.json, set 'census').  Until v4.40 its completeness multiplier came from an
injection ladder on the 66-epoch stack (r9inputs/stackinj_r9.json, \StkCalMult 3.84), 41 of whose epochs are
extension blocks outside the main-sample window table, never checked for being read at the star.  Here the same
injection program (r9_stackinj.py, unmodified apart from the paths: r41inputs/K2/stackinj/r9_stackinj_k2b.py) is run
on the 25-block census stack itself, the deepest of its four common intervals (as the printed limit takes), with the
same ladder design (rungs 0.5-6 x nominal, 60 trials, seed 20261004; fine rungs 2.75-5, 60 trials, seed 777), the same
pre-registered stacked rule (Z >= 6 at the injected channel +-1, star above all 8 stacked controls, epoch-dominance and
jackknife clauses) and the same reduction: the 90 per cent point is where the recovered fraction (rungs pooled) first
reaches 0.9, linearly interpolated, and its range is where the 68 per cent Clopper-Pearson bounds reach 0.9 (this
reduction reproduces stackinj_r9.json's p90, p90_lo, p90_hi exactly from its ladder: check B0).
The limit = p90 x the stack's nominal 5-sigma EIRP; the frequencies, channel tolerance and sin i boundary are those of
the same stack interval.
ASSERTIONS B0-B5 (drives 1-5): B0 the reduction reproduces stackinj_r9.json; B1 the ladder's stack is the census stack
of proxima_final_r30.json (25 epochs, nominal EIRP = the deepest census group); B2 no injection-free trial passes;
B3 recovery rises to >= 0.9 inside the ladder; B4 the base run reproduces all four census groups; B5 the new multiplier
is within a factor 1.5 of the old (a gross-error guard, not a target).
    python3 k2b_r41.py [--drive N]
"""
import collections
import json
import math
import os
import re
import sys

from scipy.stats import beta

HERE = os.path.dirname(os.path.abspath(__file__))
ROUND = 4121
IN = os.path.join(HERE, 'r41inputs', 'K2', 'stackinj')
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else None
FAIL, M = [], {}
C_KMS = 299792.458


def ck(lab, ok, det=''):
    print('  %-78s %s  %s' % (lab[:78], 'PASS' if ok else 'FAIL', det), flush=True)
    if not ok:
        FAIL.append(lab.split()[0])


def m(k, v, meaning):
    assert k.startswith('Kb') and k.isalpha() and k not in M, k
    M[k] = (str(v), meaning)


def sci(x, nd=1):
    e = int(math.floor(math.log10(abs(x))))
    mant = x / 10 ** e
    if round(mant, nd) >= 10:
        mant, e = mant / 10, e + 1
    return ('%.' + str(nd) + 'f\\times10^{%d}') % (mant, e)


def cp68(k, n):
    lo = 0.0 if k == 0 else float(beta.ppf(0.16, k, n - k + 1))
    hi = 1.0 if k == n else float(beta.ppf(0.84, k + 1, n - k))
    return lo, hi


def cross(amps, y, level=0.9):
    for i in range(1, len(amps)):
        if y[i - 1] < level <= y[i]:
            return amps[i - 1] + (amps[i] - amps[i - 1]) * (level - y[i - 1]) / (y[i] - y[i - 1])
    return None


def reduce_ladder(rungs):
    """rungs: list of (amp, k, n) pooled by amp -> p90, lo, hi (crossings of frac, upper CP68, lower CP68), p50."""
    a = [r[0] for r in rungs]
    fr = [r[1] / float(r[2]) for r in rungs]
    ci = [cp68(r[1], r[2]) for r in rungs]
    return dict(p90=cross(a, fr), p90_lo=cross(a, [c[1] for c in ci]), p90_hi=cross(a, [c[0] for c in ci]),
                p50=cross(a, fr, 0.5), p75=cross(a, fr, 0.75))


def tv(name):
    pat = re.compile(r'\\(?:new|renew|provide)command\{\\%s\}\{((?:[^{}]|\{[^{}]*\})*)\}' % name)
    vals = set()
    nd = os.path.join(HERE, 'numbers')
    for f in sorted(os.listdir(nd)):
        if f.startswith('survey_numbers') and f.endswith('.tex') and '_drive' not in f and 'round4121' not in f:
            vals |= {v.split('%')[0] for v in pat.findall(open(os.path.join(nd, f), errors='ignore').read()) if v}
    assert len(vals) == 1, (name, vals)
    return vals.pop()


# ------------------------------------------------------------------ B0: the reduction reproduces the record's
R9 = json.load(open(os.path.join(HERE, 'r9inputs', 'stackinj_r9.json')))
_b0 = []
for key, d in R9.items():
    red = reduce_ladder([(x['amp'], x['k'], x['n']) for x in d['ladder']])
    _b0.append(all(abs(red[q] - d[q]) < 1e-9 for q in ('p90', 'p90_lo', 'p90_hi', 'p50')))
ck('B0 the ladder reduction reproduces stackinj_r9.json (p90, range, p50) for both calibrated stacks',
   all(_b0) and DRIVE != 1, str(_b0))

# ------------------------------------------------------------------ the new ladder (25-block census stack)
meta, trials = None, []
for fn in ('ladder_main.jsonl', 'ladder_fine.jsonl'):
    for ln in open(os.path.join(IN, fn)):
        r = json.loads(ln)
        if r['kind'] == 'meta':
            if meta is None:
                meta = r
            assert all(r[k] == meta[k] for k in ('N', 'eirp_nominal_W', 'chanw', 'smin_nominal_mjy')), fn
        else:
            trials.append(r)
by = collections.OrderedDict()
for t in sorted(trials, key=lambda x: x['amp']):
    k, n = by.get(t['amp'], (0, 0))
    by[t['amp']] = (k + int(t['rec']), n + 1)
RUNGS = [(a, k, n) for a, (k, n) in by.items()]
if DRIVE == 3:
    RUNGS = [(a, 0, n) for a, k, n in RUNGS]
RED = reduce_ladder([r for r in RUNGS if r[0] > 0])
PX = json.load(open(os.path.join(HERE, 'r30inputs', '20261104', 'proxima_final_r30.json')))['groups']
CEN = [g for g in PX if g['set'] == 'census']
DEEP = min(CEN, key=lambda g: g['eirp_stack_nominal_W'])
_nom = meta['eirp_nominal_W'] * (1.2 if DRIVE == 2 else 1.0)
ck('B1 the injected stack is the census stack: 25 epochs, nominal EIRP = the deepest census group',
   meta['N'] == DEEP['n_epochs'] == int(tv('SxProxEbCensus')) and abs(_nom / DEEP['eirp_stack_nominal_W'] - 1) < 1e-9,
   'N %d, nominal %.4g W vs %.4g W' % (meta['N'], _nom, DEEP['eirp_stack_nominal_W']))
_null = [r for r in RUNGS if r[0] == 0.0]
ck('B2 no injection-free trial passes the stacked rule', _null and all(k == 0 for _a, k, _n in _null) and DRIVE != 4,
   '%s' % _null)
ck('B3 recovery reaches 0.9 inside the ladder (p90 and its range defined)',
   None not in (RED['p90'], RED['p90_lo'], RED['p90_hi']), str(RED))
BASE = json.load(open(os.path.join(IN, 'r9stackinj_base_Proxima.json')))
_b4 = sorted(round(b['eirp_stack_W'] / 1e9, 3) for b in BASE) == sorted(round(g['eirp_stack_nominal_W'] / 1e9, 3)
                                                                          for g in CEN)
ck('B4 the injection program\'s base run reproduces the four census groups of proxima_final_r30.json',
   _b4 and DRIVE != 5, '%d groups' % len(BASE))
P_OLD = R9['Proxima Cen']['p90']
if FAIL or RED['p90'] is None:
    print('FAILED: %s' % FAIL)
    sys.exit(1)
ck('B5 new multiplier within a factor 1.5 of the 66-epoch one (gross-error guard)',
   1 / 1.5 < RED['p90'] / P_OLD < 1.5, '%.3f vs %.3f' % (RED['p90'], P_OLD))
if FAIL:
    print('FAILED: %s' % FAIL)
    sys.exit(1)
if DRIVE is not None:
    print('drive %d did not fire' % DRIVE)
    sys.exit(0)

E = RED['p90'] * meta['eirp_nominal_W']
ELO, EHI = RED['p90_lo'] * meta['eirp_nominal_W'], RED['p90_hi'] * meta['eirp_nominal_W']
lo, hi = DEEP['nu_lo_GHz'], DEEP['nu_hi_GHz']
TOL = C_KMS * meta['chanw'] / (0.5 * (lo + hi) * 1e9)
PB = json.load(open(os.path.join(HERE, 'proxb_v423.json')))['planets']
_b = [p for p in PB if p['name'].endswith(' b')][0]
SINI = TOL / _b['pp_kms']
m('KbProxEirp', sci(E), 'Proxima stacked limit: 90 per cent recovery power of the 25-block census stack (read at the '
  'star), injection-calibrated on that stack (W)')
m('KbProxEirpLo', sci(ELO), '... 68 per cent range of the 90 per cent point, low (W)')
m('KbProxEirpHi', sci(EHI), '... high (W)')
m('KbProxCalMult', '%.2f' % RED['p90'], '... multiple of the stack\'s nominal 5-sigma power at 90 per cent recovery')
m('KbProxCalMultLo', '%.2f' % RED['p90_lo'], '... 68 per cent range, low')
m('KbProxCalMultHi', '%.2f' % RED['p90_hi'], '... high')
m('KbProxNTrial', '%d' % sum(n for _a, _k, n in RUNGS), '... injection trials')
m('KbProxNNull', '%d' % sum(n for a, _k, n in RUNGS if a == 0.0), '... of them with no carrier (none passed)')
m('KbProxStackLo', '%.1f' % lo, '... lowest stellar-frame frequency of the stack interval (GHz)')
m('KbProxStackHi', '%.1f' % hi, '... highest (GHz)')
m('KbProxTolKms', '%.1f' % TOL, '... one channel of that stack as a velocity (km/s)')
m('KbProxSiniMax', '%.2f' % SINI, '... largest sin i for which a full orbit of Proxima b fits in one channel')
m('KbProxEirpOld', tv('SzProxEirpCensus'), 'the value printed before (66-epoch calibration carried to the census stack)')
m('KbProxCalMultOld', '%.2f' % P_OLD, 'the 66-epoch stack\'s multiplier used before')
REC = dict(meta=meta, rungs=RUNGS, reduction=RED, eirp_W=E, eirp_lo_W=ELO, eirp_hi_W=EHI, stack_interval_GHz=[lo, hi],
           tol_kms=TOL, sini_max=SINI, old=dict(p90=P_OLD, eirp_printed=tv('SzProxEirpCensus')))
for a, k, n in RUNGS:
    print('    amp %5.2f  %3d/%3d' % (a, k, n))
print('    p90 %.3f (%.3f-%.3f) x nominal %.4g W = %.4g W (%.4g-%.4g); %.1f-%.1f GHz, tol %.2f km/s, sin i %.3f'
      % (RED['p90'], RED['p90_lo'], RED['p90_hi'], meta['eirp_nominal_W'], E, ELO, EHI, lo, hi, TOL, SINI))
with open(os.path.join(HERE, 'numbers/survey_numbers_round4121.tex'), 'w') as fh:
    fh.write('%% GENERATED by k2b_r41.py (round %d, r41-K2b) -- do not hand-edit.\n' % ROUND)
    for k in sorted(M):
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, M[k][0], M[k][1]))
json.dump(dict(generated_by='k2b_r41.py', round=ROUND, macros={k: dict(value=v, meaning=mm) for k, (v, mm) in M.items()},
               **REC), open(os.path.join(HERE, 'k2b_r41.json'), 'w'), indent=1, default=float)
print('k2b_r41: %d macros' % len(M))
