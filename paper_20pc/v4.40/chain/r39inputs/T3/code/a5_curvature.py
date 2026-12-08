#!/usr/bin/env python3
"""T3 / A5: departure of a planet-borne carrier from a constant-drift track over each searched block.

    python3 a5_curvature.py DEPOSIT WINDOWS_JSON PSCOMPPARS_CSV OUTDIR

For every planet (NASA Exoplanet Archive pscomppars, queried 2026-12-04) of a sample star (matched by
position within 60 arcsec after proper motion to the block epoch is ignored -- 60" is wider than any sample
star's motion since J2000 except Barnard's Star, which is matched by name), the largest line-of-sight jerk
of a transmitter on the planet: max over the orbit of |d a/dt| with a = -GM r_hat / r^2 (Keplerian, the
catalogue eccentricity; sin i = 1, the worst case).  For each Class A window of the host system the
departure of the line-of-sight velocity from the best straight track over the block's span T is
j T^2 / 12 (largest residual of a quadratic about its least-squares line); in channels
nu * (j T^2/12) / c / channel width.  Reported for each system's best window and for its worst window.
"""
import csv, json, math, os, sys, collections
import numpy as np
DEP, WJ, PSC, OUT = sys.argv[1:5]
G = 6.674e-11; MSUN = 1.98892e30; AU = 1.495978707e11; C = 2.99792458e8; DAY = 86400.0
rd = lambda p: list(csv.DictReader(open(os.path.join(DEP, p))))
S = rd('catalogues/stellar_sample.csv')
A = rd('sensitivity/class_A_limits.csv')
SYSL = {r['system']: r for r in rd('sensitivity/system_limits.csv')}
SW = rd('catalogues/spectral_windows.csv')
W = json.load(open(WJ))
P = list(csv.DictReader(open(PSC)))

# block span (first to last integration of the star) from the stack's window list (all products)
span = collections.defaultdict(float)
for w in W:
    span[w['block']] = max(span[w['block']], w['t_max'] - w['t_min'])

def sep(ra1, de1, ra2, de2):
    r = math.radians
    c = math.sin(r(de1)) * math.sin(r(de2)) + math.cos(r(de1)) * math.cos(r(de2)) * math.cos(r(ra1 - ra2))
    return math.degrees(math.acos(min(1, max(-1, c)))) * 3600

def jerk_max(Pd, a_au, mstar, e):
    """max |da/dt| over a Keplerian orbit (m s^-3)."""
    mu = G * mstar * MSUN
    if not a_au:
        a = (mu * (Pd * DAY) ** 2 / (4 * math.pi ** 2)) ** (1 / 3)
    else:
        a = a_au * AU
    e = e or 0.0
    n = 2 * math.pi / (Pd * DAY)
    M = np.linspace(0, 2 * np.pi, 20001)
    E = M.copy()
    for _ in range(50):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    x = a * (np.cos(E) - e); y = a * math.sqrt(1 - e * e) * np.sin(E)
    t = M / n
    r = np.hypot(x, y)
    ax, ay = -mu * x / r ** 3, -mu * y / r ** 3
    jx, jy = np.gradient(ax, t), np.gradient(ay, t)
    return float(np.max(np.hypot(jx, jy))), a / AU, float(np.max(np.hypot(np.gradient(x, t), np.gradient(y, t))))

# host -> sample star
star_of = {}
for p in P:
    ra, de = float(p['ra']), float(p['dec'])
    best = None
    for s in S:
        d = sep(ra, de, float(s['ra_deg']), float(s['dec_deg']))
        if d < 60 and (best is None or d < best[0]):
            best = (d, s)
    if best is None and 'Barnard' in p['hostname']:
        best = (0, [s for s in S if s['star'] == "Barnard's Star"][0])
    if best:
        star_of[p['pl_name']] = best[1]

