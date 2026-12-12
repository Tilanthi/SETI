#!/usr/bin/env python3
"""P2 r42: one execution block for WP-A1 (calibrate_p2.py -> p2_selfcal.py). usage: p2_eb.py <job.json>
job: eb, mous, system, gaia{...}, nu_lo, nu_hi, [full_freqs], [batch_gb], [np], [mirror], [keep_full]
Results: /data/paper_build/r42/p2/results/a1/<EB>.json (+ logs). Scratch: /dev/shm/p2/eb/<EB> (removed at the end
unless keep_full)."""
import glob, json, os, shutil, subprocess, sys, time
P2 = '/data/paper_build/r42/p2'
PY = '/data/paper_build/r42/venv_casa/bin/python'
BIN = P2 + '/code/bin'
job = json.load(open(sys.argv[1]))
EB = job['eb']
TD = '/dev/shm/p2/eb/' + EB
RES = P2 + '/results/a1'
os.makedirs(TD + '/logs', exist_ok=True); os.makedirs(RES + '/logs', exist_ok=True)
json.dump(job, open(TD + '/logs/job.json', 'w'), indent=1)
env = dict(os.environ)
env.update(HOME=P2 + '/home', CASASITECONFIG=P2 + '/home/.casa/config.py', TMPDIR='/dev/shm/p2/tmp', PYTHONDONTWRITEBYTECODE='1',
           OMP_NUM_THREADS=str(job.get('omp', 4)), OPENBLAS_NUM_THREADS='1', MPLCONFIGDIR='/dev/shm/p2/tmp/mpl',
           PATH=P2 + '/code/shim:' + os.environ.get('PATH', ''), REFLAG_LEGACY_FLAGCMD='1', R1_FETCH_K='4',
           SETI_ONLY_EB=EB, SETI_MAX_EBS_PER_TARGET='99', SETI_MAX_TARGET_DOWNLOAD_GB='100000',
           SETI_DOWNLOAD_SAFETY_MARGIN_GB='-100000', P2_CONT='1', P2_CHECK='1', P2_NCH=str(job.get('nch', 128)),
           P2_BATCH_GB=str(job.get('batch_gb', 8)), R1_MAX_PEAK_GB=str(job.get('cap_GB', 16)),
           P2_FULL_FREQS=','.join('%.4f' % f for f in job.get('full_freqs', [])), R1_MIRROR=job.get('mirror', ''),
           P2_SCRATCH='/dev/shm')
os.makedirs('/dev/shm/p2/tmp/mpl', exist_ok=True)
g = job.get('gaia') or {}
if g.get('ra') is not None:
    env['R1_STAR_RADEC'] = '%.10f,%.10f' % (g['ra'], g['dec'])
    nu = job.get('nu_lo') or 84.0
    env['R1_FIELD_RADIUS_ARCSEC'] = '%.1f' % (1.6 * 1.22 * 299792458.0 / (min(nu, 84.0 if False else nu) * 1e9) / 7.0 * 206264.806)
T0 = time.time()
st = dict(eb=EB, start=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))
if not os.path.exists(TD + '/logs/cont_list.json'):
    with open(TD + '/logs/calibrate_p2.log', 'a') as fh:
        rc = subprocess.run(['nice', '-n', '5', PY, BIN + '/calibrate_p2.py', TD, job['mous'], str(job.get('np', 4))],
                            stdout=fh, stderr=subprocess.STDOUT, env=env, cwd=TD).returncode
    st['calibrate_rc'] = rc; st['calibrate_s'] = round(time.time() - T0)
else:
    st['calibrate_rc'] = 0
for p in glob.glob(TD + '/raw/*.tar'):
    os.remove(p)
if os.path.exists(TD + '/logs/cont_list.json'):
    t1 = time.time()
    with open(TD + '/logs/selfcal.log', 'a') as fh:
        rc2 = subprocess.run(['nice', '-n', '5', PY, BIN + '/p2_selfcal.py', TD, TD + '/logs/job.json', RES + '/%s.json' % EB],
                             stdout=fh, stderr=subprocess.STDOUT, env=env, cwd=TD).returncode
    st['selfcal_rc'] = rc2; st['selfcal_s'] = round(time.time() - t1)
else:
    st['status'] = 'TOO_LARGE' if os.path.exists(TD + '/logs/TOO_LARGE.json') else 'CALFAIL'
    try:
        cs = json.load(open(TD + '/logs/calibrate_status.json'))
        st['errors'] = cs.get('errors')
    except Exception:  # noqa
        pass
for f in glob.glob(TD + '/casa-*.log'):
    os.system('tail -c 300000 %s > %s/logs/%s__%s' % (f, RES, EB, os.path.basename(f)))
for f in glob.glob(TD + '/logs/*'):
    if os.path.isfile(f):
        shutil.copy(f, RES + '/logs/%s__%s' % (EB, os.path.basename(f)))
st['seconds'] = round(time.time() - T0)
json.dump(st, open(RES + '/logs/%s__status.json' % EB, 'w'), indent=1)
if st.get('selfcal_rc', 0) != 0:
    st['status'] = 'SELFCAL_ERROR (scratch kept for debugging)'
    json.dump(st, open(RES + '/logs/%s__status.json' % EB, 'w'), indent=1)
elif not job.get('keep_full'):
    shutil.rmtree(TD, ignore_errors=True)
else:
    for p in [TD + '/work', TD + '/raw', TD + '/sc'] + glob.glob(TD + '/products/*_cont.ms') + glob.glob(TD + '/products/*_chk.ms'):
        shutil.rmtree(p, ignore_errors=True)
print(json.dumps(st))
