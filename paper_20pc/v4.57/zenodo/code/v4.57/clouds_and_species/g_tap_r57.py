# r57-G: one Gaia DR3 TAP query (pre-registered rules_r57 G block): parallax>=25 mas, parallax_over_error>=5, all G (incl. NULL)
import sys, urllib.request, urllib.parse, datetime
out = sys.argv[1]
q = """SELECT source_id, ra, dec, parallax, parallax_over_error, phot_g_mean_mag, bp_rp, ruwe, radial_velocity
FROM gaiadr3.gaia_source WHERE parallax >= 25 AND parallax_over_error >= 5"""
data = urllib.parse.urlencode({'REQUEST': 'doQuery', 'LANG': 'ADQL', 'FORMAT': 'csv', 'QUERY': q}).encode()
r = urllib.request.urlopen('https://gea.esac.esa.int/tap-server/tap/sync', data, timeout=600)
open(out, 'wb').write(r.read())
open(out + '.meta', 'w').write('query UTC %s\n%s\n' % (datetime.datetime.utcnow().isoformat(), q))
