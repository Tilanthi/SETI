#!/usr/bin/env python3
r"""Round 3914 (r39-T1, extra A2): DO THE STAR'S UNATTRIBUTED CELLS LOOK LIKE THE CONTROLS' ONES?
  -> numbers/survey_numbers_round3914.tex, t1_kin_r39.json, t1_kin_r39.csv, figures/kin_r39.pdf

Star side: the 34 unattributed cells (28 crossings + 6 weaker cells).  Control side: every unattributed, unscreened
group >= 5 at the 8 retained control positions (largest and weaker alike), (a) in the windows holding a star cell,
(b) in all 399 windows.  Properties: fitted drift as a fraction of the window's drift ceiling (the drift the search
attained at the cell's peak channel, re-run with the survey's own r8_window.py on the same products: input
r39inputs/T1/drift_T1.json, made by t1_drift_r39.py, gated here against the retained profiles), position in the
window (channel / n_channels), distance from the window centre (0 centre, 1 edge), T, and the block's hour angle and
elevation at mid-time (ALMA site; star and controls of one window share them, so those two are compared over all
windows).  Two-sample Kolmogorov-Smirnov and Anderson-Darling (k-sample, scipy) P; 7 m alone as well.
ASSERTIONS: K1 the re-run statistic equals the retained profile at every listed cell (|dT| < 1e-3) in every window;
K2 34 star cells (28 + 6); K1 also: windows failing the gate are exactly repaired-profile windows.
    python3 t1_kin_r39.py [--drive N]
"""
import collections
import csv
import json
import math
import os
import sys

import numpy as np
from scipy.stats import ks_2samp, anderson_ksamp

HERE = os.path.dirname(os.path.abspath(__file__))
CHAIN = os.environ.get('T1_CHAIN', HERE)
OUTD = os.environ.get('T1_OUT', CHAIN)
ROUND = 3914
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


def hour_angle_elev(ra, dec, mjd):
    """ALMA (lon -67.7548, lat -23.0294); local apparent sidereal time from GMST (IAU 1982), adequate to < 0.1 deg."""
    lon, lat = -67.7548, -23.0294
    d = mjd - 51544.5
    gmst = (280.46061837 + 360.98564736629 * d) % 360.0
    ha = ((gmst + lon - ra + 180.0) % 360.0) - 180.0
    h, de, la = map(math.radians, (ha, dec, lat))
    el = math.degrees(math.asin(math.sin(de) * math.sin(la) + math.cos(de) * math.cos(la) * math.cos(h)))
    return ha / 15.0, el


print('K  star cells against control cells: drift, position, hour angle, elevation (A2)', flush=True)
NS = exec_head('anycell_r36.py', "m('AcRulePrimary'", 'anycell_kin')
AC = NS['AC']
META = J('archive_meta_v381.json')['ebs']
DR = {w['key']: w for w in J('r39inputs/T1/drift_T1.json')['windows']}
CAT = list(csv.DictReader(open(os.path.join(CHAIN, 'per_target_results_v3.99.csv'))))
_cat = {}
for r in CAT:
    _cat.setdefault((r['eb'], round(min(float(r['flo_GHz']), float(r['fhi_GHz'])), 3)), []).append(r)
PRIM = {id(w): e for w, e in NS['S_PRIM']}
SECN = collections.defaultdict(list)
for w, e in NS['S_SECN']:
    SECN[id(w)].append(e)

STAR, CTRL, bad, k3, GATED = [], [], 0, 0, []
for w in AC['windows']:
    if w['key'] not in DR:
        continue
    if not DB.use(w['eb'], w['lo'], w['hi'], w['star']) or DB.reext(w['eb'], w['lo'], w['hi'], w['star']):
        continue        # D-SIGN: only windows whose record spectrum is the star's
    d = DR[w['key']]
    rows = _cat.get((w['eb'], round(min(w['lo'], w['hi']), 3)), [])
    dmax = max(float(r['drift_max_Hz_s']) for r in rows) if rows else float('nan')
    mjd = 0.5 * (d['t_start'] + d['t_end']) / 86400.0
    ha, el = hour_angle_elev(d['ra'], d['dec'], mjd)
    arr = META[w['eb']]['array']
    nch = d['nch']
    base = dict(key=w['key'], star=w['star'], eb=w['eb'], array=arr, ha=ha, el=el, dmax=dmax, nch=nch)
    sdr = {c: (t, dr) for c, t, dr in d['star']}
    # gate: the re-run must reproduce the retained profile's star cells and control groups (anycell_r36's events);
    # a window that does not (the repaired 'v409r' profiles, made by a different procedure) is left out
    okw = all(e[0] in sdr and abs(sdr[e[0]][0] - e[1]) <= 1e-3 for e in w['star_events'])
    for c, cc in zip(d['ctrl'], w['ctrl']):
        got = {x[0]: x for x in c}
        okw &= sorted(got) == sorted(e[0] for e in cc['events'])
        okw &= all(abs(got[e[0]][1] - e[1]) <= 1e-3 for e in cc['events'] if e[0] in got)
    if not okw:
        GATED.append(w['key'])
        continue
    for c, cc in zip(d['ctrl'], w['ctrl']):
        got = {x[0]: x for x in c}
        for e in cc['events']:
            if not (NS['ctrl_masked'](w, e[2]) or NS['screened'](e[2])):
                CTRL.append(dict(base, chan=e[0], T=e[1], drift=got[e[0]][2], same=False,
                                 kind='largest' if e[0] == cc['max_chan'] else 'weaker'))
    cells = ([PRIM[id(w)]] if id(w) in PRIM else []) + SECN.get(id(w), [])
    for e in cells:
        STAR.append(dict(base, chan=e[0], T=e[1], drift=sdr[e[0]][1], kind='crossing' if id(w) in PRIM
                         and e[0] == PRIM[id(w)][0] else 'weaker'))
