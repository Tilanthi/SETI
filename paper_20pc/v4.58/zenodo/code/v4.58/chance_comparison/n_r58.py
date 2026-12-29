#!/usr/bin/env python3
r"""r52-N generator (prefix \Qn, run 5230) — rules_r52 N52-0, ESTIM, RULE, ALL386, CTL.
  N52-0   reproduce v4.51 (287 windows 32/30.27 P 0.403; 6/2.93; 28/512; controls like-for-like 13/17.5; star-free 3/3.0, 1/0.4)
  ESTIM   the two noise estimates: star readings identical? raw blank-sky rates, simulated factors, alternative counts; the 99 windows
  RULE    completeness of the one counting rule (all off-line star tracks T>=5.5 / T>=6 in all 405 windows)
  CTL     counts-table rows (stars, other observations, comparison stars, fields without a nearby star)
  ALL386  N52_MODE=go (X's 99-window rerun, X52 file in N52_XFILE) | fallback (no line test, both sides) | none (not yet)
Outputs results/N/{survey_numbers_round5230.tex, macros_N.json, n_r52.json, n_r52.log (stdout), n50lib.log, counts_table_n52.csv,
perwindow_all386_n52.csv}.
Run: cd code/N && PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 N_CHAIN=<work>/SETI/r51build/i51/chain N52_MODE=none python3 n_r52.py > ../../results/N/n_r52.log"""
import collections
import contextlib
import csv
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
R52 = '<work>/SETI/review_r52'
R53 = '<work>/SETI/review_r53'
R54 = '<work>/SETI/review_r54'
R55 = '<work>/SETI/review_r55'
R56 = '<work>/SETI/review_r56'
R57 = '<work>/SETI/review_r57'
R58 = '<work>/SETI/review_r58'
REPRO = R58 + '/results/N/repro57/repro56/repro55'   # r56: N56-0 reproduction of the r55 outputs goes here (reads of r55 inputs unchanged)
OUT = REPRO + '/repro54/repro53/r52'   # r52 machinery outputs (N53-0); r53 outputs -> OUT53
OUT53 = REPRO + '/repro54/repro53'
TMP = R58 + '/tmpN'
os.makedirs(OUT, exist_ok=True)
os.environ['N50_OUT'] = TMP + '/n50out'
os.environ['N50LIB_TMP'] = TMP + '/n49lib_out'
os.environ.setdefault('N_CHAIN', '<work>/SETI/r51build/i51/chain')
MODE = os.environ.get('N52_MODE', 'none')

import numpy as np                       # noqa: E402
from scipy.stats import poisson          # noqa: E402

_buf = io.StringIO()
with contextlib.redirect_stdout(_buf):
    import n50lib as N                   # noqa: E402  (the whole r50/r51 analysis, unchanged)
open(os.path.join(OUT, 'n50lib.log'), 'w').write(_buf.getvalue())
L, NC = N.L, N.NC
REC = collections.OrderedDict(mode=MODE)

# ================================================================ N52-0 reproduction of v4.51
f5, p55 = N.TAB['sub|pre|5.00'], N.TAB['sub|pre|5.50']
tail = N.TAIL['sub']


def ctl_rate(f, cv, arr, th):            # control recipe of n51_ctl6c (all-positions noise, line share bracketed)
    Rr = L.R(arr, th, 'R_record')
    return 0.5 * (min(1, f * (1 - cv) / Rr) + min(1, f / Rr))


CTLC = {}
for th in (5.0, 5.5):
    ratio = {}
    for arr in ('7m', '12m'):
        ws = [w for w in N.SUB if w['array'] == arr]
        ratio[arr] = sum(ctl_rate(float((w['vrec_'] >= th).mean()), w['cov']['pre'], arr, th) for w in ws) / \
            sum(L.wrate(w, th, 'pre', 'B') for w in ws)
    eo = {'7m': 0.0, '12m': 0.0}
    for r in N.OWR:
        eo[r['array']] += ctl_rate(float(r['ctrl_frac_%.2f' % th]), float(r['cov_short']), r['array'], th)
    ecs = N.cs_['e5'] if th == 5.0 else N.cs_['e55']
    other_like = eo['7m'] / ratio['7m'] + eo['12m'] / ratio['12m']
    comp_like = ecs / ratio['12m']                       # comparison stars: all 12 m windows
    ow = N.ow_
    other_obs = ow['f5'] if th == 5.0 else ow['f55']
    comp_obs = N.cs_['f5'] if th == 5.0 else N.cs_['f55']
    CTLC['%.2f' % th] = dict(ratio=ratio, other_obs=other_obs, other_like=other_like, comp_obs=comp_obs, comp_like=comp_like,
                             obs=other_obs + comp_obs, like=other_like + comp_like,
                             P_le_like=float(poisson.cdf(other_obs + comp_obs, other_like + comp_like)))
sf = N.TOT['starfree']
SF = dict(obs=int(sf[0]), exp=float(sf[1]), pk_obs=int(sf[2]), pk_exp=float(sf[3]), windows=N.L14['n_windows']['starfree'],
          ebs=N.L14['n_ebs']['starfree'])
SFW = N.SFW
SF['windows_7m'] = sum(1 for w in SFW if w['arr'] == '7m')
SF['windows_12m'] = sum(1 for w in SFW if w['arr'] == '12m')
SF['ebs_7m'] = len({w['eb'] for w in SFW if w['arr'] == '7m'})
SF['ebs_12m'] = len({w['eb'] for w in SFW if w['arr'] == '12m'})
chk = [(f5['found'], 32), (p55['found'], 6), (tail['K'], 28), (CTLC['5.00']['obs'], 13), (SF['obs'], 3), (SF['pk_obs'], 1)]
chkf = [(f5['exp'], 30.271), (f5['P'], 0.403), (p55['exp'], 2.934), (CTLC['5.00']['like'], 17.5), (SF['exp'], 3.0), (SF['pk_exp'], 0.4)]
bad = [c for c in chk if c[0] != c[1]] + [c for c in chkf if abs(c[0] - c[1]) > (0.05 if c[1] in (17.5, 3.0, 0.4) else 0.005)]
print('N52-0: v4.51 reproduction: counts %s; values %s; mismatches %s' % (chk, [(round(a, 4), b) for a, b in chkf], bad))
assert not bad, 'v4.51 numbers not reproduced -> STOP (URGENT)'
REC['n52_0'] = dict(feat=dict(f5), peak=dict(p55), tail=dict(tail), controls=CTLC, starfree=SF)
print('CTL rows: other obs %d vs %.2f (peaks %d vs %.2f); comparison stars %d vs %.2f (peaks %d vs %.2f); both %d vs %.2f P(<=) %.3f; '
      'star-free %d vs %.2f (peaks %d vs %.2f), %d windows (%d 7 m, %d 12 m) in %d observations'
      % (CTLC['5.00']['other_obs'], CTLC['5.00']['other_like'], CTLC['5.50']['other_obs'], CTLC['5.50']['other_like'],
         CTLC['5.00']['comp_obs'], CTLC['5.00']['comp_like'], CTLC['5.50']['comp_obs'], CTLC['5.50']['comp_like'],
         CTLC['5.00']['obs'], CTLC['5.00']['like'], CTLC['5.00']['P_le_like'], SF['obs'], SF['exp'], SF['pk_obs'], SF['pk_exp'],
         SF['windows'], SF['windows_7m'], SF['windows_12m'], SF['ebs']))

Q1 = {}
for mk in ('pre', 'full'):
    for th in (5.0, 5.5):
        t_ = N.TAB['sub|%s|%.2f' % (mk, th)]
        Q1['%s|%.2f' % (mk, th)] = dict(found=t_['found'], exp=t_['exp'], P=t_['P'], alt_exp=float(sum(L.wrate(w, th, mk, 'A') for w in N.SUB)))
    c, _ = N.survey_counts('sub', 5.5, mk)
    Q1['%s|tailK' % mk] = int((c >= Q1['%s|5.50' % mk]['found']).sum())
    print('Q1 %s list (287 windows): features %d vs %.2f P %.3f (all-positions %.2f); strongest %d vs %.2f P %.3f (all-positions %.2f); '
          'blank-sky surveys with >= that many strongest %d of 512' % (mk, Q1[mk + '|5.00']['found'], Q1[mk + '|5.00']['exp'],
          Q1[mk + '|5.00']['P'], Q1[mk + '|5.00']['alt_exp'], Q1[mk + '|5.50']['found'], Q1[mk + '|5.50']['exp'], Q1[mk + '|5.50']['P'],
          Q1[mk + '|5.50']['alt_exp'], Q1[mk + '|tailK']))
REC['q1'] = Q1

# ================================================================ ESTIM
# (a) the star's reading under both noise estimates (same extraction): identical unless a blank-sky position lies within a beam
same, diffw = 0, []
for w in N.LOB:
    d = json.load(open(os.path.join(NC.LOBO, NC.ST['windows'][L._SI[w['key']]]['lobo_file'])))
    dT = d['max_lobo'][0][0] - d['max_rec'][0][0]
    if d['n_excl'][0] == 0 and abs(dT) < 1e-6:
        same += 1
    else:
        diffw.append(dict(star=w['star'], eb=w['eb'], lo=w['lo'], n_excl=d['n_excl'][0], dT=dT, in_sub=w['k'] in N.INSUB))
# (b) raw blank-sky rates (off-line, T>=5 / 5.5) in the 287 windows, both estimates, and the simulated factors
raw = {}
for th in (5.0, 5.5):
    raw['%.2f' % th] = dict(
        lobo=float(sum(((w['T'] >= th) & ~w['veto']['pre']).mean() for w in N.SUB)),
        rec=float(sum(((w['Trec'] >= th) & ~w['veto_rec']['pre']).mean() for w in N.SUB)),
        adopted=float(sum(L.wrate(w, th, 'pre', 'B') for w in N.SUB)),
        alternative=float(sum(L.wrate(w, th, 'pre', 'A') for w in N.SUB)),
        alt_P=N.NR['sub|%.2f' % th]['rows']['A']['P'],
        sims={a: {k: (L.KIN['nsim'][a]['%.2f' % th][k]['point'] if isinstance(L.KIN['nsim'][a]['%.2f' % th][k], dict)
                      else L.KIN['nsim'][a]['%.2f' % th][k]) for k in ('R_record', 'R_lobo', 'rate_ctrl_record', 'rate_ctrl_lobo', 'rate_star')}
              for a in ('7m', '12m')})
# (c) the 99 windows: star readings of the current (final, apparent-position) extraction vs the earlier record extraction
MF = {x['key']: x for x in json.load(open('<work>/SETI/review_r50/results/X/mf_extract.json'))}
NOCHK = {w['k'] for w in N.NOCH}
o99 = {}
for th in (5.0, 5.5):
    cur = sum(1 for k, o in L.OBSW.items() if o['T'] >= th - 1e-9 and k in NOCHK)
    old = 0
    for w in N.NOCH:
        x = MF[w['key']]
        off = not bool(NC.vetoed(np.array([x['star_max_f']]), w['vb'], w['vs'], 'pre')[0])
        old += int(off and x['star_max'] >= th)
    o99['%.2f' % th] = dict(current=cur, earlier=old,
                            exp_old_raw=float(sum((w['vrec_'] >= th).mean() * (1 - w['cov']['pre']) for w in N.NOCH)),
                            exp_adopted_converted=float(sum(L.wrate(w, th, 'pre', 'B', 'sib') for w in N.NOCH)))
o99['kinds'] = dict(collections.Counter('%s|%s' % (w['adkind'], w['array']) for w in N.NOCH))
hd = [(k, o) for k, o in L.OBSW.items() if k in NOCHK]
o99['current_features'] = [dict(star=o['star'], T=o['T'], eb=k[0]) for k, o in hd]
o99['earlier_reading_at_HD172555'] = [MF[w['key']]['star_max'] for w in N.NOCH if w['k'] == hd[0][0]][0] if hd else None
# (d) extraction-to-extraction agreement on the 287 windows: earlier record survey (anycell_r36) vs current star reading
AC = json.load(open(os.path.join(NC.CHAIN, 'r36inputs/anycell_r36.json')))['windows']
pairs = []
for w in N.SUB:
    c = [a for a in AC if a['eb'] == w['eb'] and abs(min(a['lo'], a['hi']) - w['lo']) < 0.01 and NC.norm(a['star']) == NC.norm(w['star'])]
    if c:
        pairs.append((w['star_T'], c[0]['star_peak']))
pairs = np.array(pairs)
ext = dict(n=len(pairs), cur_ge5=int((pairs[:, 0] >= 5).sum()), old_ge5=int((pairs[:, 1] >= 5).sum()),
           both_ge5=int(((pairs[:, 0] >= 5) & (pairs[:, 1] >= 5)).sum()), corr=float(np.corrcoef(pairs.T)[0, 1]),
           rms=float(np.std(pairs[:, 0] - pairs[:, 1])))
REC['estim'] = dict(star_same=same, star_n=len(N.LOB), star_diff=diffw, raw=raw, w99=o99, extraction_287=ext)
print('ESTIM (a) star reading identical under both estimates in %d of %d windows; differs in %s' % (same, len(N.LOB),
      [(d_['star'], d_['eb'], d_['n_excl'], round(d_['dT'], 3), d_['in_sub']) for d_ in diffw]))
for th in ('5.00', '5.50'):
    r = raw[th]
    print('ESTIM (b) T>=%s 287 windows: raw blank-sky expectation leave-one-beam-out %.2f, all-positions %.2f; corrected adopted %.2f, '
          'alternative %.2f (P %.3f); sims %s' % (th, r['lobo'], r['rec'], r['adopted'], r['alternative'], r['alt_P'],
                                                 {a: {k: round(v, 3) for k, v in s.items()} for a, s in r['sims'].items()}))
print('ESTIM (c) 99 windows %s: T>=5 off-line current %d (%s), earlier record extraction %d (raw all-positions exp %.2f); adopted '
      'converted exp %.2f; earlier reading at HD 172555 %.2f; T>=5.5 current %d earlier %d'
      % (o99['kinds'], o99['5.00']['current'], o99['current_features'], o99['5.00']['earlier'], o99['5.00']['exp_old_raw'],
         o99['5.00']['exp_adopted_converted'], o99['earlier_reading_at_HD172555'] or -1, o99['5.50']['current'], o99['5.50']['earlier']))
print('ESTIM (d) 287 windows, earlier record survey vs current star reading: %s' % ext)

# ================================================================ RULE completeness (all 405 windows incl. the line-emission windows)
E1 = L.EXC['E1']
seven = {(k[0], round(o['f'], 3)) for k, o in L.OBSW.items() if o['T'] >= 5.5 - 1e-9}
miss55, off6, n_off5 = [], [], 0
for w in N.LOB:                         # 302 windows with the star's full channel list (every channel with T >= 4)
    d = json.load(open(os.path.join(NC.LOBO, NC.ST['windows'][L._SI[w['key']]]['lobo_file'])))
    sp = d['sp_lobo'][0]
    if not sp:
        continue
    ch = np.array([s[0] for s in sp], int)
    T = np.array([s[1] for s in sp], float)
    brk = np.where(np.diff(ch) > 1)[0] + 1
    for g in np.split(np.arange(ch.size), brk):
        j = g[np.argmax(T[g])]
        if T[j] < 5.0:
            continue
        fj = float(NC.chanfreq(d, ch[j]))
        on = bool(NC.vetoed(np.array([fj]), w['vb'], w['vs'], 'pre')[0])
        if on:
            continue
        n_off5 += 1
        if T[j] >= 5.5 - 1e-9 and not any(e == w['eb'] and abs(f_ - fj) < 0.01 for e, f_ in seven):
            miss55.append(dict(star=w['star'], eb=w['eb'], f=fj, T=float(T[j]), line_window=w['key'] in E1))
        if T[j] >= 6.0:
            off6.append(dict(star=w['star'], eb=w['eb'], f=fj, T=float(T[j]), line_window=w['key'] in E1))
CF = list(csv.DictReader(open(NC.R47 + '/results/N/base46/cand_fap_r46.csv')))
cf_off55 = [r for r in CF if float(r['T']) >= 5.5]
cf_notmain = [r for r in CF if r['in_main'] != 'True']
mf_hi = []
for w in N.W:                           # the 103 windows without full lists: earlier record feature lists (all tracks T >= ~4.5)
    if w['T'] is not None or w['key'] not in MF:
        continue
    for t_, ch_, f_, dr_, n_ in MF[w['key']]['feats']:
        if t_ >= 5.5 and not bool(NC.vetoed(np.array([f_]), w['vb'], w['vs'], 'pre')[0]):
            mf_hi.append(dict(star=w['star'], eb=w['eb'], f=f_, T=t_, line_window=w['key'] in E1))
REC['rule'] = dict(windows_full_lists=len(N.LOB), windows_line_emission=len(E1), off5_groups_302=n_off5, uncounted_ge55=miss55,
                   off_ge6=off6, list_ge55=len(cf_off55), list_second=len(cf_notmain), earlier_lists_ge55_99=mf_hi)
print('RULE: %d windows with full star lists (%d line-emission windows in all): off-line groups T>=5 %d; uncounted off-line T>=5.5: %s; '
      'off-line T>=6: %s | current list: %d at T>=5.5 (all counted), %d second-strongest T>=5 rows | earlier lists (103 windows) off-line '
      'T>=5.5: %s' % (len(N.LOB), len(E1), n_off5, miss55, off6, len(cf_off55), len(cf_notmain), mf_hi))
if miss55:
    print('RULE URGENT: uncounted off-line T>=5.5 tracks exist')

# ================================================================ ALL386 (after X: go / fallback)
A386 = None
# ---------------------------------------------------------------- DUP (correction found in r52): TWA 3A appears under two catalogue
# entries (696000 / [576064]) in the same two windows of A002_Xd3607d_X6487; same star, same reading -> each window counted twice since r46.
DUPNAMES = {'twa3a576064'}
CNTD = [w for w in N.CNT if NC.norm(w['star']) not in DUPNAMES]
SUBD = [w for w in CNTD if w['T'] is not None]
dd = {}
for th in (5.0, 5.5):
    ps = [L.wrate(w, th, 'pre', 'B') for w in SUBD]
    ei = [L.EBI[w['eb']] for w in SUBD]
    o = sum(1 for k, o_ in L.OBSW.items() if o_['T'] >= th - 1e-9 and k in N.INSUB)
    dd['%.2f' % th] = dict(n=len(SUBD), exp=float(sum(ps)), found=o, P=L.pb_tail(ps, ei, o))
REC['dup'] = dict(removed=len(N.CNT) - len(CNTD), counted_windows=len(CNTD), sub_dedup=dd)
print('DUP: %d duplicate windows removed (TWA 3A [576064]); counted %d; 287 -> %d windows: features %d vs %.2f P %.3f; strongest %d vs %.2f P %.3f'
      % (len(N.CNT) - len(CNTD), len(CNTD), len(SUBD), dd['5.00']['found'], dd['5.00']['exp'], dd['5.00']['P'], dd['5.50']['found'],
         dd['5.50']['exp'], dd['5.50']['P']))
NL = list(csv.DictReader(open('<work>/SETI/review_r48/results/V/nearline_v48.csv')))


def star_any(w):
    """strongest feature at the star at any frequency (current reading), for T>=5 purposes: full-list windows from the star's own
    reading; the others from the counted off-line list plus the line features of that window (nearline table)."""
    if w['T'] is not None:
        return float(w['star_T'])
    v = [o['T'] for k, o in L.OBSW.items() if k == w['k']]
    for r in NL:
        f = L.REST[r['line']]
        if r['eb'] == w['eb'] and w['lo'] - 0.15 <= f <= w['hi'] + 0.15:
            v.append(float(r['T']))
    return max(v) if v else float('nan')


def star_any_f(w):
    if w['T'] is not None:
        return float(w['star_f'])
    best, fb = -1.0, float('nan')
    for k, o in L.OBSW.items():
        if k == w['k'] and o['T'] > best:
            best, fb = o['T'], o['f']
    for r in NL:
        f = L.REST[r['line']]
        if r['eb'] == w['eb'] and w['lo'] - 0.15 <= f <= w['hi'] + 0.15 and float(r['T']) > best:
            best, fb = float(r['T']), f * (1 - float(r['v_lsr_kms']) / 299792.458)
    return fb


