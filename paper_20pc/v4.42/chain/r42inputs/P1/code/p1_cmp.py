#!/usr/bin/env python3
"""P1 r42: compare two product sets of the same EB (e.g. segmented vs one-pass; lean legacy vs record replay):
per window max|dI_star|, rms, T profile (best_src[0]) max |dT|, star_peak_snr, n_int.   p1_cmp.py DIR_A DIR_B EB [OUT.json]"""
import sys, glob, json, os
import numpy as np
A, B, EB = sys.argv[1:4]
out = {}
for fa in sorted(glob.glob(f'{A}/{EB}_spw*_srcspec.npz')):
    sfx = os.path.basename(fa)[len(EB):].replace('_srcspec.npz', '')
    fb = f'{B}/{EB}{sfx}_srcspec.npz'
    if not os.path.exists(fb):
        out[sfx] = 'missing in B'; continue
    a, b = np.load(fa), np.load(fb)
    r = dict(nint_a=int(a['I_star'].shape[0]), nint_b=int(b['I_star'].shape[0]), nch=int(a['I_star'].shape[1]))
    if a['I_star'].shape == b['I_star'].shape:
        r['max_dI'] = float(np.nanmax(np.abs(a['I_star'] - b['I_star'])))
        r['std_I'] = float(np.nanstd(b['I_star']))
        r['max_dW_rel'] = float(np.nanmax(np.abs(a['W'] - b['W']) / np.maximum(np.abs(b['W']), 1e-30)))
        r['max_dt'] = float(np.max(np.abs(a['times'] - b['times'])))
        r['max_dIctrl'] = float(np.nanmax(np.abs(a['I_control_sample'] - b['I_control_sample'])))
    sa, sb = f'{A}/{EB}{sfx}_search.npz', f'{B}/{EB}{sfx}_search.npz'
    if os.path.exists(sa) and os.path.exists(sb):
        za, zb = np.load(sa), np.load(sb)
        r['max_dT_star'] = float(np.nanmax(np.abs(za['best_src'][0] - zb['best_src'][0])))
        r['max_dT_all'] = float(np.nanmax(np.abs(za['best_src'] - zb['best_src'])))
        r['max_dsigma_rel'] = float(np.nanmax(np.abs(za['sigma'] - zb['sigma']) / np.abs(zb['sigma'])))
        r['max_dctrlmax'] = float(np.nanmax(np.abs(za['ctrl_max'] - zb['ctrl_max'])))
    ja, jb = f'{A}/{EB}{sfx}_result.json', f'{B}/{EB}{sfx}_result.json'
    if os.path.exists(ja) and os.path.exists(jb):
        ra, rb = json.load(open(ja)), json.load(open(jb))
        r['T_peak'] = (ra.get('star_peak_snr'), rb.get('star_peak_snr'))
        r['rms'] = (ra.get('rms_combined_mJy'), rb.get('rms_combined_mJy'))
    out[sfx] = r
print(json.dumps(out, indent=1))
if len(sys.argv) > 4:
    json.dump(out, open(sys.argv[4], 'w'), indent=1)
