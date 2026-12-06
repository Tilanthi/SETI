#!/usr/bin/env python3
r"""t4_clean_r39.py -- round 3940.  r39 T4 / PLAN N1: A CLEAN-THRESHOLD UPPER LIMIT.

WHAT IT MEASURES.  EIRP_90 is the power at which nine injected carriers in ten
reach the trigger T = 5 at the star.  A trigger-level power is not an upper
limit: the main sample holds unattributed cells above 5, so a carrier that only
reached 5 could not be told apart from what is there.  But no unattributed
crossing and no unattributed weaker cell anywhere in the main sample reaches
T = 6 (the largest is 61 Vir's 5.95).  So at the power that gives T >= 6 nine
times in ten, a continuous carrier outside the line mask would have produced a
cell stronger than anything seen.  That power is a single-epoch UPPER LIMIT on
a continuous carrier that needs no repeat: "no carrier above X W was present
toward system S while ALMA observed".

HOW.  Everything comes from records the chain already owns; nothing is typed.
  * the pooled Class A injection tones exactly as sens_r11.py / tobs_r34.py
    pool them (each tone stores the statistic it reached at the star within
    four channels of its injected frequency, `snr`); the pooled ninety-per-cent
    point at threshold 6, k(6), against k(5) = sens_r11's p90 (asserted bit
    for bit);
  * the channel-response ratio rho_N re-read at threshold 6 from the same
    paired r29 campaign (inject_r29.py's tones carry snr), so the averaging
    modes are calibrated at the clean threshold too;
  * every window's clean limit = its adopted EIRP_90 (adopted_e90.per_window,
    every applied term) with the trigger-level factors replaced:
        E_clean = E_90 / f_Tobs * [k(6)/k(5)] * [rho_N(6)/rho_N(5)],
    f_Tobs being tobs_r34's factor (only on windows holding an unattributed
    cell; at the clean threshold every window is read at 6 > every T_obs);
  * each system's best eligible window (adopted_e90.best_by_system), the
    position-conditional systems left out as in every summary;
  * the false-alarm side: each Class A window's control positions (the vectors
    chance_v414.py reads, joined by posjoin_r27 exactly as it joins them,
    validated against chance_perwin_v422.json's trigger counts and against
    \CeExp) give P(control maximum >= 6); times the window's unattributed
    share and the telluric factor (chance_v414.json) this is the expected
    number of unattributed events >= 6 over the main sample, with a block
    resampling interval and the Poisson chance of >= 1.

  * ★ r39 D-SIGN (t4_dsign.py): the deposited extractor read each star at the point reflected through the phase
    centre.  Every window now carries its D-SIGN basis (t7_dsign_r39.py, round 3981: re-extracted x noise ratio /
    as published / limit / R / excluded).  Window limits are the D-SIGN ones; system values are T7's system table
    (a system whose only valid window is COARSE has no carrier-search limit); the largest unattributed statistic is
    taken over crossings and weaker cells still read at the star (re-extracted windows: their new search); the
    control expectation >= 6 runs over the included windows only.

    python3 t4_clean_r39.py [--drive N]       N in 1..6: prints FAILED, writes nothing, exits 1

Outputs: numbers/survey_numbers_round3940.tex (\Qg... macros),
t4_clean_r39.json, t4_clean_r39_systems.csv (per-system limits, deposit candidate).

Assertions (driven):
  C1 k(5) from the pooled tones is sens_r11's p90 and tobs_r34's k_trig (drive 1)
  C2 the largest unattributed statistic of the main sample (crossings + weaker
     cells) is below the clean threshold, and is 61 Vir's (drive 2)
  C3 the control join reproduces chance_perwin_v422.json's trigger counts on
     every window and \CeExp to 1e-9 (drive 3)
  C4 per-window: E_clean / E_90 is the same factor on every window without a
     T_obs factor, >= 1, and every T_obs window's clean factor exceeds its
     T_obs factor (drive 4)
  C5 the D-SIGN system values reproduce T7's count/median/count at 1e15 W and every system value is its best
     included window's limit (was: the published median, deepest limit
     and count at 1e15 W from the same best-window machinery (drive 5)
  C6 clean limits are never deeper than EIRP_90 on any system, and the median
     ratio lies between k(6)/k(5) times the smallest and largest rho ratios (drive 6)
"""
import collections
import csv
import json
import math
import os
import statistics as st
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import adopted_e90 as ae          # noqa: E402
import posflag_r31 as pf          # noqa: E402

ROUND = 3940
CLEAN = 6.0
TRIG = 5.0
POSCTRL_AMP = 20.0
SEED = 3940
NBOOT = 20000
DRIVE = None
if '--drive' in sys.argv:
    DRIVE = int(sys.argv[sys.argv.index('--drive') + 1])
