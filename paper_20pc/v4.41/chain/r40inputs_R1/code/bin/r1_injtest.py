#!/usr/bin/env python3
"""R1 r40 validation: a 1 Jy point source placed at the star's TRUE (apparent) position with CASA ft() into a copy of a
real per-spw search MS (its own uvw, flags, weights; DATA replaced by the model), then extracted with the
sign-corrected extractor copy (T7_SIGN=+1) and with the deposited sign (T7_SIGN=-1).  Expect ~1 Jy (times the
primary-beam correction the extractor applies) at the star with the corrected sign, and ~R(2l,2m) with the old one.

    r1_injtest.py MS EB SID OUTDIR '<star json>' NP
"""
import json
import os
import shutil
import subprocess
import sys

import numpy as np
from casatools import table, componentlist, measures
from casatasks import ft

MS, EB, SID, OUT, SJ, NP = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4], json.loads(sys.argv[5]), sys.argv[6]
BIN = '/data/work/astra-pa/SETI/r40/R1/bin'
sys.path.insert(0, BIN)
from star_lm_apparent import star_lm_apparent  # noqa: E402

os.makedirs(OUT, exist_ok=True)
T = OUT + '/inj_spw%d.ms' % SID
shutil.rmtree(T, ignore_errors=True)
shutil.copytree(MS, T)
tb = table()
tb.open(T + '/FIELD'); pdir = tb.getcol('PHASE_DIR')[:, 0, :]; tb.close()
tb.open(T); tm = tb.getcol('TIME'); tb.close()
mjd = 0.5 * (tm.min() + tm.max()) / 86400.0
star = dict(ra_deg=SJ['ra'], dec_deg=SJ['dec'], pmra=SJ['pmra'], pmdec=SJ['pmdec'], parallax=SJ['plx'], parallax_err=1e-3,
            epoch=2016.0, rv_kms=SJ.get('rv', 0.0))
a0, d0 = pdir[0, 0], pdir[1, 0]
l, m, _ = star_lm_apparent(a0, d0, mjd * 86400.0, star, include_parallax=bool(SJ.get('px_on', True)))
nn = np.sqrt(1 - l * l - m * m)
dec = np.arcsin(m * np.cos(d0) + nn * np.sin(d0))
ra = a0 + np.arctan2(l, nn * np.cos(d0) - m * np.sin(d0))
cl = componentlist()
clf = OUT + '/pt.cl'
shutil.rmtree(clf, ignore_errors=True)
cl.addcomponent(dir='J2000 %.12frad %.12frad' % (ra, dec), flux=1.0, fluxunit='Jy', shape='point', spectrumtype='constant')
cl.rename(clf); cl.close()
ft(vis=T, complist=clf, usescratch=True)
tb.open(T, nomodify=False)
n = tb.nrows()
for s0 in range(0, n, 20000):
    k = min(20000, n - s0)
    tb.putcol('DATA', tb.getcol('MODEL_DATA', s0, k), s0, k)
tb.close()
res = dict(eb=EB, spw=SID, l_arcsec=float(l * 206264.806), m_arcsec=float(m * 206264.806), mjd=mjd)
PY = sys.executable
for sign in (1, -1):
    td = OUT + '/sign%+d' % sign
    os.makedirs(td + '/products', exist_ok=True)
    env = dict(os.environ, SETI_TARGET_DIR=td, SETI_MS=T, SETI_SFX='_spw%d' % SID, T7_SIGN=str(sign),
               SETI_PX='1' if SJ.get('px_on', True) else '0', SETI_STAR_NAME=SJ['name'], SETI_STAR_RA=repr(SJ['ra']),
               SETI_STAR_DEC=repr(SJ['dec']), SETI_STAR_PMRA=repr(SJ['pmra']), SETI_STAR_PMDEC=repr(SJ['pmdec']),
               SETI_STAR_PARALLAX=repr(SJ['plx']), SETI_STAR_RV_KMS=repr(SJ.get('rv', 0.0)), SETI_STAR_PARALLAX_ERR='0.001')
    r = subprocess.run([PY, BIN + '/seti_extract_t7.py', EB, NP], env=env, capture_output=True, text=True)
    f = td + '/products/%s_spw%d_srcspec.npz' % (EB, SID)
    if r.returncode == 0 and os.path.exists(f):
        z = np.load(f)
        I = z['I_star']; W = z['W']
        ok = np.isfinite(I) & (W > 0)
        res['I_star_median_Jy_sign%+d' % sign] = float(np.median(I[ok]))
        res['pb_atten'] = None
    else:
        res['extract_error_sign%+d' % sign] = r.stdout[-500:] + r.stderr[-500:]
    for p in [td + '/work'] + [td + '/products/' + x for x in os.listdir(td + '/products') if x.endswith('waterfall.npz')]:
        shutil.rmtree(p, ignore_errors=True) if os.path.isdir(p) else (os.remove(p) if os.path.lexists(p) else None)
shutil.rmtree(T, ignore_errors=True)
json.dump(res, open(OUT + '/injtest_%s_spw%d.json' % (EB, SID), 'w'), indent=1)
print(json.dumps(res))
