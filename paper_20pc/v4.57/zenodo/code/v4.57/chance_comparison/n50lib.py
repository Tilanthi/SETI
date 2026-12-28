#!/usr/bin/env python3
r"""r50-N generator (prefix \Wn, run 5030) — rules_r50 N50-1..5, LINEFREQ per the note ruling of 22:49Z/22:52Z.
Reuses the r49 machinery unchanged (n49lib.py = n_r49.py; r49 numbers reproduced byte-identically first).
Scopes
  r49  386 windows; windows without stored blank-sky channels use the r49 random line assignment (old values)
  sub  287 windows with stored channels only (the line test as at the star, no imputation)  -> the paper's result
  none / all  386 windows, no-channel windows' features all off / all on the lines (the bracket for the missing windows)
Analyses: headline counts, NOISERANGE (alternative noise estimates), INDEP (independent beams; estimation error of N̄; the
blank-sky tail), PHASE (star within 0.1 beam of the phase centre, apparent position; the star-free control).
Writes results/N/{n_r50.json, survey_numbers_round5030.tex, macros_N.json, indep_r50.csv, phase_r50.csv, n49lib.log}.
Run: python3 n_r50.py  (~1 min)."""
import collections
import contextlib
import csv
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
R50 = '<work>/SETI/review_r50'
OUT = os.environ.get('N50_OUT', R50 + '/results/N')
os.makedirs(OUT, exist_ok=True)
os.environ.setdefault('N_LOBO_DIR', '<work>/SETI/review_r49/tmpN/lobo_merged')
os.environ['N49_OUT'] = os.environ.get('N50LIB_TMP', '<work>/SETI/review_r51/tmpN/n49lib_out')  # r51: only change (scratch path)

import numpy as np                                   # noqa: E402
from scipy.stats import beta as _beta, poisson, binom   # noqa: E402
import n48_core as NC                                # noqa: E402

_buf = io.StringIO()
with contextlib.redirect_stdout(_buf):
    import n49lib as L                               # noqa: E402  (whole r49 analysis, unchanged inputs)
open(os.path.join(OUT, 'n49lib.log'), 'w').write(_buf.getvalue())

W, EXC = L.W, L.EXC
REC = collections.OrderedDict()
CNT = [w for w in W if w['key'] not in EXC['E1']]
SUB = [w for w in CNT if w['T'] is not None]
NOCH = [w for w in CNT if w['T'] is None]
LOB = [w for w in W if w['T'] is not None]
INSUB = {w['k'] for w in SUB}
REC['n_windows'], REC['n_counted'], REC['n_sub'], REC['n_nochannel'] = len(W), len(CNT), len(SUB), len(NOCH)
print('%d windows; %d counted; %d with stored channels; %d without' % (len(W), len(CNT), len(SUB), len(NOCH)))


# ---------------------------------------------------------------- counts by scope
def obs(th, mk, scope):
    return sum(1 for k, o in L.OBSW.items() if o['T'] >= th - 1e-9 and (mk == 'pre' or o['out_full'])
               and (scope != 'sub' or k in INSUB))


def rate(w, th, mk, scope, est='B'):
    if w['T'] is None:
        if scope == 'sub':
            return None
        if scope == 'all':
            return 0.0
        return L.wrate(w, th, mk, est, 'none' if scope == 'none' else 'sib')
    return L.wrate(w, th, mk, est)


def ev(th, mk, scope, est='B'):
    ps, ei = [], []
    v = np.zeros(len(L.EBS))
    for w in CNT:
        p = rate(w, th, mk, scope, est)
        if p is None:
            continue
        ps.append(p)
        ei.append(L.EBI[w['eb']])
        v[L.EBI[w['eb']]] += p
    o = obs(th, mk, scope)
    d = L.CNTEB @ v
    lo, hi = float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))
    return dict(found=o, exp=float(v.sum()), lo=lo, hi=hi, P=L.pb_tail(ps, ei, o), n_windows=len(ps),
                P_boot_lo=float(poisson.sf(o - 1, lo)), P_boot_hi=float(poisson.sf(o - 1, hi)))


TAB = {}
for scope in ('r49', 'sub', 'none', 'all'):
    for th in (5.0, 5.25, 5.5, 5.75):
        for mk in ('pre', 'full'):
            TAB['%s|%s|%.2f' % (scope, mk, th)] = r = ev(th, mk, scope)
            if th in (5.0, 5.5):
                print('%-4s %-4s T>=%.2f found %2d exp %6.3f (%.2f-%.2f) P %.4f [%d windows]'
                      % (scope, mk, th, r['found'], r['exp'], r['lo'], r['hi'], r['P'], r['n_windows']))
# reproduction of r49 inside this generator, and of X's subset numbers
assert abs(TAB['r49|pre|5.50']['exp'] - 3.4800780) < 1e-6 and abs(TAB['r49|pre|5.00']['exp'] - 36.674697) < 1e-5
assert abs(TAB['r49|pre|5.50']['P'] - L.TAB['E1|pre|5.50']['P_pb']) < 1e-12
X = json.load(open(R50 + '/results/X/linefreq_r50.json'))['table']
XCHK = {}
for k_, kx in (('sub|pre|5.00', 'subset_with_channels|pre|5.00'), ('sub|pre|5.50', 'subset_with_channels|pre|5.50'),
               ('none|pre|5.50', 'none_on_line|pre|5.50'), ('all|pre|5.50', 'all_on_line|pre|5.50')):
    if kx in X:
        XCHK[k_] = dict(N=TAB[k_]['exp'], X=X[kx]['exp'], dN=TAB[k_]['exp'] - X[kx]['exp'], foundN=TAB[k_]['found'],
                        foundX=X[kx]['found'], PN=TAB[k_]['P'], PX=X[kx]['P'])
REC['x_check'] = XCHK
print('independent check against X:', {k: (round(v['dN'], 6), v['foundN'], v['foundX'], round(v['PN'] - v['PX'], 6)) for k, v in XCHK.items()})
REC['table'] = TAB

# ---------------------------------------------------------------- N50-3 NOISERANGE
NR = {}
for scope in ('sub', 'r49'):
    for th in (5.0, 5.5):
        rows = {}
        for est in ('B', 'A'):
            mds = ('sib', 'cov', 'v447', 'none') if scope == 'r49' else ('sib',)
            for md in mds:
                if scope == 'r49':
                    r = L.evaluate(th, 'pre', 'E1', est, md)
                    rows['%s|%s' % (est, md)] = dict(exp=r['exp'], P=r['P_pb'])
                else:
                    r = ev(th, 'pre', 'sub', est)
                    rows[est] = dict(exp=r['exp'], P=r['P'])
        b = TAB['%s|pre|%.2f' % (scope, th)]
        es = [x['exp'] for x in rows.values()]
        Ps = [x['P'] for x in rows.values()]
        NR['%s|%.2f' % (scope, th)] = dict(rows=rows, exp_lo=min(es), exp_hi=max(es), P_lo=min(Ps), P_hi=max(Ps),
                                           P_all_lo=min(Ps + [b['P_boot_lo'], b['P_boot_hi']]),
                                           P_all_hi=max(Ps + [b['P_boot_lo'], b['P_boot_hi']]))
        print('NOISERANGE %s T>=%.2f: exp %.2f-%.2f  P %.3f-%.3f (with bootstrap ends %.3f-%.3f) %s'
              % (scope, th, min(es), max(es), min(Ps), max(Ps), NR['%s|%.2f' % (scope, th)]['P_all_lo'],
                 NR['%s|%.2f' % (scope, th)]['P_all_hi'], {k: round(v['exp'], 2) for k, v in rows.items()}))
for scope in ('sub', 'r49'):
    NR[scope + '|holds'] = bool(NR[scope + '|5.00']['P_lo'] >= 0.05)
REC['noiserange'] = NR

# ---------------------------------------------------------------- N50-2 INDEP
SB = np.array([0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 3.0, 1e9])
NBIN = len(SB) - 1
iu0, iu1 = np.triu_indices(512, 1)
BIN = {w['key']: np.searchsorted(SB, np.hypot(w['dl'][iu0] - w['dl'][iu1], w['dm'][iu0] - w['dm'][iu1]) / w['syn_pb'],
                                 side='right') - 1 for w in LOB}


def geom(w):
    r = np.hypot(w['dl'], w['dm']) / w['syn_pb']
    return float(np.pi * (r.max() ** 2 - r.min() ** 2) / 1.1331), float(r.min()), float(r.max())


