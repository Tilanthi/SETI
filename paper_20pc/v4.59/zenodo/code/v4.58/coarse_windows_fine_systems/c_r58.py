#!/usr/bin/env python3
r"""r58-C generator (prefix \Uc, run 5830; rules_r58 C58-EDGE, C58-C1..C5). ONE command (container):
Stage 1 (c58_rank.py, ~3 min; skipped if results/C/rank_c58.json exists and C58_RERANK unset): window attribution of the v4.57
  all-83 Band 6 coverage (sandbox of the r57-L machinery; gate λ6/P(0) = r57).
Stage 2 (hyd, already run): code/C/hyd/c58_geom_hyd.py -> results/C/hyd/c58_geom.json.gz (md5 0d1e3d6f) — per-injection track geometry.
Stage 3 (here): EDGE vs INTERIOR at matched normalised power, λ6 effect, verdict; macros \Uc, CSVs.
"""
import csv, gzip, json, math, os, re, runpy, subprocess, sys
import numpy as np
from scipy.stats import norm

R = '<work>/SETI/review_r58'
OUT = os.path.join(R, 'results', 'C')
CHAIN = '<work>/SETI/r51build/i51/chain'
if os.environ.get('C58_RERANK') or not os.path.exists(os.path.join(OUT, 'rank_c58.json')):
    runpy.run_path(os.path.join(R, 'code', 'C', 'c58_rank.py'), run_name='rank')
RK = json.load(open(os.path.join(OUT, 'rank_c58.json')))
RANK = {r['key']: r for r in csv.DictReader(open(os.path.join(OUT, 'rank_c58.csv')))}
RANKR = {r['ref']: r for r in csv.DictReader(open(os.path.join(OUT, 'rank_c58.csv')))}
GEO = json.load(gzip.open(os.path.join(OUT, 'hyd', 'c58_geom.json.gz'), 'rt'))
MAC, FAIL = {}, []


def m(k, v, meaning, source):
    assert re.fullmatch(r'Uc[A-Z][A-Za-z]*', k), k
    assert k not in MAC, k
    MAC[k] = dict(value=str(v), meaning=meaning, source=source)


def ck(label, ok, detail=''):
    print('  [%s] %s %s' % ('ok' if ok else 'FAIL', label, detail), flush=True)
    if not ok:
        FAIL.append(label)


def wilson(k, n, z=1.0):
    if n == 0:
        return (float('nan'),) * 3
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, c - h, c + h


ck('stage 1 gate: sandbox coverage reproduces r57 λ6 and P(0)', RK['gate']['ok'], '%.6f %.6f' % (RK['gate']['lam6'], RK['gate']['P6']))
SEL = [RANKR[r]['key'] for r in RK['selected']]
ck('selection: >= 50 %% of Band 6 ∫q and >= 10 windows', RK['selected_share'] >= 0.5 and len(SEL) >= 10, '%d windows, %.3f' % (len(SEL), RK['selected_share']))

# ---------------------------------------------------------------- curve parameters used by the coverage
WL = {r['key']: r for r in csv.DictReader(open(os.path.join(CHAIN, 'r2c4', 'window_limits.csv')))}
CHF = {}
for p in ('<work>/SETI/review_r58/tmpC/sb/results/L/hyd/coarse_chan_rawa_r54.json.gz',
          '<work>/SETI/review_r55/results/C/hyd/coarse_chan_c55.json.gz',
          '<work>/SETI/review_r55/results/C/hyd/coarse_chan_vma_c55.json.gz'):
    if os.path.exists(p):
        CHF.update(json.load(gzip.open(p, 'rt'))['windows'])
# fine: frozen record injections (the file the fine curves were fitted to)
FROZ = {}
fine_i = {int(RANK[k]['i']): k for k in SEL if RANK[k]['kind'] == 'fine'}
with gzip.open(os.path.join(CHAIN, 'r40inputs', 'R2', 'frozen', 'injection_records.csv.gz'), 'rt') as fh:
    for r in csv.DictReader(fh):
        i = int(float(r['window_row']))
        if i in fine_i:
            FROZ.setdefault(i, []).append(r)

