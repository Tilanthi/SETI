#!/usr/bin/env python3
r"""round 3930 -> numbers/survey_numbers_round3930.tex, t3_r39.json   (r39 work package T3: metadata and checks)

Every number below is read from a frozen record in r39inputs/T3/ (each made by a program kept in
r39inputs/T3/code/, which says how) or recomputed here from the chain's own inputs, and is checked
against the macros the paper already prints where the two meet.

  C3  windows whose extraction omitted the annual parallax (c3_parallax.json <- code/c3_parallax.py on the
      deposit): how many, which systems, which best windows, which crossings / weaker cells lie in them;
      the chance comparison rerun without them (code/c3_chance_without_px.py, the deposited
      chance_expectation.py with the deposited seed) -- printed for completeness, NOT a correction.
  C4  first-LO frequency and sideband of every block holding a crossing or weaker cell, read from the
      archive's own ASDM Receiver/SpectralWindow tables (code/asdm_tail.py, code/c4_lo1.py): IF, image
      frequency, coincidence of image frequencies with mask lines / telluric lines / other crossings,
      clustering at a common IF or image frequency (Monte Carlo null from each window's own tuning).
  C5  bright stars without a Gaia DR3 parallax in public fields: how many of the seven are brighter than
      second magnitude (brightgap_v730.json).
  C6  earlier millimetre target lists (literature_T3.json).
  C9  shared windows: duplicate star-window records (per_target_results_v3.99.csv, the catalogue the deposit is written from).
  C10 HIP 10679: blocks in the data and in the archive (literature_T3.json, confset_r18.json).
  C11 the stacked Proxima windows' stellar-frame frequency and the inclination scale there
      (stack_v408/groups3.json, as proxb_v423.py reads it).
  A5  curvature of a planet-borne carrier's track over each searched block (a5_curvature.csv <-
      code/a5_curvature.py) and the recovery loss on the curved track (fit_b.json, fit_c.json <-
      code/a5_curvsim.py + code/a5_curvfit.py, run on hyd-astra in the r37 A2 dynamic-spectrum framework).
  C3x fine-channel exposure per system (c3x_exposure.json <- code/c3x_exposure.py).
  C4x the benchmark beam's sky fraction, recomputed.

    python3 t3_r39.py [--drive N]      N = 1..4 breaks one assertion each (C3a, C4a, C4d, C4x); a drive writes nothing
"""
import csv, json, math, os, re, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
IN = os.path.join(HERE, 'r39inputs', 'T3')
ROUND = 3930
DRIVE = None
for i, a in enumerate(sys.argv):
    if a == '--drive':
        DRIVE = int(sys.argv[i + 1])
SFX = '' if DRIVE is None else '_drive%d' % DRIVE
M, FAIL = collections.OrderedDict(), []


def m(k, v, meaning=''):
    assert k.isalpha() and k.startswith('Qe'), k
    M[k] = (str(v), meaning)


def ck(label, cond, detail=''):
    print('  %-70s %s  %s' % (label, 'PASS' if cond else 'FAIL', detail))
    if not cond:
        FAIL.append(label)


def macro(name):
    """One macro's value from the frozen layer: \\newcommand, \\renewcommand or \\providecommand anywhere on a
    line, the last non-empty definition winning (as cover_v412.macro)."""
    pat = re.compile(r'\\(?:new|renew|provide)command\{\\%s\}\{((?:[^{}]|\{[^{}]*\})*?)\}' % name)
    v = None
    for f in sorted(os.listdir(os.path.join(HERE, 'numbers'))):
        if not f.endswith('.tex') or '_drive' in f or f == 'survey_numbers_round%d.tex' % ROUND:
            continue
        for mm in pat.finditer(open(os.path.join(HERE, 'numbers', f), errors='ignore').read()):
            if mm.group(1).strip():
                v = mm.group(1).strip()
    return v


W = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve']
word = lambda n: W[n] if n < len(W) else str(n)
J = lambda f: json.load(open(os.path.join(IN, f)))
print('t3_r39 (round %d)%s' % (ROUND, '  [drive %d]' % DRIVE if DRIVE else ''))

# ------------------------------------------------------------------ C3
P = J('c3_parallax.json')
S = P['summary']
L, SS, G1 = S['limit_side'], S['search_side_E1E2'], S['search_side_E1E2_loss_gt1pct']
win = P['windows']
nA = L['n_A'] if DRIVE != 1 else L['n_A'] + 1
ck('C3a the fine windows losing amplitude to the omitted parallax are the ones the budget table counts',
   str(nA) == macro('PxaNWinARet'), '%d against \\PxaNWinARet = %s' % (nA, macro('PxaNWinARet')))
ck('C3b the largest loss is the budget table\'s', '%.1f' % L['loss_max_pct'] == macro('PxaLossMaxPct'),
   '%.1f against %s' % (L['loss_max_pct'], macro('PxaLossMaxPct')))
ck('C3c every window losing amplitude was extracted by an earlier (barycentric) extractor',
   all(('E1' in w['ex_stat'] or 'E2' in w['ex_stat']) for w in win if w['eta_px'] < 1))
unatt = [c for c in L['crossings'] if c[4] != '1']
ck('C3d no unattributed crossing and no weaker cell lies in a parallax-omitted window',
   not unatt and not L['weaker_cells'] and not SS['weaker_cells']
   and not [c for c in SS['crossings'] if c[4] != '1'], '%s' % (unatt or 'none'))
m('QeNWinNoPx', SS['n_windows'], 'main-sample windows extracted at the barycentric position (no parallax)')
m('QeNWinNoPxA', SS['n_A'], '... of which fine (carrier search)')
m('QeNWinNoPxB', SS['n_B'], '... of which coarse')
m('QeNSysNoPx', SS['n_systems'], 'systems with at least one such window')
m('QeNWinPxLoss', L['n_windows'], 'windows where the omitted parallax costs amplitude (factor applied to limits)')
m('QeNWinPxLossB', L['n_B'], '... coarse')
m('QeNWinPxLossA', L['n_windows'] - L['n_B'], '... fine (carrier search); r39-I (E1 M5): the subset of the QeNWinNoPx windows that lose amplitude')
m('QeNSysPxLoss', L['n_systems'], 'systems with such a window')
m('QeNSysPxLossA', L['n_systems_A'], 'systems with such a fine window')
m('QeNWinPxGtOne', G1['n_windows'], 'windows losing more than 1 per cent')
m('QeNWinPxGtOneA', G1['n_A'], '... fine')
m('QeNWinPxGtTenA', L['n_loss_gt10_A'], 'fine windows losing more than 10 per cent')
m('QePxLossMaxAPct', '%.0f' % L['loss_max_A_pct'], 'largest loss in a fine window, per cent')
bw = L['best_windows']
bsys = sorted({b['system'] for b in bw})
NAME = {r['system']: r['designation'] for r in csv.DictReader(open(os.path.join(IN, 'c3x_exposure.csv')))}
m('QeNBestPx', len(bsys), 'systems whose best window was extracted without parallax')
big = sorted({(b['system'], round(100 * (1 - b['eta_px']))) for b in bw if b['eta_px'] < 0.99})
ck('C3e exactly one best window loses more than 1 per cent', len(big) == 1, '%s' % big)
m('QeBestPxBigName', NAME.get(big[0][0], big[0][0]).replace(' ', '~'), 'the system whose best window loses > 1 %')
m('QeBestPxBigPct', big[0][1], 'its amplitude loss, per cent (already divided into its limit)')
m('QeBestPxSmallMaxPct', '%.1f' % max(100 * (1 - b['eta_px']) for b in bw if b['eta_px'] >= 0.99),
  'largest loss among the other such best windows, per cent')
