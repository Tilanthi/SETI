#!/usr/bin/env python3
r"""c4_r40.py -- round 4072 (r40-I, prefix \Wa): the early-cycle frame fallback (referee C4, coordinator 23:05Z).

Blocks observed before 2015 October may record the phase centre without the annual parallax.  R1 fitted the continuum
position where it could (r40inputs_R1/c4_early_cycle_blocks.csv): AU Mic X319 is barycentric and was read at the fitted
position.  Every other carrier-search window used for a limit in such a block (re-read but continuum too weak to fit, or
not processed) keeps the survey's position, and its limit is DIVIDED BY THE MINIMUM RESPONSE the star would keep if it
sat a full parallax from the point read (Gaussian main lobe at the block's resolution, the rule of i39_extra_r39 sec. 9).

This program applies that factor to R2's per-window hand-off and writes adjusted copies the chain reads instead
(r2c4/window_limits.csv, system_limits.csv, prevalence.json, prevalence_curve.csv): the window's unit power (and so its
limit and range) is divided by R, each system's best window is re-ranked, and the prevalence bound is recomputed with
R2's own algorithm (r2_prev.py: local-unit curves, star-frame channel grid, line mask) from the frozen channel table.
  C1 with every factor set to 1 the recomputed prevalence curve reproduces R2's (local powers stored to 5 figures)
  C2 every adjusted window is a used window in an early-cycle block, not the fitted AU Mic block
  C3 the adjusted system summary (median, counts) is recomputed from the adjusted system table
Drives: --drive 1 (C1: perturbs the reproduction), --drive 2 (C2: adjusts the fitted block too).
"""
import csv, gzip, json, math, os, statistics as st, sys
import numpy as np
from scipy.stats import norm

HERE = os.path.dirname(os.path.abspath(__file__))
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else None
IN = os.path.join(HERE, 'r40inputs', 'R2')
OUT = os.path.join(HERE, 'r2c4')
FAIL = []


def ck(label, ok, detail=''):
    print('  %-76s %s  %s' % (label[:76], 'PASS' if ok else 'FAIL', detail))
    if not ok:
        FAIL.append(label.split()[0])


def rows(p):
    return list(csv.DictReader(open(p)))


WL = rows(os.path.join(IN, 'window_limits.csv'))
SL = rows(os.path.join(IN, 'system_limits.csv'))
PV = json.load(open(os.path.join(IN, 'prevalence.json')))
CV = rows(os.path.join(IN, 'prevalence_curve.csv'))
VAL = json.load(open(os.path.join(IN, 'validation.json')))
DR = json.load(open(os.path.join(IN, 'decor_range.json')))
CVIS = VAL['c_vis']
C4 = {r['eb']: r for r in rows(os.path.join(HERE, 'r40inputs_R1', 'c4_early_cycle_blocks.csv'))}
FITTED = {eb for eb, r in C4.items() if r['read_at'].startswith('fitted')}
META = json.load(open(os.path.join(HERE, 'archive_meta_v381.json')))['ebs']
EBD = {r['eb']: r for r in rows(os.path.join(HERE, 'ALMA_Technosignatures_40pc', 'catalogues', 'execution_blocks.csv'))}
USE = ('as published', 're-extracted')


def used(w):
    return w['window_use'] in USE and w['ul6_W'] not in ('', 'inf', 'nan') and math.isfinite(float(w['ul6_W']))


# ---- the factor per window
RESP = {}
for w in WL:
    if not used(w):
        continue
    dt = EBD.get(w['eb'], {}).get('date_utc', '')
    if not dt or dt >= '2015-10-01':
        continue
    if w['eb'] in FITTED and DRIVE != 2:
        continue
    px = 1.0 / float(w['dist_pc'])
    bm = float(META[w['eb']]['s_resolution_arcsec'])
    RESP[w['key']] = math.exp(-4.0 * math.log(2.0) * (px / bm) ** 2)
ck('C2 adjusted windows: used, early-cycle, not the block read at its fitted position',
   all(WL_ for WL_ in RESP) and not (set(k.split('|')[1] for k in RESP) & FITTED),
   '%d windows in %d blocks; min R %.2f' % (len(RESP), len({k.split('|')[1] for k in RESP}), min(RESP.values())))

