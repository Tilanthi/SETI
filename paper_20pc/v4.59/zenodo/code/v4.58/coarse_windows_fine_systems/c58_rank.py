#!/usr/bin/env python3
r"""r58-C stage 1 (C58-C2, C58-C5 part): window attribution of the v4.57 all-83 Band 6 coverage at 1e15 W.
record trees read-only), then repeats all_union with the winning window of every 1 MHz bin recorded.
Writes results/C/rank_c58.csv (all windows: key, kind, system, C_w GHz, won Band 6 bins, edge-share of won bins) and
results/C/rank_c58.json (selection + gate). Run (container, ~3 min):
"""
import collections, json, math, os, runpy, sys
import numpy as np

SB = '<work>/SETI/review_r58/tmpC/sb'
OUTD = '<work>/SETI/review_r58/results/C'
G = runpy.run_path(os.path.join(SB, 'code', 'L', 'l_r57.py'), run_name='l57sb')
NS = G['NS']
assert not G['FAIL'], G['FAIL']
GU = NS['GU']
MAINSYS, BYS, FUR, CHN, F = NS['MAINSYS'], NS['BYS'], NS['FUR'], NS['CHN'], NS['F']
is_fine, best_window, ul, unit, L5EB, masked, BIN = NS['is_fine'], NS['best_window'], NS['ul'], NS['unit'], NS['L5EB'], NS['masked'], NS['BIN']
COALL3, RES3, sys_all = NS['COALL3'], NS['RES3'], NS['sys_all']
fur_bins_searched = NS['fur_bins_searched']
from scipy.stats import norm
E = 1e15
DED = 2      # edge distance (channels), C58-C3/C5


def flag_edge(nmask_ch):
    """per-channel EDGE flag from a boolean 'masked channel' array in channel order"""
    n = nmask_ch.size
    j = np.arange(n)
    de = np.minimum(j, n - 1 - j)
    mi = np.flatnonzero(nmask_ch)
    if mi.size:
        pos = np.searchsorted(mi, j)
        d1 = np.abs(j - mi[np.clip(pos, 0, mi.size - 1)]); d2 = np.abs(j - mi[np.clip(pos - 1, 0, mi.size - 1)])
        dm = np.minimum(d1, d2)
    else:
        dm = np.full(n, 10 ** 9)
    return (de < DED) | (dm <= DED)


def fine_bins(w):
    """GU main_bins + q_main_bins with channel index -> edge flag of each kept bin"""
    nu, mk, pl = (np.array(x) for x in CHN[w['key']])
    o = np.argsort(nu); nu, mk, pl = nu[o], mk[o], pl[o]
    cw = abs(F(w['chan_width_Hz'])) / 1e9
    lo, hi = nu[0], nu[-1]
    cen = lo + (np.arange(int(math.ceil((hi - lo) / BIN))) + 0.5) * BIN
    j = np.clip(np.searchsorted(nu, cen), 1, nu.size - 1)
    j = np.where(np.abs(nu[j - 1] - cen) < np.abs(nu[j] - cen), j - 1, j)
    keep = (np.abs(nu[j] - cen) <= 0.5 * cw + 1e-12) & ~mk[j] & np.isfinite(pl[j]) & ~masked(cen)
    ids = np.floor(cen[keep] / BIN).astype(np.int64)
    fac = L5EB.get(w['eb'], 1.0)
    x = (E / fac) / (unit(w, 'nom') * pl[j][keep])
    q = F(w['A_l']) * norm.cdf((np.log(np.maximum(x, 1e-300)) - F(w['mu_l'])) / F(w['s_l']))
    chm = mk | ~np.isfinite(pl) | masked(nu)
    ed = flag_edge(chm)[j][keep]
    ids2, q2 = GU['main_bins'](w)[0], NS['q_main_bins'](w, E)[1] if 'q_main_bins' in NS else None
    assert np.array_equal(ids, ids2)
    return ids, q, ed


def coarse_bins_e(c, U):
    pl = np.array([x if x is not None else np.nan for x in c['pl']], float)
    mk = np.array(c['mk'], bool) | ~np.isfinite(pl)
    nu = np.array(c['nu'], float)
    x = E / (U * pl[~mk])
    q = c['A_l'] * norm.cdf((np.log(np.maximum(x, 1e-300)) - c['mu_l']) / c['s_l'])
    cw = c['chanw'] / 1e9
    o = np.argsort(nu); nu_s = nu[o]; mk_s = mk[o]
    qfull = np.full(nu.size, np.nan); qfull[np.flatnonzero(~mk)] = q
    qs = qfull[o]
    lo, hi = nu_s[0], nu_s[-1]
    cen = lo + (np.arange(int(math.ceil((hi - lo) / 0.001))) + 0.5) * 0.001
    j = np.clip(np.searchsorted(nu_s, cen), 1, nu_s.size - 1)
    j = np.where(np.abs(nu_s[j - 1] - cen) < np.abs(nu_s[j] - cen), j - 1, j)
    keep = (np.abs(nu_s[j] - cen) <= 0.5 * cw + 1e-12) & ~mk_s[j] & np.isfinite(qs[j]) & ~masked(cen)
    chm = mk_s | masked(nu_s)
    ed = flag_edge(chm)[j][keep]
    return np.floor(cen[keep] / 0.001).astype(np.int64), qs[j][keep], ed


# ---------------------------------------------------------------- union with winner tracking (order as all_union / system_union)
bysys = collections.defaultdict(list)
for k, d in COALL3.items():
    bysys[d['system']].append(k)
