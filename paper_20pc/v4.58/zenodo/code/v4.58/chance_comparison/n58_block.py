# ================================================================ r58 (rules_r58 N block N58-0..5; \Uk, run 5820)
# exec'd at the end of n_r58.py (globals of the reproduced r57 machinery: Q, CARR, CNTD, BRM, NC, L, _SI57, unmasked, FULL)
import gzip as _gz58
import pickle as _pk58
from scipy.spatial import cKDTree as _KD58

R58N = R58 + '/results/N'
U = collections.OrderedDict()          # r58 results
UK = collections.OrderedDict()         # \Uk macros
FAIL58 = []


import re  # noqa: E402


def um(name, val, meaning, source='n_r58.py'):
    assert re.fullmatch(r'Uk[A-Za-z]+', name), name
    UK[name] = dict(value=str(val), meaning=meaning, source=source)


import re  # noqa: E402

# ---------------------------------------------------------------- N58-0 gate: reproduction of r57
_R57J = json.load(open('<work>/SETI/review_r57/results/N/n_r57.json'))


def _eq(a, b, path=''):
    if isinstance(a, dict):
        assert set(a) == set(b), path
        for k in a:
            _eq(a[k], b[k], path + '/' + str(k))
    elif isinstance(a, list):
        assert len(a) == len(b), path
        for i, (x, y) in enumerate(zip(a, b)):
            _eq(x, y, path + '/%d' % i)
    elif isinstance(a, float) or isinstance(b, float):
        assert abs(float(a) - float(b)) <= 1e-9 * max(1.0, abs(float(a))), (path, a, b)
    else:
        assert a == b, (path, a, b)


_QJ = json.loads(json.dumps(Q, default=lambda o: o.tolist() if hasattr(o, 'tolist') else float(o)))
for _k in ('K', 'posthoc_star', 'T3'):
    _eq(_QJ[_k], _R57J[_k], _k)
U['gate_N58_0'] = 'PASS: K, posthoc_star, T3 identical to review_r57/results/N/n_r57.json'
print('N58-0 gate PASS (r57 K / posthoc_star / T3 reproduced exactly)')

# ---------------------------------------------------------------- N58-1 VEGA7
_ph = {(x['label'], x['th']): x for x in Q['posthoc_star']}
_kk = {(x['label'], x['th']): x for x in Q['K']}
V7 = {}
for th in (5.0, 5.5):
    p_, k_ = _ph[('V', th)], _kk[('V', th)]
    m_ = _ph[('M', th)]
    V7['%.1f' % th] = d_ = dict(obs=p_['obs'], obs_main=m_['obs'], obs_bright=p_['obs'] - m_['obs'], exp_lo=k_['exp_lo'], exp_hi=k_['exp_hi'],
                                exp_main=[k_['parts']['main']['exp_lo'], k_['parts']['main']['exp_hi']],
                                exp_bright=[k_['parts']['bright']['exp_lo'], k_['parts']['bright']['exp_hi']],
                                K_lo=p_['K_lo'], K_hi=p_['K_hi'], frac_lo=p_['K_lo'] / 512, frac_hi=p_['K_hi'] / 512,
                                pois_lo=float(poisson.sf(p_['obs'] - 1, k_['exp_hi'])), pois_hi=float(poisson.sf(p_['obs'] - 1, k_['exp_lo'])),
                                windows=k_['windows'])
    print('N58-1 VEGA7 T>=%.1f: %d windows; observed %d (main %d + bright %d); expected %.2f-%.2f; blank-sky trials %d-%d of 512 '
          '(%.3f-%.3f); Poisson P(>=obs) %.3f-%.3f' % (th, d_['windows'], d_['obs'], d_['obs_main'], d_['obs_bright'], d_['exp_lo'], d_['exp_hi'],
                                                    d_['K_lo'], d_['K_hi'], d_['frac_lo'], d_['frac_hi'], d_['pois_lo'], d_['pois_hi']))
v7 = V7['5.5']
v7['verdict'] = 'mild excess (post-hoc threshold)' if v7['frac_hi'] <= 0.1 else 'about as common as noise predicts'
print('N58-1 verdict:', v7['verdict'])
U['VEGA7'] = V7