if MODE == 'fallback':
    # pre-registered N52-ALL386 FALLBACK: no line test on either side, leave-one-beam-out blank sky (vad) / R_lobo, same P machinery
    # consistency check on the 287 windows: star_T >= 5 = counted off-line features + line features (T >= 5) of those windows
    sub_any = sum(1 for w in N.SUB if w['star_T'] >= 5)
    sub_lst = sum(1 for k, o in L.OBSW.items() if k in N.INSUB and o['T'] >= 5) + \
        sum(1 for w in N.SUB for r in NL if r['eb'] == w['eb'] and w['lo'] - 0.15 <= L.REST[r['line']] <= w['hi'] + 0.15 and float(r['T']) >= 5)
    print('ALL386 check (287 windows): star readings T>=5 at any frequency %d; counted off-line + line features %d' % (sub_any, sub_lst))
    assert sub_any == sub_lst
    A386 = {}
    rows = []
    for th in (5.0, 5.5):
        ps, ei, obs_, who = [], [], 0, []
        for w in CNTD:
            p = min(1.0, float((w['vad'] >= th).mean()) / L.R(w['array'], th, 'R_lobo'))
            ps.append(p)
            ei.append(L.EBI[w['eb']])
            sa = star_any(w)
            if sa >= th - 1e-9:
                obs_ += 1
                fs = star_any_f(w)
                who.append(dict(star=w['star'], eb=w['eb'], lo=round(w['lo'], 3), T=round(sa, 3), f=fs,
                                on_common=bool(NC.vetoed(np.array([fs]), w['vb'], w['vs'], 'pre')[0]),
                                on_longer=bool(NC.vetoed(np.array([fs]), w['vb'], w['vs'], 'full')[0])))
        part = {}
        for lab, sel in (('287', lambda w: w['T'] is not None), ('99', lambda w: w['T'] is None)):
            pp = [p for p, w in zip(ps, CNTD) if sel(w)]
            part[lab] = dict(n=len(pp), exp=float(sum(pp)), found=sum(1 for w in CNTD if sel(w) and star_any(w) >= th - 1e-9))
        d_ = L.CNTEB @ np.bincount(ei, weights=ps, minlength=len(L.EBS))
        A386['%.2f' % th] = dict(found=obs_, exp=float(sum(ps)), P=L.pb_tail(ps, ei, obs_), n_windows=len(ps), parts=part,
                                 lo=float(np.percentile(d_, 2.5)), hi=float(np.percentile(d_, 97.5)), who=who)
    SCW = [w for w in CNTD if w['adkind'] == 'scaled']
    A386['scaled'] = {('%.2f' % th): dict(n=len(SCW), found=sum(1 for w in SCW if star_any(w) >= th - 1e-9),
                                          exp=float(sum(min(1.0, float((w['vad'] >= th).mean()) / L.R(w['array'], th, 'R_lobo')) for w in SCW)))
                      for th in (5.0, 5.5)}
    for th in ('5.00', '5.50'):
        x_ = A386['scaled'][th]
        x_['P_le'] = float(poisson.cdf(x_['found'], x_['exp']))
    print('ALL386 carried-over windows: %s' % A386['scaled'])
    # tail: 512 blank-sky surveys over all 386 windows, no line test (vad per position)
    c55 = np.zeros(512, int)
    c5 = np.zeros(512, int)
    for w in CNTD:
        c55 += (w['vad'] >= 5.5)
        c5 += (w['vad'] >= 5.0)
    A386['tailK'] = int((c55 >= A386['5.50']['found']).sum())
    A386['tail_mean'] = float(c55.mean())
    A386['tail_mean5'] = float(c5.mean())
    A386['kinds99'] = dict(collections.Counter(w['adkind'] for w in N.NOCH))
    print('ALL386 FALLBACK (no line test either side): features %d vs %.2f (%.1f-%.1f) P %.3f; strongest %d vs %.2f (%.1f-%.1f) P %.3f; '
          'blank-sky surveys >= %d strongest: %d of 512 (mean %.2f); parts %s / %s'
          % (A386['5.00']['found'], A386['5.00']['exp'], A386['5.00']['lo'], A386['5.00']['hi'], A386['5.00']['P'], A386['5.50']['found'],
             A386['5.50']['exp'], A386['5.50']['lo'], A386['5.50']['hi'], A386['5.50']['P'], A386['5.50']['found'], A386['tailK'],
             A386['tail_mean'], A386['5.00']['parts'], A386['5.50']['parts']))
    for x in A386['5.50']['who']:
        print('ALL386 strongest at the star: %(star)s %(eb)s window %(lo).3f T %(T).2f f %(f).4f GHz on common lines %(on_common)s, on longer list %(on_longer)s' % x)
    A386['strongest_on_longer'] = sum(x['on_longer'] for x in A386['5.50']['who'])
    # POSTHOC variant U (one rule for every row): leave out every window whose strongest feature at the star lies on a line of the
    # longer list with T >= 5 (= the 19 line-emission windows + the windows of the 5 weaker CO features at the star = Table 2's 24)
    def line_window(w):
        sa = star_any(w)
        return sa >= 5 and bool(NC.vetoed(np.array([star_any_f(w)]), w['vb'], w['vs'], 'full')[0])
    CNTU = [w for w in CNTD if not line_window(w)]
    U = {}
    for th in (5.0, 5.5):
        ps = [min(1.0, float((w['vad'] >= th).mean()) / L.R(w['array'], th, 'R_lobo')) for w in CNTU]
        ei = [L.EBI[w['eb']] for w in CNTU]
        o = sum(1 for w in CNTU if star_any(w) >= th - 1e-9)
        U['%.2f' % th] = dict(n=len(CNTU), found=o, exp=float(sum(ps)), P=L.pb_tail(ps, ei, o),
                              dropped=[(w['star'], w['eb'], round(star_any(w), 2)) for w in CNTD if line_window(w)])
    c55 = np.zeros(512, int)
    for w in CNTU:
        c55 += (w['vad'] >= 5.5)
    U['tailK'] = int((c55 >= U['5.50']['found']).sum())
    A386['variant_U'] = U
    print('ALL386 POSTHOC U (windows with a line at the star left out, %d windows): features %d vs %.2f P %.3f; strongest %d vs %.2f P %.3f; '
          'K %d of 512; dropped %s' % (U['5.00']['n'], U['5.00']['found'], U['5.00']['exp'], U['5.00']['P'], U['5.50']['found'],
                                       U['5.50']['exp'], U['5.50']['P'], U['tailK'], U['5.00']['dropped']))
    # N52-TWA: same machinery, the two TWA 3A disc-line windows left out
    TWAK = {('A002_Xd3607d_X6487', 230.428), ('A002_Xd40be0_X749c', 230.431)}
    CNTT = [w for w in CNTD if (w['eb'], round(w['lo'], 3)) not in TWAK]
    assert len(CNTD) - len(CNTT) == 2
    TW = {}
    for th in (5.0, 5.5):
        ps = [min(1.0, float((w['vad'] >= th).mean()) / L.R(w['array'], th, 'R_lobo')) for w in CNTT]
        ei = [L.EBI[w['eb']] for w in CNTT]
        o = sum(1 for w in CNTT if star_any(w) >= th - 1e-9)
        TW['%.2f' % th] = dict(n=len(CNTT), found=o, exp=float(sum(ps)), P=L.pb_tail(ps, ei, o))
    c55 = np.zeros(512, int)
    for w in CNTT:
        c55 += (w['vad'] >= 5.5)
    TW['K'] = int((c55 >= TW['5.50']['found']).sum())
    A386['notwa'] = TW
    # N52-GAS: the stated exclusion test (zero-drift line T0 >= 5 anywhere in the window, or a TWA 3A window) — hyd gas_hyd.py output
    import gzip
    GAS = json.load(gzip.open(OUT + '/gas_out_n52.json.gz'))
    gas_hit = {x['key'] for x in GAS if x.get('T0max_line', -9) >= 5.0}
    assert all(x['status'] == 'ok' for x in GAS) and len(GAS) == len(N.W)
    out_gas = {w['key'] for w in N.W if w['key'] in gas_hit or 'twa3a' in NC.norm(w['star'])}
    kept_gas = [w for w in CNTD if w['key'] not in out_gas]
    assert gas_hit == L.EXC['E1']
    GS = {}
    for th in (5.0, 5.5):
        ps = [min(1.0, float((w['vad'] >= th).mean()) / L.R(w['array'], th, 'R_lobo')) for w in kept_gas]
        ei = [L.EBI[w['eb']] for w in kept_gas]
        o = sum(1 for w in kept_gas if star_any(w) >= th - 1e-9)
        GS['%.2f' % th] = dict(n=len(kept_gas), found=o, exp=float(sum(ps)), P=L.pb_tail(ps, ei, o))
    c55g = np.zeros(512, int)
    for w in kept_gas:
        c55g += (w['vad'] >= 5.5)
    GS['K'] = int((c55g >= GS['5.50']['found']).sum())
    print('N52-GAS comparison (%d windows): features %d vs %.2f P %.3f; strongest %d vs %.2f P %.3f; K %d of 512 (one in %.1f); TWA 3A windows out: %s'
          % (GS['5.00']['n'], GS['5.00']['found'], GS['5.00']['exp'], GS['5.00']['P'], GS['5.50']['found'], GS['5.50']['exp'], GS['5.50']['P'],
             GS['K'], 512 / max(GS['K'], 1), sorted({(w['eb'], w['lo'], round(star_any(w), 2)) for w in CNTD if w['key'] in out_gas})))
    sc_g = [w for w in kept_gas if w['adkind'] == 'scaled']
    GASR = dict(n_hit=len(gas_hit), n_out_distinct=len({(w['eb'], round(w['lo'], 3)) for w in N.W if w['key'] in out_gas}),
                n_kept=len(kept_gas), scaled_n=len(sc_g),
                scaled_exp5=float(sum(min(1.0, float((w['vad'] >= 5).mean()) / L.R(w['array'], 5.0, 'R_lobo')) for w in sc_g)),
                scaled_exp55=float(sum(min(1.0, float((w['vad'] >= 5.5).mean()) / L.R(w['array'], 5.5, 'R_lobo')) for w in sc_g)),
                scaled_obs5=sum(1 for w in sc_g if star_any(w) >= 5), scaled_obs55=sum(1 for w in sc_g if star_any(w) >= 5.5),
                lupus=[(x['eb'], round(x.get('T0max_line', -1), 2), x.get('line'), round(x.get('dv_kms', 0), 1)) for x in GAS
                       if NC.norm(x['star']).startswith('almaj1537') and x.get('line', '').startswith('CO')],
                near_miss=[(x['star'], x['eb'], x.get('line'), round(x['T0max_line'], 2)) for x in GAS if 4.5 <= x.get('T0max_line', -9) < 5])
    # N52-OFF: effect of the one 12 m offset on the compared set; the windows that do not need it
    DOFF = float(NC.ST['DEFF']['12m'])
    OFF = dict(D=DOFF, rho_blind_12m=float(L.KIN['rho']['12m|point']))
    for lab, use_off in (('with', True), ('without', False)):
        r_ = {}
        for th in (5.0, 5.5):
            vv = [(w['vad'] if (use_off or w['adkind'] != 'scaled') else w['vrec_']) for w in kept_gas]
            ps = [min(1.0, float((v >= th).mean()) / L.R(w['array'], th, 'R_lobo')) for v, w in zip(vv, kept_gas)]
            ei = [L.EBI[w['eb']] for w in kept_gas]
            o = sum(1 for w in kept_gas if star_any(w) >= th - 1e-9)
            r_['%.2f' % th] = dict(found=o, exp=float(sum(ps)), P=L.pb_tail(ps, ei, o))
        c_ = np.zeros(512, int)
        for w in kept_gas:
            c_ += ((w['vad'] if (use_off or w['adkind'] != 'scaled') else w['vrec_']) >= 5.5)
        r_['K'] = int((c_ >= r_['5.50']['found']).sum())
        OFF[lab] = r_
    meas = [w for w in kept_gas if w['adkind'] != 'scaled']
    OFF['measured'] = {('%.2f' % th): dict(n=len(meas), found=sum(1 for w in meas if star_any(w) >= th - 1e-9),
                                           exp=float(sum(min(1.0, float((w['vad'] >= th).mean()) / L.R(w['array'], th, 'R_lobo')) for w in meas)))
                       for th in (5.0, 5.5)}
    for th in ('5.00', '5.50'):
        x_ = OFF['measured'][th]
        x_['P_ge'] = float(poisson.sf(x_['found'] - 1, x_['exp']))
    GASR['off'] = OFF
    print('N52-OFF: offset %.4f (blind 12 m ratio %.3f); with: %s; without: %s; measured windows: %s' % (DOFF, OFF['rho_blind_12m'],
          {k: v for k, v in OFF['with'].items()}, {k: v for k, v in OFF['without'].items()}, OFF['measured']))
    GASR['cmp'] = GS
    A386['gas'] = GASR
    print('N52-GAS: zero-drift line test hits %d windows (= the line-emission set: %s); + TWA 3A -> %d distinct windows out; kept %d; '
          'carried-over kept %d: features %d vs %.2f, strongest %d vs %.2f; Lupus CO windows %s; near misses %s'
          % (len(gas_hit), gas_hit == L.EXC['E1'], GASR['n_out_distinct'], len(kept_gas), len(sc_g), GASR['scaled_obs5'], GASR['scaled_exp5'],
             GASR['scaled_obs55'], GASR['scaled_exp55'], GASR['lupus'], GASR['near_miss']))

    print('N52-TWA (%d windows): features %d vs %.2f P %.3f; strongest %d vs %.2f P %.3f; K %d of 512 (one in %.1f)'
          % (TW['5.00']['n'], TW['5.00']['found'], TW['5.00']['exp'], TW['5.00']['P'], TW['5.50']['found'], TW['5.50']['exp'],
             TW['5.50']['P'], TW['K'], 512 / max(TW['K'], 1)))
    CT0 = json.load(open(NC.R47 + '/results/N/ctrlstars_n47.json'))
    okc = [r for r in CT0['rows'] if r['status'] == 'ok' and r['cls'] == 'A']
    larg = {}
    for o in CT0['obs']:
        if o['cls'] != 'A':
            continue
        k_ = (o['eb'], o['win'])
        if k_ not in larg or o['T'] > larg[k_]['T']:
            larg[k_] = o
    NLT = {}
    for th in (5.0, 5.5):
        rat = {}
        for arr in ('7m', '12m'):
            ws = [w for w in SUBD if w['array'] == arr]
            rat[arr] = sum(min(1.0, float((w['vrec_'] >= th).mean()) / L.R(arr, th, 'R_record')) for w in ws) / \
                sum(min(1.0, float((w['vad'] >= th).mean()) / L.R(arr, th, 'R_lobo')) for w in ws)
        oo = sum(1 for r in N.OWR if float(r['star_max']) >= th)
        oe = sum(min(1.0, float(r['ctrl_frac_%.2f' % th]) / L.R(r['array'], th, 'R_record')) / rat[r['array']] for r in N.OWR)
        co = sum(1 for o in larg.values() if o['T'] >= th)
        ce = sum(min(1.0, r['p']['%.2f' % th] / L.R(r['array'], th, 'R_record')) / rat[r['array']] for r in okc)
        so = sum(min(1, int(w['pc_n_ge%s' % ('5' if th == 5.0 else '5.5')])) for w in N.SFW)
        se_raw = sum(w['ctrl_n_ge%s' % ('5' if th == 5.0 else '5.5')] / w['ctrl_n_pos'] for w in N.SFW)
        se = sum(min(1.0, w['ctrl_n_ge%s' % ('5' if th == 5.0 else '5.5')] / w['ctrl_n_pos'] / L.R(w['arr'], th, 'R_lobo')) for w in N.SFW)
        # POSTHOC variant: leave out control windows with line emission at the star (strongest feature on a line, T >= 5), as the
        # line-emission windows are left out for the stars
        owx = [r for r in N.OWR if not (float(r['star_max']) >= 5 and r['star_max_line_full'])]
        lw = {k_ for k_, o in larg.items() if o['on_short'] and o['T'] >= 5}
        okx = [r for r in okc if (r['eb'], r['lo']) not in {(a, b) for a, b in lw} and not any(r['eb'] == a and abs(r['lo'] - b) < 1e-6 for a, b in lw)]
        oox = sum(1 for r in owx if float(r['star_max']) >= th)
        oex = sum(min(1.0, float(r['ctrl_frac_%.2f' % th]) / L.R(r['array'], th, 'R_record')) / rat[r['array']] for r in owx)
        cox = sum(1 for k_, o in larg.items() if o['T'] >= th and k_ not in lw)
        cex = sum(min(1.0, r['p']['%.2f' % th] / L.R(r['array'], th, 'R_record')) / rat[r['array']] for r in okx)
        NLT['%.2f' % th] = dict(ratio=rat, other=(oo, oe, len(N.OWR)), comparison=(co, ce, len(okc)), starfree=(so, se, se_raw, len(N.SFW)),
                                other_noemis=(oox, oex, len(owx)), comparison_noemis=(cox, cex, len(okx)))
    # N52-CTL2: stated test (zero-drift line T0 >= 5 anywhere in the window) on each control window; comparison row = fine windows only
    import gzip as _gz
    CG = json.load(_gz.open(OUT + '/ctl_out_n52.json.gz'))
    CIN = {w['key']: w for w in json.load(open(HERE + '/gas/ctl_in.json'))['windows']}
    hit = {x['key'] for x in CG if x.get('T0max_line', -9) >= 5.0}
    noprod = [x['key'] for x in CG if x['status'] != 'ok']
    C2 = dict(hits=sorted(hit), noproduct=len(noprod))
    for th in (5.0, 5.5):
        rat = NLT['%.2f' % th]['ratio']
        ow2 = [r for r in N.OWR if 'other|%s|%.4f' % (r['eb'], min(float(r['nu_lo']), float(r['nu_hi']))) not in hit]
        o_o = sum(1 for r in ow2 if float(r['star_max']) >= th)
        o_e = sum(min(1.0, float(r['ctrl_frac_%.2f' % th]) / L.R(r['array'], th, 'R_record')) / rat[r['array']] for r in ow2)
        fine_keys = {k for k, w in CIN.items() if w['set'] == 'comparison'}
        ok2 = [r for r in okc if 'comp|%s|%.4f' % (r['eb'], r['lo']) in fine_keys and 'comp|%s|%.4f' % (r['eb'], r['lo']) not in hit]
        okk = {(r['eb'], r['lo']) for r in ok2}
        c_o = sum(1 for k_, o in larg.items() if o['T'] >= th and any(k_[0] == a and abs(k_[1] - b) < 1e-6 for a, b in okk))
        c_e = sum(min(1.0, r['p']['%.2f' % th] / L.R(r['array'], th, 'R_record')) / rat[r['array']] for r in ok2)
        C2['%.2f' % th] = dict(other=(o_o, o_e, len(ow2)), comparison=(c_o, c_e, len(ok2)), starfree=NLT['%.2f' % th]['starfree'])
        print('N52-CTL2 T>=%.2f: other observations %d vs %.2f (%d windows) | comparison stars (fine) %d vs %.2f (%d) | no nearby star %d vs %.2f (%d; no products on hyd -> record status)'
              % (th, o_o, o_e, len(ow2), c_o, c_e, len(ok2), NLT['%.2f' % th]['starfree'][0], NLT['%.2f' % th]['starfree'][1], NLT['%.2f' % th]['starfree'][3]))
    print('N52-CTL2 windows left out by the stated test: %s; star-free windows without product: %d' % (C2['hits'], len(noprod)))
    A386['ctl2'] = C2
    A386['table_noline'] = NLT
    for th in ('5.00', '5.50'):
        t_ = NLT[th]
        print('TABLE no line test T>=%s: stars %d vs %.2f | other observations %d vs %.2f (%d windows) | comparison stars %d vs %.2f (%d) | '
              'no nearby star %d vs %.2f (raw %.2f; %d) | array ratios all-positions/adopted %s'
              % (th, A386[th]['found'], A386[th]['exp'], t_['other'][0], t_['other'][1], t_['other'][2], t_['comparison'][0],
                 t_['comparison'][1], t_['comparison'][2], t_['starfree'][0], t_['starfree'][1], t_['starfree'][2], t_['starfree'][3],
                 {a: round(v, 3) for a, v in t_['ratio'].items()}))
        print('TABLE (POSTHOC, control windows with line emission at the star left out) T>=%s: other observations %d vs %.2f (%d windows) | '
              'comparison stars %d vs %.2f (%d)' % (th, t_['other_noemis'][0], t_['other_noemis'][1], t_['other_noemis'][2],
                                                    t_['comparison_noemis'][0], t_['comparison_noemis'][1], t_['comparison_noemis'][2]))
    for th in ('5.00', '5.50'):
        a_ = A386[th]
        a_['P_at_lo'] = float(poisson.sf(a_['found'] - 1, a_['lo']))
        a_['P_at_hi'] = float(poisson.sf(a_['found'] - 1, a_['hi']))
        print('ALL386 T>=%s P %.3f; Poisson P at the expectation range ends %.3f-%.3f' % (th, a_['P'], a_['P_at_hi'], a_['P_at_lo']))
    with open(os.path.join(OUT, 'perwindow_all386_n52.csv'), 'w', newline='') as fh:
        wr = csv.writer(fh)
        wr.writerow(['eb', 'lo', 'hi', 'star', 'array', 'blank_sky_kind', 'star_T_any', 'frac_ge5', 'frac_ge55', 'R_lobo_5', 'R_lobo_55'])
        for w in CNTD:
            wr.writerow([w['eb'], '%.3f' % w['lo'], '%.3f' % w['hi'], w['star'], w['array'], w['adkind'], '%.4f' % star_any(w),
                         '%.6f' % (w['vad'] >= 5).mean(), '%.6f' % (w['vad'] >= 5.5).mean(), '%.6f' % L.R(w['array'], 5.0, 'R_lobo'),
                         '%.6f' % L.R(w['array'], 5.5, 'R_lobo')])
elif MODE == 'go':
    raise SystemExit('ALL386 go mode: wire X52 file format first (N52_XFILE)')
REC['all386'] = A386

# ================================================================ export + JSON
json.dump(REC, open(os.path.join(OUT, 'n_r52.json'), 'w'), indent=1, default=float)

# ================================================================ macros (\Qn, letters only)
M = collections.OrderedDict()
WORD = {0: 'none', 1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten',
        11: 'eleven', 12: 'twelve', 13: 'thirteen', 18: 'eighteen'}


def m(name, val, meaning, source='n_r52.py'):
    assert name.startswith('Qn') and name.isalpha(), name
    assert name not in M, name
    M[name] = dict(value=val, meaning=meaning, source=source)


m('QnFeatObs', '%d' % f5['found'], 'features (T>=5) at the stars away from the main lines (287 windows; v4.51 sample)')
m('QnFeatExp', '%.1f' % f5['exp'], 'expected from blank sky, adopted noise estimate (287 windows)')
m('QnFeatP', '%.2f' % f5['P'], 'chance of as many or more (287 windows)')
m('QnPeakObs', '%d' % p55['found'], 'strongest features (T>=5.5) at the stars (287 windows)')
m('QnPeakExp', '%.1f' % p55['exp'], 'expected strongest features (287 windows)')
m('QnTailK', '%d' % tail['K'], 'blank-sky surveys (of 512) with at least as many strongest features (287 windows)')
m('QnTailN', '512', 'number of blank-sky surveys')
m('QnAltFeatExp', '%.1f' % raw['5.00']['alternative'], 'features expected with the all-positions noise estimate (287 windows)')
m('QnAltPeakExp', '%.1f' % raw['5.50']['alternative'], 'strongest features expected with the all-positions noise estimate (287 windows)')
m('QnRawLoboFrac', '%.2f' % (raw['5.00']['rec'] / raw['5.00']['lobo']),
  'raw blank-sky features, all-positions / leave-one-beam-out estimate (287 windows, T>=5): including neighbours lowers the raw count')
