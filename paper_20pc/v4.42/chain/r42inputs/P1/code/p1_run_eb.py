#!/usr/bin/env python3
"""R1 r40: process ONE execution block from a job JSON (called by the lane manager).

job = {eb, mous, label, mode: 'star'|'pc', np, batch_gb, spw_freqs [GHz], mirror,
       star: {name, ra, dec, pmra, pmdec, plx, rv, px_on}   (mode 'star'; Gaia DR3 + apparent position),
       rec_dir (stored products of the record, for the repro pass), repro: bool, pc: bool (phase-centre read)}

Chain: calibrate_lean.py (selective fetch + lazy import + record flag replay + calapply on the fly, per-spw MS)
       [legacy scriptForCalibration deliveries: the record path inside calibrate_lean.py + select_finest_spw.py]
  -> per spw:  corrected pass  seti_extract_t7.py (T7_SIGN=+1, true star) + seti_drift_search_generic.py
               repro pass      (T7_SIGN=-1 at the record product's own position, pm 0, SETI_PX=0) -> repro/products
               pc pass         pc_window.py (pseudo-star at the phase centre)                       -> pc/<spw>.json
  -> MS and waterfalls removed; products kept (srcspec, search, result json).
P1 r42 COPY (WP-A3): paths -> r42/P1 (P1_ROOT env overrides, so the same file runs on astra-climate); the job JSON
is saved as logs/job_p1.json; SEGMENTED windows (calibrate_lean P1_SEGMENT) are joined by p1_extract_seg.py and then
searched; the read position is the star's APPARENT position (freeze r42 Sec. 8) -- the continuum position fit is run
and recorded as a diagnostic only (job 'posfit_apply' False); TRAPPIST-1 drift coefficient from targets/drift_coeffs.json.
"""
import glob
import json
import os
import shutil
import subprocess
import sys
import time

R1 = os.environ.get('P1_ROOT', '/data/work/astra-pa/SETI/r42/P1')
PY = os.environ.get('P1_PY', '/data/work/astra-pa/SETI/r39/T5/casavenv/bin/python')
BIN = R1 + '/bin'
job = json.load(open(sys.argv[1]))
EB, MOUS, LAB = job['eb'], job['mous'], job['label']
NP = int(job.get('np', 8))
TDIR = '%s/targets/%s_%s' % (R1, LAB, EB)
for d in ('logs', 'products', 'work', 'raw', 'repro/products', 'repro/logs', 'pc'):
    os.makedirs('%s/%s' % (TDIR, d), exist_ok=True)
LOG = open('%s/logs/r1_run.log' % TDIR, 'a')
T0 = time.time()
summ_path = '%s/logs/r1_block.json' % TDIR
summ = json.load(open(summ_path)) if os.path.exists(summ_path) else dict(job=job, steps={})
json.dump(job, open(TDIR + '/logs/job_p1.json', 'w'), indent=1)


def log(*a):
    LOG.write('[%s %6.0fs] %s\n' % (time.strftime('%H:%M:%SZ', time.gmtime()), time.time() - T0, ' '.join(map(str, a))))
    LOG.flush()


def save():
    json.dump(summ, open(summ_path, 'w'), indent=1)


BASEENV = dict(os.environ)
BASEENV.update(HOME=R1 + '/home', CASASITECONFIG=R1 + '/home/.casa/config.py', PYTHONDONTWRITEBYTECODE='1',
               TMPDIR=R1 + '/tmp', OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MPLCONFIGDIR=R1 + '/tmp/mpl',
               PATH=os.environ.get('P1_SHIM', '/data/work/astra-pa/SETI/r39/T5/shim') + ':' + os.environ.get('PATH', ''), REFLAG_LEGACY_FLAGCMD='1',
               R1_FETCH_K=str(job.get('fetch_k', 2)), P1_SEGMENT=str(job.get('segment', 'auto')),
               P1_SEGMENT_CB=BIN + '/p1_seg_cb.py', P1_WF_GB=str(job.get('wf_GB', 2)),
               P1_LEGACY_LEAN=str(int(job.get('legacy_lean', 1))))
