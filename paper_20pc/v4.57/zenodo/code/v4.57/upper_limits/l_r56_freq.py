# Input: results/L/hyd56/pack_r56.npz (hyd code/L/hyd56/freq_cls_hyd.py + pack_cls_hyd.py; md5 6a3cfba8): per injection of the 75
# selected windows f, ploc_rel, rec6, class (0 U / 1 FLAG / 2 EDGE), start-channel star-frame frequency, + per window th_full (record fit
# code on all injections; must equal the record curve) and th_A (even-index half).
import collections, json, math, os
import numpy as np
import pandas as pd
from scipy.stats import norm as _norm

PK = np.load(os.path.join(OUT56, 'hyd56', 'pack_r56.npz'))
PM = json.loads(str(PK['meta']))
KI = {m['key']: i for i, m in enumerate(PM)}
ck('L56-F2 all 75 selected windows have injection records', set(KI) == set(SELROWS), '%d/%d' % (len(KI), len(SELROWS)))
ck('L56-F2 record curve refitted from the injection files equals the record curve (all windows)',
   max(max(abs(m['th_full'][2] - SELROWS[m['key']]['curve'][0]), abs(m['th_full'][0] - SELROWS[m['key']]['curve'][1]),
           abs(m['th_full'][1] - SELROWS[m['key']]['curve'][2])) for m in PM) < 1e-9)
W_, F_, PL_, R_, CL_, NU_ = PK['w'], PK['f'], PK['pl'], PK['rec6'].astype(bool), PK['cls'], PK['nu']
J_ = np.zeros(W_.size, int)
for i in range(len(PM)):
    ix = np.flatnonzero(W_ == i); J_[ix] = np.arange(ix.size)
CLN = ['U', 'FLAG', 'EDGE']


def curve_p(th, f, pl):
    mu, s, A = th
    return A * _norm.cdf((np.log(f / pl) - mu) / s)


# ---------------------------------------------------------------- L56-F2 power selection and predictions
SELI = np.zeros(W_.size, bool)
P_ = np.zeros(W_.size)
WIDE = []
for k, r in SELROWS.items():
    i = KI[k]; ix = np.flatnonzero(W_ == i)
    E = F_[ix] * r['E_unit']
    s1 = (E >= 5e14) & (E <= 2e15)
    if s1.sum() < 50:
        s1 = (E >= 2.5e14) & (E <= 4e15); WIDE.append(k)
    SELI[ix[s1]] = True
    mu, s, A = r['curve'][1], r['curve'][2], r['curve'][0]
    P_[ix] = curve_p((mu, s, A), F_[ix], PL_[ix])
TYPE = np.array([SELROWS[PM[i]['key']]['type'] for i in range(len(PM))])[W_]
print('   L56-F2 injections near 1e15 W: %d (windows widened to x4: %d)' % (SELI.sum(), len(WIDE)), flush=True)
J56['freq_n_near'] = int(SELI.sum()); J56['freq_widened'] = WIDE
RNG = np.random.default_rng(56400001)


def agg(mask):
    n = int(mask.sum()); sp = float(P_[mask].sum()); sm = float(R_[mask].sum())
    sd = math.sqrt(float((P_[mask] * (1 - P_[mask])).sum()))
    return dict(N=n, sum_pred=sp, sum_meas=sm, ratio=(sm / sp if sp > 0 else float('nan')), binom_sd=sd,
                z=((sm - sp) / sd if sd > 0 else float('nan')))


def boot_ratio(mask, nb=200):
    # resample injections within each window (L56-F3)
    ix = np.flatnonzero(mask)
    if ix.size == 0:
        return (float('nan'), float('nan'))
    groups = [ix[W_[ix] == w] for w in np.unique(W_[ix])]
    out = []
    for _ in range(nb):
        jj = np.concatenate([g[RNG.integers(0, g.size, g.size)] for g in groups])
        out.append(R_[jj].sum() / P_[jj].sum())
    return (float(np.percentile(out, 5)), float(np.percentile(out, 95)))


CLS_TAB = []
for tname, tmask in (('all', np.ones(W_.size, bool)), ('fine', TYPE == 'f'), ('coarse', TYPE == 'c')):
    for c, cn in enumerate(CLN + ['ALL']):
        mk = SELI & tmask & ((CL_ == c) if cn != 'ALL' else True)
        a = agg(mk); a['boot5'], a['boot95'] = boot_ratio(mk)
        CLS_TAB.append(dict(windows=tname, cls=cn, **a))
