#!/usr/bin/env python3
"""r40-R2: drop jobs whose output exists and was made from the same product (stem) and seed/draws.
Usage: r2_todo.py jobs.txt CONFIG.json FORCE"""
import json, os, sys
import numpy as np
C = json.load(open(sys.argv[2]))['windows']
force = sys.argv[3] == '1'
for line in open(sys.argv[1]):
    a = line.rstrip('\n').split('\t')
    key, n, seed, out = a[0], int(a[1]), int(a[2]), a[3]
    if not force and os.path.exists(out):
        try:
            m = json.loads(str(np.load(out)['meta']))
            opt = dict(zip(a[4::2], a[5::2]))
            same = (m.get('stem') == C[key]['stem'] and m.get('seed') == seed and len(np.load(out)['f']) == n
                    and m.get('profile') == opt.get('--profile', 'own') and m.get('mode') == opt.get('--mode', 'star')
                    and abs(m.get('fmin', 0) - float(opt.get('--fmin', 1.2))) < 1e-9
                    and bool(m.get('allchan')) == ('--allchan' in a) and bool(m.get('ladder')) == ('--ladder' in a))
            if same:
                continue
        except Exception:
            pass
    sys.stdout.write(line)
