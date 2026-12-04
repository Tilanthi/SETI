#!/usr/bin/env python3
r"""r37-A1 summary: per-crossing and per-block tables, old (discovery-drift)
vs new (stationary) readings, sensitivity variants (a) mid and (b) swept, the
track-difference figures and the HD 14055 follow-up bounds.

Run from the sandbox chain dir (needs epochs_r14 for the separation rule).
Usage: r37_summary.py <stat_census.json> <stationary recur_v411.json> <frozen recur_v411.json> <outdir>
"""
import csv
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.getcwd())
import epochs_r14 as ep  # noqa

STAT, NEW, OLD, OUTD = sys.argv[1:5]
S = json.load(open(STAT))
N = json.load(open(NEW))
O = json.load(open(OLD))
LED = json.load(open('ledger.json'))
UNATTR = {(r['eb'], round(float(r['freq']), 4)) for r in LED['rows'] if not r['attributed']}
FST = {(r['eb'], round(float(r['freq']), 4)): r['frame']['f_stellar'] for r in LED['rows']}
TRIG = 5.0
SR = {(r['cid'], r['eb'], r['stem']): r for r in S['rows']}


def phi(x):
    return 0.5 * math.erfc(-x / math.sqrt(2.0))


def blocks(c):
    return [b for b in c.get('blocks', []) if not b.get('bad_weight_product') and ep.confirms(c['eb'], b['eb'])]


def comb(c, bl, ka='amp_mJy', ks='sig_mJy'):
    S_ = c['discovery']['amp_mJy']
    Ts = c['discovery']['T_matched']
    sd = c['discovery']['sig_mJy']
    w = np.array([1.0 / b[ks] ** 2 for b in bl])
    a = np.array([b[ka] for b in bl])
    sb = 1.0 / math.sqrt(w.sum())
    ab = float((a * w).sum() / w.sum())
    return dict(n=len(bl), sbar=sb, abar=ab, T_pers=S_ / sb, T_rep=ab / sb,
                f5=(ab / sb + TRIG) / (S_ / sb),
                excl=(S_ - ab) / math.sqrt(sd * sd + sb * sb),
                p_S=phi(S_ / sb - TRIG), p_trig=phi(S_ / sb * TRIG / Ts - TRIG))


