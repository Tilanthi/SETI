#!/usr/bin/env python3
"""v4.56 X46 X46.5: window maxima of the dual-read mid-cycle EBs at the apparent vs the barycentric position -> results/X46/midcycle_dual_reads.csv"""
import csv, json
R = '<work>/SETI/review_r46/results/X46'
W = list(csv.DictReader(open(R + '/r46inputs/x46_windows.csv'))); S = list(csv.DictReader(open(R + '/r46inputs/x46_secondary_reads.csv')))
L = {r['eb']: r for r in csv.DictReader(open(R + '/midcycle_frame_loss.csv'))}
out = []
for s in S:
    a = [w for w in W if w['eb'] == s['eb'] and abs(float(w['nu_lo_GHz']) - float(s['nu_lo_GHz'])) < 0.01]
    out.append(dict(eb=s['eb'], star=s['read'].replace(' [barycentric frame]', ''), nu_lo_GHz=round(float(s['nu_lo_GHz']), 4),
                    T_max_apparent=a[0]['T_max_all'] if a else '', T_max_barycentric=s['T_max_unmasked'],
                    loss_if_barycentric=L.get(s['eb'], {}).get('loss_if_bary', ''), frame_decision='apparent kept (no continuum fit with S/N >= 5); limit carries the smaller response'))
with open(R + '/midcycle_dual_reads.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, list(out[0])); w.writeheader(); w.writerows(out)
print(len(out), 'rows')
