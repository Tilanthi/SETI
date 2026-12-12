import re
t = open('t1d_basis_r39.py').read()
old_start = t.index("def _cells(eb, lo):")
old_end = t.index("    return None", old_start) + len("    return None")
new = '''def _caller_row():
    """r42-I: the window object the calling generator is visiting (a shared window's two rows are two objects)."""
    import inspect
    f = inspect.currentframe().f_back
    while f is not None and f.f_globals.get('__name__') == __name__:
        f = f.f_back
    if f is None:
        return None
    for nm in ('w', 'rec', 'q', 'r', 'row'):
        o = f.f_locals.get(nm)
        if isinstance(o, dict):
            return o
    return None


_ROWCOMP = {}


def _cells(eb, lo, comp=None):
    for (e, l), v in CELLS.items():
        if e == eb and abs(l - float(lo)) < 0.002:
            c = _COMP.get((e, l), [v])
            if len(c) > 1:
                # r42-I: two Gaia components share the window (two identical rows of the window table): component k
                #   goes to the k-th distinct row object seen for this window (table order on the first pass)
                if comp is None:
                    o = _caller_row()
                    seen = _ROWCOMP.setdefault((e, l), {})
                    comp = seen.setdefault(id(o), len(seen)) if o is not None else 0
                return c[comp % len(c)]
            return v
    return None'''
t = t[:old_start] + new + t[old_end:]
t = t.replace("_SEEN = {}\n", "")
t = t.replace("    return sum(reext_star(e, l)[1] for (e, l) in CELLS for _ in _COMP.get((e, l), [None]))   # r42-I: every component",
              "    return sum(_star_of(_cells(e, l, k))[1] for (e, l) in CELLS for k in range(len(_COMP.get((e, l), [None]))))   # r42-I: every component")
open('t1d_basis_r39.py', 'w').write(t)
t = open('t1d_basis_r39.py').read()
a = """    v = _cells(eb, lo)
    if v is None or not v['cross']:
        return 0, len(v['weaker']) if v else 0, 0
    big = max(v['cross'])
    weak = len(v['weaker']) + sum(1 for c in v['cross'] if c is not big and c[1] == 'U')
    return int(big[1] == 'U'), weak, int(big[1] == 'A' and weak > 0)
"""
b = """    return _star_of(_cells(eb, lo))


def _star_of(v):
    if v is None or not v['cross']:
        return 0, len(v['weaker']) if v else 0, 0
    big = max(v['cross'])
    weak = len(v['weaker']) + sum(1 for c in v['cross'] if c is not big and c[1] == 'U')
    return int(big[1] == 'U'), weak, int(big[1] == 'A' and weak > 0)
"""
assert a in t
t = t.replace(a, b, 1)
# reext_new_unattributed already per component via _COMP
open('t1d_basis_r39.py', 'w').write(t)
print('t1d patched')
