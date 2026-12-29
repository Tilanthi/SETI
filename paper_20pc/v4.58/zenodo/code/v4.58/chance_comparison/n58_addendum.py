# of the mask; (2) 405/403/384 window breakdown; (3) G 272-61 B coarse windows (hyd r58/n/g272b_coarse_r58.json, values pasted below).
import collections, csv, json, os, pickle, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('N_CHAIN', '<work>/SETI/r51build/i51/chain')
os.environ.setdefault('N_LOBO_DIR', '<work>/SETI/review_r49/tmpN/lobo_merged')
import numpy as np
import n48_core as NC
R58 = '<work>/SETI/review_r58'
S = pickle.load(open(R58 + '/tmpN/state58.pkl', 'rb'))
CNTD, SI = S['CNTD'], S['_SI57']
NOSO = np.array(sorted(v[0] for k, v in NC.mf.TRANS.items() if not k.startswith('SO(')))
def veto_noso(f, vb, vs):
    f = np.atleast_1d(np.asarray(f, float)); nu = f * (1 - vb / NC.C) * (1 + vs / NC.C)
    v = np.zeros(f.size, bool)
    for r in NOSO:
        v |= np.abs(nu - r) <= r * NC.HALF / NC.C
    return v | NC.screened(f)
KC = collections.defaultdict(list)
for c in NC.KIN['cands']:
    KC[c['eb']].append(c)
A = {}
chg = []
for th in (5.0, 5.5):
    n_full = n_noso = 0
    for w in CNTD:
        if w['T'] is not None:
            d = json.load(open(os.path.join(NC.LOBO, NC.ST['windows'][SI[w['key']]]['lobo_file'])))
            sp = d['sp_lobo'][0]
            ch = np.array([x[0] for x in sp], float); tt = np.array([x[1] for x in sp], float)
            f = NC.chanfreq(d, ch)
            a = bool(((tt >= th - 1e-9) & ~NC.vetoed(f, w['vb'], w['vs'], 'full')).any()) if tt.size else False
            b = bool(((tt >= th - 1e-9) & ~veto_noso(f, w['vb'], w['vs'])).any()) if tt.size else False
        else:
            cs = [c for c in KC.get(w['eb'], []) if w['lo'] - 0.011 <= c['f_topo'] <= w['hi'] + 0.011 and c['T'] >= th - 1e-9]
            a = any(not NC.vetoed(np.array([c['f_topo']]), w['vb'], w['vs'], 'full')[0] for c in cs)
            b = any(not veto_noso([c['f_topo']], w['vb'], w['vs'])[0] for c in cs)
        n_full += a; n_noso += b
        if a != b:
            chg.append((th, w['star'], w['eb'], round(w['lo'], 3)))
    A['%.1f' % th] = dict(main_full=n_full, main_noso=n_noso)
# bright windows: NONCO found no star feature T>=5 in any non-CO masked band of the t5 configuration -> bright count unchanged (1 at 5.5)
A['bright_change'] = 0
A['changed_windows'] = chg
# (2) breakdown
W = NC.ST['windows']
exc = list(csv.DictReader(open(R58 + '/tmpN/n50out/n49lib_out/excluded_windows_v49.csv'))) if os.path.exists(R58 + '/tmpN/n50out/n49lib_out/excluded_windows_v49.csv') else None
A['n_state_windows'] = len(W)
A['n_compared'] = len(CNTD)
A['dup_names'] = sorted({w['star'] for w in W if NC.norm(w['star']) in {'twa3a576064'}})
A['n_dup'] = sum(1 for w in W if NC.norm(w['star']) in {'twa3a576064'})
print(json.dumps(A, indent=1, default=str))
json.dump(A, open(R58 + '/results/N/addendum_n58.json', 'w'), indent=1, default=str)
# macros (appended to the r58-N round file; rerun n58_addendum.py after n_r58.py)
WORD = {1: 'one', 2: 'two', 7: 'seven', 8: 'eight', 19: 'nineteen'}
UKA = collections.OrderedDict()
def um(n, v, m):
    UKA[n] = dict(value=str(v), meaning=m, source='n58_addendum.py')
um('UkNoSOFiveObs', A['5.0']['main_noso'], 'main 384 windows: features T>=5 off the lines if the SO bands were not masked (Table 3 prints 31)')
um('UkNoSOHalfObs', A['5.5']['main_noso'], 'same at T>=5.5 (Table 3 prints 6)')
um('UkNoSOSevenObs', A['5.5']['main_noso'] + 1, 'same incl. the Vega bright-star window (combined; prints 7)')
um('UkNoSOSevenObsWord', WORD[A['5.5']['main_noso'] + 1], 'same, word')
um('UkFineAllWin', A['n_state_windows'] - A['n_dup'], 'fine-channel windows at the stars (Table 1): 405 record minus the 2 duplicated TWA 3A windows')
um('UkFineLineWin', A['n_state_windows'] - A['n_dup'] - A['n_compared'], 'of which dominated by a molecular line and left out of the blank-sky comparison')
um('UkFineLineWinWord', WORD[A['n_state_windows'] - A['n_dup'] - A['n_compared']], 'same, word')
G272B = json.load(open(R58 + '/results/N/g272b_coarse_r58.json'))
for th in (5.0, 5.5):
    assert all(float((np.asarray(g['ctrl_max']) >= th).mean()) == 0.0 and g['M0'] < th for g in G272B)   # adds 0 found, 0 expected
um('UkCoarseAllWin', '{:,}'.format(S['Q']['T3']['5.00']['Coarse']['win'] + len(G272B)), 'coarse windows incl. the %d of G 272-61 B; found and expected unchanged' % len(G272B))
R58N = R58 + '/results/N'
mj = json.load(open(R58N + '/macros_N.json')); mj.update(UKA); json.dump(mj, open(R58N + '/macros_N.json', 'w'), indent=1)
with open(R58N + '/survey_numbers_round5820.tex', 'a') as fh:
    for k, v in UKA.items():
        fh.write('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%% %s\n' % (k, k, v['value'], v['meaning']))
print('addendum macros', len(UKA))
