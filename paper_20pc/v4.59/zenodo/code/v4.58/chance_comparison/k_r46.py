# reads results/N/kin_r46.pkl and prints, without macros).  rules_r45 N1-N8.
import collections
import csv
import json
import math
import os
import re

import numpy as np
from scipy.special import gammainc
from scipy.stats import poisson

if 'KIN' not in globals():                                   # standalone development mode
    import pickle
    OUT = os.environ.get('N_OUT', '<work>/SETI/review_r46/results/N')
    KIN = pickle.load(open(os.path.join(OUT, 'kin_r46.pkl'), 'rb'))
    MACK = collections.OrderedDict()
    REC = {}

    def m(k, v, meaning, source='k_r46.py'):
        k = 'Kn' + k[2:] if k.startswith('Rn') else k
        assert k.startswith('Kn') and k.isalpha() and k not in MACK, k
        MACK[k] = dict(value=v, meaning=meaning, source=source)

    def ck(label, ok, detail=''):
        print('  %-90s %s  %s' % (label[:90], 'PASS' if ok else 'FAIL', detail))

    def log(s):
        print(s)

    def pfm(p):
        if p < 0.001:
            return '%#.2g' % p if p >= 1e-4 else '%.1e' % p
        return ('%#.2g' % p) if p < 0.1 else ('%.2f' % p)

CHAIN = KIN['chain']
W = KIN['windows']
ARR = ('7m', '12m')
AN = {'7m': 'Sev', '12m': 'Twl'}
RES = collections.OrderedDict()


def f1(x):
    return '%.1f' % x


def wilson(p, n, z=1.96):
    if n <= 0:
        return (float('nan'), float('nan'))
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def canon(s):
    return re.sub(r'[^a-z0-9]', '', (s or '').lower())


# ---------------------------------------------------------------- K1 inventory of the adopted noise estimate
inv = collections.Counter((w['array'], 'measured' if w['adkind'].startswith('measured') else 'scaled') for w in W)
NWIN = len(W)
for a in ARR:
    m('RnWinMeas%s' % AN[a], '%d' % inv[(a, 'measured')], 'fine comparison windows (%s) with the adopted noise measured in place' % a)
    m('RnWinScaled%s' % AN[a], '%d' % inv[(a, 'scaled')], '... (%s) without off-star spectra: record share x the measured per-array ratio' % a)
    for tg, nm in (('point', ''), ('lo', 'Lo'), ('hi', 'Hi')):
        m('RnRatio%s%s' % (AN[a], nm), '%.2f' % KIN['rho']['%s|%s' % (a, tg)],
          'per-array ratio adopted/all-positions false-alarm share at T >= 5 measured in the measured windows (%s, %s; 95 %% EB bootstrap)' % (a, tg))
m('RnWinFine', '%d' % NWIN, 'fine-channel windows in the chance comparison (main EBs)')
m('RnWinMeas', '%d' % sum(inv[(a, 'measured')] for a in ARR), 'windows with the adopted noise measured in place')
m('RnWinScaled', '%d' % sum(inv[(a, 'scaled')] for a in ARR), 'windows scaled by the per-array ratio')
print('    K1 inventory: %d windows; %s' % (NWIN, dict(inv)))

# ---------------------------------------------------------------- K2 per-window expectation (main reading) + identity
E_main = {mk: KIN['n2'][mk]['exp_pt'] for mk in ('pre', 'full')}
for w in W:
    for mk in ('pre', 'full'):
        sh = w['lobo_share'] if w['lobo_share'] is not None else w['prec_' + mk] * KIN['rho']['%s|point' % w['array']]
        w['e_raw_' + mk] = sh * w['f_' + mk]
NORM = {}
for mk in ('pre', 'full'):
    s_ = sum(w['e_raw_' + mk] for w in W)
    NORM[mk] = E_main[mk] / s_ if s_ else float('nan')
    for w in W:
        w['e_' + mk] = w['e_raw_' + mk] * NORM[mk]
OBS = {mk: KIN['fam_main']['largest|%s' % mk]['obs'] for mk in ('pre', 'full')}
for mk in ('pre', 'full'):
    so = sum(w['obs_' + mk] for w in W)
    ck('K2 (%s) per-window observed counts add up to the main count' % mk, so == OBS[mk], '%d vs %d' % (so, OBS[mk]))
    ck('K2 (%s) per-window expectations add up to the main expectation before normalisation (|1-c| < 0.02)' % mk,
       abs(NORM[mk] - 1) < 0.02, 'c = %.4f' % NORM[mk])
