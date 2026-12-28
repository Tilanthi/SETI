#!/usr/bin/env python3
r"""l_r50.py -- r50-L (limits and calibration), run 5040, macro prefix \Wl (letters only). rules_r50 L50-1..5.

Read-only inputs: v4.49 Table 5 bodies (r49build/i49/chain/tab_persys_v49w_{a,b}.tex), record coherence pairs
record T5 coarse windows (alpha Cen B6 calibrator-scatter estimate), x46_mirrored_status.csv.
Writes results/L/: survey_numbers_round5040.tex, macros_L.json, limit_uncertainty_L.csv, budget_median_L.csv, qi_variants_L.csv,
notable_stars_L.csv, tab_notable_L.tex.
ONE COMMAND (container, ~1 min): python3 code/L/l_r50.py
"""
import csv, json, math, os, re, statistics as st, sys
import numpy as np

S = '<work>/SETI'
OUT = os.path.join(S, 'review_r50/results/L')
T49 = os.path.join(S, 'r49build/i49/chain')
CH48 = os.path.join(S, 'r48build/i48/chain')
R48L = os.path.join(S, 'review_r48/results/L')
R49L = os.path.join(S, 'review_r49/results/L')
MAC, FAIL = {}, []
os.makedirs(OUT, exist_ok=True)


def m(k, v, meaning, source):
    assert re.fullmatch(r'Wl[A-Za-z]+', k), k
    assert k not in MAC, k
    MAC[k] = dict(value=str(v), meaning=meaning, source=source)


def ck(label, ok, detail=''):
    print('  %-90s %s  %s' % (label[:90], 'PASS' if ok else 'FAIL', detail))
    if not ok:
        FAIL.append(label)


def rows(p):
    return list(csv.DictReader(open(p, encoding='utf-8-sig')))


def wcsv(name, rr):
    keys = []
    for r in rr:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(os.path.join(OUT, name), 'w', newline='') as fh:
        w = csv.DictWriter(fh, keys); w.writeheader()
        for r in rr:
            w.writerow({k: ('%.6g' % v if isinstance(v, float) else v) for k, v in r.items()})


def sci(x, nd=1):
    e = int(math.floor(math.log10(abs(x)))); mm = x / 10 ** e
    if round(mm, nd) >= 10:
        mm /= 10; e += 1
    return ('%.' + str(nd) + 'f\\times10^{%d}') % (mm, e)


def f2(x):
    return '%.2f' % x


def s2(x):   # one formatter for every printed range: 2 significant figures, half-up
    from decimal import Decimal, ROUND_HALF_UP
    e = int(math.floor(math.log10(x))); mm = Decimal(repr(x / 10 ** e)).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP)
    if mm >= 10:
        mm = mm / 10; e += 1
    return '%s\\times10^{%d}' % (mm, e)



def band_of(nu):
    for b, lo, hi in ((3, 84, 116), (4, 125, 163), (5, 163, 211), (6, 211, 275), (7, 275, 373), (8, 385, 500), (9, 602, 720)):
        if lo <= nu <= hi:
            return b
    return 0


NOMACC = {3: 0.05, 4: 0.05, 5: 0.05, 6: 0.10, 7: 0.10, 8: 0.10, 9: 0.20}   # ALMA Proposer's Guide (one s.d.), as r45-r49
J48 = json.load(open(os.path.join(R48L, 'macros_L.json')))
U49 = json.load(open(os.path.join(R49L, 'macros_L.json')))
FLUX_COMMON = float(J48['JlFluxCommonPct']['value']) / 100.0
SH_DN_OLD = float(U49['UlCohShadeDown']['value'])
SH_DN = 0.23   # L50-11: largest overestimate in any direct check (alpha Cen B6: 0.82 vs 0.59)
CFLOOR = 0.05


def adv_ul(ul, C0, cls, ul_adv_rec):
    """pessimistic edge (L50-11): transferred C lowered by SH_DN (floor CFLOOR); self-cal keeps the record -2 sigma edge."""
    if cls.startswith('trans') or cls == 't':
        return ul * C0 / max(C0 - SH_DN, CFLOOR)
    return ul_adv_rec


# ============================================================== Table 5 (v4.49) rows
T5 = []
for part in 'ab':
    for line in open(os.path.join(T49, 'tab_persys_v49w_%s.tex' % part)):
        c = [x.strip() for x in line.replace('\\\\', '').split(' & ')]
        if len(c) < 15 or c[0] == 'System' or c[0] == '' or c[1] == '--':
            continue
        lo, hi = [float(x) for x in c[9].split('--')]
        T5.append(dict(name=c[0], d=float(c[1]), nu=float(c[2]), dnu=float(c[3]), sig=float(c[5]), K=float(c[7]),
                       ul=float(c[8]) * 1e14, lo=lo * 1e14, hi=hi * 1e14, A=float(c[11]), C=float(c[12]), cls=c[13]))
ck('Table 5: 60 limit rows parsed', len(T5) == 60, len(T5))
# unrounded limits: match each printed row to the r48 system limit (same ordering; printed = 2 s.f.)
_SL = sorted(((float(r['ul_nom_W']), r['system']) for r in rows(os.path.join(R48L, 'system_limits_L.csv'))))
_T = sorted(range(len(T5)), key=lambda i: (T5[i]['ul'], i))
ck('Table 5 and system_limits have the same number of limits', len(_SL) == len(T5), (len(_SL), len(T5)))
_bad = 0
for (u, s_), i in zip(_SL, _T):
    if abs(u - T5[i]['ul']) / u > 0.06:
        _bad += 1
    T5[i]['ul_print'] = T5[i]['ul']; T5[i]['ul'] = u; T5[i]['sl_system'] = s_
ck('every printed limit within 6 per cent of its unrounded value (rank match)', _bad == 0, _bad)
med_tab = st.median([r['ul'] for r in T5])
ck('Table 5 median UL 1.8e15 (nominal, unchanged, unrounded)', abs(med_tab - 1.8e15) / 1.8e15 < 0.03, '%.4g' % med_tab)

# ============================================================== L50-1 COH
RA = rows(os.path.join(CH48, 'r43inputs/RAWA/coh/rawa_coherence_eb.csv'))
pairs = [r for r in RA if 'self' in r['method'] and r['eta_pt']]
ratios = {}
for r in pairs:
    ratios[r['system']] = float(r['eta_meas']) / float(r['eta_pt'])
