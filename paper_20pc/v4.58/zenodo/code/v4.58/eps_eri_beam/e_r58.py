"""r58-E generator (run 5850, prefix \\Uh): FLAGS (C58-FLAGS / E58-F) and BRACKET (C58-BRACKET / E58-B); POSAUD results merged from
results/E/posaud_E58.json when present (E58-P). Inputs read-only (record products listed in SRC). Deterministic, local, seconds.
Run: cd <work>/SETI/review_r58 && python3 -B code/E/e_r58.py"""
import csv, json, os, re, statistics as st
S = '<work>/SETI'
B = f'{S}/review_r58'
OUT = f'{B}/results/E'
os.makedirs(OUT, exist_ok=True)
PUSH = f'{S}/r57build/push_v457'
SRC = dict(
    tab6=[f'{PUSH}/tab_persys_v57w_a.tex', f'{PUSH}/tab_persys_v57w_b.tex'], tab7=f'{PUSH}/tab_coarse_v57w.tex',
    fineC=f'{S}/review_r48/results/L/table6_extra_L.csv',            # record per-window C of each fine system's limit window (r48 L, current)
    kap=f'{S}/review_r57/results/L/base/kapcrb_L54.json',              # kappa CrB option A (C53-11): C = eta_coh x K45
    fineUL=f'{S}/review_r57/results/L/base/cover_systems_L54.csv',     # record ul_table_W of the 60 (option A for kappa CrB)
    coarseC=f'{S}/review_r48/results/L/coarse_limits_L.csv',           # record coarse/bright C (4 dp)
    c55=f'{S}/review_r55/results/C/coarse61_coh_windows.csv',          # HIP 10679 and van Maanen's Star windows (r55 C, full precision)
    tab7rows=f'{S}/review_r57/results/L/tab_coarse_rows_L57.csv',      # Table 7 limits (v4.57)
    bright=f'{S}/review_r54/results/L/tab_bright_L54.csv')
CHECKS, FAIL = [], []
def chk(name, ok, info=''):
    CHECKS.append((name, bool(ok), info))
    if not ok: FAIL.append(name)

def rows_of(path):
    out = []
    for ln in open(path).read().split('\n'):
        if ' & ' in ln and ln.rstrip().endswith('\\\\') and not ln.startswith(('System', 'Star', ' & (pc)')):
            out.append([x.strip() for x in re.split(r'\s*&\s*', ln.rstrip()[:-2].rstrip())])
    return out
def norm(s):
    s = re.sub(r'\$\^\{[^}]*\}\$', '', s)
    s = s.replace('$\\epsilon$~', 'eps ').replace('$\\tau$~', 'tau ').replace('$\\beta$~', 'bet ').replace('$\\eta$~', 'eta ')
    s = s.replace('$\\kappa$~', 'kap ').replace('$\\gamma$~', 'gam ').replace('$\\chi^1$~', 'chi01 ').replace('$\\alpha$~', 'alpha ')
    s = s.replace('$-$', '-').replace('~', ' ')
    s = re.sub(r'Gaia DR3 \d+|NAME |V star |\(.*?\)', '', s).lower()
    return re.sub(r'[^a-z0-9]', '', s)
flagged_print = lambda name: '\\flat' in name

# ---------------- FLAGS: Table 6 ----------------
T6 = rows_of(SRC['tab6'][0]) + rows_of(SRC['tab6'][1])
FC = {norm(r['system']): r for r in csv.DictReader(open(SRC['fineC']))}
ALIAS6 = {'lupusstar': 'almaj15370265333192492', 'lp73615': 'j12561257', 'twa3a': 'twa3a696000', 'lp476207': 'lp476207384128',
          'gj3379': 'gl3379', 'txpsa': 'txpsa', 'lp87610': 'lp87610', 'atmic': 'atmicab'}
