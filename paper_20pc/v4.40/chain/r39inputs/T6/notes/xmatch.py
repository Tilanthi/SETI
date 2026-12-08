"""T6 step 1: cross-match the full ALMA obscore dump (2026-12-04) with every Gaia DR3
star meeting the sample rules (plx>=25 mas, plx/err>=5, G<16; 17,566 stars).
Rule: star propagated for proper motion from J2016.0 to the row's t_min; Gaussian
primary beam FWHM = 1.13 lambda/D (D = 12 m, or 7 m for ACA 'CM' antennas), lambda at the
row's LOWEST frequency (widest beam) for the pre-selection; response >= 0.22 at the
pointing centre (single pointing). Mosaics: star inside the footprint (sep <= s_fov/2,
capped at 30 arcsec beyond the nearest beam edge is not computable from obscore) are kept
with flag mosaic=1 and must pass a per-pointing check at processing.
Science, public rows only; TP-only rows dropped."""
import numpy as np, json, sys
from astropy.table import Table
from astropy.coordinates import SkyCoord
import astropy.units as u
from astropy.time import Time
import pandas as pd, glob
O=Table.from_pandas(pd.concat([pd.read_parquet(f) for f in sorted(glob.glob('data/chunks/obscore_*.parquet'))],ignore_index=True))
print('obscore rows',len(O))
def s(x): return np.array([str(v) for v in x])
pub = s(O['data_rights'])=='Public'
sci = np.isin(s(O['science_observation']),['T','True','true'])
print('public',pub.sum(),'public science',(pub&sci).sum())
O=O[pub&sci]
G=Table.read('data/gaia40.fits')
arr=s(O['antenna_arrays'])
is7=np.array([(' CM' in ' '+a) and not any(x in a for x in ('DA','DV')) for a in arr])
isTP=np.array([a.strip()!='' and all(tok.split(':')[-1][:2]=='PM' for tok in a.split()) for a in arr])
O=O[~isTP]; is7=is7[~isTP]
D=np.where(is7,7.0,12.0)
lam_max=np.array(O['em_max'],dtype=float)  # m
fwhm=np.degrees(1.13*lam_max/D)*3600
rmax=fwhm*np.sqrt(np.log(1/0.22)/(4*np.log(2)))
mos=np.isin(s(O['is_mosaic']),['T','True','true'])
fov=np.array(O['s_fov'],dtype=float)*3600
srch=np.where(mos, np.maximum(fov/2, rmax), rmax)
oc=SkyCoord(np.array(O['s_ra'],float)*u.deg,np.array(O['s_dec'],float)*u.deg)
gc=SkyCoord(np.array(G['ra'])*u.deg,np.array(G['dec'])*u.deg)
# coarse pre-match within 0.5 deg (PM up to 10"/yr * 15 yr = 150")
io,ig,sep,_=gc.search_around_sky(oc, 600*u.arcsec)
print('pairs <600"',len(io))
tmin=np.array(O['t_min'],float)
rows=[]
for a,b in zip(io,ig):
    g=G[b]
    dt=(tmin[a]-57388.5)/365.25   # J2016.0 = MJD 57388.5
    pmra=float(g['pmra']) if np.isfinite(g['pmra']) else 0.0
    pmdec=float(g['pmdec']) if np.isfinite(g['pmdec']) else 0.0
    dec=float(g['dec'])+pmdec*dt/3.6e6
    ra=float(g['ra'])+pmra*dt/3.6e6/np.cos(np.radians(dec))
    sp=SkyCoord(ra*u.deg,dec*u.deg).separation(oc[a]).arcsec
    if sp<=srch[a]:
        resp=float(np.exp(-4*np.log(2)*(sp/fwhm[a])**2))
        rows.append(dict(row=int(a),source_id=int(g['source_id']),sep=float(sp),resp_lowfreq=resp,
                         fwhm=float(fwhm[a]),mosaic=int(mos[a]),array='7m' if is7[a] else '12m'))
print('matched rows',len(rows))
M=Table(rows)
keep=['obs_id','member_ous_uid','asdm_uid','proposal_id','target_name','s_ra','s_dec','s_fov','t_min','t_max','t_exptime','em_min','em_max','band_list','spectral_resolution','frequency_support','obs_release_date','scientific_category','antenna_arrays','is_mosaic','pol_states','qa2_passed','type']
for k in keep: M[k]=O[k][M['row']]
M.to_pandas().to_parquet('out/xmatch_rows.parquet')
print('unique MOUS',len(set(s(M['member_ous_uid']))),'unique stars',len(set(M['source_id'])))