CT = pd.DataFrame(CLS_TAB)
CT.to_csv(os.path.join(OUT56, 'freqchk_classes_L56.csv'), index=False)
print(CT.to_string(float_format=lambda x: '%.4f' % x), flush=True)
J56['freq_classes'] = CLS_TAB
# all injections (every power) class fractions, for the record
J56['freq_class_fraction_all_powers'] = {cn: float((CL_ == c).mean()) for c, cn in enumerate(CLN)}
# per-window table (deposit)
PW = []
for k, r in SELROWS.items():
    i = KI[k]
    for c, cn in enumerate(CLN):
        mk = SELI & (W_ == i) & (CL_ == c)
        a = agg(mk)
        PW.append(dict(key=k, system=r['system'], type=r['type'], contrib_GHz=r['contrib_GHz'], widened=k in WIDE, cls=cn, **a))
PWD = pd.DataFrame(PW)
PWD.to_csv(os.path.join(OUT56, 'freqchk_windows_L56.csv'), index=False)

# ---------------------------------------------------------------- fast union (exact v4.55 values; per-window q arrays at 1e15 W)
E0_ = 1e15
PRE = {}
for s_ in sys_all:
    lst = []
    if s_ in MAINSYS:
        for w in [w for w in BYS[s_] if is_fine(w)]:
            ids, q = GU['q_main_bins'](w, E0_)
            lst.append((w['key'], 'f', ids, q))
        bw = best_window(s_, 'nom'); ubm = ul(bw, 'nom')
        for f in [f for f in FUR if f['system'] == s_]:
            qf = GU['q_window_mean'](bw, E0_ * ubm * L5EB.get(bw['eb'], 1.0) / f['ul'])
            ids, _ = fur_bins_searched(f)
            lst.append(('FUR|%s|%.6f' % (f['eb'], f['nu_lo']), 'o', ids, np.full(ids.size, qf)))
    for k in CBYS.get(s_, []):
        d = COALL[k]
        ids, q = coarse_bins(d['c'], d['U'], E0_)
        lst.append((k, 'c', ids, q))
    PRE[s_] = lst


def fast_I6(s_, with_coarse, fac=None, curves_q=None):
    best = {}
    allids = [x[2] for x in PRE[s_] if with_coarse or x[1] != 'c']
    if not allids:
        return 0.0
    u = np.unique(np.concatenate(allids))
    qq = np.full(u.size, -1.0)
    for k, t, ids, q in PRE[s_]:
        if t == 'c' and not with_coarse:
            continue
        if curves_q is not None and k in curves_q:
            q = curves_q[k]
        if fac is not None and k in fac:
            q = np.minimum(1.0, q * fac[k])
        j = np.searchsorted(u, ids)
        np.maximum.at(qq, j, q)
    nu = (u + 0.5) * 0.001
    in6 = (nu >= 211) & (nu <= 275)
    return float(qq[in6].sum() * 0.001)


def lamP(fac=None, curves_q=None):
    out = {}
    for tag, systems, wc in (('fine60', sys_fine, False), ('all83', sys_all, True)):
        I6 = [fast_I6(s_, wc, fac, curves_q) for s_ in systems]
        out[tag] = dict(lam6=sum(I6) / 64, P6=float(np.prod([1 - x / 64 for x in I6])))
    return out


L0 = lamP()
ck('L56-F5 fast union reproduces v4.55 (fine 0.5513/0.5710, all 1.9913/0.1223)',
   abs(L0['fine60']['lam6'] - Pf['lam6']) < 1e-9 and abs(L0['fine60']['P6'] - Pf['P6']) < 1e-9 and abs(L0['all83']['lam6'] - Pa['lam6']) < 1e-9
   and abs(L0['all83']['P6'] - Pa['P6']) < 1e-9, json.dumps(L0))

# ---------------------------------------------------------------- L56-F4 held-out (A = even index, B = odd)
WKEYS = {}       # selected window key -> (system, type)
for k, r in SELROWS.items():
    WKEYS[k] = (r['system'], r['type'])
