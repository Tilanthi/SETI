#!/usr/bin/env python3
"""r55-C generator (prefix \\Bc, run 5530): COARSE61 (CL-1.1) and VMA (CL-1.5).

Inputs (copied read-only from hyd <data>/SETI/r55/c, produced by the record coarse machinery
  results/C/hyd/coarse_window_limits_c55.csv.gz   726 coarse rows of the fine-channel systems (r2b_fit output)
  results/C/hyd/coarse_system_limits_c55.csv      per-system best coarse limit
  results/C/hyd/coarse_summary_c55.json           multiples (m5/m6, c5/c6) of the run
  results/C/hyd/vma_*.csv / vma_*.json            van Maanen (record 'Wolf 28') three extra windows (when present)
  hyd record coarse_window_limits (rawa) TRAPPIST-1 rows: overlap check (copied as numbers below)
Outputs: results/C/{survey_numbers_round5530.tex, macros_C.json, coarse61_windows.csv, coarse61_limits.csv, c_r55.json}
"""
import gzip, json, math, os, sys
import pandas as pd
import numpy as np

BASE = '<work>/SETI/review_r55'
H = os.path.join(BASE, 'results', 'C', 'hyd')
OUT = os.path.join(BASE, 'results', 'C')
FINE = '<work>/SETI/review_r54/results/L/cover_systems_raw_L54.csv'
M, J, FAIL = {}, {}, []


def m(name, value, meaning, source):
    assert name.startswith('Bc') and name.isalpha(), name
    M[name] = dict(value=str(value), meaning=meaning, source=source)


def ck(label, ok, info=''):
    print('[%s] %s %s' % ('ok' if ok else 'FAIL', label, info))
    if not ok:
        FAIL.append(label)


def sci(x, nd=1):
    e = int(math.floor(math.log10(abs(x))))
    c = x / 10 ** e
    if round(c, nd) >= 10:
        c /= 10; e += 1
    return '%.*f\\times10^{%d}' % (nd, c, e)


def thou(n):
    return '{:,}'.format(int(n)).replace(',', '\\,')


W = pd.read_csv(os.path.join(H, 'coarse_window_limits_c55.csv.gz'))
S = pd.read_csv(os.path.join(H, 'coarse_system_limits_c55.csv'))
CS = json.load(open(os.path.join(H, 'coarse_summary_c55.json')))
F = pd.read_csv(FINE)

# ------------------------------------------------------------------ checks on the run
ck('726 rows, 60 systems', len(W) == 726 and W.system.nunique() == 60, '%d %d' % (len(W), W.system.nunique()))
ck('all rows set=coarse, injections 4000 in best windows / 800 elsewhere',
   set(W.n_inj) <= {4000, 800} and (W.n_inj == 4000).sum() == 60, str(W.n_inj.value_counts().to_dict()))
ck('premise holds everywhere', bool(W.premise.all()))
ck('every row has a finite limit', bool(np.isfinite(W.ul6_W).all()))
ck('applied multiples: c6 per N from the record 11-window validation (1.2393/1.2396)',
   abs(CS['validation_B_N1']['c6'] - 1.2395668154102695) < 1e-9 and abs(CS['validation_B_N2']['c6'] - 1.2392522634297731) < 1e-9)

# windows of systems with a fine-channel limit (v4.54 Table 1 '724') vs HIP 10679
nolim = sorted(set(W.system) - set(F.system))
ck('only HIP 10679 lacks a fine-channel limit', nolim == ['HIP10679'], str(nolim))
n_lim = int((~W.system.isin(nolim)).sum())
ck('rows of fine-limit systems = 724 (Table 1)', n_lim == 724, str(n_lim))

# ------------------------------------------------------------------ features at the star
T = W.M0_max_unmasked
n5, n55, n6 = int((T >= 5).sum()), int((T >= 5.5).sum()), int((T >= 6).sum())
top = W.loc[T.idxmax()]
ck('no coarse T >= 6 at a star (else URGENT)', n6 == 0)
J['features'] = dict(n_ge5=n5, n_ge55=n55, n_ge6=n6, max_T=float(T.max()), max_key=top.key,
                     quantiles={q: float(np.percentile(T, q)) for q in (50, 90, 99)})

