#!/usr/bin/env python3
r"""Round 4035 (r40-R3 follow-up, review M3): THE FLUX-SCALE CHECK AT THE STAR, COMPLETE AND GENERATED.
  -> numbers/survey_numbers_round4035.tex, tab_contcheck_r40.tex (the whole tabular), r3_flux_r40.json,
     r3_flux_r40.csv (deposited as statistics/continuum_check.csv), r3_acen_selfcal_r40.csv (deposited as
     statistics/alpha_cen_self_calibration.csv)

Every star with a published millimetre flux density that can be set against our reading at the star is one row of
the table, and every row enters the median, so the table, the count and the median are one set:
  * our continuum at the star from the stored spectra (r40inputs/R3/cont_compare_ours.csv; contlib estimator on
    hyd-astra SETI/r40/R3, errors inflated by the s.d. the estimator shows at the stored control probes,
    probe_check.json) against the published value (r40inputs/R3/cont_literature.csv), brought to one frequency
    with S ~ nu^2 where the frequencies differ;
  * epsilon Eri: the record's own comparison (r8inputs/epseri_scale_v408.json, the same blocks as Burton et al. 2022);
  * alpha Cen A: ONE entry, its Band 6 block as delivered (the block of Liseau et al. 2016's 233 GHz value; T5's
    continuum fit at the star, r39inputs/I/acen_posfit_r39.json), the band most best windows are in.  The other bands
    and the self-calibrated value are reported beside it, not in the median.
Rows a reader might expect but that cannot be compared like with like are listed with the reason (cont_literature
comparable = 0), and are not in the count or the median.
Separately: every best window on the DELIVERED calibration (R2's best windows, r40inputs/R2/system_limits.csv, whose
window_code_generations row says recalibrated = no): its continuum at the star, whether detected (S/N >= 5), and its
ratio where a published value exists.
RULE (coordinator): if the median over the compared stars is below 0.9 the limits are scaled by it; otherwise not.
ASSERTIONS L1 the table rows = the count = the median's set; L2 alpha Cen A Band 6 = \QhLisRatioSix; L3 every
delivered-calibration best window has a continuum reading; L4 eps Eri = \PxEpsRatio.  --drive N breaks LN.
"""
import csv
import json
import math
import os
import re
import statistics as st
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
IN = os.path.join(HERE, 'r40inputs', 'R3')
ROUND = 4035
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else None
FAIL, M = [], {}
W = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten']


def ck(lab, ok, det=''):
    print('  %-72s %s  %s' % (lab[:72], 'PASS' if ok else 'FAIL', det))
    if not ok:
        FAIL.append(lab.split()[0])


def m(k, v, meaning):
    assert k.startswith('Vc') and k.isalpha() and k not in M, k
    M[k] = (v, meaning)


def tv(name):
    pat = re.compile(r'\\(?:new|renew|provide)command\{\\%s\}\{([^}]*)\}' % name)
    nd = os.path.join(HERE, 'numbers')
    vals = []
    for f in sorted(os.listdir(nd)):
        if f.startswith('survey_numbers') and f.endswith('.tex') and '_drive' not in f and 'round403' not in f:
            vals += [v.split('%')[0] for v in pat.findall(open(os.path.join(nd, f), errors='ignore').read())]
    assert len(set(vals)) == 1, (name, vals)
    return vals[0]


f2 = lambda x: '%.2f' % x  # noqa: E731
PR = json.load(open(os.path.join(IN, 'probe_check.json')))
ESC = max(1.0, PR['z_sd'])
OURS = {r['key']: r for r in csv.DictReader(open(os.path.join(IN, 'cont_compare_ours.csv')))}
LIT = {r['key']: r for r in csv.DictReader(open(os.path.join(IN, 'cont_literature.csv')))}
ROWS, EXCL = [], []
for k, L in LIT.items():
    o = OURS[k]
    c, e, f = float(o['c_mJy']), float(o['err_mJy']) * ESC, float(o['f_GHz'])
    fl = float(L['f_GHz']) if L['f_GHz'] else f          # empty: the same block, the same frequencies
    sc = (fl / f) ** 2
    lv, le = float(L['value_mJy']), 0.5 * (float(L['err_lo_mJy']) + float(L['err_hi_mJy']))
    r = c * sc / lv
    row = dict(key=k, star=o['star'], set=o['set'], blocks=o['blocks'], calibration='', ours_mJy=c, ours_err_mJy=e,
               ours_GHz=f, published_mJy=lv, published_err_mJy=le, published_GHz=fl, nu2_scale=sc, ratio=r,
               ratio_err=r * math.hypot(e / c, le / lv), reference=L['ref'], bibkey=L['bibkey'], what=L['what'],
               note=o['note'], comparable=L['comparable'] == '1', source_detail=L['source_detail'])
    (ROWS if row['comparable'] else EXCL).append(row)
