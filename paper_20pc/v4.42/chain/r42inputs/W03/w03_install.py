#!/usr/bin/env python3
r"""Install the v0.3 writer text (run in the chain root, AFTER r42inputs/I/code/i42_install.py).

Source: r42inputs/W03/sections42/*.tex = the installed round-42 text after the v0.3 writer round (referee merge,
voice, hygiene, author details). It still carries the provisional \WdProv... macros of the P1/P2 slots.

Steps
  1. Each \WdProv... token (and the compound '$\WdProvEeWide$--$\WdProvEeNarrow$\,W' of slot P2-17) is replaced by
     the CURRENT value of its slot in r42inputs/I/slotmap_r42.json (token -> slot table frozen in prov_slots.json).
     Before phase 2 the slot values are the same provisional macros, so nothing changes; after mk_slotmap FINAL they
     are the producers' macros or sentences.
  2. Guard: every macro token of the freshly installed i42 text (sections42/*.tex as written by i42_install) must
     still occur in the W03 text, except the tokens listed in removed_tokens.json (duplicate caveats deleted by the
     writer). A slot whose value changed in phase 2 to a new macro therefore FAILS here instead of being lost:
     then re-run the writer step or add the new token to the W03 text by hand.
  3. sections42/*.tex are overwritten by the mapped W03 text.
  4. Main tex (written by i42_install): author details of R. Dey (OpenKalki) replace the \GlennDeyAffil placeholder,
     and PDF metadata are set. \GlennDOI and \GlennHumanChecks stay placeholders.
"""
import glob
import json
import os
import re
import sys

W = 'r42inputs/W03'
MAIN = 'technosignatures_40pc_v4.42.tex'
FINAL = os.environ.get('FINAL', '0') == '1'
TOK = re.compile(r'\\[A-Za-z]+')


def fail(msg):
    print('w03_install FAILED: ' + msg)
    raise SystemExit(1)


slots = json.load(open('r42inputs/I/slotmap_r42.json'))['slots']
prov = json.load(open(os.path.join(W, 'prov_slots.json')))          # {"tokens": {tok: slot}, "compound": {str: slot}}
removed = set(json.load(open(os.path.join(W, 'removed_tokens.json')))['tokens'])


def protect(rep, s, k):
    # a replacement ending in a control word swallows the following space or letter (same rule as i42_install.fill)
    if re.search(r'\\[A-Za-z]+$', rep) and k < len(s) and (s[k] in ' \n' or s[k].isalpha()):
        return rep + '{}'
    return rep


def map_prov(s):
    held = []
    for comp, sid in prov['compound'].items():
        if comp in s:
            s = s.replace(comp, '\x00%d\x00' % len(held))
            held.append(slots[sid])
    out, last = [], 0
    for m in re.finditer(r'\\(WdProv[A-Za-z]+)(?![A-Za-z])(\{\})?', s):
        sid = prov['tokens'].get(m.group(1))
        if sid is None:
            fail('unknown provisional token \\%s' % m.group(1))
        rep = slots[sid]
        out.append(s[last:m.start()])
        if m.group(2):                       # token was written as \WdProvX{}: keep the protection
            rep = rep + ('{}' if re.search(r'\\[A-Za-z]+$', rep) else '')
            out.append(rep)
        else:
            out.append(protect(rep, s, m.end()))
        last = m.end()
    out.append(s[last:])
    s = ''.join(out)
    for i, v in enumerate(held):
        s = s.replace('\x00%d\x00' % i, v)
    return s


new = {}
for p in sorted(glob.glob(os.path.join(W, 'sections42', '*.tex'))):
    fn = os.path.basename(p)
    s = map_prov(open(p, encoding='utf-8').read())
    if FINAL and 'WdProv' in s:
        fail('FINAL=1 but %s still uses a provisional macro' % fn)
    new[fn] = s

inst = {os.path.basename(p): open(p, encoding='utf-8').read() for p in glob.glob('sections42/*.tex')}
if set(inst) != set(new):
    fail('file sets differ: i42 %s vs W03 %s' % (sorted(inst), sorted(new)))
t_old = set(TOK.findall(''.join(inst.values())))
t_new = set(TOK.findall(''.join(new.values())))
lost = sorted(t for t in t_old - t_new if t[1:] not in removed and t not in removed)
if lost:
    fail('macro tokens of the installed text missing from the W03 text: %s' % ' '.join(lost))
for fn, s in new.items():
    open(os.path.join('sections42', fn), 'w', encoding='utf-8').write(s)

m = open(MAIN, encoding='utf-8').read()
A_OLD = r'\newcommand{\GlennDeyAffil}{\textbf{[Authors: affiliation of R.~Dey]}}'
A_NEW = r'\newcommand{\GlennDeyAffil}{OpenKalki, P73 CIT Road, Entally, Kolkata 700014, West Bengal, India}'
F_OLD = r'\altaffiltext{3}{\GlennDeyAffil}'
F_NEW = r'\altaffiltext{3}{\GlennDeyAffil; openkalki@proton.me; ORCID 0009-0008-5169-2461}'
H_RX = re.compile(r'\\hypersetup\{hidelinks\}[^\n]*')
H_NEW = r'\hypersetup{hidelinks,pdfauthor={Glenn J. White, Robin Dey},pdftitle={An Archival ALMA Search for Unresolved Spectral-Carrier Technosignatures toward Stars within 40 pc}}'
for old, nw in ((A_OLD, A_NEW), (F_OLD, F_NEW)):
    c = m.count(old)
    if c != 1 and m.count(nw) != 1:
        fail('main tex: %r occurs %d times' % (old[:50], c))
    m = m.replace(old, nw)
if len(H_RX.findall(m)) == 1:
    m = H_RX.sub(lambda _x: H_NEW, m)
elif H_NEW not in m:
    fail('main tex: \\hypersetup{hidelinks} line not found')
for bad in ('VBRL', 'Chiang Mai', 'Huay Kaew'):
    if bad in m or any(bad in s for s in new.values()):
        fail('old affiliation text %r still present' % bad)
open(MAIN, 'w', encoding='utf-8').write(m)
print('w03_install: %d sections installed from %s (FINAL=%d); author details and PDF metadata set'
      % (len(new), W, FINAL))
