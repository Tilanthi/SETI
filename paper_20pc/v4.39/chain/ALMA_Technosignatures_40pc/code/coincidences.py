#!/usr/bin/env python3
"""Count the cross-star coincidences of window peaks.

    python3 coincidences.py [--data DIR] [--json OUT]

Reads statistics/coincidence_window_peaks.csv: one row per star-window record
of the article's data-set table, with the frequency of the highest channel of
that window toward that star.  A pair is two such peaks less than 5 MHz apart
toward different stars (physical_star) observed in different execution blocks
(eb).  Prints the number of pairs over all windows, over the windows with the
2 per cent of channels at each edge and at the centre removed
(kept_after_trim = 1), over the fine-channel windows (fine = 1), and over the
fine-channel windows so trimmed.  These are the observed counts of the
article's coincidence test; the expectation (each window's peak moved by a
random cyclic channel shift, shared windows together) is not rebuilt here.

Needs Python 3 and nothing outside this archive.
"""
import argparse
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TOL_MHZ = 5.0


def pairs(rows):
    rows = sorted(rows, key=lambda r: r['f'])
    n = 0
    for i, a in enumerate(rows):
        for b in rows[i + 1:]:
            if (b['f'] - a['f']) * 1e3 >= TOL_MHZ:
                break
            if a['star'] != b['star'] and a['eb'] != b['eb']:
                n += 1
    return n


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--data', default=os.path.join(HERE, '..'))
    ap.add_argument('--json', default=None)
    a = ap.parse_args()
    with open(os.path.join(a.data, 'statistics', 'coincidence_window_peaks.csv'), newline='') as fh:
        rows = [dict(f=float(r['peak_f_GHz']), star=r['physical_star'], eb=r['eb'], fine=r['fine'] == '1',
                     kept=r['kept_after_trim'] == '1') for r in csv.DictReader(fh) if r['peak_f_GHz']]
    sets = [('cross-star pairs, all windows', rows),
            ('cross-star pairs, edge and centre channels removed', [r for r in rows if r['kept']]),
            ('cross-star pairs, fine windows', [r for r in rows if r['fine']]),
            ('cross-star pairs, fine windows, edge and centre channels removed',
             [r for r in rows if r['fine'] and r['kept']])]
    res = []
    for q, rs in sets:
        n = pairs(rs)
        res.append(dict(quantity=q, printed='%d' % n, value=n, records=len(rs)))
        print('  %-66s %5d   (%d records)' % (q, n, len(rs)))
    if a.json:
        with open(a.json, 'w') as fh:
            json.dump(dict(results=res), fh, indent=1)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
