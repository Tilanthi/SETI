#!/usr/bin/env python3
r"""r41-F1 (A1): the weaker unattributed cell(s) found by the R1 re-extractions (counted in \QaObs through
t1d_basis_r39.reext_new_weaker) in the columns of Table 5 (tab_sixcells), from the R1 products.
Reads r40/R1/results/r1_windows.csv (crossings with drift; v_bary/v_sys used by collect_r1's line mask) and the
window's *_result.json / *_search.npz.  Writes reext_weaker_F1.json."""
import csv, json, os, numpy as np
R1 = '/data/work/astra-pa/SETI/r40/R1'
CK = 299792.458
out = []
for r in csv.DictReader(open(R1 + '/results/r1_windows.csv')):
    if r['published_window'] != 'True':
        continue
    ev = json.loads(r['crossings'])
    if len(ev) < 2:
        continue
    prim = max(ev, key=lambda c: c['T'])
    weak = [c for c in ev if c is not prim and not c['attributed']]
    if not weak:
        continue
    pd = r['product_dir']
    stem = [f for f in os.listdir(pd) if f.endswith('_spw%s_result.json' % r['spw'])][0].replace('_result.json', '')
    res = json.load(open(os.path.join(pd, stem + '_result.json')))
    z = np.load(os.path.join(pd, stem + '_search.npz'))
    fq = z['freqs'] / 1e9
    prof = z['best_src'][0]; dr = z['best_drift'][0]
    step, dmax = res['drift_step_Hz_s'], res['drift_max_Hz_s']
    idx = lambda d: int(round((d + dmax) / step))
    ch = lambda f: int(np.argmin(np.abs(fq - f)))
    vb, vs = float(r['v_bary']), float(r['v_sys'])
    fstar = lambda f: f * (1 - vb / CK) * (1 + vs / CK)
    for w in weak:
        cw, cp = ch(w['nu_topo_GHz']), ch(prim['nu_topo_GHz'])
        assert abs(prof[cw] - w['T']) < 1e-5 and abs(prof[cp] - prim['T']) < 1e-5
        out.append(dict(star=r['star'], system=r['system'], eb=r['eb'], spw=int(r['spw']),
                        pb_fwhm_arcsec=round(res['primary_beam_fwhm_arcsec'], 2), chanw_kHz=round(res['chanwidth_Hz'] / 1e3, 3),
                        f_topo_GHz=round(w['nu_topo_GHz'], 6), f_star_GHz=round(fstar(w['nu_topo_GHz']), 6),
                        T=round(w['T'], 3), drift_Hz_s=round(float(dr[cw]), 1), drift_trial=idx(float(dr[cw])),
                        n_trials=res['n_drift_trials'], drift_step_Hz_s=round(step, 3),
                        primary_f_topo_GHz=round(prim['nu_topo_GHz'], 6), primary_f_star_GHz=round(fstar(prim['nu_topo_GHz']), 6),
                        primary_T=round(prim['T'], 3), primary_drift_Hz_s=round(float(dr[cp]), 1),
                        primary_attributed=prim['attributed'], offset_chan=cw - cp, offset_trials=idx(float(dr[cw])) - idx(float(dr[cp])),
                        freq_axis_ascending=bool(fq[-1] > fq[0]), v_bary=vb, v_sys=vs,
                        published_basis=r['published_basis'], frame_read=r['frame_read']))
json.dump(out, open('reext_weaker_F1.json', 'w'), indent=1)
print(json.dumps(out, indent=1))
