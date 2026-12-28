#!/usr/bin/env python3
"""r57-V: record telluric selection (calib_r15.telluric_lines, T_atm = 220 K, record range \\TlFreqLo-\\TlFreqHi = 89.6-873.1 GHz),
imported read-only from the record chain; writes results/V/rec/telluric_sel_r15.json. Run: python3 tell_r57.py"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
CH = '<work>/SETI/r51build/i51/chain'
sys.path.insert(0, CH)
sys.dont_write_bytecode = True
import calib_r15 as CR  # noqa  (guarded by __main__)
ALL, SEL = CR.telluric_lines(220.0, 89.6, 873.1)
out = dict(n_selected=len(SEL), n_all=len(ALL), freq_MHz=[x[0] for x in SEL], species=[x[1] for x in SEL], T_atm=220.0, range_GHz=[89.6, 873.1])
json.dump(out, open(os.path.join(HERE, '..', '..', 'results', 'V', 'rec', 'telluric_sel_r15.json'), 'w'))
print(len(SEL), len(ALL))
