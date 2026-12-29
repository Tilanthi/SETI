#!/usr/bin/env python3
"""r56-L DRIFT1MIN (rule L56-D), read-only: integration times of the record search products for (a) the three Table 5 systems marked
'on source for about a minute' (Wolf 219, PM J03433+1958, WD 0407+179; record fine config) and (b) the alpha Cen A/B bright-star (T5)
windows. Writes JSON: n_int, t_int, on-source time, span, scans (gaps > 30 s), nu, chanw, dmax (record 12 Hz/s/GHz), shift over span."""
import json, sys
import numpy as np
S = '<data>/SETI'
OUT = sys.argv[1]
res = {}
for cfgp, sel in ((S + '/r43/rawa/R2/out/windows_config.json', ('Wolf 219', 'PM J03433+1958', 'WD 0407+179')),
                  (S + '/r43/rawa/R2/rb/out/windows_config_t5.json', ('alpha Cen A', 'alpha Cen B'))):
    C = json.load(open(cfgp))['windows']
    for k, w in C.items():
        if not any(('|%s|' % s) in ('|' + k) or k.startswith(s + '|') or ('|' + s + '|') in k for s in sel):
            continue
        zs = np.load(w['stem'] + '_srcspec.npz', allow_pickle=True)
        t = np.asarray(zs['times'], float); f = np.asarray(zs['freqs'], float); W = np.asarray(zs['W'])
        good = (W > 0).mean(axis=1) > 0.5
        t = t[good]
        dtt = np.diff(t)
        tint = float(np.median(dtt))
        nu = float(np.median(f)); cw = abs(float(zs['chanw'])); dmax = 12.0 * nu / 1e9
        span = float(t.max() - t.min())
        res[k] = dict(system=w.get('system', k.split('|')[1] if k.startswith('T5|') else k.split('|')[0]), eb=w['eb'], nu_GHz=nu / 1e9,
                      chanw_Hz=cw, n_int=int(t.size), t_int_s=tint, on_source_s=float(t.size * tint), span_s=span,
                      n_scans=int(1 + (dtt > 30).sum()), dmax_Hz_s=dmax, shift_Hz=dmax * span, shift_over_chan=dmax * span / cw,
                      best_window=w.get('best_window'))
json.dump(res, open(OUT, 'w'), indent=1)
print(len(res), 'windows')
