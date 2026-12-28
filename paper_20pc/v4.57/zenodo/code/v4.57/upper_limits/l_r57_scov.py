# r57-L stage S: SEARCHCOV (C57-SCOV; L57-S1..S3). Exec'd by l_r57.py in the namespace of the v4.56 machinery
# (l_r55_c56 + l_r56 stages). Local part: credited universe + credited bins per window -> results/L/scov/credited_r57.json.gz.
# Join part (if hyd product scan results/L/scov/scov_r57.json.gz is present): per-window / per-class table + verdict.
import collections, csv, gzip, json, os
import numpy as np
import pandas as pd

OUT57 = '<work>/SETI/review_r57/results/L'
SCD = os.path.join(OUT57, 'scov')
os.makedirs(SCD, exist_ok=True)
BINW = 0.001


def rle_(ids):
    ids = np.unique(np.asarray(ids, np.int64))
    if ids.size == 0:
        return []
    br = np.flatnonzero(np.diff(ids) != 1)
    st_ = np.concatenate([[0], br + 1]); en = np.concatenate([br, [ids.size - 1]])
    return [[int(ids[a]), int(ids[b])] for a, b in zip(st_, en)]


def unrle(r):
    return np.concatenate([np.arange(a, b + 1) for a, b in r]) if r else np.zeros(0, np.int64)


CRED = {}
# (1) fine windows of the 60 (statistical + line-dominated), credited bins = GU['main_bins'] (star frame)
LIMW = {SLN[s]['best_window'] for s in MAINSYS}
for s in MAINSYS:
    for w in BYS[s]:
        if not is_fine(w):
            continue
        ids, pl = GU['main_bins'](w)
        lo = round(min(F(w['nu_lo_GHz']), F(w['nu_hi_GHz'])), 3)
        cls = 'statistical fine' if NCOMP.get((w['eb'], lo), 1) else 'line-dominated'
        CRED['main|' + w['key']] = dict(cls=cls, system=s, eb=w['eb'], frame='star', bins=rle_(ids), n=int(ids.size),
                                        sets_limit=int(w['key'] in LIMW), cw=abs(F(w['chan_width_Hz'])) / 1e9)
# (2) other-observation (repeat) fine windows credited (FUR, status 'limit'): credited bins = fur_bins_searched (topocentric grid, as the code)
for f in FUR:
    cand = [v for v in CKF[f['eb']] if abs(min(v['f_lo'], v['f_hi']) - f['nu_lo']) < 0.01]
    assert len(cand) == 1, (f['eb'], f['nu_lo'])
    ids, _ = fur_bins_searched(f)
    ids0, _ = _fur0(f)
    CRED['further|' + cand[0]['key']] = dict(cls='repeat fine', system=f['system'], eb=f['eb'], frame='topo', bins=rle_(ids), n=int(ids.size),
                                             n_before_edge_fix=int(ids0.size), set=f['set'],
                                             sets_limit=int(any(s_ == f['system'] and FOLD[s_]['eb'] == f['eb'] for s_ in FOLD)), cw=f['chan'] / 1e9)
# (3) coarse windows credited in the v4.56 all-systems coverage (COALL2 of stage l_r56_r2): 22 coarse-only systems + C55 726 + 3 VMA
CBK = set()
for k, d in COALL2.items():
    ids, q = coarse_bins(d['c'], d['U'], 1e15)
    tag = 'vma' if k in VMA_ADDED else 'coarseB'
    CRED[tag + '|' + k] = dict(cls='statistical coarse', system=d['system'], eb=k.split('|')[1] if '|' in k else '', frame='star', bins=rle_(ids),
                               n=int(ids.size), n_qpos=int((q > 0).sum()), sets_limit=0, cw=d['c']['chanw'] / 1e9,
                               origin='C55 726' if k in NEW and k not in VMA_ADDED else ('VMA' if k in VMA_ADDED else 'record 22 systems'))
# limit-setting coarse windows (Table 6 rows / coarse best per system) from the r56 corrected rule
for s_, r_ in CBALL_n.items():
    for tag in ('coarseB|', 'vma|'):
        if tag + r_['key'] in CRED:
            CRED[tag + r_['key']]['sets_limit'] = 1
