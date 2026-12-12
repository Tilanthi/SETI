#!/usr/bin/env python3
r"""dsign_cov_r39.py -- round 3984 (r39-I, macro prefix \Xe): the coverage of the LIMITS on the D-SIGN window basis.

make_fig_completeness_map.py (round 135) maps, for every frequency cell, how many systems have a limit at or below an
EIRP (its \CovUnionAtRef: the bandwidth with any system limited at <= 1e15 W; \CovNMaxFull: the most systems any
frequency reaches at unlimited power).  Its windows are the limit-eligible Class A windows with their published limits.
Under decision D-SIGN a window's limit is its D-SIGN limit (published x the factor of dsign_r39.py: re-extracted =
noise ratio, 0.5 <= R < 0.9 = 1/R) and excluded windows carry none.  This program runs THE SAME grid arithmetic
(copied from make_fig_completeness_map.py: 20 MHz cells, 40 cells per decade, the deepest window per system and cell)
on both bases: V1 on the published basis it reproduces \CovUnionAtRef and \CovNMaxFull exactly; then it writes the
D-SIGN values.  The repeat coverage of the observations (\CvConf*, \ZcNoRepSys, \CvUnionA) is a property of what ALMA
observed; on the windows read at the star it is recomputed below (V4, \XeDnuAtStar, \XeConf*, \XeNoRepLim).  --drive 1 triples the reference power (V1 must fail).
"""
import csv
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import adopted_e90 as _ae  # noqa: E402
import dsign_r39 as DS  # noqa: E402

DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else 0
OUT = os.path.join(HERE, 'numbers/survey_numbers_round3984.tex')
EIRP_REF = 1.0e15 * (3.0 if DRIVE == 1 else 1.0)
DNU = 0.02


def texval(n):
    return _ae._texval(n, HERE)


ALL = list(csv.DictReader(open(os.path.join(HERE, 'per_target_results_v3.99.csv'))))
E90 = _ae.per_window(ALL, HERE)
ROWS = [r for r in ALL if r['search_class'] == 'A' and _ae.limit_eligible(r, HERE)]
def grid(win):
    nu_lo = DNU * math.floor(min(w[0] for w in win) / DNU) - 2.0
    nu_hi = DNU * math.ceil(max(w[1] for w in win) / DNU) + 2.0
    NU = np.arange(nu_lo, nu_hi + DNU, DNU)
    e_lo = 10 ** math.floor(math.log10(min(w[2] for w in win)))
    e_hi = 10 ** math.ceil(math.log10(max(w[2] for w in win)))
    EDG = np.logspace(math.log10(e_lo), math.log10(e_hi), int(round(40 * math.log10(e_hi / e_lo))) + 1)
    ECEN = np.sqrt(EDG[:-1] * EDG[1:])
    SYS = sorted({w[3] for w in win})
    BEST = np.full((len(SYS), NU.size), np.inf)
    SIDX = {s: i for i, s in enumerate(SYS)}
    for lo, hi, e, s in win:
        i0, i1 = int(np.searchsorted(NU, lo)), int(np.searchsorted(NU, hi))
        row = BEST[SIDX[s], i0:i1]
        np.minimum(row, e, out=row)
    NSTAR = np.zeros((ECEN.size, NU.size), dtype=np.int16)
    for j, e in enumerate(ECEN):
        NSTAR[j] = (BEST <= e).sum(axis=0)
    jref = int(np.searchsorted(ECEN, EIRP_REF))
    return dict(union_ref=DNU * float((NSTAR[jref] > 0).sum()), nmax_full=int(NSTAR[-1].max()), nsys=len(SYS),
                nmax_ref=int(NSTAR[jref].max()),
                nsys_ref=len({s for _, _, e, s in win if e <= EIRP_REF}))


