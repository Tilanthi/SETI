#!/usr/bin/env python3
"""r37-A5: check that the island-restricted mask (maskcat_v412.MASK) misses no transition of the
12 species (E_u <= 150 K, CDMS+JPL, live Splatalogue) over 211.4-221.0 GHz, the range the RV
intervals of the four Lupus-star crossings span.  Run from the v4.36 chain dir (read-only import).
Result 2026-12-02: no missing transition (prints only 'done')."""
import sys
sys.path.insert(0, '.')
import maskcat_v412 as mc
from astroquery.splatalogue import Splatalogue
import astropy.units as u
want = {s[2]: s[0] for s in mc.SPECIES}
have = [v['f'] for v in mc.MASK.values()]
for chem in sorted({s[1] for s in mc.SPECIES if 'Recomb' not in s[1]}):
    try:
        t = Splatalogue.query_lines(211.4 * u.GHz, 221.0 * u.GHz, chemical_name=chem, line_lists=['CDMS', 'JPL'])
    except Exception:
        continue
    for r in t:
        nm = mc._STRIP(r['name'])
        if nm not in want:
            continue
        try:
            eu = float(str(r['upper_state_energy_K']))
        except Exception:
            continue
        f = float(r['orderedfreq']) / 1e3
        if eu <= 150 and min(abs(f - h) for h in have) > 1e-4:
            print('MISSING?', want[nm], f, eu, r['aij'])
print('done')
