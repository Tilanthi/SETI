#!/usr/bin/env python3
r"""i4_lines_r39.py -- the repeat test's positive control, read with the rules of the unattributed crossings
(r39-I4, review E3 M2; round 3990, macros \Xr*).

THE QUESTION: in Fig. 12 two of the attributed line crossings are not found again, one at T_pers ~ 4e4.  Why?
  (1) zeta^2 Ret (HR 1010) CO(2-1), A002_Xc6fa08_X1053: one repeat product (A002_Xc6b674_X28f5 spw0) is one of the 27
      products with the archived visibility-weight fault (r8stack/badweight.json; time-averaged spectrum ~0 with
      weights ~1e8 x the survey median).  The census reader drops these (bad_weight_product); the lines chain did not,
      so that one product took all the weight: sigma_rep 1.4 uJy -> T_pers = 4.3e4, T_rep = its own +1.82.
      Without it the seven ACA repeats read T_rep = -0.21 at T_pers = 16.6.  The crossing is a trigger-level event
      (T 5.03) whose track sweeps 7.3 MHz in the hour; it lies in the CO mask but zeta^2 Ret has no known gas (no
      disc: Faramaz et al. 2018) -- a mask attribution, not CO emission; the full search does not find it again either.
  (2) beta Pic CO(2-1), A002_X7116f1_X1785 (ACA): the discovery track drifts at -613 Hz/s and sweeps 1.15 MHz through
      the line; the fixed-track reading is anchored at the track's FIRST integration, 0.56 MHz (0.73 km/s) above the
      line peak.  The 12 m repeats at the star see a line narrower than that offset, so they read little there; at
      the track's MID-time frequency every repeat at the star finds it (combined T_rep 11.7).
  Also: one beta Pic repeat (A002_X75bfbf_Xace, 12 m, star 5.0" from the phase centre) has response R < 0.5 at the
  star (window_sign_response_r39.csv) and is dropped, as for the unattributed crossings (T7 repeat_R_by_crossing).
INPUTS
  r39inputs_I4/stat_lines.json  r37-A1 stationary reader output for the 15 line crossings (per-window rows with the
                                first-integration ('') and mid-time ('mid_') anchors; hyd r37/a1/out)
  r39inputs_I4/badweight.json   the 27 weight-fault products (r8stack/badweight.json; = r10inputs/badweight_v411 count)
  r37inputs/A1/lines_holdout_stationary.json (V0 must reproduce new_sep), window_sign_response_r39.csv,
  r37inputs/A1/recurrence_tests_stationary.csv (swept readings of the unattributed crossings), dsign_r39, epochs_r14
CHECKS (drives 1-3 break one each)
  I4a V0 (record rule) reproduces lines_holdout_stationary.json new_sep for all 15 (T_rep, T_pers)
  I4b the weight-fault list holds r10inputs/badweight_v411.json's n_products_flagged products
  I4c no unattributed crossing drawn in Fig. 12 reaches the trigger at any frequency its discovery track swept
WRITES i4_lines_r39.json (per line: V0 record, V1 no weight-fault product, V2 + repeats at the star (R>=0.5) =
  the reading drawn in Fig. 12, V3 = V2 at the mid-time anchor), i4_line_blocks_r39.csv (per repeat window),
  numbers/survey_numbers_round3990.tex (\Xr*).
Usage: python3 i4_lines_r39.py [--drive N]
"""
import csv
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import epochs_r14 as ep  # noqa: E402
import dsign_r39 as DS  # noqa: E402

DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else 0
P = lambda *a: os.path.join(HERE, *a)
ST = json.load(open(P('r39inputs_I4', 'stat_lines.json')))
BADL = json.load(open(P('r39inputs_I4', 'badweight.json')))
BAD = {os.path.basename(p).replace('_srcspec.npz', '') for p in BADL}
NBAD = json.load(open(P('r10inputs', 'badweight_v411.json')))['n_products_flagged']
W = list(csv.DictReader(open(P('window_sign_response_r39.csv'))))
LH = json.load(open(P('r37inputs', 'A1', 'lines_holdout_stationary.json')))['lines']
TRIG = 5.0
C = 299792.458
FAIL = []


