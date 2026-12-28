#!/usr/bin/env python3
r"""[r50 library copy of n_r49.py: identical except the r48 reproduction asserts are skipped when N50_LINEFREQ is set]
Reuses the r48 matched counting rule (n48_core) on the same saved products.  New in r49:
  E1 exclusion of windows with real line emission at the star (both sides, copies too), Poisson-binomial P over the EB bootstrap,
  noise-estimate range, effective number of independent noise-only copies from the measured spatial correlation, control counts.
Writes results/N/{n_r49.json, survey_numbers_round4930.tex, macros_N.json, table2_full_v49.csv, excluded_windows_v49.csv,
copies_corr_v49.csv}.  Run: python3 n_r49.py  (~1 min)."""
import collections
import csv
import json
import os
import sys

os.environ.setdefault('N_LOBO_DIR', '<work>/SETI/review_r49/tmpN/lobo_merged')
import numpy as np                                          # noqa: E402
from scipy.special import gammainc                          # noqa: E402
from scipy.stats import beta as _beta, poisson              # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import n48_core as NC                                       # noqa: E402

OUT = os.environ.get('N49_OUT', '<work>/SETI/review_r49/results/N')
os.makedirs(OUT, exist_ok=True)
R48 = '<work>/SETI/review_r48/results'
REC = collections.OrderedDict()
W = NC.build()
KIN = NC.KIN
NSIM = KIN['nsim']
TH = (5.0, 5.25, 5.5, 5.75)
MK = ('pre', 'full')
LOB = [w for w in W if w['T'] is not None]


def R(arr, th, est='R_lobo'):
    return NSIM[arr]['%.2f' % min(th, 5.5)][est]['point']


# ---------------------------------------------------------------- observed counts (main count rule, as r48)
CF = list(csv.DictReader(open(NC.R47 + '/results/N/base46/cand_fap_r46.csv')))
OBSW = {}
for r in CF:
    if r['in_main'] == 'True':
        eb, rg = r['window'].split(' ')
        OBSW[(eb, round(float(rg.split('-')[0]), 3))] = dict(T=float(r['T']), star=r['star'], f=float(r['f_topo']))
OUTFULL = {(c['eb'], round(c['f_topo'], 4)): c['out_full'] for c in KIN['cands']}
for k_, o in OBSW.items():
    o['out_full'] = OUTFULL.get((k_[0], round(o['f'], 4)), True)

# ---------------------------------------------------------------- N49-1 excluded windows
REST = {'CO(1-0)': 115.2712018, 'CO(2-1)': 230.538, 'CO(3-2)': 345.7959899}
NL = list(csv.DictReader(open(R48 + '/V/nearline_v48.csv')))
EXC = {'E1': set(), 'E2': set(), 'E3': set()}
EXROWS = []
for r in NL:
    f = REST[r['line']]
    m = [w for w in W if w['eb'] == r['eb'] and w['lo'] - 0.15 <= f <= w['hi'] + 0.15]
    linelike = r['origin_v48'] in ('disc', 'extended', 'returns') or float(r['T0']) >= 5.0
    for w in m:
        EXC['E2'].add(w['key'])
        if linelike:
            EXC['E1'].add(w['key'])
        if linelike or r['star'].startswith('TWA 3A'):
            EXC['E3'].add(w['key'])          # loop-1 variant: TWA 3A identified as disc gas by V (r49)
        if w['T'] is not None:           # cross-check on the saved products: the star's window maximum is this line feature
            assert w['star_veto']['pre'] and abs(w['star_T'] - float(r['T'])) < 0.1, (r, w['key'])
    EXROWS.append(dict(star=r['star'].replace('$\\beta$~', 'beta '), eb=r['eb'], line=r['line'], T=r['T'], T0=r['T0'],
                       origin=r['origin_v48'], line_like=linelike, n_windows=len(m),
                       windows=';'.join('%.3f-%.3f' % (w['lo'], w['hi']) for w in m),
                       channel_products=';'.join(str(w['T'] is not None) for w in m)))
assert all(any(w['key'] in EXC['E2'] for w in W if w['eb'] == r['eb']) for r in NL)
for o in OBSW.values():
    pass
# none of the counted features may lie in an excluded window (they cannot: the star maximum there is a line)
for k_ in OBSW:
    assert not any(w['k'] == k_ and w['key'] in EXC['E2'] for w in W)
REC['excluded'] = {e: len(v) for e, v in EXC.items()}
REC['excluded_nochannel'] = {e: sum(1 for w in W if w['key'] in v and w['T'] is None) for e, v in EXC.items()}
REC['excluded_rows_E1'] = sum(r['line_like'] for r in EXROWS)
with open(os.path.join(OUT, 'excluded_windows_v49.csv'), 'w', newline='') as fh:
    wr = csv.DictWriter(fh, fieldnames=list(EXROWS[0].keys()))
    wr.writeheader()
    [wr.writerow(r) for r in EXROWS]
