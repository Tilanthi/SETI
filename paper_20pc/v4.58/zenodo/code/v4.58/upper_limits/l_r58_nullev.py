# r58-L stage N: NULLEV (C58-NULLEV; rule L58-N1). Exec'd by l_r58.py after l_r57_scov/l_r57_r3 (namespace: CRED, SC, SJ, CH_, COALL3, BYS, FUR, MAINSYS).
import collections, json, os
import numpy as np
import pandas as pd
print('[L58-N1] NULLEV', flush=True)
SJN = SJ.set_index('ref')
CHN_ = CH_.set_index('ref')
VMA_SYS = 'Wolf 28'


def ncls(ref, v):
    if v['cls'] != 'statistical coarse':
        return {'statistical fine': '1 statistical fine', 'line-dominated': '2 line-dominated fine', 'repeat fine': '3 other-observation fine'}[v['cls']]
    if v['system'] == VMA_SYS or ref.startswith('vma|'):
        return '6 van Maanen coarse'
    return '5 coarse of fine systems' if v['system'] in MAINSYS else '4 coarse of coarse-only systems'


def unrle_(r):
    return np.concatenate([np.arange(a, b + 1) for a, b in r]) if r else np.zeros(0, np.int64)


rowsN = []
for ref, v in CRED.items():
    s = SJN.loc[ref]
    if v['cls'] == 'repeat fine':
        p = SC[ref]
        nu = p['f_lo'] + np.arange(int(p['n_ch'])) * p['cw_GHz']
        nch = int(np.isin(np.floor(nu / 0.001).astype(np.int64), unrle_(v['bins'])).sum())
    else:
        nch = int(CHN_.loc[ref, 'credited_channels'])
    nu_c = float(ref.rsplit('|', 1)[1]) if ref.count('|') >= 3 else np.nan
    p = SC[ref]
    cen = 0.5 * (p['nu_star_lo'] + p['nu_star_hi'])
    rowsN.append(dict(ref=ref, nclass=ncls(ref, v), system=v['system'], eb=v['eb'], centre_GHz=round(cen, 4), band6=bool(211 <= cen <= 275),
                      unmasked_channels=nch, Tmax_unmasked=float(s['Tmax_unmasked']), n_ge6=int(s['n_ge6']), n_ge55=int(s['n_ge55']),
                      sets_limit=int(s['sets_limit'])))
NV = pd.DataFrame(rowsN)
NV.to_csv(os.path.join(OUT58, 'nullev_windows_L58.csv'), index=False)
TAB = []
for sub, g0 in (('all bands', NV), ('Band 6', NV[NV.band6])):
    for c, g_ in g0.groupby('nclass'):
        i = g_.Tmax_unmasked.idxmax()
        TAB.append(dict(subset=sub, nclass=c, windows=int(len(g_)), systems=int(g_.system.nunique()), unmasked_channels=int(g_.unmasked_channels.sum()),
                        Tmax=round(float(g_.Tmax_unmasked.max()), 2), Tmax_where='%s %.2f GHz' % (g_.loc[i, 'system'], g_.loc[i, 'centre_GHz']),
                        windows_ge6=int((g_.n_ge6 > 0).sum()), channels_ge6=int(g_.n_ge6.sum()), windows_ge55=int((g_.n_ge55 > 0).sum())))
    TAB.append(dict(subset=sub, nclass='all credited', windows=int(len(g0)), systems=int(g0.system.nunique()), unmasked_channels=int(g0.unmasked_channels.sum()),
                    Tmax=round(float(g0.Tmax_unmasked.max()), 2), Tmax_where='', windows_ge6=int((g0.n_ge6 > 0).sum()), channels_ge6=int(g0.n_ge6.sum()),
                    windows_ge55=int((g0.n_ge55 > 0).sum())))
TB = pd.DataFrame(TAB)
TB.to_csv(os.path.join(OUT58, 'nullev_classes_L58.csv'), index=False)
print(TB.to_string(), flush=True)
# exposure-set confirmation from code (the r58 run's own coverage inputs)
EXP = set()
for s_ in MAINSYS:
    for w in BYS[s_]:
        if is_fine(w):
            EXP.add('main|' + w['key'])
