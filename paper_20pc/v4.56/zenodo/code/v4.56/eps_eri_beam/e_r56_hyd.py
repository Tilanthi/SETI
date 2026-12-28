#!/usr/bin/env python3
"""r56-E (E56-1/E56-2) hyd stage: response of the SEARCH to a point source at the predicted position of eps Eri b.
Search algebra (record code r42inputs/P1/code): seti_extract_generic _do_block forms, per integration and pointing,
  I_t = Re[sum_k w_k V_k exp(+2 pi i nu (u l + v m)/c)] / sum_k w_k   at the star, then divides by A_rel = A_f/A_ref;
seti_drift_search_generic one_drift stacks integrations with inverse-variance weights 1/sigma_t^2 (sigma = blank-sky MAD).
A source of flux S at the planet therefore enters the stack with  rho_f(t) * B_t(dl,dm)  relative to the same source at the
star, where rho_f = A_f(planet)/A_f(star) and B_t = weighted mean of cos(2 pi nu (u dl + v dm)/c) over the visibilities of t.
R = sum_t w_t rho_f(t) B_t / sum_t w_t, w_t = mean over the window's channels of 1/sigma_t^2.
uvw from ASDM metadata with the record asdm_uvw formulas (r39/T7). Visibility weights/flags are not available (MS gone):
equal weights (E56-1) and a perturbation bound (E56-2).
usage: e_r56_hyd.py planet_offsets_E.json out.json"""
import sys, os, json, math
import numpy as np
T7 = '<data>/SETI/r39/T7'
sys.path.insert(0, os.path.join(T7, 'code'))
from asdm_uvw import load, target_times, uvw_tracks, beam, C, AS
D = '<data>/SETI/r44/L/s14/asdm/A002_Xe59f51_X1822'
P = '<data>/SETI/r43/cand/data/eps/epsEri43_A002_Xe59f51_X1822/products/A002_Xe59f51_X1822_spw3_'
src = np.load(P + 'srcspec.npz', allow_pickle=True)
srch = np.load(P + 'search.npz', allow_pickle=True)
PO = json.load(open(sys.argv[1]))
med = (PO['obs']['E_med'], PO['obs']['N_med'])
draws = [tuple(d) for d in PO['draws']]

times = np.asarray(src['times'], float)          # MJD seconds (CASA), integration midpoints
fid = np.asarray(src['field_id'], int)
nu = float(np.mean(srch['freqs']))
sig = np.asarray(srch['sigma'], float)
iv = 1.0 / sig ** 2
iv[~np.isfinite(iv)] = 0.0
w_t = iv.mean(axis=1)                            # search stack weight per integration (mean over channels)

# geometry: star apparent position = reference phase centre + (l_app, m_app); fields from ASDM Field.xml matched by offset
pra, pde = float(src['phase_ra']), float(src['phase_dec'])
lst_as, mst_as = float(src['l_app_arcsec']), float(src['m_app_arcsec'])
ants, scans, fields, sub = load(D)
def radec_to_lm(ra, de, ra0, de0):
    cd = math.cos(de); l = cd * math.sin(ra - ra0)
    m = math.sin(de) * math.cos(de0) - cd * math.sin(de0) * math.cos(ra - ra0)
    return l / AS, m / AS
def lm_to_radec(l_as, m_as, ra0, de0):
    l, m = l_as * AS, m_as * AS; n = math.sqrt(1 - l * l - m * m)
    de = math.asin(m * math.cos(de0) + n * math.sin(de0))
    ra = ra0 + math.atan2(l, n * math.cos(de0) - m * math.sin(de0))
    return ra, de
sra, sde = lm_to_radec(lst_as, mst_as, pra, pde)
# record field geometry (MS field ids 0..5) -> ASDM fields named eps_eri with offsets matching field_offset_arcsec
offs_rec = np.asarray(src['field_offset_arcsec'], float)
cand = []
for name, pdir in fields:
    if name.strip().lower().startswith('eps'):
        l, m = radec_to_lm(pdir[0], pdir[1], sra, sde)     # pointing centre relative to the star (arcsec, E/N)
        cand.append((name, pdir, l, m, math.hypot(l, m)))
obs = [c for c in cand if c[4] > 5.0]                       # the unobserved mosaic centre sits on the star
assert len(obs) == 6, len(obs)
# match by phase centre of the reference field and by offsets
fmap = {}
ref = int(src['ref_field'])
used = set()
for f in range(6):
    best = min((abs(c[4] - offs_rec[f]), i) for i, c in enumerate(obs) if i not in used)
    fmap[f] = best[1]; used.add(best[1])
match_err = [abs(obs[fmap[f]][4] - offs_rec[f]) for f in range(6)]
# the reference field's ASDM phase centre must equal the srcspec phase centre
refc = obs[fmap[ref]][1]
ref_sep_as = math.degrees(math.acos(min(1, math.sin(refc[1]) * math.sin(pde) + math.cos(refc[1]) * math.cos(pde) * math.cos(refc[0] - pra)))) * 3600

