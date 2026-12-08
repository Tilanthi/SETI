import pyvo, sys, time
from astropy.table import vstack
svc = pyvo.dal.TAPService('https://almascience.eso.org/tap')
cols = ("obs_id,member_ous_uid,group_ous_uid,asdm_uid,proposal_id,target_name,s_ra,s_dec,s_fov,s_resolution,"
        "t_min,t_max,t_exptime,em_min,em_max,band_list,spectral_resolution,frequency_support,obs_release_date,"
        "data_rights,science_observation,scientific_category,antenna_arrays,is_mosaic,velocity_resolution,"
        "s_region,qa2_passed,type,scan_intent,pol_states,frequency,bandwidth,obs_creator_name,sensitivity_10kms,cont_sensitivity_bandwidth,lastModified")
out=[]
for ra0 in range(0,360,10):
    q=f"SELECT {cols} FROM ivoa.obscore WHERE s_ra>={ra0} AND s_ra<{ra0+10}"
    for att in range(5):
        try:
            t=svc.search(q, maxrec=2000000).to_table(); break
        except Exception as e:
            print('retry',ra0,e,flush=True); time.sleep(20)
    df=t.to_pandas()
    for c in df.columns:
        if df[c].dtype==object: df[c]=df[c].astype(str)
    df.to_parquet(f'data/chunks/obscore_{ra0:03d}.parquet')
    print(ra0,len(t),flush=True)
print('done')
