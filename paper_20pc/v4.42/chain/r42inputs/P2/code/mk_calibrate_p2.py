"""Build bin/calibrate_p2.py from r1bin/calibrate_lean.py (R1 r40 lean chain, unchanged calibration content).
P2 changes (all behind env P2_CONT=1 except the path substitutions):
  * paths: CASASITECONFIG/T5 bin -> P2 locations; free-space check on the scratch volume
  * fetch plan: also keep the BDFs of OBSERVE_CHECK_SOURCE scans (P2_CHECK=1) -> check-source MS per spw with the
    delivered applycal call that selects the check field (last such call, as for the target)
  * continuum copies are also time-averaged (P2_TIMEBIN, default 20 s, within scans; smearing negligible);
  * never deferred; BDF batches of P2_BATCH_GB; per batch and spw: a channel-averaged copy (P2_NCH channels per spw,
    calibration applied on the fly, same callib) -> products/<EB>_spw<i>_cont.ms (target) and _chk.ms (check);
    full-resolution search MS only for spws listed in P2_FULL_FREQS (window lower edges, GHz)
  * disk estimate: peak = min(kept, batch) + full-resolution spws + 3 GB
"""
import os, re, sys
src = open(sys.argv[1]).read()
n0 = len(src)
def sub(old, new, count=1):
    global src
    assert src.count(old) >= 1, old[:80]
    src = src.replace(old, new) if count == 0 else src.replace(old, new, count)
sub("os.environ.setdefault('CASASITECONFIG', '/data/work/astra-pa/SETI/r39/T5/home/.casa/config.py')",
    "os.environ.setdefault('CASASITECONFIG', '/data/paper_build/r42/p2/home/.casa/config.py')")
sub("def free_bytes(path='/data'):", "def free_bytes(path=os.environ.get('P2_SCRATCH', '/dev/shm')):")
sub("'/data/work/astra-pa/SETI/r39/T5/bin'):", "'/data/paper_build/r42/p2/code/bin'):", 0)
# ---- check-source BDFs in the plan
sub("""    pl = F.plan([str(i) for i in _tids])
""", """    pl = F.plan([str(i) for i in _tids])
    P2 = os.environ.get('P2_CONT') == '1'
    CHK_IDS, CHK_NAMES = [], []
    if P2 and os.environ.get('P2_CHECK', '1') == '1':
        _chk = [r for r in F.rows if 'OBSERVE_CHECK_SOURCE' in r['intent']]
        if _chk:
            F.want_bdf |= {r['bdf'] for r in _chk}
            CHK_IDS = sorted({int(r['fid'].replace('Field_', '')) for r in _chk})
            CHK_NAMES = sorted({r['field'] for r in _chk})
            pl['scans'] = sorted(set(pl['scans']) | {r['scan'] for r in _chk})
            log(f'  P2 check source(s) {CHK_NAMES} ids {CHK_IDS}: {len(_chk)} BDFs added')
""")
# ---- disk estimate in P2 mode
sub("""    if _defer and _pk_defer > _maxpk and _pk_batch <= _maxpk:""",
"""    if P2:
        _full = [float(x) for x in os.environ.get('P2_FULL_FREQS', '').split(',') if x.strip()]
        _bt = float(os.environ.get('P2_BATCH_GB', '12'))
        _pk_p2 = min(_kept, _bt) + 3.0 + (2.0 * _kept * 0.5 * len(_full) / max(1, len(SPWS)) if _full else 0.0)
        log(f'  P2 disk estimate {_pk_p2:.1f} GB (batch {_bt} GB; full-res spws {_full})')
        json.dump(dict(raw_GB=_raw, kept_GB=_kept, peak_p2_GB=_pk_p2), open(f'{LOGD}/peak_estimate.json', 'w'))
        os.environ['R1_DEFER_TRANSFORM'] = '0'; os.environ['R1_BATCH_GB'] = str(_bt)
        if _pk_p2 > _maxpk:
            rec['errors'].append(f'{EB}: TOO_LARGE estimated peak {_pk_p2:.1f} GB > allowed {_maxpk:.1f} GB')
            json.dump(dict(raw_GB=_raw, kept_GB=_kept, peak_p2_GB=_pk_p2, allowed_GB=_maxpk), open(f'{LOGD}/TOO_LARGE.json', 'w'))
            continue
    elif _defer and _pk_defer > _maxpk and _pk_batch <= _maxpk:""")