m('QnStarSame', '%d' % same, 'windows (of those with both readings) where the star reading is identical under both noise estimates')
m('QnStarN', '%d' % len(N.LOB), 'windows with both readings stored')
m('QnOutCur', '%d' % o99['5.00']['current'], '99 windows: off-line features at the star in the final extraction')
m('QnOutOld', '%d' % o99['5.00']['earlier'], '99 windows: off-line features at the star in the earlier record extraction')
m('QnOutOldExp', '%.1f' % o99['5.00']['exp_old_raw'], '99 windows: blank-sky expectation of the earlier record extraction (raw)')
m('QnCtlOtherObs', '%d' % CTLC['5.00']['other_obs'], 'other observations of the same stars: features')
m('QnCtlOtherExp', '%.1f' % CTLC['5.00']['other_like'], 'other observations: expected features (like-for-like)')
m('QnCtlOtherPeakObs', '%d' % CTLC['5.50']['other_obs'], 'other observations: strongest features')
m('QnCtlOtherPeakExp', '%.1f' % CTLC['5.50']['other_like'], 'other observations: expected strongest features')
m('QnCtlCompObs', '%d' % CTLC['5.00']['comp_obs'], 'comparison stars: features')
m('QnCtlCompExp', '%.1f' % CTLC['5.00']['comp_like'], 'comparison stars: expected features (like-for-like)')
m('QnCtlCompPeakObs', '%d' % CTLC['5.50']['comp_obs'], 'comparison stars: strongest features')
m('QnCtlCompPeakExp', '%.1f' % CTLC['5.50']['comp_like'], 'comparison stars: expected strongest features')
m('QnCtlObs', '%d' % CTLC['5.00']['obs'], 'other observations + comparison stars: features')
m('QnCtlExp', '%.1f' % CTLC['5.00']['like'], 'other observations + comparison stars: expected features')
m('QnSfObs', '%d' % SF['obs'], 'fields without a nearby star: features at the phase centre')
m('QnSfExp', '%.1f' % SF['exp'], 'fields without a nearby star: expected features')
m('QnSfPeakObs', '%d' % SF['pk_obs'], 'fields without a nearby star: strongest features')
m('QnSfPeakExp', '%.1f' % SF['pk_exp'], 'fields without a nearby star: expected strongest features')
m('QnSfWin', '%d' % SF['windows'], 'fields without a nearby star: windows')
m('QnSfFields', '%d' % SF['ebs'], 'fields without a nearby star: observations (one per field)')
m('QnSfFieldsSeven', '%d' % SF['ebs_7m'], 'fields without a nearby star: 7 m observations')
m('QnSfFieldsTwelve', '%d' % SF['ebs_12m'], 'fields without a nearby star: 12 m observations')
m('QnRuleSixOff', '%d' % len(off6), 'off-line star tracks with T>=6 in any window with a full list')
m('QnRuleMissing', '%d' % len(miss55), 'off-line star tracks with T>=5.5 not among the seven')
if A386:
    m('QnAllWin', '%d' % A386['5.00']['n_windows'], 'all non-emission windows in the one comparison')
    m('QnAllFeatObs', '%d' % A386['5.00']['found'], 'features, all windows')
    m('QnAllFeatExp', '%.1f' % A386['5.00']['exp'], 'expected features, all windows')
    m('QnAllFeatP', '%.2f' % A386['5.00']['P'], 'chance of as many or more features, all windows')
    m('QnAllPeakObs', '%d' % A386['5.50']['found'], 'strongest features, all windows')
    m('QnAllPeakExp', '%.1f' % A386['5.50']['exp'], 'expected strongest features, all windows')
    m('QnAllPeakP', '%.2f' % A386['5.50']['P'], 'chance of as many or more strongest features, all windows')
    m('QnAllTailK', '%d' % A386['tailK'], 'blank-sky surveys (of 512) with at least as many strongest features, all windows')
    m('QnAllFeatLo', '%.1f' % A386['5.00']['lo'], 'expected features, all windows, low end (bootstrap over observations)')
    m('QnAllFeatHi', '%.1f' % A386['5.00']['hi'], 'expected features, all windows, high end')
    m('QnAllPeakLo', '%.1f' % A386['5.50']['lo'], 'expected strongest, all windows, low end')
    m('QnAllPeakHi', '%.1f' % A386['5.50']['hi'], 'expected strongest, all windows, high end')
    m('QnScaledWin', '%d' % A386['scaled']['5.00']['n'], 'windows whose blank-sky strengths are carried over from other 12 m windows')
    m('QnScaledObs', '%d' % A386['scaled']['5.00']['found'], 'features at the stars in those windows')
    m('QnScaledExp', '%.1f' % A386['scaled']['5.00']['exp'], 'features expected in those windows')
    TW = A386['notwa']
    m('QnNoTwaWin', '%d' % TW['5.00']['n'], 'windows without the two TWA 3A disc-line windows')
    m('QnNoTwaFeatObs', '%d' % TW['5.00']['found'], 'features, TWA 3A windows left out')
    m('QnNoTwaFeatExp', '%.1f' % TW['5.00']['exp'], 'expected features, TWA 3A windows left out')
    m('QnNoTwaFeatP', '%.2f' % TW['5.00']['P'], 'chance of as many or more features, TWA 3A windows left out')
    m('QnNoTwaPkObs', '%d' % TW['5.50']['found'], 'strongest features, TWA 3A windows left out')
    m('QnNoTwaPkExp', '%.1f' % TW['5.50']['exp'], 'expected strongest, TWA 3A windows left out')
    m('QnNoTwaPkP', '%.2f' % TW['5.50']['P'], 'chance of as many or more strongest, TWA 3A windows left out')
    m('QnNoTwaK', '%d' % TW['K'], 'blank-sky surveys (of 512) with at least as many strongest, TWA 3A windows left out')
    m('QnNoTwaOneIn', '%d' % round(512 / max(TW['K'], 1)), 'one in N blank-sky surveys, TWA 3A windows left out')
    G_ = A386['gas']
    m('QnGasOut', '%d' % G_['n_out_distinct'], 'distinct fine windows left out by the stated gas test (line T0>=5 at zero drift anywhere, or TWA 3A)')
    for k_, v_ in (('Win', '%d' % G_['cmp']['5.00']['n']), ('FeatObs', '%d' % G_['cmp']['5.00']['found']), ('FeatExp', '%.1f' % G_['cmp']['5.00']['exp']),
                   ('FeatP', '%.2f' % G_['cmp']['5.00']['P']), ('PkObs', '%d' % G_['cmp']['5.50']['found']), ('PkExp', '%.1f' % G_['cmp']['5.50']['exp']),
                   ('PkP', '%.2f' % G_['cmp']['5.50']['P']), ('K', '%d' % G_['cmp']['K']), ('OneIn', '%d' % round(512 / max(G_['cmp']['K'], 1)))):
        m('QnGas' + k_, v_, 'N52-GAS comparison (stated gas test): ' + k_)
    O_ = G_['off']
    m('QnOffShift', '%.3f' % O_['D'], 'the one 12 m offset added to the all-positions maxima of the carried-over windows')
    m('QnOffRatio', '%.2f' % O_['rho_blind_12m'], 'measured ratio of blank-sky positions at T>=5, adopted / all-positions, in the data-blind 12 m windows')
    _rb = json.load(open('<work>/SETI/review_r43/results/NULL/null_r43.json'))['lobo_rho']['blind|12m']['5.0']
    assert abs(_rb['point'] - O_['rho_blind_12m']) < 0.005
    m('QnOffRatioWin', '%d' % _rb['n_win'], 'data-blind 12 m windows behind that ratio')
    m('QnOffRatioObs', '%d' % _rb['n_eb'], 'observations (EBs) behind that ratio')
    m('QnOffNoFeatExp', '%.1f' % O_['without']['5.00']['exp'], 'expected features without the offset (compared set)')
    m('QnOffNoPkExp', '%.1f' % O_['without']['5.50']['exp'], 'expected strongest without the offset (compared set)')
    m('QnOffNoPkP', '%.2f' % O_['without']['5.50']['P'], 'chance of seven or more strongest without the offset')
    m('QnOffNoK', '%d' % O_['without']['K'], 'blank-sky surveys reaching seven without the offset')
    m('QnOffNoOneIn', '%d' % round(512 / max(O_['without']['K'], 1)), 'one in N without the offset')
    m('QnOffMeasWin', '%d' % O_['measured']['5.00']['n'], 'compared windows with measured adopted blank-sky maxima')
    m('QnOffMeasFeatObs', '%d' % O_['measured']['5.00']['found'], 'features in those windows')
    m('QnOffMeasFeatExp', '%.1f' % O_['measured']['5.00']['exp'], 'expected features in those windows')
    m('QnOffMeasPkObs', '%d' % O_['measured']['5.50']['found'], 'strongest in those windows')
    m('QnOffMeasPkExp', '%.1f' % O_['measured']['5.50']['exp'], 'expected strongest in those windows')
    m('QnOffMeasPkP', '%.2f' % O_['measured']['5.50']['P_ge'], 'chance of as many strongest in those windows (Poisson)')
    m('QnGasLineOut', '%d' % G_['n_hit'], 'windows with a molecular line at the star reaching T0>=5 at zero drift')
    m('QnGasScaledWin', '%d' % G_['scaled_n'], 'carried-over windows inside the compared set')
    m('QnGasScaledExp', '%.1f' % G_['scaled_exp5'], 'expected features in the carried-over windows of the compared set')
    m('QnGasScaledPkExp', '%.1f' % G_['scaled_exp55'], 'expected strongest in the carried-over windows of the compared set')
    m('QnGasScaledObs', '%d' % G_['scaled_obs5'], 'features at the stars in the carried-over windows of the compared set')
    m('QnGasLupusTzero', '%.1f' % [x[1] for x in G_['lupus'] if x[0] == 'A002_Xf8f6a9_X10359'][0], 'Lupus star, observation A002_Xf8f6a9_X10359: zero-drift CO(2-1) T0')
    m('QnScaledPkObs', '%d' % A386['scaled']['5.50']['found'], 'strongest features at the stars in the carried-over windows')
    m('QnScaledPkExp', '%.1f' % A386['scaled']['5.50']['exp'], 'strongest expected in the carried-over windows')
    m('QnAllPeakOnLine', '%d' % A386['strongest_on_longer'], 'strongest features at the stars lying on a line of the longer list')
    T5, T55 = A386['table_noline']['5.00'], A386['table_noline']['5.50']
    for nm, key in (('Other', 'other'), ('Comp', 'comparison'), ('OtherX', 'other_noemis'), ('CompX', 'comparison_noemis')):
        m('QnTab%sWin' % nm, '%d' % T5[key][2], 'counts table (no line test either side): %s windows' % key)
        m('QnTab%sObs' % nm, '%d' % T5[key][0], 'counts table: %s features' % key)
        m('QnTab%sExp' % nm, '%.1f' % T5[key][1], 'counts table: %s expected features' % key)
        m('QnTab%sPeakObs' % nm, '%d' % T55[key][0], 'counts table: %s strongest' % key)
        m('QnTab%sPeakExp' % nm, '%.1f' % T55[key][1], 'counts table: %s expected strongest' % key)
    C2_, C25 = A386['ctl2']['5.00'], A386['ctl2']['5.50']
    for nm, key in (('Other', 'other'), ('Comp', 'comparison')):
        m('QnCtlTwo%sWin' % nm, '%d' % C2_[key][2], 'counts table (stated test): %s windows' % key)
        m('QnCtlTwo%sObs' % nm, '%d' % C2_[key][0], 'counts table (stated test): %s features' % key)
        m('QnCtlTwo%sExp' % nm, '%.1f' % C2_[key][1], 'counts table (stated test): %s expected features' % key)
        m('QnCtlTwo%sPkObs' % nm, '%d' % C25[key][0], 'counts table (stated test): %s strongest' % key)
        m('QnCtlTwo%sPkExp' % nm, '%.1f' % C25[key][1], 'counts table (stated test): %s expected strongest' % key)
    m('QnCtlTwoOtherOut', '%d' % sum(1 for k in A386['ctl2']['hits'] if k.startswith('other')), 'other-observation windows left out by the stated test')
    m('QnCtlTwoCompOut', '%d' % sum(1 for k in A386['ctl2']['hits'] if k.startswith('comp')), 'comparison-star fine windows left out by the stated test')
    m('QnCtlTwoCompFine', '%d' % sum(1 for w in json.load(open(HERE + '/gas/ctl_in.json'))['windows'] if w['set'] == 'comparison'), 'comparison-star fine windows with a search product')
    m('QnTabSfObs', '%d' % T5['starfree'][0], 'counts table: fields without a nearby star, features')
    m('QnTabSfExp', '%.1f' % T5['starfree'][1], 'counts table: fields without a nearby star, expected features (same correction as the stars)')
    m('QnTabSfPeakObs', '%d' % T55['starfree'][0], 'counts table: fields without a nearby star, strongest')
    m('QnTabSfPeakExp', '%.1f' % T55['starfree'][1], 'counts table: fields without a nearby star, expected strongest')
T4W = json.load(open(os.path.join(NC.CHAIN, 't4_clean_r39.json')))['windows']
T4D = [x for x in T4W if NC.norm(x['star']) not in DUPNAMES]
DUPT1 = dict(fine_old=sum(x['cls'] == 'A' for x in T4W), fine=sum(x['cls'] == 'A' for x in T4D),
             coarse_old=sum(x['cls'] == 'B' for x in T4W), coarse=sum(x['cls'] == 'B' for x in T4D),
             stars_old=len({x['star'] for x in T4W}), stars=len({x['star'] for x in T4D}),
             systems_old=len({x['system'] for x in T4W}), systems=len({x['system'] for x in T4D}),
             ebs_old=len({x['eb'] for x in T4W}), ebs=len({x['eb'] for x in T4D}),
             sysA_old=len({x['system'] for x in T4W if x['cls'] == 'A'}), sysA=len({x['system'] for x in T4D if x['cls'] == 'A'}))
WL = list(csv.DictReader(open(os.path.join(NC.CHAIN, 'r2c4/window_limits.csv'))))
DUPT1['limit_rows_dup'] = sum(1 for r in WL if '576064' in json.dumps(r))
REC['dup_table1'] = DUPT1
print('DUP Table 1:', DUPT1)
m('QnWinFine', '%d' % DUPT1['fine'], 'fine-channel windows of the observations compared with blank sky (duplicate entry removed)')
m('QnWinCoarse', '%d' % DUPT1['coarse'], 'low-resolution windows of the observations compared with blank sky (duplicate removed)')
m('QnWinTotal', '%d' % (DUPT1['fine'] + DUPT1['coarse']), 'all spectral windows of the observations compared with blank sky')
m('QnStars', '%d' % DUPT1['stars'], 'stars in the observations compared with blank sky (duplicate removed)')
SELD = json.load(open(os.path.join(OUT, 'selfunc_rows_dedup_n52.json')))     # selfunc_dedup_n52.py (record selfunc_v411, duplicate removed)
m('QnSelStars', '%d' % SELD['n_searched_stars'], 'Fig. 2: stars with ALMA data (duplicate removed; was 90)')
m('QnSelColourStars', '%d' % [r for r in SELD['rows'] if r['group'] == 'colour'][0]['searched_den'], 'Fig. 2: stars with a colour class (was 80)')
m('QnSelMStars', '%d' % [r for r in SELD['rows'] if r['group'] == 'colour' and r['label'] == 'M'][0]['searched'], 'Fig. 2: M stars (was 41)')
LCOV = [l_ for l_ in open(R52 + '/results/L/survey_numbers_round5240.tex') if 'QlCovNMainWin}{' in l_ and 'renewcommand' in l_]
_lmain = int(LCOV[0].split('renewcommand{\\QlCovNMainWin}{')[1].split('}')[0])
m('QnCovMainWin', '%d' % (_lmain - DUPT1['limit_rows_dup']), 'main-observation fine windows with a limit in the union coverage (L 389 minus the 2 duplicate rows)')
VAL = json.load(open(os.path.join(OUT, 'val_n52.json')))                      # n52_val.py (N52-VAL)
m('QnValWin', '%d' % VAL['counted|5.00']['n'], '12 m windows with both noise readings used to validate the one-offset conversion')
m('QnValFeatPct', '%d' % round(100 * abs(VAL['counted|5.00']['ratio'] - 1)), 'conversion vs measured expected features (T>=5), per cent difference')
m('QnValPeakPct', '%d' % round(100 * abs(VAL['counted|5.50']['ratio'] - 1)), 'conversion vs measured expected strongest (T>=5.5), per cent difference')
json.dump(M, open(os.path.join(OUT, 'macros_N.json'), 'w'), indent=1)
with open(os.path.join(OUT, 'survey_numbers_round5230.tex'), 'w') as fh:
    fh.write('%% r52-N macros (run 5230), generated by code/N/n_r52.py — do not edit\n')
    for k, v in M.items():
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, v['value'], v['meaning'].replace('%', 'per cent')))
with open(os.path.join(OUT, 'counts_table_n52.csv'), 'w', newline='') as fh:
    wr = csv.writer(fh)
    wr.writerow(['set', 'windows', 'features_obs', 'features_exp', 'strongest_obs', 'strongest_exp'])
    wr.writerow(['stars (287 windows; v4.51)', f5['n_windows'], f5['found'], '%.1f' % f5['exp'], p55['found'], '%.1f' % p55['exp']])
    if A386:
        wr.writerow(['stars (all windows, no line test)', A386['5.00']['n_windows'], A386['5.00']['found'], '%.1f' % A386['5.00']['exp'],
                     A386['5.50']['found'], '%.1f' % A386['5.50']['exp']])
        T5, T55 = A386['table_noline']['5.00'], A386['table_noline']['5.50']
        for lab, key in (('other observations (no line test)', 'other'), ('comparison stars (no line test)', 'comparison'),
                         ('other observations (no line test; line-emission windows out)', 'other_noemis'),
                         ('comparison stars (no line test; line-emission windows out)', 'comparison_noemis')):
            wr.writerow([lab, T5[key][2], T5[key][0], '%.1f' % T5[key][1], T55[key][0], '%.1f' % T55[key][1]])
        wr.writerow(['fields without a nearby star (no line test; R_lobo)', T5['starfree'][3], T5['starfree'][0], '%.2f' % T5['starfree'][1],
                     T55['starfree'][0], '%.2f' % T55['starfree'][1]])
    wr.writerow(['other observations of the same stars', len(N.OWR), CTLC['5.00']['other_obs'], '%.1f' % CTLC['5.00']['other_like'],
                 CTLC['5.50']['other_obs'], '%.1f' % CTLC['5.50']['other_like']])
    wr.writerow(['comparison stars', len(N.CSR), CTLC['5.00']['comp_obs'], '%.1f' % CTLC['5.00']['comp_like'],
                 CTLC['5.50']['comp_obs'], '%.1f' % CTLC['5.50']['comp_like']])
    wr.writerow(['fields without a nearby star', SF['windows'], SF['obs'], '%.1f' % SF['exp'], SF['pk_obs'], '%.1f' % SF['pk_exp']])
print('macros: %d' % len(M))

# ================================================================ r53 (rules_r53 N block): N53-SO, N53-D3
assert MODE == 'fallback'
R5 = collections.OrderedDict()
FULL = 'full'


def star_on_full(w):
    return bool(NC.vetoed(np.array([star_any_f(w)]), w['vb'], w['vs'], FULL)[0])


def star_rest(w):
    return float(star_any_f(w) * (1 - w['vb'] / NC.C) * (1 + w['vs'] / NC.C))


# (b) in-band exceptions among counted features (T>=5) in the 380 compared windows
inband = [dict(star=w['star'], eb=w['eb'], lo=round(w['lo'], 3), T=round(star_any(w), 2), f_topo=round(star_any_f(w), 5),
               f_star=round(star_rest(w), 5), meas=w['T'] is not None)
          for w in kept_gas if star_any(w) >= 5 - 1e-9 and star_on_full(w)]
R5['inband'] = inband
print('N53-SO in-band features counted at T>=5 (380 windows, full list):', inband)
# the seven strongest (380 windows) with star-frame frequencies
seven = [dict(star=w['star'], eb=w['eb'], lo=round(w['lo'], 3), hi=round(w['hi'], 3), T=round(star_any(w), 3),
              f_topo=star_any_f(w), f_star=star_rest(w), vb=w['vb'], vs=w['vs'], on_full=star_on_full(w),
              on_pre=bool(NC.vetoed(np.array([star_any_f(w)]), w['vb'], w['vs'], 'pre')[0]))
         for w in kept_gas if star_any(w) >= 5.5 - 1e-9]
R5['seven'] = seven
for x in seven:
    print('SEVEN %(star)s %(eb)s %(lo).3f T %(T).2f f_topo %(f_topo).5f f_star %(f_star).5f vb %(vb).3f vs %(vs).3f full %(on_full)s pre %(on_pre)s' % x)