def ck(name, ok, detail):
    print('%s %s (%s)' % ('ok  ' if ok else 'FAIL', name, detail))
    if not ok:
        FAIL.append(name)


def wrow(eb, f_ghz):
    hit = [r for r in W if r['eb'] == eb and float(r['nu_lo_GHz']) - 0.002 <= f_ghz <= float(r['nu_hi_GHz']) + 0.002]
    return hit[0] if hit else None


def comb(bl, S, tag):
    if not bl:
        return None
    w = [1.0 / b[tag + 'sig_mJy'] ** 2 for b in bl]
    sb = 1.0 / math.sqrt(sum(w))
    ab = sum(b[tag + 'amp_mJy'] * q for b, q in zip(bl, w)) / sum(w)
    return dict(n=len(bl), T_rep=ab / sb, T_pers=S / sb, sbar_mJy=sb, abar_mJy=ab,
                T_max_block=max(b[tag + 'T_matched'] for b in bl), ebs=[b['eb'] for b in bl])


res, blockrows = {}, []
for cid, c in sorted(ST['crossings'].items()):
    if c.get('status') != 'ok':
        continue
    D = c['discovery']
    S = D['amp_mJy']
    byeb = {}
    for r in ST['rows']:
        if r['cid'] == cid and r.get('status') == 'ok':
            o = byeb.get(r['eb'])
            if o is None or r['chanw_Hz'] < o['chanw_Hz']:      # one window per block: the finest channel
                byeb[r['eb']] = r
    bl = sorted(byeb.values(), key=lambda r: r['t_start_mjdsec'])
    d = wrow(c['eb'], c['freq_GHz'])
    for b in bl:
        b['_sep'] = ep.confirms(c['eb'], b['eb'])
        b['_bad'] = os.path.basename(b['stem']) in BAD
        wr = wrow(b['eb'], b['f_here_first_GHz'])
        b['_R'] = float(wr['response_at_star']) if wr else None
        sw = [x for x in b.get('swept', {}).get('readings', []) if x]
        blockrows.append(dict(cid=cid, star=c['star'], disc_eb=c['eb'], disc_array=d['array'] if d else '',
                              disc_R=d['response_at_star'] if d else '', disc_chanw_Hz=D['chanw_Hz'],
                              eb=b['eb'], separated=b['_sep'], weight_fault=b['_bad'],
                              array=wr['array'] if wr else '', R=b['_R'],
                              basis=wr['dsign_basis'] if wr else 'not in the main-sample window list',
                              chanw_Hz=b['chanw_Hz'], f_first_GHz=b['f_here_first_GHz'], amp_first_mJy=b['amp_mJy'],
                              sig_first_mJy=b['sig_mJy'], T_first=b['T_matched'],
                              f_mid_GHz=b.get('mid_f_here_first_GHz'), amp_mid_mJy=b.get('mid_amp_mJy'),
                              sig_mid_mJy=b.get('mid_sig_mJy'), T_mid=b.get('mid_T_matched'),
                              T_swept_max=max((x[2] for x in sw), default=None), stem=b['stem']))
    sep = [b for b in bl if b['_sep']]
    v1 = [b for b in sep if not b['_bad']]
    v2 = [b for b in v1 if b['_R'] is None or b['_R'] >= 0.5]
    v3 = [b for b in v2 if b.get('mid_status') == 'ok']
    res[cid] = dict(star=c['star'], eb=c['eb'], freq=c['freq_GHz'], line=c.get('line'), drift_Hz_s=D['drift_Hz_s'],
                    dur_s=D['dur_s'], T_star=D['T_matched'], S_mJy=S, sig_disc_mJy=D['sig_mJy'],
                    disc_array=d['array'] if d else '', at_star=DS.crossing_at_star(c['eb'], float(c['freq_GHz'])),
                    f_stel_first_GHz=D['f_stel_first_Hz'] / 1e9, f_stel_mid_GHz=D['f_stel_mid_Hz'] / 1e9,
                    sweep_MHz=D['drift_Hz_s'] * D['dur_s'] / 1e6, r20_verdict=c.get('r20_verdict'),
                    V0_record=comb(sep, S, ''), V1_no_weight_fault=comb(v1, S, ''), V2_at_star=comb(v2, S, ''),
                    V3_mid=comb(v3, S, 'mid_'))

