#!/usr/bin/env python3
"""r42-I WP-B5: the deposit's reproduction registry for the round-42 article (idempotent; chain root).

* New deposited program candidate_counts.py (from r42inputs/I/code/): rebuilds the candidate counts the article prints
  from candidates/candidate_table.csv; registered in reproduce.py, zdeposit CODE/README/ART_VALUES and int_misc PHRASE.
* int_misc_v437 R4: three record programs whose quantities the round-42 article no longer prints (the class factor,
  the channel-response ratios, the cross-star coincidence counts) stay in the deposit and in reproduce.py as checks of
  the deposited tables against the build, declared DEPOSIT-ONLY (reason below); every other program must still print
  at a label the manuscript defines.
"""
import os
import re
import shutil

DEPOSIT_ONLY = {'completeness.py': 'class factor: the round-42 text prints the injection factors of s1_r42 instead',
                'response_ratio.py': 'channel-response ratios: not printed in the round-42 text (deposited check)',
                'coincidences.py': 'cross-star coincidence counts: the round-42 text states the interference test in '
                                   'words (deposited check)'}
ART = [('candidates outside the full mask (main sample)', 'SsNOutFull'),
       ('candidates outside the pre-inspection mask (main sample)', 'SsNOutPre'),
       ('secondary peaks outside the mask', 'SsNSecFull'),
       ('spectral windows with two candidates outside the mask', 'SsNTwoWin'),
       ('strongest candidate outside the full mask, T', 'SsStrongT'),
       ('12 m candidates at T >= 5.25 outside the full mask', 'SsNTwlFiveQ'),
       ('12 m candidates at T >= 5.25 outside the pre-inspection mask', 'SsNTwlFiveQPre')]
ch = []
shutil.copy('r42inputs/I/code/candidate_counts.py', 'zdeposit_code/candidate_counts.py')

r = open('zdeposit_code/reproduce.py').read()
if "'candidate_counts.py'" not in r:
    r = r.replace("'coincidences.py', 'revised_analyses.py']", "'coincidences.py', 'revised_analyses.py',\n            'candidate_counts.py']", 1)
    assert "'candidate_counts.py'" in r, 'reproduce.py PROGRAMS anchor'
    open('zdeposit_code/reproduce.py', 'w').write(r)
    ch.append('reproduce.py PROGRAMS')

z = open('zdeposit.py').read()
if "('candidate_counts.py'," not in z:
    a = "    ('reproduce.py',\n"
    assert a in z, 'CODE anchor'
    z = z.replace(a, "    ('candidate_counts.py',\n     'the candidate counts the article prints (outside each mask, secondary peaks, windows with two candidates, the "
                     "strongest candidate, the 12 m candidates at T >= 5.25), rebuilt from "
                     "candidates/candidate_table.csv'),\n" + a, 1)
    a = "python3 coincidences.py           # the observed cross-star coincidence counts (sky frequencies of all records)\n"
    assert a in z, 'README anchor'
    z = z.replace(a, a + "python3 candidate_counts.py       # the candidate counts of the candidate table\n", 1)
    z = z.replace("python3 reproduce.py              # the next seven,", "python3 reproduce.py              # the next eight,", 1)
    a = "ART_VALUES = [\n"
    rows = ''.join("    ('candidate_counts.py', '', %r, %r),\n" % (q, m) for q, m in ART)
    z = z.replace(a, a + "    # r42-I (WP-B5): the candidate counts of the round-42 candidate table\n" + rows, 1)
    open('zdeposit.py', 'w').write(z)
    ch.append('zdeposit CODE/README/ART_VALUES')

m = open('int_misc_v437.py').read()
if "'candidate_counts.py'" not in m:
    a = "    'revised_analyses.py':"
    assert a in m, 'PHRASE anchor'
    m = m.replace(a, "    'candidate_counts.py': 'the candidate counts',\n" + a, 1)
    a = "ck('R4 every program\\'s quantities are printed somewhere, at a label the '"
    assert a in m, 'R4 anchor'
    dep = ("#: r42-I (WP-B5): programs kept as checks of the deposited tables whose quantities the round-42 article does not\n"
           "#:   print; they still run in reproduce.py and must agree with the build (V11), but are not located in the text\n"
           "DEPOSIT_ONLY = %r\n"
           "for _p in DEPOSIT_ONLY:\n"
           "    if WHERE.get(_p) is None:\n"
           "        WHERE[_p] = 'deposit'\n" % DEPOSIT_ONLY)
    m = m.replace(a, dep + a, 1)
    m = m.replace("all(w is not None and all(x in LABELS for x in (w if isinstance(w, tuple) else (w,))) for w in WHERE.values()),",
                  "all(w is not None and (w == 'deposit' or all(x in LABELS for x in (w if isinstance(w, tuple) else (w,))))"
                  " for w in WHERE.values()),", 1)
    a = "def ref(lab):\n"
    assert a in m, 'ref anchor'
    m = m.replace(a, a + "    if lab == 'deposit':   # r42-I: deposit-only checks\n        return 'checks of the deposited tables'\n", 1)
    open('int_misc_v437.py', 'w').write(m)
    ch.append('int_misc PHRASE + R4 deposit-only')
print('i42_patch_b5: %s' % (', '.join(ch) or 'nothing to do'))
