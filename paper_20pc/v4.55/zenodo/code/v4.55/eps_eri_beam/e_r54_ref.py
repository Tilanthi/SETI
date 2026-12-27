#!/usr/bin/env python3
"""r54-E generator (\\Ae, run 5440): eps Eri beam (EBEAM), eps Eri b at the observing date, limit uncertainty (UNC).

  python3 -B code/E/e_r54.py orbit      -> results/E/planet_offsets_E.json (median + 300 draws for the hyd dirty-beam job)
  [hyd] venv python e_beam_hyd.py planet_offsets_E.json e_beam_out.json   (1 process, record r49 dirty-beam code)
  python3 -B code/E/e_r54.py final      -> results/E/{survey_numbers_round5440.tex, macros_E.json, e_results.json, unc_systems_E.csv}
Inputs (read-only): code/E/e_inputs.json (hyd extract of Field.xml + record srcspec header for A002_Xe59f51_X1822, e_inputs_hyd.py),
  record rawa_coherence_eb.csv (transfer vs self-cal), r49 beamplanet_L.csv (old planet response / limit).
"""
import sys, os, json, math, csv, re
import numpy as np

B = '<work>/SETI/review_r54'
CH = '<work>/SETI/r53build/i53/chain'
OUT = f'{B}/results/E'
os.makedirs(OUT, exist_ok=True)
AS = math.pi / 180 / 3600
C = 299792458.0
J = json.load(open(f'{B}/code/E/e_inputs.json'))
P = J['product']

# ---------------- geometry (record convention) ----------------
a_s, d_s = math.radians(P['t1_ra']), math.radians(P['t1_dec'])


def lm(a, d, a0, d0):
    l = math.cos(d) * math.sin(a - a0)
    m = math.sin(d) * math.cos(d0) - math.cos(d) * math.sin(d0) * math.cos(a - a0)
    return l / AS, m / AS


FIELDS = []   # field centre relative to the star's apparent position, arcsec (east, north)
for f in J['fields']:
    if f['name'] != 'eps_eri':
        continue
    l, m = lm(f['ra_rad'], f['dec_rad'], a_s, d_s)
    FIELDS.append((f['asdm_field'], l - P['plx_dl_arcsec'], m - P['plx_dm_arcsec']))
CENTRE = [x for x in FIELDS if x[0] == 2][0]           # mosaic reference position (not a target field)
TGT = [x for x in FIELDS if x[0] != 2]                 # calibrated target fields 3..8 (calibrate.log)
assert len(TGT) == 6
F = np.array([[x[1], x[2]] for x in TGT])
off = np.hypot(F[:, 0], F[:, 1])
assert np.allclose(off, P['field_offset_arcsec'], atol=2e-3), (off, P['field_offset_arcsec'])
iref = int(P['ref_field'])
arel = np.array(P['field_pb_resp']) / P['field_pb_resp'][iref]          # record weights (pipeline beam)

fwl = [r for r in csv.DictReader(open(f'{CH}/r44inputs/R44/results/L/s14/further_window_limits.csv'))
       if r['eb'] == 'A002_Xe59f51_X1822'][0]
nu_c = 0.5 * (float(fwl['nu_lo']) + float(fwl['nu_hi'])) * 1e9
FWHM = 1.13 * C / nu_c / 12.0 / AS                                        # Handbook: measured FWHM ~1.13 lambda/D
FWHM_BA = 1.15 * C / nu_c / 12.0 / AS                                     # blocked-aperture half-power width (record beam_r17)
UL = float(fwl['ul_W']); UL_LO = float(fwl['ul_lo']); UL_HI = float(fwl['ul_hi'])


def g(r, fw):
    return np.exp(-4 * np.log(2) * (np.asarray(r) / fw) ** 2)


A_ref = float(g(off[iref], FWHM))
A_fields = g(off, FWHM)
N0 = float(np.sum(arel * A_fields) / np.sum(arel ** 2) / A_ref)          # nominal combination factor (pipeline weights vs 1.13 beam)
PA_ref = math.degrees(math.atan2(F[iref, 0], F[iref, 1])) % 360         # direction of the reference pointing from the star

# ---------------- orbit stage ----------------
MJD_OBS = 58839.12012030713          # record beamplanet mjd_mid (= meta mjd 58839.1198)
MJD_NODE = 60651.0                   # 2024-12-07 (Thompson+2025 s4.7)
D_PC = 3.2198