nac = sum(1 for w in W if not w['has_ac'] and not w['x_reread'])
ck('K7 every window has its observed row from the same window key (membership identity; at most the 2 eps Eri 12 m windows with star T < 5 lack one)', nac <= 2,
   '%d without: %s' % (nac, [(w['star'], w['eb'], w['lo']) for w in W if not w['has_ac'] and not w['x_reread']]))

# ---------------------------------------------------------------- K3 main count with its range (N1/N2)
n2 = KIN['n2']
for mk, L in (('pre', 'Short'), ('full', 'Full')):
    r = n2[mk]
    m('RnMain%sObs' % L, '%d' % r['obs'], 'largest feature per window away from the %s line list: found' % L.lower())
    m('RnMain%sExp' % L, f1(r['exp_pt']), '... expected from noise, adopted estimate (null-simulation factors not applied)')
    m('RnMain%sExpLo' % L, f1(r['exp_lo']), '... lower end: lower 95 % end of the measured ratio')
    m('RnMain%sExpHi' % L, f1(r['exp_hi']), '... upper end: upper 95 % end of the ratio / null-simulation factor of each array')
    m('RnMain%sP' % L, pfm(r['p_pt']), '... P (Poisson, averaged over the EB-resampled expectation)')
    m('RnMain%sPLo' % L, pfm(r['p_lo']), '... P at the lower end')
    m('RnMain%sPHi' % L, pfm(r['p_hi']), '... P at the upper end')
    fm = KIN['fam_main']['largest|%s' % mk]
    m('RnMain%sExpAll' % L, f1(fm['exp']), '... expected with the noise from all off-star positions (biased low in simulations)')
    m('RnMain%sPAll' % L, pfm(fm['p']), '... P with that estimate')
    print('    K3 main (%s): %d vs %.2f (%.2f-%.2f), P %.3f (%.3f-%.3f); all positions %.2f P %.3f'
          % (mk, r['obs'], r['exp_pt'], r['exp_lo'], r['exp_hi'], r['p_pt'], r['p_lo'], r['p_hi'], fm['exp'], fm['p']))
for a in ARR:
    ns = KIN['nsim'][a]['5.00']
    m('RnNsim%s' % AN[a], '%.2f' % ns['R_lobo']['point'], 'null simulation: off-star/star-like false-alarm rate, adopted estimate (%s)' % a)
    m('RnNsim%sLo' % AN[a], '%.2f' % ns['R_lobo']['lo'], '... 95 % lower')
    m('RnNsim%sHi' % AN[a], '%.2f' % ns['R_lobo']['hi'], '... 95 % upper')
    m('RnNsimAll%s' % AN[a], '%.2f' % ns['R_record']['point'], '... with the noise from all off-star positions (%s)' % a)

# ---------------------------------------------------------------- K10 annulus and independent positions
NE = list(csv.DictReader(open(os.path.join(CHAIN, 't1_ne_r39.csv'))))
NEK = {(r['eb'], canon(r['star'])): r for r in NE}
NEB = collections.defaultdict(list)
for r in NE:
    NEB[r['eb']].append(r)