def std_rule(ws, label):
    out = dict(n=len(ws), n_nofreq=sum(1 for w in ws if w['T'] is None))
    for th in (5.0, 5.5):
        ps = [L.wrate(w, th, FULL, 'B') for w in ws]
        ei = [L.EBI[w['eb']] for w in ws]
        o = sum(1 for w in ws if star_any(w) >= th - 1e-9 and not star_on_full(w))
        out['%.2f' % th] = dict(found=o, exp=float(sum(ps)), P=L.pb_tail(ps, ei, o),
                                exp_nofreq=float(sum(p for p, w in zip(ps, ws) if w['T'] is None)))
    obs55 = out['5.50']['found']
    base = np.zeros(512, int)
    extra_all = np.zeros(512, int)
    nofq = []
    for w in ws:
        if w['T'] is not None:
            base += ((w['T'] >= 5.5) & ~w['veto'][FULL])
        else:
            hit = (w['vad'] >= 5.5)
            extra_all += hit
            nofq.append((hit, 1 - L.nc_share(w, 5.5, FULL, 'sib')))
    rng = np.random.default_rng(5320)
    Ks = []
    for _ in range(200):
        c = base.copy()
        for hit, keep in nofq:
            c += hit & (rng.random(512) < keep)
        Ks.append(int((c >= obs55).sum()))
    out['K_mean'] = float(np.mean(Ks))
    out['K_drop'] = int((base >= obs55).sum())
    out['K_keep'] = int((base + extra_all >= obs55).sum())
    out['one_in'] = 512 / max(out['K_mean'], 1e-9)
    print('N53-SO standard rule %s (%d windows, %d without stored frequencies): features %d vs %.2f P %.3f; strongest %d vs %.2f P %.3f; '
          'K mean %.1f (range %d-%d) of 512 -> one in %.1f'
          % (label, out['n'], out['n_nofreq'], out['5.00']['found'], out['5.00']['exp'], out['5.00']['P'], out['5.50']['found'],
             out['5.50']['exp'], out['5.50']['P'], out['K_mean'], out['K_drop'], out['K_keep'], out['one_in']))
    return out


R5['std380'] = std_rule(kept_gas, '380')
R5['std384'] = std_rule(CNTD, '384 (TWA 3A kept)')
R5['d3'] = dict(D=GASR['off']['D'], with_=GASR['off']['with'], without=GASR['off']['without'])

# ---------------------------------------------------------------- N53-CTL (C53-13): control rows under the standard rule
CTL = {}
fine_keys = {k for k, w_ in CIN.items() if w_['set'] == 'comparison'}
ow2 = [r for r in N.OWR if 'other|%s|%.4f' % (r['eb'], min(float(r['nu_lo']), float(r['nu_hi']))) not in hit]
ok2 = [r for r in okc if 'comp|%s|%.4f' % (r['eb'], r['lo']) in fine_keys and 'comp|%s|%.4f' % (r['eb'], r['lo']) not in hit]
assert len(ow2) == 115 and len(ok2) == 67, (len(ow2), len(ok2))
LOBW = L.LOBW


def sib_or_cov(star, lo, th, covfull):
    sib = [s_ for s_ in LOBW if NC.norm(s_['star']) == NC.norm(star) and abs(s_['lo'] - lo) < 0.5]
    for t_ in (th, 5.0):
        num = sum(int((s_['veto']['full'] & (s_['T'] >= t_)).sum()) for s_ in sib)
        den = sum(int((s_['T'] >= t_).sum()) for s_ in sib)
        if den >= 10:
            return num / den, 'sib'
    return covfull, 'cov'


def comp_cov(r):
    fs = np.linspace(min(r['lo'], r['hi']), max(r['lo'], r['hi']), 4000)
    return float(NC.vetoed(fs, 0.0, float(r['v_used']), 'full').mean())


src_ct = collections.Counter()
for th in (5.0, 5.5):
    rat = NLT['%.2f' % th]['ratio']
    oo = oe = 0.0
    for r in ow2:
        base = min(1.0, float(r['ctrl_frac_%.2f' % th]) / L.R(r['array'], th, 'R_record')) / rat[r['array']]
        lo_ = min(float(r['nu_lo']), float(r['nu_hi']))
        sh, how = sib_or_cov(r['system'], lo_, th, float(r['cov_full']))
        src_ct['other|%s' % how] += (th == 5.0)
        oe += base * (1 - sh)
        on = bool(NC.vetoed(np.array([float(r['star_max_f'])]), float(r['v_bary']), float(r['v_sys']), 'full')[0])
        oo += int(float(r['star_max']) >= th and not on)
    co = ce = 0.0
    okk = {(r['eb'], r['lo']): r for r in ok2}
    for r in ok2:
        base = min(1.0, r['p']['%.2f' % th] / L.R(r['array'], th, 'R_record')) / rat[r['array']]
        ce += base * (1 - comp_cov(r))
    for k_, o in larg.items():
        rr = [r for (a, b), r in okk.items() if k_[0] == a and abs(k_[1] - b) < 1e-6]
        if not rr:
            continue
        on = bool(NC.vetoed(np.array([o['f_topo']]), 0.0, float(rr[0]['v_used']), 'full')[0])
        co += int(o['T'] >= th and not on)
    CTL['%.2f' % th] = dict(other=(int(oo), float(oe), len(ow2)), comparison=(int(co), float(ce), len(ok2)),
                            old_other=C2['%.2f' % th]['other'], old_comp=C2['%.2f' % th]['comparison'], starfree=NLT['%.2f' % th]['starfree'])
    print('N53-CTL T>=%.2f standard rule: other observations %d vs %.2f (%d) [v4.52 %d vs %.2f] | comparison stars %d vs %.2f (%d) '
          '[v4.52 %d vs %.2f] | no nearby star unchanged %d vs %.2f' % (th, oo, oe, len(ow2), C2['%.2f' % th]['other'][0], C2['%.2f' % th]['other'][1],
                                                                      co, ce, len(ok2), C2['%.2f' % th]['comparison'][0], C2['%.2f' % th]['comparison'][1],
                                                                      NLT['%.2f' % th]['starfree'][0], NLT['%.2f' % th]['starfree'][1]))
CTL['share_source'] = dict(src_ct)
print('N53-CTL line-share source (other observations):', dict(src_ct))
R5['ctl'] = CTL
json.dump(R5, open(os.path.join(OUT53, 'n_r53_so.json'), 'w'), indent=1, default=float)

# ================================================================ r53 macros (\Pn, run 5320, letters only)
LN = json.load(open(os.path.join(OUT53, 'lines', 'lines_ab_r53.json')))
LC = json.load(open(os.path.join(OUT53, 'lines', 'lines_check_r53.json')))
P = collections.OrderedDict()
WD = {0: 'no', 1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten', 11: 'eleven',
      12: 'twelve'}


def pm(name, val, meaning, source='n_r53.py'):
    assert name.startswith('Pn') and name.isalpha(), name
    assert name not in P, name
    P[name] = dict(value=str(val), meaning=meaning, source=source)


S0, S4 = R5['std380'], R5['std384']
pm('PnStdWin', S0['n'], 'windows compared with blank sky (stars), standard line rule')
pm('PnStdFeatObs', S0['5.00']['found'], 'features (T>=5) at the stars away from every listed line, standard rule')
pm('PnStdFeatExp', '%.1f' % S0['5.00']['exp'], 'expected from blank sky, same rule')
pm('PnStdFeatP', '%.2f' % S0['5.00']['P'], 'chance of as many or more features, same rule')
pm('PnStdPkObs', S0['5.50']['found'], 'strongest features (T>=5.5) away from every listed line, standard rule')
pm('PnStdPkObsWord', WD[S0['5.50']['found']], 'same, word')
pm('PnStdPkExp', '%.1f' % S0['5.50']['exp'], 'expected strongest from blank sky, same rule')
pm('PnStdPkP', '%.2f' % S0['5.50']['P'], 'chance of as many or more strongest, same rule')
pm('PnStdK', '%.0f' % S0['K_mean'], 'blank-sky surveys (of 512) reaching the observed strongest count, mean of 200 thinnings')
pm('PnStdKLo', S0['K_drop'], 'same, positions in windows without stored frequencies all dropped')
pm('PnStdKHi', S0['K_keep'], 'same, all kept')
pm('PnStdOneIn', '%.0f' % (512 / S0['K_mean']), 'about one blank-sky survey in N reaches the observed strongest count')
pm('PnStdOneInLo', '%.0f' % (512 / S0['K_keep']), 'one in N, all kept')
pm('PnStdOneInHi', '%.0f' % (512 / S0['K_drop']), 'one in N, all dropped')
pm('PnStdNoFreqWin', S0['n_nofreq'], 'compared windows without stored blank-sky frequencies (sibling line share used)')
pm('PnStdNoFreqPkExp', '%.2f' % S0['5.50']['exp_nofreq'], 'their share of the expected strongest count')
pm('PnStdTwaWin', S4['n'], 'windows with TWA 3A kept')
pm('PnStdTwaPkObs', S4['5.50']['found'], 'strongest, standard rule, TWA 3A kept')
pm('PnStdTwaPkExp', '%.1f' % S4['5.50']['exp'], 'expected, standard rule, TWA 3A kept')
pm('PnStdTwaPkP', '%.2f' % S4['5.50']['P'], 'P, standard rule, TWA 3A kept')
pm('PnStdTwaOneIn', '%.0f' % (512 / S4['K_mean']), 'one in N, standard rule, TWA 3A kept')
pm('PnStdTwaFeatObs', S4['5.00']['found'], 'features, standard rule, TWA 3A kept')
pm('PnStdTwaFeatExp', '%.1f' % S4['5.00']['exp'], 'expected features, standard rule, TWA 3A kept')
pm('PnOldPkExpLineSky', '%.1f' % (GS['5.50']['exp'] - S0['5.50']['exp']), 'expected strongest in v4.52 that are blank-sky maxima on listed lines')
pm('PnInBandFive', len(R5['inband']), 'counted features T>=5 lying in a line band (380 windows)')
pm('PnInBandStrong', sum(1 for x in R5['inband'] if x['T'] >= 5.5), 'of them T>=5.5 (HD 161868 only)')
hd = [x for x in R5['seven'] if 'HD161868' in x['star']][0]
so = 345.70447
pm('PnHdSoDv', '%.0f' % ((so - hd['f_star']) / so * NC.C), 'offset of the HD 161868 feature from SO 2(3)-2(1), km/s (star frame)')
pm('PnHdTzeroMax', '%.1f' % [x['T0max_line'] for x in GAS if x['eb'] == 'A002_Xff45a6_X10ca8' and abs(x['lo'] - 344.201) < 0.01][0], 'largest zero-drift line statistic in the HD 161868 feature window (gas test, record products)', 'gas_out_n52')
# line list (code facts)
pm('PnMaskNTrans', LN['n_transitions'], 'transitions in the line list (twelve species)', 'lines_r53.py / maskcat_v412')
pm('PnMaskNSpecies', 'twelve', 'species in the line list', 'maskcat_v412 rule')
pm('PnMaskNBands', LN['n_bands_merged'], 'merged +-50 km/s bands in the searched range', 'unmask_r26')
pm('PnMaskEuMax', '150', 'upper-level energy limit (K)', 'maskcat_v412 EU_MAX')
pm('PnMaskBandMHz', '%.0f' % LN['band_width_MHz_median'], 'median width of a merged band (MHz)', 'unmask_r26')
pm('PnMaskMedBands', '%.0f' % LN['median_n_bands'], 'median number of line bands in a system best window', 'lines_r53.py')
pm('PnMaskMedPct', '%.0f' % LN['median_removed_pct'], 'median share of a best window removed (per cent)', 'lines_r53.py (record frac_removed)')
pm('PnMaskZeroBest', LN['n_zero_line'], 'best windows with no line band', 'lines_r53.py')
pm('PnTellN', LN['telluric']['n_selected_80_960'], 'atmospheric transitions in the screen (O2, H2O, O3; 80-960 GHz)', 'calib_r15.telluric_lines')
pm('PnTellRadMHz', '%.1f' % LN['telluric']['radius_MHz'], 'atmospheric screen half-width (MHz, observatory frame)', 'calspec_r15')
nin = [r['n_in_band'] for r in LC]
nsp = [r['n_in_band_species'] for r in LC]
npl = [len(r['plausible_in_band']) for r in LC]
pm('PnCatLinesLo', min(nin), 'fewest CDMS+JPL catalogue lines within +-50 km/s of one of the seven', 'lines_check_r53.py')
pm('PnCatLinesHi', max(nin), 'most', 'lines_check_r53.py')
pm('PnCatSpecLo', min(nsp), 'fewest catalogue entries (species/state files) contributing', 'lines_check_r53.py')
pm('PnCatSpecHi', max(nsp), 'most', 'lines_check_r53.py')
pm('PnCatPlausLo', min(npl), 'fewest lines passing the pre-registered plausibility test', 'lines_check_r53.py')
pm('PnCatPlausHi', max(npl), 'most', 'lines_check_r53.py')
# D3 (record N52-OFF facts)
pm('PnOffShift', '%.3f' % R5['d3']['D'], '12 m offset ADDED to the all-positions blank-sky T of carried-over windows (raises them)')
pm('PnOffFeatWith', '%.1f' % R5['d3']['with_']['5.00']['exp'], 'expected features with the offset')
pm('PnOffFeatWithout', '%.1f' % R5['d3']['without']['5.00']['exp'], 'expected features without it')
pm('PnOffPkWith', '%.2f' % R5['d3']['with_']['5.50']['exp'], 'expected strongest with the offset')
pm('PnOffPkWithout', '%.2f' % R5['d3']['without']['5.50']['exp'], 'expected strongest without it')
C5, C55 = R5['ctl']['5.00'], R5['ctl']['5.50']
for lab, key in (('Other', 'other'), ('Comp', 'comparison')):
    pm('PnTab%sWin' % lab, C5[key][2], 'counts table: %s windows (standard rule)' % key)
    pm('PnTab%sObs' % lab, C5[key][0], 'counts table: %s features T>=5 away from lines' % key)
    pm('PnTab%sExp' % lab, '%.1f' % C5[key][1], 'counts table: %s expected features, same rule' % key)
    pm('PnTab%sPkObs' % lab, C55[key][0], 'counts table: %s strongest T>=5.5 away from lines' % key)
    pm('PnTab%sPkExp' % lab, '%.1f' % C55[key][1], 'counts table: %s expected strongest, same rule' % key)
pm('PnTabSfWin', SF['windows'], 'counts table: fields without a nearby star, windows (record line removal both sides)')
pm('PnTabSfObs', C5['starfree'][0], 'counts table: no nearby star, features')
pm('PnTabSfExp', '%.1f' % C5['starfree'][1], 'counts table: no nearby star, expected features')
pm('PnTabSfPkObs', C55['starfree'][0], 'counts table: no nearby star, strongest')
pm('PnTabSfPkExp', '%.1f' % C55['starfree'][1], 'counts table: no nearby star, expected strongest')
with open(os.path.join(OUT53, 'counts_table_n53.csv'), 'w', newline='') as fh:
    wr = csv.writer(fh)
    wr.writerow(['set', 'windows', 'features_obs', 'features_exp', 'strongest_obs', 'strongest_exp', 'rule'])
    wr.writerow(['stars within 40 pc', S0['n'], S0['5.00']['found'], '%.1f' % S0['5.00']['exp'], S0['5.50']['found'], '%.1f' % S0['5.50']['exp'], 'standard line rule both sides'])
    wr.writerow(['other observations', C5['other'][2], C5['other'][0], '%.1f' % C5['other'][1], C55['other'][0], '%.1f' % C55['other'][1], 'standard; blank-sky line share from same-star windows'])
    wr.writerow(['comparison stars', C5['comparison'][2], C5['comparison'][0], '%.1f' % C5['comparison'][1], C55['comparison'][0], '%.1f' % C55['comparison'][1], 'standard; blank-sky line share = channel share in line bands'])
    wr.writerow(['no nearby star', SF['windows'], C5['starfree'][0], '%.1f' % C5['starfree'][1], C55['starfree'][0], '%.1f' % C55['starfree'][1], 'record: line list + field lines removed both sides'])
json.dump(P, open(os.path.join(OUT53, 'macros_N.json'), 'w'), indent=1)
with open(os.path.join(OUT53, 'survey_numbers_round5320.tex'), 'w') as fh:
    fh.write('%% r53-N macros (\\Pn, run 5320), generated by code/N/n_r53.py — do not edit\n')
    for k, v in P.items():
        fh.write('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%% %s\n' % (k, k, v['value'], v['meaning']))
print('r53 macros: %d' % len(P))

# ================================================================ r54 (rules_r54 N block: N54-T6-W, N54-T6-R, N54-LR) — prefix \An, run 5420
import gzip as _gz54
R54R = REPRO + '/repro54'
R54IN = R54 + '/results/N'
X = collections.OrderedDict()
th6 = 6.0
SC = list(csv.DictReader(open(R53 + '/results/L/search_check_L53.csv')))
assert len(SC) == 474


def rate6(w, th=th6, est='B'):
    return L.wrate(w, th, FULL, est)


# --- array ratio all-positions / adopted at 6 (N53-CTL recipe), fallback 5.5 if a zero appears
def arr_ratio(th):
    rat = {}
    for arr in ('7m', '12m'):
        ws = [w for w in SUBD if w['array'] == arr]
        num = sum(min(1.0, float((w['vrec_'] >= th).mean()) / L.R(arr, th, 'R_record')) for w in ws)
        den = sum(min(1.0, float((w['vad'] >= th).mean()) / L.R(arr, th, 'R_lobo')) for w in ws)
        rat[arr] = (num, den)
    return rat


r6 = arr_ratio(6.0)
rat6_src = '6.0'
if any(v[0] == 0 or v[1] == 0 for v in r6.values()):
    r6 = arr_ratio(5.5)
    rat6_src = '5.5 (fallback: zero at 6.0)'
RAT6 = {a: v[0] / v[1] for a, v in r6.items()}
X['ratio6'] = dict(src=rat6_src, ratio=RAT6)
print('N54 array ratio all-positions/adopted at T>=6 (%s): %s' % (rat6_src, RAT6))

main, other, epsw, rows = [], [], [], []
used = set()
for r in SC:
    lo = float(r['nu_lo'])
    if r['set'] == 'main':
        m = [w for w in N.W if w['eb'] == r['eb'] and abs(w['lo'] - lo) < 0.01]
        if len(m) > 1:
            # POSTHOC matching detail: L credits a row per component in multi-star fields (and twice for TWA 3A); pair each row with a
            # distinct searched position, name match first
            m = sorted([w for w in m if w['key'] not in used], key=lambda w: NC.norm(w['star']) != NC.norm(r['system']))
        assert len(m) >= 1, (r, len(m))
        used.add(m[0]['key'])
        main.append((r, m[0]))
    else:
        m = [w for w in N.OWR if w['eb'] == r['eb'] and abs(min(float(w['nu_lo']), float(w['nu_hi'])) - lo) < 0.01]
        if m:
            assert len(m) == 1
            other.append((r, m[0]))
        else:
            epsw.append(r)
assert len(main) == 389 and len(other) == 81 and len(epsw) == 4 and all(r['system'] == 'eps Eri' for r in epsw)
assert len({w['key'] for _, w in main}) == 389
n_dup = sum(1 for _, w in main if NC.norm(w['star']) in DUPNAMES)
main = [(r, w) for r, w in main if NC.norm(w['star']) not in DUPNAMES]      # same position as TWA 3A 696000 (DUP rule, r52)
X['main_dup_removed'] = n_dup
print('N54 credited main windows: 389 rows -> %d distinct positions (%d TWA 3A duplicate windows removed)' % (len(main), n_dup))


def other_p(o, th=th6, est='B'):
    lo_ = min(float(o['nu_lo']), float(o['nu_hi']))
    sh, how = sib_or_cov(o['system'], lo_, th, float(o['cov_full']))
    Rr = L.R(o['array'], th, 'R_record') if est == 'B' else 1.0
    rt = RAT6[o['array']] if est == 'B' else 1.0
    return min(1.0, float(o['ctrl_frac_%.2f' % th]) / Rr) / rt * (1 - sh), how


def band_of(f):
    return 6 if 211 <= f <= 275 else (7 if 275 < f <= 373 else (3 if f < 116 else (4 if f < 163 else (5 if f < 211 else 8))))


def fine(th=th6, est='B'):
    pm_ = [rate6(w, th, est) for _, w in main]
    po_ = [other_p(o, th, est)[0] for _, o in other]
    eps_main = [(w, p) for (r, w), p in zip(main, pm_) if NC.norm(w['star']) == NC.norm('eps Eri')]
    pe_ = []
    for r in epsw:
        b = band_of(float(r['nu_lo']))
        same = [p for w, p in eps_main if band_of(w['lo']) == b]
        pe_.append(float(np.mean(same)) if same else float(np.mean([p for w, p in eps_main])))
    return pm_, po_, pe_


pm6, po6, pe6 = fine()
mu_main, mu_oth, mu_eps = float(sum(pm6)), float(sum(po6)), float(sum(pe6))
mu_fine = mu_main + mu_oth + mu_eps
pmU, poU, peU = fine(est='U')
mu_fine_U = float(sum(pmU) + sum(poU) + sum(peU))
eb_i = [L.EBI[w['eb']] for _, w in main]
dist = L.CNTEB @ np.bincount(eb_i, weights=pm6, minlength=len(L.EBS))
# observed at T>=6 off the full list
obs_main = [dict(star=w['star'], eb=w['eb'], lo=round(w['lo'], 3), T=round(star_any(w), 3), on_full=star_on_full(w))
            for _, w in main if star_any(w) >= 5.5 - 1e-9]
