# r41-K4: freeze the field geometry of the eps Eri best block (A002_Xe539c7_X12189 spw3, re-extracted r39 T7):
# every kept pointing's direction, the star's apparent position used by the extraction, offsets and weights.
import json, math, numpy as np
P = '/data/work/astra-pa/SETI/r39/T7/targets/epsEri_A002_Xe539c7_X12189/products/A002_Xe539c7_X12189_spw3'
fs = json.load(open(P + '_fieldsel.json'))
z = np.load(P + '_srcspec.npz', allow_pickle=True)
r = json.load(open(P + '_result.json'))
AS = math.pi / 180 / 3600
pra, pdec = float(z['phase_ra']), float(z['phase_dec'])
ls, ms = float(z['l_star']), float(z['m_star'])
out = dict(eb=fs['eb'], spw=3, pb_fwhm_arcsec_applied=fs['pb_arcsec'], dish_m=fs['dish_m'], ref_field=fs['ref_field'],
           freq_mid_GHz=0.5 * (r['freq_lo_GHz'] + r['freq_hi_GHz']), star_l_arcsec=ls / AS, star_m_arcsec=ms / AS,
           ref_phase_ra_rad=pra, ref_phase_dec_rad=pdec, keys=sorted(z.files),
           field_offset_arcsec=z['field_offset_arcsec'].tolist() if 'field_offset_arcsec' in z.files else None,
           field_ids=z['field_ids'].tolist() if 'field_ids' in z.files else None,
           fields=[dict(field=f['field_id'], ra_rad=f['ra_rad'], dec_rad=f['dec_rad'], offset_arcsec=f['offset_arcsec'],
                        pb_resp=f['pb_resp'], on_source_s=f['on_source_s']) for f in fs['fields'] if f['field_id'] in fs['kept_fields']],
           result=dict(primary_beam_offset_arcsec=r['primary_beam_offset_arcsec'], primary_beam_atten=r['primary_beam_atten'],
                       rms_combined_mJy=r['rms_combined_mJy'], S_min_Jy=r['S_min_Jy']),
           source='hyd ' + P + '_{fieldsel.json,srcspec.npz,result.json}')
# star direction from the reference pointing + (l, m)
n = math.sqrt(1 - ls * ls - ms * ms)
sd = math.asin(ms * math.cos(pdec) + n * math.sin(pdec))
sa = pra + math.atan2(ls, n * math.cos(pdec) - ms * math.sin(pdec))
out['star_ra_rad'], out['star_dec_rad'] = sa, sd
for f in out['fields']:
    # tangent-plane offset of the pointing FROM the star (arcsec, east, north)
    da = (f['ra_rad'] - sa) * math.cos(sd)
    dd = f['dec_rad'] - sd
    f['dx_arcsec'], f['dy_arcsec'] = da / AS, dd / AS
    f['sep_check_arcsec'] = math.hypot(da, dd) / AS
print(json.dumps(out, indent=1)[:3000])
json.dump(out, open('epseri_geom_k4.json', 'w'), indent=1)