def split(rng, n, med, up, lo):
    z = rng.standard_normal(n)
    return np.where(z > 0, med + z * up, med + z * lo)


def orbit_draws(n, seed, mjd):
    rng = np.random.default_rng(seed)
    a = rng.normal(3.53, 0.04, n)
    inc = np.radians(split(rng, n, 40.0, 6.0, 5.0))
    Om = np.radians(split(rng, n, 186.0, 8.0, 9.0))
    Pyr = split(rng, n, 7.33, 0.08, 0.07)
    e = np.clip(split(rng, n, 0.06, 0.06, 0.04), 0.0, None)
    tn = rng.normal(MJD_NODE, 30.0, n)
    u = 2 * np.pi * (mjd - tn) / (Pyr * 365.25) + rng.normal(0, 1, n) * 2 * e
    r = a / D_PC * (1 + e * np.cos(rng.uniform(0, 2 * np.pi, n)))
    x = r * np.cos(u)                      # along the node direction (PA = Omega, planet south of star at the 2024-12 node)
    y = r * np.sin(u) * np.cos(inc)        # perpendicular, PA = Omega + 90 (counter-clockwise motion)
    E = x * np.sin(Om) + y * np.sin(Om + np.pi / 2)
    N = x * np.cos(Om) + y * np.cos(Om + np.pi / 2)
    return E, N


def pos_summary(E, N):
    sep = np.hypot(E, N); pa = np.degrees(np.arctan2(E, N)) % 360
    return dict(E_med=float(np.median(E)), N_med=float(np.median(N)), sep_med=float(np.median(sep)),
                sep_p16=float(np.percentile(sep, 16)), sep_p84=float(np.percentile(sep, 84)),
                pa_med=float(np.median(pa)), pa_p16=float(np.percentile(pa, 16)), pa_p84=float(np.percentile(pa, 84)))


if sys.argv[1] == 'orbit':
    E, N = orbit_draws(20000, 5441, MJD_OBS)
    chk = {lab: pos_summary(*orbit_draws(20000, 5441, mjd)) for lab, mjd in
           (('2019-10-20', 58776.0), ('2020-01-01', 58849.0), ('2025-01-01', 60676.0))}
    idx = np.random.default_rng(54411).choice(len(E), 300, replace=False)
    out = dict(obs=pos_summary(E, N), check_epochs=chk,
               draws=[[float(E[i]), float(N[i])] for i in idx],
               nu_GHz=nu_c / 1e9, note='offsets of eps Eri b from the star, arcsec (east, north)')
    json.dump(out, open(f'{OUT}/planet_offsets_E.json', 'w'), indent=0)
    print(json.dumps(dict(obs=out['obs'], check=chk), indent=1))
    sys.exit(0)

# ---------------- final stage ----------------
assert sys.argv[1] == 'final'
M = {}


def m(k, v, meaning, src):
    assert re.fullmatch(r'Ae[A-Z][A-Za-z]*', k), k
    M[k] = dict(value=v, meaning=meaning, source=src)


R = {}
# --- E54-1 beam Monte Carlo ---
rng = np.random.default_rng(5440)
n = 20000
w = rng.normal(1.0, 0.05, n)
dc = rng.normal(0, 0.6, (n, 2))                 # common pointing vector, arcsec per axis
di = rng.normal(0, 0.6, (n, 6, 2))              # independent per field
den = np.sum(arel * A_fields)


def ratio(dvec, wf):
    # true response of field i: star at -(F_i + d) from the true beam centre
    rr = np.hypot(F[None, :, 0] + dvec[..., 0], F[None, :, 1] + dvec[..., 1])
    return np.sum(arel[None, :] * g(rr, FWHM * wf[:, None]), axis=1) / den


Rc = ratio(dc[:, None, :].repeat(6, 1), w)
Ri = ratio(di, w)
Rc_p = ratio(dc[:, None, :].repeat(6, 1), np.ones(n))     # pointing only
Rw = ratio(np.zeros((n, 6, 2)), w)                         # width only
Ri_p = ratio(di, np.ones(n))                               # pointing only, independent per field
rs = np.hypot(F[iref, 0] + dc[:, 0], F[iref, 1] + dc[:, 1])
Rs = g(rs, FWHM * w) / A_ref
Rs_p = g(rs, FWHM) / A_ref


def half68(x):
    return float((np.percentile(x, 84) - np.percentile(x, 16)) / 2 / np.median(x))