m('QeNCrossPx', len(L['crossings']), 'crossings inside parallax-omitted windows (all attributed)')
for v, tag in (('all', 'All'), ('gt1', 'GtOne')):
    c = J('c3_chance_without_px_%s.json' % v)
    q = {x['quantity']: x['value'] for x in c['whole_beam']['results']}
    e, p = q['chance expectation'], q['P(count >= observed)']
    m('QeChExpNoPx%s' % tag, '%.1f' % e, 'chance expectation without the parallax-omitted windows (%s); NOT a correction' % v)
    m('QeChPNoPx%s' % tag, ('%.2f' % p) if p >= 0.01 else ('%.3f' % p), '... its P(count >= 28)')

# ------------------------------------------------------------------ C4
C4 = J('c4_lo1_summary.json')
rows = list(csv.DictReader(open(os.path.join(IN, 'c4_lo1.csv'))))
main = [r for r in rows if r['set'] == 'main sample']
nunrec = sum(1 for r in main if r['status'] != 'ok') if DRIVE != 2 else 1
ck('C4a LO1 recovered for every block of the main sample holding a crossing or weaker cell', nunrec == 0,
   '%d items, %d blocks, %d unrecoverable' % (len(main), len({r['eb'] for r in main}), nunrec))
ifs = [float(r['IF']) for r in main]
ck('C4b every IF lies inside ALMA\'s 4-12 GHz IF range', all(3.9 <= x <= 12.1 for x in ifs),
   '%.2f-%.2f GHz' % (min(ifs), max(ifs)))
U = C4['unattributed_main_plus_weaker']
m('QeLoNBlock', len({r['eb'] for r in main}), 'main-sample blocks holding a crossing or weaker cell')
m('QeLoNItem', len(main), 'crossings + weaker cells in them')
m('QeLoNBlockAll', C4['n_blocks_ok'], 'blocks, all data sets (LO1 recovered in every one)')
m('QeLoNUnrec', nunrec, 'blocks whose LO1 could not be recovered')
m('QeLoNUnrecWord', 'none' if nunrec == 0 else word(nunrec), '')   # r39-I (E1): 'none is missing', not 'no is missing'
m('QeLoIFLo', '%.1f' % min(ifs), 'smallest IF of a crossing / weaker cell, GHz')
m('QeLoIFHi', '%.1f' % max(ifs), 'largest IF, GHz')
m('QeLoNTest', U['n'], 'unattributed crossings + weaker cells tested')
m('QeImgLineObs', U['img_line_obs'], 'image frequencies within 50 km/s of a mask or telluric line')
m('QeImgLineExp', '%.1f' % U['img_line_exp'], '... expected from each window\'s own image band')
m('QeImgLineP', '%.2f' % U['img_line_p'], '... Poisson P(>= observed)')
m('QeImgCrossObs', U['img_other_obs'], 'image frequencies within 5 MHz of another crossing')
m('QeImgCrossExp', '%.1f' % U['img_other_exp'], '... expected')
m('QeIFPairObs', C4['if_pairs']['obs'], 'pairs in different blocks sharing an IF within 5 MHz')
m('QeIFPairExp', '%.1f' % C4['if_pairs']['null_mean'], '... expected (each IF uniform over its window)')
m('QeImgPairObs', C4['img_pairs']['obs'], 'pairs sharing an image frequency within 5 MHz')
m('QeImgPairExp', '%.1f' % C4['img_pairs']['null_mean'], '... expected')
dsb = C4['dsb']
m('QeLoDsbName', 'HD~61005', 'the only crossings in a double-sideband (Band 10) block')
ck('C4c the only DSB block is HD 61005\'s Band 10 block', len(dsb) == 1 and dsb[0][0] == 'HD 61005', '%s' % dsb)
hits = [r for r in main if r['img_line'] and r['attributed'] == 'False']
LINE_TEX = {'SiO(5-4)': r'SiO $J$=5--4', '13CO(3-2)': r'$^{13}$CO $J$=3--2'}
STAR_TEX = {'HD 23484': r'HD~23484', 'HD161868': r'HD~161868', 'HD 161868': r'HD~161868'}
_ht = []
for r in hits:
    tr = [t for t in r['img_line'].split(';') if '(J=' not in t][0]          # the transition, not its hyperfine parts
    assert tr in LINE_TEX and r['star'] in STAR_TEX, (tr, r['star'])
    _ht.append('%s (%s, %s)' % (STAR_TEX[r['star']], 'weaker cell' if r['kind'] == 'weaker cell' else 'crossing', LINE_TEX[tr]))