# epsilon Eri: the record's comparison (same blocks as Burton et al. 2022)
EPS = json.load(open(os.path.join(HERE, 'r8inputs', 'epseri_scale_v408.json')))
_er = EPS['ours_mJy'] / (EPS['published_uJy'] / 1e3)
_ee = _er * math.hypot(EPS['ours_err_mJy'] / EPS['ours_mJy'], EPS['published_err_uJy'] / EPS['published_uJy'])
ck('L4 epsilon Eri = \\PxEpsRatio', '%.2f' % _er == tv('PxEpsRatio') and DRIVE != 4, '%.3f' % _er)
# r41-K2 (Claude 11): the frequencies.  Our value is the inverse-variance mean over the 16 windows (4 per block) of the
#   four 2016 ACA blocks; their centres come from the stack inventory (stack_v408/windows.json: the same stored
#   products).  Burton et al. (2022) fit ONE quiescent value to all their data -- the 2015 12 m blocks (4.4 h on source,
#   rms 33 uJy/beam), which dominate, and the 2016 ACA blocks -- quoted at 1.33 mm.  So the blocks are NOT the same, the
#   frequencies differ, and the table's rule (S ~ nu^2 where the frequencies differ) applies: ours is brought to
#   c / 1.33 mm.  The unscaled ratio stays \PxEpsRatio (L4).
_EW = [w for w in json.load(open(os.path.join(HERE, 'stack_v408', 'windows.json'))) if w['block'] in PR['epseri']['blocks']]
ck('L4b epsilon Eri: 4 blocks x 4 windows in the inventory', len(_EW) == 16 and len({w['block'] for w in _EW}) == 4
   and DRIVE != 41, '%d windows' % len(_EW))
_EF = [0.5 * (w['f_lo'] + w['f_hi']) / 1e9 for w in _EW]
EPS_OURS_GHZ = sum(_EF) / len(_EF)
EPS_LO, EPS_HI = min(w['f_lo'] for w in _EW) / 1e9, max(w['f_hi'] for w in _EW) / 1e9
EPS_PUB_GHZ = 299792458.0 / 1.33e-3 / 1e9          # 1.33 mm, as Burton et al. (2022) quote it
_esc = (EPS_PUB_GHZ / EPS_OURS_GHZ) ** 2
_ers, _ees = _er * _esc, _ee * _esc
ROWS.append(dict(key='epsEri', star='epsilon Eri', set='main', blocks=';'.join(PR['epseri']['blocks']),
                 calibration='', ours_mJy=EPS['ours_mJy'], ours_err_mJy=EPS['ours_err_mJy'], ours_GHz=EPS_OURS_GHZ,
                 published_mJy=EPS['published_uJy'] / 1e3, published_err_mJy=EPS['published_err_uJy'] / 1e3,
                 published_GHz=EPS_PUB_GHZ, nu2_scale=_esc, ratio=_ers, ratio_err=_ees, reference='Burton et al. 2022',
                 bibkey='Burton2022', what=EPS['published_method'] + ', all their data (2015 12 m + 2016 ACA), 1.33 mm',
                 note='our four 2016 ACA blocks (%.1f-%.1f GHz, 16 windows); their value is dominated by the 2015 12 m '
                      'blocks; unscaled ratio %.2f' % (EPS_LO, EPS_HI, _er), comparable=True,
                 source_detail='r8inputs/epseri_scale_v408.json; stack_v408/windows.json (window centres)'))