sig = dict(common=half68(Rc), indep=half68(Ri), common_pointing_only=half68(Rc_p), indep_pointing_only=half68(Ri_p), width_only=half68(Rw),
           single=half68(Rs), single_pointing_only=half68(Rs_p))
sig_beam = max(sig['common'], sig['indep'])
sig_stat = (UL_HI - UL_LO) / 2 / UL
sig_flux6 = 0.05
sig_lim = math.sqrt(sig_beam ** 2 + sig_flux6 ** 2 + sig_stat ** 2)
two_fig = sig_lim <= 0.10
# documented model difference (check only): blocked-aperture width 1.15 vs 1.13 lambda/D
ba = float(np.sum(arel * g(off, FWHM_BA)) / den)
cl_1as = float(g(off[iref] - 1.0, FWHM) / A_ref - 1), float(g(off[iref] + 1.0, FWHM) / A_ref - 1)
cl_w5 = float(g(off[iref], FWHM * 1.05) / A_ref - 1)
lim_lo, lim_hi = UL * (1 - sig_lim), UL * (1 + sig_lim)
R['ebeam'] = dict(nu_GHz=nu_c / 1e9, fwhm_arcsec=FWHM, fields=[dict(asdm_field=t[0], east=t[1], north=t[2], off=float(o),
                  pa=float(math.degrees(math.atan2(t[1], t[2])) % 360), A=float(a)) for t, o, a in zip(TGT, off, A_fields)],
                  mosaic_centre_from_star=[CENTRE[1], CENTRE[2]], ref_field=iref, A_ref=A_ref, corr=1 / A_ref, N0=N0,
                  A_eff_mean=float(np.mean(A_fields)), sig=sig, sig_beam=sig_beam, sig_stat=sig_stat, sig_flux=sig_flux6,
                  sig_lim=sig_lim, two_fig=two_fig, UL=UL, UL_68=[lim_lo, lim_hi], blocked_aperture_ratio=ba,
                  claude_single_1as=cl_1as, claude_single_w5=cl_w5, PA_ref=PA_ref)

# implied A of the record limit (check that the table's 0.27 is the applied response)
srcj = [r for r in csv.DictReader(open(f'{CH}/r43inputs/RAWA/eps/eps_limits.csv')) if r['eb'] == 'A002_Xe59f51_X1822'][0]
R['ebeam']['record_UL_check'] = dict(EIRP_min_pipeline_W=float(srcj['EIRP_min_W']), m6=float(srcj['m6']), ul6_W=float(srcj['ul6_W']),
                                     ul_coh_W=float(srcj['ul6_coh_W']), pipeline_pb=P['field_pb_resp'][iref])

# --- Table 3 rows ---
rows = []
for part in 'ab':
    for ln in open(f'{B}/code/E/tab_persys_w53_{part}.tex'):
        c = [x.strip() for x in ln.rstrip().rstrip('\\').strip().split(' & ')]
        if len(c) != 16 or c[0] in ('System', ''):
            continue
        nm = re.sub(r'\$\^\{?\\[a-z]+\}?\$|\$\^\{\\ast\}\$|\$\^\{\\dagger\}\$', '', c[0])
        nm = nm.replace('$\\epsilon$~', 'eps ').replace('$\\tau$~', 'tau ').replace('$\\beta$~', 'beta ').replace('$\\kappa$~', 'kappa ') \
               .replace('$\\eta$~', 'eta ').replace('$-$', '-').replace('$', '').replace('^{\\ast}', '').replace('^{\\dagger}', '') \
               .replace('^{\\S}', '').replace('^{\\ddagger}', '').strip()
        nu = float(c[2])
        band = 3 if nu < 116 else (6 if nu < 276 else 7)
        rows.append(dict(system=nm, nu=nu, band=band, A=float(c[11]), C=float(c[12]), cls=c[13], UL14=c[14], q=float(c[15])))
assert len(rows) == 60, len(rows)
lowA = [r for r in rows if r['A'] < 0.4]

# --- E54-2 UNC ---
coh = {r['system']: r for r in csv.DictReader(open(f'{CH}/r43inputs/RAWA/coh/rawa_coherence_eb.csv'))
       if r['method'].startswith('self-calibration')}
