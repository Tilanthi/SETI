#!/usr/bin/env python3
"""t4_bl_fetch.py -- r39 T4 N5a, one-off FETCH (frozen output, not run by the build).

For every star of the main sample (stellar_sample.csv, 90 stars):
  1. all SIMBAD identifiers (TAP at the CfA mirror; CDS was unavailable on 2026-12-04), plus coordinates/plx;
  2. which of them is a target name in the Breakthrough Listen open-data archive
     (http://seti.berkeley.edu/opendata/api/list-targets), names normalised (case, spaces, '_', '-', '+');
  3. for each matched target, every archived file record (query-files?target=...): telescope, centre frequency,
     MJD, file type, so the receiver/band and epochs are known.
Writes bl_crossmatch_T4.json (frozen input for t4_multiband_r39.py).

    python3 t4_bl_fetch.py STELLAR_SAMPLE_CSV OUTDIR
"""
import csv
import json
import re
import sys
import time
import urllib.parse
import urllib.request

SIMBAD = 'https://simbad.cfa.harvard.edu/simbad/sim-tap/sync'
BL = 'http://seti.berkeley.edu/opendata/api'
FIX = {'V AT Mic B': 'AT Mic B', 'V star TX PsA': 'TX PsA', 'V star WW PsA': 'WW PsA', 'WD0346-011': 'WD 0346-011',
       'WD2039-202': 'WD 2039-202', "Barnard's Star": "Barnard's star", 'AT Mic AB': 'AT Mic',
       'chi01 Ori': 'chi1 Ori', 'HD 155555C': 'HD 155555C', 'TWA 3A': 'TWA 3A'}


def get(url, tries=4):
    for k in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=60) as f:
                return f.read().decode('utf-8', 'replace')
        except Exception as e:                       # noqa: BLE001
            err = e
            time.sleep(3 * (k + 1))
    raise err


def tap(q):
    url = SIMBAD + '?' + urllib.parse.urlencode(dict(request='doQuery', lang='adql', format='json', query=q))
    return json.loads(get(url))


def norm(s):
    return re.sub(r'[\s_\-+.\']', '', s).upper()


def main(sample, outdir):
    rows = list(csv.DictReader(open(sample)))
    targets = json.loads(get(BL + '/list-targets'))
    tnorm = {}
    for t in targets:
        base = re.sub(r'(_(R|S|OFF|OFF_[NSEW]|B\d+))+$', '', t)
        base = re.sub(r'^DIAG_', '', base)
        tnorm.setdefault(norm(base), []).append(t)
    ALIAS = {'Proxima Cen': ['PROXCEN', 'PROXCEN_R', 'PROXCEN_S'],
             'alf Cen A': ['ALPHACEN', 'ALPHACEN_R', 'ALPHACEN_S'], 'alf Cen B': ['ALPHACEN', 'ALPHACEN_R', 'ALPHACEN_S']}
    out = []
    for r in rows:
        name = FIX.get(r['star'], r['star'])
        q = ("SELECT id2.id, b.ra, b.dec, b.plx_value, b.main_id FROM ident AS id1 JOIN ident AS id2 "
             "USING(oidref) JOIN basic AS b ON b.oid = id1.oidref WHERE id1.id = '%s'" % name.replace("'", "''"))
        try:
            d = tap(q)
            ids = [x[0] for x in d['data']]
            meta = d['data'][0][1:] if d['data'] else None
        except Exception as e:                       # noqa: BLE001
            ids, meta = [], None
            print('SIMBAD fail', name, e)
        hits = sorted({t for i in ids for t in tnorm.get(norm(i), [])} | set(ALIAS.get(r['star'], [])))
        # also bare "HIP nnn" -> 'HIPnnn' and 'GJ nnn' -> 'GJnnn' are covered by norm(); report what matched
        files = {}
        for t in hits:
            try:
                files[t] = json.loads(get(BL + '/query-files?' + urllib.parse.urlencode(dict(target=t))))['data']
            except Exception as e:                   # noqa: BLE001
                files[t] = 'error %s' % e
        out.append(dict(star=r['star'], system=r['system'], simbad_query=name, simbad_main=meta[3] if meta else None,
                        simbad_ra=meta[0] if meta else None, simbad_dec=meta[1] if meta else None,
                        simbad_plx=meta[2] if meta else None, n_ids=len(ids),
                        ids=ids, bl_targets=hits,
                        bl_files={t: ([dict(telescope=f['telescope'], center_freq_MHz=f['center_freq'], mjd=f['mjd'],
                                            file_type=f['file_type'], ra=f['ra'], decl=f['decl'], size=f['size'])
                                       for f in v] if isinstance(v, list) else v) for t, v in files.items()}))
        print('%-32s ids %3d  BL %s' % (r['star'], len(ids), hits))
    json.dump(dict(generated_by='t4_bl_fetch.py', date=time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime()),
                   simbad=SIMBAD, bl_api=BL, n_bl_targets=len(targets), stars=out),
              open(outdir + '/' + (sys.argv[3] if len(sys.argv) > 3 else 'bl_crossmatch_T4.json'), 'w'), indent=1)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
