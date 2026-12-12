s = open('k1_r41.py').read()
a = "tsk = {r['key']: r for r in TS}\n"
b = """tsk = {r['key']: r for r in TS}
# r42-I: the WP-A3 coarse windows read at the star are not in the frozen r41 statistic table; their statistic at the star
#   is P1's re-extraction (r42inputs_P1/reext_windows_all_r42.csv): the largest unattributed group (crossings 'f:T:U'
#   and weaker unattributed cells), else none
_RXA = {}
for _r in csv.DictReader(open(os.path.join(HERE, 'r42inputs_P1', 'reext_windows_all_r42.csv'))):
    _tu = [float(c.split(':')[1]) for c in (_r['new_crossings'] or '').split() if c.split(':')[2] == 'U'] + \\
          [float(c.split(':')[1]) for c in (_r['weaker_unattributed'] or '').split()]
    _RXA[(_r['eb'], round(float(_r['nu_lo_GHz']), 3))] = max(_tu) if _tu else float('nan')
for _w in WL:
    if _w['key'] not in tsk:
        _k = (_w['eb'], round(float(_w['key'].split('|')[-1]), 3))
        if _k in _RXA:
            tsk[_w['key']] = dict(T_unattr_max=str(_RXA[_k]))
"""
c = "bad3 = [k for k, _ in NAMED if k not in CO] + [k for k in CO if k not in dict(NAMED)]"
d = """bad3 = [k for k, _ in NAMED if k not in CO]
# r42-I: coarse-only systems added by WP-A3 have limits but no macro of their own (the text names only the NAMED ones)
NEW_CO = [k for k in CO if k not in dict(NAMED)]"""
if '_RXA' not in s:
    assert a in s and c in s
    s = s.replace(a, b, 1).replace(c, d, 1)
    open('k1_r41.py', 'w').write(s)
    print('patched k1_r41.py')
