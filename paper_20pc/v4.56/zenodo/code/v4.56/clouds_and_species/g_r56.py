#!/usr/bin/env python3
"""r56-G generator (\\Yg, run 5660). rules_r56.md G56-P1..P4, G56-A, G56-L.
PLANETS: recount of known planets in the 83 systems with limits from the NASA Exoplanet Archive pscomppars table
(results/G/nea/nea_pscomppars_20261227.csv, accessed 2026-12-27 22:26:59 UTC), record criterion (r49 L49-5: dirty-beam response
>= 0.9 at every position angle at a/d in the system-limit observation).
  fine systems: record responses (r49 results/L/beamplanet_L.csv; same planets and a as the archive today)
  coarse-only systems: results/G/g56_beamplanet.json (hyd, code/G/g56_beamplanet_hyd.py = record code + FWHM measurement)
ASTAR: Fig. 2 rows from the record de-duplicated selection rows (r52 N).
LIT: verified facts (results/G/lit) as constants with their sources.
usage: python3 -I code/G/g_r56.py   (from <work>/SETI/review_r56)"""
import csv, json, math, os, sys, collections
R = '<work>/SETI'
OUT = R + '/review_r56/results/G'
NEA = OUT + '/nea/nea_pscomppars_20261227.csv'
ACCESS = open(OUT + '/nea/access_utc.txt').read().strip()
M = collections.OrderedDict()
FAIL = []


def m(k, v, meaning, src):
    assert k.startswith('Yg') and k.isalpha(), k
    M[k] = dict(value=str(v), meaning=meaning, source=src)


def ck(name, ok, info=''):
    print(('  ok   ' if ok else '  FAIL ') + name, '' if ok else info)
    if not ok:
        FAIL.append(name)


# ---------------------------------------------------------------- systems (83) and host map (G56-P2)
SYS = {r['system']: r['sample'] for r in csv.DictReader(open(R + '/review_r55/results/L/cover_systems_L55.csv'))}
ST = {r['system']: r for r in csv.DictReader(open(R + '/review_r43/cand/rec/dep/catalogues/stellar_sample.csv'))}
ck('83 systems', len(SYS) == 83, len(SYS))
# host map: auto matches (<=60", |dd|/d<=10 %) from code/G/g_match_r56.py, plus reviewed decisions (rule G56-P2 b/c):
HOST = {
    # fine-channel systems (all auto except j1256-1257)
    '51 Eri': '51 Eri', '61 Vir': '61 Vir', 'AU Mic': 'AU Mic', 'GJ 849': 'GJ 849', 'HD 10647': 'HD 10647',
    'HD 285968': 'HD 285968', 'HD 45184': 'HD 45184', 'HD 69830': 'HD 69830', 'HN Lib': 'HN Lib', 'LHS 1140': 'LHS 1140',
    'TRAPPIST-1': 'TRAPPIST-1', 'TWA 7': 'TWA 7', 'UCAC3 176-23654': 'RX J0534.0-0221', 'bet Pic': 'bet Pic',
    'eps Eri': 'eps Eri', 'kap CrB': 'kap CrB', 'tau Cet': 'tau Cet',
    'j1256-1257': 'VHS J125601.92-125723.9',   # alias: 6.7" from LP 736-15; archive distance 12.7 pc is the old parallax (Gaia DR3 21 pc)
    # coarse-only systems
    'GJ 581': 'GJ 581', 'GJ 674': 'GJ 674', 'HD 33793': 'Kapteyn', 'HR 2562': 'HR 2562', 'Proxima Cen': 'Proxima Cen',
    'NAME Barnards star': "Barnard's star",    # alias: 75" = proper motion since the archive epoch
    'BD05 1668': 'GJ 273',                     # alias Luyten's Star: 67" = proper motion; archive sy_dist 5.92 pc vs Gaia 3.79 pc
    'CD-38 10980': 'HD 147513',                # bound companion: CD-38 10980 is the white dwarf HD 147513 B, 345" away (outside the field)
}
OUTSIDE_FIELD = {'HD 147513 b': 'host HD 147513 lies 345 arcsec from the observed white dwarf CD-38 10980, outside the field'}
REVIEW_REJECTED = {'NAME AT Mic AB Gaia DR3 6792436799475128960': 'AU Mic (1.3 deg) is its own system in the sample'}
nea = list(csv.DictReader(open(NEA)))
ck('archive rows', len(nea) == 981, len(nea))
byhost = collections.defaultdict(list)
for p in nea:
    byhost[p['hostname']].append(p)
for s, h in HOST.items():
    ck('host %s in archive' % h, h in byhost)
    ck('system %s in sample' % s, s in SYS)
# Vega (bright star with own limit, not a sample system) and the bright stars inside sample systems
for h in ('Vega', 'alf Lyr', 'alf Cen A', 'alf Cen B', 'Fomalhaut', 'alf PsA', 'Sirius', 'alf CMa'):
    ck('no archive planet for bright star %s' % h, h not in byhost)

# ---------------------------------------------------------------- per-planet table (G56-P3/P4)
REC = {}
for r in csv.DictReader(open(R + '/review_r49/results/L/beamplanet_L.csv')):
    if r['object'] != '1 au':
        REC[r['object']] = r
