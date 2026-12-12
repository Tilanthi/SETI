#!/usr/bin/env python3
"""P2 r42 WP-A1: residual coherence of one execution block by one round of phase-only self-calibration (FREEZE §7).

usage: p2_selfcal.py <TDIR> <job.json> <out.json>

Inputs: <TDIR>/logs/cont_list.json (calibrate_p2.py: channel-averaged per-spw MSs of the target field(s) [kind cont]
and of the check source [kind chk], delivered calibration + flags applied).
Rule (frozen):
  source order (1) the star/disc at the star's position, (2) a background source in the primary beam, (3) the check
  source; 'compact' = fitted size < 1.5 synthesised beams; attempt only if the dirty continuum peak (line-free
  channels, natural weighting) has S/N >= 10; if > 20 % of solutions fail minsnr, go to the next source.
  gaincal gaintype G, calmode p, solint = one solution per antenna per scan (solint 'inf', scans not combined),
  spectral windows combined (mosaic: fields combined too), minsnr 3, delivered reference antenna.
  C = A_before / A_after (dirty peaks, identical imaging, within one beam of the source), capped at 1; sigma_C from
  the two image r.m.s.; antenna phase r.m.s. recorded.
Line-free: channels within +-(50 km/s + |v_sys| + 35 km/s) [stellar-frame half-width + systemic + barycentric
correction bound, topocentric] of any full-mask transition are flagged before imaging.
"""
import glob, json, math, os, shutil, sys, time
import numpy as np
from casatasks import concat, tclean, gaincal, applycal, flagdata, imfit
from casatools import table, image, msmetadata, quanta
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from star_lm_apparent import star_lm_apparent

C_LIGHT = 299792458.0
TDIR, JOB, OUT = sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3]
WK = TDIR + '/sc'
os.makedirs(WK, exist_ok=True)
T0 = time.time()
R = dict(eb=JOB['eb'], system=JOB.get('system'), version='p2_selfcal r42 v1', attempts=[])
tb, ia, md = table(), image(), msmetadata()


def log(*a):
    print('[p2_selfcal %6.0fs]' % (time.time() - T0), *a, flush=True)


def save():
    json.dump(R, open(OUT, 'w'), indent=1, default=float)