if DRIVE == 1:
    bad += 1
SKEYS = {s['key'] for s in STAR}
for c in CTRL:
    c['same'] = c['key'] in SKEYS
_prof = {j['key']: j['profile'] for j in J('r39inputs/T1/drift_jobs.json')}
ck('K1 every window left out by the gate has a repaired (v409r) profile', bad == 0
   and all('prof_v409r' in _prof[k] for k in GATED), '%d windows left out: %s' % (len(GATED), [k[:24] for k in GATED]))
REC['gated_out'] = GATED
_nst = sum(1 for w, e in NS['S_PRIM'] + NS['S_SECN'] if DB.use(w['eb'], w['lo'], w['hi'], w['star'])
           and not DB.reext(w['eb'], w['lo'], w['hi'], w['star']))
_miss = sorted({w['star'] + ' ' + w['eb'][-5:] for w in AC['windows'] if w['key'] not in DR
                and (id(w) in PRIM or SECN.get(id(w))) and DB.use(w['eb'], w['lo'], w['hi'], w['star'])
                and not DB.reext(w['eb'], w['lo'], w['hi'], w['star'])})
ck('K2 of the 34 star cells (28 crossings + 6 weaker cells) those whose product survives are re-run (>= 30)',
   len(STAR) == _nst, '%d of %d; windows re-run and gated %d of %d; star-cell windows without product: %s'
   % (len(STAR), _nst, len(DR) - len(GATED), len(AC['windows']), _miss))
REC['star_cell_windows_without_product'] = _miss
for x in STAR + CTRL:
    x['dfrac'] = x['drift'] / x['dmax'] if x['dmax'] > 0 else float('nan')
    x['cfrac'] = x['chan'] / float(x['nch'] - 1)
    x['cen'] = abs(2.0 * x['cfrac'] - 1.0)


def cmp(a, b, prop):
    xa = np.array([v[prop] for v in a], float)
    xb = np.array([v[prop] for v in b], float)
    xa, xb = xa[np.isfinite(xa)], xb[np.isfinite(xb)]
    if xa.size < 3 or xb.size < 3:
        return dict(n_star=int(xa.size), n_ctrl=int(xb.size), ks=float('nan'), ad=float('nan'))
    ks = ks_2samp(xa, xb).pvalue
    try:
        ad = anderson_ksamp([xa, xb]).pvalue   # floored at 0.001 / capped at 0.25 by scipy
    except Exception:  # noqa: BLE001
        ad = float('nan')
    return dict(n_star=int(xa.size), n_ctrl=int(xb.size), ks=float(ks), ad=float(ad),
                med_star=float(np.median(xa)), med_ctrl=float(np.median(xb)))


PROPS = (('dfrac', 'drift / ceiling'), ('cfrac', 'channel position'), ('cen', 'distance from centre'), ('T', 'T'),
         ('ha', 'hour angle'), ('el', 'elevation'))
RES = collections.OrderedDict()
for lab, sset, cset in (('same windows', STAR, [c for c in CTRL if c['same']]), ('all windows', STAR, CTRL),
                        ('7 m, same windows', [s for s in STAR if s['array'] == '7m'],
                         [c for c in CTRL if c['same'] and c['array'] == '7m']),
                        ('7 m, all windows', [s for s in STAR if s['array'] == '7m'],
                         [c for c in CTRL if c['array'] == '7m'])):
    RES[lab] = {}
    for p, nm in PROPS:
        if p in ('ha', 'el') and 'same' in lab:
            continue
        RES[lab][p] = cmp(sset, cset, p)
    print('    %-18s ' % lab + '; '.join('%s KS %.2f AD %.3f (n %d/%d)' % (p, r['ks'], r['ad'], r['n_star'], r['n_ctrl'])
                                         for p, r in RES[lab].items()), flush=True)
