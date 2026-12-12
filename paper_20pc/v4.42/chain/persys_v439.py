#!/usr/bin/env python3
r"""persys_v439.py -- r39-I / r40-I: Table tab:persys (tab_persys_r40.tex, round 3983 \Xd).

Runs persys_r17.py's own build() (the published per-system rows and every check persys_r17 makes) and, from v4.40,
its write_table_v440(): the per-window upper limits of r40 WP R2 (r40_limits.py), with the t / Rep. columns and the
no-limit rows on the current window basis (t7_dsign_r39.py).  Assertions P39a-P39c (build_v439) and P40a-P40f in
persys_r17.py.  MUST FOLLOW t4_clean_r39.py (SLOT T4), t7_dsign_r39.py and r2_r40.py (SLOT R2).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(HERE)
import persys_r17 as P  # noqa: E402

sysrows, R, E = P.build()
P.checks(sysrows, R, E)
if '--out' in sys.argv:      # fragstale S3: re-make the fragment into a scratch directory (no macros written)
    P.write_table_v440(sysrows, R, E, out=os.path.join(sys.argv[sys.argv.index('--out') + 1], P.TAB40), macros=False)
else:
    P.write_table_v440(sysrows, R, E)