def win_of(rows, fac):
    out = []
    for r in rows:
        f = fac(r)
        if f is None:
            continue
        a, b = float(r['flo_GHz']), float(r['fhi_GHz'])
        out.append((min(a, b), max(a, b), E90[id(r)] * f, r['system_id']))
    return out


PUB = grid(win_of(ROWS, lambda r: 1.0))
ok1 = ('%.1f' % PUB['union_ref'] == texval('CovUnionAtRef') and str(PUB['nmax_full']) == texval('CovNMaxFull'))
print('  V1 published basis reproduces \\CovUnionAtRef %s / \\CovNMaxFull %s: %.1f / %d  %s'
      % (texval('CovUnionAtRef'), texval('CovNMaxFull'), PUB['union_ref'], PUB['nmax_full'], 'PASS' if ok1 else 'FAIL'))
if not ok1:
    print('FAILED: V1')
    sys.exit(1)
if DRIVE:
    sys.exit(0)
DSG = grid(win_of(ROWS, DS.row_factor))
M = [('XeCovUnionAtRef', '%.1f' % DSG['union_ref'], 'D-SIGN: GHz where some system has a limit <= 1e15 W'),
     ('XeCovNMaxFull', '%d' % DSG['nmax_full'], 'D-SIGN: most systems with a limit at any one frequency (any power)'),
     ('XeCovNSys', '%d' % DSG['nsys'], 'D-SIGN: systems with at least one limit-eligible included window'),
     ('XeCovNSysAtRef', '%d' % DSG['nsys_ref'], 'D-SIGN: systems with some window limited at <= 1e15 W'),
     ('XeCovNMaxAtRef', '%d' % DSG['nmax_ref'], 'D-SIGN: most systems limited at <= 1e15 W at any one frequency')]
# ---- the fine-channel exposure (T3 C3x, c3x_exposure.py's arithmetic) on the windows that enter the search at the star
#      (included: read at or near the star).  V2: all windows reproduce \QeExpTotH / \QeExpMedH / \QeExpMaxH /
#      \QeExpTotGHzH / \QeExpTotGHzHUm.
import collections  # noqa: E402
import statistics  # noqa: E402


def exposure(keep):
    X = DS.exposure(ALL, keep, unmasked=lambda r: _ae.unmasked(r, HERE))
    H = [v['hours'] for v in X.values()]
    allb = {}
    for v in X.values():
        allb.update(v['blocks'])
    return dict(tot='%.0f' % (sum(allb.values()) / 3600.0), med='%.1f' % statistics.median(H), mx='%.0f' % max(H),
                gh='%.0f' % sum(v['ghz_h'] for v in X.values()), ghu='%.0f' % sum(v['ghz_h_um'] for v in X.values()),
                nsys=len(H))


XP = exposure(lambda r: True)
ok2 = [XP['tot'], XP['med'], XP['mx'], XP['gh'], XP['ghu']] == [texval(k) for k in (
    'QeExpTotH', 'QeExpMedH', 'QeExpMaxH', 'QeExpTotGHzH', 'QeExpTotGHzHUm')]
print('  V2 all windows reproduce the T3 exposure macros: %s  %s' % (XP, 'PASS' if ok2 else 'FAIL'))
if not ok2:
    print('FAILED: V2')
    sys.exit(1)
XD = exposure(lambda r: DS.row_factor(r) is not None)
M += [('XeExpTotH', XD['tot'], 'D-SIGN: fine-channel on-source hours in the search at the star, distinct blocks'),
      ('XeExpMedH', XD['med'], 'D-SIGN: median per system'), ('XeExpMaxH', XD['mx'], 'D-SIGN: largest system'),
      ('XeExpTotGHzH', XD['gh'], 'D-SIGN: bandwidth x hours, GHz h'),
      ('XeExpTotGHzHUm', XD['ghu'], 'D-SIGN: the same outside the line mask, GHz h')]