cnt = collections.Counter(v['cls'] for v in CRED.values())
print('   SCOV credited windows by class:', dict(cnt), flush=True)
J57['scov_universe'] = dict(by_class={c: dict(n=n, GHz=sum(v['n'] for v in CRED.values() if v['cls'] == c) * BINW,
                                              systems=len({v['system'] for v in CRED.values() if v['cls'] == c}),
                                              set_limit=sum(v['sets_limit'] for v in CRED.values() if v['cls'] == c)) for c, n in cnt.items()})
json.dump(CRED, gzip.open(os.path.join(SCD, 'credited_r57.json.gz'), 'wt'))
print('   SCOV universe:', json.dumps(J57['scov_universe']), flush=True)

# ---------------------------------------------------------------- join with the hyd product scan (L57-S2/S3)
SCP = os.path.join(SCD, 'scov_r57.json.gz')
if os.path.exists(SCP):
    SC = json.load(gzip.open(SCP, 'rt'))
    rows_ = []
    for ref, v in CRED.items():
        p = SC.get(ref)
        r = dict(ref=ref, cls=v['cls'], system=v['system'], eb=v['eb'], credited_bins=v['n'], credited_GHz=v['n'] * BINW, sets_limit=v['sets_limit'],
                 product=os.path.basename(p['stem']) if p else 'MISSING', product_ok=bool(p and p.get('ok')))
        if p and p.get('ok'):
            sb = unrle(p['bins_star'] if v['frame'] == 'star' else p['bins_topo'])
            cb = unrle(v['bins'])
            miss = np.setdiff1d(cb, sb)
            r.update(searched_bins=int(cb.size - miss.size), frac_searched=(1 - miss.size / cb.size) if cb.size else 1.0, missing_bins=int(miss.size),
                     missing_first=[int(x) for x in miss[:5]], n_ch=p['n_ch'], n_finite=p['n_finite'], lin_dev=p['lin_dev'],
                     drift_max_Hz_s=p.get('drift_max_Hz_s'), n_drift=p.get('n_drift_trials'), restrict_keys=';'.join(p.get('res_restrict_keys') or []),
                     no_result_json=bool(p.get('no_result_json')), full_window=bool(p['n_finite'] == p['n_ch'] and not p.get('res_restrict_keys')),
                     Tmax_unmasked=p['Tmax_unmasked'], n_ge6=p['n_ge6_unmasked'], n_ge55=p['n_ge55_unmasked'], ge6=json.dumps(p['ge6'][:10]))
        rows_.append(r)
    SJ = pd.DataFrame(rows_)
    SJ.to_csv(os.path.join(OUT57, 'scov_windows_L57.csv'), index=False)
    # windows outside the credited set: reported only (L57-S1)
    nonc = []
    for ref, p in SC.items():
        if ref in CRED:
            continue
        nonc.append(dict(ref=ref, cfg=p['cfg'], system=p.get('system'), star=p.get('star'), set=p.get('set'), ok=p.get('ok'),
                         Tmax_unmasked=p.get('Tmax_unmasked'), n_ge6=p.get('n_ge6_unmasked'), ge6=json.dumps((p.get('ge6') or [])[:5]),
                         n_ch=p.get('n_ch'), n_finite=p.get('n_finite')))
    NC = pd.DataFrame(nonc)
    NC.to_csv(os.path.join(OUT57, 'scov_noncredited_L57.csv'), index=False)
    SUM = {}
    for c, g_ in SJ.groupby('cls'):
        SUM[c] = dict(n_windows=int(len(g_)), n_ebs=int(g_.eb.nunique()), n_systems=int(g_.system.nunique()), credited_GHz=float(g_.credited_GHz.sum()),
                      product_missing=int((~g_.product_ok).sum()), windows_not_fully_searched=int((g_.missing_bins.fillna(1) > 0).sum()),
                      missing_GHz=float(g_.missing_bins.fillna(0).sum() * BINW), min_frac=float(g_.frac_searched.min()),
                      not_full_window=int((~g_.full_window.fillna(False).astype(bool)).sum()), T_max=float(g_.Tmax_unmasked.max()),
                      n_win_ge6=int((g_.n_ge6.fillna(0) > 0).sum()), n_win_ge55=int((g_.n_ge55.fillna(0) > 0).sum()),
                      set_limit=int(g_.sets_limit.sum()), drift_max_min=float(g_.drift_max_Hz_s.min()), drift_max_max=float(g_.drift_max_Hz_s.max()))
    J57['scov_join'] = SUM
    J57['scov_noncredited'] = {c: dict(n=int(len(g_)), T_max=float(g_.Tmax_unmasked.max()), n_win_ge6=int((g_.n_ge6.fillna(0) > 0).sum()))
                               for c, g_ in NC.groupby('cfg')} if len(NC) else {}
    for c, d_ in SUM.items():
        print('   SCOV %-20s %s' % (c, d_), flush=True)
    print('   SCOV non-credited:', J57['scov_noncredited'], flush=True)

