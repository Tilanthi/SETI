#!/usr/bin/env python3
"""P1 r42 (R2 machinery): (1) window_products.csv -- the a3 windows read at the star get THEIR OWN P1 product (known
exactly from the collection: a3 row -> product stem), never a heuristic match; P1 products are excluded from the
generic matching (the index rows under /r42/ are dropped before r2_map).  (2) After r2_config: 'best_window' (4,000
draws) of every system that holds an a3 window = its included fine window with the smallest trigger power
E_unit = eirp_p90_W_dsign / p90_mult_adopted, ranked BEFORE injection (freeze Sec. 4); other systems unchanged.
   p1_r2_override.py map  WINDOW_PRODUCTS.csv REEXT_R42.csv WSR.csv
   p1_r2_override.py best CONFIG.json REEXT_R42.csv"""
import csv, json, sys
import numpy as np, pandas as pd
mode = sys.argv[1]
if mode in ('map', 'mapB'):
    CLS = 'B' if mode == 'mapB' else 'A'
    wp = pd.read_csv(sys.argv[2])
    rx = pd.read_csv(sys.argv[3])
    w = pd.read_csv(sys.argv[4])
    n = 0
    for _, r in rx.iterrows():
        i = int(r.a3_row)
        if w.loc[i, 'search_class'] != CLS:
            continue
        assert w.loc[i, 'eb'] == r.eb, (i, r.eb)
        m = wp.i == i
        assert m.sum() == 1, (i, m.sum())
        z = json.load(open(r.product_stem + '_result.json'))
        wp.loc[m, ['host', 'stem', 'prod_n_int', 'rms_ratio', 'reason']] = [
            'hyd', r.product_stem, z['n_int'], float(r.rms_new_mJy) / float(r.rms_published_mJy), '']
        wp.loc[m, 'window_use'] = w.loc[i, 'window_use']
        n += 1
    wp.to_csv(sys.argv[2], index=False)
    print('a3 product overrides (Class %s):' % CLS, n)
else:
    C = json.load(open(sys.argv[2]))
    W = C['windows']
    rx = pd.read_csv(sys.argv[3])
    a3 = set(int(x) for x in rx.a3_row)
    systems = {w['system'] for w in W.values() if w['i'] in a3}
    ch = []
    for s in sorted(systems):
        cand = [w for w in W.values() if w['system'] == s and w['included'] == 1 and w['eirp_p90_W_dsign']]
        if not cand:
            continue
        b = min(cand, key=lambda w: w['eirp_p90_W_dsign'] / w['p90_mult_adopted'])
        old = [w['key'] for w in W.values() if w['system'] == s and w['best_window']]
        for w in W.values():
            if w['system'] == s:
                w['best_window'] = (w['key'] == b['key'])
        ch.append((s, old, b['key']))
    json.dump(C, open(sys.argv[2], 'w'), indent=0)
    for c in ch:
        print('best window', c)
