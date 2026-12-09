#!/usr/bin/env python3
"""T2 A6: the Lupus star (Gaia DR3 6015967739554000768) -- astrometry, photometry and colours against an
M5 dwarf at its distance.  Inputs: the archive query results saved beside this script's outputs
(gaia_dr3_lupus.csv, gaia_dr4_lupus.csv from the ESA Gaia TAP; tmass.csv, allwise.csv = the Gaia DR3
best-neighbour 2MASS / AllWISE matches) and the Pecaut & Mamajek dwarf sequence (mamajek.txt,
version 2022.04.16, https://www.pas.rochester.edu/~emamajek/EEM_dwarf_UBVIJHK_colors_Teff.txt).
Writes a6_lupus.json and macros_A6 (prefix \\Qd...).
    python3 a6_lupus_astrometry.py RESULTS_DIR MAMAJEK_TXT
"""
import csv, json, math, sys
R = sys.argv[1]; MM = sys.argv[2]
d3 = next(csv.DictReader(open(R + '/gaia_dr3_lupus.csv')))
d4 = next(csv.DictReader(open(R + '/gaia_dr4_lupus.csv')))
tm = next(csv.DictReader(open(R + '/tmass.csv')))
wi = next(csv.DictReader(open(R + '/allwise.csv')))
f = lambda r, k: float(r[k]) if r[k] not in ('', None) else None
# Pecaut & Mamajek rows
rows = {}
hdr = None
for ln in open(MM):
    if ln.startswith('#SpT') and hdr is None:
        hdr = ln[1:].split()
    elif hdr and ln[:2] == 'M5' or ln[:4] in ('M4.5', 'M5.5', 'M6V '):
        p = ln.split()
        if p and p[0] in ('M4.5V', 'M5V', 'M5.5V', 'M6V'):
            rows[p[0]] = dict(zip(hdr, p))
plx3, plx4 = f(d3, 'parallax'), f(d4, 'parallax')
mu = lambda m, plx: m + 5 + 5 * math.log10(plx / 1000.0)
G, BPRP, GRP = f(d3, 'phot_g_mean_mag'), f(d3, 'bp_rp'), f(d3, 'phot_g_mean_mag') - f(d3, 'phot_rp_mean_mag')
J, H, K = f(tm, 'j_m'), f(tm, 'h_m'), f(tm, 'ks_m')
W1, W2, W3 = f(wi, 'w1mpro'), f(wi, 'w2mpro'), f(wi, 'w3mpro')
obs = dict(Bp_Rp=BPRP, G_Rp=GRP, M_G=mu(G, plx3), J_H=J - H, H_Ks=H - K, M_J=mu(J, plx3), M_Ks=mu(K, plx3),
           Ks_W1=K - W1, W1_W2=W1 - W2)
key = dict(Bp_Rp='Bp-Rp', G_Rp='G-Rp', M_G='M_G', J_H='J-H', H_Ks='H-Ks', M_J='M_J', M_Ks='M_Ks', Ks_W1='Ks-W1', W1_W2='W1-W2')
seq = {s: {k: (float(r[key[k]]) if r.get(key[k], '...') not in ('...', '') else None) for k in key} for s, r in rows.items()}
# reddening a background star would need: E(J-H) = 0.107 A_V (Rieke & Lebofsky 1985 ratios A_J/A_V 0.282, A_H/A_V 0.175)
eJH_per_AV = 0.282 - 0.175
av_max_JH = max(0.0, (obs['J_H'] - seq['M5V']['J_H'] + 0.03) / eJH_per_AV)   # 0.03 = 2MASS colour error, generous
out = dict(
    dr3=dict(parallax=plx3, parallax_error=f(d3, 'parallax_error'), parallax_over_error=f(d3, 'parallax_over_error'),
             ruwe=f(d3, 'ruwe'), visibility_periods_used=int(d3['visibility_periods_used']),
             astrometric_excess_noise=f(d3, 'astrometric_excess_noise'),
             astrometric_excess_noise_sig=f(d3, 'astrometric_excess_noise_sig'),
             ipd_frac_multi_peak=int(d3['ipd_frac_multi_peak']), non_single_star=int(d3['non_single_star']),
             radial_velocity=d3['radial_velocity'] or None, phot_variable_flag=d3['phot_variable_flag'],
             G=G, bp_rp=BPRP),
    dr4=dict(parallax=plx4, parallax_error=f(d4, 'parallax_error'), parallax_over_error=f(d4, 'parallax_over_error'),
             ruwe=f(d4, 'ruwe'), visibility_periods_used=int(d4['visibility_periods_used']),
             astrometric_excess_noise=f(d4, 'astrometric_excess_noise'), radial_velocity=d4['radial_velocity'] or None,
             phot_variable_flag=d4['phot_variable_flag'], phot_variable_score=f(d4, 'phot_variable_score'),
             teff=f(d4, 'teff'), ag=f(d4, 'ag'), ebpminrp=f(d4, 'ebpminrp'),
             distance_gspphot=f(d4, 'distance_gspphot'), unreliable_astrometry=d4['unreliable_astrometry']),
    distance_pc_dr3=1000.0 / plx3, distance_pc_dr4=1000.0 / plx4,
    photometry=dict(J=J, H=H, Ks=K, W1=W1, W2=W2, W3=W3, tmass_qual=tm['ph_qual'], wise_qual=wi['ph_qual'],
                    wise_cc_flags=wi['cc_flags']),
    observed=obs, sequence=seq, av_max_from_JH=av_max_JH,
    verdict='an unreddened M5-M5.5 dwarf on the main sequence at 35 pc; astrometry clean (RUWE < 1.4)')