QA = {}
for k, (s_, t) in WKEYS.items():
    th = PM[KI[k]]['th_A']   # (mu, s, A)
    if t == 'f':
        w = [w for w in BYS[s_] if w['key'] == k][0]
        ids, pl = GU['main_bins'](w)
        x = (E0_ / L5EB.get(w['eb'], 1.0)) / (unit(w, 'nom') * pl)
    else:
        d = COALL[k]
        ids, qrec = coarse_bins(d['c'], d['U'], E0_)
        # coarse_bins with the A curve: same channel grid, only the curve changes
        c2 = dict(d['c']); c2['A_l'], c2['mu_l'], c2['s_l'] = th[2], th[0], th[1]
        ids2, q2 = coarse_bins(c2, d['U'], E0_)
        assert np.array_equal(ids, ids2)
        QA[k] = q2; continue
    QA[k] = th[2] * _norm.cdf((np.log(np.maximum(x, 1e-300)) - th[0]) / th[1])


def winners(s_, with_coarse, curves_q):
    """bin id -> (winning key, number of windows covering the bin)"""
    allids = [x[2] for x in PRE[s_] if with_coarse or x[1] != 'c']
    u = np.unique(np.concatenate(allids))
    qq = np.full(u.size, -1.0); win = np.full(u.size, -1, int); ncov = np.zeros(u.size, int)
    for n_, (k, t, ids, q) in enumerate(PRE[s_]):
        if t == 'c' and not with_coarse:
            continue
        if curves_q is not None and k in curves_q:
            q = curves_q[k]
        j = np.searchsorted(u, ids)
        ncov[j] += 1
        better = q > qq[j]
        qq[j[better]] = q[better]; win[j[better]] = n_
    return u, win, ncov


HO = collections.defaultdict(lambda: dict(N=0, pred=0.0, meas=0, var=0.0))
HO_ROWS = []
for tag, systems, wc in (('fine60', sys_fine, False), ('all83', sys_all, True)):
    for s_ in systems:
        if not any(x[0] in WKEYS for x in PRE[s_] if wc or x[1] != 'c'):
            continue
        u, win, ncov = winners(s_, wc, QA)
        for n_, (k, t, ids, q) in enumerate(PRE[s_]):
            if k not in WKEYS or (t == 'c' and not wc):
                continue
            i = KI[k]
            ix = np.flatnonzero((W_ == i) & SELI & (J_ % 2 == 1))
            b = np.floor(NU_[ix] / 0.001).astype(np.int64)
            j = np.searchsorted(u, b); j = np.clip(j, 0, u.size - 1)
            inb = u[j] == b
            won = inb & (win[j] == n_)
            th = PM[i]['th_A']
            pA = curve_p(th, F_[ix], PL_[ix])
            for sub, mk in (('won', won), ('won_overlap', won & (ncov[j] >= 2))):
                h = HO[(tag, sub)]
                h['N'] += int(mk.sum()); h['pred'] += float(pA[mk].sum()); h['meas'] += int(R_[ix][mk].sum())
                h['var'] += float((pA[mk] * (1 - pA[mk])).sum())
            HO_ROWS.append(dict(sample=tag, key=k, n_B_near=int(ix.size), n_start_in_window_bins=int(inb.sum()), n_won=int(won.sum()),
                                n_won_overlap=int((won & (ncov[j] >= 2)).sum()), pred_A=float(pA[won].sum()), meas_B=int(R_[ix][won].sum())))
pd.DataFrame(HO_ROWS).to_csv(os.path.join(OUT56, 'freqchk_heldout_windows_L56.csv'), index=False)
HOJ = {}
for (tag, sub), h in HO.items():
    sd = math.sqrt(h['var'])
    HOJ['%s/%s' % (tag, sub)] = dict(N=h['N'], pred=h['pred'], meas=h['meas'], ratio=h['meas'] / h['pred'] if h['pred'] else float('nan'),
                                     z=(h['meas'] - h['pred']) / sd if sd else float('nan'))
    print('   L56-F4 held-out %-22s N %5d predicted %.1f measured %d ratio %.4f z %.2f' % (tag + '/' + sub, h['N'], h['pred'], h['meas'],
          HOJ['%s/%s' % (tag, sub)]['ratio'], HOJ['%s/%s' % (tag, sub)]['z']), flush=True)
J56['freq_heldout'] = HOJ
_tot_in = sum(r['n_start_in_window_bins'] for r in HO_ROWS); _tot = sum(r['n_B_near'] for r in HO_ROWS)
ck('L56-F4 injection start frequencies fall in their window bins (frame/grid consistency, >= 90 %)', _tot_in >= 0.9 * _tot, '%d/%d' % (_tot_in, _tot))
# selection with A curves vs record: lam6 using A curves for the selected windows (information)
LA = lamP(curves_q=QA)
J56['freq_lam_with_A_curves'] = LA

