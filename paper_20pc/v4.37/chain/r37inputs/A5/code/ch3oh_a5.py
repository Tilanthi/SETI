#!/usr/bin/env python3
"""r37-A5 item 2 (Claude C12): CH3OH, DCO+ and N2H+ near every unattributed crossing,
in the star's frame.  Mask unchanged; this is a report only.

Input: results/A5/crossings_all_a5.csv (crossings_a5.py).
Splatalogue (astroquery 0.4.11; CDMS+JPL) queried once per crossing over +-600 km/s,
chemical names 'Methanol', 'Formylium', 'Diazenylium'; kept: CH3OH (all torsional
states, flagged), DCO+, N2H+ (main isotopologues only, as the referee names them).
Frozen query -> results/A5/splat_ch3oh_frozen_a5.json (re-used if present).
Outputs: results/A5/ch3oh_nearest_a5.csv (every unattributed crossing: nearest of each
species, dv, Eu), ch3oh_within50_a5.csv (every match within 50 km/s), json summary.
"""
import csv, datetime, json, os, re, sys

OUTD = '/workspace/SETI/referee_r37/results/A5'
C = 299792.458
WIN = 600.0
HALF = 50.0
FROZ = os.path.join(OUTD, 'splat_ch3oh_frozen_a5.json')
STRIP = lambda s: re.sub(r'<[^>]+>', '', str(s)).strip()
KEEP = {'Methanol': re.compile(r'^CH3OH\b'), 'Formylium': re.compile(r'^DCO\+'),
        'Diazenylium': re.compile(r'^N2H\+')}

rows = [r for r in csv.DictReader(open(os.path.join(OUTD, 'crossings_all_a5.csv')))
        if r['attributed'] == 'False' and r['nu_star']]
print(len(rows), 'unattributed crossings with a star-frame frequency')

if os.path.exists(FROZ):
    FZ = json.load(open(FROZ))
else:
    from astroquery.splatalogue import Splatalogue
    import astropy.units as u
    ivs = sorted((float(r['nu_star']) * (1 - WIN / C), float(r['nu_star']) * (1 + WIN / C)) for r in rows)
    merged = []
    for a, b in ivs:
        if merged and a <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b])
    lines = []
    for a, b in merged:
        for chem, pat in KEEP.items():
            try:
                t = Splatalogue.query_lines(a * u.GHz, b * u.GHz, chemical_name=chem,
                                            line_lists=['CDMS', 'JPL'])
            except Exception as e:      # astroquery raises KeyError on an empty table
                if "'name'" in str(e):
                    continue
                raise
            for x in t:
                nm = STRIP(x['name'])
                if not pat.match(nm):
                    continue
                try:
                    eu = float(str(x['upper_state_energy_K']))
                except Exception:
                    eu = float('nan')
                try:
                    aij = float(x['aij'])
                except Exception:
                    aij = float('nan')
                lines.append(dict(f=float(x['orderedfreq']) / 1e3, name=nm,
                                  qn=re.sub(r'\s+', ' ', STRIP(x['resolved_QNs'])),
                                  eu=eu, aij=aij, ll=STRIP(x['linelist'])))
    FZ = dict(service='Splatalogue via astroquery 0.4.11', line_lists=['CDMS', 'JPL'],
              queried_utc=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
              intervals_GHz=merged, window_kms=WIN, lines=lines)
    json.dump(FZ, open(FROZ, 'w'), indent=1)

# one physical transition from both catalogues -> one row (CDMS preferred)
uniq = {}
for L in FZ['lines']:
    # CDMS and JPL print the same transition with different quantum-number
    # strings, so the key is species + frequency (1 kHz) + E_u (0.1 K)
    k = (L['name'], round(L['f'], 6), round(L['eu'], 1))
    if k not in uniq or L['ll'] == 'CDMS':
        uniq[k] = L
LINES = sorted(uniq.values(), key=lambda L: L['f'])


def spec(nm):
    return 'CH3OH' if nm.startswith('CH3OH') else ('DCO+' if nm.startswith('DCO') else 'N2H+')


