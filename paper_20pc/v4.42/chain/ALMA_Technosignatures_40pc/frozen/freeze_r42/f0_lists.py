#!/usr/bin/env python3
"""r42-F0: the frozen work lists read from the v4.41 deposit (no computation of results).
  a3_windows.csv : the 272 windows (60 EBs) not read at the star (window_use 'excluded ...')
  a1_blocks.csv  : the best-window EB of every system in sensitivity/system_upper_limits.csv, in test-priority order
Usage: f0_lists.py DEPOSIT_DIR OUTDIR"""
import os, sys
import pandas as pd
DEP, OUT = sys.argv[1:3]
w = pd.read_csv(os.path.join(DEP, 'catalogues/window_sign_response.csv'))
sw = pd.read_csv(os.path.join(DEP, 'catalogues/spectral_windows.csv'))
assert len(w) == len(sw)
assert ((w.eb == sw.eb) & ((w.nu_lo_GHz - sw.nu_lo_GHz).abs() < 1e-3)).all()
x = w[w.window_use.str.startswith('excluded')].copy()
x.insert(0, 'row', x.index)
for c in ('project_code', 'date_utc', 'band', 'chan_width_Hz', 'dist_pc'):
    x[c] = sw.loc[x.index, c].values
x['nu_lo_GHz'] = sw.loc[x.index, 'nu_lo_GHz'].values
x['nu_hi_GHz'] = sw.loc[x.index, 'nu_hi_GHz'].values
x['reason_not_read_at_star'] = x.window_use_meaning
cols = ['row', 'star', 'system', 'eb', 'project_code', 'date_utc', 'band', 'nu_lo_GHz', 'nu_hi_GHz', 'search_class',
        'chan_width_Hz', 'array', 'pb_offset_arcsec', 'response_at_star', 'response_basis', 'window_use',
        'reason_not_read_at_star', 'dist_pc']
x = x[cols].sort_values(['eb', 'nu_lo_GHz', 'row'])
assert len(x) == 272 and x.eb.nunique() == 60, (len(x), x.eb.nunique())
x.to_csv(os.path.join(OUT, 'a3_windows.csv'), index=False)
s = pd.read_csv(os.path.join(DEP, 'sensitivity/system_upper_limits.csv')).sort_values('upper_limit_W').reset_index(drop=True)
s['priority_tier'] = ['1 (<=1e15 W)' if u <= 1e15 else '2' for u in s.upper_limit_W]
s.insert(0, 'order', range(1, len(s) + 1))
s[['order', 'priority_tier', 'system', 'eb', 'nu_lo_GHz', 'nu_hi_GHz', 'array', 'window_use', 'chan_width_Hz',
   'upper_limit_W', 'position_conditional']].to_csv(os.path.join(OUT, 'a1_blocks.csv'), index=False)
print('a3: %d windows, %d EBs, %d systems (class A %d, B %d); a1: %d systems, %d at or below 1e15 W'
      % (len(x), x.eb.nunique(), x.system.nunique(), (x.search_class == 'A').sum(), (x.search_class == 'B').sum(),
         len(s), (s.upper_limit_W <= 1e15).sum()))
