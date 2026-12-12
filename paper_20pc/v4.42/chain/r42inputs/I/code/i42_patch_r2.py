s = open('r2_r40.py').read()
a = """ck('V5 no overlapping windows of one block within a system', ov == 0, '%d pairs' % ov)"""
b = """# r42-I: two Gaia components of one system read in one EB give the same window twice; r2_prev (P1's hand-off) combines
#   them by max within the block, so those pairs need no joint recovery -- every other overlap still fails
_seen, _shared = {}, 0
for w in WL:
    if w['window_use'] in USE and math.isfinite(F(w['ul6_W'])):
        _k = (w['system'], w['key'].split('|')[1] if '|' in w['key'] else w.get('eb'), round(F(w['key'].split('|')[-1]), 3))
        _shared += _seen.get(_k, 0)
        _seen[_k] = _seen.get(_k, 0) + 1
ck('V5 no overlapping windows of one block within a system (other than one window read toward two components)',
   ov <= _shared, '%d pairs, %d of them one window read toward two components' % (ov, _shared))"""
if '_shared' not in s:
    assert a in s
    open('r2_r40.py', 'w').write(s.replace(a, b, 1))
    print('patched r2_r40.py')