m('QeImgLineList', ' and '.join(_ht), 'which crossings / cells have an image frequency near a line')
# 94 GHz radar: fine windows never reach it
A_lo = min(float(w['nu_lo']) for w in win if w['cls'] == 'A')
nB94 = sum(1 for w in win if w['cls'] == 'B' and w['nu_lo'] <= 94.1 and w['nu_hi'] >= 94.0)
ck('C4d no fine window reaches the 94 GHz cloud-radar band', A_lo > 94.1 if DRIVE != 3 else False, 'lowest %.1f GHz' % A_lo)
m('QeRadarNCoarse', nB94, 'coarse windows covering 94.0-94.1 GHz')
m('QeFineLoGHz', '%.0f' % math.floor(A_lo), 'lowest fine-window frequency, GHz')

# ------------------------------------------------------------------ C5
BG = json.load(open(os.path.join(HERE, 'brightgap_v730.json')))
nb = sum(1 for s in BG['stars'] if s['v_mag'] < 2.0)
ck('C5 seven bright stars without a DR3 parallax sit in public fields, as the record says',
   len(BG['stars']) == 7 and BG['macros']['BsNAlmaWord'] == 'seven')
m('QeBrightNBright', word(nb), 'of the seven, how many are brighter than second magnitude')
m('QeBrightOther', r'$\beta$~Leonis ($V=%.1f$) and MCC~124 ($V=%.1f$)' % tuple(
    s['v_mag'] for s in BG['stars'] if s['name'] in ('bet Leo', 'MCC 124')), 'the two that are fainter')

# ------------------------------------------------------------------ C6
LIT = J('literature_T3.json')
mau = LIT['mauersberger1996']
ck('C6 neither Barnard\'s Star nor Wolf 359 is in the Mauersberger et al. list', not mau['barnard'] and not mau['wolf359'])
m('QeMauNStars', mau['n_stars'], 'stars in Mauersberger et al. (1996) Table 1 (plus the Galactic Centre)')
m('QeSteffesNStars', LIT['steffes1994']['n_stars'], 'solar-type stars of Steffes & DeBoer (1994)')
m('QeMauOverlap', r'$\tau$~Cet and $\epsilon$~Eri', 'sample stars Mauersberger et al. observed')

# ------------------------------------------------------------------ C9
# the catalogue the deposit's spectral_windows.csv is written from (read here, not the deposit, so this round
# does not depend on the deposit writer's place in the build)
SW = list(csv.DictReader(open(os.path.join(HERE, 'per_target_results_v3.99.csv'))))
cnt = collections.Counter((r['eb'], round(min(float(r['flo_GHz']), float(r['fhi_GHz'])), 3)) for r in SW)
nshared = sum(1 for v in cnt.values() if v > 1)
ndup = sum(v - 1 for v in cnt.values())
ck('C9 records minus duplicates gives the distinct windows; shared windows match the footnote',
   len(SW) - ndup == len(cnt) and str(nshared) == macro('ZfSharedMain'),
   '%d - %d = %d; %d shared (\\ZfSharedMain %s)' % (len(SW), ndup, len(cnt), nshared, macro('ZfSharedMain')))
m('QeNDupRecMain', ndup, 'duplicate star-window records in the main sample (records minus distinct windows)')
m('QeNSharedThree', sum(1 for v in cnt.values() if v == 3), 'windows searched toward three stars')
m('QeNSharedTwo', sum(1 for v in cnt.values() if v == 2), 'windows searched toward two stars')

