# r41-K4 full-path test, step 3: score the carriers written at P (k4_inject.py) in the survey search outputs:
# base (no carriers, read at P), injected read at P with the corrected sign, injected read with the old sign (the
# extractor then samples the reflected point -P).
import json, math, numpy as np
K = '/data/work/astra-pa/SETI/r41/K4'
EB = 'A002_Xf4073d_X2e99_spw0'
inj = json.load(open(K + '/inj_tones.json'))
def load(d):
    z = np.load('%s/%s/products/%s_search.npz' % (K, d, EB), allow_pickle=True)
    r = json.load(open('%s/%s/products/%s_result.json' % (K, d, EB)))
    s = np.load('%s/%s/products/%s_srcspec.npz' % (K, d, EB), allow_pickle=True)
    return z, r, s
zb, rb, sb = load('base_P'); zi, ri, si = load('inj_P'); zf, rf, sf = load('inj_Pflip')
names = list(zi['names']); i0 = 0
fr = zi['freqs']; df = abs(fr[1] - fr[0])
AS = math.pi / 180 / 3600
out = dict(eb='A002_Xf4073d_X2e99', spw=0, field='NGC 924 (no star; 7 m)', array='7m',
           l_arcsec=float(si['l_star']) / AS, m_arcsec=float(si['m_star']) / AS,
           l_flip_arcsec=float(sf['l_star']) / AS, m_flip_arcsec=float(sf['m_star']) / AS,
           names0=[str(names[0]), str(list(zf['names'])[0])],
           syn_arcsec=float(si['syn_arcsec']), pb_fwhm_arcsec=float(si['pb_arcsec']),
           chanw_Hz=float(df), n_int=int(ri['n_int']), n_drift_trials=int(ri['n_drift_trials']),
           drift_step_Hz_s=ri['drift_step_Hz_s'], drift_max_Hz_s=ri['drift_max_Hz_s'],
           s_min_vis_Jy=inj['s_min_Jy'], base=dict(star_peak_snr=rb['star_peak_snr']),
           result_inj=dict(star_peak_snr=ri['star_peak_snr'], n_hits=ri['n_hits_above_threshold'], hits=ri.get('hit_freqs_GHz')),
           result_flip=dict(star_peak_snr=rf['star_peak_snr'], n_hits=rf['n_hits_above_threshold']))
out['offset_arcsec'] = math.hypot(out['l_arcsec'], out['m_arcsec'])
out['offset_syn_beams'] = out['offset_arcsec'] / out['syn_arcsec']
tones = []
for t in inj['tones']:
    nu0 = t['nu0_GHz'] * 1e9
    c = int(np.argmin(np.abs(fr - nu0)))
    sl = slice(max(0, c - 2), c + 3)
    Ti = zi['best_src'][i0, sl]; j = int(np.argmax(Ti))
    Tb = float(np.max(zb['best_src'][i0, sl])); Tf = float(np.max(zf['best_src'][i0, sl]))
    dr = float(zi['best_drift'][i0, sl][j])
    texp = 2.5 * t['amp_over_smin']
    tones.append(dict(nu0_GHz=t['nu0_GHz'], amp_over_trig=t['amp_over_smin'], drift_inj=t['drift_Hz_s'], sub=t['sub'],
                      T_at_P=float(Ti[j]), chan_err=abs(sl.start + j - c), drift_found=dr,
                      drift_err_steps=abs(dr - t['drift_Hz_s']) / ri['drift_step_Hz_s'],
                      T_base=Tb, T_at_flip=Tf, T_expected_centred=texp, T_ratio=float(Ti[j]) / texp))
out['tones'] = tones
out['T_ratio_median'] = float(np.median([t['T_ratio'] for t in tones]))
for lev in (2.0, 4.0, 6.0):
    ts = [t for t in tones if t['amp_over_trig'] == lev]
    out['rec_%g' % lev] = [sum(t['T_at_P'] >= 6 and t['chan_err'] <= 2 for t in ts), len(ts)]
    out['rec5_%g' % lev] = [sum(t['T_at_P'] >= 5 and t['chan_err'] <= 2 for t in ts), len(ts)]
print(json.dumps({k: v for k, v in out.items() if k != 'tones'}, indent=1))
for t in tones:
    print('%8.4f a%.0f drift %+7.1f found %+7.1f (%.1f steps) T %.2f (exp %.1f, base %.2f, flip %.2f) chanerr %d'
          % (t['nu0_GHz'], t['amp_over_trig'], t['drift_inj'], t['drift_found'], t['drift_err_steps'], t['T_at_P'],
             t['T_expected_centred'], t['T_base'], t['T_at_flip'], t['chan_err']))
json.dump(out, open(K + '/fullpath_k4.json', 'w'), indent=1)