FW = {'1.13': 1.13 * (C / nu) / 12.0 / AS, '1.22': 1.22 * (C / nu) / 12.0 / AS}
def g(r, fw):
    return np.exp(-4 * np.log(2) * (r / fw) ** 2)
def rho(f, dE, dN, fw):
    _, _, l, m, r = obs[fmap[f]]
    rp = math.hypot(l - dE, m - dN)           # planet to pointing centre
    return float(g(rp, fw) / g(r, fw))

# uvw per integration (12 m antennas), per field phase centre, at the integration's own timestamp
pos12 = [a for a in ants if abs(a[2] - 12.0) < 0.5]
nant = len(pos12)
UV = []
for t in range(len(times)):
    pdir = obs[fmap[fid[t]]][1]
    U, V, W, na = uvw_tracks(ants, np.array([times[t]]), pdir[0], pdir[1], dish=12.0)
    UV.append((U, V))
ii, jj = np.triu_indices(nant, 1)
nu_sc = nu / C * AS

def B_all(dE, dN, aw=None):
    """per-integration response; aw = per-antenna weight factors (0 = dropped)."""
    out = np.empty(len(times))
    for t, (U, V) in enumerate(UV):
        c = np.cos(2 * np.pi * (U * dE + V * dN) * nu_sc)
        if aw is None:
            out[t] = c.mean()
        else:
            wb = aw[ii] * aw[jj]
            out[t] = np.sum(wb * c) / np.sum(wb)
    return out

def resp(dE, dN, weights=True, pb='1.13', aw=None):
    B = B_all(dE, dN, aw)
    r = np.array([rho(f, dE, dN, FW[pb]) for f in fid]) if pb else np.ones(len(times))
    w = w_t if weights else np.ones(len(times))
    return float(np.sum(w * r * B) / np.sum(w))

res = dict(nu_GHz=nu / 1e9, n_int=int(len(times)), n_ant12=nant, n_base=int(len(ii)), mjd_mid=float(np.mean(times) / 86400),
           field_match_err_arcsec=match_err, ref_phase_centre_sep_arcsec=ref_sep_as, offs_rec=offs_rec.tolist(),
           field_offsets_from_star=[[obs[fmap[f]][2], obs[fmap[f]][3]] for f in range(6)],
           w_t_cv=float(np.std(w_t) / np.mean(w_t)), w_field_share={int(f): float(w_t[fid == f].sum() / w_t.sum()) for f in range(6)},
           sigma_comb_mJy=float(np.nanmedian(1 / np.sqrt(iv.sum(axis=0)))) * 1e3)
# ladder at the median position
ts30 = target_times(scans, sub, 30.0, field='eps_eri')
k = int(np.argmin([math.hypot(*radec_to_lm(pd[0], pd[1], sra, sde)) for _, pd in fields]))
U0, V0, _, _ = uvw_tracks(ants, ts30, fields[k][1][0], fields[k][1][1], dish=12.0)
res['L0_record_method'] = beam(U0, V0, 229.111e9, *med)
res['L0_record_method_pa_mean_1p096'] = float(np.mean([beam(U0, V0, 229.111e9, 1.09634 * math.sin(p), 1.09634 * math.cos(p))
                                                          for p in np.radians(np.arange(0, 180, 5.0))]))
res['L1_actual_times_fields'] = resp(*med, weights=False, pb=None)
res['L2_plus_search_weights'] = resp(*med, weights=True, pb=None)
res['L3_MAIN_plus_pb'] = resp(*med, weights=True, pb='1.13')
res['L3_pb_1p22'] = resp(*med, weights=True, pb='1.22')
res['rho_fields_med'] = [rho(f, *med, FW['1.13']) for f in range(6)]
res['rho_weighted_med'] = float(np.sum(w_t * np.array([rho(f, *med, FW['1.13']) for f in fid])) / np.sum(w_t))
# B_t spread over the observation (hour-angle dependence)
Bm = B_all(*med)
res['B_t_min_max'] = [float(Bm.min()), float(Bm.max())]
# draws (orbit uncertainty)
dr = [resp(e, n) for e, n in draws]
res['draws_p16_p50_p84'] = [float(x) for x in np.percentile(dr, [16, 50, 84])]
res['draws_p2p5_p97p5'] = [float(x) for x in np.percentile(dr, [2.5, 97.5])]
# E56-2 perturbations at the median position
rng = np.random.default_rng(5650)
pr = []
for k_ in range(200):
    aw = np.exp(rng.normal(0, 0.2, nant))
    drop = rng.choice(nant, int(round(0.1 * nant)), replace=False)
    aw[drop] = 0.0
    pr.append(resp(*med, aw=aw))
res['pert_p2p5_p50_p97p5'] = [float(x) for x in np.percentile(pr, [2.5, 50, 97.5])]
res['pert_min_max'] = [float(min(pr)), float(max(pr))]
json.dump(res, open(sys.argv[2], 'w'), indent=1)
print(json.dumps({k: v for k, v in res.items()}, indent=1))
