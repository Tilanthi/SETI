#!/usr/bin/env python3
"""r37-A2 task 5 (§6 sentence): recovery probability vs power relative to EIRP90,
from the deposited Class A trials (injection_trials.csv; the curve whose 0.9
crossing IS the class factor).  Pooled curve linearly interpolated between rungs,
as completeness.py.  Also each window's own curve at the class factor (range of
recovery at a system's limit across the injected windows) and the by-window
bootstrap of the pooled values.  Writes results/A2_drift/recovery_vs_power.json"""
import csv, json, os, random
import numpy as np
DEP = '/workspace/SETI/paper_20pc/v4.36/chain/ALMA_Technosignatures_40pc/sensitivity'
OUT = '/workspace/SETI/referee_r37/results/A2_drift'
rows = list(csv.DictReader(open(os.path.join(DEP, 'injection_trials.csv'))))
by = {}
for r in rows:
    a = float(r['amp_over_trigger'])
    if a == 20.0:
        continue
    by.setdefault(r['window_tag'], []).append((a, r['reached_trigger'] == '1'))
AMPS = sorted({a for v in by.values() for a, _ in v})
wins = sorted(by)


def curve(ws):
    return [np.mean([h for w in ws for a, h in by[w] if a == x]) for x in AMPS]


def cross(fr, want=0.9):
    prev = None
    for a, f in zip(AMPS, fr):
        if f >= want:
            if prev is None:
                return a
            pa, pf = prev
            return pa + (want - pf) * (a - pa) / (f - pf) if f > pf else a
        prev = (a, f)


c = curve(wins)
F = cross(c)
X = [0.5, 0.67, 1.0, 1.5, 2.0]
res = dict(class_factor=F, amps=AMPS, pooled_curve=c,
           recovery_at={str(x): float(np.interp(x * F, AMPS, c)) for x in X})
# power for 50 % and 99 %
res['power_for_50pct_over_EIRP90'] = cross(c, 0.5) / F
res['power_for_99pct_over_EIRP90'] = cross(c, 0.99) / F if cross(c, 0.99) else None
# per-window recovery at the class factor
pw = {w: float(np.interp(F, AMPS, curve([w]))) for w in wins}
v = np.array(list(pw.values()))
res['per_window_recovery_at_EIRP90'] = dict(min=float(v.min()), p16=float(np.percentile(v, 16)), median=float(np.median(v)),
                                            p84=float(np.percentile(v, 84)), max=float(v.max()))
rng = random.Random(1800)
B = {str(x): [] for x in X}
for _ in range(2000):
    s = [wins[rng.randrange(len(wins))] for _ in wins]
    cs = curve(s)
    for x in X:
        B[str(x)].append(float(np.interp(x * F, AMPS, cs)))   # at the PUBLISHED factor
res['boot_recovery_at'] = {k: [float(np.percentile(b, 16)), float(np.percentile(b, 84))] for k, b in B.items()}
json.dump(res, open(os.path.join(OUT, 'recovery_vs_power.json'), 'w'), indent=1)
print(json.dumps({k: res[k] for k in res if k not in ('pooled_curve', 'amps')}, indent=1))
