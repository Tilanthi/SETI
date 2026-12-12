#!/usr/bin/env python3
"""T5: where is the star in THIS block's calibrated visibilities?  Point-source position fit by direct Fourier
transform with the CORRECT CASA sign, I(l,m) = Re[sum w V exp(-2 pi i (u l + v m) nu/c)] / sum w (proved with CASA ft;
the deposited extractor's +2 pi i evaluates (-l,-m)), on channel-averaged
visibilities of every science spw, over a fine (l,m) grid around the star's predicted position; then the peak is
compared with the two predictions the extractor can be told to use: the APPARENT topocentric position (barycentric
orbit/astrometry + annual parallax; the survey's default, SETI_PX=1) and the BARYCENTRIC one (SETI_PX=0).  Needed
because some blocks were observed with the star's parallax in the observatory's own tracking model, so the data are
already in the barycentric frame (measured on alpha Cen, 2015).
usage: t5_posfit.py <calibrated target ms> <mjd_mid> <out.json> <star_key> [<star_key> ...]"""
import sys, json
import numpy as np
from casatools import table
sys.path.insert(0, '/data/work/astra-pa/SETI/r39/T5/bin')
import t5_star
from star_lm_apparent import star_lm_apparent
C = 299792458.0
ms, mjd, out, keys = sys.argv[1], float(sys.argv[2]), sys.argv[3], sys.argv[4:]
tb = table()
tb.open(ms + '/FIELD'); pdir = tb.getcol('PHASE_DIR')[:, 0, :]; fnames = list(tb.getcol('NAME')); tb.close()
tb.open(ms + '/SPECTRAL_WINDOW'); nspw = tb.nrows(); fmid = [float(np.mean(tb.getcell('CHAN_FREQ', i))) for i in range(nspw)]; tb.close()
tb.open(ms + '/DATA_DESCRIPTION'); dd2spw = tb.getcol('SPECTRAL_WINDOW_ID'); tb.close()
tb.open(ms)
col = 'CORRECTED_DATA' if 'CORRECTED_DATA' in tb.colnames() else 'DATA'
F_, D_, U_, A1_, A2_, V_, W_ = [], [], [], [], [], [], []
for dd in np.unique(tb.getcol('DATA_DESC_ID')):     # per data description: spws may differ in shape
    q = tb.query('DATA_DESC_ID==%d' % dd)
    nq = q.nrows()
    F_.append(q.getcol('FIELD_ID')); D_.append(np.full(nq, dd)); U_.append(q.getcol('UVW'))
    A1_.append(q.getcol('ANTENNA1')); A2_.append(q.getcol('ANTENNA2'))
    vq = np.zeros(nq, complex); wq = np.zeros(nq)
    for s0 in range(0, nq, 20000):
        k = min(20000, nq - s0)
        d = q.getcol(col, s0, k); fl = q.getcol('FLAG', s0, k); w = q.getcol('WEIGHT', s0, k)
        g = ~fl; cnt = g.sum(axis=(0, 1))
        vq[s0:s0 + k] = np.where(cnt > 0, np.where(g, d, 0).sum(axis=(0, 1)) / np.maximum(cnt, 1), 0)
        wq[s0:s0 + k] = np.where(cnt > 0, w.mean(axis=0) * cnt / g.shape[0] / g.shape[1], 0)
    V_.append(vq); W_.append(wq); q.close()
