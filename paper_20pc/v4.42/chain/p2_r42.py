#!/usr/bin/env python3
"""r42-P2 generator (round 4220, prefix \\Pb): WP-A1 residual coherence, WP-A2 visibility-domain injections, WP-A5
independent regeneration -> numbers/survey_numbers_round4220.tex (+ p2_r42.json).

Inputs (frozen, made by r42inputs/P2/code/*; see P2.md):
  r42inputs/P2/a1/a1_blocks_result.csv, a1_window_limits.csv, a1_system_limits.csv, a1_summary.json  (a1_aggregate.py)
  r42inputs/P2/a1/p2_coherence.csv     the per-EB / per-window coherence table for s1_r42.py --coherence
  r42inputs/P2/a2/a2_summary.json       (a2_summary.py over the four configurations' state.json)
  r42inputs/P2/a5/a5_summary.json, a5_windows.csv   (a5_compare.py)
Checks (exit 1 on failure): P1 C <= 1 for every verified EB and every verified window UL >= its no-decorrelation UL;
P2 counts: verified + unverified = tested, tier-1 tested >= 20 (19 systems <= 1e15 W + eps Eri are the same 19 rows);
P3 the record's median and count <= 1e15 W are reproduced when no EB is verified (aggregator run on the record);
P4 every A2 configuration has >= 200 scored carriers at each of the five powers; P5 A5 covers the six frozen EBs.
Drives: --drive 1 (P1), 2 (P2), 4 (P4): each makes its check fail and writes nothing.
"""
import csv, json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
IN = os.path.join(HERE, 'r42inputs', 'P2')
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else None
FAIL, MAC = [], {}


def ck(label, ok, detail=''):
    print('  %-78s %s  %s' % (label[:78], 'PASS' if ok else 'FAIL', detail))
    if not ok:
        FAIL.append(label.split()[0])


def m(k, v, meaning):
    assert k.isalpha() and k.startswith('Pb') and k not in MAC, k
    MAC[k] = (str(v), meaning)


def sci(x):
    if x is None or not math.isfinite(x):
        return '--'
    e = int(math.floor(math.log10(abs(x))))
    c = round(x / 10 ** e, 1)
    if c >= 10:
        c, e = c / 10, e + 1
    return '%.1f\\times10^{%d}' % (c, e)


rows = lambda p: list(csv.DictReader(open(p)))
A1 = json.load(open(os.path.join(IN, 'a1', 'a1_summary.json')))
BL = rows(os.path.join(IN, 'a1', 'a1_blocks_result.csv'))
WN = rows(os.path.join(IN, 'a1', 'a1_window_limits.csv'))
A2 = json.load(open(os.path.join(IN, 'a2', 'a2_summary.json')))
A5 = json.load(open(os.path.join(IN, 'a5', 'a5_summary.json')))

# ---------------------------------------------------------------- A1
ver = [b for b in BL if b['status'] == 'verified']
unv = [b for b in BL if b['status'] == 'coherence not verified']
tested = [b for b in BL if b['status'] != 'not processed']
t1 = [b for b in tested if b['tier'].startswith('1')]
t12 = [b for b in tested if b['tier'][0] in '12']
cbad = [b['eb'] for b in ver if float(b['C']) > 1.0 + 1e-12 or float(b['C_window']) > 1.0 + 1e-12]
wbad = [w['window_key'] for w in WN if w['status'] == 'verified' and float(w['ul_W']) < float(w['ul_no_decor_W']) * (1 - 1e-9)]
if DRIVE == 1:
    cbad = ['x']
ck('P1 C <= 1 and verified window UL >= UL without decorrelation', not cbad and not wbad, '%d verified EBs' % len(ver))
okc = len(ver) + len(unv) == len(tested) and len(t1) >= 19
if DRIVE == 2:
    okc = False
