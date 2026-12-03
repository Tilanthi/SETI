#!/usr/bin/env python3
"""r37-A4 Part 2(a): the six unattributed secondary cells at the stars -- drift, trial index, offsets from the
window's primary.  Profiles = the exact r8prof files anycell_r36 read (fold29/cells/stage2_r34xa/prof, pulled
read-only); drift grid and integration times from the window's own *_result.json / *_srcspec.npz."""
import json, os, sys
import numpy as np
SEC = json.load(open(sys.argv[1]))['secondary_counted']
T = '/data/work/astra-pa/SETI/targets'
out = []
for s in SEC:
    pf = os.path.join('prof', os.path.basename(s['profile_path']))
    z = np.load(pf, allow_pickle=True)
    star = np.asarray(z['star'], float); sd = np.asarray(z['star_drift'], float); fr = np.asarray(z['freqs'], float)
    assert abs(star[s['chan']] - s['T']) < 1e-5 and abs(star[s['peak_chan']] - s['peak_T']) < 1e-5, pf
    tdir = os.path.basename(pf).split('__')[0]; stem = os.path.basename(pf).split('__')[1].replace('_r8prof.npz', '')
    res = json.load(open(os.path.join(T, tdir, 'products', stem + '_result.json')))
    step, dmax, ntr = res['drift_step_Hz_s'], res['drift_max_Hz_s'], res['n_drift_trials']
    assert ntr == int(z['n_drift']), (ntr, int(z['n_drift']))
    sp = np.load(os.path.join(T, tdir, 'products', stem + '_srcspec.npz'), allow_pickle=True)
    times = np.asarray(sp['times'], float)
    same_nint = len(times) == int(z['nint'])
    span = float(times[-1] - times[0])
    chanw = float(z['chanw'])
    idx = lambda d: int(round((d + dmax) / step))   # noqa: E731
    a = np.flatnonzero(star >= 5.0)
    def run_of(c):
        lo = c
        while lo - 1 >= 0 and star[lo - 1] >= 5.0: lo -= 1
        hi = c
        while hi + 1 < star.size and star[hi + 1] >= 5.0: hi += 1
        return [lo, hi]
    dS, dP = float(sd[s['chan']]), float(sd[s['peak_chan']])
    excP = abs(dP) * span / chanw; excS = abs(dS) * span / chanw
    dch = s['chan'] - s['peak_chan']
    # does either track reach the other's start channel during the block? (sign of frequency axis respected)
    fsign = 1.0 if fr[-1] >= fr[0] else -1.0
    endP = s['peak_chan'] + fsign * dP * span / chanw
    endS = s['chan'] + fsign * dS * span / chanw
    overlap = not (max(s['chan'], endS) < min(s['peak_chan'], endP) or max(s['peak_chan'], endP) < min(s['chan'], endS))
    out.append(dict(star=s['star'], eb=s['eb'], window=s['key'].split('_')[-1], key=s['key'],
                    f_topo_GHz=round(s['f_topo'], 6), f_star_GHz=round(s['f_star'], 6), T=round(s['T'], 3),
                    drift_Hz_s=round(dS, 1), drift_trial=idx(dS), n_trials=ntr, drift_step_Hz_s=round(step, 3),
                    run_chans=run_of(s['chan']),
                    primary_chan=s['peak_chan'], primary_f_topo_GHz=round(s['peak_f_topo'], 6),
                    primary_f_star_GHz=round(s['peak_f_star'], 6), primary_T=round(s['peak_T'], 3),
                    primary_drift_Hz_s=round(dP, 1), primary_drift_trial=idx(dP), primary_run_chans=run_of(s['peak_chan']),
                    offset_chan=int(dch), offset_MHz=round((s['f_topo'] - s['peak_f_topo']) * 1e3, 3),
                    offset_trials=idx(dS) - idx(dP), chanw_kHz=round(chanw / 1e3, 3), span_s=round(span, 1),
                    times_match_profile=same_nint,
                    primary_track_excursion_chan=round(excP, 2), secondary_track_excursion_chan=round(excS, 2),
                    tracks_overlap_in_channel=bool(overlap),
                    primary_status=('unattributed (counted crossing)' if s['peak_counted'] else
                                    ('attributed (line mask)' if s['peak_masked'] else 'screened')),
                    nearest_line=s['nearest'][0], nearest_line_offset_kms=round(s['nearest'][2], 1),
                    n_above_trigger_runs_in_window=s['n_star_events']))
json.dump(out, open(sys.argv[2], 'w'), indent=1)
for o in out:
    print(json.dumps(o))