# ---------------------------------------------------------------- L56-F5 effect: per-window/per-class calibration
POOL = {}
for t in ('f', 'c'):
    for c in range(3):
        mk = SELI & (TYPE == t) & (CL_ == c)
        POOL[(t, c)] = (R_[mk].sum() / P_[mk].sum()) if P_[mk].sum() > 0 else 1.0
BINNU = {}
PHI = {}
for k, (s_, t) in WKEYS.items():
    i = KI[k]
    ids = [x[2] for x in PRE[s_] if x[0] == k][0]
    nu_b = (ids + 0.5) * 0.001
    ix = np.flatnonzero(W_ == i)
    cw = PM[i]['chanw'] / 1e9
    lo = NU_[ix].min() - 0.5 * cw
    bw_ = 32 * cw
    blk_i = np.floor((NU_[ix] - lo) / bw_).astype(int)
    blk_b = np.floor((nu_b - lo) / bw_).astype(int)
    tot = np.bincount(CL_[ix], minlength=3) / ix.size
    phi = np.tile(tot, (ids.size, 1))
    for bb in np.unique(blk_b):
        sel_ = blk_i == bb
        if sel_.sum() > 0:
            phi[blk_b == bb] = np.bincount(CL_[ix][sel_], minlength=3) / sel_.sum()
    PHI[k] = phi


def kfac(mask_sel):
    """per window k_{w,c} from injections in mask_sel (indices into the pack), pooled when sum p < 10"""
    KF = {}
    for k, (s_, t) in WKEYS.items():
        i = KI[k]; kv = np.ones(3)
        for c in range(3):
            mk = mask_sel[(W_[mask_sel] == i) & (CL_[mask_sel] == c)]
            sp = P_[mk].sum()
            kv[c] = (R_[mk].sum() / sp) if sp >= 10 else POOL[(t, c)]
        KF[k] = PHI[k] @ kv
    return KF


IXSEL = np.flatnonzero(SELI)
KF0 = kfac(IXSEL)
L1 = lamP(fac=KF0)
BOOT = {'fine60': {'lam6': [], 'P6': []}, 'all83': {'lam6': [], 'P6': []}}
groups = [IXSEL[W_[IXSEL] == w] for w in np.unique(W_[IXSEL])]
for b_ in range(200):
    jj = np.concatenate([g[RNG.integers(0, g.size, g.size)] for g in groups])
    Lb = lamP(fac=kfac(jj))
    for tag in BOOT:
        BOOT[tag]['lam6'].append(Lb[tag]['lam6']); BOOT[tag]['P6'].append(Lb[tag]['P6'])
EFF = {}
for tag in ('fine60', 'all83'):
    l0, p0, l1, p1 = L0[tag]['lam6'], L0[tag]['P6'], L1[tag]['lam6'], L1[tag]['P6']
    bl = np.array(BOOT[tag]['lam6']); bp = np.array(BOOT[tag]['P6'])
    EFF[tag] = dict(lam6_v455=l0, P6_v455=p0, lam6_cal=l1, P6_cal=p1, dlam_rel=(l1 - l0) / l0, dP6=p1 - p0,
                    lam6_boot5=float(np.percentile(bl, 5)), lam6_boot95=float(np.percentile(bl, 95)),
                    P6_boot5=float(np.percentile(bp, 5)), P6_boot95=float(np.percentile(bp, 95)),
                    dlam_rel_boot_max=float(np.max(np.abs(np.percentile(bl, [5, 95]) - l0)) / l0),
                    dP6_boot_max=float(np.max(np.abs(np.percentile(bp, [5, 95]) - p0))),
                    width6_v455_GHz=64 * l0, width6_cal_GHz=64 * l1)
    print('   L56-F5 %s: lam6 %.4f -> %.4f (%.2f %%; 5-95 %% %.4f-%.4f), P(0) %.4f -> %.4f (5-95 %% %.4f-%.4f)'
          % (tag, l0, l1, 100 * (l1 - l0) / l0, EFF[tag]['lam6_boot5'], EFF[tag]['lam6_boot95'], p0, p1, EFF[tag]['P6_boot5'], EFF[tag]['P6_boot95']), flush=True)
J56['freq_effect'] = EFF
NEG = all(abs(EFF[t]['dlam_rel']) < 0.05 and abs(EFF[t]['dP6']) < 0.01 for t in EFF)
J56['freq_verdict'] = 'NEGLIGIBLE' if NEG else 'MATERIAL'
print('   L56 FREQCHK VERDICT (C56-FREQ):', J56['freq_verdict'], flush=True)