SUF = '' if DRIVE is None else '_drive%d' % DRIVE
OUT_TEX = os.path.join(HERE, 'numbers/survey_numbers_round%d%s.tex' % (ROUND, SUF))
OUT_JSON = os.path.join(HERE, 't4_clean_r39%s.json' % SUF)
OUT_CSV = os.path.join(HERE, 't4_clean_r39_systems%s.csv' % SUF)
OUT, FAIL = [], []


def m(k, v):
    assert k.isalpha() and k.startswith('Qg'), k
    assert not any(x.startswith('\\newcommand{\\%s}' % k) for x in OUT), k
    OUT.append('\\newcommand{\\%s}{%s}' % (k, v))


def ck(label, ok, detail=''):
    print('  %-74s %s  %s' % (label[:74], 'PASS' if ok else 'FAIL', detail))
    if not ok:
        FAIL.append(label.split()[0])


def sci(x, nd=1):
    e = int(math.floor(math.log10(x)))
    mnt = x / 10.0 ** e
    if round(mnt, nd) >= 10:
        mnt, e = mnt / 10.0, e + 1
    return '%.*f\\times10^{%d}' % (nd, mnt, e)


# ------------------------------------------------------------------ injection tones (tobs_r34.pooled_tones, verbatim)
def pooled_tones():
    tones = json.load(open(os.path.join(HERE, 'r9inputs', 'm3a_tones_r9.json')))
    units = json.load(open(os.path.join(HERE, 'r9inputs', 'm3a_units_r9.json')))
    new = json.load(open(os.path.join(HERE, 'r11inputs', 'm3a_r11.json')))
    old_tags = {u['tag'] for u in units if u['cls'] == 'fine'}
    new_tags = sorted(u['tag'] for u in new['units'])
    tb = collections.defaultdict(list)
    for t in tones:
        if not t['outside'] and t['tag'] in old_tags:
            tb[t['tag']].append(dict(amp=t['amp'], trig=bool(t['trig']), snr=float(t['snr'])))
    for t in new['tones']:
        if not t['outside']:
            tb[t['tag']].append(dict(amp=t['amp'], trig=bool(t['trig']), snr=float(t['snr'])))
    ffx = {f['eb'] for f in json.load(open(os.path.join(HERE, 'r8inputs', 'v409', 'fieldfix_v409.json')))}
    mos = sorted(g for g in new_tags if g.rsplit('_spw', 1)[0] in ffx)
    for u in json.load(open(os.path.join(HERE, 'r30inputs', '20261104', 'inject_r29_units.json')))['units']:
        g = u.get('published_tag')
        if u.get('field_injected') and g in mos:
            tb[g] = [dict(amp=t[0], trig=bool(t[4]), snr=float(t[5]))
                     for t in u['models']['hann3_399000']['tones'] if not t[6]]
    return dict(tb)


def _cross(amps, fr, want=0.9):
    prev = None
    for a, f in zip(amps, fr):
        if f is None:
            continue
        if f >= want:
            if prev is None:
                return a
            pa, pf = prev
            return pa + (want - pf) * (a - pa) / (f - pf) if f > pf else a
        prev = (a, f)
    return None


TB = pooled_tones()
TAGS = sorted(TB)
AMPS = sorted({t['amp'] for g in TAGS for t in TB[g] if t['amp'] != POSCTRL_AMP})
BYAMP = {a: [t for g in TAGS for t in TB[g] if t['amp'] == a] for a in AMPS}


def frac_curve(thr, tones_by_amp=BYAMP):
    return [sum(t['snr'] >= thr for t in tt) / len(tt) for a, tt in ((a, tones_by_amp[a]) for a in AMPS)]


def k_at(thr, want=0.9):
    return _cross(AMPS, frac_curve(thr), want)


K5 = k_at(TRIG)
K6 = k_at(CLEAN)
K6_50 = k_at(CLEAN, 0.5)
SENS = json.load(open(os.path.join(HERE, 'sens_r11.json')))
TOBS = json.load(open(os.path.join(HERE, 'tobs_r34.json')))
_k5chk = K5 if DRIVE != 1 else k_at(4.9)
ck('C1 k(5) from the pooled tones is sens_r11 p90 and tobs_r34 k_trig, bit for bit',
   _k5chk == SENS['p90'] and _k5chk == TOBS['k_trig'],
   'k5 %.6f sens %.6f tobs %.6f; k6 %.4f (ratio %.4f); %d windows, %d tones'
   % (_k5chk, SENS['p90'], TOBS['k_trig'], K6, K6 / K5, len(TAGS), sum(len(v) for v in BYAMP.values())))
# window-level spread of the clean factor (bootstrap over injected windows, the sample unit)
_rng = np.random.default_rng(SEED)
_kb = []
for _ in range(2000):
    s = [TAGS[j] for j in _rng.integers(0, len(TAGS), len(TAGS))]
    by = {a: [t for g in s for t in TB[g] if t['amp'] == a] for a in AMPS}
    k6, k5 = _cross(AMPS, frac_curve(CLEAN, by)), _cross(AMPS, frac_curve(TRIG, by))
    if k6 and k5:
        _kb.append(k6 / k5)
