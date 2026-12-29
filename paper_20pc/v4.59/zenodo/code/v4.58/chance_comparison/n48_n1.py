#!/usr/bin/env python3
r"""v4.58 N N1/N2/N3: the matched counting rule on the saved maxima (rules_r48 N48-1..3).  Writes results/N/n1_r48.json + CSVs."""
import collections
import csv
import json
import os
import sys

import numpy as np
from scipy.special import gammainc
from scipy.stats import poisson

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import n48_core as NC  # noqa: E402

OUT = os.environ.get('N48_OUT', '<work>/SETI/review_r48/results/N')
os.makedirs(OUT, exist_ok=True)
REC = collections.OrderedDict()
W = NC.build()
KIN = NC.KIN
NSIM = KIN['nsim']
TH = (5.0, 5.25, 5.5, 5.75)
MK = ('pre', 'full')


def R(arr, th, est='R_lobo', tg='point'):
    return NSIM[arr]['%.2f' % min(th, 5.5)][est][tg]


# observed per window (main count rule; v4.47 values)
CF = list(csv.DictReader(open(NC.R47 + '/results/N/base46/cand_fap_r46.csv')))
OBSW = {}
for r in CF:
    if r['in_main'] == 'True':
        eb, rg = r['window'].split(' ')
        OBSW[(eb, round(float(rg.split('-')[0]), 3))] = dict(T=float(r['T']), star=r['star'], f=float(r['f_topo']))
OUTFULL = {(c['eb'], round(c['f_topo'], 4)): c['out_full'] for c in KIN['cands']}
for k_, o in OBSW.items():
    o['out_full'] = OUTFULL.get((k_[0], round(o['f'], 4)), True)


def obs_at(th, mk):
    return sum(1 for o in OBSW.values() if o['T'] >= th - 1e-9 and (mk == 'pre' or o['out_full']))


# ---------------------------------------------------------------- checks of the inputs
LOB = [w for w in W if w['T'] is not None]
REC['inputs'] = dict(n_windows=len(W), n_channels=len(LOB), n_scaled=sum(w['adkind'] == 'scaled' for w in W),
                     n_summary=sum(w['adkind'] == 'measured_summary' for w in W),
                     frames=dict(collections.Counter(w['frame_src'] for w in W)))
# star side from the same products: windows whose star maximum is >= 5 and outside the short list, vs the observed list
agree = dis = 0
dlist = []
for w in LOB:
    s_cnt = w['star_T'] >= 5.0 and not w['star_veto']['pre']
    o = OBSW.get(w['k'])
    o_cnt = o is not None
    if s_cnt == o_cnt:
        agree += 1
    else:
        dis += 1
        dlist.append(dict(k=list(w['k']), star=w['star'], star_T=w['star_T'], star_f=w['star_f'], veto=w['star_veto']['pre'],
                          obs_T=o['T'] if o else None))
REC['star_side_check'] = dict(agree=agree, differ=dis, rows=dlist)
print('star side from the same products: %d windows agree, %d differ' % (agree, dis))
for d in dlist:
    print('   ', d)

# coverage validation: share of off-star maxima >= 5 that fall in the mask vs the channel share in the mask
for mk in MK:
    num = den = 0
    cov_w = []
    for w in LOB:
        e = w['T'] >= 5.0
        num += (e & w['veto'][mk]).sum()
        den += e.sum()
        cov_w += [w['cov'][mk]] * int(e.sum())
    REC['coverage_%s' % mk] = dict(masked_share_of_maxima_T5=num / den, mean_cov_weighted=float(np.mean(cov_w)), n_maxima=int(den))
    print('%s: masked share of off-star maxima >= 5: %.3f (n %d); channel share in mask (same weighting) %.3f'
          % (mk, num / den, den, np.mean(cov_w)))

# per-window matched rates
EBS = sorted({w['eb'] for w in W})
EBI = {e: i for i, e in enumerate(EBS)}
NB = 4000
_g = np.random.default_rng(4730)
PICK = _g.integers(0, len(EBS), (NB, len(EBS)))
CNTEB = np.zeros((NB, len(EBS)))
for b in range(NB):
    CNTEB[b] = np.bincount(PICK[b], minlength=len(EBS))


