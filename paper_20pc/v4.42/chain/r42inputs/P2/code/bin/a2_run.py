#!/usr/bin/env python3
"""P2 r42 WP-A2: visibility-domain injection campaign for one configuration (FREEZE §4, §9).

usage: a2_run.py CONFIG_INDEX KEY BASE_MS STAR_JSON OUTDIR [NPAR] [NPROC]
  CONFIG_INDEX: 1 eps Eri mosaic, 2 Lupus off-axis, 3 51 Eri N=4, 4 tau Cet   (seed base 42320000 + 1000 x config)
  KEY: the window key of the record (p2_a2cfg.json / window_limits_a2.csv)
Steps:
  0. base: the unchanged extraction (seti_extract_t7.py, corrected sign, apparent topocentric star) + survey search of
     the pristine MS -> compare with the record product (T*, S_min_measured, sigma)
  1. for power index p = 0..4 (0.7, 0.9, 1.1, 1.3, 1.5 x predicted P90) and pass k = 0..: copy the MS, inject the
     tones (inject_vis_p2.py; sky flux = mult x P90_pred / (eta_beam x eta_smear); seed 42320000 + 1000 c + 100 p + k),
     extract + search, score every tone whose start channel lies outside the full mask: REC6 = an unattributed group
     with T >= 6 holding a channel within +-2 of the tone's start label (r2_inj.groups_near on the new best_src);
     until >= 200 scored carriers at that power.
  2. fractions with Clopper-Pearson 68 % intervals; P90_vis by log-power interpolation of the five fractions.
P90_pred = m6 x c_vis x P_trig with m6 from the record (window_limits), c_vis = 1.01 (validation.json), P_trig =
5 x median over channels of 1/sqrt(sum_t 1/sigma^2) of the RECORD product's search (= r2_inj.prepare ptrig).
"""
import glob, json, math, os, shutil, subprocess, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import r2_inj

CI, KEY, BASE, STARJ, OUT = int(sys.argv[1]), sys.argv[2], os.path.abspath(sys.argv[3]), os.path.abspath(sys.argv[4]), os.path.abspath(sys.argv[5])
NPAR = int(sys.argv[6]) if len(sys.argv) > 6 else 3
NPROC = int(sys.argv[7]) if len(sys.argv) > 7 else 12
REC = '/data/paper_build/r42/p2/a2rec'
PY = '/data/paper_build/r42/venv_casa/bin/python'
MULTS = [0.7, 0.9, 1.1, 1.3, 1.5]
NSCORE = 200
os.makedirs(OUT, exist_ok=True)
CFG = json.load(open(REC + '/p2_a2cfg.json'))
cfg = CFG['windows'][KEY]
import csv
wl = {r['key']: r for r in csv.DictReader(open(REC + '/window_limits_a2.csv'))}[KEY]
cvis = float(json.load(open(REC + '/validation.json')).get('c_vis', 1.01)) if os.path.exists(REC + '/validation.json') else 1.01
star = json.loads(open(STARJ).read())
EB = cfg['eb']
stem_rec = REC + '/' + os.path.basename(cfg['stem'])
zr = np.load(stem_rec + '_search.npz', allow_pickle=True)
sig = np.asarray(zr['sigma'], float); sig[~(sig > 0)] = np.nan
S_ = np.nansum(1.0 / sig ** 2, axis=0)
ptrig_rec = float(np.median(5.0 / np.sqrt(S_[S_ > 0])))
m6 = float(wl['m6'])
eta_b = float(cfg.get('eta_beam') or 1.0); eta_s = float(cfg.get('eta_smear') or 1.0)
P90_pred = m6 * cvis * ptrig_rec                     # extracted units (Jy)
# the extracted spectrum is NOT primary-beam corrected (I_star = apparent flux at the star); the record converts with the
# extractor's response at the star (result.json primary_beam_atten, 1.22 lambda/D model) and eta_beam (true/model)
pb_att = float(json.load(open(stem_rec + '_result.json'))['primary_beam_atten'])
S90_sky = P90_pred / (eta_b * eta_s * pb_att)        # sky flux the limit assumes
STATE = OUT + '/state.json'
st = json.load(open(STATE)) if os.path.exists(STATE) else dict(config=CI, key=KEY, eb=EB, m6=m6, c_vis=cvis,
                                                               ptrig_rec=ptrig_rec, P90_pred_Jy=P90_pred, eta_beam=eta_b,
                                                               eta_smear=eta_s, pb_atten_rec=pb_att, S90_sky_Jy=S90_sky, passes=[])
