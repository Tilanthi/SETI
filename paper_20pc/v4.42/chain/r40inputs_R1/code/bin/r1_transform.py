#!/usr/bin/env python3
"""R1 r40: make ONE spw's search MS from the kept lazy MS (deferred mode of calibrate_lean.py): the same mstransform call as
the lean batch path (field = target, delivered calapply on the fly, corrected, keepflags False, cross-correlations only,
reindex) -- so the product equals the non-deferred one.   usage: r1_transform.py lazy_state.json SPWIDX OUT.ms"""
import json, os, shutil, sys
from casatasks import mstransform
st = json.load(open(sys.argv[1]))
v = st['spwinfo'][sys.argv[2]]
out = sys.argv[3]
shutil.rmtree(out, ignore_errors=True)
shutil.rmtree(out + '.tmp', ignore_errors=True)
mstransform(vis=st['ms'], outputvis=out + '.tmp', field=st['tfield'], spw=str(v['orig']), docallib=True, callib=st['callib'],
            datacolumn='corrected', keepflags=False, antenna='*&*', reindex=True)
os.replace(out + '.tmp', out)      # an interrupted transform never leaves a plausible-looking MS
print('ok', out)