cl = json.load(open(TDIR + '/logs/cont_list.json'))
LINES = np.array(json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/mask_lines.json'))['f_GHz']) * 1e9


def build(kind):
    mss = [e['ms'] for e in cl['cont_list'] if e['kind'] == kind and os.path.exists(e['ms'] + '/table.dat')]
    if not mss:
        return None
    out = '%s/%s_all.ms' % (WK, kind)
    if not os.path.exists(out + '/table.dat'):
        shutil.rmtree(out, ignore_errors=True)
        concat(vis=mss, concatvis=out, copypointing=False)
        # line-free: flag channels near full-mask transitions (topocentric, generous half-width)
        vs = abs(float((JOB.get('gaia') or {}).get('radial_velocity') or 0.0))
        half = (50.0 + vs + 35.0) * 1e3 / C_LIGHT
        tb.open(out + '/SPECTRAL_WINDOW'); nsp = tb.nrows()
        sel = []
        for s in range(nsp):
            f = tb.getcell('CHAN_FREQ', s); w = np.abs(tb.getcell('CHAN_WIDTH', s))
            bad = np.zeros(len(f), bool)
            for L in LINES[(LINES > f.min() - 1e9) & (LINES < f.max() + 1e9)]:
                bad |= np.abs(f - L) <= (half * L + 0.5 * w)
            for c in np.where(bad)[0]:
                sel.append('%d:%d' % (s, c))
        tb.close()
        if sel:
            flagdata(vis=out, mode='manual', spw=','.join(sel), flagbackup=False)
        R.setdefault('line_flags', {})[kind] = len(sel)
    return out


def ms_geom(ms):
    md.open(ms)
    nf = md.nfields(); fields = list(range(nf))
    spws = list(range(md.nspw()))
    freqs = [float(np.mean(md.chanfreqs(s))) for s in spws]
    bl = md.baselines(); pos = md.antennaoffset if False else None
    md.close()
    tb.open(ms); uvw = tb.getcol('UVW'); fl = tb.getcol('FLAG_ROW'); tb.close()
    bmax = float(np.max(np.hypot(uvw[0], uvw[1])[~fl])) if (~fl).any() else float(np.max(np.hypot(uvw[0], uvw[1])))
    tb.open(ms + '/ANTENNA'); dia = float(np.median(tb.getcol('DISH_DIAMETER'))); names = list(tb.getcol('NAME')); tb.close()
    tb.open(ms + '/FIELD'); pdir = tb.getcol('PHASE_DIR')[:, 0, :]; fnames = list(tb.getcol('NAME')); tb.close()
    fmean = float(np.mean(freqs))
    lam = C_LIGHT / fmean
    beam = lam / bmax * 206264.806            # ~ lambda/Bmax (arcsec), natural weighting beam is larger
    fwhm_pb = 1.13 * lam / dia * 206264.806
    return dict(nfield=nf, spws=spws, freqs=freqs, fmean=fmean, bmax=bmax, beam_est=beam, dish=dia, fwhm_pb=fwhm_pb,
                pdir=pdir, fnames=fnames, antnames=names)


def radec_str(ra, dec):
    qa = quanta()
    return 'ICRS %s %s' % (qa.formxxx('%.12frad' % ra, format='hms', prec=6), qa.formxxx('%.12frad' % dec, format='dms', prec=5))


def image_peak(ms, name, col, g, phasecenter, imsize, cell, mosaic):
    for e in ('.image', '.model', '.psf', '.residual', '.pb', '.sumwt', '.mask', '.weight'):
        shutil.rmtree(name + e, ignore_errors=True)
    tclean(vis=ms, imagename=name, specmode='mfs', gridder='mosaic' if mosaic else 'standard', imsize=imsize,
           cell='%.5farcsec' % cell, phasecenter=phasecenter, weighting='natural', niter=0, datacolumn=col,
           pblimit=0.1)
    ia.open(name + '.image'); a = ia.getchunk()[:, :, 0, 0]; csys = ia.coordsys(); bm = ia.restoringbeam(); ia.close()
    return a, csys, bm


def rms_of(a, excl):
    m = np.isfinite(a) & (a != 0) & ~excl
    v = a[m]
    return float(1.4826 * np.median(np.abs(v - np.median(v)))) if v.size > 100 else float('nan')


def pix_of(csys, ra, dec):
    w = csys.referencevalue()['numeric'].copy()
    w[0], w[1] = ra, dec
    p = csys.topixel(w)['numeric']
    return float(p[0]), float(p[1])


def peak_near(a, x, y, rpix):
    yy, xx = np.meshgrid(np.arange(a.shape[1]), np.arange(a.shape[0]))
    d = np.hypot(xx - x, yy - y) <= rpix
    if not d.any():
        return None
    b = np.where(d & np.isfinite(a), a, -np.inf)
    i, j = np.unravel_index(np.argmax(b), b.shape)
    return float(a[i, j]), int(i), int(j)


def fit_size(imname, i, j, rbox, bmaj_as):
    ia.open(imname); shp = ia.shape(); ia.close()
    box = '%d,%d,%d,%d' % (max(0, i - rbox), max(0, j - rbox), min(shp[0] - 1, i + rbox), min(shp[1] - 1, j + rbox))
    try:
        r = imfit(imagename=imname, box=box)
        comp = r['results']['component0']
        maj = float(comp['shape']['majoraxis']['value']); u = comp['shape']['majoraxis']['unit']
        maj_as = maj * (1.0 if u == 'arcsec' else 60.0 if u == 'arcmin' else 1e-3 if u == 'mas' else 1.0)
        return maj_as, maj_as < 1.5 * bmaj_as
    except Exception as e:  # noqa
        return None, None


def refant_delivered(ms_names):
    """most common ANTENNA2 of the delivered phase (or other gain) tables in the target callib = the pipeline refant"""
    try:
        txt = open(cl['callib']).read()
    except Exception:  # noqa
        return '', 'no callib'
    import re
    tabs = re.findall(r"caltable='([^']+)'", txt) or re.findall(r'caltable="([^"]+)"', txt)
    pref = [t for t in tabs if 'phase' in t.lower()] + [t for t in tabs if 'phase' not in t.lower()]
    for t in pref:
        try:
            tb.open(t); a2 = tb.getcol('ANTENNA2'); tb.close()
            tb.open(t + '/ANTENNA'); nm = list(tb.getcol('NAME')); tb.close()
            vals, cnt = np.unique(a2[a2 >= 0], return_counts=True)
            if len(vals):
                ra_ = nm[int(vals[np.argmax(cnt)])]
                if ra_ in ms_names:
                    return ra_, os.path.basename(t)
        except Exception:  # noqa
            try:
                tb.close()
            except Exception:  # noqa
                pass
    return '', 'not found'


def attempt(kind, ms, g, src_label, src_radec, srcpix_hint, mosaic, phasecenter, imsize, cell, chk_centre=False):
    """one source: S/N, compactness, self-cal, C"""
    A = dict(kind=kind, source=src_label)
    a0, csys, bm = image_peak(ms, WK + '/%s_before' % src_label, 'data', g, phasecenter, imsize, cell, mosaic)
    bmaj = float(bm['major']['value']) * (1.0 if bm['major']['unit'] == 'arcsec' else 1.0)
    bmin = float(bm['minor']['value'])
    A['beam_arcsec'] = [bmaj, bmin]
    rpix = bmaj / cell
    x, y = srcpix_hint if srcpix_hint is not None else pix_of(csys, *src_radec)
    pk = peak_near(a0, x, y, rpix)
    if pk is None:
        A['status'] = 'source outside image'; return A, None
    pkv, i, j = pk
    yy, xx = np.meshgrid(np.arange(a0.shape[1]), np.arange(a0.shape[0]))
    excl = (np.hypot(xx - i, yy - j) < 4 * rpix) | (np.abs(a0) > 6 * np.nanstd(a0))
    rms0 = rms_of(a0, excl)
    A.update(peak_before_Jy=pkv, rms_before_Jy=rms0, snr_before=pkv / rms0 if rms0 > 0 else None,
             peak_pix=[i, j], offset_from_pred_arcsec=float(np.hypot(i - x, j - y) * cell))
    if not (A['snr_before'] and A['snr_before'] >= 10):
        A['status'] = 'S/N < 10'; return A, None
    maj, compact = fit_size(WK + '/%s_before.image' % src_label, i, j, int(max(6, 3 * rpix)), bmaj)
    A['fit_major_arcsec'] = maj; A['compact'] = compact
    if not compact:
        A['status'] = 'not compact (fit %s arcsec vs 1.5 x beam %.3f)' % (maj, 1.5 * bmaj); return A, None
    # model: CLEAN components inside a 1.5-beam circle on the source, to 3 sigma
    wc = csys.toworld([i, j, 0, 0])['numeric']
    mask = 'circle[[%.12frad, %.12frad], %.5farcsec]' % (wc[0], wc[1], max(1.5 * bmaj, (maj or 0) * 1.2))
    mname = WK + '/%s_model' % src_label
    for e in ('.image', '.model', '.psf', '.residual', '.pb', '.sumwt', '.mask', '.weight'):
        shutil.rmtree(mname + e, ignore_errors=True)
    tclean(vis=ms, imagename=mname, specmode='mfs', gridder='mosaic' if mosaic else 'standard', imsize=imsize,
           cell='%.5farcsec' % cell, phasecenter=phasecenter, weighting='natural', niter=10000, threshold='%.6fJy' % (3 * rms0),
           usemask='user', mask=mask, datacolumn='data', savemodel='modelcolumn', pblimit=0.1)
    ref, refsrc = refant_delivered(g['antnames'])
    A['refant'] = ref; A['refant_source'] = refsrc
    ct = WK + '/%s_p.cal' % src_label
    shutil.rmtree(ct, ignore_errors=True)
    gaincal(vis=ms, caltable=ct, gaintype='G', calmode='p', solint='inf', combine='spw,field' if mosaic else 'spw',
            minsnr=3.0, refant=ref, minblperant=4)
    if not os.path.exists(ct):
        A['status'] = 'gaincal produced no table'; return A, None
    tb.open(ct); fl = tb.getcol('FLAG'); g_ = tb.getcol('CPARAM'); ant = tb.getcol('ANTENNA1'); spw0 = int(np.min(tb.getcol('SPECTRAL_WINDOW_ID'))); tb.close()
    nsol = fl.size; ffail = float(fl.mean()) if nsol else 1.0
    ph = np.degrees(np.angle(g_))
    good = ~fl
    perant = []
    for a in np.unique(ant):
        sel = good[:, :, ant == a]
        v = ph[:, :, ant == a][sel]
        if v.size > 1 and not np.allclose(v, 0):
            perant.append(float(np.sqrt(np.mean(v ** 2))))
    A.update(n_solutions=int(nsol), failed_fraction=ffail, phase_rms_all_deg=float(np.sqrt(np.mean(ph[good] ** 2))) if good.any() else None,
             phase_std_all_deg=float(np.std(ph[good])) if good.any() else None,
             antenna_phase_rms_median_deg=float(np.median(perant)) if perant else None, n_ant_solved=len(perant))
    if ffail > 0.20:
        A['status'] = 'more than 20 %% of solutions failed (%.2f)' % ffail; return A, None
    md.open(ms); nsp = md.nspw(); md.close()
    applycal(vis=ms, gaintable=[ct], spwmap=[[spw0] * nsp], interp=['nearest'], calwt=False, applymode='calonly', flagbackup=False)
    a1, _, _ = image_peak(ms, WK + '/%s_after' % src_label, 'corrected', g, phasecenter, imsize, cell, mosaic)
    pk1 = peak_near(a1, i, j, rpix)
    rms1 = rms_of(a1, excl)
    A.update(peak_after_Jy=pk1[0], rms_after_Jy=rms1, peak_after_pix=[pk1[1], pk1[2]])
    Cr = A['peak_before_Jy'] / A['peak_after_Jy']
    sC = abs(Cr) * math.hypot(rms0 / A['peak_before_Jy'], rms1 / A['peak_after_Jy'])
    A.update(C_raw=Cr, C=min(1.0, Cr), sigma_C=sC, status='self-calibrated')
    return A, True


# ------------------------------------------------------------------------------------------------ main
ms_t = build('cont'); ms_c = build('chk')
R['cont_ms'] = ms_t; R['chk_ms'] = ms_c
save()
gj = JOB.get('gaia') or {}
star = dict(ra_deg=gj.get('ra'), dec_deg=gj.get('dec'), pmra=gj.get('pmra') or 0.0, pmdec=gj.get('pmdec') or 0.0,
            parallax=gj.get('parallax') or 1e-3, parallax_err=1e-3, epoch=2016.0, rv_kms=gj.get('radial_velocity') or 0.0)
done = None
if ms_t:
    g = ms_geom(ms_t)
    R['geom'] = dict(nfield=g['nfield'], fmean_GHz=g['fmean'] / 1e9, bmax_m=g['bmax'], beam_est_arcsec=g['beam_est'],
                     dish_m=g['dish'], pb_fwhm_arcsec=g['fwhm_pb'], spw_GHz=[f / 1e9 for f in g['freqs']])
    tb.open(ms_t); tt = tb.getcol('TIME'); tb.close()
    t_mid = 0.5 * (tt.min() + tt.max())
    # star position: apparent and barycentric, nearest field
    best = None
    for f in range(g['nfield']):
        la, ma, _ = star_lm_apparent(g['pdir'][0, f], g['pdir'][1, f], t_mid, star)
        lb, mb, _ = star_lm_apparent(g['pdir'][0, f], g['pdir'][1, f], t_mid, star, include_parallax=False)
        if best is None or math.hypot(la, ma) < best[0]:
            best = (math.hypot(la, ma), f, la, ma, lb, mb)
    _, f0, la, ma, lb, mb = best
    a0_, d0_ = g['pdir'][0, f0], g['pdir'][1, f0]

    def lm2radec(l, m):
        n = math.sqrt(max(0.0, 1 - l * l - m * m))
        dec = math.asin(m * math.cos(d0_) + n * math.sin(d0_))
        ra = a0_ + math.atan2(l, n * math.cos(d0_) - m * math.sin(d0_))
        return ra, dec
    s_app, s_bar = lm2radec(la, ma), lm2radec(lb, mb)
    R['star_offset_from_nearest_field_arcsec'] = math.hypot(la, ma) * 206264.806
    R['app_minus_bary_arcsec'] = math.hypot(la - lb, ma - mb) * 206264.806
    mosaic = g['nfield'] > 1
    cell = g['beam_est'] / 5.0
    half_fov = 1.0 * g['fwhm_pb'] if not mosaic else 1.0 * g['fwhm_pb'] + R['star_offset_from_nearest_field_arcsec']
    imsize = int(min(2048, 2 * math.ceil(half_fov / cell / 2) * 2))
    imsize = max(imsize, 128)
    R['imaging'] = dict(cell_arcsec=cell, imsize=imsize, mosaic=mosaic, fov_radius_arcsec=imsize * cell / 2)
    pc = radec_str(*s_app) if mosaic else ''
    # (1) the star / disc at the star's position (apparent; barycentric if the block tracked that frame: search both)
    A, ok = attempt('cont', ms_t, g, 'star', s_app, None, mosaic, pc, imsize, cell)
    if not ok and R['app_minus_bary_arcsec'] > 0.25 * A.get('beam_arcsec', [1])[0]:
        A2_, ok2 = attempt('cont', ms_t, g, 'star_bary', s_bar, None, mosaic, pc, imsize, cell)
        R['attempts'].append(A)
        A, ok = A2_, ok2
    R['attempts'].append(A); save()
    if ok:
        done = A
    else:
        # (2) a background source in the primary beam: the brightest compact peaks of the dirty image away from the star
        a0, csys, bm = image_peak(ms_t, WK + '/field_before', 'data', g, pc, imsize, cell, mosaic)
        bmaj = float(bm['major']['value']); rpix = bmaj / cell
        xs, ys = pix_of(csys, *s_app)
        yy, xx = np.meshgrid(np.arange(a0.shape[1]), np.arange(a0.shape[0]))
        rms0 = rms_of(a0, np.hypot(xx - xs, yy - ys) < 4 * rpix)
        b = np.where(np.isfinite(a0), a0, -np.inf).copy()
        b[np.hypot(xx - xs, yy - ys) < 3 * rpix] = -np.inf
        # 'in the primary beam': primary-beam response >= 0.2 at the source, and >= 4 beams from the image edge
        ia.open(WK + '/field_before.pb'); pbv = ia.getchunk()[:, :, 0, 0]; ia.close()
        b[~(pbv >= 0.2)] = -np.inf
        eg = int(math.ceil(4 * rpix))
        b[:eg, :] = -np.inf; b[-eg:, :] = -np.inf; b[:, :eg] = -np.inf; b[:, -eg:] = -np.inf
        cands = []
        for _ in range(5):
            i, j = np.unravel_index(np.argmax(b), b.shape)
            if not np.isfinite(b[i, j]) or b[i, j] < 10 * rms0:
                break
            cands.append((i, j, float(b[i, j])))
            b[np.hypot(xx - i, yy - j) < 4 * rpix] = -np.inf
        R['background_candidates'] = [dict(pix=[c[0], c[1]], peak_Jy=c[2], snr=c[2] / rms0, pb=float(pbv[c[0], c[1]]),
                                           sep_from_star_arcsec=float(np.hypot(c[0] - xs, c[1] - ys) * cell)) for c in cands]
        if not cands:
            R['attempts'].append(dict(kind='cont', source='background', status='no peak with S/N >= 10 in the image (rms %.3g Jy)' % rms0,
                                      fov_radius_arcsec=imsize * cell / 2))
        for k, c in enumerate(cands):
            A, ok = attempt('cont', ms_t, g, 'bg%d' % k, None, (c[0], c[1]), mosaic, pc, imsize, cell)
            R['attempts'].append(A); save()
            if ok:
                done = A; break
if done is None and ms_c:
    gc = ms_geom(ms_c)
    cellc = gc['beam_est'] / 5.0
    imc = 256
    tb.open(ms_c + '/FIELD'); pdc = tb.getcol('PHASE_DIR')[:, 0, 0]; tb.close()
    A, ok = attempt('chk', ms_c, gc, 'check', (float(pdc[0]), float(pdc[1])), None, False, '', imc, cellc)
    A['check_names'] = cl.get('check_names'); A['fmean_GHz'] = gc['fmean'] / 1e9
    R['attempts'].append(A); save()
    if ok:
        done = A
        R['geom_check'] = dict(fmean_GHz=gc['fmean'] / 1e9, beam_est_arcsec=gc['beam_est'])
elif done is None:
    R['attempts'].append(dict(kind='chk', source='check', status='no check-source data in this block' if not cl.get('check_ids')
                              else 'check source not calibrated (no applycal call)'))
if done is not None:
    nu_c = (R['geom_check']['fmean_GHz'] if done['kind'] == 'chk' else R['geom']['fmean_GHz'])
    nu_w = 0.5 * (JOB['nu_lo'] + JOB['nu_hi']) if JOB.get('nu_lo') else nu_c
    R.update(verified=True, source_used=done['source'], C=done['C'], sigma_C=done['sigma_C'], nu_cont_GHz=nu_c, nu_window_GHz=nu_w,
             C_window=done['C'] ** ((nu_w / nu_c) ** 2), antenna_phase_rms_deg=done.get('antenna_phase_rms_median_deg'))
    R['sigma_C_window'] = R['C_window'] * (nu_w / nu_c) ** 2 * done['sigma_C'] / done['C']
else:
    R.update(verified=False, reason='; '.join('%s: %s' % (a.get('source'), a.get('status')) for a in R['attempts']))
R['seconds'] = round(time.time() - T0)
save()
log('DONE', json.dumps({k: R.get(k) for k in ('verified', 'source_used', 'C', 'sigma_C', 'C_window', 'reason')}))