if job.get('seg_batch_GB'):
    BASEENV['P1_SEG_BATCH_GB'] = str(job['seg_batch_GB'])
if job.get('drift_coeff'):
    BASEENV['SETI_DRIFT_COEFF'] = str(job['drift_coeff'])


def run(cmd, logf, env=None, cwd=TDIR):
    e = dict(BASEENV)
    e.update(env or {})
    with open(logf, 'a') as fh:
        r = subprocess.run(['nice', '-n', '10'] + cmd, stdout=fh, stderr=subprocess.STDOUT, env=e, cwd=cwd)
    return r.returncode


log('=== START', EB, MOUS, LAB, job.get('mode'))
# ------------------------------------------------------------------ calibration (one pass per spw group)
def calibrate(gi, freqs, defer):
    flag = TDIR + '/logs/CAL_DONE' + ('' if gi is None else '_g%d' % gi)
    if os.path.exists(flag):
        # after a crash/restart the calibrated data may be gone: recalibrate unless every pending spw MS (or the lazy
        # state for deferred spws) is still there
        try:
            sl = json.load(open(TDIR + '/logs/spw_list.json'))['spw_list']
            ok = all((os.path.exists(e['ms'] + '/table.dat') or
                      (e.get('deferred') and os.path.exists(json.load(open(TDIR + '/logs/lazy_state.json'))['ms'])))
                     or summ.get('spw', {}).get('spw%d' % e['spw'], {}).get('done') for e in sl)
        except Exception:  # noqa
            ok = False
        if ok:
            return True
        log('calibrated data missing after a restart: recalibrating')
        os.remove(flag)
    t = time.time()
    if gi is not None and gi > 0:
        # a later group: fresh calibration pass (the BDFs are fetched again; peak disk = one group)
        for p in [TDIR + '/work', TDIR + '/raw', TDIR + '/logs/spw_list.json', TDIR + '/logs/lazy_state.json']:
            shutil.rmtree(p, ignore_errors=True) if os.path.isdir(p) else (os.remove(p) if os.path.lexists(p) else None)
    env = dict(SETI_ONLY_EB=EB, SETI_MAX_EBS_PER_TARGET='99', SETI_MAX_TARGET_DOWNLOAD_GB='100000',
               SETI_DOWNLOAD_SAFETY_MARGIN_GB='-100000', R1_BATCH_GB=str(job.get('batch_gb', 1e6)),
               R1_SPW_FREQS=','.join('%.4f' % f for f in freqs), R1_MIRROR=job.get('mirror', ''),
               R1_DEFER_TRANSFORM='1' if defer else '0', R1_MAX_PEAK_GB=str(float(job.get('cap_GB', 60)) - 3))
    if job.get('mode') == 'star' and job.get('star'):
        # keep only target fields whose pointing is within 1.6 primary-beam FWHM (7 m dish, lowest window frequency)
        # of the star: a superset of the extractor's own field selection (response >= 0.05)
        numin = min(job.get('spw_freqs') or [84.0])
        env['R1_STAR_RADEC'] = '%.10f,%.10f' % (job['star']['ra'], job['star']['dec'])
        env['R1_FIELD_RADIUS_ARCSEC'] = '%.1f' % (1.6 * 1.22 * 299792458.0 / (numin * 1e9) / 7.0 * 206264.806)
    rc = run([PY, BIN + '/calibrate_lean.py', TDIR, MOUS, str(NP)], TDIR + '/logs/calibrate_lean.log', env)
    summ['steps']['calibrate' + ('' if gi is None else '_g%d' % gi)] = dict(rc=rc, s=round(time.time() - t))
    if rc != 0:
        st_ = 'TOO_LARGE' if os.path.exists(TDIR + '/logs/TOO_LARGE.json') else 'CALFAIL'
        log(st_, 'rc', rc)
        open(TDIR + '/logs/STATUS', 'w').write(st_ + '\n')
        summ['status'] = st_; save()
        shutil.rmtree(TDIR + '/work', ignore_errors=True); shutil.rmtree(TDIR + '/raw', ignore_errors=True)
        sys.exit(2)
    if not os.path.exists(TDIR + '/logs/spw_list.json'):
        # legacy path: record select_finest_spw on the calibrated target MS
        rc = run([PY, BIN + '/select_finest_spw.py', TDIR], TDIR + '/logs/spw_select.log')
        summ['steps']['select'] = dict(rc=rc)
        if rc != 0:
            open(TDIR + '/logs/STATUS', 'w').write('SELFAIL\n'); summ['status'] = 'SELFAIL'; save(); sys.exit(3)
        for p in glob.glob(TDIR + '/products/*_target.ms*'):
            shutil.rmtree(p, ignore_errors=True)
    shutil.rmtree(TDIR + '/raw', ignore_errors=True)
    open(flag, 'w').write('ok\n')
    save()
    log('calibrated', gi, '; du', subprocess.run(['du', '-sh', TDIR], capture_output=True, text=True).stdout.split()[0])
    return True