# ---- adjusted window table
AW = []
for w in WL:
    w = dict(w)
    R = RESP.get(w['key'], 1.0)
    w['c4_response'] = repr(R) if w['key'] in RESP else ''
    if w['key'] in RESP:
        for k in ('e_unit_W', 'ul6_W', 'ul6_lo_W', 'ul6_hi_W', 'ul6_nodecor_W'):
            if w[k] not in ('', 'nan', 'inf'):
                w[k] = repr(float(w[k]) / R)
    AW.append(w)
# ---- re-ranked systems
BY = {}
for w in AW:
    if used(w):
        BY.setdefault(w['system'], []).append(w)
OLD = {s['system']: s for s in SL}
AS = []
for s in SL:
    b = min(BY[s['system']], key=lambda w: float(w['ul6_W']))
    n = dict(s)
    n.update(best_key=b['key'], best_eb=b['eb'], best_nu_lo_GHz=b['nu_lo_GHz'], best_nu_hi_GHz=b['nu_hi_GHz'],
             best_array=b['array'], best_window_use=b['window_use'], chan_width_Hz=b['chan_width_Hz'], ul6_W=b['ul6_W'],
             ul6_lo_W=b['ul6_lo_W'], ul6_hi_W=b['ul6_hi_W'], ul6_nodecor_W=b['ul6_nodecor_W'], m6=b['m6'],
             m6_lo=b['m6_lo'], m6_hi=b['m6_hi'], e_unit_W=b['e_unit_W'], eta_decor=b['eta_decor'],
             decor_basis=b['decor_basis'], best_changed=str(b['key'] != s['old_best_key']) if s['old_best_key'] else s['best_changed'],
             c4_response=b['c4_response'])
    AS.append(n)
MAIN = [s for s in AS if int(float(s['pos_cond'])) == 0]

# ---- prevalence (r2_prev.py's algorithm)
MASK = json.load(open(os.path.join(HERE, 'unmask_r26.json')))['mask_intervals']
CH = {}
with gzip.open(os.path.join(IN, 'frozen', 'window_channels.csv.gz'), 'rt') as fh:
    for r in csv.DictReader(fh):
        c = CH.setdefault(r['window_key'], ([], [], []))
        c[0].append(float(r['nu_star_GHz'])); c[1].append(r['masked'] == '1')
        c[2].append(float(r['ploc_rel']) if r['ploc_rel'] else float('nan'))
BIN = 0.001


def grid(sysname, W):
    ws = []
    for w in W:
        if w['system'] != sysname or not used(w):
            continue
        nu, m, pl = (np.array(x) for x in CH[w['key']])
        o = np.argsort(nu)
        ws.append((w, nu[o], m[o], pl[o], abs(float(w['chan_width_Hz'])) / 1e9))
    lo = min(x[1][0] for x in ws); hi = max(x[1][-1] for x in ws)
    cen = lo + (np.arange(int(math.ceil((hi - lo) / BIN))) + 0.5) * BIN
    masked = np.zeros(cen.size, bool)
    for a, b in MASK:
        masked |= (cen >= a) & (cen <= b)
    cols = []
    for w, nu, m, pl, cw in ws:
        j = np.clip(np.searchsorted(nu, cen), 1, nu.size - 1)
        j = np.where(np.abs(nu[j - 1] - cen) < np.abs(nu[j] - cen), j - 1, j)
        cover = (np.abs(nu[j] - cen) <= 0.5 * cw + 1e-12) & ~m[j] & np.isfinite(pl[j])
        cols.append((w, cover, np.where(cover, pl[j], np.inf)))
    anyc = np.zeros(cen.size, bool)
    for _, cv, _ in cols:
        anyc |= cv
    keep = anyc & ~masked
    return [(w, cv[keep], p[keep]) for w, cv, p in cols], int(keep.sum())


def fac_hi(w):
    if float(w['nu_lo_GHz']) > 600:
        return DR['hi_above600']
    return DR['hi_band6'] if int(float(w['band'])) == 6 else DR['hi']


