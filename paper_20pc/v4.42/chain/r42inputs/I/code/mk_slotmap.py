#!/usr/bin/env python3
"""Writes r42inputs/I/slotmap_r42.json and r42inputs/I/provisional_r42.json (run in the chain root).

slotmap: H slot ID (or the full slot text, which takes precedence) -> LaTeX that replaces the whole \\TODO{...}.
provisional: \\WdProv... -> alias of an existing generated macro, for P1/P2 quantities not yet delivered.
PHASE 2: when P1/P2 deliver, re-point each 'WdProv' entry of SLOT to the producer's macro (\\Pa..., \\Pb..., \\Sq...Coh)
and drop it from PROV; FINAL=1 then fails on any leftover.
"""
import json
import re
import os

S = {}
# ---- integrator (I) --------------------------------------------------------------------------------------------
S['I-01'] = r'\WdPreNTrans'
S['I-02'] = r'\WdPreNSpecies'
S['I-03'] = r'\SqDecHiFrz'
S['I-04'] = r'\SqDecHiTen'
S['I-05'] = r'\WdAtwoNCarr'
S['I-06'] = r'\WdAtwoNPowWord'
S['I-07'] = r'\WdAtwoPowLo'
S['I-08'] = r'\WdAtwoPowHi'
S['I-09'] = r'\WdChanLowMHz'
# ---- P1 (WP-A3 manifest / hand-off): provisional until P1 delivers -----------------------------------------------
S['P1-01'] = r'\WdProvNSysData'
S['P1-02'] = r'\WdProvNSysFine'
S['P1-03'] = r'\WdProvNSysLim'
S['P1-04'] = r'\SqNSys'                      # N of the occurrence model; s1 regenerates it from the hand-off
S['P1-05'] = r'\WdProvNSysNoLim'
S['P1-10'] = r'\WdProvNEbDrop'
S['P1-11'] = r'\WdProvDropWhy'
S['P1-20'] = r'\WdProvDnu'
S['P1-21'] = r'\WdProvNoRep'
S['P1-22'] = r'\WdProvExpH'
S['P1-30'] = r'\SqInjAtStar'                 # s1 counts the injections into the windows read at the star
S['P1-40'] = r'\WdProvCoTMax'
S['P1-41'] = r'\WdProvNoPx'
S['P1-42'] = r'\WdProvPxMax'
S['P1-43'] = r'\WdProvWeightFault'
S['P1-44'] = r'\WdProvNProd'
# ---- P2 (WP-A1/A2/A5): provisional until P2 delivers (s1 --coherence adds the \Sq...Coh macros) ---------------------
S['P2-01'] = r'\WdProvAoneText'
S['P2-02'] = r'\WdProvULMed'
S['P2-03'] = r'\WdProvNLeFifteen'
S['P2-04'] = r'\WdProvNLeSixteen'
S['P2-05'] = r'\WdAroMult'
S['P2-07'] = r'\WdAroMultAdv'
S['P2-10'] = r'\WdProvCohNVal'
S['P2-11'] = r'\WdProvCohNUnv'
S['P2-12'] = r'\WdProvCohULMedVal'
S['P2-13'] = r'\WdProvCohNLeVal'
S['P2-14'] = r'\WdProvULMedAdv'
S['P2-15'] = r'\WdProvNLeFifteenAdv'
S['P2-16'] = r'\WdProvDeep'
S['P2-17: beam-width range for eps Eri, final'] = r'$\WdProvEeWide$--$\WdProvEeNarrow$\,W'
S['P2-20'] = r'\WdProvAtwoText'
S['P2-21'] = r'%'                           # H: "sentence or delete" -- deleted (the A2 result is given in Sec. 3.3)
S['P2-30'] = r'\WdProvBarn'
S['P2-31'] = r'\WdProvWolf'
S['P2-32'] = r'\WdProvProx'
S['P2-33'] = r'\WdProvACenA'
S['P2-34'] = r'\WdProvACenB'
S['P2-35'] = r'\WdProvSirius'
S['P2-36'] = r'\WdProvFom'
S['P2-37'] = r'\WdProvVega'
S['P2-40'] = r'\WdProvAfiveText'
# ---- S1 ----------------------------------------------------------------------------------------------------------
S['S1-10'] = r'\SqFPrimFifteen'
S['S1-11'] = r'\SqFSecFifteen'
S['S1-12'] = r'\SqFPrimSixteen'
S['S1-13: floor for N = P1-04 systems; 0.0688 for N = 42'] = r'\SqFloorFrac'
S['S1-13'] = r'\SqFloor'
S['S1-14: Doppler shift at the lowest frequency'] = r'\WdDopLo'
S['S1-15: at the highest'] = r'\WdDopHi'
S['S1-16'] = r'\SqFBayPrimFifteen'
S['S1-17'] = r'\WdProvFAdv'
S['S1-18'] = r'\WdSixOcc'
S['S1-19'] = r'\WdDopV'
S['S1-20'] = r'\SqBandSearchMed'
S['S1-21'] = r'\KdFqMed'
S['S1-22'] = r'\WdSixMed'
S['S1-23'] = r'\KcBsBiasMedPct'
S['S1-24'] = r'\KbProxEirp'
S['S1-25: smallest and largest band'] = r'\KdBandLo--\KdBandHi\,GHz'
S['S1-26'] = r'$\SqBenchEirpLo$--$\SqBenchEirpHi$\,W'
S['S1-27'] = r'\KcCovULFifteen'
S['S1-30'] = r'\VcCmCarrierLim'
S['S1-31'] = r'\WdCmNLow'
S['S1-32'] = (r'\SqCmNBright{} of the \SqCmNRow{} stars, in \SqCmNBrightSys{} systems, are bright stars without a Gaia '
              r'parallax')
