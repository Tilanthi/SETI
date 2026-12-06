#!/usr/bin/env python3
"""r37-A4: per-tone dump of the round-7 P90 injection campaign (the source of Re/sigma = 6.58 +- 1.97),
using exactly the selection of bin/p90_r7_analyse.py (scored units = ok/partial with rungs, minus positive-control
failures; non-positive-control rungs; tones with fit_status ok)."""
import glob, json, sys
ROOT = '/data/work/astra-pa/SETI/p90_r7'
res = json.load(open(f'{ROOT}/p90_r7_result.json'))
recs = [json.load(open(f)) for f in sorted(glob.glob(f'{ROOT}/out/*.json'))]
bad = [r for r in recs if r.get('status') not in ('ok', 'partial') or not r.get('rungs')]
pcfail = {t for t, _ in res['positive_control_failures']}
scored = [r for r in recs if r not in bad and r['unit']['tag'] not in pcfail]
assert len(scored) == res['n_units_scored']
rows = []
for r in scored:
    u = r['unit']
    for g in r['rungs']:
        if g.get('is_positive_control'):
            continue
        for t in g['tones']:
            if t.get('fit_status') != 'ok':
                continue
            rows.append(dict(unit=u['tag'], eb=u['eb'], star=u.get('star_name'), res_class=u['res_class'],
                             chanw_Hz=u['chanwidth_Hz'], amp_over_trig=g['amp_over_trig'], tstar=t['snr'],
                             snr_re=t['snr_re'], snr_im=t.get('snr_im'), localised=t.get('localised'),
                             drift_inj=t.get('drift_inj'), drift_found=t.get('drift_found'), subchan=t.get('subchan')))
json.dump(rows, open(sys.argv[1], 'w'))
print(len(scored), len(rows), sum(1 for x in rows if x['res_class'] == 'A'))
