#!/usr/bin/env python3
"""r38-S1 (A4(4)): on hyd-astra, read for every census carrier-search window the phase-centre geometry stored in the
extractor product (*_srcspec.npz: l_star, m_star, pb_arcsec, n_fields...) and the 512 control-position window maxima
of the search product (*_search.npz: ctrl_max), so that the control position nearest the phase centre can be found
from the seeded layout.  Reads only scalar keys + ctrl_max (npz members are loaded lazily).
    python3 pc_geometry_hyd.py census_windows.json out.json
"""
import glob
import json
import os
import sys

import numpy as np

ROOT = '/data/work/astra-pa/SETI/targets'
ARCSEC = np.pi / 180 / 3600


def main():
    W = json.load(open(sys.argv[1]))['cells']
    out, miss = [], []
    for w in W:
        stem = os.path.join(ROOT, w['td'], 'products', '%s_spw%d' % (w['eb'], int(w['spw'])))
        rec = dict(key=w['key'])
        try:
            z = np.load(stem + '_srcspec.npz', allow_pickle=True)
            for k in ('l_star', 'm_star', 'pb_arcsec', 'n_fields', 'ref_field', 'extract_version'):
                if k in z.files:
                    v = z[k]
                    rec[k] = v.item() if v.shape == () else v.tolist()
            for k in ('field_offset_arcsec', 'field_pb_resp', 'field_ids', 'field_on_source_s'):
                if k in z.files:
                    rec[k] = np.asarray(z[k]).tolist()
            f = np.asarray(z['freqs'])
            rec['f_lo'], rec['f_hi'] = float(f.min()) / 1e9, float(f.max()) / 1e9
        except Exception as e:                                  # noqa: BLE001
            rec['srcspec_error'] = repr(e)[:200]
        try:
            s = np.load(stem + '_search.npz', allow_pickle=True)
            rec['ctrl_max'] = [round(float(x), 5) for x in np.asarray(s['ctrl_max'])]
        except Exception as e:                                  # noqa: BLE001
            rec['search_error'] = repr(e)[:200]
        if 'l_star' in rec:
            rec['pc_dx_arcsec'] = -rec['l_star'] / ARCSEC
            rec['pc_dy_arcsec'] = -rec['m_star'] / ARCSEC
        else:
            miss.append(w['key'])
        out.append(rec)
    json.dump(dict(n=len(out), n_missing=len(miss), missing=miss, rows=out), open(sys.argv[2], 'w'))
    print('wrote %s: %d rows, %d without geometry' % (sys.argv[2], len(out), len(miss)))


if __name__ == '__main__':
    main()
