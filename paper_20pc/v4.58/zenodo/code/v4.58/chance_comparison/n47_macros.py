def _thou(n):
    return '{:,}'.format(int(n)).replace(',', '\\,')


def _pct(x):
    return '%.0f' % (100 * x)


def _r2(x):
    """two significant figures for small expectations, one decimal above 1"""
    return '%.2f' % x if x < 1 else '%.1f' % x


s, f = REC['N1']['pre'], REC['N1']['full']
# ---- N1 the strong peaks (T >= 5.5)
m('GnTailObs', '%d' % s['obs'], 'strong peaks: per-window largest feature at T >= 5.5 away from the short list, found')
m('GnTailFullObs', '%d' % f['obs'], '... of which away from the full list as well')
for nm, r in (('', s), ('Full', f)):
    m('GnTail%sExp' % nm, f1(r['B']['exp']), 'expected from noise at T >= 5.5 (%s list): adopted estimate corrected by its simulated accuracy' % ('short' if not nm else 'full'))
    m('GnTail%sExpLo' % nm, f1(r['B']['lo']), '... 95 % range from resampling the EBs, lower')
    m('GnTail%sExpHi' % nm, f1(r['B']['hi']), '... upper')
    m('GnTail%sExpA' % nm, f1(r['A']['exp']), '... with the noise from all off-star positions, corrected by its simulated factor')
    m('GnTail%sExpLine' % nm, f1(r['L']['exp']), '... line shares taken at T = 5 instead of at T = 5.5, line-filled windows left out')
    m('GnTail%sPB' % nm, p1(r['B']['p_avg']), '... P (adopted, corrected), one significant figure')
    m('GnTail%sPA' % nm, p1(r['A']['p_avg']), '... P (all positions, corrected), one significant figure')
    m('GnTail%sPLine' % nm, p1(r['L']['p_avg']), '... P (line shares at T = 5), one significant figure')
    _ps = [r['B']['p_avg'], r['A']['p_avg'], r['L']['p_avg']]
    m('GnTail%sPLow' % nm, p1(min(_ps)), '... smallest of the three P (one significant figure): lower end of the quoted range')
    m('GnTail%sPHigh' % nm, p1(max(_ps)), '... largest of the three P: upper end of the quoted range')
    m('GnTail%sPFixed' % nm, pfm(r['p_fixed_poisson']), '(report only) fixed-mean Poisson tail at the Table 3 mean')
    m('GnTail%sPExact' % nm, pfm(r['p_pb_fixed']), '(report only) exact Poisson-binomial tail from the per-window probabilities, same mean')
    m('GnTail%sPAvg' % nm, pfm(r['p_table']), '(report only) v4.46 Table 3 value: Poisson tail averaged over the EB-resampled means')
m('GnLineWin', '%d' % s['L']['n_tail'], 'line-filled windows (2 % of off-star maxima above the loudest T on lines) left out of the line-share sensitivity')
c = s['copies']
m('GnCopiesK', _thou(c['K']), 'noise-only copies of the survey with at least seven strong peaks')
m('GnCopiesN', _thou(c['N']), '... copies in all (512 position sets x 20 line draws)')
m('GnCopiesDistinct', '%d' % c['distinct'], '... distinct off-star position sets behind them')
m('GnCopiesIndep', '%.0f' % c['n_indep'], 'effective number of independent copies (median independent positions of a 7 m window)')
m('GnCopiesBound', '%.2f' % c['bound'], 'smallest chance the copies can resolve: 1 - 0.05^(1/N_indep)')
m('GnCopiesMean', f1(REC['N3']['offstar']['mean']), 'off-star positions treated as stars: mean number of strong peaks per copy')
m('GnCopiesNinetyNine', '%.0f' % REC['N3']['offstar']['q'][2], '... 99th percentile of that number')
m('GnCopiesMax', '%d' % REC['N3']['offstar']['max'], '... largest number in any copy')
# counts against threshold
for L_, th in (('A', 5.0), ('B', 5.25), ('C', 5.5), ('D', 5.75)):
    r = [x for x in REC['counts_vs_threshold'] if x['threshold'] == th and x['list'] == 'short'][0]
    m('GnThr%sObs' % L_, '%d' % r['found'], 'found at T >= %.2f (per-window largest, away from the short list)' % th)
    m('GnThr%sExp' % L_, _r2(r['exp_B']), '... expected (adopted estimate, corrected)')
    m('GnThr%sExpLo' % L_, _r2(r['exp_B_lo']), '... 95 % EB-resampling range, lower')
    m('GnThr%sExpHi' % L_, _r2(r['exp_B_hi']), '... upper')
    m('GnThr%sP' % L_, pfm(r['P_B']) if th != 5.5 else p1(r['P_B']), '... P (Poisson averaged over the resampled expectation; 5.5 to one significant figure)')
