#!/usr/bin/env python3
r"""t4_context_r39.py -- round 3942.  r39 T4 / PLAN N5a + N5b: CONTEXT A READER CAN QUOTE.

N5a  THE SAME STARS AT CENTIMETRE WAVELENGTHS.  Which stars of the main sample were also searched for narrowband
     carriers by Breakthrough Listen at 1.1-3.45 GHz, and how do their limits compare with ours?  A star counts as
     searched there if (i) the Breakthrough Listen open archive holds GBT L-band (1.1-1.9 GHz), GBT S-band
     (1.8-2.8 GHz) or Parkes 10-cm (2.6-3.45 GHz) data on it taken before 2019 (MJD < 58500), the data Price et al.
     (2020) analysed, and (ii) it is in the Isaacson et al. (2017) target list or within 5 pc south of -15 deg (the
     Price et al. additions).  Its centimetre limit is Price et al.'s EIRP_min for that receiver scaled from 50 pc to
     the star's Gaia distance (they assume one sensitivity for every target, S/N 10).  Ours is the system's
     clean-threshold upper limit (t4_clean_r39) where it has fine windows, else its best coarse-window EIRP_90
     (an unresolved narrowband excess; flagged).  Frozen inputs: r39inputs/T4/ (t4_bl_fetch.py, 2026-12-04).
N5b  THE EARTH TRANSIT ZONE AND HABITABLE-ZONE PLANETS.  ETZ: the Kaltenegger & Faherty (2021) catalogue (stars that
     see, saw or will see the Earth transit within +-5000 yr), joined on the Gaia DR3 source id; and the present-day
     strip of Heller & Pudritz (2016), |ecliptic latitude| <= 0.264 deg.  HZ planets: NASA Exoplanet Archive
     pscomppars (2026-12-04 snapshot), insolation against the Kopparapu et al. (2014) limits for the host's Teff
     (conservative: runaway to maximum greenhouse; optimistic: recent Venus to early Mars).

    python3 t4_context_r39.py [--drive N]    N in 1..4

  M1 every BL-matched star has a SIMBAD identity and every centimetre limit scales as d^2 from the published 50-pc
     value (drive 1)
  M2 the ALMA limit of every compared system is the t4_clean_r39 per-system value (or the coarse EIRP_90) (drive 2)
  E1 the KF2021 join is on Gaia DR3 ids only, and every ETZ star's |beta| is below 2 deg (a geometric sanity check of
     the join: the +-5000 yr zone stays near the ecliptic) (drive 3)
  E2 every HZ planet's host is a sample system and its insolation lies inside the optimistic limits (drive 4)
"""
import collections
import csv
import json
import math
import os
import statistics as st
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import adopted_e90 as ae          # noqa: E402
import posflag_r31 as pf          # noqa: E402

# r39-I (macrosyn R2-M2): this program writes numbers/survey_numbers_round3942.tex
ROUND = 3942
INP = os.path.join(HERE, 'r39inputs', 'T4')
DRIVE = None
if '--drive' in sys.argv:
    DRIVE = int(sys.argv[sys.argv.index('--drive') + 1])
SUF = '' if DRIVE is None else '_drive%d' % DRIVE
OUT_TEX = os.path.join(HERE, 'numbers/survey_numbers_round%d%s.tex' % (ROUND, SUF))
OUT_JSON = os.path.join(HERE, 't4_context_r39%s.json' % SUF)
TAB_MB = os.path.join(HERE, 'tab_multiband_r39%s.tex' % SUF)
TAB_ETZ = os.path.join(HERE, 'tab_etzhz_r39%s.tex' % SUF)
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


def norm(s):
    import re
    return re.sub(r'[\s_\-+.\']', '', s or '').upper()


LIT = json.load(open(os.path.join(INP, 'literature_T4.json')))
BL = json.load(open(os.path.join(INP, 'bl_crossmatch_T4.json')))
CL = json.load(open(os.path.join(HERE, 't4_clean_r39.json')))
CAT = ae.catalogue(HERE)
E90 = ae.per_window(CAT, HERE)
DIST = {}
for r in CAT:
    DIST.setdefault(r['star_name'], float(r['dist_pc']))