print('excluded windows: E1 %d (no channel data %d), E2 %d' % (len(EXC['E1']), REC['excluded_nochannel']['E1'], len(EXC['E2'])))


def obs_at(th, mk):
    return sum(1 for o in OBSW.values() if o['T'] >= th - 1e-9 and (mk == 'pre' or o['out_full']))


# ---------------------------------------------------------------- rates (r48 rule; no-channel windows same-star share)
LOBW = LOB


def sib_share(w, th, mk):
    sib = [s for s in LOBW if NC.norm(s['star']) == NC.norm(w['star']) and abs(s['lo'] - w['lo']) < 0.5]
    for t_ in (th, 5.0):
        num = sum(int((s['veto'][mk] & (s['T'] >= t_)).sum()) for s in sib)
        den = sum(int((s['T'] >= t_).sum()) for s in sib)
        if den >= 10:
            return num / den
    return w['cov'][mk]


def nc_share(w, th, mk, md):
    if md == 'cov':
        return w['cov'][mk]
    if md == 'none':
        return 0.0
    if md == 'v447':
        return NC.ST['ALEV']['%s|%.2f' % (mk, min(th, 5.75))][w['key']]
    return sib_share(w, th, mk)


_SI = {x['key']: i for i, x in enumerate(NC.ST['windows'])}
for w in W:
    w['vrec_'] = np.asarray(NC.ST['windows'][_SI[w['key']]]['vrec'], float)
    if w['T'] is not None:
        d = json.load(open(os.path.join(NC.LOBO, NC.ST['windows'][_SI[w['key']]]['lobo_file'])))
        mr = d['max_rec'][1:]
        w['Trec'] = np.array([m_[0] for m_ in mr], float)
        fr = NC.chanfreq(d, np.array([m_[1] for m_ in mr], float))
        w['veto_rec'] = {mk: NC.vetoed(fr, w['vb'], w['vs'], mk) for mk in MK}
        w['dl'] = np.asarray(d['dl'][1:], float) / d['pb_arcsec']
        w['dm'] = np.asarray(d['dm'][1:], float) / d['pb_arcsec']
        w['syn_pb'] = d['syn_arcsec'] / d['pb_arcsec']


def wrate(w, th, mk, est='B', md='sib'):
    """expected count of window w at the star (r48 matched rule), corrected by the simulated accuracy factor unless est='U'."""
    if est == 'A':
        if w['T'] is not None:
            r_ = float(((w['Trec'] >= th) & ~w['veto_rec'][mk]).mean())
        else:
            r_ = float((w['vrec_'] >= th).mean() * (1 - nc_share(w, th, mk, md)))
        return min(1.0, r_ / R(w['array'], th, 'R_record'))
    if w['T'] is not None:
        r_ = float(((w['T'] >= th) & ~w['veto'][mk]).mean())
    else:
        r_ = float((w['vad'] >= th).mean() * (1 - nc_share(w, th, mk, md)))
    return r_ if est == 'U' else min(1.0, r_ / R(w['array'], th, 'R_lobo'))


EBS = sorted({w['eb'] for w in W})
EBI = {e: i for i, e in enumerate(EBS)}
NB = 4000
_g = np.random.default_rng(4730)
PICK = _g.integers(0, len(EBS), (NB, len(EBS)))
CNTEB = np.zeros((NB, len(EBS)), int)
for b in range(NB):
    CNTEB[b] = np.bincount(PICK[b], minlength=len(EBS))


def pb_tail(ps, ebi, n, boot=True):
    """P(N >= n) for a sum of independent Bernoulli(p) windows; boot: EB multiplicities of the bootstrap draws (mean over draws)."""
    if n <= 0:
        return 1.0
    nb = NB if boot else 1
    S = np.zeros((nb, n + 1))
    S[:, 0] = 1.0
    for p, e in zip(ps, ebi):
        m = CNTEB[:, e] if boot else np.ones(1, int)
        for j in range(1, int(m.max()) + 1):
            s = m >= j
            x = S[s]
            y = x * (1 - p)
            y[:, 1:] += x[:, :-1] * p
            y[:, n] += x[:, n] * p           # absorbing ">= n"
            S[s] = y
    return float(S[:, n].mean())


def evaluate(th, mk, exc='E1', est='B', md='sib'):
    ex = EXC.get(exc, set())
    ps, ei = [], []
    v = np.zeros(len(EBS))
    for w in W:
        if w['key'] in ex:
            continue
        p = wrate(w, th, mk, est, md)
        ps.append(p)
        ei.append(EBI[w['eb']])
        v[EBI[w['eb']]] += p
    o = obs_at(th, mk)
    d = CNTEB @ v
    return dict(found=o, exp=float(v.sum()), lo=float(np.percentile(d, 2.5)), hi=float(np.percentile(d, 97.5)),
                P_pb=pb_tail(ps, ei, o), P_pb_fix=pb_tail(ps, ei, o, boot=False),
                P_pois=float(gammainc(o, d).mean()) if o else 1.0, P_pois_fix=float(poisson.sf(o - 1, v.sum())) if o else 1.0,
                n_windows=len(ps))


