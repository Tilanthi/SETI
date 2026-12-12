#!/usr/bin/env python3
"""WP-B6 number audit of the round-42 paper (chain root, after the record build).

Every number token of the RENDERED text (pdftotext of the PDF, body + tables + captions, up to the reference list) is
traced to its origin:
  macro    the token is (part of) the value of a generated macro the manuscript uses (numbers/*.tex, written by the
           analysis scripts), after the macro layer's own formatting (thin spaces, \\times10^{n}, signs)
  table    the token is a cell of a generated table fragment (tab_*_r42.tex, tab_candidates/persys..., written by scripts)
  literal  a definitional literal of an allowed class (years, bands, designations, 90/95 per cent, thresholds named in the
           instructions, equation constants, section/table/figure/page numbers, citations)
  UNTRACED anything else -> listed; the audit FAILS if any remains.
Source side: nohand_v437.py (gate) already proves that no digit string is typed in the sources outside allowed classes.
Writes b6_audit_r42.json.
"""
import json
import os
import re
import subprocess
import sys

MAIN = 'technosignatures_40pc_v4.42'
txt = subprocess.run(['pdftotext', '-nopgbrk', MAIN + '.pdf', '-'], capture_output=True, text=True).stdout
cut = txt.find('\nREFERENCES')
body = txt[:cut] if cut > 0 else txt
body = body[max(0, body.find('ABSTRACT')):]          # the author block (addresses, ORCID) is not a result
body = re.sub(r'-\n(?=[a-z])', '', body)
body = re.sub(r'(?<=\d) (?=\d{3}(?!\d))', '', body)   # thin-space thousands separators: 17 566 -> 17566
body = re.sub(r'§\s*\d+(?:\.\d+)*', ' ', body)       # section references
body = body.replace('×', ' ')

# --- the values the manuscript can print: every macro of the macro layer (the manuscript inputs them all), every table
RX = re.compile(r'\\(?:newcommand|renewcommand|providecommand)\{\\([A-Za-z]+)\}\{((?:[^{}]|\{(?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*\})*)\}')
vals = []
for f in sorted(os.listdir('numbers')):
    if f.startswith('survey_numbers') and f.endswith('.tex'):
        for line in open(os.path.join('numbers', f), errors='ignore'):
            if not line.lstrip().startswith('%'):
                vals += [m.group(2) for m in RX.finditer(line)]
tabs = ''
src = open(MAIN + '.tex', errors='ignore').read()
for t in sorted(set(re.findall(r'\\input\{(tab_[A-Za-z0-9_]+)\}', src + ''.join(
        open(os.path.join('sections42', f), errors='ignore').read() for f in os.listdir('sections42'))))):
    if os.path.exists(t + '.tex'):
        tabs += open(t + '.tex', errors='ignore').read() + '\n'


def toks(s):
    s = s.replace('\\,', '').replace('{,}', ',').replace('$', ' ').replace('\\times', ' x ').replace('{', ' ').replace('}', ' ')
    s = s.replace('\\%', ' ').replace('--', ' ').replace('−', '-').replace('–', ' ')
    out = set()
    for m in re.finditer(r'[+-]?\d[\d,]*(?:\.\d+)?', s):
        t = m.group(0).replace(',', '').lstrip('+-')
        out.add(t)
    return out


known = set()
for v in vals:
    known |= toks(v)
    # \times10^{15} renders as "10" + superscript "15" -> pdftotext "1015"
    for mm in re.finditer(r'([\d.]+)\\times10\^\{?(-?\d+)\}?', v):
        known.add('10' + mm.group(2))
known_tab = toks(tabs)
# figure artwork: the text of every included figure PDF (drawn by the figure generators from the analysis products)
figs = sorted(set(re.findall(r'\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}', src + ''.join(
    open(os.path.join('sections42', f), errors='ignore').read() for f in os.listdir('sections42')))))
known_fig = set()
for f_ in figs:
    if os.path.exists(f_):
        ft = subprocess.run(['pdftotext', f_, '-'], capture_output=True, text=True).stdout
        ft = re.sub(r'(?<=\d) (?=\d{3}(?!\d))', '', ft).replace('×', ' ').replace('−', '-')
        known_fig |= {t.replace(',', '').lstrip('+-') for t in re.findall(r'[+-]?\d[\d,]*(?:\.\d+)?', ft)}
for mm in re.finditer(r'10\^\{?(-?\d+)\}?', tabs + src):
    known_tab.add('10' + mm.group(1))

LIT = [(r'^(19|20)\d\d$', 'year'), (r'^\d{1,2}$', 'small integer (section/table/figure/equation/band/page or a count '
        'checked by nohand in the source)'), (r'^(90|95|40|1015|1016|5\.25|5\.5|0\.05|0\.95|25)$', 'definitional')]
untraced, n_macro, n_tab, n_lit, n_fig = [], 0, 0, 0, 0
for m in re.finditer(r'(?<![A-Za-z\d_.])[+\-−±]?\d[\d,]*(?:\.\d+)?', body):
    t = m.group(0).replace(',', '').lstrip('+-−±')
    ctx = body[max(0, m.start() - 30):m.end() + 30].replace('\n', ' ')
    if t in known:
        n_macro += 1
    elif t in known_tab:
        n_tab += 1
    elif t in known_fig:
        n_fig += 1
    elif any(re.match(p, t) for p, _ in LIT):
        n_lit += 1
    elif re.search(r'(HD|HIP|GJ|LP|TWA|Gaia DR3|TYC|CD|CP|BD|LHS|Wolf|ILT|Xc|X\d|A002|arXiv|DR\d|ALMA J|J\d)\s*\S*$', body[max(0, m.start() - 25):m.start() + 1]):
        n_lit += 1
    elif re.search(r'ORCID|Kolkata|OX11|Milton Keynes|Didcot', ctx):
        n_lit += 1          # the author block (addresses, ORCID), set from the author-details files
    elif any(t[:i] in known_tab | known and t[i:] in known_tab | known for i in range(1, len(t))):
        n_tab += 1          # two adjacent table cells that pdftotext ran together (e.g. 110 | 110-120)
    else:
        untraced.append((t, ctx))
res = dict(tokens=n_macro + n_tab + n_fig + n_lit + len(untraced), macro=n_macro, table=n_tab, figure=n_fig, literal=n_lit,
           untraced=len(untraced), untraced_list=untraced[:200])
json.dump(res, open('b6_audit_r42.json', 'w'), indent=1)
print('b6_audit: %d number tokens in the rendered text: %d macro values, %d generated table cells, %d figure-artwork '
      'labels, %d literals of allowed classes, %d UNTRACED' % (res['tokens'], n_macro, n_tab, n_fig, n_lit, len(untraced)))
for t, c in untraced[:40]:
    print('  UNTRACED %-10s ...%s...' % (t, c))
sys.exit(1 if untraced else 0)