SYSOF = {r['star_name']: r['system_id'] for r in CAT}

# ------------------------------------------------------------------ our limits per system / star
# D-SIGN basis (t4_clean_r39 / t4_dsign): carrier-search system limits are t4_clean_r39's system table (T7's system
# rule, clean threshold); coarse limits are the best INCLUDED coarse window's D-SIGN EIRP_90; a system with neither
# has no valid window and is marked, not compared
CLEAN = {k: (v['eclean'], v['nu_GHz'], v['chan_Hz']) for k, v in CL['systems']['table'].items()}
COARSE = {}
for w in CL['windows']:
    if w['cls'] == 'B' and w['eligible'] and w['included']:
        if w['system'] not in COARSE or w['e90'] < COARSE[w['system']][0]:
            COARSE[w['system']] = (w['e90'], 0.5 * (w['flo'] + w['fhi']), w['chanw_Hz'])
NOVALID = set(CL['systems']['no_valid'])
# r40-I: the carrier-search limits are the per-window upper limits of r40 WP R2 (r40_limits.py: best window read at the
#   star, its own injections at T >= 6); a system T4 bounded that R2 leaves out (only windows whose limit would be
#   divided by a modelled response) has no valid window
import r40_limits as _R40  # noqa: E402
_R2SYS = _R40.systems()
for _k in [k for k in CLEAN if k not in _R2SYS]:
    del CLEAN[_k]
    NOVALID.add(_k)
CLEAN.update({k: (v['ul'], v['nu'], v['chan_Hz']) for k, v in _R2SYS.items()})
# the bright stars without a Gaia DR3 parallax (t5_bright_r39, frozen copy r39inputs/T4/t5_bright_r39.json): a separate
# data set, compared and listed but kept out of the main-sample summaries
T5 = json.load(open(os.path.join(INP, 't5_bright_r39.json')))['systems']
BLB = json.load(open(os.path.join(INP, 'bl_bright_T4.json')))
BRIGHT = {}
for k, v in T5.items():            # keyed by the T5 star (alpha Cen A and B are two stars of one system)
    # r39-I (E1 M8, ruling R3): no clean-threshold limit where the star's own windows reach T = 6 (frozen T5 record)
    # r40-I (R3 C2): the premise is tested in the window of the limit (its statistic at the star)
    _tmax = v['T_star']
    if v['search_class'] == 'A' and _tmax < 6.0:
        BRIGHT[k] = (v['eirp_clean_W'], 0.5 * (v['f_lo_GHz'] + v['f_hi_GHz']), v['chan_Hz'], 'bright carrier')
    elif v['search_class'] == 'A':
        # r39-I round 4 (review E3 m7): the recovery power at the trigger, marked as such (no upper limit)
        BRIGHT[k] = (v['eirp90_W'], 0.5 * (v['f_lo_GHz'] + v['f_hi_GHz']), v['chan_Hz'], 'bright carrier trigger')
    else:
        BRIGHT[k] = (v['eirp90_W'], 0.5 * (v['f_lo_GHz'] + v['f_hi_GHz']), v['chan_Hz'], 'bright coarse')

# r40-I (R2 follow-up r2b): coarse-only systems and bright stars take their per-window calibrated values -- the 90 per
#   cent recovery power at the trigger of the best coarse window, and for Vega (fine best window) its upper limit
_CO = _R40.coarse()
# r41-K1 (referee C1): every coarse number these tables and Fig. 13 call a limit is the T >= 6 UPPER LIMIT of the best
#   coarse window (r40_limits.coarse()['ul']); a system whose coarse windows all fail the premise (an unattributed group
#   at T >= 6 already at the star) has no limit and is marked, not compared.  The trigger power is no longer used here.
for _k in list(COARSE):
    if _k in _CO:
        COARSE[_k] = (_CO[_k]['ul'], _CO[_k]['nu'], _CO[_k]['chan_Hz'])
        if not math.isfinite(COARSE[_k][0]):
            del COARSE[_k]
            NOVALID.add(_k)
