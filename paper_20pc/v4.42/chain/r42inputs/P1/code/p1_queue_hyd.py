#!/usr/bin/env python3
"""P1 r42: append the hyd-astra EBs to queue.json (ascending kept size; legacy blocks held). cap/segment per block."""
import json, glob, os
R = '/data/work/astra-pa/SETI/r42/P1'
cl = {x['eb'] for x in json.load(open(R + '/tmp/climate_jobs/queue.json'))} - {'A002_Xb25e1a_Xed74', 'A002_Xb2f730_X9e28'}
q = json.load(open(R + '/queue.json'))
have = {x['eb'] for x in q if x['cat'] != 'SEGTEST'}
legacy_hold = set()
legacy = {'A002_X9707f1_Xa89', 'A002_X74deb6_Xff1', 'A002_X75bfbf_X1430', 'A002_X75bfbf_Xace', 'A002_X99c183_X4f1e', 'A002_Xb25e1a_Xed74', 'A002_Xb2f730_X9e28'}
new = []
for f in sorted(glob.glob(R + '/jobs/A002_*.json')):
    j = json.load(open(f)); eb = j['eb']
    if eb in cl or eb in have:
        continue
    sz = json.load(open(R + '/in/sizes/%s.json' % eb)) if os.path.exists(R + '/in/sizes/%s.json' % eb) else {}
    kept = sz.get('kept_GB') or 0.6 * j['raw_GB']
    raw = sz.get('size_GB', j['raw_GB'])
    wf = 0.0
    for r in glob.glob('%s/%s*_result.json' % (j.get('rec_dir') or '/nonexistent', eb)):
        d = json.load(open(r))
        if any(abs(d.get('freq_lo_GHz', 0) - x) < 0.2 for x in j['spw_freqs']):
            wf += (d.get('n_int') or 0) * (d.get('n_chan') or 0) * 620 * 4 / 1e9
    wf = round(wf * max(1, len(j['stars'])) + 0.5, 1)
    if eb in legacy:
        cap = round(min(27.0, 9 * kept + 6 + wf), 1)      # lean legacy (peak ~9 x the batch BDF bytes)
    else:
        cap = round(min(27.0, 3 * kept + 6 + wf), 1)
    j.update(cap_GB=cap, wf_GB=wf, np=4, fetch_k=3, legacy_lean=1)
    json.dump(j, open(f, 'w'), indent=1)
    new.append(dict(id=eb, job=f, cat='hyd' + ('_legacy' if eb in legacy else ''), eb=eb, raw_GB=round(raw, 2),
                    kept_GB=round(kept, 2), cap_GB=cap, status='hold' if eb in legacy_hold else 'queued',
                    legacy=eb in legacy))
new.sort(key=lambda x: (x['status'] == 'hold', x['kept_GB']))
q = json.load(open(R + '/queue.json'))
q += new
json.dump(q, open(R + '/queue.json.tmp', 'w'), indent=1)
os.replace(R + '/queue.json.tmp', R + '/queue.json')
for x in new:
    print(x['id'], x['raw_GB'], x['kept_GB'], x['cap_GB'], x['status'])
