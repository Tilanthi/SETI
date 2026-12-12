#!/usr/bin/env python3
r"""r39-I: the sign-corrected pipeline programs (decision D-SIGN 4).  Writes r39inputs/I/pipeline_r39/<path> from the
as-run copies in the deposited pipeline archive (r30inputs/20261104/pipeline.tar), applying ONLY the documented sign
substitutions (SUBS below) plus a header line; zdeposit.py re-applies SUBS to the archive copy and requires the result
to equal the frozen corrected file byte for byte."""
import os, sys, tarfile
HERE = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else '.'
CH = sys.argv[1]
TAR = os.path.join(CH, 'r30inputs', '20261104', 'pipeline.tar')
OUT = os.path.join(CH, 'r39inputs', 'I', 'pipeline_r39')
sys.path.insert(0, os.path.join(CH, 'r39inputs', 'I'))
from pipeline_r39_subs import SUBS, HEADER, apply  # noqa: E402
with tarfile.open(TAR) as tf:
    mem = {m.name: tf.extractfile(m).read().decode() for m in tf.getmembers() if m.isfile()}
for rel in SUBS:
    new = apply(rel, mem[rel])
    p = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w').write(new)
    print('wrote', p)
