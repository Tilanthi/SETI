s = open('persys_r17.py').read()
old = """        # r42-I: a window shared by two Gaia components has one D-SIGN row per component -- take this system's
        _wks = [w for w in wk if w.get('system') == d['sid']]
        wk = _wks or wk
"""
new = """        # r42-I: a window shared by two Gaia components of one system has one D-SIGN row per component; the system's
        #   limit is the better of the two (t4_clean_r39 takes the minimum), so take that component's row
        if len(wk) > 1 and all(DS.factor(w) is not None for w in wk):
            wk = sorted(wk, key=lambda w: DS.factor(w))
"""
if old in s:
    s = s.replace(old, new, 1)
elif 'take that component' not in s:
    a = """        assert wk, ('P39b no D-SIGN row for', d['sid'], bw['eb'], nlo)
        f = DS.factor(wk[0])"""
    assert a in s
    s = s.replace(a, a.replace("        f = DS.factor(wk[0])", new + "        f = DS.factor(wk[0])"), 1)
open('persys_r17.py', 'w').write(s)
print('patched persys_r17.py')
s = open('persys_r17.py').read()
a = """        assert cand, ('P39b no catalogue row for the D-SIGN best window', d['sid'], t['best_eb_clean'], nlo)
        bw = cand[0]
        wk = [w for w in WS.get((bw['eb'], round(nlo, 3)), [])
              if abs(float(w['eirp_p90_published_W']) / float(bw['eirp_p90_adopted_W']) - 1) < 1e-4]"""
b = """        assert cand, ('P39b no catalogue row for the D-SIGN best window', d['sid'], t['best_eb_clean'], nlo)
        bw = cand[0]
        # r42-I: two Gaia components of one system share the window (two catalogue rows): the system's value is the
        #   better component's, so take the catalogue row whose D-SIGN limit is closest to it
        if len(cand) > 1:
            def _dl(c_):
                _w = [w for w in WS.get((c_['eb'], round(nlo, 3)), [])
                      if abs(float(w['eirp_p90_published_W']) / float(c_['eirp_p90_adopted_W']) - 1) < 1e-4]
                _f = DS.factor(_w[0]) if _w else None
                import math as _m
                return abs(_m.log(E[id(c_)] * _f / v)) if _f else float("inf")
            bw = min(cand, key=_dl)
        wk = [w for w in WS.get((bw['eb'], round(nlo, 3)), [])
              if abs(float(w['eirp_p90_published_W']) / float(bw['eirp_p90_adopted_W']) - 1) < 1e-4]"""
if '_dl(c_)' not in s:
    assert a in s
    s = s.replace(a, b, 1)
    open('persys_r17.py', 'w').write(s)
    print('patched persys_r17.py (cand)')
s = open('persys_r17.py').read()
a = "_CAL_INFERRED = {'A002_X1263402_X816f':"
add = """# r42-I: the WP-A3 EBs were fetched and calibrated with ALMA's delivered calibration tables and flags (incl. online
#   flags) by P1 (r42inputs/P1/p1_manifest.csv): 'recalibrated' in this table's sense (not the products as delivered)
import csv as _csv42
for _m in _csv42.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'r42inputs', 'P1', 'p1_manifest.csv'))):
    if _m.get('status') == 'processed':
        _CAL_INFERRED.setdefault(_m['eb'], ('recalibrated', 'WP-A3: delivered calibration tables and flags applied (P1)'))
"""
if '_csv42' not in s:
    i = s.index(a)
    j = s.index('\n', i) + 1
    s = s[:j] + add + s[j:]
    open('persys_r17.py', 'w').write(s)
    print('patched persys_r17.py (A3 calibration)')