ANN = {}
for a in ARR:
    rr = [r for r in NE if r['array'] == a]
    rin = np.array([float(r['r_in']) / float(r['beam']) for r in rr])
    rout = np.array([float(r['r_out']) / float(r['beam']) for r in rr])
    ne = np.array([min(512.0, float(r['n_eff'])) for r in rr])
    ANN[a] = dict(rin_med=float(np.median(rin)), rin_lo=float(rin.min()), rin_hi=float(rin.max()), rout_med=float(np.median(rout)),
                  rout_lo=float(rout.min()), rout_hi=float(rout.max()), neff_med=float(np.median(ne)), neff_lo=float(ne.min()),
                  neff_hi=float(ne.max()), rin_as=float(np.median([float(r['r_in']) for r in rr])),
                  rout_as=float(np.median([float(r['r_out']) for r in rr])), n=len(rr))
    m('RnAnnIn%s' % AN[a], '%.1f' % ANN[a]['rin_med'], 'off-star annulus inner radius in synthesised beams, median (%s)' % a)
    m('RnAnnOut%s' % AN[a], '%.0f' % ANN[a]['rout_med'] if ANN[a]['rout_med'] >= 10 else '%.1f' % ANN[a]['rout_med'],
      '... outer radius in beams, median (%s)' % a)
    m('RnAnnInAs', '%.1f' % ANN[a]['rin_as'], 'annulus inner radius, arcsec (median)') if a == '7m' else None
    m('RnAnnOutAs', '%.0f' % ANN[a]['rout_as'], 'annulus outer radius, arcsec (median)') if a == '7m' else None
    m('RnNeff%s' % AN[a], '%.0f' % ANN[a]['neff_med'], 'independent off-star positions per window (annulus area / beam area, capped at 512), median (%s)' % a)
    m('RnNeff%sLo' % AN[a], '%.0f' % ANN[a]['neff_lo'], '... smallest (%s)' % a)
    m('RnNeff%sHi' % AN[a], '%.0f' % ANN[a]['neff_hi'], '... largest (%s)' % a)
    print('    K10 %s: annulus %.1f-%.1f beams (median; arcsec %.1f-%.1f), n_eff median %.0f (%.0f-%.0f), %d windows'
          % (a, ANN[a]['rin_med'], ANN[a]['rout_med'], ANN[a]['rin_as'], ANN[a]['rout_as'], ANN[a]['neff_med'],
             ANN[a]['neff_lo'], ANN[a]['neff_hi'], ANN[a]['n']))
NSURV = ANN['7m']['neff_med']
m('RnNsurvEff', '%.0f' % NSURV, 'effective number of independent noise-only surveys used for the uncertainty of survey fractions (median 7 m n_eff)')


def neff_of(eb, star):
    r = NEK.get((eb, canon(star)))
    if r is None and len(NEB.get(eb, [])) >= 1:
        r = NEB[eb][0]
    return min(512.0, float(r['n_eff'])) if r else float('nan')


# ---------------------------------------------------------------- K6 per-candidate false-alarm probability (N4)
def win_of(eb, f):
    c = [w for w in W if w['eb'] == eb and w['lo'] - 0.011 <= f <= w['hi'] + 0.011]
    return c[0] if len(c) >= 1 else None


CF = []
for c in KIN['cands']:
    w = win_of(c['eb'], c['f_topo'])
    if w is None:
        CF.append(dict(c, window='', fap=float('nan'), k=-1, n_eff=float('nan'), fap_text='n/a'))
        continue
    v = np.asarray(w['vad'])
    k = int((v >= c['T'] - 1e-9).sum())
    ne = neff_of(w['eb'], w['star'])
    fap = k / 512.0
    res_ = 1.0 / ne if ne == ne else 1 / 512.0
    txt = ('<%s' % pfm(res_)) if k == 0 else pfm(max(fap, 0.0))
    CF.append(dict(c, window='%s %.3f-%.3f' % (w['eb'], w['lo'], w['hi']), array=w['array'], fap=fap, k=k, n_eff=ne,
                   fap_bound=res_, fap_text=txt, adkind=w['adkind']))
_byw = collections.defaultdict(list)
for r in CF:
    _byw[r['window']].append(r)
_wobs = {'%s %.3f-%.3f' % (w['eb'], w['lo'], w['hi']): w['obs_pre'] for w in W}
for wn, rs in _byw.items():
    top = max(rs, key=lambda r: r['T'])
    for r in rs:
        r['in_main'] = bool(wn) and r is top and _wobs.get(wn, 0) == 1
ck('K6a the per-window largest candidates are the main count (one per window with a counted feature)',
   sum(r['in_main'] for r in CF) == OBS['pre'] and all(_wobs.get(r['window'], 0) == 1 for r in CF if r['in_main']),
   '%d vs %d' % (sum(r['in_main'] for r in CF), OBS['pre']))
CF.sort(key=lambda r: (r['fap'] if r['fap'] == r['fap'] else 9, -r['T']))
with open(os.path.join(OUT, 'cand_fap_r46.csv'), 'w', newline='') as fh:
    keys = ['star', 'eb', 'T', 'f_topo', 'array', 'window', 'in_main', 'k', 'fap', 'fap_text', 'n_eff', 'fap_bound', 'adkind']
    wr = csv.DictWriter(fh, fieldnames=keys, extrasaction='ignore')
    wr.writeheader()
    wr.writerows(CF)
