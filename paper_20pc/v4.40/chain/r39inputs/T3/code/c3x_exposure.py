#!/usr/bin/env python3
"""T3 / C3x: fine-channel (carrier-search) exposure per system.

    python3 c3x_exposure.py DEPOSIT OUTDIR

hours      = on-source time of the blocks that hold at least one fine-channel window of the system
             (a block counts once per system, however many windows or stars of the system it holds; where the
             windows of one block carry slightly different on-source times after flagging, the largest);
GHz_h      = sum over the system's distinct fine windows (block, edges) of bandwidth x that block's on-source time;
GHz_h_um   = the same with each window's bandwidth reduced to its part outside the line mask (unmasked_fraction).
On-source time per block is the catalogue's on_source_s of the window rows (equal for all windows of a block).
"""
import csv, os, sys, json, statistics, collections
DEP, OUT = sys.argv[1:3]
rd = lambda p: list(csv.DictReader(open(os.path.join(DEP, p))))
A = rd('sensitivity/class_A_limits.csv')
SW = rd('catalogues/spectral_windows.csv')
SYSL = rd('sensitivity/system_limits.csv')
sys_of = {}
for r in SW:
    sys_of[(r['eb'], r['target_id'])] = r['system']
name_of = {}
for s in rd('catalogues/stellar_sample.csv'):
    name_of.setdefault(s['system'], s['name_in_article'])
# Table 3 designation per system id, from system_limits (designation column is the printed name)
desig = {r['system']: r['designation'] for r in SYSL}
blk = collections.defaultdict(dict)       # system -> eb -> on_source_s
win = collections.defaultdict(dict)       # system -> (eb, lo, hi) -> (bw, unmasked)
for r in A:
    s = sys_of.get((r['eb'], r['target_id']))
    assert s, (r['eb'], r['target_id'])
    t = float(r['on_source_s'])
    old = blk[s].get(r['eb'])
    # windows of one block can differ slightly (per-window flagging): the block's time is the largest
    assert old is None or abs(old - t) < 0.05 * max(old, t), ('block on-source differs between windows', r['eb'], old, t)
    blk[s][r['eb']] = max(t, old or 0.0)
    k = (r['eb'], round(float(r['nu_lo_GHz']), 3), round(float(r['nu_hi_GHz']), 3))
    bw = abs(float(r['nu_hi_GHz']) - float(r['nu_lo_GHz']))
    um = float(r['unmasked_fraction']) if r['unmasked_fraction'] else 1.0
    win[s][k] = (bw, um, t)
rows = []
for s in sorted(blk):
    h = sum(blk[s].values()) / 3600.0
    gh = sum(bw * t for bw, um, t in win[s].values()) / 3600.0
    ghu = sum(bw * um * t for bw, um, t in win[s].values()) / 3600.0
    rows.append(dict(system=s, designation=desig.get(s, name_of.get(s, s)), n_blocks=len(blk[s]), n_windows=len(win[s]),
                     hours=round(h, 3), GHz_h=round(gh, 3), GHz_h_unmasked=round(ghu, 3), in_table3=s in desig))
H = [r['hours'] for r in rows]; G = [r['GHz_h'] for r in rows]; GU = [r['GHz_h_unmasked'] for r in rows]
# total over distinct blocks (a block toward two systems counts once in the survey total)
allb = {}
for s in blk:
    allb.update(blk[s])
summ = dict(n_systems=len(rows), median_hours=statistics.median(H), min_hours=min(H), max_hours=max(H),
            total_hours_sum_over_systems=sum(H), total_hours_distinct_blocks=sum(allb.values()) / 3600.0,
            median_GHz_h=statistics.median(G), total_GHz_h=sum(G), median_GHz_h_unmasked=statistics.median(GU),
            total_GHz_h_unmasked=sum(GU), n_in_table3=sum(r['in_table3'] for r in rows),
            max_system=max(rows, key=lambda r: r['hours'])['designation'],
            min_system=min(rows, key=lambda r: r['hours'])['designation'])
json.dump(dict(summary=summ, rows=rows), open(os.path.join(OUT, 'c3x_exposure.json'), 'w'), indent=1)
with open(os.path.join(OUT, 'c3x_exposure.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(json.dumps(summ, indent=1))