S['S1-33'] = r'$\QgMbRatioMed$'
S['S1-34'] = r'\KcFcGain'
S['S1-40'] = r'\VbThrRatio'
S['S1-41'] = r'\VbRelUncPct'
S['S1-42'] = r'\SqKapTotOne'
S['S1-43'] = r'\SqPeakOne, \SqPeakTwo{} and \SqPeakFour{} for one, two and four channels averaged'
S['S1-44'] = r'\SqKapMargOne'
S['S1-45'] = r'\VbThrRatio'
S['S1-50'] = (r'The archive query returned \SqBlkScope{} EBs, of which \SqBlkNotSearched{} were never searched (the data '
              r'deposit gives the reason for each). The other \SqBlkSearched{} are the \SqBlkTableOne{} EBs of the main '
              r'sample and the additional observations, \SqBlkWithheld{} EBs toward $\epsilon$~Eri in Band~6 kept out of '
              r'every data set, and \SqBlkNoExport{} EBs in which no window produced a spectrum, less \SqBlkOutScope{} '
              r'EBs of those data sets that the query did not return. The control stars and the bright stars come from '
              r'separate queries.')
S['S1-51'] = r'\HeRefNBlk'
S['S1-52'] = (r'$\alpha$~Cen~A lies in \SqACenANBlk{} of them and $\alpha$~Cen~B in \SqACenBNBlk; in the Band~3 EB that '
              r'sets their limits (\KdAcDate) the two stars are \KdAcSep\,arcsec apart, \KdAcSepBeams{} synthesised beams')
S['S1-53'] = r'Sirius~A lies \SqSiriusOffLo--\SqSiriusOffHi\,arcsec from its pointing centre'
S['S1-60'] = (r'\SqCFourSixtyOneVir{} (61~Vir), \SqCFourAuMic{} (AU~Mic), \SqCFourHDSixOne{} (HD~61005) and '
              r'\SqCFourHIPFourNinety{} (HIP~490)')
S['S1-70'] = r'\VcContN'
S['S1-71'] = (r'For the \SqFluxNStar{} main-sample stars the ratios run from \SqFluxLo{} to \SqFluxHi{} (HD~69830), with a '
              r'median of \SqFluxMed; the scatter is larger than their errors allow, by \SqFluxSigPct\,per cent, so we carry '
              r'a flux-scale uncertainty of $\times\SqFluxFacLo$ to $\times\SqFluxFacHi$ in power (Table~\ref{tab:syst}) in '
              r'place of the nominal accuracy')
