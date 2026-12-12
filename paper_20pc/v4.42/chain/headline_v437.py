#!/usr/bin/env python3
"""headline_v437.py -- r37-B0 GATE (Part D): the headline figures agree
across the abstract, Results, Conclusions, tables and figures.

usage: headline_v437.py [PDF] [--config headline_v437.json] [--drive N] [--allow-unset]

For every headline in the config (macro name + the regions that must carry it):
  H1 the macro resolves: its value is the LAST definition in the manuscript's
     own \\input order of numbers/*.tex (the rule adopted_e90._texval uses);
     every declared twin resolves to the same value;
  H2 the typeset PDF text of each required region contains that value
     (regions found by the section NUMBER of the heading, never its words:
     abstract = ABSTRACT .. "1."; results = "4." .. "5."; conclusions =
     "6." .. ACKNOWLEDGEMENTS/REFERENCES; anywhere = whole document, for
     tables and figure captions, which float);
  H3 the source of each required region USES the macro or a twin
     (so the printed value comes from the program, not from a coincidence);
  H4 no unset headline (macro null) unless --allow-unset.
Wording-free: it pins that the fact is stated where Part D requires it,
never the words that state it.
Drives (each must FAIL):  1  one headline's expected value is moved by +1 in its last digit
                          2  a required region is removed from the PDF text
"""
import json
import os
import re
import subprocess
import sys

HERE = os.getcwd()
ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else 0
CFG = sys.argv[sys.argv.index('--config') + 1] if '--config' in sys.argv else 'headline_v437.json'
ARGS = [a for a in ARGS if a not in (CFG, str(DRIVE))]
MAIN = 'technosignatures_40pc_v4.42'
PDF = ARGS[0] if ARGS else MAIN + '.pdf'


def macro_values():
    main = open(os.path.join(HERE, MAIN + '.tex'), encoding='utf-8').read()
    main = re.sub(r'(?<!\\)%[^\n]*', '', main)
    vals = {}
    for m in re.finditer(r'\\input\{([^}]+)\}', main):
        f = m.group(1)
        if f.startswith('sections'):
            continue
        p = os.path.join(HERE, f if f.endswith('.tex') else f + '.tex')
        if not os.path.exists(p):
            continue
        for line in open(p, encoding='utf-8', errors='ignore'):
            for mm in re.finditer(r'\\(?:re)?newcommand\{\\(\w+)\}\{((?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*)\}', line):
                vals[mm.group(1)] = mm.group(2)
    return vals


def value_regex(v):
    """LaTeX macro value -> regex for its typeset, pdftotext-extracted form."""
    v = v.replace('{,}', ',').replace('\\,', ' ').replace('~', ' ')
    v = re.sub(r'\\ensuremath\{(.*)\}', r'\1', v)
    v = v.replace('$', '')
    m = re.fullmatch(r'\s*([\d.,]+)\s*\\times\s*10\^\{?([+\-−]?\d+)\}?\s*', v)
    if m:
        return r'(?<![\d.])' + re.escape(m.group(1)) + r'\s*[×x]\s*10\s*\^?\s*[−\-]?' + re.escape(m.group(2).lstrip('+-−')) + r'(?!\d)'
    v = re.sub(r'\\[a-zA-Z]+\s*', '', v).replace('{', '').replace('}', '')
    if re.fullmatch(r'[\d.,]+', v.strip()):
        return r'(?<![\d.,])' + re.escape(v.strip()) + r'(?![\d])'
    return r'\s+'.join(re.escape(w) for w in v.split())