TAB = {}
ROWS = []
for exc in ('E1', 'E0', 'E2', 'E3'):
    for th in TH:
        for mk in MK:
            r = evaluate(th, mk, exc)
            TAB['%s|%s|%.2f' % (exc, mk, th)] = r
            ROWS.append(dict(exclusion=exc, threshold=th, list='short' if mk == 'pre' else 'full', **r))
            if th in (5.0, 5.5):
                print('%s T>=%.2f %-5s found %2d exp %.2f (%.2f-%.2f) P_pb %.4f (fix %.4f) P_pois %.4f (fix %.4f) [%d windows]'
                      % (exc, th, mk, r['found'], r['exp'], r['lo'], r['hi'], r['P_pb'], r['P_pb_fix'], r['P_pois'],
                         r['P_pois_fix'], r['n_windows']))
REC['table'] = TAB
# r48 reproduction check (E0 = v4.48)
if not os.environ.get('N50_LINEFREQ'):
    assert abs(TAB['E0|pre|5.50']['exp'] - 3.71) < 0.01 and abs(TAB['E0|pre|5.00']['exp'] - 38.17) < 0.02
    assert abs(TAB['E0|pre|5.50']['P_pois'] - 0.0846) < 0.002

# ---------------------------------------------------------------- N49-3 noise-estimate range (T >= 5.5, short list, E1)
VAR = {}
for est in ('B', 'A'):
    for md in ('sib', 'cov', 'v447', 'none'):
        r = evaluate(5.5, 'pre', 'E1', est, md)
        VAR['%s|%s' % (est, md)] = r
        print('variant noise %s, no-channel %-4s: %.2f P_pb %.3f' % ('adopted' if est == 'B' else 'all-pos', md, r['exp'], r['P_pb']))
REC['variants_5.50'] = VAR
UNC = evaluate(5.5, 'pre', 'E1', 'U')
REC['uncorrected_5.50'] = UNC
NCSH = sum(wrate(w, 5.5, 'pre') for w in W if w['T'] is None and w['key'] not in EXC['E1'])
REC['nochannel_share_5.50'] = dict(exp=NCSH, frac=NCSH / TAB['E1|pre|5.50']['exp'],
                                   n=sum(1 for w in W if w['T'] is None and w['key'] not in EXC['E1']))
print('uncorrected %.2f; no-channel windows carry %.2f (%.0f %%)' % (UNC['exp'], NCSH, 100 * REC['nochannel_share_5.50']['frac']))
with open(os.path.join(OUT, 'table2_full_v49.csv'), 'w', newline='') as fh:
    rows2 = ROWS + [dict(exclusion='E1', threshold=5.5, list='short', variant=k, **v) for k, v in VAR.items()]
    keys = list(dict.fromkeys(k for r in rows2 for k in r))
    wr = csv.DictWriter(fh, fieldnames=keys)
    wr.writeheader()
    [wr.writerow(r) for r in rows2]

# ---------------------------------------------------------------- N49-4 copies (matched rule, E1) and their resolution
NDRAW = 20
rng = np.random.default_rng(4833)
thr = (5.0, 5.5)
cnt = {mk: {th: np.zeros((512, NDRAW), int) for th in thr} for mk in MK}
loud = {mk: np.zeros((512, NDRAW)) for mk in MK}
for w in W:
    for mk in MK:
        if w['T'] is not None:
            X = np.repeat(np.where(~w['veto'][mk], w['T'], -np.inf)[:, None], NDRAW, 1)
        else:
            u = rng.random((512, NDRAW))
            X = np.where(u >= sib_share(w, 5.5, mk), np.repeat(w['vad'][:, None], NDRAW, 1), -np.inf)
        if w['key'] in EXC['E1']:
            continue                       # same random-number consumption as r48; excluded window adds nothing
        for th in thr:
            cnt[mk][th] += (X >= th)
        loud[mk] = np.maximum(loud[mk], X)

# reference probe pattern (units of the primary beam); index k is the same relative position in every window
DL = np.array([w['dl'] for w in LOB])
DM = np.array([w['dm'] for w in LOB])
pat = np.c_[np.median(DL, 0), np.median(DM, 0)]
pat_scatter = float(np.median(np.hypot(DL - pat[:, 0], DM - pat[:, 1])))
synpb = np.array([w['syn_pb'] for w in LOB])
# same-EB windows: offset of probe k between windows of one EB, in synthesised beams
byeb = collections.defaultdict(list)
for w in LOB:
    byeb[w['eb']].append(w)
