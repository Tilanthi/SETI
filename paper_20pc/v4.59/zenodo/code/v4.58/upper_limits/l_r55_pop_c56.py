# r55-L L55-POP on r55-C products (exec'd by l_r55.py in its namespace; rule L55-POP).
# Inputs: results/L/hyd/coarse_chan_c55.json.gz (hyd r55/c/out/coarse_chan_c55.json: per-channel nu, mk, pl + curve of every C window)
#         results/C/hyd/coarse_window_limits_c55.csv.gz (record columns) -> record coarse rule (r48) per window
print('[L55-POP] coverage with C products', flush=True)
CC55 = json.load(gzip.open(C55CHAN, 'rt'))
CC55W = CC55['windows'] if 'windows' in CC55 else CC55
# per-window limits of C's windows by the SAME record coarse rule as the 22 systems (l_r48.py lines 1131-1178: premise, coherence per EB,
# C4D / mirrored-window / X45 factors, ul = ul6_nodecor / C), re-executed with C's coarse_window_limits_c55 in place of the record CSV
CWL55 = list(csv.DictReader(gzip.open(C55WL, 'rt')))
# VMA (C55-VMA): the three newly extracted windows of van Maanen's Star (record 'Wolf 28'); its spw0 window is already a record window
VMAWL = os.path.join('<work>/SETI/review_r55', 'results', 'C', 'hyd', 'vma_window_limits_c55.csv')
VMACH = os.path.join('<work>/SETI/review_r55', 'results', 'C', 'hyd', 'coarse_chan_vma_c55.json.gz')
VMA_ADDED = []
if os.path.exists(VMAWL) and os.path.exists(VMACH):
    _vch = json.load(gzip.open(VMACH, 'rt')); _vch = _vch.get('windows', _vch)
    for w in csv.DictReader(open(VMAWL)):
        if w['key'] in RECW or w['key'] in CC55W:
            continue
        CWL55.append(w); CC55W[w['key']] = _vch[w['key']]; VMA_ADDED.append(w['key'])
print('   VMA windows added:', VMA_ADDED, flush=True)
_src = '\n'.join(open('<work>/SETI/review_r48/code/L/l_r48.py').read().split('\n')[1130:1178])
_src = _src.replace("    CWL = [w for w in rows(os.path.join(R2C, 'coarse_window_limits.csv')) if", "    CWL = [w for w in CWL55 if")
_src = _src.replace("        if sk not in CB or u < CB[sk]['ul']:", "        ALLREC.append(rec)\n        if sk not in CB or u < CB[sk]['ul']:")
_src = _src.replace("    ck('coarse: every record coarse system/star has a best window', len(CB) == len(CSL), '%d/%d' % (len(CB), len(CSL)))", "    pass")
assert "CWL55" in _src and "ALLREC.append" in _src and "    pass" in _src
NS55 = dict(B['HG']); NS55['ALLREC'] = []; NS55['CWL55'] = CWL55
exec(compile(_src, 'l_r48.py[1131:1178] on C55 windows', 'exec'), NS55)
REC55 = {r['key']: r for r in NS55['ALLREC']}
CWL55K = {w['key']: w for w in CWL55}
ck('L55-POP: every C window has a record-rule limit', len(REC55) == len(CWL55), '%d/%d' % (len(REC55), len(CWL55)))
NEW = {}
skipped = collections.Counter()
for k, r in REC55.items():
    if k not in CC55W or CC55W[k].get('mu_l') is None:
        skipped['no channel record / curve'] += 1; continue
    NEW[k] = dict(system=r['system'], c=CC55W[k], U=r['ul'] / float(CWL55K[k]['m6']), ul=r['ul'], C=r['C'], cls=r['cls'])
print('   C windows with limits:', len(NEW), 'skipped', dict(skipped), flush=True)
qlim = []
for k, d in NEW.items():
    ids, q = coarse_bins(d['c'], d['U'], d['ul'])
    if q.size:
        qlim.append(float(np.mean(q)))
g55 = float(np.median(qlim)) if qlim else float('nan')
ck('L55-POP gate: C windows, median mean q at the window limit 0.90 +- 0.03', abs(g55 - 0.90) <= 0.03, '%.3f (n %d)' % (g55, len(qlim)))
COALL = dict(CO54)
dup = [k for k in NEW if k in COALL]
ck('L55-POP: C windows are new (not among the 22-system record windows)', not dup, dup[:3])
COALL.update(NEW)
RES55 = all_union(1e15, COALL, list(MAINSYS), fur_bins_searched)
sys_fine = list(MAINSYS)
sys_all = sorted(RES55)
new_sys = sorted(set(sys_all) - set(MAINSYS) - set(LOWONLY))
Pf = pop_summary(all_union(1e15, {}, list(MAINSYS), fur_bins_searched), sys_fine)       # (a) fine-channel sample, fine windows only
Pf_c = pop_summary(RES55, sys_fine)                                                     # the same 60 systems with their coarse windows
Pa = pop_summary(RES55, sys_all)                                                        # (b) all systems with limits
CPOP = dict(vma_added=VMA_ADDED, fine=Pf, fine_with_coarse=Pf_c, all=Pa, new_systems=new_sys, n_new_windows=len(NEW), skipped=dict(skipped), gate=g55,
            v454=dict(fine=P54f, all=P54a))