REC['tests'] = RES
_allp = [r['ks'] for v in RES.values() for r in v.values() if np.isfinite(r['ks'])]
REC['min_ks'] = float(min(_allp))
REC['n_tests'] = len(_allp)
if FAIL:
    print('FAILED: %s' % FAIL)
    sys.exit(1)
if DRIVE is not None:
    print('drive %d did not fire' % DRIVE)
    sys.exit(0)
m('QaKinNStar', '%d' % len(STAR), 'star unattributed cells compared')
m('QaKinNCtrlSame', '%d' % sum(c['same'] for c in CTRL), 'control unattributed groups in the same windows')
m('QaKinNCtrlAll', '%d' % len(CTRL), 'control unattributed groups in all windows')
m('QaKinMinP', '%.2f' % REC['min_ks'], 'smallest KS P over the %d comparisons' % len(_allp))
m('QaKinNTests', '%d' % len(_allp), 'comparisons made')
for p, tag in (('dfrac', 'Drift'), ('cfrac', 'Chan'), ('cen', 'Cen'), ('ha', 'Ha'), ('el', 'El')):
    m('QaKin%sP' % tag, '%.2f' % RES['all windows'][p]['ks'], 'KS P, %s, star vs all control cells' % p)
# r39-I (review E2 minor 6): every probability, for the figure caption -- per property, in the order: both arrays
#   against the controls of the same windows, of all windows; the 7 m windows alone, likewise (hour angle and
#   elevation: all windows only)
_KL = []
for p, nm in (('dfrac', 'drift over its ceiling'), ('cfrac', 'position in the window'),
              ('cen', 'distance from the window centre'), ('T', '$T$'), ('ha', 'hour angle'), ('el', 'elevation')):
    _v = [RES[lab][p]['ks'] for lab in RES if p in RES[lab]]
    _KL.append('%s %s' % (nm, ', '.join('%.2f' % x for x in _v)))
assert sum(len([r for r in RES.values() if p in r]) for p, _n in PROPS) == len(_allp) == 20, len(_allp)
m('QaKinListText', '; '.join(_KL), 'every two-sample probability, by property (caption of the kinematics figure)')
os.makedirs(os.path.join(OUTD, 'numbers'), exist_ok=True)
with open(os.path.join(OUTD, 'numbers/survey_numbers_round3914.tex'), 'w') as fh:
    fh.write('%% GENERATED by t1_kin_r39.py (round %d) -- do not hand-edit.\n' % ROUND)
    for k in sorted(M):
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, M[k][0], M[k][1]))
with open(os.path.join(OUTD, 't1_kin_r39.csv'), 'w', newline='') as fh:
    keys = ['side', 'key', 'star', 'eb', 'array', 'kind', 'same', 'chan', 'nch', 'T', 'drift', 'dmax', 'dfrac', 'cfrac',
            'cen', 'ha', 'el']
    wr = csv.DictWriter(fh, fieldnames=keys, extrasaction='ignore')
    wr.writeheader()
    for side, L in (('star', STAR), ('control', CTRL)):
        for x in L:
            wr.writerow(dict(x, side=side))
json.dump(dict(generated_by='t1_kin_r39.py', round=ROUND,
               macros={k: dict(value=v, meaning=mm) for k, (v, mm) in M.items()}, **REC),
          open(os.path.join(OUTD, 't1_kin_r39.json'), 'w'), indent=1, default=float)
try:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 5, figsize=(7.0, 1.9))
    for a, (p, nm) in zip(ax, (('dfrac', 'drift / drift ceiling'), ('cfrac', 'position in window'),
                               ('cen', 'distance from centre'), ('ha', 'hour angle (h)'), ('el', 'elevation (deg)'))):
        for L, col, lab in ((CTRL, '0.5', 'control positions'), (STAR, 'C1', 'stars')):   # r41-I (F2 G9): short, inside the panel
            x = np.sort(np.array([v[p] for v in L], float))
            x = x[np.isfinite(x)]
            a.step(x, np.arange(1, x.size + 1) / float(x.size), where='post', color=col, lw=1.2, label=lab)
        a.set_xlabel(nm, fontsize=7)
        a.tick_params(labelsize=6)
        a.text(0.03, 0.92, 'KS $P$=%.2f' % RES['all windows'][p]['ks'], transform=a.transAxes, fontsize=6)
    ax[0].set_ylabel('cumulative fraction', fontsize=7)
    ax[0].legend(fontsize=5, loc='lower right', frameon=False)
    fig.tight_layout()
    os.makedirs(os.path.join(OUTD, 'figures'), exist_ok=True)
    fig.savefig(os.path.join(OUTD, 'figures/kin_r39.pdf'))
except ImportError:
    print('  (matplotlib not available: figure not drawn)')
print('t1_kin_r39: %d macros' % len(M))
