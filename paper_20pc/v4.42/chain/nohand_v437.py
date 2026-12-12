#!/usr/bin/env python3
"""nohand_v437.py -- r37-B0 GATE: no hand-typed number in the v4.37 prose.

usage: nohand_v437.py [MAIN.tex] [--allow nohand_allow_v437.json] [--drive N] [--list]

Every digit string in the typeset text of the v4.37 manuscript -- the main
file's body and every sections42/*.tex it \\inputs, running text, captions,
inline and display math, hand-written tables -- must come from a generated
macro (numbers/*.tex) or a generated fragment (tab_*.tex), EXCEPT the explicit
allowlist below.  Successor of v4.36's intsweep.py, which REGISTERED typed
integers by value (88 "literal" entries, several of them measured quantities:
"17 of 57", "44 per cent", "58/75/83 per cent recovery", "639 integrations");
this gate instead allows only CLASSES of digits that are not survey quantities,
by context, plus a short per-value file whose every entry carries a reason.

What is removed before scanning (digits there are not quantities):
  comments; \\label \\ref \\eqref \\autoref \\cite* \\input \\include
  \\includegraphics \\bibitem \\url \\href-target \\texttt{} (file names,
  uids, hashes) \\altaffilmark \\altaffiltext \\hspace \\vspace \\setlength
  \\enlargethispage \\begin{tabular}{colspec} \\begin{table}[pos] and other
  [optional] arguments; \\newcommand/\\renewcommand definitions; the
  preamble and the bibliography.
Allowed classes (context regexes, ALLOW_CLASSES):
  designation  catalogue designations: HD/HR/HIP/GJ/Gl/LHS/LTT/LP/Wolf/Ross/
               BD/CD/CP/G/Luhman/WISE/SCR/TRAPPIST/TOI/Kepler/ALMA J.../Gaia DR3 <id>,
               and Flamsteed numbers before a constellation (61 Vir, 40 Eri)
  band         ALMA receiver bands ("Band 7", "Bands 6 and 7", "Band~3")
  cycle        ALMA Cycle N
  year         a four-digit year 1900-2099; a calendar date (day + month)
  projectcode  ALMA project codes 2019.1.01234.S
  software     software versions after casa/python/numpy/astropy/scipy/astroquery/matplotlib
  wrc          ITU conference names WRC-19, WRC-23
  unitpow      unit exponents ^{-1}, ^{-2}, ^{2}, ^3 (km s^-1, m^2)
  index        subscript labels (EIRP_{90}, P_{90}, C$_3$H$_2$) and one-digit superscripts
  powten       a power of ten 10^{15} (its mantissa, if any, is still scanned)
  mathconst    a bare integer 0-4 inside math (formula constants: /2, 4\pi, >0, =1, ^{1/2})
  antenna      ALMA antenna diameters "12 m" / "7 m" (array names)
  molecule     digits of chemical formulas and transition labels in \\mathrm/\\rm or
               CO(2-1)-style quantum numbers
  arxiv        arXiv identifiers / DOIs
Anything else fails, with file:line and context.  --list prints every allowed
hit by class (for the report).  Exit 1 on any violation.

Drives (each must FAIL):  1  a typed "28 crossings" is appended to the prose
                          2  a typed "1.3e15" in math is appended
                          3  the allowlist file entry for a value is removed
                             from a text that needs it (only if one is used)
"""
import json
import os
import re
import sys

ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else 0
if DRIVE:
    ARGS = [a for a in ARGS if a != str(DRIVE)]
HERE = os.getcwd()
MAIN = ARGS[0] if ARGS else 'technosignatures_40pc_v4.42.tex'
ALLOWF = sys.argv[sys.argv.index('--allow') + 1] if '--allow' in sys.argv else 'nohand_allow_v437.json'
if ALLOWF in ARGS:
    ARGS.remove(ALLOWF)