ROWS, PW = [], []
for k in SEL:
    g, rk = GEO[k], RANK[k]
    ck('geometry present ' + k[:40], 'err' not in g and g.get('n'), g.get('err', ''))
    if 'err' in g:
        continue
    f = np.array(g['f']); pl = np.array(g['ploc_rel']); y = np.array(g['rec6'], bool)
    de = np.array(g['de']); dm = np.array(g['dm'])
    ck('record edge field reproduced by the track geometry ' + k[:30], g['edge_field_maxdev'] is not None and g['edge_field_maxdev'] < 1e-3, g['edge_field_maxdev'])
    if rk['kind'] == 'fine':
        w = WL[k]; mu, s, A = float(w['mu_l']), float(w['s_l']), float(w['A_l'])
        fr = FROZ[int(rk['i'])]
        ff = np.array([float(r['f_over_ptrig']) for r in fr]); yy = np.array([r['rec6'] == '1' for r in fr])
        ck('fine injections on hyd = frozen record ' + k[:30], ff.size == f.size and np.allclose(ff, f, rtol=1e-5) and (yy == y).all(), '%d/%d' % (ff.size, f.size))
    else:
        c = CHF.get(k)
        fit = g.get('fit') or {}
        if c is not None:
            mu, s, A = c['mu_l'], c['s_l'], c['A_l']
            ck('coarse curve (coverage channel record) = hyd fits_cache ' + k[:30], fit and abs(fit['mu_l'] - mu) < 1e-9 and abs(fit['A_l'] - A) < 1e-9, '')
        else:
            mu, s, A = fit['mu_l'], fit['s_l'], fit['A_l']
            ck('coarse curve from hyd fits_cache (no local channel record) ' + k[:30], True, '')
    fl = f / pl
    pfit = A * norm.cdf((np.log(fl) - mu) / s)
    m90 = math.exp(mu + s * norm.ppf(0.9 / A)) if A > 0.9 + 1e-9 else float('inf')
    u = fl / m90
    edge = (de < 2) | (dm <= 2)
    mt = (u >= 0.8) & (u <= 1.25)
    for j in np.flatnonzero(mt):
        ROWS.append((k, rk['kind'], bool(edge[j]), bool(de[j] < 2), bool(dm[j] <= 2), bool(y[j]), float(pfit[j])))
    pw = dict(key=k, kind=rk['kind'], system=rk['system'], C_GHz=float(rk['C']), won6=int(rk['won6']), won6_edge=int(rk['won6_edge']),
              s_edge=int(rk['won6_edge']) / int(rk['won6']), n_inj=int(f.size), edge_frac_all=float(edge.mean()), A_l=A, m90_l=m90,
              max_excursion_ch=g['max_track_excursion_ch'], nch=g['nch'])
    for tag, sel_ in (('E', mt & edge), ('I', mt & ~edge)):
        pw['n_' + tag] = int(sel_.sum()); pw['obs_' + tag] = float(y[sel_].mean()) if sel_.any() else ''
        pw['fit_' + tag] = float(pfit[sel_].mean()) if sel_.any() else ''
    PW.append(pw)

A_ = np.array([(r[2], r[3], r[4], r[5], r[6], r[1] == 'fine') for r in ROWS], float)
ed, eo, mo, yy, pf, fi = (A_[:, i] for i in range(6))
RES = {}
for tag, sel_ in (('E', ed == 1), ('I', ed == 0), ('Ewin', eo == 1), ('Emask', (mo == 1) & (eo == 0)),
                  ('E_coarse', (ed == 1) & (fi == 0)), ('I_coarse', (ed == 0) & (fi == 0)), ('E_fine', (ed == 1) & (fi == 1)), ('I_fine', (ed == 0) & (fi == 1))):
    n = int(sel_.sum()); kk = int(yy[sel_].sum())
    p, lo, hi = wilson(kk, n)
    RES[tag] = dict(n=n, k=kk, obs=p, lo=lo, hi=hi, fit=float(pf[sel_].mean()) if n else float('nan'))
    RES[tag]['diff'] = RES[tag]['obs'] - RES[tag]['fit']
    print('  %-9s n %6d obs %.3f (%.3f-%.3f) fit %.3f diff %+.3f' % (tag, n, p, lo, hi, RES[tag]['fit'], RES[tag]['diff']), flush=True)
rE = RES['E']['obs'] / RES['E']['fit'] - 1
rI = RES['I']['obs'] / RES['I']['fit'] - 1
Csum = sum(p['C_GHz'] for p in PW)
eff_sel = sum(p['C_GHz'] * (p['s_edge'] * rE + (1 - p['s_edge']) * rI) for p in PW) / Csum
sA = RK['edge_share_all_C']
eff_all = sA * rE + (1 - sA) * rI
pass_diff = abs(RES['E']['diff']) <= 0.05 and abs(RES['I']['diff']) <= 0.05
pass_eff = abs(eff_sel) <= 0.03 and abs(eff_all) <= 0.03
verdict = 'NO RECOMPUTE' if (pass_diff or pass_eff) else 'RECOMPUTE'
J = dict(RES=RES, rE=rE, rI=rI, eff_sel=eff_sel, eff_all=eff_all, edge_share_selected_C=sum(p['C_GHz'] * p['s_edge'] for p in PW) / Csum,
         edge_share_all_C=sA, edge_share_all_bins=RK['edge_share_all_bins'], pass_diff=pass_diff, pass_eff=pass_eff, verdict=verdict,
         n_windows=len(PW), share=RK['selected_share'], n_matched=len(ROWS), checks_failed=FAIL, by_kind_C=RK['by_kind'])