# ---------------------------------------------------------------- N58-2 / N58-3 INDEP
EXW = [w for w in CNTD if w['T'] is not None]
assert len(EXW) == 285, len(EXW)
GEOM = {}
for w in EXW:
    d = json.load(open(os.path.join(NC.LOBO, NC.ST['windows'][_SI57[w['key']]]['lobo_file'])))
    dl = np.asarray(d['dl'][1:], float)
    dm = np.asarray(d['dm'][1:], float)
    GEOM[w['key']] = dict(xy=np.c_[dl, dm] / d['syn_arcsec'], pbxy=np.c_[dl, dm] / d['pb_arcsec'], syn=d['syn_arcsec'], pb=d['pb_arcsec'],
                          arr=w['array'], Tmax=np.asarray([x[0] for x in d['max_lobo'][1:]], float))
    assert np.allclose(GEOM[w['key']]['Tmax'], w['T'], atol=1e-6)
ARR58 = ('7m', '12m')
SB58 = np.array([0, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 1e9])
NB58 = len(SB58) - 1
_iu0, _iu1 = np.triu_indices(512, 1)
G2 = {}
for a in ARR58:
    ws = [w for w in EXW if w['array'] == a]
    nnm, rin, rout = [], [], []
    num = np.zeros(NB58); npr = np.zeros(NB58)
    numI = np.zeros(NB58); vsI = np.zeros(NB58)
    nn_num = nn_n = 0.0
    nn_numI = nn_vI = 0.0
    for w in ws:
        g = GEOM[w['key']]
        xy = g['xy']
        dd, ii = _KD58(xy).query(xy, 2)
        nn = dd[:, 1]
        nnm.append(np.median(nn))
        r = np.hypot(xy[:, 0], xy[:, 1])
        rin.append(r.min()); rout.append(r.max())
        z = (g['Tmax'] - g['Tmax'].mean()) / max(g['Tmax'].std(), 1e-12)
        s = np.hypot(xy[_iu0, 0] - xy[_iu1, 0], xy[_iu0, 1] - xy[_iu1, 1])
        b = np.searchsorted(SB58, s, side='right') - 1
        g['bin'] = b
        num += np.bincount(b, weights=z[_iu0] * z[_iu1], minlength=NB58)
        npr += np.bincount(b, minlength=NB58)
        nn_num += float((z * z[ii[:, 1]]).sum()); nn_n += 512
        x = (w['_um'] >= 5.5 - 1e-9).astype(float)
        p = x.mean()
        g['p55'] = p
        nb = np.bincount(b, minlength=NB58)
        numI += np.bincount(b, weights=x[_iu0] * x[_iu1], minlength=NB58) - p * p * nb
        vsI += p * (1 - p) * nb
        nn_numI += float((x * x[ii[:, 1]]).sum() - 512 * p * p); nn_vI += 512 * p * (1 - p)
    corr = 1.0 / 511
    rho = np.where(npr > 0, num / np.maximum(npr, 1) + corr, 0.0)
    rhoI = np.where(vsI > 0, numI / np.maximum(vsI, 1e-30), 0.0)
    G2[a] = dict(n_windows=len(ws), nn_median=float(np.median(nnm)), nn_p5=float(np.percentile(nnm, 5)), nn_p95=float(np.percentile(nnm, 95)),
                 r_in_median=float(np.median(rin)), r_out_median=float(np.median(rout)), rho_T=rho.tolist(), rho_ind55=rhoI.tolist(),
                 pairs=npr.tolist(), nn_rho_T=nn_num / nn_n + corr, nn_rho_ind55=(nn_numI / nn_vI) if nn_vI > 0 else None,
                 syn_median=float(np.median([GEOM[w['key']]['syn'] for w in ws])))
    print('N58-2/3 %-3s: %d windows; NN spacing median %.2f beams (5-95%% of window medians %.2f-%.2f); annulus %.1f-%.1f beams; '
          'NN rho(T) %.2f, NN rho(T>=5.5 indicator) %s; rho(T) by bin %s; indicator %s'
          % (a, len(ws), G2[a]['nn_median'], G2[a]['nn_p5'], G2[a]['nn_p95'], G2[a]['r_in_median'], G2[a]['r_out_median'], G2[a]['nn_rho_T'],
             '%.2f' % G2[a]['nn_rho_ind55'] if G2[a]['nn_rho_ind55'] is not None else '-', ' '.join('%.2f' % x for x in rho),
             ' '.join('%.2f' % x for x in rhoI)))
