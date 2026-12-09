#!/usr/bin/env python3
"""r40-R2: the injection job list (one line per run: tab-separated arguments of r2_inj.py run).

  main   every Class A window of the window table (all uses, so that windows R1 re-extracts are ready):
         'own' channel response, ln f uniform on [1.5, 10] (N = 1) or [0.9, 10] (N >= 2), start uniform over unmasked channels, drift uniform;
         4,000 draws in each system's best window (system_limits_at_star), 1,500 elsewhere; seed 40200000 + row.
  valk   the 49 windows of the visibility-domain class campaign (sensitivity/injection_trials.csv): the campaign's
         profile (k399) on its 13 rungs x 150, start anywhere in the searched window as the campaign did (--allchan); seed 40210000 + row  -> compare with 2.99 (T >= 5 local rule).
  valo   the same 49 windows with the window's own response on the same rungs; seed 40220000 + row.
Windows whose only product is an old-sign record of a re-extracted window (the Lupus star; r39/T2/record) are
injected into a control-position spectrum of that product (--mode ctrl).
Usage: r2_jobs.py CONFIG.json INJECTION_TRIALS.csv OUTDIR > jobs.txt
"""
import csv, json, sys

C = json.load(open(sys.argv[1]))['windows']
trials = list(csv.DictReader(open(sys.argv[2])))
outdir = sys.argv[3]
inj49 = {}
for t in trials:
    inj49[(t['eb'], round(float(t['window_nu_lo_GHz']), 3))] = t['window_tag']
keys49 = []
for k, w in C.items():
    if (w['eb'], round(w['nu_lo_GHz'], 3)) in inj49:
        keys49.append(k)
assert len(keys49) == len(set(inj49.values())), (len(keys49), len(set(inj49.values())))
for k, w in sorted(C.items(), key=lambda kv: kv[1]['i']):
    i = w['i']
    mode = 'ctrl' if '/r39/T2/record/' in w['stem'] else 'star'
    n = 4000 if w['best_window'] else 1500
    fmin = '1.5' if w['N'] == 1 else '0.9'      # N >= 2: the curve sits lower (r40-R2 first pass)
    print('\t'.join([k, str(n), str(40200000 + i), '%s/main_%04d.npz' % (outdir, i), '--profile', 'own',
                     '--fmin', fmin, '--fmax', '10', '--mode', mode]))
for k in keys49:
    i = C[k]['i']
    for tag, prof, s0 in (('valk', 'k399', 40210000), ('valo', 'own', 40220000)):
        print('\t'.join([k, '1950', str(s0 + i), '%s/%s_%04d.npz' % (outdir, tag, i), '--profile', prof, '--ladder',
                         '--allchan', '--mode', 'star']))