n6_main = sum(1 for _, w in main if star_any(w) >= th6 and not star_on_full(w))
n6_oth = sum(1 for _, o in other if float(o['star_max']) >= th6 and not bool(NC.vetoed(np.array([float(o['star_max_f'])]), float(o['v_bary']), float(o['v_sys']), FULL)[0]))
n6_eps = sum(1 for r in epsw if float(r['search_max_T']) >= th6)
share_src = collections.Counter(other_p(o)[1] for _, o in other)
X['fine'] = dict(n_main=len(main), n_line_emission=sum(1 for r, _ in main if r['in_comparison_list'] == '0'), n_other=len(other),
                 n_eps=len(epsw), mu_main=mu_main, mu_other=mu_oth, mu_eps=mu_eps, mu=mu_fine, mu_uncorrected=mu_fine_U,
                 mu_main_boot=(float(np.percentile(dist, 2.5)), float(np.percentile(dist, 97.5))),
                 obs6=(n6_main, n6_oth, n6_eps), main_ge55=obs_main, other_share_src=dict(share_src),
                 top_windows=sorted([(round(p, 4), w['star'], w['eb'], round(w['lo'], 3), w['adkind'] if 'adkind' in w else '')
                                     for p, (_, w) in zip(pm6, main)], reverse=True)[:8],
                 top_other=sorted([(round(p, 4), o['system'], o['eb'], o['nu_lo']) for p, (_, o) in zip(po6, other)], reverse=True)[:5],
                 line_emission_mu=float(sum(p for p, (r, _) in zip(pm6, main) if r['in_comparison_list'] == '0')))
print('N54-T6 FINE: main %d windows mu6 %.3f (EB boot %.3f-%.3f; line-emission windows %.3f) | other %d mu6 %.3f (share %s) | eps Eri withheld %d mu6 %.3f'
      ' | total %.3f (uncorrected %.3f) | observed T>=6 off-line: main %d other %d eps %d'
      % (len(main), mu_main, X['fine']['mu_main_boot'][0], X['fine']['mu_main_boot'][1], X['fine']['line_emission_mu'], len(other), mu_oth,
         dict(share_src), len(epsw), mu_eps, mu_fine, mu_fine_U, n6_main, n6_oth, n6_eps))
print('N54-T6 top main windows by rate:', X['fine']['top_windows'])
print('N54-T6 top other windows:', X['fine']['top_other'])
print('N54-T6 main-window star readings T>=5.5:', obs_main)

# --- secondary sets: the 384 compared windows; union
mu384 = float(sum(rate6(w) for w in CNTD))
keys_main = {w['key'] for _, w in main}
extra = [w for w in CNTD if w['key'] not in keys_main]
mu_union_extra = float(sum(rate6(w) for w in extra))
# blank-sky surveys (384 compared windows) with >=1 off-line T>=6 maximum, std_rule thinning
base6 = np.zeros(512, int)
nofq6 = []
for w in CNTD:
    if w['T'] is not None:
        base6 += ((w['T'] >= th6) & ~w['veto'][FULL])
    else:
        nofq6.append(((w['vad'] >= th6), 1 - L.nc_share(w, th6, FULL, 'sib')))
rng = np.random.default_rng(5420)
fr0 = []
for _ in range(200):
    c = base6.copy()
    for hit, keep in nofq6:
        c += hit & (rng.random(512) < keep)
    fr0.append(float((c == 0).mean()))
X['compared384'] = dict(mu6=mu384, n_extra_not_credited=len(extra), extra=[(w['star'], w['eb'], round(w['lo'], 3)) for w in extra],
                        mu6_extra=mu_union_extra, frac_surveys_none=float(np.mean(fr0)), frac_surveys_none_range=(min(fr0), max(fr0)),
                        mean_count_surveys=float(base6.mean()))
print('N54-T6 384 compared windows: mu6 %.3f; %d compared windows not credited (mu6 %.3f): %s; blank-sky surveys with no T>=6: %.3f (%.3f-%.3f), '
      'mean per survey (stored-frequency windows only) %.2f' % (mu384, len(extra), mu_union_extra, X['compared384']['extra'], np.mean(fr0), min(fr0),
                                                                max(fr0), base6.mean()))
# --- loudest: the 5.88 counted feature; the 5.95 credited-window maximum (search_check)
sc_top = sorted(SC, key=lambda r: -float(r['search_max_T']))[:3]
loud = []
for r in sc_top:
    lo = float(r['nu_lo'])
    m = [w for w in N.W if w['eb'] == r['eb'] and abs(w['lo'] - lo) < 0.01 and NC.norm(w['star']) == NC.norm(r['system'])]
    d = dict(system=r['system'], eb=r['eb'], nu_lo=r['nu_lo'], search_max_T=float(r['search_max_T']), set=r['set'])
    if m:
        w = m[0]
        d.update(star_any=star_any(w), f=star_any_f(w), on_full=star_on_full(w), on_pre=bool(NC.vetoed(np.array([star_any_f(w)]), w['vb'], w['vs'], 'pre')[0]),
                 has_channels=w['T'] is not None, in_compared=w['key'] in {x['key'] for x in CNTD}, star_T_rec=(float(w['star_T']) if w['T'] is not None else None))
        if w['T'] is not None:
            dd = json.load(open(os.path.join(NC.LOBO, NC.ST['windows'][L._SI[w['key']]]['lobo_file'])))
            d['max_rec_star'] = dd['max_rec'][0][0]
            d['max_lobo_star'] = dd['max_lobo'][0][0]
            d['f_rec_star'] = float(NC.chanfreq(dd, dd['max_rec'][0][1]))
        x_ = MF.get(w['key'])
        if x_:
            d['earlier_extraction_star_max'] = x_['star_max']
    loud.append(d)
X['loudest'] = loud
for d in loud:
    print('N54-T6 loudest credited window:', d)
cnt_max = max((star_any(w), w['star']) for w in CNTD if star_any(w) < 6 and not star_on_full(w))
X['counted_max'] = cnt_max
print('N54-T6 largest counted (off-line, 384 windows) feature:', cnt_max)

# ================================================================ N54-LR: coarse windows vs blank sky (record control probes)
LRIN = {r['key']: r for r in json.load(open(HERE + '/hyd54/lr_in_r54.json'))}
LRO = json.load(_gz54.open(R54IN + '/lr_out_r54.json.gz', 'rt'))
assert len(LRO) == 528 and all(o['status'] == 'ok' for o in LRO) and set(o['key'] for o in LRO) == set(LRIN)
chk_i = []
chk_star = []
for o in LRO:
    for pr in o['probes']:
        j = int(pr['name'].split('_')[1])
        chk_i.append(abs(pr['max_all'] - o['ctrl_max'][j]))
    chk_star.append(abs(o['star_max_unmasked'] - LRIN[o['key']]['M0']))
fail_i = sum(1 for o in LRO if any(abs(pr['max_all'] - o['ctrl_max'][int(pr['name'].split('_')[1])]) > 1e-3 for pr in o['probes']))
LR = collections.OrderedDict(n=len(LRO), check_probe_maxdev=float(max(chk_i)), check_probe_fail_windows=fail_i,
                             check_star_maxdev=float(max(chk_star)), n_ctrl=sorted({len(o['ctrl_max']) for o in LRO}),
                             arrays=dict(collections.Counter(LRIN[o['key']]['array'] for o in LRO)))
for th in (5.0, 5.5, 6.0):
    pB, pU, p8B, p8U = [], [], [], []
    for o in LRO:
        r = LRIN[o['key']]
        cm = np.asarray(o['ctrl_max'], float)
        Rr = L.R(r['array'], th, 'R_record')
        raw = float((cm >= th).mean()) * (1 - r['masked_frac'])
        pB.append(min(1.0, raw / Rr))
        pU.append(min(1.0, raw))
        mu8 = [pr['max_unmasked'] for pr in o['probes'] if pr['max_unmasked'] is not None]
        r8 = float(np.mean([m_ >= th for m_ in mu8])) if mu8 else 0.0
        p8B.append(min(1.0, r8 / Rr))
        p8U.append(r8)
    obs = sum(1 for o in LRO if LRIN[o['key']]['M0'] >= th)
    e = float(sum(pB))
    LR['%.2f' % th] = dict(obs=obs, exp=e, P_le=float(poisson.cdf(obs, e)), P0=float(np.exp(-e)), exp_uncorr=float(sum(pU)),
                           exp_8probe=float(sum(p8B)), exp_8probe_uncorr=float(sum(p8U)),
                           frac_probes_ge=float(np.mean([float((np.asarray(o['ctrl_max']) >= th).mean()) for o in LRO])))
    print('N54-LR T>=%.1f coarse 528 windows: observed at the star %d; blank-sky expected %.2f (uncorrected %.2f; 8 stored probes, unmasked '
          'channels %.2f / uncorr %.2f); P(<=obs) %.3g; mean probe fraction %.4f'
          % (th, obs, e, LR['%.2f' % th]['exp_uncorr'], LR['%.2f' % th]['exp_8probe'], LR['%.2f' % th]['exp_8probe_uncorr'],
             LR['%.2f' % th]['P_le'], LR['%.2f' % th]['frac_probes_ge']))
allc = np.concatenate([np.asarray(o['ctrl_max'], float) for o in LRO])
stars = np.array([LRIN[o['key']]['M0'] for o in LRO])
LR['quantiles_ctrl'] = {q: float(np.percentile(allc, q)) for q in (50, 90, 99, 99.9)}
LR['quantiles_star'] = {q: float(np.percentile(stars, q)) for q in (50, 90, 99)}
LR['star_max'] = float(stars.max())
LR['median_rank_star_in_ctrl'] = float(np.median([float((np.asarray(o['ctrl_max']) < LRIN[o['key']]['M0']).mean()) for o in LRO]))
print('N54-LR checks: probe max dev %.2e (windows failing %d); star unmasked max vs record M0 max dev %.2e; ctrl quantiles %s; star quantiles %s; '
      'star max %.2f; median rank of the star among its 512 probes %.3f' % (LR['check_probe_maxdev'], fail_i, LR['check_star_maxdev'],
                                                                           LR['quantiles_ctrl'], LR['quantiles_star'], LR['star_max'],
                                                                           LR['median_rank_star_in_ctrl']))
X['lowres'] = LR
mu_coarse = LR['6.00']['exp']
mu_all = mu_fine + mu_coarse
X['mu6'] = dict(fine=mu_fine, coarse=mu_coarse, all=mu_all, P0_fine=float(np.exp(-mu_fine)), P0_coarse=float(np.exp(-mu_coarse)),
                P0_all=float(np.exp(-mu_all)), all_uncorr=mu_fine_U + LR['6.00']['exp_uncorr'])
branch = 'a' if mu_all <= 0.5 else ('b' if mu_all <= 2 else 'c')
X['branch'] = branch
print('N54-T6 RESULT: mu6 fine %.3f, coarse %.3f, all %.3f (uncorrected %.3f); P(0|mu6) %.3f / %.3f / %.3f; C54-T6 branch (%s)'
      % (mu_fine, mu_coarse, mu_all, X['mu6']['all_uncorr'], X['mu6']['P0_fine'], X['mu6']['P0_coarse'], X['mu6']['P0_all'], branch))
json.dump(X, open(os.path.join(R54R, 'n_r54.json'), 'w'), indent=1, default=float)

# ================================================================ r54 macros (\An, run 5420, letters only)
A = collections.OrderedDict()


def am(name, val, meaning, source='n_r54.py'):
    assert name.startswith('An') and name.isalpha(), name
    assert name not in A, name
    A[name] = dict(value=val, meaning=meaning, source=source)


def wd(n):
    return WD.get(n, str(n))


mu = X['mu6']
nfine = X['fine']['n_main'] - X['main_dup_removed'] + X['fine']['n_other'] + X['fine']['n_eps']
am('AnNFineWin', nfine, 'fine-channel windows entering limits and coverage (distinct positions; 474 credited rows, TWA 3A duplicate pair removed)')
am('AnNCoarseWin', LR['n'], 'low-resolution windows of the 22 low-resolution-only systems that set their limits')
am('AnMuSixFine', '%.2f' % mu['fine'], 'blank-sky predicted number of T>=6 features off the line list, fine-channel windows')
am('AnMuSixCoarse', '%.2f' % mu['coarse'], 'same, low-resolution windows')
am('AnMuSixAll', '%.1f' % mu['all'], 'same, whole survey (fine + low-resolution)')
am('AnMuSixAllTwo', '%.2f' % mu['all'], 'same, two decimals')
am('AnMuSixAllUncorr', '%.2f' % mu['all_uncorr'], 'same without the simulated accuracy factor (range end)')
am('AnPZeroAllPct', '%.0f' % (100 * mu['P0_all']), 'chance blank sky alone gives no T>=6 feature in the whole survey (per cent), exp(-mu6)')
am('AnPZeroFinePct', '%.0f' % (100 * mu['P0_fine']), 'same, fine-channel windows only (per cent)')
am('AnObsSix', wd(sum(X['fine']['obs6']) + LR['6.00']['obs']), 'features at T>=6 off the line list at the stars (whole survey), in words')
am('AnLoudT', '%.2f' % round(X['counted_max'][0], 3),   # 5.87497 -> 5.875 -> 5.88 as Table 7 (cand list value 5.875)
   'strongest counted feature (61 Vir), off the line list')
am('AnLoudRecT', '%.2f' % X['loudest'][0]['search_max_T'], 'the same 61 Vir feature read in the injection-campaign extraction (same frequency)')
am('AnBranch', X['branch'], 'C54-T6 branch on mu6(all): a <=0.5, b 0.5-2, c >2')
for th, nm in (('5.00', 'Five'), ('5.50', 'FiveHalf'), ('6.00', 'Six')):
    am('AnLowObs' + nm, wd(LR[th]['obs']), 'low-resolution windows with a feature at the star at this threshold (outside the line bands), in words')
    am('AnLowExp' + nm, '%.1f' % LR[th]['exp'], 'blank-sky prediction for the low-resolution windows at this threshold (record control probes, line bands removed)')
    am('AnLowExpUncorr' + nm, '%.1f' % LR[th]['exp_uncorr'], 'same without the simulated accuracy factor')
    am('AnLowExpEight' + nm, '%.1f' % LR[th]['exp_8probe'], 'same from the eight probes with stored spectra, unmasked channels only')
am('AnLowPLeFive', '%.2g' % LR['5.00']['P_le'], 'Poisson chance of finding no more than the observed number at T>=5 given the blank-sky prediction')
am('AnLowStarMax', '%.1f' % LR['star_max'], 'strongest reading at a star in any low-resolution window (outside the line bands)')
am('AnLowStarRankMed', '%.2f' % LR['median_rank_star_in_ctrl'], 'median fraction of a window\'s 512 blank-sky maxima below the star reading')
json.dump(A, open(os.path.join(R54R, 'macros_N.json'), 'w'), indent=1)
with open(os.path.join(R54R, 'survey_numbers_round5420.tex'), 'w') as fh:
    fh.write('%% r54-N macros (\\An, run 5420), generated by code/N/n_r54.py — do not edit\n')
    for k, v in A.items():
        fh.write('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%% %s\n' % (k, k, v['value'], v['meaning'][:150]))
with open(os.path.join(R54R, 'counts_row_lowres_n54.csv'), 'w', newline='') as fh:
    wr = csv.writer(fh)
    wr.writerow(['row', 'windows', 'features found T>=5', 'expected T>=5', 'strongest found T>=5.5', 'expected T>=5.5', 'found T>=6', 'expected T>=6'])
    wr.writerow(['low-resolution windows (22 systems)', LR['n'], LR['5.00']['obs'], '%.1f' % LR['5.00']['exp'], LR['5.50']['obs'],
                 '%.1f' % LR['5.50']['exp'], LR['6.00']['obs'], '%.1f' % LR['6.00']['exp']])
print('r54 macros: %d' % len(A))

# ================================================================ r55 (rules_r55 N block: N55-0 / BR / VEGA215 / C61 / T6) — prefix \Bb, run 5520
R55R = R55 + '/results/N'
Y = collections.OrderedDict()
BRIN = {r['key']: r for r in json.load(open(HERE + '/hyd55/br_in_r55.json'))}
BRO = json.load(_gz54.open(R55R + '/br_out_r55.json.gz', 'rt'))
assert len(BRO) == 144 and all(o['status'] == 'ok' for o in BRO) and set(o['key'] for o in BRO) == set(BRIN)
_fin = lambda x: x is not None and np.isfinite(x)


def br_sel(r):                                         # same selection as the 528 low-resolution row (lr_in_r54.py)
    return r['premise'] in ('True', '1') and r['ul6_nodecor_W'] > 0 and _fin(r['ul6_W'])


def grp(r):
    return r['star'] + (' fine' if r['chan_width_Hz'] < 1e6 else ' coarse')


def lr_count(rows, tag):
    """N54-LR recipe unchanged, on a list of (window input row, hyd output) pairs"""
    res = collections.OrderedDict(n=len(rows))
    fail_i = sum(1 for r, o in rows if any(abs(pr['max_all'] - o['ctrl_max'][int(pr['name'].split('_')[1])]) > 1e-3 for pr in o['probes']))
    res['check_probe_fail_windows'] = fail_i
    res['check_probe_maxdev'] = float(max(abs(pr['max_all'] - o['ctrl_max'][int(pr['name'].split('_')[1])]) for r, o in rows for pr in o['probes']))
    res['check_star_maxdev'] = float(max(abs(o['star_max_unmasked'] - r['M0']) for r, o in rows))
    res['n_ctrl'] = sorted({len(o['ctrl_max']) for r, o in rows})
    for th in (5.0, 5.5, 6.0):
        pB, pU, p8B = [], [], []
        for r, o in rows:
            cm = np.asarray(o['ctrl_max'], float)
            Rr = L.R(r['array'], th, 'R_record')
            raw = float((cm >= th).mean()) * (1 - r['masked_frac'])
            pB.append(min(1.0, raw / Rr)); pU.append(min(1.0, raw))
            mu8 = [pr['max_unmasked'] for pr in o['probes'] if pr['max_unmasked'] is not None]
            p8B.append(min(1.0, (float(np.mean([m_ >= th for m_ in mu8])) if mu8 else 0.0) / Rr))
        obs = sum(1 for r, o in rows if r['M0'] >= th)
        e = float(sum(pB))
        res['%.2f' % th] = dict(obs=obs, exp=e, P_ge=float(poisson.sf(obs - 1, e)) if obs > 0 else 1.0, P_le=float(poisson.cdf(obs, e)),
                                exp_uncorr=float(sum(pU)), exp_8probe=float(sum(p8B)))
        print('N55-%s T>=%.1f %d windows: observed at the star %d; blank-sky predicted %.2f (uncorrected %.2f; 8 probes %.2f); P(>=obs) %.3g'
              % (tag, th, len(rows), obs, e, sum(pU), sum(p8B), res['%.2f' % th]['P_ge']))
    st = np.array([r['M0'] for r, o in rows])
    res['star_max'] = float(st.max())
    res['star_max_who'] = max(rows, key=lambda x: x[0]['M0'])[0]['key']
    res['median_rank_star_in_ctrl'] = float(np.median([float((np.asarray(o['ctrl_max']) < r['M0']).mean()) for r, o in rows]))
    res['quantiles_star'] = {q: float(np.percentile(st, q)) for q in (50, 90, 99)}
    res['quantiles_ctrl'] = {q: float(np.percentile(np.concatenate([np.asarray(o['ctrl_max'], float) for r, o in rows]), q)) for q in (50, 90, 99)}
    print('N55-%s checks: probe max dev %.2e (fail %d), star vs record M0 max dev %.2e, n_ctrl %s; star max %.2f (%s); median rank %.3f; '
          'star q %s ctrl q %s' % (tag, res['check_probe_maxdev'], fail_i, res['check_star_maxdev'], res['n_ctrl'], res['star_max'],
                                   res['star_max_who'], res['median_rank_star_in_ctrl'], res['quantiles_star'], res['quantiles_ctrl']))
    return res


PAIRS = [(BRIN[o['key']], o) for o in BRO]
MAIN = [p for p in PAIRS if br_sel(p[0])]
OUTSEL = [p for p in PAIRS if not br_sel(p[0])]
print('N55-BR selection: %d of 144 windows set limits (%s); outside: %s' % (len(MAIN), dict(collections.Counter(grp(p[0]) for p in MAIN)),
                                                                          [p[0]['key'] for p in OUTSEL]))
Y['bright'] = lr_count(MAIN, 'BR')
Y['bright']['by_group'] = collections.OrderedDict()
for g in sorted({grp(p[0]) for p in MAIN}):
    sub = [p for p in MAIN if grp(p[0]) == g]
    d = dict(n=len(sub), star_max=float(max(p[0]['M0'] for p in sub)))
    for th in (5.0, 5.5, 6.0):
        d['%.2f' % th] = dict(obs=sum(1 for r, o in sub if r['M0'] >= th),
                              exp=float(sum(min(1.0, float((np.asarray(o['ctrl_max']) >= th).mean()) * (1 - r['masked_frac']) / L.R(r['array'], th, 'R_record'))
                                            for r, o in sub)))
    Y['bright']['by_group'][g] = d
    print('N55-BR %-18s %3d windows; star max %.2f; T>=5 %d/%.2f; T>=5.5 %d/%.2f; T>=6 %d/%.2f' % (g, len(sub), d['star_max'], d['5.00']['obs'],
          d['5.00']['exp'], d['5.50']['obs'], d['5.50']['exp'], d['6.00']['obs'], d['6.00']['exp']))
# star-by-star features at T>=5 in the main row
Y['bright']['features5'] = [dict(key=r['key'], T=r['M0'], frac_ctrl_ge=float((np.asarray(o['ctrl_max']) >= r['M0']).mean()))
                            for r, o in MAIN if r['M0'] >= 5.0]
print('N55-BR features T>=5 in the main row:', Y['bright']['features5'])
assert Y['bright']['6.00']['obs'] == 0, 'URGENT: bright window that sets a limit has T>=6 at the star'
Y['bright_incl215'] = lr_count(PAIRS, 'BR+215')
V215 = json.load(open(R55R + '/v215_out_r55.json'))
Y['vega215'] = dict(key=V215['key'], nu_lo=V215['nu_lo'], nu_hi=V215['nu_hi'], star_T=V215['star']['max'], star_n_ge5=V215['star']['n_ge5'],
                    n_unmasked=V215['star']['n_unmasked'], probes_n_ge5=[p['n_ge5'] for p in V215['probes']], ctrl=V215['ctrl'],
                    freq_max_GHz=V215['freq_of_max_GHz'] / 1e9)