print(json.dumps({k: v for k, v in J.items() if k != 'RES'}, indent=1, default=float))
json.dump(J, open(os.path.join(OUT, 'c58.json'), 'w'), indent=1, default=float)
with open(os.path.join(OUT, 'edge_windows_c58.csv'), 'w', newline='') as fh:
    wr = csv.DictWriter(fh, list(PW[0])); wr.writeheader(); wr.writerows(PW)
with open(os.path.join(OUT, 'edge_groups_c58.csv'), 'w', newline='') as fh:
    wr = csv.writer(fh); wr.writerow(['group', 'n_matched', 'n_recovered', 'observed', 'wilson68_lo', 'wilson68_hi', 'fitted', 'obs_minus_fit'])
    for t, v in RES.items():
        wr.writerow([t, v['n'], v['k'], '%.4f' % v['obs'], '%.4f' % v['lo'], '%.4f' % v['hi'], '%.4f' % v['fit'], '%+.4f' % v['diff']])

# ---------------------------------------------------------------- macros
nC = sum(p['kind'] == 'coarse' for p in PW); nF = len(PW) - nC
m('UcNWin', len(PW), 'windows tested (largest contributions to the all-83 Band 6 coverage at 1e15 W)', 'rank_c58.json')
m('UcNWinCoarse', nC, 'of which coarse-channel windows', 'rank_c58.json')
m('UcNWinFine', nF, 'of which fine-channel windows', 'rank_c58.json')
m('UcSharePct', '%.0f' % (100 * RK['selected_share']), 'their share of the all-83 Band 6 coverage integral (per cent)', 'rank_c58.json')
m('UcCoarseSharePct', '%.0f' % (100 * RK['by_kind']['coarse']), 'coarse-window share of the all-83 Band 6 coverage integral (per cent)', 'rank_c58.json')
m('UcNMatched', '{:,}'.format(len(ROWS)), 'existing injections at 0.8-1.25 times the local 90 per cent power in those windows', 'c58.json')
m('UcNEdge', '{:,}'.format(RES['E']['n']), 'of which near an edge or a line mask (within two channels at any point of the track)', 'c58.json')
m('UcNInterior', '{:,}'.format(RES['I']['n']), 'of which interior', 'c58.json')
for t, nm in (('E', 'Edge'), ('I', 'Interior')):
    m('Uc%sObs' % nm, '%.2f' % RES[t]['obs'], '%s injections: observed recovered fraction' % nm.lower(), 'c58.json')
    m('Uc%sObsLo' % nm, '%.2f' % RES[t]['lo'], '%s: Wilson 68 per cent lower' % nm.lower(), 'c58.json')
    m('Uc%sObsHi' % nm, '%.2f' % RES[t]['hi'], '%s: Wilson 68 per cent upper' % nm.lower(), 'c58.json')
    m('Uc%sFit' % nm, '%.2f' % RES[t]['fit'], '%s: fitted curve prediction (mean)' % nm.lower(), 'c58.json')
m('UcEdgeSharePct', '%.1f' % (100 * sA), 'share of the all-83 Band 6 coverage integral in channels within two channels of an edge or mask (per cent)', 'rank_c58.json')
m('UcEffectPct', '%.1f' % (100 * eff_all + 0.0) if abs(100 * eff_all) >= 0.05 else '0.0', 'estimated change of the expected Band 6 detections if edge and interior recoveries were used separately (per cent)', 'c58.json')
m('UcEffectSelPct', '%.1f' % (100 * eff_sel) if abs(100 * eff_sel) >= 0.05 else '0.0', 'the same over the tested windows only (per cent)', 'c58.json')
m('UcEffectBoundPct', '%.0f' % max(1, math.ceil(100 * max(abs(eff_all), abs(eff_sel)))), 'the change is below this (per cent; |effect| rounded up, at least 1)', 'c58.json')
m('UcEdgeDeficitPct', '%.0f' % (-100 * rE), 'edge injections are recovered this much less often than the fitted curve predicts (per cent, relative, matched power)', 'c58.json')
m('UcEdgeShareBoundPct', '%d' % math.ceil(100 * sA), 'edge/mask channels carry less than this share of the Band 6 coverage (per cent)', 'rank_c58.json')
m('UcFineEdgeN', RES['E_fine']['n'], 'fine-window edge injections at matched power (descriptive)', 'c58.json')
m('UcFineEdgeObs', '%.2f' % RES['E_fine']['obs'], 'their observed recovered fraction', 'c58.json')
m('UcFineEdgeFit', '%.2f' % RES['E_fine']['fit'], 'their fitted prediction', 'c58.json')
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'survey_numbers_round5830.tex'), 'w') as fh:
    fh.write('%% GENERATED by review_r58/code/C/c_r58.py (run 5830) -- do not hand-edit\n')
    for k, v in MAC.items():
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, v['value'], v['meaning']))
json.dump(MAC, open(os.path.join(OUT, 'macros_C.json'), 'w'), indent=1)
print('VERDICT', verdict, '| checks failed:', FAIL or 'none')
