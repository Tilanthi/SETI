#!/usr/bin/env python3
"""T3 / C3: windows whose extraction omitted the annual parallax (main sample).

Reads only the deposit (DEP).  Two definitions are reported:
  (L) limit side  : eta_px_retained < 1 in class_A/B_limits.csv (the factor applied to the limit)
  (S) search side : window_code_generations.csv extractor_statistic in {E1,E2} (barycentric phase centre)
For each: windows, systems, best windows (system_limits.csv best_eb+best_nu_lo), crossings
(threshold_crossings.csv), weaker cells (weaker_cells.csv) inside them.
"""
import csv, json, sys, os, collections
DEP = sys.argv[1] if len(sys.argv) > 1 else 'ALMA_Technosignatures_40pc'
OUT = sys.argv[2] if len(sys.argv) > 2 else '.'
rd = lambda p: list(csv.DictReader(open(os.path.join(DEP, p))))

LA = rd('sensitivity/class_A_limits.csv'); LB = rd('sensitivity/class_B_limits.csv')
GEN = [r for r in rd('catalogues/window_code_generations.csv') if r['set'] == 'main sample']
SW = rd('catalogues/spectral_windows.csv')
SYS = rd('sensitivity/system_limits.csv')
CR = rd('candidates/threshold_crossings.csv')
EV = rd('statistics/event_membership.csv')
WC = rd('statistics/weaker_cells.csv')

def k(eb, lo): return (eb, round(float(lo), 3))
sysof = {}
for r in SW: sysof[(r['target_id'])] = r['system']; sysof[r['star']] = r['system']
gen = {}
for r in GEN: gen.setdefault(k(r['block'], r['nu_lo_GHz']), []).append(r)

wins = []
for cls, L in (('A', LA), ('B', LB)):
    for r in L:
        g = gen.get(k(r['eb'], r['nu_lo_GHz']), [])
        ex = sorted({x['extractor_statistic'] for x in g})
        wins.append(dict(cls=cls, star=r['star'], target_id=r['target_id'], eb=r['eb'],
                         nu_lo=float(r['nu_lo_GHz']), nu_hi=float(r['nu_hi_GHz']),
                         eta_px=float(r['eta_px_retained']), ex_stat='/'.join(ex),
                         ex_lim='/'.join(sorted({x['extractor_limit'] for x in g})),
                         system=sysof.get(r['target_id'], sysof.get(r['star'], '?'))))
best = {k(s['best_eb'], s['best_nu_lo_GHz']): s for s in SYS}

def inwin(eb, nu, w): return eb == w['eb'] and w['nu_lo'] - 1e-6 <= nu <= w['nu_hi'] + 1e-6

main_events = [e for e in EV]
res = {}
for lab, sel in (('limit_side', lambda w: w['eta_px'] < 1),
                 ('search_side_E1E2', lambda w: any(x in w['ex_stat'] for x in ('E1', 'E2'))),
                 ('search_side_E1E2_loss_gt1pct', lambda w: any(x in w['ex_stat'] for x in ('E1', 'E2')) and w['eta_px'] < 0.99)):
    S = [w for w in wins if sel(w)]
    bw = [w for w in S if k(w['eb'], w['nu_lo']) in best]
    cr = [(c['star'], c['eb'], float(c['nu_topo_GHz']), float(c['T_star']), c['attributed']) for c in CR
          if any(inwin(c['eb'], float(c['nu_topo_GHz']), w) for w in S)]
    wk = [(c['star'], c['eb'], float(c['nu_topo_GHz']), float(c['T_star'])) for c in WC
          if any(inwin(c['eb'], float(c['nu_topo_GHz']), w) for w in S)]
    res[lab] = dict(n_windows=len(S), n_A=sum(w['cls'] == 'A' for w in S), n_B=sum(w['cls'] == 'B' for w in S),
                    systems=sorted({w['system'] for w in S}), n_systems=len({w['system'] for w in S}),
                    n_systems_A=len({w['system'] for w in S if w['cls'] == 'A'}),
                    loss_max_pct=round(100 * (1 - min([w['eta_px'] for w in S] + [1])), 1),
                    loss_max_A_pct=round(100 * (1 - min([w['eta_px'] for w in S if w['cls'] == 'A'] + [1])), 1),
                    n_loss_gt10_A=sum(w['cls'] == 'A' and w['eta_px'] < 0.9 for w in S),
                    best_windows=[dict(system=w['system'], eb=w['eb'], nu_lo=w['nu_lo'], eta_px=w['eta_px'],
                                       eirp90=best[k(w['eb'], w['nu_lo'])]['eirp90_W']) for w in bw],
                    crossings=cr, weaker_cells=wk)
json.dump(dict(windows=wins, summary=res), open(os.path.join(OUT, 'c3_parallax.json'), 'w'), indent=1)
with open(os.path.join(OUT, 'c3_parallax_windows.csv'), 'w') as f:
    w = csv.DictWriter(f, fieldnames=list(wins[0])); w.writeheader()
    for x in wins:
        if x['eta_px'] < 1 or 'E1' in x['ex_stat'] or 'E2' in x['ex_stat']: w.writerow(x)
for lab, r in res.items():
    print('==', lab, {kk: v for kk, v in r.items() if kk not in ('systems',)})
    print('   systems:', r['systems'])
