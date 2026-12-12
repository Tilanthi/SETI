#!/usr/bin/env python3
"""r42-I: Robin's decision (COORD_NOTES 13:25Z, 11 Dec): the OpenHub acknowledgement is REMOVED from v4.42.
'...whose ALMA observations made this work possible, and OpenHub Research, Thailand, for the TAURUS computing facility on
which the work was carried out.' -> '...whose ALMA observations made this work possible.'  Rest unchanged.
Applied to the installed text and to every source the installers copy from (pristine H text, W03 text), and the
AUTHOR_ACTIONS item 5.  Idempotent; chain root.
"""
import re

RX = re.compile(r'made this work possible, and OpenHub\s+Research, Thailand, for the TAURUS computing facility on\s+'
                r'which the work was carried out\.')
for p in ('sections42/07_backmatter.tex', 'r42inputs/I/H/sections42/07_backmatter.tex',
          'r42inputs/W03/sections42/07_backmatter.tex'):
    s = open(p, encoding='utf-8').read()
    t, n = RX.subn('made this work possible.', s)
    if n:
        open(p, 'w', encoding='utf-8').write(t)
    print('%s: %d replaced; OpenHub left %d' % (p, n, t.count('OpenHub')))
OLD = '5. **Acknowledgements:** "OpenHub Research, Thailand" is kept unchanged pending Robin\'s decision.'
NEW = '5. **Acknowledgements:** the OpenHub Research acknowledgement was removed (Robin\'s decision, 11 Dec 2026).'
for p in ('r42inputs/I/code/i42_author_actions.py', 'AUTHOR_ACTIONS.md'):
    s = open(p, encoding='utf-8').read()
    if OLD in s:
        open(p, 'w', encoding='utf-8').write(s.replace(OLD, NEW))
        print('%s: item 5 updated' % p)
