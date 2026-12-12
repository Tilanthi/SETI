s = open('p2_r42.py').read()
a = "os.path.join(HERE, 'numbers', 'survey_numbers_round4220.tex')"
if a in s:
    open('p2_r42.py', 'w').write(s.replace(a, "os.path.join(HERE, 'numbers/survey_numbers_round4220.tex')"))
    print('patched p2_r42 path literal')
s = open('numbers_check.py').read()
a = "        # r42-I: the integrator's install tools"
b = """        # r42-I: the P1/P2/P3 programs as run on the clusters (frozen; they never read or write the macro layer)
        if any(rel == os.path.join('r42inputs', p_, 'code') or rel.startswith(os.path.join('r42inputs', p_, 'code') + os.sep)
               for p_ in ('P1', 'P2', 'P3')):
            dns[:] = []
            continue
"""
if "for p_ in ('P1', 'P2', 'P3')" not in s:
    assert a in s, 'numbers_check anchor'
    s = s.replace(a, b + a, 1)
    open('numbers_check.py', 'w').write(s)
    print('patched numbers_check (P1/P2/P3 code)')
f = open('frontback_v437.py').read()
a = r"if not re.search(r'(?i)\bvalidat(?:ion|ed|e)\b', txt[last:]):   # r42-I: the fact, not the word"
b = r"if not re.search(r'(?i)\bvalidat(?:ion|ed|e)\b|\bwere tested\b', txt[last:]):   # r42-I: the fact, not the word"
if a in f:
    open('frontback_v437.py', 'w').write(f.replace(a, b))
    print('patched frontback S2 (were tested)')
p = open('r42inputs/I/code/persys_r42.py').read()
if "tabcolsep}{2.5pt}" in p:
    p = p.replace("tabcolsep}{2.5pt}", "tabcolsep}{2.2pt}")
    open('r42inputs/I/code/persys_r42.py', 'w').write(p)
    open('persys_r42.py', 'w').write(p)
    print('persys_r42 tabcolsep 2.2pt')
