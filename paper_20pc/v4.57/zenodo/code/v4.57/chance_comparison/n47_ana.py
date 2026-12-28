#!/usr/bin/env python3
r"""v4.57 N section n47 (run 4730, prefix \Gn): rules_r47 N47-0..N47-8 on the state dumped by n47_prep.py inside the unchanged
v4.46 generator.  Standalone, ~1-2 min.
  -> results/N/survey_numbers_round4730.tex (\Gn only), macros_N.json, n_r47.json, counts_vs_threshold_r47.csv,
     eight_readings_r47.csv, n86_windows_r47.csv, cont_bins_r47.csv, inner_radius_r47.csv
Env: N47_STATE (state47.pkl), N47_BASE (base46 dir: kin_r46.pkl, cand_fap_r46.csv, macros_N.json),
     N47_CTRL (ctrlstars_n47.json from hyd), N_CONTMEAS, N_LOBO_DIR (merged LOBO dir), N47_OUT."""
import collections
import csv
import json
import math
import os
import pickle
import sys
import time

import numpy as np
from scipy.special import gammainc
from scipy.stats import binom, poisson

T0 = time.time()
R = '<work>/SETI/review_r47'
ST = pickle.load(open(os.environ.get('N47_STATE', R + '/tmpN/state47.pkl'), 'rb'))
BASE = os.environ.get('N47_BASE', R + '/results/N/base46')
OUT = os.environ.get('N47_OUT', R + '/results/N')
KIN = pickle.load(open(os.path.join(BASE, 'kin_r46.pkl'), 'rb'))
MAC = collections.OrderedDict()
REC = collections.OrderedDict()
FAIL = []
ROUND = 4730


def log(s):
    print('[%5.0fs] %s' % (time.time() - T0, s), flush=True)


def ck(label, ok, detail=''):
    print('  %-92s %s  %s' % (label[:92], 'PASS' if ok else 'FAIL', detail), flush=True)
    if not ok:
        FAIL.append(label.split()[0])


def m(k, v, meaning):
    assert k.startswith('Gn') and k.isalpha() and k not in MAC, k
    MAC[k] = dict(value=v, meaning=meaning, source='n47_ana.py (v4.57 N)')


def pfm(p):
    if p < 0.001:
        return '%#.2g' % p if p >= 1e-4 else '%.1e' % p
    return ('%#.2g' % p) if p < 0.1 else ('%.2f' % p)


def p1(p):
    """one significant figure (the precision the calibration supports)"""
    return '%.1g' % p if p < 0.1 else '%.1f' % p


def f1(x):
    return '%.1f' % x


MASKS = ST['MASKS']
NDRAW = ST['NDRAW']
TLOUD = ST['TLOUD']
W = ST['windows']
for w in W:
    w['k'] = (w['eb'], round(w['lo'], 3))
NSIM = KIN['nsim']


def nsr(arr, th, est):
    """simulated ratio off-star rate / star-like rate (R_lobo = adopted, R_record = all positions); 5.75 uses 5.50."""
    t = '%.2f' % min(th, 5.5)
    return NSIM[arr][t]['R_lobo' if est == 'B' else 'R_record']


# ====================================================================== N47-0 identity with the r46 macros
log('N47-0 identity: the rerun reproduces every r46 \\Kn macro')
M46 = json.load(open('<work>/SETI/review_r46/results/N/macros_N.json'))
MB = json.load(open(os.path.join(BASE, 'macros_N.json')))
dif = [k for k in M46 if MB.get(k, {}).get('value') != M46[k]['value']]
ck('N47-0 every r46 \\Kn macro reproduced by the rerun on the final v4.46 inputs', not dif and len(MB) == len(M46),
   '%d of %d differ %s' % (len(dif), len(M46), [(k, M46[k]['value'], MB.get(k, {}).get('value')) for k in dif[:6]]))
REC['identity'] = dict(n=len(M46), differ=dif)

# ====================================================================== observed counts per window (main count rule)
CF = list(csv.DictReader(open(os.path.join(BASE, 'cand_fap_r46.csv'))))
MAINC = [r for r in CF if r['in_main'] == 'True']
OBSW = {}
for r in MAINC:
    eb, rng_ = r['window'].split(' ')
    lo = float(rng_.split('-')[0])
    OBSW[(eb, round(lo, 3))] = dict(T=float(r['T']), star=r['star'], f=float(r['f_topo']))
OUTFULL = {(c['eb'], round(c['f_topo'], 4)): c['out_full'] for c in KIN['cands']}
for k_, o in OBSW.items():
    o['out_full'] = OUTFULL.get((k_[0], round(o['f'], 4)), True)
ck('N47-a every main-count feature maps to a window of the state', all(k_ in {w['k'] for w in W} for k_ in OBSW),
   str([k_ for k_ in OBSW if k_ not in {w['k'] for w in W}]))


def obs_at(th, mk='pre', sel=None):
    return sum(1 for k_, o in OBSW.items() if o['T'] >= th - 1e-9 and (mk == 'pre' or o['out_full']) and (sel is None or k_ in sel))


