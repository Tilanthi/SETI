#!/usr/bin/env python3
r"""r37-I/A24 (round 3740 input; DECISIONS D4, Claude C3 / ChatGPT R1-4 / Glenn A4): the census visibility-fit
crossings and their COMPACTNESS against injected point sources, plus the 30 unattributed quality-passing crossings
with their window edges (the population of the candidate coincidence test).

Writes vis_r37.json (read by coinc_r37.py, yd_r37.py and zdeposit.py).  No macros of its own.

What it does (r37-A4's dump_census_vis.py + dump_unattr.py + compactness_A4.py, installed in the chain):
  1. EXECUTES the head of counts_r15.py (everything before its crossing-dynamic-spectra section, which writes nothing)
     so the fit status of every census crossing is that generator's own `_vfit`, with the r35 own-drift refits of the
     Lupus star (`_VFIX`) and the adopted Re/sigma, Im/sigma and control maximum of the census fit table.  Run under
     MANUSCRIPT_VIEW=legacy, as counts_r15.py itself is.
  2. Compactness rule (r37-A4, adopted by DECISIONS D4): rho = (Re/sigma) / T*.  The injected point sources of the
     round-7 P90 campaign (frozen per-tone dump r37inputs/A4/inj_tones_A4.json, made on the SETI host by
     r37inputs/A4/code/inj_tones_A4.py with p90_r7_analyse.py's own unit selection) in the crossing's recovered-T* bin
     give rho for a point source; a fit-pass is COMPACT if rho >= the 5th percentile of that bin.  Crossings above
     T* = 25 use the top bin [17, 25).
  3. The 30 unattributed quality-passing crossings (28 census + 2 later-archival HD 14055) from counts_r15's LED with
     catalogue window edges; the two later-archival windows are not in the catalogue -- their edges are the frozen
     values of their own search products, r37inputs/A4/tailwin_A4.json.

Assertions (V1-V6):
  V1 the injected bin [4.5, 6) reproduces the v4.36 printed Re/sigma statistics (n 283, mean 6.5808, sd 1.9679) --
     the published source of "6.58 +- 1.97".
  V2 fitted / passing / unfitted counts equal counts_r15's own macros (\VnVisNFitted is 45 over all 56 rows incl.
     the hold-out; here the census 51): fitted 38, pass 34 -- read against the frozen r37-A4 record
     r37inputs/A4/compactness_A4_summary.json, which A4 checked against the v4.36 text.
  V3 every census crossing of the record is found (51) and the unattributed set has 28 census + 2 later archival.
  V4 every pass is either compact or weaker (partition), and the unattributed passes split the same way.
  V5 the full table reproduces r37-A4's frozen compactness table row by row (rho to 1e-9, class labels identical).
  V6 the 30 unattributed crossings reproduce r37-A4's frozen unattributed_30.json (eb, frequency, edges).
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
IN = os.path.join(HERE, 'r37inputs', 'A4')
FAIL = []


def ck(label, ok, detail=''):
    print('  %-70s %s  %s' % (label[:70], 'PASS' if ok else 'FAIL', detail))
    if not ok:
        FAIL.append(label.split()[0])


# ---------------------------------------------------------------- 1. counts_r15 head
src = open(os.path.join(HERE, 'counts_r15.py')).read().split('\n')
cut = next(i for i, l in enumerate(src) if l.startswith('# ★ r28 (R2-m13): the crossing dynamic spectra'))
ns = {'__file__': os.path.join(HERE, 'counts_r15.py'), '__name__': 'counts_r15_partial'}
_cwd = os.getcwd()
os.chdir(HERE)
sys.path.insert(0, HERE)
_argv = sys.argv
sys.argv = ['counts_r15.py']
exec(compile('\n'.join(src[:cut]), 'counts_r15_partial', 'exec'), ns)
sys.argv = _argv
os.chdir(_cwd)

census = []
for r in ns['CS_X']:
    f = (r.get('frame') or {}).get('f_topo', r['freq'])
    st = ns['_vfit'](r)
    fx = [x for x in ns['_VFIX'] if x['eb'] == r['eb'] and abs(x['f_cross_GHz'] - f) < 5e-4]
    vrow = [v for v in ns['VF'] if v['eb'] == r['eb'] and v['f_cross_GHz'] and abs(float(v['f_cross_GHz']) - f) < 5e-4]
    if not vrow and ns['_VFEB'][r['eb']] == 1 and ns['_LDEB'][r['eb']] == 1:
        vrow = [v for v in ns['VF'] if v['eb'] == r['eb']]
    d = dict(star=r['star'], eb=r['eb'], f_topo=f, tstar=r['tstar'], attributed=r['attributed'],
             vis_status=st, line=r.get('line'))
    if fx:
        k = fx[0]['corrected']
        d.update(re=k['re'], im=k['im'], ctrl=max(k['ring_max'], k.get('freq_max', -1e9)), fit_src='visfit_fix_r35')
    elif vrow:
        v = vrow[0]

        def g(x):
            try:
                return float(v[x])
            except Exception:
                return None
        d.update(re=g('re_adopted'), im=g('im_adopted'), ctrl=g('ctrl_adopted'), fit_src=v.get('fit_source'))
    census.append(d)

# ---------------------------------------------------------------- 2. compactness
INJ = [r for r in json.load(open(os.path.join(IN, 'inj_tones_A4.json'))) if r['res_class'] == 'A']
t = np.array([r['tstar'] for r in INJ])
s = np.array([r['snr_re'] for r in INJ])
rho = s / t
EDGES = [(4.5, 6), (6, 7), (7, 8), (8, 10), (10, 13), (13, 17), (17, 25)]
BIN = {}
for lo, hi in EDGES:
    mm = (t >= lo) & (t < hi)
    BIN[(lo, hi)] = dict(n=int(mm.sum()), re_mean=float(s[mm].mean()), re_sd=float(s[mm].std(ddof=1)),
                         rho_p=[float(x) for x in np.percentile(rho[mm], [5, 16, 50, 84, 95])])
b5 = BIN[(4.5, 6)]
ck('V1 injected bin [4.5,6) = the printed 6.58 +- 1.97 (n 283)',
   b5['n'] == 283 and abs(b5['re_mean'] - 6.580761756759461) < 1e-9 and abs(b5['re_sd'] - 1.9678516192561748) < 1e-9,
   '%d %.4f %.4f' % (b5['n'], b5['re_mean'], b5['re_sd']))
mm5 = (t >= 4.5) & (t < 6)
RHO5 = rho[mm5]


def binof(T):
    for lo, hi in EDGES:
        if lo <= T < hi:
            return (lo, hi), False
    return (17, 25), True


rows = []
for d in census:
    row = dict(star=d['star'], eb=d['eb'], f_topo_GHz=round(d['f_topo'], 6), tstar=round(d['tstar'], 3),
               attributed=bool(d['attributed']), line_nearest=d.get('line'), fit_status=d['vis_status'])
    if d['vis_status'] in ('localised', 'not localised'):
        (lo, hi), extrap = binof(d['tstar'])
        B = BIN[(lo, hi)]
        r_ = d['re'] / d['tstar']
        ok = d['vis_status'] == 'localised'
        row.update(re_sigma=round(d['re'], 2), im_sigma=round(d['im'], 2), ctrl_max=round(d['ctrl'], 2),
                   rho=r_, inj_bin='%g-%g' % (lo, hi) + (' (extrapolated)' if extrap else ''), inj_n=B['n'],
                   rho_inj_p05=B['rho_p'][0], rho_inj_p50=B['rho_p'][2], rho_inj_p95=B['rho_p'][4],
                   re_expected_p50=B['rho_p'][2] * d['tstar'], re_expected_p05=B['rho_p'][0] * d['tstar'],
                   re_expected_p95=B['rho_p'][4] * d['tstar'], positive_response=ok,
                   compact=bool(ok and r_ >= B['rho_p'][0]))
        row['class'] = ('compact' if row['compact'] else 'weaker than a point source') if ok \
            else 'fitted, no positive response'
    else:
        row['class'] = 'not fitted (%s)' % d['vis_status']
    rows.append(row)

P = [r for r in rows if r.get('positive_response')]
comp = [r for r in P if r['compact']]
weak = [r for r in P if not r['compact']]
un = lambda L: [r for r in L if not r['attributed']]  # noqa: E731
lowP = [r for r in P if r['tstar'] < 6]


def n_compact_at(q):
    """compact count if the cut is the q-th percentile (the bin [4.5,6) re-cut; higher bins keep their 5th)"""
    return sum(1 for r in P if r['rho'] >= (np.percentile(RHO5, q) if r['tstar'] < 6 else r['rho_inj_p05']))


from scipy.stats import ks_2samp  # noqa: E402
summ = dict(n_census=len(rows), n_fitted=sum(1 for r in rows if 'rho' in r), n_pass=len(P), n_compact=len(comp),
            n_weaker=len(weak), n_pass_unattr=len(un(P)), n_compact_unattr=len(un(comp)),
            n_weaker_unattr=len(un(weak)), n_resolved=sum(1 for r in P if r['rho'] < 0.5),
            n_compact_p2_5=n_compact_at(2.5), n_compact_p10=n_compact_at(10),
            n_low_pass=len(lowP), rho_obs_low_median=float(np.median([r['rho'] for r in lowP])),
            rho_ks_p=float(ks_2samp([r['rho'] for r in lowP], RHO5).pvalue),
            inj_bins={'%g-%g' % k: v for k, v in BIN.items()})
FR = json.load(open(os.path.join(IN, 'compactness_A4_summary.json')))
ck('V2 fitted / pass / compact / weaker = the r37-A4 record (38/34/25/9)',
   all(summ[k] == FR[k] for k in ('n_fitted', 'n_pass', 'n_compact', 'n_weaker', 'n_compact_unattr',
                                   'n_weaker_unattr', 'n_pass_unattr')),
   '%d/%d/%d/%d' % (summ['n_fitted'], summ['n_pass'], summ['n_compact'], summ['n_weaker']))
ck('V4 every pass is compact or weaker; unattributed likewise',
   len(comp) + len(weak) == len(P) and len(un(comp)) + len(un(weak)) == len(un(P)))
A4ROWS = json.load(open(os.path.join(IN, 'compactness_A4_rows.json')))
_lab = {'compact': 'compact', 'weaker than point source': 'weaker than a point source',
        'no positive response (fails criterion)': 'fitted, no positive response'}
same = len(A4ROWS) == len(rows) and all(
    a['eb'] == b['eb'] and abs(a['f_topo_GHz'] - b['f_topo_GHz']) < 1e-9
    and (('rho_raw' not in a and 'rho' not in b) or abs(a['rho_raw'] - b['rho']) < 1e-9)
    and _lab.get(a['class_A4'], a['class_A4']) == b['class'] for a, b in zip(A4ROWS, rows))
ck('V5 the table reproduces the r37-A4 compactness table row by row', same)

# ---------------------------------------------------------------- 3. the 30 unattributed crossings
TAILWIN = json.load(open(os.path.join(IN, 'tailwin_A4.json')))['windows']
tail_ids = {id(r) for r in ns['TAIL']}
UN = [r for r in ns['LED'] if not r['attributed'] and r['eb'] != ns['FAILBLOCK']]
unat = []
for r in UN:
    f = (r.get('frame') or {}).get('f_topo', r['freq'])
    w = ns['WIN'][id(r)]
    if w is not None:
        c = ns['CAT'][w]
        flo, fhi, cw = float(c['flo_GHz']), float(c['fhi_GHz']), float(c['chanw_Hz'])
        wsrc = 'per_target_results_v3.99.csv row %d' % w
    else:
        tw = TAILWIN[r['eb']]
        flo, fhi, cw, wsrc = tw['flo_GHz'], tw['fhi_GHz'], tw['chanw_Hz'], tw['source']
    unat.append(dict(star=r['star'], star_key=r['star'].replace(' ', '').upper(), eb=r['eb'], f_topo_GHz=f,
                     flo_GHz=flo, fhi_GHz=fhi, chanw_Hz=cw, window_source=wsrc, tstar=r['tstar'],
                     set=('later archival' if id(r) in tail_ids else 'main sample')))
ck('V3 51 census crossings; 30 unattributed = 28 main sample + 2 later archival',
   len(rows) == 51 and len(unat) == 30 and sum(u['set'] == 'main sample' for u in unat) == 28,
   '%d %d' % (len(rows), len(unat)))
A4U = json.load(open(os.path.join(IN, 'unattributed_30.json')))
ck('V6 the 30 reproduce r37-A4 unattributed_30.json',
   len(A4U) == len(unat) and all(a['eb'] == b['eb'] and abs(a['f_topo_GHz'] - b['f_topo_GHz']) < 1e-12
                                 and a['flo_GHz'] == b['flo_GHz'] and a['fhi_GHz'] == b['fhi_GHz']
                                 and a['chanw_Hz'] == b['chanw_Hz'] for a, b in zip(A4U, unat)))
if FAIL:
    raise SystemExit('vis_r37: FAIL %s' % FAIL)
json.dump(dict(_doc='r37-I/A24 vis_r37.py: census visibility fits with the compactness class (DECISIONS D4) and '
                    'the 30 unattributed crossings with window edges; read by coinc_r37.py, yd_r37.py, zdeposit.py',
               summary=summ, rows=rows, unattributed=unat),
          open(os.path.join(HERE, 'vis_r37.json'), 'w'), indent=1)
print('vis_r37: %d census rows, %d pass (%d compact), %d unattributed -> vis_r37.json'
      % (len(rows), len(P), len(comp), len(unat)))
