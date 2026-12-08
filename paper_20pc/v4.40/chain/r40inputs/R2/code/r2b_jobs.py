#!/usr/bin/env python3
"""r40-R2 follow-up: injection jobs for the COARSE-window limits the paper quotes.

  coarse   every Class B window read at the star (as published / re-extracted) of each system with no carrier-search
           (Class A) window read at the star (Proxima Cen, Barnard's Star, Wolf 359, TRAPPIST-1, Luyten's Star =
           BD+05 1668, Wolf 28 and the other coarse-only systems): own response, ln f uniform [0.9, 10] x P_trig,
           start uniform over unmasked channels, drift uniform; 4,000 draws in each system's best window (smallest
           table power), 800 elsewhere; seed 40230000 + row.
  t5       every window of the bright stars (r39-T5, sign-corrected): same rule; seed 40240000 + (row - 50000).
  valb     the Class B windows of the channel-response campaign (response_injection_trials.csv, model
           own_response_paired): own response on the campaign's 13 rungs x 150, start anywhere (--allchan);
           seed 40250000 + row -> dyn/vis at T >= 5 for coarse windows.
Usage: r2b_jobs.py CONFIG_B.json CONFIG_T5.json RESPONSE_TRIALS.csv WSR.csv OUTDIR CFGB_PATH CFGT5_PATH > jobs.txt
(each line: config path, then the arguments of r2_inj.py run)
"""
import csv, json, os, sys

CB = json.load(open(sys.argv[1]))['windows']
CT = json.load(open(sys.argv[2]))['windows']
RT = [r for r in csv.DictReader(open(sys.argv[3])) if r['search_class'] == 'B' and r['model'] == 'own_response_paired']
W = list(csv.DictReader(open(sys.argv[4])))
OUT, PB, PT = sys.argv[5], sys.argv[6], sys.argv[7]
USE = ('as published', 're-extracted')
carrier_sys = {r['system'] for r in W if r['search_class'] == 'A' and r['included'] == '1'}
sel = [w for w in CB.values() if w['window_use'] in USE and w['system'] not in carrier_sys and w['stem']]
best = {}
for w in sel:
    if w['system'] not in best or w['eirp_p90_W_dsign'] < best[w['system']]['eirp_p90_W_dsign']:
        best[w['system']] = w
for w in sorted(sel, key=lambda w: w['i']):
    n = 4000 if best[w['system']] is w else 800
    print('\t'.join([PB, w['key'], str(n), str(40230000 + w['i']), '%s/coarse_%05d.npz' % (OUT, w['i']), '--profile',
                     'own', '--fmin', '0.9', '--fmax', '10', '--mode', 'star']))
tb = {}
for w in CT.values():
    if w['star'] not in tb or w['eirp_p90_W_dsign'] < tb[w['star']]['eirp_p90_W_dsign']:
        tb[w['star']] = w
for w in sorted(CT.values(), key=lambda w: w['i']):
    n = 4000 if tb[w['star']] is w else 800
    fmin = '1.5' if (w['search_class'] == 'A' and w['N'] == 1) else '0.9'
    print('\t'.join([PT, w['key'], str(n), str(40240000 + w['i'] - 50000), '%s/t5_%05d.npz' % (OUT, w['i']),
                     '--profile', 'own', '--fmin', fmin, '--fmax', '10', '--mode', 'star']))
tags = sorted({r['window_tag'] for r in RT})
bystem = {os.path.basename(w['stem']): w for w in CB.values() if w['stem']}
for t in tags:
    w = bystem.get(t)
    if w is None:
        sys.stderr.write('validation window without product: %s\n' % t)
        continue
    print('\t'.join([PB, w['key'], '1950', str(40250000 + w['i']), '%s/valb_%05d.npz' % (OUT, w['i']), '--profile',
                     'own', '--ladder', '--allchan', '--mode', 'star']))
