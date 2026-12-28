# r57-L stage M: macros \Zs (run 5740) from stages S and T (+ record exports for the non-credited repeat windows). Exec'd by l_r57.py.
import json, os
import numpy as np
import pandas as pd

CH57 = '<work>/SETI/r56build/i56/chain'
HO = json.load(open(os.path.join(CH57, 'holdout_export_v381.json')))['rows']
EX = json.load(open(os.path.join(CH57, 'export_extension.json')))['rows']
rc = [r for r in HO + EX if r['res'].startswith('coarse')]
rf = [r for r in HO + EX if r['res'].startswith('fine')]
CREDEB = {v['eb'] for v in CRED.values()}
J57['repeat_coarse'] = dict(n_rows=len(rc), n_ebs=len({r['eb'] for r in rc}), star_max=max(r['star_snr'] for r in rc),
                            n_in_credited_ebs=sum(r['eb'] in CREDEB and any(v['eb'] == r['eb'] and v['cls'] == 'statistical coarse' for v in CRED.values()) for r in rc))
ck('SCOV: no coarse window of the other observations is credited (EB join)', not any(v['cls'] == 'statistical coarse' and v['eb'] in {r['eb'] for r in rc} for v in CRED.values()))
OW = pd.read_csv('<work>/SETI/review_r50/results/X/otherwin_windows_r50.csv')
nlim = int((OW.rclass == 'limit').sum()); nnr = int((OW.rclass == 'no_response').sum()); nmir = int((OW.rclass == 'mirrored').sum())
ck('SCOV: Table 1 other-observation fine windows read at the star = limit + no_response = 119', nlim + nnr == 119, '%d + %d' % (nlim, nnr))
nrep = J57['scov_universe']['by_class']['repeat fine']['n']
ck('SCOV: credited repeat fine = 81 Table 1 windows with a limit + 4 eps Eri withheld', nrep == nlim + 4, '%d vs %d + 4' % (nrep, nlim))
SJ_ = J57['scov_join']; SCH = J57['scov_channels']
ncred = sum(d['credited_channels'] for d in SCH.values()); nsrch = sum(d['searched'] for d in SCH.values())
verdict = ('COMPLETE' if ncred == nsrch and all(d['n_win_ge6'] == 0 and d['product_missing'] == 0 and d['not_full_window'] == 0 for d in SJ_.values())
           and SJ_['repeat fine']['missing_GHz'] == 0 else 'GAPS')
J57['scov_verdict'] = verdict
ck('SCOV verdict COMPLETE (C57-SCOV)', verdict == 'COMPLETE', verdict)
m('ZsCredWin', '{:,}'.format(sum(d['n_windows'] for d in SJ_.values())), 'windows credited with coverage or limits (all classes), each with its own stored star search', 'L57-S1/S2')
m('ZsCredWinFine', SJ_['statistical fine']['n_windows'], 'credited fine-channel windows compared with blank sky', 'L57-S1')
m('ZsCredWinLine', SJ_['line-dominated']['n_windows'], 'credited line-dominated fine windows', 'L57-S1')
m('ZsCredWinOther', nrep, 'credited fine windows of other observations (81 of Table 1 + 4 eps Eri held back)', 'L57-S1')
m('ZsCredWinOtherTabOne', nlim, 'of Table 1 second-row fine windows, those that add limits and coverage', 'r50 X otherwin + L57-S1')
m('ZsOtherNoResp', nnr, 'Table 1 second-row fine windows read at the star whose response cannot be computed: searched, add nothing', 'r50 X otherwin')
m('ZsCredWinCoarse', '{:,}'.format(SJ_['statistical coarse']['n_windows']), 'credited coarse-channel windows', 'L57-S1')
m('ZsCredOtherCoarse', 0, 'coarse windows of other observations credited (none)', 'L57-S1 EB join')
m('ZsOtherCoarseMaxT', '%.1f' % J57['repeat_coarse']['star_max'], 'largest star value in the coarse windows of the other observations (record exports)', 'holdout/extension exports')
m('ZsCredChan', '{:,}'.format(ncred), 'credited unmasked channels (fine, line-dominated, coarse) checked', 'L57-S2 channel join')
m('ZsCredChanPct', '%.0f' % (100.0 * nsrch / ncred), 'per cent of them carrying a star-search value', 'L57-S2 channel join')
m('ZsCredMaxTFine', '%.2f' % SJ_['statistical fine']['T_max'], 'largest unmasked star T, credited fine windows', 'scov_windows_L57.csv')
m('ZsCredMaxTOther', '%.2f' % SJ_['repeat fine']['T_max'], 'same, credited windows of other observations', 'scov_windows_L57.csv')
m('ZsCredMaxTLine', '%.2f' % SJ_['line-dominated']['T_max'], 'same, line-dominated windows', 'scov_windows_L57.csv')
m('ZsCredMaxTCoarse', '%.1f' % SJ_['statistical coarse']['T_max'], 'same, credited coarse windows', 'scov_windows_L57.csv')
m('ZsCredNGeSix', sum(d['n_win_ge6'] for d in SJ_.values()), 'credited windows with an unmasked star value T >= 6', 'scov_windows_L57.csv')
T5 = J57['t55']
m('ZsTFiveFiveMed', '%.2f' % T5['median'], 'median over the 60 fine systems of limit(T=5.5)/limit(T=6), best window', 'L57-T1')
m('ZsTFiveFiveLo', '%.2f' % T5['p5'], '5th percentile', 'L57-T1')
m('ZsTFiveFiveHi', '%.2f' % T5['p95'], '95th percentile', 'L57-T1')
m('ZsTFiveFivePct', '%.0f' % (100 * (1 - T5['median'])), 'limits at T=5.5 are lower by this many per cent (median)', 'L57-T1')
m('ZsTFiveFiveEpsEri', '%.2f' % T5['eps_eri'], 'eps Eri limit(T=5.5)/limit(T=6)', 'L57-T1')
tr = TK['TRAPPIST-1']
m('ZsTrappistUl', '%.1f' % (tr['ul_nom'] / 1e14), 'TRAPPIST-1 best (fine) limit in 1e14 W, record rule before any r57 AVG change', 'record best window')
m('ZsTrappistUlRound', '%.0f' % (tr['ul_nom'] / 1e14), 'same, one figure (CG-6 sentence)', 'record best window')
trw = [v for v in CRED.values() if v['system'] == 'TRAPPIST-1']
cov230 = sum(any(a <= 230000 <= b for a, b in v['bins']) for v in trw)
J57['trappist'] = dict(key=tr['key'], ul=tr['ul_nom'], windows=len(trw), windows_covering_230GHz=cov230)
m('ZsTrappistFreq', '347', 'TRAPPIST-1 limit window (fine, Band 7, 345.6-347.3 GHz unmasked span) in GHz, rounded', 'credited bins')
m('ZsTrappistNWinTwoThirty', cov230, 'TRAPPIST-1 credited windows covering 230.0 GHz', 'credited bins')