HYD = {}
for s in json.load(open(OUT + '/g56_beamplanet.json')):
    for p in s['planets']:
        if p['name'] != '1 au':
            HYD[p['name']] = dict(p, system=s['system'], eb=s['eb'], basis=s['basis'], beam=s['beam_arcsec'])
G = 6.674e-11; MSUN = 1.989e30; AU = 1.496e11
rows = []
for s, h in sorted(HOST.items()):
    d = float(ST[s]['dist_pc'])
    for p in sorted(byhost[h], key=lambda x: x['pl_name']):
        n = p['pl_name']
        if p['pl_orbsmax']:
            a, asrc = float(p['pl_orbsmax']), 'archive'
        elif p['pl_orbper'] and p['st_mass']:
            P = float(p['pl_orbper']) * 86400; Ms = float(p['st_mass']) * MSUN
            a, asrc = (G * Ms * P ** 2 / (4 * math.pi ** 2)) ** (1 / 3) / AU, 'Kepler (period, stellar mass)'
        else:
            a, asrc = None, 'none'
        if n in OUTSIDE_FIELD:
            rmin = rmean = 0.0; basis = 'outside field'; eb = ''
        elif SYS[s] == 'fine':
            r = REC[n]; rmin, rmean, basis, eb = float(r['resp_min']), float(r['resp_mean']), r['basis'], r['eb']
            tol = 0.02 if asrc == 'archive' else 0.10   # Kepler values: record took a from elsewhere (AU Mic e 0.1602 vs 0.1702); response >0.998 either way
            ck('record a agrees %s' % n, abs(float(r['a_au']) - a) <= tol * a, (r['a_au'], a))
        else:
            r = HYD[n]; rmin, rmean, basis, eb = r['resp_min'], r['resp_mean'], r['basis'], r['eb']
            ck('hyd a agrees %s' % n, abs(r['a_au'] - a) < 1e-9)
        rows.append(dict(system=s, sample=SYS[s], host=h, planet=n, a_au=round(a, 5), a_source=asrc, d_pc=d,
                         sep_arcsec=round(a / d, 5), controv=int(p['pl_controv_flag'] or 0), eb=eb, basis=basis,
                         resp_min=round(max(rmin, 0.0), 4), resp_mean=round(max(rmean, 0.0), 4), inside=rmin >= 0.9))
