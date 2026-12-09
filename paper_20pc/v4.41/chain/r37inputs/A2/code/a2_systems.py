#!/usr/bin/env python3
"""r37-A2 step 3/4: propagate a multiplicative factor on every Class A EIRP90
through the per-system summaries, and the C11 'own injected point' variant.

Runs IN the v4.36 chain directory's python path (reads only; writes nothing
there).  Reproduces the published per-system numbers first (V0) and then
applies variants:
  V0   adopted (continuous-slope class factor, as published)
  Vr   every Class A window x r, for r in the drift ratios (informational)
  Vown the 49 directly injected Class A windows use their OWN ninety-per-cent
       point (completeness.py per-window, deposited trials) in place of the
       class factor 2.99 (all other terms unchanged); everything else as V0
Outputs results/A2_drift/systems_variants.json (+ csv of per-system values).
"""
import csv, json, math, os, statistics, sys
CHAIN = '/workspace/SETI/paper_20pc/v4.36/chain'
sys.path.insert(0, CHAIN)
os.chdir(CHAIN)
import adopted_e90 as ae          # noqa
import posflag_r31 as pf          # noqa
import extrap_r33                 # noqa

OUT = '/workspace/SETI/referee_r37/results/A2_drift'
ratios = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
L_AO = float(json.load(open(os.path.join(CHAIN, 'r31inputs/20261105/arecibo_eirp.json')))['eirp_W'])
C = 299792458.0

CAT = ae.catalogue()
E = ae.per_window(CAT)
cls = extrap_r33.classify(CHAIN, CAT, E)
EXSYS = set(cls['ex_sys'])
M_A = ae._Rule(CHAIN).m_a

# own points
per = json.load(open(os.path.join(OUT, 'completeness_perwindow.json')))['per_window']
trials = list(csv.DictReader(open(os.path.join(CHAIN, 'ALMA_Technosignatures_40pc/sensitivity/injection_trials.csv'))))
tagf = {}
for t in trials:
    tagf[t['window_tag']] = (t['eb'], sorted([float(t['window_nu_lo_GHz']), float(t['window_nu_hi_GHz'])]))


def tag_of(r):
    lo, hi = sorted([float(r['flo_GHz']), float(r['fhi_GHz'])])
    c = [k for k, (eb, (a, b)) in tagf.items() if eb == r['eb'] and abs(a - lo) < 2e-3 and abs(b - hi) < 2e-3]
    return c[0] if len(c) == 1 else None


inj_rows = [r for r in CAT if r['search_class'] == 'A' and r['p90_basis'] == 'injected']
inj_map = {id(r): tag_of(r) for r in inj_rows}
assert all(inj_map.values()), [r['eb'] for r in inj_rows if not inj_map[id(r)]]


def summarise(Ev):
    best, lost = ae.best_by_system(CAT, Ev)
    sysP = {s: (r, v) for s, (r, v) in best.items() if not pf.is_cond(s)}
    vals = sorted(v for _, v in sysP.values())
    ni = sorted(v for s, (_, v) in sysP.items() if s not in EXSYS)
    med = statistics.median(vals)
    lo_s = min(sysP, key=lambda s: sysP[s][1])
    # 12 m, 1 MW, eta 0.7 at the lower edge of each system's best window
    def dish(r):
        nu = min(float(r['flo_GHz']), float(r['fhi_GHz'])) * 1e9
        return 1e6 * 0.7 * (math.pi * 12.0 * nu / C) ** 2
    n_dish = sum(1 for s, (r, v) in sysP.items() if dish(r) > v)
    # second deepest named
    srt = sorted(sysP.items(), key=lambda kv: kv[1][1])
    return dict(n_sys=len(vals), median_W=med, median_nonextrap_W=statistics.median(ni), n_nonextrap=len(ni),
                n_le_1e15=sum(1 for v in vals if v <= 1e15),
                n_le_1e15_nonextrap=sum(1 for v in ni if v <= 1e15),
                deepest=[(sysP[srt[0][0]][0]['star_name'], srt[0][1][1]), (sysP[srt[1][0]][0]['star_name'], srt[1][1][1])],
                arecibo_median_mult=med / L_AO, arecibo_deep_mult=vals[0] / L_AO,
                n_within_10x_arecibo=sum(1 for v in vals if v <= 10 * L_AO),
                n_dish_above_limit=n_dish,
                per_system={s: dict(name=r['star_name'], e90=v, eb=r['eb'], flo=r['flo_GHz'],
                                    injected=r['p90_basis'] == 'injected', extrap=s in EXSYS)
                            for s, (r, v) in sysP.items()})


res = {'L_AO': L_AO, 'class_factor': M_A, 'extrapolated_systems': sorted(EXSYS)}
res['V0'] = summarise(E)
for k, r in ratios.items():
    Ev = {id(x): E[id(x)] * (r if x['search_class'] == 'A' else 1.0) for x in CAT}
    res['V_ratio_' + k] = dict(r=r, **summarise(Ev))
Eo = dict(E)
own_tab = []
for x in inj_rows:
    own = per[inj_map[id(x)]]
    Eo[id(x)] = E[id(x)] * own / M_A
    own_tab.append(dict(star=x['star_name'], system=x['system_id'], tag=inj_map[id(x)], own_p90=own,
                        own_over_class=own / M_A, e90_class=E[id(x)], e90_own=Eo[id(x)]))
res['V_own'] = summarise(Eo)
res['own_points'] = own_tab
# daggered systems (best window injected) under V0 and V_own
dag = {s: d for s, d in res['V0']['per_system'].items() if d['injected']}
res['dagger_systems'] = {s: dict(name=d['name'], e90_class=d['e90'],
                                 e90_own_bestwin=res['V_own']['per_system'][s]['e90'],
                                 own_best_eb=res['V_own']['per_system'][s]['eb'])
                         for s, d in dag.items()}
json.dump(res, open(os.path.join(OUT, 'systems_variants.json'), 'w'), indent=1)
for k in [k for k in res if k.startswith('V')]:
    v = res[k]
    print(k, 'n', v['n_sys'], 'med %.3e' % v['median_W'], 'med_ni %.3e (%d)' % (v['median_nonextrap_W'], v['n_nonextrap']),
          '<=1e15', v['n_le_1e15'], '(ni', v['n_le_1e15_nonextrap'], ') deepest', [(a, '%.3g' % b) for a, b in v['deepest']],
          'AOx %.1f' % v['arecibo_median_mult'], 'deepx %.2f' % v['arecibo_deep_mult'], 'within10', v['n_within_10x_arecibo'],
          'dish>', v['n_dish_above_limit'])
for s, d in res['dagger_systems'].items():
    print('dagger', d['name'], '%.3g -> %.3g' % (d['e90_class'], d['e90_own_bestwin']))