tests = []
for s in ('51 Eri', 'gam Lep', 'alpha Cen A'):
    r = coh[s]
    tests.append(dict(system=s, band=int(r['band']), self=float(r['eta_meas']), transfer=float(r['eta_pt']),
                      ratio=float(r['eta_meas']) / float(r['eta_pt'])))
sig_coh = float(np.median([abs(math.log(t['ratio'])) for t in tests]))
all_transfer_lower = all(t['transfer'] < t['self'] for t in tests)
# beam term per system: offset from A (Gaussian), pointing common 0.6"/axis + width 5 %, single pointing at that offset
rng2 = np.random.default_rng(54402)
d2 = rng2.normal(0, 0.6, (20000, 2)); w2 = rng2.normal(1, 0.05, 20000)
unc = []
for r in rows:
    fw = 1.13 * C / (r['nu'] * 1e9) / 12.0 / AS
    if r['system'].startswith('eps Eri'):
        sb = sig_beam
    else:
        o = fw * math.sqrt(max(0.0, -math.log(min(r['A'], 1.0)) / (4 * math.log(2))))
        rr = np.hypot(o + d2[:, 0], d2[:, 1])
        sb = half68(g(rr, fw * w2) / g(o, fw))
    sf = 0.025 if r['band'] == 3 else 0.05
    tot = math.sqrt(sig_coh ** 2 + sf ** 2 + sb ** 2)
    unc.append(dict(r, sig_beam=sb, sig_flux=sf, sig_coh=sig_coh, sig_tot=tot, flag_lowC=r['C'] < 0.6,
                    factor=(1 / r['C'] if r['C'] < 0.6 else None)))
# loop-1 fix (VERIFIER E1): the coherence flag covers Table 6 (coarse) systems too, read from the r54 W table copy
coarse_flag = []
for ln in open(f'{B}/code/E/tab_coarse_w54.tex'):
    c = [x.strip() for x in ln.rstrip().rstrip('\\').strip().split(' & ')]
    if len(c) != 13 or c[0] in ('Star', ''):
        continue
    if float(c[7]) < 0.6:
        nm = re.sub(r'\$\^\{[^}]*\}\$', '', c[0]).replace('~', ' ').replace('$-$', '-').strip()
        coarse_flag.append(dict(system=nm, C=float(c[7]), band=6 if 200 < float(c[2]) < 276 else 0, factor=1 / float(c[7]),
                                q=float(c[12]), B6_GHz=float(c[11]), table='coarse'))
typ = float(np.median([u['sig_tot'] for u in unc]))
typ5 = int(5 * round(typ * 100 / 5))
flag = sorted([u for u in unc if u['flag_lowC']], key=lambda u: u['C'])
with open(f'{OUT}/unc_systems_E.csv', 'w', newline='') as fh:
    wr = csv.writer(fh)
    wr.writerow(['system', 'band', 'nu_GHz', 'A', 'C', 'class', 'UL_1e14W', 'sig_coh', 'sig_flux', 'sig_beam', 'sig_tot', 'lowC_flag', 'factor_1_over_C'])
    for u in unc:
        wr.writerow([u['system'], u['band'], u['nu'], u['A'], u['C'], u['cls'], u['UL14'], '%.4f' % u['sig_coh'], u['sig_flux'],
                     '%.4f' % u['sig_beam'], '%.4f' % u['sig_tot'], int(u['flag_lowC']), '' if u['factor'] is None else '%.2f' % u['factor']])
R['unc'] = dict(tests=tests, sig_coh=sig_coh, all_transfer_lower=all_transfer_lower, typical=typ, typical_round5=typ5,
                median_sig_beam=float(np.median([u['sig_beam'] for u in unc])),
                flag=[dict(system=u['system'], C=u['C'], band=u['band'], factor=u['factor'], q=u['q']) for u in flag],
                lowA=[dict(system=r['system'], A=r['A']) for r in lowA], coarse_flag=coarse_flag)

# --- E54-B eps Eri b ---
PO = json.load(open(f'{OUT}/planet_offsets_E.json'))
BO = json.load(open(f'{OUT}/e_beam_out.json'))


def arat(pE, pN):
    rr = np.hypot(F[:, 0] - pE, F[:, 1] - pN)
    return float(np.sum(arel * g(rr, FWHM)) / den)


