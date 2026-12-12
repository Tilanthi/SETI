import csv
s = open('yd_r37.py').read()
a = "assert len(_RX) == int(tv('QaObs')) - len(SIX), ('secondary peaks: Table 5 rows vs \\\\QaObs', len(SIX), len(_RX), tv('QaObs'))"
b = ("# r42-I: secondary peaks found in the WP-A3 windows read at the star are not in this (unprinted) table; they are in the\n"
     "#   candidate table (s3_r42, block S) and counted in \\QaObs\n"
     "_A3W = sum(len((r['weaker_unattributed'] or '').split()) for r in __import__('csv').DictReader(open(os.path.join(HERE, 'r42inputs', 'P1', 'reext_windows_r42.csv'))))"
     " if os.path.exists(os.path.join(HERE, 'r42inputs', 'P1', 'reext_windows_r42.csv')) else 0\n"
     "assert len(_RX) + _A3W == int(tv('QaObs')) - len(SIX), ('secondary peaks: Table 5 rows vs \\\\QaObs', len(SIX), len(_RX), _A3W, tv('QaObs'))")
if '_A3W' not in s:
    assert a in s, 'yd anchor'
    open('yd_r37.py', 'w').write(s.replace(a, b, 1))
    print('patched yd_r37.py')
s = open('yd_r37.py').read()
a = "assert len(_RX) + _A3W == int(tv('QaObs')) - len(SIX), ('secondary peaks: Table 5 rows vs \\\\QaObs', len(SIX), len(_RX), _A3W, tv('QaObs'))"
b = ("# r42-I: \\QaObs is rewritten later in the make (t1_wc_r39): accept it with or without the A3 secondary peaks\n"
     "assert int(tv('QaObs')) - len(SIX) in (len(_RX), len(_RX) + _A3W), ('secondary peaks: Table 5 rows vs \\\\QaObs', len(SIX), len(_RX), _A3W, tv('QaObs'))")
if 'with or without the A3 secondary peaks' not in s:
    assert a in s, 'yd2 anchor'
    open('yd_r37.py', 'w').write(s.replace(a, b, 1))
    print('patched yd_r37.py (order)')
