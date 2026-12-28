# r57-G NORV: SIMBAD TAP check (today) of radial velocity for the record's stars without one; by Gaia DR3 identifier
import sys, urllib.request, urllib.parse, datetime
out = sys.argv[1]
ids = ['Gaia DR3 6015967739554000768', 'Gaia DR3 63126196662620416', 'Gaia DR3 44901791432527232']
q = ("SELECT i.id AS qid, b.main_id, b.otype, b.sp_type, b.rvz_radvel, b.rvz_type, b.rvz_bibcode, b.rvz_err "
     "FROM ident AS i JOIN basic AS b ON b.oid = i.oidref WHERE i.id IN (%s)" % ','.join("'%s'" % x for x in ids))
d = urllib.parse.urlencode({'REQUEST': 'doQuery', 'LANG': 'ADQL', 'FORMAT': 'csv', 'QUERY': q}).encode()
open(out, 'wb').write(urllib.request.urlopen('https://simbad.cds.unistra.fr/simbad/sim-tap/sync', d, timeout=120).read())
open(out + '.meta', 'w').write('query UTC %s\n%s\n' % (datetime.datetime.utcnow().isoformat(), q))