S['S1-72'] = r'\SqBenchEta'
# ---- S2 ----------------------------------------------------------------------------------------------------------
S['S2-01'] = r'\SrLrgPreObs'
S['S2-02'] = r'\SrLrgPreExp'
S['S2-03'] = r'\SrLrgPreP'
S['S2-07'] = r'\SrFamP'
S['S2-12'] = r'\SrLvQPreTwlObs'
S['S2-13'] = r'\SrLvQPreTwlExp'
S['S2-14'] = r'\SrLvQPreTwlP'
S['S2-20: 43'] = r'\VaPcNFields'
S['S2-21: 45 selected / 43 processed'] = r'\WdPcNSel{} selected (\VaPcNFields{} processed)'
S['S2-22'] = r'\SrPcBelow'
S['S2-23'] = r'\SrPcBelowLo--\SrPcBelowHi'
S['S2-24'] = r'\SrPcAbove'
S['S2-25'] = r'\SrPcAboveLo--\SrPcAboveHi'
S['S2-26'] = r'\SrPcMainPLo'
S['S2-27'] = r'\SrPcMainPHi'
S['S2-28'] = r'\SrLvQPreCombP'
S['S2-29: pooled with the main sample / kept separate'] = r'kept separate'
S['S2-30'] = (r'We keep them separate from the main comparison, because the frozen rules fix its spectral windows as '
              r'those of the main sample read at the star, and no pre-inspection reading exists for them. Under the full '
              r'mask the EBs set aside give \SrAddResObs{} candidates against \SrAddResExp{} expected, and those '
              r'identified later \SrAddLatObs{} against \SrAddLatExp')
S['S2-31'] = r'\SsNSecPre'
S['S2-33'] = r'\QaExp'
S['S2-34'] = r'\SrClPreStarK{} of \SrClPreStarN'
S['S2-35'] = r'\SrClPreUnifP'
S['S2-36'] = r'\SrClPreRateP'
S['S2-40: observed, expected'] = r'\VcCsObs{} against \VcCsExp'
# ---- S3 ----------------------------------------------------------------------------------------------------------
S['S3-01'] = r'\SsStrongT'
S['S3-02'] = r'\SsNCand'
S['S3-03'] = r'\WdNCandIn'
S['S3-04'] = r'\SsNOutFull'
S['S3-05'] = r'\YeSuppNRecurD'
S['S3-06'] = r'%'                            # check done: \ZwSx*/\ZtSxLeaveSec unchanged by the candidate table (S3)
S['S3-07'] = r'\SsNRepTestedMain'
S['S3-08'] = r'\XbcDRepDeepN'
S['S3-09'] = r'\XbcDVisNFit'
S['S3-10'] = r'\XbcDVisNPass'
S['S3-11'] = r'\SsNVisPos'
S['S3-12'] = r'\SsNVisFit'
S['S3-13'] = r'\HeLeadExpWord'
S['S3-20'] = r'\WdProvReproText'
S['S3-21'] = r'\WdProvRegenText'
# ---- Glenn (allowed in the final build: exactly these three macros) ----------------------------------------------
GLENN = {'Glenn: human checks': r'\GlennHumanChecks', 'Glenn: DOI': r'\GlennDOI',
         'Glenn: affiliation of R.~Dey': r'\GlennDeyAffil', "Glenn: R.D.'s affiliation": r'\GlennDeyAffil'}

DERIVED = {'median': r'\WdProvULMed', 'median_adverse': r'\WdProvULMedAdv'}

P = {}
MEAN = {}


def prov(name, alias, meaning):
    P[name] = alias
    MEAN[name] = meaning


prov('WdProvNSysData', r'\NSystems', 'P1-01 systems with suitable archival data (P1 manifest)')
prov('WdProvNSysFine', r'\NSysClassA', 'P1-02 systems with fine-channel windows')
prov('WdProvNSysLim', r'\WbNSysLim', 'P1-03 systems with a valid limit')
prov('WdProvNSysNoLim', r'\XdPsNNoValid', 'P1-05 systems with fine-channel data but no limit')
prov('WdProvNEbDrop', r'\WaReNBlkNotDone', 'P1-10 EBs that could not be processed')
prov('WdProvDropWhy', r'\WaReNBlkTooLarge{} because they were too large for the disk quota, \WaReNBlkTime{} because '
     r'they were not reached in the time available, and \WaReNBlkRelay{} after repeated interruptions of the processing '
     r'host', 'P1-11 reasons')