GEO = {w['key']: geom(w) for w in LOB}
ARR = ('7m', '12m')
GMED = {a: float(np.median([GEO[w['key']][0] for w in LOB if w['array'] == a])) for a in ARR}
GRNG = {a: (float(np.min([GEO[w['key']][0] for w in LOB if w['array'] == a])),
            float(np.max([GEO[w['key']][0] for w in LOB if w['array'] == a]))) for a in ARR}
RIO = {a: (float(np.median([GEO[w['key']][1] for w in LOB if w['array'] == a])),
           float(np.median([GEO[w['key']][2] for w in LOB if w['array'] == a]))) for a in ARR}
RHO = {}
for a in ARR:
    ws = [w for w in SUB if w['array'] == a]
    num, npr = np.zeros(NBIN), np.zeros(NBIN)
    for w in ws:
        z = (w['T'] - w['T'].mean()) / max(w['T'].std(), 1e-12)
        b = BIN[w['key']]
        num += np.bincount(b, weights=z[iu0] * z[iu1], minlength=NBIN)
        npr += np.bincount(b, minlength=NBIN)
    RHO[(a, 'T')] = np.where(npr > 0, num / np.maximum(npr, 1), 0.0)
    RHO[(a, 'pairs')] = npr
    for th in (5.0, 5.5):
        nb_, vs_ = np.zeros(NBIN), np.zeros(NBIN)
        for w in ws:
            x = ((w['T'] >= th) & ~w['veto']['pre']).astype(float)
            p = x.mean()
            b = BIN[w['key']]
            npw = np.bincount(b, minlength=NBIN)
            nb_ += np.bincount(b, weights=x[iu0] * x[iu1], minlength=NBIN) - p * p * npw
            vs_ += p * (1 - p) * npw
        RHO[(a, th)] = np.where(vs_ > 0, nb_ / np.maximum(vs_, 1e-30), 0.0)
    for t_ in ('T', 5.0, 5.5):
        print('%-3s rho(%s) by separation (beams %s): %s' % (a, t_, '/'.join('%g' % x for x in SB[:-1]),
                                                           ' '.join('%.2f' % x for x in RHO[(a, t_)])))


def rho_use(a, th):
    r = np.clip(RHO[(a, th)], 0, 1).copy()
    r[-1] = 0.0
    return r


NEFF = {(w['key'], th): float(512 ** 2 / (512 + 2 * rho_use(w['array'], th)[BIN[w['key']]].sum())) for w in LOB for th in (5.0, 5.5)}
NEMED = {(a, th): float(np.median([NEFF[(w['key'], th)] for w in LOB if w['array'] == a])) for a in ARR for th in (5.0, 5.5)}


def n_ind(w, th):
    if w['T'] is None:
        return min(GMED[w['array']], NEMED[(w['array'], th)])
    return min(GEO[w['key']][0], NEFF[(w['key'], th)])


IND = {}
for scope in ('sub', 'r49'):
    for th in (5.0, 5.5):
        var = var_naive = 0.0
        by_arr = collections.Counter()
        for w in CNT:
            if scope == 'sub' and w['T'] is None:
                continue
            Rw = L.R(w['array'], th, 'R_lobo')
            p = L.wrate(w, th, 'pre', 'U')
            v = p * (1 - p) / n_ind(w, th) / Rw ** 2
            var += v
            var_naive += p * (1 - p) / 512 / Rw ** 2
            by_arr[w['array']] += v
        h = TAB['%s|pre|%.2f' % (scope, th)]
        s = float(np.sqrt(var))
        lo = h['exp'] - np.hypot(h['exp'] - h['lo'], 1.96 * s)
        hi = h['exp'] + np.hypot(h['hi'] - h['exp'], 1.96 * s)
        IND['%s|%.2f' % (scope, th)] = d = dict(sigma=s, sigma_naive=float(np.sqrt(var_naive)), var_share_7m=float(by_arr['7m'] / var),
                                                lo=float(lo), hi=float(hi), P_at_lo=float(poisson.sf(h['found'] - 1, lo)),
                                                P_at_hi=float(poisson.sf(h['found'] - 1, hi)))
        print('INDEP %-3s T>=%.2f: sigma %.3f (if 512 independent %.3f; 7 m share of variance %.2f) -> %.2f-%.2f (bootstrap alone '
              '%.2f-%.2f); P at the ends %.3f-%.3f' % (scope, th, s, d['sigma_naive'], d['var_share_7m'], lo, hi, h['lo'], h['hi'],
                                                      d['P_at_hi'], d['P_at_lo']))
REC['indep'] = dict(geom_median=GMED, geom_range=GRNG, annulus_radii_beams_median=RIO,
                    neff_median={'%s|%.2f' % k: v for k, v in NEMED.items()}, sep_bins=SB[:-1].tolist(),
                    rho={'%s|%s' % (a, t): RHO[(a, t)].tolist() for a in ARR for t in ('T', 5.0, 5.5)},
                    pairs={a: RHO[(a, 'pairs')].tolist() for a in ARR}, N=IND,
                    n_7m=sum(w['array'] == '7m' for w in LOB), n_12m=sum(w['array'] == '12m' for w in LOB))
print('beams per annulus: 7 m median %.0f (%.0f-%.0f), 12 m median %.0f (%.0f-%.0f); measured n_eff(T>=5) median 7 m %.0f, 12 m %.0f'
      % (GMED['7m'], *GRNG['7m'], GMED['12m'], *GRNG['12m'], NEMED[('7m', 5.0)], NEMED[('12m', 5.0)]))
with open(os.path.join(OUT, 'indep_r50.csv'), 'w', newline='') as fh:
    wr = csv.writer(fh)
    wr.writerow(['key', 'eb', 'star', 'array', 'counted', 'geom_beams', 'r_in_beams', 'r_out_beams', 'n_eff_T5', 'n_eff_T55'])
    for w in LOB:
        g = GEO[w['key']]
        wr.writerow([w['key'], w['eb'], w['star'], w['array'], w['key'] not in EXC['E1'], '%.1f' % g[0], '%.2f' % g[1], '%.2f' % g[2],
                     '%.1f' % NEFF[(w['key'], 5.0)], '%.1f' % NEFF[(w['key'], 5.5)]])


# ---------------------------------------------------------------- blank-sky surveys (copies) by scope, deterministic
def survey_counts(scope, th=5.5, mk='pre'):
    c = np.zeros(512, int)
    loud = np.full(512, -np.inf)
    for w in CNT:
        if w['T'] is not None:
            x = np.where(~w['veto'][mk], w['T'], -np.inf)
        elif scope == 'none':
            x = w['vad']
        else:
            continue                                   # sub / all: no-channel windows contribute nothing
        c += (x >= th)
        loud = np.maximum(loud, x)
    return c, loud


def copies_neff(windows):
    num = np.zeros(iu0.size)
    den = 0.0
    for w in windows:
        p = float(((w['T'] >= 5.5) & ~w['veto']['pre']).mean())
        v = p * (1 - p)
        if v == 0:
            continue
        num += v * rho_use(w['array'], 5.5)[BIN[w['key']]]
        den += v
    return float(512 ** 2 / (512 + 2 * (num / den).sum()))


TAIL = {}
NE_SUB = copies_neff(SUB)
for scope, need in (('sub', None), ('none', 7), ('all', 7)):
    c, loud = survey_counts(scope)
    o = need or TAB['%s|pre|5.50' % scope]['found']
    K = int((c >= o).sum())
    sh = K / 512.0
    ke = int(round(sh * NE_SUB))
    lo = float(_beta.ppf(0.025, ke, NE_SUB - ke + 1)) if ke > 0 else 0.0
    hi = float(_beta.ppf(0.975, ke + 1, NE_SUB - ke))
    c5, _ = survey_counts(scope, 5.0)
    TAIL[scope] = dict(obs=o, K=K, share=sh, n_eff=NE_SUB, lo512=lo * 512, hi512=hi * 512, lo=lo, hi=hi, mean_peaks=float(c.mean()),
                       mean_feat=float(c5.mean()), K_ge7=int((c >= 7).sum()), vir=float((loud >= 5.88 - 1e-9).mean()),
                       K_feat_ge_obs5=int((c5 >= TAB['%s|pre|5.00' % scope]['found']).sum()))
    print('TAIL %-4s: %d of 512 blank-sky surveys with >= %d peaks (95%% %.0f-%.0f, n_eff %.0f); >=7: %d; mean peaks %.2f, features %.1f; '
          '61 Vir-strength %.2f; surveys with >= found features %d' % (scope, K, o, lo * 512, hi * 512, NE_SUB, TAIL[scope]['K_ge7'],
                                                                      c.mean(), c5.mean(), TAIL[scope]['vir'], TAIL[scope]['K_feat_ge_obs5']))
