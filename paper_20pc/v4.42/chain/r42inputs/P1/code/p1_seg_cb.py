#!/usr/bin/env python3
"""P1 r42: segment callback, called by calibrate_lean.py (SEGMENTED mode) after each time segment has been calibrated
and transformed into per-window MSs:  p1_seg_cb.py TDIR SEG_JSON.
For every window MS of the segment and every star of the job, run p1_extract_seg.py part (geometry fixed by the first
segment, then reused).  Parts: TDIR/segparts/<EB>_spw<i>[_star<k>]/<seg>.npz.  Exit != 0 on any failure."""
import json
import os
import subprocess
import sys

TDIR, SEGJ = sys.argv[1], sys.argv[2]
job = json.load(open(TDIR + '/logs/job_p1.json'))
seg = json.load(open(SEGJ))
EB = job['eb']
NP = str(job.get('np', 4))
BIN = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
stars = job.get('stars') or [job['star']]
rc_all = 0
for i, ms in sorted(seg['parts'].items(), key=lambda kv: int(kv[0])):
    for k, s in enumerate(stars):
        SD = TDIR if k == 0 else '%s/star%d' % (TDIR, k)
        os.makedirs(SD + '/products', exist_ok=True)
        tag = '%s_spw%s%s' % (EB, i, '' if k == 0 else '_star%d' % k)
        pdir = '%s/segparts/%s' % (TDIR, tag)
        os.makedirs(pdir, exist_ok=True)
        env = dict(os.environ, SETI_MS=ms, SETI_SFX='_spw%s' % i, SETI_STAR_PARALLAX_ERR='0.001', SETI_TARGET_DIR=SD,
                   T7_SIGN='1', SETI_PX='1' if s.get('px_on', True) else '0', SETI_STAR_NAME=s['name'],
                   SETI_STAR_RA=repr(s['ra']), SETI_STAR_DEC=repr(s['dec']), SETI_STAR_PMRA=repr(s['pmra']),
                   SETI_STAR_PMDEC=repr(s['pmdec']), SETI_STAR_PARALLAX=repr(s['plx']),
                   SETI_STAR_RV_KMS=repr(s.get('rv', 0.0)), P1_SEG_META=TDIR + '/logs/seg_meta.json')
        out = '%s/%s.npz' % (pdir, seg['seg'])
        with open('%s/logs/segextract_%s.log' % (TDIR, tag), 'a') as fh:
            rc = subprocess.run(['nice', '-n', '10', PY, BIN + '/p1_extract_seg.py', 'part', EB, NP, seg['seg'],
                                 pdir + '/geom.json', out], stdout=fh, stderr=subprocess.STDOUT, env=env).returncode
        print('segment %s spw%s star%d rc %d' % (seg['seg'], i, k, rc), flush=True)
        rc_all |= rc
        if rc == 0:
            json.dump(seg, open(out + '.seg.json', 'w'))
sys.exit(1 if rc_all else 0)
