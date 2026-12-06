#!/usr/bin/env python3
"""r37-A4: execute counts_r15.py (v4.36 chain) up to the census visibility-fit join (before any file is written)
and dump, for each census crossing, the fit status the paper counts and the fitted Re/sigma, Im/sigma, controls."""
import json, os, sys
CHAIN = '/workspace/SETI/paper_20pc/v4.36/chain'
src = open(os.path.join(CHAIN, 'counts_r15.py')).read().split('\n')
cut = next(i for i, l in enumerate(src) if l.startswith('# ★ r28 (R2-m13): the crossing dynamic spectra'))
ns = {'__file__': os.path.join(CHAIN, 'counts_r15.py'), '__name__': 'counts_r15_partial'}
os.chdir(CHAIN); sys.path.insert(0, CHAIN)
exec(compile('\n'.join(src[:cut]), 'counts_r15_partial', 'exec'), ns)
out = []
for r in ns['CS_X']:
    f = (r.get('frame') or {}).get('f_topo', r['freq'])
    st = ns['_vfit'](r)
    fx = [x for x in ns['_VFIX'] if x['eb'] == r['eb'] and abs(x['f_cross_GHz'] - f) < 5e-4]
    vrow = [v for v in ns['VF'] if v['eb'] == r['eb'] and v['f_cross_GHz'] and abs(float(v['f_cross_GHz']) - f) < 5e-4]
    if not vrow and ns['_VFEB'][r['eb']] == 1 and ns['_LDEB'][r['eb']] == 1:
        vrow = [v for v in ns['VF'] if v['eb'] == r['eb']]
    d = dict(star=r['star'], eb=r['eb'], band=r.get('band'), f_topo=f, freq=r['freq'], tstar=r['tstar'],
             attributed=r['attributed'], quality_pass=(r['eb'] != ns['FAILBLOCK']), vis_status=st,
             drift_Hz_s=r.get('drift_Hz_s'), line=r.get('line'))
    if fx:
        k = fx[0]['corrected']; d.update(re=k['re'], im=k['im'], ctrl=max(k['ring_max'], k.get('freq_max', -1e9)), fit_src='visfit_fix_r35')
    elif vrow:
        v = vrow[0]
        def g(x):
            try: return float(v[x])
            except Exception: return None
        d.update(re=g('re_adopted'), im=g('im_adopted'), ctrl=g('ctrl_adopted'), fit_src=v.get('fit_source'))
    out.append(d)
json.dump(out, open(sys.argv[1], 'w'), indent=1)
print(len(out), {s: sum(1 for d in out if d['vis_status'] == s) for s in set(d['vis_status'] for d in out)})