TL = KIN['tloud']
vir = [r for r in CF if r['eb'] == TL['eb'] and abs(r['T'] - TL['T']) < 1e-6]
vir = vir[0] if vir else None
rank = 1 + sum(1 for r in CF if r['fap'] == r['fap'] and vir and r['fap'] < vir['fap']) if vir else -1
ties = sum(1 for r in CF if vir and r['fap'] == vir['fap']) - 1 if vir else -1
print('    K6 per-window false-alarm probability: %d candidates; loudest (%s T %.2f) fap %s (k %d of 512, n_eff %.0f); rank %d (ties %d)'
      % (len(CF), TL['star'], TL['T'], vir['fap_text'] if vir else '?', vir['k'] if vir else -1, vir['n_eff'] if vir else -1, rank, ties))
for r in CF[:8]:
    print('       %-22s %-22s T %.2f fap %s (k %d, n_eff %.0f, %s)' % (r['star'], r['eb'], r['T'], r['fap_text'], r['k'], r['n_eff'], r.get('array')))
m('RnVirFap', (vir['fap_text'].replace('<', '$<$') if vir else '?'), 'loudest feature: share of the off-star positions of its window whose maximum (adopted estimate) reaches its T')
m('RnVirFapK', '%d' % (vir['k'] if vir else -1), '... number of those positions (of 512)')
m('RnVirNeff', '%.0f' % (vir['n_eff'] if vir else float('nan')), '... independent positions in its window')
m('RnFapNCand', '%d' % sum(r['in_main'] for r in CF), 'candidates (main count) with a per-window false-alarm probability')
_vb = vir['fap_bound'] if (vir and vir['k'] == 0) else (vir['fap'] if vir else float('nan'))
_nb = sum(1 for r in CF if r is not vir and r['in_main'] and r['k'] > 0 and r['fap'] < _vb)
_nz = [r['star'] for r in CF if r is not vir and r['in_main'] and r['k'] == 0]
m('RnFapNBelowVir', '%d' % _nb, 'candidates whose measured per-window probability lies below the 61 Vir bound (1/n_eff of its window)')
m('RnFapVirBound', pfm(_vb), 'the 61 Vir per-window bound')
m('RnFapZeroOthers', ', '.join(_nz) if _nz else 'none', 'other candidates no off-star position of their window reaches')
print('    K6 61 Vir bound %.4f; %d candidates with a smaller measured value; others never reached: %s' % (_vb, _nb, _nz))
_meas = sorted([r for r in CF if r['in_main'] and r['k'] > 0], key=lambda r: r['fap'])
m('RnFapMinStar', _meas[0]['star'] if _meas else 'none', 'main-count candidate with the smallest measured (non-zero) per-window probability')
m('RnFapMin', (_meas[0]['fap_text'].replace('<', '$<$') if _meas else '-'), '... its value')
m('RnFapNZero', '%d' % sum(1 for r in CF if r['in_main'] and r['k'] == 0), 'candidates whose T no off-star position of the window reaches')
RES['cand_fap'] = CF

# ---------------------------------------------------------------- K5 loudest feature: survey-wide share (same null as the main P)
LA = KIN['lad']['adopted']['pre']
LR = KIN['lad']['record']['pre']
for nm, v in (('VirSurv', LA['share_loud_no_tail']), ('VirSurvAll', LA['share_loud']), ('VirSurvRec', LR['share_loud_no_tail'])):
    lo_, hi_ = wilson(v, NSURV)
    m('Rn%s' % nm, pfm(v), {'VirSurv': 'share of noise-only surveys (adopted) whose largest feature away from the short list reaches the loudest T, line-filled windows left out',
                            'VirSurvAll': '... line-filled windows kept', 'VirSurvRec': '... all-positions estimate'}[nm])
    m('Rn%sLo' % nm, pfm(lo_), '... 95 % lower end with the effective number of independent surveys')
    m('Rn%sHi' % nm, pfm(hi_), '... 95 % upper end')
    print('    K5 %s %.3f (%.3f-%.3f, N_eff %.0f)' % (nm, v, lo_, hi_, NSURV))
m('RnVirT', '%.2f' % TL['T'], 'T of the loudest feature away from the short list')
m('RnVirStar', TL['star'], 'its star')
m('RnTailN', '%d' % LA['n_tail'], 'line-filled windows (own share of off-star maxima at the loudest T >= 2 %)')

