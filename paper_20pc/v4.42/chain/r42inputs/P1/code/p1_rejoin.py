#!/usr/bin/env python3
"""P1 r42: re-run the join + search of a segmented EB from its kept segment parts (no refetch).
   p1_rejoin.py TDIR   (uses logs/job_p1.json and logs/spw_list.json; same env/commands as p1_run_eb.py)"""
import json, os, sys, glob, subprocess
TDIR = sys.argv[1]
BIN = os.path.dirname(os.path.abspath(__file__))
R1 = os.environ.get('P1_ROOT', '/data/work/astra-pa/SETI/r42/P1')
PY = os.environ.get('P1_PY', '/data/work/astra-pa/SETI/r39/T5/casavenv/bin/python')
job = json.load(open(TDIR + '/logs/job_p1.json'))
spws = json.load(open(TDIR + '/logs/spw_list.json'))['spw_list']
stars = job.get('stars') or [job['star']]
env0 = dict(os.environ, HOME=R1 + '/home', CASASITECONFIG=R1 + '/home/.casa/config.py', OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1')
if job.get('drift_coeff'):
    env0['SETI_DRIFT_COEFF'] = str(job['drift_coeff'])
rc_all = 0
for e in spws:
    if not e.get('segmented'):
        continue
    sid = e['spw']
    for k, s in enumerate(stars):
        SD = TDIR if k == 0 else '%s/star%d' % (TDIR, k)
        tag = '%s_spw%d%s' % (e['eb'], sid, '' if k == 0 else '_star%d' % k)
        pdir = '%s/segparts/%s' % (TDIR, tag)
        parts = sorted(glob.glob(pdir + '/r*.npz'))
        env = dict(env0, SETI_SFX='_spw%d' % sid, SETI_STAR_PARALLAX_ERR='0.001', SETI_TARGET_DIR=SD, T7_SIGN='1',
                   SETI_PX='1' if s.get('px_on', True) else '0', SETI_STAR_NAME=s['name'], SETI_STAR_RA=repr(s['ra']),
                   SETI_STAR_DEC=repr(s['dec']), SETI_STAR_PMRA=repr(s['pmra']), SETI_STAR_PMDEC=repr(s['pmdec']),
                   SETI_STAR_PARALLAX=repr(s['plx']), SETI_STAR_RV_KMS=repr(s.get('rv', 0.0)))
        with open('%s/logs/extract_spw%d.log' % (SD, sid), 'a') as fh:
            rc1 = subprocess.run(['nice', '-n', '10', PY, BIN + '/p1_extract_seg.py', 'join', e['eb'], pdir + '/geom.json'] + parts,
                                 stdout=fh, stderr=subprocess.STDOUT, env=env, cwd=TDIR).returncode
        with open('%s/logs/search_spw%d.log' % (SD, sid), 'a') as fh:
            rc2 = subprocess.run(['nice', '-n', '10', PY, BIN + '/seti_drift_search_generic.py', e['eb'], str(job.get('np', 4))],
                                 stdout=fh, stderr=subprocess.STDOUT, env=env, cwd=TDIR).returncode if rc1 == 0 else -1
        print(tag, rc1, rc2, flush=True)
        rc_all |= (rc1 != 0) | (rc2 != 0)
sys.exit(rc_all)