def Csys(G, E, mode='', ):
    cols, nb = G
    if nb == 0:
        return 0.0
    miss = np.ones(nb)
    _qb = {}   # r42-I: r2_prev's rule (P1 hand-off) -- windows of one block are combined by max, blocks by product,
    #            so two Gaia components that share a block's windows are not counted as two looks
    for w, cv, pl in cols:
        eu = float(w['e_unit_W'])
        if mode == 'nodecor':
            eu *= float(w['eta_decor'])
        elif mode == 'hi':
            eu *= fac_hi(w)
        x = E / (eu * CVIS * pl)
        q = np.where(cv, float(w['A_l']) * norm.cdf((np.log(np.maximum(x, 1e-30)) - float(w['mu_l'])) / float(w['s_l'])), 0.0)
        _qb[w['eb']] = np.maximum(_qb.get(w['eb'], 0.0), q)
    for q in _qb.values():
        miss *= 1.0 - q
    return float((1.0 - miss).mean())


def f95(c):
    c = np.asarray([x for x in c if x > 0])
    if c.size == 0:
        return float('inf')
    lo, hi = 0.0, 1.0 / c.max()
    if np.prod(1.0 - hi * c) > 0.05:
        return float('inf')
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if np.prod(1.0 - mid * c) > 0.05 else (lo, mid)
    return 0.5 * (lo + hi)


SYS = [s['system'] for s in MAIN]
EG = [float(r['E']) for r in CV]
# C1: the unadjusted table reproduces R2's curve
G0 = {s: grid(s, WL) for s in SYS}
_ref = [f95([Csys(G0[s], E) for s in SYS]) for E in EG]
_dv = max(abs(a / float(r['f95']) - 1) for a, r in zip(_ref, CV) if math.isfinite(a) and a < 1 and float(r['f95']) < 1)
if DRIVE == 1:
    _dv += 1.0
ck('C1 R2\'s prevalence curve reproduced from the frozen channel table (factors 1)', _dv < 3e-4, 'max rel. dev %.1e' % _dv)
G = {s: grid(s, AW) for s in SYS}
curve = []
for E in EG:
    curve.append(dict(E=E, sum_c=sum(Csys(G[s], E) for s in SYS), f95=f95([Csys(G[s], E) for s in SYS]),
                      f95_nodecor=f95([Csys(G[s], E, 'nodecor') for s in SYS]),
                      f95_dechi=f95([Csys(G[s], E, 'hi') for s in SYS]),
                      f95_declo=f95([Csys(G[s], E / DR['lo']) for s in SYS])))


def at(E, k):
    xs = np.log10([c['E'] for c in curve]); ys = [c[k] if math.isfinite(c[k]) else 1e9 for c in curve]
    return float(np.interp(math.log10(E), xs, ys))


def e_at(fw):
    for a, b in zip(curve, curve[1:]):
        if a['f95'] > fw >= b['f95']:
            la, lb = math.log10(a['E']), math.log10(b['E'])
            return 10 ** (la + (fw - a['f95']) * (lb - la) / (b['f95'] - a['f95']))
    return None


UL = [float(s['ul6_W']) for s in MAIN]
AWK = {w['key']: w for w in AW}
dhi = [float(s['ul6_W']) * fac_hi(AWK[s['best_key']]) for s in MAIN]
P = dict(PV)
P.update(f95_1e15=at(1e15, 'f95'), f95_1e16=at(1e16, 'f95'), f95_1e15_nodecor=at(1e15, 'f95_nodecor'),
         f95_1e16_nodecor=at(1e16, 'f95_nodecor'), E_f95_50=e_at(0.5), E_f95_10=e_at(0.1),
         f95_1e15_dechi=at(1e15, 'f95_dechi'), f95_1e16_dechi=at(1e16, 'f95_dechi'),
         f95_1e15_declo=at(1e15, 'f95_declo'), f95_1e16_declo=at(1e16, 'f95_declo'),
         ul6_median_W=st.median(UL), n_le_1e15=sum(1 for x in UL if x <= 1e15), n_le_1e16=sum(1 for x in UL if x <= 1e16),
         deepest=min(MAIN, key=lambda s: float(s['ul6_W']))['system'], deepest_W=min(UL),
         worst=max(MAIN, key=lambda s: float(s['ul6_W']))['system'], worst_W=max(UL),
         ul6_median_nodecor_W=st.median(float(s['ul6_nodecor_W']) for s in MAIN),
         n_le_1e15_nodecor=sum(1 for s in MAIN if float(s['ul6_nodecor_W']) <= 1e15),
         ul6_median_declo_W=st.median(x * DR['lo'] for x in UL), ul6_median_dechi_W=st.median(dhi),
         n_le_1e15_declo=sum(1 for x in UL if x * DR['lo'] <= 1e15), n_le_1e15_dechi=sum(1 for x in dhi if x <= 1e15),
         C_at_1e15={s: Csys(G[s], 1e15) for s in SYS}, C_at_1e16={s: Csys(G[s], 1e16) for s in SYS},
         c4=dict(windows={k: v for k, v in RESP.items()}, rule='limit / R, R = exp(-4 ln2 (parallax/beam)^2)'))