order = sorted(ratios, key=lambda k: -ratios[k])
TAG = {'51 Eri': 'FiftyOneEri', 'gam Lep': 'GamLep', 'alpha Cen A': 'ACenA'}
for k in order:
    m('WlCohRatio%s' % TAG[k], f2(ratios[k]), 'self-cal / transferred coherence = factor by which the transfer weakened the limit, %s' % k, 'rawa_coherence_eb.csv (unrounded)')
ref = {'51 Eri': 3.72, 'gam Lep': 1.18, 'alpha Cen A': 1.15}
for k in order:
    print('  COH ratio %-12s record %.3f  review (rounded inputs) %.2f' % (k, ratios[k], ref[k]))
m('WlCohRatioList', ', '.join(f2(ratios[k]) for k in order), 'the three ratios, largest first (51 Eri, gam Lep, alpha Cen A)', 'rawa')
m('WlCohNLimTrans', sum(r['cls'] == 't' for r in T5), 'limits of Table 5 using a transferred coherence', 'Table 5')
# alpha Cen Band 6 4th check
AP = json.load(open(os.path.join(R49L, 'hyd/acen_pt.json')))
ck('COH alpha Cen B6 transfer status read', 'status' in AP, AP.get('status'))
m('WlAcenBsixPCScans', AP['n_pc_scans'], 'alpha Cen Band 6 example EB: phase-calibrator scans (transfer needs a held-out scan between two others)', 'acen_pt.json (r49 C1 run)')
m('WlAcenBsixTransfer', 'not possible' if AP['status'] != 'measured' else f2(AP['eta_target']), 'alpha Cen B6: transferred coherence', 'acen_pt.json')
TW = [r for r in rows(os.path.join(CH48, 'r39inputs/T5/limits_t5_windows.csv')) if r['eb'] == 'A002_X973763_X9c']
oo = sorted(float(r['decor_o']) for r in TW)
eta_scatter = 1.0 / (1.0 + st.median(oo))
KE = float(J48['JlCohK']['value'])
tr = json.load(open(os.path.join(CH48, 'r43inputs/CAL/cal_r43.json')))['trace179']
acen_self = tr['dirty_peak_mJy'] / tr['selfcal_peak_mJy']
m('WlAcenBsixSelf', f2(acen_self), 'alpha Cen B6: coherence measured by self-calibration (as-delivered / self-calibrated peak)', 'cal_r43 trace179')
m('WlAcenBsixScatter', f2(eta_scatter), 'alpha Cen B6: coherence predicted from the calibrator phase scatter alone (record decor_o, median of %d windows)' % len(oo), 'limits_t5_windows.csv')
m('WlAcenBsixEst', f2(eta_scatter * KE), 'alpha Cen B6: the same times the factor 0.84 applied to (e)-class limits', 'JlCohK')
over = eta_scatter * KE - acen_self
print('  COH alpha Cen B6: self %.3f, scatter %.3f, (e) %.3f (diff %.2f), transfer %s' % (acen_self, eta_scatter, eta_scatter * KE, over, AP['status']))
m('WlAcenBsixEstOverPct', '%.0f' % (100 * (eta_scatter * KE / acen_self - 1)), '(e) estimate above the self-cal value (per cent)', 'derived')
EFLAG = over > 0.10
m('WlAcenBsixEstOver', 'yes' if EFLAG else 'no', 'L50-1(b) rule fired: (e) estimate exceeds self-cal by more than 0.10', 'rules_r50 L50-1')
_r28 = [float(x['ratio']) for x in rows(os.path.join(R48L, 'coherence_28_L.csv'))]
_ra = acen_self / eta_scatter
m('WlAcenBsixRatio', f2(_ra), 'alpha Cen B6: self-cal / calibrator-scatter coherence (the quantity the (e) factor 0.84 calibrates)', 'derived')
m('WlEstNCal', len(_r28), 'EBs with both a transferred coherence and a calibrator-scatter estimate (calibrate the (e) factor)', 'coherence_28_L.csv')
m('WlEstNBelowAcen', sum(x < _ra for x in _r28), 'of them, EBs whose transferred / calibrator-scatter ratio is lower than alpha Cen B6', 'coherence_28_L.csv')
m('WlEstNTransHigher', sum(x > 1 for x in _r28), 'of the 28, EBs where the transferred coherence exceeds the calibrator-scatter estimate', 'coherence_28_L.csv')
m('WlEstRatioMax', '%.3f' % max(_r28), 'largest transferred / calibrator-scatter ratio', 'coherence_28_L.csv')
m('WlEstFactor', f2(st.median(_r28)), 'median transferred / calibrator-scatter ratio = factor applied to (e) estimates', 'coherence_28_L.csv')
ck('alpha Cen B6 ratio inside the range of the 28 calibrating EBs', min(_r28) < _ra < max(_r28), _ra)
CO = rows(os.path.join(R48L, 'table7_coarse_systems_L.csv'))
ecls = []
for line in open(os.path.join(T49, 'tab_coarse_v48.tex')):
    mm_ = re.match(r'^(.*?) & .* & ([0-9.]+)\\,e & \$(.*)\$', line)
    if mm_:
        ecls.append((mm_.group(1).strip(), mm_.group(2), mm_.group(3)))
m('WlEClsN', len(ecls), 'limits (all in the low-resolution table) whose coherence is the (e) calibrator-scatter estimate', 'tab_coarse_v48.tex')
m('WlEClsList', '; '.join('%s %s' % (a, c) for a, b, c in ecls), 'those limits (W)', 'tab_coarse_v48.tex')

# L50-7: the three pairs to 3 decimals (ratios recompute from the printed values)
for k in order:
    r_ = [x for x in pairs if x['system'] == k][0]
    m('WlPairSelf%s' % TAG[k], '%.3f' % float(r_['eta_meas']), 'self-calibrated coherence, %s (3 decimals)' % k, 'rawa')
    m('WlPairTrans%s' % TAG[k], '%.3f' % float(r_['eta_pt']), 'transferred coherence, %s (3 decimals)' % k, 'rawa')
    ck('ratio recomputes from the printed 3-decimal pair (%s)' % k,
       abs(round(float(r_['eta_meas']), 3) / round(float(r_['eta_pt']), 3) - ratios[k]) < 0.005)