def regions(txt):
    # r37-I: section headings are ALL-CAPS lines ("4. RESULTS"); an enumerated list item "4. A constant drift..."
    # (the caveats of Sec. 3.3, the Conclusions) matched the old pattern and cut the Results region to nothing.
    def find(rx, start=0):
        m = re.compile(rx, re.M).search(txt, start)
        return m.start() if m else -1
    a = find(r'^ABSTRACT\s*$')
    s1 = find(r'^1\.\s+[A-Z][A-Z ,\-]+\s*$')
    s4 = find(r'^4\.\s+[A-Z][A-Z ,\-]+\s*$', max(s1, 0))
    s5 = find(r'^5\.\s+[A-Z][A-Z ,\-]+\s*$', max(s4, 0))
    s6 = find(r'^6\.\s+[A-Z][A-Z ,\-]+\s*$', max(s5, 0))
    # r42-I: pdftotext may emit the ACKNOWLEDGEMENTS heading right after '6. CONCLUSIONS' (two-column reading order);
    #   a heading with no text between does not end the region
    end6 = min([x for x in (find(r'^ACKNOWLEDG', max(s6, 0) + 300), find(r'^REFERENCES\s*$', max(s6, 0))) if x > 0] or [len(txt)])
    R = {'anywhere': txt}
    if a >= 0 and s1 > a:
        R['abstract'] = txt[a:s1]
    if s4 >= 0 and s5 > s4:
        R['results'] = txt[s4:s5]
    if s6 >= 0:
        # r42-I: two-column reading order can put the start of the Conclusions before its heading: the region also
        #   holds the whole page the heading is on
        _p0, _p1 = txt.rfind('\f', 0, s6) + 1, txt.find('\f', s6)
        R['conclusions'] = txt[_p0:(_p1 if _p1 > 0 else len(txt))] + txt[s6:end6]
    return R


SRC = {'abstract': ['sections42/abstract.tex'], 'results': ['sections42/04_results.tex'],
       'conclusions': ['sections42/06_conclusions.tex']}


def main():
    cfg = json.load(open(os.path.join(HERE, CFG)))
    heads = cfg['headlines']
    vals = macro_values()
    txt = subprocess.run(['pdftotext', PDF, '-'], capture_output=True, text=True).stdout
    R = regions(txt)
    if DRIVE == 2:
        R.pop('results', None)
    bad, ok = [], 0
    for h in heads:
        mac, need = h.get('macro'), h['regions']
        if not mac:
            if '--allow-unset' not in sys.argv:
                bad.append('H4 %s: no macro assigned yet (%s)' % (h['id'], h.get('note', '')))
            else:
                print('  UNSET  %-22s %s' % (h['id'], h.get('note', '')))
            continue
        if mac not in vals:
            bad.append('H1 %s: \\%s is not defined by any \\input macro file' % (h['id'], mac))
            continue
        v = vals[mac]
        for t in h.get('twins', []):
            if vals.get(t) != v:
                bad.append('H1 %s: twin \\%s = %r differs from \\%s = %r' % (h['id'], t, vals.get(t), mac, v))
        if DRIVE == 1 and h is heads[0]:
            v = re.sub(r'(\d)(?!.*\d)', lambda m: str((int(m.group(1)) + 1) % 10), v)
        rx = re.compile(value_regex(v))
        for reg in need:
            if reg not in R:
                bad.append('H2 %s: region %r not found in the PDF text' % (h['id'], reg))
                continue
            if not rx.search(R[reg]):
                bad.append('H2 %s: \\%s = %r not found in the typeset %s' % (h['id'], mac, v, reg))
            for f in SRC.get(reg, []):
                p = os.path.join(HERE, f)
                s = re.sub(r'(?<!\\)%[^\n]*', '', open(p, encoding='utf-8').read()) if os.path.exists(p) else ''
                if not any(re.search(r'\\%s(?![A-Za-z])' % re.escape(m), s) for m in [mac] + h.get('twins', [])):
                    bad.append('H3 %s: %s does not use \\%s%s' % (h['id'], f, mac,
                               ' or a twin' if h.get('twins') else ''))
        ok += 1
        print('  %-22s \\%-22s = %-22s in %s' % (h['id'], mac, v, ', '.join(need)))
    for b in bad:
        print('  FAIL ' + b)
    print('headline_v437: %d headline(s) checked, %d problem(s)' % (ok, len(bad)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