with open(OUT + '/planets_r56.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

N = len(rows); NS = len({r['system'] for r in rows}); NIN = sum(r['inside'] for r in rows)
fine = [r for r in rows if r['sample'] == 'fine']; coarse = [r for r in rows if r['sample'] != 'fine']
noa = [r for r in rows if r['a_source'] != 'archive']; contr = [r for r in rows if r['controv']]
out = sorted([r for r in rows if not r['inside']], key=lambda r: -r['resp_mean'])
ck('record fine count 38 / 31 reproduced', len(fine) == 38 and sum(r['inside'] for r in fine) == 31, (len(fine), sum(r['inside'] for r in fine)))
ck('no planet without a', all(r['a_source'] != 'none' for r in rows))
print('  planets %d in %d systems; inside %d; outside %d' % (N, NS, NIN, N - NIN))
for r in out:
    print('   out: %-28s %-22s a=%-8g sep=%.3f" resp_min %.2f mean %.2f (%s)' % (r['planet'], r['system'], r['a_au'], r['sep_arcsec'], r['resp_min'], r['resp_mean'], r['basis']))
for r in noa:
    print('   a from Kepler: %s %.4f au' % (r['planet'], r['a_au']))

m('YgNPlanet', N, 'known planets in the 83 systems with limits (NASA Exoplanet Archive pscomppars)', 'planets_r56.csv')
m('YgNPlanetSys', NS, 'systems with limits that have known planets', 'planets_r56.csv')
m('YgNPlanetNinety', NIN, 'planets where the response is at least 0.9 at every position angle (record rule)', 'planets_r56.csv')
m('YgNPlanetOut', N - NIN, 'planets with response below 0.9 (exceptions)', 'planets_r56.csv')
m('YgNPlanetFine', len(fine), 'known planets in the fine-channel systems (record value 38)', 'planets_r56.csv')
m('YgNPlanetFineNinety', sum(r['inside'] for r in fine), 'fine-channel systems: planets with response >= 0.9 (record 31)', 'planets_r56.csv')
m('YgNPlanetCoarse', len(coarse), 'known planets in coarse-only systems', 'planets_r56.csv')
m('YgNPlanetCoarseSys', len({r['system'] for r in coarse}), 'coarse-only systems with known planets', 'planets_r56.csv')
m('YgNPlanetNoA', len(noa), 'planets whose archive entry lacks a semi-major axis (a from period and stellar mass)', 'planets_r56.csv')
m('YgNPlanetControv', len(contr), 'planets flagged controversial in the archive (counted)', 'planets_r56.csv')
m('YgNPlanetNoControv', N - len(contr), 'planets excluding those flagged controversial', 'planets_r56.csv')
m('YgNPlanetNinetyNoControv', sum(r['inside'] for r in rows if not r['controv']), 'inside, excluding controversial', 'planets_r56.csv')
m('YgNeaAccess', '2026 December 27', 'access date of the NASA Exoplanet Archive query (%s)' % ACCESS, 'nea/access_utc.txt')
hr = [r for r in rows if r['planet'] == 'HR 2562 b'][0]
m('YgHRTwoFiveSixTwoBResp', '%.2f' % hr['resp_mean'], 'HR 2562 b: dirty-beam response at 22.2 au (mean over position angle)', 'g56_beamplanet.json')
m('YgHRTwoFiveSixTwoBRespMin', '%.2f' % hr['resp_min'], 'HR 2562 b: minimum over position angle', 'g56_beamplanet.json')
m('YgHRTwoFiveSixTwoBSep', '%.2f' % hr['sep_arcsec'], 'HR 2562 b projected separation at a (arcsec)', 'planets_r56.csv')
hd = [r for r in rows if r['planet'] == 'HD 147513 b'][0]
m('YgHDOneFourSevenSep', '345', 'separation of HD 147513 from its white-dwarf companion CD-38 10980 (arcsec), match_candidates.json', 'match_candidates.json')
m('YgOutList', '; '.join('%s %.2f' % (r['planet'], r['resp_mean']) for r in out), 'planets below 0.9 with mean response', 'planets_r56.csv')
coarse_min = min(r['resp_min'] for r in coarse if r['inside'])
m('YgCoarseInsideMin', '%.3f' % coarse_min, 'smallest response among coarse-only planets inside the criterion', 'planets_r56.csv')

# ---------------------------------------------------------------- ASTAR (G56-A)
J = json.load(open(R + '/review_r52/results/N/selfunc_rows_dedup_n52.json'))
RW = {r['label']: r for r in J['rows']}
def ratio(r):
    return (r['searched'] / r['searched_den']) / (r['gaia'] / r['gaia_den'])
lab_a = [k for k in RW if k.strip() in ('A', 'A stars')][0]
lab_n = '$d\\le5$\\,pc'
ra, rn = ratio(RW[lab_a]), ratio(RW[lab_n])
print('  ASTAR %s: %d/%d : %d/%d -> %.1f ; nearest %s: %d/%d : %d/%d -> %.1f' % (lab_a, RW[lab_a]['searched'], RW[lab_a]['searched_den'], RW[lab_a]['gaia'], RW[lab_a]['gaia_den'], ra,
      lab_n, RW[lab_n]['searched'], RW[lab_n]['searched_den'], RW[lab_n]['gaia'], RW[lab_n]['gaia_den'], rn))
ck('A-star ratio = Fig. 2 17.4', '%.1f' % ra == '17.4', ra)
ck('nearest ratio = Fig. 2 53.5', '%.1f' % rn == '53.5', rn)
m('YgAStarRatio', '%.1f' % ra, 'Fig. 2 over-representation of A stars', 'selfunc_rows_dedup_n52.json')
m('YgAStarRatioWord', 'seventeen', 'word form', 'selfunc_rows_dedup_n52.json')
m('YgAStarN', RW[lab_a]['searched'], 'A stars with ALMA data behind that ratio', 'selfunc_rows_dedup_n52.json')
m('YgAStarNWord', 'five', 'word form', 'selfunc_rows_dedup_n52.json')
m('YgNearRatio', '%.1f' % rn, 'Fig. 2 over-representation of stars within 5 pc', 'selfunc_rows_dedup_n52.json')
m('YgNearN', RW[lab_n]['searched'], 'stars within 5 pc with ALMA data', 'selfunc_rows_dedup_n52.json')

# ---------------------------------------------------------------- LIT (G56-L), verified constants
m('YgAreciboEirp', '2\\times10^{13}', 'Arecibo planetary radar EIRP (W), Sheikh et al. 2025 AJ 169 118 Sec. IV "20 TW at S-band" (Ekers et al. 2002)', 'arecibo_eirp.json r31')
m('YgAreciboGHz', '2.38', 'Arecibo radar frequency (GHz), centimetre wavelength (12.6 cm)', 'arecibo_eirp.json r31')
m('YgTwaVsysDisc', '1.22', 'TWA 3A circumbinary disc systemic velocity (km/s, LSRK), Czekala et al. 2021 ApJ 912 6 (arXiv:2102.11875 Sec. 4)', 'lit/dl/czekala.txt')
m('YgTwaVsysDiscErr', '0.02', 'its uncertainty (km/s)', 'lit/dl/czekala.txt')

json.dump(M, open(OUT + '/macros_G.json', 'w'), indent=1, ensure_ascii=False)
with open(OUT + '/survey_numbers_round5660.tex', 'w') as f:
    f.write('%% GENERATED by review_r56/code/G/g_r56.py (run 5660, \\Yg) -- do not hand-edit.\n')
    for k, v in M.items():
        f.write('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%% %s\n' % (k, k, v['value'], v['meaning'].replace('%', 'per cent')))
print('%d macros, %d FAIL' % (len(M), len(FAIL)))
sys.exit(1 if FAIL else 0)