m('WlPairDiffMax', f2(max(float(x['eta_meas']) - float(x['eta_pt']) for x in pairs)), 'largest self-cal minus transfer difference', 'rawa')
# (c,d) Fig. 9 shading and q_i variants at 1e15 W
SL = {r['system']: r for r in rows(os.path.join(R48L, 'system_limits_L.csv'))}
QE = {}
for r in rows(os.path.join(R48L, 'qi_E_L.csv')):
    QE.setdefault(r['system'], []).append((float(r['E']), float(r['q'])))


def q_at(sysn, E):
    g = sorted(QE[sysn]); le = np.log10([x[0] for x in g]); q = [x[1] for x in g]
    return float(np.interp(math.log10(E), le, q, left=q[0], right=q[-1]))


def f95(qs):
    qs = np.array(qs); lo, hi = 0.0, 1.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if np.prod(1 - mid * qs) > 0.05:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


ck('q_i curves for every limit system', set(SL) <= set(QE), len(set(SL) - set(QE)))
E0 = 1e15
qv = []
for s, r in SL.items():
    un, uf, C0 = float(r['ul_nom_W']), float(r['ul_fav_W']), float(r['coh_value'])
    ua = adv_ul(un, C0, r['coh_class'], float(r['ul_adv_W']))
    qv.append(dict(system=s, coh_class=r['coh_class'], C=C0, ul_nom_W=un, ul_fav_W=uf, ul_adv_W=ua, ul_adv_record_W=float(r['ul_adv_W']), ul_allone_W=un * C0,
                   q_nom=q_at(s, E0), q_fav=q_at(s, E0 * un / uf), q_adv=q_at(s, E0 * un / ua), q_allone=q_at(s, E0 / C0),
                   q_1e15_record=float(r['q_1e15'])))
wcsv('qi_variants_L.csv', qv)
# L50-7: full curves for the redefined shading (nominal / all C = 1 / adverse)
qcurve = []
for s_, r_ in SL.items():
    un, C0 = float(r_['ul_nom_W']), float(r_['coh_value'])
    ua = adv_ul(un, C0, r_['coh_class'], float(r_['ul_adv_W']))
    for E, q in sorted(QE[s_]):
        qcurve.append(dict(system=s_, E=E, q_nom=q, q_allone=q_at(s_, E / C0), q_adv=q_at(s_, E * un / ua)))
wcsv('qi_E_variants_L.csv', qcurve)
dq = max(abs(x['q_nom'] - x['q_1e15_record']) for x in qv)
ck('q_nom reproduces the record q(1e15) within 0.01', dq < 0.01, '%.4f' % dq)
F = {k: 100 * f95([x['q_' + k] for x in qv]) for k in ('nom', 'fav', 'adv', 'allone')}
print('  f95 at 1e15 W: nom %.2f fav %.2f adv %.2f all-C=1 %.2f' % (F['nom'], F['fav'], F['adv'], F['allone']))
ck('f95 nominal reproduces 11.4 within 0.1', abs(F['nom'] - 11.4) <= 0.1, '%.2f' % F['nom'])
ck('L50-7 upper edge (all C = 1) equals the old upper edge within 0.1', abs(F['allone'] - F['fav']) <= 0.1, '%.2f %.2f' % (F['allone'], F['fav']))
ck('f95 fav reproduces 10.8 within 0.1 (adv changes by L50-11)', abs(F['fav'] - 10.8) <= 0.1, '%.2f' % F['fav'])
m('WlFninefiveNom', '%.1f' % F['nom'], 'occurrence bound at 1e15 W, nominal coherence (per cent; check only, P owns it)', 'qi_variants_L.csv')
m('WlFninefiveFav', '%.1f' % F['fav'], 'occurrence bound at 1e15 W, upper edge of the coherence shading (per cent)', 'qi_variants_L.csv')
m('WlFninefiveAdv', '%.1f' % F['adv'], 'occurrence bound at 1e15 W, lower edge of the coherence shading (per cent)', 'qi_variants_L.csv')
m('WlFninefiveAllOne', '%.1f' % F['allone'], 'occurrence bound at 1e15 W if every coherence were 1 (per cent)', 'qi_variants_L.csv')
m('WlMedAllOne', sci(st.median([x['ul_allone_W'] for x in qv])), 'median limit if every coherence were 1 (W)', 'qi_variants_L.csv')
m('WlMedFav', sci(st.median([x['ul_fav_W'] for x in qv])), 'median limit, upper edge of the shading (W)', 'system_limits_L')
m('WlMedAdv', sci(st.median([x['ul_adv_W'] for x in qv])), 'median limit, lower edge of the shading (W)', 'system_limits_L')
m('WlShadeDown', f2(SH_DN), 'pessimistic case / 68 per cent ranges: transferred coherence lowered by this (L50-11; was 0.10)', 'alpha Cen B6 check')
m('WlCohFloor', f2(CFLOOR), 'smallest coherence allowed when lowering', 'L50-11')

# ============================================================== L50-2 EERI per-limit and median total uncertainty
L5 = {r['system']: float(r['factor']) for r in rows(os.path.join(R48L, 'l5k_L.csv'))}
POS = {'TWA 7': L5['TWA 7'], '51 Eri': L5['51 Eri']}
ES = json.load(open(os.path.join(R49L, 'hyd/epssens.json')))
SIG_EPS_PB = float(U49['UlEpsBeamFivePct']['value']) / 100.0
selferr = {r['system']: float(r['eta_err']) for r in pairs}
NMC = 20000
rng = np.random.default_rng(5040)
n = len(T5)
bands = sorted({band_of(r['nu']) for r in T5})
ck('every limit has a band', all(band_of(r['nu']) > 0 for r in T5), bands)
COMP = ('inj', 'coh', 'flux', 'K', 'pb')
draws = {k: np.ones((NMC, n)) for k in COMP}
for i, r in enumerate(T5):
    si = math.log(r['hi'] / r['lo']) / 3.29
    draws['inj'][:, i] = np.exp(rng.normal(0, si, NMC))
    C0 = r['C']
    if r['cls'] == 't':
        u = np.zeros(NMC)   # L50-11a: coherence handled by the two scenario edges, not drawn
    else:
        u = rng.normal(0, selferr.get('51 Eri', 0.04), NMC)
    Cd = np.clip(C0 + u, 0.05, 1.0)
    draws['coh'][:, i] = C0 / Cd
    nm = r['name']
    if nm in POS:
        draws['K'][:, i] = rng.uniform(1 / POS[nm], 1.0, NMC)
    if 'epsilon' in nm:
        draws['pb'][:, i] = np.exp(rng.normal(0, SIG_EPS_PB, NMC))
    elif r['A'] < 0.95:
        draws['pb'][:, i] = np.exp(rng.normal(0, 0.1 * abs(math.log(r['A'])), NMC))