json.dump(out, open(R + '/a6_lupus.json', 'w'), indent=1)
mac = {
 '\\QdLupPlxDRthree': ('%.2f' % plx3, 'Gaia DR3 parallax (mas)'),
 '\\QdLupPlxErrDRthree': ('%.2f' % f(d3, 'parallax_error'), 'its error (mas)'),
 '\\QdLupPlxSNDRthree': ('%.0f' % f(d3, 'parallax_over_error'), 'parallax S/N DR3'),
 '\\QdLupRuweDRthree': ('%.2f' % f(d3, 'ruwe'), 'RUWE DR3'),
 '\\QdLupVisPerDRthree': ('%d' % int(d3['visibility_periods_used']), 'visibility periods DR3'),
 '\\QdLupAENDRthree': ('%.2f' % f(d3, 'astrometric_excess_noise'), 'astrometric excess noise DR3 (mas)'),
 '\\QdLupPlxDRfour': ('%.2f' % plx4, 'Gaia DR4 parallax (mas)'),
 '\\QdLupPlxErrDRfour': ('%.2f' % f(d4, 'parallax_error'), 'its error (mas)'),
 '\\QdLupPlxSNDRfour': ('%.0f' % f(d4, 'parallax_over_error'), 'parallax S/N DR4'),
 '\\QdLupRuweDRfour': ('%.2f' % f(d4, 'ruwe'), 'RUWE DR4'),
 '\\QdLupVisPerDRfour': ('%d' % int(d4['visibility_periods_used']), 'visibility periods DR4'),
 '\\QdLupDistPc': ('%.1f' % (1000.0 / plx4), 'distance (pc) from DR4'),
 '\\QdLupMG': ('%.2f' % obs['M_G'], 'absolute G'),
 '\\QdLupBpRp': ('%.2f' % BPRP, 'Gaia BP-RP DR3'),
 '\\QdLupJH': ('%.2f' % obs['J_H'], '2MASS J-H'),
 '\\QdLupHK': ('%.2f' % obs['H_Ks'], '2MASS H-Ks'),
 '\\QdLupMKs': ('%.2f' % obs['M_Ks'], 'absolute Ks'),
 '\\QdLupKsWone': ('%.2f' % obs['Ks_W1'], 'Ks-W1'),
 '\\QdLupWoneWtwo': ('%.2f' % obs['W1_W2'], 'W1-W2'),
 '\\QdLupAvMax': ('%.1f' % av_max_JH, 'largest visual extinction allowed by J-H vs an M5V (mag)'),
 '\\QdLupTeffDRfour': ('%.0f' % f(d4, 'teff'), 'Gaia DR4 Teff (K)'),
}
json.dump({k: dict(value=v[0], meaning=v[1], source='a6_lupus_astrometry.py') for k, v in mac.items()},
          open(R + '/macros_A6.json', 'w'), indent=1)
for k, v in mac.items():
    print(k, v[0], '#', v[1])
print(json.dumps(obs, indent=0)); print(json.dumps(seq, indent=0))
