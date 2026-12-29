# only to record which window wins each (system, 1 MHz) bin. Exec'd by l_r56.py in the l_r55_c56 namespace (NS).
import collections, json, os
import numpy as np


def keyed_union(s_, E, coarse_by_sys, fine_sys, fur_fn, curves=None):
    """same as cover system_union + all_union, but best[i] = (q, source, key). curves: optional {key: (A_l, mu_l, s_l)} override (held-out)."""
    best = {}
    if s_ in fine_sys:
        for w in [w for w in BYS[s_] if is_fine(w)]:
            if curves and w['key'] in curves:
                ids, pl = GU['main_bins'](w)
                fac = L5EB.get(w['eb'], 1.0)
                x = (E / fac) / (unit(w, 'nom') * pl)
                A, mu, sg = curves[w['key']]
                q = A * norm.cdf((np.log(np.maximum(x, 1e-300)) - mu) / sg)
            else:
                ids, q = GU['q_main_bins'](w, E)
            for i, x in zip(ids.tolist(), q.tolist()):
                if x > best.get(i, (-1.0,))[0]:
                    best[i] = (x, 'f', w['key'])
        bw = best_window(s_, 'nom'); ubm = ul(bw, 'nom')
        for f in [f for f in FUR if f['system'] == s_]:
            qf = GU['q_window_mean'](bw, E * ubm * L5EB.get(bw['eb'], 1.0) / f['ul'])
            ids, _ = fur_fn(f)
            for i in ids.tolist():
                if qf > best.get(i, (-1.0,))[0]:
                    best[i] = (qf, 'o', 'FUR|%s|%.6f' % (f['eb'], f['nu_lo']))
    for k in coarse_by_sys.get(s_, []):
        d = COALL[k]
        if curves and k in curves:
            c2 = dict(d['c']); c2['A_l'], c2['mu_l'], c2['s_l'] = curves[k]
        else:
            c2 = d['c']
        ids, q = coarse_bins(c2, d['U'], E)
        for i, x in zip(ids.tolist(), q.tolist()):
            if x > best.get(i, (-1.0,))[0]:
                best[i] = (x, 'c', k)
    return best


CBYS = collections.defaultdict(list)
for k_, d_ in COALL.items():
    CBYS[d_['system']].append(k_)


def union_all(E, curves=None, systems=None, with_coarse=True):
    out = {}
    for s_ in (systems or sys_all):
        out[s_] = keyed_union(s_, E, CBYS if with_coarse else {}, list(MAINSYS), fur_bins_searched, curves)
    return out


def summary_from(UN, systems, qmod=None):
    """lam6, P6 from keyed unions; qmod(system, bin, q, src, key) -> q' (calibration)"""
    I6 = []
    W6 = []
    for s_ in systems:
        b = UN[s_]
        ids = np.array(sorted(b), np.int64)
        nu = (ids + 0.5) * 0.001
        in6 = (nu >= 211) & (nu <= 275)
        if qmod is None:
            q = np.array([b[i][0] for i in ids])
        else:
            q = np.array([qmod(s_, i, *b[i]) for i in ids])
        I6.append(q[in6].sum() * 0.001); W6.append(in6.sum() * 0.001)
    return dict(lam6=sum(I6) / 64, P6=float(np.prod([1 - x / 64 for x in I6])), I6=I6)


UN0 = union_all(1e15)
UN0f = union_all(1e15, systems=sys_fine, with_coarse=False)      # fine-channel sample: fine windows only (as quoted 0.55 / 57 %)
S0f = summary_from(UN0f, sys_fine)
S0a = summary_from(UN0, sys_all)
ck('L56-F1 keyed union reproduces v4.55 fine lam6/P6', abs(S0f['lam6'] - Pf['lam6']) < 1e-9 and abs(S0f['P6'] - Pf['P6']) < 1e-9, '%.6f %.6f' % (S0f['lam6'], S0f['P6']))
ck('L56-F1 keyed union reproduces v4.55 all-83 lam6/P6', abs(S0a['lam6'] - Pa['lam6']) < 1e-9 and abs(S0a['P6'] - Pa['P6']) < 1e-9, '%.6f %.6f' % (S0a['lam6'], S0a['P6']))


def contributions(UN, systems):
    con = collections.Counter(); src = {}; sysof = {}
    for s_ in systems:
        for i, (q, so, k) in UN[s_].items():
            nu = (i + 0.5) * 0.001
            if 211 <= nu <= 275:
                con[k] += q * 0.001; src[k] = so; sysof[k] = s_
    return con, src, sysof


RANK = {}
SEL = set()
for tag, systems, UNx in (('fine60', sys_fine, UN0f), ('all83', sys_all, UN0)):
    con, src, sysof = contributions(UNx, systems)
    tot = sum(con.values())
    cum = 0.0; sel = []
    for k, v in con.most_common():
        sel.append(k); cum += v
        if cum >= 0.9 * tot:
            break
    RANK[tag] = dict(total_GHz=tot, n_windows=len(con), n_selected=len(sel), selected=sel,
                     share_by_type={t: sum(v for k, v in con.items() if src[k] == t) / tot for t in ('f', 'o', 'c')},
                     selected_share_by_type={t: sum(con[k] for k in sel if src[k] == t) / tot for t in ('f', 'o', 'c')},
                     rows=[dict(key=k, system=sysof[k], type=src[k], contrib_GHz=con[k], share=con[k] / tot) for k, _ in con.most_common()])
    SEL |= set(sel)
    print('   L56-F1 %s: %d windows, total %.3f GHz-eff; %d windows give >= 90 %%; share by type %s; selected %s'
          % (tag, len(con), tot, len(sel), {t: round(x, 3) for t, x in RANK[tag]['share_by_type'].items()},
             {t: round(x, 3) for t, x in RANK[tag]['selected_share_by_type'].items()}), flush=True)
SELROWS = {}
for tag in RANK:
    for r in RANK[tag]['rows']:
        if r['key'] in SEL:
            SELROWS.setdefault(r['key'], dict(r, tags=[]))['tags'].append(tag)
# E_unit for the injection power window
for k, r in SELROWS.items():
    if r['type'] == 'f':
        w = [w for w in BYS[r['system']] if w['key'] == k][0]
        r['E_unit'] = unit(w, 'nom') * L5EB.get(w['eb'], 1.0)
        r['curve'] = (float(w['A_l']), float(w['mu_l']), float(w['s_l']))
        r['eb'] = w['eb']
    elif r['type'] == 'c':
        d = COALL[k]
        r['E_unit'] = d['U']
        r['curve'] = (float(d['c']['A_l']), float(d['c']['mu_l']), float(d['c']['s_l']))
    else:
        r['E_unit'] = None; r['curve'] = None
J56['rank'] = {t: {k: v for k, v in RANK[t].items() if k != 'rows'} for t in RANK}
import pandas as pd  # noqa: E402
pd.DataFrame([dict(r, tags='+'.join(r['tags'])) for r in SELROWS.values()]).sort_values('contrib_GHz', ascending=False).to_csv(
    os.path.join(OUT56, 'freqchk_selected_windows.csv'), index=False)
for tag in RANK:
    pd.DataFrame(RANK[tag]['rows']).to_csv(os.path.join(OUT56, 'freqchk_rank_%s.csv' % tag), index=False)