offs = []
for e, ws in byeb.items():
    for a in range(1, len(ws)):
        offs.append(np.median(np.hypot(ws[a]['dl'] - ws[0]['dl'], ws[a]['dm'] - ws[0]['dm'])) / ws[0]['syn_pb'])
D_ = np.hypot(pat[:, None, 0] - pat[None, :, 0], pat[:, None, 1] - pat[None, :, 1])
iu = np.triu_indices(512, 1)
dpair = D_[iu]
edges = np.quantile(dpair, np.linspace(0, 1, 41))
binid = np.clip(np.searchsorted(edges, dpair, side='right') - 1, 0, 39)


def neff_of(x):
    x = np.asarray(x, float)
    v = x.var()
    g2 = (x[iu[0]] - x[iu[1]]) ** 2
    rho_b = np.array([1 - g2[binid == b].mean() / (2 * v) for b in range(40)])
    rho_b = np.clip(rho_b, 0, 1)
    s = 512 + 2 * rho_b[binid].sum()
    return 512 ** 2 / s, rho_b


COP = {}
CORR_ROWS = []
for mk in MK:
    o = obs_at(5.5, mk)
    c = cnt[mk][5.5]
    K = int((c >= o).sum())
    Dd = int((c >= o).any(1).sum())
    share = K / c.size
    ne_c, rho_c = neff_of(c.mean(1))
    ne_i, rho_i = neff_of((c >= o).mean(1))
    ke = int(round(share * ne_c))
    lo = float(_beta.ppf(0.025, ke, ne_c - ke + 1)) if ke > 0 else 0.0
    hi = float(_beta.ppf(0.975, ke + 1, ne_c - ke))
    vir = float((loud[mk] >= 5.88 - 1e-9).mean())
    COP[mk] = dict(obs=o, ge_obs=K, n=int(c.size), share=share, distinct_sets=Dd, mean=float(c.mean()),
                   n_eff_counts=float(ne_c), n_eff_indicator=float(ne_i), resolution=1.0 / ne_c, k_eff=ke, ci_lo=lo, ci_hi=hi,
                   loudest_ge_588=vir, mean_T5=float(cnt[mk][5.0].mean()))
    for b in range(40):
        CORR_ROWS.append(dict(list=mk, bin=b, d_lo_pb=float(edges[b]), d_hi_pb=float(edges[b + 1]),
                              d_lo_syn=float(edges[b] / np.median(synpb)), rho_counts=float(rho_c[b]), rho_indicator=float(rho_i[b])))
    print('copies %s: >=%d in %d of %d (%.4f) from %d position sets; n_eff counts %.0f indicator %.0f -> resolution %.3f; '
          '95%% %.3f-%.3f; 61 Vir share %.3f' % (mk, o, K, c.size, share, Dd, ne_c, ne_i, 1 / ne_c, lo, hi, vir))
REC['copies'] = COP
REC['pattern'] = dict(scatter_pb=pat_scatter, syn_over_pb_median=float(np.median(synpb)), syn_over_pb_lo=float(synpb.min()),
                      syn_over_pb_hi=float(synpb.max()), same_eb_offset_syn_median=float(np.median(offs)) if offs else None,
                      same_eb_offset_syn_max=float(np.max(offs)) if offs else None, n_same_eb_pairs=len(offs),
                      pattern_radius_pb=float(np.hypot(pat[:, 0], pat[:, 1]).max()),
                      pattern_rin_pb=float(np.hypot(pat[:, 0], pat[:, 1]).min()))
print('pattern: scatter %.4f pb; syn/pb median %.3f; same-EB windows offset median %.3f beams (max %.3f, %d pairs)'
      % (pat_scatter, np.median(synpb), REC['pattern']['same_eb_offset_syn_median'], REC['pattern']['same_eb_offset_syn_max'], len(offs)))
with open(os.path.join(OUT, 'copies_corr_v49.csv'), 'w', newline='') as fh:
    wr = csv.DictWriter(fh, fieldnames=list(CORR_ROWS[0].keys()))
    wr.writeheader()
    [wr.writerow(r) for r in CORR_ROWS]