for _k, _v in list(BRIGHT.items()):
    if _k in _CO:
        BRIGHT[_k] = (_CO[_k]['ul'], _CO[_k]['nu'], _CO[_k]['chan_Hz'], _v[3])
        assert math.isfinite(_CO[_k]['ul']), ('K1: bright star without a T>=6 limit', _k)
# sample star name (stellar_sample.csv 'star') -> catalogue star_name
SS = list(csv.DictReader(open(os.path.join(HERE, 'ALMA_Technosignatures_40pc', 'catalogues', 'stellar_sample.csv'))))
S2CAT = {}
for s in SS:
    S2CAT[(s['star'], s['target_id'])] = s['target_id']
for b in BLB['stars']:
    t = T5[b['system']]
    SS.append(dict(star=b['star'], system=b['system'], target_id=b['system'], name_in_article=t['star'],
                   dist_pc=str(t['dist_pc'])))
    BL['stars'].append(b)

# ------------------------------------------------------------------ N5a
ISA = [l.rstrip('\n').split('\t') for l in open(os.path.join(INP, 'isaacson2017.tsv')) if not l.startswith('#') and l.strip()]
ISA_HDR = [h.strip() for h in ISA[0]]
ISA_ROWS = [dict(zip(ISA_HDR, [x.strip() for x in r])) for r in ISA[3:] if len(r) == len(ISA_HDR)]
ISA_NAMES = {norm(r['Star']) for r in ISA_ROWS} | {norm(r['SimbadName']) for r in ISA_ROWS}
P20 = LIT['price2020']


def band_of(tel, fc, mjd):
    if mjd >= 58500:
        return None
    if tel == 'GBT' and 1100 <= fc <= 1900:
        return 'GBT_L'
    if tel == 'GBT' and 1800 < fc <= 2800:
        return 'GBT_S'
    if tel == 'Parkes' and 2600 <= fc <= 3450:
        return 'Parkes_10cm'
    return None


ROWS_MB = []
NOID = []
for s, ssrow in zip(BL['stars'], SS):
    assert s['star'] == ssrow['star']
    if not s['bl_targets']:
        continue
    if not s['ids']:
        NOID.append(s['star'])
    bands = collections.defaultdict(list)
    for t, fl in s['bl_files'].items():
        if isinstance(fl, str):
            continue
        for tel, fc, mjd in fl:
            b = band_of(tel, fc, mjd)
            if b:
                bands[b].append(mjd)
    in_isa = any(norm(i) in ISA_NAMES for i in s['ids'])
    d = float(ssrow['dist_pc'])
    dec = s['simbad_dec']
    in_p20_add = d <= 5.0 and dec is not None and dec < -15.0
    if not bands or not (in_isa or in_p20_add):
        continue
    cat_star = ssrow['target_id']
    sysid = SYSOF.get(cat_star) or ssrow['system']
    ours = CLEAN.get(sysid)
    kind = 'carrier'
    if ours is None or pf.is_cond(sysid):
        ours, kind = COARSE.get(sysid), 'coarse'
    if pf.is_cond(sysid) and sysid in CLEAN:
        ours, kind = CLEAN[sysid], 'position-conditional'
    if sysid in BRIGHT:
        ours, kind = BRIGHT[sysid][:3], BRIGHT[sysid][3]
    if ours is None:
        ours, kind = (None, None, None), 'no valid window'
    cm = {b: P20['eirp_min_W_at_50pc'][b] * (d / 50.0) ** 2 for b in sorted(bands)}
    ROWS_MB.append(dict(star=ssrow['name_in_article'], system=sysid, dist_pc=d, bands=sorted(bands),
                        n_files={b: len(v) for b, v in bands.items()}, in_isaacson=in_isa, p20_addition=in_p20_add,
                        cm_eirp=cm, cm_best=min(cm.values()), alma_eirp=ours[0], alma_nu_GHz=ours[1],
                        alma_chan_Hz=ours[2], alma_kind=kind,
                        # r39-I (review E2 cosmetic): the ratio of the two powers as printed (one decimal), so rows
                        #   that print the same powers print the same ratio
                        ratio=(float('%.1e' % ours[0]) / float('%.1e' % min(cm.values()))) if ours[0] else None))
if DRIVE == 1:
    ROWS_MB[0]['cm_best'] *= 2
