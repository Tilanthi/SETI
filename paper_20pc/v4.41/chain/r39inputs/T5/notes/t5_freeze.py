"""T5: assemble the frozen chain input r39inputs/T5/t5_record.json from the T5 results (container side).
inputs: results/T5/{gap_probe_r39.json counts, block_table_r39.csv, worklist_t5.json, lanes_status.json (hyd STATUS per
EB), limits_t5.json, collect_t5.json (frames), signtest_t5.json}"""
import json, csv, collections
R = '/workspace/SETI/referee_r39/results/T5/'
W = json.load(open(R + 'worklist_t5.json'))
ST = json.load(open(R + 'lanes_status.json'))          # eb -> STATUS text from hyd
L = json.load(open(R + 'limits_t5.json'))
C = json.load(open(R + 'collect_t5.json'))
BIG = 14.0
fates = {}
searched = {w['eb'] for w in L['rows']}
for e in W:
    eb = e['eb']; s = ST.get(eb, '')
    if eb in searched:
        fates[eb] = 'searched'
    elif s.startswith('EXTFAIL'):
        fates[eb] = 'extraction_failed'
    elif s.startswith('CALFAIL') or e.get('cal_verdict') in ('eb_not_calibrated_in_delivery', 'no_auxiliary_tar'):
        fates[eb] = 'no_calibration'
    elif e['size'] >= BIG:
        fates[eb] = 'too_large'
    else:
        fates[eb] = 'not_reached'
frames = {}
for r in C['rows']:
    if r.get('block_frame') is None:
        continue
    pf = r.get('posfit') or []
    best = max(pf, key=lambda s: s.get('snr') or 0) if pf else {}
    f = frames.setdefault(r['eb'], dict(block_frame=r['block_frame'], snr=None, d_bary=None, d_app=None))
    if best and (f['snr'] is None or (best.get('snr') or 0) > f['snr']):
        f.update(snr=best.get('snr'), d_bary=best.get('peak_minus_bary_arcsec'), d_app=best.get('peak_minus_apparent_arcsec'))
for eb in searched:
    frames.setdefault(eb, dict(block_frame='apparent', snr=None, d_bary=None, d_app=None, note='no position fit recorded'))
rec = dict(gap=dict(n_volume=4227, n_missing=257, n_covered=7, n_eb=len(W), raw_gb=round(sum(e['size'] for e in W), 1), big_gb=int(BIG)),
           eb_fates=fates, windows=L['rows'], crossings=L['crossings'], k65=L['k65'], frames=frames,
           signtest=json.load(open(R + 'signtest_t5.json')),
           repeats={'Vega|230.7027': json.load(open(R + 'repeat_vega_t5.json'))})
json.dump(rec, open(R + 't5_record.json', 'w'), indent=1)
print(collections.Counter(fates.values()), len(L['rows']), 'windows', len(frames), 'frames')
