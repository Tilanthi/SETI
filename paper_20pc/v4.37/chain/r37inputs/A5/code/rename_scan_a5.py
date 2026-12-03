#!/usr/bin/env python3
"""r37-A5 item 1: every place the v4.36 chain produces the Lupus star's name.

Scans (read-only) the v4.36 chain:
  (a) generators run by make_all.sh that carry the ALMA string, a J1537 short form,
      the \BkAlmaName macro, or the sign-repair regex for 'ALMA J...';
  (b) every .tex file the v4.36 build actually read (from the .log) that prints the
      name or uses a macro carrying it;
  (c) figure PDFs (text layer);
  (d) deposit CSVs (row counts per column).
Writes results/A5/rename_sites_a5.csv.
"""
import csv, os, re, subprocess, sys

CH = '/workspace/SETI/paper_20pc/v4.36/chain'
OUT = '/workspace/SETI/referee_r37/results/A5/rename_sites_a5.csv'
PAT = re.compile(r'153702653|J1537|1537\$-\$3319|BkAlmaName|ALMA J\\d|ALMA J\[')
NAME_MACROS = ['BkAlmaName', 'FrZeroVsysClause', 'LsCloudStars', 'StrDiscStars',
               'ScLoNames', 'NgExtrapSys', 'ScImUnStarA', 'WuTwoStars']

rows = []
mk = open(os.path.join(CH, 'make_all.sh')).read()
gens = sorted(set(re.findall(r'python3? ([A-Za-z0-9_]+\.py)', mk)))
for g in gens:
    p = os.path.join(CH, g)
    if not os.path.exists(p):
        continue
    for i, l in enumerate(open(p, errors='ignore'), 1):
        if PAT.search(l):
            kind = 'comment' if l.strip().startswith('#') else 'code'
            rows.append(dict(kind='generator', file=g, line=i, use=kind,
                             text=l.strip()[:200]))
log = open(os.path.join(CH, 'technosignatures_40pc_v4.36.log'), errors='ignore').read()
inputs = sorted(set(re.findall(r'\((\./[./A-Za-z0-9_]+\.tex)', log)))
mpat = re.compile(r'153702653|J1537|\\(' + '|'.join(NAME_MACROS) + r')\b')
for f in inputs:
    p = os.path.join(CH, f)
    for i, l in enumerate(open(p, errors='ignore'), 1):
        if mpat.search(l) and not l.lstrip().startswith('%'):
            rows.append(dict(kind='tex_read_by_build', file=f[2:], line=i,
                             use='used' if not l.startswith('\\newcommand') else 'macro_def',
                             text=l.strip()[:200]))
for f in sorted(os.listdir(os.path.join(CH, 'figures'))):
    if f.endswith('.pdf'):
        t = subprocess.run(['pdftotext', os.path.join(CH, 'figures', f), '-'],
                           capture_output=True, text=True).stdout
        n = len(re.findall(r'1537|Gaia DR3 6015', t))
        rows.append(dict(kind='figure', file='figures/' + f, line=0,
                         use='%d hits' % n, text=''))
DEP = os.path.join(CH, 'ALMA_Technosignatures_40pc')
for root, _, fs in os.walk(DEP):
    for f in fs:
        if not f.endswith('.csv'):
            continue
        p = os.path.join(root, f)
        rd = list(csv.reader(open(p, errors='ignore')))
        if not rd:
            continue
        cols = {}
        for r in rd[1:]:
            for j, v in enumerate(r):
                if '153702653' in v:
                    c = rd[0][j] if j < len(rd[0]) else str(j)
                    cols[c] = cols.get(c, 0) + 1
        if cols:
            rows.append(dict(kind='deposit_csv', file=os.path.relpath(p, CH), line=0,
                             use='; '.join('%s:%d' % kv for kv in cols.items()),
                             text=''))
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=['kind', 'file', 'line', 'use', 'text'])
    w.writeheader()
    w.writerows(rows)
from collections import Counter
print(Counter(r['kind'] for r in rows), '->', OUT)