_bad1 = [r['star'] for r in ROWS_MB
         if abs(r['cm_best'] / (min(P20['eirp_min_W_at_50pc'][b] for b in r['bands']) * (r['dist_pc'] / 50) ** 2) - 1)
         > 1e-12]
ck('M1 every compared star has SIMBAD identifiers and a centimetre limit scaled as d^2 from 50 pc',
   not NOID and not _bad1, 'no ids: %s; bad scaling: %s' % (NOID, _bad1))
_bad2 = [r['star'] for r in ROWS_MB if r['alma_kind'] == 'carrier'
         and abs(r['alma_eirp'] / CLEAN[r['system']][0] - 1) > 1e-12]
if DRIVE == 2:
    _bad2 = ['x']
ck('M2 every carrier-search ALMA value is the system clean-threshold limit', not _bad2, _bad2)
MB_CAR = [r for r in ROWS_MB if r['alma_kind'] == 'carrier']
MB_SYS = sorted({r['system'] for r in MB_CAR})
RAT = [r['ratio'] for r in MB_CAR]
SPAN = [math.log10(r['alma_nu_GHz'] / 1.5) for r in ROWS_MB if r['alma_nu_GHz']]
MB_BRIGHT = [r for r in ROWS_MB if r['alma_kind'].startswith('bright')]
MB_NONE = [r for r in ROWS_MB if r['alma_kind'] == 'no valid window']
print('  N5a: %d stars with BL L/S/10-cm data in the Price sample (%d carrier-search systems, %d coarse-only); '
      'ALMA/cm ratio median %.3g (range %.3g-%.3g)'
      % (len(ROWS_MB), len(MB_SYS), sum(1 for r in ROWS_MB if r['alma_kind'] == 'coarse'),
         st.median(RAT) if RAT else 0, min(RAT) if RAT else 0, max(RAT) if RAT else 0))
for r in ROWS_MB:
    print('    %-18s %5.2f pc %-28s cm %.2g W | ALMA %s W at %s GHz (%s)'
          % (r['star'], r['dist_pc'], ','.join(r['bands']), r['cm_best'],
             '%.2g' % r['alma_eirp'] if r['alma_eirp'] else '--',
             '%.1f' % r['alma_nu_GHz'] if r['alma_nu_GHz'] else '--', r['alma_kind']))
# stars with BL data that are NOT in the Price sample (reported, not compared)
BL_ONLY = [s['star'] for s in BL['stars'] if s['bl_targets'] and s['star'] not in
           {x['star'] for x in SS if x['name_in_article'] in {r['star'] for r in ROWS_MB}}]

# ------------------------------------------------------------------ N5b ETZ
KF = [l.rstrip('\n').split('\t') for l in open(os.path.join(INP, 'kf2021_table1.tsv')) if not l.startswith('#') and l.strip()]
KFH = [h.strip() for h in KF[0]]
KFR = {r[0].strip(): dict(zip(KFH, [x.strip() for x in r])) for r in KF[3:] if len(r) == len(KFH)}
EPS = math.radians(23.4392911)


def ecl_lat(ra, dec):
    a, d = math.radians(ra), math.radians(dec)
    return math.degrees(math.asin(math.sin(d) * math.cos(EPS) - math.cos(d) * math.sin(EPS) * math.sin(a)))


ETZ = []
for s, ssrow in zip(BL['stars'], SS):
    gids = [i.split()[-1] for i in s['ids'] if i.startswith('Gaia DR3 ')]
    beta = ecl_lat(s['simbad_ra'], s['simbad_dec']) if s['simbad_ra'] is not None else None
    hit = [KFR[g] for g in gids if g in KFR]
    hp = beta is not None and abs(beta) <= LIT['heller2016']['etz_half_width_deg']
    if hit or hp:
        sysid = SYSOF.get(ssrow['target_id']) or ssrow['system']
        k = hit[0] if hit else {}
        ETZ.append(dict(star=ssrow['name_in_article'], system=sysid, beta_deg=beta, kf2021=bool(hit),
                        start=k.get('Start264'), end=k.get('End264'), when=k.get('When264'), hp2016_now=hp,
                        dist_pc=float(ssrow['dist_pc'])))