print('N55-VEGA215:', Y['vega215'])

# ---------------------------------------------------------------- N55-C61 (filled when r55-C posts COARSE61/VMA star + blank-sky products)
C61F = os.environ.get('N55_C61', '')            # N's own readings of C's 726 windows (lr_hyd_r55 on rawa windows_config_B)
C61SEL = os.environ.get('N55_C61_SEL', '')      # r55-C list of keys entering limits (one per line); empty -> all, PROVISIONAL
Y['c61'] = None
mu_c61 = 0.0
if C61F:
    C61IN = {r['key']: r for r in json.load(open(HERE + '/hyd55/c61_in_r55.json'))}
    C61 = json.load(_gz54.open(C61F, 'rt'))
    assert len(C61) == len(C61IN) == 726 and all(o['status'] == 'ok' for o in C61)
    selk = set(l.strip() for l in open(C61SEL) if l.strip()) if C61SEL else set(C61IN)
    VMAF = os.environ.get('N55_VMA', '')         # van Maanen's Star (Wolf 28) three added windows (r55-C vma_config; N's readings)
    if VMAF:
        VO = [o for o in json.load(open(VMAF)) if not o['key'].endswith('|c55chk')]
        assert len(VO) == 3 and all(o['status'] == 'ok' for o in VO)
        for o in VO:
            C61IN[o['key']] = dict(key=o['key'], array='12m')
            selk.add(o['key'])
        C61 = C61 + VO
        _VW = {r['key']: r for r in csv.DictReader(open(R55 + '/results/C/hyd/vma_window_limits_c55.csv'))}
        Y['vma_check_vs_C'] = [dict(key=o['key'], M0=o['star_max_unmasked'], M0_C=float(_VW[o['key']]['M0_max_unmasked']),
                                    masked=o['masked_frac_chan'], masked_C=float(_VW[o['key']]['masked_frac']), premise_C=_VW[o['key']]['premise']) for o in VO]
        print('N55-VMA check vs r55-C vma_window_limits_c55:', Y['vma_check_vs_C'])
    PC = [(dict(key=o['key'], array=C61IN[o['key']]['array'], masked_frac=o['masked_frac_chan'], M0=o['star_max_unmasked']), o)
          for o in C61 if o['key'] in selk]
    _CW = {r['key']: r for r in csv.DictReader(_gz54.open(R55 + '/results/C/hyd/coarse_window_limits_c55.csv.gz', 'rt'))}
    Y['c61_check_vs_C'] = dict(n_match=sum(1 for r, o in PC if r['key'] in _CW),
                               M0_maxdev=float(max(abs(float(_CW[r['key']]['M0_max_unmasked']) - r['M0']) for r, o in PC if r['key'] in _CW)),
                               masked_maxdev=float(max(abs(float(_CW[r['key']]['masked_frac']) - r['masked_frac']) for r, o in PC if r['key'] in _CW)))
    print('N55-C61 check vs r55-C coarse_window_limits_c55:', Y['c61_check_vs_C'])
    print('N55-C61 selection: %d of %d (%s)' % (len(PC), len(C61), 'r55-C list ' + C61SEL if C61SEL else 'ALL — PROVISIONAL until r55-C posts its list'))
    Y['c61'] = lr_count(PC, 'C61')
    Y['c61']['provisional'] = not bool(C61SEL)
    # probes whose re-search does not reproduce ctrl_max (TRAPPIST-1): prediction with those windows' 8 stored probes instead
    bad = [(r, o) for r, o in PC if any(abs(pr['max_all'] - o['ctrl_max'][int(pr['name'].split('_')[1])]) > 1e-3 for pr in o['probes'])]
    Y['c61']['probe_mismatch'] = dict(n=len(bad), systems=sorted({r['key'].split('|')[0] for r, o in bad}),
                                      exp5_ctrl=float(sum(min(1.0, float((np.asarray(o['ctrl_max']) >= 5).mean()) * (1 - r['masked_frac']) / L.R(r['array'], 5.0, 'R_record')) for r, o in bad)),
                                      exp5_8probe=float(sum(min(1.0, float(np.mean([pr['max_unmasked'] >= 5 for pr in o['probes']])) / L.R(r['array'], 5.0, 'R_record')) for r, o in bad)))
    print('N55-C61 probe mismatch:', Y['c61']['probe_mismatch'])
    assert Y['c61']['6.00']['obs'] == 0, 'URGENT: coarse T>=6 at a star outside lines (C55-C61)'
mu_br = Y['bright']['6.00']['exp']
mu_all55 = X['mu6']['all'] + mu_br + mu_c61
Y['mu6'] = dict(r54_set=X['mu6']['all'], bright=mu_br, c61=mu_c61, all=mu_all55, P0_all=float(np.exp(-mu_all55)),
                rule='a (T = 6 stands)' if mu_all55 <= 0.5 else 'URGENT (>0.5)')
print('N55-T6 RESULT: mu6 r54 set %.3f + bright %.3f + COARSE61/VMA %.3f = %.3f; P(0) %.3f; %s'
      % (X['mu6']['all'], mu_br, mu_c61, mu_all55, Y['mu6']['P0_all'], Y['mu6']['rule']))
json.dump(Y, open(os.path.join(REPRO, 'n_r55.json'), 'w'), indent=1, default=float)

# ================================================================ r55 macros (\Bb, run 5520, letters only)
B = collections.OrderedDict()


def bm(name, val, meaning, source='n_r55.py'):
    assert name.startswith('Bb') and name.isalpha(), name
    assert name not in B, name
    B[name] = dict(value=val, meaning=meaning, source=source)


BR = Y['bright']
G = BR['by_group']
bm('BbBrNWin', BR['n'], 'bright-star windows that set limits (alpha Cen A/B, Sirius A, Fomalhaut, Vega; same selection as the low-resolution row)')
bm('BbBrNCoarse', sum(v['n'] for k, v in G.items() if k.endswith('coarse')), 'of which coarse-channel windows')
bm('BbBrNFine', G['Vega fine']['n'], 'of which fine-channel windows (all Vega)')
bm('BbBrNAll', len(PAIRS), 'bright-star windows searched, including the Vega 216 GHz window that sets no limit')
for th, nm in (('5.00', 'Five'), ('5.50', 'FiveHalf'), ('6.00', 'Six')):
    bm('BbBrObs' + nm, wd(BR[th]['obs']), 'bright-star windows with a feature at the star at this threshold (outside the line mask), in words')
    bm('BbBrExp' + nm, '%.1f' % BR[th]['exp'], 'blank-sky predicted number at this threshold, bright-star windows (N54-LR recipe)')
    bm('BbBrExpUncorr' + nm, '%.1f' % BR[th]['exp_uncorr'], 'same without the simulated accuracy factor')
bm('BbBrPFiveHalf', '%.2f' % BR['5.50']['P_ge'], 'chance blank sky gives at least the observed number at T>=5.5 in the bright-star windows')
bm('BbBrPFiveHalfInv', '%.0f' % (1 / BR['5.50']['P_ge']), 'the same as one in N')
bm('BbVegaT', '%.1f' % G['Vega fine']['star_max'], 'the one bright-star feature: Vega, fine-channel window at 230.7 GHz, T')
bm('BbVegaTwo', '%.2f' % G['Vega fine']['star_max'], 'same, two decimals')
bm('BbVegaFineExpFive', '%.1f' % G['Vega fine']['5.00']['exp'], 'blank-sky predicted T>=5 features in the 12 Vega fine-channel windows')
bm('BbVegaCtrlFracGe', '%.0f' % (512 * BR['features5'][0]['frac_ctrl_ge']), 'blank-sky positions (of 512) in that window reaching the Vega feature T')
nac = G['alpha Cen A coarse']['n'] + G['alpha Cen B coarse']['n']
bm('BbAcenNWin', nac, 'alpha Cen A and B windows (all coarse) that set limits')
bm('BbAcenMaxT', '%.1f' % max(G['alpha Cen A coarse']['star_max'], G['alpha Cen B coarse']['star_max']), 'strongest reading towards alpha Cen A or B')
bm('BbAcenExpFive', '%.2f' % (G['alpha Cen A coarse']['5.00']['exp'] + G['alpha Cen B coarse']['5.00']['exp']), 'blank-sky predicted T>=5, alpha Cen A+B windows')
bm('BbBrCoarseMaxT', '%.1f' % max(v['star_max'] for k, v in G.items() if k.endswith('coarse')), 'strongest reading in any bright-star coarse window that sets a limit')
bm('BbSirMaxT', '%.1f' % G['Sirius A coarse']['star_max'], 'strongest reading towards Sirius A')
bm('BbFomMaxT', '%.1f' % G['Fomalhaut coarse']['star_max'], 'strongest reading towards Fomalhaut')
V = Y['vega215']
bm('BbVtwoT', '%.1f' % V['star_T'], 'Vega 216 GHz coarse window (sets no limit): T at the star')
bm('BbVtwoNu', '%.0f' % (0.5 * (V['nu_lo'] + V['nu_hi'])), 'its centre frequency (GHz)')
bm('BbVtwoCtrlFive', V['ctrl']['ge5'], 'its blank-sky positions (of 512) reaching T>=5')
bm('BbVtwoCtrlMed', '%.0f' % V['ctrl']['median'], 'median strongest reading at its blank-sky positions')
bm('BbVtwoStarChFive', V['star_n_ge5'], 'channels (of its unmasked channels) at T>=5 at the star')
bm('BbVtwoNCh', V['n_unmasked'], 'its unmasked channels')
mu = Y['mu6']
bm('BbMuSixAll', '%.1f' % mu['all'], 'blank-sky predicted T>=6 features off the line list, whole survey incl. bright stars and new coarse windows')
bm('BbMuSixAllTwo', '%.2f' % mu['all'], 'same, two decimals')
bm('BbMuSixBright', '%.2f' % mu['bright'], 'contribution of the bright-star windows')
bm('BbMuSixNew', '%.2f' % mu['c61'], 'contribution of the COARSE61/VMA windows (0 until r55-C posts)')
bm('BbPZeroAllPct', '%.0f' % (100 * mu['P0_all']), 'chance blank sky alone gives no T>=6 feature in the whole survey (per cent)')
if Y['c61']:
    C6 = Y['c61']
    bm('BbCNWin', C6['n'], 'COARSE61/VMA windows entering limits (r55-C selection)')
    for th, nm in (('5.00', 'Five'), ('5.50', 'FiveHalf'), ('6.00', 'Six')):
        bm('BbCObs' + nm, wd(C6[th]['obs']), 'COARSE61/VMA windows with a feature at the star at this threshold, in words')
        bm('BbCExp' + nm, '%.1f' % C6[th]['exp'], 'blank-sky predicted number at this threshold, COARSE61/VMA windows')
    bm('BbCStarMax', '%.1f' % C6['star_max'], 'strongest star reading, COARSE61/VMA windows')
    for th, nm in (('5.00', 'Five'), ('5.50', 'FiveHalf'), ('6.00', 'Six')):
        bm('BbLowAllObs' + nm, wd(X['lowres'][th]['obs'] + C6[th]['obs']), 'all coarse windows of the statistical sample (528 + new), found, in words')
        bm('BbLowAllExp' + nm, '%.1f' % (X['lowres'][th]['exp'] + C6[th]['exp']), 'same, blank-sky predicted')
    bm('BbLowAllNWin', X['lowres']['n'] + C6['n'], 'all coarse windows of the statistical sample entering limits (528 + new)')
json.dump(B, open(os.path.join(REPRO, 'macros_N.json'), 'w'), indent=1)
with open(os.path.join(REPRO, 'survey_numbers_round5520.tex'), 'w') as fh:
    fh.write('%% r55-N macros (\\Bb, run 5520), generated by code/N/n_r55.py — do not edit\n')
    for k, v in B.items():
        fh.write('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%% %s\n' % (k, k, v['value'], v['meaning'][:150]))
with open(os.path.join(REPRO, 'counts_rows_n55.csv'), 'w', newline='') as fh:
    wr = csv.writer(fh)
    wr.writerow(['row', 'windows', 'features found T>=5', 'expected T>=5', 'strongest found T>=5.5', 'expected T>=5.5', 'found T>=6', 'expected T>=6'])
    wr.writerow(['bright stars (alpha Cen A/B, Sirius A, Fomalhaut, Vega)', BR['n'], BR['5.00']['obs'], '%.1f' % BR['5.00']['exp'], BR['5.50']['obs'],
                 '%.1f' % BR['5.50']['exp'], BR['6.00']['obs'], '%.1f' % BR['6.00']['exp']])
    wr.writerow(['low-resolution windows (22 systems) [r54, unchanged]', X['lowres']['n'], X['lowres']['5.00']['obs'], '%.1f' % X['lowres']['5.00']['exp'],
                 X['lowres']['5.50']['obs'], '%.1f' % X['lowres']['5.50']['exp'], X['lowres']['6.00']['obs'], '%.1f' % X['lowres']['6.00']['exp']])
    if Y['c61']:
        C6 = Y['c61']
        wr.writerow(['coarse windows of the fine-channel systems (COARSE61 + VMA)', C6['n'], C6['5.00']['obs'], '%.1f' % C6['5.00']['exp'], C6['5.50']['obs'],
                     '%.1f' % C6['5.50']['exp'], C6['6.00']['obs'], '%.1f' % C6['6.00']['exp']])
        wr.writerow(['all coarse windows of the statistical sample', X['lowres']['n'] + C6['n']] +
                    sum([[X['lowres'][t]['obs'] + C6[t]['obs'], '%.1f' % (X['lowres'][t]['exp'] + C6[t]['exp'])] for t in ('5.00', '5.50', '6.00')], []))
print('r55 macros: %d' % len(B))

# ================================================================ r56 (rules_r56 N block: N56-K, N56-AW; N56-VC read from hyd) — prefix \Yt, run 5620
# Everything above is n_r55.py unchanged (N56-0: outputs reproduced byte-identically into results/N/repro55).
R56N = R58 + '/results/N/repro57/repro56'
Z = collections.OrderedDict()
_R_orig = L.R


def R56R(arr, th, est='R_lobo'):
    """record accuracy factor; th between 5.25 and 5.50 interpolated linearly (N56-K amendment), else record min(th, 5.5)."""
    if 5.25 < th < 5.5 - 1e-9:
        a, b = _R_orig(arr, 5.25, est), _R_orig(arr, 5.5, est)
        return a + (b - a) * (th - 5.25) / 0.25
    return _R_orig(arr, th, est)


L.R = R56R                              # wrate() looks R up in the module namespace
THS = (5.3, 5.5, 5.7)
OWX = N._OWX


def pb_ge(base, qs, n):
    """P(base + sum Bernoulli(q) >= n), exact."""
    need = n - base
    if need <= 0:
        return 1.0
    if need > len(qs):
        return 0.0
    dist = np.zeros(len(qs) + 1)
    dist[0] = 1.0
    for q in qs:
        dist[1:] = dist[1:] * (1 - q) + dist[:-1] * q
        dist[0] *= (1 - q)
    return float(dist[need:].sum())


def set_main(th):
    cert = np.zeros(512, int)
    unc = [[] for _ in range(512)]
    obs = 0
    exp = 0.0
    for w in CNTD:
        exp += L.wrate(w, th, FULL, 'B')
        if star_any(w) >= th - 1e-9 and not star_on_full(w):
            obs += 1
        if w['T'] is not None:
            assert len(w['T']) == 512
            cert += ((w['T'] >= th) & ~w['veto'][FULL])
        else:
            q = 1 - L.nc_share(w, th, FULL, 'sib')
            for s in np.where(w['vad'] >= th)[0]:
                unc[s].append(q)
    return dict(n=len(CNTD), obs=obs, exp=exp, cert=cert, unc=unc)


def set_bright(th, pairs):
    cert = np.zeros(512, int)
    unc = [[] for _ in range(512)]
    obs = 0
    exp = 0.0
    for r, o in pairs:
        cm = np.asarray(o['ctrl_max'], float)
        assert cm.size == 512
        q = 1 - r['masked_frac']
        exp += min(1.0, float((cm >= th).mean()) * q / L.R(r['array'], th, 'R_record'))
        obs += int(r['M0'] >= th)
        for s in np.where(cm >= th)[0]:
            if q >= 1 - 1e-12:
                cert[s] += 1
            else:
                unc[s].append(q)
    return dict(n=len(pairs), obs=obs, exp=exp, cert=cert, unc=unc)


def set_other(th):
    cert = np.zeros(512, int)
    unc = [[] for _ in range(512)]
    obs = 0
    exp = 0.0
    rat = NLT['%.2f' % min(th, 5.5) if th >= 5.5 else '5.50']['ratio'] if th != 5.0 else NLT['5.00']['ratio']
    chk = []
    for r in ow2:
        lo_ = min(float(r['nu_lo']), float(r['nu_hi']))
        x = OWX[(r['eb'], round(float(r['nu_lo']), 2))]
        cm = np.asarray(json.loads(x['ctrl_max']) if isinstance(x['ctrl_max'], str) else x['ctrl_max'], float)
        assert cm.size == 512
        frac = float((cm >= th).mean())
        if abs(th - 5.5) < 1e-9:
            chk.append(abs(frac - float(r['ctrl_frac_5.50'])))
        sh, how = sib_or_cov(r['system'], lo_, th, float(r['cov_full']))
        exp += min(1.0, frac / L.R(r['array'], th, 'R_record')) / rat[r['array']] * (1 - sh)
        on = bool(NC.vetoed(np.array([float(r['star_max_f'])]), float(r['v_bary']), float(r['v_sys']), 'full')[0])
        obs += int(float(r['star_max']) >= th and not on)
        for s in np.where(cm >= th)[0]:
            unc[s].append(1 - sh)
    return dict(n=len(ow2), obs=obs, exp=exp, cert=cert, unc=unc, frac_check_maxdev=max(chk) if chk else None)


def combine(parts, label, th):
    n_ = sum(p['n'] for p in parts)
    obs = sum(p['obs'] for p in parts)
    exp = sum(p['exp'] for p in parts)
    cert = sum(p['cert'] for p in parts)
    unc = [sum((p['unc'][s] for p in parts), []) for s in range(512)]
    lo = int(sum(1 for s in range(512) if cert[s] >= obs))
    hi = int(sum(1 for s in range(512) if cert[s] + len(unc[s]) >= obs))
    kexp = float(sum(pb_ge(int(cert[s]), unc[s], obs) for s in range(512)))
    mean = float(np.mean([cert[s] + sum(unc[s]) for s in range(512)]))
    n_unc = int(sum(len(u) for u in unc))
    return dict(label=label, th=th, windows=n_, obs=obs, exp=exp, P_pois=float(poisson.sf(obs - 1, exp)) if obs > 0 else 1.0,
                K_lo=lo, K_hi=hi, K_exp=kexp, survey_mean=mean, n_uncertain_hits=n_unc,
                frac_exp=kexp / 512, one_in=512 / kexp if kexp > 0 else float('inf'))


BRP = PAIRS                                   # 144 bright windows incl. the Vega 216 GHz window
BRM = MAIN                                    # 143 that set limits (Table 3 row)
V216 = [p for p in PAIRS if not br_sel(p[0])]
assert len(BRM) == 143 and len(V216) == 1 and 'X5c1f_spw22' in V216[0][0]['key']
assert len(ow2) == 115
Z['K'] = []
for th in THS:
    m_ = set_main(th)
    b_ = set_bright(th, BRM)
    b216 = set_bright(th, BRP)
    o_ = set_other(th)
    for parts, lab in (([m_], 'M'), ([m_, b_], 'V'), ([m_, b216], 'V216'), ([m_, o_], 'O'), ([m_, b_, o_], 'VO')):
        r_ = combine(parts, lab, th)
        if lab in ('O', 'VO'):
            r_['other_frac_check_maxdev'] = o_['frac_check_maxdev']
        r_['parts'] = {('main', 'bright', 'bright216', 'other')[[m_, b_, b216, o_].index(p)]: dict(obs=p['obs'], exp=p['exp'], n=p['n']) for p in parts}
        Z['K'].append(r_)
        print('N56-K %-4s T>=%.1f: %4d windows; observed %d vs expected %.2f (Poisson P(>=) %.3f); blank-sky surveys reaching %d: '
              'K_lo %d, K_hi %d, exact expectation %.1f of 512 (one in %.1f); survey mean %.2f; uncertain hits %d'
              % (lab, th, r_['windows'], r_['obs'], r_['exp'], r_['P_pois'], r_['obs'], r_['K_lo'], r_['K_hi'], r_['K_exp'],
                 r_['one_in'], r_['survey_mean'], r_['n_uncertain_hits']))
# check against the record 200 thinnings (seed 5320) at 5.5, main
_k55 = [r for r in Z['K'] if r['label'] == 'M' and r['th'] == 5.5][0]
Z['check_record_thinning'] = dict(record_K_mean=R5['std384']['K_mean'], record_K_drop=R5['std384']['K_drop'], record_K_keep=R5['std384']['K_keep'],
                                  exact=_k55['K_exp'], K_lo=_k55['K_lo'], K_hi=_k55['K_hi'], record_exp=R5['std384']['5.50']['exp'],
                                  exp=_k55['exp'], record_obs=R5['std384']['5.50']['found'], obs=_k55['obs'])
print('N56-K check vs record (384, 5.5):', Z['check_record_thinning'])
urg = [(r['label'], r['th'], r['K_lo'], round(r['K_exp'], 1)) for r in Z['K'] if r['K_exp'] <= 5 or r['K_lo'] <= 5]
Z['urgent'] = urg
print('N56-K URGENT (K_exp<=5 or K_lo<=5):', urg if urg else 'none')

