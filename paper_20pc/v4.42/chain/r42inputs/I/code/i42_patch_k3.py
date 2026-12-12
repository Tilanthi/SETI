s = open('k3_r41.py').read()
a = """ck('P1 every summary system has all its limit windows read at one star', n_one == N,"""
b = """# r42-I: WP-A3 reads the two Gaia components of a few binaries in the same EBs; such a system is one system with its
#   limit taken over both components' windows (the better component), as r2_prev combines them
_n_comp = sum(1 for s in SYS if len(stars_of[s]) > 1
              and len({w['eb'] for w in BYS[s] if w['star'] == stars_of[s][0]} & {w['eb'] for w in BYS[s] if w['star'] == stars_of[s][1]}) > 0)
ck('P1 every summary system has all its limit windows read at one star (or at the two components of one binary in the same EBs)',
   n_one + _n_comp == N,"""
if '_n_comp' not in s:
    assert a in s
    open('k3_r41.py', 'w').write(s.replace(a, b, 1))
    print('patched k3_r41.py')
s = open('k3_r41.py').read()
a = """    acc = np.ones(nb) if comb == 'prod' else np.zeros(nb)
    for w, cv, pl in cols:"""
b = """    acc = np.ones(nb) if comb == 'prod' else np.zeros(nb)
    _qb = {}   # r42-I: windows of one block combined by max, blocks by product (r2_prev / c4_r40 / P1 hand-off rule)
    for w, cv, pl in cols:"""
c = """        if comb == 'prod':
            acc *= 1.0 - q
        else:
            acc = np.maximum(acc, q)
    return float((1.0 - acc).mean()) if comb == 'prod' else float(acc.mean())"""
d = """        if comb == 'prod':
            _qb[w['eb']] = np.maximum(_qb.get(w['eb'], 0.0), q)
        else:
            acc = np.maximum(acc, q)
    if comb == 'prod':
        for q in _qb.values():
            acc *= 1.0 - q
    return float((1.0 - acc).mean()) if comb == 'prod' else float(acc.mean())"""
if '_qb = {}' not in s:
    assert a in s and c in s
    s = s.replace(a, b, 1).replace(c, d, 1)
e = """                     calibration=CALB.get(w['eb'], 'recalibrated (inferred: re-flagged product, block not in the A5 record)'
                                          if source(w) == 're-flagged' else 'not in record'),"""
f = """                     calibration=CALB.get(w['eb'], 'recalibrated (inferred: re-flagged product, block not in the A5 record)'
                                          if source(w) == 're-flagged' else
                                          ('recalibrated (WP-A3: delivered tables and flags applied)' if w['eb'] in _A3EB
                                           else 'not in record')),   # r42-I"""
if 'WP-A3: delivered tables' not in s:
    assert e in s
    s = s.replace(e, f, 1)
    s = s.replace("stat = []\nfor s in MAINS + POSC:", "_A3EB = {r['eb'] for r in rows(os.path.join(HERE, 'r42inputs', 'P1', 'p1_manifest.csv')) if r.get('status') == 'processed'} \\\n    if os.path.exists(os.path.join(HERE, 'r42inputs', 'P1', 'p1_manifest.csv')) else set()\nstat = []\nfor s in MAINS + POSC:", 1)
open('k3_r41.py', 'w').write(s)
print('patched k3 (block max, A3 calibration)')
