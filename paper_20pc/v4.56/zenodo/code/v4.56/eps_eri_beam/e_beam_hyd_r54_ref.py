#!/usr/bin/env python3
"""r54-E (E54-B) hyd: natural-weight dirty-beam response of A002_Xe59f51_X1822 at eps Eri b's predicted offsets.
the record PA-mean response at 1.09634" (0.1721). usage: e_beam_hyd.py planet_offsets_E.json e_beam_out.json"""
import sys, os, csv, json, math
import numpy as np
T7 = '<data>/SETI/r39/T7'
sys.path.insert(0, os.path.join(T7, 'code')); sys.path.insert(0, os.path.join(T7, 'bin'))
from asdm_uvw import load, target_times, uvw_tracks, beam
D = '<data>/SETI/r44/L/s14/asdm/A002_Xe59f51_X1822'
def sep(a1, d1, a2, d2):
    return math.acos(max(-1, min(1, math.sin(d1) * math.sin(d2) + math.cos(d1) * math.cos(d2) * math.cos(a1 - a2))))
# record job row (r49 beamplanet_jobs.csv, eps Eri)
ra, de, nu, dish = math.radians(53.228555), math.radians(-9.458174), 229.111e9, 12.0
ants, scans, fields, sub = load(D)
k = int(np.argmin([sep(ff[1][0], ff[1][1], ra, de) for ff in fields])); fn, fdir = fields[k]
ts = target_times(scans, sub, 30.0, field=fn)
if ts.size == 0:
    ts = target_times(scans, sub, 30.0)
U, V, W, na = uvw_tracks(ants, ts, fdir[0], fdir[1], dish=dish)
pa = np.radians(np.arange(0, 180, 5.0))
rep = float(np.mean([beam(U, V, nu, 1.09634 * math.sin(p), 1.09634 * math.cos(p)) for p in pa]))
PO = json.load(open(sys.argv[1]))
med = dict(E=PO['obs']['E_med'], N=PO['obs']['N_med'])
med['B'] = float(beam(U, V, nu, med['E'], med['N']))
dr = [float(beam(U, V, nu, e, n)) for e, n in PO['draws']]
# PA-mean at the predicted median separation (for reference)
pm = float(np.mean([beam(U, V, nu, PO['obs']['sep_med'] * math.sin(p), PO['obs']['sep_med'] * math.cos(p)) for p in pa]))
out = dict(reproduce_pa_mean_1p096=rep, record_value=0.1721, median=med, draws=dr, pa_mean_at_sep_med=pm, n_ts=int(ts.size), field=fn)
json.dump(out, open(sys.argv[2], 'w'), indent=0)
print('repro', rep, 'median B', med['B'], 'draws p16/50/84', np.percentile(dr, [16, 50, 84]), 'pa-mean at sep_med', pm)