# pattern check: probe index k same relative position (primary-beam units) in every window
_PB = np.array([GEOM[w['key']]['pbxy'] for w in EXW])
_pat = np.median(_PB, 0)
G2['pattern_scatter_pb'] = float(np.median(np.hypot(*(_PB - _pat).transpose(2, 0, 1))))
print('N58-2 pattern: median scatter of probe k about the common pattern %.4f primary beams' % G2['pattern_scatter_pb'])
# n_eff per window (r50 rule) and survey level (r49 POSTHOC model) at T>=5.5 unmasked
NEFF58 = {}
for w in EXW:
    g = GEOM[w['key']]
    r_ = np.clip(np.asarray(G2[w['array']]['rho_T']), 0, 1); r_[-1] = 0.0
    rb = r_[g['bin']].mean()
    NEFF58[w['key']] = 512 / (1 + 511 * rb)
G2['neff_window_median'] = {a: float(np.median([NEFF58[w['key']] for w in EXW if w['array'] == a])) for a in ARR58}
numc = np.zeros(_iu0.size); denc = 0.0
for w in EXW:
    g = GEOM[w['key']]
    p = g['p55']; v = p * (1 - p)
    if v == 0:
        continue
    r_ = np.clip(np.asarray(G2[w['array']]['rho_ind55']), 0, 1); r_[-1] = 0.0
    numc += v * r_[g['bin']]
    denc += v
for w in CNTD:
    if w['T'] is None:
        p = float((w['vad'] >= 5.5 - 1e-9).mean())
        denc += p * (1 - p)
corrc = numc / denc
G2['neff_survey55'] = float(512 ** 2 / (512 + 2 * corrc.sum()))
G2['mean_trial_corr55'] = float(corrc.mean())
print('N58-3 n_eff per window (T, r50 rule) median 7 m %.0f, 12 m %.0f; survey-level effective trials at T>=5.5 (r49 model) %.0f of 512'
      % (G2['neff_window_median']['7m'], G2['neff_window_median']['12m'], G2['neff_survey55']))
nnmax = max(G2[a]['nn_rho_T'] for a in ARR58)
G2['verdict'] = 'nearly independent (one sentence)' if nnmax <= 0.1 else 'thin (N58-4)'
print('N58-3 verdict: NN rho(T) max over arrays %.2f -> %s' % (nnmax, G2['verdict']))
U['INDEP'] = G2

# ---------------------------------------------------------------- N58-4 thinning (only if N58-3 says so)


def _pb_sf(ps, k):
    """P(sum of independent Bernoulli(ps) >= k), exact convolution."""
    dist = np.zeros(len(ps) + 2); dist[0] = 1.0
    n = 0
    for p in ps:
        if p <= 0:
            continue
        n += 1
        dist[1:n + 1] = dist[1:n + 1] * (1 - p) + dist[0:n] * p
        dist[0] *= (1 - p)
    return float(dist[k:].sum())


