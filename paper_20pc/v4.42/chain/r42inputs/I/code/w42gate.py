#!/usr/bin/env python3
r"""w42gate.py -- r42-I gates for the round-42 paper (run in the chain root after the PDF is typeset).

  G1  no unfilled slot: no \TODO in the main tex or sections42/; with FINAL=1 also no provisional macro (\WdProv...)
      and no \input of round 4279.  Author placeholders: exactly the three named macros \GlennHumanChecks, \GlennDOI,
      \GlennDeyAffil may remain (each defined once, nothing else of that family).
  G2  history words (instructions Part 0.1) in the RENDERED text (pdftotext of the PDF, hyphenation joined) and in
      the arXiv abstract: hard FAIL on re-extract*, reprocess*, refresh*, re-read, 'added later', 'added last',
      revised, updated, previously, originally, version / v<digits>.<digits>, referee*; the words 'now' and 'again'
      are listed for manual review (printed with context, not a failure).
  G3  the arXiv abstract metadata string, generated here from sections42/abstract.tex with every macro expanded from
      the macro layer (written to abstract_arxiv_r42.txt): plain ASCII, no LaTeX left, <= 1,500 characters.
  G4  no appendix: no \appendix / appendix environment in the source, no 'Appendix' heading in the rendered text.
  (every number traced to a macro = nohand_v437.py in gate_v437.sh, the B6 audit's backbone)
Drives: --drive N (1..4) injects one defect into the checked material and must FAIL.
"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
MAIN = 'technosignatures_40pc_v4.42'
FINAL = os.environ.get('FINAL', '0') == '1'
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else 0
ABS_MAX = 1500
FAIL = []
GLENN = {'GlennHumanChecks', 'GlennDOI', 'GlennDeyAffil'}


def ck(label, ok, detail=''):
    print('  %-60s %s  %s' % (label, 'PASS' if ok else 'FAIL', detail))
    if not ok:
        FAIL.append(label.split()[0])


def strip_comments(s):
    return re.sub(r'(?<!\\)%.*', '', s)


def sources():
    main = open(MAIN + '.tex', encoding='utf-8').read()
    secs = re.findall(r'\\input\{(sections42/[^}]+)\}', main)
    out = {MAIN + '.tex': main}
    for s in secs:
        p = s if s.endswith('.tex') else s + '.tex'
        out[p] = open(p, encoding='utf-8').read()
    return out


SRC = sources()
if DRIVE == 1:
    SRC['sections42/04_results.tex'] += '\n\\TODO{drive}\n'
if DRIVE == 4:
    SRC['sections42/06_conclusions.tex'] += '\n\\appendix\n'

# ---- G1 -------------------------------------------------------------------------------------------------------------
todo = [(f, m.start()) for f, s in SRC.items() for m in re.finditer(r'\\TODO\{', strip_comments(s))
        if not (f == MAIN + '.tex' and strip_comments(s)[max(0, m.start() - 20):m.start()].endswith('\\newcommand{'))]
ck('G1a no \\TODO slot left in the manuscript', not todo, '%d left' % len(todo))
prov = [f for f, s in SRC.items() if 'WdProv' in strip_comments(s)]
prov_in = 'survey_numbers_round4279' in strip_comments(SRC[MAIN + '.tex'])
if FINAL:
    ck('G1b FINAL: no provisional macro (\\WdProv) and no round 4279', not prov and not prov_in,
       'provisional in %s; round 4279 input %s' % (prov, prov_in))
else:
    print('  G1b (not FINAL) provisional macros used in: %s' % (', '.join(sorted(prov)) or 'none'))
gdef = re.findall(r'\\newcommand\{\\(Glenn[A-Za-z]*)\}', strip_comments(SRC[MAIN + '.tex']))
guse = set(re.findall(r'\\(Glenn[A-Za-z]*)', ''.join(strip_comments(s) for s in SRC.values())))
ck('G1c author placeholders: exactly the three named macros', sorted(gdef) == sorted(GLENN) and guse <= GLENN,
   'defined %s, used %s' % (sorted(gdef), sorted(guse)))

# ---- rendered text ----------------------------------------------------------------------------------------------------
txt = subprocess.run(['pdftotext', '-nopgbrk', MAIN + '.pdf', '-'], capture_output=True, text=True).stdout
if not txt.strip():
    ck('G0 PDF text extracted', False, MAIN + '.pdf missing or empty')
txt = re.sub(r'-\n(?=[a-z])', '', txt)            # join hyphenation at line ends
flat = re.sub(r'\s+', ' ', txt)
if DRIVE == 2:
    flat += ' the spectra were reprocessed '

# ---- G3: the arXiv abstract -----------------------------------------------------------------------------------------
def macro_layer():
    vals = {}
    rx = re.compile(r'\\(?:newcommand|renewcommand|providecommand)\{\\([A-Za-z]+)\}\{((?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*)\}')
    for f in sorted(os.listdir('numbers')):
        if f.startswith('survey_numbers') and f.endswith('.tex') and '_drive' not in f:
            for line in open(os.path.join('numbers', f), encoding='utf-8', errors='ignore'):
                if not line.lstrip().startswith('%'):
                    for m in rx.finditer(line):
                        if m.group(2) != '':
                            vals[m.group(1)] = m.group(2)
    return vals


V = macro_layer()
ab = strip_comments(SRC['sections42/abstract.tex'])
ab = ab[ab.index('\\begin{abstract}') + len('\\begin{abstract}'):ab.index('\\end{abstract}')]
for _ in range(10):
    ab2 = re.sub(r'\\([A-Za-z]+)(\{\})?', lambda m: V.get(m.group(1), m.group(0)), ab)
    if ab2 == ab:
        break
    ab = ab2
rep = [(r'\\textsuperscript\{([^}]*)\}', r'^\1'), (r'\\times', ' x '), (r'\^\{([^}]*)\}', r'^\1'), (r'\\,', ' '),
       (r'~', ' '), (r'\{\}', ''), (r'\\%', '%'), (r'---', '-'), (r'--', '-'), (r'\$', ''), (r"``|''", '"')]
for a, b in rep:
    ab = re.sub(a, b, ab)
ab = re.sub(r'\s+', ' ', ab).strip()
ab = re.sub(r'(\d) x 10\^', r'\1x10^', ab)
if DRIVE == 3:
    ab += ' \\SurvFreqLoA'
if not DRIVE:
    open('abstract_arxiv_r42.txt', 'w').write(ab + '\n')
left = re.findall(r'\\[A-Za-z]+|[{}$\\]', ab)
nonascii = [c for c in ab if ord(c) > 126]
ck('G3a arXiv abstract: no LaTeX left, ASCII only', not left and not nonascii,
   'left %s non-ASCII %s' % (left[:5], nonascii[:5]))
ck('G3b arXiv abstract <= %d characters' % ABS_MAX, len(ab) <= ABS_MAX, '%d characters, %d words'
   % (len(ab), len(ab.split())))

# ---- G2 -------------------------------------------------------------------------------------------------------------
HARD = [r're-?extract\w*', r'reprocess\w*', r'refresh\w*', r're-read\w*', r'added later', r'added last', r'revised',
        r'updated?', r'previously', r'originally', r'version', r'v\d+\.\d+', r'referee\w*']
hits = []
for w in HARD:
    for m in re.finditer(r'\b' + w + r'\b', flat + ' || ' + ab, re.I):
        hits.append('%s: ...%s...' % (w, (flat + ' || ' + ab)[max(0, m.start() - 50):m.end() + 30]))
ck('G2a no history words in the rendered text or the abstract', not hits, '%d hit(s)' % len(hits))
for h in hits[:20]:
    print('      ' + h)
soft = [(m.group(0), flat[max(0, m.start() - 60):m.end() + 40]) for m in re.finditer(r'\b(now|again)\b', flat, re.I)]
print('  G2b manual review (%d): the words now / again' % len(soft))
for w, c in soft:
    print('      [%s] ...%s...' % (w, c))

# ---- G4 -------------------------------------------------------------------------------------------------------------
apx_src = [f for f, s in SRC.items() if re.search(r'\\appendix\b|\\begin\{appendix', strip_comments(s))]
apx_txt = re.findall(r'\bAppendix\b|\bAPPENDIX\b', flat)
ck('G4 no appendix (source and rendered text)', not apx_src and not apx_txt,
   'source %s, text %d' % (apx_src, len(apx_txt)))

if FAIL:
    print('FAILED: w42gate %s' % ' '.join(FAIL))
    raise SystemExit(1)
print('w42gate: ALL PASS (abstract %d characters)' % len(ab))
