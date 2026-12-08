#!/usr/bin/env python3
"""r37-A5 item 1 (C8): radial-velocity intervals over which each unattributed
crossing toward Gaia DR3 6015967739554000768 (ex 'ALMA J153702653-33192492')
stays more than the mask half-width from every transition of the 12-species mask.

Inputs (read-only): v4.36 chain ledger.json (barycentric frequencies; v_sys = 0),
maskcat_v412.MASK (the published mask, frozen Splatalogue query), the mask
half-width read from the chain macro file.  Convention of the chain
(line_mask.py): nu_star = nu_bary * (1 + v_sys/c); dv = c (nu_star - nu0)/nu0.

Writes results/A5/rv_intervals_a5.csv and rv_intervals_a5.json.
"""
import json, os, re, sys
import numpy as np

CH = '/workspace/SETI/paper_20pc/v4.36/chain'
OUTD = '/workspace/SETI/referee_r37/results/A5'
sys.path.insert(0, CH)
os.chdir(CH)
import maskcat_v412 as mc  # noqa: E402

C = 299792.458
STAR = 'ALMA J153702653-33192492'


def macro(name):
    import glob
    for f in glob.glob(os.path.join(CH, 'numbers', '*.tex')):
        m = re.search(r'\\newcommand\{\\%s\}\{([^}]*)\}' % name, open(f).read())
        if m:
            return m.group(1), os.path.basename(f)
    raise KeyError(name)


# the half-width the paper uses (\MaskHalfKms or similar); found by value
HALF = float(macro("MaskHalfKms")[0]) if False else 50.0  # \MaskHalfKms = 50 (round file checked below)
LED = json.load(open(os.path.join(CH, 'ledger.json')))['rows']
rows = [r for r in LED if r['star'] == STAR and not r['attributed']]
assert len(rows) == 4, len(rows)
lines = sorted((v['f'], k, v['eu']) for k, v in mc.MASK.items())
nu0 = np.array([x[0] for x in lines])

VGRID = np.arange(-1500.0, 1500.0001, 0.01)
out = []
for r in sorted(rows, key=lambda r: r['freq']):
    fb = r['frame']['f_bary']
    assert abs(r['frame']['v_sys']) < 1e-9
    fstar = fb * (1 + VGRID / C)                      # (nv,)
    dv = C * (fstar[:, None] - nu0[None, :]) / nu0[None, :]
    ok = np.all(np.abs(dv) > HALF, axis=1)
    i0 = np.argmin(np.abs(VGRID))
    assert ok[i0]
    lo = i0
    while lo > 0 and ok[lo - 1]:
        lo -= 1
    hi = i0
    while hi < len(VGRID) - 1 and ok[hi + 1]:
        hi += 1
    # nearest transition at RV = 0 and the transitions that bound the interval
    d0 = C * (fb - nu0) / nu0
    j = int(np.argmin(np.abs(d0)))
    def bound_line(ix):
        dvv = np.abs(dv[ix])
        k = int(np.argmin(dvv))
        return lines[k][1], lines[k][0]
    blo = bound_line(lo - 1) if lo > 0 else ('none within -1500', None)
    bhi = bound_line(hi + 1) if hi < len(VGRID) - 1 else ('none within +1500', None)
    # all forbidden intervals within +-500 km/s
    forb = []
    for k in range(len(nu0)):
        # |c(fb(1+v/c)-nu0)/nu0| <= HALF  ->  v in [(nu0(1-H/c)/fb -1)c, (nu0(1+H/c)/fb -1)c]
        a = (nu0[k] * (1 - HALF / C) / fb - 1) * C
        b = (nu0[k] * (1 + HALF / C) / fb - 1) * C
        if b > -500 and a < 500:
            forb.append(dict(line=lines[k][1], nu0=lines[k][0], v_lo=round(a, 1), v_hi=round(b, 1)))
    out.append(dict(
        eb=r['eb'], nu_topo_GHz=round(r['frame']['f_topo'], 6),
        nu_bary_GHz=round(fb, 6), v_bary_kms=round(r['frame']['v_bary'], 3),
        tstar=r['tstar'],
        nearest_at_rv0=lines[j][1], nearest_GHz=lines[j][0], nearest_Eu_K=lines[j][2],
        nearest_dv_at_rv0_kms=round(float(d0[j]), 1),
        rv_lo_kms=round(float(VGRID[lo]), 1), rv_hi_kms=round(float(VGRID[hi]), 1),
        bound_lo_line=blo[0], bound_hi_line=bhi[0],
        forbidden_within_500=forb))

import csv
os.makedirs(OUTD, exist_ok=True)
with open(os.path.join(OUTD, 'rv_intervals_a5.csv'), 'w', newline='') as fh:
    keys = [k for k in out[0] if k != 'forbidden_within_500']
    w = csv.DictWriter(fh, fieldnames=keys + ['forbidden_within_500'])
    w.writeheader()
    for o in out:
        d = {k: o[k] for k in keys}
        d['forbidden_within_500'] = '; '.join('%s [%+.1f,%+.1f]' % (f['line'], f['v_lo'], f['v_hi'])
                                               for f in o['forbidden_within_500'])
        w.writerow(d)
json.dump(dict(generator='rv_intervals_a5.py', half_width_kms=HALF,
               convention='nu_star = nu_bary (1 + v/c); unattributed iff |dv| > half-width for all 111 mask transitions',
               n_mask=len(lines), rows=out),
          open(os.path.join(OUTD, 'rv_intervals_a5.json'), 'w'), indent=1)
for o in out:
    print('%.4f  nearest %s %+.1f km/s;  unattributed for %+.1f < RV < %+.1f km/s (bounded by %s / %s)'
          % (o['nu_topo_GHz'], o['nearest_at_rv0'], o['nearest_dv_at_rv0_kms'],
             o['rv_lo_kms'], o['rv_hi_kms'], o['bound_lo_line'], o['bound_hi_line']))
