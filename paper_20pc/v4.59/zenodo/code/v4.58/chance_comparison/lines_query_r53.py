#!/usr/bin/env python3
"""r53-N LINES (c): raw catalogue queries for the seven strongest features (rules_r53 N53-LINES).
CDMS: astroquery.linelists.cdms CDMS.query_lines(molecule='All') over +-300 km/s of each star-frame frequency (Splatalogue unreachable
from this container: connect timeout to splatalogue.online, 26 Dec 2026). JPL: the JPL catalogue files (spec.jpl.nasa.gov/ftp/pub/catalog,
all 403 tags of catdir.cat) scanned locally (the JPL web query form now redirects). Raw rows -> results/N/lines/."""
import json, os, sys
import astropy.units as u
from astroquery.linelists.cdms import CDMS
OUT = '<work>/SETI/review_r53/results/N/lines'
C = 299792.458
seven = json.load(open('<work>/SETI/review_r53/results/N/n_r53_so.json'))['seven']
HALF = 300.0
log = []
for x in seven:
    f = x['f_star']; lo, hi = f * (1 - HALF / C), f * (1 + HALF / C)
    tag = x['star'].split(' Gaia')[0].replace(' ', '')
    t = CDMS.query_lines(lo * u.GHz, hi * u.GHz, molecule='All', cache=False)
    t.write(os.path.join(OUT, 'cdms_%s_pm300.ecsv' % tag), overwrite=True)
    log.append(dict(star=x['star'], f_star_GHz=f, query='CDMS.query_lines(%.6f GHz, %.6f GHz, molecule=All)' % (lo, hi), n_rows=len(t)))
    print(log[-1], flush=True)
json.dump(log, open(os.path.join(OUT, 'cdms_queries.json'), 'w'), indent=1)
