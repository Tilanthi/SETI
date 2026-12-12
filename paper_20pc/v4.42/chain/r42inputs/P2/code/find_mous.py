"""find the member OUS of three bright-star EBs (not in block_sessions.csv) from the ALMA archive: obscore cone + datalink."""
import sys
from astroquery.alma import Alma
from astropy.coordinates import SkyCoord
import astropy.units as u
Alma.archive_url = 'https://almascience.eso.org'
T = {'A002_X85dcf7_X69d': (219.90, -60.835, '3'), 'A002_Xb83979_X761': (279.2347, 38.7837, '6'), 'A002_X828760_Xe46': (344.4127, -29.6222, '7')}
for eb, (ra, dec, band) in T.items():
    q = Alma.query_tap("SELECT DISTINCT member_ous_uid, proposal_id FROM ivoa.obscore WHERE CONTAINS(POINT('ICRS',s_ra,s_dec),CIRCLE('ICRS',%f,%f,0.02))=1 AND band_list LIKE '%%%s%%'" % (ra, dec, band)).to_table()
    found = None
    for r in q:
        mous = str(r['member_ous_uid'])
        try:
            info = Alma.get_data_info(mous, expand_tarfiles=False)
        except Exception as e:
            continue
        names = [str(x).split('/')[-1] for x in info['access_url']]
        if any(eb in n.replace('___', '_') for n in names):
            found = (mous, str(r['proposal_id']), [n for n in names if eb in n.replace('___', '_')]); break
    print(eb, found, len(q), flush=True)
