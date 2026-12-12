#!/usr/bin/env python3
"""P1 r42: SEGMENTED extraction -- the deposited sign-corrected extractor (seti_extract_t7.py with T7_SIGN=+1, which is
line-for-line code/pipeline_signfix/extraction/seti_extract_generic.py) applied to one time segment of an execution
block at a time, for blocks whose calibrated per-window data do not fit on the scratch disk at once.

The extractor works integration by integration (_do_block); the only block-wide quantities are the geometry
(reference field, star position at the block's mid-time, primary beam, longest baseline -> control annulus, probe
positions).  They are fixed ONCE, from the first segment and the ASDM metadata of the whole block (seg_meta.json:
time-weighted mid-time and per-field on-source time of every kept target row), and reused for every segment.  The
join step checks them against the joined data (actual mid-time, on-source time per field, longest baseline) and
records any difference; a different reference field is corrected exactly (it only rescales I and W).

  p1_extract_seg.py part    EB NPROC SEG GEOM_JSON PART_OUT     (env as for the extractor: SETI_MS = segment MS)
  p1_extract_seg.py join    EB GEOM_JSON PART1 [PART2 ...]      (writes products/<EB><SFX>_waterfall.npz + _srcspec.npz)
"""
import os
import sys
import json
import time

for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[_v] = '1'
import numpy as np

MODE = sys.argv[1]
EB = sys.argv[2]
BIN = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BIN)
_argv = sys.argv
sys.argv = [_argv[0], EB, _argv[3] if MODE == 'part' else '1']
import seti_extract_t7 as X  # noqa: E402  (module reads EB/NPROC/star from argv/env at import)
sys.argv = _argv
assert X.T7_SIGN == 1, 'segmented extraction is for the corrected sign only'
ARCSEC = X.ARCSEC


def _match_field(pc, fields, tol_rad=1e-7):
    for k, f in enumerate(fields):
        if abs(f['pc'][0] - pc[0]) < tol_rad and abs(f['pc'][1] - pc[1]) < tol_rad:
            return k
    return None