TH4 = {}
if G2['verdict'].startswith('thin'):
    KEEP = {}
    for w in EXW:
        xy = GEOM[w['key']]['xy']
        kept = []
        for k in range(512):
            if all(np.hypot(*(xy[k] - xy[j])) >= 2.0 for j in kept):
                kept.append(k)
        KEEP[w['key']] = np.array(kept, int)
    TH4['kept_median'] = {a: float(np.median([KEEP[w['key']].size for w in EXW if w['array'] == a])) for a in ARR58}
    TH4['kept_range'] = {a: [int(min(KEEP[w['key']].size for w in EXW if w['array'] == a)), int(max(KEEP[w['key']].size for w in EXW if w['array'] == a))] for a in ARR58}
    th = 5.5
    # rates of the 99 windows (Version A lo/hi, unthinned) and bright windows (unthinned)
    r99_lo, r99_hi = [], []
    for w in CNTD:
        if w['T'] is None:
            p = float((w['vad'] >= th - 1e-9).mean())
            r99_hi.append(p)
            r99_lo.append(0.0 if w['cov'][FULL] > 0 else p)
    rb_lo, rb_hi = [], []
    for r, o in BRM:
        p = float((np.asarray(o['ctrl_max'], float) >= th).mean())
        rb_hi.append(p)
        rb_lo.append(0.0 if r['masked_frac'] > 0 else p)
    r285_all = [float((w['_um'] >= th - 1e-9).mean()) for w in EXW]
    r285_thin = [float((w['_um'][KEEP[w['key']]] >= th - 1e-9).mean()) for w in EXW]
    o_m = _ph[('M', th)]['obs']; o_v = _ph[('V', th)]['obs']
    res = {}
    for lab, o_, extra in (('M', o_m, ([], [])), ('V', o_v, (rb_lo, rb_hi))):
        for tag, r285 in (('all512', r285_all), ('thinned', r285_thin)):
            lo = _pb_sf(r285 + r99_lo + extra[0], o_)
            hi = _pb_sf(r285 + r99_hi + extra[1], o_)
            res['%s|%s' % (lab, tag)] = [lo, hi]
    # bootstrap of the thinned estimate (kept positions resampled within windows)
    rng58 = np.random.default_rng(5820)
    BS = {'M': [], 'V': []}
    hitk = [(w['_um'][KEEP[w['key']]] >= th - 1e-9).astype(float) for w in EXW]
    for _ in range(1000):
        r_b = [float(h[rng58.integers(0, h.size, h.size)].mean()) for h in hitk]
        BS['M'].append((_pb_sf(r_b + r99_lo, o_m), _pb_sf(r_b + r99_hi, o_m)))
        BS['V'].append((_pb_sf(r_b + r99_lo + rb_lo, o_v), _pb_sf(r_b + r99_hi + rb_hi, o_v)))
    for lab in ('M', 'V'):
        a_ = np.array(BS[lab])
        res['%s|boot68' % lab] = [float(np.percentile(a_[:, 0], 16)), float(np.percentile(a_[:, 1], 84))]
    # literal common index set S
    Dmin = np.full((512, 512), np.inf)
    for w in EXW:
        xy = GEOM[w['key']]['xy']
        Dmin = np.minimum(Dmin, np.hypot(xy[:, None, 0] - xy[None, :, 0], xy[:, None, 1] - xy[None, :, 1]))
    S = []
    for k in range(512):
        if all(Dmin[k, j] >= 2.0 for j in S):
            S.append(k)
    S = np.array(S, int)
    lit = {}
    for lab in ('M', 'V'):
        clo, chi = CARR[(lab, th)]
        o_ = _ph[(lab, th)]['obs']
        lit[lab] = dict(n=int(S.size), K_lo=int((clo[S] >= o_).sum()), K_hi=int((chi[S] >= o_).sum()))
    res['literal'] = lit
    TH4['res'] = res
    print('N58-4 thinning: kept positions per window median 7 m %.0f (%d-%d), 12 m %.0f (%d-%d)'
          % (TH4['kept_median']['7m'], *TH4['kept_range']['7m'], TH4['kept_median']['12m'], *TH4['kept_range']['12m']))
    for k, v in res.items():
        if k != 'literal':
            print('N58-4 %-12s P(blank sky >= observed) %.3f-%.3f' % (k, v[0], v[1]))
    print('N58-4 literal common set: |S| = %d; M K %d-%d; V K %d-%d' % (S.size, lit['M']['K_lo'], lit['M']['K_hi'], lit['V']['K_lo'], lit['V']['K_hi']))
U['THIN'] = TH4

# ---------------------------------------------------------------- N58-5 NONCO (hyd products read by hyd58/nonco_hyd_r58.py)
NCO = json.load(_gz58.open(R58N + '/nonco_out_r58.json.gz', 'rt'))
assert all(r['ok'] for r in NCO), 'missing products'
SETN = {'main': 'stars, fine (record main configuration)', 'further': 'other observations, fine', 'coarseB': 'coarse windows',
        't5': 'bright stars', 'vma': 'van Maanen coarse'}
NC5 = collections.OrderedDict()
NC5['n_windows'] = dict(collections.Counter(r['cfg'] for r in NCO))
NC5['counts'] = {'%s|%s' % k: v for k, v in sorted(collections.Counter((r['cfg'], f['cls']) for r in NCO for f in r['feats']).items())}
LIST5 = []
for r in NCO:
    for f in r['feats']:
        if f['cls'] in ('other_mol', 'recomb', 'atmos'):
            zc = f.get('zd_cat')
            if f['cls'] == 'atmos':
                origin = 'atmosphere'
            elif zc is not None and zc[1] is not None and zc[1] >= 5.0:
                origin = 'line emission'
            else:
                origin = 'unexplained'
            LIST5.append(dict(set=r['cfg'], star=r['star'], eb=r['eb'], included=r['included'], nu_star=round(f['nu_star'], 4), T=round(f['T'], 2),
                              n_ch=f['n_ch'], slope=round(f['drift']), lines=f['trans'], zero_drift_at_line=None if zc is None else round(zc[1], 2),
                              zero_drift_at_peak=None if f.get('zd_peak') is None else round(f['zd_peak'], 2), origin=origin))
