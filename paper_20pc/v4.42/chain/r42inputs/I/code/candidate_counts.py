#!/usr/bin/env python3
"""Rebuild the article's candidate counts from the candidate catalogue of this archive.

    python3 candidate_counts.py [--data DIR] [--json OUT]

Reads candidates/candidate_table.csv (one row per candidate or secondary peak of the article's candidate table) and
prints: the candidates outside the full line mask in the main sample, those outside the pre-inspection mask, the
secondary peaks, the spectral windows holding two candidates outside the mask, the strongest candidate outside the
mask, the 12 m candidates at T >= 5.25 outside each mask.
Needs Python 3 only.
"""
import argparse
import csv
import json
import os

AP = argparse.ArgumentParser(description=__doc__.split('\n')[0])
AP.add_argument('--data', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
AP.add_argument('--json', default=None)


def main():
    a = AP.parse_args()
    with open(os.path.join(a.data, 'candidates', 'candidate_table.csv'), newline='') as fh:
        R = list(csv.DictReader(fh))
    res = []

    def put(q, v):
        res.append(dict(quantity=q, printed=str(v)))
        print('  %-72s %s' % (q, v))

    A = [r for r in R if r['block'] == 'A']
    B = [r for r in R if r['block'] == 'B']
    S = [r for r in R if r['block'] == 'S']
    put('candidates outside the full mask (main sample)', len(A))
    put('candidates outside the pre-inspection mask (main sample)', len(A) + len(B))
    put('secondary peaks outside the mask', len(S))
    put('spectral windows with two candidates outside the mask', sum(1 for r in A if r['two'] == 'True'))
    put('strongest candidate outside the full mask, T', '%.2f' % max(float(r['T']) for r in A))
    put('12 m candidates at T >= 5.25 outside the full mask',
        sum(1 for r in A if r['array'] == '12m' and float(r['T']) >= 5.25))
    put('12 m candidates at T >= 5.25 outside the pre-inspection mask',
        sum(1 for r in A + B if r['array'] == '12m' and float(r['T']) >= 5.25))
    if a.json:
        with open(a.json, 'w') as fh:
            json.dump(dict(results=res), fh, indent=1)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