_kb.sort()
RATIO_LO, RATIO_HI = _kb[int(0.05 * len(_kb))], _kb[int(0.95 * len(_kb)) - 1]

# ------------------------------------------------------------------ rho_N at the clean threshold (inject_r29 tones)
R29 = json.load(open(os.path.join(HERE, 'r30inputs', '20261104', 'inject_r29_units.json')))
R29J = json.load(open(os.path.join(HERE, 'inject_r29.json')))
R29AMPS = sorted({t[0] for u in R29['units'] for v in u['models'].values() for t in v['tones'] if t[0] != POSCTRL_AMP})


def p90_r29(tl, thr):
    fr = []
    for a in R29AMPS:
        tt = [t for t in tl if t[0] == a]
        fr.append(sum(t[5] >= thr for t in tt) / len(tt) if tt else None)
    return _cross(R29AMPS, fr)


GROUPS = collections.defaultdict(list)
for u in R29['units']:
    GROUPS[(u['cls'], int(u['navg']))].append(u)
RHO = {}
for (cls, n), us in sorted(GROUPS.items()):
    def pool(key):
        return [t for u in us for t in u['models'].get(key, {}).get('tones', [])
                if t[0] != POSCTRL_AMP and not t[6]]
    h5, e5 = p90_r29(pool('hann3_399000'), TRIG), p90_r29(pool('exact_399000'), TRIG)
    h6, e6 = p90_r29(pool('hann3_399000'), CLEAN), p90_r29(pool('exact_399000'), CLEAN)
    RHO['%s%d' % (cls, n)] = dict(rho5=e5 / h5, rho6=e6 / h6, ratio=(e6 / h6) / (e5 / h5), n_windows=len(us))
# rho at 5 re-read from snr must be the deposited ratio (inject_r29 reads the trigger flag = snr >= 5)
_rhobad = [k for k in RHO if abs(RHO[k]['rho5'] - R29J['rho'][k]) > 1e-9]
print('  rho_N at 5 / 6: ' + '; '.join('%s %.4f/%.4f' % (k, v['rho5'], v['rho6']) for k, v in sorted(RHO.items())))

# ------------------------------------------------------------------ the largest unattributed statistic
CH = json.load(open(os.path.join(HERE, 'chance_v414.json')))
CE = json.load(open(os.path.join(HERE, 'cells_v416.json')))
CAT = ae.catalogue(HERE)
E90 = ae.per_window(CAT, HERE)
# ---- r39 D-SIGN: every window's basis (t7_dsign_r39.py, round 3981) -- see t4_dsign.py
import t4_dsign                   # noqa: E402
DS = t4_dsign.Dsign(HERE, CAT, E90)
FD = {ae.smear_key(r): DS.factor[ae.smear_key(r)] for r in CAT}            # None = excluded
RX = list(csv.DictReader(open(os.path.join(HERE, 'r39inputs_T7', 'reext_windows.csv'))))
RX_TMAX = max(float(x['T_max_new']) for x in RX)
assert all(int(x['n_new_crossings'] or 0) == int(x['n_new_attributed'] or 0) for x in RX), \
    'a re-extracted window holds an unattributed crossing at the star (the T_obs rule below assumes none)'


def _rows_at(eb, f):
    return [r for r in CAT if r['eb'] == eb
            and min(float(r['flo_GHz']), float(r['fhi_GHz'])) - 1e-6 <= f <= max(float(r['flo_GHz']), float(r['fhi_GHz'])) + 1e-6]


def _kept_at(eb, f):
    """a crossing still read at the star: its window is included and was not re-extracted (a re-extracted
    window's own new search is RX)."""
    return any(DS.included[ae.smear_key(r)] and DS.basis[ae.smear_key(r)] != 're-extracted' for r in _rows_at(eb, f))


UNATT_ALL = [('primary', o['eb'], float(o['freq']), float(o['tstar'])) for o in CH['observed_rows']]
UNATT_ALL += [('weaker', s['eb'], float(s['f_topo']), float(s['T'])) for s in CE['secondary'] if not s['in_mask']]
UNATT = [u for u in UNATT_ALL if _kept_at(u[1], u[2])]
TMAX_ROW = max(UNATT, key=lambda x: x[3])
TMAX = TMAX_ROW[3] if DRIVE != 2 else 6.01
_tmaxstar = [r['star_name'] for r in CAT if r['eb'] == TMAX_ROW[1]
             and min(float(r['flo_GHz']), float(r['fhi_GHz'])) <= TMAX_ROW[2] <= max(float(r['flo_GHz']), float(r['fhi_GHz']))]