def part():
    nproc, seg, gpath, out = int(_argv[3]), _argv[4], _argv[5], _argv[6]
    t0 = time.time()
    X._FIELD_SPLIT_DONE = True            # fields are selected here, by the extractor's own rule, without a split
    freqs, chanw, pc_by_field, times, nrow, fieldrow, exprow = X.ms_meta()
    starts, stops, tstamps, fldblk, expblk = X.integration_blocks(times, fieldrow, exprow)
    dish_m, bmax_seg = X.array_geometry()
    fmed = float(np.median(freqs))
    pb = X.primary_beam_arcsec(fmed, dish_m)
    if not os.path.exists(gpath):
        meta = json.load(open(os.environ['P1_SEG_META'])) if os.environ.get('P1_SEG_META') else {}
        tmid = meta.get('tmid_asdm_s') or float(np.mean(tstamps))
        ton_asdm = {}
        for f in meta.get('fields', []):
            ton_asdm[(round(f['ra_rad'], 7), round(f['dec_rad'], 7))] = f['t_on_asdm_s']
        fields = []
        from casatools import table
        tb = table(); tb.open(X.MS + '/FIELD'); allpc = tb.getcol('PHASE_DIR')[:, 0, :]; tb.close()
        for fid in range(allpc.shape[1]):
            p = allpc[:, fid].copy()
            l_f, m_f, _ = X.star_lm(float(p[0]), float(p[1]), tmid)
            off = float(np.hypot(l_f, m_f) / ARCSEC)
            key = (round(float(p[0]) % (2 * np.pi), 7), round(float(p[1]), 7))
            key2 = (round(float(p[0]), 7), round(float(p[1]), 7))
            t_on = ton_asdm.get(key, ton_asdm.get(key2))
            if t_on is None:          # no ASDM estimate (should not happen): this segment's own on-source time
                t_on = X.on_source_time(tstamps[fldblk == fid], None if expblk is None else expblk[fldblk == fid])
            A = X._pb_response(off, pb)
            fields.append(dict(ms_fid0=fid, pc=[float(p[0]), float(p[1])], l=l_f, m=m_f, off=off, A=A,
                               t_on_geom=float(t_on), eff=A * A * float(t_on)))
        # extractor's field rule (FIELDSEL): reference = largest A^2 t among fields with A >= FIELD_MIN_PB_RESP;
        # keep the reference, same-pointing fields and offset fields with A >= FIELD_MIN_PB_RESP
        cand = [k for k, f in enumerate(fields) if f['A'] >= X.FIELD_MIN_PB_RESP] or \
            [min(range(len(fields)), key=lambda k: fields[k]['off'])]
        ref = max(cand, key=lambda k: (fields[k]['eff'], -fields[k]['off']))
        rra, rdec = fields[ref]['pc']
        for k, f in enumerate(fields):
            sep = float(np.hypot((f['pc'][0] - rra) * np.cos(rdec), f['pc'][1] - rdec) / ARCSEC)
            f['keep'] = bool(k == ref or sep <= X.FIELD_SAME_POS_FRAC * pb or f['A'] >= X.FIELD_MIN_PB_RESP)
        a_ref = fields[ref]['A'] or 1.0
        for f in fields:
            f['arel'] = f['A'] / a_ref
        syn = X.synth_beam_arcsec(fmed, bmax_seg)
        names, dl, dm, n_src = X.probe_positions(pb, syn_arcsec=syn)
        from star_lm_apparent import star_lm_report
        pc = fields[ref]['pc']
        rep = star_lm_report(float(pc[0]), float(pc[1]), tmid, X.STAR, syn_arcsec=syn)
        if not X.PX_ON:
            for _k in ('plx_dl_arcsec', 'plx_dm_arcsec', 'plx_offset_arcsec', 'plx_offset_beams'):
                if _k in rep:
                    rep[_k] = 0.0
            rep['loss_gaussian'] = 1.0
            rep['l_app_arcsec'] = rep['l_bary_arcsec']
            rep['m_app_arcsec'] = rep['m_bary_arcsec']
        _, _, csky = X.star_lm(float(pc[0]), float(pc[1]), tmid)
        if float(np.hypot(fields[ref]['l'], fields[ref]['m']) / ARCSEC) > 2 * pb:
            print(f'[{EB}] FATAL: star >2 primary beams from the phase centre', flush=True)
            sys.exit(1)
        geom = dict(eb=EB, seg_defining=seg, tmid=tmid, tmid_source='asdm' if meta.get('tmid_asdm_s') else 'segment',
                    dish_m=dish_m, bmax_geom=bmax_seg, pb_arcsec=pb, syn_arcsec=syn, fmed=fmed, ref=ref,
                    fields=fields, names=list(names), dl=list(map(float, dl)), dm=list(map(float, dm)), n_src=int(n_src),
                    rep={k: (float(v) if isinstance(v, (int, float, np.floating)) else v) for k, v in rep.items()},
                    t1_ra=float(csky.ra.deg), t1_dec=float(csky.dec.deg), star_name=X.STAR_NAME,
                    parallax=X.STAR['parallax'], parallax_err=X.STAR['parallax_err'], pos_convention=X.PX_CONV,
                    nch=int(len(freqs)), f0=float(freqs[0]), chanw=float(chanw))
        json.dump(geom, open(gpath + '.tmp', 'w'), indent=1)
        os.replace(gpath + '.tmp', gpath)
        print(f'[{EB}] geometry fixed by segment {seg}: ref field {ref} (A {fields[ref]["A"]:.3f}), '
              f'{sum(f["keep"] for f in fields)} of {len(fields)} fields kept, pb {pb:.2f}", syn {syn:.3f}" '
              f'(B_max {bmax_seg:.0f} m), tmid {tmid:.1f} ({geom["tmid_source"]})', flush=True)
    geom = json.load(open(gpath))
    assert geom['nch'] == len(freqs) and abs(geom['f0'] - float(freqs[0])) < 1.0, 'segment spectral axis differs'
    fields = geom['fields']
    dl, dm = np.array(geom['dl']), np.array(geom['dm'])
    # this segment's MS field ids -> geometry fields (by phase centre)
    from casatools import table
    tb = table(); tb.open(X.MS + '/FIELD'); allpc = tb.getcol('PHASE_DIR')[:, 0, :]; tb.close()
    fmap = {}
    for fid in np.unique(fldblk):
        k = _match_field([float(allpc[0, fid]), float(allpc[1, fid])], fields)
        if k is None:
            raise SystemExit(f'[{EB}] FATAL: segment {seg} has a field (MS id {fid}) not in the block geometry')
        fmap[int(fid)] = k
    lm_by_field, starlm_by_field, arel = {}, {}, {}
    for fid, k in fmap.items():
        f = fields[k]
        lm_by_field[fid] = (f['l'] + dl * ARCSEC, f['m'] + dm * ARCSEC)
        starlm_by_field[fid] = (f['l'], f['m'])
        arel[fid] = f['arel']
    keep_int = np.array([fields[fmap[int(f)]]['keep'] for f in fldblk], dtype=bool)
    tb = table(); tb.open(X.MS, nomodify=True); has_wspec = 'WEIGHT_SPECTRUM' in tb.colnames(); tb.close()
    t0ref = float(tstamps[0])
    idx_keep = np.flatnonzero(keep_int)
    tasks = [(int(starts[i]), int(stops[i]), j, float(tstamps[i]) - t0ref, int(fldblk[i])) for j, i in enumerate(idx_keep)]
    nint = len(tasks)
    npos, nch = len(dl), len(freqs)
    I = np.zeros((nint, npos, nch), dtype=np.float32)
    W = np.zeros((nint, nch), dtype=np.float32)
    import multiprocessing as mp
    with mp.get_context('fork').Pool(nproc, initializer=X._init,
                                     initargs=(freqs, lm_by_field, X.MS, starlm_by_field, None, has_wspec, arel)) as pool:
        for idx, blk, wsum in pool.imap_unordered(X._do_block, tasks, chunksize=1):
            I[idx] = blk
            W[idx] = wsum
    np.savez(out + '.tmp.npz', I=I, W=W, times=tstamps[idx_keep], field_geom=np.array([fmap[int(f)] for f in fldblk[idx_keep]], dtype=np.int32),
             expos=(np.zeros(0) if expblk is None else expblk[idx_keep].astype(np.float64)), bmax_seg=bmax_seg,
             n_int_dropped=int((~keep_int).sum()), freqs=freqs, has_wspec=has_wspec)
    os.replace(out + '.tmp.npz', out)
    print(f'[{EB}] segment {seg}: {nint} integrations ({int((~keep_int).sum())} in discarded fields), '
          f'B_max {bmax_seg:.0f} m, {time.time() - t0:.0f} s -> {out}', flush=True)