# ---------------------------------------------------------------- N56-AW all-window blank-sky check
AWR = []


def aw_add(set_, key, ctrl, chan_w, role, star_T):
    c = np.asarray(ctrl, float)
    AWR.append(dict(set=set_, key=key, cls='fine' if chan_w < 1e6 else 'coarse', n=int(c.size), x=float(np.median(c)),
                    f6=float((c >= 6).mean()), f5=float((c >= 5).mean()), role=role, star_T=star_T))


CNTK = {w['key'] for w in CNTD}
for w in L.W:
    aw_add('fine main', w['key'], w['vrec_'], 0.0, 'compared (limit or coverage per record)' if w['key'] in CNTK else 'not compared (line-emission/duplicate)',
           float(w['star_T']) if w['T'] is not None else None)
_OWE = json.load(open('<work>/SETI/review_r50/results/X/ow_extract.json'))
_OWR = {(r['eb'], round(float(r['nu_lo']), 2)): r for r in csv.DictReader(open('<work>/SETI/review_r50/results/X/otherwin_windows_r50.csv'))}
for x in _OWE:
    cm = x.get('ctrl_max')
    cm = json.loads(cm) if isinstance(cm, str) else cm
    if not cm:
        continue
    r = _OWR.get((x['eb'], round(float(x['nu_lo']), 2)))
    aw_add('other observations', '%s|%s|%.3f' % (x['system'], x['eb'], float(x['nu_lo'])), cm, float(x['chan_Hz']),
           ('rclass ' + r['rclass']) if r else 'not in window table', float(x['star_max']))
for r, o in BRP:
    aw_add('bright', r['key'], o['ctrl_max'], r['chan_width_Hz'], 'limit' if br_sel(r) else 'no limit', r['M0'])
_LRI = {r['key']: r for r in json.load(open(R54 + '/code/N/hyd54/lr_in_r54.json'))}
for o in json.load(_gz54.open(R54 + '/results/N/lr_out_r54.json.gz', 'rt')):
    aw_add('coarse (22 systems)', o['key'], o['ctrl_max'], 1e9, 'limit', _LRI[o['key']]['M0'])
_C61SEL = {l_.strip() for l_ in open(R55 + '/code/N/hyd55/c61_sel_r55.txt') if l_.strip()}
for o in json.load(_gz54.open(R55 + '/results/N/c61_out_r55.json.gz', 'rt')):
    aw_add('coarse (fine-channel systems)', o['key'], o['ctrl_max'], 1e9, 'limit' if o['key'] in _C61SEL else 'outside selection', o['star_max_unmasked'])
for o in json.load(open(R55 + '/results/N/vma_out_r55.json')):
    if o['key'].endswith('c55chk'):
        continue
    aw_add('coarse (van Maanen)', o['key'], o['ctrl_max'], 1e9, 'limit', o['star_max_unmasked'])
for cls_ in ('fine', 'coarse'):
    xs = np.array([a['x'] for a in AWR if a['cls'] == cls_])
    med, mad = float(np.median(xs)), float(np.median(np.abs(xs - np.median(xs))))
    for a in AWR:
        if a['cls'] == cls_:
            a['z'] = (a['x'] - med) / (1.4826 * mad)
    Z['aw_%s' % cls_] = dict(n=int(xs.size), median=med, mad=mad, q99=float(np.percentile(xs, 99)), max=float(xs.max()))
OUTL = sorted([a for a in AWR if a['z'] > 5], key=lambda a: -a['z'])
for a in OUTL:
    a['action'] = ('REMOVE (C56-VEGA: >=10 %% of blank-sky positions T>=6 and role %s)' % a['role']) if (a['f6'] >= 0.10 and a['role'] in ('limit', 'compared (limit or coverage per record)', 'rclass limit')) \
        else 'keep and state'
Z['aw_outliers'] = OUTL
Z['aw_n'] = dict(collections.Counter(a['set'] for a in AWR))
Z['aw_counts_by_class'] = dict(collections.Counter(a['cls'] for a in AWR))
print('N56-AW windows by set:', Z['aw_n'], '| classes', {c: Z['aw_%s' % c] for c in ('fine', 'coarse')})
for a in OUTL:
    print('N56-AW OUTLIER z %.1f %-30s %s median %.2f f6 %.3f f5 %.3f role %s star %s -> %s'
          % (a['z'], a['set'], a['key'], a['x'], a['f6'], a['f5'], a['role'], a['star_T'], a['action']))
top = sorted(AWR, key=lambda a: -a['z'])[:12]
Z['aw_top12'] = top
for a in top[len(OUTL):]:
    print('N56-AW next (not outlier) z %.1f %-30s %s median %.2f f6 %.3f role %s' % (a['z'], a['set'], a['key'], a['x'], a['f6'], a['role']))
with open(os.path.join(R56N, 'allwindow_check_n56.csv'), 'w', newline='') as fh:
    wr = csv.writer(fh)
    wr.writerow(['set', 'key', 'class', 'n_blank', 'median_blank_max_T', 'robust_z', 'frac_blank_T_ge6', 'frac_blank_T_ge5', 'role', 'star_T'])
    for a in sorted(AWR, key=lambda a: -a['z']):
        wr.writerow([a['set'], a['key'], a['cls'], a['n'], '%.3f' % a['x'], '%.2f' % a['z'], '%.4f' % a['f6'], '%.4f' % a['f5'], a['role'],
                     '' if a['star_T'] is None else '%.3f' % a['star_T']])
VCF = os.environ.get('N56_VC', '')
if VCF and os.path.exists(VCF):
    Z['vc'] = json.load(open(VCF))
json.dump(Z, open(os.path.join(R56N, 'n_r56.json'), 'w'), indent=1, default=float)
L.R = _R_orig

# ---------------------------------------------------------------- r56 macros (\Yt, run 5620, letters only)
VC2F = os.environ.get('N56_VC2', '')                  # POSTHOC step-vs-continuum diagnostic (hyd56/vc2_posthoc_r56.py)
if VC2F and os.path.exists(VC2F):
    Z['vc2_posthoc'] = json.load(open(VC2F))
# descriptive: largest blank-sky median among windows that set limits, per class (from the same all-window table)
for cls_ in ('fine', 'coarse'):
    lim = [a for a in AWR if a['cls'] == cls_ and a['role'] in ('limit', 'compared (limit or coverage per record)', 'rclass limit')]
    mx = max(lim, key=lambda a: a['x'])
    Z['aw_%s' % cls_]['limit_windows'] = len(lim)
    Z['aw_%s' % cls_]['limit_max'] = dict(key=str(mx['key']), set=mx['set'], x=mx['x'], z=mx['z'], f6=mx['f6'],
                                          pct_above=100 * (mx['x'] / Z['aw_%s' % cls_]['median'] - 1))
    print('N56-AW %s: %d limit windows; largest blank-sky median %.2f (%s %s), z %.1f, %.0f per cent above the class median %.2f; f6 %.3f'
          % (cls_, len(lim), mx['x'], mx['set'], mx['key'], mx['z'], Z['aw_%s' % cls_]['limit_max']['pct_above'], Z['aw_%s' % cls_]['median'], mx['f6']))
json.dump(Z, open(os.path.join(R56N, 'n_r56.json'), 'w'), indent=1, default=float)
YT = collections.OrderedDict()


def ym(name, val, meaning, source='n_r56.py'):
    assert name.startswith('Yt') and name.isalpha(), name
    assert name not in YT, name
    YT[name] = dict(value=str(val), meaning=meaning, source=source)


def kk(lab, th):
    return [r for r in Z['K'] if r['label'] == lab and abs(r['th'] - th) < 1e-9][0]


for lab, nm in (('M', 'Main'), ('V', 'Vega'), ('O', 'Other'), ('VO', 'All')):
    for th, tn in ((5.5, ''), (5.3, 'Low'), (5.7, 'High')):
        r = kk(lab, th)
        d = {'M': 'stars (384 fine-channel windows)', 'V': 'stars + bright stars (Vega feature)', 'O': 'stars + other observations of the same stars',
             'VO': 'stars + bright stars + other observations'}[lab]
        p = 'Yt%s%s' % (tn, nm)
        ym(p + 'Win', r['windows'], '%s: windows, T>=%.1f' % (d, th))
        ym(p + 'Obs', r['obs'], '%s: windows with a feature at the star, T>=%.1f, away from listed lines' % (d, th))
        ym(p + 'ObsWord', WD.get(r['obs'], r['obs']), 'same, in words')
        ym(p + 'Exp', '%.1f' % r['exp'], '%s: expected from blank sky (record recipe), T>=%.1f' % (d, th))
        ym(p + 'Klo', r['K_lo'], '%s: blank-sky trials (of 512) reaching the observed number, every uncertain blank-sky maximum on a line' % d)
        ym(p + 'Khi', r['K_hi'], '%s: same, no uncertain blank-sky maximum on a line' % d)
        ym(p + 'Kavg', '%.0f' % r['K_exp'], '%s: same, exact average over the line-share probabilities (record: mean of 200 thinnings)' % d)
        ym(p + 'OneIn', '%.0f' % r['one_in'], '%s: about one blank-sky trial in N reaches the observed number' % d)
        ym(p + 'Pois', '%.2f' % r['P_pois'], '%s: Poisson chance of at least the observed number given the expectation (descriptive)' % d)
ym('YtSurveyMean', '%.1f' % kk('M', 5.5)['survey_mean'], 'mean number of strongest features per blank-sky trial (main, T>=5.5)')
ym('YtNoFreqWin', sum(1 for w in CNTD if w['T'] is None), 'compared windows whose blank-sky maxima have no stored frequency (line status probabilistic)')
ym('YtBrightWin', len(BRM), 'bright-star windows that set limits (Table 3 row)')
ym('YtOtherNWin', len(ow2), 'other-observation windows of the standard rule')
ym('YtMinOneIn', '%.0f' % max(r['one_in'] for r in Z['K'] if r['label'] in ('M', 'V', 'O', 'VO')), 'largest one-in-N over the variants and thresholds (most extreme)')
ym('YtMinPct', '%.0f' % (100 * min(r['frac_exp'] for r in Z['K'] if r['label'] in ('M', 'V', 'O', 'VO'))), 'smallest share of blank-sky trials reaching the observed number, per cent')
v2 = Z['vega215'] if 'vega215' in Z else Y['vega215']
ym('YtVtwoStarT', '%.1f' % v2['star_T'], 'Vega 216 GHz window: largest T at the star', 'v215_out_r55.json')
ym('YtVtwoBlankMed', '%.0f' % v2['ctrl']['median'], 'Vega 216 GHz window: median of the strongest blank-sky readings', 'v215_out_r55.json')
ym('YtVtwoBlankSixPct', '%.0f' % (100 * v2['ctrl']['ge6'] / v2['ctrl']['n']), 'Vega 216 GHz window: per cent of blank-sky positions reaching T=6', 'v215_out_r55.json')
ym('YtVtwoNch', Z['vc']['windows'][V215['key']]['nch'], 'Vega 216 GHz window: channels searched', 'vc_out_r56.json')
ym('YtVtwoChanMHz', '%.1f' % (V215['chan_width_Hz'] / 1e6), 'Vega 216 GHz window: channel width (MHz)')
ym('YtVtwoSegments', Z['vc']['windows'][V215['key']]['nb'], 'Vega 216 GHz window: baseline segments (record block median)', 'vc_out_r56.json')
_o = Z['vc']['windows'][V215['key']]
ym('YtVtwoCorr', '%.1f' % _o['corr_timemean_median'], 'Vega 216: median correlation of the time-averaged spectra between the nine stored positions', 'vc_out_r56.json')
_oc = [Z['vc']['windows'][k]['corr_timemean_median'] for k in Z['vc']['windows'] if k != V215['key']]
ym('YtVtwoCorrOtherHi', '%.2f' % max(_oc), 'same, largest in the other three Vega windows of that observation', 'vc_out_r56.json')
if 'vc2_posthoc' in Z:
    rr = [x['ratio'] for x in Z['vc2_posthoc']['spw22']['rows']]
    ym('YtVtwoStepRatio', '%.1f' % float(np.median(rr)), 'POSTHOC Vega 216: median ratio of the step (middle minus outer parts of the spectrum) to the continuum level, nine positions', 'vc2_posthoc_out_r56.json')
    ym('YtVtwoStepCorr', '%.3f' % Z['vc2_posthoc']['spw22']['corr'], 'POSTHOC Vega 216: correlation of step with continuum over the nine positions', 'vc2_posthoc_out_r56.json')
ym('YtVtwoRmsRatio', '%.1f' % (_o['rms_per_int_mJy'] / _o['rms_theory_per_int_mJy']), 'Vega 216: measured/expected noise per integration (record)', 'result.json')
ym('YtAwWin', len(AWR), 'windows in the all-window blank-sky check')
ym('YtAwFineWin', Z['aw_fine']['n'], 'fine-channel windows in the check')
ym('YtAwCoarseWin', Z['aw_coarse']['n'], 'coarse windows in the check')
ym('YtAwOutliers', len(OUTL), 'windows whose blank-sky median stands out (robust z>5)')
ym('YtAwFineMed', '%.1f' % Z['aw_fine']['median'], 'typical (median) blank-sky maximum T, fine-channel windows')
ym('YtAwCoarseMed', '%.1f' % Z['aw_coarse']['median'], 'typical blank-sky maximum T, coarse windows')
ym('YtAwLimFinePct', '%.0f' % Z['aw_fine']['limit_max']['pct_above'], 'largest excess of a limit-setting fine window over the typical level, per cent')
ym('YtAwLimCoarsePct', '%.0f' % Z['aw_coarse']['limit_max']['pct_above'], 'same, coarse windows, per cent')
ym('YtAwNextZ', '%.1f' % sorted(AWR, key=lambda a: -a['z'])[len(OUTL)]['z'], 'largest robust z among the non-outlier windows')
hdw = [a for a in OUTL if 'c26103' in str(a['key']).lower()]
if hdw:
    ym('YtAwHdMed', '%.1f' % hdw[0]['x'], 'HD 48370 CO(2-1) window (A002_Xc26103_X155a, 230.5 GHz): median blank-sky maximum T')
    ym('YtAwHdSixPct', '%.0f' % (100 * hdw[0]['f6']), 'same: per cent of blank-sky positions with T>=6')
json.dump(YT, open(os.path.join(R56N, 'macros_N.json'), 'w'), indent=1)
with open(os.path.join(R56N, 'survey_numbers_round5620.tex'), 'w') as fh:
    fh.write('%% r56-N macros (\\Yt, run 5620), generated by code/N/n_r56.py — do not edit\n')
    for k_, v in YT.items():
        fh.write('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%% %s\n' % (k_, k_, v['value'], v['meaning'][:150].replace('%', 'per cent')))
with open(os.path.join(R56N, 'count16_n56.csv'), 'w', newline='') as fh:
    wr = csv.writer(fh)
    wr.writerow(['variant', 'threshold', 'windows', 'observed', 'expected', 'K_lo_of_512', 'K_hi_of_512', 'K_average_of_512', 'one_in', 'Poisson_P_ge', 'survey_mean'])
    for r in Z['K']:
        wr.writerow([r['label'], r['th'], r['windows'], r['obs'], '%.2f' % r['exp'], r['K_lo'], r['K_hi'], '%.1f' % r['K_exp'], '%.1f' % r['one_in'],
                     '%.3f' % r['P_pois'], '%.2f' % r['survey_mean']])
print('r56 macros: %d' % len(YT))

# ================================================================ r57 (rules_r57 N block: N57-1..6, C57-BLANK step 3)
R57N = R58 + '/results/N/repro57'
Q = collections.OrderedDict()
THS57 = (5.0, 5.3, 5.5, 5.7)
_SI57 = {x['key']: i for i, x in enumerate(NC.ST['windows'])}


def unmasked(f, vb, vs):
    return ~NC.vetoed(np.atleast_1d(np.asarray(f, float)), vb, vs, FULL)


# --- N57-2 exact strongest unmasked peak per position (285 windows) from the record sp_lobo lists
EX = {}
for w in CNTD:
    if w['T'] is None:
        continue
    d = json.load(open(os.path.join(NC.LOBO, NC.ST['windows'][_SI57[w['key']]]['lobo_file'])))
    sp = d['sp_lobo']
    assert len(sp) == 513
    best = np.zeros(513)
    for e in range(513):
        if not sp[e]:
            continue
        ch = np.array([x[0] for x in sp[e]], float)
        tt = np.array([x[1] for x in sp[e]], float)
        um = unmasked(NC.chanfreq(d, ch), w['vb'], w['vs'])
        best[e] = tt[um].max() if um.any() else 0.0
        # consistency: list maximum = stored window maximum (max_lobo) and veto of that channel = record veto
        assert abs(tt.max() - d['max_lobo'][e][0]) < 1e-3
    EX[w['key']] = dict(star=best[0], pos=best[1:])
    w['_um'] = best[1:]
    w['_um_star'] = best[0]
print('N57-2 exact windows:', len(EX))


def star_main(w, th):
    """(lo, hi, old) star-side hit for main window w at th."""
    old = int(star_any(w) >= th - 1e-9 and not star_on_full(w))
    if w['T'] is not None:
        h = int(w['_um_star'] >= th - 1e-9)
        return h, h, old
    c = [o for k, o in L.OBSW.items() if k == w['k']]
    lo = int(any(o['T'] >= th - 1e-9 and unmasked([o['f']], w['vb'], w['vs'])[0] for o in c))
    if lo:
        return 1, 1, old
    amb = any(o['T'] >= th - 1e-9 and not unmasked([o['f']], w['vb'], w['vs'])[0] for o in c)
    for r in NL:
        f = L.REST[r['line']]
        if r['eb'] == w['eb'] and w['lo'] - 0.15 <= f <= w['hi'] + 0.15 and float(r['T']) >= th - 1e-9:
            amb = True
    return 0, int(amb), old


def b_main(th):
    clo, chi = np.zeros(512, int), np.zeros(512, int)
    o_lo = o_hi = o_old = 0
    e_lo = e_hi = e_old = e_sib = 0.0
    diff, amb_star, amb_win, amb_hits = [], [], 0, 0
    for w in CNTD:
        Rf = L.R(w['array'], th, 'R_lobo')
        a, b, o = star_main(w, th)
        o_lo += a; o_hi += b; o_old += o
        if a != o or b != o:
            diff.append(dict(star=w['star'], eb=w['eb'], lo=round(w['lo'], 3), new_lo=a, new_hi=b, old=o,
                             star_any=round(float(star_any(w)), 3), exact=w['T'] is not None))
        if b != a:
            amb_star.append(w['key'])
        e_old += L.wrate(w, th, FULL, 'B')
        if w['T'] is not None:
            h = w['_um'] >= th - 1e-9
            clo += h; chi += h
            e_lo += min(1.0, h.mean() / Rf); e_hi += min(1.0, h.mean() / Rf)
            e_sib += min(1.0, h.mean() / Rf)
        else:
            h = w['vad'] >= th - 1e-9
            if w['cov'][FULL] > 0:
                chi += h
                amb_win += 1
                amb_hits += int(h.sum())
                e_hi += min(1.0, h.mean() / Rf)
                e_sib += min(1.0, h.mean() * (1 - L.nc_share(w, th, FULL, 'sib')) / Rf)
            else:
                clo += h; chi += h
                e_lo += min(1.0, h.mean() / Rf); e_hi += min(1.0, h.mean() / Rf)
                e_sib += min(1.0, h.mean() / Rf)
    return dict(n=len(CNTD), clo=clo, chi=chi, o_lo=o_lo, o_hi=o_hi, o_old=o_old, e_lo=e_lo, e_hi=e_hi, e_old=e_old, e_sib=e_sib,
                diff=diff, amb_star=amb_star, amb_win=amb_win, amb_hits=amb_hits,
                n_maskfree99=sum(1 for w in CNTD if w['T'] is None and w['cov'][FULL] == 0))


def b_bright(th, pairs):
    clo, chi = np.zeros(512, int), np.zeros(512, int)
    obs = 0
    e_lo = e_hi = e_old = 0.0
    amb_win = amb_hits = 0
    for r, o in pairs:
        cm = np.asarray(o['ctrl_max'], float)
        h = cm >= th
        Rf = L.R(r['array'], th, 'R_record')
        e_old += min(1.0, float(h.mean()) * (1 - r['masked_frac']) / Rf)
        obs += int(r['M0'] >= th)
        chi += h
        e_hi += min(1.0, float(h.mean()) / Rf)
        if r['masked_frac'] > 0:
            amb_win += 1
            amb_hits += int(h.sum())
        else:
            clo += h
            e_lo += min(1.0, float(h.mean()) / Rf)
    return dict(n=len(pairs), clo=clo, chi=chi, o_lo=obs, o_hi=obs, o_old=obs, e_lo=e_lo, e_hi=e_hi, e_old=e_old, amb_win=amb_win,
                amb_hits=amb_hits, diff=[])