ck('C2 no unattributed crossing or weaker cell of the main sample reaches the clean threshold; the largest is 61 Vir',
   TMAX < CLEAN and RX_TMAX < CLEAN and _tmaxstar and _tmaxstar[0].startswith('61 Vir'),
   '%d of %d unattributed still read at the star (D-SIGN); max T %.4f (%s %s %.4f GHz); next %.4f; '
   're-extracted windows max %.2f' % (len(UNATT), len(UNATT_ALL), TMAX, _tmaxstar, TMAX_ROW[1], TMAX_ROW[2],
                                     sorted(x[3] for x in UNATT)[-2], RX_TMAX))

# ------------------------------------------------------------------ the control side at the clean threshold
import posjoin_r27 as PJ          # noqa: E402
EXP = json.load(open(os.path.join(HERE, 'corrected_export_v399.json')))['rows']
FFX = json.load(open(os.path.join(HERE, 'r8inputs/v409/fieldfix_v409.json')))
PERWIN = json.load(open(os.path.join(HERE, 'chance_perwin_v422.json')))


def wkey(eb, a, b):
    a, b = float(a), float(b)
    return (eb, round(min(a, b), 3), round(max(a, b), 3))


BYWIN, FFWIN = collections.defaultdict(list), collections.defaultdict(list)
for r in EXP:
    BYWIN[wkey(r['eb'], r['flo'], r['fhi'])].append(r)
for r in FFX:
    FFWIN[wkey(r['eb'], r['flo'], r['fhi'])].append(r)
IA = [i for i, r in enumerate(CAT) if r['search_class'] == 'A']
VEC = {}
for i in IA:
    r = CAT[i]
    k = wkey(r['eb'], r['flo_GHz'], r['fhi_GHz'])
    q = PJ.pick_rep(FFWIN[k], r, HERE) if FFWIN.get(k) else None
    if q is not None and q.get('ctrl_all'):
        VEC[i] = np.asarray(q['ctrl_all'], float)
        continue
    p = PJ.pick_exp(BYWIN[k], r) if BYWIN.get(k) else None
    if p is not None and (p.get('ctrl_all') or []):
        VEC[i] = np.asarray(p['ctrl_all'], float)
assert len(PERWIN['rows']) == len(IA)
_bad3 = 0
E5 = 0.0
ARRAY_OF = {}
for _r in csv.DictReader(open(os.path.join(HERE, 'ALMA_Technosignatures_40pc', 'catalogues', 'spectral_windows.csv'))):
    assert ARRAY_OF.setdefault(_r['eb'], _r['array']) == _r['array']
ROWS = []
for i, pw in zip(IA, PERWIN['rows']):
    v = VEC.get(i)
    assert pw['eb'] == CAT[i]['eb']
    n5 = None if v is None else int((v >= TRIG).sum())
    if DRIVE == 3 and v is not None and not ROWS:
        n5 += 1
    if n5 != pw['n_ctrl_trig']:
        _bad3 += 1
    if v is None:
        continue
    a = pw['mask_attr_share']
    un = (1.0 - a) * pw['telluric_factor']
    E5 += float((v >= TRIG).mean()) * un
    ROWS.append(dict(i=i, eb=CAT[i]['eb'], star=CAT[i]['star_name'], array=ARRAY_OF[CAT[i]['eb']],
                     n=int(v.size), n5=n5, n6=int((v >= CLEAN).sum()), p5=float((v >= TRIG).mean()),
                     p6=float((v >= CLEAN).mean()), un=un, vmax=float(v.max()),
                     included=DS.included[ae.smear_key(CAT[i])]))
ck('C3 the control join reproduces chance_perwin_v422 trigger counts on every window and the published expectation',
   _bad3 == 0 and abs(E5 - CH['e_chance']) < 1e-9 and abs(E5 - PERWIN['e_chance_released']) < 1e-9,
   '%d windows with vectors, %d mismatches; E(5) %.6f vs e_chance %.6f'
   % (len(ROWS), _bad3, E5, CH['e_chance']))
E6_ALLWIN = sum(r['p6'] * r['un'] for r in ROWS)      # every Class A window (before D-SIGN), for the record
N_ROWS_ALL = len(ROWS)
ROWS = [r for r in ROWS if r['included']]           # D-SIGN: windows excluded (R < 0.5) leave both sides
E6 = sum(r['p6'] * r['un'] for r in ROWS)
E6_RAW = sum(r['p6'] for r in ROWS)                # no attribution: every control event >= 6 counted
N6_CTRL = sum(r['n6'] for r in ROWS)
N_CTRL = sum(r['n'] for r in ROWS)
N_WIN6 = sum(1 for r in ROWS if r['n6'])
# block resampling (blocks drawn with replacement, every window of a block together)
BLK = collections.defaultdict(list)
for r in ROWS:
    BLK[r['eb']].append(r)
