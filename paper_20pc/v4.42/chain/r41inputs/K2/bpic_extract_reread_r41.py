#!/usr/bin/env python3
"""bpic_extract_r38.py -- r38 S4 (Fig. N5): frozen extract of the beta Pic CO spectra at the star.

Run on hyd-astra (the retained products).  For every beta Pic crossing the ledger attributes to
CO (bpic_ledger_rows.json, exported from the chain's ledger.json), find the retained product
<eb>_spw*_srcspec.npz whose channels contain the crossing's sky frequency and write, per block:
the time-averaged spectrum at the star and at the 8 retained control positions, formed exactly as
the extractor forms its spectra (per-integration median along frequency removed = continuum
subtraction; inverse-variance weights W over integrations), on the stellar-frame velocity axis of
the crossing's line (sky -> stellar frame by the ledger's own ratio freq_stellar/freq, constant
over a block to <1e-6).  Noise per channel: 1/sqrt(sum_t W) (and, as a check, the scatter of the
control spectra).  Writes bpic_co_spectra_r38.json (small).
Usage: bpic_extract_r38.py LEDGER_ROWS.json OUT.json
"""
import glob
import json
import os
import sys

import numpy as np

ROOT = '/data/work/astra-pa/SETI/r40/R1/targets'
C = 299792.458
VWIN = 60.0                                   # km/s either side of the line kept in the record
rows = [r for r in json.load(open(sys.argv[1])) if r['line'].startswith('CO(')]
out = []
for r in rows:
    cands = sorted(glob.glob(os.path.join(ROOT, '*', 'products', '%s_spw*_srcspec.npz' % r['eb'])))
    hit = []
    for p in cands:
        z = np.load(p, allow_pickle=True)
        f = np.asarray(z['freqs']) / (1e9 if np.nanmax(z['freqs']) > 1e6 else 1.0)
        if f.min() - 1e-4 <= r['freq'] <= f.max() + 1e-4:
            hit.append((p, z, f))
    if not hit:
        print('NO PRODUCT', r['eb'], r['freq'])
        continue
    # one product per block and window (a window extracted twice gives identical spectra: take the first,
    # report the count)
    p, z, f = hit[0]
    I = np.asarray(z['I_star'], float)                     # (nint, nch)
    Ic = np.asarray(z['I_control_sample'], float)          # (nint, 8, nch)
    W = np.asarray(z['W'], float)                          # (nint, nch)
    W = np.where(np.isfinite(W) & (W > 0), W, 0.0)
    I = np.where(np.isfinite(I), I, 0.0)
    Ic = np.where(np.isfinite(Ic), Ic, 0.0)
    I = I - np.median(I, axis=1, keepdims=True)
    Ic = Ic - np.median(Ic, axis=2, keepdims=True)
    sw = W.sum(0)
    S = (W * I).sum(0) / np.where(sw > 0, sw, np.nan)
    Sc = (W[:, None, :] * Ic).sum(0) / np.where(sw > 0, sw, np.nan)[None, :]
    sig = 1.0 / np.sqrt(np.where(sw > 0, sw, np.nan))
    ratio = r['freq_stellar'] / r['freq']
    v = C * (1.0 - f * ratio / r['rest'])
    o = np.argsort(v)
    o = o[np.abs(v[o]) <= VWIN]           # the figure's window only (keeps the record small)
    pk = int(np.nanargmax(S))
    out.append(dict(eb=r['eb'], line=r['line'], rest_GHz=r['rest'], tstar=r['tstar'], freq=r['freq'],
                    freq_stellar=r['freq_stellar'], dv_ledger=r['dv'], vsys=r['vsys'],
                    product=os.path.relpath(p, ROOT), n_products=len(hit),
                    t_mid_mjd=float(np.median(z['times'])) / 86400.0 if np.median(z['times']) > 1e8 else None,
                    chanw_Hz=float(z['chanw']), n_int=int(I.shape[0]),
                    dish_m=float(z['dish_m']) if 'dish_m' in z.files else None, pb_arcsec=float(z['pb_arcsec']) if 'pb_arcsec' in z.files else None,
                    v_kms=[round(float(x), 4) for x in v[o]],
                    S_mJy=[round(float(x) * 1e3, 4) for x in S[o]],
                    sig_mJy=[round(float(x) * 1e3, 4) for x in sig[o]],
                    ctrl_mJy=[[round(float(x) * 1e3, 4) for x in Sc[k][o]] for k in range(Sc.shape[0])],
                    ctrl_names=[str(x) for x in z['control_sample_names']],
                    peak_v=float(v[pk]), peak_snr=float(S[pk] / sig[pk]),
                    ctrl_scatter_over_sig=float(np.nanmedian(np.nanstd(Sc, axis=0) / sig))))
    print('%-20s %-8s %s n=%d peak v %+.2f S/N %.1f ctrl/sig %.2f T*=%s' % (
        r['eb'], r['line'], out[-1]['product'], len(hit), out[-1]['peak_v'], out[-1]['peak_snr'],
        out[-1]['ctrl_scatter_over_sig'], r['tstar']))
json.dump(dict(generated_by='bpic_extract_r38.py (r38 S4, hyd-astra)', root=ROOT, rows=out),
          open(sys.argv[2], 'w'), indent=0)