def ensure_ms(e):
    """deferred mode: make this spw's MS from the kept lazy MS just before it is read"""
    if e.get('deferred') and not os.path.exists(e['ms'] + '/table.dat'):
        rc = run([PY, BIN + '/r1_transform.py', TDIR + '/logs/lazy_state.json', str(e['spw']), e['ms']],
                 TDIR + '/logs/transform.log')
        return rc == 0
    return os.path.exists(e['ms'] + '/table.dat')


def drop_ms(e):
    for p in (e['ms'], e['ms'] + '.flagversions'):
        shutil.rmtree(p, ignore_errors=True)


groups = job.get('groups') or [None]
defer = (job.get('groups') is None) and float(job.get('batch_gb', 1e6)) > 1e5 and job.get('defer', True)
for gi, gfreqs in enumerate(groups):
  gkey = 'g%d' % gi
  if summ.get('groups_done', {}).get(gkey):
      continue
  calibrate(None if gfreqs is None else gi, gfreqs if gfreqs is not None else job.get('spw_freqs', []), defer)
  spws = json.load(open(TDIR + '/logs/spw_list.json'))['spw_list']
  want = job.get('spw_freqs') or []
  summ.setdefault('spw', {})
  # ------------------------------------------------------------------ position / frame check (T5 method, Gaia star)
  stars = job.get('stars') or ([job['star']] if job.get('star') else [])
  seg_mode = any(e.get('segmented') for e in spws)
  if seg_mode and 'posfit' not in summ:
      summ['posfit'] = dict(read='apparent', note='continuum position fit not run (segmented block)'); save()
  if job.get('mode') == 'star' and job.get('posfit', True) and 'posfit' not in summ:
      pf = '%s/products/%s_posfit.json' % (TDIR, EB)
      # continuum position fit: the spws with the fewest channels first (cheap to make in deferred mode), up to 4
      pick = sorted(spws, key=lambda e: e['n_chan'])[:4]
      pick = [e for e in pick if ensure_ms(e)]
      msl = ','.join(e['ms'] for e in pick)
      rc = run([PY, BIN + '/r1_posfit.py', msl, pf, json.dumps(stars[0])], TDIR + '/logs/posfit.log')
      dec = dict(rc=rc)
      if rc == 0 and os.path.exists(pf):
          d = json.load(open(pf)); s0 = d['stars'][0]
          dec.update(block_frame=d['block_frame'], snr=s0.get('snr'), peak_minus_app=s0.get('peak_minus_apparent_arcsec'),
                     peak_minus_bary=s0.get('peak_minus_bary_arcsec'), beam=s0.get('beam_arcsec'),
                     fit_ra=s0.get('fit_ra_deg'), fit_dec=s0.get('fit_dec_deg'), edge=s0.get('on_grid_edge'))
          detected = (s0.get('snr') or 0) >= 8 and not s0.get('on_grid_edge')
          dec['detected'] = bool(detected)
          if job.get('read_at') == 'fit' and detected:
              dec['read'] = 'fitted position'
          elif d['block_frame'] == 'barycentric':
              dec['read'] = 'barycentric (frame from the fit)'
          else:
              dec['read'] = 'apparent'
      else:
          dec['read'] = 'apparent (posfit failed)'
      summ['posfit'] = dec
      save()
      log('posfit', dec)
  # P1 r42: the main read is ALWAYS the apparent position (freeze Sec. 8).  When the continuum fit detects the star
  # (S/N >= 8) and finds the block's frame barycentric (an early-cycle archive frame), the star is ALSO read at its
  # barycentric position as a secondary product (star<k> dir, name suffix ' [barycentric frame]') -- reported
  # separately, never replacing the frozen read (proposed as a choice after seeing the data, COORD_NOTES).
  pf_ = summ.get('posfit') or {}
  if (job.get('mode') == 'star' and pf_.get('detected') and pf_.get('block_frame') == 'barycentric'
          and job.get('alt_bary', True) and not any(s_.get('alt') for s_ in stars)):
      stars = list(stars) + [dict(stars[0], name=stars[0]['name'] + ' [barycentric frame]', px_on=False, alt=True)]
      log('posfit: barycentric frame detected -> secondary read at the barycentric position', stars[-1]['name'])
  if job.get('mode') == 'star' and summ.get('posfit') and job.get('posfit_apply', False):
      dec = summ['posfit']
      s0 = dict(stars[0])
      if dec.get('read') == 'fitted position':
          s0.update(ra=dec['fit_ra'], dec=dec['fit_dec'], pmra=0.0, pmdec=0.0, px_on=False, rv=0.0)
      elif dec.get('read', '').startswith('barycentric'):
          s0.update(px_on=False)
      job['star'] = s0
      fr = [dict(x, px_on=False) if dec.get('read', '').startswith('barycentric') else dict(x) for x in stars]
      fr[0] = s0
      stars = fr
  for e in spws:
      sid = e['spw']
      key = 'spw%d' % sid
      if want and not any(e['freq_lo_GHz'] - 0.02 <= f <= e['freq_hi_GHz'] for f in want):
          continue
      if summ['spw'].get(key, {}).get('done'):
          continue
      if job.get('spw_max_cw_hz') and e['chanwidth_Hz'] > job['spw_max_cw_hz'] * 1.001:
          continue
      t = time.time()
      rec = dict(freq_lo_GHz=e['freq_lo_GHz'], chanwidth_Hz=e['chanwidth_Hz'], n_chan=e['n_chan'])
      if e.get('segmented'):
          for k, s in enumerate(stars):
              SD = TDIR if k == 0 else '%s/star%d' % (TDIR, k)
              os.makedirs(SD + '/products', exist_ok=True); os.makedirs(SD + '/logs', exist_ok=True)
              tag = '%s_spw%d%s' % (e['eb'], sid, '' if k == 0 else '_star%d' % k)
              pdir = '%s/segparts/%s' % (TDIR, tag)
              parts = sorted(glob.glob(pdir + '/r*.npz'))
              env = dict(SETI_SFX='_spw%d' % sid, SETI_STAR_PARALLAX_ERR='0.001', SETI_TARGET_DIR=SD, T7_SIGN='1',
                         SETI_PX='1' if s.get('px_on', True) else '0', SETI_STAR_NAME=s['name'],
                         SETI_STAR_RA=repr(s['ra']), SETI_STAR_DEC=repr(s['dec']), SETI_STAR_PMRA=repr(s['pmra']),
                         SETI_STAR_PMDEC=repr(s['pmdec']), SETI_STAR_PARALLAX=repr(s['plx']),
                         SETI_STAR_RV_KMS=repr(s.get('rv', 0.0)))
              rc1 = run([PY, BIN + '/p1_extract_seg.py', 'join', e['eb'], pdir + '/geom.json'] + parts,
                        '%s/logs/extract_spw%d.log' % (SD, sid), env) if parts else -2
              rc2 = run([PY, BIN + '/seti_drift_search_generic.py', e['eb'], str(NP)], '%s/logs/search_spw%d.log' % (SD, sid), env) if rc1 == 0 else -1
              rec['corrected' if k == 0 else 'corrected_star%d' % k] = [rc1, rc2]
              rec['segments'] = len(parts)
              if rc1 == 0 and rc2 == 0 and not job.get('keep_segparts'):
                  shutil.rmtree(pdir, ignore_errors=True)
              for p_ in glob.glob(SD + '/products/*_waterfall.npz'):
                  os.remove(p_)
          rec['s'] = round(time.time() - t); rec['done'] = True; summ['spw'][key] = rec; save(); log(key, rec)
          continue
      if not ensure_ms(e):
          rec['transform_failed'] = True; rec['done'] = True; summ['spw'][key] = rec; save(); log(key, rec)
          continue
      link = '%s/work/%s_spw%d_link.ms' % (TDIR, e['eb'], sid)
      if os.path.lexists(link):
          os.remove(link)
      os.symlink(e['ms'], link)
      base = dict(SETI_MS=link, SETI_SFX='_spw%d' % sid, SETI_STAR_PARALLAX_ERR='0.001')
      if job.get('bright'):
          # T5's per-window metadata (for t5_limits.py: integration time, beam, longest baseline)
          rc_m = run([PY, '/data/work/astra-pa/SETI/r39/T5/bin/t5_msmeta.py', e['ms'],
                      '%s/products/%s_spw%d_msmeta.json' % (TDIR, e['eb'], sid)], TDIR + '/logs/msmeta.log')
          rec['msmeta'] = rc_m
      if job.get('mode') == 'star':
          for k, s in enumerate(stars):
              SD = TDIR if k == 0 else '%s/star%d' % (TDIR, k)
              os.makedirs(SD + '/products', exist_ok=True); os.makedirs(SD + '/logs', exist_ok=True)
              env = dict(base, SETI_TARGET_DIR=SD, T7_SIGN='1', SETI_PX='1' if s.get('px_on', True) else '0',
                         SETI_STAR_NAME=s['name'], SETI_STAR_RA=repr(s['ra']), SETI_STAR_DEC=repr(s['dec']),
                         SETI_STAR_PMRA=repr(s['pmra']), SETI_STAR_PMDEC=repr(s['pmdec']), SETI_STAR_PARALLAX=repr(s['plx']),
                         SETI_STAR_RV_KMS=repr(s.get('rv', 0.0)))
              rc1 = run([PY, BIN + '/seti_extract_t7.py', e['eb'], str(NP)], '%s/logs/extract_spw%d.log' % (SD, sid), env)
              rc2 = run([PY, BIN + '/seti_drift_search_generic.py', e['eb'], str(NP)], '%s/logs/search_spw%d.log' % (SD, sid), env) if rc1 == 0 else -1
              rec['corrected' if k == 0 else 'corrected_star%d' % k] = [rc1, rc2]
              for p_ in glob.glob(SD + '/products/*_waterfall.npz'):
                  os.remove(p_)
          s = stars[0]
          if job.get('injtest') and not summ.get('injtest_done'):
              rc_i = run([PY, BIN + '/r1_injtest.py', e['ms'], e['eb'], str(sid), TDIR + '/injtest', json.dumps(stars[0]), str(NP)],
                         TDIR + '/logs/injtest.log')
              summ['injtest_done'] = True
              rec['injtest'] = rc_i
          rp = '%s/%s_spw%d_srcspec.npz' % (job.get('rec_dir', ''), e['eb'], sid)
          if job.get('repro') and os.path.exists(rp):
              import numpy as np
              z = np.load(rp)
              env = dict(base, SETI_TARGET_DIR=TDIR + '/repro', T7_SIGN='-1', SETI_PX='0', SETI_STAR_NAME=s['name'],
                         SETI_STAR_RA='%.12f' % float(z['t1_ra']), SETI_STAR_DEC='%.12f' % float(z['t1_dec']),
                         SETI_STAR_PMRA='0', SETI_STAR_PMDEC='0', SETI_STAR_PARALLAX='%.6f' % float(z['parallax']),
                         SETI_STAR_RV_KMS='0')
              rc3 = run([PY, BIN + '/seti_extract_t7.py', e['eb'], str(NP)], '%s/repro/logs/extract_spw%d.log' % (TDIR, sid), env)
              rc4 = run([PY, BIN + '/seti_drift_search_generic.py', e['eb'], str(NP)], '%s/repro/logs/search_spw%d.log' % (TDIR, sid), env) if rc3 == 0 else -1
              rec['repro'] = [rc3, rc4]
      if job.get('mode') == 'pc' or job.get('pc'):
          q = subprocess.run([PY, '-c', "from casatools import table; t=table(); t.open('%s/FIELD'); "
                              "import numpy as np; d=t.getcol('PHASE_DIR')[:,0,0]; t.close(); "
                              "print('%%.12f %%.12f' %% ((np.degrees(d[0])+360)%%360, np.degrees(d[1])))" % e['ms']],
                             capture_output=True, text=True, env=BASEENV)
          ra, dec = q.stdout.split()[-2:]
          env = dict(base, SETI_TARGET_DIR=TDIR + '/pc', T2_SIGN='-1', SETI_PX='0', SETI_STAR_NAME='phase_centre',
                     SETI_STAR_RA=ra, SETI_STAR_DEC=dec, SETI_STAR_PMRA='0', SETI_STAR_PMDEC='0',
                     SETI_STAR_PARALLAX='0.001', SETI_STAR_RV_KMS='0',
                     T2_CODE='/data/work/astra-pa/SETI/r39/T2/code')
          if job.get('z') is not None:
              env['R1_Z'] = repr(job['z'])
          os.makedirs(TDIR + '/pc/products', exist_ok=True)
          rc5 = run([PY, BIN + '/pc_window.py', '%s/pc/%s_spw%d_pc.json' % (TDIR, e['eb'], sid), e['eb'], str(NP)],
                    '%s/logs/pc_spw%d.log' % (TDIR, sid), env)
          rec['pc'] = rc5
      rec['s'] = round(time.time() - t)
      rec['done'] = True
      summ['spw'][key] = rec
      if e.get('deferred') or job.get('groups'):
          drop_ms(e)
      save()
      log(key, rec)
  for e in spws:
      if (e.get('deferred') or job.get('groups')) and e.get('ms'):
          drop_ms(e)
  summ.setdefault('groups_done', {})[gkey] = True
  save()
# ------------------------------------------------------------------ reclaim
for p in ([TDIR + '/work', TDIR + '/raw', TDIR + '/repro/work'] + glob.glob(TDIR + '/products/*.ms')
          + glob.glob(TDIR + '/products/*.ms.flagversions') + glob.glob(TDIR + '/products/*_waterfall.npz')
          + glob.glob(TDIR + '/repro/products/*_waterfall.npz') + glob.glob(TDIR + '/pc/products/*_waterfall.npz')
          + glob.glob(TDIR + '/star*/work') + glob.glob(TDIR + '/star*/products/*_waterfall.npz')):
    shutil.rmtree(p, ignore_errors=True) if os.path.isdir(p) else (os.remove(p) if os.path.lexists(p) else None)
summ['status'] = 'DONE'
summ['seconds'] = round(time.time() - T0)
save()
open(TDIR + '/logs/STATUS', 'w').write('DONE %d\n' % len(glob.glob(TDIR + '/products/*_result.json')))
log('=== END')