old = [r for r in csv.DictReader(open(f'{CH}/r49inputs/R49/results/L/beamplanet_L.csv')) if r['object'] == 'eps Eri b'][0]
B_old = float(old['resp_mean'])
med = PO['obs']
A_med = arat(med['E_med'], med['N_med'])
Bm = BO['median']['B']
lims = []; arats = []; bs = []
for (pE, pN), b in zip(PO['draws'], BO['draws']):
    ar = arat(pE, pN); arats.append(ar); bs.append(b)
    lims.append(UL / (ar * b) if b > 0.01 else float('inf'))
lims = np.array(lims)
lim_med = UL / (A_med * Bm)
lim_asnow = UL / (A_med * B_old)
sp = [float(g(off[iref] + s * 1.096, FWHM) / A_ref) for s in (-1, 1)]
# mosaic: max/min of the primary-beam ratio over position angle at 1.096"
pa = np.radians(np.arange(0, 360, 1.0))
mos = [arat(1.096 * math.sin(p), 1.096 * math.cos(p)) for p in pa]
R['epsb'] = dict(position=med, check_epochs=PO['check_epochs'], A_ratio_med=A_med, A_ratio_draws_p16_p84=[float(np.percentile(arats, 16)),
                 float(np.percentile(arats, 84))], B_med=Bm, B_draws_p16_p84=[float(np.percentile(bs, 16)), float(np.percentile(bs, 84))],
                 B_old_pa_mean=B_old, limit_old_W=float(old['limit_at_sep_W']), limit_med_W=lim_med,
                 limit_p16_p84_W=[float(np.percentile(lims, 16)), float(np.percentile(lims, 84))], limit_asnow_W=lim_asnow,
                 single_pointing_pm=sp, mosaic_pb_ratio_range_1p1=[float(min(mos)), float(max(mos))],
                 change_vs_old=lim_med / float(old['limit_at_sep_W']) - 1)

json.dump(R, open(f'{OUT}/e_results.json', 'w'), indent=1)


# ---------------- macros ----------------
def sci(x, nd=1):
    e = int(math.floor(math.log10(x))); mnt = x / 10 ** e
    if round(mnt, nd) >= 10:
        mnt /= 10; e += 1
    return '%.*f\\times10^{%d}' % (nd, mnt, e)


