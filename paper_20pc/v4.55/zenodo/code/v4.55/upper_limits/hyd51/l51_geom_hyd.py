#!/usr/bin/env python3
"""r51-L L51-2b (server, light): (i) blank-sky position radii in synthesised beams for the HD 45184 / HD 377 7 m EBs
(as-run E1 extractor geometry: pb from a hard-coded 12 m dish, annulus 0.14-0.78 pb, seed 20260825);
(ii) scan of every limit window (60) for pre-fix geometry: stored pb_fwhm vs 1.22 lambda / D, D from ASDM Antenna.xml.
usage: l51_geom_hyd.py limit_ebs.txt out.json result_index.txt"""
import sys, os, json, glob, math, re
import numpy as np
SETI = '<data>/SETI'
ROOTS = [SETI + '/r39/T7/asdm/%s', SETI + '/r44/L/s14/asdm/%s', SETI + '/r45/F/asdm/%s', SETI + '/r45/v/asdm/%s']
C = 299792458.0


def dish_of(eb):
    for p in ROOTS:
        f = (p % eb) + '/Antenna.xml'
        if os.path.exists(f):
            t = open(f).read()
            d = [float(x) for x in re.findall(r'<dishDiameter>\s*([0-9.]+)\s*</dishDiameter>', t)]
            nm = re.findall(r'<name>\s*(\S+)\s*</name>', t)
            return float(np.median(d)) if d else None, len(d), sorted(set(n[:2] for n in nm))
    for f in glob.glob(SETI + '/r41/K4/asdm/*/%s/Antenna.xml' % eb):
        t = open(f).read()
        d = [float(x) for x in re.findall(r'<dishDiameter>\s*([0-9.]+)\s*</dishDiameter>', t)]
        nm = re.findall(r'<name>\s*(\S+)\s*</name>', t)
        return float(np.median(d)) if d else None, len(d), sorted(set(n[:2] for n in nm))
    return None, 0, []


def probe_positions_E1(pb, seed=20260825):
    rng = np.random.default_rng(seed)
    ann_lo, ann_hi = 0.14 * pb, 0.78 * pb
    rr = np.sqrt(rng.uniform(ann_lo ** 2, ann_hi ** 2, 512))
    return rr


out = dict(scan=[], e1=[])
IDX = {}
for f in open(sys.argv[3]):
    f = f.strip(); b = os.path.basename(f)
    IDX.setdefault(b.split('_spw')[0], []).append(f)
for line in open(sys.argv[1]):
    sysn, eb, nulo, other = line.strip().split(',')
    nulo = float(nulo)
    res = sorted(IDX.get(eb, []))
    best = None
    for f in res:
        try:
            j = json.load(open(f))
        except Exception:
            continue
        lo = min(j.get('freq_lo_GHz', 0), j.get('freq_hi_GHz', 0))
        if abs(lo - nulo) < 0.05:
            best = (f, j); break
    d, nant, pre = dish_of(eb)
    r = dict(system=sysn, eb=eb, nu_lo=nulo, other=other, dish_asdm=d, n_ant=nant, ant_prefix=pre)
    if best:
        f, j = best
        nu = 0.5 * (j['freq_lo_GHz'] + j['freq_hi_GHz']) * 1e9
        pb = j.get('primary_beam_fwhm_arcsec')
        r.update(result=f, pb=pb, dish_from_pb=(1.22 * C / nu / math.radians(pb / 3600.0)) if pb else None)
    out['scan'].append(r)
    print(r.get('system'), eb, d, nant, r.get('pb'), r.get('dish_from_pb'), flush=True)

for eb, bmax, nu in (('A002_X126d12f_X259f', 48.87265628562722, 230.53), ('A002_X1268362_X812d', 43.525305299456754, 230.54)):
    pb12 = math.degrees(1.22 * C / (nu * 1e9) / 12.0) * 3600
    pb7 = math.degrees(1.22 * C / (nu * 1e9) / 7.0) * 3600
    syn = math.degrees(1.22 * C / (nu * 1e9) / bmax) * 3600
    rr = probe_positions_E1(pb12)
    rb = rr / syn
    out['e1'].append(dict(eb=eb, pb12=pb12, pb7=pb7, syn=syn, ann_lo=0.14 * pb12, ann_hi=0.78 * pb12,
                          beams_min=float(rb.min()), beams_max=float(rb.max()), frac_lt1=float((rb < 1).mean()),
                          frac_lt2=float((rb < 2).mean()), frac_lt05=float((rb < 0.5).mean()),
                          fixed_lo_beams=max(0.14 * pb7, 2 * syn) / syn, fixed_hi_beams=0.78 * pb7 / syn))
    print(out['e1'][-1], flush=True)
json.dump(out, open(sys.argv[2], 'w'), indent=1, default=str)
print('DONE')
