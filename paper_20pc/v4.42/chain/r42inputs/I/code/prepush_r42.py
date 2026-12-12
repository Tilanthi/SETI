#!/usr/bin/env python3
"""r42-I PRE-PUSH GATE (Robin's decision 1, 19:20Z): no 'VBRL' and no 'Chiang Mai' anywhere in the round-42 paper
(main tex + every file it \\inputs, recursively; the typeset PDF text; the arXiv abstract metadata), the deposit tree,
the deposit zip (every member, decompressed), the Zenodo metadata and the deposit README.  Chain root.  Exit 1 on any hit.
"""
import os
import re
import subprocess
import sys
import zipfile

BAD = re.compile(rb'VBRL|Chiang\s*Mai|OpenHub', re.I)   # + OpenHub (Robin, 11 Dec 13:25Z)
MAIN = 'technosignatures_40pc_v4.42.tex'
hits, n = [], 0


def scan(name, data):
    global n
    n += 1
    for m in BAD.finditer(data):
        hits.append('%s: ...%s...' % (name, data[max(0, m.start() - 40):m.end() + 40].decode('utf-8', 'replace')))


seen = set()


def tex_closure(p):
    if p in seen or not os.path.exists(p):
        return
    seen.add(p)
    s = open(p, 'rb').read()
    scan(p, s)
    for m in re.finditer(rb'\\input\{([^}]+)\}', s):
        q = m.group(1).decode()
        tex_closure(q if q.endswith('.tex') else q + '.tex')


tex_closure(MAIN)
pdf = MAIN.replace('.tex', '.pdf')
scan(pdf + ' (text)', subprocess.run(['pdftotext', pdf, '-'], capture_output=True).stdout)
scan(pdf + ' (raw, incl. metadata)', open(pdf, 'rb').read())
for f in ('abstract_arxiv_r42.txt', 'abstract_ascii_v437.txt', 'zenodo_metadata_r30.json', 'r42inputs/W03/arxiv_metadata_r42.txt'):
    if os.path.exists(f):
        scan(f, open(f, 'rb').read())
for d, _s, fs in os.walk('ALMA_Technosignatures_40pc'):
    for f in fs:
        p = os.path.join(d, f)
        scan(p, open(p, 'rb').read())
with zipfile.ZipFile('ALMA_Technosignatures_40pc.zip') as z:
    for i in z.infolist():
        if not i.is_dir():
            scan('zip:' + i.filename, z.read(i))
print('prepush_r42: %d files/members scanned (%d tex in the manuscript closure); %d hit(s)' % (n, len(seen), len(hits)))
for h in hits[:30]:
    print('  HIT ' + h)
sys.exit(1 if hits else 0)