TAIL['r49'] = dict(K_any=L.REC['loop1']['sets_any'], K_mean=float(((L.cnt['pre'][5.5] >= 7).sum(0)).mean()),
                   share=L.REC['copies']['pre']['share'], vir=L.REC['copies']['pre']['loudest_ge_588'])
REC['tail'] = TAIL

# ---------------------------------------------------------------- N50-5 PHASE (apparent stellar position, as the r48 re-extraction)
from astropy.coordinates import get_body_barycentric   # noqa: E402
from astropy.time import Time                           # noqa: E402
import astropy.units as u                               # noqa: E402
CH = NC.CHAIN
PB = json.load(open(os.path.join(CH, 'pbaudit_v408/pbgeom.json')))
EPOCH = json.load(open(os.path.join(CH, 'epochs_v386.json')))['mjd']
AMETA = json.load(open(os.path.join(CH, 'archive_meta_v381.json')))['ebs']
RG = {(r['eb'], round(r['lo'], 2)): r for r in json.load(open(os.path.join(CH, 'ringgeom_r27.json')))['rows']}
byeb = collections.defaultdict(list)
for r in PB:
    byeb[r['_stem'].rsplit('_spw', 1)[0]].append(r)
_EARTH = {}


def app_offset(eb, star, fGHz):
    """(apparent, catalogue-at-epoch) offset of the star from the phase centre, arcsec. pbgeom t1 = barycentric at epoch."""
    c_ = byeb.get(eb, [])
    c2 = [r for r in c_ if NC.norm(r['star_name'])[:6] == NC.norm(star)[:6]] or c_
    if not c2:
        return None, None
    r = min(c2, key=lambda r: abs(r['freqmed'] / 1e9 - fGHz))
    bary = float(np.hypot(r['l_star'], r['m_star']) * 206264.806)
    if eb not in EPOCH or not r.get('parallax'):
        return None, bary
    if eb not in _EARTH:
        _EARTH[eb] = get_body_barycentric('earth', Time(EPOCH[eb], format='mjd')).xyz.to(u.au).value
    a, d = np.radians(r['t1_ra']), np.radians(r['t1_dec'])
    D = 206264.806 / (r['parallax'] / 1e3)
    v = D * np.array([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)]) - _EARTH[eb]
    v /= np.linalg.norm(v)
    A, Dd = np.arctan2(v[1], v[0]), np.arcsin(v[2])
    a0, d0 = r['phase_ra'], r['phase_dec']
    l_ = np.cos(Dd) * np.sin(A - a0)
    m_ = np.sin(Dd) * np.cos(d0) - np.cos(Dd) * np.sin(d0) * np.cos(A - a0)
    return float(np.hypot(l_, m_) * 206264.806), bary


def syn_of(w):
    if w.get('syn'):
        return w['syn'], 'products'
    g = RG.get((w['eb'], round(w['lo'], 2)))
    if g and g.get('syn_arcsec'):
        return float(g['syn_arcsec']), 'ringgeom'
    sib = [x for x in W if x['eb'] == w['eb'] and x.get('syn')]
    if sib:
        return float(np.median([x['syn'] for x in sib])), 'same EB'
    sib = [x for x in W if x['star'] == w['star'] and x['array'] == w['array'] and x.get('syn')]
    if sib:
        return float(np.median([x['syn'] for x in sib])), 'same star'
    a = AMETA.get(w['eb'], {}).get('s_resolution_arcsec')
    if a:
        return float(a), 'archive resolution'
    return float('nan'), 'none'


PH = []
for w in W:
    oa, ob_ = app_offset(w['eb'], w['star'], 0.5 * (w['lo'] + w['hi']))
    s, src = syn_of(w)
    PH.append(dict(key=w['key'], k=w['k'], eb=w['eb'], star=w['star'], array=w['array'], counted=w['key'] not in EXC['E1'],
                   channels=w['T'] is not None, off_app_arcsec=oa, off_bary_arcsec=ob_, syn_arcsec=s, syn_src=src,
                   off_beams=(oa / s) if (oa is not None and s > 0) else float('nan'),
                   off_beams_bary=(ob_ / s) if (ob_ is not None and s > 0) else float('nan')))
# check: the seven peaks against the r48 re-extraction offsets
O7 = list(csv.DictReader(open('<work>/SETI/review_r48/results/N/offsets_seven_r48.csv')))
chk7 = []
for o in O7:
    f = float(o['f_topo_GHz'])
    p = [x for x, w in zip(PH, W) if w['eb'] == o['eb'] and w['lo'] - 0.01 <= f <= w['hi'] + 0.01][0]
    chk7.append(dict(star=o['star'], r48=float(o['off_arcsec']), here=p['off_app_arcsec'], beams=p['off_beams']))
ob = np.array([p['off_beams'] for p in PH])
cm = np.array([p['counted'] for p in PH])
ar = np.array([p['array'] for p in PH])
near = ob < 0.1
PHR = dict(n_all=len(PH), n_nan=int((~np.isfinite(ob)).sum()), n_near=int(near.sum()), frac_all=float(near.mean()),
           n_counted=int(cm.sum()), n_near_counted=int(near[cm].sum()), frac_counted=float(near[cm].mean()),
           frac_7m=float(near[ar == '7m'].mean()), frac_12m=float(near[ar == '12m'].mean()),
           frac_bary_all=float((np.array([p['off_beams_bary'] for p in PH]) < 0.1).mean()),
           n_ge1=int((ob >= 1).sum()), n_ge3=int((ob >= 3).sum()), check_seven=chk7)
NEAR = {p['k'] for p in PH if p['off_beams'] < 0.1}
for scope in ('sub', 'r49'):
    for th in (5.0, 5.5):
        e_near = e_tot = 0.0
        for w in CNT:
            p = rate(w, th, 'pre', scope)
            if p is None:
                continue
            e_tot += p
            e_near += p * (w['k'] in NEAR)
        sh = e_near / e_tot
        f_ = [k for k, o in L.OBSW.items() if o['T'] >= th - 1e-9 and (scope != 'sub' or k in INSUB)]
        n_ = sum(k in NEAR for k in f_)
        PHR['%s|%.2f' % (scope, th)] = dict(share_expected_near=sh, found=len(f_), found_near=n_, expected_near=sh * len(f_),
                                            P_all_near=float(sh ** len(f_)), P_ge_found_near=float(binom.sf(n_ - 1, len(f_), sh)))
        print('PHASE %-3s T>=%.2f: windows near the phase centre carry %.0f %% of the expectation; found %d of %d near (expected %.1f); '
              'P(all near) %.3f' % (scope, th, 100 * sh, n_, len(f_), sh * len(f_), sh ** len(f_)))
pc = L.REC['pc']
h55 = TAB['sub|pre|5.50']
art = pc['exp55'] + pc['n_windows'] * (h55['found'] - h55['exp']) / h55['n_windows']
PHR.update(ctrl_windows=pc['n_windows'], ctrl_ebs=pc['n_ebs'], ctrl_exp5=pc['exp5'], ctrl_obs5=pc['pc5'], ctrl_exp55=pc['exp55'],
           ctrl_obs55=pc['pc55'], ctrl_exp55_if_artefact=float(art), ctrl_P_le_obs_noise=float(poisson.cdf(pc['pc55'], pc['exp55'])),
           ctrl_P_le_obs_artefact=float(poisson.cdf(pc['pc55'], art)))
REC['phase'] = PHR
print('PHASE: star (apparent position) within 0.1 beam of the phase centre in %d of %d windows (%.0f %%; counted %d/%d; 7 m %.0f %%, '
      '12 m %.0f %%; catalogue-at-epoch convention %.0f %%); >=1 beam %d, >=3 beams %d' % (PHR['n_near'], PHR['n_all'], 100 * PHR['frac_all'],
      PHR['n_near_counted'], PHR['n_counted'], 100 * PHR['frac_7m'], 100 * PHR['frac_12m'], 100 * PHR['frac_bary_all'], PHR['n_ge1'],
      PHR['n_ge3']))
print('seven-peak offsets r48 vs here (arcsec):', [(c['star'], round(c['r48'], 4), round(c['here'], 4)) for c in chk7])
print('control: %d windows / %d EBs; peaks expected %.2f, %.2f if a phase-centre effect made the whole excess; found %d; P(<=found) %.2f vs %.2f'
      % (pc['n_windows'], pc['n_ebs'], pc['exp55'], art, pc['pc55'], PHR['ctrl_P_le_obs_noise'], PHR['ctrl_P_le_obs_artefact']))
