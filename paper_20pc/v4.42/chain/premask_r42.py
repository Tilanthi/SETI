#!/usr/bin/env python3
r"""The PRE-INSPECTION line mask of FREEZE_r42.md section 2 (F0-D1), as a module.

M1 = the fifteen-transition dictionary of the search code of 2026-08-30
(ALMA_Technosignatures_40pc/code/pipeline/search/seti_drift_search_generic.py:95-101, KNOWN_LINES_GHZ).
For each dictionary frequency that lies inside a searched island, every entry of the frozen line list
(maskcat_v412.MASK, built from r11inputs/linelist_v412.json) of the SAME species whose rest frequency lies within
+-50 km/s of it is taken, so a hyperfine group counts whole, exactly as in the full mask.  No [C I], no H30alpha, no
further transitions of the query, no SO, no atmospheric screen (M2-M5 are post-inspection).  Applied with R1-R3
(+-50 km/s, stellar frame, control maxima on their own channel) -- by the caller, which uses the dict PRE in place of
maskframe_v411.TRANS.

Freeze assertion: each in-island dictionary frequency matches its strongest entry (largest Einstein A) to < 1 MHz.

    import premask_r42 as pm; pm.PRE  -> {key: (f_rest_GHz, tex)}  (a subset of maskframe_v411.TRANS)
    python3 premask_r42.py            -> prints the list and the checks
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import maskcat_v412 as mc  # noqa: E402

C_KMS = 299792.458
HALF = 50.0
#: verbatim from seti_drift_search_generic.py:95-101 (dated 2026-08-30; md5 of the S0830 copy in the freeze)
KNOWN_LINES_GHZ = {
    'CO(1-0)': 115.271, 'CO(2-1)': 230.538, 'CO(3-2)': 345.796,
    'CO(4-3)': 461.041, 'CO(6-5)': 691.473, '13CO(2-1)': 220.399,
    'C18O(2-1)': 219.560, 'HCN(1-0)': 88.632, 'HCN(3-2)': 265.886,
    'HCO+(1-0)': 89.189, 'HCO+(3-2)': 267.558, 'CS(5-4)': 244.936,
    'CN(1-0)': 113.491, 'SiO(5-4)': 217.105, 'H2CO': 218.222,
}
SRC = os.path.join(HERE, 'ALMA_Technosignatures_40pc', 'code', 'pipeline', 'search', 'seti_drift_search_generic.py')


def _spec(name):
    return re.split(r'\(', name)[0]


def _check_source():
    """The dictionary above is the one in the deposited search code (when the deposit is present)."""
    if not os.path.exists(SRC):
        return None
    src = open(SRC).read()
    i = src.index('KNOWN_LINES_GHZ = {')
    body = src[i:src.index('}', i) + 1]
    d = eval(body.split('=', 1)[1])  # noqa: S307  (a literal dict in our own deposited code)
    return d == KNOWN_LINES_GHZ


ISL = [tuple(x) for x in mc.json.load(open(mc.FROZEN))['islands']]


def in_island(f):
    return any(lo <= f <= hi for lo, hi in ISL)


def build():
    pre, groups = {}, {}
    for name, fd in KNOWN_LINES_GHZ.items():
        sp = _spec(name)
        if not in_island(fd):
            groups[name] = dict(f_dict=fd, in_island=False, entries=[])
            continue
        ent = [(k, v) for k, v in mc.MASK.items() if v['spec'] == sp
               and abs((v['f'] - fd) / fd * C_KMS) <= HALF]
        groups[name] = dict(f_dict=fd, in_island=True, entries=[k for k, _ in ent])
        if ent:
            strongest = max(ent, key=lambda kv: kv[1]['aij'] if kv[1]['aij'] == kv[1]['aij'] else -99)
            groups[name]['f_strongest'] = strongest[1]['f']
            groups[name]['strongest'] = strongest[0]
        for k, v in ent:
            pre[k] = (v['f'], v['tex'])
    return pre, groups


PRE, GROUPS = build()
#: freeze checks
_bad = [n for n, g in GROUPS.items() if g['in_island'] and
        (not g['entries'] or abs(g['f_strongest'] - g['f_dict']) * 1e3 >= 1.0)]
assert not _bad, ('pre-inspection dictionary frequency without a matching strongest entry (< 1 MHz)', _bad)
assert set(PRE) <= set(mc.MASK), 'the pre-inspection mask must be nested in the full mask'

if __name__ == '__main__':
    ok = _check_source()
    print('dictionary = deposited search code: %s' % ok)
    for n, g in GROUPS.items():
        print('  %-10s %8.3f  in island %-5s  strongest %-28s %s  entries %d %s'
              % (n, g['f_dict'], g['in_island'], g.get('strongest', '-'),
                 ('%.6f' % g['f_strongest']) if 'f_strongest' in g else '-', len(g['entries']), g['entries']))
    print('PRE: %d entries / %d dictionary lines in islands / full mask %d entries'
          % (len(PRE), sum(g['in_island'] for g in GROUPS.values()), len(mc.MASK)))