DISH = 7.0 if cfg['array'] == '7m' else 12.0
DMAX = 12.0 * 0.5 * (cfg['nu_lo_GHz'] + cfg['nu_hi_GHz'])     # Hz/s (12 Hz/s per GHz); no planet-based override here
ENV = dict(os.environ, HOME='/data/paper_build/r42/p2/home', CASASITECONFIG='/data/paper_build/r42/p2/home/.casa/config.py',
           OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', PYTHONDONTWRITEBYTECODE='1', MPLCONFIGDIR='/dev/shm/p2/tmp/mpl')


def save():
    json.dump(st, open(STATE, 'w'), indent=1, default=float)


def extract_search(ms, d, label):
    os.makedirs(d + '/products', exist_ok=True); os.makedirs(d + '/logs', exist_ok=True)
    link = d + '/%s_spw0_link.ms' % EB
    if os.path.lexists(link):
        os.remove(link)
    os.symlink(ms, link)
    e = dict(ENV, SETI_MS=link, SETI_SFX='_spw0', SETI_STAR_PARALLAX_ERR='0.001', SETI_TARGET_DIR=d, T7_SIGN='1', SETI_PX='1',
             SETI_STAR_NAME=star['name'], SETI_STAR_RA=repr(star['ra']), SETI_STAR_DEC=repr(star['dec']),
             SETI_STAR_PMRA=repr(star['pmra']), SETI_STAR_PMDEC=repr(star['pmdec']), SETI_STAR_PARALLAX=repr(star['plx']),
             SETI_STAR_RV_KMS=repr(star.get('rv', 0.0)))
    with open(d + '/logs/extract.log', 'a') as fh:
        r1 = subprocess.run(['nice', '-n', '5', PY, HERE + '/seti_extract_t7.py', EB, str(NPROC)], stdout=fh, stderr=subprocess.STDOUT, env=e, cwd=d).returncode
    with open(d + '/logs/search.log', 'a') as fh:
        r2 = subprocess.run(['nice', '-n', '5', PY, HERE + '/seti_drift_search_generic.py', EB, str(NPROC)], stdout=fh, stderr=subprocess.STDOUT, env=e, cwd=d).returncode if r1 == 0 else -1
    for p in glob.glob(d + '/products/*_waterfall.npz'):
        os.remove(p)
    shutil.rmtree(d + '/work', ignore_errors=True)          # the extractor's field-selected copy of the MS
    return r1, r2, d + '/products/%s_spw0' % EB


def load_D(stem):
    c = dict(cfg); c['stem'] = stem
    return r2_inj.prepare(c, CFG['mask_intervals'], 'star')


# ---------------------------------------------------------------- 0. base extraction of the pristine data
if 'base' not in st:
    t = time.time()
    r1, r2, stem = extract_search(BASE, OUT + '/base', 'base')
    b = dict(rc=[r1, r2], s=round(time.time() - t))
    if r1 == 0 and r2 == 0:
        res_n = json.load(open(stem + '_result.json')); res_r = json.load(open(stem_rec + '_result.json'))
        zb = np.load(stem + '_search.npz', allow_pickle=True)
        sb = np.asarray(zb['sigma'], float); sb[~(sb > 0)] = np.nan
        Sb = np.nansum(1.0 / sb ** 2, axis=0)
        b.update(ptrig_new=float(np.median(5.0 / np.sqrt(Sb[Sb > 0]))), ptrig_rec=ptrig_rec,
                 Tstar_new=res_n.get('star_peak_snr'), Tstar_rec=res_r.get('star_peak_snr'),
                 Smin_new=res_n.get('S_min_measured_Jy'), Smin_rec=res_r.get('S_min_measured_Jy'),
                 n_int_new=res_n.get('n_int'), n_int_rec=res_r.get('n_int'), n_chan_new=res_n.get('n_chan'),
                 n_chan_rec=res_r.get('n_chan'), ctrl99_new=res_n.get('control_snr_percentiles_50_90_99_100'),
                 ctrl99_rec=res_r.get('control_snr_percentiles_50_90_99_100'),
                 pb_atten_new=res_n.get('primary_beam_atten'), pb_atten_rec=res_r.get('primary_beam_atten'))
        D0 = load_D(stem)
        Mb = D0['M0']
        b['base_max_unmasked_T'] = float(Mb[~D0['masked']].max())
        b['base_groups_ge6_unattr'] = int(sum(1 for c in np.flatnonzero((Mb >= 6) & ~D0['masked'])))
    st['base'] = b; save()
    print('base', json.dumps(b, default=float), flush=True)
    assert st['base']['rc'] == [0, 0], 'base extraction failed'


# ---------------------------------------------------------------- 1. passes
INPLACE = os.environ.get('A2_INPLACE') == '1'


def undo(pend, d):
    e = dict(ENV, INJ_STAR=json.dumps(star), INJ_AMP_JY=repr(-pend['S']), INJ_SEED=str(pend['seed']), INJ_N=str(cfg['N']),
             INJ_DRIFT_MAX=repr(DMAX), INJ_DISH=repr(DISH))
    os.makedirs(d, exist_ok=True)
    with open(d + '/undo.log', 'w') as fh:
        rc = subprocess.run([PY, HERE + '/inject_vis_p2.py', BASE, d + '/tones_undo.json'], stdout=fh, stderr=subprocess.STDOUT, env=e).returncode
    if rc != 0:
        raise SystemExit('UNDO FAILED: base MS holds injected carriers %s' % pend)
    st.pop('pending', None); save()


if INPLACE and st.get('pending'):
    undo(st['pending'], '/dev/shm/p2/a2/c%d/undo_resume' % CI)
    assert NPAR == 1


def wait_disk(limit=float(os.environ.get('A2_DISK_LIMIT', '32e9'))):
    while True:
        du = int(subprocess.run(['du', '-sb', '/dev/shm/p2'], capture_output=True, text=True).stdout.split()[0])
        if du < limit:
            return
        time.sleep(30)


def one_pass(pi, k):
    wait_disk()
    seed = 42320000 + 1000 * CI + 100 * pi + k
    d = '/dev/shm/p2/a2/c%d/p%d_k%02d' % (CI, pi, k)
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d, exist_ok=True)
    S = MULTS[pi] * S90_sky
    if INPLACE:
        # large MS: the carriers are written into the base MS itself and subtracted again after the extraction
        # (identical tones: same seed, amplitude -S); a pass interrupted before the subtraction is undone on resume
        ms = BASE
        st['pending'] = dict(pi=pi, k=k, seed=seed, S=S); save()
    else:
        ms = d + '/inj.ms'
        shutil.copytree(BASE, ms)
    e = dict(ENV, INJ_STAR=json.dumps(star), INJ_AMP_JY=repr(S), INJ_SEED=str(seed), INJ_N=str(cfg['N']),
             INJ_DRIFT_MAX=repr(DMAX), INJ_DISH=repr(DISH))
    with open(d + '/inject.log', 'w') as fh:
        rc = subprocess.run([PY, HERE + '/inject_vis_p2.py', ms, d + '/tones.json'], stdout=fh, stderr=subprocess.STDOUT, env=e).returncode
    if rc != 0:
        return dict(pi=pi, k=k, seed=seed, error='inject rc %d' % rc)
    r1, r2, stem = extract_search(ms, d, 'inj')
    if INPLACE:
        undo(st['pending'], d)
    else:
        shutil.rmtree(ms, ignore_errors=True)
    if r1 or r2:
        return dict(pi=pi, k=k, seed=seed, error='extract/search rc %s %s' % (r1, r2))
    D = load_D(stem)
    T = json.load(open(d + '/tones.json'))
    t0 = float(D['t'][0]); fq = D['freqs']; dfq = float(fq[1] - fq[0])
    rows = []
    for tn in T['tones']:
        nu_first = tn['freq0_Hz'] + tn['drift_Hz_s'] * (t0 - T['t_min'])
        x0 = (nu_first - fq[0]) / dfq
        c0 = int(np.floor(x0 + 0.5))
        if c0 < 0 or c0 >= D['nch']:
            rows.append(dict(c0=c0, scored=False, why='start outside searched channels')); continue
        if D['masked'][c0]:
            rows.append(dict(c0=c0, scored=False, why='start in full mask')); continue
        gs = r2_inj.groups_near(D['M0'], c0, D['masked'])
        rec6 = any(g[3] >= 6.0 and not g[4] for g in gs)
        loc5 = float(D['M0'][max(0, c0 - 4):c0 + 5].max())
        rows.append(dict(c0=c0, scored=True, rec6=bool(rec6), gT=max([g[3] for g in gs], default=0.0), loc5=loc5,
                         drift=tn['drift_Hz_s'], sub=tn['subchan']))
    for p in glob.glob(d + '/products/*_srcspec.npz'):
        os.remove(p)
    return dict(pi=pi, k=k, seed=seed, S_sky_Jy=S, mult=MULTS[pi], ptrig_pass=float(D['ptrig']), n_tones=len(T['tones']),
                n_scored=sum(r['scored'] for r in rows), n_rec6=sum(r.get('rec6', False) for r in rows), tones=rows)


