#!/usr/bin/env python3
"""r56 FIG extract (FIG56-1/4), run ONCE on server in <data>/SETI/r56/fig next to a copy of the record r2_inj.py.

eps Eri limit window (A002_Xe59f51_X1822 spw3).  Reads record products only and writes a small JSON for display:
  zero-drift spectrum at the star = record residual (X0 - running-median baseline, r2_inj.prepare/baseline_cols unchanged)
  combined over integrations with the record weights invvar -> S/sigma, weighted flux and its error per channel;
  record line mask (cfg mask_intervals via mask_channels), star-frame frequencies, record best_src[0] (T per start channel),
  record ctrl_max (512 blank-sky maxima) and the record summary fields (star_peak_snr, n_control_ge_star, n_control).
Usage: fig56_extract_hyd.py CFG.json KEY OUT.json
"""
import json
import sys

import numpy as np

import r2_inj as R

CFG, KEY, OUT = sys.argv[1:4]
C = json.load(open(CFG))
cfg = C['windows'][KEY]
D = R.prepare(cfg, C['mask_intervals'], 'star')
nch = D['nch']
cols = np.arange(nch)
bl = R.baseline_cols(D['med'], D['cen'], cols)
iv = D['invvar']
num = ((D['X0'] - bl) * iv).sum(0)
den = iv.sum(0)
ok = den > 0
snr = np.where(ok, num / np.sqrt(np.where(ok, den, 1.0)), np.nan)
flux = np.where(ok, num / np.where(ok, den, 1.0), np.nan)        # Jy (weighted mean of the residual)
eflux = np.where(ok, 1.0 / np.sqrt(np.where(ok, den, 1.0)), np.nan)
zr = np.load(cfg['stem'] + '_search.npz', allow_pickle=True)
ctrl = np.asarray(zr['ctrl_max']).astype(float)
res = D['res']
M0 = D['M0']
unm = ~D['masked']
r3 = lambda a: [None if not np.isfinite(v) else round(float(v), 4) for v in a]
out = dict(key=KEY, nch=int(nch), chanw_Hz=D['chanw'], nint=int(D['nint']), span_min=D['span'] / 60.0,
           freq_GHz=[round(float(f) / 1e9, 6) for f in D['freqs']],
           nu_star_GHz=[round(float(f), 6) for f in np.asarray(D['nu_star'])],
           masked=[int(m) for m in D['masked']],
           snr0=r3(snr), flux0_mJy=r3(flux * 1e3), eflux0_mJy=r3(eflux * 1e3),
           M0=r3(M0), M0_max_unmasked=float(np.nanmax(M0[unm])), M0_max_all=float(np.nanmax(M0)),
           M0_argmax_unmasked=int(np.flatnonzero(unm)[np.nanargmax(M0[unm])]),
           ctrl_max=[round(float(v), 5) for v in ctrl],
           rec=dict(star_peak_snr=res['star_peak_snr'], star_peak_chan=res['star_peak_chan'],
                    star_peak_freq_GHz=res['star_peak_freq_GHz'], n_control_ge_star=res['n_control_ge_star'],
                    n_control=res['n_control'], control_peak_snr=res['control_peak_snr'],
                    pct=res['control_snr_percentiles_50_90_99_100'], snr_threshold=res['snr_threshold'],
                    nearest_known_line=res['nearest_known_line'], rms_combined_mJy=res['rms_combined_mJy'],
                    primary_beam_atten=res['primary_beam_atten'], n_fields=res['n_fields'], n_int=res['n_int']),
           ploc_med=D['ptrig'], n_masked=int(D['masked'].sum()))
json.dump(out, open(OUT, 'w'))
print('nch %d masked %d | snr0 max(unm) %.2f min %.2f | M0 max unm %.3f all %.3f | ctrl n %d >= star %d (rec %d) | rec star %.3f'
      % (nch, out['n_masked'], np.nanmax(snr[unm]), np.nanmin(snr[unm]), out['M0_max_unmasked'], out['M0_max_all'], ctrl.size,
         int((ctrl >= res['star_peak_snr']).sum()), res['n_control_ge_star'], res['star_peak_snr']))