def b_other(th):
    clo, chi = np.zeros(512, int), np.zeros(512, int)
    o_lo = o_hi = o_old = 0
    e_lo = e_hi = e_old = 0.0
    rat = NLT['%.2f' % min(th, 5.5) if th >= 5.5 else '5.50']['ratio'] if th != 5.0 else NLT['5.00']['ratio']
    amb_win = amb_hits = 0
    diff = []
    for r in ow2:
        lo_ = min(float(r['nu_lo']), float(r['nu_hi']))
        x = OWX[(r['eb'], round(float(r['nu_lo']), 2))]
        cm = np.asarray(json.loads(x['ctrl_max']) if isinstance(x['ctrl_max'], str) else x['ctrl_max'], float)
        h = cm >= th
        Rf = L.R(r['array'], th, 'R_record')
        sh, how = sib_or_cov(r['system'], lo_, th, float(r['cov_full']))
        e_old += min(1.0, float(h.mean()) / Rf) / rat[r['array']] * (1 - sh)
        vb_, vs_ = float(r['v_bary']), float(r['v_sys'])
        on = bool(NC.vetoed(np.array([float(r['star_max_f'])]), vb_, vs_, 'full')[0])
        old = int(float(r['star_max']) >= th and not on)
        o_old += old
        if x.get('feats') is not None:
            ft = [f_ for f_ in x['feats'] if f_[0] >= th - 1e-9]
            hit = int(any(unmasked([f_[2]], vb_, vs_)[0] for f_ in ft))
            a = b = hit
        else:
            a = old
            b = int(float(r['star_max']) >= th)
        o_lo += a; o_hi += b
        if a != old or b != old:
            diff.append(dict(system=r['system'], eb=r['eb'], lo=round(lo_, 3), new_lo=a, new_hi=b, old=old))
        chi += h
        e_hi += min(1.0, float(h.mean()) / Rf) / rat[r['array']]
        if float(r['cov_full']) > 0:
            amb_win += 1
            amb_hits += int(h.sum())
        else:
            clo += h
            e_lo += min(1.0, float(h.mean()) / Rf) / rat[r['array']]
    return dict(n=len(ow2), clo=clo, chi=chi, o_lo=o_lo, o_hi=o_hi, o_old=o_old, e_lo=e_lo, e_hi=e_hi, e_old=e_old, amb_win=amb_win,
                amb_hits=amb_hits, diff=diff)


CARR = {}


def b_comb(parts, lab, th):
    clo = sum(p['clo'] for p in parts)
    chi = sum(p['chi'] for p in parts)
    o_lo = sum(p['o_lo'] for p in parts)
    o_hi = sum(p['o_hi'] for p in parts)
    o_old = sum(p['o_old'] for p in parts)
    CARR[(lab, th)] = (clo, chi)
    return dict(label=lab, th=th, windows=sum(p['n'] for p in parts), obs_lo=o_lo, obs_hi=o_hi, obs_old=o_old,
                exp_lo=sum(p['e_lo'] for p in parts), exp_hi=sum(p['e_hi'] for p in parts), exp_old=sum(p['e_old'] for p in parts),
                K_lo=int((clo >= o_hi).sum()), K_hi=int((chi >= o_lo).sum()),
                amb_windows=sum(p['amb_win'] for p in parts), amb_hits=sum(p['amb_hits'] for p in parts),
                P_lo=float(poisson.sf(o_hi - 1, sum(p['e_lo'] for p in parts))) if o_hi > 0 else 1.0,
                P_hi=float(poisson.sf(o_lo - 1, sum(p['e_hi'] for p in parts))) if o_lo > 0 else 1.0)


L.R = R56R                              # N57-4: 5.3 interpolated as N56 (restored below)
Q['K'] = []
Q['diff'] = {}
Q['info_sib'] = {}
for th in THS57:
    m_ = b_main(th)
    b_ = b_bright(th, BRM)
    o_ = b_other(th)
    Q['diff']['%.1f' % th] = dict(main=m_['diff'], other=o_['diff'], main_amb_star=m_['amb_star'])
    # information only: r56 sibling weighting kept for the 99 windows, exact rule on the 285 (expected count)
    Q['info_sib']['%.1f' % th] = dict(exp_sib_exact285=m_['e_sib'], exp_old=m_['e_old'], n_maskfree99=m_['n_maskfree99'])
    for parts, lab in (([m_], 'M'), ([m_, b_], 'V'), ([m_, o_], 'O'), ([m_, b_, o_], 'VO')):
        r_ = b_comb(parts, lab, th)
        r_['parts'] = {nm: dict(n=p['n'], obs_lo=p['o_lo'], obs_hi=p['o_hi'], exp_lo=p['e_lo'], exp_hi=p['e_hi'], amb_windows=p['amb_win'],
                                amb_hits=p['amb_hits']) for nm, p in zip(('main', 'bright', 'other'), (m_, b_, o_)) if p in parts}
        Q['K'].append(r_)
        print('N57-K %-3s T>=%.1f: %4d windows; observed %d-%d (old rule %d); expected %.2f-%.2f (r56 recipe %.2f); blank-sky trials of 512 '
              'reaching it: %d-%d; ambiguous windows %d (hits %d); Poisson P(>=) %.3f-%.3f'
              % (lab, th, r_['windows'], r_['obs_lo'], r_['obs_hi'], r_['obs_old'], r_['exp_lo'], r_['exp_hi'], r_['exp_old'], r_['K_lo'],
                 r_['K_hi'], r_['amb_windows'], r_['amb_hits'], r_['P_lo'], r_['P_hi']))
    print('N57-diff T>=%.1f main star-side changes %s; other %s; info exp (sibling weighting on 99, exact 285) %.2f, mask-free 99-windows %d'
          % (th, m_['diff'], o_['diff'], m_['e_sib'], m_['n_maskfree99']))
L.R = _R_orig
# reproduction check: the old-recipe expectation must equal r56 (5.3/5.5/5.7) and the record S0 at 5.0
for r_ in Q['K']:
    z_ = [x for x in Z['K'] if x['label'] == r_['label'] and abs(x['th'] - r_['th']) < 1e-9]
    if z_:
        assert abs(z_[0]['exp'] - r_['exp_old']) < 1e-9 and z_[0]['obs'] == r_['obs_old'], (r_['label'], r_['th'])
_m50 = [r for r in Q['K'] if r['label'] == 'M' and r['th'] == 5.0][0]
S0 = R5['std384']
print('N57 check: r53 S0 5.00 exp %.3f found %d vs old-recipe here %.3f / %d' % (S0['5.00']['exp'], S0['5.00']['found'], _m50['exp_old'], _m50['obs_old']))
Q['check_S0_500'] = dict(S0_exp=S0['5.00']['exp'], S0_found=S0['5.00']['found'], here_exp_old=_m50['exp_old'], here_obs_old=_m50['obs_old'])
Q['urgent'] = [(r['label'], r['th'], r['K_lo']) for r in Q['K'] if r['K_lo'] <= 5]
_m55 = [r for r in Q['K'] if r['label'] == 'M' and r['th'] == 5.5][0]
Q['urgent_obs'] = dict(m55=(_m55['obs_lo'], _m55['obs_hi'], 6), m50=(_m50['obs_lo'], _m50['obs_hi'], 31))
print('N57 URGENT K_lo<=5:', Q['urgent'] or 'none', '| obs vs record (5.5: 6, 5.0: 31):', Q['urgent_obs'])
# --- POSTHOC (labelled; not pre-registered): star side of the 99 windows from the COMPLETE record star-candidate list
# (kin_r46 cands: every feature T>=5 off the short line list, several per window allowed). Completeness tested on the 285 windows with
# peak lists (n57_posthoc_cand.py: 32 windows agree, 0 differ). Strongest unmasked at the star = largest listed candidate unmasked under
# the full rule. Blank-sky side unchanged (bounds).
_KC = {}
for c in NC.KIN['cands']:
    _KC.setdefault(c['eb'], []).append(c)
Q['posthoc_star'] = []
for th in THS57:
    op = 0
    for w in CNTD:
        if w['T'] is not None:
            op += int(w['_um_star'] >= th - 1e-9)
        else:
            cs = [c for c in _KC.get(w['eb'], []) if w['lo'] - 0.011 <= c['f_topo'] <= w['hi'] + 0.011]
            op += int(any(c['T'] >= th - 1e-9 and unmasked([c['f_topo']], w['vb'], w['vs'])[0] for c in cs))
    for lab in ('M', 'V', 'O', 'VO'):
        r_ = [x for x in Q['K'] if x['label'] == lab and abs(x['th'] - th) < 1e-9][0]
        extra = r_['obs_lo'] - [x for x in Q['K'] if x['label'] == 'M' and abs(x['th'] - th) < 1e-9][0]['obs_lo']
        o_ = op + extra
        clo, chi = CARR[(lab, th)]
        d_ = dict(label=lab, th=th, obs=o_, K_lo=int((clo >= o_).sum()), K_hi=int((chi >= o_).sum()))
        Q['posthoc_star'].append(d_)
        print('N57-POSTHOC star from complete candidate list %-3s T>=%.1f: observed %d; trials of 512 reaching it %d-%d'
              % (lab, th, o_, d_['K_lo'], d_['K_hi']))
json.dump(Q, open(os.path.join(R57N, 'n_r57.json'), 'w'), indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else float(o))

# --- macros \Zk (letters only)
ZK = collections.OrderedDict()


def zm(name, val, meaning, source='n_r57.py'):
    assert name.startswith('Zk') and name.isalpha(), name
    ZK[name] = dict(value=str(val), meaning=meaning, source=source)


WD57 = {0: 'none', 1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten', 11: 'eleven',
        12: 'twelve'}
DESC = {'M': 'stars (384 fine-channel windows)', 'V': 'stars + bright stars that set limits', 'O': 'stars + other observations of the same stars',
        'VO': 'stars + bright stars + other observations'}
for lab, nm in (('M', 'Main'), ('V', 'Bright'), ('O', 'Other'), ('VO', 'All')):
    for th, tn in ((5.0, 'Five'), (5.3, 'Low'), (5.5, ''), (5.7, 'High')):
        r = [x for x in Q['K'] if x['label'] == lab and abs(x['th'] - th) < 1e-9][0]
        p = 'Zk%s%s' % (tn, nm)
        d = '%s, T>=%.1f' % (DESC[lab], th)
        zm(p + 'Win', r['windows'], d + ': windows')
        zm(p + 'ObsLo', r['obs_lo'], d + ': windows whose strongest feature away from listed lines reaches T (lower bound)')
        zm(p + 'ObsHi', r['obs_hi'], d + ': same, upper bound (equal to lower unless a star reading is ambiguous)')
        zm(p + 'ObsWord', WD57.get(r['obs_lo'], r['obs_lo']), 'same (lower), in words')
        zm(p + 'ExpLo', '%.1f' % r['exp_lo'], d + ': expected from blank sky, every ambiguous blank-sky maximum on a line (lower bound)')
        zm(p + 'ExpHi', '%.1f' % r['exp_hi'], d + ': expected from blank sky, every ambiguous maximum off the lines (upper bound)')
        zm(p + 'Klo', r['K_lo'], d + ': blank-sky trials of 512 reaching the observed number, lower bound')
        zm(p + 'Khi', r['K_hi'], d + ': same, upper bound')
        zm(p + 'OneInLo', '%.0f' % (512 / r['K_hi']) if r['K_hi'] else 'inf', d + ': one trial in N (from the upper bound of trials)')
        zm(p + 'OneInHi', '%.0f' % (512 / r['K_lo']) if r['K_lo'] else 'inf', d + ': one trial in N (from the lower bound of trials)')
        zm(p + 'AmbWin', r['amb_windows'], d + ': windows whose blank-sky maxima may lie on a line (no stored frequency or no peak list)')
for d_ in Q['posthoc_star']:
    nm = {'M': 'Main', 'V': 'Bright', 'O': 'Other', 'VO': 'All'}[d_['label']]
    tn = {5.0: 'Five', 5.3: 'Low', 5.5: '', 5.7: 'High'}[d_['th']]
    d = 'POSTHOC star side from the complete record candidate list; %s, T>=%.1f' % (DESC[d_['label']], d_['th'])
    zm('ZkPost%s%sObs' % (tn, nm), d_['obs'], d + ': windows whose strongest feature away from listed lines reaches T')
    zm('ZkPost%s%sKlo' % (tn, nm), d_['K_lo'], d + ': blank-sky trials of 512 reaching it, lower bound')
    zm('ZkPost%s%sKhi' % (tn, nm), d_['K_hi'], d + ': same, upper bound')
    zm('ZkPost%s%sOneInLo' % (tn, nm), '%.0f' % (512 / d_['K_hi']) if d_['K_hi'] else 'inf', d + ': one trial in N (upper bound of trials)')
    zm('ZkPost%s%sOneInHi' % (tn, nm), '%.0f' % (512 / d_['K_lo']) if d_['K_lo'] else 'inf', d + ': one trial in N (lower bound of trials)')
zm('ZkExactWin', len(EX), 'compared windows with every blank-sky peak (T>=4) stored with its frequency: strongest unmasked peak exact')
zm('ZkNoFreqWin', sum(1 for w in CNTD if w['T'] is None), 'compared windows with blank-sky maxima only (no frequency)')
zm('ZkNoFreqMaskFree', Q['info_sib']['5.5']['n_maskfree99'], 'of those, windows with no masked channel (maxima exact)')
zm('ZkTrials', 512, 'blank-sky trials (positions per window)')
json.dump(ZK, open(os.path.join(R57N, 'macros_N.json'), 'w'), indent=1)
with open(os.path.join(R57N, 'survey_numbers_round5720.tex'), 'w') as fh:
    fh.write('%% r57-N macros (\\Zk, run 5720), generated by code/N/n_r57.py — do not edit\n')
    for k_, v in ZK.items():
        fh.write('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%% %s\n' % (k_, k_, v['value'], v['meaning'][:150].replace('%', 'per cent')))
with open(os.path.join(R57N, 'blank_bounds_n57.csv'), 'w', newline='') as fh:
    wr = csv.writer(fh)
    wr.writerow(['variant', 'threshold', 'windows', 'observed_lo', 'observed_hi', 'observed_r56_rule', 'expected_lo', 'expected_hi',
                 'expected_r56_recipe', 'trials_lo_of_512', 'trials_hi_of_512', 'ambiguous_windows', 'ambiguous_hits'])
    for r in Q['K']:
        wr.writerow([r['label'], r['th'], r['windows'], r['obs_lo'], r['obs_hi'], r['obs_old'], '%.2f' % r['exp_lo'], '%.2f' % r['exp_hi'],
                     '%.2f' % r['exp_old'], r['K_lo'], r['K_hi'], r['amb_windows'], r['amb_hits']])
print('r57 macros: %d' % len(ZK))

T3 = collections.OrderedDict()
CT0b = json.load(open(NC.R47 + '/results/N/ctrlstars_n47.json'))
_cobs = [o for o in CT0b['obs'] if o['cls'] == 'A']
for th in (5.0, 5.5):
    tk = '%.2f' % th
    rows = collections.OrderedDict()
    # 1 stars, fine (Version A: POSTHOC exact star side)
    kM = [x for x in Q['K'] if x['label'] == 'M' and abs(x['th'] - th) < 1e-9][0]
    pM = [x for x in Q['posthoc_star'] if x['label'] == 'M' and abs(x['th'] - th) < 1e-9][0]
    rows['Fine'] = dict(win=kM['windows'], obs=pM['obs'], obs_old=kM['obs_old'], lo=kM['exp_lo'], hi=kM['exp_hi'], old=kM['exp_old'])
    # 2 stars, coarse (528 N54 windows + 727 C61/VMA)
    cw = [(LRIN[o['key']], o) for o in LRO] + list(PC)
    lo = hi = old = 0.0
    obs = 0
    for r, o in cw:
        cm = np.asarray(o['ctrl_max'], float)
        Rr = L.R(r['array'], th, 'R_record')
        f_ = float((cm >= th).mean())
        old += min(1.0, f_ * (1 - r['masked_frac']) / Rr)
        hi += min(1.0, f_ / Rr)
        lo += min(1.0, f_ / Rr) if r['masked_frac'] == 0 else 0.0
        obs += int(r['M0'] >= th)
    rows['Coarse'] = dict(win=len(cw), obs=obs, obs_old=obs, lo=lo, hi=hi, old=old)
    # 3 bright stars alone
    b_ = b_bright(th, BRM)
    rows['Bright'] = dict(win=b_['n'], obs=b_['o_lo'], obs_old=b_['o_old'], lo=b_['e_lo'], hi=b_['e_hi'], old=b_['e_old'])
    # 4 other observations alone
    o_ = b_other(th)
    rows['Other'] = dict(win=o_['n'], obs=o_['o_lo'], obs_hi=o_['o_hi'], obs_old=o_['o_old'], lo=o_['e_lo'], hi=o_['e_hi'], old=o_['e_old'])
    # 5 comparison stars (record ok2 rows, CT0 feature list)
    rat = NLT[tk]['ratio']
    lo = hi = old = 0.0
    obs = obs_old = 0
    for r in ok2:
        base = min(1.0, r['p'][tk] / L.R(r['array'], th, 'R_record')) / rat[r['array']]
        cv = comp_cov(r)
        old += base * (1 - cv)
        hi += base
        lo += base if cv == 0 else 0.0
        fo = [o for o in _cobs if o['eb'] == r['eb'] and abs(o['win'] - r['lo']) < 1e-6]
        obs += int(any(o['T'] >= th and not NC.vetoed(np.array([o['f_topo']]), 0.0, float(r['v_used']), 'full')[0] for o in fo))
        if fo:
            top = max(fo, key=lambda o: o['T'])
            obs_old += int(top['T'] >= th and not NC.vetoed(np.array([top['f_topo']]), 0.0, float(r['v_used']), 'full')[0])
    assert obs_old == CTL[tk]['comparison'][0] and abs(old - CTL[tk]['comparison'][1]) < 1e-9, ('comp repro', obs_old, old, CTL[tk]['comparison'])
    rows['Comp'] = dict(win=len(ok2), obs=obs, obs_old=obs_old, lo=lo, hi=hi, old=old)
    # 6 no nearby star: record events outside the line mask at channel level -> no ambiguous maxima (Lo = Hi)
    so, se, se_raw, nsf = NLT[tk]['starfree']
    rows['Free'] = dict(win=nsf, obs=so, obs_old=so, lo=se, hi=se, old=se)
    # reproduction checks against the v4.56 table sources
    assert abs(rows['Other']['old'] - CTL[tk]['other'][1]) < 1e-9 and rows['Other']['obs_old'] == CTL[tk]['other'][0]
    assert abs(rows['Fine']['old'] - (S4[tk]['exp'])) < 1e-9 and rows['Fine']['obs_old'] == S4[tk]['found']
    T3[tk] = rows
    for k_, v in rows.items():
        print('N57-T3 T>=%.1f %-6s windows %4d found %d (v4.56 rule %d) expected %.2f-%.2f (v4.56 %.2f)'
              % (th, k_, v['win'], v['obs'], v['obs_old'], v['lo'], v['hi'], v['old']))
_cm = {'5.00': X['lowres']['5.00']['exp'] + Y['c61']['5.00']['exp'], '5.50': X['lowres']['5.50']['exp'] + Y['c61']['5.50']['exp']}
print('N57-T3 coarse repro vs record BbLowAllExp:', {k: (round(_cm[k], 4), round(T3[k]['Coarse']['old'], 4)) for k in _cm})
Q['T3'] = T3
json.dump(Q, open(os.path.join(R57N, 'n_r57.json'), 'w'), indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else float(o))
DSC = dict(Fine='stars, fine channels', Coarse='stars, coarse channels', Bright='bright stars alone', Other='other observations alone',
           Comp='comparison stars', Free='no nearby star')
body = []
for k_ in T3['5.00']:
    cells = []
    for tk, tn in (('5.00', 'Five'), ('5.50', 'Half')):
        v = T3[tk][k_]
        p = 'ZkTab%s%s' % (k_, tn)
        zm(p + 'Obs', v['obs'], 'Table 3, %s, T>=%s: windows whose strongest feature away from listed lines reaches T (strongest unmasked rule)' % (DSC[k_], tk))
        zm(p + 'ExpLo', '%.1f' % v['lo'], 'Table 3, %s, T>=%s: expected from blank sky, ambiguous maxima on a line (lower bound)' % (DSC[k_], tk))
        zm(p + 'ExpHi', '%.1f' % v['hi'], 'Table 3, %s, T>=%s: expected from blank sky, ambiguous maxima off the lines (upper bound)' % (DSC[k_], tk))
        ex = ('\\%sExpLo' % p) if '%.1f' % v['lo'] == '%.1f' % v['hi'] else ('\\%sExpLo--\\%sExpHi' % (p, p))
        cells += ['\\%sObs' % p, ex]
    zm('ZkTab%sWin' % k_, '{:,}'.format(T3['5.00'][k_]['win']), 'Table 3, %s: windows' % DSC[k_])
    body.append('%s & \\ZkTab%sWin & %s \\\\' % (DSC[k_][0].upper() + DSC[k_][1:], k_, ' & '.join(cells)))
json.dump(ZK, open(os.path.join(R57N, 'macros_N.json'), 'w'), indent=1)
with open(os.path.join(R57N, 'survey_numbers_round5720.tex'), 'w') as fh:
    fh.write('%% r57-N macros (\\Zk, run 5720), generated by code/N/n_r57.py — do not edit\n')
    for k_, v in ZK.items():
        fh.write('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%% %s\n' % (k_, k_, v['value'], v['meaning'][:150].replace('%', 'per cent')))
with open(os.path.join(R57N, 'tab3_upper_N57.tex'), 'w') as fh:
    fh.write('% GENERATED by review_r57/code/N/n_r57.py (N57-7) -- do not hand-edit; needs survey_numbers_round5720.tex\n')
    fh.write('\\setlength{\\tabcolsep}{2.5pt}\n\\begin{tabular}{@{}lrrrrr@{}}\n\\hline\n')
    fh.write(' & Windows & \\multicolumn{2}{c}{Features ($T\\ge5$)} & \\multicolumn{2}{c}{Strongest ($T\\ge5.5$)} \\\\\n')
    fh.write(' & & found & expected & found & expected \\\\\n\\hline\n')
    fh.write('\n'.join(body) + '\n\\hline\n\\end{tabular}\n')
print('N57-7 macros total %d' % len(ZK))

# ================================================================ r58 (rules_r58 N58-0..5): state snapshot + r58 block (n58_block.py)
import pickle as _pk58s                                                    # noqa: E402
_pk58s.dump(dict(Q=Q, CARR=CARR, CNTD=CNTD, BRM=BRM, _SI57=_SI57), open(TMP + '/state58.pkl', 'wb'))
exec(open(os.path.join(HERE, 'n58_block.py')).read())
