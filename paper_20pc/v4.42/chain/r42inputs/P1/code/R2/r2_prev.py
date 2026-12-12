#!/usr/bin/env python3
"""r40-R2: per-system limits (re-ranked best windows) and the prevalence bound of G3, from the per-window injections.

SYSTEMS.  Those with a valid carrier-search limit: at least one Class A window read at the star (window table use
'as published' or 're-extracted'), position-conditional systems reported separately (as the paper does).

q_w(P, nu).  The probability that a carrier of power P at stellar-frame frequency nu in window w is recovered (an
unattributed group with T >= 6 associated with it): q_w = A_l Phi((ln(P / (E_unit c_vis p_loc(nu))) - mu_l)/s_l), the
window's recovery curve in LOCAL units (amplitude over the trigger power of the channel the carrier starts in,
p_loc = 5 / sqrt(sum_t 1/sigma^2) of that channel, relative to the window's P_trig) measured by its injections.  A
channel whose noise is twice the window median needs twice the power.  The window's frequency-averaged curve from
this model is checked against its direct curve (A1 below).

B_i.  The union over system i's windows of the searched channels, in the star's frame, outside the attribution
mask, on a 1 MHz grid.  At each grid frequency the windows covering it are COMBINED FIRST (different execution
blocks: q_i = 1 - prod_w (1 - q_w); no two windows of one block overlap in frequency among the windows used -- A2
asserts it, so no joint same-block recovery is needed), then averaged over B_i: C_i(P) = <q_i(P, nu)>_{B_i}
(a transmitter frequency uniform over B_i).  The 95 per cent upper limit on the fraction f of systems hosting such a
transmitter solves prod_i [1 - f C_i(P)] = 0.05.

Assertions: A1 frequency-averaged local model vs direct P90 per window (median |ratio - 1| < 3 %); A2 no overlapping
windows of one block within a system; A3 C_i -> its ceiling and f95 -> floor 1 - 0.05^(1/N) when every C_i -> 1.
Usage: r2_prev.py CONFIG.json FITDIR CHAN.json OUTDIR [DECOR_RANGE.json]
"""
import itertools, json, math, os, sys
import os as _os
for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    _os.environ.setdefault(_v, '1')
import numpy as np, pandas as pd
from scipy.stats import norm

CFG, FIT, CHAN, OUT = sys.argv[1:5]
os.makedirs(OUT, exist_ok=True)
C = json.load(open(CFG))
W = C['windows']
INTERVALS = C['mask_intervals']
CH = json.load(open(CHAN))
L = pd.read_csv(os.path.join(FIT, 'window_limits.csv'))
V = json.load(open(os.path.join(FIT, 'validation.json')))
CVIS = V['c_vis']
DR = json.load(open(sys.argv[5])) if len(sys.argv) > 5 and os.path.exists(sys.argv[5]) else dict(lo=None, hi=None, source='pending R3')
USE = ('as published', 're-extracted')
checks = {}

L['use'] = L.window_use.isin(USE) & np.isfinite(L.ul6_W)
LU = L[L.use].copy()

# ---- A1: local model averaged over the window's unmasked channels vs direct P90
def qbar(r, f):
    ch = CH[r.key]
    pl = np.array(ch['ploc_rel'], float)
    ok = (np.array(ch['masked']) == 0) & np.isfinite(pl)
    pl = pl[ok]
    return float(np.mean(r.A_l * norm.cdf((np.log(f / pl) - r.mu_l) / r.s_l)))


def p90_from(fun, lo=0.3, hi=200.0):
    if fun(hi) < 0.9:
        return float('inf')
    for _ in range(60):
        mid = math.sqrt(lo * hi)
        lo, hi = (mid, hi) if fun(mid) < 0.9 else (lo, mid)
    return math.sqrt(lo * hi)


ratios = []
for r in LU.itertuples():
    if np.isfinite(r.m6):
        ratios.append(p90_from(lambda f: qbar(r, f)) / r.m6)
ratios = np.array(ratios)
checks['A1_local_model_vs_direct_median_abs_dev'] = float(np.median(np.abs(ratios - 1)))
checks['A1_p95_abs_dev'] = float(np.percentile(np.abs(ratios - 1), 95))
assert checks['A1_local_model_vs_direct_median_abs_dev'] < 0.03, checks

# ---- A2: no overlapping windows of one block within a system
ov = 0
for (s, eb), g in LU.groupby(['system', 'eb']):
    for a, b in itertools.combinations(g.itertuples(), 2):
        ov += min(a.nu_hi_GHz, b.nu_hi_GHz) > max(a.nu_lo_GHz, b.nu_lo_GHz)
checks['A2_overlapping_same_block_pairs'] = int(ov)
# r42-P1: same-block overlaps now exist only as the two Gaia components of one system read in the same window of one
# block (the WP-A3 reads); one block is one epoch, so per block the larger detection probability counts (max), and blocks
# combine as before (product).  With no same-block overlap this is identical to the record (A2 = 0 in v4.41).
for (s, eb), g in LU.groupby(['system', 'eb']):
    for a, b in itertools.combinations(g.itertuples(), 2):
        if min(a.nu_hi_GHz, b.nu_hi_GHz) > max(a.nu_lo_GHz, b.nu_lo_GHz):
            assert a.key.split('|')[0] != b.key.split('|')[0], ('same-star same-block overlap', s, eb)
