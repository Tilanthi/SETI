#!/usr/bin/env python3
r"""l_r44.py -- v4.56 L (limits & interpretation), run 4540, macro prefix \Rl (letters only).

results/L/{eps,s12,s14,refs}/ and (phase 2) X's coherence hand-off; writes ONLY under results/L/:
  survey_numbers_round4640.tex, macros_L.json, *.csv, table1_L.json, table5_notes_L.csv.

ONE COMMAND (container):  source <work>/SETI/r43build/env.sh; python3 code/L/l_r44.py [--coh-extra CSV] [--fold-s14]
  --coh-extra CSV  per-EB measured coherence for EBs measured in r44 (columns eb, eta_meas, eta_err, freq_GHz[, method]);
                   applied exactly as CAL (cal_r43.scale: C(nu_w) = C^((nu_w/nu_ref)^2), K1 ends +-1.96 sigma, cap 1).
  --fold-s14       fold the further-EB window limits of results/L/s14/further_window_limits.csv into per-system minima
"""
import argparse, csv, json, math, os, re, sys, statistics as st
import numpy as np

R44 = '<work>/SETI/r51build/i51/chain/r44inputs/R44'
R45 = '<work>/SETI/review_r45'
CH = '<work>/SETI/r51build/i51/chain'          # v4.44 record tree, READ-ONLY
DEP = os.path.join(CH, 'ALMA_Technosignatures_40pc')
R46 = '<work>/SETI/review_r46'
R47 = '<work>/SETI/review_r47'
R48 = '<work>/SETI/review_r48'
OUT = '<work>/SETI/review_r54/tmpL/l48out'
L45 = os.path.join(R45, 'results', 'L')
L44 = os.path.join(R44, 'results', 'L')
sys.path.insert(0, '<work>/SETI/review_r54/code/L/r48copy')
os.makedirs(OUT, exist_ok=True)
ap = argparse.ArgumentParser()
ap.add_argument('--coh-extra', default=None)
ap.add_argument('--fold-s14', action='store_true')
ap.add_argument('--r45', action='store_true', help='apply the r45 rules (rules_r45 L1-L6); without it the v4.44 numbers are reproduced')
ap.add_argument('--coh-r45', default=None, help='r45 hyd coherence measurements (eb, eta_meas, eta_err, freq_GHz, method)')
ap.add_argument('--f-overlay', default=None, help='phase 2: Phase-F overlay (results/F/f_windows.csv)')
ap.add_argument('--x45', default=None, help='phase 2: X45 re-read windows (eb, nu_lo_GHz, ul_nodecor_ratio = new/record no-coherence unit)')
ap.add_argument('--x46', default=None, help='r46 phase 2: X46 re-read windows, same format as --x45 (replaces the X45 ratio where both exist)')
ap.add_argument('--coh46', default=None, help='r46: self-calibration/transfer pairs (coh46_pairs.csv from coh46_collect.py)')
ap.add_argument('--exclude-windows', default=None, help='r46 L46-9: windows that cannot set a limit (eb, nu_lo_GHz, why)')
ap.add_argument('--members', type=int, default=57, help='r46 L46-10: 60 = every system with a fine-channel limit')
ap.add_argument('--r47', action='store_true', help='r47 rules (rules_r47 L47-1..7): 3-star flux scale + common term, r47 block, \\Gl output')
ap.add_argument('--r48', action='store_true', help='r48 rules (rules_r48 L48-1..8): per-target coherence/sigma (L3), worst-case frame loss in K (L5), r48 block, \\Jl output')
ap.add_argument('--pass1', action='store_true', help='r48: skip the r48 block (first pass, before bl/drift records exist)')
ap.add_argument('--coh-key', default=None, help='r48 L3: per-window-key coherence re-evaluations (key, C, s, nu, method)')
ap.add_argument('--l5k', default=None, help='r48 L5: per-system limit factor 1/(1-loss) for unconstrained-frame limit EBs (system, eb, factor)')
ap.add_argument('--c4drop', default=None, help='r46 phase 2: early-cycle windows whose parallax factor is dropped (eb, nu_lo_GHz, c4) per X46 F6')
ARGS = ap.parse_args()

MAC, FAIL = {}, []


def m(k, v, meaning, source):
    assert re.fullmatch(r'Kl[A-Za-z]+', k), k
    assert k not in MAC, k
    MAC[k] = dict(value=str(v), meaning=meaning, source=source)