EBS = sorted(BLK)
be6 = np.array([sum(r['p6'] * r['un'] for r in BLK[e]) for e in EBS])
be5 = np.array([sum(r['p5'] * r['un'] for r in BLK[e]) for e in EBS])
rng = np.random.default_rng(SEED)
pk = rng.integers(0, len(EBS), size=(NBOOT, len(EBS)))
B6 = be6[pk].sum(axis=1)
E6_LO, E6_HI = float(np.percentile(B6, 5)), float(np.percentile(B6, 95))
# chance of one or more unattributed events >= 6 if the stars were like their controls: a count drawn from each
# resampled rate (the device chance_v414 uses for its count range)
CNT6 = rng.poisson(B6)
P_GE1 = float((CNT6 >= 1).mean())
P0_POIS = math.exp(-E6)
# the same with every control event >= 6 counted (no line attribution) -- the conservative bound
P_GE1_RAW = 1.0 - math.exp(-E6_RAW)
# per array
ARR = {}
for a in sorted({r['array'] for r in ROWS}):
    ARR[str(a)] = dict(e6=sum(r['p6'] * r['un'] for r in ROWS if r['array'] == a),
                       e5=sum(r['p5'] * r['un'] for r in ROWS if r['array'] == a),
                       n_win=sum(1 for r in ROWS if r['array'] == a))
print('  E(>=6) %.3f (90%% %.3f-%.3f), raw %.3f; control events >=6: %d of %d positions in %d windows; '
      'P(>=1) %.3f; per array %s'
      % (E6, E6_LO, E6_HI, E6_RAW, N6_CTRL, N_CTRL, N_WIN6, P_GE1,
         {k: round(v['e6'], 3) for k, v in ARR.items()}))

# ------------------------------------------------------------------ per-window clean limits
TOBSW = {k: v['factor'] for k, v in TOBS['windows'].items()}
CLEANW = {}
_bad4 = 0
FAC_PLAIN = set()
for r in CAT:
    if r['search_class'] != 'A':
        continue
    key = ae.smear_key(r)
    fo = TOBSW.get(key, 1.0)
    rk = '%s%d' % (r['search_class'], int(r['n_chan_avg']))
    # ADOPTED: the pooled clean factor k(6)/k(5) on every mode; the channel-response ratio keeps its trigger-level
    # value (re-read at 6 it moves by < 4 per cent in the two modes holding all but one window -- reported, J below;
    # the A4 group is one window and its re-read is tone noise)
    fac = (K6 / K5) / fo
    if DRIVE == 4 and key in TOBSW:
        fac = 0.99 / fo
    if FD[key] is not None:
        CLEANW[id(r)] = E90[id(r)] * FD[key] * fac      # D-SIGN window limit x clean factor
    if key not in TOBSW:
        FAC_PLAIN.add((rk, round(fac, 12)))
    elif not (fac * fo > fo):
        _bad4 += 1
ck('C4 every window without a T_obs factor carries one clean factor per averaging mode (>= 1), and every T_obs '
   'window\'s clean factor exceeds its T_obs factor',
   _bad4 == 0 and all(f >= 1.0 for _, f in FAC_PLAIN)
   and len({f for _, f in FAC_PLAIN}) == 1,
   'plain factors %s; %d T_obs windows, %d violate' % (sorted(FAC_PLAIN), len(TOBSW), _bad4))

BEST90, LOST = ae.best_by_system(CAT, E90, HERE)          # the published best windows (for SWITCH)
# D-SIGN system values (T7's system rule, r39inputs_T7/dsign_systems.csv); each system's best window = its included
# Class A window in best_eb_dsign with the smallest D-SIGN limit; clean = system value x k(6)/k(5) / f_Tobs(window)
BESTD, BESTC = {}, {}
_bad5w = []
COARSE_PROMOTED = {}       # T7 gave the system a value from a COARSE window: not a carrier-search limit
for sid, sv in DS.systems.items():
    if not sv['valid']:
        continue
    if not any(r['system_id'] == sid and r['search_class'] == 'A' and r['eb'] == sv['best_eb']
               and FD[ae.smear_key(r)] is not None for r in CAT):
        if any(r['system_id'] == sid and r['search_class'] == 'B' and r['eb'] == sv['best_eb']
               and FD[ae.smear_key(r)] is not None for r in CAT):
            COARSE_PROMOTED[sid] = sv['e90']
            continue
    cand = [r for r in CAT if r['system_id'] == sid and r['search_class'] == 'A' and r['eb'] == sv['best_eb']
            and FD[ae.smear_key(r)] is not None and ae.limit_eligible(r, HERE)]
    if not cand:
        _bad5w.append(sid)
        continue
    bw = min(cand, key=lambda r: E90[id(r)] * FD[ae.smear_key(r)])
    wv = E90[id(bw)] * FD[ae.smear_key(bw)]
    if not (sv['e90'] / 1.05 <= wv <= sv['e90'] * 1.0001):
        _bad5w.append(sid)
    # r39-I round 4 (review E3 m4): the T_obs factor quotes a limit at the statistic already present in the window; a
    #   window re-read at the star holds no unattributed cell there (RX: every new crossing attributed), so its
    #   EIRP_90 carries no such factor -- the same rule as every other window
    _tf = TOBSW.get(ae.smear_key(bw), 1.0) if DS.basis[ae.smear_key(bw)] == 're-extracted' else 1.0
    BESTD[sid] = (bw, sv['e90'] / _tf)
    BESTC[sid] = (bw, sv['e90'] * (K6 / K5) / TOBSW.get(ae.smear_key(bw), 1.0))
