#!/usr/bin/env python3
"""r41-K1 (ChatGPT 3.4): the visibility tie split by online channel averaging N.

(1) FINE, c_vis (r40-R2 validation, 49 windows of the class campaign): visibility-domain recovery (campaign profile,
    13 rungs; sensitivity/injection_trials.csv) against dynamic-spectrum recovery with the SAME profile (valk_*), pooled
    90 per cent points by the campaign's estimator (ladder_p90 of r2_fit), at T >= 5 (trigger rule) and T >= 6 (LOC6;
    the campaign re-read at 6), per N, with a window bootstrap (1000; seed 41120001).  Same code path as r2_fit.validation.
(2) OWN RESPONSE, every Class A window of the channel-response campaign (response_injection_trials.csv, model
    own_response_paired, N = 1, 2, 4): visibility-domain recovery with the window's own response against
    dynamic-spectrum recovery with the own response of r2_inj.profile (valo_* of r40-R2, xo_* of this WP for the
    5 windows not among the 49), per N, same estimator and bootstrap.  Also the channel response itself in both domains:
    rho_N = P90(own) / P90(campaign profile) (vis: own_response_paired / deposited_profile; dyn: valo / valk, xo / xk).
(3) COARSE (r40-R2 follow-up, rb/out/fit/coarse_summary.json): c5, c6 per N copied for the record.
Usage: k1_cvis.py R2DIR K1INJ OUT.json OUT_windows.csv"""
import glob, json, os, sys
for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_v, '1')
R2, K1INJ, OUTJ, OUTC = sys.argv[1:5]
_argv = sys.argv
sys.argv = [_argv[0], os.path.join(R2, 'out/windows_config.json'), os.path.join(R2, 'out/inj'), '/tmp/k1_unused']
sys.path.insert(0, os.path.join(R2, 'code'))
import r2_fit as F            # noqa: E402  (ladder_p90, the estimator of the validation)
sys.argv = _argv
import numpy as np           # noqa: E402
import pandas as pd          # noqa: E402

C = json.load(open(os.path.join(R2, 'out/windows_config.json')))['windows']
lp = F.ladder_p90
RES = {}


def boot(units, num, den, seed, nb=1000):
    """units: list of (vis_f, vis_y, dyn_f, dyn_y); ratio of pooled P90s, window bootstrap"""
    rng = np.random.default_rng(seed)
    def ratio(idx):
        vf = np.concatenate([units[k][0] for k in idx]); vy = np.concatenate([units[k][1] for k in idx])
        df = np.concatenate([units[k][2] for k in idx]); dy = np.concatenate([units[k][3] for k in idx])
        return lp(vf, vy), lp(df, dy)
    v, d = ratio(range(len(units)))
    b = []
    for _ in range(nb):
        s = rng.integers(0, len(units), len(units))
        vv, dd = ratio(s)
        b.append(vv / dd)
    b = np.array(b); b = b[np.isfinite(b)]
    return dict(n_windows=len(units), vis=v, dyn=d, ratio=v / d, lo=float(np.percentile(b, 5)) if b.size else None,
                hi=float(np.percentile(b, 95)) if b.size else None)


# ---------------- (1) fine c_vis by N
t = pd.read_csv(os.path.join(R2, 'in/dep/ALMA_Technosignatures_40pc/sensitivity/injection_trials.csv'))
t = t[t.amp_over_trigger < 20]
rows = []
U = {}
for p in sorted(glob.glob(os.path.join(R2, 'out/inj/valk_*.npz'))):
    z = np.load(p); m = json.loads(str(z['meta'])); w = C[m['key']]
    tt = t[(t.eb == w['eb']) & ((t.window_nu_lo_GHz - w['nu_lo_GHz']).abs() < 1e-3)]
    N = int(w['N'])
    for thr, vy, dy in ((5, tt.reached_trigger.values == 1, z['loc'] >= 5), (6, tt.rec_statistic.values >= 6, z['loc'] >= 6)):
        U.setdefault((N, thr), []).append((tt.amp_over_trigger.values, vy, z['f'], dy))
        U.setdefault(('all', thr), []).append((tt.amp_over_trigger.values, vy, z['f'], dy))
    rows.append(dict(part='fine49', key=m['key'], N=N, vis5=lp(tt.amp_over_trigger.values, tt.reached_trigger.values == 1),
                     dyn5=lp(z['f'], z['loc'] >= 5), vis6=lp(tt.amp_over_trigger.values, tt.rec_statistic.values >= 6),
                     dyn6=lp(z['f'], z['loc'] >= 6)))