# alpha Cen A: one entry, the Band 6 block as delivered
PF = json.load(open(os.path.join(HERE, 'r39inputs', 'I', 'acen_posfit_r39.json')))['blocks']
BT = {r['eb']: r for r in csv.DictReader(open(os.path.join(HERE, 'r39inputs', 'T5', 'block_table_r39.csv')))
      if r['star'] == 'alf Cen A'}
LISA = {'3': 3.37, '4': 6.33, '6': 13.58, '7': 26.06, '8': 35.32, '9': 107.2}   # Liseau et al. (2016) Table 2
LISF = {'6': 233.0}
B6 = [e for e, b in BT.items() if b['proj'] == '2013.1.00170.S' and b['band'] == '6' and e in PF]
assert len(B6) == 1, B6
pk, nz = PF[B6[0]]['aCenA']['peak_Jy'] * 1e3, PF[B6[0]]['aCenA']['noise_Jy'] * 1e3
ra = pk / LISA['6']
ck('L2 alpha Cen A Band 6 = \\QhLisRatioSix', '%.2f' % ra == tv('QhLisRatioSix') and DRIVE != 2, '%.3f' % ra)
ROWS.append(dict(key='aCenA', star='alpha Cen A', set='bright', blocks=B6[0], calibration='delivered', ours_mJy=pk,
                 ours_err_mJy=nz, ours_GHz=LISF['6'], published_mJy=LISA['6'], published_err_mJy=0.08,
                 published_GHz=LISF['6'], nu2_scale=1.0, ratio=ra, ratio_err=ra * math.hypot(nz / pk, 0.08 / 13.58),
                 reference='Liseau et al. 2016', bibkey='Liseau2016',
                 what='flux density after phase self-calibration, the same block', note='Band 6 block as delivered',
                 comparable=True, source_detail='T5 continuum fit (r39inputs/I/acen_posfit_r39.json); Liseau et al. 2016 Table 2'))
acen_all = {b['band']: PF[e]['aCenA']['peak_Jy'] * 1e3 / LISA[b['band']] for e, b in BT.items()
            if b['proj'] == '2013.1.00170.S' and e in PF}
SC = json.load(open(os.path.join(IN, 'acen_selfcal_test.json')))['results']
# delivered calibration of every row (window_code_generations: recalibrated yes/no, by block)
WCG = {}
for r in csv.DictReader(open(os.path.join(HERE, 'ALMA_Technosignatures_40pc', 'catalogues', 'window_code_generations.csv'))):
    WCG.setdefault(r['block'], set()).add(r['recalibrated'])
for r in ROWS + EXCL:
    if r['calibration']:
        continue
    bl = [b for b in r['blocks'].split(';') if b in WCG]
    cs = set().union(*[WCG[b] for b in bl]) if bl else set()
    r['calibration'] = {frozenset({'no'}): 'delivered', frozenset({'yes'}): 'recalibrated'}.get(frozenset(cs), 'mixed' if cs else 'not catalogued')
# ---------------------------------------------------------------- the delivered-calibration best windows
import r40_limits as R40  # noqa: E402
CAL = []
# r42-I: the WP-A3 EBs were calibrated by P1 with the delivered tables and flags (not products as delivered)
_A3EB = {r['eb'] for r in csv.DictReader(open(os.path.join(HERE, 'r42inputs', 'P1', 'p1_manifest.csv'))) if r.get('status') == 'processed'} \
    if os.path.exists(os.path.join(HERE, 'r42inputs', 'P1', 'p1_manifest.csv')) else set()
for s, v in sorted(R40.systems().items()):
    if WCG.get(v['eb']) != {'no'} or v['eb'] in _A3EB:
        continue
    key = [k for k, o in OURS.items() if k.startswith('cal_') and o['blocks'] == v['eb']]
    if DRIVE == 3:
        key = key[1:]
    o = OURS[key[0]] if key else None
    if o is None:
        CAL.append(dict(system=s, eb=v['eb'], reading=None))
        continue
    c, e = float(o['c_mJy']), float(o['err_mJy']) * ESC
    cmp_ = [x for x in ROWS if x['blocks'].split(';')[0] == v['eb'] or v['eb'] in x['blocks'].split(';')]
    CAL.append(dict(system=s, eb=v['eb'], star=o['star'], c_mJy=c, err_mJy=e, snr=c / e, detected=c / e >= 5,
                    ratio=cmp_[0]['ratio'] if cmp_ else None, ratio_err=cmp_[0]['ratio_err'] if cmp_ else None,
                    ref=cmp_[0]['reference'] if cmp_ else ''))