# windows WITHOUT channel data (86 scaled + 17 summary): share of maxima vetoed.  Prestated: the channel share in the mask (cov).
# That rule FAILS its prestated validation (pooled masked share of off-star maxima >= 5 is 0.174 against 0.106 of channels: real
# extended line emission at off-star positions in CO-bright fields).  POSTHOC (adopted): the masked share of off-star maxima >= th
# measured in the full-product windows of the SAME star within 0.5 GHz (>= 10 maxima; else at T >= 5; else cov).  Bounds: v4.47
# level shares (lowest expectation) and no veto (highest).
ST_ = NC.ST
LOBW = [w for w in W if w['T'] is not None]


def sib_share(w, th, mk):
    sib = [s for s in LOBW if NC.norm(s['star']) == NC.norm(w['star']) and abs(s['lo'] - w['lo']) < 0.5]
    for t_ in (th, 5.0):
        num = sum(int((s['veto'][mk] & (s['T'] >= t_)).sum()) for s in sib)
        den = sum(int((s['T'] >= t_).sum()) for s in sib)
        if den >= 10:
            return num / den, 'sibling T>=%.2f (%d)' % (t_, den)
    return w['cov'][mk], 'channel share'


NCMODE = {'mode': 'sib'}


def nc_share(w, th, mk):
    md = NCMODE['mode']
    if md == 'cov':
        return w['cov'][mk]
    if md == 'none':
        return 0.0
    if md == 'v447':
        return ST_['ALEV']['%s|%.2f' % (mk, min(th, 5.75))][w['key']]
    return sib_share(w, th, mk)[0]


def rate(w, th, mk, basis='adopted'):
    if w['T'] is not None:
        T = w['T'] if basis == 'adopted' else w['Trec']
        return float(((T >= th) & ~w['veto'][mk]).mean())
    x = w['vad'] if basis == 'adopted' else w['vrec_']
    return float((x >= th).mean() * (1 - nc_share(w, th, mk)))


# record (all-positions) basis: max_rec channel per position
for w in W:
    w['vrec_'] = np.asarray(NC.ST['windows'][[x['key'] for x in NC.ST['windows']].index(w['key'])]['vrec'], float)
    if w['T'] is not None:
        d = json.load(open(os.path.join(NC.LOBO, NC.ST['windows'][[x['key'] for x in NC.ST['windows']].index(w['key'])]['lobo_file'])))
        mr = d['max_rec'][1:]
        w['Trec'] = np.array([m_[0] for m_ in mr], float)
        fr = NC.chanfreq(d, np.array([m_[1] for m_ in mr], float))
        w['veto_rec'] = {mk: NC.vetoed(fr, w['vb'], w['vs'], mk) for mk in MK}


def rate_rec(w, th, mk):
    if w['T'] is not None:
        return float(((w['Trec'] >= th) & ~w['veto_rec'][mk]).mean())
    return float((w['vrec_'] >= th).mean() * (1 - nc_share(w, th, mk)))


def nbar(th, mk, est='B', cond=False, sel=None):
    v = np.zeros(len(EBS))
    for w in W:
        if sel is not None and not sel(w):
            continue
        if cond and w['T'] is not None and w['star_veto'][mk] and w['star_T'] >= th:
            continue           # a real line wins this window at the star: no noise feature can count there
        if est == 'B':
            e = rate(w, th, mk) / R(w['array'], th, 'R_lobo')
        elif est == 'A':
            e = rate_rec(w, th, mk) / R(w['array'], th, 'R_record')
        else:
            e = rate(w, th, mk)
        v[EBI[w['eb']]] += e
    d = CNTEB @ v
    return float(v.sum()), d


