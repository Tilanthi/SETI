#!/usr/bin/env python3
r"""fig5_r57.py -- r57 FIG (note order): Fig. 5 lines_example (beta Pic CO(1-0)) with panel (b) label
'detection threshold, $T=5$' -> 'threshold for a feature, $T=5$' (as Fig. 4(c)). Otherwise identical to fig_r52.lines():
Usage: python3 fig5_r57.py [check]   (check = no new label, output lines_example_check_v52 for comparison with the record figure)
"""
import os, sys, subprocess, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
CHECK = 'check' in sys.argv[1:]
import fig_r48 as f48
real = f48.save
NEWNAME = 'lines_example_check_v52' if CHECK else 'lines_example_v57'
def save(fig, name, width='col'):
    import matplotlib.text as mt
    n = m = 0
    for t in fig.findobj(mt.Text):
        if t.get_text() == "zero-drift track at\nthe star's velocity":
            t.set_text("zero drift at\nthe star's velocity"); n += 1
        if t.get_text() == 'detection threshold, $T=5$':
            if not CHECK: t.set_text('threshold for a feature, $T = 5$')
            m += 1
    assert n == 1 and m == 1, (n, m)
    real(fig, name.replace('lines_example_v49', NEWNAME), width)
f48.save = save
f48.style(); f48.fig1()
p = os.path.join(f48.OUT, NEWNAME)
subprocess.run(['pdftoppm', '-png', '-r', '220', '-singlefile', p + '.pdf', p + '_220'], check=True)
print('wrote', p)