prov('WdProvDnu', r'\XeDnuAtStar', 'P1-20 GHz covered by fine-channel windows read at the star')
prov('WdProvNoRep', r'\XeNoRepLim', 'P1-21 systems with a limit and no repeat pair')
prov('WdProvExpH', r'\XeExpMedH', 'P1-22 median hours of fine-channel data per system')
prov('WdProvCoTMax', r'\KaCoTMax', 'P1-40 largest T in a low-resolution window read at the star')
prov('WdProvNoPx', r'\QeNWinNoPx', 'P1-41 windows extracted without the annual parallax')
prov('WdProvPxMax', r'\XdPsPxMaxPct', 'P1-42 largest parallax amplitude loss of a limit-setting window')
prov('WdProvWeightFault', r'\XrWeightFaultN', 'P1-43 spectra discarded (weight fault)')
prov('WdProvNProd', r'\StkNProd', 'P1-44 all extracted spectra')
prov('WdProvAoneText', r'The coherence of the limit-setting EBs is measured by WP-A1 (provisional placeholder: no '
     r'measured value is printed yet).', 'P2-01 WP-A1 summary sentence')
prov('WdProvULMed', r'\SqULMed', 'P2-02 nominal median upper limit (final: s1 --coherence)')
prov('WdProvNLeFifteen', r'\SqNLeFifteen', 'P2-03 systems at or below 1e15 W')
prov('WdProvNLeSixteen', r'\SqNLeSixteen', 'P2-04 systems at or below 1e16 W')
prov('WdProvCohNVal', r'none', 'P2-10 systems with measured coherence (placeholder word)')
prov('WdProvCohNUnv', r'\SqNSys', 'P2-11 systems with unverified coherence')
prov('WdProvCohULMedVal', r'\SqULMed', 'P2-12 median limit of the validated subset (placeholder: nominal median)')
prov('WdProvCohNLeVal', r'\SqNLeFifteen', 'P2-13 validated systems at or below 1e15 W (placeholder: nominal count)')
prov('WdProvULMedAdv', r'\SqULMedAdv', 'P2-14 adverse median (freeze rule, every system unverified)')
prov('WdProvNLeFifteenAdv', r'\SqNLeFifteenAdv', 'P2-15 systems at or below 1e15 W, adverse case')
prov('WdProvDeep', r'\VbDeepW', 'P2-16 deepest limit (eps Eri)')
prov('WdProvEeWide', r'\KdEeWideTen', 'P2-17 eps Eri limit, beam 10 per cent wider')
prov('WdProvEeNarrow', r'\KdEeNarrowTen', 'P2-17 eps Eri limit, beam 10 per cent narrower')
prov('WdProvAtwoText', r'The comparison of visibility-domain and spectrum-domain recovery in these configurations is '
     r'pending (provisional placeholder)', 'P2-20 WP-A2 result sentence')
prov('WdProvBarn', r'\KaBarnUL', "P2-30 Barnard's Star low-resolution UL")
prov('WdProvWolf', r'\KaWolfUL', 'P2-31 Wolf 359')
prov('WdProvProx', r'\KaProxUL', 'P2-32 Proxima Cen best single epoch')
prov('WdProvACenA', r'\KaACenAUL', 'P2-33 alpha Cen A')
prov('WdProvACenB', r'\KaACenBUL', 'P2-34 alpha Cen B')
prov('WdProvSirius', r'\KaSiriusUL', 'P2-35 Sirius A')
prov('WdProvFom', r'\KaFomUL', 'P2-36 Fomalhaut')
prov('WdProvVega', r'\VbCoVegaUL', 'P2-37 Vega fine-channel UL')
prov('WdProvAfiveText', r'The independent regeneration of six EBs is pending (provisional placeholder).',
     'P2-40 WP-A5 sentences')
prov('WdProvCohCell', r'--', 'Table tab:persys coherence cell until P2 delivers coherence_best_windows.csv')
prov('WdProvFAdv', r'\SqFPrimFifteenAdv', 'S1-17 primary bound with every unverified best window adverse')
prov('WdProvReproText', r'The reproduction script and its result are pending (provisional placeholder).',
     'S3-20 WP-B5 self-consistency')