# ---------------------------------------------------------------- POSTHOC (N49-4b, registered after seeing N49-4): the prestated
# variogram is noise-dominated (40 equal-count bins in primary-beam units; the first bin already spans 0-0.8 synthesised beams and the
# clipped bin noise at large separations sets Σρ), so it UNDER-states n_eff.  Model-based estimate instead: the correlation of two
# positions' indicators within a window, measured as a function of their separation in that window's synthesised beams (pooled over
# the windows with per-position products), carried to the copy counts: corr(c_k,c_l) = Σ_w v_w ρ(s_klw) / Σ_w v_w, v_w = p_w(1-p_w).
SB = np.array([0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 3.0, 1e9])
iu0, iu1 = iu
POST = {}
for mk in ('pre',):
    for th in (5.0, 5.5):
        nb_ = np.zeros(len(SB) - 1)
        npairs = np.zeros(len(SB) - 1)
        vsum = np.zeros(len(SB) - 1)
        pw_l = []
        for w in LOB:
            if w['key'] in EXC['E1']:
                continue
            x = ((w['T'] >= th) & ~w['veto'][mk]).astype(float)
            p = x.mean()
            pw_l.append((w, p))
            s = np.hypot(w['dl'][:, None] - w['dl'][None, :], w['dm'][:, None] - w['dm'][None, :])[iu0, iu1] / w['syn_pb']
            bi = np.searchsorted(SB, s, side='right') - 1
            npairs_w = np.bincount(bi, minlength=len(SB) - 1)
            both = x[iu0] * x[iu1]
            nb_ += np.bincount(bi, weights=both, minlength=len(SB) - 1) - p * p * npairs_w
            vsum += p * (1 - p) * npairs_w
            npairs += npairs_w
        rho_s = np.where(vsum > 0, nb_ / np.maximum(vsum, 1e-30), 0.0)
        rho_use = np.clip(rho_s, 0, 1)
        rho_use[-1] = 0.0                                  # beyond 3 beams: independent (measured value reported)
        # carry to the copies: windows with products use their own separations; windows without products are independent across k
        num = np.zeros(dpair.size)
        den = 0.0
        for w, p in pw_l:
            v = p * (1 - p)
            if v == 0:
                continue
            s = np.hypot(w['dl'][iu0] - w['dl'][iu1], w['dm'][iu0] - w['dm'][iu1]) / w['syn_pb']
            num += v * rho_use[np.searchsorted(SB, s, side='right') - 1]
            den += v
        for w in W:
            if w['T'] is None and w['key'] not in EXC['E1']:
                p = float((w['vad'] >= th).mean() * (1 - sib_share(w, th, mk)))
                den += p * (1 - p)
        corr = num / den
        ne = 512 ** 2 / (512 + 2 * corr.sum())
        POST['%s|%.2f' % (mk, th)] = dict(sep_bins_beams=SB[:-1].tolist(), rho=rho_s.tolist(), pairs=npairs.tolist(), n_eff=float(ne),
                                          mean_corr=float(corr.mean()), max_corr=float(corr.max()))
        print('POSTHOC n_eff %s T>=%.2f: %.0f (rho by separation in beams %s)' % (mk, th, ne, ' '.join('%.2f' % r_ for r_ in rho_s)))
cs_ = COP['pre']
neP = POST['pre|5.50']['n_eff']
keP = int(round(cs_['share'] * neP))
cs_['n_eff_posthoc'] = neP
cs_['k_eff_posthoc'] = keP
cs_['ci_lo_posthoc'] = float(_beta.ppf(0.025, keP, neP - keP + 1)) if keP > 0 else 0.0
cs_['ci_hi_posthoc'] = float(_beta.ppf(0.975, keP + 1, neP - keP))
print('POSTHOC copies share %.3f with n_eff %.0f: 95%% %.3f-%.3f' % (cs_['share'], neP, cs_['ci_lo_posthoc'], cs_['ci_hi_posthoc']))
REC['copies_neff_posthoc'] = POST

# ---------------------------------------------------------------- N49-5 controls
MB47 = json.load(open(NC.R47 + '/results/N/macros_N.json'))
mu0 = float(MB47['GnCsTailExp']['value'])
ul0 = 2.9957322735539909
f95 = ul0 / mu0
nb5 = TAB['E1|pre|5.50']['exp']
REC['N3'] = dict(mu0=mu0, f95=f95, needed=TAB['E1|pre|5.50']['found'] / nb5, pred=f95 * nb5,
                 p_ge7=float(poisson.sf(6, f95 * nb5)))
print('comparison stars: 0 vs %.2f -> >%.2f excluded; needed %.2f; at the bound %.1f (P>=7 %.2f)'
      % (mu0, f95, REC['N3']['needed'], f95 * nb5, REC['N3']['p_ge7']))
PC = json.load(open(R48 + '/N/pc_starfree_r48.json'))
cp = PC['combined_primary']
REC['pc'] = dict(n_windows=cp['n_windows'], n_ebs=cp['n_ebs'], n_win_7m=PC['7m|primary']['n_windows'], n_eb_7m=PC['7m|primary']['n_ebs'],
                 n_win_12m=PC['12m|primary']['n_windows'], n_eb_12m=PC['12m|primary']['n_ebs'],
                 pc5=cp['ge5']['pc'], exp5=cp['ge5']['pc_exp'], pc55=cp['ge5.5']['pc'], exp55=cp['ge5.5']['pc_exp'])