with open(os.path.join(OUT, 'phase_r50.csv'), 'w', newline='') as fh:
    wr = csv.DictWriter(fh, fieldnames=[k for k in PH[0] if k != 'k'])
    wr.writeheader()
    [wr.writerow({k: v for k, v in p.items() if k != 'k'}) for p in PH]
# together, and all three sets; Poisson on the summed expectation (per-window probabilities of the control sets are not in this
# machinery); other observations from X (results/X/otherwin_r50.json, windows read at the star), comparison stars from r47 (GnCs*).
OW = json.load(open(R50 + '/results/X/otherwin_r50.json'))
G47 = json.load(open(NC.R47 + '/results/N/macros_N.json'))
ow5, ow55 = OW['at_star|T5.00'], OW['at_star|T5.50']
cs5o, cs5e = int(G47['GnCsObs']['value']), float(G47['GnCsExp']['value'])
cs55o, cs55e = int(G47['GnCsTailObs']['value']), float(G47['GnCsTailExp']['value'])
CTL = {}
for end in ('lo', 'hi'):
    e5 = ow5['exp_' + end] + cs5e
    e55 = ow55['exp_' + end] + cs55e
    o5 = ow5['found_off_short'] + cs5o
    o55 = ow55['found_off_short'] + cs55o
    a5 = e5 + TAB['sub|pre|5.00']['exp']
    a55 = e55 + TAB['sub|pre|5.50']['exp']
    A5 = o5 + TAB['sub|pre|5.00']['found']
    A55 = o55 + TAB['sub|pre|5.50']['found']
    CTL[end] = dict(ctl_feat_obs=o5, ctl_feat_exp=e5, ctl_feat_P_le=float(poisson.cdf(o5, e5)),
                    ctl_peak_obs=o55, ctl_peak_exp=e55, ctl_peak_P_le=float(poisson.cdf(o55, e55)),
                    all_feat_obs=A5, all_feat_exp=a5, all_feat_P_ge=float(poisson.sf(A5 - 1, a5)), all_feat_P_le=float(poisson.cdf(A5, a5)),
                    all_peak_obs=A55, all_peak_exp=a55, all_peak_P_ge=float(poisson.sf(A55 - 1, a55)))
REC['controls_combined'] = dict(other=dict(n=ow5['n'], f5=ow5['found_off_short'], e5=(ow5['exp_lo'], ow5['exp_hi']),
                                           f55=ow55['found_off_short'], e55=(ow55['exp_lo'], ow55['exp_hi'])),
                                comparison=dict(n=int(G47['GnCsWin']['value']), f5=cs5o, e5=cs5e, f55=cs55o, e55=cs55e), ends=CTL)
for end, c_ in CTL.items():
    print('CONTROLS (%s): features %d vs %.1f, P(<=) %.3f; peaks %d vs %.2f, P(<=) %.3f | all three sets: features %d vs %.1f '
          'P(>=) %.2f P(<=) %.2f; peaks %d vs %.2f P(>=) %.2f' % (end, c_['ctl_feat_obs'], c_['ctl_feat_exp'], c_['ctl_feat_P_le'],
          c_['ctl_peak_obs'], c_['ctl_peak_exp'], c_['ctl_peak_P_le'], c_['all_feat_obs'], c_['all_feat_exp'], c_['all_feat_P_ge'],
          c_['all_feat_P_le'], c_['all_peak_obs'], c_['all_peak_exp'], c_['all_peak_P_ge']))
# the window-drop rule as recorded (N46-10 test, k46_r46.py): searched windows in which more than half the blank-sky maxima reach T = 6
DROP = [dict(star=w['star'], eb=w['eb'], lo=w['lo'], array=w['array'], share=float((w['vad'] >= 6.0).mean()))
        for w in W if float((w['vad'] >= 6.0).mean()) > 0.5]
REC['window_drop'] = DROP
print('window-drop rule fires in %d searched window(s): %s' % (len(DROP), DROP))
# ---------------------------------------------------------------- N50-6 POSTHOC (panel loop 9): controls separately, scaled survey
# expectation, the controls as a phase-centre test, abstract peak range
r_ctl = CTL['lo']['ctl_feat_obs'] / (0.5 * (CTL['lo']['ctl_feat_exp'] + CTL['hi']['ctl_feat_exp']))


def ev_scaled(th, scope, k):
    ps, ei = [], []
    for w in CNT:
        p = rate(w, th, 'pre', scope)
        if p is None:
            continue
        ps.append(min(1.0, k * p))
        ei.append(L.EBI[w['eb']])
    o = obs(th, 'pre', scope)
    return dict(exp=float(sum(ps)), found=o, P=L.pb_tail(ps, ei, o))


SC = {sc: ev_scaled(5.5, sc, r_ctl) for sc in ('sub', 'all', 'none')}
ctl55 = 0.5 * (CTL['lo']['ctl_peak_exp'] + CTL['hi']['ctl_peak_exp'])
split = TAB['sub|pre|5.50']['exp'] / (TAB['sub|pre|5.50']['exp'] + ctl55)
split_sc = SC['sub']['exp'] / (SC['sub']['exp'] + r_ctl * ctl55)
# phase-centre offsets of the control windows (apparent, as N50-5; beam = archive resolution)
OWR = [r for r in csv.DictReader(open(R50 + '/results/X/otherwin_windows_r50.csv')) if r['rclass'] in ('limit', 'no_response')]
CSR = [r for r in json.load(open(NC.R47 + '/results/N/ctrlstars_n47.json'))['rows'] if r['cls'] == 'A' and r['status'] == 'ok']


# control windows: no epochs / beams in the record for these EBs, so the offset is the searched position from the phase centre in
# arcsec (other observations: X ow_extract l_star, m_star; comparison stars: pbgeom), the convention of the stored search positions.
_OWX = {(x['eb'], round(x['nu_lo'], 2)): x for x in json.load(open(R50 + '/results/X/ow_extract.json'))}
offo = np.array([np.hypot(_OWX[(r['eb'], round(float(r['nu_lo']), 2))]['l_star'], _OWX[(r['eb'], round(float(r['nu_lo']), 2))]['m_star'])
                 * 206264.806 for r in OWR])
offc = []
for r in CSR:
    c_ = byeb[r['eb']]
    z = min(c_, key=lambda q: abs(q['freqmed'] / 1e9 - 0.5 * (r['lo'] + r['hi'])))
    offc.append(float(np.hypot(z['l_star'], z['m_star']) * 206264.806))
offc = np.array(offc)
CTL_NEAR_AS = 0.2
n_near_ctl = int((offo <= CTL_NEAR_AS).sum() + (offc <= CTL_NEAR_AS).sum())
exc_pw = (TAB['sub|pre|5.50']['found'] - TAB['sub|pre|5.50']['exp']) / TAB['sub|pre|5.50']['n_windows']
art_ctl = ctl55 + exc_pw * n_near_ctl
REC['loop9'] = dict(ratio=r_ctl, scaled=SC, split_P=float(split ** TAB['sub|pre|5.50']['found']),
                    split_P_scaled=float(split_sc ** TAB['sub|pre|5.50']['found']),
                    ctl_peak_exp=ctl55, ctl_peak_P0=float(poisson.pmf(0, ctl55)),
                    ctl_offsets=dict(other_n=len(OWR), other_near=int((offo <= CTL_NEAR_AS).sum()), other_max_as=float(offo.max()),
                                     comp_n=len(CSR), comp_near=int((offc <= CTL_NEAR_AS).sum()), comp_median_as=float(np.median(offc)),
                                     near_as=CTL_NEAR_AS),
                    artefact_ctl_exp=float(art_ctl), artefact_ctl_P0=float(poisson.pmf(0, art_ctl)),
                    abstract_P=(NR['sub|5.50']['rows']['B']['P'], NR['sub|5.50']['rows']['A']['P']))
print('LOOP9: ratio %.3f; survey peaks scaled: sub %.2f P(>=%d) %.4f | all %.2f P(>=%d) %.4f | none %.2f P %.4f'
      % (r_ctl, SC['sub']['exp'], SC['sub']['found'], SC['sub']['P'], SC['all']['exp'], SC['all']['found'], SC['all']['P'],
         SC['none']['exp'], SC['none']['P']))
print('LOOP9: control peaks exp %.2f P(0) %.3f; split all-at-stars %.3f (scaled %.3f); control offsets: other %d/%d near (%d known), '
      'comparison %d/%d near (%d); artefact -> control exp %.2f, P(0) %.4f; abstract P %.3f-%.3f'
      % (ctl55, poisson.pmf(0, ctl55), REC['loop9']['split_P'], REC['loop9']['split_P_scaled'], int((offo <= CTL_NEAR_AS).sum()), len(OWR),
         len(OWR), int((offc <= CTL_NEAR_AS).sum()), len(CSR), len(CSR), art_ctl, poisson.pmf(0, art_ctl),
         *REC['loop9']['abstract_P']))
