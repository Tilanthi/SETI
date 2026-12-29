#!/usr/bin/env python3
r"""v4.58 N driver (run 4730, prefix \Gn).  Runs the v4.46 statistics generator n_r46.py UNCHANGED on the final v4.46 inputs
(its \Kn outputs go to $N_OUT = results/N/base46 and must reproduce the r46 macros exactly: rules_r47 N47-0), then
n47_prep.py dumps the plain state and n47_ana.py (standalone, seconds) computes the r47 items N1-N5, N8 -> results/N."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'n_r46.py')).read()
END = "sys.exit(1 if FAIL else 0)"
assert src.count(END) == 1
src = src.replace(END, "exec(compile(open(os.path.join(%r, 'n47_prep.py')).read(), 'n47_prep.py', 'exec'))\n" % HERE + END)
sys.argv = [os.path.join(HERE, 'n_r46.py')]
G = {'__name__': '__main__', '__file__': os.path.join(HERE, 'n_r46.py')}
exec(compile(src, 'n_r46.py', 'exec'), G)
