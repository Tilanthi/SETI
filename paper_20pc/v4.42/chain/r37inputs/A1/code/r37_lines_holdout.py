#!/usr/bin/env python3
"""r37-A1: lines chain (r20, 15 line-attributed crossings) and hold-out (E5-H) readings, frozen vs stationary.
Per crossing: combined T_rep over separated, weight-sound blocks (recur_v411 rule) and the largest single-block T.
Run from the sandbox chain dir. Usage: r37_lines_holdout.py <stationary lines.json> <frozen lines.json(.gz)> <stationary ho.json> <frozen ho.json> <out.json>"""
import gzip, json, math, os, sys
sys.path.insert(0, os.getcwd())
import epochs_r14 as ep
def load(p):
    return json.load(gzip.open(p, 'rt')) if p.endswith('.gz') else json.load(open(p))
def summ(c, sep=True):
    bl = [b for b in c.get('blocks', []) if not b.get('bad_weight_product') and (not sep or ep.confirms(c['eb'], b['eb']))]
    if not bl:
        return None
    w = [1 / b['sig_mJy'] ** 2 for b in bl]; sb = 1 / math.sqrt(sum(w)); ab = sum(b['amp_mJy'] * q for b, q in zip(bl, w)) / sum(w)
    S = c['discovery']['amp_mJy']
    return dict(n=len(bl), T_rep=ab / sb, T_pers=S / sb, f5=(ab / sb + 5) / (S / sb), T_max_block=max(b['T_matched'] for b in bl),
                n_block_ge5=sum(1 for b in bl if b['T_matched'] >= 5))
out = {}
for tag, pn, po in (('lines', sys.argv[1], sys.argv[2]), ('holdout', sys.argv[3], sys.argv[4])):
    N, O = load(pn), load(po)
    out[tag] = {}
    for cid, c in N['crossings'].items():
        if c['status'] != 'ok':
            continue
        r = dict(star=c['star'], eb=c['eb'], freq=c['freq_GHz'], line=c.get('line'), drift=c['discovery']['drift_Hz_s'], T_star=c['discovery']['T_matched'])
        for sep in (True, False):
            k = 'sep' if sep else 'all'
            r['new_' + k], r['old_' + k] = summ(c, sep), summ(O['crossings'][cid], sep)
        out[tag][cid] = r
        f = lambda d, q: ('%+.2f' % d[q]) if d else '  -- '
        print(tag, cid, c['star'][:12], '%.3f' % c['freq_GHz'], str(c.get('line'))[:12], 'drift %+.0f' % r['drift'],
              'sep: T_rep %s -> %s, Tmax %s -> %s | all: T_rep %s -> %s, Tmax %s -> %s' % (
              f(r['old_sep'], 'T_rep'), f(r['new_sep'], 'T_rep'), f(r['old_sep'], 'T_max_block'), f(r['new_sep'], 'T_max_block'),
              f(r['old_all'], 'T_rep'), f(r['new_all'], 'T_rep'), f(r['old_all'], 'T_max_block'), f(r['new_all'], 'T_max_block')))
json.dump(out, open(sys.argv[5], 'w'), indent=1)