ck('L3 every delivered-calibration best window has a continuum reading', all(x.get('star') for x in CAL),
   '; '.join('%s S/N %.1f' % (x['system'], x.get('snr', float('nan'))) for x in CAL))
# ---------------------------------------------------------------- the set, the count, the median
if DRIVE == 1:
    ROWS = ROWS[:-1] + ROWS[:1]
keys = [r['key'] for r in ROWS]
r_main = sorted(r['ratio'] for r in ROWS if r['set'] == 'main')
r_all = sorted(r['ratio'] for r in ROWS)
ck('L1 one set: table rows = count = the median\'s set, each star once', len(set(keys)) == len(keys) == len(r_all),
   '%d rows' % len(keys))
med_main, med_all = st.median(r_main), st.median(r_all)
SCALE = med_all if med_all < 0.9 else 1.0
REC = dict(rows=ROWS, excluded=EXCL, delivered_best_windows=CAL, median_main=med_main, median_all=med_all,
           scale_applied=SCALE, acen_all_bands=acen_all, error_inflation=ESC)
print(json.dumps(REC, indent=1, default=str)[:6000])
if FAIL:
    print('FAILED', FAIL)
    sys.exit(1)
if DRIVE is not None:
    print('drive %d did not fire' % DRIVE)
    sys.exit(0)
TAG = {'tauCet': 'TauCet', '61Vir': 'SixtyOneVir', 'etaCrv': 'EtaCrv', 'HD69830': 'HdSixNine', 'Fomalhaut': 'Fomal',
       'epsEri': 'EpsEri', 'aCenA': 'ACenA', 'AUMic': 'AuMic', 'betaPic': 'BetaPic'}
for x in ROWS + EXCL:
    m('VcCont%sRatio' % TAG[x['key']], f2(x['ratio']), '%s: our continuum at the star / published (%s)%s'
      % (x['star'], x['reference'], '' if x['comparable'] else ' -- NOT comparable, not in the median'))
    m('VcCont%sErr' % TAG[x['key']], f2(x['ratio_err']), '... its 1 sigma')
m('VcContN', '%d' % len(ROWS), 'stars compared (table rows; the median runs over them)')
m('VcContNWord', W[len(ROWS)], '... in words')
m('VcContNMain', '%d' % len(r_main), 'of them in the main sample')
m('VcContNMainWord', W[len(r_main)], '... in words')
m('VcContMedMain', f2(med_main), 'median ratio, main-sample stars')
m('VcContMedAll', f2(med_all), 'median ratio, all stars compared')
m('VcContLo', f2(r_all[0]), 'lowest ratio')
m('VcContHi', f2(r_all[-1]), 'highest ratio')
m('VcContScale', f2(SCALE), 'factor applied to the limits (1 unless the median is below 0.9)')
m('VcContBetaPicOurs', '%.2f' % EXCL[0]['ours_mJy'] if EXCL else '--', 'beta Pic: our reading at the star (mJy), disc included')
m('VcContACenSelf', f2(SC['sc_inf_scan']['peakA_mJy'] / LISA['6']), 'alpha Cen A Band 6 after phase self-calibration / published')
m('VcContACenThree', f2(acen_all['3']), 'alpha Cen A Band 3 block (the block of its limits) / published')
m('VcContACenNine', f2(acen_all['9']), 'alpha Cen A Band 9 block / published')
cal_det = [x for x in CAL if x['detected']]
m('VcContCalN', '%d' % len(CAL), 'best windows on the delivered calibration')
m('VcContCalNWord', W[len(CAL)], '... in words')
m('VcContCalNDet', '%d' % len(cal_det), '... in which the continuum at the star is detected (S/N >= 5)')
m('VcContCalNDetWord', W[len(cal_det)], '... in words')
m('VcContCalNCmp', '%d' % sum(1 for x in CAL if x['ratio'] is not None), '... with a published value to compare')
m('VcContCalSnrMax', '%.1f' % max(x['snr'] for x in CAL if not x['detected']), 'largest S/N among the undetected ones')
TEXN = {'tau Cet': '$\\tau$~Cet', 'eta Crv': '$\\eta$~Crv', 'epsilon Eri': '$\\epsilon$~Eri',
        'alpha Cen A': '$\\alpha$~Cen~A', 'beta Pic': '$\\beta$~Pic'}