MONTHS = r'(?:January|February|March|April|May|June|July|August|September|October|November|December)'
CONST = r'(?:And|Ant|Aps|Aql|Aqr|Ara|Ari|Aur|Boo|CMa|CMi|CVn|Cae|Cam|Cap|Car|Cas|Cen|Cep|Cet|Cha|Cir|Cnc|Col|Com|CrA|CrB|Crt|Cru|Crv|Cyg|Del|Dor|Dra|Equ|Eri|For|Gem|Gru|Her|Hor|Hya|Hyi|Ind|LMi|Lac|Leo|Lep|Lib|Lup|Lyn|Lyr|Men|Mic|Mon|Mus|Nor|Oct|Oph|Ori|Pav|Peg|Per|Phe|Pic|PsA|Psc|Pup|Pyx|Ret|Scl|Sco|Sct|Ser|Sex|Sge|Sgr|Tau|Tel|TrA|Tri|Tuc|UMa|UMi|Vel|Vir|Vol|Vul)'
SP = r'(?:\s|~|\\,|\\ )*'
ALLOW_CLASSES = [
    ('isotope', re.compile(r'\$\^\{1[38]\}\$')),   # r42-I
    ('designation', re.compile(r'(?:\b(?:HD|HR|HIP|GJ|Gl|LHS|LTT|LP|Wolf|Ross|BD|CD|CP|G|Luhman|WISE|SCR|TRAPPIST|TOI|Kepler|Gaia' + SP + r'DR3|ALMA' + SP + r'J|J)' + SP + r'[+\-$\\mn{}]*[\dA-Z.+\-{}$\\mn]*\d[\d.+\-]*[A-Za-z]?)')),
    ('designation', re.compile(r'\b\d{1,3}' + SP + CONST + r'\b')),
    ('band', re.compile(r'\bBands?' + SP + r'\d{1,2}(?:' + SP + r'(?:,|and|or|--|-|to)' + SP + r'\d{1,2})*')),
    ('cycle', re.compile(r'\bCycles?' + SP + r'\d{1,2}(?:' + SP + r'(?:,|and|or|--|-|/|to)' + SP + r'\d{1,2})*')),
    ('year', re.compile(r'(?<![\d.])(?:19|20)\d\d(?![\d.])')),
    ('year', re.compile(r'\b\d{1,2}' + SP + MONTHS + r'\b|' + MONTHS + SP + r'\d{1,2}\b')),
    ('projectcode', re.compile(r'\b20\d\d\.[12A]\.\d{5}\.[A-Z]\b')),
    ('software', re.compile(r'(?i)\b(?:casa|python|numpy|astropy|scipy|astroquery|matplotlib|pymupdf|tex\s*live)\}?' + SP + r'\d+(?:\.\d+)*')),
    ('wrc', re.compile(r'\bWRC-\d\d\b')),
    ('index', re.compile(r'_\{?\d+\}?|(?<=[A-Za-z)])\^\{?\d\}?')),
    ('powten', re.compile(r'10\^\{?(?:[+\-]?\d+|\\[A-Za-z]+)\}?')),
    ('unitpow', re.compile(r'\^\{?(?:-|\\minus|−)?[1-4]\}?')),
    ('antenna', re.compile(r'\b(?:12|7)' + SP + r'm\b(?!\w)')),
    ('molecule', re.compile(r'\\(?:mathrm|rm|ce)\{[^{}]*\d[^{}]*\}|\b(?:CO|SO|SiO|HCN|HCO\+|CS|CN|H2O|CH3OH|SO2|HNC|N2H\+|C18O|13CO)' + r'(?:' + SP + r'\$?\(?\$?J?=?' + r'\d+(?:_\{?\d+\}?)?' + SP + r'(?:--|-|–|\\to|\\rightarrow)' + SP + r'\d+(?:_\{?\d+\}?)?\)?)?|\b(?:H2O|CH3OH|SO2|C18O|13CO|HC3N|N2H)\b')),
    # r42-I: definitional literals of the round-42 text (not survey quantities)
    ('conflevel', re.compile(r'\b(?:90|95)' + SP + r'per' + SP + r'cent')),
    ('likelihood', re.compile(r'0\.05(?![\d])|0\.95(?=\\int)|between 0 and 1')),
    ('rthresh', re.compile(r'T\\ge5\.(?:25|5)(?![\d])')),
    ('powtentxt', re.compile(r'10\\textsuperscript\{\d+\}')),
    ('arxiv', re.compile(r'arXiv:\s*\d{4}\.\d{4,5}(?:v\d)?|doi:\s*\S+|\b10\.\d{4,9}/\S+')),
]
STRIP = [
    re.compile(r'(?<!\\)%[^\n]*'),
    re.compile(r'\\(?:newcommand|renewcommand|providecommand)\*?\{\\\w+\}(?:\[\d\])?\{(?:[^{}]|\{[^{}]*\})*\}'),
    re.compile(r'\\(?:label|ref|eqref|autoref|pageref|cref|Cref|citep?|citet|citealt|citealp|citeauthor|citeyear|nocite|input|include|includegraphics|bibitem|url|altaffilmark|altaffiltext|hspace\*?|vspace\*?|setlength|addtolength|enlargethispage|texttt|path|linewidth|columnwidth|textwidth|rule|raisebox|resizebox|scalebox|setcounter|addtocounter|arraystretch|tabcolsep|fontsize|selectfont)(?![A-Za-z])(?:\[[^\]]*\])*(?:\{(?:[^{}]|\{[^{}]*\})*\})*'),
    re.compile(r'\\href\{[^{}]*\}'),
    re.compile(r'\\begin\{(?:tabular\*?|tabularx|array)\}(?:\{[^{}]*\})?\{(?:[^{}]|\{[^{}]*\})*\}'),
    re.compile(r'\\begin\{\w+\*?\}\[[^\]]*\]'),
    re.compile(r'\\\\\[[^\]]*\]'),
    re.compile(r'\[(?:width|height|scale|angle|trim|clip|t|b|h|p|H|htbp|tbp|tb|!htbp|!t)[^\]]{0,60}\]'),
    re.compile(r'\\(?:[a-zA-Z]+)'),          # control-sequence NAMES (\Section2X is not a digit run)
]
MATH = re.compile(r'(?<!\\)\$\$.*?(?<!\\)\$\$|(?<!\\)\$.*?(?<!\\)\$|\\\(.*?\\\)|\\\[.*?\\\]|\\begin\{(equation|align|eqnarray|displaymath)\*?\}.*?\\end\{\1\*?\}', re.S)
TOKEN = re.compile(r'(?<![A-Za-z\d.])\d+(?:\{,\}\d{3}|,\d{3})*(?:\.\d+)?(?:[eE][+\-]?\d+)?')