_bad3 = [e['star'] for e in ETZ if e['kf2021'] and abs(e['beta_deg']) > 2.0]
if DRIVE == 3:
    _bad3 = ['x']
ck('E1 every KF2021 star of the sample lies within 2 deg of the ecliptic (join sanity)', not _bad3, _bad3)

# ------------------------------------------------------------------ N5b HZ planets
KOP = LIT['kopparapu2014']['coefficients_1Mearth']


def seff(lim, teff):
    s0, a, b, c, d = KOP[lim]
    t = min(max(teff, 2600.0), 7200.0) - 5780.0
    return s0 + a * t + b * t * t + c * t ** 3 + d * t ** 4


PS = list(csv.DictReader(open(os.path.join(INP, 'pscomppars_45pc.csv'))))
IDNORM = {}
for s, ssrow in zip(BL['stars'], SS):
    for i in s['ids']:
        IDNORM[norm(i)] = (ssrow, s)
HZ = []
HOSTS = set()
for p in PS:
    hit = IDNORM.get(norm(p['hostname'])) or IDNORM.get(norm(p['gaia_dr3_id'])) or IDNORM.get(norm(p['hip_name']))
    if not hit:
        continue
    ssrow, s = hit
    sysid = SYSOF.get(ssrow['target_id']) or ssrow['system']
    HOSTS.add(sysid)
    teff = float(p['st_teff']) if p['st_teff'] else None
    S = float(p['pl_insol']) if p['pl_insol'] else None
    if S is None and p['st_lum'] and p['pl_orbsmax']:
        S = 10 ** float(p['st_lum']) / float(p['pl_orbsmax']) ** 2
    if teff is None or S is None:
        continue
    opt = seff('early_mars', teff) <= S <= seff('recent_venus', teff)
    con = seff('maximum_greenhouse', teff) <= S <= seff('runaway_greenhouse', teff)
    if opt:
        mass = float(p['pl_bmasse']) if p['pl_bmasse'] else None
        rad = float(p['pl_rade']) if p['pl_rade'] else None
        # low-mass: (minimum) mass <= 10 Earth masses, or, without a mass, radius <= 2.5 Earth radii
        low = (mass is not None and mass <= 10.0) or (mass is None and rad is not None and rad <= 2.5)
        HZ.append(dict(planet=p['pl_name'], host=ssrow['name_in_article'], system=sysid, insol=S, teff=teff,
                       mass_earth=mass, radius_earth=rad, low_mass=low, conservative=con,
                       dist_pc=float(ssrow['dist_pc'])))
if DRIVE == 4:
    HZ.append(dict(planet='x', host='x', system='not a system', insol=100.0, teff=5000.0, mass_earth=1.0,
                   conservative=False, dist_pc=1.0))
_bad4 = [h['planet'] for h in HZ if h['system'] not in set(SYSOF.values()) | {x['system'] for x in SS}
         or not (seff('early_mars', h['teff']) <= h['insol'] <= seff('recent_venus', h['teff']))]
ck('E2 every HZ planet belongs to a sample system and lies inside the optimistic limits', not _bad4, _bad4)
HZSYS = sorted({h['system'] for h in HZ})
print('  N5b: ETZ %s; HZ planets %s'
      % ([(e['star'], e['when'], e['hp2016_now'], round(e['beta_deg'], 2)) for e in ETZ],
         [(h['planet'], round(h['insol'], 2), h['conservative'], h['mass_earth']) for h in HZ]))


def lim_of(sysid):
    if sysid in BRIGHT:
        return BRIGHT[sysid][0], BRIGHT[sysid][3], BRIGHT[sysid][1]
    if sysid in CLEAN and not pf.is_cond(sysid):
        return CLEAN[sysid][0], 'carrier', CLEAN[sysid][1]
    if sysid in CLEAN:
        return CLEAN[sysid][0], 'position-conditional', CLEAN[sysid][1]
    if sysid in COARSE:
        return COARSE[sysid][0], 'coarse', COARSE[sysid][1]
    return None, None, None


# ------------------------------------------------------------------ write
if FAIL:
    print('FAILED: ' + ' '.join(FAIL))
    raise SystemExit(1)
