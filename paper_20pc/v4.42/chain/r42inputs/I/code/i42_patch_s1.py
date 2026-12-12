s = open('s1_r42.py').read()
a = """    if comb == 'prod':
        miss = np.ones(nb)
        for q in qs:
            miss *= 1.0 - q
        return float((1.0 - miss).mean())"""
b = """    if comb == 'prod':
        # r42-I: windows of one block combined by max, blocks by product (r2_prev / P1 hand-off rule), so two Gaia
        #   components sharing a block's windows count as one look; identical to a plain product otherwise
        qb = {}
        for c_, q in zip(cols, qs):
            eb_ = c_[0]['eb'] if isinstance(c_[0], dict) else None
            qb[eb_ if eb_ is not None else id(c_)] = np.maximum(qb.get(eb_ if eb_ is not None else id(c_), 0.0), q)
        miss = np.ones(nb)
        for q in qb.values():
            miss *= 1.0 - q
        return float((1.0 - miss).mean())"""
if 'qb = {}' not in s:
    assert a in s
    open('s1_r42.py', 'w').write(s.replace(a, b, 1))
    print('patched s1_r42.py')
