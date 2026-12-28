"""r57-G generator (\\Zg, run 5760). Pre-registered: rules_r57.md G block (2026-12-28T09:09Z).
Items: G16 (CL-R3.5), NORV (CL-R3.6), BL wording check (CL-R3.4), LIT (Czekala et al. 2021 parameters -> czekala2021_params.md, hand-written).
Inputs (all read-only): results/G/gaia/gaia_dr3_40pc_poe5_all.csv (one Gaia DR3 TAP query, code/G/g_tap_r57.py);
record chain r56build/i56/chain (t4_clean_r39.json, r36inputs/anycell_r36.json, unmask_r26.py functions, maskframe_v411.py,
r26/r27 velocity records); r53 Z bl_Z.json; r54 Z bl_gain_Z.csv.
Run: <work>/SETI/r43build/venv/bin/python -I -B code/G/g_r57.py   (-B: never write .pyc into the record chain)
"""
import csv, json, math, os, sys, statistics as st

R = '<work>/SETI'
OUT = R + '/review_r57/results/G'
CH = R + '/r56build/i56/chain'
M, FAIL = {}, []


def m(k, v, meaning, source):
    assert k.startswith('Zg') and k.isalpha(), k
    M[k] = dict(value=str(v), meaning=meaning, source=source)


def ck(name, cond, detail=''):
    print('  %-4s %s %s' % ('PASS' if cond else 'FAIL', name, detail))
    if not cond:
        FAIL.append(name)


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


J = {}
# ------------------------------------------------------------------ G16
rows = list(csv.DictReader(open(OUT + '/gaia/gaia_dr3_40pc_poe5_all.csv')))
meta = open(OUT + '/gaia/gaia_dr3_40pc_poe5_all.csv.meta').read().split('\n')[0]


def kind(r):
    g, c, p = f(r['phot_g_mean_mag']), f(r['bp_rp']), f(r['parallax'])
    if g is None:
        return 'no G'
    if c is None:
        return 'no colour'
    MG = g + 5 * math.log10(p / 100.0)
    if MG >= 3.3 * c + 8.5:
        return 'white-dwarf-like'
    if c >= 3.0 or MG >= 13.0:
        return 'late M / L'
    return 'other'


bright = [r for r in rows if f(r['phot_g_mean_mag']) is not None and f(r['phot_g_mean_mag']) < 16]
faint = [r for r in rows if r not in bright] if False else [r for r in rows if not (f(r['phot_g_mean_mag']) is not None and f(r['phot_g_mean_mag']) < 16)]
good = lambda r: f(r['parallax_over_error']) >= 10 and f(r['ruwe']) is not None and f(r['ruwe']) < 1.4
from collections import Counter
kf = Counter(kind(r) for r in faint)
kfg = Counter(kind(r) for r in faint if good(r))
kb = Counter(kind(r) for r in bright)
ck('G16 census reproduces the record 17,566 (G<16, plx>=25, poe>=5)', len(bright) == 17566, str(len(bright)))
J['g16'] = dict(query=meta, n_all=len(rows), n_bright=len(bright), n_faint=len(faint), kinds_faint=dict(kf),
                n_faint_good=sum(1 for r in faint if good(r)), kinds_faint_good=dict(kfg), kinds_bright=dict(kb),
                faint_G_median=st.median(f(r['phot_g_mean_mag']) for r in faint if f(r['phot_g_mean_mag']) is not None),
                rule_kinds='M_G >= 3.3(BP-RP)+8.5 white-dwarf-like; else BP-RP>=3 or M_G>=13 late M/L; good = poe>=10 & RUWE<1.4 (POSTHOC quality view)',
                record_reason=['<work>/SETI/get_nearby_gaia.py l.4-5: "reasonably bright (G<16 for usable SNR at ALMA-relevant follow-up)"',
                               'r52 selfunc_dedup_n52.py l.76-77: "the G < 16 limit of the Gaia extract (gaia_nearby50pc.ecsv was queried with phot_g_mean_mag < 16 ...)"',
                               'r39 T6 t6_query_summary.py l.27: sample rule "parallax >= 25 mas, parallax/error >= 5, G < 16 (17,566)"'],
                obrien2024_wd_40pc=1076)
