"""R1: re-set disk caps of QUEUED jobs (policy of 17:40Z): lean jobs cap = min(62, 3*raw + 6) (calibrate_lean refuses a
block whose estimated peak exceeds cap-3 before fetching any BDF; deferred per-spw transform, or 10 GB BDF batches);
legacy (scriptForCalibration) jobs cap = min(62, 3.2*raw + 4).  Writes cap_GB into each job json too.
Run with the manager STOPPED (it rewrites queue.json)."""
import json
q = json.load(open('queue.json'))
n = 0
for x in q:
    if x['status'] != 'queued':
        continue
    j = json.load(open(x['job']))
    leg = x['cap_GB'] >= round(3.2 * x['raw_GB'] + 4, 1) - 0.05 and x['raw_GB'] < 40 and x['cap_GB'] > 1.45 * x['raw_GB'] + 5.1
    cap = min(62.0, round((3.2 * x['raw_GB'] + 4) if leg else (3.0 * x['raw_GB'] + 6), 1))
    x['cap_GB'] = cap
    j['cap_GB'] = cap
    j['batch_gb'] = 1e6
    j.pop('groups', None)
    json.dump(j, open(x['job'], 'w'), indent=1)
    n += 1
json.dump(q, open('queue.json', 'w'), indent=1)
print('updated', n)
