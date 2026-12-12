#!/usr/bin/env python3
"""T5 r39: the extractor's DFT sign, tested two ways on one real ALMA block (A002_X973763_X9c, Band 6, alpha Cen).
(1) CASA ft(): a 1 Jy point source at a known true sky offset (+3.00", +1.00") from the field's phase centre is
    written into MODEL_DATA of a copy of the calibrated target MS; the extractor's estimator
    Re[sum V exp(+2 pi i (u l + v m) nu/c)] / n (seti_extract_generic.py line 552) and the opposite sign are evaluated
    AT the source.
(2) Real sky: the time-weighted mean of the extracted star spectrum (srcspec I_star) at alpha Cen A and B with the
    sign-corrected extractor copy and with the deposited extractor, same split MS, same positions.
usage: t5_signtest.py <ms copy (writable)> <targets dir> <out.json>"""
import sys, json, glob
import numpy as np
from casatools import componentlist, table
from casatasks import ft
ms, TD, out = sys.argv[1], sys.argv[2], sys.argv[3]
tb = table(); tb.open(ms + '/FIELD'); pd = tb.getcol('PHASE_DIR')[:, 0, :]; names = list(tb.getcol('NAME')); tb.close()
f = names.index('alpha_centauri_A'); a0, d0 = pd[0, f], pd[1, f]
de, dn = 3.0 / 206264.806, 1.0 / 206264.806
d = d0 + dn; a = a0 + de / np.cos(d)
import os, shutil
shutil.rmtree('t5_signtest.cl', ignore_errors=True)
cl = componentlist(); cl.addcomponent(dir=['J2000', '%.12frad' % a, '%.12frad' % d], flux=1.0, fluxunit='Jy', freq='230GHz', shape='point')
cl.rename('t5_signtest.cl'); cl.close()
ft(vis=ms, complist='t5_signtest.cl', usescratch=True, field=str(f))
l = np.cos(d) * np.sin(a - a0); m = np.sin(d) * np.cos(d0) - np.cos(d) * np.sin(d0) * np.cos(a - a0)
tb.open(ms); q = tb.query('FIELD_ID==%d && ANTENNA1!=ANTENNA2' % f); M = q.getcol('MODEL_DATA'); uvw = q.getcol('UVW'); dd = q.getcol('DATA_DESC_ID'); q.close(); tb.close()
tb.open(ms + '/SPECTRAL_WINDOW'); cf = [tb.getcell('CHAN_FREQ', i) for i in range(tb.nrows())]; tb.close()
tb.open(ms + '/DATA_DESCRIPTION'); dsp = tb.getcol('SPECTRAL_WINDOW_ID'); tb.close()
C = 299792458.0; sp = sm = 0.0; n = 0
for k in range(M.shape[2]):
    nu = cf[dsp[dd[k]]]; v = M[0, :, k]; ph = 2 * np.pi * nu / C * (uvw[0, k] * l + uvw[1, k] * m)
    sp += np.real(v * np.exp(1j * ph)).sum(); sm += np.real(v * np.exp(-1j * ph)).sum(); n += len(nu)
res = dict(eb='A002_X973763_X9c', field=names[f], true_offset_arcsec=[3.0, 1.0], model_flux_Jy=1.0,
           deposit_sign_recovered_Jy=sp / n, corrected_sign_recovered_Jy=sm / n, photospheres=[])
for p in sorted(glob.glob(f'{TD}/aCen*_A002_X973763_X9c/products/*_srcspec.npz')) + sorted(glob.glob(f'{TD}/aCen*_A002_X973763_X9c/depsign/products/*_srcspec.npz')):
    z = np.load(p, allow_pickle=True); I = z['I_star']; W = z['W']; Cc = z['I_control_sample']
    cm = [float(np.nansum(Cc[:, k, :] * W) / np.nansum(W)) for k in range(Cc.shape[1])]
    res['photospheres'].append(dict(star=p.split('/')[-4 if 'depsign' in p else -3].split('_')[0], spw=p.split('_spw')[1][0],
                                    extractor='deposited' if 'depsign' in p else 'sign-corrected',
                                    star_mean_mJy=float(np.nansum(I * W) / np.nansum(W) * 1e3),
                                    ctrl_mean_mJy=float(np.mean(cm) * 1e3), ctrl_sd_mJy=float(np.std(cm) * 1e3)))
json.dump(res, open(out, 'w'), indent=1)
print(json.dumps(res, indent=1))