m('ZgGLim', 16, 'G magnitude limit of the Gaia DR3 work list', 'record get_nearby_gaia.py')
m('ZgNCensus', '{:,}'.format(len(bright)), 'Gaia DR3 sources within 40 pc (parallax to 20 per cent) brighter than G = 16', 'Gaia TAP 2026-12-28 = record')
m('ZgNFaint', '{:,}'.format(int(round(len(faint), -2))), 'same cuts, G >= 16 or no G (rounded to 100)', 'Gaia TAP 2026-12-28')
m('ZgNFaintExact', len(faint), 'same, exact', 'Gaia TAP 2026-12-28')
m('ZgNFaintGood', '{:,}'.format(int(round(J['g16']['n_faint_good'], -2))), 'of them with parallax to 10 per cent and RUWE < 1.4 (rounded)', 'POSTHOC quality view')
m('ZgNFaintWDGood', '{:,}'.format(int(round(kfg['white-dwarf-like'], -2))), 'of the good ones, white-dwarf-like by colour (rounded)', 'colour rule')
m('ZgNFaintLateGood', '{:,}'.format(int(round(kfg['late M / L'], -2))), 'of the good ones, late M / L dwarfs by colour (rounded)', 'colour rule')
m('ZgNWDFortyPc', '1,076', "white dwarfs within 40 pc (O'Brien et al. 2024)", 'MNRAS 527, 8687 abstract')

# ------------------------------------------------------------------ NORV
T4 = json.load(open(CH + '/t4_clean_r39.json'))['windows']
stars = sorted({r['star'] for r in T4})
vs = {}
for r in T4:
    vs.setdefault(r['star'], set()).add(r.get('v_sys_kms'))
AC = json.load(open(CH + '/r36inputs/anycell_r36.json'))['windows']
UN = json.load(open(CH + '/unmask_r26.json'))['windows']
norv = []
for s in stars:
    v = vs[s]
    srcs = {u['v_sys_source'] for u in UN if u['star'] == s}
    if None in v or any(x and x.startswith('none') for x in srcs):
        norv.append(s)
ck('NORV record stars without a catalogued velocity = 3', len(norv) == 3, str(norv))
sys.path.insert(0, CH)
_cwd = os.getcwd(); os.chdir(CH)
sys.argv = ['g']
import maskframe_v411 as mf  # noqa
import unmask_r26 as um  # noqa
os.chdir(_cwd)
TRANS = {k: v[0] for k, v in mf.TRANS.items()}
UNION = um.masked_union(TRANS.values(), um.HALF)
C = mf.C_KMS
ck('mask half-width 50 km/s', abs(um.HALF - 50.0) < 1e-9, str(um.HALF))
adopted = {}
for s in norv:
    a = {x.get('v_sys') for x in AC if x['star'] == s}
    t = {x for x in vs[s] if x is not None}
    adopted[s] = sorted(a | t)
ck('NORV adopted velocity 0 km/s (barycentric) for all three', all(adopted[s] == [0.0] for s in norv), str(adopted))
# envelope of the unmasked fraction of each fine (Class A) window over v_sys in [-50, +50] km/s (record U1b method)
env = []
for u in UN:
    if u['star'] in norv and u['search_class'] == 'A':
        vb = u['v_bary_kms']
        fr = []
        for tv in range(-50, 51):
            fac = (1 - vb / C) * (1 + tv / C)
            n, mk = um.unmasked_channels(u['nu_lo_GHz'], u['nu_hi_GHz'], u['chan_width_Hz'], fac, UNION)
            fr.append((n - mk) / n)
        env.append(dict(star=u['star'], eb=u['eb'], lo=round(u['nu_lo_GHz'], 3), rec=u['unmasked_fraction'], mn=min(fr), mx=max(fr)))
spread = max(e['mx'] - e['mn'] for e in env)
J['norv_env'] = env
# Lupus cloud line: vLSR +3.8 km/s (Table 2) -> barycentric (LSRK: 20 km/s toward RA 18h03m50.29s, Dec +30d00m16.8s J2000)
def lsrk_corr(ra, dec):
    ra0, de0 = math.radians(270.959542), math.radians(30.004667)
    a, d = math.radians(ra), math.radians(dec)
    cosang = math.sin(d) * math.sin(de0) + math.cos(d) * math.cos(de0) * math.cos(a - ra0)
    return 20.0 * cosang   # v_LSRK = v_bary + this
lup = [s for s in norv if 'J1537' in s][0]
cl_lsr = 3.8
cl_bary = cl_lsr - lsrk_corr(234.262551, -33.324645)
J['lupus'] = dict(star=lup, cloud_vlsr=cl_lsr, lsrk_corr=lsrk_corr(234.262551, -33.324645), cloud_vbary=cl_bary)
ck('Lupus cloud line inside its +-50 km/s band at the adopted 0 km/s', abs(cl_bary) < 50, '%.1f km/s' % cl_bary)
# Gaia identities (record r27 astrometry) and colours
G = {r['source_id']: r for r in rows}
ids = {lup: '6015967739554000768', 'PM J03433+1958': '63126196662620416', 'Wolf 219': '44901791432527232'}
for s, i in ids.items():
    r = G[i]
    J.setdefault('norv_gaia', {})[s] = dict(gaia=i, G=f(r['phot_g_mean_mag']), bp_rp=f(r['bp_rp']), plx=f(r['parallax']),
                                           MG=f(r['phot_g_mean_mag']) + 5 * math.log10(f(r['parallax']) / 100), kind=kind(r),
                                           gaia_rv=r['radial_velocity'] or None)