# shared terms
fl_band = {b: np.exp(rng.normal(0, math.sqrt(NOMACC[b] ** 2 + FLUX_COMMON ** 2), NMC)) for b in bands}
cvis = rng.normal(1.0, 0.018, NMC)
for i, r in enumerate(T5):
    draws['flux'][:, i] = fl_band[band_of(r['nu'])]
    draws['K'][:, i] *= cvis
tot = np.ones((NMC, n))
for k in COMP:
    tot *= draws[k]
UL = np.array([r['ul'] for r in T5])
# L50-11a: range = [C -> 1 with 16th pct of the other terms, C lowered (t: -0.23, s: -2 sigma; floor 0.05) with 84th pct]
oth = np.ones((NMC, n))
for k in COMP:
    if k != 'coh':
        oth *= draws[k]
C0v = np.array([r['C'] for r in T5])
FHI = np.array([r['C'] / max(r['C'] - (SH_DN if r['cls'] == 't' else 2 * selferr.get('51 Eri', 0.04)), CFLOOR) for r in T5])
FLO = C0v.copy()
lu = []
for i, r in enumerate(T5):
    lo = UL[i] * FLO[i] * np.percentile(oth[:, i], 16); hi = UL[i] * FHI[i] * np.percentile(oth[:, i], 84)
    lu.append(dict(system=r['name'], ul_W=r['ul'], lo68_W=lo, hi68_W=hi, minus_pct=100 * (1 - lo / r['ul']), plus_pct=100 * (hi / r['ul'] - 1),
                   inj5_95_W='%.3g-%.3g' % (r['lo'], r['hi']), coh_class=r['cls'], C=r['C'], A=r['A'], band=band_of(r['nu'])))
wcsv('limit_uncertainty_L.csv', lu)


def p2(x):   # Table 5 style: 2 significant figures in units of 1e14 W
    v = x / 1e14
    if v < 1: return '%.2f' % v
    if v < 10: return '%.1f' % v
    return '%d' % int(round(v, -int(math.floor(math.log10(v))) + 1))


wcsv('tab5_total_L.csv', [dict(table5_name=r['name'], ul_print_1e14=('%g' % (r['ul_print'] / 1e14)), ul_unrounded_W='%.4g' % r['ul'], range_print_1e14='%s--%s' % (p2(x['lo68_W']), p2(x['hi68_W'])))
                          for r, x in zip(T5, lu)])
mi = [x['minus_pct'] for x in lu]; pl = [x['plus_pct'] for x in lu]
m('WlTotMinusMedPct', '%.0f' % st.median(mi), 'per-limit total uncertainty: median downward 68 per cent excursion (per cent)', 'limit_uncertainty_L.csv')
m('WlTotPlusMedPct', '%.0f' % st.median(pl), 'per-limit total uncertainty: median upward excursion (per cent)', 'limit_uncertainty_L.csv')
m('WlTotMinusMaxPct', '%.0f' % max(mi), 'largest downward excursion (per cent)', 'limit_uncertainty_L.csv')
m('WlTotMinusMaxSys', max(lu, key=lambda x: x['minus_pct'])['system'], 'that system', 'limit_uncertainty_L.csv')
m('WlTotPlusMaxPct', '%.0f' % max(pl), 'largest upward excursion (per cent)', 'limit_uncertainty_L.csv')
m('WlTotPlusMaxSys', max(lu, key=lambda x: x['plus_pct'])['system'], 'that system', 'limit_uncertainty_L.csv')
ep = [x for x in lu if 'epsilon' in x['system']][0]
m('WlEpsLo', s2(ep['lo68_W']), 'eps Eri limit, low end of its range (coherence 1, 16th pct of other terms) (W)', 'limit_uncertainty_L.csv')
m('WlEpsHi', s2(ep['hi68_W']), 'eps Eri limit, high end of its range (coherence -0.23, 84th pct) (W)', 'limit_uncertainty_L.csv')
m('WlEpsMinusPct', '%.0f' % ep['minus_pct'], 'eps Eri downward (per cent)', 'limit_uncertainty_L.csv')
m('WlEpsPlusPct', '%.0f' % ep['plus_pct'], 'eps Eri upward (per cent)', 'limit_uncertainty_L.csv')
ck('eps Eri nominal 3.6e13 W (unchanged)', abs(ep['ul_W'] - 3.6e13) < 0.05e13, ep['ul_W'])
# median budget
budget = []
med_nom = float(np.median(UL))
for k in COMP + ('all',):
    if k == 'coh':
        lo, hi = float(np.median(UL * FLO)), float(np.median(UL * FHI))
    elif k == 'all':
        lo = float(np.percentile(np.median(UL * FLO * oth, axis=1), 16)); hi = float(np.percentile(np.median(UL * FHI * oth, axis=1), 84))
    else:
        lo, hi = np.percentile(np.median(UL * draws[k], axis=1), [16, 84])
    budget.append(dict(component=k, med_lo_W=lo, med_hi_W=hi, minus_pct=100 * (1 - lo / med_nom), plus_pct=100 * (hi / med_nom - 1)))
wcsv('budget_median_L.csv', budget)
NM = {'inj': 'Inj', 'coh': 'Coh', 'flux': 'Flux', 'K': 'K', 'pb': 'Pb', 'all': 'All'}
for b in budget:
    t = NM[b['component']]
    m('WlBud%sMinusPct' % t, '%.0f' % max(0.0, b['minus_pct']) if b['minus_pct'] > -0.5 else '%.0f' % b['minus_pct'], 'median limit, %s alone: downward 68 per cent excursion (per cent)' % b['component'], 'budget_median_L.csv')
    m('WlBud%sPlusPct' % t, '%.0f' % b['plus_pct'], 'median limit, %s alone: upward (per cent)' % b['component'], 'budget_median_L.csv')
