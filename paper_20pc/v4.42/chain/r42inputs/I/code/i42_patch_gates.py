#!/usr/bin/env python3
"""r42-I: gate adjustments for the round-42 paper (idempotent, chain root).
nohand_v437: four classes of definitional literals (not survey quantities) -- the 90/95 per cent levels, the constants of
the occurrence likelihood (0.05, 0.95, "between 0 and 1"), isotope superscripts in molecule names ($^{13}$CO, C$^{18}$O),
the two raised thresholds named in the instructions (T >= 5.25, 5.5; WP-B2 step 4) and 10\\textsuperscript{15} in the
plain-text abstract.  frontback_v437 S2: the validation statement may say 'validated' (the fact, not the word)."""
s = open('nohand_v437.py').read()
anchor = "    ('arxiv', re.compile(r'arXiv:"
add = r"""    # r42-I: definitional literals of the round-42 text (not survey quantities)
    ('conflevel', re.compile(r'\b(?:90|95)' + SP + r'per' + SP + r'cent')),
    ('likelihood', re.compile(r'0\.05(?![\d])|0\.95(?=\\int)|between 0 and 1')),
    ('rthresh', re.compile(r'T\\ge5\.(?:25|5)(?![\d])')),
    ('powtentxt', re.compile(r'10\\textsuperscript\{\d+\}')),
"""
if "('conflevel'" not in s:
    assert anchor in s
    s = s.replace(anchor, add + anchor, 1)
    open('nohand_v437.py', 'w').write(s)
    print('patched nohand_v437.py')
if "('isotope'" not in s:   # before 'index', which would take the first digit of ^{18}
    s = s.replace("ALLOW_CLASSES = [\n", "ALLOW_CLASSES = [\n    ('isotope', re.compile(r'\\$\\^\\{1[38]\\}\\$')),   # r42-I\n", 1)
    open('nohand_v437.py', 'w').write(s)
f = open('frontback_v437.py').read()
a = r"if not re.search(r'(?i)\bvalidation\b', txt[last:]):"
b = r"if not re.search(r'(?i)\bvalidat(?:ion|ed|e)\b', txt[last:]):   # r42-I: the fact, not the word"
if a in f:
    open('frontback_v437.py', 'w').write(f.replace(a, b))
    print('patched frontback_v437.py')

h = open('headline_v437.py').read()
a = "    end6 = min([x for x in (find(r'^ACKNOWLEDG', max(s6, 0)), find(r'^REFERENCES\\s*$', max(s6, 0))) if x > 0] or [len(txt)])"
b = ("    # r42-I: pdftotext may emit the ACKNOWLEDGEMENTS heading right after '6. CONCLUSIONS' (two-column reading order);\n"
     "    #   a heading with no text between does not end the region\n"
     "    end6 = min([x for x in (find(r'^ACKNOWLEDG', max(s6, 0) + 300), find(r'^REFERENCES\\s*$', max(s6, 0))) if x > 0] or [len(txt)])")
if a in h:
    open('headline_v437.py', 'w').write(h.replace(a, b))
    print('patched headline_v437.py')

h = open('headline_v437.py').read()
a = "        R['conclusions'] = txt[s6:end6]"
b = ("        # r42-I: two-column reading order can put the start of the Conclusions before its heading: the region also\n"
     "        #   holds the whole page the heading is on\n"
     "        _p0, _p1 = txt.rfind('\\f', 0, s6) + 1, txt.find('\\f', s6)\n"
     "        R['conclusions'] = txt[_p0:(_p1 if _p1 > 0 else len(txt))] + txt[s6:end6]")
if a in h and '_p0, _p1' not in h:
    open('headline_v437.py', 'w').write(h.replace(a, b))
    print('patched headline_v437.py (conclusions page)')