# ---------------------------------------------------------------- K7 T >= 5.5 (descriptive)
lad = {(r['thr'], r['list'], r['arrays']): r for r in KIN['ladder']}
for th, T_ in ((5.25, 'Tfq'), (5.5, 'Tfh')):
    for L, LL in (('original', 'Short'), ('expanded', 'Full')):
        r = lad[(th, L, 'both')]
        m('Rn%s%sObs' % (T_, LL), '%d' % r['obs'], 'features with T >= %.2f away from the %s list: found' % (th, LL.lower()))
        m('Rn%s%sExp' % (T_, LL), f1(r['exp_lobo']) if r['exp_lobo'] >= 1 else '%.2f' % r['exp_lobo'], '... expected (adopted)')
        m('Rn%s%sP' % (T_, LL), pfm(r['p_lobo']), '... P (descriptive)')
        m('Rn%s%sPLo' % (T_, LL), pfm(r['p_lobo_lo']), '... P at the lower end of the ratio')
        m('Rn%s%sPHi' % (T_, LL), pfm(r['p_lobo_hi']), '... P at the upper end of the ratio')
    for a in ARR:
        r = lad[(th, 'original', a)]
        m('Rn%s%sObs' % (T_, AN[a]), '%d' % r['obs'], 'T >= %.2f, %s, short list: found' % (th, a))
        m('Rn%s%sExp' % (T_, AN[a]), '%.1f' % r['exp_lobo'], '... expected')
r = lad[(5.5, 'original', 'both')]
for b, nm in (('adopted_level', ''), ('adopted', 'Plain')):
    o_ = KIN['lad'][b]['pre']
    k_ = o_['ge']['5.50'][min(r['obs'], 15)]
    n_ = o_['ntrial']
    lo_, hi_ = wilson(k_ / float(n_), NSURV)
    m('RnTfhSurv%sK' % nm, '{:,}'.format(k_).replace(',', '\\,'), 'noise-only survey trials (adopted, %s) with at least the found number of T >= 5.5 features away from the short list (both arrays)' % b)
    m('RnTfhSurv%sN' % nm, '{:,}'.format(n_).replace(',', '\\,'), '... of this many trials (512 positions x line draws)')
    m('RnTfhSurv%sFrac' % nm, pfm(k_ / float(n_)) if k_ else '0', '... fraction')
    m('RnTfhSurv%sFracHi' % nm, pfm(hi_), '... 95 % upper end with the effective number of independent surveys')
    m('RnTfhSurv%sMean' % nm, '%.2f' % o_['mean']['5.50'], '... mean number per trial')
    print('    K7b %s: >= %d features at T>=5.5 in %d of %d trials (%.5f; 95%% hi %.4f); mean %.2f' % (b, r['obs'], k_, n_, k_ / float(n_), hi_, o_['mean']['5.50']))
print('    K7 T>=5.5 short: %d vs %.2f P %.4f' % (r['obs'], r['exp_lobo'], r['p_lobo']))