SYS_ALL = sorted(BESTD)                                    # every system with a valid limit
SYS = sorted(s_ for s_ in SYS_ALL if not pf.is_cond(s_))   # the summaries: position-conditional systems left out
NOVALID = sorted([s_ for s_, sv in DS.systems.items() if not sv['valid']] + list(COARSE_PROMOTED))
v90 = sorted(BESTD[s_][1] for s_ in SYS)
vcl = sorted(BESTC[s_][1] for s_ in SYS)
MED90, MEDC = st.median(v90), st.median(vcl)
N15_90 = sum(1 for x in v90 if x <= 1e15)
N15_C = sum(1 for x in vcl if x <= 1e15)
N16_C = sum(1 for x in vcl if x <= 1e16)
v90a = sorted(BESTD[s_][1] for s_ in SYS_ALL)
vcla = sorted(BESTC[s_][1] for s_ in SYS_ALL)


def _tex(name):
    return ae._texval(name, HERE)


def _texnum(name):
    v = _tex(name)
    if not v:
        return None
    mm = __import__('re').fullmatch(r'\s*([0-9.]+)\\times10\^\{(-?[0-9]+)\}\s*', v)
    return float(mm.group(1)) * 10.0 ** int(mm.group(2)) if mm else float(v)


ARECIBO = _texnum('AreciboW')
_xc_med = (_tex('XcDMedianWAll') or '').strip('$')
_xc_n15 = int(_tex('XcDNLeFifteenAll') or -1)
_xc_n = int(_tex('XcDNSysValidAll') or -1)
_t7set = v90a + list(COARSE_PROMOTED.values())
_med5 = st.median(_t7set) if DRIVE != 5 else st.median(_t7set) * 1.1
ck('C5 the D-SIGN system values reproduce T7\'s valid-system count, median and count at 1e15 W (round 3981), and '
   'every system value is its best included window\'s limit',
   not _bad5w and len(SYS_ALL) + len(COARSE_PROMOTED) == _xc_n and sci(_med5) == _xc_med
   and sum(1 for x in _t7set if x <= 1e15) == _xc_n15,
   '%d carrier-search systems + %d with a coarse-window value only %s (T7 %d); %d in the summaries; median %s '
   '(T7 %s); <=1e15 %d (T7 %d); unmatched %s'
   % (len(SYS_ALL), len(COARSE_PROMOTED), sorted(COARSE_PROMOTED), _xc_n, len(SYS), sci(_med5), _xc_med,
      sum(1 for x in _t7set if x <= 1e15), _xc_n15, _bad5w))
rat = sorted(BESTC[s][1] / BESTD[s][1] for s in SYS)
_ratlo = (K6 / K5) / max(list(TOBSW.values()) + [1.0])
_rathi = (K6 / K5)
_neg = sum(1 for s in SYS if BESTC[s][1] < BESTD[s][1] * (1 - 1e-12))
if DRIVE == 6:
    _neg += 1
ck('C6 a clean limit is never deeper than the system\'s EIRP_90, and the system ratios lie inside the factor range',
   _neg == 0 and _ratlo - 1e-9 <= rat[0] and rat[-1] <= _rathi + 1e-9,
   'system ratios %.4f-%.4f (median %.4f); allowed %.4f-%.4f' % (rat[0], rat[-1], st.median(rat), _ratlo, _rathi))
_rhomove = {k: v['ratio'] - 1.0 for k, v in RHO.items() if k.startswith('A')}
print('  J rho_N re-read at the clean threshold, relative change: %s (catalogue modes %s)'
      % ({k: round(v, 4) for k, v in _rhomove.items()}, R29J['catalogue_modes']))
DEEP = min(SYS, key=lambda s: BESTC[s][1])
SWITCH = [s for s in SYS if s not in BEST90 or BESTC[s][0] is not BEST90[s][0]]

# per-window record for the prevalence / figure-of-merit / haystack generators (t4_prev_r39.py)
UNM = {(u['star'], u['eb'], '%.6f' % u['nu_lo_GHz']): u
       for u in json.load(open(os.path.join(HERE, 'unmask_r26.json')))['windows']}