ck('P2 verified + unverified = tested; tier 1 complete', okc, 'tested %d (tier 1 %d), verified %d' % (len(tested), len(t1), len(ver)))
m('PbAOneTested', len(tested), 'limit-setting execution blocks tested by one round of phase-only self-calibration')
m('PbAOneTierOne', len(t1), 'of them: best-window blocks of the systems at or below 1e15 W (incl. eps Eri)')
m('PbAOneTierOneTwo', len(t12), 'of them: best-window blocks of the systems in the system table (tiers 1-2)')
m('PbAOneTierOneVer', sum(1 for b in t1 if b['status'] == 'verified'), 'tier-1 blocks with measured coherence')
m('PbAOneVerified', len(ver), 'blocks whose residual coherence was measured (a compact source with S/N >= 10 that self-calibrates)')
m('PbAOneUnverified', len(unv), 'blocks flagged coherence not verified')
src = {}
for b in ver:
    src[b['source']] = src.get(b['source'], 0) + 1
m('PbAOneVerCheck', src.get('check', 0), 'verified on the check source')
m('PbAOneVerStar', sum(v for k, v in src.items() if k.startswith('star')), 'verified on the star or disc')
m('PbAOneVerBkg', sum(v for k, v in src.items() if k.startswith('bg')), 'verified on a background source')
why = {'S/N': 0, 'compact': 0, 'fail': 0}
for b in unv:
    r = b.get('reason', '')
    first = r.split(';')[0]
    if 'S/N < 10' in first:
        why['S/N'] += 1
    elif 'not compact' in first:
        why['compact'] += 1
    else:
        why['fail'] += 1
m('PbAOneUnvFaint', why['S/N'], 'unverified: star below S/N 10 at the star position')
m('PbAOneUnvExtended', why['compact'], 'unverified: the emission at the star is extended (disc, > 1.5 beams)')
m('PbAOneUnvSolfail', why['fail'], 'unverified: > 20 per cent of the per-scan solutions fail minsnr 3')
if ver:
    cs = sorted(float(b['C']) for b in ver)
    m('PbAOneCMin', '%.2f' % cs[0], 'smallest measured amplitude coherence C')
    m('PbAOneCMax', '%.2f' % cs[-1], 'largest measured amplitude coherence C')
    m('PbAOneVerList', ', '.join('%s (%.2f)' % (b['system'], float(b['C'])) for b in ver), 'verified systems (C)')
    ph = [float(b['antenna_phase_rms_deg']) for b in ver if b.get('antenna_phase_rms_deg')]
    if ph:
        m('PbAOnePhaseMax', '%.0f' % max(ph), 'largest median antenna phase correction r.m.s. (deg) among verified blocks')
for k, lab in (('all', 'all systems (verified C applied, others nominal)'), ('validated', 'validated subset'),
               ('unverified', 'unverified subset, nominal'), ('unverified_adverse', 'unverified subset, adverse x1.79/x5'),
               ('all_adverse', 'all systems, unverified at x1.79/x5'), ('all_favourable', 'all systems, unverified at x0.61')):
    s = A1[k]
    t = ''.join(x.capitalize() for x in k.split('_'))
    m('PbMed' + t, sci(s['median_W']), 'median carrier limit (W), ' + lab)
    m('PbNLe' + t, s['n_le_1e15'], 'systems at or below 1e15 W, ' + lab)
    m('PbN' + t, s['n'], 'number of systems, ' + lab)
T3 = A1['tier3']
m('PbAOneTThreeStars', T3['n_stars'], 'coarse-limit stars whose best coarse-window block was tested (tier 3)')
m('PbAOneTThreeVer', T3['n_stars_verified'], 'of them with measured coherence')
v3 = [x for x in T3['limits'] if x['status'] == 'verified']
if v3:
    m('PbAOneTThreeList', ', '.join('%s (%.2f)' % (x['system'], x['C_w']) for x in v3), 'tier-3 stars with measured coherence (C at the window)')
    m('PbAOneTThreeMaxChange', '%.1f' % max(100 * abs(x['ul_W'] / x['ul_record_W'] - 1) for x in v3),
      'largest change of a verified coarse limit (per cent)')
okr = A1['record']['n_le_1e15'] == 19 and abs(A1['record']['median_W'] / 1.4e15 - 1) < 0.05
ck('P3 record median/count reproduced by the aggregator', okr, '%s / %d' % (sci(A1['record']['median_W']), A1['record']['n_le_1e15']))

# ---------------------------------------------------------------- A2
nm = {1: 'EpsEri', 2: 'Lupus', 3: 'FiftyOneEri', 4: 'TauCet'}
lowest = min(f['n'] for c in A2 for f in c['fractions'])
if DRIVE == 4:
    lowest = 0