ROWS = []
N1 = {}
for th in TH:
    for mk in MK:
        o = obs_at(th, mk)
        row = dict(threshold=th, list='short' if mk == 'pre' else 'full', found=o)
        for est, lab in (('B', 'matched'), ('A', 'matched_allpos'), ('U', 'matched_uncorr')):
            for cond in (False, True):
                e, d = nbar(th, mk, est, cond)
                key = lab + ('_cond' if cond else '')
                row[key] = e
                row[key + '_lo'] = float(np.percentile(d, 2.5))
                row[key + '_hi'] = float(np.percentile(d, 97.5))
                row[key + '_P'] = float(gammainc(o, d).mean()) if o else 1.0
                row[key + '_Pfix'] = float(poisson.sf(o - 1, e)) if o else 1.0
        ROWS.append(row)
        N1['%s|%.2f' % (mk, th)] = row
        print('T>=%.2f %-5s found %2d | matched %.2f (%.2f-%.2f) P %.4f fix %.4f | conditional %.2f P %.4f | all-pos %.2f P %.4f | uncorr %.2f'
              % (th, row['list'], o, row['matched'], row['matched_lo'], row['matched_hi'], row['matched_P'], row['matched_Pfix'],
                 row['matched_cond'], row['matched_cond_P'], row['matched_allpos'], row['matched_allpos_P'], row['matched_uncorr']))
REC['N1_rows'] = ROWS
NCV = {}
for md in ('cov', 'v447', 'none', 'sib'):
    NCMODE['mode'] = md
    for th in TH:
        for mk in MK:
            e, d = nbar(th, mk, 'B')
            o = obs_at(th, mk)
            NCV['%s|%s|%.2f' % (md, mk, th)] = dict(exp=e, lo=float(np.percentile(d, 2.5)), hi=float(np.percentile(d, 97.5)),
                                                   P=float(gammainc(o, d).mean()) if o else 1.0, Pfix=float(poisson.sf(o - 1, e)) if o else 1.0)
    print('no-channel windows as %-4s: T>=5 %.1f, T>=5.5 %.2f (%.2f-%.2f) P %.3f' % (md, NCV['%s|pre|5.00' % md]['exp'], NCV['%s|pre|5.50' % md]['exp'],
          NCV['%s|pre|5.50' % md]['lo'], NCV['%s|pre|5.50' % md]['hi'], NCV['%s|pre|5.50' % md]['P']))
NCMODE['mode'] = 'sib'
REC['N1_nochannel_variants'] = NCV
REC['sib_shares_5.50'] = [dict(k=list(w['k']), star=w['star'], share=sib_share(w, 5.5, 'pre')[0], how=sib_share(w, 5.5, 'pre')[1],
                               cov=w['cov']['pre'], rate=float((w['vad'] >= 5.5).mean())) for w in W if w['T'] is None]
with open(os.path.join(OUT, 'matched_counts_r48.csv'), 'w', newline='') as fh:
    wr = csv.DictWriter(fh, fieldnames=list(ROWS[0].keys()))
    wr.writeheader()
    [wr.writerow(r) for r in ROWS]

# windows without channel data: share of the expectation they carry
for th in (5.0, 5.5):
    e_all, _ = nbar(th, 'pre')
    e_nc, _ = nbar(th, 'pre', sel=lambda w: w['T'] is None)
    REC['no_channel_share_%.2f' % th] = dict(exp=e_nc, frac=e_nc / e_all)
    print('T>=%.2f: windows without channel data carry %.2f of %.2f' % (th, e_nc, e_all))
# conditional windows
REC['cond_windows'] = {('%.2f' % th): [dict(k=list(w['k']), star=w['star'], star_T=w['star_T']) for w in LOB
                                       if w['star_veto']['pre'] and w['star_T'] >= th] for th in TH}
print('windows where a line wins at the star (short list): ', {k: len(v) for k, v in REC['cond_windows'].items()})

