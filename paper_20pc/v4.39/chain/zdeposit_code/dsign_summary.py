#!/usr/bin/env python3
"""Rebuild the article's counts of where each spectrum was read, its crossing tallies at the stars and its
per-system sensitivity summaries, from this archive.

    python3 dsign_summary.py [--data DIR] [--json OUT]

Reads catalogues/window_sign_response.csv (one row per window: the response of the star at the point the spectrum
was first read, and how the window is used: read at the star as stored, re-read at the star, limit divided by the
response, or left out), candidates/crossings_at_star.csv and sensitivity/system_limits_at_star.csv, and prints:
the number of windows of each kind and of blocks with a window left out; the crossings at the stars, attributed and
unattributed; and, over the systems with a carrier-search limit read at the star (systems whose limit holds only at
an adopted position left out), their number, the median 90 per cent recovery power and upper limit and how many lie
at or below 1e15 W, and the deepest.  Needs Python 3 only.
"""
import argparse
import csv
import json
import os
import statistics

AP = argparse.ArgumentParser(description=__doc__.split('\n')[0])
AP.add_argument('--data', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
AP.add_argument('--json', default=None)


def rd(data, rel):
    with open(os.path.join(data, rel), newline='') as fh:
        return list(csv.DictReader(fh))


def sci(x):
    m, e = ('%.1e' % x).split('e')
    return '%se%d' % (m, int(e))


def main():
    a = AP.parse_args()
    W = rd(a.data, 'catalogues/window_sign_response.csv')
    X = rd(a.data, 'candidates/crossings_at_star.csv')
    S = rd(a.data, 'sensitivity/system_limits_at_star.csv')
    res = []

    def put(q, v):
        res.append(dict(quantity=q, printed=str(v)))
        print('  %-70s %s' % (q, v))
    kinds = {}
    for w in W:
        kinds[w['window_use']] = kinds.get(w['window_use'], 0) + 1
    put('windows read at the star as stored', kinds.get('as published', 0))
    put('windows re-read at the star', kinds.get('re-extracted', 0))
    put('windows with the limit divided by the response', kinds.get('limit divided by response', 0))
    put('windows left out', sum(v for k, v in kinds.items() if k.startswith('excluded')))
    put('blocks with a window left out', len({w['eb'] for w in W if w['included'] == '0'}))
    at = [x for x in X if x['at_star'] == '1']
    put('crossings at the stars', len(at))
    put('of them attributed', sum(1 for x in at if x['attributed'] == '1'))
    put('of them unattributed', sum(1 for x in at if x['attributed'] == '0'))
    H = [s for s in S if s['eirp90_W'] not in ('', 'inf') and s['position_conditional'] == '0']
    e9 = [float(s['eirp90_W']) for s in H]
    ul = [float(s['eirp_upper_limit_W']) for s in H]
    put('systems in the summaries', len(H))
    put('median 90 per cent recovery power (W)', sci(statistics.median(e9)))
    put('systems at or below 1e15 W', sum(1 for x in e9 if x <= 1e15))
    put('median upper limit (W)', sci(statistics.median(ul)))
    put('systems with an upper limit at or below 1e15 W', sum(1 for x in ul if x <= 1e15))
    put('deepest 90 per cent recovery power (W)', sci(min(float(s['eirp90_W']) for s in S
                                                         if s['eirp90_W'] not in ('', 'inf'))))
    if a.json:
        with open(a.json, 'w') as fh:
            json.dump(dict(results=res), fh, indent=1)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
