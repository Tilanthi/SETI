# r58-L stage F (W URGENT 22:12Z; same rule L58-R2 (c) applied to the fine-only Table 6 columns): fine-only Band 6 (effective width) and q
# per fine system with the POSAUD factors (variant ALL) vs none; gate: none reproduces the printed v4.57 Table 6 fine columns.
import re
print('[L58-F] fine-only columns with POSAUD factors', flush=True)
_P57 = {}
for fn in ('tab_persys_w57_a.tex', 'tab_persys_w57_b.tex'):
    for l in open('<work>/SETI/review_r57/W/tables57/' + fn):
        c = [x.strip() for x in l.split('&')]
        if len(c) == 16 and re.fullmatch(r'[0-9.]+', c[5] or 'x'):
            _P57[c[0]] = dict(All=c[4], B6=c[5], q=c[13], B6c=c[14], qc=c[15])
FROWS = {}
for var in ('none', 'ALL'):
    set_variant(var)
    _r = all_union(1e15, {}, list(MAINSYS), fur_bins_searched)
    FROWS[var] = {s_: dict(W=_r[s_]['W'], I6=_r[s_]['I6'], q=_r[s_]['I'] / _r[s_]['W'] if _r[s_]['W'] else 0.0) for s_ in MAINSYS}
    FROWS[var + '_pop'] = pop_summary(_r, list(MAINSYS))
set_variant('ALL')
_pr = sorted('%.2f|%.2f' % (FROWS['none'][s_]['I6'], FROWS['none'][s_]['q']) for s_ in MAINSYS)
_pp = sorted('%s|%s' % (v['B6'], v['q']) for v in _P57.values())
ck('L58-F gate: no-factor fine-only Band 6 / q reproduce the printed v4.57 Table 6 columns (multiset, 2 dp)', _pr == _pp and len(_P57) == 60, '%d rows; %d mismatches' % (len(_P57), sum(a != b for a, b in zip(_pr, _pp))))
FCH = []
_rows = []
for s_ in MAINSYS:
    a, b = FROWS['none'][s_], FROWS['ALL'][s_]
    _rows.append(dict(system=s_, All_GHz='%.2f' % b['W'], B6='%.2f' % b['I6'], q='%.2f' % b['q'], B6_v457='%.2f' % a['I6'], q_v457='%.2f' % a['q'],
                      B6_exact=round(b['I6'], 5), q_exact=round(b['q'], 5)))
    if '%.2f' % a['I6'] != '%.2f' % b['I6'] or '%.2f' % a['q'] != '%.2f' % b['q']:
        FCH.append((s_, '%.2f' % a['I6'], '%.2f' % b['I6'], '%.2f' % a['q'], '%.2f' % b['q']))
pd.DataFrame(_rows).to_csv(os.path.join(OUT58, 'tab6_fine_L58.csv'), index=False)
AWc = pd.read_csv(os.path.join(OUT58, 'tab5_allwin_L58.csv'))
_bad = [(r['system'], r['B6'], AWc.set_index('system').loc[r['system'], 'B6']) for r in _rows if float(r['B6']) > float(AWc.set_index('system').loc[r['system'], 'B6']) + 1e-9]
ck('L58-F every fine-only Band 6 <= the all-windows Band 6^c (2 dp)', not _bad, _bad)
J58['fine_cols'] = dict(changed=FCH, pop_none=FROWS['none_pop'], pop_all=FROWS['ALL_pop'])
print('   L58-F fine-only columns changed (system, B6 old->new, q old->new):', FCH, flush=True)
print('   L58-F 60 fine lam6 %.4f -> %.4f, P6 %.4f -> %.4f' % (FROWS['none_pop']['lam6'], FROWS['ALL_pop']['lam6'], FROWS['none_pop']['P6'], FROWS['ALL_pop']['P6']), flush=True)
m('UsFineExpTwo', '%.2f' % FROWS['ALL_pop']['lam6'], '60 fine systems, fine windows, best-observation expectation at 1e15 W (POSAUD factors)', 'L58-F')
m('UsFineNonePct', '%.0f' % (100 * FROWS['ALL_pop']['P6']), 'same, chance of none (per cent)', 'L58-F')
m('UsFineFNinetyFive', '%.0f' % (100 * FROWS['ALL_pop']['f95']), 'same, Eq. (3) f95 (per cent)', 'L58-F')