# ------------------------------------------------------------------ per-system limits vs fine channels
CO = pd.read_csv(os.path.join(OUT, 'coarse61_coh_windows.csv'))
COW = CO[~CO.key.str.endswith('|vma')]
ck('coherence rule applied to all 726 windows', len(COW) == 726 and set(COW.key) == set(W.key))
W = W.merge(COW[['key', 'C', 'cls', 'ul']].rename(columns={'C': 'coherence', 'cls': 'coh_class', 'ul': 'ul_table_W'}), on='key')
bst = COW.loc[COW.groupby('system').ul.idxmin()][['system', 'key', 'ul', 'C', 'cls']].rename(columns={'ul': 'ul_table_W', 'key': 'best_key_table', 'C': 'coherence', 'cls': 'coh_class'})
S = S.merge(bst, on='system')
S['ul6_W_record_nocoh'] = S.ul6_W
S['ul6_W'] = S.ul_table_W
X = S.merge(F[['system', 'ul_W']], on='system', how='left')
X['ratio_coarse_over_fine'] = X.ul6_W / X.ul_W
ck('REIMPL values (C55-R1): tau Cet 1.23e14, TRAPPIST-1 8.5e14, HIP 10679 4.4e16',
   round(float(X[X.system == 'tau Cet'].ul6_W.iloc[0]) / 1e14, 2) == 1.23 and round(float(X[X.system == 'TRAPPIST-1'].ul6_W.iloc[0]) / 1e14, 1) == 8.5
   and round(float(X[X.system == 'HIP10679'].ul6_W.iloc[0]) / 1e16, 1) == 4.4)
lim = X[X.ul_W.notna()]
ck('coarse never beats the fine-channel limit of the same system', bool((lim.ratio_coarse_over_fine >= 1).all()),
   '%.3f' % lim.ratio_coarse_over_fine.min())
below15 = X[X.ul6_W <= 1e15].sort_values('ul6_W')
below16 = int((X.ul6_W <= 1e16).sum())
hip = X[X.system == 'HIP10679'].iloc[0]
J['systems'] = dict(n_le1e15=len(below15), le1e15=below15[['system', 'ul6_W']].values.tolist(), n_le1e16=below16,
                    median_best=float(X.ul6_W.median()), min_ratio=float(lim.ratio_coarse_over_fine.min()),
                    min_ratio_sys=lim.loc[lim.ratio_coarse_over_fine.idxmin(), 'system'],
                    median_ratio=float(lim.ratio_coarse_over_fine.median()), hip10679=float(hip.ul6_W))
ul = dict(zip(X.system, X.ul6_W))

# ------------------------------------------------------------------ outputs: CSVs
cols = ['key', 'system', 'star', 'eb', 'nu_lo_GHz', 'nu_hi_GHz', 'band', 'array', 'chan_width_Hz', 'N', 'window_use',
        'M0_max_unmasked', 'masked_frac', 'premise', 'n_inj', 'm6', 'c6', 'e_unit_W', 'ul6_W', 'ul6_lo_W', 'ul6_hi_W', 'coherence', 'coh_class', 'ul_table_W']
W[cols].sort_values(['system', 'nu_lo_GHz', 'eb']).to_csv(os.path.join(OUT, 'coarse61_windows.csv'), index=False)
X[['system', 'n_windows', 'n_premise_fail', 'ul6_W', 'best_key_table', 'coherence', 'coh_class', 'ul6_W_record_nocoh', 'best_key', 'ul_W',
   'ratio_coarse_over_fine']].rename(columns={'ul_W': 'fine_ul_W_v454', 'ul6_W': 'coarse_ul_table_W', 'best_key': 'best_key_nocoh'}).sort_values(
    'coarse_ul_table_W').to_csv(os.path.join(OUT, 'coarse61_limits.csv'), index=False)