LADR = {(r['thr'], r['list'], r['arrays']): r for r in KIN['ladder']}
for th in (5.0, 5.25, 5.5):
    for mk, L in (('pre', 'original'), ('full', 'expanded')):
        ck('N47-b (%s) observed count at T >= %.2f from the per-window rows equals the ladder' % (mk, th),
           obs_at(th, mk) == LADR[(th, L, 'both')]['obs'], '%d vs %d' % (obs_at(th, mk), LADR[(th, L, 'both')]['obs']))


# ====================================================================== noise-only copies (same construction as n_r46 surveys())
def copies(basis='vad', level=True, thr=(5.0, 5.25, 5.5, 5.75, 5.88), seed=4433, excl=None, keep_trials=False):
    """per control index (512) x line draw (NDRAW): count of windows whose largest feature away from the list reaches each
    threshold (n_r46 surveys(), same RNG order).  excl: {window key: bool[512] positions to DROP} -> per-window rates over the
    kept positions; in the copies a dropped position index is replaced by a kept one drawn at random (seed+1)."""
    rng = np.random.default_rng(seed)
    rng2 = np.random.default_rng(seed + 1)
    cnt = {mk: {th: np.zeros((512, NDRAW)) for th in thr} for mk in MASKS}
    perwin = []
    for w in W:
        x = w['vrec'] if basis == 'vrec' else w['vad']
        X = np.repeat(np.asarray(x)[:, None], NDRAW, axis=1)
        u1, u2 = rng.random((512, NDRAW)), rng.random((512, NDRAW))
        drop = excl.get(w['k']) if excl else None
        row = dict(k=w['k'], eb=w['eb'], star=w['star'], array=w['array'], lo=w['lo'], hi=w['hi'], adkind=w['adkind'])
        for mk in MASKS:
            for th in thr:
                thl = th if th in (5.0, 5.25, 5.5, 5.75) else TLOUD
                key = '%s|%.2f' % (mk, thl)
                a_ = ST['ALEV'][key][w['key']] if level else w['a_' + mk]
                tl_ = ST['TLEV'][key] if level else ST['TLX'][mk]
                att = u1 < a_
                scr = (u2 >= tl_) & ~att
                for kk, r in w['ret'].items():
                    att[kk, :] = r[mk]['att']
                    scr[kk, :] = r[mk]['scr']
                c = (X >= th) & ~att & ~scr
                if drop is not None and drop.any():
                    kept = np.flatnonzero(~drop)
                    rate = float(c[kept].mean())
                    rep = kept[rng2.integers(0, kept.size, 512)]
                    c = np.where(drop[:, None], c[rep], c)
                else:
                    rate = float(c.mean())
                cnt[mk][th] += c
                row['e_%s_%.2f' % (mk, th)] = rate
        perwin.append(row)
    out = {}
    for mk in MASKS:
        out[mk] = dict(mean={'%.2f' % th: float(cnt[mk][th].mean()) for th in thr},
                       ge={'%.2f' % th: [int((cnt[mk][th] >= kk).sum()) for kk in range(16)] for th in thr},
                       idx_any={'%.2f' % th: [int((cnt[mk][th] >= kk).any(1).sum()) for kk in range(16)] for th in thr},
                       q={'%.2f' % th: [float(np.percentile(cnt[mk][th], q)) for q in (50, 90, 99, 99.9)] for th in thr},
                       ntrial=int(cnt[mk][thr[0]].size))
        if keep_trials:
            out[mk]['cnt'] = cnt[mk]
    return out, perwin


log('copies: adopted basis, level line shares (the Table 3 construction)')
CP, PW = copies('vad', True, keep_trials=True)
r46m = KIN['lad']['adopted_level']['pre']['mean']
ck('N47-c the copies reproduce the r46 means at 5.0 / 5.25 / 5.5 (same RNG order, |d| < 1e-9)',
   all(abs(CP['pre']['mean'][t] - r46m[t]) < 1e-9 for t in ('5.00', '5.25', '5.50')),
   '%s vs %s' % ([round(CP['pre']['mean'][t], 4) for t in ('5.00', '5.25', '5.50')], [round(r46m[t], 4) for t in ('5.00', '5.25', '5.50')]))
CPA, PWA = copies('vrec', True)                     # all-positions basis (A)
CPP, PWP = copies('vad', False)                     # T >= 5 line shares at every level (line-treatment sensitivity)
log('levels: line shares at 5.75: %s' % {k: v for k, v in ST['DEGEN'].items()})
print('    retained control features (exceed, on a line) by level: %s' % ST.get('share_counts'))

# EB bootstrap over windows
EBS = sorted({w['eb'] for w in W})
EBI = {e: i for i, e in enumerate(EBS)}
NB = 4000
_g = np.random.default_rng(4730)
PICK = _g.integers(0, len(EBS), (NB, len(EBS)))
CNTEB = np.zeros((NB, len(EBS)))
for b in range(NB):
    CNTEB[b] = np.bincount(PICK[b], minlength=len(EBS))   # multiplicity of each EB in draw b


