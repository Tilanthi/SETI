#!/usr/bin/env python3
"""r55-E generator (\\Bx, run 5550): uncertainty of the limits (UNC) for v4.55.

  e_results_r54.json (r54 eps Eri mosaic beam model: sigma_beam, UL), record continuum_check.csv and rawa_coherence_eb.csv
  (r54build/i54/chain, read-only).
Outputs: results/E/{survey_numbers_round5550.tex, macros_E.json, e55_results.json, unc_limits_E55.csv}
"""
import os, re, csv, json, math
import numpy as np

B = '<work>/SETI/review_r55'
CH = '<work>/SETI/r54build/i54/chain'
OUT = f'{B}/results/E'
os.makedirs(OUT, exist_ok=True)
AS = math.pi / 180 / 3600
C = 299792458.0
M, R = {}, {}


def m(k, v, meaning, src):
    assert re.fullmatch(r'Bx[A-Za-z]+', k), k
    M[k] = dict(value=str(v), meaning=meaning, source=src)


def band_of(nu):
    for b, lo, hi in ((3, 84, 116), (4, 125, 163), (5, 163, 211), (6, 211, 275), (7, 275, 373), (8, 385, 500), (9, 602, 720), (10, 787, 950)):
        if lo <= nu <= hi:
            return b
    raise ValueError(nu)


# Handbook (Cortes et al. 2026): absolute flux accuracy ~5 % (2 sigma) Bands 1-5, ~10 % Bands 6-8, ~20 % Bands 9-10 -> half = 1 sigma
SIGF = {3: 0.025, 4: 0.025, 5: 0.025, 6: 0.05, 7: 0.05, 8: 0.05, 9: 0.10, 10: 0.10}


def clean(nm):
    nm = re.sub(r'\$\^\{?[^$]*\}?\$', '', nm)
    for a, b in (('$\\epsilon$~', 'eps '), ('$\\tau$~', 'tau '), ('$\\beta$~', 'beta '), ('$\\kappa$~', 'kappa '), ('$\\eta$~', 'eta '),
                 ('$\\gamma$~', 'gam '), ('$\\chi^1$~', 'chi1 '), ('$\\alpha$~', 'alpha '), ('$-$', '-'), ('~', ' '), ('$', '')):
        nm = nm.replace(a, b)
    return nm.strip()


def sci(s):
    s = s.strip().strip('$')
    mm = re.fullmatch(r'([\d.]+)\\times10\^\{(\d+)\}', s)
    return float(mm.group(1)) * 10 ** int(mm.group(2)) if mm else float(s) * 1e14


rows = []
for part in 'ab':
    for ln in open(f'{B}/code/E/tab_persys_w54_{part}.tex'):
        c = [x.strip() for x in ln.rstrip().rstrip('\\').strip().split(' & ')]
        if len(c) != 14 or c[0] in ('System', ''):
            continue
        nu = float(c[2])
        rows.append(dict(system=clean(c[0]), table='fine', nu=nu, band=band_of(nu), A=float(c[9]), C=float(c[10]), cls=c[11],
                         UL=float(c[12]) * 1e14, flag=('flat' in c[0])))
nfine = len(rows)
assert nfine == 60, nfine
bright = False
for ln in open(f'{B}/code/E/tab_coarse_w54.tex'):
    if ln.startswith('\\hline') and sum(r['table'] == 'coarse' for r in rows) > 0:
        bright = True
    c = [x.strip() for x in ln.rstrip().rstrip('\\').strip().split(' & ')]
    if len(c) != 13 or c[0] in ('Star', ''):
        continue
    nu = float(c[2])
    rows.append(dict(system=clean(c[0]), table='bright' if bright else 'coarse', nu=nu, band=band_of(nu), A=float(c[6]), C=float(c[7]),
                     cls=c[8], UL=sci(c[9]), flag=('flat' in c[0])))
ncoarse = sum(r['table'] == 'coarse' for r in rows)
nbright = sum(r['table'] == 'bright' for r in rows)
assert ncoarse == 22 and nbright == 4, (ncoarse, nbright)

# ---------------- E55-1 random terms: flux scale + primary beam (r54 E54-2 beam model, same seed) ----------------
E54 = json.load(open(f'{B}/code/E/e_results_r54.json'))['ebeam']
rng = np.random.default_rng(54402)
d2 = rng.normal(0, 0.6, (20000, 2)); w2 = rng.normal(1, 0.05, 20000)


def g(r, fw):
    return np.exp(-4 * np.log(2) * (np.asarray(r) / fw) ** 2)


def half68(x):
    return float((np.percentile(x, 84) - np.percentile(x, 16)) / 2 / np.median(x))


