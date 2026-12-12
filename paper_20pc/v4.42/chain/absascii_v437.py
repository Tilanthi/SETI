#!/usr/bin/env python3
"""absascii_v437.py -- r37-B0 GATE (B5): the abstract as arXiv metadata.

usage: absascii_v437.py [PDF] [--out abstract_ascii_v437.txt] [--drive N]

Renders the TYPESET abstract to the plain-ASCII form pasted into the arXiv
metadata field, with the project's own extractor and transliteration
(abschars.abstract() + absmeta.transliterate(), the v4.36 tools, reused as a
library), writes it to --out for the author, and checks:
  B1 at most 1920 characters (arXiv refuses longer);
  B2 pure ASCII (the field refuses unicode);
  B3 no LaTeX left in it: no backslash, '$', '{', '}', '~', '^{' ; powers of
     ten in the form "1.3 x 10^15" (absmeta's net already refuses a flattened
     "x1015");
  B4 the abstract is not empty (>= 200 characters).
Drives (each must FAIL): 1 limit lowered below the length; 2 a non-ASCII char
appended; 3 "\\times" appended.
"""
import os
import re
import sys

HERE = os.getcwd()
sys.path.insert(0, HERE)
MAIN = 'technosignatures_40pc_v4.42'
ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else 0
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else 'abstract_ascii_v437.txt'
ARGS = [a for a in ARGS if a not in (str(DRIVE), OUT)]
PDF = ARGS[0] if ARGS else MAIN + '.pdf'
LIMIT = 1920


def main():
    import abschars
    import absmeta
    raw = abschars.abstract(PDF)
    txt = absmeta.transliterate(raw)
    txt = ' '.join(txt.split())
    limit = LIMIT
    if DRIVE == 1:
        limit = len(txt) - 1
    if DRIVE == 2:
        txt += ' ±'
    if DRIVE == 3:
        txt += ' \\times'
    bad = []
    if len(txt) > limit:
        bad.append('B1 %d characters > %d' % (len(txt), limit))
    na = sorted({c for c in txt if ord(c) > 126})
    if na:
        bad.append('B2 non-ASCII characters %r' % na)
    m = re.search(r'[\\${}~]|\^\{', txt)
    if m:
        bad.append('B3 LaTeX left in the metadata text: ...%s...' % txt[max(0, m.start() - 30):m.end() + 20])
    if len(txt) < 200:
        bad.append('B4 the abstract is only %d characters' % len(txt))
    if not DRIVE:
        open(os.path.join(HERE, OUT), 'w', encoding='ascii', errors='replace').write(txt + '\n')
    words = len([w for w in txt.split() if re.search(r'[0-9A-Za-z]', w)])
    print('absascii_v437: %d characters, %d words (arXiv limit %d, headroom %d)%s'
          % (len(txt), words, limit, limit - len(txt), '' if DRIVE else ' -> ' + OUT))
    for b in bad:
        print('  FAIL ' + b)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
