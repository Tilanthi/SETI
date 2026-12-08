#!/usr/bin/env python3
r"""t4_dsign.py -- the D-SIGN basis for the r39 T4 generators (imported; writes nothing).

The deposited extractor read each star's spectrum at the point reflected through the phase centre.  Decision
D-SIGN (t7_dsign_r39.py, round 3981) assigns every window a basis: re-extracted at the true position (limit x noise
ratio), as published (response at the star R >= 0.9), limit divided by R (0.5 <= R < 0.9), or excluded (R < 0.5).
This module reads its two products and nothing else:
  window_sign_response_r39.csv (chain level; deposited as catalogues/window_sign_response.csv) one row per window (eirp_p90_published_W,
                                                                    eirp_p90_dsign_W, dsign_basis, included)
  r39inputs_T7/dsign_systems.csv                                    the system values (T7's system rule)
and joins the window rows to the released catalogue rows (adopted_e90.catalogue) on block, lower edge (1e-3 GHz) and
the published limit itself (catalogue eirp_p90_adopted_W, 1e-4 relative), asserting that every catalogue row is matched exactly once.

    import t4_dsign
    D = t4_dsign.Dsign(HERE, CAT, E90)      # E90 = adopted_e90.per_window(CAT, HERE)
    D.factor[smear_key]   -> dsign / published limit (>= 1), or None where the window is excluded
    D.basis[smear_key], D.included[smear_key]
    D.systems             -> {system_id: dict(e90=..., best_eb=..., basis=...)}   (e90 = inf: no valid window)
"""
import csv
import math
import os

import adopted_e90 as ae

WSR = 'window_sign_response_r39.csv'   # r39-I: chain-level copy written by t7_dsign_r39.py (deposited by zdeposit.py)
SYS = os.path.join('r39inputs_T7', 'dsign_systems.csv')


class Dsign:
    def __init__(self, here, cat, e90):
        rows = list(csv.DictReader(open(os.path.join(here, WSR))))
        assert len(rows) == len(cat), ('window_sign_response rows', len(rows), len(cat))
        by = {}
        for w in rows:
            by.setdefault((w['eb'], round(float(w['nu_lo_GHz']), 3)), []).append(w)
        self.factor, self.basis, self.included, self.response = {}, {}, {}, {}
        used = set()
        for r in cat:
            k = (r['eb'], round(min(float(r['flo_GHz']), float(r['fhi_GHz'])), 3))
            e = float(r['eirp_p90_adopted_W'])          # the catalogue's own published limit (the deposit's source)
            hit = sorted([w for w in by.get(k, []) if abs(float(w['eirp_p90_published_W']) / e - 1) < 1e-4
                          and id(w) not in used], key=lambda w: abs(float(w['eirp_p90_published_W']) / e - 1))
            assert hit, ('no D-SIGN row for', r['star_name'], r['eb'], r['flo_GHz'])
            w = hit[0]
            used.add(id(w))
            key = ae.smear_key(r)
            inc = w['included'] == 'True'
            self.included[key] = inc
            self.basis[key] = w['dsign_basis']
            self.response[key] = float(w['response_at_star']) if w['response_at_star'] else None
            if inc:
                f = float(w['eirp_p90_dsign_W']) / float(w['eirp_p90_published_W'])
                assert f >= 1.0 - 1e-6, (key, f)
                self.factor[key] = max(f, 1.0)
            else:
                self.factor[key] = None
        assert len(used) == len(rows)
        self.systems = {}
        for s in csv.DictReader(open(os.path.join(here, SYS))):
            v = float(s['eirp90_dsign_W'])
            self.systems[s['system']] = dict(e90=v, best_eb=s['best_eb_dsign'], basis=s['best_basis'],
                                             designation=s['designation'], valid=math.isfinite(v))