# ---------------------------------------------------------------- K4 HD 14055 (N6)
HDK = 'hd14055'
lam = np.asarray(n2['pre']['lam_pt'])
for mk, L in (('pre', 'Short'), ('full', 'Full')):
    Wh = [w for w in W if canon(w['star']) == HDK]
    o_h = sum(w['obs_' + mk] for w in Wh)
    e_h = sum(w['e_' + mk] for w in Wh)
    O, E = OBS[mk], E_main[mk]
    lam_mk = lam * (E_main[mk] / E_main['pre']) if mk == 'full' else lam
    lam_ex = lam_mk * (E - e_h) / E
    p_ex = float(gammainc(O - o_h, lam_ex).mean()) if O - o_h > 0 else 1.0
    p_own = float(poisson.sf(o_h - 1, e_h)) if o_h > 0 else 1.0
    # 7 m without HD 14055
    W7 = [w for w in W if w['array'] == '7m' and canon(w['star']) != HDK]
    o7, e7 = sum(w['obs_' + mk] for w in W7), sum(w['e_' + mk] for w in W7)
    p7_up = float(poisson.sf(o7 - 1, e7)) if o7 > 0 else 1.0
    p7_dn = float(poisson.cdf(o7, e7))
    m('RnHd%sObs' % L, '%d' % o_h, 'HD 14055 windows: features found (largest per window, %s list)' % L.lower())
    m('RnHd%sExp' % L, f1(e_h), '... expected from noise in its windows')
    m('RnHd%sP' % L, pfm(p_own), '... Poisson P of at least that many')
    m('RnExHd%sObs' % L, '%d' % (O - o_h), 'main count without HD 14055: found')
    m('RnExHd%sExp' % L, f1(E - e_h), '... expected')
    m('RnExHd%sP' % L, pfm(p_ex), '... P')
    m('RnExHdSev%sObs' % L, '%d' % o7, 'other 7 m systems (HD 14055 left out): found')
    m('RnExHdSev%sExp' % L, f1(e7), '... expected')
    m('RnExHdSev%sPLow' % L, pfm(p7_dn), '... Poisson P of so few or fewer')
    print('    K4 (%s) HD 14055: %d vs %.2f (P %.3g); without it %d vs %.2f P %.3f; other 7 m %d vs %.2f (P(<=) %.3f, P(>=) %.3f)'
          % (mk, o_h, e_h, p_own, O - o_h, E - e_h, p_ex, o7, e7, p7_dn, p7_up))
    RES['hd14055_' + mk] = dict(obs=o_h, exp=e_h, p_own=p_own, obs_ex=O - o_h, exp_ex=E - e_h, p_ex=p_ex, o7=o7, e7=e7, p7_low=p7_dn)
Wh = [w for w in W if canon(w['star']) == HDK]
W7o = [w for w in W if w['array'] == '7m' and canon(w['star']) != HDK]
share_h = np.array([w['nt'] / w['n'] for w in Wh])
share_o = np.array([w['nt'] / w['n'] for w in W7o])
lines_h = float(np.mean([w['a_pre'] for w in Wh]))
lines_o = float(np.mean([w['a_pre'] for w in W7o]))
mh = [w for w in Wh if w['lobo_share'] is not None]
mo = [w for w in W7o if w['lobo_share'] is not None]


def pooled(ws):
    num = sum(w['lobo_share'] for w in ws)
    den = sum(w['nt'] / w['n'] for w in ws)
    return num / den if den else float('nan')


rh = pooled(mh)
g = np.random.default_rng(4531)                              # r45 seed kept (identity with v4.45)
bs = [pooled([mo[i] for i in g.integers(0, len(mo), len(mh))]) for _ in range(4000)] if mh and mo else []
bs = np.array([b for b in bs if b == b])
r_lo, r_hi = (float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))) if bs.size else (float('nan'),) * 2
ebs_h = sorted({w['eb'] for w in Wh})
_PT = {}
for r in csv.DictReader(open(os.path.join(CHAIN, 'per_target_results_v3.99.csv'))):
    _PT.setdefault(r['eb'], []).append(r)


def _ptv(w, k):
    c = [r for r in _PT.get(w['eb'], []) if abs(float(r['flo_GHz']) - w['lo']) < 0.02 and r.get(k) not in (None, '')]
    return float(c[0][k]) if c else float('nan')


dr_h = float(np.nanmedian([_ptv(w, 'n_drift_trials') for w in Wh if w['array'] == '7m']))
dr_o = float(np.nanmedian([_ptv(w, 'n_drift_trials') for w in W7o]))
ts_h = float(np.nanmedian([_ptv(w, 'on_source_s') for w in Wh if w['array'] == '7m']))
ts_o = float(np.nanmedian([_ptv(w, 'on_source_s') for w in W7o]))
m('RnHdDrift', '%.0f' % dr_h, 'HD 14055 7 m windows: median number of drift rates searched')
m('RnHdDriftOth', '%.0f' % dr_o, 'other 7 m windows: same')
m('RnHdTime', '%.0f' % (ts_h / 60.0), 'HD 14055 7 m windows: median time on source per EB, minutes')
m('RnHdTimeOth', '%.0f' % (ts_o / 60.0), 'other 7 m windows: same')
print('    K4 HD 14055 drift rates searched median %.0f vs %.0f; time on source %.0f vs %.0f s' % (dr_h, dr_o, ts_h, ts_o))
unusual = (RES['hd14055_pre']['p_own'] < 0.01) and not (r_lo <= rh <= r_hi)
print('    K4 HD 14055: %d windows (%s), %d EBs; record off-star share >=5 median %.3f vs other 7 m %.3f; line share %.2f vs %.2f; '
      'measured ratio %.2f (%d windows) vs other 7 m (same n) 95 %% %.2f-%.2f -> data unusual (N6): %s'
      % (len(Wh), dict(collections.Counter(w['array'] for w in Wh)), len(ebs_h), np.median(share_h), np.median(share_o), lines_h,
         lines_o, rh, len(mh), r_lo, r_hi, unusual))