ck('NORV: none has a Gaia DR3 radial velocity', all(J['norv_gaia'][s]['gaia_rv'] is None for s in ids))
rvs = [abs(f(r['radial_velocity'])) for r in bright if f(r['radial_velocity']) is not None]
J['rv_context'] = dict(n_rv=len(rvs), frac_le50=sum(1 for x in rvs if x <= 50) / len(rvs))
m('ZgNNoRV', len(norv), 'stars in the sample without a catalogued radial velocity', 'record t4_clean_r39 / unmask_r26 / vsys_r27')
m('ZgNNoRVWord', 'three', 'same, word', '')
m('ZgNNoRVWordCap', 'Three', 'same, word, sentence start', '')
m('ZgNoRVVel', 0, 'velocity adopted for them (km/s, barycentric)', 'record maskframe_v411 ZERO_VSYS_LABEL; anycell_r36 v_sys 0')
m('ZgNoRVNWD', 2, 'of them white dwarfs (Wolf 219, LSPM J0343+1958)', 'record vsys_r27 supersede note; Gaia colours')
m('ZgLupCloudBary', '%.0f' % cl_bary, 'Lupus cloud line velocity in the frame adopted for the Lupus star (km/s)', 'Table 2 vLSR +3.8 minus LSRK correction')
m('ZgNoRVFracSpread', '%.3f' % spread, 'largest change of a fine window unmasked fraction over -50..+50 km/s', 'record unmask_r26 functions')
m('ZgLupCloudOff', '%.0f' % abs(cl_bary), 'distance of the Lupus cloud line from the centre of its line band (km/s)', 'same')
m('ZgNoRVFracSpreadPct', '%.1f' % (100 * spread), 'same spread in per cent of the channels', 'same')
m('ZgRVFracLeFifty', '%.0f' % (100 * J['rv_context']['frac_le50']), 'per cent of 40 pc Gaia stars (G<16) with |RV| <= 50 km/s', 'Gaia DR3')

# ------------------------------------------------------------------ BL
bz = json.load(open(R + '/review_r53/results/Z/bl_Z.json'))
sq = {r['system']: r['sqrt_chan'] for r in bz['rows']}
pf = {r['system']: r['peak_frac'] for r in bz['rows']}
bg = list(csv.DictReader(open(R + '/review_r54/results/Z/bl_gain_Z.csv')))
ratio = {r['system']: float(r['ratio_bl_offset_avg']) for r in bg}
ck('BL 19 stars in both record files', set(sq) == set(ratio) and len(ratio) == 19)
med_ratio = st.median(ratio.values()); med_sq = st.median(sq.values())
rest_med = med_ratio / med_sq
rest_ps = st.median(ratio[s] / sq[s] for s in ratio)
J['bl'] = dict(median_ratio=med_ratio, median_sqrt_chan=med_sq, rest_of_medians=rest_med, rest_perstar_median=rest_ps,
               rest_perstar_range=[min(ratio[s] / sq[s] for s in ratio), max(ratio[s] / sq[s] for s in ratio)],
               peak_frac_median=st.median(pf.values()))
ck('BL 2,300 reproduced', int(round(med_ratio, -2)) == 2300, '%.0f' % med_ratio)
ck('BL 420 reproduced', int(round(med_sq, -1)) == 420, '%.1f' % med_sq)
ck('BL rest ~5.5', abs(rest_med - 5.5) < 0.1, 'ratio of medians %.2f; per-star median %.2f' % (rest_med, rest_ps))
m('ZgBlRest', '%.1f' % rest_med, 'median EIRP ratio over the median square-root channel factor', 'r54 bl_gain_Z + r53 bl_Z')
m('ZgBlRestStarMed', '%.1f' % rest_ps, 'same, median of per-star ratios', 'same')

json.dump(J, open(OUT + '/g57.json', 'w'), indent=1, default=str)
json.dump(M, open(OUT + '/macros_G.json', 'w'), indent=1, ensure_ascii=False)
with open(OUT + '/survey_numbers_round5760.tex', 'w') as fh:
    fh.write('%% GENERATED by review_r57/code/G/g_r57.py (run 5760) -- do not hand-edit\n')
    for k, v in M.items():
        fh.write('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%% %s\n' % (k, k, v['value'], v['meaning']))
print(json.dumps({k: J[k] for k in ('g16', 'lupus', 'norv_gaia', 'rv_context', 'bl')}, indent=1, default=str))
print('env', [(e['star'][:12], e['lo'], e['rec'], round(e['mn'], 4), round(e['mx'], 4)) for e in env])
print('%d FAIL' % len(FAIL), FAIL)
