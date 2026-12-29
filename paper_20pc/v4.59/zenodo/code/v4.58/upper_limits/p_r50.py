#!/usr/bin/env python3
r"""r50-P generator (prefix \Wp, run 5050): occurrence bound and the selection record (rules_r50 P50-1..7).
Inputs (read-only): L q_i table + system limits (default r48 L = the v4.49 values; --L for r50 L), the v4.49 record tree
(occ_r43 machinery via occ_probe: windows, per-channel grid, line mask, the r43 P13 feature audit), the record layers of
later re-reads (r44 X S4, r45 X45 S4, r44 L s14 further windows, r43 RAW-A eps Eri, r43 RAW-B).
Writes results/P/{survey_numbers_round5050.tex, macros_P.json, slices_P.csv, zero_P.csv, p_r50.json}.
Run: source <work>/SETI/r43build/env.sh; python3 -B code/P/p_r50.py [--L DIR] [--qvar CSV ...]   (~40 s)
"""
import argparse, csv, json, math, os, statistics as st, sys
import numpy as np

R50 = '<work>/SETI/review_r50'
CH = '<work>/SETI/r49build/i49/chain'           # v4.49 record tree (read-only)
ap = argparse.ArgumentParser()
ap.add_argument('--L', default='<work>/SETI/review_r48/results/L')
ap.add_argument('--qvar', nargs='*', default=[], help='extra q_i tables (system,E,q[,variant]) from L r50 coherence variants')
ap.add_argument('--out', default=os.path.join(R50, 'results', 'P'))
A = ap.parse_args()
os.makedirs(A.out, exist_ok=True)
MAC, REC, FAIL = {}, {}, []


def m(k, v, meaning, source):
    assert k.isalpha() and k.startswith('Wp'), k
    MAC[k] = dict(value=str(v), meaning=meaning, source=source)


def ck(label, ok, detail=''):
    print('  [%s] %s %s' % ('ok' if ok else 'FAIL', label, detail))
    if not ok:
        FAIL.append(label)


def rows(p):
    return list(csv.DictReader(open(p)))


