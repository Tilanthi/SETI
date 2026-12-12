#!/usr/bin/env python3
"""P2 r42 WP-A5: independent regeneration of one execution block from archive identifiers only (FREEZE §10).

Runs inside the clean environment (/dev/shm/p2/a5: fresh venv, fresh CASA data, private HOME) with code exported
from the chain commit (CODE = git archive of ALMA_Technosignatures_40pc/code [the data deposit's programs] +
r42inputs/P2/code/bin [the lean calibration chain used in round 42]). Inputs: the EB uid and member OUS, the star's
Gaia DR3 source id (astrometry re-queried from the Gaia archive), the windows' frequency ranges, online averaging N,
v_bary/v_sys, row numbers (seeds) from the deposit catalogues, and the frozen full-mask intervals
(sensitivity/injection_mask_intervals.csv). No stored product (spectra, searches, calibrated data) is read.

usage: a5_eb.py JOB.json OUTDIR
Steps: calibrate (lean chain, delivered calibration + record flags) -> per window: extraction at the star + 512
controls (deposit pipeline_signfix/extraction/seti_extract_generic.py) -> search (deposit
pipeline/search/seti_drift_search_generic.py) -> fine windows: spectrum-domain injections with the deposit's
r2_inj.py (record design: 4,000 draws in a system's best window, 1,500 elsewhere, record seeds) and the curve fit of
r2_fit.py -> per-window sensitivity catalogue row.
"""
import csv, glob, json, os, shutil, subprocess, sys, time
JOB = json.load(open(sys.argv[1])); OUT = os.path.abspath(sys.argv[2])
A5 = '/dev/shm/p2/a5'
CODE = A5 + '/code'
DEP = CODE + '/ALMA_Technosignatures_40pc'
PY = A5 + '/venv/bin/python'
BIN = CODE + '/r42inputs/P2/code/bin'
EB = JOB['eb']
TD = A5 + '/work/' + EB
os.makedirs(OUT, exist_ok=True); os.makedirs(TD + '/logs', exist_ok=True)
ENV = dict(PATH='/usr/bin:/bin', HOME=A5 + '/home', CASASITECONFIG=A5 + '/home/.casa/config.py', TMPDIR=A5 + '/tmp',
           OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', PYTHONDONTWRITEBYTECODE='1', MPLCONFIGDIR=A5 + '/tmp/mpl',
           LANG='C.UTF-8')
STATE = OUT + '/a5_state.json'
st = json.load(open(STATE)) if os.path.exists(STATE) else dict(eb=EB, job=JOB, windows={})
T0 = time.time()


def save():
    json.dump(st, open(STATE, 'w'), indent=1, default=float)


def run(cmd, log, env=None, cwd=None):
    e = dict(ENV); e.update(env or {})
    with open(log, 'a') as fh:
        return subprocess.run(['nice', '-n', '5'] + cmd, stdout=fh, stderr=subprocess.STDOUT, env=e, cwd=cwd or TD).returncode


# ---------------------------------------------------------------- 1. star astrometry from the Gaia archive
if 'star' not in st:
    q = ("from astroquery.gaia import Gaia; import json; r = Gaia.launch_job('SELECT ra, dec, pmra, pmdec, parallax, "
         "radial_velocity FROM gaiadr3.gaia_source WHERE source_id = %s').get_results()[0]; "
         "print(json.dumps({k: (None if str(r[k]) == '--' else float(r[k])) for k in r.colnames}))" % JOB['gaia_source_id'])
    o = subprocess.run([PY, '-c', q], capture_output=True, text=True, env=ENV).stdout.strip().splitlines()[-1]
    g = json.loads(o)
    st['star'] = dict(name=JOB['star_name'], ra=g['ra'], dec=g['dec'], pmra=g['pmra'], pmdec=g['pmdec'], plx=g['parallax'],
                      rv=g.get('radial_velocity') or 0.0, gaia_source_id=JOB['gaia_source_id'], source='Gaia DR3 archive query ' + time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime()))
    save()