J['pop55'] = CPOP
for tag, P_ in (('fine (60, fine windows)', Pf), ('60 incl. coarse', Pf_c), ('all with limits', Pa)):
    print('   %-24s n %d lam6 %.4f P6 %.4f f95 %.4f n95 %.4f medW %.3f medW6 %.3f q>0.5 %d coarse share %.3f'
          % (tag, P_['n'], P_['lam6'], P_['P6'], P_['f95'], P_['n95'], P_['medW'], P_['medW6'], P_['n_qhalf'], P_['coarse_share_lam6']), flush=True)
print('   new systems (coarse limits only):', new_sys, flush=True)
pd.DataFrame([dict(system=s_, sample=('fine' if s_ in MAINSYS else ('coarse-only' if s_ in LOWONLY else 'new')), **{k: round(v, 5) if isinstance(v, float) else v for k, v in RES55[s_].items()})
              for s_ in sys_all]).to_csv(os.path.join(OUT, 'cover_systems_L55.csv'), index=False)
WORDN = lambda n: WORD[n] if n < len(WORD) else str(n)
CPOP['macros'] = {
    'BlFineNSys': (str(Pf['n']), 'systems in the fine-channel sample'),
    'BlFineWidthMed': ('%.1f' % Pf['medW'], 'median width searched per system, fine-channel sample, fine windows (GHz)'),
    'BlFineExp': ('%.2f' % Pf['lam6'], 'expected Band 6 detections at 1e15 W, fine-channel sample, best-window calculation'),
    'BlFineNonePct': ('%.0f' % (100 * Pf['P6']), 'chance of none, fine-channel sample (per cent)'),
    'BlFineFNinetyFive': ('%.0f' % (100 * Pf['f95']), 'f95, fine-channel sample (per cent)'),
    'BlFineNQHalf': (str(Pf['n_qhalf']), 'fine-channel systems with mean recovery above 0.5'),
    'BlAllNSys': (str(Pa['n']), 'systems with limits (fine + coarse)'),
    'BlAllWidthMed': ('%.1f' % Pa['medW'], 'median width searched per system, all systems with limits, every window (GHz)'),
    'BlAllExp': ('%.1f' % Pa['lam6'], 'expected Band 6 detections at 1e15 W, all systems with limits, best-window calculation'),
    'BlAllExpTwo': ('%.2f' % Pa['lam6'], 'same, two decimals'),
    'BlAllNonePct': ('%.0f' % (100 * Pa['P6']), 'chance of none, all systems with limits (per cent)'),
    'BlAllFNinetyFive': ('%.0f' % (100 * Pa['f95']), 'f95, all systems with limits (per cent)'),
    'BlAllNQHalf': (str(Pa['n_qhalf']), 'systems with mean recovery above 0.5, all systems with limits'),
    'BlAllCoarseSharePct': ('%.0f' % (100 * Pa['coarse_share_lam6']), 'share of the all-systems Band 6 expectation coming from coarse windows (per cent)'),
    'BlFineCWidthMed': ('%.1f' % Pf_c['medW'], 'median width per system of the 60 fine-channel systems including their coarse windows (GHz)'),
    'BlFineCExp': ('%.2f' % Pf_c['lam6'], 'expected Band 6 detections of the 60 fine-channel systems including their coarse windows'),
    'BlNNewSys': (str(len(new_sys)), 'systems with limits from coarse windows only that were not in v4.54'),
}
_best55 = {}
for k, r in REC55.items():
    if r['system'] not in _best55 or r['ul'] < _best55[r['system']]['ul']:
        _best55[r['system']] = r
CPOP['best_coarse_ul_coherence_rule'] = {s_: (r['ul'], r['C'], r['cls'], r['key']) for s_, r in _best55.items()}
for s_ in ('tau Cet', 'TRAPPIST-1', 'HIP10679'):
    if s_ in _best55:
        print('   C55-R1 check: %s best coarse limit with the Table 6 coherence rule %.3g W (C %.3f %s)' % (s_, _best55[s_]['ul'], _best55[s_]['C'], _best55[s_]['cls']), flush=True)