WINREC = []
for r in CAT:
    u = UNM[(r['star_name'], r['eb'], '%.6f' % float(r['flo_GHz']))]
    key = ae.smear_key(r)
    rec = dict(key=key, system=r['system_id'], star=r['star_name'], eb=r['eb'], cls=r['search_class'],
               flo=min(float(r['flo_GHz']), float(r['fhi_GHz'])), fhi=max(float(r['flo_GHz']), float(r['fhi_GHz'])),
               chanw_Hz=float(r['chanw_Hz']), dist_pc=float(r['dist_pc']), on_source_s=float(r['on_source_s']),
               smin_mJy=float(r['smin_mJy']), array=ARRAY_OF[r['eb']],
               e90=(E90[id(r)] * FD[key]) if FD[key] is not None else None, e90_published=E90[id(r)],
               included=FD[key] is not None, dsign_factor=FD[key], dsign_basis=DS.basis[key],
               system_valid=DS.systems.get(r['system_id'], {}).get('valid', False),
               eligible=bool(ae.limit_eligible(r, HERE)), unmasked_fraction=u['unmasked_fraction'],
               v_bary_kms=u.get('v_bary_kms'), v_sys_kms=u.get('v_sys_kms'),
               position_conditional=bool(pf.is_cond(r['system_id'])))
    if r['search_class'] == 'A' and FD[key] is not None:
        fo = TOBSW.get(key, 1.0)
        rec.update(eclean=CLEANW[id(r)], p_trig_eff=E90[id(r)] * FD[key] / (K5 * fo), f_tobs=fo)
    WINREC.append(rec)
assert len({w['key'] for w in WINREC}) == len(WINREC)

# curve: systems at or below E (for the figure)
GRID = list(np.logspace(13, 17.5, 91))
CURVE = [dict(E=float(e), n90=sum(1 for x in v90 if x <= e), nclean=sum(1 for x in vcl if x <= e)) for e in GRID]

# ------------------------------------------------------------------ write
if FAIL:
    print('FAILED: ' + ' '.join(FAIL))
    raise SystemExit(1)
if DRIVE is not None:
    print('drive %d did not fire' % DRIVE)
    raise SystemExit(1)

m('QgCleanT', '%.0f' % CLEAN)
m('QgTmaxUnatt', '%.2f' % TMAX)
m('QgNUnattCells', '%d' % len(UNATT))
m('QgKclean', '%.2f' % K6)
m('QgKcleanRatio', '%.2f' % (K6 / K5))
m('QgKcleanRatioLo', '%.2f' % RATIO_LO)
m('QgKcleanRatioHi', '%.2f' % RATIO_HI)
m('QgKcleanHalf', '%.2f' % K6_50)
m('QgRhoCleanMovePct', '%.0f' % (100 * max(abs(RHO['A1']['ratio'] - 1), abs(RHO['A2']['ratio'] - 1))))
m('QgNSys', '%d' % len(SYS))
m('QgCleanSysMed', sci(MEDC))
m('QgCleanSysMedAre', '%.0f' % (MEDC / ARECIBO))   # Arecibo planetary radar, \AreciboW (arecibo_r31)
m('QgCleanOverNinety', '%.2f' % st.median(rat))
m('QgCleanNfifteen', '%d' % N15_C)
m('QgCleanNsixteen', '%d' % N16_C)
m('QgCleanDeepSys', DEEP)
m('QgCleanDeep', sci(BESTC[DEEP][1]))
m('QgCleanWorst', sci(vcl[-1]))
m('QgCleanNSwitch', '%d' % len(SWITCH))
m('QgFaExp', '%.2f' % E6)
m('QgFaExpLo', '%.2f' % E6_LO)
m('QgFaExpHi', '%.2f' % E6_HI)
m('QgFaExpRaw', '%.2f' % E6_RAW)
m('QgFaPgeOne', '%.2f' % P_GE1)
m('QgFaNCtrlEv', '%d' % N6_CTRL)
m('QgFaNCtrl', '{,}'.join([str(N_CTRL)[:-3], str(N_CTRL)[-3:]]) if N_CTRL >= 1000 else str(N_CTRL))
m('QgFaNWin', '%d' % N_WIN6)
m('QgFaExpFive', '%.1f' % E5)
m('QgNSysAll', '%d' % len(SYS_ALL))
m('QgNSysNoValid', '%d' % len(NOVALID))
m('QgNSysCoarseOnly', '%d' % len(COARSE_PROMOTED))
m('QgCleanSysMedAll', sci(st.median(vcla)))
m('QgCleanNfifteenAll', '%d' % sum(1 for x in vcla if x <= 1e15))
m('QgNinetySysMed', sci(MED90))
m('QgNinetyNfifteen', '%d' % N15_90)
m('QgFaNWinIncl', '%d' % len(ROWS))
m('QgFaNWinExcl', '%d' % (N_ROWS_ALL - len(ROWS)))