from concurrent.futures import ThreadPoolExecutor
os.makedirs('/dev/shm/p2/a2/c%d' % CI, exist_ok=True)
while True:
    todo = []
    for pi in range(5):
        done = [p for p in st['passes'] if p['pi'] == pi and 'error' not in p]
        ns = sum(p['n_scored'] for p in done)
        if ns < NSCORE:
            ks = {p['k'] for p in st['passes'] if p['pi'] == pi}
            k = max(ks) + 1 if ks else 0
            # estimate passes still needed
            per = (ns / len(done)) if done else None
            need = 1 if per is None else max(1, math.ceil((NSCORE - ns) / max(per, 1)))
            todo += [(pi, k + j) for j in range(min(need, NPAR))]
    if not todo:
        break
    errs = [p for p in st['passes'] if 'error' in p]
    if len(errs) > 6:
        raise SystemExit('too many failed passes: %s' % errs[-1])
    with ThreadPoolExecutor(NPAR) as ex:
        for r in ex.map(lambda a: one_pass(*a), todo[:NPAR]):
            st['passes'].append(r); save()
            print('pass', r.get('pi'), r.get('k'), r.get('n_scored'), r.get('n_rec6'), r.get('error'), flush=True)

# ---------------------------------------------------------------- 2. fractions, P90_vis
from scipy.stats import beta