def ck(label, ok, detail=''):
    print('  %-90s %s  %s' % (label[:90], 'PASS' if ok else 'FAIL', detail))
    if not ok:
        FAIL.append(label)


def sci(x, nd=1):
    if x is None or not np.isfinite(x):
        return '--'
    e = int(math.floor(math.log10(abs(x))))
    a = x / 10 ** e
    s = ('%.' + str(nd) + 'f') % a
    if float(s) >= 10:
        e += 1; s = ('%.' + str(nd) + 'f') % (x / 10 ** e)
    return '%s\\times10^{%d}' % (s, e)


def rows(p):
    return list(csv.DictReader(open(p)))


def F(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float('nan')


# ================================================================ r46 L46-1..4: self-calibration vs transfer pairs (before anything uses C)
PAIRS, D46 = [], dict(n=0, med=0.0, delta=0.0, s=0.10, q16=-0.10, q84=0.10, se=float('nan'), use=False)
if ARGS.coh46:
    for r in rows(ARGS.coh46):
        if r['kind'] != 'pair' or not F(r['C_self']) > 0 or not F(r['C_pt']) > 0:
            continue
        e_ = (F(r['nu_pt']) / F(r['nu_self'])) ** 2 if F(r['nu_self']) > 0 and F(r['nu_pt']) > 0 else 1.0
        cs = min(F(r['C_self']) ** e_, 1.0)
        PAIRS.append(dict(eb=r['eb'], system=r['system'], array=r['array'], C_self=cs, C_pt=min(F(r['C_pt']), 1.0), d=cs - min(F(r['C_pt']), 1.0),
                          scale=F(r['scale']), origin=r['origin'], source=r['source'], nu=F(r['nu_pt'])))
    _d = np.array([x['d'] for x in PAIRS])
    if len(_d):
        _rb = np.random.default_rng(46401)
        _bm = np.array([np.median(_rb.choice(_d, _d.size)) for _ in range(4000)])
        _med = float(np.median(_d)); _se = float(np.std(_bm))
        _s = float(1.4826 * np.median(np.abs(_d - _med)))
        _small = _d.size < 5
        D46 = dict(n=int(_d.size), med=_med, se=_se, s=max(_s, 0.10) if _small else _s, s_raw=_s,
                   q16=float(np.percentile(_d, 16)), q84=float(np.percentile(_d, 84)), use=True, small=_small)
        D46['delta'] = _med if abs(_med) > 2 * _se else 0.0          # L46-4(b)
        if _small:                                                   # L46-4(c): spread at least 0.10 each side
            D46['q16'] = min(D46['q16'] - _med, -D46['s']) + _med; D46['q84'] = max(D46['q84'] - _med, D46['s']) + _med
    with open(os.path.join(OUT, 'coh46_pairs_used.csv'), 'w', newline='') as fh:
        if PAIRS:
            w = csv.DictWriter(fh, fieldnames=list(PAIRS[0])); w.writeheader(); w.writerows(PAIRS)
# median transferred coherence of the v4.45 limit EBs (rule L46-4 d, fixed input, no circularity)
MEDT45 = float(np.median([F(r['C']) for r in rows(os.path.join('<work>/SETI/review_r45/results/L', 'coherence_limit_windows_L.csv'))
                          if r['class'] == 'transferred']))


def c46_trans(C):
    """L46-4(b): adopted transferred coherence and its two ends (16/84 of the pair spread)"""
    c0 = min(1.0, C + D46['delta'])
    return c0, max(0.05, min(1.0, c0 + D46['q16'] - D46['med'])), min(1.0, c0 + D46['q84'] - D46['med'])


def c46_est(est_K):
    """L46-4(d): estimated coherence = min(K x calibrator estimate, median transferred of the limit EBs - s), +- s"""
    c0 = min(est_K, MEDT45 - D46['s'])
    return c0, max(0.05, c0 - D46['s']), min(1.0, c0 + D46['s'])


# ---------------------------------------------------------------- record macros (read-only lookup)
REC = {}
for f in sorted(os.listdir(os.path.join(CH, 'numbers'))):
    if f.endswith('.tex') and 'drive' not in f:
        for k, v in re.findall(r'\\(?:re|provide)?newcommand\{\\([A-Za-z]+)\}\{([^%\n]*)\}', open(os.path.join(CH, 'numbers', f), errors='ignore').read()):
            REC[k] = v.strip()


def rv(k):
    return REC[k]


# ================================================================ coherence table (record K1, optionally + r44 measurements)
COHF = os.path.join(CH, 'r43inputs/CAL/coh_windows_r43.csv')
COH_USED = COHF
NEWMEAS = {}
if ARGS.coh_extra:
    _xr = rows(ARGS.coh_extra)
    _errs = [F(r['eta_err']) for r in _xr if F(r.get('eta_meas')) > 0 and F(r.get('eta_err')) >= 0]
    ERR_FILL = float(np.median(_errs)) if _errs else 0.05
    NOERR = []
    for r in _xr:
        if not F(r.get('eta_meas')) > 0:
            continue                   # pending / not measured rows are skipped (PARTIAL hand-off)
        if not F(r.get('eta_err')) >= 0:   # measured from a single held-out scan: no scan-to-scan error -> median error of the others
            r['eta_err'] = repr(ERR_FILL); NOERR.append(r['eb'])
        NEWMEAS[r['eb'].strip()] = dict(C=F(r['eta_meas']), s=F(r['eta_err']), nu=F(r.get('freq_GHz') or r.get('freq')),
                                       method=r.get('method', 'phase transfer (C1)'))
    cw = rows(COHF)
    for r in cw:
        x = NEWMEAS.get(r['eb'])
        if not x:
            continue
        nuw = float(r['key'].split('|')[-1])
        e = (nuw / x['nu']) ** 2
        C = min(x['C'] ** e, 1.0)
        sC = e * x['C'] ** (e - 1) * x['s']
        r.update(C='%.6f' % C, status='validated', C_fav='%.6f' % min(C + 1.96 * sC, 1.0),
                 C_adv='%.6f' % max(C - 1.96 * sC, 1e-3), source=x['method'] + ' (r44)', adv_rule='measured -1.96 sigma')
    COH_USED = os.path.join(OUT, 'coh_windows_r45L.csv')
    with open(COH_USED, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(cw[0].keys())); w.writeheader(); w.writerows(cw)

# ================================================================ r48 L3 (rules_r48 L48-3): per-target C in multi-target EBs
COHKEY = {}
if ARGS.r48 and ARGS.coh_key:
    for r in rows(ARGS.coh_key):
        COHKEY[r['key']] = dict(C=F(r['C']), s=F(r['s']), nu=F(r['nu']), method=r['method'])
    cw = rows(COH_USED)
    _hit = 0
    for r in cw:
        x = COHKEY.get(r['key'])
        if not x:
            continue
        nuw = float(r['key'].split('|')[-1]); e = (nuw / x['nu']) ** 2
        C = min(x['C'] ** e, 1.0); sC = e * x['C'] ** (e - 1) * x['s']
        r.update(C='%.6f' % C, status='validated', C_fav='%.6f' % min(C + 1.96 * sC, 1.0),
                 C_adv='%.6f' % max(C - 1.96 * sC, 1e-3), source=x['method'], adv_rule='measured -1.96 sigma')
        _hit += 1
    ck('L48-3 every per-target coherence key found in the coherence table', _hit == len(COHKEY), '%d/%d' % (_hit, len(COHKEY)))
    COH_USED = os.path.join(OUT, 'coh_windows_r48L.csv')
    with open(COH_USED, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(cw[0].keys())); w.writeheader(); w.writerows(cw)

# ================================================================ r45 L1: ONE coherence rule (self-cal > transfer > estimate x K)
K45 = K45LO = 1.0
FOV, X45R = {}, {}
D45 = 0.0
NEW45 = {}
EST28 = []
if ARGS.r45:
    cw = rows(COH_USED)
    # (i) r45 measurements (AU Mic self-calibration / HD 202628 transfer), same frequency scaling as CAL
    if ARGS.coh_r45 and os.path.exists(ARGS.coh_r45):
        for r in rows(ARGS.coh_r45):
            if F(r.get('eta_meas')) > 0:
                NEW45[r['eb'].strip()] = dict(C=F(r['eta_meas']), s=F(r['eta_err']), nu=F(r['freq_GHz']), method=r['method'])
        for r in cw:
            x = NEW45.get(r['eb'])
            if not x:
                continue
            nuw = float(r['key'].split('|')[-1]); e = (nuw / x['nu']) ** 2
            C = min(x['C'] ** e, 1.0); sC = e * x['C'] ** (e - 1) * x['s']
            r.update(C='%.6f' % C, status='validated', C_fav='%.6f' % min(C + 1.96 * sC, 1.0),
                     C_adv='%.6f' % max(C - 1.96 * sC, 1e-3), source=x['method'] + ' (r45)', adv_rule='measured -1.96 sigma')
    _fw = {r['eb']: r for r in rows(os.path.join(L44, 's14', 'further_window_limits.csv'))}
    _cwe = {}
    for r in rows(COHF):
        if F(r.get('eta_dec_record')) > 0:
            _cwe.setdefault(r['eb'], F(r['eta_dec_record']))
    for r in rows(ARGS.coh_extra):
        est, how = F(r.get('eta_record_estimate')), 'x44 eta_record_estimate'
        if not est > 0 and r['eb'] in _fw and F(_fw[r['eb']].get('eta_coh')) > 0:
            est, how = F(_fw[r['eb']]['eta_coh']), 's14 further-window calibrator estimate'
        if not est > 0 and r['eb'] in _cwe:
            est, how = _cwe[r['eb']], 'record eta_dec'
        EST28.append(dict(eb=r['eb'], system=r['system'], band=r['band'], freq_GHz=r['freq_GHz'], transferred=F(r['eta_meas']),
                          transferred_err=F(r['eta_err']), estimate=est, estimate_source=how, ratio=F(r['eta_meas']) / est))
    _rat = np.array([x['ratio'] for x in EST28 if np.isfinite(x['ratio'])])
    ck('L1c: an estimate exists for every one of the 28 measured EBs', len(_rat) == len(EST28) == 28, '%d/%d' % (len(_rat), len(EST28)))
    K45, K45LO = float(np.median(_rat)), float(np.percentile(_rat, 16))
    # (iii) one-sided transfer bias d (L1b'): EBs with both a self-calibration and a transfer
    _pairs = [(F(r['eta_meas']), F(r['eta_pt']), r['system']) for r in rows(os.path.join(CH, 'r43inputs/RAWA/coh/rawa_coherence_eb.csv'))
              if 'self' in r['method'] and F(r.get('eta_pt')) > 0]
    D45 = float(np.median([a - b for a, b, _ in _pairs]))
    ck("L1b': every self-cal/transfer pair has transfer below self-cal", all(b < a for a, b, _ in _pairs), _pairs)
    for r in cw:
        src = r.get('source', '')
        if 'self' in src.lower():
            r['l1_class'] = 'self-calibration'
        elif 'phase transfer' in src:
            r['l1_class'] = 'transferred'
            r['C_fav'] = '%.6f' % min(1.0, F(r['C']) + D45)
            if ARGS.coh46:
                _c, _a, _f = c46_trans(F(r['C']))
                r.update(C='%.6f' % _c, C_adv='%.6f' % _a, C_fav='%.6f' % _f, adv_rule='r46 L46-4b pair spread 16/84')
        else:
            r['l1_class'] = 'estimated'
            C0 = F(r['C'])
            r.update(C='%.6f' % (C0 * K45), C_fav='%.6f' % min(C0, 1.0), C_adv='%.6f' % (C0 * K45LO), status='unverified',
                     adv_rule='estimate x 16th percentile of transferred/estimate (28 EBs)')
            if ARGS.coh46:
                _c, _a, _f = c46_est(C0 * K45)
                r.update(C='%.6f' % _c, C_adv='%.6f' % _a, C_fav='%.6f' % _f, adv_rule='r46 L46-4d')
    # (iv) phase 2: Phase-F overlay. Every mirrored window: limit / R (dirty beam at the extracted-true separation);
    #      class-E windows re-read at the star by X45: limit x (new / record no-coherence unit) instead (rules_r45 F3, F5).
    FOV, X45R = {}, {}
    if ARGS.f_overlay:
        for r in rows(ARGS.f_overlay):
            if F(r.get('R')) > 0:
                FOV[(r['eb'], round(F(r['nu_lo_GHz']), 2))] = dict(R=F(r['R']), cls=r.get('cls') or r.get('class') or '')
        if ARGS.x45:
            for r in rows(ARGS.x45):
                if F(r.get('ul_nodecor_ratio')) > 0:
                    X45R[(r['eb'], round(F(r['nu_lo_GHz']), 2))] = F(r['ul_nodecor_ratio'])
        if ARGS.x46:                      # r46 phase 2: X46 re-reads replace the X45 ratio (same no-coherence unit convention)
            for r in rows(ARGS.x46):
                if F(r.get('ul_nodecor_ratio')) > 0:
                    X45R[(r['eb'], round(F(r['nu_lo_GHz']), 2))] = F(r['ul_nodecor_ratio'])
        _nk = _ne = _nx = 0
        for r in cw:
            kk = (r['eb'], round(float(r['key'].split('|')[-1]), 2))
            if kk not in FOV and kk not in X45R:
                continue
            sc0 = F(r.get('ul_scale')) if F(r.get('ul_scale')) > 0 else 1.0
            if kk in X45R:
                r['ul_scale'] = '%.6f' % (sc0 * X45R[kk]); r['f_overlay'] = 'E re-read'; _nx += 1
            else:
                r['ul_scale'] = '%.6f' % (sc0 / FOV[kk]['R']); r['f_overlay'] = '%s / R' % FOV[kk]['cls']
                _nk += FOV[kk]['cls'] == 'K'; _ne += FOV[kk]['cls'] == 'E'
        m('KlFNWinK', _nk, 'mirrored fine windows used for limits kept with limit / R (loss < 2 per cent)', 'F overlay')
        m('KlFNWinENotRead', _ne, 'loss >= 2 per cent windows not re-read: limit / R', 'F overlay')
        m('KlFNWinReread', _nx, 'mirrored fine windows re-read at the star (new limit)', 'F overlay + X45')
    C4D = {}
    if ARGS.c4drop:                       # r46 L46-7: early-cycle parallax factor dropped per X46 F6 (limit x c4)
        for r in rows(ARGS.c4drop):
            if F(r.get('c4')) > 0:
                C4D[(r['eb'], round(F(r['nu_lo_GHz']), 2))] = F(r['c4'])
        _n4 = 0
        for r in cw:
            kk = (r['eb'], round(float(r['key'].split('|')[-1]), 2))
            if kk in C4D:                             # L46-11: the re-read ratio is relative to the record unit, which holds the factor
                r['ul_scale'] = '%.6f' % ((F(r.get('ul_scale')) if F(r.get('ul_scale')) > 0 else 1.0) * C4D[kk]); _n4 += 1
        m('KlCFourNWin', _n4, 'fine windows whose early-cycle factor was dropped (not re-read)', 'c4drop')
    COH_USED = os.path.join(OUT, 'coh_windows_r45L.csv')
    with open(COH_USED, 'w', newline='') as fh:
        _fn = list(cw[0].keys()) + [k for k in ('f_overlay',) if k not in cw[0]]
        w = csv.DictWriter(fh, fieldnames=_fn, restval=''); w.writeheader(); w.writerows(cw)
    with open(os.path.join(OUT, 'coherence_28_L.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(EST28[0])); w.writeheader(); w.writerows(EST28)
    m('KlCohK', '%.2f' % K45, 'median transferred/estimated coherence over the 28 EBs measured in the previous run (factor applied to every estimate)', 'coherence_28_L.csv')
    m('KlCohKLo', '%.2f' % K45LO, '16th percentile of that ratio (adverse end for estimates)', 'coherence_28_L.csv')
    m('KlCohTwentyEightNAll', len(EST28), 'EBs with both a calibrator estimate and a transferred coherence (measured in the previous run)', 'x44')
    m('KlCohTwentyEightMed', '%.2f' % np.median([x['transferred'] for x in EST28]), 'median transferred coherence of the 28 EBs', 'x44')
    m('KlCohTwentyEightEstMed', '%.2f' % np.median([x['estimate'] for x in EST28]), 'median calibrator-scatter estimate of the same 28 EBs', 'x44 + s14')
    m('KlCohTransBias', '%.2f' % D45, 'median (self-calibration - transfer) over the EBs with both (one-sided)', 'rawa_coherence_eb')
    m('KlCohTransBiasLo', '%.2f' % min(a - b for a, b, _ in _pairs), 'smallest such difference', 'rawa')
    m('KlCohTransBiasHi', '%.2f' % max(a - b for a, b, _ in _pairs), 'largest such difference', 'rawa')
    m('KlCohTransNPairs', len(_pairs), 'EBs with both a self-calibration and a transfer', 'rawa')

# ================================================================ occurrence machinery (occ_r43, record + this coherence)
os.environ['OCC_OUT'] = '<work>/SETI/review_r54/tmpL/occ'
import occ_probe45 as occ_probe  # noqa: E402
print('[L] loading occ_r43 (coherence %s)' % COH_USED)
G = occ_probe.load(coh=COH_USED)
MAINSYS, BYS, best_window, ul, q_primary, f95, GW = (G[k] for k in ('MAINSYS', 'BYS', 'best_window', 'ul', 'q_primary', 'f95', 'GW'))
EXCL46 = []
if ARGS.exclude_windows:                 # L46-9: windows that cannot set a limit (removed before any best-window choice)
    _xk = {(r['eb'], round(F(r['nu_lo_GHz']), 2)) for r in rows(ARGS.exclude_windows)}
    for s_, ws_ in BYS.items():
        for w_ in list(ws_):
            if (w_['eb'], round(F(w_['nu_lo_GHz']), 2)) in _xk:
                ws_.remove(w_); EXCL46.append((s_, w_['key']))
    G['_BW'].clear()
if ARGS.members == 60:                   # L46-10
    MAINSYS[:] = sorted(BYS)
N = len(MAINSYS)
SC = {}
for sc in ('nom', 'fav', 'adv'):
    U = {s: ul(best_window(s, sc), sc) for s in MAINSYS}
    SC[sc] = U
FOLD = {}
if ARGS.fold_s14:
    FW = {r['eb']: r for r in rows(os.path.join(L44, 's14', 'further_window_limits.csv'))}
    for r in rows(os.path.join(L44, 's14', 'per_system_merge.csv')):
        if r['which'] == 'further' and r['system'] in SC['nom']:
            eb = r['further_window'].split('|')[1]
            ulf, src = F(r['merged_UL_W']), FW.get(eb, {}).get('eta_coh_source', '')
            if eb in NEWMEAS or eb in NEW45:   # measurement of a further limit EB: replace the calibrator estimate (CAL scaling)
                x = NEW45.get(eb) or NEWMEAS[eb]; nuw = float(r['further_window'].split('|')[2].split()[0])
                Cn = min(x['C'] ** ((nuw / x['nu']) ** 2), 1.0)
                if ARGS.coh46 and 'self' not in str(x['method']).lower():
                    Cn = c46_trans(Cn)[0]                                  # L46-4(b)
                ulf, src = ulf * F(FW[eb]['eta_coh']) / Cn, 'measured (r44)'
            elif ARGS.r45 and src.startswith('calibrator estimate'):
                ulf = ulf / K45            # L1c: every estimate x K
            if ulf >= SC['nom'][r['system']]:
                continue               # after a coherence measurement the main window may win again
            FOLD[r['system']] = dict(ratio=ulf / SC['nom'][r['system']], eb=eb, window=r['further_window'], coh_src=src)
    ck('S14 fold: every merged system found', bool(NEWMEAS) or len(FOLD) == sum(1 for r in rows(os.path.join(L44, 's14', 'per_system_merge.csv')) if r['which'] == 'further' and r['position_conditional'] == '0'), len(FOLD))
    for sc in SC:                      # same ratio applied in all three coherence scenarios (approximation, CHANGELOG)
        for k, v in FOLD.items():
            SC[sc][k] = SC[sc][k] * v['ratio']
    m('KlFoldNSys', len(FOLD), 'secure systems whose limit is set by a further EB', 's14/per_system_merge.csv')
    m('KlFoldNWin', sum(1 for r in rows(os.path.join(L44, 's14', 'further_window_limits.csv')) if r['status'] == 'limit'), 'further fine windows with a limit', 's14')
    m('KlFoldNWinAll', len(rows(os.path.join(L44, 's14', 'further_window_limits.csv'))), 'further fine windows examined', 's14')
_qp = q_primary
def q_primary(s_, E, sc='nom'):
    return _qp(s_, E / FOLD[s_]['ratio'] if s_ in FOLD else E, sc)
# ---------------- r48 L5 (rules_r48 L48-5): worst-case frame loss in K for limit EBs whose frame is not fixed by a fit (> 3 %)
L5K = {}
if ARGS.r48 and ARGS.l5k:
    for r in rows(ARGS.l5k):
        L5K[r['system']] = F(r['factor'])
    ck('L48-5 every K-factor system is in the sample', all(k in SC['nom'] for k in L5K), [k for k in L5K if k not in SC['nom']])
    for sc in SC:
        for k, v in L5K.items():
            SC[sc][k] = SC[sc][k] * v
    _qp2 = q_primary
    def q_primary(s_, E, sc='nom'):
        return _qp2(s_, E / L5K[s_] if s_ in L5K else E, sc)
U = SC['nom']
med = {sc: float(np.median(list(SC[sc].values()))) for sc in SC}
n15 = {sc: sum(v <= 1e15 for v in SC[sc].values()) for sc in SC}
n16 = {sc: sum(v <= 1e16 for v in SC[sc].values()) for sc in SC}
ck('N systems = %d (membership rule)' % ARGS.members, N == ARGS.members, N)