# ---------------------------------------------------------------- N50-7 POSTHOC (panel loop 10): does the phase centre read below blank sky?
from scipy.stats import chi2 as _chi2   # noqa: E402
PCR = json.load(open('<work>/SETI/review_r48/results/N/pc_starfree_r48.json'))['combined_primary']


def garwood(n):
    return (0.5 * _chi2.ppf(0.025, 2 * n) if n > 0 else 0.0, 0.5 * _chi2.ppf(0.975, 2 * n + 2))


ow_, cs_ = REC['controls_combined']['other'], REC['controls_combined']['comparison']
L10 = {}
for th, b, owo, owe, cso, cse in ((5.0, 'ge5', ow_['f5'], 0.5 * sum(ow_['e5']), cs_['f5'], cs_['e5']),
                                  (5.5, 'ge5.5', ow_['f55'], 0.5 * sum(ow_['e55']), cs_['f55'], cs_['e55'])):
    sfo, sfe = PCR[b]['pc'], PCR[b]['pc_exp']
    o_, e_ = sfo + owo + cso, sfe + owe + cse
    g = garwood(o_)
    ce, cn = PCR[b]['cen'], PCR[b]['cen_exp']
    gc = garwood(ce)
    L10['%.2f' % th] = dict(starfree_obs=sfo, starfree_exp=sfe, starfree_P_le=float(poisson.cdf(sfo, sfe)),
                            starfree_P_ge=float(poisson.sf(sfo - 1, sfe)) if sfo else 1.0,
                            pooled_obs=o_, pooled_exp=e_, R=o_ / e_, R_lo=g[0] / e_, R_hi=g[1] / e_,
                            pooled_P_le=float(poisson.cdf(o_, e_)), disc_obs=ce, disc_exp=cn, disc_R=ce / cn,
                            disc_R_lo=gc[0] / cn, disc_R_hi=gc[1] / cn)
R10 = L10['5.00']
SC10 = {}
for lab, k in (('R', R10['R']), ('lo', R10['R_lo']), ('hi', R10['R_hi'])):
    for th in (5.0, 5.5):
        SC10['%s|%.2f' % (lab, th)] = ev_scaled(th, 'sub', k)
L10['scaled'] = SC10
L10['significant_below_1'] = bool(R10['R_hi'] < 1.0)
REC['loop10'] = L10
for th in ('5.00', '5.50'):
    x = L10[th]
    print('LOOP10 T>=%s: star-free %d vs %.2f (P<= %.2f, P>= %.2f) | pooled phase centres %d vs %.1f -> R %.2f (%.2f-%.2f), P<= %.3f | '
          'near-centre disc %d vs %.1f -> %.2f (%.2f-%.2f)' % (th, x['starfree_obs'], x['starfree_exp'], x['starfree_P_le'], x['starfree_P_ge'],
          x['pooled_obs'], x['pooled_exp'], x['R'], x['R_lo'], x['R_hi'], x['pooled_P_le'], x['disc_obs'], x['disc_exp'], x['disc_R'],
          x['disc_R_lo'], x['disc_R_hi']))
for k, v in SC10.items():
    print('LOOP10 stars scaled by %s: %s found %d exp %.2f P(>=) %.4f' % (k, '', v['found'], v['exp'], v['P']))
print('LOOP10 significantly below 1: %s' % L10['significant_below_1'])
# star-free near-centre test (disc ratio); stars' probabilities scaled by it, headline method (Poisson-binomial over the EB bootstrap)
LOS = float('%.2f' % L10['5.00']['disc_R_lo'])
LO11 = {'%.2f' % th: ev_scaled(th, 'sub', LOS) for th in (5.0, 5.5)}
REC['loop11'] = dict(scale=LOS, scale_unrounded=L10['5.00']['disc_R_lo'], scaled=LO11)
print('LOOP11 scale %.2f: features %d vs %.2f P %.4f; peaks %d vs %.2f P %.4f' % (LOS, LO11['5.00']['found'], LO11['5.00']['exp'],
      LO11['5.00']['P'], LO11['5.50']['found'], LO11['5.50']['exp'], LO11['5.50']['P']))
# ---------------------------------------------------------------- N50-8 POSTHOC (panel loop 12): both phase-centre calibrations
mo, me = CTL['lo']['ctl_feat_obs'], 0.5 * (CTL['lo']['ctl_feat_exp'] + CTL['hi']['ctl_feat_exp'])
do_, de_ = L10['5.00']['disc_obs'], L10['5.00']['disc_exp']
CAL = {}
for lab, o_, e_ in (('pool', mo + do_, me + de_), ('matched', mo, me)):
    g = garwood(o_)
    r_, lo_, hi_ = o_ / e_, g[0] / e_, g[1] / e_
    d = dict(obs=o_, exp=e_, R=r_, R_lo=lo_, R_hi=hi_, P_le=float(poisson.cdf(o_, e_)))
    for k_, sc in (('R', r_), ('lo', lo_), ('hi', hi_)):
        for th in (5.0, 5.5):
            d['%s|%.2f' % (k_, th)] = ev_scaled(th, 'sub', sc)
    CAL[lab] = d
    print('LOOP12 %-7s %d vs %.1f -> R %.3f (%.3f-%.3f), P(<=) %.3f; stars at R: feat %.1f P %.3f, peaks %.2f P %.3f; at lo: %.3f / %.3f; '
          'at hi: %.3f / %.3f' % (lab, o_, e_, r_, lo_, hi_, d['P_le'], d['R|5.00']['exp'], d['R|5.00']['P'], d['R|5.50']['exp'],
          d['R|5.50']['P'], d['lo|5.00']['P'], d['lo|5.50']['P'], d['hi|5.00']['P'], d['hi|5.50']['P']))
within = max(1 - CAL['pool']['R_lo'], CAL['pool']['R_hi'] - 1)
CAL['within_pct'] = int(5 * round(100 * within / 5))
REC['loop12'] = CAL
print('LOOP12 checked to within %d per cent (raw %.3f)' % (CAL['within_pct'], within))
# ---------------------------------------------------------------- N50-9 POSTHOC (panel loop 14): one phase-centre reading per window,
# bootstrap over observations, marginal chances for the stars. A window counts at most one feature (as at the star); one star-free
# window has two events at the phase centre and counts once. Expectation = blank-sky event rate (record recipe).
NULLD = '<work>/SETI/review_r43/results/NULL'
SFW = [dict(w, arr='7m') for w in json.load(open(NULLD + '/s5_windows.json'))['windows'] if w.get('primary')] + \
      [dict(w, arr='12m') for w in json.load(open(NULLD + '/sf12_windows.json'))['windows'] if w.get('primary')]
UNIT = []          # (set, eb, obs5, exp5, obs55, exp55, exp5_Rlobo)
for w in SFW:
    e5, e55 = w['ctrl_n_ge5'] / w['ctrl_n_pos'], w['ctrl_n_ge5.5'] / w['ctrl_n_pos']
    UNIT.append(('starfree', w['eb'], min(1, int(w['pc_n_ge5'])), e5, min(1, int(w['pc_n_ge5.5'])), e55, e5 / L.R(w['arr'], 5.0, 'R_lobo')))
for r in OWR:
    Rr5 = L.R(r['array'], 5.0, 'R_record')
    Rr55 = L.R(r['array'], 5.5, 'R_record')
    off = not r['star_max_line_short']
    f5, f55, cv = float(r['ctrl_frac_5.00']), float(r['ctrl_frac_5.50']), float(r['cov_short'])
    e5 = 0.5 * (min(1, f5 * (1 - cv) / Rr5) + min(1, f5 / Rr5))
    e55 = 0.5 * (min(1, f55 * (1 - cv) / Rr55) + min(1, f55 / Rr55))
    UNIT.append(('other', r['eb'], int(off and float(r['star_max']) >= 5), e5, int(off and float(r['star_max']) >= 5.5), e55, e5))
_C47 = json.load(open(NC.R47 + '/results/N/ctrlstars_n47.json'))
_cso = collections.Counter(o['eb'] for o in _C47['obs'] if o['cls'] == 'A' and not o['on_short'] and o['T'] >= 5)
_cso55 = collections.Counter(o['eb'] for o in _C47['obs'] if o['cls'] == 'A' and not o['on_short'] and o['T'] >= 5.5)
_k5 = cs_['e5'] / sum(r['p']['5.00'] for r in CSR)
_k55 = cs_['e55'] / sum(r['p']['5.50'] for r in CSR)
_seen = collections.Counter()
for r in CSR:                      # one comparison-star feature per EB is charged to its first window (counts per EB are what is bootstrapped)
    o5 = _cso[r['eb']] if _seen[r['eb']] == 0 else 0
    o55 = _cso55[r['eb']] if _seen[r['eb']] == 0 else 0
    _seen[r['eb']] += 1
    UNIT.append(('comparison', r['eb'], o5, r['p']['5.00'] * _k5, o55, r['p']['5.50'] * _k55, r['p']['5.00'] * _k5))
