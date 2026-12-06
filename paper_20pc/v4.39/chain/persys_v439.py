#!/usr/bin/env python3
r"""persys_v439.py -- r39-I: Table tab:persys on the D-SIGN basis (tab_persys_v439.tex, round 3983 \Xd).

Runs persys_r17.py's own build() (the published per-system rows and every check persys_r17 makes) and its
write_table_v439(), which takes the D-SIGN system values and clean-threshold upper limits of t4_clean_r39.py
(t4_clean_r39_systems.csv), the best window T4 chose, the window's D-SIGN factor (dsign_r39.py), and writes one list
sorted by EIRP90 with the Notes codes (inj, extrap, beam, mask, pos, stat, cal, px, resp, re) and t in the windows read
at or near the star.  Assertions P39a-P39e in persys_r17.py.  MUST FOLLOW t4_clean_r39.py (SLOT T4) and t7_dsign_r39.py.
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
    P.write_table_v439(sysrows, R, E, out=os.path.join(sys.argv[sys.argv.index('--out') + 1], P.TAB39), macros=False)
else:
    P.write_table_v439(sysrows, R, E)