WIN = {}          # bin -> (q, window ref, edge flag)
PER = {}
INFO = {}
for s_ in sorted(set(MAINSYS) | set(bysys)):
    best = {}
    if s_ in MAINSYS:
        for w in [w for w in BYS[s_] if is_fine(w)]:
            ids, q, ed = fine_bins(w)
            ref = 'main|' + w['key']
            INFO[ref] = dict(kind='fine', system=s_, key=w['key'], i=w.get('i'), eb=w['eb'], nbins=int(ids.size))
            for i, x, e in zip(ids.tolist(), q.tolist(), ed.tolist()):
                if x > best.get(i, (-1.0,))[0]:
                    best[i] = (x, ref, e)
        bw = best_window(s_, 'nom'); ubm = ul(bw, 'nom')
        for f in [f for f in FUR if f['system'] == s_]:
            qf = NS['GU']['q_window_mean'](bw, E * ubm * L5EB.get(bw['eb'], 1.0) / f['ul'])
            ids, _ = fur_bins_searched(f)
            ref = 'further|%s|%.6f' % (f['eb'], f['nu_lo'])
            INFO[ref] = dict(kind='further', system=s_, key=ref, eb=f['eb'], nbins=int(ids.size))
            for i in ids.tolist():
                if qf > best.get(i, (-1.0,))[0]:
                    best[i] = (qf, ref, False)
    for k in bysys.get(s_, []):
        ids, q, ed = coarse_bins_e(COALL3[k]['c'], COALL3[k]['U'])
        ref = 'coarse|' + k
        INFO[ref] = dict(kind='coarse', system=s_, key=k, eb=k.split('|')[1] if '|' in k else '', nbins=int(ids.size))
        for i, x, e in zip(ids.tolist(), q.tolist(), ed.tolist()):
            if x > best.get(i, (-1.0,))[0]:
                best[i] = (x, ref, e)
    ids = np.array(sorted(best), np.int64)
    nu = (ids + 0.5) * 0.001
    in6 = (nu >= 211) & (nu <= 275)
    I6 = sum(best[i][0] for i in ids[in6].tolist()) * 0.001
    PER[s_] = I6
    for i in ids[in6].tolist():
        x, ref, e = best[i]
        d = INFO[ref]
        d['C'] = d.get('C', 0.0) + x * 0.001
        d['won6'] = d.get('won6', 0) + 1
        d['won6_edge'] = d.get('won6_edge', 0) + int(bool(e))
        d['Cedge'] = d.get('Cedge', 0.0) + (x * 0.001 if e else 0.0)
dev = max(abs(PER[s_] - RES3[s_]['I6']) for s_ in RES3)
lam6 = sum(PER[s_] for s_ in sys_all) / 64.0
P6 = float(np.prod([1 - PER[s_] / 64 for s_ in sys_all]))
r57 = json.load(open('<work>/SETI/review_r57/results/L/l57.json'))['r3_pop']['all']
gate = dict(max_dev_I6=dev, lam6=lam6, P6=P6, lam6_r57=r57['lam6'], P6_r57=r57['P6'],
            ok=bool(dev < 1e-9 and abs(lam6 - r57['lam6']) < 1e-9 and abs(P6 - r57['P6']) < 1e-9))
print('GATE', gate, flush=True)
assert gate['ok']
rows = sorted([dict(ref=r, **v) for r, v in INFO.items() if v.get('C', 0) > 0], key=lambda r: -r['C'])
TOT = sum(r['C'] for r in rows)
sel, cum, skipped = [], 0.0, []
for r in rows:
    if cum >= 0.5 * TOT and len(sel) >= 10:
        break
    if r['kind'] == 'further':
        skipped.append(r); continue
    sel.append(r); cum += r['C']
os.makedirs(OUTD, exist_ok=True)
import csv
with open(os.path.join(OUTD, 'rank_c58.csv'), 'w', newline='') as fh:
    fn = ['rank', 'ref', 'kind', 'system', 'key', 'i', 'eb', 'nbins', 'won6', 'won6_edge', 'C', 'Cedge', 'selected']
    wr = csv.DictWriter(fh, fn, extrasaction='ignore'); wr.writeheader()
    sk = {r['ref'] for r in sel}
    for n, r in enumerate(rows):
        wr.writerow(dict(r, rank=n + 1, selected=int(r['ref'] in sk)))
json.dump(dict(gate=gate, total_C_GHz=TOT, n_windows_with_C=len(rows), selected=[r['ref'] for r in sel], selected_C=cum,
               selected_share=cum / TOT, skipped_further=[(r['ref'], r['C']) for r in skipped],
               edge_share_all_C=sum(r.get('Cedge', 0) for r in rows) / TOT,
               edge_share_all_bins=sum(r.get('won6_edge', 0) for r in rows) / sum(r['won6'] for r in rows),
               by_kind={k: sum(r['C'] for r in rows if r['kind'] == k) / TOT for k in ('fine', 'further', 'coarse')}),
          open(os.path.join(OUTD, 'rank_c58.json'), 'w'), indent=1, default=float)
print('selected', len(sel), 'share %.3f' % (cum / TOT), 'skipped further', len(skipped))
for r in sel:
    print('  %-8s %-14s C %.3f won %d edge %.3f %s' % (r['kind'], r['system'], r['C'], r['won6'], r.get('won6_edge', 0) / r['won6'], r['key']))