eb = R['ebeam']
m('AeEpsOff', '%.0f' % eb['fields'][iref]['off'], 'eps Eri: distance of each of the six mosaic pointings from the star, rounded (arcsec)', 'Field.xml + record star position')
m('AeEpsOffLo', '%.1f' % min(off), 'nearest pointing (arcsec)', 'e_results.json ebeam.fields')
m('AeEpsOffHi', '%.1f' % max(off), 'farthest pointing (arcsec)', 'e_results.json ebeam.fields')
m('AeEpsNPoint', '%d' % len(TGT), 'number of mosaic pointings, none on the star', 'calibrate.log target fields 3-8')
m('AeEpsCentreOff', '%.2f' % math.hypot(*CENTRE[1:]), 'distance of the mosaic centre from the star (arcsec)', 'Field.xml field 2')
m('AeEpsFWHM', '%.1f' % FWHM, 'primary-beam FWHM used, 1.13 lambda/D at the window centre (arcsec)', 'ALMA Technical Handbook')
m('AeEpsA', '%.2f' % A_ref, 'eps Eri: primary-beam response at the star (reproduces Table 3 0.27)', 'Gaussian 1.13 lambda/D at 17.35"')
m('AeEpsCorr', '%.1f' % (1 / A_ref), 'eps Eri: beam correction 1/A', 'derived')
m('AeEpsSigBeamPct', '%d' % round(100 * sig_beam), 'eps Eri: 1 sigma fractional uncertainty of the response (pointing + 5% width), per cent', 'E54-1 MC')
m('AeEpsSigWidthPct', '%d' % round(100 * sig['width_only']), 'of which beam width alone, per cent', 'E54-1 MC')
m('AeEpsSigPointPct', '%.1f' % (100 * max(half68(Rc_p), 0)), 'of which pointing alone (common offset), per cent', 'E54-1 MC')
m('AeEpsSigPointIndPct', '%d' % round(100 * sig['indep_pointing_only']), 'pointing alone if each pointing errs independently, per cent', 'E54-1 MC')
m('AeEpsAppliedA', '%.3f' % (eb['record_UL_check']['EIRP_min_pipeline_W'] * eb['record_UL_check']['pipeline_pb'] * eb['record_UL_check']['m6'] * 1.0263 / (eb['record_UL_check']['ul_coh_W'] * 0.9779)), 'response implied by the record limit conversion (check of the Table 3 0.27)', 'record eps_limits.csv, c_vis 1.0263, coh 0.9779')
m('AeEpsBlockedPct', '%.1f' % (100 * (ba - 1)), 'response change if the beam is the blocked-aperture form (1.15 lambda/D), per cent (check only)', 'E54-1')
sig_lim_nocoh = sig_lim
sig_lim = math.sqrt(sig_lim_nocoh ** 2 + sig_coh ** 2)      # loop-3 fix: eps Eri coherence is transferred (0.978) -> same term as E54-2
lim_lo, lim_hi = UL * (1 - sig_lim), UL * (1 + sig_lim)
R['ebeam'].update(sig_lim_nocoh=sig_lim_nocoh, sig_lim=sig_lim, UL_68=[lim_lo, lim_hi], two_fig=sig_lim <= 0.10)
json.dump(R, open(f'{OUT}/e_results.json', 'w'), indent=1)
m('AeEpsSigLimNoCohPct', '%d' % round(100 * sig_lim_nocoh), 'eps Eri: limit uncertainty without the coherence term (beam, flux, statistics), per cent', 'E54-1 as registered')
m('AeEpsCoh', '%.2f' % float(fwl['eta_coh']), 'eps Eri coherence (phase transfer, measured)', 'further_window_limits.csv')
m('AeTrRatioList', ', '.join('%.2f' % t['ratio'] for t in sorted(tests, key=lambda t: t['ratio'])), 'self-cal/transfer ratios of the three tests', 'rawa_coherence_eb.csv')
m('AeEpsSigLimPct', '%d' % round(100 * sig_lim), 'eps Eri: 1 sigma fractional uncertainty of the limit (beam, flux scale, coherence, injection statistics), per cent', 'E54-1')
m('AeEpsLimLo', '%.1f' % (lim_lo / 1e13), 'eps Eri limit, 68 per cent range lower end (1e13 W)', 'E54-1')
m('AeEpsLimHi', '%.1f' % (lim_hi / 1e13), 'eps Eri limit, 68 per cent range upper end (1e13 W)', 'E54-1')
m('AeEpsLimText', ('3.6\\times10^{13}' if sig_lim <= 0.10 else '4\\times10^{13}'), 'eps Eri limit as quoted in abstract/text (two-figure rule E54-1)', 'E54-1')
m('AeEpsSingleOnePct', '%d' % round(100 * max(abs(x) for x in cl_1as)), 'single-pointing reading: response change for a 1" shift (per cent), for comparison', 'E54-1')
m('AeFluxSixPct', '5', 'Band 6/7 flux-scale uncertainty, 1 sigma (per cent; Handbook 10 per cent at 2 sigma)', 'ALMA Technical Handbook')
m('AeFluxThreePct', '2.5', 'Band 3 flux-scale uncertainty, 1 sigma (per cent)', 'ALMA Technical Handbook')
m('AePointArcsec', '0.6', 'offset pointing accuracy used (arcsec, per axis)', 'ALMA Technical Handbook 10.3.3')
m('AeNLowA', '%d' % len(lowA), 'Table 3 systems with response A < 0.4', 'tab_persys_w53')
u = R['unc']
m('AeUncTypPct', '%d' % typ5, 'typical 1 sigma fractional uncertainty of a limit (coherence, flux scale, beam), per cent, rounded to 5', 'E54-2 median of 60')
m('AeUncTypExactPct', '%d' % round(100 * typ), 'typical uncertainty before rounding, per cent', 'E54-2')
m('AeUncCohPct', '%d' % round(100 * sig_coh), 'coherence term (median |ln self/transfer| of the three tests), per cent', 'rawa_coherence_eb.csv')
m('AeTrN', '%d' % len(tests), 'observations where transfer and self-calibration could both be measured', 'rawa_coherence_eb.csv')
m('AeTrRatioMax', '%.2f' % max(t['ratio'] for t in tests), 'largest self-cal/transfer ratio (51 Eri)', 'rawa_coherence_eb.csv')
allflag = sorted([dict(system=f['system'], C=f['C'], q=f['q']) for f in u['flag']] + [dict(system=f['system'], C=f['C'], q=f['q']) for f in coarse_flag], key=lambda f: f['C'])
m('AeLowCN', '%d' % len(allflag), 'systems (fine Table 5 + coarse Table 6) with coherence below 0.6', 'tab_persys_w53 + tab_coarse_w54')
m('AeLowCFineN', '%d' % len(flag), 'of which fine-channel systems', 'tab_persys_w53')
m('AeLowCCoarseN', '%d' % len(coarse_flag), 'of which coarse-channel systems', 'tab_coarse_w54')
m('AeLowCAllList', ', '.join('%s %.2f' % (f['system'], f['C']) for f in allflag), 'all systems with coherence below 0.6', 'tab_persys_w53 + tab_coarse_w54')
m('AeLowCCoverList', ', '.join(f['system'] for f in allflag if f['q'] > 0), 'flagged systems that contribute to coverage (q > 0)', 'tab_coarse_w54 q, B6 column')
m('AeVMaBSix', '%.2f' % [f for f in coarse_flag if 'Maanen' in f['system']][0]['B6_GHz'], 'van Maanen: Band 6 effective width it adds to the combined coverage (GHz)', 'tab_coarse_w54')
m('AeLowCList', ', '.join('%s %.2f' % (f['system'], f['C']) for f in u['flag']), 'those systems and their coherence', 'tab_persys_w53')
m('AeLowCFactorMax', '%.1f' % max(f['factor'] for f in u['flag']), 'largest factor 1/C among them', 'derived')
ebm = R['epsb']
m('AeEpsBSep', '%.1f' % med['sep_med'], 'eps Eri b predicted separation on 2019-12-22 (arcsec)', 'Thompson+2025 orbit, E54-B')
m('AeEpsBPA', '%d' % round(med['pa_med']), 'eps Eri b predicted position angle (deg E of N)', 'E54-B')
m('AeEpsBSepLo', '%.2f' % med['sep_p16'], '16th percentile of the separation (arcsec)', 'E54-B')
m('AeEpsBSepHi', '%.2f' % med['sep_p84'], '84th percentile (arcsec)', 'E54-B')
m('AeEpsBPALo', '%d' % round(med['pa_p16']), '16th percentile of the position angle (deg)', 'E54-B')
m('AeEpsBPAHi', '%d' % round(med['pa_p84']), '84th percentile (deg)', 'E54-B')
m('AeEpsBARatio', '%.2f' % A_med, 'primary-beam response at the planet relative to the star (six-pointing mosaic)', 'E54-B')
m('AeEpsBMosPctMax', '%.1f' % (100 * max(abs(x - 1) for x in ebm['mosaic_pb_ratio_range_1p1'])), 'largest primary-beam change at 1.1" over all position angles (mosaic), per cent', 'E54-B')
m('AeEpsBSyn', '%.2f' % Bm, 'synthesised-beam response at the predicted position', 'record r49 dirty-beam code (hyd)')
m('AeEpsBSynLo', '%.2f' % ebm['B_draws_p16_p84'][0], '16th percentile of the synthesised-beam response over the orbit', 'E54-B')
m('AeEpsBSynHi', '%.2f' % ebm['B_draws_p16_p84'][1], '84th percentile', 'E54-B')
m('AeEpsBSynOld', '%.2f' % B_old, 'old value: mean over position angle at the maximum separation 1.1 arcsec', 'r49 beamplanet_L.csv')
m('AeEpsBLimOld', sci(float(old['limit_at_sep_W'])), 'old eps Eri b limit (W)', 'r49 beamplanet_L.csv')
m('AeEpsBLim', sci(lim_med), 'eps Eri b: limit at the predicted position (W)', 'E54-B')
m('AeEpsBLimLo', sci(ebm['limit_p16_p84_W'][0]), 'lower end of the 68 per cent range over the orbit (W)', 'E54-B')
m('AeEpsBLimHi', sci(ebm['limit_p16_p84_W'][1]), 'upper end (W)', 'E54-B')
m('AeEpsBLimAsNow', sci(lim_asnow), 'eps Eri b limit with the old PA-averaged synthesised response 0.17 (W)', 'E54-B variant')
json.dump(M, open(f'{OUT}/macros_E.json', 'w'), indent=1)
with open(f'{OUT}/survey_numbers_round5440.tex', 'w') as fh:
    fh.write('% GENERATED by review_r54/code/E/e_r54.py -- do not hand-edit (run 5440, prefix \\Ae)\n')
    for k, v in M.items():
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, v['value'], v['meaning']))
print(json.dumps({k: v['value'] for k, v in M.items()}, indent=0))