NC5['features'] = LIST5
NC5['by_class'] = dict(collections.Counter(('recombination' if x['lines'] and all(l.startswith('H(') for l in x['lines']) else
                                            ('atmospheric' if not x['lines'] else 'other molecules')) for x in LIST5))
NC5['by_origin'] = dict(collections.Counter(x['origin'] for x in LIST5))
for x in LIST5:
    print('N58-5 NONCO %-8s %-12s %s nu* %.4f T %.2f (%d ch) slope %+d lines %s zero-drift S/N at line %s -> %s'
          % (x['set'], x['star'], x['eb'], x['nu_star'], x['T'], x['n_ch'], x['slope'], x['lines'], x['zero_drift_at_line'], x['origin']))
print('N58-5 NONCO: %d features in non-CO masked bands; by class %s; by origin %s; all classes %s'
      % (len(LIST5), NC5['by_class'], NC5['by_origin'], NC5['counts']))
# POSTHOC (not registered; deposit only): the same count on the lobo scale in the 285 exact windows, star vs blank sky
_spn = sorted([(k, v[0]) for k, v in NC.mf.TRANS.items() if not k.startswith(('CO(', '13CO(', 'C18O('))], key=lambda x: x[1])
_fn = np.array([x[1] for x in _spn])
st_hit = 0
bs_exp = 0.0
lobo_star = []
for w in EXW:
    d = json.load(open(os.path.join(NC.LOBO, NC.ST['windows'][_SI57[w['key']]]['lobo_file'])))
    def _nonco(ch):
        nu = NC.chanfreq(d, np.asarray(ch, float)) * (1 - w['vb'] / NC.C) * (1 + w['vs'] / NC.C)
        return np.array([bool(np.any(np.abs(x - _fn) <= _fn * NC.HALF / NC.C)) for x in np.atleast_1d(nu)])
    sp = d['sp_lobo']
    h = np.zeros(513, bool)
    for e in range(513):
        c5 = [x[0] for x in sp[e] if x[1] >= 5.0]
        if c5:
            h[e] = bool(_nonco(c5).any())
    st_hit += int(h[0])
    bs_exp += float(h[1:].mean())
    if h[0]:
        c5 = [x for x in sp[0] if x[1] >= 5.0 and _nonco([x[0]])[0]]
        lobo_star.append(dict(star=w['star'], eb=w['eb'], T=max(x[1] for x in c5)))
NC5['posthoc_lobo285'] = dict(star_windows=st_hit, blank_expected=bs_exp, star_features=lobo_star)
print('N58-5 POSTHOC (lobo scale, 285 exact windows): windows with a T>=5 feature in a non-CO molecular band: star %d, blank sky expects %.2f'
      % (st_hit, bs_exp))
U['NONCO'] = NC5

# ---------------------------------------------------------------- N58-4 repeat thresholds (hyd58/thr_thin_r58.py, found_thin_r58.py)
THR = json.load(open(R58N + '/thr_thin_r58.json'))
FND = json.load(open(R58N + '/found_thin_r58.json'))
for s, v in THR.items():
    if v['record'] is not None:
        assert abs(v['T_fw_all'] - v['record']) < 1e-9, s           # record T_fw reproduced
U['TFW'] = dict(thr=THR, found=FND, changed=[s for s, v in THR.items() if abs(v['delta']) > 0.1])
print('N58-4 repeat thresholds: changed (|delta| > 0.1):', U['TFW']['changed'], {s: round(v['delta'], 3) for s, v in THR.items()})