def blank(s, a, b):
    return s[:a] + re.sub(r'[^\n]', ' ', s[a:b]) + s[b:]


def body_parts():
    """[(filename, text)] for the typeset body: main file between
    \\begin{document} and \\begin{thebibliography}, minus \\input lines, and
    every sections42 file it inputs (in order)."""
    main = open(os.path.join(HERE, MAIN), encoding='utf-8').read()
    i = main.find(r'\begin{document}')
    j = main.find(r'\begin{thebibliography}')
    assert i >= 0, 'no \\begin{document} in ' + MAIN
    pre = re.sub(r'[^\n]', ' ', main[:i + len(r'\begin{document}')])
    mid = main[i + len(r'\begin{document}'):(j if j > 0 else len(main))]
    tail = re.sub(r'[^\n]', ' ', main[j:]) if j > 0 else ''
    parts = [(MAIN, pre + mid + tail)]
    for m in re.finditer(r'^\\input\{(sections42/[^}]+)\}', main, re.M):
        p = os.path.join(HERE, m.group(1) + ('' if m.group(1).endswith('.tex') else '.tex'))
        parts.append((m.group(1) + '.tex', open(p, encoding='utf-8').read()))
    return parts


def scan(parts, allow_vals):
    bad, allowed = [], {}
    for fn, txt in parts:
        if DRIVE == 1 and fn.endswith('04_results.tex'):
            txt += '\nWe find 28 crossings.\n'
        if DRIVE == 2 and fn.endswith('04_results.tex'):
            txt += '\n$1.3\\times10^{15}$\\,W\n'
        orig = txt
        # allowed classes first (on the raw text, so control words are still there)
        for cls, rx in ALLOW_CLASSES:
            for m in rx.finditer(txt):
                if re.search(r'\d', m.group(0)):
                    allowed.setdefault(cls, []).append('%s:%d %s' % (fn, orig.count('\n', 0, m.start()) + 1,
                                                                    ' '.join(m.group(0).split())[:60]))
                    txt = blank(txt, m.start(), m.end())
        # formula constants: a bare 0-4 inside math ($\varpi>0$, $(XX+YY)/2$, $4\pi$, $\sin i=1$, ^{1/2})
        for mm in MATH.finditer(txt):
            for m in re.finditer(r'(?<![\d.])[0-4](?![\d.])', mm.group(0)):
                a = mm.start() + m.start()
                allowed.setdefault('mathconst', []).append('%s:%d %s' % (fn, orig.count('\n', 0, a) + 1,
                                                                        ' '.join(mm.group(0).split())[:60]))
                txt = blank(txt, a, a + 1)
        for key, ent in allow_vals.items():
            rx = re.compile(ent['context'])
            for m in rx.finditer(txt):
                allowed.setdefault('file:' + key, []).append('%s:%d %s' % (fn, orig.count('\n', 0, m.start()) + 1, m.group(0)[:60]))
                txt = blank(txt, m.start(), m.end())
        for rx in STRIP:
            for m in list(rx.finditer(txt))[::-1]:
                txt = blank(txt, m.start(), m.end())
        for m in TOKEN.finditer(txt):
            ln = orig.count('\n', 0, m.start()) + 1
            line = orig.split('\n')[ln - 1]
            bad.append((fn, ln, m.group(0), ' '.join(line.split())[:140]))
    return bad, allowed


