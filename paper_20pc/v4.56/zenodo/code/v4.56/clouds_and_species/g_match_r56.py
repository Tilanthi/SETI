"""r56-G PLANETS step 1: match NEA pscomppars hosts to the 83 v4.55 systems (rule G56-P2). Prints candidates for review."""
import csv, math, json, sys
R = '<work>/SETI'
S = {r['system']: r['sample'] for r in csv.DictReader(open(R + '/review_r55/results/L/cover_systems_L55.csv'))}
ST = {r['system']: r for r in csv.DictReader(open(R + '/review_r43/cand/rec/dep/catalogues/stellar_sample.csv'))}
NEA = list(csv.DictReader(open(R + '/review_r56/results/G/nea/nea_pscomppars_20261227.csv')))
def sep(a1, d1, a2, d2):
    a1, d1, a2, d2 = map(math.radians, (a1, d1, a2, d2))
    return math.degrees(math.acos(max(-1, min(1, math.sin(d1)*math.sin(d2)+math.cos(d1)*math.cos(d2)*math.cos(a1-a2)))))
hosts = {}
for p in NEA:
    hosts.setdefault(p['hostname'], p)
out = []
for s in sorted(S):
    r = ST[s]; ra, de, d = float(r['ra_deg']), float(r['dec_deg']), float(r['dist_pc'])
    for h, p in hosts.items():
        x = sep(ra, de, float(p['ra']), float(p['dec'])) * 3600
        dd = float(p['sy_dist']); rel = abs(dd - d) / d
        proj_pc = math.radians(x / 3600) * d
        if x <= 300 or (x <= 3 * 3600 and rel <= 0.05 and proj_pc <= 1.0):
            out.append(dict(system=s, sample=S[s], star=r['star'], host=h, sep_arcsec=round(x, 1), d_sample=d, d_nea=dd, rel=round(rel, 3),
                            proj_pc=round(proj_pc, 4), auto=(x <= 60 and rel <= 0.10)))
for o in out:
    print(o)
json.dump(out, open(R + '/review_r56/results/G/match_candidates.json', 'w'), indent=1)
