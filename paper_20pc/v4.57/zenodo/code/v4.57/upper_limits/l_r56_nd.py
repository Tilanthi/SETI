# r56-L NEAREST (CL-3.1, rule L56-N) and DRIFT1MIN (CL-1.3, rule L56-D), plus all \Yl macros. Exec'd by l_r56.py (same namespace).
import json, math, os, re
import numpy as np
import pandas as pd

V455 = '<work>/SETI/r55build/push_v455'          # pushed v4.55 tables (READ-ONLY): the limits as printed
ARECIBO = 2e13                                          # paper's Arecibo planetary-radar EIRP (record KlAreciboEirp, Sheikh et al. 2025)


def clean(name):
    name = re.sub(r'\$\^\{[^}]*\}\$', '', name)
    name = name.replace('$', '').replace('~', ' ')
    for a, b in (('\\epsilon', 'ε'), ('\\tau', 'τ'), ('\\alpha', 'α'), ('\\gamma', 'γ'), ('\\chi^1', 'χ1'), ('\\beta', 'β'), ('\\eta', 'η')):
        name = name.replace(a, b)
    name = re.sub(r'\\[a-zA-Z]+\s*', '', name).replace('{', '').replace('}', '').replace('^', '')
    return ' '.join(name.split())


def sci_tex(s):
    s = s.strip().strip('$')
    m_ = re.fullmatch(r'([0-9.]+)\\times10\^\{(-?\d+)\}', s)
    return float(m_.group(1)) * 10 ** int(m_.group(2)) if m_ else float(s)


LIM = []
for fn, unit_, iul, tab in (('tab_persys_v55w_a.tex', 1e14, 12, 'Table 5'), ('tab_persys_v55w_b.tex', 1e14, 12, 'Table 5'),
                            ('tab_coarse_v55w.tex', None, 9, 'Table 6'), ('tab_nearby_v55w.tex', 1e13, 5, 'Table 7')):
    for line in open(os.path.join(V455, fn)):
        if '&' not in line or line.strip().startswith(('Star', 'System', '&')):
            continue
        c = [x.strip() for x in line.split('\\\\')[0].split('&')]
        try:
            d = float(c[1]); u = sci_tex(c[iul]) * (unit_ or 1.0)
        except (ValueError, IndexError):
            continue
        LIM.append(dict(name=clean(c[0]), raw=c[0], d_pc=d, ul_W=u, table=tab))
LD = pd.DataFrame(LIM)
LD['name'] = LD['name'].replace({'Proxima Centauri': 'Proxima Cen'})      # same star, two table spellings
best = LD.sort_values('ul_W').groupby('name', as_index=False).first()
best['ratio_arecibo'] = best['ul_W'] / ARECIBO


def fmt_ratio(x):
    return ('%.2g' % x) if x < 3 else ('%.0f' % float('%.1g' % x))


best['ratio_printed'] = [fmt_ratio(x) for x in best['ratio_arecibo']]
best['ratio_2sf'] = ['%.2g' % x for x in best['ratio_arecibo']]          # POSTHOC information column (two significant figures)
near = best[best.d_pc <= 5.0].sort_values('d_pc')
stat = LD[LD.table == 'Table 5'].sort_values('d_pc').drop_duplicates('name').head(6)
NT = pd.concat([near.assign(group='within 5 pc'),
                best[best.name.isin(stat.name) & (best.d_pc > 5.0)].assign(group='six nearest fine-channel systems')])
NT.to_csv(os.path.join(OUT56, 'nearest_L56.csv'), index=False)
print(NT[['name', 'd_pc', 'ul_W', 'table', 'ratio_arecibo', 'ratio_printed', 'ratio_2sf', 'group']].to_string(), flush=True)
J56['nearest'] = NT.to_dict('records')


def r_of(sub):
    rr = best[best.name.str.contains(sub, regex=False)]
    assert len(rr) == 1, (sub, rr.name.tolist())
    return float(rr.ratio_arecibo.iloc[0])