U = collections.defaultdict(lambda: np.zeros(5))
for st_, eb, o5, e5, o55, e55, e5r in UNIT:
    U[(st_, eb)] += np.array([o5, e5, o55, e55, e5r])
KEYS = list(U)
ARRU = np.array([U[k] for k in KEYS])
SETU = np.array([k[0] for k in KEYS])
TOT = {s_: ARRU[SETU == s_].sum(0) for s_ in ('starfree', 'other', 'comparison')}
print('LOOP14 one reading per window: ' + '; '.join('%s %d EBs: feat %d vs %.2f, peaks %d vs %.2f (R_lobo-corrected feat exp %.2f)'
      % (s_, int((SETU == s_).sum()), t[0], t[1], t[2], t[3], t[4]) for s_, t in TOT.items()))
rngb = np.random.default_rng(5039)
BOOT = {}
for lab, sel in (('pool', np.ones(len(KEYS), bool)), ('matched', SETU != 'starfree')):
    A_ = ARRU[sel]
    n_ = len(A_)
    pt = A_[:, 0].sum() / A_[:, 1].sum()
    idx = rngb.integers(0, n_, (4000, n_))
    rb = A_[idx, 0].sum(1) / A_[idx, 1].sum(1)
    BOOT[lab] = dict(obs=float(A_[:, 0].sum()), exp=float(A_[:, 1].sum()), obs55=float(A_[:, 2].sum()), exp55=float(A_[:, 3].sum()),
                     R=float(pt), R_lo=float(np.percentile(rb, 2.5)), R_hi=float(np.percentile(rb, 97.5)), n_clusters=n_, draws=rb)
GRID = np.round(np.arange(0.20, 2.0001, 0.02), 2)
PG = {th: np.array([ev_scaled(th, 'sub', g)['P'] for g in GRID]) for th in (5.0, 5.5)}
L14 = {}
for lab, b in BOOT.items():
    rb = np.clip(b['draws'], GRID[0], GRID[-1])
    d = {k: v for k, v in b.items() if k != 'draws'}
    for th in (5.0, 5.5):
        d['P_marg|%.2f' % th] = float(np.interp(rb, GRID, PG[th]).mean())
        d['P_point|%.2f' % th] = float(np.interp(b['R'], GRID, PG[th]))
    L14[lab] = d
    print('LOOP14 %-7s %d vs %.1f -> R %.3f (bootstrap %.3f-%.3f, %d observations); stars marginal: features %.3f, peaks %.3f '
          '(point %.3f / %.3f)' % (lab, d['obs'], d['exp'], d['R'], d['R_lo'], d['R_hi'], d['n_clusters'], d['P_marg|5.00'],
                                   d['P_marg|5.50'], d['P_point|5.00'], d['P_point|5.50']))
L14['totals'] = {k: v.tolist() for k, v in TOT.items()}
L14['grid'] = dict(scale=GRID.tolist(), P5=PG[5.0].tolist(), P55=PG[5.5].tolist())
L14['n_windows'] = {s_: sum(1 for u in UNIT if u[0] == s_) for s_ in ('starfree', 'other', 'comparison')}
L14['n_ebs'] = {s_: int((SETU == s_).sum()) for s_ in ('starfree', 'other', 'comparison')}
REC['loop14'] = L14
json.dump(REC, open(os.path.join(OUT, 'n_r50.json'), 'w'), indent=1, default=float)

# ---------------------------------------------------------------- macros (\Wn, letters only)
M = collections.OrderedDict()


def rt(name, val, meaning):
    RETIRED[name] = dict(value=val, meaning=meaning + ' [RETIRED loop 11: pooled-ratio scaling replaced by \\WnLo*]')




def m(name, val, meaning):
    assert name.startswith('Wn') and name.isalpha(), name
    M[name] = dict(value=val, meaning=meaning, source='n_r50.py')


f1 = lambda x: '%.1f' % x      # noqa: E731
f2 = lambda x: '%.2f' % x      # noqa: E731
pc0 = lambda x: '%.0f' % (100 * x)  # noqa: E731
S5, S55 = TAB['sub|pre|5.00'], TAB['sub|pre|5.50']
m('WnSubWin', '%d' % S5['n_windows'], 'windows in the line test (blank-sky frequencies stored; line-emission windows excluded)')
m('WnNoChanWin', '%d' % len(NOCH), 'counted windows whose blank-sky features were stored without frequencies (left out)')
m('WnAllWin', '%d' % len(CNT), 'windows searched, line-emission windows excluded')
m('WnFeatObs', '%d' % S5['found'], 'features T>=5 away from the main lines, line-test windows')
m('WnFeatExp', f1(S5['exp']), 'expected from blank sky, T>=5')
m('WnFeatExpLo', f1(S5['lo']), 'EB bootstrap 2.5 percentile')
m('WnFeatExpHi', f1(S5['hi']), 'EB bootstrap 97.5 percentile')
m('WnFeatP', f2(S5['P']), 'chance of at least the observed features')
m('WnPeakObs', '%d' % S55['found'], 'peaks T>=5.5 away from the main lines, line-test windows')
m('WnPeakExp', f1(S55['exp']), 'expected peaks')
m('WnPeakExpLo', f1(S55['lo']), 'EB bootstrap 2.5 percentile')
m('WnPeakExpHi', f1(S55['hi']), 'EB bootstrap 97.5 percentile')
m('WnPeakP', f2(S55['P']), 'chance of at least the observed peaks')
for nm, sc in (('None', 'none'), ('All', 'all')):
    m('WnBr%sFeatExp' % nm, f1(TAB['%s|pre|5.00' % sc]['exp']), 'all %d windows, features expected if the left-out windows had %s on lines' % (len(CNT), 'none' if sc == 'none' else 'all'))
    m('WnBr%sPeakExp' % nm, f1(TAB['%s|pre|5.50' % sc]['exp']), '... peaks expected')
    m('WnBr%sPeakP' % nm, f2(TAB['%s|pre|5.50' % sc]['P']), '... chance of seven peaks')
    m('WnBr%sFeatP' % nm, f2(TAB['%s|pre|5.00' % sc]['P']), '... chance of at least 33 features')