# I4a: V0 = the record
if DRIVE == 1:
    res['L02']['V0_record']['T_rep'] += 0.1
bad0 = [k for k, r in res.items() if abs(r['V0_record']['T_rep'] - LH[k]['new_sep']['T_rep']) > 1e-9
        or abs(r['V0_record']['T_pers'] / LH[k]['new_sep']['T_pers'] - 1) > 1e-9]
ck('I4a V0 reproduces lines_holdout_stationary new_sep', not bad0 and len(res) == len(LH), '%d lines, mismatched %s'
   % (len(res), bad0))
# I4b: the weight-fault list
nb = len(BAD) - (1 if DRIVE == 2 else 0)
ck('I4b weight-fault products = badweight_v411 n_products_flagged', nb == NBAD, '%d vs %d' % (nb, NBAD))
# I4c: the unattributed crossings drawn in Fig. 12 (the fig_n6 set) at every swept frequency
rows = list(csv.DictReader(open(P('r37inputs', 'A1', 'recurrence_tests_stationary.csv'))))
U = [r for r in rows if r['status'] == 'ok' and r['unattributed'] == 'True' and r['new_T_rep'] != ''
     and DS.crossing_at_star(r['eb'], float(r['freq_GHz']))]
swmax = max(float(r['swept_T_rep_max']) for r in U) + (3.0 if DRIVE == 3 else 0.0)
midmax = max(float(r['mid_T_rep']) for r in U)
ck('I4c no drawn unattributed crossing recurs at any swept frequency', swmax < TRIG, 'max %.2f of %d' % (swmax, len(U)))

# ---- the two lines not found again (drawn set = at the star)
drawn = {k: r for k, r in res.items() if r['at_star']}
notfound = sorted(k for k, r in drawn.items() if r['V2_at_star']['T_rep'] < TRIG)
# r40-I pass 2b: the beta Pic line L13 lies in a window R1 read again at the star, so its stored crossing is no longer
#   drawn (the re-extraction's own CO crossing replaces it); the zeta2 Ret line L02 is the one not found again
assert notfound in (['L02', 'L13'], ['L02']), notfound
z, b = res['L02'], res['L13']
off_MHz = (b['f_stel_first_GHz'] - b['f_stel_mid_GHz']) * 1e3
off_kms = off_MHz / (b['f_stel_mid_GHz'] * 1e3) * C
bl13 = [r for r in blockrows if r['cid'] == 'L13' and r['separated'] and not r['weight_fault']
        and (r['R'] is None or r['R'] >= 0.5)]