kap = json.load(open(SRC['kap']))
rows = []
for c in T6:
    name = c[0]
    if name.startswith('Vega'):
        Cu = float([r for r in csv.DictReader(open(SRC['coarseC'])) if r['system'] == 'Vega'][0]['coherence'])
        src = 'coarse_limits_L.csv (r48) Vega'
    else:
        n = ALIAS6.get(norm(name), norm(name))
        key = n if n in FC else None
        if key is None:
            cand = [k for k in FC if k.startswith(n) or n.startswith(k)]
            assert len(cand) == 1, (name, n, cand); key = cand[0]
        if key == 'kapcrb':
            Cu = float(kap['A_row_inputs']['coh_adopted_C']); src = 'kapcrb_L54.json option A (eta_coh x K45)'
        else:
            Cu = float(FC[key]['C']); src = 'table6_extra_L.csv (r48) ' + FC[key]['system']
    rows.append(dict(table=6, name=name, C_print=c[10], cls=c[11], C=Cu, src=src, UL_print=c[12], flag_print=flagged_print(name)))

# ---------------- FLAGS: Table 7 ----------------
T7 = rows_of(SRC['tab7'])
CC = {norm(r['system']): r for r in csv.DictReader(open(SRC['coarseC']))}
C55 = list(csv.DictReader(open(SRC['c55'])))
ALIAS7 = {'proximacentauri': 'proximacen', 'siriusb': 'alfcmab', 'lsrj18353259': 'lsrj18353259', 'barnardsstar': 'barnardsstar',
          'cd2314742': 'cd2314742', 'kapteynsstar': 'hd33793', 'luytensstar': 'bd051668', 'wd0346011': 'wd0346011', 'wd2039202': 'wd2039202',
          'g27261a': 'g27261a', '2massj05241601': '2massj052419141601153551040', 'alphacena': 'alphacena', 'alphacenb': 'alphacenb'}
for c in T7:
    name = c[0]; n = norm(name)
    if n == 'vanmaanensstar':
        w = [r for r in C55 if r['system'] == 'Wolf 28' and abs(float(r['nu']) - float(c[2])) < 0.6]
        assert len(w) == 1; Cu = float(w[0]['C']); src = 'coarse61_coh_windows.csv (r55 C) Wolf 28 %s GHz' % w[0]['nu']
    elif n == 'hip10679':
        w = [r for r in C55 if r['system'] == 'HIP10679' and abs(float(r['nu']) - float(c[2])) < 0.6]
        assert len(w) == 1; Cu = float(w[0]['C']); src = 'coarse61_coh_windows.csv (r55 C) HIP10679 %s GHz' % w[0]['nu']
    else:
        k = ALIAS7.get(n, n)
        if k not in CC:
            cand = [kk for kk in CC if kk.startswith(k) or k.startswith(kk)]
            assert len(cand) == 1, (name, k, cand); k = cand[0]
        Cu = float(CC[k]['coherence']); src = 'coarse_limits_L.csv (r48) ' + CC[k]['system']
    rows.append(dict(table=7, name=name, C_print=c[7], cls=c[8], C=Cu, src=src, UL_print=c[9], flag_print=flagged_print(name)))

for r in rows:
    r['C_round_ok'] = ('%.2f' % r['C']) == r['C_print'] or ('%.2f' % (r['C'] + 1e-12)) == r['C_print']
    chk('E58-F gate %s' % r['name'], r['C_round_ok'], '%.6f vs printed %s' % (r['C'], r['C_print']))
    r['flag'] = r['C'] < 0.6
    r['flag_changes'] = r['flag'] != r['flag_print']