m('WnAllFeatObs', '%d' % TAB['none|pre|5.00']['found'], 'features T>=5 in all counted windows')
m('WnAllPeakObs', '%d' % TAB['none|pre|5.50']['found'], 'peaks in all counted windows')
F_ = TAB['sub|full|5.00']
F55 = TAB['sub|full|5.50']
m('WnFullFeatObs', '%d' % F_['found'], 'features also away from the longer line list')
m('WnFullFeatExp', f1(F_['exp']), '... expected')
m('WnFullPeakObs', '%d' % F55['found'], 'peaks also away from the longer line list')
m('WnFullPeakExp', f1(F55['exp']), '... expected')
m('WnFullPeakP', f2(F55['P']), '... chance')
nr5, nr55 = NR['sub|5.00'], NR['sub|5.50']
m('WnFeatNoiseLo', f1(nr5['exp_lo']), 'expected features, smallest over the noise estimates')
m('WnFeatNoiseHi', f1(nr5['exp_hi']), 'expected features, largest over the noise estimates')
m('WnFeatNoisePLo', f2(nr5['P_lo']), 'chance of at least the observed features, smallest over noise estimates')
m('WnPeakNoiseLo', f1(nr55['exp_lo']), 'expected peaks, smallest over the noise estimates')
m('WnPeakNoiseHi', f1(nr55['exp_hi']), 'expected peaks, largest over the noise estimates')
m('WnPeakPLo', f2(nr55['P_all_lo']), 'chance of the observed peaks, smallest (bootstrap ends and noise estimates)')
m('WnPeakPHi', f2(nr55['P_all_hi']), 'chance of the observed peaks, largest')
m('WnBeamsSeven', '%d' % round(GMED['7m']), 'beams in a 7 m blank-sky annulus (median)')
m('WnBeamsSevenLo', '%d' % round(GRNG['7m'][0]), 'smallest 7 m annulus, beams')
m('WnBeamsTwelve', '{:,}'.format(int(round(GMED['12m'], -2))), 'beams in a 12 m blank-sky annulus (median, rounded)')
m('WnBeamsTwelveLo', '%d' % round(GRNG['12m'][0], -1), 'smallest 12 m annulus, beams (rounded)')
m('WnCorrNearSeven', f2(RHO[('7m', 'T')][0]), 'correlation of T between 7 m positions less than a quarter beam apart')
m('WnCorrQuarterSeven', f2(RHO[('7m', 'T')][1]), '... a quarter to half a beam apart')
m('WnCorrNearTwelve', f2(RHO[('12m', 'T')][0]), 'correlation of T between 12 m positions less than a quarter beam apart')
I5, I55 = IND['sub|5.00'], IND['sub|5.50']
m('WnFeatIndLo', f1(I5['lo']), 'expected features, lower end (EB bootstrap with correlated positions)')
m('WnFeatIndHi', f1(I5['hi']), 'upper end')
m('WnPeakIndLo', f1(I55['lo']), 'expected peaks, lower end (EB bootstrap with correlated positions)')
m('WnPeakIndHi', f1(I55['hi']), 'upper end')
m('WnPeakIndPLo', f2(I55['P_at_lo']), 'chance of the observed peaks at the lower expectation end (smallest)')
m('WnPeakIndPHi', f2(I55['P_at_hi']), 'chance at the upper expectation end (largest)')
TS = TAIL['sub']
m('WnTailK', '%d' % TS['K'], 'blank-sky surveys (of 512) with at least as many peaks as found, line-test windows')
m('WnTailNeed', '%d' % TS['obs'], 'peaks needed (found in the line-test windows)')
m('WnTailN', '512', 'blank-sky surveys')
m('WnTailLo', '%d' % round(TS['lo512']), '95 per cent range, lower (of 512)')
m('WnTailHi', '%d' % round(TS['hi512']), '95 per cent range, upper (of 512)')
m('WnTailNeff', '%d' % round(TS['n_eff']), 'effectively independent blank-sky surveys')
m('WnTailNoneK', '%d' % TAIL['none']['K'], 'all windows, left-out windows fully off the lines: surveys with >= 7 peaks')
m('WnTailAllK', '%d' % TAIL['all']['K'], 'all windows, left-out windows fully on the lines: surveys with >= 7 peaks')
m('WnVirPct', pc0(TS['vir']), 'per cent of blank-sky surveys whose strongest feature away from the lines reaches 5.88 (61 Vir)')
m('WnPcNearPct', pc0(PHR['frac_all']), 'per cent of searched windows with the star within 0.1 beam of the phase centre')
m('WnPcNearN', '%d' % PHR['n_near'], 'searched windows with the star within 0.1 beam of the phase centre')
m('WnPcAllN', '%d' % PHR['n_all'], 'searched windows')
m('WnPcSevenPct', pc0(PHR['frac_7m']), '... 7 m, per cent')
m('WnPcTwelvePct', pc0(PHR['frac_12m']), '... 12 m, per cent')
m('WnPcExpPct', pc0(PHR['sub|5.50']['share_expected_near']), 'per cent of the expected peaks in windows with the star at the phase centre')
m('WnPcPeaksNear', '%d' % PHR['sub|5.50']['found_near'], 'peaks (line-test windows) with the star within 0.1 beam of the phase centre')
m('WnPcAllNearP', f2(PHR['sub|5.50']['P_all_near']), 'chance that all those peaks lie in such windows if they are noise')
m('WnPcCtrlWin', '%d' % PHR['ctrl_windows'], 'star-free windows searched at their phase centres')
m('WnPcCtrlEb', '%d' % PHR['ctrl_ebs'], 'observations of star-free fields')
m('WnPcCtrlExp', f1(PHR['ctrl_exp55']), 'peaks expected from noise in the control')
m('WnPcCtrlArt', f1(PHR['ctrl_exp55_if_artefact']), 'peaks expected in the control if a phase-centre effect made the whole excess')
m('WnPcCtrlObs', '%d' % PHR['ctrl_obs55'], 'peaks found in the control')
cl, ch = CTL['lo'], CTL['hi']
m('WnCtlFeatObs', '%d' % cl['ctl_feat_obs'], 'features T>=5 off the lines in the two control sets together (other observations + comparison stars)')
m('WnCtlFeatExp', f1(0.5 * (cl['ctl_feat_exp'] + ch['ctl_feat_exp'])), '... expected (mid of the other-observation range)')
m('WnCtlFeatExpLo', f1(cl['ctl_feat_exp']), '... expected, low end')
m('WnCtlFeatExpHi', f1(ch['ctl_feat_exp']), '... expected, high end')
m('WnCtlFeatP', f2(0.5 * (cl['ctl_feat_P_le'] + ch['ctl_feat_P_le'])), 'chance of so few or fewer (Poisson on the summed expectation)')
m('WnCtlFeatPLo', f2(min(cl['ctl_feat_P_le'], ch['ctl_feat_P_le'])), '... smallest over the range')
m('WnCtlFeatPHi', f2(max(cl['ctl_feat_P_le'], ch['ctl_feat_P_le'])), '... largest over the range')
m('WnCtlPeakObs', '%d' % cl['ctl_peak_obs'], 'peaks T>=5.5 off the lines in the two control sets')
m('WnCtlPeakExp', f1(0.5 * (cl['ctl_peak_exp'] + ch['ctl_peak_exp'])), '... expected')
m('WnCtlPeakP', f2(0.5 * (cl['ctl_peak_P_le'] + ch['ctl_peak_P_le'])), 'chance of none')
m('WnThreeFeatObs', '%d' % cl['all_feat_obs'], 'features in all three sets (stars, other observations, comparison stars)')
m('WnThreeFeatExp', f1(0.5 * (cl['all_feat_exp'] + ch['all_feat_exp'])), '... expected')
m('WnThreeFeatP', f2(0.5 * (cl['all_feat_P_le'] + ch['all_feat_P_le'])), '... chance of so few or fewer')
m('WnThreePeakObs', '%d' % cl['all_peak_obs'], 'peaks in all three sets')
m('WnThreePeakExp', f1(0.5 * (cl['all_peak_exp'] + ch['all_peak_exp'])), '... expected')
m('WnThreePeakP', f2(0.5 * (cl['all_peak_P_ge'] + ch['all_peak_P_ge'])), '... chance of at least that many')
m('WnDropWin', '%d' % len(DROP), 'searched windows dropped because most blank-sky positions reach the limit threshold')
m('WnDropStar', ' and '.join(sorted({d['star'].replace(' ', '~') for d in DROP})) or 'none', '... star(s)')
ow_, cs_ = REC['controls_combined']['other'], REC['controls_combined']['comparison']
m('WnOwWin', '%d' % ow_['n'], 'other observations: windows read at the star')
m('WnOwFeatObs', '%d' % ow_['f5'], 'other observations: features T>=5 off the lines')
m('WnOwFeatExpLo', f1(ow_['e5'][0]), '... expected, low')
m('WnOwFeatExpHi', f1(ow_['e5'][1]), '... expected, high')
m('WnOwPeakObs', '%d' % ow_['f55'], 'other observations: peaks')
m('WnOwPeakExp', f1(0.5 * sum(ow_['e55'])), '... expected')
m('WnCsWin', '%d' % cs_['n'], 'comparison stars: windows')
m('WnCsFeatObs', '%d' % cs_['f5'], 'comparison stars: features')
m('WnCsFeatExp', f1(cs_['e5']), '... expected')
m('WnCsPeakObs', '%d' % cs_['f55'], 'comparison stars: peaks')
m('WnCsPeakExp', f1(cs_['e55']), '... expected')
L9 = REC['loop9']
m('WnCtlPeakPz', f2(L9['ctl_peak_P0']), 'chance of no peak in the two control sets')
m('WnCtlRatio', f2(L9['ratio']), 'controls: features found / expected')
m('WnScPeakExp', f1(L9['scaled']['sub']['exp']), 'survey peaks expected if the prediction is too high by the control ratio')
m('WnScPeakP', f2(L9['scaled']['sub']['P']), '... chance of at least six (line-test windows)')
m('WnScPeakPAll', '%.3f' % (L9['scaled']['all']['P']), '... chance of at least seven, all windows, left-out windows on lines')
m('WnScPeakPNone', f2(L9['scaled']['none']['P']), '... same, left-out windows off lines')
m('WnScPeakInv', '%d' % round(1 / L9['scaled']['sub']['P']), 'one survey in N (scaled case)')
m('WnSplitP', f2(L9['split_P']), 'chance that all six peaks fall at the stars rather than in the controls')
o_ = L9['ctl_offsets']
m('WnCtlNearN', '%d' % (o_['other_near'] + o_['comp_near']), 'control windows searched within 0.2 arcsec of the phase centre')
m('WnCtlN', '%d' % (o_['other_n'] + o_['comp_n']), 'control windows')
m('WnOwOffMax', '%.1f' % o_['other_max_as'], 'largest offset of the searched position from the phase centre, other observations (arcsec)')
m('WnCtlArtExp', f1(L9['artefact_ctl_exp']), 'control peaks expected if a phase-centre artefact made the survey excess')
m('WnCtlArtPz', '%.3f' % L9['artefact_ctl_P0'], '... chance of none')
m('WnAbsPLo', f2(L9['abstract_P'][0]), 'peak chance, adopted noise estimate')
m('WnAbsPHi', f2(L9['abstract_P'][1]), 'peak chance, alternative noise estimate')
X5, X55 = L10['5.00'], L10['5.50']
m('WnSfFeatObs', '%d' % X5['starfree_obs'], 'star-free phase centres: features T>=5 off the lines')
m('WnSfFeatExp', f1(X5['starfree_exp']), '... expected from blank-sky positions of the same windows')
m('WnSfPeakObs', '%d' % X55['starfree_obs'], 'star-free phase centres: peaks')
m('WnSfPeakExp', f1(X55['starfree_exp']), '... expected')
m('WnPoolFeatObs', '%d' % X5['pooled_obs'], 'all phase-centre readings outside the survey (star-free + other observations + comparison stars): features')
m('WnPoolFeatExp', f1(X5['pooled_exp']), '... expected')
m('WnPoolR', f2(X5['R']), '... found / expected')
m('WnPoolRLo', f2(X5['R_lo']), '... 95 per cent lower')
m('WnPoolRHi', f2(X5['R_hi']), '... 95 per cent upper')
m('WnPoolPeakObs', '%d' % X55['pooled_obs'], '... peaks found')
m('WnPoolPeakExp', f1(X55['pooled_exp']), '... peaks expected')
m('WnDiscR', f2(X5['disc_R']), 'star-free fields: positions within one beam of the phase centre, found / expected (T>=5)')
m('WnDiscRLo', f2(X5['disc_R_lo']), '... 95 per cent lower')
m('WnDiscRHi', f2(X5['disc_R_hi']), '... 95 per cent upper')
m('WnDiscObs', '%d' % X5['disc_obs'], '... found')
m('WnDiscExp', '%d' % round(X5['disc_exp']), '... expected')
RETIRED = collections.OrderedDict()
rt('WnRsFeatExp', f1(SC10['R|5.00']['exp']), 'stars: features expected after scaling by the pooled ratio')
rt('WnRsFeatP', f2(SC10['R|5.00']['P']), '... chance of at least the observed features')
rt('WnRsPeakExp', f1(SC10['R|5.50']['exp']), 'stars: peaks expected after scaling')
rt('WnRsPeakP', f2(SC10['R|5.50']['P']), '... chance of at least six')
rt('WnRsFeatPHi', f2(SC10['hi|5.00']['P']), 'features chance at the upper end of the ratio')
rt('WnRsPeakPHi', f2(SC10['hi|5.50']['P']), 'peaks chance at the upper end of the ratio')
rt('WnRsFeatPLo', '%.3f' % SC10['lo|5.00']['P'], 'features chance at the lower end of the ratio')
rt('WnRsPeakPLo', '%.3f' % SC10['lo|5.50']['P'], 'peaks chance at the lower end of the ratio')
m('WnLoScale', f2(LOS), 'scale applied to the stars: lower 95 per cent end of the star-free near-centre ratio')
m('WnLoFeatExp', f1(LO11['5.00']['exp']), 'stars: features expected at that scale')
m('WnLoFeatP', f2(LO11['5.00']['P']), '... chance of at least the observed features')
m('WnLoPeakExp', f1(LO11['5.50']['exp']), 'stars: peaks expected at that scale')
m('WnLoPeakP', f2(LO11['5.50']['P']), '... chance of at least six peaks')
for nm, lab in (('Pool', 'pool'), ('Mt', 'matched')):
    c_ = CAL[lab]
    rt('Wn%sCalObs' % nm, '%d' % c_['obs'], '%s phase-centre calibration: features found' % lab)
    rt('Wn%sCalExp' % nm, '%d' % round(c_['exp']), '... expected')
    rt('Wn%sCalR' % nm, f2(c_['R']), '... found / expected')
    rt('Wn%sCalRLo' % nm, f2(c_['R_lo']), '... 95 per cent lower')
    rt('Wn%sCalRHi' % nm, f2(c_['R_hi']), '... 95 per cent upper')
    rt('Wn%sCalFeatP' % nm, f2(c_['R|5.00']['P']), 'stars: chance of >=32 features at this ratio')
    rt('Wn%sCalPeakP' % nm, f2(c_['R|5.50']['P']), 'stars: chance of >=6 peaks at this ratio')
    rt('Wn%sCalFeatPLo' % nm, '%.3f' % c_['lo|5.00']['P'], '... features, at the lower end of the ratio')
    rt('Wn%sCalPeakPLo' % nm, '%.3f' % c_['lo|5.50']['P'], '... peaks, at the lower end')
    rt('Wn%sCalFeatPHi' % nm, f2(c_['hi|5.00']['P']), '... features, at the upper end')
    rt('Wn%sCalPeakPHi' % nm, f2(c_['hi|5.50']['P']), '... peaks, at the upper end')
