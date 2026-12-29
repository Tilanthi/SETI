#!/usr/bin/env python3
"""float_check_r49.py -- where each float landed vs its first mention (r49 FIG; for W and I).

Usage: python3 float_check_r49.py <dir with technosignatures_40pc_v4.49.{aux,pdf}> [jobname]
Reads float numbers and pages from the .aux (\\newlabel{fig:..}/{tab:..}) and section pages; finds the first page whose
text (pdftotext) cites "Fig. N" / "Figs. N" / "Table N" / "Tables N" outside the float's own caption line.
Flags: LATE (>1 page after first mention), EARLY (float before first mention), AFTER-CONCL (float page > Conclusions page),
ORDER (figure numbers not cited in increasing order of first mention).
"""
import re
import subprocess
import sys

d = sys.argv[1] if len(sys.argv) > 1 else '.'
job = sys.argv[2] if len(sys.argv) > 2 else 'technosignatures_40pc_v4.49'
aux = open('%s/%s.aux' % (d, job), errors='replace').read()
lab = {}
for m in re.finditer(r'\\newlabel\{((?:fig|tab|sec):[^}]*)\}\{\{([^}]*)\}\{([^}]*)\}', aux):
    lab[m.group(1)] = (m.group(2), int(m.group(3)) if m.group(3).isdigit() else None)
pdf = '%s/%s.pdf' % (d, job)
info = subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout
npg = int(re.search(r'Pages:\s+(\d+)', info).group(1))
pages = [subprocess.run(['pdftotext', '-f', str(i), '-l', str(i), pdf, '-'], capture_output=True, text=True).stdout
         for i in range(1, npg + 1)]


def first_cite(kind, num, fpage):
    if kind == 'fig':
        pat = re.compile(r'Figs?\.\s*(?:\d+\s*(?:,|and|–|-)\s*)*%s(?![0-9])' % num)
        cap = re.compile(r'^\s*(?:Figure|Fig\.)\s*%s\.' % num)
    else:
        pat = re.compile(r'Tables?\s*(?:\d+\s*(?:,|and|–|-)\s*)*%s(?![0-9])' % num)
        cap = re.compile(r'^\s*Table\s*%s\b' % num)
    for i, p in enumerate(pages, 1):
        L = p.splitlines()
        for j, line in enumerate(L):
            if cap.search(line) and i == fpage:   # the caption itself (only on the float's page)
                continue
            nxt = L[j + 1] if j + 1 < len(L) else ''
            m = pat.search(line + ' ' + nxt)
            if m and m.start() < len(line):
                return i
    return None


concl = lab.get('sec:conclusions', (None, None))[1]
rows, bad = [], 0
for k, (num, pg) in sorted(lab.items(), key=lambda kv: (kv[0][:3], [int(x) for x in re.findall(r'\d+', kv[1][0])])):
    if k.startswith('sec:'):
        continue
    fc = first_cite(k[:3], num, pg)
    flags = []
    if fc is None:
        flags.append('NOT-CITED')
    elif pg is not None and pg - fc > 1:
        flags.append('LATE+%d' % (pg - fc))
    elif pg is not None and pg < fc:
        flags.append('EARLY')
    if concl and pg and pg > concl:
        flags.append('AFTER-CONCL')
    bad += bool(flags)
    rows.append((k, num, pg, fc, ' '.join(flags) or 'ok'))
print('%-18s %4s %6s %10s  %s' % ('label', 'num', 'float', 'first-cite', 'status'))
for r in rows:
    print('%-18s %4s %6s %10s  %s' % r)
figs = sorted([(r[3] or 99, int(r[1])) for r in rows if r[0].startswith('fig:') and r[1].isdigit()])
order = [n for _, n in figs]
print('figure numbers in order of first citation:', order, '' if order == sorted(order) else '  ORDER')
print('Conclusions on page', concl, '| pages', npg, '| flagged floats', bad)
