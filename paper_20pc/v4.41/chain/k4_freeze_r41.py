#!/usr/bin/env python3
r"""k4_freeze_r41.py -- one-off freeze of the per-block facts K4 needs that live only in the regenerated deposit.

Reads (read-only) the deposit of the gated v4.40 record (ALMA_Technosignatures_40pc/catalogues/execution_blocks.csv,
sensitivity/system_calibration.csv, catalogues/recalibration_reconciled.csv) for the best block of every system in
k3_best_window_status_r41.csv, and writes r41inputs/K4/best_blocks_k4.csv (eb, project code, date, calibration route).
    python3 k4_freeze_r41.py DEPOSIT_DIR
"""
import csv, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEP = sys.argv[1]
OUT = os.path.join(HERE, 'r41inputs', 'K4', 'best_blocks_k4.csv')
st = list(csv.DictReader(open(os.path.join(HERE, 'k3_best_window_status_r41.csv'))))
eb = {r['eb']: r for r in csv.DictReader(open(os.path.join(DEP, 'catalogues', 'execution_blocks.csv')))}
rr = {r['eb']: r for r in csv.DictReader(open(os.path.join(DEP, 'catalogues', 'recalibration_reconciled.csv')))}
sc = {r['best_eb']: r for r in csv.DictReader(open(os.path.join(DEP, 'sensitivity', 'system_calibration.csv')))}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['system', 'eb', 'project_code', 'date_utc', 'calibration_k3', 'recal_reconciled', 'recalibration_note'])
    for r in st:
        e = eb.get(r['eb'], {})
        w.writerow([r['system'], r['eb'], e.get('project_code', ''), e.get('date_utc', ''), r['calibration'],
                    rr.get(r['eb'], {}).get('calibration', ''), sc.get(r['eb'], {}).get('recalibration_note', '')])
print('wrote', OUT, len(st))
