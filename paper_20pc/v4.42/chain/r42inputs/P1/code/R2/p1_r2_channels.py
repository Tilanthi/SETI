#!/usr/bin/env python3
"""P1 r42: the per-channel table of the R2 hand-off (frozen/window_channels.csv.gz: window_key, channel, nu_star_GHz,
masked, ploc_rel) from out/chan.json, in the record's format (7 / 4 decimals; every Class-A window of the table)."""
import csv, gzip, json, sys
C = json.load(open(sys.argv[1]))
with gzip.open(sys.argv[2], 'wt', newline='') as fh:
    w = csv.writer(fh); w.writerow(['window_key', 'channel', 'nu_star_GHz', 'masked', 'ploc_rel'])
    n = 0
    for k in sorted(C):
        v = C[k]
        for i, (f, m, p) in enumerate(zip(v['nu_star_GHz'], v['masked'], v['ploc_rel'])):
            w.writerow([k, i, '%.7f' % f, int(m), '%.4f' % p]); n += 1
print(len(C), 'windows', n, 'channels')