def med(v):
    s = sorted(v)
    n = len(s)
    return s[n // 2] if n % 2 else 0.5 * (s[n // 2 - 1] + s[n // 2])


per, blk = [], []
for cid, c in N['crossings'].items():
    if c['status'] != 'ok':
        per.append(dict(cid=cid, star=c['star'], eb=c['eb'], freq_GHz=c['freq_GHz'],
                        status=c['status']))
        continue
    co = O['crossings'][cid]
    bn, bo = blocks(c), blocks(co)
    key = (c['eb'], round(float(c['freq_GHz']), 4))
    row = dict(cid=cid, star=c['star'], eb=c['eb'], freq_GHz=c['freq_GHz'],
               f_stellar_GHz=FST.get(key), unattributed=key in UNATTR,
               status=c['status'], T_star=c['discovery']['T_matched'],
               S_mJy=c['discovery']['amp_mJy'], sig_disc_mJy=c['discovery']['sig_mJy'],
               drift_disc_Hz_s=c['discovery']['drift_Hz_s'],
               n_sep=len(bn))
    if bn:
        a, b = comb(c, bn), comb(co, bo)
        row.update({'new_' + k: v for k, v in a.items()})
        row.update({'old_' + k: v for k, v in b.items()})
        row['new_T_max_block'] = max(x['T_matched'] for x in bn)
        row['old_T_max_block'] = max(x['T_matched'] for x in bo)
        row['new_T_anydrift_max'] = max(x['T_bestdrift_pub'] for x in bn)
        row['nearest_sep_h'] = min(bn, key=lambda x: abs(x['sep_from_discovery_h']))['sep_from_discovery_h']
        # (a) mid-time stellar frequency
        sb = [SR[(cid, x['eb'], x['stem'])] for x in bn]
        if all(s.get('mid_status') == 'ok' for s in sb):
            m = comb(c, sb, 'mid_amp_mJy', 'mid_sig_mJy')
            row.update(mid_T_rep=m['T_rep'], mid_f5=m['f5'], mid_T_pers=m['T_pers'])
        # (b) swept: combine per stellar-frame frequency step
        cw = set(s['swept']['step_Hz'] for s in sb)
        flo = sb[0]['swept']['f_stel_lo_Hz']
        step = min(cw)
        nk = max(len(s['swept']['readings']) for s in sb)
        best = None
        allT = []
        for k in range(int(nk * max(cw) / step) + 1):
            f = flo + k * step
            num = den = 0.0
            ok = True
            for s in sb:
                kk = int(round((f - flo) / s['swept']['step_Hz']))
                rd = s['swept']['readings']
                if kk >= len(rd) or rd[kk] is None:
                    ok = False
                    break
                w = 1.0 / rd[kk][1] ** 2
                num += rd[kk][0] * w
                den += w
            if not ok or den == 0:
                continue
            T = num / den * math.sqrt(den)
            allT.append(T)
            f5 = (T + TRIG) / (row['S_mJy'] * math.sqrt(den))
            if best is None or abs(T) > abs(best[0]):
                best = (T, f5, k)
        if best:
            row.update(swept_n=len(allT), swept_maxabs_T_rep=best[0], swept_f5_at_max=best[1],
                       swept_max_f5=max((t + TRIG) for t in allT) / row['new_T_pers'],
                       swept_T_rep_max=max(allT), swept_T_rep_min=min(allT))
        # track difference
        row['stat_track_drift_Hz_s_lo'] = min(SR[(cid, x['eb'], x['stem'])]['track_drift_Hz_s'] for x in bn)
        row['stat_track_drift_Hz_s_hi'] = max(SR[(cid, x['eb'], x['stem'])]['track_drift_Hz_s'] for x in bn)
        row['stat_track_chan_span_maxabs'] = max(abs(SR[(cid, x['eb'], x['stem'])]['track_chan_span']) for x in bn)
        row['old_track_chan_span_maxabs'] = max(abs(SR[(cid, x['eb'], x['stem'])].get('disc_chan_span', 0)) for x in bn)
    per.append(row)
    for x in c.get('blocks', []):
        s = SR[(cid, x['eb'], x['stem'])]
        blk.append(dict(cid=cid, star=c['star'], disc_eb=c['eb'], freq_GHz=c['freq_GHz'], eb=x['eb'],
                        spw=x.get('spw'), separated=ep.confirms(c['eb'], x['eb']),
                        bad_weight=bool(x.get('bad_weight_product')),
                        sep_from_discovery_h=x['sep_from_discovery_h'], chanw_Hz=x['chanw_Hz'],
                        n_int=x['n_int'], dur_s=s['t_end_mjdsec'] - s['t_start_mjdsec'],
                        f_here_first_GHz=s['f_here_first_GHz'], f_here_last_GHz=s['f_here_last_GHz'],
                        chan_first=s['chan_first'], chan_last=s['chan_last'],
                        n_chan_visited=s['n_chan_visited'],
                        stat_track_drift_Hz_s=s['track_drift_Hz_s'],
                        stat_track_chan_span=s['track_chan_span'],
                        n_int_used=s['n_int_used'],
                        amp_mJy=s['amp_mJy'], sig_mJy=s['sig_mJy'], T=s['T_matched'],
                        ctrl_T_max=s['ctrl_T_max'], T_anydrift_at_cell=s['T_bestdrift_pub'],
                        mid_T=s.get('mid_T_matched'),
                        old_chan=s.get('disc_chan'), old_drift_Hz_s=s.get('disc_drift_Hz_s'),
                        old_chan_span=s.get('disc_chan_span'),
                        old_amp_mJy=s.get('disc_amp_mJy'), old_sig_mJy=s.get('disc_sig_mJy'),
                        old_T=s.get('disc_T_matched')))

os.makedirs(OUTD, exist_ok=True)
for name, rows in (('recurrence_tests_stationary.csv', per), ('repeat_epoch_readings_stationary.csv', blk)):
    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(os.path.join(OUTD, name), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        for r in rows:
            w.writerow({k: (('%.6g' % v) if isinstance(v, float) else v) for k, v in r.items()})

# ---------------------------------------------------- headline aggregates
U = [r for r in per if r.get('unattributed') and r.get('n_sep')]
out = {}
for tag in ('old', 'new'):
    f5 = [r[tag + '_f5'] for r in U]
    out[tag] = dict(n=len(U), n_f5_below1=sum(1 for f in f5 if f < 1.0), median_f5=med(f5),
                    n_ptrig_below90=sum(1 for r in U if r[tag + '_p_trig'] < 0.9),
                    n_pS_below90=sum(1 for r in U if r[tag + '_p_S'] < 0.9),
                    T_max_block=max(r[tag + '_T_max_block'] for r in U),
                    T_rep_max=max(r[tag + '_T_rep'] for r in U),
                    n_f5_le_half=sum(1 for f in f5 if f <= 0.5))
out['mid'] = dict(median_f5=med([r['mid_f5'] for r in U if 'mid_f5' in r]),
                  n_f5_below1=sum(1 for r in U if r.get('mid_f5', 9) < 1.0),
                  T_rep_max=max(r['mid_T_rep'] for r in U if 'mid_T_rep' in r))
out['swept'] = dict(maxabs_T_rep=max((abs(r['swept_maxabs_T_rep']) for r in U if 'swept_maxabs_T_rep' in r)),
                    T_rep_max=max(r['swept_T_rep_max'] for r in U if 'swept_T_rep_max' in r),
                    n_reach_trig=sum(1 for r in U if r.get('swept_T_rep_max', 0) >= TRIG),
                    n_swept_f5_below1=sum(1 for r in U if r.get('swept_max_f5', 9) < 1.0),
                    median_swept_max_f5=med([r['swept_max_f5'] for r in U if 'swept_max_f5' in r]))
sx = [r for r in per if r['cid'] == 'U02'][0]
out['61Vir'] = {k: sx[k] for k in sx if k.startswith(('new_', 'old_', 'mid_', 'swept_', 'stat_', 'nearest'))}
json.dump(out, open(os.path.join(OUTD, 'summary_A1.json'), 'w'), indent=1, default=float)
print(json.dumps(out, indent=1, default=float))