nu = lambda v: '--' if v is None else '%.0f' % v  # noqa: E731
L = ['%% GENERATED by r3_flux_r40.py (round %d) -- do not hand-edit.  Continuum at the star vs published.' % ROUND,
     '\\begin{tabular}{@{}llrrrrlr@{}}', '\\hline',
     'Star & Cal. & Ours & $\\nu$ & Published & $\\nu$ & Reference & Ratio \\\\',
     ' & & (mJy) & (GHz) & (mJy) & (GHz) & & \\\\', '\\hline']
for x in sorted(ROWS, key=lambda r: (r['set'] != 'main', r['star'])):
    L.append('%s & %s & %.3f$\\pm$%.3f & %s & %.3f$\\pm$%.3f & %s & \\citet{%s} & \\VcCont%sRatio$\\pm$\\VcCont%sErr \\\\'
             % (TEXN.get(x['star'], x['star'].replace(' ', '~')), {'delivered': 'del.', 'recalibrated': 'rec.', 'mixed': 'both'}.get(x['calibration'], '--'),
                x['ours_mJy'], x['ours_err_mJy'], nu(x['ours_GHz']), x['published_mJy'], x['published_err_mJy'],
                nu(x['published_GHz']), x['bibkey'], TAG[x['key']], TAG[x['key']]))
L += ['\\hline', '\\end{tabular}']
open(os.path.join(HERE, 'tab_contcheck_r40.tex'), 'w').write('\n'.join(L) + '\n')
COLS = ['star', 'set', 'blocks', 'calibration', 'ours_mJy', 'ours_err_mJy', 'ours_GHz', 'published_mJy',
        'published_err_mJy', 'published_GHz', 'nu2_scale', 'ratio', 'ratio_err', 'in_median', 'reference', 'what', 'note']
with open(os.path.join(HERE, 'r3_flux_r40.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=COLS)
    w.writeheader()
    for x in ROWS + EXCL:
        w.writerow({k: ('' if x.get(k) is None else ('%.6g' % x[k] if isinstance(x.get(k), float) else x.get(k)))
                    for k in COLS if k != 'in_median'} | dict(in_median='1' if x['comparable'] else '0',
                                                              star=x['star']))
with open(os.path.join(HERE, 'r3_acen_selfcal_r40.csv'), 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['image', 'peak_alpha_Cen_A_mJy', 'peak_alpha_Cen_B_mJy', 'rms_mJy', 'antenna_phase_rms_deg',
                'n_solutions', 'over_published_A', 'over_published_B'])
    for tag, lab in (('dirty', 'as delivered, dirty'), ('clean', 'as delivered, cleaned'),
                     ('sc_inf_scan', 'phase self-calibrated, one solution per antenna per scan'),
                     ('sc_int60', 'phase self-calibrated, 60 s solutions')):
        x = SC[tag]
        w.writerow([lab, '%.3f' % x['peakA_mJy'], '%.3f' % x['peakB_mJy'], '%.3f' % x['rms_mJy'],
                    '%.1f' % x['sol_phase_rms_deg'] if 'sol_phase_rms_deg' in x else '',
                    x.get('n_sol', ''), '%.3f' % (x['peakA_mJy'] / 13.58), '%.3f' % (x['peakB_mJy'] / 6.19)])
os.makedirs(os.path.join(HERE, 'numbers'), exist_ok=True)
with open(os.path.join(HERE, 'numbers/survey_numbers_round4035.tex'), 'w') as fh:
    fh.write('%% GENERATED by r3_flux_r40.py (round %d) -- do not hand-edit.\n' % ROUND)
    for k in sorted(M):
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, M[k][0], M[k][1]))
json.dump(dict(generated_by='r3_flux_r40.py', round=ROUND, macros={k: dict(value=v, meaning=mm) for k, (v, mm) in M.items()},
               **REC), open(os.path.join(HERE, 'r3_flux_r40.json'), 'w'), indent=1, default=str)
print('r3_flux_r40: %d macros' % len(M))
