#!/usr/bin/env python3
"""P2 r42 WP-A1: per-EB coherence table -> new window and system limits, validated / unverified subsets (FREEZE §7).

usage: a1_aggregate.py DEPOSIT_DIR A1_RESULTS_DIR A1_BLOCKS.csv OUT_DIR [COARSE_WINDOW_LIMITS.csv TIER3_JOBS.json]
Tier 3 (best coarse window of the 23 coarse-limit stars): per-EB status and, if verified, the coarse limit
ul6_nodecor_W / C_w (r40inputs/R2/coarse_window_limits.csv); unverified keep the record value.
Also writes p2_coherence.csv (eb, key, C at that window's frequency, status validated|unverified) for s1_r42.py.
Rules (frozen):
  * verified EB: C (capped at 1), scaled to each window's own frequency as C^((nu_w/nu_cont)^2), REPLACES eta_decor:
    UL_w = upper_limit_no_decor_W / C_w (linear in 1/eta, as the record);
  * unverified EB (no source passes): nominal UL = the record's (calibrator estimate eta_decor kept); one-sided range
    up to x1.79 below 600 GHz, x5 at/above 600 GHz; favourable side x0.61; x1.79 never applied as a correction;
  * windows of EBs not tested keep the record limit and status 'not tested';
  * system limit = smallest window UL over the system's windows; its status = that window's EB status.
Outputs: a1_blocks_result.csv (one row per tested EB), a1_system_limits.csv, a1_summary.json, macros_P2_A1.json
"""
import csv, glob, json, math, os, sys
import numpy as np

DEP, RES, BLK, OUT = sys.argv[1:5]
CWL = sys.argv[5] if len(sys.argv) > 5 else None
T3 = json.load(open(sys.argv[6])) if len(sys.argv) > 6 else []
os.makedirs(OUT, exist_ok=True)
W = list(csv.DictReader(open(DEP + '/sensitivity/window_upper_limits.csv')))
SYS = list(csv.DictReader(open(DEP + '/sensitivity/system_upper_limits.csv')))
B = list(csv.DictReader(open(BLK)))
R = {}
for f in glob.glob(RES + '/*.json'):
    d = json.load(open(f))
    R[d['eb']] = d


def F(x):
    try:
        return float(x)
    except Exception:  # noqa
        return float('nan')


B = B + [dict(order=str(j['order']), priority_tier='3 (coarse)', system=j['system'], eb=j['eb'], array='', nu_lo_GHz=j['nu_lo'],
              nu_hi_GHz=j['nu_hi'], upper_limit_W='nan') for j in T3]
rows = []
for b in B:
    d = R.get(b['eb'])
    r = dict(order=b['order'], tier=b['priority_tier'], system=b['system'], eb=b['eb'], array=b['array'],
             nu_window_GHz=0.5 * (F(b['nu_lo_GHz']) + F(b['nu_hi_GHz'])), ul_record_W=F(b['upper_limit_W']))
    if d is None:
        r['status'] = 'not processed'
    elif d.get('verified'):
        r.update(status='verified', source=d['source_used'], C=d['C'], sigma_C=d['sigma_C'], nu_cont_GHz=d['nu_cont_GHz'],
                 C_window=d['C_window'], sigma_C_window=d.get('sigma_C_window'),
                 antenna_phase_rms_deg=d.get('antenna_phase_rms_deg'))
        a = [x for x in d['attempts'] if x.get('status') == 'self-calibrated'][0]
        r.update(peak_before_mJy=1e3 * a['peak_before_Jy'], peak_after_mJy=1e3 * a['peak_after_Jy'],
                 snr_before=a['snr_before'], C_raw=a['C_raw'], phase_rms_all_deg=a.get('phase_rms_all_deg'),
                 failed_fraction=a.get('failed_fraction'), n_solutions=a.get('n_solutions'))
    else:
        r.update(status='coherence not verified', reason=d.get('reason'))
        st_ = [x for x in d['attempts'] if x.get('source') in ('star', 'star_bary')]
        if st_:
            r['star_snr'] = st_[-1].get('snr_before')
    rows.append(r)
EBST = {r['eb']: r for r in rows if r['status'] != 'not processed'}

# ---- window limits
newW = []
for w in W:
    if w.get('used') not in ('1', 'True', 'true'):
        continue
    ul0 = F(w['upper_limit_W']); und = F(w['upper_limit_no_decor_W'])
    if not math.isfinite(ul0):
        continue
    nu = 0.5 * (F(w['nu_lo_GHz']) + F(w['nu_hi_GHz']))
    e = EBST.get(w['eb'])
    x = dict(system=w['system'], window_key=w['window_key'], eb=w['eb'], nu_GHz=nu, ul_record_W=ul0, ul_no_decor_W=und,
             eta_decor=F(w['eta_decor']), position_conditional=w['position_conditional'])
    if e is None:
        x.update(status='not tested', ul_W=ul0, ul_lo_W=ul0 * 0.61, ul_hi_W=ul0 * (5.0 if nu >= 600 else 1.79))
    elif e['status'] == 'verified':
        Cw = min(1.0, e['C']) ** ((nu / e['nu_cont_GHz']) ** 2)
        x.update(status='verified', C_w=Cw, ul_W=und / Cw, ul_lo_W=und / Cw, ul_hi_W=und / Cw)
    else:
        x.update(status='coherence not verified', ul_W=ul0, ul_lo_W=ul0 * 0.61, ul_hi_W=ul0 * (5.0 if nu >= 600 else 1.79))
    newW.append(x)

