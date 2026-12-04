#!/usr/bin/env python3
r"""r37-A1: write macros_A1.json ({macro: {value, meaning, source}}) from the
A1 result files.  Every value is computed here from those files.
Usage: r37_macros.py <results/A1 dir>
"""
import csv
import json
import math
import os
import sys

D = sys.argv[1]
SUM = json.load(open(os.path.join(D, 'summary_A1.json')))
HD = json.load(open(os.path.join(D, 'hd14055_followup_stationary.json')))
LH = json.load(open(os.path.join(D, 'lines_holdout_stationary.json')))
INJ = json.load(open(os.path.join(D, 'inj_analysis_A1.json'))) if os.path.exists(os.path.join(D, 'inj_analysis_A1.json')) else None
BLK = [r for r in csv.DictReader(open(os.path.join(D, 'repeat_epoch_readings_stationary.csv')))
       if r['separated'] == 'True' and r['bad_weight'] == 'False']
NUL = json.load(open(os.path.join(D, 'null_A1.json')))
M = {}


def m(k, v, meaning, src):
    assert k.isalpha() and k.startswith('Ya'), k
    M[k] = dict(value=v, meaning=meaning, source=src)


dr = [abs(float(r['stat_track_drift_Hz_s'])) for r in BLK]
sp = [abs(float(r['stat_track_chan_span'])) for r in BLK]
od = [abs(float(r['old_drift_Hz_s'])) for r in BLK]
osp = [abs(float(r['old_chan_span'])) for r in BLK]
src = 'repeat_epoch_readings_stationary.csv (separated, weight-sound blocks)'
m('YaNSepBlockRead', '%d' % len(BLK), 'separated weight-sound repeat-block readings of the 27 tested crossings', src)
m('YaTrkDriftLo', '%.0f' % min(dr), 'smallest |drift| of the stationary track at the telescope over a repeat block (Hz/s)', src)
m('YaTrkDriftHi', '%.0f' % max(dr), 'largest |drift| of the stationary track at the telescope (Hz/s; Earth orbit+rotation)', src)
m('YaTrkSpanMax', '%.1f' % max(sp), 'largest movement of the stationary track over one repeat block (channels)', src)
m('YaTrkNOneChan', '%d' % sum(1 for r in BLK if r['n_chan_visited'] == '1'), 'repeat blocks whose stationary track stays in one channel', src)
m('YaOldDriftLo', '%.0f' % min(od), 'smallest |drift| of the v4.36 (discovery-drift) repeat track (Hz/s)', src)
m('YaOldDriftHi', '%.0f' % max(od), 'largest |drift| of the v4.36 repeat track (Hz/s)', src)
m('YaOldSpanLo', '%.1f' % min(osp), 'smallest channel span of the v4.36 repeat track over a block', src)
m('YaOldSpanHi', '%.1f' % max(osp), 'largest channel span of the v4.36 repeat track over a block', src)
m('YaOldSpanMed', '%.0f' % sorted(osp)[len(osp) // 2], 'median channel span of the v4.36 repeat track over a block', src)
s = 'summary_A1.json'
n, o = SUM['new'], SUM['old']
m('YaOldTMax', '%.2f' % o['T_max_block'], 'largest single-block reading along the discovery drift (= v4.36 \\RcTMatched)', s)
m('YaOldTRepMax', '%+.2f' % o['T_rep_max'], 'largest combined reading along the discovery drift (= v4.36 \\RcTRepMax)', s)
m('YaNewTMax', '%.2f' % n['T_max_block'], 'largest single-block reading on the stationary track (chain \\RcTMatched after rerun)', s)
m('YaNewTRepMax', '%+.2f' % n['T_rep_max'], 'largest combined reading on the stationary track (chain \\RcTRepMax)', s)
m('YaNFracBelow', '%d' % n['n_f5_below1'], 'tested crossings bounded below the discovery amplitude, stationary track (chain \\RcNFracBelow)', s)
m('YaFracMed', '%.2f' % n['median_f5'], 'median bound (T_rep+5)/T_pers, stationary track (chain \\RcFracMed)', s)
m('YaNPowerLoCalc', '%d' % n['n_ptrig_below90'], 'tested crossings with calculated power < 0.9 at 5S/T* (chain \\RcNPowerLoTrig)', s)
m('YaMidFracMed', '%.2f' % SUM['mid']['median_f5'], 'median bound with f_stel at the discovery mid-time (check a)', s)
m('YaMidNBelow', '%d' % SUM['mid']['n_f5_below1'], 'crossings bounded below S with f_stel at the discovery mid-time (check a)', s)
m('YaMidTRepMax', '%+.2f' % SUM['mid']['T_rep_max'], 'largest combined reading, check a', s)
m('YaSweptTMax', '%.2f' % SUM['swept']['maxabs_T_rep'], 'largest |combined reading| over every stellar-frame frequency the discovery track swept (check b)', s)
m('YaSweptNTrig', '%d' % SUM['swept']['n_reach_trig'], 'crossings reaching the trigger anywhere in the swept range (check b)', s)
m('YaSweptNBelow', '%d' % SUM['swept']['n_swept_f5_below1'], 'crossings still bounded below S at the worst swept stellar-frame frequency (check b)', s)
v = SUM['61Vir']
m('YaSxTPers', '%.2f' % v['new_T_pers'], '61 Vir T_pers, stationary (Table 6; chain \\RcSxTPers)', s)
m('YaSxTRep', '%+.2f' % v['new_T_rep'], '61 Vir T_rep, stationary (Table 6)', s)
m('YaSxFive', '%.2f' % v['new_f5'], '61 Vir bound (T_rep+5)/T_pers, stationary (\\RcSxSepClause/\\RcSxFive)', s)
m('YaSxOldTRep', '%+.2f' % v['old_T_rep'], '61 Vir T_rep along the discovery drift (v4.36 Table 6)', s)
m('YaSxOldFive', '%.2f' % v['old_f5'], '61 Vir bound along the discovery drift (v4.36: 0.06)', s)
m('YaSxMidFive', '%.2f' % v['mid_f5'], '61 Vir bound, f_stel at discovery mid-time (check a)', s)
m('YaSxSweptFive', '%.2f' % v['swept_max_f5'], '61 Vir weakest bound over the swept stellar-frame range (check b)', s)
m('YaSxTrkDriftLo', '%.0f' % abs(v['stat_track_drift_Hz_s_hi']), '61 Vir: smallest |stationary-track drift| in its separated blocks (Hz/s)', s)
m('YaSxTrkDriftHi', '%.0f' % abs(v['stat_track_drift_Hz_s_lo']), '61 Vir: largest |stationary-track drift| (Hz/s)', s)
m('YaSxOldSpan', '%.0f' % v['old_track_chan_span_maxabs'], '61 Vir: channels the v4.36 repeat track crossed in one block', s)
for e, w in (('A', 'First'), ('B', 'Second')):
    x = HD[e]['stationary']
    m('YaHD' + w + 'Frac', '%.2f' % x['f5'], 'HD 14055 follow-up bound, event %s, stationary (v4.36 \\TwHDFrac%s)' % (e, w), 'hd14055_followup_stationary.json')
    a = round(x['abar_mJy'], 1)
    m('YaHD' + w + 'Rep', '$%s\\pm%.1f$' % (('%.1f' % a).replace('-', '\\ensuremath{-}') if a != 0 else '0.0', x['sbar_mJy']),
      'HD 14055 follow-up reading (mJy), event %s, stationary' % e, 'hd14055_followup_stationary.json')
m('YaHoRecTRep', '%+.2f' % LH['holdout']['H01']['new_sep']['T_rep'], 'hold-out recurring line (HD 285968 CO(2-1)) T_rep on the stationary cell (v4.36 \\HoRecTRep +8.47)', 'lines_holdout_stationary.json')
L = LH['lines']
m('YaLinesNRecOld', '%d' % sum(1 for c in L.values() if c['old_sep'] and c['old_sep']['T_rep'] >= 5), 'line crossings (r20 lines chain, 15) whose combined separated reading reaches 5, discovery drift', 'lines_holdout_stationary.json')
m('YaLinesNRecNew', '%d' % sum(1 for c in L.values() if c['new_sep'] and c['new_sep']['T_rep'] >= 5), 'same on the stationary cell', 'lines_holdout_stationary.json')
m('YaLinesNBlockOld', '%d' % sum(1 for c in L.values() if c['old_sep'] and c['old_sep']['T_max_block'] >= 5), 'line crossings with a single separated block >= 5, discovery drift', 'lines_holdout_stationary.json')
m('YaLinesNBlockNew', '%d' % sum(1 for c in L.values() if c['new_sep'] and c['new_sep']['T_max_block'] >= 5), 'same on the stationary cell', 'lines_holdout_stationary.json')
m('YaNullN', '%d' % NUL['n'], 'single-cell repeat readings in the null sample (recurnull rule), stationary', 'null_A1.json')
m('YaNullMean', '%+.3f' % NUL['mean'], 'their mean (v4.36 \\NuNullMean -0.010)', 'null_A1.json')
m('YaNullSd', '%.3f' % NUL['sd'], 'their standard deviation (v4.36 \\NuNullSd 1.023)', 'null_A1.json')
if INJ:
    P = INJ['pooled_by_level']
    for x, w in (('x5', 'Five'), ('x6', 'Six'), ('x8', 'Eight'), ('x3', 'Three')):
        if x in P:
            m('YaInjRecPooled' + w, '%.2f' % P[x]['rec_stat'], 'stationary tones at A = %s sigmabar: recovered fraction, stationary reader' % x[1:], 'inj_analysis_A1.json')
            m('YaInjPredPooled' + w, '%.2f' % P[x]['pred'], 'same: predicted Phi(A/sigmabar-5)', 'inj_analysis_A1.json')
            m('YaInjOldRecPooled' + w, '%.2f' % P[x]['rec_frozen'], 'same tones read along the discovery drift (v4.36 reader): recovered fraction', 'inj_analysis_A1.json')
    m('YaInjN', '%d' % sum(v['n'] for v in P.values()), 'injected stationary-tone realisations on the A/sigmabar grid', 'inj_analysis_A1.json')
    m('YaInjResidSd', '%.2f' % (sum(v['resid_sd'] * v['n'] for v in P.values()) / sum(v['n'] for v in P.values())),
      'scatter of the stationary reading about its expectation (should be ~1)', 'inj_analysis_A1.json')
    sx = INJ['per_crossing'].get('U02', {}).get('levels', {})
    if 'S5T' in sx:
        m('YaSxMeasTrig', '%.2f' % sx['S5T']['rec_stat'], '61 Vir: measured recovery of stationary tones at 5S/T* (replaces \\HjMeasSx 1.00)', 'inj_analysis_A1.json')
        m('YaSxOldMeasTrig', '%.2f' % sx['S5T']['rec_frozen'], '61 Vir: same tones, discovery-drift reader', 'inj_analysis_A1.json')
    m('YaNPowerLoMeas', '%d' % INJ['unattr_S5T']['n_meas_below90'], 'tested crossings with measured stationary-tone recovery < 0.9 at 5S/T* (replaces \\HjNPowerLo 6)', 'inj_analysis_A1.json')
    m('YaNPowerLoMeasOld', '%d' % INJ['unattr_S5T']['n_frozen_below90'], 'same, if read along the discovery drift', 'inj_analysis_A1.json')
json.dump(M, open(os.path.join(D, 'macros_A1.json'), 'w'), indent=1)
for k, v in M.items():
    print('%-22s %-14s %s' % (k, v['value'], v['meaning']))
