#!/usr/bin/env python3
"""Flatten a manuscript (main tex + \\input closure) and expand every generated macro (numbers/*.tex) to its value, so a
latexdiff of two versions shows the numbers that changed.  usage: flat_expand.py CHAIN MAIN.tex OUT.tex
Figures keep their \\includegraphics paths made absolute; tables are flattened too."""
import os
import re
import sys

C, MAIN, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
RX = re.compile(r'\\(?:newcommand|renewcommand|providecommand)\{\\([A-Za-z]+)\}\{((?:[^{}]|\{(?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*\})*)\}')
V = {}
main = open(os.path.join(C, MAIN), errors='ignore').read()
for m in re.finditer(r'\\input\{(numbers/[^}]+)\}', main):
    p = os.path.join(C, m.group(1) + ('' if m.group(1).endswith('.tex') else '.tex'))
    if os.path.exists(p):
        for line in open(p, errors='ignore'):
            if line.lstrip().startswith('%'):
                continue
            for mm in RX.finditer(line):
                if mm.group(2) != '':
                    V[mm.group(1)] = mm.group(2)


def flat(s, depth=0):
    def rep(m):
        f = m.group(1)
        if f.startswith('numbers/'):
            return ''
        p = os.path.join(C, f if f.endswith('.tex') else f + '.tex')
        if depth > 5 or not os.path.exists(p):
            return m.group(0)
        return flat(open(p, errors='ignore').read(), depth + 1)
    s = re.sub(r'(?m)^\s*%.*\n', '', s)
    return re.sub(r'\\input\{([^}]+)\}', rep, s)


body = flat(main)
for _ in range(6):
    new = re.sub(r'\\([A-Za-z]+)(\{\})?', lambda m: V[m.group(1)] if m.group(1) in V else m.group(0), body)
    if new == body:
        break
    body = new
body = re.sub(r'\\includegraphics(\[[^\]]*\])?\{(figures/[^}]+)\}', lambda m: '\\includegraphics%s{%s}' % (m.group(1) or '', os.path.join(C, m.group(2))), body)
open(OUT, 'w').write(body)
print('flat_expand: %s -> %s (%d macros expanded from the macro layer)' % (MAIN, OUT, len(V)))