# ---- system limits (smallest window UL); position-conditional systems kept apart as in the record
sysl = []
for s in SYS:
    ws = [x for x in newW if x['system'] == s['system']]
    if not ws:
        continue
    best = min(ws, key=lambda x: x['ul_W'])
    sysl.append(dict(system=s['system'], position_conditional=s['position_conditional'], ul_record_W=F(s['upper_limit_W']),
                     best_eb_record=s['eb'], best_eb_new=best['eb'], best_window_new=best['window_key'], ul_W=best['ul_W'],
                     ul_lo_W=min(x['ul_lo_W'] for x in ws), ul_hi_W=min(x['ul_hi_W'] for x in ws), status=best['status'],
                     best_reranked=int(best['eb'] != s['eb'])))

main = [s for s in sysl if s['position_conditional'] in ('0', 0, 'False')]


def summ(ss, key='ul_W'):
    v = np.array([s[key] for s in ss])
    return dict(n=len(ss), median_W=float(np.median(v)) if len(v) else None, n_le_1e15=int((v <= 1e15).sum()),
                n_le_1e16=int((v <= 1e16).sum()), deepest_W=float(v.min()) if len(v) else None)


S = dict(
    n_blocks_tested=sum(1 for r in rows if r['status'] != 'not processed'),
    n_verified=sum(1 for r in rows if r['status'] == 'verified'),
    n_unverified=sum(1 for r in rows if r['status'] == 'coherence not verified'),
    tier1_tested=sum(1 for r in rows if r['tier'].startswith('1') and r['status'] != 'not processed'),
    tier1_verified=sum(1 for r in rows if r['tier'].startswith('1') and r['status'] == 'verified'),
    record=summ(main, 'ul_record_W'),
    all=summ(main), all_adverse=summ(main, 'ul_hi_W'), all_favourable=summ(main, 'ul_lo_W'),
    validated=summ([s for s in main if s['status'] == 'verified']),
    unverified=summ([s for s in main if s['status'] != 'verified']),
    unverified_adverse=summ([s for s in main if s['status'] != 'verified'], 'ul_hi_W'),
    C_verified=[dict(eb=r['eb'], system=r['system'], C=r['C'], C_window=r['C_window'], source=r['source'])
                for r in rows if r['status'] == 'verified'],
)
# ---- tier 3 coarse limits and the coherence table for s1
t3 = []
if CWL:
    CW = list(csv.DictReader(open(CWL)))
    # the 23 coarse-limit stars: each star's best coarse window (premise holds, finite T>=6 limit), as k1_r41
    best = {}
    for w in CW:
        k = w['star'] if w['set'] == 'T5' else w['system']
        if w.get('premise') != 'True' or not math.isfinite(F(w['ul6_W'])) or w['star'] == 'G 272-61B':
            continue
        if k not in best or F(w['ul6_W']) < F(best[k]['ul6_W']):
            best[k] = w
    R3 = {r['eb']: r for r in rows if r['tier'].startswith('3') and r['status'] != 'not processed'}
    for star_, w in sorted(best.items()):
        r = R3.get(w['eb'])
        if r is None:
            continue
        nu = 0.5 * (F(w['nu_lo_GHz']) + F(w['nu_hi_GHz']))
        x = dict(system=star_, eb=w['eb'], key=w['key'], ul_record_W=F(w['ul6_W']), ul_no_decor_W=F(w['ul6_nodecor_W']),
                 status=r['status'], source=r.get('source'))
        if r['status'] == 'verified':
            Cw = min(1.0, r['C']) ** ((nu / r['nu_cont_GHz']) ** 2)
            x.update(C_w=Cw, ul_W=x['ul_no_decor_W'] / Cw)
        else:
            x.update(ul_W=x['ul_record_W'], ul_hi_W=x['ul_record_W'] * (5.0 if nu >= 600 else 1.79), ul_lo_W=x['ul_record_W'] * 0.61)
        t3.append(x)
S['tier3'] = dict(n_stars=len(t3), n_stars_verified=sum(1 for x in t3 if x['status'] == 'verified'), tested=sum(1 for r in rows if r['tier'].startswith('3') and r['status'] != 'not processed'),
                  verified=sum(1 for r in rows if r['tier'].startswith('3') and r['status'] == 'verified'), limits=t3)
coh = []
for x in newW:
    if x['status'] in ('verified', 'coherence not verified'):
        coh.append(dict(eb=x['eb'], key=x['window_key'], C=('%.6f' % x['C_w']) if x['status'] == 'verified' else '',
                        status='validated' if x['status'] == 'verified' else 'unverified'))
for x in t3:
    coh.append(dict(eb=x['eb'], key=x['key'], C=('%.6f' % x['C_w']) if x['status'] == 'verified' else '',
                    status='validated' if x['status'] == 'verified' else 'unverified'))
with open(OUT + '/p2_coherence.csv', 'w', newline='') as fh:
    wr = csv.DictWriter(fh, ['eb', 'key', 'C', 'status']); wr.writeheader(); wr.writerows(coh)
for fn, data in (('a1_blocks_result.csv', rows), ('a1_tier3_limits.csv', t3), ('a1_window_limits.csv', newW), ('a1_system_limits.csv', sysl)):
    keys = []
    for d in data:
        for k in d:
            if k not in keys:
                keys.append(k)
    with open(OUT + '/' + fn, 'w', newline='') as fh:
        wr = csv.DictWriter(fh, keys); wr.writeheader(); wr.writerows(data)
json.dump(S, open(OUT + '/a1_summary.json', 'w'), indent=1)
print(json.dumps(S, indent=1)[:3000])