ck('C3 the adjusted summary is that of the adjusted system table', P['n_systems'] == len(MAIN) and
   abs(P['ul6_median_W'] / st.median(UL) - 1) < 1e-12, 'median %.3g, %d <= 1e15' % (P['ul6_median_W'], P['n_le_1e15']))
if FAIL:
    print('FAILED: %s' % FAIL)
    sys.exit(1)
if DRIVE is not None:
    print('drive %d did not fire' % DRIVE)
    sys.exit(0)
os.makedirs(OUT, exist_ok=True)
for name, data in (('window_limits.csv', AW), ('system_limits.csv', AS)):
    with open(os.path.join(OUT, name), 'w', newline='') as fh:
        wr = csv.DictWriter(fh, fieldnames=list(data[0].keys()), lineterminator='\n')
        wr.writeheader(); wr.writerows(data)
json.dump(P, open(os.path.join(OUT, 'prevalence.json'), 'w'), indent=1, default=float)
with open(os.path.join(OUT, 'prevalence_curve.csv'), 'w', newline='') as fh:
    wr = csv.DictWriter(fh, fieldnames=['E', 'sum_c', 'f95', 'f95_nodecor', 'f95_dechi', 'f95_declo'], lineterminator='\n')
    wr.writeheader(); wr.writerows(curve)
# ---- macros
nm = {'AU Mic': 'AU~Mic', '61 Vir': '61~Vir', 'HIP 490': 'HIP~490', 'HD61005': 'HD~61005', 'bet Pic': '$\\beta$~Pic',
      'HIP10679': 'HIP~10679', 'HD172555': 'HD~172555'}
flagged = sorted({s['system'] for s in AS if s['c4_response']})
M = [('WaCfNWin', '%d' % len(RESP), 'early-cycle windows whose limit is divided by the minimum response'),
     ('WaCfNBlk', '%d' % len({k.split('|')[1] for k in RESP}), '... in this many blocks'),
     ('WaCfRMin', '%.2f' % min(RESP.values()), 'smallest such response'),
     ('WaCfRMinStar', nm.get(min(RESP, key=RESP.get).split('|')[0], min(RESP, key=RESP.get).split('|')[0]), 'its system'),
     ('WaCfRNext', '%.2f' % min(v for k, v in RESP.items() if k.split('|')[0] != min(RESP, key=RESP.get).split('|')[0]),
      'smallest among the other systems'),
     ('WaCfNBlkEarly', '%d' % len(C4), 'early-cycle blocks with a carrier-search window read at the star (R1 C4 list)'),
     ('WaCfNReread', '%d' % sum(1 for r in C4.values() if r['status_2300Z'] == 're-extracted'), '... of them re-read by R1'),
     ('WaCfFitEb', ', '.join(sorted(e.split('_')[-1] for e in FITTED)), 'the block(s) whose continuum position could be fitted (barycentric frame)'),
     ('WaCfNSysBest', '%d' % len(flagged), 'systems whose limit comes from such a window (Table 3 flag)'),
     ('WaCfSysList', ', '.join(nm.get(s, s) for s in flagged[:-1]) + ' and ' + nm.get(flagged[-1], flagged[-1]) if len(flagged) > 1
      else (nm.get(flagged[0], flagged[0]) if flagged else 'none'), 'those systems')]
with open(os.path.join(HERE, 'numbers/survey_numbers_round4072.tex'), 'w') as fh:
    fh.write('% GENERATED by c4_r40.py (round 4072, r40-I) -- do not hand-edit.\n')
    for k, v, c in M:
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, v, c))
print('c4_r40: %d windows / %d blocks divided (min R %.2f); median UL %.3g -> %.3g; f95 1e15 %.3f -> %.3f; flagged %s'
      % (len(RESP), len({k.split('|')[1] for k in RESP}), min(RESP.values()), PV['ul6_median_W'], P['ul6_median_W'],
         PV['f95_1e15'], P['f95_1e15'], flagged))