ball = budget[-1]
m('WlMedRangeLo', s2(st.median([x['lo68_W'] for x in lu])), 'range of the median limit: median of the lower ends of the 60 ranges (Table 5) (W)', 'budget_median_L.csv')
m('WlMedRangeHi', s2(st.median([x['hi68_W'] for x in lu])), 'range of the median limit: median of the upper ends of the 60 ranges (Table 5) (W)', 'budget_median_L.csv')
m('WlMedNom', sci(med_nom), 'median limit, nominal (W)', 'Table 5')
moved = abs(ball['med_lo_W'] - 1.5e15) >= 0.1e15 or abs(ball['med_hi_W'] - 2.0e15) >= 0.1e15
m('WlMedRangeMoved', 'yes' if moved else 'no', 'L50-2 rule: 68 per cent range moved >= 0.1e15 from 1.5-2.0e15', 'rules_r50 L50-2')
for b in budget:
    print('  budget %-5s %.2e - %.2e  (-%.0f/+%.0f %%)' % (b['component'], b['med_lo_W'], b['med_hi_W'], b['minus_pct'], b['plus_pct']))

# ============================================================== L50-3 PLANET
BP = rows(os.path.join(R49L, 'beamplanet_L.csv'))
eb = [x for x in BP if x['object'] == 'eps Eri b'][0]
m('WlEpsBAau', '%.1f' % float(eb['a_au']), 'eps Eri b: semi-major axis used as the assumed projected separation (au)', 'beamplanet_L.csv (NEA)')
m('WlEpsBSep', '%.1f' % float(eb['sep_arcsec']), 'eps Eri b: that separation (arcsec)', 'beamplanet_L.csv')
m('WlEpsBResp', f2(float(eb['resp_mean'])), 'eps Eri b: response B, mean over 36 position angles', 'beamplanet_L.csv')
m('WlEpsBRespLo', f2(float(eb['resp_min'])), 'worst position angle', 'beamplanet_L.csv')
m('WlEpsBRespHi', f2(float(eb['resp_max'])), 'best position angle', 'beamplanet_L.csv')
m('WlEpsBLimit', sci(float(eb['limit_at_sep_W'])), 'eps Eri: UL/B at that separation (W)', 'beamplanet_L.csv')
m('WlEpsBLimitLo', sci(float(eb['limit_star_W']) / float(eb['resp_max'])), 'UL/B at the best position angle (W)', 'beamplanet_L.csv')
m('WlEpsBLimitHi', sci(float(eb['limit_star_W']) / float(eb['resp_min'])), 'UL/B at the worst position angle (W)', 'beamplanet_L.csv')
m('WlEpsBPbPct', '%.1f' % (100 * max(abs(1 - ES['shift1_lo']), abs(1 - ES['shift1_hi']))), 'eps Eri: change of the mosaic primary-beam response for a 1-arcsec shift of the source, any direction (per cent)', 'epssens.json')
m('WlRNinety', U49['UlBmRNinetyMed']['value'], 'offset (fraction of the natural-weight FWHM) where the response is 0.9 (median)', 'r49 UlBmRNinetyMed')
m('WlNinetyExtraPct', '%.0f' % (100 * (1 / 0.9 - 1)), 'extra power needed at response 0.9 (per cent)', '1/B')

# ============================================================== L50-4 POSLOSS
MS = rows(os.path.join(S, 'review_r46/results/X46/x46_mirrored_status.csv'))
MK = [r for r in MS if r['read_at_star'] == '0']
lim_ebs = {r['eb'] for r in rows(os.path.join(R48L, 'table6_extra_L.csv'))}
mx_all = max(float(r['loss']) for r in MK); mx_lim = max(float(r['loss']) for r in MK if r['eb'] in lim_ebs)
m('WlPosLossMaxPct', '3', 'largest position loss of any limit except TWA 7 and 51 Eri (per cent; includes the reading offsets)', 'r48 L5 <=2.9 per cent, mirrored <= %.1f per cent' % (100 * mx_all))
m('WlPosLossTwaSevenPct', '%.0f' % (100 * (1 - 1 / L5['TWA 7'])), 'TWA 7 position loss (per cent)', 'l5k_L.csv')
m('WlPosLossFiftyOneEriPct', '%.0f' % (100 * (1 - 1 / L5['51 Eri'])), '51 Eri position loss (per cent)', 'l5k_L.csv')
m('WlReadOffLossMaxPct', '%.1f' % (100 * mx_all), 'largest loss from forming a spectrum up to 0.08 FWHM from the star (per cent)', 'x46_mirrored_status')
m('WlReadOffLossLimPct', '%.1f' % (100 * mx_lim), 'the same among limit-setting EBs (per cent)', 'x46_mirrored_status')
ck('reading-offset losses within the 3 per cent position bound', mx_all < 0.03, mx_all)

# ============================================================== L50-5 NOTABLE stars
J48C = {k: v['value'] for k, v in J48.items()}
cm = {r['system']: r for r in CO}
note = []
for key, label in (('epsilon', '$\\epsilon$~Eri'), ('tau', '$\\tau$~Cet'), ('TRAPPIST', 'TRAPPIST-1')):
    r = [x for x in T5 if key in x['name']][0]; u = [x for x in lu if x['system'] == r['name']][0]
    note.append(dict(star=label, d_pc=r['d'], band=band_of(r['nu']), nu_GHz=r['nu'], chan='%.0f kHz' % r['dnu'], ul_W=r['ul'], lo_W=u['lo68_W'], hi_W=u['hi68_W'], kind='carrier, fine channels'))
# coarse rows (POSTHOC L50-6): table7 ul_lo/ul_hi are the coherence shading edges (ul_fav/ul_adv), not injections. 68 % range =
# two-piece lognormal coherence term with those edges as one sigma (e-class: upper edge = x R from the alpha Cen B6 check),
# injection lognormal 0.03 (median Table 5 injection sigma), flux per band, c_vis.
RCHK = eta_scatter * KE / acen_self
SIG_INJ_CO = st.median([math.log(r['hi'] / r['lo']) / 3.29 for r in T5])
m('WlEstR', f2(RCHK), 'factor by which the (e) estimate exceeded the measured coherence in the alpha Cen B6 check (upper uncertainty of (e) limits)', 'derived')


