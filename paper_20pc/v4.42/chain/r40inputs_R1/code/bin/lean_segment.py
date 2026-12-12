    # ================================================================ R1 r40 LEAN (replaces download/import/
    # mstransform/applycal/split of the record path; calibration content unchanged):
    #  1. selective fetch: only the BDFs of TARGET scans of the target field(s) are written (asdm_fetch.py);
    #  2. lazy importasdm of those scans (same import options as the record);
    #  3. the record's flag replay (same statements);
    #  4. ONE mstransform per searched spw with the delivered calapply applied on the fly (docallib; the same
    #     tables/gainfield/interp/spwmap/calwt as the record's applycal), field = target, keepflags False,
    #     cross-correlations only -- i.e. the record's split(corrected) + select_finest_spw split in one step;
    #  5. blocks larger than R1_BATCH_GB of target BDFs are processed in batches and the per-spw parts concatenated.
    # Per-spw outputs are named with the record's reindexed spw number (position in the calapply spw list), so
    # product names match the stored products.
    import asdm_fetch as _AF
    from casatasks import concat as _concat
    from casatasks.private.callibrary import applycaltocallib as _a2c
    from casatools import table as _tbl
    ASDMD = f'{WORK}/asdm_{EB}'
    shutil.rmtree(ASDMD, ignore_errors=True)
    os.makedirs(ASDMD, exist_ok=True)
    _tl = time.time()
    F = _AF.Fetcher(asdm_fname, ASDMD, mirror=os.environ.get('R1_MIRROR') or None)
    F.head(); F.tail()
    if target_fields_txt:
        target_fields = set(target_fields_txt)
    else:
        target_fields = {r['field'] for r in [] }
        import re as _re
        _sx = open(f'{ASDMD}/Scan.xml').read()
        _ff = {}
        for _m in _re.finditer(r'<row>(.*?)</row>', open(f'{ASDMD}/Field.xml').read(), _re.S):
            _ff[_re.search(r'<fieldId>\s*(\S+)\s*</fieldId>', _m.group(1)).group(1)] = \
                _re.search(r'<fieldName>\s*(.*?)\s*</fieldName>', _m.group(1)).group(1)
        _tsc = set()
        for _m in _re.finditer(r'<row>(.*?)</row>', _sx, _re.S):
            if 'OBSERVE_TARGET' in _m.group(1):
                _tsc.add(int(_re.search(r'<scanNumber>\s*(\d+)', _m.group(1)).group(1)))
        for _m in _re.finditer(r'<row>(.*?)</row>', open(f'{ASDMD}/Main.xml').read(), _re.S):
            if int(_re.search(r'<scanNumber>\s*(\d+)', _m.group(1)).group(1)) in _tsc:
                target_fields.add(_ff[_re.search(r'<fieldId>\s*(\S+)\s*</fieldId>', _m.group(1)).group(1)])
    pl = F.plan(sorted(target_fields))
    TFIELD = ','.join(sorted(target_fields))
    log(f'  LEAN plan: target field(s) {TFIELD}; {pl["n_keep"]} of {pl["n_rows"]} BDFs, scans {pl["scans"]}')
    if not pl['n_keep']:
        rec['errors'].append(f'{EB}: no TARGET BDF for {TFIELD}'); continue

    # callib from the calapply applycal calls (same rewrite as the record path)
    txt = calapply_txt
    txt = re.sub(r"vis='[^']*'", 'vis=VIS', txt)
    txt = re.sub(r"'/[^']*/working/([^']*)'", r"'" + CALDIR + r"/\1'", txt)
    txt = re.sub(r"'(uid___[^']+\.tbl)'", r"'" + CALDIR + r"/\1'", txt)
    txt = re.sub(r"intent='[^']*',\s*", '', txt)
    calls = [l for l in txt.splitlines() if l.startswith('applycal(')]
    CALLIB = f'{WORK}/{EB}.callib.txt'
    if os.path.exists(CALLIB):
        os.remove(CALLIB)
    _cap = []
    for c in calls:
        exec(c, {'applycal': lambda **kw: _cap.append(kw), 'VIS': None, 'True': True, 'False': False})
    n_cl = 0
    for kw in _cap:
        flds = [x.strip() for x in str(kw.get('field', '')).split(',') if x.strip()]
        if flds and not (set(flds) & target_fields):
            continue
        _a2c(CALLIB, append=os.path.exists(CALLIB), field=TFIELD if flds else '', spw=kw.get('spw', ''),
             gaintable=kw.get('gaintable', ''), gainfield=kw.get('gainfield', ''), interp=kw.get('interp', ''),
             spwmap=kw.get('spwmap', []), calwt=kw.get('calwt', True))
        n_cl += 1
    if not n_cl:
        rec['errors'].append(f'{EB}: no applycal call for the target field'); continue
    log(f'  LEAN callib: {n_cl} of {len(_cap)} applycal calls (target field)')

    # which spws: every calapply spw (record numbering i = position in SPWS), optionally restricted by
    # R1_SPW_FREQS (comma list of window lower edges in GHz, +-0.05 GHz)
    want_freqs = [float(x) for x in os.environ.get('R1_SPW_FREQS', '').split(',') if x.strip()]
    BATCH = float(os.environ.get('R1_BATCH_GB', '1e6')) * 1e9
    off = F.first_bdf_off
    parts = {}
    spwinfo = {}
    b = 0
    while True:
        before = set(F.kept_bdf)
        st, off = F.stream(off, BATCH)
        newb = F.kept_bdf - before
        scans_b = sorted({r['scan'] for r in F.rows if r['bdf'] in newb})
        log(f'  LEAN batch {b}: {len(newb)} BDFs, scans {scans_b}, stream {st} at {off}; '
            f'{F.stats["bytes_kept"]/1e9:.2f} GB kept of {F.stats["bytes_read"]/1e9:.2f} GB read, {time.time()-_tl:.0f}s')
        if scans_b:
            MSb = f'{WORK}/uid___{EB}.ms'
            shutil.rmtree(MSb, ignore_errors=True); shutil.rmtree(MSb + '.flagversions', ignore_errors=True)
            importasdm(asdm=ASDMD, vis=MSb,
                       asis='SBSummary ExecBlock Antenna Station Receiver Source '
                            'CalAtmosphere CalWVR CalPointing',
                       bdfflags=True, lazy=True, process_caldevice=False,
                       with_pointing_correction=True, ocorr_mode='ca',
                       flagbackup=False, overwrite=True, scans='0:' + ','.join(str(s) for s in scans_b))
            log(f'  LEAN importasdm (lazy) batch {b}: {time.time()-_tl:.0f}s')
            stmts = parse_statements(CMDLOG)
            mine = [s for s in stmts if s.startswith('flagdata(')
                    and f"vis='uid___{EB}.ms'" in s
                    and "mode='summary'" not in s and ".tbl'" not in s]
            for s in mine:
                s2 = s.replace(f"vis='uid___{EB}.ms'", 'vis=VIS')
                try:
                    exec(s2, {'flagdata': flagdata, 'VIS': MSb, 'True': True, 'False': False})
                except Exception as e:
                    log(f'  flagdata replay skipped ({e})')
            if not spwinfo:
                _t = _tbl(); _t.open(MSb + '/SPECTRAL_WINDOW')
                for i, s in enumerate(SPWS):
                    fr = _t.getcell('CHAN_FREQ', s); cw = abs(float(_t.getcell('CHAN_WIDTH', s)[0]))
                    spwinfo[i] = dict(orig=s, nch=len(fr), cw=cw, lo=float(fr.min()), hi=float(fr.max()))
                _t.close()
                for i, v in list(spwinfo.items()):
                    if v['nch'] < 8 or (want_freqs and not any(abs(v['lo'] / 1e9 - f) < 0.05 for f in want_freqs)):
                        spwinfo.pop(i)
                log(f'  LEAN spws searched (record index: orig): {[(i, v["orig"]) for i, v in spwinfo.items()]}')
            for i, v in spwinfo.items():
                outp = f'{WORK}/{EB}_spw{i}_b{b}.ms'
                shutil.rmtree(outp, ignore_errors=True)
                try:
                    mstransform(vis=MSb, outputvis=outp, field=TFIELD, spw=str(v['orig']), docallib=True,
                                callib=CALLIB, datacolumn='corrected', keepflags=False, antenna='*&*',
                                reindex=True)
                    parts.setdefault(i, []).append(outp)
                except Exception as e:
                    log(f'  LEAN mstransform spw{i} batch {b} failed: {e}')
                    shutil.rmtree(outp, ignore_errors=True)
            log(f'  LEAN mstransform batch {b}: {time.time()-_tl:.0f}s')
            shutil.rmtree(MSb, ignore_errors=True); shutil.rmtree(MSb + '.flagversions', ignore_errors=True)
            for bd in newb:
                try:
                    os.remove(f'{ASDMD}/ASDMBinary/{bd}')
                except OSError:
                    pass
        b += 1
        if st == 'end' or not scans_b:
            break
    shutil.rmtree(ASDMD, ignore_errors=True)
    spw_list = []
    for i, v in sorted(spwinfo.items(), key=lambda kv: kv[1]['cw']):
        ps = parts.get(i, [])
        if not ps:
            continue
        out = f'{PROD}/{EB}_spw{i}_search.ms'
        shutil.rmtree(out, ignore_errors=True)
        if len(ps) == 1:
            shutil.move(ps[0], out)
        else:
            _concat(vis=ps, concatvis=out, copypointing=False)
            for p in ps:
                shutil.rmtree(p, ignore_errors=True)
        spw_list.append(dict(eb=EB, ms=out, spw=i, chanwidth_Hz=v['cw'], n_chan=v['nch'],
                             freq_lo_GHz=v['lo'] / 1e9, freq_hi_GHz=v['hi'] / 1e9, spw_orig=v['orig']))
    json.dump(dict(spw_list=spw_list, lean=True, fetch=F.stats, batches=b), open(f'{LOGD}/spw_list.json', 'w'), indent=1)
    log(f'  LEAN done: {len(spw_list)} spw MS, {time.time()-_tl:.0f}s, fetch {F.stats}')
    out_ms = None
    # ================================================================ R1 r40 LEAN END