rows = []
for p in P:
    s = star_of.get(p['pl_name'])
    if s is None or not p['pl_orbper']:
        continue
    ms = float(p['st_mass']) if p['st_mass'] else None
    if ms is None:
        continue
    jm, a_au, vmax = jerk_max(float(p['pl_orbper']), float(p['pl_orbsmax']) if p['pl_orbsmax'] else None, ms,
                              float(p['pl_orbeccen']) if p['pl_orbeccen'] else 0.0)
    wins = [r for r in A if r['star'] == s['star'] or r['target_id'] == s['target_id']]
    sysid = s['system']
    bl = SYSL.get(s['name_in_article']) or next((v for v in SYSL.values() if v['system'] == sysid), None)
    per = []
    for r in wins:
        T = span.get(r['eb'])
        if not T:
            continue
        nu = 0.5 * (float(r['nu_lo_GHz']) + float(r['nu_hi_GHz'])) * 1e9
        dv = jm * T ** 2 / 12.0
        ch = nu * dv / C / float(r['chan_width_Hz'])
        per.append(dict(eb=r['eb'], nu_lo=float(r['nu_lo_GHz']), chan_Hz=float(r['chan_width_Hz']), T_s=T,
                        dv_ms=dv, chan=ch, is_best=bool(bl and r['eb'] == bl['best_eb'] and
                                                        abs(float(r['nu_lo_GHz']) - float(bl['best_nu_lo_GHz'])) < 2e-3)))
    rows.append(dict(planet=p['pl_name'], host=p['hostname'], star=s['name_in_article'], system=sysid,
                     P_d=float(p['pl_orbper']), a_au=a_au, mstar=ms, ecc=float(p['pl_orbeccen'] or 0),
                     jerk_ms3=jm, vmax_kms=vmax / 1e3, n_classA_windows=len(per),
                     best=next((x for x in per if x['is_best']), None),
                     worst=max(per, key=lambda x: x['chan']) if per else None))
rows.sort(key=lambda r: -(r['worst']['chan'] if r['worst'] else -1))
json.dump(rows, open(os.path.join(OUT, 'a5_curvature.json'), 'w'), indent=1)
with open(os.path.join(OUT, 'a5_curvature.csv'), 'w') as f:
    f.write('planet,star,P_d,a_au,mstar,ecc,jerk_m_s3,n_classA_windows,best_eb,best_T_h,best_dv_m_s,best_chan,'
            'worst_eb,worst_T_h,worst_dv_m_s,worst_chan\n')
    for r in rows:
        b, w = r['best'], r['worst']
        f.write('%s,%s,%.5f,%.5f,%.3f,%.3f,%.4e,%d,%s,%s,%s,%s,%s,%s,%s,%s\n' % (
            r['planet'], r['star'], r['P_d'], r['a_au'], r['mstar'], r['ecc'], r['jerk_ms3'], r['n_classA_windows'],
            b['eb'] if b else '', '%.2f' % (b['T_s'] / 3600) if b else '', '%.1f' % b['dv_ms'] if b else '',
            '%.3f' % b['chan'] if b else '', w['eb'] if w else '', '%.2f' % (w['T_s'] / 3600) if w else '',
            '%.1f' % w['dv_ms'] if w else '', '%.3f' % w['chan'] if w else ''))
hosts = sorted({r['star'] for r in rows})
print('planets matched', len(rows), 'hosts', len(hosts), hosts)
for r in rows[:25]:
    b, w = r['best'], r['worst']
    print('%-22s P=%8.3f d e=%.2f j=%.2e  nA=%2d  best %s  worst %s' % (
        r['planet'], r['P_d'], r['ecc'], r['jerk_ms3'], r['n_classA_windows'],
        ('T=%.2fh %.3f ch' % (b['T_s'] / 3600, b['chan'])) if b else '-',
        ('T=%.2fh %.3f ch (%.0f kHz)' % (w['T_s'] / 3600, w['chan'], w['chan_Hz'] / 1e3)) if w else '-'))