e_tot_h = RES['hd14055_pre']['exp']
m('RnHdNWin', '%d' % len(Wh), 'HD 14055 fine windows in the comparison')
m('RnHdNEB', '%d' % len(ebs_h), '... EBs')
m('RnHdExpShare', '%.0f' % (100 * e_tot_h / E_main['pre']), 'per cent of the expected noise count that falls in HD 14055 windows')
m('RnHdWinShare', '%.0f' % (100.0 * len(Wh) / NWIN), 'per cent of the comparison windows that are HD 14055 windows')
m('RnHdRatio', '%.2f' % rh, 'HD 14055 measured adopted/all-positions ratio')
m('RnHdRatioOthLo', '%.2f' % r_lo, 'other 7 m windows, same number drawn: 95 % lower')
m('RnHdRatioOthHi', '%.2f' % r_hi, '... upper')
m('RnHdShareMed', '%.3f' % float(np.median(share_h)), 'HD 14055: median share of off-star positions with T >= 5 (all positions)')
m('RnHdShareOthMed', '%.3f' % float(np.median(share_o)), 'other 7 m windows: same')
m('RnHdUnusual', 'yes' if unusual else 'no', 'pre-registered rule N6 data-unusual flag')
RES['hd14055'] = dict(n_win=len(Wh), ebs=ebs_h, share_med=float(np.median(share_h)), share_oth=float(np.median(share_o)),
                      lines=lines_h, lines_oth=lines_o, ratio=rh, ratio_oth=[r_lo, r_hi], unusual=unusual,
                      windows=[dict(eb=w['eb'], lo=w['lo'], hi=w['hi'], obs=w['obs_pre'], exp=w['e_pre'], share=w['nt'] / w['n'],
                                    adkind=w['adkind']) for w in Wh])

# ---------------------------------------------------------------- K8 several ways of counting (numerator / denominator)
FC = KIN['fam']
km = KIN['kmin']
for b, nm in (('adopted', ''), ('record', 'All')):
    v = FC[b]
    frac = v['K'] / float(v['N'])
    lo_, hi_ = wilson(frac, NSURV)
    m('RnTry%sK' % nm, '{:,}'.format(v['K']).replace(',', '\\,'), 'several ways of counting: (position, draw) pairs whose smallest of the eight P is at or below the observed (%s)' % b)
    m('RnTry%sN' % nm, '{:,}'.format(v['N']).replace(',', '\\,'), '... of this many (512 off-star positions x %d line draws)' % KIN['ndraw'])
    m('RnTry%sFrac' % nm, pfm(frac), '... their fraction')
    m('RnTry%sFracLo' % nm, pfm(lo_), '... 95 % lower with the effective number of independent surveys')
    m('RnTry%sFracHi' % nm, pfm(hi_), '... 95 % upper')
    m('RnTry%sPos' % nm, '%d' % v['k_any'], '... off-star positions with at least one such draw')
    m('RnTry%sLegacy' % nm, pfm(v['family_p']), '... (1 + sum of per-position shares)/(1 + 512), the v4.44 quantity (deposit only)')
    print('    K8 family (%s): K %d of %d = %.4f (%.4f-%.4f); legacy (1+S)/513 %.4f' % (b, v['K'], v['N'], frac, lo_, hi_, v['family_p']))
rule, lst = km['adopted'].split('|')
m('RnSmallP', pfm(km['p_adopted']), 'smallest of the eight P (adopted)')
m('RnSmallRule', {'largest': 'largest feature in each window', 'nearest': 'largest feature, mosaic pointing nearest the star',
                'any': 'any feature, counted by window', 'every': 'every feature'}[rule], 'its way of counting')
m('RnSmallList', 'short' if lst == 'pre' else 'full', 'its line list')
mn = [e for e in KIN['eight'] if e['rule'] == rule and e['list'] == {'pre': 'original', 'full': 'expanded'}[lst]][0]
m('RnSmallObs', '%d' % mn['obs'], '... found')
m('RnSmallExp', f1(mn['exp_lobo']), '... expected')