def nbar(perwin, th, mk='pre', est='B', sel=None, pw_override=None):
    """expected count (point) and EB-bootstrap draws; est B = / simulated ratio of the adopted estimate,
    A = / simulated ratio of all positions, U = uncorrected."""
    v = np.zeros(len(EBS))
    for r in perwin:
        if sel is not None and r['k'] not in sel:
            continue
        e = r['e_%s_%.2f' % (mk, th)]
        if est in ('B', 'A'):
            e = e / nsr(r['array'], th, est)['point']
        v[EBI[r['eb']]] += e
    return float(v.sum()), CNTEB @ v


def pb_dist(p, kmax=40):
    d = np.zeros(kmax + 1)
    d[0] = 1.0
    for pi in p:
        d[1:] = d[1:] * (1 - pi) + d[:-1] * pi
        d[0] *= (1 - pi)
    return d


def pb_sf(p, k):
    d = pb_dist(p, max(k, 1) + 60)
    return float(1.0 - d[:k].sum())


# ====================================================================== N47-1 the T >= 5.5 rows
log('N47-1 the T >= 5.5 rows: rule, fixed-mean Poisson, exact Poisson-binomial, calibrations, empirical tail, threshold table')
N1 = {}
for mk, L, LL in (('pre', 'original', 'Short'), ('full', 'expanded', 'Full')):
    lr = LADR[(5.5, L, 'both')]
    obs = int(lr['obs'])
    lam = ST['LAM']['%s|5.50' % mk]
    lamb = lam['s7'] * lam['R7']['point'] + lam['s12'] * lam['R12']['point']
    p_avg = float(gammainc(obs, lamb).mean())
    ck('N47-1a (%s) the Table 3 P is the Poisson tail averaged over the EB-resampled expectation (reproduced)' % mk,
       abs(p_avg - lr['p_lobo']) < 1e-12, '%.6f vs %.6f' % (p_avg, lr['p_lobo']))
    ebar = float(lr['exp_lobo'])
    p_fix = float(poisson.sf(obs - 1, ebar))
    # per-window probabilities (copies, level shares), scaled to the same mean
    pw = np.array([r['e_%s_5.50' % mk] for r in PW])
    pw_s = pw * ebar / pw.sum()
    p_pb = pb_sf(pw_s, obs)
    # PB averaged over the same EB-resampled means (window probabilities scaled to each resampled mean)
    sub = lamb[:: max(1, lamb.size // 2000)]
    p_pb_avg = float(np.mean([pb_sf(pw * l_ / pw.sum(), obs) for l_ in sub]))
    p_po_avg_sub = float(gammainc(obs, sub).mean())
    # calibrated expectations
    eB, dB = nbar(PW, 5.5, mk, 'B')
    eA, dA = nbar(PWA, 5.5, mk, 'A')
    eU, dU = nbar(PW, 5.5, mk, 'U')
    # line-treatment sensitivity: T >= 5 line shares; line-filled windows (r46 2 % rule) out of star count and expectation
    TW_ = KIN['tailw']['adopted']
    tailk = {(r['eb'], round(r['lo'], 3)) for r in TW_ if r['tail_' + mk]}
    keep_nt = {w['k'] for w in W} - tailk
    eL, dL = nbar(PWP, 5.5, mk, 'B', sel=keep_nt)
    obsL = obs_at(5.5, mk, keep_nt)
    eL_all, _ = nbar(PWP, 5.5, mk, 'B')
    res = dict(obs=obs, exp_table=ebar, p_table=float(lr['p_lobo']), lam_q=[float(np.percentile(lamb, q)) for q in (2.5, 50, 97.5)],
               p_fixed_poisson=p_fix, p_pb_fixed=p_pb, p_pb_avg=p_pb_avg, p_poisson_avg_sub=p_po_avg_sub,
               B=dict(exp=eB, lo=float(np.percentile(dB, 2.5)), hi=float(np.percentile(dB, 97.5)),
                      p_fixed=float(poisson.sf(obs - 1, eB)), p_avg=float(gammainc(obs, dB).mean()),
                      p_pb=pb_sf(np.array([r['e_%s_5.50' % mk] / nsr(r['array'], 5.5, 'B')['point'] for r in PW]), obs)),
               A=dict(exp=eA, lo=float(np.percentile(dA, 2.5)), hi=float(np.percentile(dA, 97.5)),
                      p_fixed=float(poisson.sf(obs - 1, eA)), p_avg=float(gammainc(obs, dA).mean())),
               U=dict(exp=eU),
               L=dict(exp=eL, lo=float(np.percentile(dL, 2.5)), hi=float(np.percentile(dL, 97.5)), obs=obsL, n_tail=len(tailk),
                      exp_all_windows=eL_all, p_fixed=float(poisson.sf(obsL - 1, eL)), p_avg=float(gammainc(obsL, dL).mean())))
    # empirical tail from the copies (adopted, level)
    o = CP[mk]
    kk = min(obs, 15)
    K = o['ge']['5.50'][kk]
    D = o['idx_any']['5.50'][kk]
    Ntr = o['ntrial']
    NS_ = float(MB['KnNsurv']['value'])
    res['copies'] = dict(K=K, N=Ntr, distinct=D, frac=K / Ntr, n_indep=NS_, k_eff=K / Ntr * NS_, bound=1 - 0.05 ** (1 / NS_),
                         q=o['q']['5.50'], mean=o['mean']['5.50'])
    # copies under the line-treatment sensitivity (plain shares), share with >= obs
    res['copies_plain'] = dict(K=CPP[mk]['ge']['5.50'][kk], N=CPP[mk]['ntrial'], mean=CPP[mk]['mean']['5.50'])
    N1[mk] = res
    print('    %s: %d vs %.2f | Table P %.4f = Poisson averaged over resampled mean (95 %% of means %.2f-%.2f) | fixed-mean Poisson %.4f | '
          'exact PB fixed %.4f | PB averaged %.4f'
          % (L, obs, ebar, res['p_table'], res['lam_q'][0], res['lam_q'][2], p_fix, p_pb, p_pb_avg))
    print('       calibrated: B %.2f (%.2f-%.2f) P fixed %.4f avg %.4f PB %.4f | A %.2f (%.2f-%.2f) P %.4f avg %.4f | uncorrected %.2f'
          % (eB, res['B']['lo'], res['B']['hi'], res['B']['p_fixed'], res['B']['p_avg'], res['B']['p_pb'], eA, res['A']['lo'],
             res['A']['hi'], res['A']['p_fixed'], res['A']['p_avg'], eU))
    print('       line sensitivity (T>=5 shares, %d line-filled windows out): %d vs %.2f (%.2f-%.2f) P %.4f (avg %.4f); all windows %.2f'
          % (len(tailk), obsL, eL, res['L']['lo'], res['L']['hi'], res['L']['p_fixed'], res['L']['p_avg'], eL_all))
    print('       copies: >= %d in %d of %d (%.5f) from %d distinct indices; ~%.0f independent -> k_eff %.2f; bound %.3f; '
          'quantiles 50/90/99/99.9 %s; plain-share copies >= %d: %d of %d (mean %.2f)'
          % (obs, K, Ntr, K / Ntr, D, NS_, res['copies']['k_eff'], res['copies']['bound'], o['q']['5.50'], obs,
             res['copies_plain']['K'], res['copies_plain']['N'], res['copies_plain']['mean']))
REC['N1'] = N1

# decision rule N47-1
s = N1['pre']
Ps = [s['B']['p_avg'], s['A']['p_avg'], s['L']['p_avg']]
span = max(Ps) / min(Ps)
calib_ok = s['copies']['k_eff'] >= 1 and span <= 3
REC['N1_decision'] = dict(P_range=[min(Ps), max(Ps)], span=span, calibrated=calib_ok)
print('    DECISION: P across B/A/line sensitivity %.4f-%.4f (span x%.1f); copies k_eff %.2f -> %s'
      % (min(Ps), max(Ps), span, s['copies']['k_eff'], 'calibrated' if calib_ok else 'NOT calibrated: exploratory, no small-P digits'))

# counts vs threshold (5.0 / 5.25 / 5.5 / 5.75)
log('N47-1e counts against threshold')
TT = (5.0, 5.25, 5.5, 5.75)
CVT = []
for th in TT:
    for mk, L in (('pre', 'short'), ('full', 'full')):
        o_ = obs_at(th, mk)
        eB, dB = nbar(PW, th, mk, 'B')
        eA, dA = nbar(PWA, th, mk, 'A')
        eL, dL = nbar(PWP, th, mk, 'B')
        row = dict(threshold=th, list=L, found=o_, exp_B=eB, exp_B_lo=float(np.percentile(dB, 2.5)), exp_B_hi=float(np.percentile(dB, 97.5)),
                   P_B=float(gammainc(o_, dB).mean()) if o_ else 1.0, exp_A=eA, P_A=float(gammainc(o_, dA).mean()) if o_ else 1.0,
                   exp_T5shares=eL, line_share_basis=ST['DEGEN'].get('%s|%.2f' % (mk, th), 'n/a'))
        CVT.append(row)
        print('    T>=%.2f %-5s found %2d | B %.2f (%.2f-%.2f) P %.4f | A %.2f P %.4f | T>=5 shares %.2f | level basis %s'
              % (th, L, o_, eB, row['exp_B_lo'], row['exp_B_hi'], row['P_B'], eA, row['P_A'], eL, row['line_share_basis']))
with open(os.path.join(OUT, 'counts_vs_threshold_r47.csv'), 'w', newline='') as fh:
    wr = csv.DictWriter(fh, fieldnames=list(CVT[0]))
    wr.writeheader()
    wr.writerows(CVT)
REC['counts_vs_threshold'] = CVT

# ====================================================================== N47-2 the eight counting probabilities
log('N47-2 the eight counting probabilities')
EIGHT = ST['EIGHT']
RULE = {'largest': 'largest feature in each window (whole field)', 'nearest': 'largest feature, nearest pointing only',
        'any': 'any feature in a window (window counted once)', 'every': 'every feature counted'}
rows8 = []
for e in EIGHT:
    rows8.append(dict(rule=e['rule'], rule_words=RULE.get(e['rule'], e['rule']), list={'pre': 'short', 'full': 'full'}.get(e['list'], e['list']),
                      found=e['obs'], expected=e['exp_lobo'], P=e['p_lobo']))
with open(os.path.join(OUT, 'eight_readings_r47.csv'), 'w', newline='') as fh:
    wr = csv.DictWriter(fh, fieldnames=list(rows8[0]))
    wr.writeheader()
    wr.writerows(rows8)
win8 = min(rows8, key=lambda r: r['P'])
PS = ST['PS_E']
DM = json.load(open('<work>/SETI/review_r46/results/N/drift_match_r46.json'))
pdrift = DM.get('P_all') or DM.get('p_all') or DM.get('P')
_flat = {k: v for k, v in DM.items() if isinstance(v, (int, float))}
print('    readings: ' + '; '.join('%s/%s %d vs %.2f P %.4f' % (r['rule'], r['list'], r['found'], r['expected'], r['P']) for r in rows8))
print('    smallest: %s / %s, P %.6f; copies with min-P <= it: %s' % (win8['rule'], win8['list'], win8['P'],
                                                                     {k: PS[k] for k in ('family_p', 'frac_le', 'min_p_obs', 'n', 'ndraw') if k in PS}))
print('    drift-test record: %s' % _flat)
REC['N2'] = dict(rows=rows8, smallest=win8, family={k: PS[k] for k in PS if isinstance(PS[k], (int, float))}, drift_json=_flat)

# ====================================================================== N47-3 controls
log('N47-3 controls with the same definitions')
N3 = {}
# (a) distant comparison stars
CT = json.load(open(os.environ.get('N47_CTRL', R + '/results/N/ctrlstars_n47.json')))
okc = [r for r in CT['rows'] if r['status'] == 'ok' and r['cls'] == 'A']
obsc = [o for o in CT['obs'] if o['cls'] == 'A']
largest = {}
for o in obsc:
    k_ = (o['eb'], o['win'])
    if k_ not in largest or o['T'] > largest[k_]['T']:
        largest[k_] = o
CS = {}
for th in (5.0, 5.25, 5.5, 5.75):
    eU = sum(r['p']['%.2f' % th] * (1 - r['m_pre']) for r in okc)
    eA = sum(r['p']['%.2f' % th] * (1 - r['m_pre']) / nsr(r['array'], th, 'A')['point'] for r in okc)
    eAlo = sum(r['p']['%.2f' % th] * (1 - r['m_pre']) / nsr(r['array'], th, 'A')['hi'] for r in okc)
    eAhi = sum(r['p']['%.2f' % th] * (1 - r['m_pre']) / nsr(r['array'], th, 'A')['lo'] for r in okc)
    ob = sum(1 for o in largest.values() if o['T'] >= th and not o['on_short'])
    CS['%.2f' % th] = dict(found=ob, exp=eA, exp_lo=eAlo, exp_hi=eAhi, exp_uncorr=eU, P_le=float(poisson.cdf(ob, eA)),
                           P_ge=float(poisson.sf(ob - 1, eA)) if ob else 1.0)
    print('    comparison stars (%d fine windows, %s): T>=%.2f found %d (largest per window, away from short list) vs %.2f (%.2f-%.2f; '
          'uncorrected %.2f) P(<=) %.3f' % (len(okc), dict(collections.Counter(r['array'] for r in okc)), th, ob, eA, eAlo, eAhi, eU,
                                            CS['%.2f' % th]['P_le']))
N3['comparison'] = dict(n_windows=len(okc), arrays=dict(collections.Counter(r['array'] for r in okc)), rows=CS,
                        all_features=[dict(T=o['T'], on_short=o['on_short'], eb=o['eb']) for o in obsc])
_fac = N1['pre']['obs'] / N1['pre']['B']['exp']
_e = CS['5.50']['exp'] * _fac
N3['comparison_power'] = dict(factor=_fac, exp_if_star_tail=_e, P0=float(math.exp(-_e)))
print('    if star positions had tails heavy enough for the excess (x%.1f at 5.5), the comparison stars would give %.1f; P(0) = %.3f'
      % (_fac, _e, math.exp(-_e)))
# (b) off-star positions as stars = the copies
cn = CP['pre']['cnt'][5.5]
N3['offstar'] = dict(mean=float(cn.mean()), q=[float(np.percentile(cn, q)) for q in (50, 90, 99, 99.9)],
                     share_ge7=float((cn >= 7).mean()), K=int((cn >= 7).sum()), N=int(cn.size),
                     distinct=int((cn >= 7).any(1).sum()), max=int(cn.max()), share_ge4=float((cn >= 4).mean()))
print('    off-star positions as stars (512 x %d copies): mean %.2f; 50/90/99/99.9 %% points %s; >= 7 in %d of %d (%.4f) from %d '
      'distinct indices; max %d' % (NDRAW, N3['offstar']['mean'], N3['offstar']['q'], N3['offstar']['K'], N3['offstar']['N'],
                                     N3['offstar']['share_ge7'], N3['offstar']['distinct'], N3['offstar']['max']))
# (c) continuum at the star
CM = json.load(open(os.environ.get('N_CONTMEAS', '<work>/SETI/r43build/i43/chain/r21inputs/contmeas_r21.json')))
CMR = CM.get('rows') if isinstance(CM, dict) and 'rows' in CM else (CM if isinstance(CM, list) else next(v for v in CM.values() if isinstance(v, list)))
CMB = collections.defaultdict(list)
for x in CMR:
    try:
        lm = x.get('line_masked') or x.get('all_channels') or {}
        snr = float(lm['mean']) / float(lm['err']) if float(lm.get('err') or 0) > 0 else float('nan')
        CMB[x['eb']].append((min(x['flo_GHz'], x['fhi_GHz']), max(x['flo_GHz'], x['fhi_GHz']), snr))
    except Exception:
        continue


def cont(eb, lo, hi):
    c = [(min(b, hi) - max(a, lo), s) for (a, b, s) in CMB.get(eb, []) if a <= hi + 0.02 and b >= lo - 0.02 and s == s]
    return max(c)[1] if c else None


BINS = (('none', -1e9, 3.0), ('3-10', 3.0, 10.0), ('>10', 10.0, 1e9))
CB = []
snr_w = {w['k']: cont(w['eb'], w['lo'], w['hi']) for w in W}
nknown = sum(1 for v in snr_w.values() if v is not None)
for thr_det in (3.0, 5.0):
    det = {k_ for k_, v in snr_w.items() if v is not None and v >= thr_det}
    eD, _ = nbar(PW, 5.5, 'pre', 'B', sel=det)
    eT, _ = nbar(PW, 5.5, 'pre', 'B', sel={k_ for k_, v in snr_w.items() if v is not None})
    kin_ = sum(1 for k_, o in OBSW.items() if o['T'] >= 5.5 and k_ in det)
    nk = sum(1 for k_, o in OBSW.items() if o['T'] >= 5.5 and snr_w.get(k_) is not None)
    N3['cont_%g' % thr_det] = dict(n_det=len(det), n_known=nknown, frac_win=len(det) / nknown, frac_exp=eD / eT, k=kin_, n=nk,
                                   P_ge=float(binom.sf(kin_ - 1, nk, eD / eT)) if kin_ else 1.0)
    print('    continuum >= %g sigma: %d of %d windows (%.0f %%), carrying %.0f %% of the noise expectation at 5.5; peaks there %d of %d'
          % (thr_det, len(det), nknown, 100 * len(det) / nknown, 100 * eD / eT, kin_, nk))
for nm, a, b in BINS:
    sel = {k_ for k_, v in snr_w.items() if v is not None and a <= v < b}
    row = dict(bin=nm, n_windows=len(sel))
    for th in (5.0, 5.5):
        e_, d_ = nbar(PW, th, 'pre', 'B', sel=sel)
        o_ = obs_at(th, 'pre', sel)
        row['found_%.1f' % th] = o_
        row['exp_%.1f' % th] = e_
        row['ratio_%.1f' % th] = o_ / e_ if e_ > 0 else float('nan')
        row['P_%.1f' % th] = float(gammainc(o_, d_).mean()) if o_ else 1.0
    CB.append(row)
    print('    continuum S/N %-5s %3d windows: T>=5 %d vs %.2f (x%.2f) | T>=5.5 %d vs %.2f (x%.2f, P %.3f)'
          % (nm, len(sel), row['found_5.0'], row['exp_5.0'], row['ratio_5.0'], row['found_5.5'], row['exp_5.5'], row['ratio_5.5'], row['P_5.5']))
with open(os.path.join(OUT, 'cont_bins_r47.csv'), 'w', newline='') as fh:
    wr = csv.DictWriter(fh, fieldnames=list(CB[0]))
    wr.writeheader()
    wr.writerows(CB)
N3['cont_bins'] = CB
N3['cont_unknown'] = sum(1 for v in snr_w.values() if v is None)
REC['N3'] = N3

# ====================================================================== N47-4 inner radius >= 1.5 theta_b
log('N47-4 off-star positions within 1.5 synthesised beams of the star dropped')
LD = os.environ.get('N_LOBO_DIR', R + '/tmpN/lobo_merged')
EXCL, IR = {}, []
for w in W:
    if not w['lobo_file']:
        continue
    f_ = os.path.join(LD, w['lobo_file'])
    if not os.path.exists(f_):
        continue
    d = json.load(open(f_))
    r = np.hypot(np.array(d['dl'][1:], float), np.array(d['dm'][1:], float))
    th = float(d['syn_arcsec'])
    drop = r < 1.5 * th
    IR.append(dict(eb=w['eb'], star=w['star'], array=w['array'], lo=w['lo'], theta_b=th, r_min=float(r.min()), r_max=float(r.max()),
                   n_drop=int(drop.sum()),
                   adkind=w['adkind']))
    if drop.any():
        EXCL[w['k']] = drop
with open(os.path.join(OUT, 'inner_radius_r47.csv'), 'w', newline='') as fh:
    wr = csv.DictWriter(fh, fieldnames=list(IR[0]))
    wr.writeheader()
    wr.writerows(IR)
n7 = [x for x in IR if x['array'] == '7m']
print('    windows with position geometry: %d (7 m %d); with positions inside 1.5 beams: %d (7 m %d); positions dropped median %.0f, max %d'
      % (len(IR), len(n7), len(EXCL), sum(1 for x in IR if x['array'] == '7m' and x['n_drop']),
         float(np.median([x['n_drop'] for x in IR if x['n_drop']] or [0])), max([x['n_drop'] for x in IR] or [0])))
CPX, PWX = copies('vad', True, excl=EXCL, keep_trials=True)
N4 = {}
for a in ('7m', '12m'):
    x = [r for r in IR if r['array'] == a]
    N4['geom_' + a] = dict(n=len(x), n_all=sum(1 for w in W if w['array'] == a),
                           rmin_beams_min=float(min(r['r_min'] / r['theta_b'] for r in x)),
                           rmin_beams_med=float(np.median([r['r_min'] / r['theta_b'] for r in x])),
                           rmax_beams_med=float(np.median([r['r_max'] / r['theta_b'] for r in x])),
                           rmin_as_med=float(np.median([r['r_min'] for r in x])), rmax_as_med=float(np.median([r['r_max'] for r in x])))
    print('    %s: %d of %d windows with per-position geometry; inner radius >= %.2f beams (median %.2f), outer median %.1f beams; '
          'median %.1f-%.1f arcsec' % (a, len(x), N4['geom_' + a]['n_all'], N4['geom_' + a]['rmin_beams_min'], N4['geom_' + a]['rmin_beams_med'],
                                       N4['geom_' + a]['rmax_beams_med'], N4['geom_' + a]['rmin_as_med'], N4['geom_' + a]['rmax_as_med']))
NOGEO = [w for w in W if w['array'] == '7m' and w['k'] not in {(r['eb'], round(r['lo'], 3)) for r in IR}]
NOGEOK = {w['k'] for w in NOGEO}
N4['nogeo_7m'] = dict(n=len(NOGEO), stars=sorted({w['star'] for w in NOGEO}))
for th in (5.0, 5.5):
    e0, _ = nbar(PW, th, 'pre', 'B')
    e1, d1 = nbar(PW, th, 'pre', 'B', sel={w['k'] for w in W} - NOGEOK)
    o1 = obs_at(th, 'pre', {w['k'] for w in W} - NOGEOK)
    N4['nogeo_out_%.1f' % th] = dict(exp=e1, found=o1, P=float(gammainc(o1, d1).mean()) if o1 else 1.0, exp_all=e0,
                                     found_in=obs_at(th, 'pre', NOGEOK))
    print('    without the %d 7 m windows lacking geometry (older placement): T>=%.1f found %d vs %.2f P %.4f (in them: %d)'
          % (len(NOGEO), th, o1, e1, N4['nogeo_out_%.1f' % th]['P'], N4['nogeo_out_%.1f' % th]['found_in']))
for th in (5.0, 5.5):
    e0, d0 = nbar(PW, th, 'pre', 'B')
    e1, d1 = nbar(PWX, th, 'pre', 'B')
    o_ = obs_at(th)
    N4['%.1f' % th] = dict(exp_before=e0, exp_after=e1, lo_before=float(np.percentile(d0, 2.5)), hi_before=float(np.percentile(d0, 97.5)),
                           found=o_, P_before=float(gammainc(o_, d0).mean()), P_after=float(gammainc(o_, d1).mean()))
    print('    T>=%.1f: expected %.2f (%.2f-%.2f) -> %.2f with inner positions dropped; found %d; P %.4f -> %.4f'
          % (th, e0, N4['%.1f' % th]['lo_before'], N4['%.1f' % th]['hi_before'], e1, o_, N4['%.1f' % th]['P_before'], N4['%.1f' % th]['P_after']))
cx = CPX['pre']['cnt'][5.5]
N4['copies_ge7'] = dict(K=int((cx >= 7).sum()), N=int(cx.size), distinct=int((cx >= 7).any(1).sum()))
# 61 Vir: positions of its window reaching 5.88, before and after
vk = [w for w in W if w['eb'] == KIN['tloud']['eb'] and w['k'] in OBSW and abs(OBSW[w['k']]['T'] - KIN['tloud']['T']) < 1e-6]
if vk:
    w = vk[0]
    v = np.asarray(w['vad'])
    dr = EXCL.get(w['k'], np.zeros(512, bool))
    N4['vir'] = dict(k_before=int((v >= KIN['tloud']['T']).sum()), k_after=int((v[~dr] >= KIN['tloud']['T']).sum()), n_kept=int((~dr).sum()),
                     max_before=float(v.max()), max_after=float(v[~dr].max()))
    print('    61 Vir window: positions reaching T %.2f: %d of 512 -> %d of %d kept (max %.2f -> %.2f)'
          % (KIN['tloud']['T'], N4['vir']['k_before'], N4['vir']['k_after'], N4['vir']['n_kept'], N4['vir']['max_before'], N4['vir']['max_after']))
# survey-wide share of copies whose largest away-from-list feature reaches 61 Vir: recompute both ways (level shares at TLOUD)
N4['copies_ge7_before'] = N1['pre']['copies']
print('    copies >= 7 at 5.5: %d of %d (%d distinct) after dropping, %d before' % (N4['copies_ge7']['K'], N4['copies_ge7']['N'],
                                                                              N4['copies_ge7']['distinct'], N1['pre']['copies']['K']))
REC['N4'] = N4

# ====================================================================== N47-5 the 86 12 m windows without per-position recomputation
log('N47-5 windows where the leave-out rate is scaled from all positions')
SC = {w['k'] for w in W if w['adkind'] == 'scaled'}
MEAS12 = {w['k'] for w in W if w['adkind'] != 'scaled' and w['array'] == '12m'}
ck('N47-5a no window key is shared between scaled and measured windows', not (SC & {w['k'] for w in W if w['adkind'] != 'scaled'}), '')
NWIN = {'scaled': sum(1 for w in W if w['adkind'] == 'scaled'), 'meas12': sum(1 for w in W if w['adkind'] != 'scaled' and w['array'] == '12m'),
        'rest': sum(1 for w in W if w['adkind'] != 'scaled')}
N5 = dict(n_scaled=NWIN['scaled'], n_meas12=NWIN['meas12'], shift12=float(ST['DEFF']['12m']), rho=KIN['rho'])
for th in (5.0, 5.5):
    for nm, sel in (('scaled', SC), ('meas12', MEAS12), ('rest', {w['k'] for w in W} - SC)):
        e_, d_ = nbar(PW, th, 'pre', 'B', sel=sel)
        o_ = obs_at(th, 'pre', sel)
        N5['%s_%.1f' % (nm, th)] = dict(found=o_, exp=e_, lo=float(np.percentile(d_, 2.5)), hi=float(np.percentile(d_, 97.5)),
                                        P=float(gammainc(o_, d_).mean()) if o_ else 1.0)
        print('    %-7s T>=%.1f: %d windows, found %d vs %.2f (%.2f-%.2f) P %.3f' % (nm, th, NWIN[nm], o_, e_, N5['%s_%.1f' % (nm, th)]['lo'],
                                                                              N5['%s_%.1f' % (nm, th)]['hi'], N5['%s_%.1f' % (nm, th)]['P']))
N5['peaks_in_scaled'] = [o['star'] for k_, o in OBSW.items() if k_ in SC and o['T'] >= 5.5]
rho0 = KIN['rho']['12m|point']
SENS = []
for fac in (1.0, KIN['rho']['12m|lo'], rho0, KIN['rho']['12m|hi'], 1.2):
    row = dict(factor=fac)
    for th in (5.0, 5.5):
        e_all, d_all = nbar(PW, th, 'pre', 'B')
        e_sc, d_sc = nbar(PW, th, 'pre', 'B', sel=SC)
        e_new = e_all + e_sc * (fac / rho0 - 1)
        d_new = d_all + d_sc * (fac / rho0 - 1)
        o_ = obs_at(th)
        row['exp_%.1f' % th] = e_new
        row['P_%.1f' % th] = float(gammainc(o_, d_new).mean())
    SENS.append(row)
    print('    factor %.2f: T>=5 expected %.2f P %.3f | T>=5.5 expected %.2f P %.4f' % (fac, row['exp_5.0'], row['P_5.0'], row['exp_5.5'], row['P_5.5']))
N5['sensitivity'] = SENS
with open(os.path.join(OUT, 'n86_windows_r47.csv'), 'w', newline='') as fh:
    wr = csv.DictWriter(fh, fieldnames=list(SENS[0]))
    wr.writeheader()
    wr.writerows(SENS)
print('    T>=5.5 peaks in scaled windows: %s' % N5['peaks_in_scaled'])
REC['N5'] = N5

json.dump(REC, open(os.path.join(OUT, 'n_r47.json'), 'w'), indent=1,
          default=lambda o: o.tolist() if hasattr(o, 'tolist') else (bool(o) if isinstance(o, np.bool_) else str(o)))
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'n47_macros.py')).read(), 'n47_macros.py', 'exec'))
with open(os.path.join(OUT, 'survey_numbers_round%d.tex' % ROUND), 'w') as fh:
    fh.write('%% GENERATED by n47_ana.py (v4.57 N, round %d) -- do not hand-edit\n' % ROUND)
    for k, v in MAC.items():
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, v['value'], v['meaning'][:150]))
json.dump(MAC, open(os.path.join(OUT, 'macros_N.json'), 'w'), indent=1)
print('n47: %d macros; checks %s; %.0f s' % (len(MAC), 'ALL PASS' if not FAIL else 'FAILED: %s' % FAIL, time.time() - T0), flush=True)
sys.exit(1 if FAIL else 0)
