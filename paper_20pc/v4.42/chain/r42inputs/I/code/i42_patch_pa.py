#!/usr/bin/env python3
"""r42-I: pa_r42.py (P1's generator) tolerates A6 in the first make pass (PA_PRE=1, before zdeposit rewrites the window
table) and A2 in a dry run on a provisional hand-off (PA_PROV=1).  Idempotent; chain root."""
s = open('pa_r42.py').read()
a = "if FAIL:\n    print('CHECKS FAILED:', FAIL); sys.exit(1)"
b = """# r42-I: PA_PRE=1 (first pass in make, before zdeposit writes the window table) tolerates A6; PA_PROV=1 (dry run on a
#   provisional hand-off) tolerates A2.  The record build runs the second pass with neither.
if os.environ.get('PA_PRE') == '1' and not DRIVE:
    FAIL = [f for f in FAIL if not f.startswith('A6')]
if os.environ.get('PA_PROV') == '1' and not DRIVE:
    FAIL = [f for f in FAIL if not f.startswith('A2')]
"""
if 'PA_PRE' not in s:
    assert a in s, 'pa_r42.py anchor'
    open('pa_r42.py', 'w').write(s.replace(a, b + a, 1))
    print('patched pa_r42.py')