# ------------------------------------------------------------------ macros
src = 'r55-C COARSE61 (hyd r55/c, record coarse machinery)'
m('BcCoarseNRows', 726, 'coarse-channel windows of the fine-channel systems searched in r55 (rows incl. HIP 10679)', src)
m('BcCoarseNWin', 724, 'coarse-channel windows of the 60 fine-channel systems with a limit (= Table 1 count)', src)
nsys = W[~W.system.isin(nolim)].system.nunique()
ck('59 fine-limit systems have coarse windows', nsys == 59, str(nsys))
m('BcCoarseNSys', nsys, 'fine-channel systems with a limit that have coarse windows (ALMA J1537 has none)', src)
m('BcCoarseNInj', thou(W.n_inj.sum()), 'simulated carriers injected into these windows', src)
m('BcCoarseMaxT', '%.1f' % T.max(), 'largest T at the star outside lines in these windows (%s)' % top.system, src)
m('BcCoarseNFive', n5, 'windows with T >= 5 at the star outside lines', src)
m('BcCoarseNSix', n6, 'windows with T >= 6 at the star outside lines', src)
m('BcCoarseNSysFifteen', len(below15), 'fine-channel systems whose best coarse limit is <= 1e15 W', src)
m('BcCoarseNSysSixteen', below16, 'fine-channel systems (incl. HIP 10679) whose best coarse limit is <= 1e16 W', src)
m('BcCoarseMinRatio', '%.1f' % J['systems']['min_ratio'], 'smallest ratio coarse best / fine-channel limit (%s)' % J['systems']['min_ratio_sys'], src)
m('BcCoarseMedRatio', '%.0f' % J['systems']['median_ratio'], 'median ratio coarse best / fine-channel limit', src)
for mac, s_ in (('BcTauCetCoarse', 'tau Cet'), ('BcEpsEriCoarse', 'eps Eri'), ('BcAUMicCoarse', 'AU Mic'),
                ('BcLPCoarse', 'lp 876-10 Gaia DR3 6623351805412369024'), ('BcTrappistCoarse', 'TRAPPIST-1')):
    m(mac, sci(ul[s_]), '%s best coarse-channel limit (W)' % s_, src)
m('BcHipCoarse', sci(hip.ul6_W, 0), 'HIP 10679 coarse-channel limit (W, Table 6 coherence rule): its only limit', src)
m('BcHipCoarseLong', sci(hip.ul6_W), 'HIP 10679 coarse-channel limit (W), two digits', src)
m('BcMsixCoarseMed', '%.1f' % CS['m6_median_B'], 'median m6 (injections in the stored spectrum) for these coarse windows', src)
m('BcCsixCoarse', '%.2f' % CS['validation_B_N1']['c6'], 'visibility/dynamic-spectrum factor at T>=6 for coarse windows (11 campaign windows)', src)
m('BcMwCoarseMed', '%.1f' % CS['applied_m6_median_B'], 'median applied coarse multiple m_w = m6 x c6', src)

# ------------------------------------------------------------------ VMA (van Maanen = record 'Wolf 28'): three more windows
VL = pd.read_csv(os.path.join(H, 'vma_window_limits_c55.csv'))
VP = json.load(open(os.path.join(H, 'vma_products_c55.json')))
TC = pd.read_csv('<work>/SETI/review_r54/results/L/tab_coarse_L54.csv')
t0 = TC[TC.system == 'Wolf 28'].iloc[0]
recrow = VL[VL.key == 'Wolf 28|A002_X9f2ff8_X25b0|223.132812'].iloc[0]
ck('VMA: record spw0 limit reproduced (2.677e14)', abs(recrow.ul6_W / 2.677e14 - 1) < 0.002, '%.4e' % recrow.ul6_W)
chk = [d for d in VP if 'check_spw0' in d][0]['check_spw0']
ck('VMA: re-made spw0 noise within 5 % of the record product', abs(chk['rms_ratio'] - 1) < 0.05, '%.4f' % chk['rms_ratio'])
NEW = VL[VL.key != recrow.key].copy()
ck('VMA: three new windows, all premise true, all limits finite', len(NEW) == 3 and bool(NEW.premise.all()) and bool(np.isfinite(NEW.ul6_W).all()))
# Table convention (L54 tab_coarse): ul_table = ul_record x eta_decor(record) / coherence
fac = t0.ul_table_W / t0.ul_record_W
ck('VMA: table factor eta_decor/coherence = 0.98198/0.50 (1.964)', abs(fac - 0.98198 / 0.5) < 0.01, '%.4f' % fac)
VC = CO[CO.key.str.endswith('|vma')].copy(); VC['key'] = VC.key.str[:-4]
NEW = NEW.merge(VC[['key', 'C', 'ul']].rename(columns={'C': 'coherence', 'ul': 'ul_table_W'}), on='key')
ck('VMA: coherence rule rows for the three windows', len(NEW) == 3)
b = NEW.loc[NEW.ul6_W.idxmin()]
b = NEW.loc[NEW.ul_table_W.idxmin()]
best_sys = min(b.ul_table_W, float(t0.ul_table_W))
pv = {d['spw']: d for d in VP}
bp = [d for d in VP if d.get('key') == b.key][0]
J['vma'] = dict(new=NEW[['key', 'nu_lo_GHz', 'nu_hi_GHz', 'M0_max_unmasked', 'masked_frac', 'm6', 'c6', 'e_unit_W', 'ul6_W', 'ul_table_W', 'n_inj']].to_dict('records'),
                spw0_check=chk, table_factor=fac, best_key=b.key, best_table_W=best_sys, old_table_W=float(t0.ul_table_W),
                ghz_new=float((NEW.nu_hi_GHz - NEW.nu_lo_GHz).sum()), ghz_new_unmasked=float(((NEW.nu_hi_GHz - NEW.nu_lo_GHz) * (1 - NEW.masked_frac)).sum()))