for r in rows:
    fw = 1.13 * C / (r['nu'] * 1e9) / 12.0 / AS
    if r['system'] == 'eps Eri':
        sb = E54['sig_beam']
    else:
        o = fw * math.sqrt(max(0.0, -math.log(min(r['A'], 1.0)) / (4 * math.log(2))))
        sb = half68(g(np.hypot(o + d2[:, 0], d2[:, 1]), fw * w2) / g(o, fw))
    r['sig_beam'] = sb
    r['sig_flux'] = SIGF[r['band']]
    r['sig_r'] = math.hypot(sb, r['sig_flux'])
    r['sig_r_stat'] = math.sqrt(r['sig_r'] ** 2 + 0.02 ** 2)
    r['coh_bound'] = 1 / r['C']
lim = [r for r in rows]
typ_all = float(np.median([r['sig_r'] for r in lim]))
typ_fine = float(np.median([r['sig_r'] for r in lim if r['table'] == 'fine']))
typ_stat = float(np.median([r['sig_r_stat'] for r in lim]))
big = sorted([r for r in lim if r['sig_r'] > 0.06], key=lambda r: -r['sig_r'])
m('BxRandTypPct', '%d' % round(100 * typ_all), 'typical (median) random 1-sigma uncertainty of a limit, flux scale + primary beam, all Table 5+6 limits, per cent', 'E55-1')
m('BxRandTypFinePct', '%d' % round(100 * typ_fine), 'same, fine-channel limits only, per cent', 'E55-1')
m('BxRandTypStatPct', '%d' % round(100 * typ_stat), 'variant incl. 2 per cent injection statistics (not quoted), per cent', 'E55-1 variant')
m('BxFluxSigBandSixSevenPct', '5', 'flux-scale 1 sigma, Bands 6-8 (half the Handbook 10 per cent 2-sigma), per cent', 'Cortes et al. 2026')
m('BxFluxSigBandThreePct', '2.5', 'flux-scale 1 sigma, Bands 3-5 (half the Handbook 5 per cent 2-sigma), per cent', 'Cortes et al. 2026')
m('BxBeamMedPct', '%.1f' % (100 * float(np.median([r['sig_beam'] for r in lim]))), 'median primary-beam term, per cent', 'E55-1')
m('BxNRandAboveSix', len(big), 'limits whose random term exceeds 6 per cent (far from the pointing centre)', 'E55-1')
m('BxRandAboveSixList', ', '.join('%s %d' % (r['system'], round(100 * r['sig_r'])) for r in big), 'those limits with their random term (per cent)', 'E55-1')
m('BxNLimits', len(lim), 'limits in Tables 5 and 6 (fine 60, coarse 22, bright 4)', 'tables54')

# ---------------- E55-2 continuum offset decision test ----------------
CC = {r['star']: r for r in csv.DictReader(open(f'{CH}/ALMA_Technosignatures_40pc/statistics/continuum_check.csv'))}
REF = ['tau Cet', '61 Vir', 'eta Crv', 'HD 69830']
BAND = {s: band_of(float(CC[s]['ours_GHz'])) for s in REF}


def wmean(ss):
    x = np.array([float(CC[s]['ratio']) for s in ss]); e = np.array([float(CC[s]['ratio_err']) for s in ss])
    w = 1 / e ** 2
    mu = float((w * x).sum() / w.sum()); se = float(1 / math.sqrt(w.sum()))
    chi2 = float((w * (x - mu) ** 2).sum())
    return dict(stars=ss, mean=mu, se=se, nsig=abs(1 - mu) / se, chi2=chi2, dof=len(ss) - 1,
                unweighted=float(x.mean()), sd=float(x.std(ddof=1)) if len(ss) > 1 else None)


cont = dict(all=wmean(REF))
for b in sorted(set(BAND.values())):
    cont['band%d' % b] = wmean([s for s in REF if BAND[s] == b])
fires = {k: v['nsig'] > 3 for k, v in cont.items()}
cont['calibration'] = {s: CC[s]['calibration'] for s in REF}
cont['per_star'] = {s: dict(ratio=float(CC[s]['ratio']), err=float(CC[s]['ratio_err']), band=BAND[s], ref=CC[s]['reference'],
                            ours_GHz=float(CC[s]['ours_GHz']), published_GHz=float(CC[s]['published_GHz'])) for s in REF}
