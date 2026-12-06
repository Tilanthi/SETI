#!/usr/bin/env python3
"""T3 / C3(c): the deposited chance comparison rerun WITHOUT the windows whose extraction omitted parallax.

    python3 c3_chance_without_px.py DEPOSIT_DIR OUTDIR [variant]
variant: 'all'   = every Class A window with eta_px_retained < 1 (the 57)
         'gt1'   = only those losing more than 1 per cent amplitude
Builds a filtered copy of the three statistics/ files that code/chance_expectation.py reads
(windows dropped; blocks file restricted to blocks that still hold a window; n_observed reduced by any
unattributed crossing inside a dropped window -- there are none) and runs the deposited program on it
with the deposited seed.
"""
import csv, os, sys, subprocess, shutil, json
DEP, OUT = sys.argv[1], sys.argv[2]
VAR = sys.argv[3] if len(sys.argv) > 3 else 'all'
thr = {'all': 1.0, 'gt1': 0.99}[VAR]
A = list(csv.DictReader(open(os.path.join(DEP, 'sensitivity/class_A_limits.csv'))))
drop = {(r['eb'], round(float(r['nu_lo_GHz']), 3)) for r in A if float(r['eta_px_retained']) < thr}
tmp = os.path.join(OUT, 'c3data_' + VAR); os.makedirs(os.path.join(tmp, 'statistics'), exist_ok=True)
src = os.path.join(DEP, 'statistics')
rows = list(csv.DictReader(open(os.path.join(src, 'chance_resampling_windows.csv'))))
keep = [r for r in rows if (r['eb'], round(float(r['nu_lo_GHz']), 3)) not in drop]
dropped = [r for r in rows if r not in keep]
# renumber block_order consecutively per field reading (a block that lost all its windows disappears)
import collections
for fr in {r['field_reading'] for r in keep}:
    order = sorted({int(r['block_order']) for r in keep if r['field_reading'] == fr})
    ren = {o: i for i, o in enumerate(order)}
    for r in keep:
        if r['field_reading'] == fr: r['block_order'] = str(ren[int(r['block_order'])])
with open(os.path.join(tmp, 'statistics/chance_resampling_windows.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(keep)
blk = list(csv.DictReader(open(os.path.join(src, 'chance_resampling_blocks.csv'))))
# a block's recorded exceedances: re-summed from the windows it keeps (measured windows only)
newblk, sums = [], {}
for fr in sorted({r['field_reading'] for r in keep}):
    ne = collections.Counter(); na = collections.Counter()
    for r in keep:
        if r['field_reading'] == fr and r['attribution'] == 'measured':
            ne[r['eb']] += int(r['n_exc_recorded']); na[r['eb']] += int(r['n_exc_in_mask'])
    bb = sorted([b for b in blk if b['field_reading'] == fr], key=lambda b: int(b['attr_order']))
    i = 0
    for b in bb:
        if ne[b['eb']] == 0 and na[b['eb']] == 0 and b['eb'] not in ne: continue
        newblk.append(dict(b, attr_order=str(i), n_exc_recorded=str(ne[b['eb']]), n_exc_in_mask=str(na[b['eb']]))); i += 1
    sums[fr] = (sum(ne.values()), sum(na.values()))
with open(os.path.join(tmp, 'statistics/chance_resampling_blocks.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(blk[0])); w.writeheader(); w.writerows(newblk)
# unattributed crossings in dropped windows (none expected)
CR = list(csv.DictReader(open(os.path.join(DEP, 'candidates/threshold_crossings.csv'))))
lost = [c for c in CR if c['attributed'] == '0' and any(
    c['eb'] == d[0] and abs(float(c['window_nu_lo_GHz']) - d[1]) < 2e-3 for d in drop)]
par = list(csv.DictReader(open(os.path.join(src, 'chance_resampling_parameters.csv'))))
npar = []
for p in par:
    fr = p['field_reading']
    if p['parameter'] == 'shrink_prior_strength': continue          # re-derived by the program from the kept windows
    if p['parameter'] == 'n_exc_recorded' and fr in sums: p = dict(p, value=str(sums[fr][0]))
    if p['parameter'] == 'n_exc_in_mask' and fr in sums: p = dict(p, value=str(sums[fr][1]))
    if p['parameter'] == 'n_reference_windows' and fr in sums:
        p = dict(p, value=str(sum(1 for r in keep if r['field_reading'] == fr)))
    npar.append(p)
with open(os.path.join(tmp, 'statistics/chance_resampling_parameters.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(par[0])); w.writeheader(); w.writerows(npar)
assert not lost, lost
print('windows', len(rows), '->', len(keep), 'dropped', len(dropped), '(per reading)', 'unattributed crossings lost', len(lost))
js = os.path.join(OUT, 'c3_chance_without_px_%s.json' % VAR)
subprocess.run([sys.executable, '-I', os.path.join(DEP, 'code/chance_expectation.py'), '--data', tmp,
                '--field', 'whole_beam', '--json', js], check=True)
