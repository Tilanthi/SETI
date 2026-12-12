#!/usr/bin/env python3
"""P1 r42: patch the R2 job writers (copies in the r42 run dir) so that the freeze-r42 WP-A3 windows (rows of
freeze_r42/a3_windows.csv, = window-table rows) get the round-42 seeds: fine 42300000 + row (r2_jobs.py main),
coarse 42310000 + row (r2b_jobs.py coarse).  Every other window keeps its record seed (bit-for-bit reuse).
   p1_r2_seeds.py CODE_DIR A3_ROWS.txt"""
import sys, os
D, A3 = sys.argv[1], sys.argv[2]
hdr = "A3ROWS = set(int(x) for x in open(%r).read().split())\n" % os.path.abspath(A3)
p = os.path.join(D, 'r2_jobs.py'); s = open(p).read()
a = "    print('\\t'.join([k, str(n), str(40200000 + i), '%s/main_%04d.npz' % (outdir, i), '--profile', 'own',"
b = "    print('\\t'.join([k, str(n), str((42300000 if i in A3ROWS else 40200000) + i), '%s/main_%04d.npz' % (outdir, i), '--profile', 'own',"
assert s.count(a) == 1, 'r2_jobs'; s = s.replace(a, b).replace("import csv, json, sys\n", "import csv, json, sys\n" + hdr, 1)
open(p, 'w').write(s)
p = os.path.join(D, 'r2b_jobs.py'); s = open(p).read()
a = "    print('\\t'.join([PB, w['key'], str(n), str(40230000 + w['i']), '%s/coarse_%05d.npz' % (OUT, w['i']), '--profile',"
b = "    print('\\t'.join([PB, w['key'], str(n), str((42310000 if w['i'] in A3ROWS else 40230000) + w['i']), '%s/coarse_%05d.npz' % (OUT, w['i']), '--profile',"
assert s.count(a) == 1, 'r2b_jobs'; s = s.replace(a, b).replace("import csv, json, os, sys\n", "import csv, json, os, sys\n" + hdr, 1)
open(p, 'w').write(s)
print('seeds patched')