cont['context'] = {s: dict(ratio=float(CC[s]['ratio']), err=float(CC[s]['ratio_err'])) for s in ('Fomalhaut', 'epsilon Eri', 'alpha Cen A')}
cont['decision'] = 'CORRECT' if any(v for k, v in fires.items() if k.startswith('band')) else 'INCLUDE as stated one-sided term'
cont['coherence_corrected'] = False   # E55-2c: r3_flux_r40.py reads the continuum from the stored star spectra (no 1/C applied)
R['cont'] = cont
a = cont['all']
m('BxContMean', '%.2f' % a['mean'], 'error-weighted mean ratio ours/published, four reference stars', 'continuum_check.csv')
m('BxContSE', '%.2f' % a['se'], 'its standard error', 'continuum_check.csv')
m('BxContNsig', '%.1f' % a['nsig'], 'offset from one in standard errors', 'E55-2')
m('BxContOffPct', '%d' % round(100 * (1 / a['mean'] - 1)), 'if the offset were a calibration error, limits too low by this much (per cent, 1/mean - 1)', 'E55-2')
m('BxContBandSixMean', '%.2f' % cont['band6']['mean'], 'Band 6 mean ratio (tau Cet, HD 69830)', 'E55-2')
m('BxContBandSixSE', '%.2f' % cont['band6']['se'], 'its standard error', 'E55-2')
m('BxContBandSevenMean', '%.2f' % cont['band7']['mean'], 'Band 7 mean ratio (61 Vir, eta Crv)', 'E55-2')
m('BxContBandSevenSE', '%.2f' % cont['band7']['se'], 'its standard error', 'E55-2')
m('BxContRatioList', ', '.join('%.2f' % cont['per_star'][s]['ratio'] for s in REF), 'ratios tau Cet, 61 Vir, eta Crv, HD 69830', 'continuum_check.csv')

# ---------------- E55-3 coherence: one-sided bias ----------------
COH = {r['system']: r for r in csv.DictReader(open(f'{CH}/r43inputs/RAWA/coh/rawa_coherence_eb.csv')) if r['method'].startswith('self-calibration')}
tests = []
for s in ('alpha Cen A', 'gam Lep', '51 Eri'):
    r = COH[s]
    tests.append(dict(system=s, eb=r['eb'], band=int(r['band']), self=float(r['eta_meas']), self_err=float(r['eta_err']),
                      transfer=float(r['eta_pt']), transfer_err=float(r['eta_pt_err']), ratio=float(r['eta_meas']) / float(r['eta_pt'])))
R['coh_tests'] = tests
assert all(t['ratio'] > 1 for t in tests)
cnt = {}
for r in lim:
    cnt.setdefault((r['table'], r['cls'], r['band']), 0)
    cnt[(r['table'], r['cls'], r['band'])] += 1
R['coh_counts'] = {'%s|%s|B%d' % k: v for k, v in sorted(cnt.items())}
ntr = sum(r['cls'] == 't' for r in lim); nself = sum(r['cls'] == 's' for r in lim); npred = sum(r['cls'] == 'e' for r in lim)
nB7tr = sum(r['cls'] == 't' and r['band'] == 7 for r in lim)
nB7fine = sum(r['band'] == 7 for r in lim if r['table'] == 'fine')
bnd = np.array([r['coh_bound'] for r in lim if r['cls'] != 's'])
nge9 = sum(r['C'] >= 0.9 for r in lim if r['cls'] != 's')
low = sorted([r for r in lim if r['C'] < 0.6], key=lambda r: r['C'])
assert len(low) == 6, [(r['system'], r['C']) for r in low]
m('BxCohRatioList', ', '.join('%.2f' % t['ratio'] for t in tests), 'self-calibrated / transferred coherence (alpha Cen A Band 3, gam Lep Band 6, 51 Eri Band 6)', 'rawa_coherence_eb.csv')
m('BxCohRatioMax', '%.1f' % tests[-1]['ratio'], '51 Eri factor, rounded', 'rawa_coherence_eb.csv')
m('BxNTransfer', ntr, 'limits (Tables 5+6) whose coherence is transferred', 'tables54')
m('BxNSelf', nself, 'limits with self-calibrated coherence', 'tables54')
m('BxNPredicted', npred, 'limits with predicted coherence', 'tables54')
m('BxNTransferBandSeven', nB7tr, 'transferred-coherence limits in Band 7 (untested band)', 'tables54')
m('BxNFineBandSeven', nB7fine, 'fine-channel limits in Band 7', 'tables54')
m('BxNCohGeNine', nge9, 'non-self-calibrated limits with coherence >= 0.9 (coherence bias at most 11 per cent)', 'E55-3')
m('BxNNonSelf', len(bnd), 'non-self-calibrated limits', 'E55-3')
m('BxCohBoundMedPct', '%d' % round(100 * (float(np.median(bnd)) - 1)), 'median of 1/C - 1 over non-self-calibrated limits, per cent', 'E55-3')
fn = [r for r in lim if r['table'] == 'fine' and r['cls'] != 's']
m('BxNFineNonSelf', len(fn), 'fine-channel limits not self-calibrated', 'tables54')
m('BxNFineCohGeNine', sum(r['C'] >= 0.9 for r in fn), 'of which coherence >= 0.9 (bias at most 11 per cent)', 'E55-3')
m('BxFiftyOneEriPhaseRms', '%d' % round(float(COH['51 Eri']['phase_rms_target_deg'])), '51 Eri: phase scatter at the target in the transfer test (deg)', 'rawa_coherence_eb.csv')
m('BxNLowC', len(low), 'limits with coherence below 0.6', 'tables54')
m('BxLowCList', ', '.join('%s %.2f' % (r['system'], r['C']) for r in low), 'those systems and coherences', 'tables54')
m('BxLowCFactorMax', '%.1f' % (1 / low[0]['C']), 'largest 1/C (LP 353-51)', 'tables54')

