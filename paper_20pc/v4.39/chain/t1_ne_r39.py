#!/usr/bin/env python3
r"""Round 3913 (r39-T1, extra A4): HOW MANY INDEPENDENT CONTROL POSITIONS A WINDOW HAS, AND THE FIELD-LEADER
EXPECTATION WITH THAT NUMBER.  -> numbers/survey_numbers_round3913.tex, t1_ne_r39.json, t1_ne_r39.csv

N_eff = control annulus area / synthesised-beam area = pi (r_out^2 - r_in^2) / (pi theta^2 / (4 ln 2)), with r_in,
r_out the extractor's annulus (per_target_results_v3.99.csv) and theta the block's synthesised beam
(archive_meta_v381 s_resolution_arcsec, the value za5_r38 uses), for every Class A census window with a control vector.
THE FIELD LEADERS.  rankpairs_r28 (\RkCondExp = 0.53) sums, over windows, the window's unattributed chance rate times
the fraction of its above-trigger controls that beat every other position: an empirical, exchangeability-based
estimate that needs no independence (an exchangeable star leads with probability P(field max >= 5)/(n+1) whatever
the correlations).  The N_eff version asks instead how often a chance exceedance at the star would beat N_eff
INDEPENDENT positions: q_w = mean over the window's above-trigger control values T of (1 - S_w(T))^N_eff, S_w the
per-position survival function of the window's 512 control maxima (the marginal, which correlation does not bias);
E_lead = sum_w (n_trig,w/n_w) (1 - a_w) tau q_w.  The same formula with N = 512 shows what independence of the 512
would imply.  P(>= 1 leader) = 1 - exp(-E).
'Beats every control' (visibility test): with N_eff independent positions and n_f frequencies the chance that noise at
the star beats all of them is 1/(N_eff n_f + 1), not 1/(512 n_f + 1); reported as N_eff.
ASSERTIONS: E1 rankpairs_r28's own route reproduces \RkCondExp (0.53) from the same rows; E2 every window has an
annulus and a beam; N_eff > 0.
    python3 t1_ne_r39.py [--drive N]
"""
import csv
import json
import math
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CHAIN = os.environ.get('T1_CHAIN', HERE)
OUTD = os.environ.get('T1_OUT', CHAIN)
ROUND = 3913
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else None
J = lambda p: json.load(open(os.path.join(CHAIN, p)))  # noqa: E731
sys.path.insert(0, CHAIN)
import t1d_basis_r39 as DB  # noqa: E402  (the D-SIGN window basis, read at run time)
FAIL, M, REC = [], {}, {}


def ck(label, ok, detail=''):
    print('  %-78s %s  %s' % (label[:78], 'PASS' if ok else 'FAIL', detail), flush=True)
    if not ok:
        FAIL.append(label.split()[0])


def m(k, v, meaning=''):
    assert k.startswith('Qa') and k.isalpha() and k not in M, k
    M[k] = (v, meaning)


def exec_head(fname, stop, name):
    src0 = open(os.path.join(CHAIN, fname)).read()
    src = src0[:src0.index(stop)]
    ns = {'__file__': os.path.join(CHAIN, fname), '__name__': name}
    cwd, argv, so = os.getcwd(), sys.argv, sys.stdout
    os.chdir(CHAIN)
    sys.argv = [fname]
    sys.stdout = open(os.devnull, 'w')
    try:
        exec(compile(src, name, 'exec'), ns)
    finally:
        sys.argv, sys.stdout = argv, so
        os.chdir(cwd)
    return ns


print('E  N_eff and the field-leader expectation (A4)', flush=True)
RK = exec_head('rankpairs_r28.py', 'K_OBS = len(RK_OBS)', 'rank_ne')
CV = exec_head('chance_v414.py', 'E_TRIG_REL = ', 'cv414_ne')
CAT = RK['CAT']
META = J('archive_meta_v381.json')['ebs']
WIN = RK['WIN']
ck('E1 rankpairs_r28\'s route reproduces the printed field-leader expectation', '%.2f' % RK['RK_EXP'] == '0.53',
   '%.4f' % RK['RK_EXP'])
ROWS = []
bad = 0
_E_FULL = sum(w['lam'] * ((w['lead'] / float(w['n5'])) if w['n5'] else 0.0) for w in WIN)
WIN = [w for w in WIN if DB.use(CAT[w['i']]['eb'], CAT[w['i']]['flo_GHz'], CAT[w['i']]['fhi_GHz'],
                                CAT[w['i']]['star_name'])]       # D-SIGN basis (t1d_basis_r39)
for w in WIN:
    i = w['i']
    r = CAT[i]
    v = CV['ctrl_vector'](i)
    rin, rout = float(r['r_in_arcsec']), float(r['r_out_arcsec'])
    th = float(META[r['eb']]['s_resolution_arcsec'])
    if DRIVE == 1 and w is WIN[0]:      # one window loses its beam
        th = 0.0
    if not (th > 0 and rout > rin > 0) or v is None:
        bad += 1
        continue
    neff = math.pi * (rout ** 2 - rin ** 2) / (math.pi * th ** 2 / (4 * math.log(2)))
    v = np.sort(np.asarray(v, float))
    exc = v[v >= 5.0]
    if exc.size:
        surv = lambda t: (v.size - np.searchsorted(v, t, side='left')) / float(v.size)  # noqa: E731
        s = np.array([surv(t) for t in exc])
        q_eff = float(np.mean((1.0 - s) ** max(neff - 1.0, 0.0)))
        q_512 = float(np.mean((1.0 - s) ** (v.size - 1.0)))
    else:
        q_eff = q_512 = 0.0
    ROWS.append(dict(i=i, star=r['star_name'], eb=r['eb'], array=META[r['eb']]['array'], r_in=rin, r_out=rout,
                     beam=th, n_eff=neff, n_ctrl=w['n'], lam=w['lam'], q_emp=(w['lead'] / float(w['n5'])) if w['n5'] else 0.0,
                     q_eff=q_eff, q_512=q_512))