# ---------------------------------------------------------------- macros \Uk (letters only)
WORD = {0: 'no', 1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten'}
f1 = lambda x: '%.1f' % x                                     # noqa: E731
pct = lambda x: ('%.0f' % (100 * x)) if 100 * x >= 9.5 else ('%.1f' % (100 * x)).rstrip('0').rstrip('.')  # noqa: E731
onein = lambda x: '%.0f' % (1.0 / x)                          # noqa: E731
v5 = V7['5.5']
um('UkSevenObs', v5['obs'], 'windows at the stars (fine 384 + bright 143) whose strongest unmasked feature reaches T >= 5.5', 'N58-1')
um('UkSevenObsWord', WORD[v5['obs']].capitalize(), 'same, as a capitalised word', 'N58-1')
um('UkSevenObsWordLc', WORD[v5['obs']], 'same, lower-case word', 'N58-1')
um('UkSevenMainObs', v5['obs_main'], 'of which in the 384 fine windows of the main sample', 'N58-1')
um('UkSevenBrightObs', v5['obs_bright'], 'of which in the bright-star windows (Vega)', 'N58-1')
um('UkSevenBrightObsWord', WORD[v5['obs_bright']], 'same, word', 'N58-1')
um('UkSevenWin', '{:,}'.format(v5['windows']), 'windows in the combined set (384 + 143)', 'N58-1')
um('UkSevenExpLo', f1(v5['exp_lo']), 'blank-sky expected number at T >= 5.5, combined set, lower bound (Table 3 rows fine + bright)', 'N58-1')
um('UkSevenExpHi', f1(v5['exp_hi']), 'same, upper bound', 'N58-1')
um('UkSevenKlo', v5['K_lo'], 'blank-sky trials of 512 reaching seven, lower bound (Version A, all 512 positions)', 'N58-1')
um('UkSevenKhi', v5['K_hi'], 'same, upper bound', 'N58-1')
um('UkSevenPctLo', pct(v5['frac_lo']), 'same as per cent, lower', 'N58-1')
um('UkSevenPctHi', pct(v5['frac_hi']), 'same as per cent, upper', 'N58-1')
um('UkSevenPoisLo', '%.3f' % v5['pois_lo'], 'Poisson P(>= 7 | upper expected) (deposit only)', 'N58-1')
um('UkSevenPoisHi', '%.3f' % v5['pois_hi'], 'Poisson P(>= 7 | lower expected) (deposit only)', 'N58-1')
um('UkTrials', 512, 'blank-sky trials (positions per window)', 'record')
G = U['INDEP']
um('UkSpacingSevenM', '%.2f' % G['7m']['nn_median'], '7 m: median nearest-neighbour separation of blank-sky positions (synthesised beams)', 'N58-2')
um('UkSpacingTwelveM', f1(G['12m']['nn_median']), '12 m: same', 'N58-2')
um('UkRingSevenMIn', f1(G['7m']['r_in_median']), '7 m: inner radius of the ring of blank-sky positions (beams, median)', 'N58-2')
um('UkRingSevenMOut', f1(G['7m']['r_out_median']), '7 m: outer radius (beams, median)', 'N58-2')
um('UkRingTwelveMIn', f1(G['12m']['r_in_median']), '12 m: inner radius (beams, median)', 'N58-2')
um('UkRingTwelveMOut', '%.0f' % G['12m']['r_out_median'], '12 m: outer radius (beams, median)', 'N58-2')
um('UkNNRhoSevenM', '%.2f' % G['7m']['nn_rho_T'], '7 m: correlation of the maximum T of nearest-neighbour positions', 'N58-3')
um('UkNNRhoTwelveM', '%.2f' % G['12m']['nn_rho_T'], '12 m: same', 'N58-3')
um('UkRhoHalfBeamMax', '%.2f' % max(max(G[a]['rho_T'][2:]) for a in ARR58), 'largest correlation of maximum T for positions more than half a beam apart (both arrays)', 'N58-3')
um('UkNeffSurvey', '%.0f' % G['neff_survey55'], 'effective number of independent blank-sky trials at T >= 5.5 (of 512; r49 model)', 'N58-3')
um('UkNeffWinSevenM', '%.0f' % G['neff_window_median']['7m'], '7 m: effective independent positions per window (median, of 512)', 'N58-3')
um('UkNeffWinTwelveM', '%.0f' % G['neff_window_median']['12m'], '12 m: same', 'N58-3')
if TH4:
    rs = TH4['res']
    um('UkKeptSevenM', '%.0f' % TH4['kept_median']['7m'], '7 m: blank-sky positions kept per window at >= 2 beams spacing (median)', 'N58-4')
    um('UkKeptTwelveM', '%.0f' % TH4['kept_median']['12m'], '12 m: same', 'N58-4')
    um('UkThinMainPctLo', pct(rs['M|thinned'][0]), 'positions >= 2 beams apart: chance that blank sky gives >= 6 of the 384 main windows at T >= 5.5, lower (per cent)', 'N58-4')
    um('UkThinMainPctHi', pct(rs['M|thinned'][1]), 'same, upper (per cent)', 'N58-4')
    um('UkThinMainOneInLo', onein(rs['M|thinned'][1]), 'same as one in N, from the upper chance', 'N58-4')
    um('UkThinMainOneInHi', onein(rs['M|thinned'][0]), 'same as one in N, from the lower chance', 'N58-4')
    um('UkThinSevenPctLo', pct(rs['V|thinned'][0]), 'positions >= 2 beams apart: chance that blank sky gives >= 7 of the 527 windows (fine + bright) at T >= 5.5, lower (per cent)', 'N58-4')
    um('UkThinSevenPctHi', pct(rs['V|thinned'][1]), 'same, upper (per cent)', 'N58-4')
    um('UkThinSevenOneInLo', onein(rs['V|thinned'][1]), 'same as one in N, from the upper chance', 'N58-4')
    um('UkThinSevenOneInHi', onein(rs['V|thinned'][0]), 'same as one in N, from the lower chance', 'N58-4')
    um('UkAllMainPctLo', pct(rs['M|all512'][0]), 'all 512 positions, same calculation, main six, lower (check against 21/512)', 'N58-4')
    um('UkAllMainPctHi', pct(rs['M|all512'][1]), 'same, upper (check against 58/512)', 'N58-4')
    um('UkBootSevenPctLo', pct(rs['V|boot68'][0]), 'thinned, combined seven: 68 per cent bootstrap lower end (deposit)', 'N58-4')
    um('UkBootSevenPctHi', pct(rs['V|boot68'][1]), 'same, upper end (deposit)', 'N58-4')
    um('UkLitSetN', rs['literal']['M']['n'], 'probe indices >= 2 beams apart in every window (common set; deposit)', 'N58-4')
fv = FND.get('61 Vir', {}).get('thin')
if fv:
    um('UkTfwVirThin', '%.2f' % fv['T_fw'], '61 Vir: repeat threshold with blank-sky references >= 2 beams apart (Table 4)', 'N58-4')
    um('UkFoundVirThin', fv['found'], '61 Vir: simulated carriers of 400 found again at that threshold (Table 4)', 'N58-4')
NC5 = U['NONCO']
nn5 = len(NC5['features'])
um('UkNoncoN', nn5, 'star features (T >= 5) in masked bands of molecules other than CO, any window set', 'N58-5')
um('UkNoncoNWord', WORD[nn5], 'same, word', 'N58-5')
um('UkNoncoNWordCap', WORD[nn5].capitalize(), 'same, capitalised word', 'N58-5')
_sp = collections.Counter(x['lines'][0].split('(')[0] for x in NC5['features'])
um('UkNoncoSO', _sp.get('SO', 0), 'of which in SO bands', 'N58-5')
um('UkNoncoSOWord', WORD[_sp.get('SO', 0)], 'same, word', 'N58-5')
um('UkNoncoSiO', _sp.get('SiO', 0), 'of which in SiO bands', 'N58-5')
um('UkNoncoSiOWord', WORD[_sp.get('SiO', 0)], 'same, word', 'N58-5')
um('UkNoncoRecomb', sum(1 for r in NCO for f in r['feats'] if f['cls'] == 'recomb'), 'star features in recombination-line bands', 'N58-5')
um('UkNoncoAtm', sum(1 for r in NCO for f in r['feats'] if f['cls'] == 'atmos'), 'star features in atmospheric bands', 'N58-5')
um('UkNoncoLineSeen', NC5['by_origin'].get('line emission', 0), 'of the non-CO features, number with the line seen at zero drift (S/N >= 5)', 'N58-5')
um('UkNoncoZdMax', f1(max(x['zero_drift_at_line'] for x in NC5['features'])), 'largest zero-drift S/N at the catalogue frequency among them', 'N58-5')
um('UkNoncoBlankExp', f1(NC5['posthoc_lobo285']['blank_expected']), 'POSTHOC: blank-sky expected number of windows with such a feature (285 exact windows)', 'N58-5 POSTHOC')
um('UkNoncoStarExact', NC5['posthoc_lobo285']['star_windows'], 'POSTHOC: star windows with such a feature in the same 285 windows (lobo T)', 'N58-5 POSTHOC')
_lm = max(NC5['posthoc_lobo285']['star_features'], key=lambda x: x['T'])
um('UkNoncoLoboMax', '%.2f' % _lm['T'], 'POSTHOC: largest of them on the T scale of Tables 3 and 4 (285 exact windows)', 'N58-5 POSTHOC')
um('UkNoncoLoboMaxStar', _lm['star'].replace('HD161868', 'HD~161868'), 'POSTHOC: its star', 'N58-5 POSTHOC')
_h6 = json.load(open(R58N + '/sum_o53_record.json'))['HD 161868']    # record r53 repeat test (SO mask lifted for this star)
um('UkHdSixRepObs', _h6['n_ok'], 'HD 161868: other observations searched in the record repeat test (r53 sum_o53)', 'sum_o53')
um('UkHdSixRepObsWord', WORD[_h6['n_ok']], 'same, word', 'sum_o53')
um('UkHdSixRepThr', '%.2f' % _h6['T_fw'], 'HD 161868: repeat threshold', 'sum_o53')
um('UkHdSixRepMax', '%.2f' % _h6['star_max_T'], 'HD 161868: largest T at the star in those observations', 'sum_o53')
um('UkHdSixRepFound', '%.0f' % (_h6['P'] * _h6['N']), 'HD 161868: simulated carriers of 400 found again', 'sum_o53')
um('UkNoncoWin', '{:,}'.format(len(NCO)), 'windows read (all record configurations)', 'N58-5')

with open(R58N + '/indep_rho_n58.csv', 'w', newline='') as fh:
    wr = csv.writer(fh)
    wr.writerow(['array', 'sep_lo_beams', 'sep_hi_beams', 'pairs', 'rho_maxT', 'rho_indicator_T55'])
    for a in ARR58:
        for i in range(NB58):
            wr.writerow([a, SB58[i], SB58[i + 1] if SB58[i + 1] < 1e8 else 'inf', int(G[a]['pairs'][i]), '%.4f' % G[a]['rho_T'][i],
                         '%.4f' % G[a]['rho_ind55'][i]])
with open(R58N + '/nonco_features_n58.csv', 'w', newline='') as fh:
    wr = csv.DictWriter(fh, fieldnames=list(NC5['features'][0].keys()) if NC5['features'] else ['none'])
    wr.writeheader()
    [wr.writerow(x) for x in NC5['features']]
# Table 3 body without the two control rows (C58-W99): \UkTab macros = the reproduced r57 T3 values (N57-7 rule, Version A)
T3_ = Q['T3']
ROWS58 = (('Fine', 'Stars, fine'), ('Coarse', 'Stars, coarse'), ('Bright', 'Bright stars$^{a}$'), ('Free', 'No nearby star'))
body58 = []
for k_, lab in ROWS58:
    cells = []
    for tk, tn in (('5.00', 'Five'), ('5.50', 'Half')):
        v = T3_[tk][k_]
        p = 'UkTab%s%s' % (k_, tn)
        um(p + 'Obs', v['obs'], 'Table 3, %s, T>=%s: windows whose strongest feature away from listed lines reaches T' % (k_, tk), 'N58 / r57 T3')
        um(p + 'ExpLo', '%.1f' % v['lo'], 'Table 3, %s, T>=%s: expected from blank sky, lower bound' % (k_, tk), 'N58 / r57 T3')
        um(p + 'ExpHi', '%.1f' % v['hi'], 'Table 3, %s, T>=%s: expected from blank sky, upper bound' % (k_, tk), 'N58 / r57 T3')
        ex = ('\\%sExpLo' % p) if '%.1f' % v['lo'] == '%.1f' % v['hi'] else ('\\%sExpLo--\\%sExpHi' % (p, p))
        cells += ['\\%sObs' % p, ex]
    um('UkTab%sWin' % k_, '{:,}'.format(T3_['5.00'][k_]['win']), 'Table 3, %s: windows' % k_, 'N58 / r57 T3')
    body58.append('%s & \\UkTab%sWin & %s \\\\' % (lab, k_, ' & '.join(cells)))
TAB3 = ('%\n\\setlength{\\tabcolsep}{2pt}\n\\begin{tabular}{@{}lrrrrr@{}}\n\\hline\n'
        ' & Windows & \\multicolumn{2}{c}{$T\\ge\\StageNullTrig$} & \\multicolumn{2}{c}{$T\\ge\\RqThrH$} \\\\\n'
        ' & & found & expected & found & expected \\\\\n\\hline\n' + '\n'.join(body58) + '\n\\hline\n\\end{tabular}\n')
open(R58N + '/tab3_body_N58.tex', 'w').write(TAB3)
# ---------------------------------------------------------------- outputs
with open(R58N + '/survey_numbers_round5820.tex', 'w') as fh:
    fh.write('%% r58-N macros (\\Uk, run 5820) generated by code/N/n_r58.py (+ n58_block.py) -- do not edit\n')
    for k, v in UK.items():
        fh.write('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%% %s\n' % (k, k, v['value'], v['meaning']))
json.dump(UK, open(R58N + '/macros_N.json', 'w'), indent=1)
json.dump(U, open(R58N + '/n_r58.json', 'w'), indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else float(o))
print('N58 macros: %d; FAIL %s' % (len(UK), FAIL58 or 0))
