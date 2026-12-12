#!/usr/bin/env python3
"""r42-I: the WP-A3 star side for EVERY reader of the re-extraction table (idempotent; chain root; after install_p1.sh).

install_p1.sh patches only t7_dsign_r39.py (the window table).  The other readers of r40inputs_R1/reext_windows_r40.csv
-- t1d_basis_r39 (star side of the chance comparison), misc_r35 (T1 crossing census), r1fill_r40 (F2: no unattributed
crossing at T = 6), zdeposit (candidates/crossings_at_star.csv), fig_n5_r38 -- would miss the A3 windows.  This writes
r42inputs_P1/reext_windows_all_r42.csv = the r40 rows not superseded by an A3 row of the same (eb, nu_lo, star) + every
A3 row (r42inputs/P1/reext_windows_r42.csv), and points the readers at it.

Two Gaia components that share one window (P1: GJ 2006, LP 476-207, AT Mic, TWA 3A, TX/WW PsA, 2MASS J0524) appear in
the window table as two rows with the same (eb, nu_lo) and the same labels, so t1d_basis_r39 cannot tell them apart by
name: its per-window star side is kept per component and handed out in table order (component k to the k-th visit of
that window within one pass over the windows); the totals (new unattributed crossings, weaker cells) count every
component once.
"""
import csv
import os
import re

R40 = 'r40inputs_R1/reext_windows_r40.csv'
R42 = 'r42inputs/P1/reext_windows_r42.csv'
OUT = 'r42inputs_P1/reext_windows_all_r42.csv'

a = list(csv.DictReader(open(R40)))
b = list(csv.DictReader(open(R42)))
k42 = {(r['eb'], round(float(r['nu_lo_GHz']), 3), r['star']) for r in b}
keep = [r for r in a if (r['eb'], round(float(r['nu_lo_GHz']), 3), r['star']) not in k42]
cols = list(a[0].keys()) + [c for c in b[0].keys() if c not in a[0]]
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=cols, lineterminator='\n')
    w.writeheader()
    for r in keep + b:
        w.writerow({c: r.get(c, '') for c in cols})
print('i42_patch_reext: %s = %d r40 rows kept (%d superseded) + %d A3 rows' % (OUT, len(keep), len(a) - len(keep), len(b)))

REP = [('t1d_basis_r39.py', "R40_FILE = os.path.join(CHAIN, 'r40inputs_R1', 'reext_windows_r40.csv')",
        "R40_FILE = os.path.join(CHAIN, 'r42inputs_P1', 'reext_windows_all_r42.csv')   # r42-I: r40 + WP-A3 rows"),
       ('misc_r35.py', "open(os.path.join(HERE, 'r40inputs_R1', 'reext_windows_r40.csv'))",
        "open(os.path.join(HERE, 'r42inputs_P1', 'reext_windows_all_r42.csv'))"),
       ('r1fill_r40.py', "RX = list(csv.DictReader(open(os.path.join(HERE, 'r40inputs_R1', 'reext_windows_r40.csv'))))",
        "RX = list(csv.DictReader(open(os.path.join(HERE, 'r42inputs_P1', 'reext_windows_all_r42.csv'))))   # r42-I: + WP-A3"),
       ('zdeposit.py', "_RX40 = read_csv(os.path.join('r40inputs_R1', 'reext_windows_r40.csv'))",
        "_RX40 = read_csv(os.path.join('r42inputs_P1', 'reext_windows_all_r42.csv'))   # r42-I: + WP-A3"),
       ('fig_n5_r38.py', "F.path_in('r40inputs_R1/reext_windows_r40.csv')", "F.path_in('r42inputs_P1/reext_windows_all_r42.csv')")]
for f, x, y in REP:
    s = open(f).read()
    if y in s:
        continue
    assert x in s, (f, 'anchor')
    open(f, 'w').write(s.replace(x, y))
    print('  repointed', f)

# t1d_basis_r39: per-component star side for windows shared by two components
t = open('t1d_basis_r39.py').read()
if '_COMP' not in t:
    a1 = "CELLS = {}      # (eb, nu_lo rounded to 1 MHz) -> dict(cross=[(T, 'A'|'U')], weaker=[T], tmax)"
    assert a1 in t, 't1d CELLS anchor'
    t = t.replace(a1, a1 + "\n_COMP = {}      # r42-I: (eb, nu_lo) -> [per-component cells] where two components share a window", 1)
    a2 = """    CELLS[(r['eb'], round(float(r['nu_lo_GHz']), 3))] = dict(cross=cr, weaker=wk_, tmax=max(tm + [t for t, a in cr]) if (tm or cr) else None)"""
    assert a2 in t, 't1d R40 loop anchor'
    t = t.replace(a2, """    _v = dict(cross=cr, weaker=wk_, tmax=max(tm + [t for t, a in cr]) if (tm or cr) else None)
    _k = (r['eb'], round(float(r['nu_lo_GHz']), 3))
    _COMP.setdefault(_k, []).append(_v)
    CELLS[_k] = _v
_SEEN = {}""", 1)
    a3 = """def _cells(eb, lo):
    for (e, l), v in CELLS.items():
        if e == eb and abs(l - float(lo)) < 0.002:
            return v
    return None"""
    assert a3 in t, 't1d _cells anchor'
    t = t.replace(a3, """def _cells(eb, lo):
    for (e, l), v in CELLS.items():
        if e == eb and abs(l - float(lo)) < 0.002:
            c = _COMP.get((e, l), [v])
            if len(c) > 1:     # r42-I: two components share the window -- component k for the k-th visit
                n = _SEEN.get((e, l), 0)
                _SEEN[(e, l)] = n + 1
                return c[n % len(c)]
            return v
    return None""", 1)
    a4 = "    return sum(reext_star(e, l)[1] for (e, l) in CELLS)"
    if a4 in t:
        t = t.replace(a4, "    return sum(reext_star(e, l)[1] for (e, l) in CELLS for _ in _COMP.get((e, l), [None]))   # r42-I: every component", 1)
    a5 = """    return sum(1 for v in CELLS.values() for t, a in v['cross'] if a == 'U')"""
    if a5 in t:
        t = t.replace(a5, """    return sum(1 for k, v in CELLS.items() for c in _COMP.get(k, [v]) for t, a in c['cross'] if a == 'U')   # r42-I""", 1)
    open('t1d_basis_r39.py', 'w').write(t)
    print('  t1d_basis_r39: per-component cells')


# ---- per-row component assignment (replaces the visit cycling above), then caller-row selection by EB ----
_here = os.path.dirname(os.path.abspath(__file__))
if '_caller_row' not in open('t1d_basis_r39.py').read():
    exec(open(os.path.join(_here, 'i42_fix_t1d_a.py')).read())
if '_caller_row(eb=None)' not in open('t1d_basis_r39.py').read():
    exec(open(os.path.join(_here, 'i42_fix_t1d_b.py')).read())
if 'T1D_RECORD_PRIOR' not in open('t1d_basis_r39.py').read():
    exec(open(os.path.join(_here, 'i42_fix_t1d_c.py')).read())
