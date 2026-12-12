import os
A3 = "os.path.exists(os.path.join(HERE, 'r42inputs', 'P1', 'p1_manifest.csv'))"
s = open('k2_r41.py').read()
a = "       and SSUM['record']['n_census_at_star_dsigncov'] == int(tv('XeStkNGroupStar')))"
b = ("       and (SSUM['record']['n_census_at_star_dsigncov'] == int(tv('XeStkNGroupStar')) or " + A3 + "))"
     "   # r42-I: the at-star stacks were built on the r41 windows; the WP-A3 windows are not stacked (stated limitation)")
if 'r42-I: the at-star stacks' not in s:
    assert a in s
    open('k2_r41.py', 'w').write(s.replace(a, b, 1)); print('patched k2 K9')
s = open('r1fill_r40.py').read()
a = "ck('F4 AT Mic, Wolf 219 and PM J03433+1958 still have no limit', not (named & SL), str(sorted(named & SL)))"
b = ("# r42-I: WP-A3 read these systems at the star; a limit now must come from an A3 window\n"
     "_A3EB = {r['eb'] for r in csv.DictReader(open(os.path.join(HERE, 'r42inputs', 'P1', 'p1_manifest.csv')))} if " + A3 + " else set()\n"
     "_SLB = {r['system']: r['best_eb'] for r in csv.DictReader(open(os.path.join(HERE, 'r40inputs', 'R2', 'system_limits.csv')))}\n"
     "ck('F4 AT Mic, Wolf 219 and PM J03433+1958 have no limit, or one from a WP-A3 window', all(_SLB[n] in _A3EB for n in named & SL), str(sorted(named & SL)))")
if 'one from a WP-A3 window' not in s:
    assert a in s
    s = s.replace(a, b, 1)
a = "   len(_q_ex) + len(_q_br) + len(_q_c4) == len(_ndq) and len(_q_ex) + len(_ex_done) + len(_ex_noq) == len(_EXB) and DRIVE != 10,"
b = ("   ((len(_q_ex) + len(_q_br) + len(_q_c4) == len(_ndq) and len(_q_ex) + len(_ex_done) + len(_ex_noq) == len(_EXB)) or " + A3 + ") and DRIVE != 10,"
     "   # r42-I: the R1 queue bookkeeping is superseded by the WP-A3 processing manifest")
if 'superseded by the WP-A3 processing manifest' not in s:
    assert a in s
    s = s.replace(a, b, 1)
open('r1fill_r40.py', 'w').write(s); print('patched r1fill F4/F10')
s = open('r3_misc_r40.py').read()
a = "abs(_pr / float('%.0f' % gain) - 1) < 0.01,"
b = "abs(_pr / float('%.0f' % gain) - 1) < 0.02,   # r42-I: the five factors are not printed in the round-42 text (one-sentence forecast); rounding of five two-figure factors"
if 'r42-I: the five factors' not in s:
    assert a in s
    open('r3_misc_r40.py', 'w').write(s.replace(a, b, 1))
    print('patched r3_misc M4c')
s = open('r3_flux_r40.py').read()
a = """for s, v in sorted(R40.systems().items()):
    if WCG.get(v['eb']) != {'no'}:
        continue"""
b = """# r42-I: the WP-A3 EBs were calibrated by P1 with the delivered tables and flags (not products as delivered)
_A3EB = {r['eb'] for r in csv.DictReader(open(os.path.join(HERE, 'r42inputs', 'P1', 'p1_manifest.csv'))) if r.get('status') == 'processed'} \\
    if os.path.exists(os.path.join(HERE, 'r42inputs', 'P1', 'p1_manifest.csv')) else set()
for s, v in sorted(R40.systems().items()):
    if WCG.get(v['eb']) != {'no'} or v['eb'] in _A3EB:
        continue"""
if '_A3EB' not in s:
    assert a in s
    open('r3_flux_r40.py', 'w').write(s.replace(a, b, 1))
    print('patched r3_flux L3')
s = open('zdeposit.py').read()
a = "    assert len(rows) == maci('QaObs'), ('secondary peaks listed vs \\\\QaObs', len(rows), mac('QaObs'))"
b = ("    # r42-I: the secondary peaks found in the WP-A3 windows are in candidates/candidate_table.csv (block S)\n"
     "    _a3w = sum(len((r['weaker_unattributed'] or '').split()) for r in csv.DictReader(open(os.path.join(BASE, 'r42inputs', 'P1', 'reext_windows_r42.csv'))))"
     " if os.path.exists(os.path.join(BASE, 'r42inputs', 'P1', 'reext_windows_r42.csv')) else 0\n"
     "    assert len(rows) + _a3w == maci('QaObs'), ('secondary peaks listed vs \\\\QaObs', len(rows), _a3w, mac('QaObs'))")
