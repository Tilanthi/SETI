#!/usr/bin/env python3
"""r42-I: integrator text edits on the W03 (v0.3) source, idempotent (chain root).
R7: the Data-availability sentence names ONE deposit file, the candidate catalogue (zverify V10), in the existing
sentence (no added sentence)."""
import re
p = 'r42inputs/W03/sections42/07_backmatter.tex'
s = open(p).read()
a = 'the candidate catalogue,'
b = r'the candidate catalogue (\texttt{candidates/\allowbreak candidate\_table.csv}),'
if b not in s:
    assert s.count(a) == 1, ('anchor', s.count(a))
    open(p, 'w').write(s.replace(a, b))
    print('patched', p)

# P1-10/P1-11: the sentence on EBs that could not be processed is generated (\WdDropSentence, w42_gen), so it also reads
#   right when none was dropped
p = 'r42inputs/W03/sections42/02_sample.tex'
s = open(p).read()
a = r"""\WdProvNEbDrop{} EBs could not be
processed, \WdProvDropWhy. The data deposit lists each with its reason \citep{SIdeposit}."""
b = r"""\WdProvNEbDrop{} The data deposit lists the processing record of each EB \citep{SIdeposit}."""
if b not in s:
    assert s.count(a) == 1, ('drop sentence anchor', s.count(a))
    open(p, 'w').write(s.replace(a, b))
    print('patched', p, '(drop sentence)')

# ruling R8 (coordinator 02:10Z): ONE method sentence on the early script-calibrated EBs kept without online flags
p = 'r42inputs/W03/sections42/02_sample.tex'
s = open(p).read()
a = "and the rest use the products as\ndelivered."
b = ("and the rest use the products as\ndelivered. Online flags were not applied to \\WdLegNoOF{} early EBs calibrated by their delivered "
     "scripts; in a test EB they change $T$ by at most \\WdLegDT{} and the noise by \\WdLegNoisePct\\,per cent.")
if 'WdLegNoOF' not in s:
    if a not in s:
        a = "and the rest use the products as delivered."
        b = b.replace("as\ndelivered.", "as delivered.")
    assert s.count(a) == 1, ('R8 anchor', s.count(a))
    open(p, 'w').write(s.replace(a, b))
    print('patched', p, '(R8 sentence)')

# where the surplus sits is generated (\WdSurplusWhere): with the WP-A3 windows the 12 m excess exceeds the 7 m one
p = 'r42inputs/W03/sections42/04_results.tex'
s = open(p).read()
a = """The surplus sits mainly in the 7\\,m
data (Table~\\ref{tab:chance}). However, it is not confined to them, since at $T\\ge5.25$ the"""
b = """\\WdSurplusWhere: at $T\\ge5.25$ the"""
if 'WdSurplusWhere' not in s:
    assert s.count(a) == 1, ('surplus anchor', s.count(a))
    open(p, 'w').write(s.replace(a, b))
    print('patched', p, '(surplus by array)')