star = st['star']

# ---------------------------------------------------------------- 2. calibration (lean chain)
if 'calibrate' not in st:
    nu_lo = min(w['nu_lo_GHz'] for w in JOB['windows'])
    env = dict(SETI_ONLY_EB=EB, SETI_MAX_EBS_PER_TARGET='99', SETI_MAX_TARGET_DOWNLOAD_GB='100000',
               SETI_DOWNLOAD_SAFETY_MARGIN_GB='-100000', P2_CONT='1', P2_CHECK='0', P2_NCH='64',
               P2_BATCH_GB=str(JOB.get('batch_gb', 6)), R1_MAX_PEAK_GB=str(JOB.get('cap_GB', 34)),
               P2_FULL_FREQS=','.join('%.4f' % w['nu_lo_GHz'] for w in JOB['windows']), R1_MIRROR=JOB.get('mirror', ''),
               P2_SCRATCH='/dev/shm', R1_FETCH_K='4', REFLAG_LEGACY_FLAGCMD='1',
               R1_STAR_RADEC='%.10f,%.10f' % (star['ra'], star['dec']),
               R1_FIELD_RADIUS_ARCSEC='%.1f' % (1.6 * 1.22 * 299792458.0 / (nu_lo * 1e9) / 7.0 * 206264.806))
    t = time.time()
    rc = run([PY, BIN + '/calibrate_p2.py', TD, JOB['mous'], '4'], TD + '/logs/calibrate.log', env)
    st['calibrate'] = dict(rc=rc, s=round(time.time() - t))
    shutil.copy(TD + '/logs/calibrate.log', OUT + '/calibrate.log')
    save()
    shutil.rmtree(TD + '/work', ignore_errors=True)
    for p in glob.glob(TD + '/products/*_cont.ms'):
        shutil.rmtree(p, ignore_errors=True)
if st['calibrate']['rc'] != 0:
    raise SystemExit('calibration failed')
spws = json.load(open(TD + '/logs/spw_list.json'))['spw_list']