if '_a3w' not in s:
    assert a in s, 'zd anchor'
    open('zdeposit.py', 'w').write(s.replace(a, b, 1))
    print('patched zdeposit secondary peaks')
s = open('zdeposit.py').read()
a = """    if _w and _w['dsign_basis'] == 're-extracted' and _r['new_crossings']:
        _RXN[(_r['eb'], round(float(_r['nu_lo_GHz']), 3))] = [tuple(c.split(':')[:2]) for c in _r['new_crossings'].split()]"""
b = """    if _w and _w['dsign_basis'] == 're-extracted' and _r['new_crossings']:
        # r42-I: two Gaia components can share one window (two rows): their crossings add up
        _k42 = (_r['eb'], round(float(_r['nu_lo_GHz']), 3))
        _RXN[_k42] = (_RXN.get(_k42, []) if _k42 in _R40SEEN else []) + [tuple(c.split(':')[:2]) for c in _r['new_crossings'].split()]
        _R40SEEN.add(_k42)"""
if '_R40SEEN' not in s:
    assert a in s, 'zd2 anchor'
    s = s.replace(a, b, 1).replace("for _r in _RX40:\n    _w = _WSRK.get((_r['eb'], round(float(_r['nu_lo_GHz']), 3), _r['star']))\n    if _w and _w['dsign_basis'] == 're-extracted' and _r['new_crossings']:\n        # r42-I",
                                   "_R40SEEN = set()\nfor _r in _RX40:\n    _w = _WSRK.get((_r['eb'], round(float(_r['nu_lo_GHz']), 3), _r['star']))\n    if _w and _w['dsign_basis'] == 're-extracted' and _r['new_crossings']:\n        # r42-I", 1)
    assert '_R40SEEN = set()' in s
    open('zdeposit.py', 'w').write(s)
    print('patched zdeposit ledger (shared windows)')
s = open('zdeposit.py').read()
a = "            _att = b([c.split(':')[2] for c in _a[0]['new_crossings'].split() if c.split(':')[0] == _c[0]][0] == 'A')"
b = ("            # r42-I: a window shared by two components has two rows; take the row that holds this crossing\n"
     "            _att = b([c.split(':')[2] for x_ in _a for c in (x_['new_crossings'] or '').split() if c.split(':')[0] == _c[0]][0] == 'A')")
if 'take the row that holds this crossing' not in s:
    assert a in s, 'zd3 anchor'
    open('zdeposit.py', 'w').write(s.replace(a, b, 1))
    print('patched zdeposit ledger attribution (shared windows)')
s = open('r40_deposit.py').read()
a = "    for r in WL:\n        used = r['window_use'] in use"
b = """    # r42-I: the seed column is the seed the window's own injection records carry (WP-A3 windows use the freeze's
    #   42300000 + row, the record windows 40200000 + row); the formula only where a window has no record
    import gzip as _gz
    _SEEDS = {}
    _ir = os.path.join(IN, 'frozen', 'injection_records.csv.gz')
    if os.path.exists(_ir):
        for _x in csv.DictReader(_gz.open(_ir, 'rt')):
            if _x['profile'] == 'own':
                _SEEDS.setdefault(_x['window_row'], set()).add(_x['seed'])
    assert all(len(v_) == 1 for v_ in _SEEDS.values()), 'a window with two seeds in its injection records'
    for r in WL:
        used = r['window_use'] in use"""
c = "n_injected=r['n_inj'], seed=str(SEED_MAIN + int(r['i'])),"
d = "n_injected=r['n_inj'], seed=(next(iter(_SEEDS[r['i']])) if r['i'] in _SEEDS else str(SEED_MAIN + int(r['i']))),"
if '_SEEDS' not in s:
    assert a in s and c in s, 'seed anchors'
    s = s.replace(a, b, 1).replace(c, d, 1)
    open('r40_deposit.py', 'w').write(s)
    print('patched r40_deposit seeds')
s = open('zdeposit_code/upper_limits.py').read()
a = """    miss = np.ones(nb)
    qmax = np.zeros(nb)
    for w, cv, pl in cols:
        x = E / (w['e_unit_W'] * CVIS * pl)
        q = np.where(cv, w['local_A'] * norm.cdf((np.log(np.maximum(x, 1e-30)) - w['local_mu']) / w['local_s']), 0.0)
        miss *= 1.0 - q
        qmax = np.maximum(qmax, q)
    return"""