def cp(k, n, cl=0.68):
    a = (1 - cl) / 2
    lo = beta.ppf(a, k, n - k + 1) if k > 0 else 0.0
    hi = beta.ppf(1 - a, k + 1, n - k) if k < n else 1.0
    return float(lo), float(hi)


fr = []
for pi, m in enumerate(MULTS):
    ps = [p for p in st['passes'] if p['pi'] == pi and 'error' not in p]
    n = sum(p['n_scored'] for p in ps); k = sum(p['n_rec6'] for p in ps)
    lo, hi = cp(k, n)
    # spectrum-domain prediction of the same fraction: the record curve p(f) = A Phi((ln f - mu)/s), f in P_trig units
    from scipy.stats import norm
    f_units = m * m6 * cvis / cvis      # injected power / P_trig in extracted units = m x m6 (c_vis cancels: vis vs vis)
    A, mu, s = float(wl['A']), float(wl['mu']), float(wl['s'])
    pred = A * norm.cdf((math.log(m * m6) - mu) / s)
    fr.append(dict(mult=m, n=n, k=k, frac=k / n if n else None, lo68=lo, hi68=hi, pred_spectrum_curve=pred))
st['fractions'] = fr
x = np.log(MULTS); y = np.array([f['frac'] for f in fr])
P90 = None
for i in range(4):
    if y[i] < 0.9 <= y[i + 1]:
        P90 = math.exp(x[i] + (0.9 - y[i]) / (y[i + 1] - y[i]) * (x[i + 1] - x[i])); break
if P90 is None and y[0] >= 0.9:
    P90 = 'below 0.7'
elif P90 is None:
    P90 = 'above 1.5'
st['P90_vis_over_pred'] = P90
if isinstance(P90, float):
    st['correction_rule'] = 'apply x%.3f' % P90 if abs(P90 - 1) > 0.10 else 'within 10 per cent: no correction'
elif P90 == 'above 1.5':
    st['correction_rule'] = 'limit > 1.5 x predicted: flag'
else:
    st['correction_rule'] = 'P90 below 0.7 x predicted (limit conservative): |ratio-1| > 0.10 -> apply ratio < 0.7 (report)'
save()
print(json.dumps(dict(fractions=fr, P90=P90, rule=st['correction_rule']), default=float))
