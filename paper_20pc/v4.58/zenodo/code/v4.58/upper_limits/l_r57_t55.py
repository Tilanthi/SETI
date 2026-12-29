# r57-L stage T: T55 (C57-T55; L57-T1). Exec'd by l_r57.py in the v4.56 machinery namespace.
# Local part: the 60 fine systems' limit windows (record best_window, nominal) with record m6 -> results/L/t55/t55_keys.json (for hyd).
# Result part (if results/L/t55/t55_r57.json from hyd code/L/hyd57/t55_hyd.py exists): median / 5-95 % / eps Eri of m90(5.5)/m90(6).
import json, os
import numpy as np

TD = os.path.join('<work>/SETI/review_r58/results/L', 't55')
os.makedirs(TD, exist_ok=True)
WLR = {r['key']: r for r in rows(os.path.join('<work>/SETI/r51build/i51/chain', 'r2c4', 'window_limits.csv'))}
TK = {}
for s in MAINSYS:
    bw = best_window(s, 'nom')
    k = bw['key']
    TK[s] = dict(key=k, eb=bw['eb'], m6_bw=float(bw['m6']) if bw.get('m6') not in (None, '') else None,
                 m6_r2c4=float(WLR[k]['m6']) if k in WLR else None, fold=FOLD.get(s, {}).get('eb'),
                 fold_ratio=FOLD.get(s, {}).get('ratio'), ul_nom=float(ul(bw, 'nom')))
for s, v in TK.items():
    if v['fold']:
        fs = [f for f in FUR if f['system'] == s and f['eb'] == v['fold']]
        fs = sorted(fs, key=lambda f: f['ul'])
        cand = [x for x in CKF[v['fold']] if abs(min(x['f_lo'], x['f_hi']) - fs[0]['nu_lo']) < 0.01]
        v['fold_key'] = cand[0]['key']
        v['fold_window'] = FOLD[s].get('window')
        v['n_fold_windows'] = len(fs)
json.dump(TK, open(os.path.join(TD, 't55_keys.json'), 'w'), indent=1)
print('   T55 keys: %d systems, %d folded (limit from another observation): %s' % (len(TK), sum(v['fold'] is not None for v in TK.values()),
      [s for s, v in TK.items() if v['fold']]), flush=True)
TR = os.path.join(TD, 't55_r57.json')
if os.path.exists(TR):
    R = json.load(open(TR))
    rat, gate, used = [], [], {}
    for s, v in TK.items():
        r = R.get(v.get('fold_key') or v['key'])
        if not r or not r.get('ok'):
            continue
        g_ = r['gate']
        gate.append(g_)
        used[s] = dict(ratio=r['m90_55'] / r['m90_rec6'], gate=g_, agree=r['agree_gT6'], n=r['n'], fold=v['fold'])
        rat.append(used[s]['ratio'])
    rat = np.array(rat)
    J57['t55'] = dict(n=len(rat), median=float(np.median(rat)), p5=float(np.percentile(rat, 5)), p95=float(np.percentile(rat, 95)),
                      min=float(rat.min()), max=float(rat.max()), eps_eri=used.get('eps Eri', {}).get('ratio'), max_gate=float(np.nanmax(gate)),
                      min_agree=min(u['agree'] for u in used.values()), per_system=used)
    print('   T55:', {k: v for k, v in J57['t55'].items() if k != 'per_system'}, flush=True)
    ck('L57-T1 gate: refit with rec6 reproduces the record m6 within 1e-4 (every window used)', J57['t55']['max_gate'] < 1e-4, '%.2e' % J57['t55']['max_gate'])
    ck('L57-T1 gate: (gT >= 6 and not gattr) agrees with rec6 for >= 99.9 % of injections', J57['t55']['min_agree'] >= 0.999, '%.5f' % J57['t55']['min_agree'])