FL = [r for r in rows if r['flag']]
pm = [r for r in rows if norm(r['name']).startswith('pmj03433')][0]
with open(f'{OUT}/flags_E58.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, ['table', 'name', 'C', 'C_print', 'cls', 'C_round_ok', 'flag', 'flag_print', 'flag_changes', 'UL_print', 'src'])
    w.writeheader(); [w.writerow({k: r[k] for k in w.fieldnames}) for r in rows]
chk('E58-F six rows', len(FL) == 6, str([r['name'] for r in FL]))
chk('E58-F no flag change vs v4.57 tex', not any(r['flag_changes'] for r in rows))

# ---------------- BRACKET ----------------
def ul_from_print(s):
    s = s.strip('$')
    m = re.match(r'([\d.]+)\\times10\^\{(\d+)\}', s)
    return float(m.group(1)) * 10 ** int(m.group(2)) if m else float(s) * 1e14
UL = {norm(r['system']): float(r['ul_table_W']) for r in csv.DictReader(open(SRC['fineUL']))}
fine = []
for r in rows:
    if r['table'] != 6 or r['name'].startswith('Vega'): continue
    n = ALIAS6.get(norm(r['name']), norm(r['name']))
    k = n if n in UL else [kk for kk in UL if kk.startswith(n) or n.startswith(kk)]
    if isinstance(k, list): assert len(k) == 1, (r['name'], k); k = k[0]
    u = UL[k]; up = ul_from_print(r['UL_print'])
    chk('E58-B UL gate %s' % r['name'], abs(u / up - 1) <= 0.5 * 10 ** -(len(r['UL_print'].replace('.', '')) - 1) / (up / 10 ** int(f'{up:e}'.split('e')[1])) + 1e-9 or abs(u / up - 1) < 0.051,
        '%.4g vs %s' % (u, r['UL_print']))
    fine.append(dict(name=r['name'], ul=u, C=r['C'], ul1=u * r['C']))
assert len(fine) == 60, len(fine)
T7R = {norm(re.sub(r'\$\^\{[^}]*\}\$', '', r['row'])): r for r in csv.DictReader(open(SRC['tab7rows']))}
coarse_only = []
for r in rows:
    if r['table'] != 7: continue
    if norm(r['name']) in ('alphacena', 'alphacenb', 'siriusa', 'fomalhaut'): continue
    k = norm(r['name'])
    if k not in T7R:
        cand = [kk for kk in T7R if kk.startswith(k) or k.startswith(kk)]
        assert len(cand) == 1, (r['name'], k, cand); k = cand[0]
    u = float(T7R[k]['ul_W'])
    chk('E58-B T7 gate %s' % r['name'], abs(u / ul_from_print(r['UL_print']) - 1) < 0.051)
    coarse_only.append(dict(name=r['name'], ul=u, C=r['C'], ul1=u * r['C']))
eps = [f for f in fine if norm(f['name']) == 'epseri'][0]
med = st.median(f['ul'] for f in fine); med1 = st.median(f['ul1'] for f in fine)
all83 = fine + coarse_only
n83 = len(all83)
med83 = st.median(f['ul'] for f in all83); med83_1 = st.median(f['ul1'] for f in all83)
med83_fine1 = st.median([f['ul1'] for f in fine] + [f['ul'] for f in coarse_only])
fac = sorted(all83, key=lambda f: f['C'])
BR = dict(n_fine=len(fine), med_fine=med, med_fine_C1=med1, ratio_fine=med1 / med, eps_ul=eps['ul'], eps_C=eps['C'], eps_C1=eps['ul1'],
          n_all=n83, med_all=med83, med_all_C1=med83_1, ratio_all=med83_1 / med83, med_all_fineC1_only=med83_fine1,
          max_factor=1 / fac[0]['C'], max_factor_sys=fac[0]['name'],
          n_fine_factor_gt_1p25=sum(1 / f['C'] > 1.25 for f in fine), n_fine_C_lt_0p9=sum(f['C'] < 0.9 for f in fine),
          median_factor_fine=st.median(1 / f['C'] for f in fine))
chk('E58-B reproduces printed median 1.7e15', abs(med / 1.7e15 - 1) < 0.03, '%.4g' % med)
chk('E58-B 83 systems', n83 == 83, str(n83))
with open(f'{OUT}/bracket_E58.csv', 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['sample', 'system', 'C', 'ul_W', 'ul_C1_W'])
    for f in fine: w.writerow(['fine', f['name'], '%.6f' % f['C'], '%.5g' % f['ul'], '%.5g' % f['ul1']])
    for f in coarse_only: w.writerow(['coarse-only', f['name'], '%.6f' % f['C'], '%.5g' % f['ul'], '%.5g' % f['ul1']])

# ---------------- macros ----------------
MAC = {}
def m(k, v, meaning, source):
    assert re.fullmatch(r'Uh[A-Za-z]+', k), k
    MAC[k] = dict(value=v, meaning=meaning, source=source)
def sci(x, nd=1):
    e = int(f'{x:.{nd}e}'.split('e')[1]); mm = x / 10 ** e
    if round(mm, nd) >= 10: mm /= 10; e += 1
    return f'{mm:.{nd}f}\\times10^{{{e}}}'
WORDS = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten'}
m('UhLowCohN', '%d' % len(FL), 'systems (Tables 6 and 7) with unrounded coherence below 0.6, flagged', 'flags_E58.csv')
m('UhLowCohNWord', WORDS[len(FL)], 'same, word', 'flags_E58.csv')
m('UhLowCohNWordCap', WORDS[len(FL)].capitalize(), 'same, word, capitalised', 'flags_E58.csv')
m('UhLowCohFineN', '%d' % sum(r['table'] == 6 for r in FL), 'of which in Table 6', 'flags_E58.csv')
m('UhLowCohCoarseN', '%d' % sum(r['table'] == 7 for r in FL), 'of which in Table 7', 'flags_E58.csv')
m('UhPmJCoh', '%.3f' % pm['C'], 'PM J03433+1958 unrounded coherence (boundary case, not flagged)', pm['src'])
m('UhMedFine', sci(med), 'median limit of the 60 fine-channel systems as printed (W)', 'cover_systems_L54.csv')
m('UhMedFineCone', sci(med1), 'same with C = 1 for every system (lower end of the bracket) (W)', 'bracket_E58.csv')
m('UhMedFineConeTwo', '%.2f' % (med1 / 1e15), 'same, 1e15 W, two decimals', 'bracket_E58.csv')
m('UhMedFinePctLower', '%d' % round(100 * (1 - med1 / med)), 'per cent by which the fine-channel median falls with C = 1', 'bracket_E58.csv')
m('UhEpsCone', sci(eps['ul1']), 'eps Eri limit with C = 1 (W)', 'bracket_E58.csv')
m('UhEpsPctLower', '%d' % round(100 * (1 - eps['C'])), 'per cent by which the eps Eri limit falls with C = 1', 'bracket_E58.csv')
m('UhMedAll', sci(med83), 'median per-system limit of all 83 systems (Table 6 for 60, Table 7 for 23) (W)', 'bracket_E58.csv')
m('UhMedAllCone', sci(med83_1), 'same with C = 1 for every system (W)', 'bracket_E58.csv')
m('UhMedAllPctLower', '%d' % round(100 * (1 - med83_1 / med83)), 'per cent by which the all-83 median falls with C = 1', 'bracket_E58.csv')
m('UhMaxCohFactor', '%.1f' % BR['max_factor'], 'largest factor 1/C (system %s)' % BR['max_factor_sys'], 'flags_E58.csv')
m('UhFineMedCohFactor', '%.2f' % BR['median_factor_fine'], 'median factor 1/C over the 60 fine-channel systems', 'bracket_E58.csv')

# ---------------- POSAUD (E58-P): hyd outputs copied to results/E ----------------
PAa = json.load(open(f'{OUT}/posaud_a_E58.json')); PAb = json.load(open(f'{OUT}/posaud_b_E58.json'))
for s_ in ('spw0', 'spw1', 'spw2', 'spw3'):      # controls reproduce the record products exactly
    rr = PAb['ratios'][s_]
    chk('E58-P control %s' % s_, all(abs(rr[k] - 1) < 1e-9 for k in ('A_app_new_over_r40', 'B_app_new_over_r42', 'B_bary_new_over_r42')), str(rr))
g7 = [r for r in csv.DictReader(open(SRC['tab7rows'])) if r['system'] == 'G 272-61A'][0]
LOSS57 = 0.51743                                  # L57-G factor applied in v4.57 (rule L57-G)
ratio1 = PAb['ratios']['spw1']['A_bary_over_A_app_r40']
ulA = float(g7['ul_W']) * LOSS57 * ratio1
POS = dict(ulA_v457=float(g7['ul_W']), ulA_new=ulA, ratio_spw1=ratio1, ratios={k: v['A_bary_over_A_app_r40'] for k, v in PAb['ratios'].items()},
           A_Tmax=max(v['Tmax_star'] for v in PAb['A_bary_new'].values()), B_Tmax=max(v['Tmax_star'] for v in PAb['B_bary_new'].values()))
chk('E58-P A limit window spw1 = Table 7 nu', abs(float(g7['nu_GHz']) - 92) < 1, g7['nu_GHz'])
W = list(csv.DictReader(open(f'{OUT}/posaud_windows_E58.csv')))
early = [r for r in W if r['sample'].startswith('plx') and r['offset_beams'] and float(r['offset_beams']) >= 0.1 and r['system'] != 'G 272-61A']
post = [r for r in W if r['sample'].startswith('all') and r['offset_beams'] and float(r['offset_beams']) >= 0.1]
POS.update(early_systems=sorted({r['system'] for r in early}), early_loss=[min(float(r['loss']) for r in early), max(float(r['loss']) for r in early)],
           early_beams=[min(float(r['offset_beams']) for r in early), max(float(r['offset_beams']) for r in early)],
           posthoc_systems=sorted({r['system'] for r in post}), n_early_windows=len(early), n_posthoc_windows=len(post))
m('UhGtwoPlx', '%.2f' % PAa['G 272-61B']['parallax_abs_arcsec'], 'G 272-61 B parallax displacement at the 2014 epoch (arcsec)', 'posaud_a_E58.json')
m('UhGtwoFitBary', '%.2f' % PAa['B_fit_minus_bary_abs'], 'continuum fit of G 272-61 B minus its position without parallax (arcsec)', 'posaud_a_E58.json')
m('UhGtwoFitApp', '%.2f' % PAa['B_fit_minus_app_abs'], 'continuum fit of G 272-61 B minus its apparent position (arcsec)', 'posaud_a_E58.json')
m('UhGtwoAngle', '%d' % round(PAa['angle_fitvec_vs_minus_parallax_deg']), 'angle between fit offset and minus the parallax displacement (deg)', 'posaud_a_E58.json')
m('UhGtwoAUl', sci(ulA), 'G 272-61 A limit from the spectrum re-formed at its position without parallax, no loss factor (W; L recomputes)', 'posaud_b_E58.json + tab_coarse_rows_L57')
m('UhGtwoAUlOverArecibo', '%.1f' % (ulA / 2e13), 'same / Arecibo EIRP 2e13 W', 'derived')
m('UhGtwoAEirpRatio', '%.4f' % ratio1, 'product EIRP at the re-formed position / at the apparent position, limit window', 'posaud_b_E58.json')
m('UhGtwoATmax', '%.1f' % POS['A_Tmax'], 'largest drift-search T at G 272-61 A (re-formed, 4 windows)', 'posaud_b_E58.json')
m('UhGtwoBTmax', '%.1f' % POS['B_Tmax'], 'largest drift-search T at G 272-61 B (position without parallax, 4 windows)', 'posaud_b_E58.json')
m('UhPosAudNEb', '217', 'observations (EBs) of the systems with parallax >= 0.1 arcsec audited', 'hyd pa_c2.json')
m('UhPosAudNSys', '28', 'systems with parallax >= 0.1 arcsec in the configs (alpha Cen A+B one entry; Sirius A and B two)', 'hyd pa_c2.json')
m('UhPosAudNWin', '868', 'windows audited (parallax >= 0.1 arcsec)', 'hyd pa_c2.json')
m('UhEarlyLossLo', '%.2f' % POS['early_loss'][0], 'lowest response at the star in the two early eps Eri / tau Cet observations', 'posaud_windows_E58.csv')
m('UhEarlyLossHi', '%.2f' % POS['early_loss'][1], 'highest such response', 'posaud_windows_E58.csv')
m('UhEarlyOffBeamLo', '%.2f' % POS['early_beams'][0], 'smallest offset there (beams)', 'posaud_windows_E58.csv')
m('UhEarlyOffBeamHi', '%.2f' % POS['early_beams'][1], 'largest offset there (beams)', 'posaud_windows_E58.csv')

with open(f'{OUT}/survey_numbers_round5850.tex', 'w') as fh:
    fh.write('% GENERATED by review_r58/code/E/e_r58.py (r58-E, run 5850) -- do not hand-edit\n')
    for k, v in MAC.items():
        fh.write('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%%\n' % (k, k, v['value']))
json.dump(MAC, open(f'{OUT}/macros_E.json', 'w'), indent=1)
json.dump(dict(posaud=POS, flags=[{k: r[k] for k in ('table', 'name', 'C', 'C_print', 'flag', 'flag_print', 'src')} for r in rows], bracket=BR,
               checks=CHECKS, fail=FAIL), open(f'{OUT}/e58_out.json', 'w'), indent=1, default=float)
print('FLAGGED:', [(r['name'], round(r['C'], 4)) for r in FL])
print('PM J03433:', pm['C'], pm['src'])
print('BRACKET:', json.dumps(BR, default=float, indent=0))
print('checks', len(CHECKS), 'FAIL', FAIL)
