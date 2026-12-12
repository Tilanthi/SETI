s = open('c4_r40.py').read()
a = """    miss = np.ones(nb)
    for w, cv, pl in cols:"""
b = """    miss = np.ones(nb)
    _qb = {}   # r42-I: r2_prev's rule (P1 hand-off) -- windows of one block are combined by max, blocks by product,
    #            so two Gaia components that share a block's windows are not counted as two looks
    for w, cv, pl in cols:"""
c = """        miss *= 1.0 - q
    return float((1.0 - miss).mean())"""
d = """        _qb[w['eb']] = np.maximum(_qb.get(w['eb'], 0.0), q)
    for q in _qb.values():
        miss *= 1.0 - q
    return float((1.0 - miss).mean())"""
if '_qb' not in s:
    assert a in s and c in s
    s = s.replace(a, b, 1).replace(c, d, 1)
    open('c4_r40.py', 'w').write(s)
    print('patched c4_r40.py')
