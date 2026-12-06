#!/usr/bin/env python3
"""T6: summarise the 2026-12-04 archive query (hyd outputs eb_star_rows.csv, new_ebs.txt, datalink.json) into
r39inputs/T6/archive_query_T6.json and new_blocks_T6.csv (the chain generator's inputs)."""
import pandas as pd, json, csv, sys
T6='/workspace/SETI/referee_r39/results/T6/'
J=pd.read_csv(T6+'hyd_out/eb_star_rows.csv')
main=json.load(open(T6+'main_gaia.json')); mid={x[2] for x in main}
from astropy.table import Table
G=Table.read(T6+'gaia40.fits').to_pandas().set_index('source_id')
new=J[~J.known].copy()
CATEB={r['eb'] for r in csv.DictReader(open('/workspace/SETI/paper_20pc/v4.38/chain/ALMA_Technosignatures_40pc/catalogues/execution_blocks.csv'))}
import re
_lg=open(T6+'hyd_out/tap_dump.log').read()
nb=new.sort_values('size_GB').drop_duplicates('eb')
rows=[]
for _,b in nb.sort_values(['proposal_id','eb']).iterrows():
    g=G.loc[b.source_id]
    rows.append(dict(eb=b.eb,member_ous=b.member_ous_uid,project=b.proposal_id,target_name=b.target_name,gaia_source_id=int(b.source_id),
        main_sample=bool(b.source_id in mid),dist_pc=round(1000/g.parallax,2),band=int(str(b.band_list).split()[0]),array=b['array'],
        n_fine_spw=int(new[new.eb==b.eb].n_fine.max()),n_spw=int(b.n_spw),resp_lowfreq=round(float(new[new.eb==b.eb].resp_lowfreq.max()),3),
        size_GB=round(float(b.size_GB),2),release_date=str(b.obs_release_date)[:10],mous_t_min_mjd=round(float(b.t_min),4)))
with open(T6+'r39inputs_T6/new_blocks_T6.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
NB=pd.DataFrame(rows)
summ=dict(
  query_date='2026-12-04', service='https://almascience.eso.org/tap ivoa.obscore (full dump, 36 RA slices)',
  rule='Gaia DR3 stars with parallax >= 25 mas, parallax/error >= 5, G < 16 (17,566); position propagated for proper motion from J2016.0 to each row t_min; Gaussian primary beam FWHM 1.13 lambda/D (D = 12 m, 7 m for ACA), lambda at the row lowest frequency; response >= 0.22 at the pointing centre; mosaics: star within s_fov/2 and <= 30 arcsec of centre; public science rows; solar-system targets excluded; blocks = #progenitor ASDMs of each matched member OUS (datalink)',
  n_obscore_rows=852381, n_public_science_rows=394556, n_gaia_stars=17566,
  n_main_gaia_ids=88, n_main_gaia_ids_recovered=int(len(mid & set(J.source_id))), n_catalogue_blocks=len(CATEB), n_catalogue_blocks_recovered=len(CATEB & set(J.eb)),
  n_mous=int(J.member_ous_uid.nunique()), n_blocks=int(J.eb.nunique()), n_stars=int(J.source_id.nunique()),
  n_blocks_known=int(J[J.known].eb.nunique()), n_blocks_new=int(NB.eb.nunique()),
  latest_release_date=str(pd.to_datetime(J.obs_release_date.str[:10]).max().date()),
  latest_release_date_new=str(NB.release_date.max()),
  new_by_project={p:dict(n=int(len(g)),gb=round(float(g.size_GB.sum()),1),bands=sorted(set(map(int,g.band))),fine=bool((g.n_fine_spw>0).any()),targets=sorted(set(g.target_name))) for p,g in NB.groupby('project')},
  n_new_fine=int((NB.n_fine_spw>0).sum()), n_new_coarse_only=int((NB.n_fine_spw==0).sum()),
  n_new_main_star=int(NB.main_sample.sum()), n_new_systems=int(NB[~NB.main_sample].gaia_source_id.nunique()),
  gb_new_total=round(float(NB.size_GB.sum()),1))
assert summ['n_blocks_known']+summ['n_blocks_new']==summ['n_blocks'], summ
json.dump(summ,open(T6+'r39inputs_T6/archive_query_T6.json','w'),indent=1)
print(json.dumps({k:v for k,v in summ.items() if k!='new_by_project'},indent=0)); print(NB.groupby('project').size())
