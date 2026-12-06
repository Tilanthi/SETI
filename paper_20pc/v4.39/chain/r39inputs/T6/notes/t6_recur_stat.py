#!/usr/bin/env python3
r"""[T6 r39 copy: only resolve() extended to accept absolute hyd paths]
r37-A1: the STATIONARY repeat reader (ChatGPT R1-1, Glenn A1).

The v4.36 recurrence reader (`chain/r10inputs/r10_recur_all.py`, frozen copy
`r19host/frozen/r10_recur_all.py`) reads each repeat window along a track that
starts at the predicted channel at the block's FIRST integration and then
follows the DISCOVERY's fitted topocentric drift, scaled by f_here/f_event
(`Prep.at(ch, dr)` with `dr = drift_event * f_here/f_event`).  It also takes
the observatory velocity as ONE scalar per block (`r8_window.bary_kms`, the
barycentric+rotation correction at the block's mid-time).  An emitter at rest
in the star's frame has ZERO stellar-frame drift; its topocentric frequency
follows only the observatory's own line-of-sight motion (Earth orbit +
rotation) during the block.

This reader keeps every other step of the frozen reader (same products, same
edge trim, same 65-channel median baseline, same inverse-variance weights from
`search.npz` sigma, same star + retained control positions, same
one-window-per-block choice = finest channel, same per-crossing combination)
and changes only the TRACK:

  f_stel   = f_event / (1 - (v_sys - v_corr_disc(t_first))/c)        [primary]
  f_here_t = f_stel  * (1 - (v_sys - v_corr_rep(t))/c)    for EVERY repeat
             integration t, v_corr from astropy radial_velocity_correction
             (barycentric, ALMA site, so orbit + rotation) at that time
  channel_t = nearest channel to f_here_t;  stack I[t, :, channel_t] * iv

`f_event` is the crossing's labelled frequency, which is the frequency of the
discovery's drifting track at its FIRST integration (the de-drifted stack is
anchored on t_first: `dt = times - times[0]`), so the primary choice carries
the labelled frequency to the star frame at the discovery's first
integration.  Sensitivity readings:
  (a) f_stel_mid : the discovery track's frequency at the discovery mid-time,
      f_event + drift*(t_mid - t_first), carried with v_corr(t_mid);
  (b) swept      : every stellar-frame frequency the discovery track swept
      (per-integration f_event + drift*dt carried with v_corr(t)), sampled at
      one repeat channel; the combined reading with the largest |T_rep|.
The old reading (discovery drift, scalar mid-time v_corr) is recomputed in the
same pass under keys `disc_*` and reproduced against the published record.

Read-only on the products.  Usage:
  r37_recur_stat.py <plan.json> <out.json> [--vsys-extra f.json] [--old-ref recur.json]
"""
import json
import math
import os
import sys
import time
from collections import defaultdict

for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
           'NUMEXPR_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'):
    os.environ[_v] = '2'
import numpy as np

SETI = '/data/work/astra-pa/SETI'
A1 = SETI + '/r37/a1'   # T6: discovery products of the census crossings are read from the r37-A1 copies
sys.path.insert(0, SETI + '/r8')
from r8_window import Window, spectral_baseline, bary_kms, MEDWIN  # noqa

C = 299792.458
TRIG = 5.0
POS_TOL = 2.0
VSYS = json.load(open(SETI + '/r8/starrv_v409.json'))
if '--vsys-extra' in sys.argv:
    _X = sys.argv[sys.argv.index('--vsys-extra') + 1]
    VSYS = dict(VSYS)
    VSYS.update(json.load(open(_X)))
PLANP, OUTP = sys.argv[1], sys.argv[2]

# stems: /data/SETI/... lives on hyd under SETI; everything else was copied
# from astra-climate (rsync fetchagi) under A1/data/<absolute path>.  One
# product (GL 3379 X899 spw3, /tmp/r29_extract/targets_F) no longer exists on
# astra-climate; its SETI/targets copy is used and checked by reproducing the
# published reading (see A1_repeat.md).
SUBST = {
    '/tmp/r29_extract/targets_F/GL_3379__Gaia_DR3_3316364602541746048__B6_EB_X899/products/A002_Xdb3eb4_X899_spw3':
    SETI + '/targets/GL_3379__Gaia_DR3_3316364602541746048__B6_EB_X899/products/A002_Xdb3eb4_X899_spw3',
}