if DRIVE is not None:
    print('drive %d did not fire' % DRIVE)
    raise SystemExit(1)
m('QgMbNStar', '%d' % len(ROWS_MB))
m('QgMbNCarrier', '%d' % len(MB_CAR))
m('QgMbNCoarse', '%d' % sum(1 for r in ROWS_MB if r['alma_kind'] == 'coarse'))
m('QgMbNNoValid', '%d' % len(MB_NONE))
m('QgMbNBright', '%d' % len(MB_BRIGHT))
m('QgMbRatioACen', sci(min(r['ratio'] for r in MB_BRIGHT if r['star'].startswith('alpha Cen'))) if any(
    r['star'].startswith('alpha Cen') for r in MB_BRIGHT) else '--')
m('QgMbRatioMed', sci(st.median(RAT)) if RAT else '--')
m('QgMbRatioLo', sci(min(RAT)) if RAT else '--')
m('QgMbRatioHi', sci(max(RAT)) if RAT else '--')
m('QgMbDecades', '%.1f' % max(SPAN))
m('QgMbPriceLW', sci(P20['eirp_min_W_at_50pc']['GBT_L']))
m('QgMbPriceParkesW', sci(P20['eirp_min_W_at_50pc']['Parkes_10cm']))
m('QgEtzN', '%d' % len(ETZ))
m('QgEtzKfN', '%d' % sum(1 for e in ETZ if e['kf2021']))
m('QgEtzNowN', '%d' % sum(1 for e in ETZ if e['hp2016_now']))
m('QgHzNPlanet', '%d' % len(HZ))
m('QgHzNSys', '%d' % len(HZSYS))
m('QgHzNCons', '%d' % sum(1 for h in HZ if h['conservative']))
m('QgHzNPlanetLow', '%d' % sum(1 for h in HZ if h['low_mass']))
m('QgHzNSysLow', '%d' % len({h['system'] for h in HZ if h['low_mass']}))
os.makedirs(os.path.dirname(OUT_TEX), exist_ok=True)
with open(OUT_TEX, 'w') as fh:
    fh.write('%% generated by t4_context_r39.py, round %d -- r39 T4 N5a multi-band, N5b ETZ/HZ\n' % ROUND)
    fh.write('\n'.join(OUT) + '\n')


GREEK = {'alpha': 'alpha', 'beta': 'beta', 'gamma': 'gamma', 'delta': 'delta', 'epsilon': 'epsilon', 'eta': 'eta',
         'tau': 'tau', 'kappa': 'kappa', 'chi': 'chi', 'zeta': 'zeta', 'iota': 'iota', 'theta': 'theta', 'xi': 'xi',
         'pi': 'pi', 'rho': 'rho', 'sigma': 'sigma', 'mu': 'mu', 'nu': 'nu', 'omicron': 'omicron', 'lambda': 'lambda'}


def _sup(marks):
    """r39-I round 4 (review E3 cosmetic): one superscript per entry, marks joined by commas."""
    return '$^{%s}$' % ','.join(marks) if marks else ''


def texname(n):
    """r39-I round 4 (review E3 cosmetic): Bayer letters as Greek, as in the rest of the paper."""
    import re as _re
    m_ = _re.match(r'^([a-z]+)(0?\d*)\s+(\S.*)$', n)
    if not m_ or m_.group(1) not in GREEK:
        return n
    sup = ('^{%d}' % int(m_.group(2))) if m_.group(2) else ''
    return '$\\%s%s$~%s' % (GREEK[m_.group(1)], sup, m_.group(3))


def texsci(x):
    return '$%s$' % sci(x)