# ---------------- E55-4 eps Eri ----------------
eps = [r for r in lim if r['system'] == 'eps Eri'][0]
UL = E54['UL']
sr = math.hypot(E54['sig_beam'], 0.05)
fires4 = sr > 0.10
lo, hi = UL * (1 - sr), UL * (1 + sr)
R['eps'] = dict(UL=UL, sig_beam=E54['sig_beam'], sig_flux=0.05, sig_r=sr, two_fig_rule_fires=fires4, range68=[lo, hi], C=eps['C'],
                coh_bound=1 / eps['C'], cont_term=1 / a['mean'] - 1)
m('BxEpsSigRandPct', '%d' % round(100 * sr), 'eps Eri random 1-sigma (flux scale + beam width/pointing), per cent', 'E55-4')
m('BxEpsSigBeamPct', '%d' % round(100 * E54['sig_beam']), 'eps Eri beam term, per cent', 'r54 E54-1')
m('BxEpsLimText', '4\\times10^{13}' if fires4 else '3.6\\times10^{13}', 'eps Eri limit as quoted (two-figure rule)', 'E55-4')
m('BxEpsLimLo', '%.1f' % (lo / 1e13), 'eps Eri 68 per cent range, low (1e13 W)', 'E55-4')
m('BxEpsLimHi', '%.1f' % (hi / 1e13), 'eps Eri 68 per cent range, high (1e13 W)', 'E55-4')
m('BxEpsCohBoundPct', '%d' % round(100 * (1 / eps['C'] - 1)), 'eps Eri: largest coherence bias (true coherence <= 1), per cent', 'E55-4')

# ---------------- write ----------------
with open(f'{OUT}/unc_limits_E55.csv', 'w', newline='') as fh:
    wr = csv.writer(fh)
    wr.writerow(['system', 'table', 'band', 'nu_GHz', 'A', 'C', 'class', 'UL_W', 'sig_flux', 'sig_beam', 'sig_random', 'coh_bias_max_1_over_C', 'lowC'])
    for r in lim:
        wr.writerow([r['system'], r['table'], r['band'], r['nu'], r['A'], r['C'], r['cls'], '%.3g' % r['UL'], r['sig_flux'],
                     '%.4f' % r['sig_beam'], '%.4f' % r['sig_r'], '%.3f' % r['coh_bound'], int(r['C'] < 0.6)])
R['typ'] = dict(all=typ_all, fine=typ_fine, with_stat=typ_stat)
json.dump(R, open(f'{OUT}/e55_results.json', 'w'), indent=1)
json.dump(M, open(f'{OUT}/macros_E.json', 'w'), indent=1, ensure_ascii=False)
with open(f'{OUT}/survey_numbers_round5550.tex', 'w') as fh:
    fh.write('% GENERATED by review_r55/code/E/e_r55.py (r55-E, \\Bx, run 5550) -- do not hand-edit\n')
    for k, v in M.items():
        fh.write('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%% %s\n' % (k, k, v['value'], v['meaning']))
print(json.dumps(dict(typ=R['typ'], cont={k: (v if not isinstance(v, dict) or 'mean' not in v else
                       {kk: round(v[kk], 3) if isinstance(v[kk], float) else v[kk] for kk in ('mean', 'se', 'nsig', 'chi2', 'unweighted', 'sd')})
                       for k, v in cont.items() if k not in ('per_star', 'context')}, decision=cont['decision'],
                       tests=[(t['system'], t['band'], round(t['ratio'], 2)) for t in tests], counts=R['coh_counts'], eps=R['eps']), indent=0))
for k, v in M.items():
    print(k, '=', v['value'])
