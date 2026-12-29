#!/usr/bin/env python3
"""fig10run_r57.py -- run fig10_r57.py in a minimal shadow of the v4.50 record tree (symlinks; figures/ and numbers/ copied),
so nothing is written into the record tree.  Usage: python3 fig10run_r57.py [check]"""
import os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(HERE))
REC = '<work>/SETI/r50build/i50/chain'; SH = os.path.join(R, 'tmpFIG', 'shadow10'); OUT = os.path.join(R, 'results', 'FIG', 'figures')
if os.path.exists(SH): shutil.rmtree(SH)
os.makedirs(SH)
for e in os.listdir(REC):
    src = os.path.join(REC, e)
    if e in ('numbers', 'figures'): shutil.copytree(src, os.path.join(SH, e))
    else: os.symlink(src, os.path.join(SH, e))
shutil.copy(os.path.join(HERE, 'fig10_r57.py'), SH)
env = dict(os.environ, CHAIN_DIR=SH, SOURCE_DATE_EPOCH='1577836800', MANUSCRIPT_VIEW='legacy',
           R53_BLRESP=os.path.join(R, 'results', 'FIG', 'blresp_r53.csv'), OMP_NUM_THREADS='1')
r = subprocess.run(['python3', 'fig10_r57.py'] + sys.argv[1:], cwd=SH, env=env, capture_output=True, text=True)
print((r.stdout + r.stderr)[-1500:]); assert r.returncode == 0
name = 'bl_threshold_check_v54' if 'check' in sys.argv[1:] else 'bl_threshold_v57'
dst = os.path.join(OUT, name + '.pdf'); shutil.copy(os.path.join(SH, 'figures', name + '.pdf'), dst)
subprocess.run(['pdftoppm', '-png', '-r', '220', '-singlefile', dst, dst[:-4]], check=True)
shutil.rmtree(SH)
