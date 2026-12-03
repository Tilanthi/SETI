#!/usr/bin/env python3
"""r37-A4 Part 3: the 30 unattributed quality-passing crossings (28 census + 2 archival tail) from counts_r15.py's
own sets, with the window edges and channel width the ledger records."""
import json, os, sys
CHAIN = '/workspace/SETI/paper_20pc/v4.36/chain'
src = open(os.path.join(CHAIN, 'counts_r15.py')).read().split('\n')
cut = next(i for i, l in enumerate(src) if l.startswith('# ★ r28 (R2-m13): the crossing dynamic spectra'))
ns = {'__file__': os.path.join(CHAIN, 'counts_r15.py'), '__name__': 'counts_r15_partial'}
os.chdir(CHAIN); sys.path.insert(0, CHAIN)
exec(compile('\n'.join(src[:cut]), 'counts_r15_partial', 'exec'), ns)
tail_ids = {id(r) for r in ns['TAIL']}
TAILWIN = {'A002_X1190de8_Xd526': (344.28942442669586, 346.01452208294586, 488281.25),
           'A002_X11adad7_X25c5e': (344.2991558521377, 346.0242535083877, 488281.25)}
UN = [r for r in ns['LED'] if not r['attributed'] and r['eb'] != ns['FAILBLOCK']]
out = []
for r in UN:
    f = (r.get('frame') or {}).get('f_topo', r['freq'])
    w = ns['WIN'][id(r)]
    if w is not None:
        c = ns['CAT'][w]; flo, fhi, cw = float(c['flo_GHz']), float(c['fhi_GHz']), float(c['chanw_Hz'])
        wsrc = 'per_target_results_v3.99.csv row %d' % w
    else:   # archival-tail windows: the block's own *_result.json on the SETI host (hyd-astra), spw3 of each
        flo, fhi, cw = TAILWIN[r['eb']]; wsrc = 'targets/HD14055_B7_EB_*/products/%s_spw3_result.json' % r['eb']
    out.append(dict(star=r['star'], star_key=r['star'].replace(' ', '').upper(), eb=r['eb'], f_topo_GHz=f,
                    flo_GHz=flo, fhi_GHz=fhi, chanw_Hz=cw, window_source=wsrc,
                    tstar=r['tstar'], set=('archival tail' if id(r) in tail_ids else 'census')))
json.dump(out, open('/workspace/SETI/referee_r37/results/A4/unattributed_30.json', 'w'), indent=1)
import collections
print(len(out), collections.Counter(o['set'] for o in out), len({o['star'] for o in out}))