tb.close()
fid = np.concatenate(F_); ddid = np.concatenate(D_); uvw = np.concatenate(U_, axis=1)
ant1 = np.concatenate(A1_); ant2 = np.concatenate(A2_); V = np.concatenate(V_); W = np.concatenate(W_)
W[ant1 == ant2] = 0
res = dict(ms=ms, mjd=mjd, col=col, stars=[])
for key in keys:
    s = t5_star.state(key, mjd)
    star = dict(ra_deg=s['ra2016'], dec_deg=s['dec2016'], pmra=s['pmra'], pmdec=s['pmdec'], parallax=s['plx'],
                parallax_err=s['eplx'], epoch=2016.0, rv_kms=s['rv'])
    best = None
    for f in np.unique(fid):
        la, ma, _ = star_lm_apparent(pdir[0, f], pdir[1, f], mjd * 86400.0, star)
        lb, mb, _ = star_lm_apparent(pdir[0, f], pdir[1, f], mjd * 86400.0, star, include_parallax=False)
        if best is None or np.hypot(la, ma) < best[0]:
            best = (np.hypot(la, ma), f, la, ma, lb, mb)
    _, f, la, ma, lb, mb = best
    sel = (fid == f) & (W > 0)
    lam = np.array([C / fmid[dd2spw[x]] for x in ddid[sel]])
    u, v = uvw[0, sel] / lam, uvw[1, sel] / lam
    vv, ww = V[sel], W[sel]
    if len(u) > 300000:                        # subsample rows for speed (bright stars: S/N is ample)
        ix = np.random.default_rng(0).choice(len(u), 300000, replace=False)
        u, v, vv, ww = u[ix], v[ix], vv[ix], ww[ix]
    bmax = np.sqrt(u ** 2 + v ** 2).max()
    beam = 1.0 / bmax * 206264.806 * 1.0          # ~ lambda/Bmax arcsec
    cen_l, cen_m = 0.5 * (la + lb), 0.5 * (ma + mb)
    half = max(2.5 * beam, 1.5 * np.hypot(la - lb, ma - mb) * 206264.806) / 206264.806
    stepr = max(beam / 20, 2 * half * 206264.806 / 160) / 206264.806   # <= 161 x 161 grid (long baselines)
    gl = np.arange(cen_l - half, cen_l + half + stepr, stepr); gm = np.arange(cen_m - half, cen_m + half + stepr, stepr)
    img = np.zeros((len(gm), len(gl)))
    for j, m in enumerate(gm):
        ph = np.exp(-2j * np.pi * (np.outer(gl, u) + m * v[None, :]))
        img[j] = (ph * vv[None, :]).real @ ww / ww.sum()
    # noise: the same statistic far from the star (an annulus of random offsets 3-8 beams away)
    rng = np.random.default_rng(1)
    offs = []
    for _ in range(200):
        r = rng.uniform(4, 10) * beam / 206264.806; th = rng.uniform(0, 2 * np.pi)
        offs.append(float(((np.exp(-2j * np.pi * (u * (cen_l + r * np.cos(th)) + v * (cen_m + r * np.sin(th)))) * vv).real @ ww) / ww.sum()))
    sig = 1.4826 * np.median(np.abs(np.array(offs) - np.median(offs)))
    j, i = np.unravel_index(np.argmax(img), img.shape)
    pl, pm = gl[i], gm[j]
    A = lambda a, b: float(np.hypot(pl - a, pm - b) * 206264.806)
    rec = dict(key=key, field=int(f), field_name=fnames[f], beam_arcsec=float(beam), peak_Jy=float(img[j, i]), noise_Jy=float(sig),
               snr=float(img[j, i] / sig) if sig > 0 else None,
               peak_minus_apparent_arcsec=A(la, ma), peak_minus_bary_arcsec=A(lb, mb),
               app_minus_bary_arcsec=float(np.hypot(la - lb, ma - mb) * 206264.806),
               peak_dl_dm_from_app_arcsec=[float((pl - la) * 206264.806), float((pm - ma) * 206264.806)],
               on_grid_edge=bool(i in (0, len(gl) - 1) or j in (0, len(gm) - 1)))
    det = rec['snr'] is not None and rec['snr'] >= 8 and not rec['on_grid_edge']
    sep = rec['app_minus_bary_arcsec'] >= 0.25 * beam
    if det and sep:
        rec['frame'] = 'barycentric' if rec['peak_minus_bary_arcsec'] < rec['peak_minus_apparent_arcsec'] else 'apparent'
    else:
        rec['frame'] = 'apparent(default: ' + ('not detected' if not det else 'frames indistinguishable') + ')'
    res['stars'].append(rec)
# the tracking frame is a property of the BLOCK (one phase-tracking model per field; the components of one system
# share its parallax): adopt the frame of the highest-S/N star that decides it, for every star of the block
dec = [s for s in res['stars'] if s['frame'] in ('barycentric', 'apparent')]
res['block_frame'] = max(dec, key=lambda s: s['snr'])['frame'] if dec else 'apparent'
res['block_frame_basis'] = (max(dec, key=lambda s: s['snr'])['key'] if dec else 'default (no star decides it)')
json.dump(res, open(out, 'w'), indent=1)
print(json.dumps(res, indent=1))
