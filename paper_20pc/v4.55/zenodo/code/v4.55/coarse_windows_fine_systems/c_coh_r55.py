#!/usr/bin/env python3
"""r55-C (ruling C55-R1): printed coarse limits of the fine-channel systems (and van Maanen's added windows) with the Table 6 coherence rule.
Runs a copy of L's base machinery (base_r55_Ccopy.py / cover_r55_Ccopy.py; outputs to tmpC/base, never to L's dirs) to get the record
namespace, then executes l_r48.py lines 1131-1178 (the record coarse rule: premise, coherence per EB, C4D/mirror/X45 factors,
ul = ul6_nodecor / C) on C's window CSV + the VMA rows, exactly as L's l_r55_pop.py does.
Writes results/C/coarse61_coh_windows.csv (per window ul, C, cls)."""
import csv, gzip, os, runpy
os.makedirs("<work>/SETI/review_r55/tmpC/base", exist_ok=True)
B = runpy.run_path('<work>/SETI/review_r55/code/C/base_r55_Ccopy.py', run_name='base')
rows = lambda p: list(csv.DictReader(open(p)))
CWL55 = list(csv.DictReader(gzip.open('<work>/SETI/review_r55/results/C/hyd/coarse_window_limits_c55.csv.gz', 'rt')))
V = [r for r in rows('<work>/SETI/review_r55/results/C/hyd/vma_window_limits_c55.csv') if r['key'] != 'Wolf 28|A002_X9f2ff8_X25b0|223.132812']
for r in V:
    r['key'] = r['key'] + '|vma'
CWL55 += V
_src = '\n'.join(open('<work>/SETI/review_r48/code/L/l_r48.py').read().split('\n')[1130:1178])
_src = _src.replace("    CWL = [w for w in rows(os.path.join(R2C, 'coarse_window_limits.csv')) if", "    CWL = [w for w in CWL55 if")
_src = _src.replace("        if sk not in CB or u < CB[sk]['ul']:", "        ALLREC.append(rec)\n        if sk not in CB or u < CB[sk]['ul']:")
_src = _src.replace("    ck('coarse: every record coarse system/star has a best window', len(CB) == len(CSL), '%d/%d' % (len(CB), len(CSL)))", "    pass")
assert "CWL55" in _src and "ALLREC.append" in _src and "    pass" in _src
NS = dict(B['HG']); NS['ALLREC'] = []; NS['CWL55'] = CWL55
exec(compile(_src, 'l_r48.py[1131:1178] on C55 windows', 'exec'), NS)
A = NS['ALLREC']
print('windows with record-rule limits', len(A), 'of', len(CWL55))
with open('<work>/SETI/review_r55/results/C/coarse61_coh_windows.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=['key', 'system', 'eb', 'nu', 'C', 'cls', 'ul', 'ul_adv', 'ul_fav', 'ul_rec', 'eta_rec'])
    w.writeheader()
    for r in A:
        w.writerow({k: r[k] for k in w.fieldnames})
