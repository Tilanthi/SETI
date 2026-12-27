#!/usr/bin/env python3
r"""type_audit_r51.py -- r51 FIG rule FIG51-3: smallest type of every placed figure at PRINTED size.

Usage: python3 type_audit_r51.py <sections dir> <figure search dir> [<figure search dir> ...]
For each \includegraphics[width=...]{figures/x.pdf} in <sections dir>/*.tex: printed width = frac x \columnwidth or
\textwidth (openjournal twocolumn, figfloor_r17 COL_PT/TEXT_PT); scale = printed width / natural PDF width;
printed size of a line = largest span on the line (figfloor lines_pt) x scale.  Reports smallest line, its text, and the
count of lines below 6.5 pt.  The first search dir that holds the file wins (so results/FIG/figures overrides the record).
"""
import os
import re
import sys

import pymupdf

COL_PT, TEXT_PT, FLOOR = 245.26653, 513.11743, 6.5


def lines(p):
    doc = pymupdf.open(p)
    pg = doc[0]
    out = []
    for blk in pg.get_text('dict')['blocks']:
        for ln in blk.get('lines', []):
            on = [(s['size'], s['text'].strip()) for s in ln['spans'] if s['text'].strip()]
            if on:
                out.append(max(on))
    w = pg.rect.width
    doc.close()
    return out, w


secdir, dirs = sys.argv[1], sys.argv[2:]
bad = 0
print('%-34s %-8s %7s %7s %6s %5s  %s' % ('figure', 'env', 'placed', 'natural', 'min pt', '<6.5', 'smallest line'))
for f in sorted(os.listdir(secdir)):
    if not f.endswith('.tex'):
        continue
    s = open(os.path.join(secdir, f)).read()
    for env, body in re.findall(r'\\begin\{(figure\*?)\}(.*?)\\end\{figure\*?\}', s, re.S):
        for opt, rel in re.findall(r'\\includegraphics\[([^\]]*)\]\{([^}]*)\}', body):
            m = re.search(r'width=([0-9.]*)\\(columnwidth|textwidth|linewidth)', opt)
            frac = float(m.group(1) or 1)
            base = TEXT_PT if (m.group(2) == 'textwidth' or (m.group(2) == 'linewidth' and env == 'figure*')) else COL_PT
            placed = frac * base
            name = os.path.basename(rel)
            if not name.endswith('.pdf'):
                name += '.pdf'
            path = next((os.path.join(d, name) for d in dirs if os.path.exists(os.path.join(d, name))), None)
            if path is None:
                print('%-34s MISSING' % name)
                bad += 1
                continue
            L, nat = lines(path)
            sc = placed / nat
            pr = sorted((sz * sc, t) for sz, t in L)
            nlow = sum(1 for x, _ in pr if x < FLOOR - 5e-3)
            bad += nlow > 0
            print('%-34s %-8s %7.1f %7.1f %6.2f %5d  %r%s' % (name, env, placed, nat, pr[0][0] if pr else 0, nlow,
                  (pr[0][1] if pr else '')[:30], '  <-- ' + os.path.dirname(path)[-30:] if nlow else ''))
print('figures with type below %.1f pt at printed size: %d' % (FLOOR, bad))