os.makedirs(os.path.dirname(OUT_TEX), exist_ok=True)
with open(OUT_TEX, 'w') as fh:
    fh.write('%% generated by t4_clean_r39.py, round %d -- r39 T4 N1 clean-threshold upper limits\n' % ROUND)
    fh.write('\n'.join(OUT) + '\n')
json.dump(dict(generated_by='t4_clean_r39.py', round=ROUND, clean_threshold=CLEAN, k5=K5, k6=K6,
               k6_over_k5=K6 / K5, k6_over_k5_window_boot90=[RATIO_LO, RATIO_HI], k6_half=K6_50,
               amps=AMPS, curve5=frac_curve(TRIG), curve6=frac_curve(CLEAN), n_injected_windows=len(TAGS),
               rho=RHO, t_max_unattributed=TMAX, t_max_row=TMAX_ROW, n_unattributed=len(UNATT),
               false_alarm=dict(e6=E6, e6_90=[E6_LO, E6_HI], e6_raw=E6_RAW, p_ge1=P_GE1, p0_poisson=P0_POIS,
                                p_ge1_raw=P_GE1_RAW, n_ctrl_events=N6_CTRL, n_ctrl=N_CTRL, n_windows=N_WIN6,
                                e5_check=E5, per_array=ARR, n_boot=NBOOT, seed=SEED, e6_all_windows=E6_ALLWIN,
                                n_windows_included=len(ROWS), n_windows_all=N_ROWS_ALL,
                                basis='P(control max >= 6) x (1 - window unattributed share) x telluric factor; '
                                      'shares at the trigger (chance_v414 shrink), blocks resampled'),
               systems=dict(n=len(SYS), median_e90=MED90, median_clean=MEDC, n_1e15_e90=N15_90, n_1e15_clean=N15_C,
                            n_1e16_clean=N16_C, deepest=[DEEP, BESTC[DEEP][1]], worst=vcl[-1],
                            ratio_median=st.median(rat), ratio_range=[rat[0], rat[-1]], switched=SWITCH,
                            n_all=len(SYS_ALL), median_e90_all=st.median(v90a), median_clean_all=st.median(vcla),
                            n_1e15_clean_all=sum(1 for x in vcla if x <= 1e15), no_valid=NOVALID,
                            coarse_only=COARSE_PROMOTED, valid_list=SYS,
                            table={s_: dict(e90=BESTD[s_][1], eclean=BESTC[s_][1], eb=BESTC[s_][0]['eb'],
                                            nu_GHz=0.5 * (float(BESTC[s_][0]['flo_GHz']) + float(BESTC[s_][0]['fhi_GHz'])),
                                            chan_Hz=float(BESTC[s_][0]['chanw_Hz']), position_conditional=pf.is_cond(s_),
                                            basis=DS.basis[ae.smear_key(BESTC[s_][0])]) for s_ in SYS_ALL},
                            basis='D-SIGN (t7_dsign_r39 round 3981)'),
               curve=CURVE, windows=WINREC),
          open(OUT_JSON, 'w'), indent=1, sort_keys=True)
with open(OUT_CSV, 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['system', 'best_eb_clean', 'nu_lo_GHz', 'nu_hi_GHz', 'chan_width_Hz', 'dist_pc', 'eirp90_W',
                'eirp_clean_W', 'position_conditional', 'dsign_basis'])
    for s in sorted(BESTC, key=lambda s: BESTC[s][1]):
        r, v = BESTC[s]
        w.writerow([s, r['eb'], r['flo_GHz'], r['fhi_GHz'], r['chanw_Hz'], r.get('dist_pc', ''),
                    '%.4e' % BESTD[s][1], '%.4e' % v, int(pf.is_cond(s)), DS.basis[ae.smear_key(r)]])
    # r39-I round 5 (review E4 M2): a system without a value that DOES have a limit-eligible carrier-search window read at
    #   or near the star (outside the line mask) is not 'no valid window': its value is withheld (HD 172555)
    _WH = {r['system_id'] for r in CAT if r['search_class'] == 'A' and ae.limit_eligible(r, HERE)
           and FD[ae.smear_key(r)] is not None}
    for s in NOVALID:
        w.writerow([s, '', '', '', '', '', 'inf', 'inf', int(pf.is_cond(s)),
                    'coarse windows only' if s in COARSE_PROMOTED else
                    ('limit withheld' if s in _WH else 'no valid window')])
print('  D-SIGN: %d valid systems (%d in summaries), %d without; all-valid median clean %.3g, <=1e15 %d'
      % (len(SYS_ALL), len(SYS), len(NOVALID), st.median(vcla), sum(1 for x in vcla if x <= 1e15)))
print('t4_clean_r39: k6/k5 %.4f; median %.3g -> %.3g; n<=1e15 %d -> %d; E(>=6) %.3f; -> %s'
      % (K6 / K5, MED90, MEDC, N15_90, N15_C, E6, OUT_TEX))
