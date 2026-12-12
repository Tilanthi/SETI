#!/usr/bin/env python3
"""frontback_v437.py -- r37-B0 GATE (Part D, B1): no appendix in v4.37, no
reference to one, and the statements the journal requires are present.

usage: frontback_v437.py [PDF] [--drive N]

  X1 no appendix reference in the PDF text: "Appendix"/"Appendices", "App.",
     "Table A1".."F9" (letter+digit table/figure/equation numbers), "Sect./§ A.",
     "Eq. (A1)"; and no \\appendix in the source (main + sections42).
  X2 no \\ref/\\label in the source whose key starts with app/apx (a dangling
     pointer to removed material even if the text is reworded).
  S1 a generative-AI disclosure is printed (the words "generative" and
     "artificial intelligence" or "AI", in one paragraph);
  S2 a testing/validation statement is printed ("validation" in the back
     matter, i.e. after the last numbered section);
  S3 the broken acknowledgements sentence of v4.36 (Part D) is gone:
     "gratitude for the computational facilities used in this study were made".
S1/S2 pin that the FACT is stated, not its words.
Drives (each must FAIL): 1 "see Appendix D" appended; 2 "Table A1" appended;
3 the disclosure paragraph removed; 4 the v4.36 broken sentence re-inserted.
"""
import os
import re
import subprocess
import sys

HERE = os.getcwd()
MAIN = 'technosignatures_40pc_v4.42'
ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else 0
ARGS = [a for a in ARGS if a != str(DRIVE)]
PDF = ARGS[0] if ARGS else MAIN + '.pdf'

APX = [
    (r'\bAppendi(?:x|ces)\b', 'the word Appendix'),
    (r'\bApp\.\s*~?[A-Z]?', '"App."'),
    (r'\b(?:Table|Tab\.|Figure|Fig\.|Equation|Eq\.|Eqs\.)\s*\(?[A-H]\s?\d{1,2}\b', 'an appendix-numbered float/equation'),
    (r'(?:§|\bSect?\.|\bSection)\s*[A-H]\.?\d*\b(?![a-z])', 'an appendix section number'),
]


def main():
    txt = subprocess.run(['pdftotext', PDF, '-'], capture_output=True, text=True).stdout
    if DRIVE == 1:
        txt = 'see Appendix D\n' + txt   # r37-I: before REFERENCES, which the check cuts off
    if DRIVE == 2:
        txt = 'as in Table A1.\n' + txt   # r37-I: before REFERENCES
    if DRIVE == 3:
        txt = re.sub(r'(?i)generative', 'xxxxxxxxxx', txt)
    if DRIVE == 4:
        txt += '\nWe express our gratitude for the computational facilities used in this study were made with\n'
    bad = []
    flat = ' '.join(txt.split())
    body = flat.split('REFERENCES')[0] if 'REFERENCES' in flat else flat
    for rx, what in APX:
        for m in re.finditer(rx, body):
            bad.append('X1 %s in the PDF text: ...%s...' % (what, body[max(0, m.start() - 50):m.end() + 30]))
    src = open(os.path.join(HERE, MAIN + '.tex'), encoding='utf-8').read()
    for m in re.finditer(r'^\\input\{(sections42/[^}]+)\}', src, re.M):
        p = os.path.join(HERE, m.group(1) + '.tex')
        if os.path.exists(p):
            src += open(p, encoding='utf-8').read()
    src = re.sub(r'(?<!\\)%[^\n]*', '', src)
    if re.search(r'\\appendix\b', src):
        bad.append('X1 \\appendix in the v4.37 source')
    for m in re.finditer(r'\\(?:ref|label|eqref|autoref)\{((?:app|apx|sec:app|tab:app|fig:app)[^}]*)\}', src):
        bad.append('X2 source key %r points at appendix material' % m.group(1))
    paras = re.split(r'\n\s*\n', txt)
    if not any(re.search(r'(?i)generative', p) and re.search(r'(?i)artificial intelligence|\bAI\b', p) for p in paras) \
            and not re.search(r'(?i)generative\s+(?:artificial\s+intelligence|AI)', flat):
        bad.append('S1 no generative-AI disclosure in the PDF text')
    last = max([m.start() for m in re.finditer(r'(?m)^\d+\.\s+[A-Z]', txt)] or [0])
    if not re.search(r'(?i)\bvalidat(?:ion|ed|e)\b|\bwere tested\b', txt[last:]):   # r42-I: the fact, not the word
        bad.append('S2 no testing/validation statement after the last numbered section')
    if re.search(r'(?i)gratitude for the computational facilities used in this study were made', flat):
        bad.append('S3 the broken v4.36 acknowledgements sentence is still printed')
    for b in bad[:40]:
        print('  FAIL ' + b)
    print('frontback_v437: %d problem(s)' % len(bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