R_aA, R_aB, R_ee = r_of('Cen A'), r_of('Cen B'), r_of('ε')
R_tc = float(best[best.name.str.contains('Cet') & (best.d_pc < 4)].ratio_arecibo.iloc[0])
R_px = r_of('Proxima Cen')
R_bn = r_of("Barnard")
R_wf = float(best[best.name == 'Wolf 359'].ratio_arecibo.iloc[0])
R_ly = r_of("Luyten")
ck('L56-N α Cen A and B below Arecibo, ε Eri about twice', R_aA < 1 and R_aB < 1 and 1.5 <= R_ee < 2.5, '%.2f %.2f %.2f' % (R_aA, R_aB, R_ee))
nbelow = int((near.ratio_arecibo < 1).sum())
J56['nearest_n_within5'] = int(len(near)); J56['nearest_n_below_arecibo'] = nbelow

# ---------------------------------------------------------------- DRIFT1MIN
DM = json.load(open(os.path.join(OUT56, 'hyd56', 'drift1min_r56.json')))
DMR = pd.DataFrame([dict(key=k, **v) for k, v in DM.items()])
DMR.to_csv(os.path.join(OUT56, 'drift1min_L56.csv'), index=False)
sec = DMR[~DMR.key.str.startswith('T5|')]
acen = DMR[DMR.key.str.contains('A002_X85dcf7_X69d') & DMR.key.str.contains('spw0')]
print(sec[['key', 'on_source_s', 'span_s', 'n_scans', 'shift_over_chan']].to_string(), flush=True)
print(acen[['key', 'nu_GHz', 'on_source_s', 'span_s', 'shift_over_chan']].to_string(), flush=True)
ck('L56-D the three "about a minute" systems: 50 integrations, ~5 min on source, shift > 10 channels',
   (sec.n_int == 50).all() and (sec.on_source_s.between(290, 310)).all() and (sec.shift_over_chan > 10).all())
ck('L56-D α Cen Band 3 limit window: largest drift moves the carrier < 1 channel', (acen.shift_over_chan < 1).all())
J56['drift1min'] = dict(sec=sec.to_dict('records'), acen=acen.to_dict('records'))

# ---------------------------------------------------------------- macros (letters only, prefix Yl)
WORDS = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve']
E_ = J56['freq_effect']
CT_ = {(r['windows'], r['cls']): r for r in J56['freq_classes']}
HOJ_ = J56['freq_heldout']
m56('YlFreqVerdict', J56['freq_verdict'].lower(), 'FREQCHK verdict by rule C56-FREQ (not for the paper text)', 'l_r56_freq.py')
m56('YlFreqNWin', str(len(SELROWS)), 'windows checked (together >= 90 per cent of the Band 6 coverage of either sample)', 'L56-F1')
m56('YlFreqNWinFine', str(RANK['fine60']['n_selected']), 'windows giving >= 90 per cent of the fine-channel Band 6 coverage', 'L56-F1')
m56('YlFreqNWinAll', str(RANK['all83']['n_selected']), 'windows giving >= 90 per cent of the all-systems Band 6 coverage', 'L56-F1')
m56('YlFreqNInj', '{:,}'.format(J56['freq_n_near']), 'record injections within a factor 2 (some x4) of 1e15 W in those windows', 'L56-F2')
m56('YlFreqObstructedPct', '%.0f' % (100 * (CT_[('all', 'FLAG')]['N'] + CT_[('all', 'EDGE')]['N']) / CT_[('all', 'ALL')]['N']),
    'per cent of those injections whose track leaves the window or crosses >= 10 per cent flagged/line channels', 'L56-F3')