def resolve(stem):
    # T6: absolute hyd paths (new products under r39/T6 or SETI/targets) are used as they are
    if stem.startswith(SETI + '/'):
        return stem
    if stem in SUBST:
        return SUBST[stem]
    if stem.startswith('/data/SETI/'):
        return SETI + stem[len('/data/SETI'):]
    return A1 + '/data' + stem


def bary_t(ra, dec, times):
    """Per-integration barycentric correction (km/s), ALMA site: the same
    call as r8_window.bary_kms but evaluated at every time stamp."""
    from astropy.time import Time
    from astropy.coordinates import SkyCoord, EarthLocation
    import astropy.units as u
    ALMA = EarthLocation.from_geodetic(lon=-67.7548 * u.deg,
                                       lat=-23.0294 * u.deg, height=5058 * u.m)
    t = Time(np.asarray(times) / 86400.0, format='mjd', scale='utc')
    c = SkyCoord(ra=ra * u.deg, dec=dec * u.deg, frame='icrs')
    return np.asarray(c.radial_velocity_correction(
        kind='barycentric', obstime=t, location=ALMA).to(u.km / u.s).value,
        dtype=np.float64)


def sep_arcsec(a, b):
    ra1, d1 = math.radians(a[0]), math.radians(a[1])
    ra2, d2 = math.radians(b[0]), math.radians(b[1])
    c = (math.sin(d1) * math.sin(d2)
         + math.cos(d1) * math.cos(d2) * math.cos(ra1 - ra2))
    return math.degrees(math.acos(max(-1.0, min(1.0, c)))) * 3600.0


class Prep:
    """One window, baselined once (verbatim from r10_recur_all.Prep), plus
    the per-integration observatory velocity."""

    def __init__(self, stem, inject=None):
        self.stem = stem
        self.w = w = Window(resolve(stem))
        I = np.nan_to_num(np.asarray(w.I, dtype=np.float32))
        if inject is not None:
            I = I + inject
        self.I = I - spectral_baseline(I, MEDWIN)
        iv = 1.0 / np.asarray(w.sigma, dtype=np.float64) ** 2
        iv[~np.isfinite(iv)] = 0.0
        self.iv = iv
        self.dt = w.times - w.times[0]
        self.sign = 1.0 if w.freqs[-1] >= w.freqs[0] else -1.0
        self.df = float(w.freqs[1] - w.freqs[0])
        z = np.load(resolve(stem) + '_srcspec.npz', allow_pickle=True)
        self.ra = float(z['t1_ra'])
        self.dec = float(z['t1_dec'])
        self.prod_star = str(z['star_name'])
        self.v_corr = bary_kms(self.ra, self.dec, w.times)      # scalar, frozen
        self.v_t = bary_t(self.ra, self.dec, w.times)           # per integration
        s = np.load(resolve(stem) + '_search.npz', allow_pickle=True)
        self.best_drift = np.asarray(s['best_drift'])
        self.t_start = float(w.times.min())
        self.t_end = float(w.times.max())
        self.nch = self.I.shape[2]

    # ---- the frozen reading: start channel + constant drift
    def at(self, ch, drift):
        sh = np.rint(self.sign * drift * self.dt / self.w.chanw).astype(np.int64)
        return self.track(ch + sh)

    # ---- any per-integration channel track
    def track(self, chans):
        num = np.zeros(self.I.shape[1])
        den = 0.0
        nused = 0
        for t in range(self.I.shape[0]):
            j = int(chans[t])
            if 0 <= j < self.nch:
                num += self.I[t, :, j] * self.iv[t, j]
                den += self.iv[t, j]
                nused += 1
        if den <= 0:
            return None
        a = num / den
        s = 1.0 / math.sqrt(den)
        return a, s, a / s, nused

    def chan_of(self, f):
        """nearest channel index of frequency/ies f (may lie outside)."""
        return np.rint((np.asarray(f, dtype=np.float64) - self.w.freqs[0])
                       / self.df).astype(np.int64)

    def stat_track(self, f_stel, vs):
        f_t = f_stel * (1.0 - (vs - self.v_t) / C)
        return f_t, self.chan_of(f_t)


