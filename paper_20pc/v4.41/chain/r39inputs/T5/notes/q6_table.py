"""T5 block table: every (star, MOUS, spw) with the survey's geometry at the block epoch; alpha Cen A/B via the
Akeson et al. (2021) orbit, Sirius A via the Bond et al. (2017) orbit anchored on Gaia DR3 Sirius B, the others via
Hipparcos-2 (van Leeuwen 2007) proper motion. Floor: primary-beam response >= 0.22 on FWHM 1.13 lambda/D."""
import json, collections, re, csv
import numpy as np, pyvo
from astropy.coordinates import SkyCoord
from astropy.time import Time
from astropy.table import Table
import astropy.units as u
import orbit_t5 as O
R = '/workspace/SETI/referee_r39/results/T5/'
F = json.load(open(R + 'mous_files_r39.json'))
H = Table.read(R + 'hip2_plx25.ecsv')
NAME = {32349: 'Sirius A', 71683: 'alf Cen A', 71681: 'alf Cen B', 91262: 'Vega', 113368: 'Fomalhaut', 57632: 'bet Leo', 50156: 'MCC 124'}
LADDER = [15258.789 * 2 ** k for k in range(12)] + [31.25e6, 62.5e6]
def chan_sep(w):
    best, berr = None, 9
    for ratio in (2.0, 1.156):
        v = w / ratio; err = min(abs(v / L - 1) for L in LADDER)
        if err < berr: best, berr = v, err
    return best
def starpos(hip, ep_jyr):
    if hip in (71683, 71681): return O.acen(ep_jyr, 'A' if hip == 71683 else 'B')
    if hip == 32349: return O.sirius(ep_jyr, 'A', 'gaia')
    h = H[H['HIP'] == hip][0]
    c = SkyCoord(h['RArad'] * u.deg, h['DErad'] * u.deg, pm_ra_cosdec=h['pmRA'] * u.mas / u.yr, pm_dec=h['pmDE'] * u.mas / u.yr,
                 distance=(1000 / h['Plx']) * u.pc, obstime=Time(1991.25, format='jyear'))
    return c.apply_space_motion(new_obstime=Time(ep_jyr, format='jyear'))
svc = pyvo.dal.TAPService('https://almascience.eso.org/tap')
ml = "','".join(F)
t = svc.run_sync("SELECT obs_id, member_ous_uid, proposal_id, target_name, s_ra, s_dec, s_fov, t_min, t_max, band_list, "
                 "frequency_support, antenna_arrays, is_mosaic, obs_release_date, data_rights FROM ivoa.obscore WHERE "
                 "member_ous_uid IN ('%s') AND science_observation='T'" % ml, maxrec=100000).to_table()
print('obscore rows', len(t))
out = []
for r in t:
    if str(r['data_rights']) != 'Public': continue
    names = re.findall(r':(\w\w)\d\d', str(r['antenna_arrays']))
    if names and all(n == 'PM' for n in names): continue
    d = 7.0 if all(n == 'CM' for n in names if n != 'PM') else 12.0
    ep = Time(float(r['t_min']), format='mjd').jyear
    fc = SkyCoord(float(r['s_ra']) * u.deg, float(r['s_dec']) * u.deg)
    for hip in NAME:
        c = starpos(hip, ep)
        off = c.separation(fc).arcsec
        if off > 120: continue
        for (lo, hi, res) in re.findall(r'\[([\d.]+)\.\.([\d.]+)GHz,([\d.]+)kHz', str(r['frequency_support'])):
            f = 0.5 * (float(lo) + float(hi)) * 1e9
            fwhm = 1.13 * (2.998e8 / f) / d * 206264.806
            pb = float(np.exp(-4 * np.log(2) * (off / fwhm) ** 2))
            cs = chan_sep(float(res) * 1e3)
            out.append(dict(hip=hip, star=NAME[hip], mous=str(r['member_ous_uid']), obs_id=str(r['obs_id']),
                            proj=str(r['proposal_id']), target=str(r['target_name']), band=str(r['band_list']),
                            t_min=float(r['t_min']), t_max=float(r['t_max']), flo=float(lo), fhi=float(hi),
                            chan_sep_hz=cs, fine=bool(cs <= 2e6), dish=d, sep=round(off, 3), fov=float(r['s_fov']) * 3600,
                            pb=round(pb, 4), inside=bool(off <= float(r['s_fov']) * 3600 / 2), passes=bool(off <= float(r['s_fov']) * 3600 / 2 and pb >= 0.22),
                            mosaic=str(r['is_mosaic']), release=str(r['obs_release_date'])))
# dedupe: one row per (star, mous, obs field, spw)
seen, ded = set(), []
for o in out:
    k = (o['hip'], o['mous'], o['target'], o['flo'], o['fhi'], o['chan_sep_hz'])
    if k in seen: continue
    seen.add(k); ded.append(o)
json.dump(ded, open(R + 'gap_windows_r39.json', 'w'), indent=0)
# per star x MOUS summary with EB sizes
summ = collections.defaultdict(lambda: dict(spw_fine=set(), spw_coarse=set(), pbmin=9, sepmax=0, targets=set()))
for o in ded:
    if not o['passes']: continue
    s = summ[(o['star'], o['mous'])]
    (s['spw_fine'] if o['fine'] else s['spw_coarse']).add((o['flo'], o['fhi']))
    s['pbmin'] = min(s['pbmin'], o['pb']); s['sepmax'] = max(s['sepmax'], o['sep']); s['targets'].add(o['target'])
    s.update(proj=o['proj'], band=o['band'], dish=o['dish'], mosaic=o['mosaic'], date=Time(o['t_min'], format='mjd').iso[:10])
rows = []
for (star, m), s in sorted(summ.items()):
    ebs = [f for f in F[m] if f['file'].endswith('.asdm.sdm.tar')]
    for e in ebs:
        rows.append(dict(star=star, mous=m, proj=s['proj'], band=s['band'], dish=s['dish'], date=s['date'],
                         eb=re.sub(r'^.*uid___(A\d+_X[0-9a-f]+_X[0-9a-f]+).*$', r'\1', e['file']),
                         eb_file=e['file'], size_gb=round((e['size'] or 0) / 1e9, 2), n_fine=len(s['spw_fine']),
                         n_coarse=len(s['spw_coarse']), pb_min=s['pbmin'], sep_max=s['sepmax'], mosaic=s['mosaic'],
                         targets='|'.join(sorted(s['targets']))))
with open(R + 'block_table_r39.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
tot = collections.defaultdict(lambda: [set(), 0, 0, 0.0])
ebsz = {}
for r in rows:
    t_ = tot[r['star']]; t_[0].add(r['eb']); t_[1] += r['n_fine']; t_[2] += r['n_coarse']; t_[3] += r['size_gb']; ebsz[r['eb']] = r['size_gb']
for k, v in tot.items():
    print('%-10s EB %2d  fine win %3d  coarse win %3d  raw %6.1f GB' % (k, len(v[0]), v[1], v[2], v[3]))
print('unique EB', len(ebsz), 'raw', round(sum(ebsz.values()), 1), 'GB')
