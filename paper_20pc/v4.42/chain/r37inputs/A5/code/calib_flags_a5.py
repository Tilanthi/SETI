#!/usr/bin/env python3
"""r37-A5 item 3 (Claude C7): which limits and crossings rest on the delivered
calibration / an older extractor; why some lie outside the 52-block re-extraction plan.

Inputs (deposit, read-only): catalogues/recalibration_reconciled.csv,
catalogues/re_extraction_status.csv, sensitivity/system_limits.csv,
candidates/threshold_crossings.csv; chain: r29inputs/reflag/reflag_decl_r29.json
(recalibration record), per_target_results_v3.84.csv / v3.99.csv (to date a change
of best-limit block).
Outputs: results/A5/calib_system_flags_a5.csv (per system with a Class A limit),
calib_crossing_flags_a5.csv (per ledger crossing), calib_summary_a5.json.
"""
import csv, json, os
from collections import defaultdict

CH = '/workspace/SETI/paper_20pc/v4.36/chain'
DEP = os.path.join(CH, 'ALMA_Technosignatures_40pc')
OUTD = '/workspace/SETI/referee_r37/results/A5'
R = {r['eb']: r for r in csv.DictReader(open(os.path.join(DEP, 'catalogues', 'recalibration_reconciled.csv')))}
XS = {r['eb']: r for r in csv.DictReader(open(os.path.join(DEP, 'catalogues', 're_extraction_status.csv')))}
SL = list(csv.DictReader(open(os.path.join(DEP, 'sensitivity', 'system_limits.csv'))))
TC = list(csv.DictReader(open(os.path.join(DEP, 'candidates', 'threshold_crossings.csv'))))
DEC = {b['eb']: b for b in json.load(open(os.path.join(CH, 'r29inputs', 'reflag', 'reflag_decl_r29.json')))['blocks']}
assert len(XS) == 52, len(XS)


def best_block(path, star):
    best = None
    for r in csv.DictReader(open(path)):
        if not r['star_name'].startswith(star) or not r.get('search_class', '').startswith('A'):
            continue
        col = 'eirp_p90_adopted_W' if r.get('eirp_p90_adopted_W') not in (None, '', 'None') else 'eirp_eff_total_W'
        try:
            v = float(r[col])
        except Exception:
            continue
        if best is None or v < best[1]:
            best = (r['eb'], v, col)
    return best


sysrows = []
for s in SL:
    eb = s['best_eb']
    rr = R[eb]
    delivered = rr['calibration'] == 'delivered'
    older = rr['extractor'] == 'older'
    row = dict(system=s['designation'], best_eb=eb, eirp90_W=s['eirp90_W'], basis=s['basis'],
               calibration=rr['calibration'], extractor=rr['extractor'],
               in_52_plan=int(eb in XS), plan_status=XS.get(eb, {}).get('status', ''),
               plan_reason=XS.get(eb, {}).get('reason', ''),
               in_recal_record=rr['in_calibration_record'],
               recal_fate=DEC.get(eb, {}).get('fate', ''), recal_how=DEC.get(eb, {}).get('how', ''),
               flag=('delivered calibration; older extractor' if delivered and older else
                     'delivered calibration' if delivered else
                     'older extractor' if older else ''))
    if delivered and not int(eb in XS):
        b84 = best_block(os.path.join(CH, 'per_target_results_v3.84.csv'), s['designation'])
        row['best_eb_v3_84'] = b84[0] if b84 else ''
        row['best_v3_84_in_plan'] = int(b84[0] in XS) if b84 else ''
        # the same block's own limit then and now
        then = None
        for r in csv.DictReader(open(os.path.join(CH, 'per_target_results_v3.84.csv'))):
            if r['eb'] == eb and r['star_name'].startswith(s['designation']) and r['search_class'].startswith('A'):
                then = float(r['eirp_eff_total_W'])
        now = None
        for r in csv.DictReader(open(os.path.join(CH, 'per_target_results_v3.99.csv'))):
            if r['eb'] == eb and r['star_name'].startswith(s['designation']) and r['search_class'].startswith('A'):
                now = float(r['eirp_eff_total_W'])
        row['eff_W_v3_84'] = then
        row['eff_W_v3_99'] = now
    sysrows.append(row)

crossrows = []
for t in TC:
    rr = R[t['eb']]
    crossrows.append(dict(star=t['star'], eb=t['eb'], nu_star_GHz=t['nu_star_GHz'], T_star=t['T_star'],
                          attributed=t['attributed'], calibration=rr['calibration'], extractor=rr['extractor'],
                          in_52_plan=int(t['eb'] in XS),
                          flag=('delivered calibration; older extractor' if rr['calibration'] == 'delivered' and rr['extractor'] == 'older'
                                else 'delivered calibration' if rr['calibration'] == 'delivered'
                                else 'older extractor' if rr['extractor'] == 'older' else '')))

keys = sorted({k for r in sysrows for k in r}, key=lambda k: list(sysrows[0]).index(k) if k in sysrows[0] else 99)
with open(os.path.join(OUTD, 'calib_system_flags_a5.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=keys)
    w.writeheader()
    w.writerows(sysrows)
with open(os.path.join(OUTD, 'calib_crossing_flags_a5.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(crossrows[0]))
    w.writeheader()
    w.writerows(crossrows)

# block-level view
blk_cross = sorted(e for e, r in R.items() if r['role'] == 'holds a crossing' and r['calibration'] == 'delivered')
blk_best = sorted(e for e, r in R.items() if r['role'] == "sets a system's best limit" and r['calibration'] == 'delivered')
blk_older = sorted(e for e, r in R.items() if r['extractor'] == 'older')
fl_sys = [r for r in sysrows if r['flag']]
summ = dict(
    generator='calib_flags_a5.py',
    n_systems=len(sysrows),
    blocks_crossing_delivered=[(e, R[e]['stars'], R[e]['extractor'], int(e in XS)) for e in blk_cross],
    blocks_bestlimit_delivered=[(e, R[e]['stars'], R[e]['extractor'], int(e in XS)) for e in blk_best],
    n_blocks_older_extractor=len(blk_older),
    blocks_older_extractor=[(e, R[e]['role'], R[e]['stars']) for e in blk_older],
    systems_best_on_delivered=[(r['system'], r['best_eb'], r['in_52_plan']) for r in fl_sys],
    n_systems_best_on_delivered=len(fl_sys),
    n_systems_best_on_delivered_in_plan=sum(1 for r in fl_sys if r['in_52_plan']),
    n_systems_best_on_delivered_outside_plan=sum(1 for r in fl_sys if not r['in_52_plan']),
    crossings_on_delivered=[(r['star'], r['eb'], r['nu_star_GHz'], r['attributed'], r['extractor'], r['in_52_plan'])
                            for r in crossrows if r['calibration'] == 'delivered'],
    plan52_delivered_crossing_blocks=[e for e in blk_cross if e in XS],
    plan52_delivered_best_blocks=[e for e in blk_best if e in XS],
    plan52_not_reextracted=sorted(e for e, r in XS.items() if r['status'] != 're-extracted'),
)
json.dump(summ, open(os.path.join(OUTD, 'calib_summary_a5.json'), 'w'), indent=1)
print(json.dumps(summ, indent=1)[:6000])
for r in sysrows:
    if r['flag'] and not r['in_52_plan']:
        print('OUTSIDE PLAN', r)
