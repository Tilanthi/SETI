#!/usr/bin/env python3
"""r56-L FREQCHK (rules C56-FREQ, L56-F2/F3/F4) on server, READ-ONLY on the record injections and products.
For each selected window: the record injection npz (f, x0, d, rec6, ploc_rel, edge, ...) + the window's own products through the record
r2_inj prepare() (unchanged import) -> track x(t) = x0 + sgn d dt/chanw over the good integrations -> class EDGE (edge<0) / FLAG (>=10 %
of track cells in line-masked channels or invvar=0) / U. Also: full-sample refit of the local curve (record fit code copied verbatim,
check vs the record curve) and the half-A (even index) refit for the held-out test.
Usage: freq_cls_hyd.py SELECTED.json OUTDIR WORKER NWORKERS
"""
import glob, json, math, os, sys
for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_v, '1')
import numpy as np
from scipy.optimize import minimize
from scipy.stats import norm

S = '<data>/SETI'
sys.path.insert(0, S + '/r43/rawa/R2/code')
import r2_inj  # noqa: E402  record code (prepare, mask_channels)

SEL, OUTD, WK, NW = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
os.makedirs(OUTD, exist_ok=True)
DIRS = [(S + '/r43/rawa/R2/out/inj/main_*.npz', S + '/r43/rawa/R2/out/windows_config.json'),
        (S + '/r43/rawa/R2/rb/out/inj/coarse_*.npz', S + '/r43/rawa/R2/rb/out/windows_config_B.json'),
        (S + '/r55/c/out/inj/coarse_*.npz', S + '/r43/rawa/R2/rb/out/windows_config_B.json'),
        (S + '/r55/c/out/vma_inj/coarse_*.npz', S + '/r55/c/X/vma_config.json')]
sel = json.load(open(SEL))
mine = [k for j, k in enumerate(sel) if j % NW == WK]
IDX = {}
for pat, cfgp in DIRS:
    for p in sorted(glob.glob(pat)):
        try:
            mt = json.loads(str(np.load(p)['meta']))
        except Exception:
            continue
        if mt['key'] in mine and not mt.get('ladder') and not mt.get('allchan') and mt.get('mode', 'star') == 'star':
            IDX.setdefault(mt['key'], []).append((p, cfgp))


# ---- record fit code (r2_fit.py nll / iso90 / fit, copied verbatim)
def iso90(f, y, q=0.9):
    o = np.argsort(f)
    fs, ys = f[o], y[o].astype(float)
    vals, wts, ends = [], [], []
    for v in ys:
        vals.append(v); wts.append(1.0); ends.append(len(ends))
        while len(vals) > 1 and vals[-2] > vals[-1]:
            v2, w2 = vals.pop(), wts.pop(); ends.pop()
            vals[-1] = (vals[-1] * wts[-1] + v2 * w2) / (wts[-1] + w2); wts[-1] += w2
    fit_ = np.repeat(vals, np.array(wts, int))
    k = np.flatnonzero(fit_ >= q)
    return float(fs[k[0]]) if k.size else float('inf')


def nll(th, lf, y):
    mu, s, A = th
    p = np.clip(A * norm.cdf((lf - mu) / s), 1e-9, 1 - 1e-9)
    return -np.sum(y * np.log(p) + (1 - y) * np.log(1 - p))


def fit(f, y, th0=None):
    lf = np.log(f)
    y = y.astype(float)
    starts = [] if th0 is None else [tuple(th0)]
    if y.any() and not y.all():
        m50 = iso90(f, y, 0.5)
        mu0 = math.log(m50) if np.isfinite(m50) else float(np.median(lf))
    else:
        mu0 = float(np.median(lf))
    for s0 in (0.08, 0.15, 0.3, 0.6):
        starts.append((mu0, s0, 0.999))
    best = None
    for st in starts:
        r = minimize(nll, st, args=(lf, y), method='L-BFGS-B', bounds=[(-3, 5), (0.02, 2.0), (0.3, 1.0)])
        if best is None or r.fun < best.fun:
            best = r
    return best.x


log = open(os.path.join(OUTD, 'worker%d.log' % WK), 'a')
for key in mine:
    if key not in IDX:
        print('MISSING', key, file=log, flush=True); continue
    if len(IDX[key]) > 1:
        print('MULTI', key, [p for p, _ in IDX[key]], file=log, flush=True)
    p, cfgp = IDX[key][0]
    z = np.load(p)
    C = json.load(open(cfgp))
    cfg = C['windows'][key]
    D = r2_inj.prepare(cfg, C['mask_intervals'], 'star')
    nch, dt, chanw, sgn = D['nch'], D['dt'], D['chanw'], D['sgn']
    bad = (D['invvar'] == 0)                       # (nint, nch) zero-weight cells
    msk = D['masked']
    x0, d = z['x0'], z['d']
    n = x0.size
    ff = np.zeros(n); fm = np.zeros(n); fz = np.zeros(n); fo = np.zeros(n)
    tt = np.arange(dt.size)
    for j in range(n):
        x = x0[j] + sgn * d[j] * dt / chanw
        c = np.floor(x + 0.5).astype(int)
        out = (c < 0) | (c >= nch)
        cc = np.clip(c, 0, nch - 1)
        mm = msk[cc] & ~out
        zz = bad[tt, cc] & ~out & ~msk[cc]
        fo[j] = out.mean(); fm[j] = mm.mean(); fz[j] = zz.mean(); ff[j] = (mm | zz).mean()
    edge = z['edge'] < 0
    cls = np.where(edge, 2, np.where(ff >= 0.10, 1, 0))      # 0 U, 1 FLAG, 2 EDGE
    f, pl, rec6 = z['f'], z['ploc_rel'], z['rec6'].astype(bool)
    fl = f / pl
    th_full = fit(fl, rec6)
    ia = np.arange(n) % 2 == 0
    th_A = fit(fl[ia], rec6[ia])
    c0 = np.floor(x0 + 0.5).astype(int)
    nu_star = D['nu_star'][np.clip(c0, 0, nch - 1)]
    span = float(dt.max() - dt.min())
    np.savez_compressed(os.path.join(OUTD, 'cls_%s.npz' % key.replace('|', '_').replace(' ', '')),
                        key=key, npz=p, f=f, ploc_rel=pl, rec6=rec6, x0=x0, d=d, edge=z['edge'], cls=cls, frac_flag=ff, frac_mask=fm,
                        frac_zero=fz, frac_out=fo, nu_star=nu_star, c0=c0, nch=nch, chanw=chanw, span=span, ptrig=D['ptrig'],
                        dmax=D['dmax'], th_full=th_full, th_A=th_A, masked_frac=float(msk.mean()), zero_frac=float(bad.mean()))
    print('DONE', key, n, 'U/FLAG/EDGE', [int((cls == k).sum()) for k in (0, 1, 2)], 'span %.0f s' % span,
          'fit', np.round(th_full, 4).tolist(), file=log, flush=True)
print('WORKER_END', file=log, flush=True)