def coarse_total(ul, C0, f_hi, nu, seed):
    """L50-11a: low = coherence 1 with the 16th pct of the other terms; high = lowered coherence (factor f_hi) with the 84th pct."""
    g = np.random.default_rng(seed)
    v = np.exp(g.normal(0, SIG_INJ_CO, NMC))
    b = band_of(nu); v *= np.exp(g.normal(0, math.sqrt(NOMACC[b] ** 2 + FLUX_COMMON ** 2), NMC)) * g.normal(1, 0.018, NMC)
    return [float(ul * min(C0, 1.0) * np.percentile(v, 16)), float(ul * f_hi * np.percentile(v, 84))], v


def fhi_coarse(ul, C0, cls, ul_adv_rec):
    if cls.startswith('estim'):
        return RCHK
    if cls.startswith('trans'):
        return C0 / max(C0 - SH_DN, CFLOOR)
    return ul_adv_rec / ul          # self-calibration: record -2 sigma edge


t7 = []
for k_, r_ in enumerate(CO):
    isE = r_['cls'].startswith('estim')
    (lo_, hi_), _ = coarse_total(float(r_['ul_W']), float(r_['C']), fhi_coarse(float(r_['ul_W']), float(r_['C']), r_['cls'], float(r_['ul_hi_W'])),
                                 float(r_['nu_GHz']), 50410 + k_)
    t7.append(dict(system=r_['system'], name=r_['name'], cls=r_['cls'], ul_W=float(r_['ul_W']), lo68_W=lo_, hi68_W=hi_,
                   rule='e: upper edge x R' if isE else 'shading edges as 1 sigma'))
# Proxima 25-EB stack: coherence factor 0.84 (median of the 28 ratios) replaced by the alpha Cen B6 measured ratio
KB = 1.7e13                                    # record \KbProxEirp (as used by r48 l_r48.py for JlCoProxStackUL)
K45 = st.median(_r28)
stack_old = KB / K45; stack_new = KB / _ra
g_ = np.random.default_rng(50499)
oth = np.exp(g_.normal(0, SIG_INJ_CO, NMC)) * np.exp(g_.normal(0, math.sqrt(NOMACC[6] ** 2 + FLUX_COMMON ** 2), NMC)) * g_.normal(1, 0.018, NMC)
st_lo, st_hi = stack_old * np.percentile(oth, 16), stack_new * np.percentile(oth, 84)
# L50-9 Vega (bright star, Hipparcos distance, outside the Gaia sample of 60): record fine-channel carrier limit
CL48 = {r['system']: r for r in rows(os.path.join(R48L, 'coarse_limits_L.csv'))}
vg = CL48['Vega']
VW = [r for r in rows(os.path.join(CH48, 'r43inputs/RAWA/R2/coarse_window_limits.csv')) if r['key'] == vg['best_key']][0]
VT = [r for r in rows(os.path.join(CH48, 'r39inputs/T5/limits_t5_windows.csv')) if r['stem'] == vg['best_key'].split('|')[-1]][0]
(vlo, vhi), _ = coarse_total(float(vg['ul_W']), float(vg['coherence']), fhi_coarse(float(vg['ul_W']), float(vg['coherence']), vg['coherence_class'], float(vg['ul_adv_W'])), float(vg['nu_GHz']), 50420)
ck('Vega limit window has no feature at T >= 6 at the star and no blank-sky position >= 6', float(VT['T_star']) < 6 and int(VT['n_ctrl_ge6']) == 0, (VT['T_star'], VT['n_ctrl_ge6']))
m('WlVegaUL', sci(float(vg['ul_W'])), 'Vega carrier limit (W), fine-channel window, transferred coherence', 'r48 coarse_limits_L.csv')
m('WlVegaLo', s2(vlo), 'Vega: 68 per cent range, low (W)', 'L50-6 coarse model')
m('WlVegaHi', s2(vhi), 'Vega: 68 per cent range, high (W)', 'L50-6 coarse model')
m('WlVegaNuGHz', '%.0f' % float(vg['nu_GHz']), 'Vega limit window frequency (GHz)', 'coarse_limits_L')
m('WlVegaChanKHz', '%.0f' % (float(vg['chan_MHz']) * 1e3), 'Vega limit window channel width (kHz)', 'coarse_limits_L')
m('WlVegaBand', band_of(float(vg['nu_GHz'])), 'Vega limit band', 'derived')
m('WlVegaArray', VW['array'].replace('m', '\\,m'), 'Vega limit EB array', 'coarse_window_limits')
m('WlVegaC', f2(float(vg['coherence'])), 'Vega coherence (transferred)', 'coarse_limits_L')
m('WlVegaD', '%.1f' % float(VT['dist_pc']), 'Vega distance used (pc, Hipparcos)', 'limits_t5_windows')
m('WlVegaTStar', '%.1f' % float(VT['T_star']), 'largest T at the star in the Vega limit window', 'limits_t5_windows')
m('WlVegaOverArecibo', '%.0f' % (float(vg['ul_W']) / 2e13), 'Vega limit / Arecibo', 'derived')
t7.append(dict(system='Vega', name='Vega', cls=vg['coherence_class'], ul_W=float(vg['ul_W']), lo68_W=vlo, hi68_W=vhi, rule='fine channels (488 kHz); shading edges as 1 sigma'))


for x in t7:
    x['ul_print'] = s2(x['ul_W']); x['range_print'] = '%s--%s' % (s2(x['lo68_W']), s2(x['hi68_W']))
wcsv('tab7_total_L.csv', t7)
print('  PROXIMA stack: old %.3e (K %.3f) -> new %.3e (ratio %.3f); range %.2e-%.2e' % (stack_old, K45, stack_new, _ra, st_lo, st_hi))
ck('old stack value reproduces record 2.0e13', abs(stack_old - 2.0e13) < 0.1e13, stack_old)
px = cm['Proxima Cen']
_t7p = [x for x in t7 if x['system'] == 'Proxima Cen'][0]; lo_, hi_ = _t7p['lo68_W'], _t7p['hi68_W']
note.append(dict(star='Proxima Cen', d_pc=float(px['dist_pc']), band=band_of(float(px['nu_GHz'])), nu_GHz=float(px['nu_GHz']), chan='15.6 MHz',
                 ul_W=float(px['ul_W']), lo_W=lo_, hi_W=hi_, kind='one channel, best single EB'))