fine = {}
for (N, thr), u in sorted(U.items(), key=lambda kv: str(kv[0])):
    fine['N%s_T%d' % (N, thr)] = boot(u, None, None, 41120001)
RES['fine_cvis_by_N'] = fine
# per-window ratio spread by N (descriptive)
W1 = pd.DataFrame(rows)
for N, g in W1.groupby('N'):
    r6 = (g.vis6 / g.dyn6).replace([np.inf, -np.inf], np.nan).dropna()
    RES['fine_cvis_by_N']['N%d_perwin6' % N] = dict(median=float(r6.median()), p10=float(r6.quantile(.1)),
                                                     p90=float(r6.quantile(.9)), n=int(r6.size))

# ---------------- (2) own response, response campaign Class A windows
rt = pd.read_csv(os.path.join(R2, 'in/depb/sensitivity/response_injection_trials.csv'))
rt = rt[(rt.search_class == 'A') & (rt.amp_over_trigger < 20)]
by = {}
for k, w in C.items():
    if w.get('stem'):
        by.setdefault(os.path.basename(w['stem']), []).append(k)
dynfiles = {}
for pat in (os.path.join(R2, 'out/inj/valo_*.npz'), os.path.join(K1INJ, 'xo_*.npz')):
    for p in glob.glob(pat):
        m = json.loads(str(np.load(p)['meta']))
        kfile = p.replace('valo_', 'valk_') if 'valo_' in p else p.replace('xo_', 'xk_')
        dynfiles[os.path.basename(m['stem'])] = (p, kfile)
UO = {}
for tag, g in rt.groupby('window_tag'):
    if tag not in dynfiles:
        print('no dyn own injections for', tag); continue
    zo = np.load(dynfiles[tag][0]); zk = np.load(dynfiles[tag][1])
    N = int(g.n_chan_avg.iloc[0])
    own = g[g.model == 'own_response_paired']; dep = g[g.model == 'deposited_profile']
    key = by[tag][0]
    assert int(C[key]['N']) == N, (tag, C[key]['N'], N)
    for thr, vy, dy in ((5, own.reached_trigger.values == 1, zo['loc'] >= 5), (6, own.rec_statistic.values >= 6, zo['loc'] >= 6)):
        UO.setdefault((N, thr), []).append((own.amp_over_trigger.values, vy, zo['f'], dy))
        UO.setdefault(('all', thr), []).append((own.amp_over_trigger.values, vy, zo['f'], dy))
        UO.setdefault(('rhovis', N, thr), []).append((own.amp_over_trigger.values, vy, dep.amp_over_trigger.values,
                                                       (dep.reached_trigger.values == 1) if thr == 5 else (dep.rec_statistic.values >= 6)))
        UO.setdefault(('rhodyn', N, thr), []).append((zo['f'], dy, zk['f'], (zk['loc'] >= thr)))
    rows.append(dict(part='own24', key=key, N=N, window_use=C[key]['window_use'],
                     vis5=lp(own.amp_over_trigger.values, own.reached_trigger.values == 1), dyn5=lp(zo['f'], zo['loc'] >= 5),
                     vis6=lp(own.amp_over_trigger.values, own.rec_statistic.values >= 6), dyn6=lp(zo['f'], zo['loc'] >= 6),
                     visdep5=lp(dep.amp_over_trigger.values, dep.reached_trigger.values == 1), dynk5=lp(zk['f'], zk['loc'] >= 5),
                     n_vis_own=len(own), dyn_file=os.path.basename(dynfiles[tag][0])))
own = {}
for k, u in sorted(UO.items(), key=lambda kv: str(kv[0])):
    own['_'.join(str(x) for x in k)] = boot(u, None, None, 41120002)
RES['own_response_by_N'] = own
# ---------------- (3) coarse
cs = json.load(open(os.path.join(R2, 'rb/out/fit/coarse_summary.json')))
RES['coarse'] = {k: cs[k] for k in ('validation_B', 'validation_B_N1', 'validation_B_N2')}
json.dump(RES, open(OUTJ, 'w'), indent=1, default=float)
pd.DataFrame(rows).to_csv(OUTC, index=False)
for k, v in RES['fine_cvis_by_N'].items():
    print('fine', k, {a: (round(b, 3) if isinstance(b, float) else b) for a, b in v.items()})
for k, v in own.items():
    print('own ', k, {a: (round(b, 3) if isinstance(b, float) else b) for a, b in v.items()})