# ---------------------------------------------------------------- K9 star-free scaling (one sentence; table row dropped)
ow, owr = KIN['own']['pre'], KIN['ownr']['pre']
m('RnOwnExp', f1(ow['exp']), 'main count expectation with each array x its false-alarm factor in fields without a star (adopted)')
m('RnOwnP', pfm(ow['p']), '... P')
m('RnOwnFacSev', '%.2f' % KIN['own_fac']['7m'][0], 'star-free factor, 7 m (adopted, median draw)')
m('RnOwnFacTwl', '%.2f' % KIN['own_fac']['12m'][0], '... 12 m')
m('RnOwnExpRec', f1(owr['exp']), '(deposit) same with the all-positions estimate x its OWN star-free factors')
m('RnOwnFacRecSev', '%.2f' % KIN['own_fac']['7m'][1], '(deposit) all-positions star-free factor 7 m')
m('RnOwnFacRecTwl', '%.2f' % KIN['own_fac']['12m'][1], '(deposit) ... 12 m')
print('    K9 star-free: adopted %.1f P %.3f (factors %.2f/%.2f); all-positions row used its own factors %.2f/%.2f -> %.1f P %.3f'
      % (ow['exp'], ow['p'], KIN['own_fac']['7m'][0], KIN['own_fac']['12m'][0], KIN['own_fac']['7m'][1], KIN['own_fac']['12m'][1],
         owr['exp'], owr['p']))

# ---------------------------------------------------------------- K11 membership (N7)
_t2s = {canon(r['target_id']): r['system_id'] for r in csv.DictReader(open(os.path.join(CHAIN, 'sens_r28_windows.csv')))}
stars = sorted({_t2s.get(canon(w['star']), w['star']) for w in W})
ck('K11a every comparison star maps to a system', all(canon(w['star']) in _t2s for w in W), '')
m('RnNSysComp', '%d' % len(stars), 'systems in the chance comparison (every system searched with fine channels)')
_mac = {}
for f in ('numbers/survey_numbers_round103.tex',):
    for ln in open(os.path.join(CHAIN, f)):
        mm_ = re.search(r'\\renewcommand\{\\(NSysA|NSysALim|NSysALimSum)\}\{(\d+)\}', ln)
        if mm_:
            _mac[mm_.group(1)] = mm_.group(2)
m('RnNSysSearched', _mac.get('NSysA', '?'), 'systems searched (chain NSysA)')
m('RnNSysLim', _mac.get('NSysALim', '?'), 'systems with a limit (chain NSysALim)')
for nm, key in (('Lhs', 'lhs1140'), ('Barta', 'barta16112'), ('Hdc', 'hd155555c'), ('Hip', 'hip10679')):
    ws = [w for w in W if canon(w['star']) == key]
    m('Rn%sNWin' % nm, '%d' % len(ws), '%s windows in the comparison' % key)
    m('Rn%sObs' % nm, '%d' % sum(w['obs_pre'] for w in ws), '... features counted (short list)')
ck('K11 the comparison holds as many systems as were searched', str(len(stars)) == _mac.get('NSysA'), '%d vs %s' % (len(stars), _mac.get('NSysA')))

# ---------------------------------------------------------------- K12 inventory csv + the five-row chance table
with open(os.path.join(OUT, 'window_inventory_r46.csv'), 'w', newline='') as fh:
    keys = ['star', 'eb', 'array', 'lo', 'hi', 'adkind', 'x_reread', 'obs_pre', 'e_pre', 'obs_full', 'e_full', 'lobo_share', 'a_pre']
    wr = csv.DictWriter(fh, fieldnames=keys, extrasaction='ignore')
    wr.writeheader()
    for w in W:
        wr.writerow({k: (round(w[k], 5) if isinstance(w.get(k), float) else w.get(k)) for k in keys})
exec(compile(open(os.path.join(os.environ.get('N_CODE', '<work>/SETI/review_r46/code/N'), 'k46_r46.py')).read(), 'k46_r46.py', 'exec'))
REC['r46'] = {k: v for k, v in RES.items() if k != 'cand_fap'}
REC['r46']['annulus'] = ANN
REC['r46']['norm'] = NORM
if 'MACK' in globals():
    for k, v in MACK.items():
        print('   ', k, '=', v['value'])