m56('YlFreqRatioU', '%.3f' % CT_[('all', 'U')]['ratio'], 'recovered / predicted, unobstructed tracks', 'L56-F3')
m56('YlFreqRatioFlag', '%.2f' % CT_[('all', 'FLAG')]['ratio'], 'recovered / predicted, tracks crossing flagged or line channels', 'L56-F3')
m56('YlFreqRatioEdge', '%.2f' % CT_[('all', 'EDGE')]['ratio'], 'recovered / predicted, tracks leaving the window', 'L56-F3')
m56('YlFreqHeldRatioFine', '%.3f' % HOJ_['fine60/won']['ratio'], 'held-out recovered / predicted in selected bins, fine-channel sample', 'L56-F4')
m56('YlFreqHeldRatioAll', '%.3f' % HOJ_['all83/won']['ratio'], 'held-out recovered / predicted in selected bins, all systems', 'L56-F4')
m56('YlFreqFineExpCal', '%.2f' % E_['fine60']['lam6_cal'], 'fine-channel Band 6 expectation after calibration (v4.55 0.55)', 'L56-F5')
m56('YlFreqFineNonePctCal', '%.0f' % (100 * E_['fine60']['P6_cal']), 'fine-channel chance of none after calibration, per cent (v4.55 57)', 'L56-F5')
m56('YlFreqAllExpCal', '%.1f' % E_['all83']['lam6_cal'], 'all-systems Band 6 expectation after calibration (v4.55 2.0)', 'L56-F5')
m56('YlFreqAllNonePctCal', '%.0f' % (100 * E_['all83']['P6_cal']), 'all-systems chance of none after calibration, per cent (v4.55 12)', 'L56-F5')
m56('YlFreqMaxWidthChangePct', '%.1f' % (100 * max(abs(E_[t]['dlam_rel']) for t in E_)), 'largest change of the effective Band 6 width, per cent', 'L56-F5')
m56('YlFreqMaxNoneChange', '%.4f' % max(abs(E_[t]['dP6']) for t in E_), 'largest change of the chance of none (absolute)', 'L56-F5')
m56('YlAreciboEirp', '2\\times10^{13}', 'Arecibo planetary radar EIRP used (W), record value', 'record KlAreciboEirp')
m56('YlAcenAOverArecibo', fmt_ratio(R_aA), 'α Cen A limit / Arecibo EIRP', 'Table 6 (v4.55) / 2e13')
m56('YlAcenBOverArecibo', fmt_ratio(R_aB), 'α Cen B limit / Arecibo EIRP', 'Table 6 (v4.55) / 2e13')
m56('YlEpsEriOverArecibo', fmt_ratio(R_ee), 'ε Eri limit / Arecibo EIRP', 'Table 5 (v4.55) / 2e13')
m56('YlEpsEriOverAreciboWord', 'about twice' if round(R_ee) == 2 else ('about %s times' % WORDS[int(round(R_ee))]), 'ε Eri / Arecibo in words', 'L56-N')
m56('YlProximaOverArecibo', fmt_ratio(R_px), 'Proxima Cen limit / Arecibo EIRP', 'L56-N')
m56('YlBarnardOverArecibo', fmt_ratio(R_bn), "Barnard's Star limit / Arecibo EIRP", 'L56-N')
m56('YlWolfOverArecibo', fmt_ratio(R_wf), 'Wolf 359 limit / Arecibo EIRP', 'L56-N')
m56('YlTauCetOverArecibo', fmt_ratio(R_tc), 'τ Cet limit / Arecibo EIRP', 'L56-N')
m56('YlLuytenOverArecibo', fmt_ratio(R_ly), "Luyten's Star limit / Arecibo EIRP", 'L56-N')
m56('YlNWithinFive', str(len(near)), 'systems with limits within 5 pc', 'L56-N')
m56('YlNWithinFiveBelowArecibo', WORDS[nbelow], 'of them with limits below the Arecibo EIRP (α Cen A, B)', 'L56-N')
s0 = sec.iloc[0]
m56('YlShortOnSourceMin', '%.0f' % (sec.on_source_s.median() / 60), 'on-source time of the three short observations (min)', 'L56-D')
m56('YlShortSpanMin', '%.0f' % (sec.span_s.median() / 60), 'time span of their five scans (min)', 'L56-D')
m56('YlShortNScans', WORDS[int(sec.n_scans.median())], 'number of scans', 'L56-D')
m56('YlShortShiftChan', '%.0f' % sec.shift_over_chan.min(), 'channels crossed by a carrier at the largest searched drift (smallest of the three)', 'L56-D')
m56('YlAcenShiftChan', '%.2f' % acen.shift_over_chan.max(), 'fraction of a 15.6 MHz channel crossed at the largest drift, α Cen Band 3', 'L56-D')
m56('YlAcenOnSourceMin', '%.0f' % (acen.on_source_s.iloc[0] / 60), 'α Cen Band 3 on-source time (min)', 'L56-D')