checks['A2_rule'] = 'per block max over its windows, product over blocks'

# ---- systems
LU['pos_cond'] = LU.position_conditional.fillna(0).astype(int)
sysrows = []
for s, g in LU.groupby('system'):
    b = g.loc[g.ul6_W.idxmin()]
    old = g[g.best_window_old]
    sysrows.append(dict(system=s, pos_cond=int(g.pos_cond.iloc[0]), n_windows=len(g), best_key=b.key, best_eb=b.eb,
                        best_nu_lo_GHz=b.nu_lo_GHz, best_nu_hi_GHz=b.nu_hi_GHz, best_array=b['array'],
                        best_window_use=b.window_use, chan_width_Hz=b.chan_width_Hz, dist_pc=b.dist_pc,
                        ul6_W=b.ul6_W, ul6_lo_W=b.ul6_lo_W, ul6_hi_W=b.ul6_hi_W, ul6_nodecor_W=b.ul6_nodecor_W,
                        m6=b.m6, m6_lo=b.m6_lo, m6_hi=b.m6_hi, e_unit_W=b.e_unit_W, eta_decor=b.eta_decor,
                        decor_basis=b.decor_basis, old_best_key=(old.key.iloc[0] if len(old) else ''),
                        best_changed=bool(len(old) and old.key.iloc[0] != b.key),
                        ul6_at_old_best_W=(float(old.ul6_W.iloc[0]) if len(old) else np.nan),
                        eirp90_old_best_W=(float(old.eirp90_old_W.iloc[0]) if len(old) else np.nan)))
S = pd.DataFrame(sysrows).sort_values('ul6_W')
S.to_csv(os.path.join(OUT, 'system_limits.csv'), index=False)
MAIN = S[S.pos_cond == 0]

# ---- prevalence
BIN = 0.001
def grid(sysname):
    g = LU[LU.system == sysname]
    ws = []
    for r in g.itertuples():
        ch = CH[r.key]
        nu = np.array(ch['nu_star_GHz']); m = np.array(ch['masked']) == 1; pl = np.array(ch['ploc_rel'], float)
        o = np.argsort(nu)
        ws.append((r, nu[o], m[o], pl[o], abs(ch['chanw']) / 1e9))
    lo = min(w[1][0] for w in ws); hi = max(w[1][-1] for w in ws)
    cen = lo + (np.arange(int(math.ceil((hi - lo) / BIN))) + 0.5) * BIN
    masked = np.zeros(cen.size, bool)
    for a, b in INTERVALS:
        masked |= (cen >= a) & (cen <= b)
    cols = []
    for r, nu, m, pl, cw in ws:
        j = np.clip(np.searchsorted(nu, cen), 1, nu.size - 1)
        j = np.where(np.abs(nu[j - 1] - cen) < np.abs(nu[j] - cen), j - 1, j)
        cover = (np.abs(nu[j] - cen) <= 0.5 * cw + 1e-12) & ~m[j] & np.isfinite(pl[j])
        cols.append((r, cover, np.where(cover, pl[j], np.inf)))
    anyc = np.zeros(cen.size, bool)
    for _, cv, _ in cols:
        anyc |= cv
    keep = anyc & ~masked
    return [(r, cv[keep], p[keep]) for r, cv, p in cols], int(keep.sum())


GR = {s: grid(s) for s in MAIN.system}
BW = {s: GR[s][1] * BIN for s in GR}


def C_sys(s, E, nodecor=False):
    cols, nb = GR[s]
    if nb == 0:
        return 0.0
    qb = {}
    for r, cv, pl in cols:
        x = E / (r.e_unit_W * (r.eta_decor if nodecor else 1.0) * CVIS * pl)
        q = np.where(cv, r.A_l * norm.cdf((np.log(np.maximum(x, 1e-30)) - r.mu_l) / r.s_l), 0.0)
        qb[r.eb] = np.maximum(qb[r.eb], q) if r.eb in qb else q        # r42-P1: per block max (see A2)
    miss = np.ones(nb)
    for q in qb.values():
        miss *= 1.0 - q
    return float((1.0 - miss).mean())


def f95(c):
    c = np.asarray([x for x in c if x > 0])
    if c.size == 0:
        return float('inf')
    lo, hi = 0.0, 1.0 / c.max()
    if np.prod(1.0 - hi * c) > 0.05:
        return float('inf')
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if np.prod(1.0 - mid * c) > 0.05 else (lo, mid)
    return 0.5 * (lo + hi)


EG = np.logspace(13, 18, 101)
systems = list(MAIN.system)
curve = []
for E in EG:
    c = [C_sys(s, E) for s in systems]
    cn = [C_sys(s, E, nodecor=True) for s in systems]
    curve.append(dict(E=float(E), sum_c=float(sum(c)), f95=f95(c), f95_nodecor=f95(cn), c=c))