M = {
    'XrLinesN': ('%d' % len(drawn), 'attributed line crossings drawn in Fig. 12 (read at the star)'),
    'XrLinesRec': ('%d' % sum(r['V2_at_star']['T_rep'] >= TRIG for r in drawn.values()),
                   'of them found again on the fixed track (repeats at the star, no weight-fault product)'),
    'XrLinesRecMid': ('%d' % sum(r['V3_mid']['T_rep'] >= TRIG for r in drawn.values()),
                      'found again when read at the discovery track mid-time frequency'),
    'XrWeightFaultN': ('%d' % NBAD, 'products with the archived visibility-weight fault'),
    'XrZetaTpersRec': ('%.1f' % (z['V0_record']['T_pers'] / 1e4), 'zeta2 Ret line: T_pers as first read (x 1e4)'),
    'XrZetaTrepRec': ('%+.1f' % z['V0_record']['T_rep'], 'zeta2 Ret line: T_rep as first read (one faulty product)'),
    'XrZetaN': ('%d' % z['V2_at_star']['n'], 'zeta2 Ret line: repeats without the faulty product'),
    'XrZetaTrep': ('%+.1f' % z['V2_at_star']['T_rep'], 'zeta2 Ret line: T_rep without the faulty product'),
    'XrZetaTpers': ('%.0f' % z['V2_at_star']['T_pers'], 'zeta2 Ret line: T_pers without the faulty product'),
    'XrZetaTstar': ('%.2f' % z['T_star'], 'zeta2 Ret line: discovery T'),
    'XrZetaSweepMHz': ('%.1f' % abs(z['sweep_MHz']), 'zeta2 Ret line: frequency swept by the discovery track (MHz)'),
    'XrBpicDrift': ('%.0f' % abs(b['drift_Hz_s']), 'beta Pic L13: |drift| of the discovery track (Hz/s)'),
    'XrBpicSweepMHz': ('%.2f' % abs(b['sweep_MHz']), 'beta Pic L13: frequency swept by the discovery track (MHz)'),
    'XrBpicOffMHz': ('%.2f' % off_MHz, 'beta Pic L13: first-integration anchor minus mid-time anchor (MHz)'),
    'XrBpicOffKms': ('%.2f' % off_kms, 'same in km/s'),
    'XrBpicTrep': ('%+.1f' % b['V2_at_star']['T_rep'], 'beta Pic L13: T_rep at the first-integration anchor'),
    'XrBpicTrepMid': ('%.1f' % b['V3_mid']['T_rep'], 'beta Pic L13: T_rep at the mid-time anchor'),
    'XrBpicNMid': ('%d' % b['V3_mid']['n'], 'beta Pic L13: repeats at the star'),
    'XrBpicMidBlkMin': ('%.1f' % min(r['T_mid'] for r in bl13), 'beta Pic L13: smallest single-repeat T at mid anchor'),
    'XrUnattrSweptMax': ('%.1f' % swmax, 'largest T_rep of the drawn unattributed crossings over every swept frequency'),
    'XrUnattrMidMax': ('%.1f' % midmax, 'largest T_rep of the drawn unattributed crossings at the mid-time anchor'),
}
if FAIL:
    print('FAILED: %s' % ', '.join(FAIL))
    sys.exit(1)
sfx = '' if DRIVE == 0 else '_drive%d' % DRIVE
os.makedirs(P('numbers'), exist_ok=True)
with open(os.path.join(HERE, 'numbers/survey_numbers_round3990%s.tex' % sfx), 'w') as fh:
    fh.write('% GENERATED by i4_lines_r39.py (round 3990) -- do not hand-edit.\n')
    for k, (v, dsc) in M.items():
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, v, dsc))
json.dump(res, open(P('i4_lines_r39%s.json' % sfx), 'w'), indent=1)
with open(P('i4_line_blocks_r39%s.csv' % sfx), 'w') as fh:
    w = csv.DictWriter(fh, fieldnames=list(blockrows[0]))
    w.writeheader()
    w.writerows(blockrows)
f = lambda v: ('%+6.2f %8.1f n%d' % (v['T_rep'], v['T_pers'], v['n'])) if v else '   --'
for k, r in res.items():
    print('%s %-10s at_star=%-5s drift %+6.0f sweep %+6.2f MHz | V0 %s | V1 %s | V2 %s | V3 %s'
          % (k, r['star'][:10], r['at_star'], r['drift_Hz_s'], r['sweep_MHz'], f(r['V0_record']),
             f(r['V1_no_weight_fault']), f(r['V2_at_star']), f(r['V3_mid'])))
for k, (v, dsc) in M.items():
    print('  \\%s = %s  (%s)' % (k, v, dsc))
