#!/usr/bin/env python3
"""P1 r42 (ruling R2): patch the r42 copy of r2_fit.py so that c_vis = the at-star value of S1 (r42inputs/S1/cvis_s1.json
'at_star': 38 windows, ratio6 1.026, 5-95 % 1.0006-1.0599) instead of the 49-window value; the 49-window validation is
still computed and written (validation.json 'validation'), with the adopted value and its source.
   p1_r2_cvis.py R2_CODE_DIR"""
import os, sys
p = os.path.join(sys.argv[1], 'r2_fit.py'); s = open(p).read()
a = "    cvis, cvis_lo, cvis_hi = val['ratio6'], val['ratio6_lo'], val['ratio6_hi']\n"
b = (a + "    _cj = os.environ.get('P1_CVIS_JSON')\n"
     "    if _cj:\n"
     "        import json as _j; _a = _j.load(open(_cj))['at_star']\n"
     "        cvis, cvis_lo, cvis_hi = _a['ratio6'], _a['ratio6_lo'], _a['ratio6_hi']\n"
     "        val['c_vis_adopted_source'] = 'ruling R2: at-star windows (%d) of S1 cvis_s1.json' % _a['n_windows']\n")
assert s.count(a) == 1; s = s.replace(a, b); open(p, 'w').write(s); print('patched', p)