# ------------------------------------------------------------------ C10
CS = json.load(open(os.path.join(HERE, 'confset_r18.json')))
hip = CS['per_system'].get('HIP10679')
ck('C10 HIP 10679 is one of the systems without a separated repeat, with one block in the data',
   hip is not None and not hip['recur'][2] and 'HIP10679' in CS['norep_nosep']
   and len(LIT['hip10679']['blocks_in_our_data']) == 1)
m('QeHipNBlockWord', 'one', 'blocks of HIP 10679 in the data and in the archive')

# ------------------------------------------------------------------ C11
G = [g for g in json.load(open(os.path.join(HERE, 'stack_v408', 'groups3.json'))) if g['skey'] == 'Proxima Cen'
     and int(g['n_block']) == int(macro('StkProxN'))]
g = G[0]
lo, hi = float(g['sf_common_lo']) / 1e9, float(g['sf_common_hi']) / 1e9
C_KMS = 299792.458
ppk = float(json.load(open(os.path.join(HERE, 'proxb_v423.json')))['planets'][1]['pp_kms'])
s_lo, s_hi = C_KMS * float(g['chanw']) / 1e9 / hi / ppk, C_KMS * float(g['chanw']) / 1e9 / lo / ppk
ck('C11 one stacked group, one band; sin i scale at its centre is the printed one',
   len({(x['band'], x['chanw']) for x in G}) == 1 and '%.2f' % (0.5 * (s_lo + s_hi)) == macro('PxSiniMax'),
   '%.3f-%.3f GHz, sin i %.4f-%.4f (\\PxSiniMax %s)' % (lo, hi, s_lo, s_hi, macro('PxSiniMax')))
m('QeProxStackLo', '%.1f' % lo, 'stacked Proxima windows: lowest stellar-frame frequency in common, GHz')
m('QeProxStackHi', '%.1f' % hi, '... highest, GHz')
m('QeProxSiniLo', '%.2f' % s_lo, 'sin i scale at the top of that range')
m('QeProxSiniHi', '%.2f' % s_hi, 'sin i scale at the bottom of that range')
m('QeProxSiniBSeven', '%.2f' % (C_KMS * float(g['chanw']) / 1e9 / 345.0 / ppk), 'the same scale at 345 GHz, for contrast')

# ------------------------------------------------------------------ A5
A5 = list(csv.DictReader(open(os.path.join(IN, 'a5_curvature.csv'))))
withA = [r for r in A5 if int(r['n_classA_windows']) > 0]
over = [r for r in withA if float(r['worst_chan']) > 0.25]
fb, fc = J('fit_b.json'), J('fit_c.json')
ck('A5a only TRAPPIST-1 b departs by more than a quarter channel', [r['planet'] for r in over] == ['TRAPPIST-1 b'],
   '%s' % [(r['planet'], r['worst_chan']) for r in over])
ck('A5b the injected curved tracks reach the departure the jerk predicts',
   abs(fb['resid_ch_max'] - float(over[0]['worst_chan'])) < 0.1, '%.3f vs %s' % (fb['resid_ch_max'], over[0]['worst_chan']))