print('phase-centre control: %d windows in %d EBs (7 m %d/%d, 12 m %d/%d); T>=5 %d vs %.1f; T>=5.5 %d vs %.2f'
      % (cp['n_windows'], cp['n_ebs'], REC['pc']['n_win_7m'], REC['pc']['n_eb_7m'], REC['pc']['n_win_12m'], REC['pc']['n_eb_12m'],
         REC['pc']['pc5'], REC['pc']['exp5'], REC['pc']['pc55'], REC['pc']['exp55']))
REC['n_windows_total'] = len(W)
REC['n_ebs_total'] = len(EBS)
json.dump(REC, open(os.path.join(OUT, 'n_r49.json'), 'w'), indent=1, default=float)


# ---------------------------------------------------------------- loop 1 (panel R2.1 / CL3.2-3.3): P across the brackets, copy construction
from scipy.stats import poisson as _po
L1 = {}
r_ = TAB['E1|pre|5.50']
L1['P_at_boot_lo'] = float(_po.sf(6, r_['lo'])); L1['P_at_boot_hi'] = float(_po.sf(6, r_['hi']))
L1['P_noise_lo'] = min(v['P_pb'] for v in VAR.values()); L1['P_noise_hi'] = max(v['P_pb'] for v in VAR.values())
L1['exp_noise_lo_variant'] = min(VAR, key=lambda k: VAR[k]['exp']); L1['exp_noise_hi_variant'] = max(VAR, key=lambda k: VAR[k]['exp'])
c_ = cnt['pre'][5.5]
per_k = (c_ >= 7).mean(1)
L1['sets_any'] = int((per_k > 0).sum()); L1['sets_all'] = int((per_k == 1).sum())
L1['share_any'] = L1['sets_any'] / 512.0
L1['n_nochannel_windows_in_copies'] = sum(1 for w in W if w['T'] is None and w['key'] not in EXC['E1'])
L1['E3'] = TAB['E3|pre|5.50']
REC['loop1'] = L1
print('LOOP1: P at bootstrap ends %.3f-%.3f; over noise estimates %.3f-%.3f (%s .. %s); sets reaching 7 in any draw %d, in every draw %d; '
      'E3 (TWA 3A out too) %.2f P %.3f' % (L1['P_at_boot_lo'], L1['P_at_boot_hi'], L1['P_noise_lo'], L1['P_noise_hi'],
      L1['exp_noise_lo_variant'], L1['exp_noise_hi_variant'], L1['sets_any'], L1['sets_all'], L1['E3']['exp'], L1['E3']['P_pb']))
json.dump(REC, open(os.path.join(OUT, 'n_r49.json'), 'w'), indent=1, default=float)

# ---------------------------------------------------------------- macros
M = collections.OrderedDict()


def m(name, val, meaning, src='n_r49.py'):
    assert name.startswith('Un') and name.isalpha(), name
    M[name] = dict(value=val, meaning=meaning, source=src)


f1 = lambda x: '%.1f' % x               # noqa: E731
f2 = lambda x: '%.2f' % x               # noqa: E731
for lab, th in (('A', 5.0), ('B', 5.25), ('C', 5.5), ('D', 5.75)):
    r = TAB['E1|pre|%.2f' % th]
    m('UnThr%sObs' % lab, '%d' % r['found'], 'features found at T>=%.2f away from the main lines (windows with line emission at the star excluded)' % th)
    m('UnThr%sExp' % lab, f1(r['exp']), 'expected from noise, T>=%.2f, E1' % th)
    m('UnThr%sExpLo' % lab, f1(r['lo']), '2.5 percentile (EB bootstrap)')
    m('UnThr%sExpHi' % lab, f1(r['hi']), '97.5 percentile (EB bootstrap)')
    m('UnThr%sP' % lab, f2(r['P_pb']), 'chance of at least the observed number, independent windows (Poisson-binomial, EB bootstrap)')
    m('UnThr%sPPois' % lab, f2(r['P_pois']), '... Poisson approximation (v4.48 method)')
for lab, th in (('A', 5.0), ('C', 5.5)):
    r = TAB['E1|full|%.2f' % th]
    m('UnFull%sObs' % lab, '%d' % r['found'], 'found, also away from the longer line list, T>=%.2f' % th)
    m('UnFull%sExp' % lab, f1(r['exp']), 'expected, longer line list, T>=%.2f' % th)
    m('UnFull%sExpLo' % lab, f1(r['lo']), '2.5 percentile')
    m('UnFull%sExpHi' % lab, f1(r['hi']), '97.5 percentile')
    m('UnFull%sP' % lab, f2(r['P_pb']), 'P, longer line list')
