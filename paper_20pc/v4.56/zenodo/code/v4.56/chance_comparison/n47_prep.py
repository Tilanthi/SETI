# Dumps the plain state that section n47 (n47_ana.py) needs, so the analysis can be rerun in seconds.
import pickle as _pk

_ST = dict(MASKS=MASKS, NDRAW=NDRAW, TLOUD=TLOUD, TAILSHARE=TAILSHARE, TLX={mk: TLX['whole'][mk] for mk in MASKS})
_LV_EXTRA = (5.75,)
_ALEV = {('%s|%.2f' % (mk, th)): {repr(k): v for k, v in ALEV[(mk, th)].items()} for (mk, th) in ALEV}
_TLEV = {('%s|%.2f' % (mk, th)): v for (mk, th), v in TLEV.items()}
_DEG = {('%s|%.2f' % (mk, th)): str(v) for (mk, th), v in DEGEN.items()}
for mk in MASKS:
    LVN = S2['LVNS'][mk]
    for th in _LV_EXTRA:
        _deg = bool(LVN['degenerate'](th))
        try:
            rd = LVN['reading_at'](th, True)
            _fb = False
        except Exception as ex:
            print('    n47 prep: level reading at %.2f (%s) not computable (%s) -> 5.50 shares' % (th, mk, ex))
            rd = LVN['reading_at'](5.5, True)
            _fb = True
        flat = [w for b in rd.blocks for w in b]
        _ALEV['%s|%.2f' % (mk, th)] = {repr(key): ((w['a'] if rd.EST == 'shrink' else rd.A_MEAS) if w['measured'] else w['grid'])
                                       for key, w in zip(WKEYS[mk], flat)}
        _TLEV['%s|%.2f' % (mk, th)] = rd.TL_FAC
        _DEG['%s|%.2f' % (mk, th)] = 'fallback' if _fb else str(_deg)
        print('    n47 prep: level %.2f (%s) mean attributed share %.3f, telluric %.3f, degenerate %s'
              % (th, mk, float(np.mean(list(_ALEV['%s|%.2f' % (mk, th)].values()))), rd.TL_FAC, _DEG['%s|%.2f' % (mk, th)]))
    # level counts of retained control features (how many features set each level share)
    for th in (5.0, 5.25, 5.5, 5.75):
        try:
            sc, _tl = LVN['share_counts'](th)
            _ST.setdefault('share_counts', {})['%s|%.2f' % (mk, th)] = [int(sum(v[0] for v in sc.values())), int(sum(v[1] for v in sc.values()))]
        except Exception as ex:
            _ST.setdefault('share_counts', {})['%s|%.2f' % (mk, th)] = str(ex)
_ST['ALEV'], _ST['TLEV'], _ST['DEGEN'] = _ALEV, _TLEV, _DEG
_W = []
for q in PT:
    t = q['t']
    ret = {int(kk): {mk: {'att': np.asarray(r[mk]['att']), 'scr': np.asarray(r[mk]['scr'])} for mk in MASKS} for kk, r in q['ret'].items()}
    _W.append(dict(key=repr(q['key']), eb=t['eb'], star=t['star'], array=t['array'], lo=q['key'][0][1], hi=q['key'][0][2],
                   a_pre=t['a_pre'], a_full=t['a_full'], tl_pre=t.get('tl_pre'), tl_full=t.get('tl_full'),
                   vad=np.asarray(q['vad']).copy(), vrec=np.asarray(q['vrec']).copy(), ret=ret, adkind=q['adkind'],
                   lobo_file=(match[q['key']]['file'] if q['key'] in match else None)))
_ST['windows'] = _W
_ST['DEFF'] = D_EFF
# EB-resampled expectations behind the ladder P (5.25 / 5.5) and the main reading (T >= 5)
_LAM = {}
for mk in MASKS:
    for tl in ('5.25', '5.50'):
        L_ = S2['LV'][mk][tl]
        _LAM['%s|%s' % (mk, tl)] = dict(s7=np.asarray(L_['_s7']), s12=np.asarray(L_['_s12']), e7=float(L_['_e7']), e12=float(L_['_e12']),
                                        R7={tg: RHOEFF[(mk, float(tl), tg, '7m')] for tg in ('point', 'lo', 'hi')},
                                        R12={tg: RHOEFF[(mk, float(tl), tg, '12m')] for tg in ('point', 'lo', 'hi')},
                                        RR7=RREC[(mk, float(tl), '7m')], RR12=RREC[(mk, float(tl), '12m')])
    o_, e_, p_, l_ = reading(('largest', mk), RHOEFF[(mk, 5.0, 'point', '7m')], RHOEFF[(mk, 5.0, 'point', '12m')])
    q_ = S2['_parts']('largest', mk)
    _LAM['%s|5.00' % mk] = dict(lam=np.asarray(l_), obs=o_, exp=e_, s7=np.asarray(q_['s7']), s12=np.asarray(q_['s12']),
                                e7=float(q_['ec7']), e12=float(q_['ec12']),
                                R7={tg: RHOEFF[(mk, 5.0, tg, '7m')] for tg in ('point', 'lo', 'hi')},
                                R12={tg: RHOEFF[(mk, 5.0, tg, '12m')] for tg in ('point', 'lo', 'hi')})
_ST['LAM'] = _LAM
_ST['RHO'] = {'%s|%.2f|%s' % (a, th, tg): RHO[('blind', a)][th][tg] for a in ('7m', '12m') for th in (5.0, 5.25, 5.5) for tg in ('point', 'lo', 'hi')}
_ST['DLT'] = {'%s|%s|%s' % k: v for k, v in DLT.items()}
_ST['XWIN'] = {repr(k): dict(T=v['T'], feats=v['feats']) for k, v in XWIN.items()}
_ST['ladder'] = LADDER
_ST['EIGHT'] = EIGHT
_ST['kmin'] = dict(record=kmin_rec, adopted=kmin_lobo, p_record=pobs_rec, p_adopted=pobs_lobo)
_ST['PS_E'] = {k: v for k, v in PS_E.items() if not callable(v)}
_ST['PMIN_E512'] = np.asarray(PMIN.get('E512')) if PMIN.get('E512') is not None else None
_ST['NSIMR'] = NSIMR
_ST['chain'] = CHAIN
_p47 = os.environ.get('N47_STATE', os.path.join(OUT, 'state47.pkl'))
_pk.dump(_ST, open(_p47, 'wb'))
print('    n47 prep: state written %s (%d windows)' % (_p47, len(_W)), flush=True)
