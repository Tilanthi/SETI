#!/usr/bin/env python3
r"""dsign_r39.py -- THE D-SIGN window basis, read by every r39 generator that prints a per-window or per-system
quantity (imported; writes nothing).

Decision D-SIGN (coordinator 2026-12-04 17:05Z; t7_dsign_r39.py, round 3981) gives every one of the 1,663 published
windows one basis:
  're-extracted'                re-read at the star's true position this round (limit = published x noise ratio)
  'as published'                response of the star at the extracted point R >= 0.9: the stored spectrum is the star's
  'limit divided by response'   0.5 <= R < 0.9: limit = published / R; its crossings are NOT counted at the star
  'excluded (response < 0.5)'   left out of limits, crossing tallies and the chance comparison (both sides)
Source: window_sign_response_r39.csv (chain level, written by t7_dsign_r39.py; deposited as
catalogues/window_sign_response.csv), r39inputs_T7/dsign_systems.csv (system values), r39inputs_T7/dsign_crossings.csv.

    import dsign_r39 as DS
    w = DS.window(eb, nu_GHz)        # the window row holding that frequency in that block (dict) or None
    DS.at_star(w)                    # True: the window's own crossings/T are the star's ('as published', 're-extracted')
    DS.included(w)                   # True unless excluded
    DS.limit(w)                      # D-SIGN EIRP90 (W) of the window, inf when excluded
    DS.factor(w)                     # D-SIGN / published limit (>= 1), None when excluded
    DS.systems()                     # {system: row of dsign_systems.csv}  (eirp90_dsign_W = inf: no valid window)
    DS.crossings()                   # main-sample crossings with their window basis (dsign_crossings.csv rows)
    DS.headline_systems(HERE)        # the systems of the headline summaries (ruling 03:40Z): valid carrier-search
                                     # window, position-conditional systems left out -> as t4_clean_r39.py
"""
import csv
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
WSR = os.path.join(HERE, 'window_sign_response_r39.csv')
SYS = os.path.join(HERE, 'r39inputs_T7', 'dsign_systems.csv')
CRS = os.path.join(HERE, 'r39inputs_T7', 'dsign_crossings.csv')
AT_STAR = ('as published', 're-extracted')
_W = None


def windows():
    global _W
    if _W is None:
        _W = list(csv.DictReader(open(WSR)))
        for r in _W:
            r['nu_lo'] = float(r['nu_lo_GHz']); r['nu_hi'] = float(r['nu_hi_GHz'])
    return _W


def window(eb, nu, tol=1e-6):
    hit = [r for r in windows() if r['eb'] == eb and r['nu_lo'] - tol <= nu <= r['nu_hi'] + tol]
    return hit[0] if hit else None


def window_lo(eb, nu_lo, tol=1e-3):
    hit = [r for r in windows() if r['eb'] == eb and abs(r['nu_lo'] - nu_lo) < tol]
    return hit[0] if len(hit) == 1 else (hit if hit else None)


def at_star(w):
    return w is not None and w['dsign_basis'] in AT_STAR


def included(w):
    return w is not None and w['included'] == 'True'


def limit(w):
    return float(w['eirp_p90_dsign_W']) if included(w) else math.inf


def factor(w):
    if not included(w):
        return None
    return max(1.0, float(w['eirp_p90_dsign_W']) / float(w['eirp_p90_published_W']))


def systems():
    return {r['system']: r for r in csv.DictReader(open(SYS))}


def crossings():
    return list(csv.DictReader(open(CRS)))


def counts():
    c = {}
    for r in windows():
        c[r['dsign_basis']] = c.get(r['dsign_basis'], 0) + 1
    return c


def stars_affected():
    """stars with at least one window not 'as published'"""
    return sorted({r['star'] for r in windows() if r['dsign_basis'] != 'as published'})


_RF = None


def row_factor(r):
    """D-SIGN factor of a released catalogue row (per_target_results / adopted_e90.catalogue): joined on block, lower
    edge (1e-3 GHz) and the published limit itself (1e-4 relative), as t4_dsign.py.  None: excluded."""
    global _RF
    if _RF is None:
        _RF = {}
        for w in windows():
            _RF.setdefault((w['eb'], round(w['nu_lo'], 3)), []).append(w)
    k = (r['eb'], round(min(float(r['flo_GHz']), float(r['fhi_GHz'])), 3))
    e = float(r['eirp_p90_adopted_W'])
    hit = [w for w in _RF.get(k, []) if abs(float(w['eirp_p90_published_W']) / e - 1) < 1e-4]
    assert hit, ('no D-SIGN row for the catalogue row', r['eb'], r['flo_GHz'])
    return factor(hit[0])


def exposure(rows, keep=lambda r: True, unmasked=None):
    """T3 C3x arithmetic (c3x_exposure.py): per system, on-source hours of the distinct blocks holding a kept Class A
    window (a block once per system; its largest window time), and bandwidth x time (outside the mask when unmasked()
    gives the fraction).  Returns {system_id: dict(hours, ghz_h, ghz_h_um, blocks)}."""
    import collections
    blk = collections.defaultdict(dict)
    win = collections.defaultdict(dict)
    for r in rows:
        if r['search_class'] != 'A' or not keep(r):
            continue
        s, t = r['system_id'], float(r['on_source_s'])
        blk[s][r['eb']] = max(t, blk[s].get(r['eb'], 0.0))
        lo, hi = sorted((float(r['flo_GHz']), float(r['fhi_GHz'])))
        um = unmasked(r) if unmasked else None
        win[s][(r['eb'], round(lo, 3), round(hi, 3))] = (hi - lo, 1.0 if um is None else um, t)
    return {s: dict(hours=sum(blk[s].values()) / 3600.0, blocks=dict(blk[s]),
                    ghz_h=sum(bw * t for bw, um, t in win[s].values()) / 3600.0,
                    ghz_h_um=sum(bw * um * t for bw, um, t in win[s].values()) / 3600.0) for s in blk}


_CX = None


def crossing_basis(eb, nu, tol=0.2):
    """D-SIGN basis of the main-sample crossing in block eb nearest to frequency nu (any frame: sky or stellar, within
    tol GHz), from dsign_crossings.csv; None where the block holds no main-sample crossing that close (check data,
    control stars, the new crossings of re-extracted windows)."""
    global _CX
    if _CX is None:
        _CX = {}
        for r in crossings():
            _CX.setdefault(r['eb'], []).append(r)
    c = [r for r in _CX.get(eb, []) if abs(float(r['nu_topo_GHz']) - nu) <= tol]
    if not c:
        return None
    return min(c, key=lambda r: abs(float(r['nu_topo_GHz']) - nu))['basis']


def crossing_at_star(eb, nu, tol=0.2):
    """True unless the block holds a main-sample crossing near nu whose window was NOT read at the star as published
    (a re-extracted window's old crossings are gone; limit-divided and excluded windows' crossings are not the star's)."""
    b = crossing_basis(eb, nu, tol)
    return b is None or b == 'as published'