ck('P4 >= 200 scored carriers at each power in every configuration', lowest >= 200 and len(A2) == 4, 'min %d, %d configs' % (lowest, len(A2)))
ncorr = 0
for c in A2:
    r = c['P90_vis_over_pred']
    t = nm[c['config']]
    m('PbATwoRatio' + t, ('%.2f' % r) if isinstance(r, float) else r, 'P90 visibility domain / predicted, ' + c['label'])
    m('PbATwoN' + t, sum(f['n'] for f in c['fractions']), 'scored carriers, ' + c['label'])
    if isinstance(r, float) and abs(r - 1) > 0.10:
        ncorr += 1
    for f, w in zip(c['fractions'], ('Sev', 'Nin', 'Ele', 'Thi', 'Fif')):
        m('PbATwoF' + t + w, '%.2f' % f['frac'], 'recovered fraction at %.1f x predicted P90, %s' % (f['mult'], c['label']))
m('PbATwoNCorr', ncorr, 'configurations whose P90 differs from the prediction by more than 10 per cent (limits corrected)')
m('PbATwoMinN', lowest, 'fewest scored carriers at one power in one configuration')
rat = [c['P90_vis_over_pred'] for c in A2 if isinstance(c['P90_vis_over_pred'], float)]
m('PbATwoRatioMin', '%.2f' % min(rat), 'smallest P90 ratio'); m('PbATwoRatioMax', '%.2f' % max(rat), 'largest P90 ratio')

# ---------------------------------------------------------------- A5
ok5 = A5['n_eb'] == 6
ck('P5 A5 covers the six frozen blocks', ok5, '%d EBs, %d windows' % (A5['n_eb'], A5['n_windows']))
m('PbAFiveNEB', A5['n_eb'], 'blocks regenerated from archive identifiers in a clean environment')
m('PbAFiveNWin', A5['n_regenerated'], 'spectral windows regenerated')
m('PbAFivePtrigOK', A5['ptrig_ok'], 'windows whose trigger power agrees within 5 per cent')
m('PbAFivePtrigMaxDev', '%.1f' % (100 * A5['max_abs_ptrig_dev']), 'largest trigger-power difference (per cent)')
m('PbAFiveCtrlOK', A5['ctrl99_ok'], 'windows whose 99th-percentile control T agrees within 0.1')
m('PbAFiveCtrlMaxDiff', '%.2f' % A5['max_abs_ctrl99_diff'], 'largest 99th-percentile control T difference')
m('PbAFiveNUL', A5['n_ul'], 'fine windows with a regenerated limit'); m('PbAFiveULOK', A5['ul_ok'], 'of them within tolerance')
if A5.get('ul_ratio_range'):
    m('PbAFiveULLo', '%.2f' % A5['ul_ratio_range'][0], 'smallest regenerated / main-run limit')
    m('PbAFiveULHi', '%.2f' % A5['ul_ratio_range'][1], 'largest regenerated / main-run limit')
for c in A5['crossings']:
    t = 'BPic' if 'Xeb8' in c['eb'] else 'Vir'
    m('PbAFiveCrossT' + t, '%.2f' % c['cross_T_new'], 'regenerated candidate T (main run %.2f)' % c['cross_T_rec'])
    m('PbAFiveCrossDch' + t, '%.0f' % c['cross_dchan'], 'frequency difference of the regenerated candidate (channels)')

if FAIL:
    print('FAILED', FAIL); sys.exit(1)
os.makedirs(os.path.join(HERE, 'numbers'), exist_ok=True)
with open(os.path.join(HERE, 'numbers/survey_numbers_round4220.tex'), 'w') as fh:
    fh.write('%% r42-P2 (p2_r42.py, round 4220): WP-A1/A2/A5\n')
    for k, (v, mean) in MAC.items():
        fh.write('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%% %s\n' % (k, k, v, mean))
json.dump({k: dict(value=v, meaning=mm, source='p2_r42.py round 4220') for k, (v, mm) in MAC.items()},
          open(os.path.join(HERE, 'p2_r42.json'), 'w'), indent=1)
print('p2_r42: %d macros' % len(MAC))