def comb(rs, S, key_a='amp_mJy', key_s='sig_mJy', key_T='T_matched'):
    if not rs:
        return None
    w_ = np.array([1.0 / r[key_s] ** 2 for r in rs])
    am = np.array([r[key_a] for r in rs])
    sb = float(1.0 / math.sqrt(w_.sum()))
    ab = float((am * w_).sum() / w_.sum())
    return dict(n=len(rs), abar_mJy=ab, sbar_mJy=sb, T_if_persistent=S / sb,
                exclusion_sigma=(S - ab) / sb, T_rep=ab / sb,
                T_max=max(r[key_T] for r in rs),
                T_median=float(np.median([r[key_T] for r in rs])))


def main():
    t0 = time.time()
    P = json.load(open(PLANP))
    plan = P['plan']
    groups = []
    for c in plan:
        if c['status'] != 'ok':
            continue
        pos = (c['discovery']['ra_deg'], c['discovery']['dec_deg'])
        for g in groups:
            if sep_arcsec(pos, g['pos']) <= POS_TOL:
                g['cross'].append(c)
                break
        else:
            groups.append(dict(pos=pos, cross=[c]))
    print('%d testable crossings in %d position groups'
          % (sum(len(g['cross']) for g in groups), len(groups)), flush=True)
    rows, out_cross, vsys_missing = [], {}, set()
    for g in groups:
        starname = g['cross'][0]['star']
        vs = VSYS.get(starname)
        if vs is None:
            vs = VSYS.get(starname.replace('HD ', 'HD'))
        if vs is None:
            vsys_missing.add(starname)
            vs = 0.0
        print('\n=== %s (%d crossings, v_sys %+.3f)' % (starname, len(g['cross']), vs), flush=True)
        disc = {}
        for c in g['cross']:
            st = c['discovery']['stem']
            if st not in disc:
                disc[st] = Prep(st)
            p = disc[st]
            f_ev = c['freq_GHz'] * 1e9
            ch1 = int(np.argmin(np.abs(p.w.freqs - f_ev)))
            dr = float(p.best_drift[0, ch1])
            a, sg, T, nu = p.at(ch1, dr)
            tpub = float(p.w.best_src_pub[0, ch1])
            rel = abs(T[0] - tpub) / max(abs(tpub), 1e-12)
            # the discovery track in topocentric frequency, per integration
            f_trk = f_ev + dr * p.dt
            fst_t = f_trk / (1.0 - (vs - p.v_t) / C)
            imid = int(np.argmin(np.abs(p.w.times - 0.5 * (p.t_start + p.t_end))))
            v_mid = float(bary_t(p.ra, p.dec, np.array([0.5 * (p.t_start + p.t_end)]))[0])
            c['_disc'] = dict(
                stem=st, chan=ch1, f_chan_GHz=float(p.w.freqs[ch1]) / 1e9,
                drift_Hz_s=dr, v_corr_kms=p.v_corr,
                v_corr_first_kms=float(p.v_t[0]), v_corr_last_kms=float(p.v_t[-1]),
                v_corr_mid_kms=v_mid,
                f_stel_frozen_Hz=f_ev / (1.0 - (vs - p.v_corr) / C),
                f_stel_first_Hz=f_ev / (1.0 - (vs - p.v_t[0]) / C),
                f_stel_mid_Hz=(f_ev + dr * 0.5 * (p.t_end - p.t_start)) / (1.0 - (vs - v_mid) / C),
                f_stel_swept_lo_Hz=float(fst_t.min()), f_stel_swept_hi_Hz=float(fst_t.max()),
                amp_mJy=float(a[0]) * 1e3, sig_mJy=float(sg) * 1e3,
                t_start_mjdsec=p.t_start, t_end_mjdsec=p.t_end,
                dur_s=p.t_end - p.t_start, n_int=int(len(p.w.times)), n_int_used=nu,
                chanw_Hz=p.w.chanw, T_matched=float(T[0]), T_bestdrift_pub=tpub,
                gate_rel=rel, gate_ok=bool(rel < 1e-3),
                rms_combined_mJy=float(p.w.res['rms_combined_mJy']),
                on_source_s=float(p.w.res['on_source_s']),
                ra=p.ra, dec=p.dec, v_sys=vs)
            print('  %-4s disc ch %5d drift %+9.1f T %.4f (pub %.4f rel %.1e) a %.3f+-%.3f mJy'
                  % (c['cid'], ch1, dr, T[0], tpub, rel, a[0] * 1e3, sg * 1e3), flush=True)
        disc.clear()
        want = defaultdict(list)
        allstems = set()
        for c in g['cross']:
            for r in c['repeats']:
                want[r['stem']].append(c)
                allstems.add((r['eb'], r['stem'], r['in_released_catalogue']))
        for eb2, stem2, inrel in sorted(allstems):
            try:
                p = Prep(stem2)
            except Exception as exc:
                for c in want[stem2]:
                    rows.append(dict(cid=c['cid'], eb=eb2, stem=stem2,
                                     status='load_failed', error=repr(exc)))
                print('   LOAD FAILED %s (%r)' % (stem2, exc), flush=True)
                continue
            pmj = any(r.get('pm_joined') for c in g['cross']
                      for r in c['repeats'] if r['stem'] == stem2)
            if sep_arcsec((p.ra, p.dec), g['pos']) > POS_TOL and not pmj:
                print('   POSITION MISMATCH %s' % stem2, flush=True)
                continue
            lo, hi = sorted((p.w.freqs[0], p.w.freqs[-1]))
            for c in want[stem2]:
                d = c['_disc']
                f_ev = c['freq_GHz'] * 1e9
                row = dict(cid=c['cid'], eb=eb2, stem=stem2,
                           spw=os.path.basename(stem2).split('_spw')[-1],
                           in_released_catalogue=inrel, chanw_Hz=p.w.chanw,
                           n_int=int(len(p.w.times)),
                           t_start_mjdsec=p.t_start, t_end_mjdsec=p.t_end,
                           sep_from_discovery_h=(p.t_start - d['t_start_mjdsec']) / 3600.0,
                           v_corr_kms=p.v_corr,
                           v_corr_first_kms=float(p.v_t[0]),
                           v_corr_last_kms=float(p.v_t[-1]),
                           rms_combined_mJy=float(p.w.res['rms_combined_mJy']),
                           window_peak_pub=float(p.w.res['star_peak_snr']),
                           n_ctrl_retained=int(p.I.shape[1] - 1),
                           prod_star=p.prod_star, ra=p.ra, dec=p.dec,
                           sep_from_group_arcsec=sep_arcsec((p.ra, p.dec), g['pos']))
                # ---- (0) the FROZEN reading, reproduced (discovery drift)
                f_here = d['f_stel_frozen_Hz'] * (1.0 - (vs - p.v_corr) / C)
                if lo - 0.5 * p.w.chanw <= f_here <= hi + 0.5 * p.w.chanw:
                    ch = int(np.argmin(np.abs(p.w.freqs - f_here)))
                    drt = d['drift_Hz_s'] * (f_here / f_ev)
                    got = p.at(ch, drt)
                    if got is not None:
                        a, sg, T, nu = got
                        row.update(disc_status='ok', disc_f_here_GHz=f_here / 1e9,
                                   disc_chan=ch, disc_drift_Hz_s=drt,
                                   disc_n_int_used=nu,
                                   disc_amp_mJy=float(a[0]) * 1e3,
                                   disc_sig_mJy=float(sg) * 1e3,
                                   disc_T_matched=float(T[0]),
                                   disc_T_bestdrift_pub=float(p.w.best_src_pub[0, ch]),
                                   disc_ctrl_T_max=float(T[1:].max()),
                                   disc_chan_span=float(drt * (p.t_end - p.t_start) / p.w.chanw))
                    else:
                        row['disc_status'] = 'no_weight_at_cell'
                else:
                    row['disc_status'] = 'registered_cell_outside_window'
                # ---- (1) the STATIONARY reading (primary f_stel)
                for tag, fst in (('', d['f_stel_first_Hz']), ('mid_', d['f_stel_mid_Hz'])):
                    f_t, j_t = p.stat_track(fst, vs)
                    inside = (lo - 0.5 * p.w.chanw <= np.median(f_t) <= hi + 0.5 * p.w.chanw)
                    got = p.track(j_t) if inside else None
                    if got is None:
                        row[tag + 'status'] = ('registered_cell_outside_window'
                                               if not inside else 'no_weight_at_cell')
                        continue
                    a, sg, T, nu = got
                    j0 = int(np.clip(j_t[0], 0, p.nch - 1))
                    slope = float(np.polyfit(p.w.times - p.t_start, f_t, 1)[0]) if len(f_t) > 2 else 0.0
                    row.update({tag + 'status': 'ok',
                                tag + 'f_here_first_GHz': float(f_t[0]) / 1e9,
                                tag + 'f_here_last_GHz': float(f_t[-1]) / 1e9,
                                tag + 'chan_first': int(j_t[0]), tag + 'chan_last': int(j_t[-1]),
                                tag + 'n_chan_visited': int(len(np.unique(j_t))),
                                tag + 'track_drift_Hz_s': slope,
                                tag + 'track_chan_span': float((f_t[-1] - f_t[0]) / abs(p.df)),
                                tag + 'n_int_used': nu,
                                tag + 'amp_mJy': float(a[0]) * 1e3,
                                tag + 'sig_mJy': float(sg) * 1e3,
                                tag + 'T_matched': float(T[0]),
                                tag + 'T_bestdrift_pub': float(p.w.best_src_pub[0, j0]),
                                tag + 'ctrl_T_max': float(T[1:].max()),
                                tag + 'dchan_from_sky': float((f_t[0] - f_ev) / p.w.chanw)})
                # ---- (2) swept: every stellar-frame frequency the discovery
                # track swept, one repeat channel apart
                flo, fhi = d['f_stel_swept_lo_Hz'], d['f_stel_swept_hi_Hz']
                nk = int(math.ceil((fhi - flo) / p.w.chanw)) + 1
                sw = []
                for k in range(nk):
                    fst = flo + k * p.w.chanw * (1.0 if fhi >= flo else -1.0)
                    f_t, j_t = p.stat_track(fst, vs)
                    if not (lo - 0.5 * p.w.chanw <= np.median(f_t) <= hi + 0.5 * p.w.chanw):
                        sw.append(None)
                        continue
                    got = p.track(j_t)
                    sw.append(None if got is None else
                              (float(got[0][0]) * 1e3, float(got[1]) * 1e3, float(got[2][0])))
                row['swept'] = dict(f_stel_lo_Hz=flo, step_Hz=p.w.chanw, readings=sw)
                rows.append(row)
            del p
        print('   %d repeat windows measured (%.0f s)' % (len(allstems), time.time() - t0), flush=True)

    # ---- per-crossing combination, one window per block (finest channel),
    # as the frozen reader; done for the stationary primary, mid, and frozen
    bycid = defaultdict(list)
    for r in rows:
        if r.get('status') == 'ok' or r.get('disc_status') == 'ok':
            bycid[r['cid']].append(r)
    for c in plan:
        if c['status'] != 'ok':
            out_cross[c['cid']] = dict({k: v for k, v in c.items() if k not in ('repeats', '_disc')},
                                       n_repeat_blocks_measured=0)
            continue
        d = c['_disc']
        oc = dict({k: v for k, v in c.items() if k not in ('repeats', '_disc')},
                  discovery=d, v_sys_kms=d['v_sys'],
                  n_repeat_blocks_planned=len(c['repeats']))
        for tag in ('', 'mid_', 'disc_'):
            got = [r for r in bycid.get(c['cid'], []) if r.get(tag + 'status') == 'ok']
            byeb = {}
            for r in got:
                o = byeb.get(r['eb'])
                if o is None or r['chanw_Hz'] < o['chanw_Hz']:
                    byeb[r['eb']] = r
            use = sorted(byeb.values(), key=lambda r: r['t_start_mjdsec'])
            oc[tag + 'blocks_eb'] = [r['eb'] for r in use]
            oc[tag + 'all_other'] = comb(use, d['amp_mJy'], tag + 'amp_mJy',
                                         tag + 'sig_mJy', tag + 'T_matched')
        out_cross[c['cid']] = oc
    res = dict(generator=os.path.basename(__file__), plan=os.path.abspath(PLANP),
               trigger=TRIG, pos_tol_arcsec=POS_TOL,
               vsys_missing=sorted(vsys_missing), n_crossings=len(plan),
               runtime_s=time.time() - t0, rows=rows, crossings=out_cross)
    json.dump(res, open(OUTP, 'w'), indent=1, default=float)
    print('\nwrote %s (%.0f s)' % (OUTP, time.time() - t0))


if __name__ == '__main__':
    main()