with open(TAB_MB, 'w') as fh:
    fh.write('%% GENERATED by t4_context_r39.py, round %d: stars searched at 1.1-3.45 GHz (Price et al. 2020) and here\n' % ROUND)
    fh.write('\\begin{tabular}{lrlrrrr}\n\\hline\n')
    fh.write('Star & $d$ & Centimetre & EIRP$_{\\rm cm}$ & $\\nu_{\\rm ALMA}$ & EIRP$_{\\rm ALMA}$ & ratio\\\\\n')
    fh.write(' & (pc) & receivers & (W) & (GHz) & (W) & \\\\\n\\hline\n')
    MARK = {'carrier': '', 'coarse': '$^{a}$', 'position-conditional': '$^{p}$', 'bright carrier': '$^{b}$',
            'bright coarse': '$^{a,b}$', 'bright carrier trigger': '$^{b}$'}   # r39-I round 4: footnote b = recovery power at the trigger (caption)
    for r in sorted(ROWS_MB, key=lambda r: r['dist_pc']):
        rec = ', '.join(b.replace('_', ' ').replace('Parkes 10cm', 'Parkes 10 cm') for b in r['bands'])
        if r['alma_eirp'] is None:
            fh.write('%s & %.1f & %s & %s & -- & no valid window & -- \\\\\n'
                     % (texname(r['star']), r['dist_pc'], rec, texsci(r['cm_best'])))
            continue
        fh.write('%s & %.1f & %s & %s & %.0f & %s%s & %s \\\\\n'
                 % (texname(r['star']), r['dist_pc'], rec, texsci(r['cm_best']), r['alma_nu_GHz'], texsci(r['alma_eirp']),
                    MARK[r['alma_kind']], ('(%s)' if 'coarse' in r['alma_kind'] else '%s') % texsci(r['ratio'])))   # r41-I (H3/F1): a coarse row's ratio, a single-channel limit against a carrier limit, in parentheses
    fh.write('\\hline\n\\end{tabular}\n')


def _kindtxt(kind):
    # r41-I (F1 G10): the text's term for a limit that holds only at the adopted position
    return {'position-conditional': 'position uncertain'}.get(kind, kind) if kind else 'none'   # r41-F2 G8: defined in the caption


with open(TAB_ETZ, 'w') as fh:
    fh.write('%% GENERATED by t4_context_r39.py, round %d: Earth Transit Zone stars and habitable-zone planet hosts\n' % ROUND)
    fh.write('\\begin{tabular}{lrllr}\n\\hline\nSystem & $d$ (pc) & Why & Window & EIRP limit (W) \\\\\n\\hline\n')
    seen = set()

    def hzwhy(sysid):
        hh = [h for h in HZ if h['system'] == sysid]
        return 'HZ: ' + ', '.join(h['planet'].split()[-1] + _sup(([] if h['conservative'] else ['o'])
                                                                + ([] if h['low_mass'] else ['g'])) for h in hh)
    for e in sorted(ETZ, key=lambda e: e['dist_pc']):
        v, kind, nu = lim_of(e['system'])
        why = 'ETZ (%s, $%s$ to $%s$ yr)' % (e['when'], e['start'], e['end']) if e['kf2021'] else 'ETZ (now)'   # r39-I: a minus is a minus
        if e['system'] in HZSYS:   # r41-I: a system in both lists gets one row (TRAPPIST-1 was listed twice)
            why += '; ' + hzwhy(e['system'])
        fh.write('%s & %.1f & %s & %s & %s \\\\\n' % (texname(e['star']), e['dist_pc'], why, _kindtxt(kind),
                                                       texsci(v) if v else '--'))
        seen.add(e['system'])
    for sysid in HZSYS:
        if sysid in seen:
            continue
        hh = [h for h in HZ if h['system'] == sysid]
        v, kind, nu = lim_of(sysid)
        fh.write('%s & %.1f & %s & %s & %s \\\\\n' % (texname(hh[0]['host']), hh[0]['dist_pc'], hzwhy(sysid),
                                                       _kindtxt(kind), texsci(v) if v else '--'))
    fh.write('\\hline\n\\end{tabular}\n')
json.dump(dict(generated_by='t4_context_r39.py', round=ROUND, multiband=ROWS_MB, bl_only_not_compared=BL_ONLY,
               etz=ETZ, hz=HZ, hz_systems=HZSYS, hosts_matched=sorted(HOSTS),
               limits={s: lim_of(s) for s in sorted(set(HZSYS) | {e['system'] for e in ETZ})}),
          open(OUT_JSON, 'w'), indent=1, sort_keys=True)
print('t4_context_r39: -> %s, %s, %s' % (OUT_TEX, TAB_MB, TAB_ETZ))
