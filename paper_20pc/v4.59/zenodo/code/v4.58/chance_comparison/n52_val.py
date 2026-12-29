#!/usr/bin/env python3
"""N52-VAL: validate the one-offset conversion (vrec + D_EFF[12m]) used for the 84 carried-over 12 m windows, on the 12 m windows
where both the all-positions (vrec) and the measured leave-one-beam-out (vad) blank-sky maxima exist. Writes results/N/val_n52.json."""
import contextlib, io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
R52 = '<work>/SETI/review_r52'
os.environ['N50_OUT'] = R52 + '/tmpN/n50out'; os.environ['N50LIB_TMP'] = R52 + '/tmpN/n49lib_out'
os.environ.setdefault('N_CHAIN', '<work>/SETI/r51build/i51/chain')
import numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    import n50lib as N
L, NC = N.L, N.NC
D = float(NC.ST['DEFF']['12m'])
DUP = {'twa3a576064'}
out = dict(D_EFF_12m=D)
for lab, pool in (('counted', N.CNT), ('all', N.W)):
    ws = [w for w in pool if w['array'] == '12m' and w['adkind'] == 'measured' and NC.norm(w['star']) not in DUP]
    for th in (5.0, 5.5):
        R = L.R('12m', th, 'R_lobo')
        pm = np.array([min(1.0, float((w['vad'] >= th).mean()) / R) for w in ws])
        pp = np.array([min(1.0, float((w['vrec_'] + D >= th).mean()) / R) for w in ws])
        d = pp - pm
        out['%s|%.2f' % (lab, th)] = dict(n=len(ws), measured=float(pm.sum()), predicted=float(pp.sum()), ratio=float(pp.sum() / pm.sum()),
                                          diff=float(pp.sum() - pm.sum()), rms_per_window=float(np.sqrt((d ** 2).mean())),
                                          median_per_window=float(np.median(d)), mean_measured_per_window=float(pm.mean()))
        print(lab, th, out['%s|%.2f' % (lab, th)])
# which of the nine strongest lie in the 84 carried-over windows
nine = [r for r in __import__('csv').DictReader(open(R52 + '/results/N/perwindow_all386_n52.csv')) if r['star_T_any'] != 'nan' and float(r['star_T_any']) >= 5.5]
out['nine_in_scaled'] = [(r['star'], r['eb'], r['lo'], r['star_T_any']) for r in nine if r['blank_sky_kind'] == 'scaled']
print('nine in carried-over windows:', out['nine_in_scaled'])
json.dump(out, open(R52 + '/results/N/val_n52.json', 'w'), indent=1)