prov('WdProvRegenText', r'The reproduction from regenerated products is pending (provisional placeholder).',
     'S3-21 WP-B5 reproduction')

# ---- PHASE 2: r42inputs/I/final_slots.json {slot ID: LaTeX} (P1/P2/S1-coherence macros) overrides the provisional
#      entries; a provisional macro no slot uses any more is dropped, so FINAL=1 (w42_gen I4, i42_install, w42gate G1)
#      fails on whatever is still provisional.
if os.path.exists('r42inputs/I/final_slots.json'):
    _F = json.load(open('r42inputs/I/final_slots.json'))
    _F = {k: v for k, v in _F.items() if not k.startswith('_')}
    for k, v in _F.items():
        assert k in S, ('final_slots: unknown slot', k)
        S[k] = v
    if 'P2-02' in _F:
        DERIVED['median'] = _F['P2-02']
    if 'P2-14' in _F:
        DERIVED['median_adverse'] = _F['P2-14']
    _used = set(re.findall(r'\\(WdProv[A-Za-z]+)', json.dumps(S) + json.dumps(DERIVED))) | {'WdProvCohCell'}
    for k in list(P):
        if k not in _used:
            del P[k], MEAN[k]
    print('final_slots: %d slots re-pointed; %d provisional left: %s' % (len(_F), len(P), sorted(P)))

# ---- headline gate config (headline_v437.py reads headline_v437.json): the round-42 headline facts and the
#      regions that must state them; P-slot entries follow the slot map, so phase 2 re-points them automatically
def _m(x):
    return x.lstrip('\\')


# headline_v437 drive 1 moves the FIRST headline's value by one in its last digit: the first must be a value whose
#   neighbour cannot occur in the text by chance (a count like 60 -> 61 meets '61 Vir')
HL = [('main_reading_expected', 'SrLrgPreExp', ['abstract', 'results', 'conclusions'], []),
      ('systems_with_limit', _m(S['P1-03']), ['abstract', 'conclusions'], []),
      ('systems_secure_astrometry', 'SqNSys', ['abstract', 'results', 'conclusions'], []),
      ('strongest_candidate_T', 'SsStrongT', ['abstract', 'results', 'conclusions'], []),
      ('candidates_total', 'SsNCand', ['results'], ['XcDCross']),
      ('candidates_outside_full_mask', 'SsNOutFull', ['results'], ['XcDCrossUnattr']),
      ('main_reading_observed', 'SrLrgPreObs', ['abstract', 'results', 'conclusions'], []),
      ('main_reading_P', 'SrLrgPreP', ['results', 'conclusions'], []),
      ('family_minP', 'SrFamP', ['results'], []),
      ('upper_limit_median', _m(S['P2-02']), ['results', 'conclusions'], []),
      ('upper_limit_median_adverse', _m(S['P2-14']), ['results', 'conclusions'], []),
      ('arecibo_multiple', 'WdAroMult', ['abstract', 'results', 'conclusions'], []),
      ('occurrence_primary_1e15', 'SqFPrimFifteen', ['abstract', 'conclusions'], []),
      ('band_best_window_median', 'SqBandBestMed', ['abstract', 'conclusions'], []),
      ('cm_comparable_stars', 'VcCmCarrierLim', ['abstract', 'conclusions'], [])]
json.dump({'_note': 'r42-I: the round-42 headline set, written by r42inputs/I/code/mk_slotmap.py from the slot map '
                    '(P1/P2 entries follow it). Regions: abstract, results (section 4), conclusions (section 6).',
           'headlines': [dict(id=i, macro=mc, regions=rg, twins=tw, note='r42') for i, mc, rg, tw in HL]},
          open('headline_v437.json', 'w'), indent=1)

os.makedirs('r42inputs/I', exist_ok=True)
json.dump({'slots': S, 'glenn': GLENN, 'derived': DERIVED}, open('r42inputs/I/slotmap_r42.json', 'w'), indent=1)
json.dump({'alias': P, 'meaning': MEAN}, open('r42inputs/I/provisional_r42.json', 'w'), indent=1)
print('slotmap: %d slot entries, %d provisional' % (len(S), len(P)))