# ---------------------------------------------------------------- 3. extraction + search per window
mask_iv = [(float(r['lo_GHz']), float(r['hi_GHz'])) for r in csv.DictReader(open(DEP + '/sensitivity/injection_mask_intervals.csv'))]
sys.path.insert(0, DEP + '/code/injection_campaign')
for w in JOB['windows']:
    key = w['key']
    W = st['windows'].setdefault(key, {})
    if W.get('done'):
        continue
    e = [x for x in spws if x['freq_lo_GHz'] - 0.02 <= w['nu_lo_GHz'] <= x['freq_hi_GHz'] + 0.02
         and abs(x['chanwidth_Hz'] - w['chan_width_Hz']) / w['chan_width_Hz'] < 0.01]
    if not e:
        W.update(done=True, error='no calibrated spectral window matches'); save(); continue
    e = e[0]
    sfx = '_spw%d' % e['spw']
    WD = TD + '/win' + sfx
    os.makedirs(WD + '/products', exist_ok=True); os.makedirs(WD + '/logs', exist_ok=True)
    link = WD + '/%s%s_link.ms' % (EB, sfx)
    if os.path.lexists(link):
        os.remove(link)
    os.symlink(e['ms'], link)
    env = dict(SETI_MS=link, SETI_SFX=sfx, SETI_STAR_PARALLAX_ERR='0.001', SETI_TARGET_DIR=WD, SETI_PX='1',
               SETI_STAR_NAME=star['name'], SETI_STAR_RA=repr(star['ra']), SETI_STAR_DEC=repr(star['dec']),
               SETI_STAR_PMRA=repr(star['pmra']), SETI_STAR_PMDEC=repr(star['pmdec']),
               SETI_STAR_PARALLAX=repr(star['plx']), SETI_STAR_RV_KMS=repr(star.get('rv') or 0.0),
               PYTHONPATH=DEP + '/code/pipeline/extraction')
    if 'drift_coeff' in w:
        env['SETI_DRIFT_COEFF'] = repr(w['drift_coeff'])
    t = time.time()
    r1 = run([PY, DEP + '/code/pipeline_signfix/extraction/seti_extract_generic.py', EB, '16'], WD + '/logs/extract.log', env, WD)
    r2 = run([PY, DEP + '/code/pipeline/search/seti_drift_search_generic.py', EB, '16'], WD + '/logs/search.log', env, WD) if r1 == 0 else -1
    for p in glob.glob(WD + '/products/*_waterfall.npz'):
        os.remove(p)
    shutil.rmtree(WD + '/work', ignore_errors=True)
    W.update(spw=e['spw'], ms_nchan=e['n_chan'], rc=[r1, r2], s_extract_search=round(time.time() - t))
    stem = WD + '/products/%s%s' % (EB, sfx)
    if r1 or r2:
        W.update(done=True, error='extract/search rc %s %s' % (r1, r2)); save(); continue
    res = json.load(open(stem + '_result.json'))
    W.update(n_int=res['n_int'], n_chan=res['n_chan'], S_min_measured_Jy=res['S_min_measured_Jy'],
             noise_dedrift_median_Jy=res['S_min_measured_Jy'] / 5.0, star_peak_snr=res['star_peak_snr'],
             star_peak_freq_GHz=res['star_peak_freq_GHz'], star_peak_chan=res['star_peak_chan'],
             ctrl_pct_50_90_99_100=res['control_snr_percentiles_50_90_99_100'], pb_atten=res['primary_beam_atten'],
             rms_per_int_mJy=res['rms_per_int_mJy'])
    for f in glob.glob(stem + '_result.json') + glob.glob(stem + '_fieldsel.json'):
        shutil.copy(f, OUT + '/' + os.path.basename(f))
    save()
    # ------------------------------------------------------------ 4. sensitivity (fine windows: injections + curve)
    if w['class'] == 'A':
        cfg = dict(stem=stem, N=w['N'], v_bary_kms=w['v_bary_kms'], v_sys_kms=w['v_sys_kms'], i=w['i'], key=key)
        cj = WD + '/cfg.json'
        json.dump(dict(windows={key: cfg}, mask_intervals=mask_iv), open(cj, 'w'))
        n = 4000 if w['best_window'] else 1500
        npz = WD + '/main_%04d.npz' % w['i']
        t = time.time()
        rc = run([PY, DEP + '/code/injection_campaign/r2_inj.py', 'run', cj, key, str(n), str(40200000 + w['i']), npz,
                  '--profile', 'own', '--fmin', '1.5' if w['N'] == 1 else '0.9', '--fmax', '10', '--mode', 'star'],
                 WD + '/logs/inj.log', dict(PYTHONPATH=DEP + '/code/injection_campaign'), WD)
        W['inj'] = dict(rc=rc, n=n, seed=40200000 + w['i'], s=round(time.time() - t))
        if rc == 0:
            fit_py = ("import sys, json; sys.argv = ['r2_fit', %r, %r, %r]; sys.path.insert(0, %r); import r2_fit; "
                      "r = r2_fit.do_main(%r); print('FIT ' + json.dumps(r, default=float))"
                      % (cj, WD, WD, DEP + '/code/injection_campaign', npz))
            o = subprocess.run([PY, '-c', fit_py], capture_output=True, text=True, env=dict(ENV, PYTHONPATH=DEP + '/code/injection_campaign'), cwd=WD)
            ln = [x for x in o.stdout.splitlines() if x.startswith('FIT ')]
            W['fit'] = json.loads(ln[-1][4:]) if ln else dict(error=o.stderr[-800:])
            shutil.copy(npz, OUT + '/' + os.path.basename(npz))
    W['done'] = True
    save()
    for p in glob.glob(stem + '_srcspec.npz'):
        shutil.copy(p, OUT + '/') if os.path.getsize(p) < 60e6 else None
st['seconds_total'] = st.get('seconds_total', 0) + round(time.time() - T0)
save()
print('A5 done', EB)