# ---------------------------------------------------------------- copies (matched rule)
NDRAW = 20
rng = np.random.default_rng(4833)
thr = (5.0, 5.25, 5.5, 5.75)
cnt = {mk: {th: np.zeros((512, NDRAW), int) for th in thr} for mk in MK}
loud = {mk: np.zeros((512, NDRAW)) for mk in MK}
pertrial_p = {mk: {th: [] for th in thr} for mk in MK}
for w in W:
    for mk in MK:
        if w['T'] is not None:
            keep = ~w['veto'][mk]
            X = np.repeat(np.where(keep, w['T'], -np.inf)[:, None], NDRAW, 1)
        else:
            u = rng.random((512, NDRAW))
            X = np.where(u >= sib_share(w, 5.5, mk)[0], np.repeat(w['vad'][:, None], NDRAW, 1), -np.inf)
        for th in thr:
            cnt[mk][th] += (X >= th)
            pertrial_p[mk][th].append(float((X >= th).mean()))
        loud[mk] = np.maximum(loud[mk], X)
NS_ = 51.0
COP = {}
for mk in MK:
    o = obs_at(5.5, mk)
    c = cnt[mk][5.5]
    K = int((c >= o).sum())
    D = int((c >= o).any(1).sum())
    mean = float(c.mean())
    var = float(c.var())
    p_w = np.array(pertrial_p[mk][5.5])
    var_pb = float((p_w * (1 - p_w)).sum())
    vir = float((loud[mk] >= 5.88 - 1e-9).mean())
    COP[mk] = dict(obs=o, ge_obs=K, n=int(c.size), frac=K / c.size, distinct_sets=D, mean=mean, var=var, var_over_mean=var / mean,
                   pb_var=var_pb, overdispersion=var / var_pb, n_indep=NS_, floor=1 - 0.05 ** (1 / NS_),
                   q=[float(np.percentile(c, q)) for q in (50, 90, 99, 99.9)], loudest_ge_588=vir,
                   mean_by_th={('%.2f' % th): float(cnt[mk][th].mean()) for th in thr})
    print('copies %s: mean %.2f, >=%d in %d of %d (%.4f) from %d distinct position sets; var/mean %.2f (Poisson-binomial %.2f -> x%.2f); '
          'loudest unmatched >= 5.88 in %.3f' % (mk, mean, o, K, c.size, K / c.size, D, var / mean, var_pb / mean, var / var_pb, vir))
REC['copies'] = COP

# per-EB variance across copies (overdispersion by EB)
# ---------------------------------------------------------------- N3 tail bound
mu0 = 1.2                                            # comparison stars, T >= 5.5 (r47 \GnCsTailExp; 0 found)
mu0_exact = None
try:
    MB = json.load(open(NC.R47 + '/results/N/macros_N.json'))
    mu0 = float(MB['GnCsTailExp']['value'])
except Exception:
    pass
ul0 = float(poisson.ppf(0.95, 1) * 0 + 2.9957322735539909)    # 95 % upper limit on a Poisson mean for 0 events
f95 = ul0 / mu0
NB5 = N1['pre|5.50']['matched']
pred = f95 * NB5
REC['N3'] = dict(mu0=mu0, ul0=ul0, f95=f95, main_nbar=NB5, pred=pred, p_ge7=float(poisson.sf(6, pred)),
                 note='comparison stars 0 found vs mu0 at T>=5.5')
print('N3: 0 vs %.2f -> enhancement > %.2f excluded (95 %%); main sample at that bound %.1f, P(>=7) %.2f' % (mu0, f95, pred, poisson.sf(6, pred)))

# false-alarm calibration factors at each threshold (AS1.3)
CAL = {}
for arr in ('7m', '12m'):
    for th in ('5.00', '5.25', '5.50'):
        d = NSIM[arr][th]
        CAL['%s|%s' % (arr, th)] = dict(point=d['R_lobo']['point'], lo=d['R_lobo']['lo'], hi=d['R_lobo']['hi'], n_ctrl=d['n_ctrl'],
                                        n_star=d['n_star'], n_windows=NSIM[arr]['n_windows'])
REC['calibration'] = CAL
json.dump(REC, open(os.path.join(OUT, 'n1_r48.json'), 'w'), indent=1, default=float)
print('written', os.path.join(OUT, 'n1_r48.json'))
