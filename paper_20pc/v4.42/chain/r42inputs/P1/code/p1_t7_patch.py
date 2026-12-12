#!/usr/bin/env python3
"""P1 r42: two-line patch of the chain's t7_dsign_r39.py (sandbox copy) -- a re-extraction row that carries a target_id is
matched to its window by (eb, nu_lo, target_id) instead of (eb, nu_lo, star NAME): two Gaia components that share one
name (LP 476-207, 2MASS J05241914-1601153, TWA 3A) otherwise match two windows and are dropped with a warning; and the
r42 rows (r42inputs_P1/reext_windows_r42.csv) supersede r40/r39 rows of the same window, as r40 rows did r39 ones.
   p1_t7_patch.py t7_dsign_r39.py"""
import sys
p = sys.argv[1]; s = open(p).read()
a = """    if 'star' in rx and isinstance(r.get('star'), str) and r.get('star'):
        m &= (w.star == r.star)"""
b = """    if 'target_id' in rx and isinstance(r.get('target_id'), str) and r.get('target_id'):
        m &= (w.target_id == r.target_id)          # r42-P1: Gaia component (two stars may share one name)
    elif 'star' in rx and isinstance(r.get('star'), str) and r.get('star'):
        m &= (w.star == r.star)"""
assert s.count(a) == 1; s = s.replace(a, b)
a = """assert len(dw) == len(sw) and (dw.eb.values == sw.eb.values).all()"""
b = """# r42-P1: WP-A3 re-extractions (r42inputs_P1/reext_windows_r42.csv) supersede earlier rows of the same window
R42 = os.path.join(HERE, 'r42inputs_P1', 'reext_windows_r42.csv')
if os.path.exists(R42):
    rx42 = pd.read_csv(R42)
    k42 = set(zip(rx42.eb, rx42.nu_lo_GHz.round(3), rx42.star))
    _st = rx['star'].fillna('').astype(str) if 'star' in rx else pd.Series([''] * len(rx), index=rx.index)
    rx = rx[[(e, round(n, 3), s_) not in k42 for e, n, s_ in zip(rx.eb, rx.nu_lo_GHz, _st)]]
    rx = pd.concat([rx, rx42], ignore_index=True, sort=False)
assert len(dw) == len(sw) and (dw.eb.values == sw.eb.values).all()"""
assert s.count(a) == 1; s = s.replace(a, b)
open(p, 'w').write(s)
print('patched', p)