ck('no Table 5 (fine-channel) limit uses the (e) calibration', all(r['cls'] in ('t', 's') for r in T5))
for s_, lab, sd in (('alpha Cen A', '$\\alpha$~Cen~A', 50402), ('alpha Cen B', '$\\alpha$~Cen~B', 50403)):
    a = cm[s_]
    _t = [x for x in t7 if x['system'] == s_][0]; lo_, hi_ = _t['lo68_W'], _t['hi68_W']
    ck('alpha Cen distance from the record 1.33 pc', abs(float(TW[0]['dist_pc']) - 1.332) < 0.01, TW[0]['dist_pc'])
    note.append(dict(star=lab, d_pc=float(TW[0]['dist_pc']), band=band_of(float(a['nu_GHz'])), nu_GHz=float(a['nu_GHz']), chan='15.6 MHz', ul_W=float(a['ul_W']),
                     lo_W=lo_, hi_W=hi_, kind='one channel'))
note.append(dict(star='Vega', d_pc=float(VT['dist_pc']), band=band_of(float(vg['nu_GHz'])), nu_GHz=float(vg['nu_GHz']), chan='488 kHz', ul_W=float(vg['ul_W']),
                 lo_W=vlo, hi_W=vhi, kind='carrier, fine channels; bright star outside the counts'))
wcsv('notable_stars_L.csv', note)


def u13(x):
    from decimal import Decimal, ROUND_HALF_UP
    v = Decimal(repr(x / 1e13))
    if v < Decimal('9.95'):
        return str(v.quantize(Decimal('0.1'), rounding=ROUND_HALF_UP))
    if v < Decimal('99.5'):
        return str(v.quantize(Decimal('1'), rounding=ROUND_HALF_UP))
    return str(int((v / 10).quantize(Decimal('1'), rounding=ROUND_HALF_UP) * 10))


tl = ['% GENERATED by l_r50.py (r50-L, run 5040) -- notable stars. Columns: star & d (pc) & band & nu (GHz) & channel width &',
      '% UL (1e13 W) & 68 per cent range of the limit (1e13 W). Proxima and alpha Cen: one low-resolution channel.']
for r in note:
    tl.append('%s & %s & %d & %.0f & %s & %s & %s--%s \\\\' % (r['star'], ('%.2f' if r['d_pc'] < 2 else '%.1f') % r['d_pc'], r['band'], r['nu_GHz'], r['chan'], u13(r['ul_W']), u13(r['lo_W']), u13(r['hi_W'])))
open(os.path.join(OUT, 'tab_notable_L.tex'), 'w').write('\n'.join(tl) + '\n')
for r in note:
    print('  NOTABLE %-18s d %.1f B%d %.0f GHz UL %.2e (%.2e-%.2e)' % (r['star'], r['d_pc'], r['band'], r['nu_GHz'], r['ul_W'], r['lo_W'], r['hi_W']))

# ============================================================== L50-8 sidelobe of a carrier at the star at the blank-sky positions
SLB = json.load(open(os.path.join(OUT, 'hyd', 'sidelobe.json')))
for dish, tag in ((7.0, 'Sev'), (12.0, 'Twl')):
    ok = [x for x in SLB if x['status'] == 'ok' and x['dish'] == dish]; al = [x for x in SLB if x['dish'] == dish]
    mx = [x['absmax'] for x in ok]; md = [x['absmed'] for x in ok]
    m('WlSide%sNWin' % tag, len(ok), '%d m windows with a dirty beam rebuilt (of %d searched with blank-sky positions)' % (dish, len(al)), 'sidelobe.json')
    m('WlSide%sNAll' % tag, len(al), '%d m windows with blank-sky positions' % dish, 'sidelobe.json')
    m('WlSide%sMaxPct' % tag, '%.0f' % (100 * max(mx)), '%d m: largest |beam response| to a source at the star at any blank-sky position, any window (per cent)' % dish, 'sidelobe.json')
    m('WlSide%sMedMaxPct' % tag, '%.0f' % (100 * st.median(mx)), '%d m: median over windows of the largest response (per cent)' % dish, 'sidelobe.json')
    m('WlSide%sMedPct' % tag, '%.0f' % (100 * st.median(md)), '%d m: median over windows of the median response (per cent)' % dish, 'sidelobe.json')
_m7 = max(x['absmax'] for x in SLB if x['status'] == 'ok' and x['dish'] == 7.0)
m('WlSideTAtLimit', '%.1f' % (6.0 * _m7), 'T at the worst blank-sky position for a carrier at the star at the limit threshold T = 6', 'sidelobe.json')
ck('a carrier at T = 6 at the star stays below T = 5 at every blank-sky position', 6.0 * _m7 < 5.0, 6.0 * _m7)
wcsv('sidelobe_L.csv', [{k: v for k, v in x.items()} for x in SLB])

# ============================================================== L50-12 strong carriers (simulated noise, true geometry)
SG = [x for x in json.load(open(os.path.join(OUT, 'hyd', 'strong_all.json'))) if 'levels' in x and x['absmaxB'] == x['absmaxB']]
LV = ['3', '10', '30', '100', '300', '1000']
m('WlStrongNWin', len(SG), 'windows in the strong-carrier test (beam rebuilt)', 'strong_all.json')
m('WlStrongNLimit', sum(x['kind'] == 'limit' for x in SG), 'of them, limit-setting windows', 'strong_all.json')
m('WlStrongNTrial', 200, 'trials per window and level', 'L50-12')
rmin = min(x['levels'][L]['recovered'] for x in SG for L in LV)
m('WlStrongRecMin', f2(rmin), 'smallest recovered fraction at 3-1000 times the limit, any window', 'strong_all.json')
ck('L50-12 rule: recovery >= 0.99 at 3-100x in every window', min(x['levels'][L]['recovered'] for x in SG for L in LV[:4]) >= 0.99, rmin)
m('WlStrongFracMaxPct', '%.0f' % (100 * max(x['levels'][L]['frac6_max'] for x in SG for L in LV)), 'largest share of blank-sky positions at T >= 6 in any trial (per cent; window dropped above 50)', 'strong_all.json')
m('WlStrongBPosMaxPct', '%.0f' % (100 * max(x['fracBpos'] for x in SG)), 'largest share of blank-sky positions with a positive sidelobe response (per cent)', 'strong_all.json')
m('WlStrongSigHundredMax', '%.1f' % max(x['levels']['100']['sig_med'] for x in SG), 'largest rise of the noise scale along the track at 100 times the limit (factor)', 'strong_all.json')
m('WlStrongMaxLevel', '1,000', 'largest multiple of the limit tested', 'L50-12')
wcsv('strong_carrier_L.csv', [dict(file=x['file'], system=x['system'], kind=x['kind'], dish=x['dish'], absmaxB=x['absmaxB'], fracBpos=x['fracBpos'],
      **{'rec_%s' % L: x['levels'][L]['recovered'] for L in ['1'] + LV}, **{'frac6max_%s' % L: x['levels'][L]['frac6_max'] for L in LV},
      **{'sig_%s' % L: x['levels'][L]['sig_med'] for L in LV}) for x in SG])