vrow = dict(system='Wolf 28', eb='A002_X9f2ff8_X25b0', band=6, array='12m', nu_GHz=round((b.nu_lo_GHz + b.nu_hi_GHz) / 2, 3), chan_MHz=15.625, N=1,
            d_pc=t0.d_pc, sigma_mJy=round(bp['rms'], 5), on_source_min=t0.on_source_min, E_unit_W=float('%.4e' % b.e_unit_W), m6=round(b.m6, 3),
            c_vis=round(b.c6, 2), coherence=round(b.coherence, 3), m_w=round(b.m6 * b.c6, 3), ul_record_W=float('%.4e' % b.ul6_W), ul_table_W=float('%.4e' % b.ul_table_W))
pd.DataFrame([vrow]).to_csv(os.path.join(OUT, 'vma_table6_row.csv'), index=False)
src = 'r55-C VMA (hyd r55/c/X re-run of EB A002_X9f2ff8_X25b0 + record r2_inj/r2b_fit)'
m('BcVmaNWin', 3, "van Maanen's Star: windows added (225-227, 239-241, 241-243 GHz)", src)
m('BcVmaMaxT', '%.1f' % NEW.M0_max_unmasked.max(), "van Maanen's Star: largest T at the star in the three added windows", src)
m('BcVmaLimLo', sci(NEW.ul_table_W.min()), "van Maanen's Star: weakest-to-best range of the added windows' limits, best (W, table convention)", src)
m('BcVmaLimHi', sci(NEW.ul_table_W.max()), "... least sensitive added window (W, table convention)", src)
m('BcVmaBest', sci(best_sys), "van Maanen's Star best limit with all four windows (W, Table 6 convention; was %s)" % sci(t0.ul_table_W), src)
m('BcVmaGHz', '%.1f' % J['vma']['ghz_new'], "van Maanen's Star: GHz added (three 1.73-GHz windows, before the line mask)", src)
m('BcVmaGHzUnmasked', '%.1f' % J['vma']['ghz_new_unmasked'], "... outside the line bands", src)
m('BcVmaMaskPct', '%.0f' % (100 * NEW.masked_frac.max()), "van Maanen's Star: per cent of the 225-227 GHz window left out around a molecular line", src)

# ------------------------------------------------------------------ write
with open(os.path.join(OUT, 'survey_numbers_round5530.tex'), 'w') as fh:
    fh.write('%% r55-C macros (generated by code/C/c_r55.py; do not edit)\n')
    for k in sorted(M):
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, M[k]['value'], M[k]['meaning'].replace('%', 'per cent')))
json.dump(M, open(os.path.join(OUT, 'macros_C.json'), 'w'), indent=1)
J['FAIL'] = FAIL
json.dump(J, open(os.path.join(OUT, 'c_r55.json'), 'w'), indent=1, default=str)
print('macros %d, fails %d' % (len(M), len(FAIL)))
for k in sorted(M):
    print('  \\%s = %s' % (k, M[k]['value']))
sys.exit(1 if FAIL else 0)