near_rows, within = [], []
for r in rows:
    fs = float(r['nu_star'])
    rec = dict(set=r['set'], star=r['display'], eb=r['eb'], nu_topo_GHz=round(float(r['nu_topo']), 6),
               nu_star_GHz=round(fs, 6), v_sys_kms=r['v_sys'], v_sys_src=r['v_sys_src'],
               tstar=r['tstar'], mask_line=r['mask_line'], mask_dv=round(float(r['mask_dv']), 1))
    for sp in ('CH3OH', 'DCO+', 'N2H+'):
        cand = [L for L in LINES if spec(L['name']) == sp]
        best = min(cand, key=lambda L: abs(fs - L['f']) / L['f']) if cand else None
        if best is not None:
            dv = C * (fs - best['f']) / best['f']
            if abs(dv) <= WIN:
                rec[sp + '_nearest'] = '%s %s' % (best['name'], best['qn'])
                rec[sp + '_GHz'] = round(best['f'], 6)
                rec[sp + '_dv_kms'] = round(dv, 1)
                rec[sp + '_Eu_K'] = round(best['eu'], 1)
        for L in cand:
            dv = C * (fs - L['f']) / L['f']
            if abs(dv) <= HALF:
                within.append(dict(set=r['set'], star=r['display'], eb=r['eb'],
                                   nu_star_GHz=round(fs, 6), species=sp, name=L['name'],
                                   transition=L['qn'], nu_rest_GHz=round(L['f'], 6),
                                   Eu_K=round(L['eu'], 1), log_aij=round(L['aij'], 3),
                                   catalogue=L['ll'], dv_kms=round(dv, 1),
                                   v_sys_kms=r['v_sys'], v_sys_src=r['v_sys_src']))
    near_rows.append(rec)

keys = list(near_rows[0].keys())
for sp in ('CH3OH', 'DCO+', 'N2H+'):
    for s in ('_nearest', '_GHz', '_dv_kms', '_Eu_K'):
        if sp + s not in keys:
            keys.append(sp + s)
with open(os.path.join(OUTD, 'ch3oh_nearest_a5.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=keys)
    w.writeheader()
    w.writerows(near_rows)
wk = ['set', 'star', 'eb', 'nu_star_GHz', 'species', 'name', 'transition', 'nu_rest_GHz', 'Eu_K',
      'log_aij', 'catalogue', 'dv_kms', 'v_sys_kms', 'v_sys_src']
with open(os.path.join(OUTD, 'ch3oh_within50_a5.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=wk)
    w.writeheader()
    w.writerows(sorted(within, key=lambda d: (d['set'], d['star'], d['nu_star_GHz'], abs(d['dv_kms']))))
xs = {(d['set'], d['star'], d['eb'], d['nu_star_GHz']) for d in within}
xs_vt0 = {(d['set'], d['star'], d['eb'], d['nu_star_GHz']) for d in within
          if (d['species'] != 'CH3OH' or 'vt = 0' in d['name'].replace('v t', 'vt') or d['Eu_K'] <= 150)}
summ = dict(generator='ch3oh_a5.py', n_unattributed=len(rows),
            n_by_set={s: sum(1 for r in rows if r['set'] == s) for s in {r['set'] for r in rows}},
            n_crossings_within50=len(xs), crossings_within50=sorted(xs),
            n_crossings_within50_Eu_le_150=len({(d['set'], d['star'], d['eb'], d['nu_star_GHz'])
                                                for d in within if d['Eu_K'] <= 150}),
            n_lines=len(LINES),
            eu_cut_K=150.0,
            crossings_within50_Eu_le_150=sorted({(d['set'], d['star'], d['eb'], d['nu_star_GHz'], d['species'],
                                                  d['transition'], d['Eu_K'], d['log_aij'], d['dv_kms'])
                                                 for d in within if d['Eu_K'] <= 150}))
json.dump(summ, open(os.path.join(OUTD, 'ch3oh_summary_a5.json'), 'w'), indent=1)
print(json.dumps(summ, indent=1))
for d in sorted(within, key=lambda d: (d['star'], d['nu_star_GHz'])):
    print('%-12s %-26s %10.4f %-6s %-40s %8.3f Eu %6.1f dv %+6.1f' % (
        d['set'], d['star'], d['nu_star_GHz'], d['species'], (d['name'] + ' ' + d['transition'])[:40],
        d['nu_rest_GHz'], d['Eu_K'], d['dv_kms']))
