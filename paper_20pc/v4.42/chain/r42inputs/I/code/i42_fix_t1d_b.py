t = open('t1d_basis_r39.py').read()
a = """def _caller_row():
    \"\"\"r42-I: the window object the calling generator is visiting (a shared window's two rows are two objects).\"\"\"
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
    return None"""
b = """def _caller_row(eb=None):
    \"\"\"r42-I: the window object the calling generator is visiting (a shared window's two rows are two objects): the
    first of its loop variables that is a dict for this EB.\"\"\"
    import inspect
    f = inspect.currentframe().f_back
    while f is not None and f.f_globals.get('__name__') == __name__:
        f = f.f_back
    if f is None:
        return None
    for nm in ('rec', 'w', 'q', 'r', 'row'):
        o = f.f_locals.get(nm)
        if isinstance(o, dict) and (eb is None or o.get('eb') == eb):
            return o
    return None"""
assert a in t
t = t.replace(a, b).replace("                    o = _caller_row()\n", "                    o = _caller_row(e)\n")
open('t1d_basis_r39.py', 'w').write(t)
print('ok')
