#!/usr/bin/env python3
"""r37-A4 Part 3 (interpretation only): which windows carry the all-window cross-star pair excess?
Splits the observed unordered cross-star pairs (< 5 MHz) of the 3,027-window extract by resolution class, by
whether either peak lies in the outer 5 % of its window, and by peak SNR; nulls from the same grid redraw
(numpy, 2000 draws, seed 37006)."""
import csv, json, os, collections
import numpy as np
R = list(csv.DictReader(open('/workspace/SETI/referee_r37/results/A4/coincidence_ledger.csv')))
f = np.array([float(r['peak_f_GHz']) for r in R]); lo = np.array([float(r['flo_GHz']) for r in R])
hi = np.array([float(r['fhi_GHz']) for r in R]); n = np.array([int(r['nchan']) for r in R])
snr = np.array([float(r['peak_snr']) for r in R]); cls = np.array([r['class'] for r in R])
st = np.array([r['star_key'] for r in R]); dw = (hi - lo) / (n - 1)
mk = np.array([r['within_50kms_of_bright_line'] == '1' for r in R])
frac = (f - lo) / (hi - lo)
import sys; sys.path.insert(0, '/workspace/SETI/paper_20pc/v4.36/chain')
_cwd = os.getcwd(); os.chdir('/workspace/SETI/paper_20pc/v4.36/chain')
import calib_r15 as c15
TLSPEC = json.load(open('r15inputs/calib/calspec_r15.json')); os.chdir(_cwd)
TL_RAD = 2 * float(TLSPEC['tsys_resolution_MHz'])
TL = np.array(sorted(x[0] for x in c15.telluric_lines(float(TLSPEC['t_atmosphere_K']), f.min() - 1, f.max() + 1)[1]))
def near_tl(fr):
    k = np.searchsorted(TL, fr * 1e3); k0 = np.clip(k - 1, 0, TL.size - 1); k1 = np.clip(k, 0, TL.size - 1)
    return np.minimum(np.abs(TL[k0] - fr * 1e3), np.abs(TL[k1] - fr * 1e3)) <= TL_RAD
edge = (frac < 0.05) | (frac > 0.95)


def pairs(fr):
    o = np.argsort(fr); fs = fr[o]; out = []
    for a in range(len(fs)):
        b = a + 1
        while b < len(fs) and (fs[b] - fs[a]) * 1e3 < 5.0:
            i, j = o[a], o[b]
            if st[i] != st[j]: out.append((i, j))
            b += 1
    return out


def tally(P, fr_edge, fr_tl=None):
    c = collections.Counter()
    for i, j in P:
        c['all'] += 1
        c['both_A'] += (cls[i] == 'A') and (cls[j] == 'A'); c['both_B'] += (cls[i] == 'B') and (cls[j] == 'B')
        c['any_edge'] += bool(fr_edge[i] or fr_edge[j]); c['no_edge'] += not (fr_edge[i] or fr_edge[j])
        c['both_snr_ge5'] += (snr[i] >= 5) and (snr[j] >= 5)
        c['any_telluric'] += bool(fr_tl[i] or fr_tl[j])
        c['A_no_line_no_telluric'] += (cls[i] == 'A') and (cls[j] == 'A') and (not mk[i]) and (not mk[j]) and not (fr_tl[i] or fr_tl[j])
        c['neither_on_bright_line'] += (not mk[i]) and (not mk[j])
        c['A_neither_on_line'] += (cls[i] == 'A') and (cls[j] == 'A') and (not mk[i]) and (not mk[j])
    return c


obs = tally(pairs(f), edge, near_tl(f))
rng = np.random.default_rng(37006); NS = collections.defaultdict(list)
for _ in range(2000):
    fr = lo + rng.integers(0, n) * dw
    fe = ((fr - lo) / (hi - lo) < 0.05) | ((fr - lo) / (hi - lo) > 0.95)
    t = tally(pairs(fr), fe, near_tl(fr))
    for k in ('all', 'both_A', 'both_B', 'any_edge', 'no_edge', 'both_snr_ge5', 'neither_on_bright_line', 'A_neither_on_line', 'any_telluric', 'A_no_line_no_telluric'):
        NS[k].append(t[k])
res = {k: dict(observed=int(obs[k]), null_mean=float(np.mean(v)), null_sd=float(np.std(v)),
               p_ge_obs=float(np.mean(np.array(v) >= obs[k]))) for k, v in NS.items()}
res['frac_peaks_in_outer_5pct'] = float(edge.mean()); res['tl_radius_MHz'] = TL_RAD; res['n_peaks_near_telluric'] = int(near_tl(f).sum())
res['frac_median_all_windows'] = float(np.median(frac))
json.dump(res, open('/workspace/SETI/referee_r37/results/A4/coinc_decomp_A4.json', 'w'), indent=1)
print(json.dumps(res, indent=1))
