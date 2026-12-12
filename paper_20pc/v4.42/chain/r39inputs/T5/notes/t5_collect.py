#!/usr/bin/env python3
"""T5: one row per (star, EB, window) from the pipeline products (result.json + search.npz + msmeta.json + star
state), plus every star-position cell at T >= 5 (a 'crossing', the survey's trigger), with the control statistics of
its window.  usage: t5_collect.py <targets_dir> <out.json>"""
import sys, os, glob, json
import numpy as np
TD, OUT = sys.argv[1], sys.argv[2]
rows = []
for res in sorted(glob.glob(f'{TD}/*/products/*_result.json')):
    sd = os.path.dirname(os.path.dirname(res))
    star_key = os.path.basename(sd).split('_A00')[0]
    stem = res[:-len('_result.json')]
    r = json.load(open(res))
    row = dict(star_key=star_key, target_dir=os.path.basename(sd), stem=os.path.basename(stem))
    for k in ('eb', 'n_int', 'n_chan', 'chanwidth_Hz', 'freq_lo_GHz', 'freq_hi_GHz', 'bandwidth_Hz', 'time_span_s',
              'on_source_s', 'n_drift_trials', 'drift_step_Hz_s', 'drift_max_Hz_s', 'rms_per_int_mJy',
              'rms_theory_per_int_mJy', 'rms_combined_mJy', 'S_min_Jy', 'S_min_measured_Jy', 'primary_beam_offset_arcsec',
              'primary_beam_fwhm_arcsec', 'primary_beam_atten', 'primary_beam_corrected', 'distance_pc', 'EIRP_min_W',
              'snr_threshold', 'star_peak_snr', 'star_peak_chan', 'star_peak_freq_GHz', 'star_peak_drift_Hz_s',
              'nearest_known_line', 'nearest_known_line_offset_MHz', 'likely_line_contamination', 'n_hits_above_threshold',
              'hit_freqs_GHz', 'src_region_peak_snr', 'control_peak_snr', 'n_control', 'n_control_dropped', 'detection',
              'resolution_class', 'alma_band_inferred', 'error'):
        row[k] = r.get(k)
    sp = stem + '_search.npz'
    if os.path.exists(sp):
        z = np.load(sp, allow_pickle=True)
        bs, bd, cm, fr = z['best_src'], z['best_drift'], z['ctrl_max'], z['freqs']
        names = list(z['names'])
        s0 = bs[0]
        row['T_star'] = float(np.nanmax(s0))
        row['T_src_region_max'] = float(np.nanmax(bs))
        row['T_ctrl_max'] = float(np.nanmax(cm))
        row['n_ctrl'] = int(np.isfinite(cm).sum())
        row['n_ctrl_ge5'] = int((cm >= 5).sum())
        row['n_ctrl_ge_Tstar'] = int((cm >= row['T_star']).sum())
        row['n_ctrl_ge6'] = int((cm >= 6).sum())
        cr = []
        for ch in np.where(s0 >= 5.0)[0]:
            cr.append(dict(chan=int(ch), nu_topo_GHz=float(fr[ch] / 1e9), T=float(s0[ch]), drift_Hz_s=float(bd[0, ch])))
        row['crossings'] = cr
        row['n_search_chan'] = int(np.isfinite(s0).sum())
        row['ctrl_max_all'] = [round(float(x), 3) for x in cm]
    ss = stem + '_srcspec.npz'
    if os.path.exists(ss):
        z = np.load(ss, allow_pickle=True)
        Ic = z['I_control_sample']                     # (nint, nctrl, nch)
        sp = np.nanmean(Ic, axis=0)                     # time-averaged control spectra
        sp = sp - np.nanmedian(sp, axis=1, keepdims=True)
        e = max(2, sp.shape[1] // 25)
        x = sp[:, e:-e]
        num = np.nansum(x[:, 1:] * x[:, :-1]); den = np.nansum(x * x)
        row['ctrl_lag1'] = float(num / den) if den > 0 else None
        It = z['I_star']; Wt = z['W']
        row['star_mean_mJy'] = float(np.nansum(It * Wt) / np.nansum(Wt) * 1e3)
        row['ctrl_mean_mJy'] = [float(np.nansum(Ic[:, k, :] * Wt) / np.nansum(Wt) * 1e3) for k in range(Ic.shape[1])]
        try:
            from astropy.coordinates import SkyCoord, EarthLocation
            from astropy.time import Time
            import astropy.units as u
            loc = EarthLocation.from_geodetic(-67.7548 * u.deg, -23.0293 * u.deg, 5058 * u.m)
            c = SkyCoord(float(z['t1_ra']) * u.deg, float(z['t1_dec']) * u.deg)
            tm = Time(float(np.median(z['times'])) / 86400.0, format='mjd')
            row['v_bary_kms'] = float(c.radial_velocity_correction('barycentric', obstime=tm, location=loc).to(u.km / u.s).value)
        except Exception as ex:
            row['v_bary_err'] = str(ex)
    pf = glob.glob(f'{sd}/products/*_posfit.json')
    if pf:
        d = json.load(open(pf[0])); row['block_frame'] = d.get('block_frame'); row['seti_px'] = 0 if d.get('block_frame') == 'barycentric' else 1
        row['posfit'] = [x for x in d.get('stars', []) if x['key'] == star_key]
    st_ = glob.glob(f'{sd}/logs/star_state.jsonl')
    if st_:
        try:
            row['v_sys_kms'] = json.loads(open(st_[0]).readline())['rv']
        except Exception:
            pass
    mm = stem + '_msmeta.json'
    if os.path.exists(mm):
        row['msmeta'] = json.load(open(mm))
    fs = glob.glob(f'{sd}/logs/fieldsel*{row["stem"].split("_spw")[-1]}*.json') + glob.glob(f'{sd}/products/*fieldsel*.json')
    rows.append(row)
# star states (orbit positions used)
st = {}
for f in glob.glob(f'{TD}/*/logs/star_state.jsonl'):
    for line in open(f):
        try:
            d = json.loads(line); st.setdefault(os.path.basename(os.path.dirname(os.path.dirname(f))), []).append(d)
        except Exception:
            pass
json.dump(dict(rows=rows, star_states=st), open(OUT, 'w'), indent=1)
print(len(rows), 'windows')