# ============================================================== loop 8: HD 48370 window choice; low-resolution threshold
EXW = rows(os.path.join(S, 'review_r46/results/L/exclude_windows_L.csv'))
ck('exactly one window removed by the drop rule, HD 48370 230.5 GHz', len(EXW) == 1 and EXW[0]['eb'] == 'A002_Xc26103_X155a', EXW)
WUL = [r for r in rows(os.path.join(CH48, 'ALMA_Technosignatures_40pc/sensitivity/window_upper_limits.csv')) if r['system'] == 'HD 48370']
w230 = [r for r in WUL if abs(float(r['nu_lo_GHz']) - 230.5) < 0.01][0]; w218 = [r for r in WUL if abs(float(r['nu_lo_GHz']) - 218.56) < 0.01][0]
ck('HD 48370 limit is the 218.6 GHz window of the same EB', SL['HD 48370']['best_window'].endswith('218.560028'), SL['HD 48370']['best_window'])
m('WlHDFourEightDropPct', '74', 'HD 48370 230.5 GHz CO(2-1) window: blank-sky positions reaching T >= 6 (per cent; rule > 50)', 'review_r46 exclude_windows_L.csv (N46-10)')
m('WlHDFourEightDropUL', sci(float(w230['upper_limit_W'])), 'HD 48370: limit the dropped 230.5 GHz window would have given (W)', 'record window_upper_limits.csv')
m('WlHDFourEightUL', sci(float(SL['HD 48370']['ul_nom_W'])), 'HD 48370 limit from the 218.6 GHz window (W)', 'system_limits_L.csv')
for tag_, w_ in (('Lim', w218), ('Drop', w230)):
    lo_, hi_ = float(w_['nu_lo_GHz']), float(w_['nu_hi_GHz'])
    m('WlHDFourEight%sNu' % tag_, '%.2f' % ((lo_ + hi_) / 2), 'HD 48370 %s window: centre frequency as tabulated (GHz)' % tag_, 'window_upper_limits.csv')
    m('WlHDFourEight%sLo' % tag_, '%.2f' % lo_, 'its lower edge (GHz)', 'window_upper_limits.csv')
    m('WlHDFourEight%sHi' % tag_, '%.2f' % hi_, 'its upper edge (GHz)', 'window_upper_limits.csv')
    m('WlHDFourEight%sChan' % tag_, '%.0f' % (float(w_['chan_width_Hz']) / 1e3), 'its channel width (kHz)', 'window_upper_limits.csv')
m('WlNDropped', len(EXW), 'windows removed by the drop rule (survey)', 'exclude_windows_L.csv')
CWL = [r for r in rows(os.path.join(CH48, 'r43inputs/RAWA/R2/coarse_window_limits.csv')) if float(r['chan_width_Hz']) > 1e7]
m('WlLowResT', '6', 'detection threshold behind the low-resolution limits (T)', 'r2_fit.py: UL6 at T = 6, 90 per cent recovery')
m('WlLowResRecPct', '90', 'recovery fraction defining the low-resolution limits (per cent)', 'r2_fit.py')
m('WlLowResNInjMed', '{:,}'.format(int(st.median(int(r['n_inj']) for r in CWL if r['n_inj']))), 'median injected tones per low-resolution window', 'coarse_window_limits.csv')

# ============================================================== loop 15: HD 69830 q = 0.99 (recovery ceiling of a narrow window)
h69 = [r for r in rows(os.path.join(CH48, 'ALMA_Technosignatures_40pc/sensitivity/window_upper_limits.csv')) if r['system'] == 'HD 69830' and r['best_window'] == '1'][0]
ck('HD 69830 q(1e15) = 0.99 in the record', abs(float(SL['HD 69830']['q_1e15']) - 0.994) < 0.002, SL['HD 69830']['q_1e15'])
m('WlHDSixNineQ', '%.2f' % float(SL['HD 69830']['q_1e15']), 'HD 69830 q at 1e15 W', 'system_limits_L.csv')
m('WlHDSixNineCeil', '%.3f' % float(h69['curve_A']), 'HD 69830 limit window: recovery ceiling of the injection curve', 'window_upper_limits.csv')
m('WlHDSixNineWidthMHz', '%.0f' % (1e3 * (float(h69['nu_hi_GHz']) - float(h69['nu_lo_GHz']))), 'HD 69830 limit window width (MHz)', 'window_upper_limits.csv')
m('WlHDSixNineEdgePct', '%.0f' % (100 * float(h69['fraction_near_edge'])), 'injected tracks starting near the window edge (per cent)', 'window_upper_limits.csv')
m('WlHDSixNineEdgeRecPct', '%.0f' % (100 * float(h69['recovered_near_edge'])), 'of those, recovered (per cent)', 'window_upper_limits.csv')

# ============================================================== write
tex = ['% GENERATED by l_r50.py (r50-L, run 5040) -- do not hand-edit.']
for k, v in MAC.items():
    tex.append('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%% %s' % (k, k, v['value'], v['meaning']))
open(os.path.join(OUT, 'survey_numbers_round5040.tex'), 'w').write('\n'.join(tex) + '\n')
json.dump(MAC, open(os.path.join(OUT, 'macros_L.json'), 'w'), indent=1)
print('%d macros, %d checks failed' % (len(MAC), len(FAIL)))
for f in FAIL:
    print('  FAILED:', f)
sys.exit(1 if FAIL else 0)