# ---- main count, one noise estimate (AS-W2)
r = [x for x in REC['counts_vs_threshold'] if x['threshold'] == 5.0 and x['list'] == 'short'][0]
m('GnMainExpA', f1(r['exp_A']), 'main count: expected with the noise from all off-star positions, corrected (the one alternative sentence)')
m('GnMainPA', pfm(r['P_A']), '... its P')
# ---- N2 eight counting probabilities (deposit; row removed from the paper)
e8 = REC['N2']['smallest']
m('GnEightP', pfm(e8['P']), 'smallest of the eight counting probabilities (every feature, full list) -- deposit only')
m('GnEightFound', '%d' % e8['found'], '... its count')
m('GnEightExp', f1(e8['expected']), '... its expectation')
m('GnEightFrac', pfm(REC['N2']['family']['frac_le']), '... share of noise-only copies whose smallest P is as small -- deposit only')
# ---- N3 controls
cs = REC['N3']['comparison']
m('GnCsWin', '%d' % cs['n_windows'], 'distant comparison stars: fine-channel windows (all 12 m)')
m('GnCsObs', '%d' % cs['rows']['5.00']['found'], '... per-window largest feature at T >= 5 away from the short list, found')
m('GnCsExp', f1(cs['rows']['5.00']['exp']), '... expected (all off-star positions, corrected by the simulated factor)')
m('GnCsP', pfm(cs['rows']['5.00']['P_le']), '... P of so few or fewer')
m('GnCsTailObs', '%d' % cs['rows']['5.50']['found'], '... at T >= 5.5, found')
m('GnCsTailExp', f1(cs['rows']['5.50']['exp']), '... at T >= 5.5, expected')
cp_ = REC['N3']['comparison_power']
m('GnCsTailIf', f1(cp_['exp_if_star_tail']), '... expected at T >= 5.5 if star positions had tails heavy enough to make the excess')
m('GnCsTailIfP', p1(cp_['P0']), '... chance of finding none in that case')
c3, c5 = REC['N3']['cont_3'], REC['N3']['cont_5']
m('GnContWinPct', _pct(c3['frac_win']), 'per cent of windows with continuum detected at the star (>= 3 sigma)')
m('GnContExpPct', _pct(c3['frac_exp']), '... per cent of the T >= 5.5 noise expectation in them')
m('GnContPeaks', '%d' % c3['k'], '... strong peaks in them (of the seven)')
m('GnContFiveWinPct', _pct(c5['frac_win']), '... >= 5 sigma: per cent of windows')
m('GnContFivePeaks', '%d' % c5['k'], '... >= 5 sigma: strong peaks in them')
cb = {x['bin']: x for x in REC['N3']['cont_bins']}
m('GnContStrongWin', '%d' % cb['>10']['n_windows'], 'windows with continuum S/N > 10 at the star')
m('GnContStrongObs', '%d' % cb['>10']['found_5.0'], '... features at T >= 5 found there')
m('GnContStrongExp', f1(cb['>10']['exp_5.0']), '... expected')
m('GnContStrongTailObs', '%d' % cb['>10']['found_5.5'], '... strong peaks there')
m('GnContStrongTailExp', '%.2f' % cb['>10']['exp_5.5'], '... expected')
m('GnContNoneTailObs', '%d' % cb['none']['found_5.5'], 'strong peaks in windows without detected continuum')
m('GnContNoneTailExp', f1(cb['none']['exp_5.5']), '... expected')
m('GnContWeakTailObs', '%d' % cb['3-10']['found_5.5'], 'strong peaks in windows with continuum S/N 3-10')
m('GnContWeakTailExp', f1(cb['3-10']['exp_5.5']), '... expected')
# ---- N4 off-star geometry
g7, g12 = REC['N4']['geom_7m'], REC['N4']['geom_12m']
m('GnInnerSev', '%.0f' % g7['rmin_beams_min'], '7 m: off-star positions start at this many synthesised beams from the star (every window with per-position data)')
m('GnOuterSev', '%.0f' % g7['rmax_beams_med'], '7 m: outer radius, median, synthesised beams')
m('GnInnerSevAs', '%.0f' % g7['rmin_as_med'], '7 m: inner radius, median, arcsec')
m('GnOuterSevAs', '%.0f' % g7['rmax_as_med'], '7 m: outer radius, median, arcsec')
m('GnInnerTwl', '%.0f' % g12['rmin_beams_min'], '12 m: inner radius, at least, synthesised beams')
m('GnOuterTwl', '%.0f' % g12['rmax_beams_med'], '12 m: outer radius, median, beams')
m('GnGeoSev', '%d' % g7['n'], '7 m windows with per-position data')
m('GnSevWin', '%d' % g7['n_all'], '7 m windows in the comparison')
m('GnNoGeo', '%d' % REC['N4']['nogeo_7m']['n'], '7 m windows without per-position data (older placement 3.8-21 arcsec)')
m('GnNoGeoTailExp', f1(REC['N4']['nogeo_out_5.5']['exp']), 'T >= 5.5 expected with those windows left out (none of the features lies in them)')
m('GnNoGeoMainExp', f1(REC['N4']['nogeo_out_5.0']['exp']), 'T >= 5 expected with those windows left out')
# ---- N5 the 86 windows
n5 = REC['N5']
m('GnScaledN', '%d' % n5['n_scaled'], '12 m windows where the leave-out rate is the all-positions rate x the measured factor')
m('GnMeasTwlN', '%d' % n5['n_meas12'], '12 m windows where it was measured')
m('GnScaledObs', '%d' % n5['scaled_5.0']['found'], 'features at T >= 5 (main count) in the scaled windows')
m('GnScaledExp', f1(n5['scaled_5.0']['exp']), '... expected')
m('GnScaledTailObs', '%d' % n5['scaled_5.5']['found'], 'strong peaks in the scaled windows')
m('GnScaledTailExp', '%.1f' % n5['scaled_5.5']['exp'], '... expected')
m('GnScaledTailStar', ', '.join(n5['peaks_in_scaled']) or 'none', '... which')
m('GnScaledFactor', '%.2f' % n5['rho']['12m|point'], 'the measured 12 m factor')
_s = {round(x['factor'], 2): x for x in n5['sensitivity']}
m('GnScaledTailExpOne', '%.1f' % _s[1.0]['exp_5.5'], 'T >= 5.5 expected with factor 1.00')
m('GnScaledTailExpHi', '%.1f' % _s[1.2]['exp_5.5'], 'T >= 5.5 expected with factor 1.20')
m('GnScaledMainExpOne', f1(_s[1.0]['exp_5.0']), 'T >= 5 expected with factor 1.00')
m('GnScaledMainExpHi', f1(_s[1.2]['exp_5.0']), 'T >= 5 expected with factor 1.20')
