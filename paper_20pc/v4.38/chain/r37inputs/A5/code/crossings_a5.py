#!/usr/bin/env python3
"""r37-A5: assemble the crossings of every searched set with their star-frame
frequency, using the chain's own frame module (maskframe_v411, read-only import;
no generator is run and nothing is written in the chain).

Sets: census + archival tail (ledger.json, 53 rows), reserved hold-out
(holdout_v412 recipe: r11inputs/events/cross_holdout.json + maskframe_v411.holdout_inputs),
archival extension (quality_r19 recipe: export_extension.json, reported blocks,
star_snr >= trigger), control beyond 40 pc (cross_oos.json; sky frame).
Writes results/A5/crossings_all_a5.csv
"""
import csv, json, os, re, sys

CH = '/workspace/SETI/paper_20pc/v4.36/chain'
OUTD = '/workspace/SETI/referee_r37/results/A5'
sys.path.insert(0, CH)
os.chdir(CH)
import maskframe_v411 as mf  # noqa
import star_alias  # noqa

C = 299792.458
TRIG = 5.0
EV = os.path.join(CH, 'r11inputs', 'events')
out = []

# ---- census + archival tail: the ledger
LED = json.load(open('ledger.json'))['rows']
# which ledger rows are the archival tail: the two HD 14055 rows outside the census
# (counts table row 1.2); ledger rows carry 'source'
for r in LED:
    fr = r['frame']
    out.append(dict(set='census_or_tail', star=r['star'], display=r.get('display') or r['star'],
                    eb=r['eb'], nu_topo=fr['f_topo'], v_bary=fr['v_bary'], v_sys=fr['v_sys'],
                    v_sys_src=fr.get('v_sys_src'), nu_star=r['freq_stellar'], tstar=r['tstar'],
                    attributed=bool(r['attributed']), mask_line=r['line'], mask_dv=r['dv_stellar'],
                    source=r.get('source')))

# ---- hold-out
XH = json.load(open(os.path.join(EV, 'cross_holdout.json')))
for c in XH:
    vc, vs = mf.holdout_inputs(c)
    att, line, dv, note = mf.crossing_attributed(c['freq_GHz'], vc, vs)
    fb, fs = mf.to_stellar(c['freq_GHz'], vc, vs)
    out.append(dict(set='holdout', star=c['star'], display=star_alias.display(c['star']),
                    eb=c['eb'], nu_topo=c['freq_GHz'], v_bary=vc, v_sys=vs, v_sys_src='holdout vsys_holdout_v412',
                    nu_star=fs, tstar=c.get('tstar') or c.get('snr'), attributed=bool(att),
                    mask_line=line, mask_dv=dv, source='holdout'))

# ---- archival extension (quality_r19 rule)
EXTEXP = json.load(open('export_extension.json'))['rows']
EXT_ALL_EB = {r['eb'] for r in EXTEXP if r.get('star_snr') is not None}
EPS_EB = {r['eb'] for r in EXTEXP if r['star_name'] == 'eps Eri' and int(r.get('band') or 0) == 6}
REP = EXT_ALL_EB - EPS_EB
REST = {k: v[0] for k, v in mf.TRANS.items() if mf.species(k) not in mf.NOTED_SPECIES}
for r in EXTEXP:
    if r['eb'] not in REP or r.get('star_snr') is None or float(r['star_snr']) < TRIG:
        continue
    f = r.get('_star_peak_freq')
    vb, _ = mf.vbary(r['eb'], r['flo'])
    vs, _s, _b = mf.vsys(r['star_name'])
    fs = None if f is None else f * (1 - (vb or 0) / C) * (1 + (vs or 0) / C)
    if fs is not None:
        k = min(REST, key=lambda q: abs(fs - REST[q]) / REST[q])
        dv = C * (fs - REST[k]) / REST[k]
    else:
        k, dv = None, None
    out.append(dict(set='extension', star=r['star_name'], display=star_alias.display(r['star_name']),
                    eb=r['eb'], nu_topo=f, v_bary=vb, v_sys=vs, v_sys_src=_s, nu_star=fs,
                    tstar=float(r['star_snr']), attributed=(dv is not None and abs(dv) <= 50.0),
                    mask_line=k, mask_dv=dv, source='extension', res=r.get('res')))

# ---- control beyond 40 pc: sky frame only
for c in json.load(open(os.path.join(EV, 'cross_oos.json'))):
    out.append(dict(set='beyond40pc', star=c.get('star'), display=c.get('star'), eb=c.get('eb'),
                    nu_topo=c.get('freq_GHz'), v_bary=None, v_sys=None, v_sys_src='sky frame',
                    nu_star=None, tstar=c.get('tstar') or c.get('snr'), attributed=None,
                    mask_line=None, mask_dv=None, source='oos'))

os.makedirs(OUTD, exist_ok=True)
keys = ['set', 'star', 'display', 'eb', 'nu_topo', 'v_bary', 'v_sys', 'v_sys_src', 'nu_star', 'tstar',
        'attributed', 'mask_line', 'mask_dv', 'source', 'res']
with open(os.path.join(OUTD, 'crossings_all_a5.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=keys, extrasaction='ignore')
    w.writeheader()
    for o in out:
        w.writerow(o)
from collections import Counter
print(Counter((o['set'], o['attributed']) for o in out))