m('UnExclWin', '%d' % len(EXC['E1']), 'windows with line emission at the star, left out of both counts')
m('UnExclWinNoChan', '%d' % REC['excluded_nochannel']['E1'], '... of which without per-position channels')
m('UnExclWinAll', '%d' % len(EXC['E2']), 'windows whose largest feature at the star lies on a main line (all near-line features)')
m('UnWinCount', '%d' % TAB['E1|pre|5.50']['n_windows'], 'windows in the count after the exclusion')
m('UnOldExpC', f1(TAB['E0|pre|5.50']['exp']), 'v4.48 expectation T>=5.5 (no exclusion)')
m('UnOldPC', f2(TAB['E0|pre|5.50']['P_pois']), 'v4.48 P T>=5.5 (Poisson)')
m('UnAllExclExpC', f1(TAB['E2|pre|5.50']['exp']), 'expectation T>=5.5 with all near-line windows excluded')
m('UnAllExclPC', f2(TAB['E2|pre|5.50']['P_pb']), '... its P')
vals = [v['exp'] for v in VAR.values()]
pvals = [v['P_pb'] for v in VAR.values()]
m('UnRangeExpLo', f1(min(vals)), 'smallest T>=5.5 expectation over noise estimates and treatments of windows without channels')
m('UnRangeExpHi', f1(max(vals)), 'largest ...')
m('UnRangePLo', f2(min(pvals)), 'P at the smallest ... ')
m('UnRangePHi', f2(max(pvals)), 'P at the largest ...')
m('UnAllPosExpC', f1(VAR['A|sib']['exp']), 'expectation T>=5.5, noise from all positions')
m('UnUncorrExpC', f1(UNC['exp']), 'expectation T>=5.5 before the simulated accuracy factors')
m('UnNoChanWin', '%d' % REC['nochannel_share_5.50']['n'], 'windows without per-position channels in the count')
m('UnNoChanPct', '%.0f' % (100 * REC['nochannel_share_5.50']['frac']), 'per cent of the T>=5.5 expectation carried by them')
cs = COP['pre']
m('UnCopK', '{:,}'.format(cs['ge_obs']), 'noise-only copies with at least the observed number of peaks')
m('UnCopN', '{:,}'.format(cs['n']), 'noise-only copies in all (512 positions x 20 draws)')
m('UnCopSets', '%d' % cs['distinct_sets'], 'distinct position sets among them')
m('UnCopShare', f2(cs['share']), 'share of copies with at least the observed number')
m('UnCopNeffPre', '%.0f' % cs['n_eff_counts'], 'PRESTATED: effectively independent copies from the variogram of copy counts (noise-dominated, lower bound)')
m('UnCopNeffInd', '%.0f' % cs['n_eff_indicator'], 'PRESTATED: ... from the exceedance indicator')
m('UnCopLoPre', f2(cs['ci_lo']), 'PRESTATED: 95 per cent interval of the copies share with UnCopNeffPre, lower')
m('UnCopHiPre', f2(cs['ci_hi']), 'PRESTATED: ... upper')
m('UnCopNeff', '%.0f' % cs['n_eff_posthoc'], 'POSTHOC: effectively independent copies (within-window correlation vs separation in beams, carried to the copies)')
m('UnCopRes', '%.3f' % (1 / cs['n_eff_posthoc']), 'POSTHOC: smallest share the copies resolve (1/n_eff)')
m('UnCopLo', f2(cs['ci_lo_posthoc']), 'POSTHOC: 95 per cent interval of the copies share, lower')
m('UnCopHi', f2(cs['ci_hi_posthoc']), 'POSTHOC: 95 per cent interval of the copies share, upper')
m('UnCopPct', '%.0f' % (100 * cs['share']), 'copies share in per cent')
m('UnCopLoPct', '%.0f' % (100 * cs['ci_lo_posthoc']), 'POSTHOC lower, per cent')
m('UnCopHiPct', '%.0f' % (100 * cs['ci_hi_posthoc']), 'POSTHOC upper, per cent')
m('UnCorrNear', f2(REC['copies_neff_posthoc']['pre|5.50']['rho'][0]), 'correlation of two positions closer than a quarter beam (exceedance at T>=5.5)')
m('UnCorrMid', f2(REC['copies_neff_posthoc']['pre|5.50']['rho'][1]), '... between a quarter and half a beam')
m('UnVirShare', f2(cs['loudest_ge_588']), 'share of copies whose strongest feature away from the main lines reaches 5.88 (61 Vir)')
m('UnVirPct', '%.0f' % (100 * cs['loudest_ge_588']), '... per cent')
m('UnSameEbOff', f2(REC['pattern']['same_eb_offset_syn_median']), 'median offset of a position between windows of one EB, in synthesised beams')
m('UnCsExp', '%.1f' % mu0, 'comparison stars: expected peaks (0 found)')
m('UnCsF', '%.1f' % f95, 'heavier tail at stars excluded at 95 per cent (factor)')
m('UnCsNeed', '%.1f' % REC['N3']['needed'], 'factor needed to explain the observed peaks')
m('UnCsPred', '%.0f' % REC['N3']['pred'], 'peaks expected in the count at the excluded factor')
m('UnPcWin', '%d' % REC['pc']['n_windows'], 'star-free windows searched at their phase centres')
m('UnPcEb', '%d' % REC['pc']['n_ebs'], 'observations (EBs) of star-free fields')
m('UnPcAObs', '%d' % REC['pc']['pc5'], 'events at the phase centre T>=5')
m('UnPcAExp', f1(REC['pc']['exp5']), 'expected T>=5')
m('UnPcCObs', '%d' % REC['pc']['pc55'], 'events at the phase centre T>=5.5')
m('UnPcCExp', f1(REC['pc']['exp55']), 'expected T>=5.5')
m('UnExcessRatio', f1(TAB['E1|pre|5.50']['found'] / TAB['E1|pre|5.50']['exp']), 'peaks found / expected')
m('UnPBootLo', f2(REC['loop1']['P_at_boot_lo']), 'P at the lower end of the bootstrap range of the expectation')
m('UnPBootHi', f2(REC['loop1']['P_at_boot_hi']), 'P at the upper end of the bootstrap range')
m('UnCopSetsAll', '%d' % REC['loop1']['sets_all'], 'positions whose survey reaches 7 peaks in every one of the 20 draws')
m('UnCopSetsPct', '%.0f' % (100 * REC['loop1']['share_any']), 'per cent of the 512 positions reaching 7 peaks in at least one draw')
m('UnCopDraws', '20', 'random line assignments per position in the windows without stored channels')
m('UnTwaExclExpC', f1(REC['loop1']['E3']['exp']), 'expectation T>=5.5 with the TWA 3A windows also left out')
m('UnTwaExclPC', f2(REC['loop1']['E3']['P_pb']), '... its P')
json.dump(M, open(os.path.join(OUT, 'macros_N.json'), 'w'), indent=1)
with open(os.path.join(OUT, 'survey_numbers_round4930.tex'), 'w') as fh:
    fh.write('%% GENERATED by n_r49.py (v4.57 N, run 4930) -- do not hand-edit\n')
    for k, v in M.items():
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, v['value'].replace(',', '{,}'), v['meaning']))
print('macros: %d' % len(M))
for k, v in M.items():
    print('  \\%s = %s' % (k, v['value']))