def F(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float('nan')


def f95(qs, target=0.05):
    q = np.asarray(list(qs), float)
    if np.prod(1 - q) > target:
        return float('inf')
    lo, hi = 0.0, 1.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if np.prod(1 - mid * q) > target else (lo, mid)
    return 0.5 * (lo + hi)


# ================================================================ P50-1 occurrence bound from L's q_i
QE = {}
for r in rows(os.path.join(A.L, 'qi_E_L.csv')):
    QE.setdefault(float(r['E']), {})[r['system']] = float(r['q'])
SL = rows(os.path.join(A.L, 'system_limits_L.csv'))
SYS = [r['system'] for r in SL]
N = len(SYS)
q15, q16 = QE[1e15], QE[1e16]
ck('q_i table covers exactly the 60 limit systems', set(q15) == set(SYS) == set(q16), '%d/%d' % (len(q15), N))
F15, F16 = f95(q15.values()), f95(q16.values())
FLOOR = 1 - 0.05 ** (1 / N)
OC = {float(r['E']): r for r in rows(os.path.join(A.L, 'occ_curve_L.csv'))}
ck('f95(1e15) equals L occ_curve to 1e-6', abs(F15 - F(OC[1e15]['f_p_nom'])) < 1e-6, '%.6f vs %s' % (F15, OC[1e15]['f_p_nom']))
REC['f95'] = dict(f15=F15, f16=F16, sumq15=sum(q15.values()), sumq16=sum(q16.values()), floor=FLOOR, N=N,
                  fav15=F(OC[1e15]['f_p_fav']), adv15=F(OC[1e15]['f_p_adv']), fav16=F(OC[1e16]['f_p_fav']), adv16=F(OC[1e16]['f_p_adv']),
                  L0_at_011=float(np.prod(1 - 0.11 * np.asarray(list(q15.values())))))
m('WpFninefive', '%.1f' % (100 * F15), 'f95 at 1e15 W, per cent, one decimal (unrounded q_i; use everywhere, "about")', 'L qi_E_L.csv, Eq. 3')
m('WpFninefiveTwo', '%.2f' % (100 * F15), 'f95 at 1e15 W, two decimals (check only)', 'same')
m('WpFninefiveSixteen', '%.1f' % (100 * F16), 'f95 at 1e16 W, per cent', 'same')
m('WpSumq', '%.1f' % sum(q15.values()), 'sum of q_i at 1e15 W', 'same')
m('WpNeff', '%.0f' % (math.log(0.05) / math.log(1 - F15)), 'perfectly sensitive systems giving the same bound at 1e15 W', 'same')
m('WpFloorPct', '%.1f' % (100 * FLOOR), 'floor 1-0.05^(1/N), per cent', 'N')
m('WpNSys', N, 'systems in Eq. 3', 'L')
m('WpFninefiveCohUp', '%.1f' % (100 * REC['f95']['fav15']), 'f95(1e15) with every transferred coherence raised (Fig. occurrence shading, upper coherence)', 'L occ_curve f_p_fav')
m('WpFninefiveCohDown', '%.1f' % (100 * REC['f95']['adv15']), 'f95(1e15) with every transferred coherence lowered (shading, lower coherence)', 'L occ_curve f_p_adv')
m('WpLzeroAtEleven', '%.4f' % REC['f95']['L0_at_011'], 'L0 at f = 0.11 (above 0.05, so "below 11" is wrong)', 'Eq. 3')
VAR = {}
for p in A.qvar:                                   # P50-7: L's r50 coherence variants
    t = {}
    R_ = rows(p)
    if R_ and 'E' not in R_[0]:                    # wide form (L r50 qi_variants_L.csv): q_<variant> columns at 1e15 W
        for c in [c for c in R_[0] if c.startswith('q_') and c != 'q_1e15_record']:
            t[c[2:]] = {r['system']: float(r[c]) for r in R_}
        R_ = []
    for r in R_:
        if abs(float(r['E']) - 1e15) / 1e15 < 1e-6:
            t.setdefault(r.get('variant', os.path.basename(p)), {})[r['system']] = float(r['q'])
    for k, v in t.items():
        VAR[k] = dict(f95=f95(v.values()), sumq=sum(v.values()), n=len(v))
REC['coh_variants'] = VAR
for k, v in VAR.items():
    print('  coherence variant %-8s f95(1e15) %.4f  sum q %.2f  n %d' % (k, v['f95'], v['sumq'], v['n']))
for _k, _mk, _lab in (('fav', 'WpFninefiveCohUp', 'upper'), ('adv', 'WpFninefiveCohDown', 'lower')):
    if _k in VAR:                                  # L r50 current shading edges supersede the r48 occ_curve values
        m(_mk, '%.1f' % (100 * VAR[_k]['f95']), 'f95(1e15) at the %s edge of the Fig. occurrence coherence shading (L r50 q_i)' % _lab, 'L qi_variants_L.csv q_%s' % _k)
if 'allone' in VAR:
    m('WpFninefiveCohOne', '%.1f' % (100 * VAR['allone']['f95']), 'f95(1e15) with every coherence set to 1 (L r50 variant)', 'L qi_variants_L.csv')
if 'nom' in VAR:
    ck('L r50 nominal variant reproduces f95 to 0.05 pp', abs(VAR['nom']['f95'] - F15) < 5e-4, '%.4f vs %.4f' % (VAR['nom']['f95'], F15))

# ================================================================ record machinery (occ_r43: windows, grid, mask, audit)
os.environ['I44_CHAIN'] = CH
os.environ['CHAIN_DIR'] = CH
os.environ['OCC_OUT'] = os.path.join(R50, 'tmpP', 'occP')
sys.path.insert(0, os.path.join('<work>/SETI/r48build/i48/chain/r44inputs/R44/code/L'))
import occ_probe  # noqa: E402
_so = sys.stdout; sys.stdout = open(os.devnull, 'w')
try:
    G = occ_probe.load()
finally:
    sys.stdout.close(); sys.stdout = _so
GW, BIN, MASK, CHN, UW, BYS = G['GW'], G['BIN'], G['MASK'], G['CH'], G['UW'], G['BYS']
SW = {}
SWROWS = rows(os.path.join(CH, 'ALMA_Technosignatures_40pc', 'catalogues', 'spectral_windows.csv'))
for r in rows(os.path.join(CH, 'ALMA_Technosignatures_40pc', 'catalogues', 'spectral_windows.csv')):
    SW[(r['eb'], round(min(F(r['nu_lo_GHz']), F(r['nu_hi_GHz'])), 2))] = r
S14 = rows(os.path.join(CH, 'r44inputs', 'R44', 'results', 'L', 's14', 'further_window_limits.csv'))
S14K = {(r['eb'], round(F(r['nu_lo']), 2)): r for r in S14}


def masked_share(lo, hi):
    g = lo + (np.arange(int(math.ceil((hi - lo) / BIN))) + 0.5) * BIN
    mk = np.zeros(g.size, bool)
    for a, b in MASK:
        mk |= (g >= a) & (g <= b)
    return float(mk.mean())


# ================================================================ P50-2 slices (60 rows) and total distinct coverage
OUT = []
for r in SL:
    s, key = r['system'], r['best_window']
    k = key.split('|'); eb = k[1]; nu = float(k[2].split()[0])
    lab = key.split('(')[1].rstrip(')') if '(' in key else ''
    w = SW.get((eb, round(nu, 2)))
    if key in GW:                                      # main-sample window on the record 1 MHz star-frame grid
        uw = [x for x in UW if x['key'] == key][0]
        lo, hi, cw = F(uw['nu_lo_GHz']), F(uw['nu_hi_GHz']), abs(F(uw['chan_width_Hz']))
        sl, src = GW[key].size * BIN, 'record grid of the limit window'
    else:                                              # limit set by another observation (L fold): its own window
        x = S14K.get((eb, round(nu, 2)))
        lo, hi, cw = F(x['nu_lo']), F(x['nu_hi']), abs(F(x['chan_width_Hz']))
        mf = F(x['masked_fraction'])
        if not np.isfinite(mf):
            mf = masked_share(min(lo, hi), max(lo, hi))
        sl, src = abs(hi - lo) * (1 - mf), 'other observation: width x (1 - masked fraction)'
    band = int(F(w['band'])) if w else (6 if 211 <= nu <= 275 else 7 if 275 < nu <= 373 else 0)
    OUT.append(dict(system=s, limit_eb=eb, band=band, nu_lo_GHz=round(min(lo, hi), 4), nu_hi_GHz=round(max(lo, hi), 4),
                    full_GHz=round(abs(hi - lo), 4), slice_GHz=round(sl, 3), chan_width_kHz=round(cw / 1e3, 3),
                    other_observation=int(r['from_further_eb'] == '1'), set_label=lab, q_1e15=round(q15[s], 4),
                    ul_W='%.3e' % F(r['ul_nom_W']), slice_source=src))
# total distinct unmasked fine-channel coverage per system (s1_r42 grid(): union over the system's windows, 1 MHz star frame)
FINE = {}
for x in UW:
    sw = SW.get((x['eb'], round(min(F(x['nu_lo_GHz']), F(x['nu_hi_GHz'])), 2)))
    FINE[x['key']] = (sw['search_class'] == 'A') if sw else (abs(F(x['chan_width_Hz'])) < 2.5e6)


def union_cov(ws):
    tot = set()
    for w in ws:
        nu, mk, pl = (np.array(v) for v in CHN[w['key']])
        o = np.argsort(nu); nu, mk, pl = nu[o], mk[o], pl[o]
        cw = abs(F(w['chan_width_Hz'])) / 1e9
        cen = nu[0] + (np.arange(int(math.ceil((nu[-1] - nu[0]) / BIN))) + 0.5) * BIN
        j = np.clip(np.searchsorted(nu, cen), 1, nu.size - 1)
        j = np.where(np.abs(nu[j - 1] - cen) < np.abs(nu[j] - cen), j - 1, j)
        cov = (np.abs(nu[j] - cen) <= 0.5 * cw + 1e-12) & ~mk[j] & np.isfinite(pl[j])
        msk = np.zeros(cen.size, bool)
        for a, b in MASK:
            msk |= (cen >= a) & (cen <= b)
        tot |= set(np.round(cen[cov & ~msk] / BIN).astype(np.int64).tolist())
    return len(tot) * BIN


COVF, COVALL = {}, {}
for o in OUT:
    ws = BYS.get(o['system'], [])
    COVF[o['system']] = union_cov([w for w in ws if FINE[w['key']]])
    COVALL[o['system']] = union_cov(ws)
    o['total_fine_cov_GHz'] = round(COVF[o['system']], 3)
with open(os.path.join(A.out, 'slices_P.csv'), 'w', newline='') as fh:
    wr = csv.DictWriter(fh, fieldnames=list(OUT[0])); wr.writeheader(); wr.writerows(sorted(OUT, key=lambda o: F(o['ul_W'])))
sls = [o['slice_GHz'] for o in OUT]
cws = [o['chan_width_kHz'] for o in OUT]
REC['slices'] = dict(median=st.median(sls), min=min(sls), max=max(sls), q25=float(np.percentile(sls, 25)),
                     n_below_1GHz=sum(x < 1 for x in sls), median_full=st.median([o['full_GHz'] for o in OUT]),
                     chan_kHz_min=min(cws), chan_kHz_max=max(cws), n_other_obs=sum(o['other_observation'] for o in OUT),
                     median_total_fine=st.median(COVF.values()), median_total_all=st.median(COVALL.values()),
                     n_band6=sum(o['band'] == 6 for o in OUT), bands={b: sum(o['band'] == b for o in OUT) for b in sorted({o['band'] for o in OUT})})
m('WpSliceMed', '%.1f' % REC['slices']['median'], 'median unmasked slice of the limit window (GHz), the frequency domain of Eq. 3', 'slices_P.csv')
m('WpSliceMin', '%.1f' % REC['slices']['min'], 'narrowest slice (GHz)', 'slices_P.csv')
m('WpSliceMax', '%.1f' % REC['slices']['max'], 'widest slice (GHz)', 'slices_P.csv')
m('WpSliceNBelowOne', REC['slices']['n_below_1GHz'], 'systems whose slice is narrower than 1 GHz', 'slices_P.csv')
m('WpFullMed', '%.1f' % REC['slices']['median_full'], 'median full width of the limit window (GHz)', 'slices_P.csv')
# interval form over every fine-channel (Class A) window of the system in the window catalogue (all EBs) + other observations
S14ALL = S14


def _norm(x):
    return x.split(' Gaia')[0].lower().replace(' ', '').replace('epsilon', 'eps')


def ivl_cov(sysname, mask=True):
    ns, tot = _norm(sysname), set()
    ivs = [(F(r['nu_lo_GHz']), F(r['nu_hi_GHz'])) for r in SWROWS if _norm(r['system']) == ns and r['search_class'] == 'A']
    ivs += [(F(r['nu_lo']), F(r['nu_hi'])) for r in S14ALL if _norm(r['system']) == ns or _norm(r['star']) == ns]
    for lo, hi in ivs:
        lo, hi = min(lo, hi), max(lo, hi)
        c = lo + (np.arange(int(math.ceil((hi - lo) / BIN))) + 0.5) * BIN
        mk = np.zeros(c.size, bool)
        if mask:
            for a, b in MASK:
                mk |= (c >= a) & (c <= b)
        tot |= set(np.round(c[~mk] / BIN).astype(np.int64).tolist())
    return len(tot) * BIN


CNM = {o['system']: ivl_cov(o['system'], False) for o in OUT}
CMK = {o['system']: ivl_cov(o['system'], True) for o in OUT}
for o in OUT:
    o['total_fine_GHz'] = round(CNM[o['system']], 3)
    o['total_fine_unmasked_GHz'] = round(CMK[o['system']], 3)
REC['slices'].update(median_total_nomask=st.median(CNM.values()), median_total_unmasked_ivl=st.median(CMK.values()))
ck('interval and grid forms of the unmasked total agree (median within 0.05 GHz)',
   abs(REC['slices']['median_total_unmasked_ivl'] - REC['slices']['median_total_fine']) < 0.05,
   '%.3f vs %.3f' % (REC['slices']['median_total_unmasked_ivl'], REC['slices']['median_total_fine']))
m('WpCovMed', '%.1f' % REC['slices']['median_total_nomask'], 'median total distinct sky frequency of a system\'s fine-channel windows, all its EBs, line bands included (GHz) = the abstract\'s "in all"', 'window catalogue intervals, 1 MHz union, 60 systems')
m('WpCovMedUnmasked', '%.1f' % REC['slices']['median_total_unmasked_ivl'], 'the same after removing the bands around the longer line list (GHz)', 'same, minus the record line mask')
m('WpChanMinKHz', '%.0f' % REC['slices']['chan_kHz_min'], 'narrowest channel of a limit window (kHz)', 'slices_P.csv')
m('WpChanMaxKHz', '%.0f' % REC['slices']['chan_kHz_max'], 'widest channel of a limit window (kHz)', 'slices_P.csv')
m('WpNOtherObs', REC['slices']['n_other_obs'], 'systems whose limit window is in another observation of the star', 'L system_limits')

# ================================================================ P50-6 band coverage (per-system slices)
B6, BANDS = 275.0 - 211.0, [(84, 116), (125, 163), (163, 211), (211, 275), (275, 373), (385, 500), (602, 720), (787, 950)]
ALLB = sum(b - a for a, b in BANDS)
e6 = sum(o['q_1e15'] * o['slice_GHz'] for o in OUT if o['band'] == 6) / B6
eall = sum(o['q_1e15'] * o['slice_GHz'] for o in OUT) / ALLB
e6_old = sum(o['q_1e15'] for o in OUT if o['band'] == 6) * 1.4 / B6
REC['band'] = dict(e6=e6, eall=eall, e6_median_slice=e6_old)


def frac_words(x):
    if 0.28 <= x < 0.4: return 'about a third of a detection'
    if 0.4 <= x < 0.7: return 'about half a detection'
    if 0.2 <= x < 0.28: return 'about a quarter of a detection'
    if 0.7 <= x < 1.4: return 'about one detection'
    inv = round(1 / x / 5) * 5 if x < 0.15 else round(1 / x)
    return 'about one detection in %d' % inv


m('WpBandSixExp', frac_words(e6), 'expected detections if every system had a 1e15 W transmitter anywhere in Band 6 (%.3f), per-system slices' % e6, 'slices_P.csv')
m('WpAllBandNum', '%.2f' % eall, 'expected detections over Bands 3-10 as a number', 'slices_P.csv')
m('WpAllBandGHz', '%d' % (10 * round(ALLB / 10)), 'summed sky frequency of ALMA Bands 3-10 (GHz, nearest 10)', 'ALMA Technical Handbook band edges')
m('WpBandSixNSys', sum(o['band'] == 6 for o in OUT), 'systems whose limit slice lies in Band 6 (the only ones that contribute to the Band-6 case)', 'slices_P.csv')
m('WpBandSixNum', '%.2f' % e6, 'expected detections, Band-6 case, as a number', 'slices_P.csv')
m('WpAllBandExp', frac_words(eall), 'same over Bands 3-10, 676 GHz (%.3f)' % eall, 'slices_P.csv')

# ================================================================ P50-4 zero qualifying events (T >= 6 away from the longer list)
A13 = G['A13']
Z = []
def layer(name, path, col, keycols=('eb', 'nu_lo_GHz')):
    R = rows(path)
    v = [(F(r[col]), r.get('star') or r.get('system', ''), r.get(keycols[0], ''), r.get(keycols[1], '')) for r in R]
    v = [x for x in v if np.isfinite(x[0])]
    mx = max(v) if v else (float('nan'), '', '', '')
    Z.append(dict(layer=name, n_windows=len(R), n_with_value=len(v), n_ge6=sum(x[0] >= 6 for x in v), T_max='%.3f' % mx[0],
                  where='%s %s %s' % mx[1:], column=col))
Z.append(dict(layer='record windows that can set a limit (r43 audit of every group outside the longer list)',
              n_windows=A13['n_limit_windows'], n_with_value=A13['n_audited'] + A13['n_column_only'], n_ge6=A13['n_ge6_all'],
              T_max='%.3f' % A13['M0_max_unmasked_all'], where=A13['M0_max_window'], column='audit_features + M0_max_unmasked'))
layer('true-position re-reads (r44)', os.path.join(CH, 'r44inputs/R44/results/X/s4_dT_windows.csv'), 'T_out_new')
layer('true-position re-reads (r45)', os.path.join(CH, 'r45inputs/R45/results/X45/s4_dT_windows.csv'), 'T_out_new')
layer('other observations of the same stars', os.path.join(CH, 'r44inputs/R44/results/L/s14/further_window_limits.csv'), 'T_max_outside_list', ('eb', 'nu_lo'))
layer('eps Eri Band 6 mosaic re-extraction', os.path.join(CH, 'r43inputs/RAWA/eps/eps_reext_windows.csv'), 'T_max_all')
layer('re-extracted windows (r43)', os.path.join(CH, 'r43inputs/RAWA/k1/reext_windows_r43.csv'), 'T_max_new')
# the 60 selected windows: largest value over every layer that reads that window
sel_max = []
for o in OUT:
    vals = []
    key = [x for x in SL if x['system'] == o['system']][0]['best_window'].split(' (')[0]
    if key in A13.get('_dummy', {}):
        pass
    for path, col, kc in ((os.path.join(CH, 'r44inputs/R44/results/X/s4_dT_windows.csv'), 'T_out_new', 'nu_lo_GHz'),
                          (os.path.join(CH, 'r45inputs/R45/results/X45/s4_dT_windows.csv'), 'T_out_new', 'nu_lo_GHz'),
                          (os.path.join(CH, 'r44inputs/R44/results/L/s14/further_window_limits.csv'), 'T_max_outside_list', 'nu_lo'),
                          (os.path.join(CH, 'r43inputs/RAWA/eps/eps_reext_windows.csv'), 'T_max_all', 'nu_lo_GHz'),
                          (os.path.join(CH, 'r43inputs/RAWA/k1/reext_windows_r43.csv'), 'T_max_new', 'nu_lo_GHz')):
        for r in rows(path):
            if r['eb'] == o['limit_eb'] and abs(F(r[kc]) - o['nu_lo_GHz']) < 0.02 and np.isfinite(F(r[col])):
                vals.append(F(r[col]))
    uw = [x for x in UW if x['key'] == key]
    if uw and np.isfinite(F(uw[0].get('M0_max_unmasked'))):
        vals.append(F(uw[0]['M0_max_unmasked']))
    if key in G['AUD'] and np.isfinite(F(G['AUD'][key].get('M0_max_unmasked'))):
        vals.append(F(G['AUD'][key]['M0_max_unmasked']))
    o['T_max_off_list'] = max(vals) if vals else float('nan')
    sel_max.append((o['T_max_off_list'], o['system']))
nsel_nan = sum(1 for x in sel_max if not np.isfinite(x[0]))
smax = max(x for x in sel_max if np.isfinite(x[0]))
REC['zero'] = dict(layers=Z, selected_max=smax, n_selected_without_value=nsel_nan,
                   selected_without_value=[x[1] for x in sel_max if not np.isfinite(x[0])],
                   n_ge6_any=sum(z['n_ge6'] for z in Z), selected_n_ge6=sum(1 for x in sel_max if x[0] >= 6))
with open(os.path.join(A.out, 'zero_P.csv'), 'w', newline='') as fh:
    wr = csv.DictWriter(fh, fieldnames=list(Z[0])); wr.writeheader(); wr.writerows(Z)
ck('P50-4 no window that can set a limit has T >= 6 away from the longer list (every layer)', REC['zero']['n_ge6_any'] == 0)
ck('P50-4 no selected window has T >= 6 away from the longer list', REC['zero']['selected_n_ge6'] == 0, 'max %.2f (%s)' % smax)
m('WpSelTmax', '%.1f' % smax[0], 'largest T away from the longer line list in any of the 60 limit windows', 'zero_P.csv')
m('WpAllTmax', '%.2f' % max(F(z['T_max']) for z in Z), 'largest T away from the longer line list in any window able to set a limit', 'zero_P.csv')
m('WpNLimWin', A13['n_limit_windows'] + len(S14), 'windows able to set a limit that were checked (record + other observations)', 'zero_P.csv')

# ================================================================ write
with open(os.path.join(A.out, 'slices_P.csv'), 'w', newline='') as fh:
    wr = csv.DictWriter(fh, fieldnames=list(OUT[0])); wr.writeheader(); wr.writerows(sorted(OUT, key=lambda o: F(o['ul_W'])))
json.dump(REC, open(os.path.join(A.out, 'p_r50.json'), 'w'), indent=1, default=str)
json.dump(MAC, open(os.path.join(A.out, 'macros_P.json'), 'w'), indent=1)
with open(os.path.join(A.out, 'survey_numbers_round5050.tex'), 'w') as fh:
    fh.write('%% r50-P (run 5050) generated by code/P/p_r50.py -- do not edit\n')
    for k, v in MAC.items():
        fh.write('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%% %s\n' % (k, k, v['value'], v['meaning']))
print(json.dumps({k: REC[k] for k in ('f95', 'slices', 'band')}, indent=1, default=str))
print(json.dumps(REC['zero'], indent=1, default=str))
print('FAIL' if FAIL else 'ALL OK', FAIL)
sys.exit(1 if FAIL else 0)
