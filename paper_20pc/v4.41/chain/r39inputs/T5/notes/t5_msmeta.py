#!/usr/bin/env python3
"""T5: block metadata the downstream limit needs, read from the split search MS before it is reclaimed:
longest projected baseline (decorrelation matching), integration length (smearing), dish diameters, antennas,
channel width/count, frequency edges, on-source time, fields.  usage: t5_msmeta.py <ms> <out.json>"""
import sys, json
import numpy as np
from casatools import table, msmetadata
ms, out = sys.argv[1], sys.argv[2]
tb = table(); tb.open(ms)
uvw = tb.getcol('UVW'); itv = tb.getcol('INTERVAL'); t = tb.getcol('TIME'); fl = tb.getcol('FLAG_ROW')
tb.close()
tb.open(ms + '/ANTENNA'); dia = tb.getcol('DISH_DIAMETER'); names = list(tb.getcol('NAME')); pos = tb.getcol('POSITION'); tb.close()
tb.open(ms + '/SPECTRAL_WINDOW'); cf = tb.getcol('CHAN_FREQ'); cw = tb.getcol('CHAN_WIDTH'); ebw = tb.getcol('EFFECTIVE_BW'); tb.close()
tb.open(ms + '/FIELD'); fn = list(tb.getcol('NAME')); tb.close()
d = pos[:, :, None] - pos[:, None, :]
bl = np.sqrt((d ** 2).sum(0))
ut = np.unique(t)
rec = dict(ms=ms, bmax_uvw_m=float(np.sqrt((uvw[:2] ** 2).sum(0)).max()), bmax_ant_m=float(bl.max()),
           bmin_ant_m=float(bl[bl > 0].min()), n_ant=len(names), dish_m=sorted(set(float(x) for x in dia)),
           int_s_median=float(np.median(itv)), n_times=int(len(ut)), span_s=float(ut.max() - ut.min()),
           t_mid_mjd=float((ut.max() + ut.min()) / 2 / 86400.), n_chan=int(cf.shape[0]),
           chan_width_hz=float(np.abs(cw[:, 0]).mean()), eff_bw_hz=float(np.abs(ebw[:, 0]).mean()),
           f_lo_ghz=float(cf[:, 0].min() / 1e9), f_hi_ghz=float(cf[:, 0].max() / 1e9), fields=fn,
           frac_flag_row=float(fl.mean()))
json.dump(rec, open(out, 'w'), indent=1)
print(json.dumps(rec))