# ---- r39-I (E1): the stacked groups (stack_v408/stack6_result.jsonl, census groups as stack_v412.py selects them) on
#      the D-SIGN basis: a group counts as read at the star when every window it stacks (same star, channel width,
#      frequency overlap) is 'as published' or re-extracted; V3: the census group count is \SyStkNGroup.
import json as _json  # noqa: E402
import re as _re  # noqa: E402


def _canon(s):
    return _re.sub(r'[^a-z0-9]', '', s.lower())


_STK = [_json.loads(l_) for l_ in open(os.path.join(HERE, 'stack_v408', 'stack6_result.jsonl'))]
_byk = collections.defaultdict(list)
for _r in ALL:
    _byk[_canon(_r['star_name'])].append(_r)
_cen, _atstar = [], []
for _g in _STK:
    _rs = _byk.get(_canon(_g['skey']), [])
    if not _rs:
        continue
    _cen.append(_g)
    _m = [r for r in _rs if abs(float(r['chanw_Hz']) / _g['chanw'] - 1) < 0.01
          and max(float(r['flo_GHz']), float(r['fhi_GHz'])) * 1e9 >= _g['sf_lo'] - 2e8
          and min(float(r['flo_GHz']), float(r['fhi_GHz'])) * 1e9 <= _g['sf_hi'] + 2e8]
    _ok = bool(_m)
    for r in _m:
        w = DS.window_lo(r['eb'], min(float(r['flo_GHz']), float(r['fhi_GHz'])))
        ws = w if isinstance(w, list) else [w]
        _ok &= all(x is not None and DS.at_star(x) for x in ws)
    if _ok:
        _atstar.append(_g)
_surv = [g for g in _atstar if g.get('pass_z') and g.get('pass_ctrl') and g.get('pass_clause')]
ok3 = len(_cen) == int(texval('SyStkNGroup'))
print('  V3 census stacked groups = \\SyStkNGroup: %d vs %s  %s' % (len(_cen), texval('SyStkNGroup'), 'PASS' if ok3 else 'FAIL'))
if not ok3:
    print('FAILED: V3')
    sys.exit(1)
M += [('XeStkNGroupStar', '%d' % len(_atstar), 'stacked census groups whose every window was read at the star'),
      ('XeStkNGroupNot', '%d' % (len(_cen) - len(_atstar)), 'stacked census groups with a window read away from the star'),
      ('XeStkNSurviveStar', '%d' % len(_surv), 'of the groups read at the star, those meeting the detection conditions'),
      ('XeStkGainMedStar', '%.2f' % statistics.median(g['gain_real_vs_best'] for g in _atstar),
       'median stacking gain over the groups read at the star')]
# ---- the flare check (\FlObsMed) is over the recorded crossings (flare_crossings_v404.json): its count, for the text
_FL = _json.load(open(os.path.join(HERE, 'r8inputs', 'flare_crossings_v404.json')))
M += [('XeFlNCross', '%d' % _FL['n_with_continuum'], 'recorded crossings the flare check measured (not D-SIGN filtered)')]

# ---- r39-I (ruling S4): the frequency and repeat coverage of the carrier search in the windows read at the star
#      (included: as published, re-extracted, or limit divided by the response), with cover_v412.py's definitions
#      (union bandwidth; a frequency is repeatable where two blocks more than a day / a year apart cover it, by
#      epochs_r14.separated_confirming), over the main-sample Class A windows.  V4: on every window this reproduces
#      \CvUnionA, \CvConfGHzDay, \CvConfGHzYr and \RcConfSysDay.  The per-system marks are Table 3's Rep. column.
import epochs_r14 as _ep  # noqa: E402


def _iv(r):
    a, b = float(r['flo_GHz']), float(r['fhi_GHz'])
    return (min(a, b), max(a, b))


def _union(iv):
    out = []
    for a, b in sorted(iv):
        if out and a <= out[-1][1]:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def _tot(iv):
    return sum(b - a for a, b in iv)