second = sorted(withA, key=lambda r: -float(r['worst_chan']))[1]
m('QeAfNPlanet', len(A5), 'planets of sample stars with period and host mass (NASA Exoplanet Archive)')
m('QeAfNHost', len({r['star'] for r in A5}), 'their host stars')
m('QeAfNPlanetA', len(withA), 'planets whose host has fine windows')
m('QeAfNHostA', len({r['star'] for r in withA}), 'those hosts')
m('QeAfMaxChan', '%.1f' % float(over[0]['worst_chan']), 'TRAPPIST-1 b: largest departure from a straight track, channels')
m('QeAfMaxDvMs', '%.0f' % float(over[0]['worst_dv_m_s']), '... in m/s (j T^2/12)')
m('QeAfJerk', r'%.1f\times10^{-4}' % (float(over[0]['jerk_m_s3']) / 1e-4), 'its largest jerk, m s^-3')
m('QeAfSecondName', second['planet'].replace(' ', '~'), 'next largest')
m('QeAfSecondChan', '%.2f' % float(second['worst_chan']), 'its departure, channels')
m('QeAfLossPct', '%.1f' % (100 * (fb['ratio'] - 1)), 'power needed on the curved track, per cent more (TRAPPIST-1 b)')
m('QeAfLossLoPct', '%.1f' % (100 * (fb['ratio_p05'] - 1)), '... 5th percentile')
m('QeAfLossHiPct', '%.1f' % (100 * (fb['ratio_p95'] - 1)), '... 95th percentile')
m('QeAfLossCPct', '%.1f' % (100 * (fc['ratio'] - 1)), 'same for TRAPPIST-1 c')
m('QeAfNTrial', '%d' % fb['n_trials'], 'paired curved/straight injections for TRAPPIST-1 b')

# ------------------------------------------------------------------ C3x
X = J('c3x_exposure.json')['summary']
ck('C3x every carrier-search system has an exposure', str(X['n_systems']) == macro('NSysClassA'),
   '%d against \\NSysClassA %s' % (X['n_systems'], macro('NSysClassA')))
m('QeExpMedH', '%.1f' % X['median_hours'], 'median on-source hours of fine-channel data per system')
m('QeExpTotH', '%.0f' % X['total_hours_distinct_blocks'], 'total, distinct blocks')
m('QeExpMaxH', '%.0f' % X['max_hours'], 'largest (HD 14055)')
m('QeExpMinMin', '%.0f' % (60 * X['min_hours']), 'smallest, minutes')
m('QeExpMedGHzH', '%.1f' % X['median_GHz_h'], 'median bandwidth x hours per system, GHz h')
m('QeExpTotGHzH', '%.0f' % X['total_GHz_h'], 'total, GHz h')
m('QeExpTotGHzHUm', '%.0f' % X['total_GHz_h_unmasked'], 'total outside the line mask, GHz h')

# ------------------------------------------------------------------ C4x
d, nu, eta = float(macro('BenchDiam')), float(macro('BenchFreqGHz')) * 1e9, float(macro('BenchEta'))
sf = 1.0 / (eta * (math.pi * d * nu / 2.99792458e8) ** 2)
txt = macro('BmSkyFrac')
mant, ex = re.match(r'([\d.]+)\\times10\^\{(-?\d+)\}', txt).groups()
ck('C4x the benchmark beam\'s sky fraction is 1/G of a %g m dish at %g GHz' % (d, nu / 1e9),
   abs(float(mant) * 10 ** int(ex) / sf - 1) < 0.05 if DRIVE != 4 else False, '%.3g vs %s' % (sf, txt))

# ------------------------------------------------------------------ write
if FAIL:
    print('\nFAILED: %s' % '; '.join(FAIL))
    if DRIVE is None:
        raise SystemExit(1)
    print('drive %d fired; nothing written' % DRIVE)
    raise SystemExit(0)
out = os.path.join(HERE, 'numbers/survey_numbers_round%d%s.tex' % (ROUND, SFX))
with open(out, 'w') as fh:
    fh.write('%% GENERATED by t3_r39.py (round %d) -- do not hand-edit.\n' % ROUND)
    for k, (v, mean) in M.items():
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, v, mean))
json.dump(dict(round=ROUND, drive=DRIVE, failed=FAIL, macros={k: v for k, (v, _) in M.items()}),
          open(os.path.join(HERE, 't3_r39%s.json' % SFX), 'w'), indent=1)
print('%d macros -> %s' % (len(M), out))
if DRIVE is not None and not FAIL:
    print('drive %d did not fire' % DRIVE)
    raise SystemExit(1)