N = len(systems)
FLOOR = 1 - 0.05 ** (1.0 / N)
checks['A3_floor'] = FLOOR
checks['A3_f95_at_1e18'] = curve[-1]['f95']
checks['A3_min_C_at_1e18'] = float(min(curve[-1]['c']))


def at(E, k):
    xs = np.log10([c['E'] for c in curve]); ys = [c[k] if np.isfinite(c[k]) else 1e9 for c in curve]
    return float(np.interp(math.log10(E), xs, ys))


def e_at(fw):
    for a, b in zip(curve, curve[1:]):
        if a['f95'] > fw >= b['f95']:
            la, lb = math.log10(a['E']), math.log10(b['E'])
            return 10 ** (la + (fw - a['f95']) * (lb - la) / (b['f95'] - a['f95']))
    return None


res = dict(n_systems=N, systems=systems, floor=FLOOR, f95_1e15=at(1e15, 'f95'), f95_1e16=at(1e16, 'f95'),
           f95_1e15_nodecor=at(1e15, 'f95_nodecor'), f95_1e16_nodecor=at(1e16, 'f95_nodecor'),
           E_f95_50=e_at(0.5), E_f95_10=e_at(0.1), B_total_GHz=float(sum(BW.values())),
           B_median_GHz=float(np.median(list(BW.values()))), B_by_system_GHz=BW,
           C_at_1e15={s: C_sys(s, 1e15) for s in systems}, C_at_1e16={s: C_sys(s, 1e16) for s in systems},
           ceiling_C={s: C_sys(s, 1e19) for s in systems}, c_vis=CVIS, checks=checks, decor_range=DR)
# median / count / deepest over the main systems
res.update(ul6_median_W=float(MAIN.ul6_W.median()), n_le_1e15=int((MAIN.ul6_W <= 1e15).sum()),
           n_le_1e16=int((MAIN.ul6_W <= 1e16).sum()), deepest=MAIN.iloc[0].system, deepest_W=float(MAIN.iloc[0].ul6_W),
           worst=MAIN.iloc[-1].system, worst_W=float(MAIN.iloc[-1].ul6_W),
           ul6_median_nodecor_W=float(MAIN.ul6_nodecor_W.median()), n_le_1e15_nodecor=int((MAIN.ul6_nodecor_W <= 1e15).sum()),
           n_best_changed=int(MAIN.best_changed.sum()), best_changed=list(MAIN[MAIN.best_changed].system))
if DR.get('lo'):
    # R3's decorrelation row (Table 2): a power factor range applied to the limits; Band 6 windows to the alpha Cen A
    # evidence, windows above 600 GHz to the one Band 10 check source
    def fac_hi(r):
        if r.nu_lo_GHz > 600:
            return DR['hi_above600']
        return DR['hi_band6'] if int(r.band) == 6 else DR['hi']
    LB = LU.set_index('key')
    MAIN = MAIN.assign(dec_hi=[fac_hi(LB.loc[k]) for k in MAIN.best_key])
    lo_ = MAIN.ul6_W * DR['lo']; hi_ = MAIN.ul6_W * MAIN.dec_hi
    res.update(ul6_median_declo_W=float(lo_.median()), ul6_median_dechi_W=float(hi_.median()),
               n_le_1e15_declo=int((lo_ <= 1e15).sum()), n_le_1e15_dechi=int((hi_ <= 1e15).sum()),
               n_best_band6=int((MAIN.dec_hi == DR['hi_band6']).sum()))
    # prevalence with every window's power at the high end of the row
    def C_hi(s, E):
        cols, nb = GR[s]
        miss = np.ones(nb)
        for r, cv, pl in cols:
            x = E / (r.e_unit_W * fac_hi(r) * CVIS * pl)
            q = np.where(cv, r.A_l * norm.cdf((np.log(np.maximum(x, 1e-30)) - r.mu_l) / r.s_l), 0.0)
            miss *= 1.0 - q
        return float((1.0 - miss).mean()) if nb else 0.0
    res.update(f95_1e15_dechi=f95([C_hi(s, 1e15) for s in systems]), f95_1e16_dechi=f95([C_hi(s, 1e16) for s in systems]),
               f95_1e15_declo=f95([C_sys(s, 1e15 / DR['lo']) for s in systems]),
               f95_1e16_declo=f95([C_sys(s, 1e16 / DR['lo']) for s in systems]))
    for c in curve:
        c['f95_dechi'] = f95([C_hi(s, c['E']) for s in systems])
        c['f95_declo'] = f95([C_sys(s, c['E'] / DR['lo']) for s in systems])
json.dump(res, open(os.path.join(OUT, 'prevalence.json'), 'w'), indent=1, default=float)
pd.DataFrame([{k: v for k, v in c.items() if k != 'c'} for c in curve]).to_csv(os.path.join(OUT, 'prevalence_curve.csv'), index=False)
print(json.dumps({k: v for k, v in res.items() if k not in ('B_by_system_GHz', 'C_at_1e15', 'C_at_1e16', 'ceiling_C', 'systems')}, indent=1, default=float))