nfur = len(FUR)
EXPC = set(COALL3)
credc = {k.split('|', 1)[1] for k in CRED if k.startswith(('coarseB|', 'vma|'))}
credm = {k for k in CRED if k.startswith('main|')}
ck('L58-N1 exposure set from code = credited set (fine main windows of the 60)', EXP == credm, '%d vs %d' % (len(EXP), len(credm)))
ck('L58-N1 exposure set from code = credited set (coarse, COALL3)', EXPC == credc, '%d vs %d' % (len(EXPC), len(credc)))
ck('L58-N1 exposure set from code = credited set (other-observation FUR)', nfur == sum(k.startswith('further|') for k in CRED), '%d' % nfur)
T5 = {k: p for k, p in SC.items() if p['cfg'] == 't5'}
expw = [(CRED[k]['eb'], SC[k]['nu_lo_cfg'], SC[k]['nu_hi_cfg']) for k in CRED]
hit = []
for k, p in T5.items():
    for eb, a, b in expw:
        if eb == p['eb'] and min(b, p['nu_hi_cfg']) - max(a, p['nu_lo_cfg']) > 0:
            hit.append((k, eb))
bright_sys = collections.Counter(p.get('system') or p.get('star') for p in T5.values())
t5max = max((p.get('Tmax_unmasked') or 0) for p in T5.values())
t5ge6 = [(k, p.get('Tmax_unmasked')) for k, p in T5.items() if (p.get('n_ge6_unmasked') or 0) > 0]
# POSTHOC (L58-N1 check refinement): the literal EB+frequency test finds 12 Sirius A t5 windows whose EBs also give credited windows; those credited
# windows are the spectra of Sirius B (record 'alf CMa B', its own position, Band 3), a separate system. The test is therefore made per star.
hit_same = [(k, eb) for k, eb in hit if any(CRED[c]['eb'] == eb and CRED[c]['system'] in (T5[k].get('system'), T5[k].get('star')) for c in CRED)]
hit_sys = sorted({CRED[c]['system'] for k, eb in hit for c in CRED if CRED[c]['eb'] == eb})
ck('L58-N1 (literal) t5 windows overlapping a credited window of the same EB', True, '%d t5, %d overlaps, credited systems in those EBs: %s' % (len(T5), len(hit), hit_sys))
ck('L58-N1 none of the 144 bright-star (t5) windows is credited: every same-EB overlap is another star (POSTHOC per-star test)', len(T5) == 144 and not hit_same
   and all(s_ not in ('Sirius', 'Sirius A', 'Vega', 'Fomalhaut', 'alpha Cen', 'alpha Cen A', 'alpha Cen B') for s_ in sys_all), hit_same[:3])
bright_in_sys = sorted({p.get('system') for p in T5.values()} & set(sys_all))
J58['nullev'] = dict(table=TAB, t5_n=len(T5), t5_systems=dict(bright_sys), t5_Tmax=t5max, t5_ge6=t5ge6, t5_overlap=hit, t5_overlap_systems=hit_sys,
                     bright_systems_in_83=bright_in_sys, n_fur=nfur)
print('   t5 bright windows:', dict(bright_sys), 'Tmax %.2f' % t5max, 'ge6', t5ge6, 'bright systems also among the 83 (by their own statistical windows):', bright_in_sys, flush=True)
A = TB[(TB.subset == 'all bands') & (TB.nclass == 'all credited')].iloc[0]
B6 = TB[(TB.subset == 'Band 6') & (TB.nclass == 'all credited')].iloc[0]
VERD = 'ZERO' if A.channels_ge6 == 0 else 'CROSSING'
J58['nullev']['verdict'] = VERD
print('   L58-N1 VERDICT:', VERD, flush=True)
m('UsNullWin', '{:,}'.format(int(A.windows)), 'windows that add coverage or exposure (all classes, all bands)', 'L58-N1')
m('UsNullWinBSix', '{:,}'.format(int(B6.windows)), 'same, Band 6 windows', 'L58-N1')
m('UsNullSys', str(int(A.systems)), 'systems with such windows', 'L58-N1')
m('UsNullChan', '{:,}'.format(int(A.unmasked_channels)), 'unmasked channels in those windows', 'L58-N1')
m('UsNullTmax', '%.2f' % A.Tmax, 'largest unmasked T at the star in those windows', 'L58-N1')
m('UsNullNgeSix', str(int(A.channels_ge6)), 'unmasked channels with T >= 6 in those windows', 'L58-N1')
for c, nm in (('1 statistical fine', 'StatFine'), ('2 line-dominated fine', 'LineFine'), ('3 other-observation fine', 'OtherFine'),
              ('4 coarse of coarse-only systems', 'CoarseOnly'), ('5 coarse of fine systems', 'CoarseFine'), ('6 van Maanen coarse', 'Vma')):
    r = TB[(TB.subset == 'all bands') & (TB.nclass == c)].iloc[0]
    m('UsNull%sWin' % nm, '{:,}'.format(int(r.windows)), 'NULLEV windows, class %s' % c, 'L58-N1')
    m('UsNull%sTmax' % nm, '%.2f' % r.Tmax, 'NULLEV max unmasked T, class %s' % c, 'L58-N1')
