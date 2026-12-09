#!/usr/bin/env python3
"""r41-K1 (ChatGPT 3.4): extra dynamic-spectrum ladder injections (own response and the campaign's k399 profile, the
13 rungs x 150, start anywhere: exactly the r40-R2 valo/valk design) for the Class A windows of the channel-response
campaign (response_injection_trials.csv, own_response_paired) that are not among the 49 windows of the class
campaign, so that the visibility-domain own-response recovery can be compared with the dynamic-spectrum own-response
recovery in EVERY response-campaign window (N = 1, 2, 4).  seeds 41100000 + i (own), 41110000 + i (k399).
Usage: k1_jobs.py CONFIG.json RESPONSE_TRIALS.csv HAVE_DIR OUTDIR > jobs.txt"""
import csv, glob, json, os, sys
import numpy as np
C = json.load(open(sys.argv[1]))['windows']
tags = sorted({r['window_tag'] for r in csv.DictReader(open(sys.argv[2]))
               if r['search_class'] == 'A' and r['model'] == 'own_response_paired'})
have = {os.path.basename(json.loads(str(np.load(p)['meta']))['stem']) for p in glob.glob(os.path.join(sys.argv[3], 'valo_*.npz'))}
by = {}
for k, w in C.items():
    if w.get('stem'):
        by.setdefault(os.path.basename(w['stem']), []).append(k)
for t in tags:
    if t in have:
        continue
    ks = by[t]
    assert len(ks) == 1, (t, ks)
    i = C[ks[0]]['i']
    for tag, prof, s0 in (('xo', 'own', 41100000), ('xk', 'k399', 41110000)):
        print('\t'.join([ks[0], '1950', str(s0 + i), '%s/%s_%04d.npz' % (sys.argv[4], tag, i), '--profile', prof,
                         '--ladder', '--allchan', '--mode', 'star']))
