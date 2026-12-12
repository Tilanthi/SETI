#!/usr/bin/env python3
"""r41-K1 (C1a): for every coarse (Class B) window read at the star (main sample, windows_config_B) and every bright-star
window (r39-T5, windows_config_t5), the largest group statistic at the star, split into attributed / unattributed with
the survey's own grouping (contiguous channels whose maximum over drifts is >= 5; a group's T and frequency are those
of its largest cell) and line mask (star frame, the config's mask intervals = the rule of r2_inj.mask_channels).
Also: the largest T at any unmasked channel (below-trigger readings), and the fraction of the 512 control positions of
the block that reach the trigger (whole-field indicator, Table 1 note g).
Usage: k1_tstar.py CONFIG_B.json CONFIG_T5.json OUT.csv"""
import csv, json, os, sys
for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_v, '1')
import numpy as np
sys.path.insert(0, '/data/work/astra-pa/SETI/r40/R2/code')
from r2_inj import mask_channels, TRIG, CLEAN   # the injection code's own mask rule and thresholds

USE = ('as published', 're-extracted', 'T5 sign-corrected')
rows = []
for path, setname in ((sys.argv[1], 'coarse'), (sys.argv[2], 'T5')):
    C = json.load(open(path))
    for w in C['windows'].values():
        if w['window_use'] not in USE or not w.get('stem'):
            continue
        zr = np.load(w['stem'] + '_search.npz', allow_pickle=True)
        M = np.asarray(zr['best_src'])[0].astype(float)
        fz = np.asarray(zr['freqs'])
        masked, nu = mask_channels(fz / 1e9, w, C['mask_intervals'])
        groups = []
        c, n = 0, M.size
        while c < n:
            if M[c] >= TRIG:
                a = c
                while c + 1 < n and M[c + 1] >= TRIG:
                    c += 1
                pk = a + int(np.argmax(M[a:c + 1]))
                groups.append((a, c, pk, float(M[pk]), bool(masked[pk])))
            c += 1
        un = [g for g in groups if not g[4]]
        at = [g for g in groups if g[4]]
        gmax = max(un, key=lambda g: g[3]) if un else None
        ctrl = np.asarray(zr['ctrl_max']).astype(float)
        rows.append(dict(set=setname, key=w['key'], system=w['system'], star=w['star'], eb=w['eb'],
                         nu_lo_GHz=w['nu_lo_GHz'], nu_hi_GHz=w['nu_hi_GHz'], chan_width_Hz=w['chan_width_Hz'],
                         N=w['N'], array=w['array'], window_use=w['window_use'],
                         search_class=w.get('search_class', 'B'),
                         n_groups=len(groups), n_unattr=len(un), n_attr=len(at),
                         T_unattr_max=(gmax[3] if gmax else np.nan),
                         f_unattr_max_GHz=(fz[gmax[2]] / 1e9 if gmax else np.nan),
                         T_attr_max=(max(g[3] for g in at) if at else np.nan),
                         T_unmasked_max=(float(M[~masked].max()) if (~masked).any() else np.nan),
                         unmasked_frac=float((~masked).mean()),
                         ctrl_frac_trig=float((ctrl >= TRIG).mean()), ctrl_frac_6=float((ctrl >= CLEAN).mean()),
                         n_ctrl=int(ctrl.size), stem=w['stem']))
with open(sys.argv[3], 'w', newline='') as fh:
    wr = csv.DictWriter(fh, fieldnames=list(rows[0]))
    wr.writeheader(); wr.writerows(rows)
print(len(rows), 'windows')