def _conf(rows, sep):
    iv = [_iv(r) + (r['eb'],) for r in rows]
    pts = sorted({x for a, b, _ in iv for x in (a, b)})
    keep = []
    for i in range(len(pts) - 1):
        mid = 0.5 * (pts[i] + pts[i + 1])
        if _ep.separated_confirming([e for a, b, e in iv if a <= mid <= b], sep):
            keep.append([pts[i], pts[i + 1]])
    return _union(keep)


def coverage(rows):
    by = collections.defaultdict(list)
    for r in rows:
        by[r['system_id']].append(r)
    D = {s: _conf(v, 1.0) for s, v in by.items()}
    Y = {s: _conf(v, 365.25) for s, v in by.items()}
    return dict(union=_tot(_union([_iv(r) for r in rows])),
                day=_tot(_union([tuple(x) for d in D.values() for x in d])),
                yr=_tot(_union([tuple(x) for d in Y.values() for x in d])),
                nsys_day=sum(1 for d in D.values() if d), nsys=len(by),
                per={s: [bool(D[s]), bool(Y[s])] for s in by})


_CA = [r for r in ALL if r['search_class'] == 'A']
CF = coverage(_CA)
ok4 = ('%.1f' % CF['union'] == texval('CvUnionA') and '%.1f' % CF['day'] == texval('CvConfGHzDay')
       and '%.1f' % CF['yr'] == texval('CvConfGHzYr') and str(CF['nsys_day']) == texval('RcConfSysDay'))
print('  V4 every window reproduces \\CvUnionA/\\CvConfGHzDay/\\CvConfGHzYr/\\RcConfSysDay: %.2f %.2f %.2f %d  %s'
      % (CF['union'], CF['day'], CF['yr'], CF['nsys_day'], 'PASS' if ok4 else 'FAIL'))
if not ok4:
    print('FAILED: V4')
    sys.exit(1)
CS = coverage([r for r in _CA if DS.row_factor(r) is not None])
_T4 = list(csv.DictReader(open(os.path.join(HERE, 't4_clean_r39_systems.csv'))))
_LIM = [r['system'] for r in _T4 if r['eirp90_W'] not in ('inf', '')]
_NOREP = [s_ for s_ in _LIM if not CS['per'].get(s_, [False, False])[0]]
ok5 = len(_LIM) == int(texval('QgNSysAll'))
print('  V5 the systems with a limit are \\QgNSysAll: %d  %s' % (len(_LIM), 'PASS' if ok5 else 'FAIL'))
if not ok5:
    print('FAILED: V5')
    sys.exit(1)
M += [('XeDnuAtStar', '%.1f' % CS['union'], 'GHz covered by the carrier-search windows read at the star (union)'),
      ('XeConfGHzDay', '%.1f' % CS['day'], 'of it, GHz covered at the star by two blocks more than a day apart'),
      ('XeConfGHzYr', '%.1f' % CS['yr'], 'of it, GHz covered at the star by two blocks more than a year apart'),
      ('XeConfNSysDay', '%d' % CS['nsys_day'], 'systems with such a pair of windows read at the star'),
      ('XeNoRepLim', '%d' % len(_NOREP), 'of the systems with a limit, those with no pair of windows read at the star '
       'more than a day apart at a common frequency (main sample): ' + ', '.join(_NOREP))]
_json.dump(dict(generated_by='dsign_cov_r39.py', per_system=CS['per'], no_repeat_with_limit=_NOREP),
           open(os.path.join(HERE, 'dsign_cov_r39.json'), 'w'), indent=1)

with open(OUT, 'w') as fh:
    fh.write('%% round 3984 (r39-I) -- generated by dsign_cov_r39.py; do not edit\n')
    for k, v, c in M:
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, v, c))
print('dsign_cov_r39: published %s; D-SIGN %s -> %s' % (PUB, DSG, OUT))
