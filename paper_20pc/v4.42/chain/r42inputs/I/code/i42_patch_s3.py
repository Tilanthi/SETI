s = open('s3_core.py').read()
a = """                else:
                    t = T7[k]"""
b = """                elif k in getattr(self, '_P1K', set()):
                    continue      # r42-I: a WP-A3 window (re-extracted by P1's installer); p1_windows() adds it per component
                else:
                    t = T7[k]"""
c = """            assert WS.get(k, 'excluded').startswith('excluded'), ('P1 window already read at the star', k)"""
d = """            # r42-I: after install_p1.sh the window table marks the A3 windows 're-extracted' (t7_dsign reads P1's rows)
            assert WS.get(k, 'excluded').startswith('excluded') or WS.get(k) == 're-extracted', ('P1 window already read at the star', k)"""
if '_P1K' not in s:
    assert a in s and c in s
    s = s.replace(a, b, 1).replace(c, d, 1)
    # the P1 keys, known before windows() walks the table
    e = "    def windows(self):"
    assert e in s
    s = s.replace(e, """    def _p1keys(self):
        if not self.p1:
            return set()
        return {(r['eb'], round(min(float(r['nu_lo_GHz']), float(r['nu_hi_GHz'])), 3)) for r in csv.DictReader(open(self.p1))}

""" + e, 1)
    s = s.replace("    def windows(self):\n", "    def windows(self):\n        self._P1K = self._p1keys()\n", 1)
    open('s3_core.py', 'w').write(s)
    print('patched s3_core.py')