# ---- callib for the check field
sub("""    if not n_cl:
        rec['errors'].append(f'{EB}: no applycal call for the target field'); continue
""", """    if not n_cl:
        rec['errors'].append(f'{EB}: no applycal call for the target field'); continue
    CALLIB_CHK = None
    if P2 and CHK_IDS:
        _mc = []
        for kw in _cap:
            flds = [x.strip().strip('"').strip("'") for x in str(kw.get('field', '')).split(',') if x.strip()]
            if flds and not (set(flds) & (set(CHK_NAMES) | {str(i) for i in CHK_IDS})):
                continue
            _mc.append(kw)
        if _mc:
            kw = _mc[-1]
            flds = [x.strip().strip('"').strip("'") for x in str(kw.get('field', '')).split(',') if x.strip()]
            CALLIB_CHK = f'{WORK}/{EB}.callib_chk.txt'
            if os.path.exists(CALLIB_CHK):
                os.remove(CALLIB_CHK)
            _a2c(CALLIB_CHK, append=False, field=','.join(str(i) for i in CHK_IDS) if flds else '', spw=kw.get('spw', ''),
                 gaintable=kw.get('gaintable', ''), gainfield=kw.get('gainfield', ''), interp=kw.get('interp', ''),
                 spwmap=kw.get('spwmap', []), calwt=kw.get('calwt', True))
            log(f'  P2 callib (check): last of {len(_mc)} applycal calls selecting the check field; field sel {flds}')
        else:
            log('  P2 no applycal call selects the check field: check source not calibrated')
""")
# ---- per-batch transforms in P2 mode
sub("""            for i, v in spwinfo.items():
                outp = f'{WORK}/{EB}_spw{i}_b{b}.ms'
""", """            if P2:
                _nch = int(os.environ.get('P2_NCH', '128'))
                for i, v in spwinfo.items():
                    cb = max(1, v['nch'] // _nch)
                    for kind, fld, cl in (('cont', TFIELD, CALLIB), ('chk', ','.join(str(x) for x in CHK_IDS), CALLIB_CHK)):
                        if not fld or not cl:
                            continue
                        outp = f'{WORK}/{EB}_spw{i}_{kind}_b{b}.ms'
                        shutil.rmtree(outp, ignore_errors=True)
                        try:
                            mstransform(vis=MSb, outputvis=outp, field=fld, spw=str(v['orig']), docallib=True,
                                        callib=cl, datacolumn='corrected', keepflags=False, antenna='*&*',
                                        reindex=True, chanaverage=cb > 1, chanbin=cb,
                                        timeaverage=True, timebin=os.environ.get('P2_TIMEBIN', '20s'))
                            parts.setdefault((i, kind), []).append(outp)
                        except Exception as e:
                            log(f'  P2 mstransform {kind} spw{i} batch {b} failed: {e}')
                            shutil.rmtree(outp, ignore_errors=True)
                _full = [float(x) for x in os.environ.get('P2_FULL_FREQS', '').split(',') if x.strip()]
            for i, v in spwinfo.items():
                if P2 and not any(v['lo'] / 1e9 - 0.02 <= f <= v['hi'] / 1e9 for f in _full):
                    continue
                outp = f'{WORK}/{EB}_spw{i}_b{b}.ms'
""")
# spw selection: in P2 mode keep all spws (want_freqs filter only for full-res)
sub("""                    if v['nch'] < 8 or (want_freqs and not any(""", """                    if v['nch'] < 8 or (want_freqs and not P2 and not any(""")
# final assembly: P2 parts
sub("""    spw_list = []
    for i, v in sorted(spwinfo.items(), key=lambda kv: kv[1]['cw']):""", """    spw_list = []
    if P2:
        cont_list = []
        for (i, kind), ps in sorted((k, v) for k, v in parts.items() if isinstance(k, tuple)):
            out = f'{PROD}/{EB}_spw{i}_{kind}.ms'
            shutil.rmtree(out, ignore_errors=True)
            if len(ps) == 1:
                shutil.move(ps[0], out)
            else:
                _concat(vis=ps, concatvis=out, copypointing=False)
                for p in ps:
                    shutil.rmtree(p, ignore_errors=True)
            v = spwinfo[i]
            cont_list.append(dict(eb=EB, ms=out, kind=kind, spw=i, spw_orig=v['orig'], n_chan_orig=v['nch'],
                                  chanwidth_Hz=v['cw'], freq_lo_GHz=v['lo'] / 1e9, freq_hi_GHz=v['hi'] / 1e9))
        json.dump(dict(cont_list=cont_list, check_names=CHK_NAMES, check_ids=CHK_IDS, target_field=TFIELD,
                       callib=CALLIB, callib_chk=CALLIB_CHK), open(f'{LOGD}/cont_list.json', 'w'), indent=1)
        for k in [k for k in parts if isinstance(k, tuple)]:
            parts.pop(k)
    for i, v in sorted(spwinfo.items(), key=lambda kv: kv[1]['cw']):""")

