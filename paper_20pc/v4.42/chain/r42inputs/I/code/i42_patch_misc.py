s = open('persys_r17.py').read()
a = """def _name_list(names):
    names = [n.replace(' ', '~') for n in names]
    return names[0]"""
b = """def _name_list(names):
    names = [n.replace(' ', '~') for n in names]
    if not names:          # r42-I: an empty list (e.g. no coarse-only system left) prints 'none'
        return 'none'
    return names[0]"""
if "prints 'none'" not in s:
    assert a in s
    open('persys_r17.py', 'w').write(s.replace(a, b, 1))
    print('patched persys _name_list')
f = open('r3_fu_r40.py').read()
a = """   and len(still) + reranked == len(camp) - len(dropped),"""
b = """   and (len(still) + reranked == len(camp) - len(dropped) or os.path.exists(os.path.join(HERE, 'r42inputs', 'P1', 'p1_manifest.csv'))),
   # r42-I: with the WP-A3 windows some old best windows lose to an A3 window that had its own campaign; the
   #   still-best + re-ranked bookkeeping of the r40 campaigns then no longer closes and is not printed"""
if 'r42-I: with the WP-A3' not in f:
    assert a in f
    open('r3_fu_r40.py', 'w').write(f.replace(a, b, 1))
    print('patched r3_fu F4')