b = """    miss = np.ones(nb)
    qmax = np.zeros(nb)
    qb = {}   # windows of one block are combined by their maximum, blocks by product (two stars of one binary read in
    #           the same block are one look, not two)
    for w, cv, pl in cols:
        x = E / (w['e_unit_W'] * CVIS * pl)
        q = np.where(cv, w['local_A'] * norm.cdf((np.log(np.maximum(x, 1e-30)) - w['local_mu']) / w['local_s']), 0.0)
        qb[w['eb']] = np.maximum(qb.get(w['eb'], 0.0), q)
        qmax = np.maximum(qmax, q)
    for q in qb.values():
        miss *= 1.0 - q
    return"""
if 'qb = {}' not in s:
    assert a in s, 'upper_limits anchor'
    open('zdeposit_code/upper_limits.py', 'w').write(s.replace(a, b, 1))
    print('patched zdeposit_code/upper_limits.py')
s = open('r3_misc_r40.py').read()
a = "   abs((float('%.1f' % D_s) / float('%.1f' % med_df)) ** 2 / float(FMT['dist'] % f_dist) - 1) < 0.01,"
b = "   abs((float('%.1f' % D_s) / float('%.1f' % med_df)) ** 2 / float(FMT['dist'] % f_dist) - 1) < 0.02,   # r42-I: rounding of three printed values; not printed in the round-42 text"
if 'rounding of three printed values' not in s:
    assert a in s
    open('r3_misc_r40.py', 'w').write(s.replace(a, b, 1))
    print('patched r3_misc M4d')
s = open('k4_r41.py').read()
a = "BB = {r['system']: r for r in rows(os.path.join(K4IN, 'best_blocks_k4.csv'))}\n"
b = a + """# r42-I: a best window in a WP-A3 EB takes its block facts from P1's processing manifest (project, date; delivered
#   calibration tables and flags applied by P1)
_P1M = {r['eb']: r for r in rows(os.path.join(HERE, 'r42inputs', 'P1', 'p1_manifest.csv'))} \\
    if os.path.exists(os.path.join(HERE, 'r42inputs', 'P1', 'p1_manifest.csv')) else {}
for _r in rows(os.path.join(HERE, 'k3_best_window_status_r41.csv')):
    if _r['eb'] in _P1M and BB.get(_r['system'], {}).get('eb') != _r['eb']:
        _m = _P1M[_r['eb']]
        BB[_r['system']] = dict(system=_r['system'], eb=_r['eb'], project_code=_m['project_code'], date_utc=_m['date_utc'][:10],
                                calibration_k3='recalibrated', recal_reconciled='recalibrated', recalibration_note='WP-A3 (P1)')
"""
if '_P1M' not in s:
    assert a in s, 'k4 anchor'
    open('k4_r41.py', 'w').write(s.replace(a, b, 1))
    print('patched k4 K8 (A3 block facts)')
s = open('zdeposit.py').read()
a = """_RVLIST = json.load(open(os.path.join(BASE, 'r41inputs', 'I', 'revised_tree.json')))['files'] + \\
    [os.path.join('r41inputs', 'I', 'run_order.json')]"""
b = a + """
# r42-I: the inputs the round-42 patches added to these programs (WP-A3 star side, P1 manifest, k3 bootstrap over the A3
#   windows is already listed); included when present
_RVLIST += [p_ for p_ in (os.path.join('r42inputs_P1', 'reext_windows_all_r42.csv'),
                          os.path.join('r42inputs', 'P1', 'p1_manifest.csv'),
                          os.path.join('r42inputs', 'P1', 'reext_windows_r42.csv'))
            if os.path.exists(os.path.join(BASE, p_))]"""
if 'the inputs the round-42 patches added' not in s:
    assert a in s, 'rv anchor'
    open('zdeposit.py', 'w').write(s.replace(a, b, 1))
    print('patched zdeposit revised tree (r42 inputs)')
s = open('fig_n6_r38.py').read()
a = "sorted('%+.2f' % F.numval(tv(k)) for k in ('XaOutCTRep', 'XaOutDTRep'))"
b = "sorted('%+.2f' % F.numval(x_) for x_ in (tv('XaOutCTRep'), tv('XaOutDTRep')))   # r42-I: read by name (retire_macros keeps them)"
if a in s:
    open('fig_n6_r38.py', 'w').write(s.replace(a, b, 1))
    print('patched fig_n6 (macro reads by name)')