ck('E2 every window has an annulus, a beam and a control vector', bad == 0, '%d without' % bad)
if FAIL:
    print('FAILED: %s' % FAIL)
    sys.exit(1)
E_EMP = sum(r['lam'] * r['q_emp'] for r in ROWS)
E_EFF = sum(r['lam'] * r['q_eff'] for r in ROWS)
E_512 = sum(r['lam'] * r['q_512'] for r in ROWS)
P_EFF = 1.0 - math.exp(-E_EFF)
ST = {}
for a in ('7m', '12m'):
    x = np.array([r['n_eff'] for r in ROWS if r['array'] == a])
    ST[a] = dict(n=int(x.size), median=float(np.median(x)), lo=float(x.min()), hi=float(x.max()),
                 p10=float(np.percentile(x, 10)), p90=float(np.percentile(x, 90)),
                 e_eff=sum(r['lam'] * r['q_eff'] for r in ROWS if r['array'] == a),
                 e_emp=sum(r['lam'] * r['q_emp'] for r in ROWS if r['array'] == a))
print('    N_eff 7 m: median %.0f (range %.0f-%.0f, 10-90%% %.0f-%.0f), %d windows'
      % (ST['7m']['median'], ST['7m']['lo'], ST['7m']['hi'], ST['7m']['p10'], ST['7m']['p90'], ST['7m']['n']))
print('    N_eff 12 m: median %.0f (range %.0f-%.0f, 10-90%% %.0f-%.0f), %d windows'
      % (ST['12m']['median'], ST['12m']['lo'], ST['12m']['hi'], ST['12m']['p10'], ST['12m']['p90'], ST['12m']['n']))
print('    field leaders expected: empirical (printed) %.3f; independent-N_eff %.3f (P>=1 %.2f); independent-512 %.3f'
      % (E_EMP, E_EFF, P_EFF, E_512))
REC.update(n_eff=ST, e_lead_empirical=E_EMP, e_lead_neff=E_EFF, p_lead_neff=P_EFF, e_lead_indep512=E_512,
           n_windows=len(ROWS))
if FAIL:
    print('FAILED: %s' % FAIL)
    sys.exit(1)
if DRIVE is not None:
    print('drive %d did not fire' % DRIVE)
    sys.exit(0)
for a, tag in (('7m', 'Sev'), ('12m', 'Twl')):
    m('QaNeff%sMed' % tag, '%.0f' % ST[a]['median'], 'N_eff (annulus / synthesised beam), %s windows: median' % a)
    m('QaNeff%sLo' % tag, '%.0f' % ST[a]['lo'], '%s: smallest' % a)
    m('QaNeff%sHi' % tag, '%.0f' % ST[a]['hi'], '%s: largest' % a)
m('QaLeadExpEmp', '%.2f' % E_EMP, 'field leaders expected, exchangeability count (rankpairs_r28 route), D-SIGN windows')
m('QaLeadPEmp', '%.2f' % (1.0 - math.exp(-E_EMP)), 'P(>= 1 leader), exchangeability count, D-SIGN windows')
m('QaLeadExpNeff', '%.2f' % E_EFF, 'field leaders expected with N_eff independent positions')
m('QaLeadPNeff', '%.2f' % P_EFF, 'P(>= 1 leader) with N_eff')
m('QaLeadExpIndep', '%.2f' % E_512, 'the same if the 512 positions were independent')
os.makedirs(os.path.join(OUTD, 'numbers'), exist_ok=True)
with open(os.path.join(OUTD, 'numbers/survey_numbers_round3913.tex'), 'w') as fh:
    fh.write('%% GENERATED by t1_ne_r39.py (round %d) -- do not hand-edit.\n' % ROUND)
    for k in sorted(M):
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, M[k][0], M[k][1]))
with open(os.path.join(OUTD, 't1_ne_r39.csv'), 'w', newline='') as fh:
    keys = ['star', 'eb', 'array', 'r_in', 'r_out', 'beam', 'n_eff', 'n_ctrl', 'lam', 'q_emp', 'q_eff', 'q_512']
    wr = csv.DictWriter(fh, fieldnames=keys, extrasaction='ignore')
    wr.writeheader()
    for r in ROWS:
        wr.writerow(r)
json.dump(dict(generated_by='t1_ne_r39.py', round=ROUND,
               macros={k: dict(value=v, meaning=mm) for k, (v, mm) in M.items()}, **REC),
          open(os.path.join(OUTD, 't1_ne_r39.json'), 'w'), indent=1, default=float)
print('t1_ne_r39: %d macros' % len(M))