m('WnMtCalP', f2(CAL['matched']['P_le']), 'chance of the matched-control shortfall (<=13 given the expectation)')
m('WnMtCalInv', '%d' % round(1 / CAL['matched']['P_le']), '... one in N')
rt('WnCalWithinPct', '%d' % CAL['within_pct'], 'noise prediction checked at the phase centre to within this many per cent (pooled 95 per cent)')
T14 = L14['totals']
m('WnSfOneWin', '%d' % L14['n_windows']['starfree'], 'star-free windows, one reading at the phase centre each')
m('WnSfOneEb', '%d' % L14['n_ebs']['starfree'], '... observations')
m('WnSfOneFeatObs', '%d' % T14['starfree'][0], 'star-free phase centres: windows with a feature T>=5 off the lines')
m('WnSfOneFeatExp', f1(T14['starfree'][1]), '... expected')
m('WnSfOnePeakObs', '%d' % T14['starfree'][2], '... windows with a peak')
m('WnSfOnePeakExp', f1(T14['starfree'][3]), '... expected')
for nm, lab in (('Bp', 'pool'), ('Bm', 'matched')):
    d = L14[lab]
    m('Wn%sObs' % nm, '%d' % d['obs'], '%s calibration (one reading per window): features found' % lab)
    m('Wn%sExp' % nm, f1(d['exp']), '... expected')
    m('Wn%sR' % nm, f2(d['R']), '... ratio')
    m('Wn%sRLo' % nm, f2(d['R_lo']), '... 95 per cent lower (bootstrap over observations)')
    m('Wn%sRHi' % nm, f2(d['R_hi']), '... 95 per cent upper')
    m('Wn%sNobs' % nm, '%d' % d['n_clusters'], '... observations bootstrapped')
    m('Wn%sFeatP' % nm, f2(d['P_marg|5.00']), 'stars: chance of >=32 features, averaged over the ratio uncertainty')
    m('Wn%sPeakP' % nm, f2(d['P_marg|5.50']), 'stars: chance of >=6 peaks, averaged over the ratio uncertainty')
_fp = sorted([L14['pool']['P_marg|5.00'], L14['matched']['P_marg|5.00']])
_pp = sorted([L14['pool']['P_marg|5.50'], L14['matched']['P_marg|5.50']])
m('WnCalFeatPLo', f2(_fp[0]), 'stars: features chance, lower of the two calibrations')
m('WnCalFeatPHi', f2(_fp[1]), '... higher')
m('WnCalPeakPLo', f2(_pp[0]), 'stars: peaks chance, lower of the two calibrations')
m('WnCalPeakPHi', f2(_pp[1]), '... higher')
json.dump(M, open(os.path.join(OUT, 'macros_N.json'), 'w'), indent=1)
with open(os.path.join(OUT, 'survey_numbers_round5030.tex'), 'w') as fh:
    fh.write('% r50-N macros (\\Wn, run 5030), generated by code/N/n_r50.py\n')
    for k, v in RETIRED.items():
        fh.write('%% RETIRED \\%s = %s  (%s)\n' % (k, v['value'], v['meaning']))
    for k, v in M.items():
        fh.write('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%% %s\n' % (k, k, v['value'], v['meaning']))
print('macros: %d' % len(M))
for k, v in M.items():
    print('  \\%s = %s' % (k, v['value']))
