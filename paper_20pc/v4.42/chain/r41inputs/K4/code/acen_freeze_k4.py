# r41-K4: freeze what the alpha Cen A/B limit block (A002_X85dcf7_X69d, Band 3, coarse) says about keeping A and B apart:
# read positions (extractor l, m), primary-beam offsets/responses, synthesised beam (extractor + posfit image),
# continuum peaks fitted at A and B (posfit), and the natural-weight dirty beam at the A-B separation (acen_beam_k4.json).
import json, numpy as np
T = '/data/work/astra-pa/SETI/r39/T5/targets/%s_A002_X85dcf7_X69d/products/A002_X85dcf7_X69d_%s'
AS = np.pi / 180 / 3600
out = dict(eb='A002_X85dcf7_X69d', stars={}, spws={})
for s in ('aCenA', 'aCenB'):
    for sp in ('spw0', 'spw1', 'spw2', 'spw3'):
        z = np.load(T % (s, sp + '_srcspec.npz'), allow_pickle=True)
        r = json.load(open(T % (s, sp + '_result.json')))
        out['spws'].setdefault(sp, {})[s] = dict(l_arcsec=float(z['l_star']) / AS, m_arcsec=float(z['m_star']) / AS,
            syn_arcsec=float(z['syn_arcsec']), bmax_m=float(z['bmax_m']), pb_fwhm_arcsec=float(z['pb_arcsec']),
            pb_offset_arcsec=r['primary_beam_offset_arcsec'], pb_atten=r['primary_beam_atten'],
            nu_lo_GHz=min(r['freq_lo_GHz'], r['freq_hi_GHz']), nu_hi_GHz=max(r['freq_lo_GHz'], r['freq_hi_GHz']),
            rms_combined_mJy=r['rms_combined_mJy'], star_peak_snr=r['star_peak_snr'])
pf = json.load(open(T % ('aCenA', 'posfit.json')))
out['posfit'] = dict(mjd=pf['mjd'], stars=[{k: v for k, v in x.items() if k in ('key', 'beam_arcsec', 'peak_Jy', 'noise_Jy', 'snr',
                     'peak_minus_apparent_arcsec', 'peak_minus_bary_arcsec')} for x in pf['stars']], frame=pf['block_frame'])
out['dirty_beam'] = json.load(open('acen_beam_k4.json'))
a, b = out['spws']['spw0']['aCenA'], out['spws']['spw0']['aCenB']
out['sep_arcsec_spw0'] = float(np.hypot(a['l_arcsec'] - b['l_arcsec'], a['m_arcsec'] - b['m_arcsec']))
print(json.dumps(out, indent=1)[:2500])
json.dump(out, open('acen_k4.json', 'w'), indent=1)