# ---------------------------------------------------------------- POSTHOC (L57-S2 refinement): channel-level join
# The coverage builds each window's 1 MHz bins on the window's OWN grid (cen = lo + (k + 1/2) BIN, labelled floor(cen/BIN)), so a bin-level
# comparison on the global grid shows 1-bin labelling offsets at window ends. C57-SCOV asks for the fraction of credited unmasked CHANNELS
# that carry a search value: credited channels = the coverage channel records that yield kept bins (main: CHN nu with ~mk, finite pl, outside
# the line mask; coarse: c nu with ~mk, finite pl, outside the mask); product channels = the stored search axis (exactly linear, lin_dev 0)
# mapped to the star frame with the product's own factor. A credited channel is searched iff a finite product channel lies within 1 % of a
# channel width. Further windows have no channel record (bins from the window span, topocentric) -> bin-level result stands for them.
if os.path.exists(SCP):
    chrows = []
    for ref, v in CRED.items():
        if v['cls'] == 'repeat fine':
            continue
        p = SC[ref]
        tag, key = ref.split('|', 1)
        if tag == 'main':
            nu, mk, pl = (np.array(x, float) for x in CHN[key])
            mk = mk.astype(bool)
        else:
            c_ = COALL2[key]['c']
            pl = np.array([x if x is not None else np.nan for x in c_['pl']], float)
            mk = np.array(c_['mk'], bool)
            nu = np.array(c_['nu'], float)
        kept = ~mk & np.isfinite(pl) & ~masked(nu)
        cw = p['cw_GHz']
        n_ = int(round((p['f_hi'] - p['f_lo']) / cw)) + 1
        fac = p['nu_star_lo'] / p['f_lo']
        prod = (p['f_lo'] + np.arange(n_) * cw) * fac
        j = np.clip(np.searchsorted(prod, nu[kept]), 1, prod.size - 1)
        dmin = np.minimum(np.abs(prod[j - 1] - nu[kept]), np.abs(prod[j] - nu[kept]))
        ok_ = dmin <= 0.01 * cw
        chrows.append(dict(ref=ref, cls=v['cls'], n_axis_cov=int(nu.size), n_axis_prod=int(p['n_ch']), axis_n_consistent=bool(n_ == p['n_ch']),
                           credited_channels=int(kept.sum()), searched_credited=int(ok_.sum()), frac=float(ok_.mean()) if kept.any() else 1.0,
                           max_offset_chan=float((dmin / cw).max()) if kept.any() else 0.0))
    CH_ = pd.DataFrame(chrows)
    CH_.to_csv(os.path.join(OUT57, 'scov_channels_L57.csv'), index=False)
    J57['scov_channels'] = {c: dict(n_windows=int(len(g_)), credited_channels=int(g_.credited_channels.sum()), searched=int(g_.searched_credited.sum()),
                                    windows_incomplete=int((g_.frac < 1).sum()), min_frac=float(g_.frac.min()), max_offset_chan=float(g_.max_offset_chan.max()),
                                    axis_inconsistent=int((~g_.axis_n_consistent).sum()), cov_axis_ne_prod=int((g_.n_axis_cov != g_.n_axis_prod).sum()))
                            for c, g_ in CH_.groupby('cls')}
    for c, d_ in J57['scov_channels'].items():
        print('   SCOV-CH %-20s %s' % (c, d_), flush=True)