def main():
    allow_vals = {}
    if os.path.exists(os.path.join(HERE, ALLOWF)):
        allow_vals = json.load(open(os.path.join(HERE, ALLOWF)))
        for k, e in allow_vals.items():
            assert e.get('reason') and e.get('context'), 'allowlist entry %s needs "context" (regex) and "reason"' % k
    if DRIVE == 3:
        if not allow_vals:
            print('nohand_v437: drive 3 cannot drive (no allowlist file entries)')
            return 1
        allow_vals.pop(sorted(allow_vals)[0])
    parts = body_parts()
    bad, allowed = scan(parts, allow_vals)
    nal = sum(len(v) for v in allowed.values())
    print('nohand_v437: %s + %d sections42 file(s); %d hand-typed digit string(s); %d allowed by class (%s); '
          'allowlist file %d entr%s'
          % (MAIN, len(parts) - 1, len(bad), nal,
             ', '.join('%s %d' % (k, len(v)) for k, v in sorted(allowed.items())),
             len(allow_vals), 'y' if len(allow_vals) == 1 else 'ies'))
    if '--list' in sys.argv:
        for k, v in sorted(allowed.items()):
            for h in v:
                print('  ALLOWED %-12s %s' % (k, h))
    for fn, ln, tok, ctx in bad:
        print('  FAIL %s:%d  %r  | %s' % (fn, ln, tok, ctx))
    if bad:
        print('nohand_v437: FAIL (%d)' % len(bad))
        return 1
    print('nohand_v437: PASS')
    return 0


if __name__ == '__main__':
    sys.exit(main())