# ---- BATCH-BOUNDARY FIX (P2 r42): a scan whose BDFs straddle two batches was imported in the first batch with its
# later BDFs missing and its first BDFs deleted before the second batch imported it again ("could not open
# ASDMBinary/..." abort, found on eps Eri A002_Xe539c7_X12189). Now the last scan of a batch that did not reach the end
# of the tar is deferred to the next batch (its BDFs are kept on disk), so every scan is imported whole, once.
sub("""        scans_b = sorted({r['scan'] for r in F.rows if r['bdf'] in newb})
""", """        newb = newb | set(globals().get('_P2_CARRY', set()))
        scans_b = sorted({r['scan'] for r in F.rows if r['bdf'] in newb})
        # a scan is imported only when every wanted BDF of it is on disk (the tar order need not follow the scans)
        _want_by_scan = {}
        for r in F.rows:
            if r['bdf'] in F.want_bdf:
                _want_by_scan.setdefault(r['scan'], set()).add(r['bdf'])
        _have = set(F.kept_bdf)
        _incomplete = [x for x in scans_b if not _want_by_scan.get(x, set()) <= _have]
        _carry = {r['bdf'] for r in F.rows if r['bdf'] in newb and r['scan'] in _incomplete}
        scans_b = [x for x in scans_b if x not in _incomplete]
        if _incomplete:
            log(f'  P2 batch {b}: scans {_incomplete} incomplete -> deferred ({len(_carry)} BDFs kept)')
        globals()['_P2_CARRY'] = _carry
""")
sub("""            for bd in newb:
""", """            for bd in newb - _carry:
""")
sub("""        b += 1
        if st == 'end' or not scans_b:
            break""", """        b += 1
        if st == 'end' or (not scans_b and not _carry):
            break""")


# ---- ONLINE FLAGS (P2 r42): the pipeline applied ALMA's online flags with flagdata(mode='list',
# inpfile='uid___<EB>.flagcmds.txt', tbuff=...), a file written by the pipeline's own import; the lean replay had no
# such file ("Error reading the input list"), so the online flags were silently not applied. Now the lazy import writes
# the same file from the ASDM (importasdm savecmds=True) and the replayed statement reads it.
sub("""                       flagbackup=False, overwrite=True, scans='0:' + ','.join(str(s) for s in scans_b))
            log(f'  LEAN importasdm (lazy) batch {b}: {time.time()-_tl:.0f}s')""",
"""                       flagbackup=False, overwrite=True, scans='0:' + ','.join(str(s) for s in scans_b),
                       savecmds=True, outfile=f'{WORK}/uid___{EB}.flagcmds.txt')
            log(f'  LEAN importasdm (lazy) batch {b}: {time.time()-_tl:.0f}s')""")
sub("""                s2 = s.replace(f"vis='uid___{EB}.ms'", 'vis=VIS')""",
"""                s2 = s.replace(f"vis='uid___{EB}.ms'", 'vis=VIS').replace(f"inpfile='uid___{EB}.flagcmds.txt'", f"inpfile='{WORK}/uid___{EB}.flagcmds.txt'")""")

# ---- LEAN LEGACY (P2 r42): see legacy_block.txt
_lb = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'legacy_block.txt')).read()
sub("""        log(f'  no calapply.txt; using legacy scriptForCalibration.py: '
            f'{script_path}')
""", """        log(f'  no calapply.txt; using legacy scriptForCalibration.py: '
            f'{script_path}')
""" + _lb)
open(sys.argv[2], 'w').write(src)
print('ok', n0, len(src))
