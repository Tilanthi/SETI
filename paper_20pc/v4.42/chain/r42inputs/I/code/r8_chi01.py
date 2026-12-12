"""r42-I (ruling R8): online-flag effect on the one legacy (scriptForCalibration) test block, chi01 Ori A002_X74deb6_Xff1:
products with flagcmd online flags (targets/) vs without (noOF/), every spw: max |Delta T| of the star's drift-maximised
statistic over channels, and the change of the median per-channel noise sigma."""
import glob, json, os, sys
import numpy as np
R = '/data/work/astra-pa/SETI/r42/P1'
out = {}
for f in sorted(glob.glob(R + '/targets/chi01Ori_A002_X74deb6_Xff1/products/*_search.npz')):
    g = f.replace('/targets/', '/noOF/')
    a, b = np.load(f, allow_pickle=True), np.load(g, allow_pickle=True)
    ia = [i for i, n in enumerate(a['names']) if str(n).lower() in ('star', 'src', 'target')] or [0]
    ib = [i for i, n in enumerate(b['names']) if str(n).lower() in ('star', 'src', 'target')] or [0]
    ta, tb = a['best_src'][ia[0]], b['best_src'][ib[0]]
    sa, sb = np.nanmedian(a['sigma']), np.nanmedian(b['sigma'])
    out[os.path.basename(f)] = dict(name=str(a['names'][ia[0]]), max_dT=float(np.nanmax(np.abs(ta - tb))),
                                   noise_change_pct=float(100 * (sa / sb - 1)), Tmax_new=float(np.nanmax(ta)),
                                   Tmax_old=float(np.nanmax(tb)))
res = dict(eb='A002_X74deb6_Xff1', star='chi01 Ori', per_spw=out,
           max_dT=max(v['max_dT'] for v in out.values()),
           max_abs_noise_change_pct=max(abs(v['noise_change_pct']) for v in out.values()))
json.dump(res, open(sys.argv[1], 'w'), indent=1)
print(json.dumps(res, indent=1))