def join():
    gpath, parts = _argv[3], _argv[4:]
    geom = json.load(open(gpath))
    fields = geom['fields']
    P = [np.load(p) for p in parts]
    order = np.argsort([float(z['times'][0]) if len(z['times']) else 1e30 for z in P])
    P = [P[k] for k in order if len(P[k]['times'])]
    tst = np.concatenate([z['times'] for z in P])
    fg = np.concatenate([z['field_geom'] for z in P])
    assert np.all(np.diff(tst) >= -1e-6), 'segments overlap in time'
    key = np.unique(np.stack([tst, fg.astype(float)]), axis=1)
    assert key.shape[1] == len(tst), 'duplicate (time, field) integrations across segments'
    hasexp = all(len(z['expos']) == len(z['times']) for z in P)
    expblk = np.concatenate([z['expos'] for z in P]) if hasexp else None
    nint = len(tst)
    npos, nch = P[0]['I'].shape[1], P[0]['I'].shape[2]
    I = np.empty((nint, npos, nch), dtype=np.float32)
    W = np.empty((nint, nch), dtype=np.float32)
    o = 0
    for z in P:
        n = len(z['times'])
        I[o:o + n] = z['I']
        W[o:o + n] = z['W']
        o += n
    del P
    # ---- checks of the fixed geometry against the joined data
    bmax_all = max(float(np.load(p)['bmax_seg']) for p in parts)
    syn_all = X.synth_beam_arcsec(geom['fmed'], bmax_all)
    ann_geom = max(0.14 * geom['pb_arcsec'], X.ANN_SYN_FACTOR * geom['syn_arcsec']) if geom['syn_arcsec'] else 0.14 * geom['pb_arcsec']
    ann_all = max(0.14 * geom['pb_arcsec'], X.ANN_SYN_FACTOR * syn_all) if syn_all else 0.14 * geom['pb_arcsec']
    tmid_all = float(np.mean(tst))
    ton_act = {int(k): float(X.on_source_time(tst[fg == k], None if expblk is None else expblk[fg == k])) for k in np.unique(fg)}
    cand = [k for k in ton_act if fields[k]['A'] >= X.FIELD_MIN_PB_RESP] or list(ton_act)
    ref_act = int(max(cand, key=lambda k: (fields[k]['A'] ** 2 * ton_act[k], -fields[k]['off'])))
    ref = geom['ref']
    kscale = 1.0
    if ref_act != ref:
        # every pointing is on the reference field's flux scale: changing the reference multiplies I by
        # A_ref_new/A_ref_old and W by its inverse square (exact)
        kscale = fields[ref_act]['A'] / fields[ref]['A']
        I *= np.float32(kscale)
        W /= np.float32(kscale ** 2)
        ref = ref_act
    check = dict(n_segments=len(parts), bmax_geom=float(geom['bmax_geom']), bmax_all=float(bmax_all), ann_inner_geom=ann_geom,
                 ann_inner_all=ann_all, annulus_identical=bool(abs(ann_geom - ann_all) < 1e-9),
                 tmid_geom=geom['tmid'], tmid_all=tmid_all, tmid_diff_s=tmid_all - geom['tmid'],
                 ref_geom=geom['ref'], ref_actual=ref_act, ref_rescale=kscale,
                 t_on_geom={str(k): fields[k]['t_on_geom'] for k in range(len(fields))},
                 t_on_actual={str(k): v for k, v in ton_act.items()})
    print(f'[{EB}] JOIN {len(parts)} segments, {nint} integrations; checks {json.dumps(check)}', flush=True)
    rf = fields[ref]
    pc = np.array(rf['pc'])
    on_source_s = X.on_source_time(tst, expblk)
    kept = sorted(k for k in range(len(fields)) if fields[k]['keep'])
    arel_now = {k: fields[k]['A'] / (rf['A'] or 1.0) for k in range(len(fields))}
    rep = geom['rep']
    extra = dict(
        expos=(np.zeros(0) if expblk is None else expblk.astype(np.float64)),
        field_id=fg.astype(np.int32),
        pb_resp_rel=np.array([arel_now[int(f)] for f in fg], dtype=np.float64),
        on_source_s=float(on_source_s), ref_field=int(ref), n_fields=int(len(kept)),
        field_ids=np.array(kept, dtype=np.int32),
        field_on_source_s=np.array([ton_act.get(k, 0.0) for k in kept]),
        field_offset_arcsec=np.array([fields[k]['off'] for k in kept]),
        field_pb_resp=np.array([fields[k]['A'] for k in kept]),
        extract_version='r8-multifield-parallax-20260926+P1r42-segmented',
        pos_convention=geom['pos_convention'],
        plx_dl_arcsec=rep['plx_dl_arcsec'], plx_dm_arcsec=rep['plx_dm_arcsec'],
        plx_offset_arcsec=rep['plx_offset_arcsec'], plx_offset_beams=rep.get('plx_offset_beams', np.nan),
        plx_loss_gaussian=rep.get('loss_gaussian', np.nan),
        l_bary_arcsec=rep['l_bary_arcsec'], m_bary_arcsec=rep['m_bary_arcsec'],
        l_app_arcsec=rep['l_app_arcsec'], m_app_arcsec=rep['m_app_arcsec'],
        segmented=True, segment_check=json.dumps(check))
    freqs = np.load(parts[0])['freqs']
    names = np.array(geom['names'])
    n_src = geom['n_src']
    common = dict(W=W, times=tst, freqs=freqs, chanw=geom['chanw'],
                  phase_ra=pc[0], phase_dec=pc[1], l_star=rf['l'], m_star=rf['m'],
                  pb_arcsec=geom['pb_arcsec'], dish_m=geom['dish_m'], bmax_m=bmax_all,
                  syn_arcsec=geom['syn_arcsec'], ann_syn_factor=X.ANN_SYN_FACTOR, star_name=geom['star_name'],
                  t1_ra=geom['t1_ra'], t1_dec=geom['t1_dec'], parallax=geom['parallax'],
                  parallax_err=geom['parallax_err'])
    OUT = f'{X.TARGET_DIR}/products/{EB}{X._SFX}_waterfall.npz'
    np.savez_compressed(OUT, I=I, names=names, dl=np.array(geom['dl']), dm=np.array(geom['dm']), n_src=n_src,
                        **common, **extra)
    ctrl0 = n_src
    nct = I.shape[1] - ctrl0
    sidx = ctrl0 + np.linspace(0, nct - 1, min(8, nct)).astype(int)
    SRC = f'{X.TARGET_DIR}/products/{EB}{X._SFX}_srcspec.npz'
    np.savez_compressed(SRC, I_star=I[:, 0, :], I_control_sample=I[:, sidx, :], control_sample_names=names[sidx],
                        **common, **extra)
    json.dump(check, open(f'{X.TARGET_DIR}/products/{EB}{X._SFX}_segcheck.json', 'w'), indent=1)
    print(f'[{EB}] EXTRACT COMPLETE (segmented) -> {OUT}', flush=True)


if __name__ == '__main__':
    part() if MODE == 'part' else join()