# ---------------------------------------------------------------- Table 2 body (macros only)
TAB2 = r'''%% GENERATED by n_r49.py (run 4930) -- Table 2 body (W/I own the caption). Windows with line emission at the star left out of both counts.
\begin{tabular}{@{}lrrr@{}}
\hline
Count & $N$ & $\bar N$ & $P$ \\
\hline
\multicolumn{4}{@{}l}{\emph{Strongest feature in each window, away from the main molecular lines}} \\
\quad $T\ge5$ & \UnThrAObs & \UnThrAExp\ (\UnThrAExpLo--\UnThrAExpHi) & \UnThrAP \\
\quad $T\ge5.25$ & \UnThrBObs & \UnThrBExp\ (\UnThrBExpLo--\UnThrBExpHi) & \UnThrBP \\
\quad $T\ge5.5$ (peaks) & \UnThrCObs & \UnThrCExp\ (\UnThrCExpLo--\UnThrCExpHi) & \UnThrCP \\
\quad $T\ge5.75$ & \UnThrDObs & \UnThrDExp\ (\UnThrDExpLo--\UnThrDExpHi) & \UnThrDP \\
\multicolumn{4}{@{}l}{\emph{Away from the longer line list as well}} \\
\quad $T\ge5$ & \UnFullAObs & \UnFullAExp\ (\UnFullAExpLo--\UnFullAExpHi) & \UnFullAP \\
\quad $T\ge5.5$ & \UnFullCObs & \UnFullCExp\ (\UnFullCExpLo--\UnFullCExpHi) & \UnFullCP \\
\multicolumn{4}{@{}l}{\emph{Controls}} \\
\quad distant comparison stars, $T\ge5$ & \GnCsObs & \GnCsExp & -- \\
\quad distant comparison stars, $T\ge5.5$ & \GnCsTailObs & \UnCsExp & -- \\
\quad phase centres of star-free fields, $T\ge5$ & \UnPcAObs & \UnPcAExp & -- \\
\quad phase centres of star-free fields, $T\ge5.5$ & \UnPcCObs & \UnPcCExp & -- \\
\quad noise-only copies with at least \UnThrCObs{} peaks & -- & -- & \UnCopShare \\
\hline
\end{tabular}
'''
open(os.path.join(OUT, 'tab_counts_v49.tex'), 'w').write(TAB2)
print('written tab_counts_v49.tex')
