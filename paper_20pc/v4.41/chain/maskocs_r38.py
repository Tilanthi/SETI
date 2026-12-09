#!/usr/bin/env python3
r"""Round 3821 (v4.38, r38-S2, plan A8): THE CHANCE COMPARISON WITH CARBONYL SULPHIDE ADDED TO THE MASK.

The full-catalogue line check (lines_r38.py, round 3820) puts OCS J=18-17 within the mask half-width of one of the
Lupus star's crossings.  The paper's attribution rule -- the adopted 12-species mask, applied identically at the star
and at the control positions -- is NOT changed.  This generator gives the reading a reader can set beside it: the
same chance generator run with every OCS transition (E_u < 150 K, inside a searched island, from the dated full query
r21inputs/r21_lines_full.json) ADDED to the mask on BOTH sides (`chance_v414.py --mask ocs`: the null's masked share,
the attributed share of the control maxima, and the attribution of every observed crossing), and anycell_r36.py's own
source executed on that reading for the any-cell, every-cell and weaker-cell rules -- exactly as anycellgrid_r37.py
does for the no-SO reading, with the OCS-augmented mask in place of the SO-less one.

It recomputes nothing itself.
  O1 the production record (chance_v414.json) reproduces the published adopted comparison (\CeObs, \CeExp,
     \CeProbNull), so the variant differs from it by the mask alone.
  O2 adding a species can only attribute: observed <= adopted, expectation <= adopted, at every rule.
  O3 the crossings that leave the unattributed set are exactly those within the half-width of an OCS transition in
     the star's frame (the ledger's f_stellar), and lines_r38's OCS crossing (\ZbOcsCrossFreq) is among them.
  O4 anycell_r36's own checks pass on the +OCS reading, and its primary rule reproduces chance_v414_maskocs.json
     (observed and P to 1e-12), so the cell rules sit on the same expectation.
  O5 the adopted reading executed the same way reproduces anycellgrid_r37.json's withSO entries (the harness is the
     published one).
Writes numbers/survey_numbers_round3821.tex (\ZbMo*) and maskocs_r38.json.

    python3 maskocs_r38.py [--drive N]     drives 1-4 each make one assertion fail
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROUND = 3821
GEN = 'chance_v414.py'
C = 299792.458
DRIVE = None
for _i, _a in enumerate(sys.argv):
    if _a == '--drive':
        DRIVE = int(sys.argv[_i + 1])
OUT_TEX = os.path.join(HERE, 'numbers/survey_numbers_round3821.tex' if DRIVE is None
                       else 'numbers/survey_numbers_round3821_drive%d.tex' % DRIVE)
OUT_JSON = os.path.join(HERE, 'maskocs_r38.json' if DRIVE is None else 'maskocs_r38_drive%d.json' % DRIVE)
FAIL, M = [], {}


def ck(label, ok, detail=''):
    print('  %-72s %s  %s' % (label[:72], 'PASS' if ok else 'FAIL', detail))
    if not ok:
        FAIL.append(label.split()[0])


def m(k, v, meaning=''):
    assert k.startswith('ZbMo') and k.isalpha() and k not in M, k
    M[k] = (v, meaning)


def published(name, fn):
    for ln in open(os.path.join(HERE, 'numbers', fn), errors='ignore'):
        mm = re.match(r'\\newcommand\{\\([A-Za-z]+)\}\{(.*?)\}(%.*)?\s*$', ln)
        if mm and mm.group(1) == name:
            return mm.group(2)
    raise AssertionError('not published: %s in %s' % (name, fn))


# ---------------------------------------------------------------- the +OCS chance run (production paths only)
def run_variant():
    for f in ('chance_v414_maskocs.json', 'chance_resample_r30_maskocs.json'):
        if os.path.exists(os.path.join(HERE, f)):
            os.remove(os.path.join(HERE, f))
    p = subprocess.run([sys.executable, os.path.join(HERE, GEN), '--mask', 'ocs'], cwd=HERE,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    t = os.path.join(HERE, 'chance_v414_maskocs.json')
    assert os.path.exists(t), ('%s --mask ocs wrote nothing (rc %d)\n%s' % (GEN, p.returncode,
                                                                          p.stdout.decode()[-2000:]))
    return json.load(open(t))


ADO = json.load(open(os.path.join(HERE, 'chance_v414.json')))
#: a driven run never re-runs chance_v414 (it would rewrite the production variant files): it reads the ones the
#: production run of this generator wrote, so make_v437 must have run it first
OCS = run_variant() if DRIVE is None else json.load(open(os.path.join(HERE, 'chance_v414_maskocs.json')))
if DRIVE == 1:
    OCS = dict(OCS, observed=ADO['observed'] + 1)            # O2: a mask that un-attributes

ck('O1 the adopted record reproduces the published comparison (\\CeObs, \\CeExp, \\CeProbNull)',
   str(ADO['observed']) == published('CeObs', 'survey_numbers_round310.tex')
   and '%.1f' % ADO['e_chance'] == published('CeExp', 'survey_numbers_round310.tex')
   and ADO['mc_report']['CeProbNull']['printed'] == published('CeProbNull', 'survey_numbers_round310.tex'),
   '%d / %.2f / %s' % (ADO['observed'], ADO['e_chance'], ADO['mc_report']['CeProbNull']['printed']))

# ---------------------------------------------------------------- the moved crossings
import maskframe_v411 as mf                                     # noqa: E402
FQ = json.load(open(os.path.join(HERE, 'r21inputs/r21_lines_full.json')))
OCSF = sorted({round(x[0], 4) for x in FQ['lines'] if x[1] == 'OCS' and x[2] is not None and x[2] < FQ['eu_max']})
HALF = float(mf.MASK_HALF_KMS)
LED = json.load(open(os.path.join(HERE, 'ledger.json')))['rows']
_ra = {(r['eb'], round(float(r['freq']), 6)) for r in ADO['observed_rows']}
_ro = {(r['eb'], round(float(r['freq']), 6)) for r in OCS['observed_rows']}
moved = sorted(_ra - _ro)
near_ocs = sorted((r['eb'], round(float(r['freq']), 6)) for r in LED
                  if (r['eb'], round(float(r['freq']), 6)) in _ra
                  and min(abs(C * (r['frame']['f_stellar'] - f) / f) for f in OCSF) <= HALF)
if DRIVE == 2:
    near_ocs = near_ocs[1:]                                     # O3: a moved crossing not explained by OCS
LN = json.load(open(os.path.join(HERE, 'lines_r38.json')))
_lf = float(LN['macros']['ZbOcsCrossFreq']['value'])
ck('O3 the crossings that leave are exactly those within the half-width of an OCS line, incl. lines_r38\'s',
   moved == near_ocs and _ro <= _ra and len(moved) == ADO['observed'] - OCS['observed']
   and any(abs(f - _lf) < 6e-4 for _, f in moved),
   '%d moved: %s' % (len(moved), moved))

# ---------------------------------------------------------------- the cell rules on the +OCS reading
src0 = open(os.path.join(HERE, 'anycell_r36.py')).read()
end = src0.index("m('AcRulePrimary'")
_null = open(os.devnull, 'w')
OCS_TRANS_SRC = ("_FQ = json.load(open(os.path.join(HERE, 'r21inputs/r21_lines_full.json')))\n"
                 "WOCS = dict(mf.TRANS)\n"
                 "for _f in sorted({round(x[0], 4) for x in _FQ['lines'] if x[1] == 'OCS' and x[2] is not None "
                 "and x[2] < _FQ['eu_max']}):\n"
                 "    WOCS['OCS(%.4f)' % _f] = (_f, 'OCS')\n"
                 "REST = np.array(sorted(v[0] for v in WOCS.values()))")


def run_cells(reading):
    src = src0[:end]
    if reading == 'ocs':
        subs = [("RS = J('chance_resample_r30.json')", "RS = J('chance_resample_r30_maskocs.json')"),
                ("CV = J('chance_v414.json')", "CV = J('chance_v414_maskocs.json')"),
                ("REST = np.array(sorted(v[0] for v in mf.TRANS.values()))", OCS_TRANS_SRC),
                ("nm, _f0, dv = mf.nearest(fstar(w, f_topo))", "nm, _f0, dv = mf.nearest(fstar(w, f_topo), WOCS)"),
                ("len(S_PRIM) == CV['observed'] == int(tv('CeObs'))", "len(S_PRIM) == CV['observed']"),
                ("N_SEC_STAR == int(tv('CkNSecondary')) and len(S_SECN) == int(tv('CkNSecUnattr'))", "True")]
        for a, b in subs:
            assert src.count(a) == 1, ('anycell_r36.py changed: substitution site not unique: %s' % a)
            src = src.replace(a, b)
    ns = {'__file__': os.path.join(HERE, 'anycell_r36.py'), '__name__': 'anycell_' + reading}
    cwd = os.getcwd()
    os.chdir(HERE)
    sys.path.insert(0, HERE)
    argv, so = sys.argv, sys.stdout
    sys.argv = ['anycell_r36.py']
    sys.stdout = _null
    try:
        exec(compile(src, 'anycell_' + reading, 'exec'), ns)
    finally:
        sys.argv, sys.stdout = argv, so
        os.chdir(cwd)
    res = ns['RES']
    return dict(fail=ns['FAIL'], primary_obs=len(ns['S_PRIM']), primary_exp=ns['E_CEN'], primary_p=ns['P_PRIM'],
                win=dict(obs=res['win']['obs'], exp=res['win']['exp'], p=res['win']['p'], se=res['win']['se']),
                cell=dict(obs=res['cell']['obs'], exp=res['cell']['exp'], p=res['cell']['p'], se=res['cell']['se']),
                sec_obs=len(ns['S_SECN']), sec_exp=ns['E_TRIG'] * ns['C_SECN'] / float(ns['C_EXC']),
                sec_p=ns['P_SEC'], ctrl_exc=ns['C_EXC'], ctrl_sec=ns['C_SECN'],
                sec_cells=[(w['star'], w['eb'], round(e[2], 6), e[1]) for w, e in ns['S_SECN']])


A = run_cells('adopted')
O = run_cells('ocs')
if DRIVE == 3:
    O['cell']['obs'] = A['cell']['obs'] + 1                     # O2 at the every-cell rule
if DRIVE == 4:
    O['primary_p'] += 1e-6                                       # O4: the cell harness off the chance run
G = json.load(open(os.path.join(HERE, 'anycellgrid_r37.json')))['withSO']
ck('O5 the adopted reading run here = anycellgrid_r37 withSO (primary, any-cell, every-cell, weaker cells)',
   not A['fail'] and all(abs(A[k][q] - G[k][q]) < 1e-12 for k in ('win', 'cell') for q in ('obs', 'exp', 'p'))
   and abs(A['sec_p'] - G['sec_p']) < 1e-12 and A['sec_obs'] == G['sec_obs'],
   'cell %d/%.2f P %.4f' % (A['cell']['obs'], A['cell']['exp'], A['cell']['p']))
ck('O4 anycell_r36 checks pass on +OCS and its primary rule = chance_v414_maskocs (obs, P)',
   not O['fail'] and O['primary_obs'] == OCS['observed']
   and abs(O['primary_p'] - OCS['p_at_least_observed_control_only']) < 1e-12,
   '%s; %d vs %d, P %.6f vs %.6f' % (O['fail'], O['primary_obs'], OCS['observed'], O['primary_p'],
                                     OCS['p_at_least_observed_control_only']))
ck('O2 adding OCS only attributes: observed and expected <= adopted at every rule',
   OCS['observed'] <= ADO['observed'] and OCS['e_chance'] <= ADO['e_chance'] + 1e-12
   and all(O[k]['obs'] <= A[k]['obs'] and O[k]['exp'] <= A[k]['exp'] + 1e-12 for k in ('win', 'cell'))
   and O['sec_obs'] <= A['sec_obs'],
   'largest %d->%d (%.2f->%.2f); every %d->%d (%.2f->%.2f); weaker %d->%d (%.2f->%.2f)'
   % (ADO['observed'], OCS['observed'], ADO['e_chance'], OCS['e_chance'], A['cell']['obs'], O['cell']['obs'],
      A['cell']['exp'], O['cell']['exp'], A['sec_obs'], O['sec_obs'], A['sec_exp'], O['sec_exp']))

# ---------------------------------------------------------------- macros
_rsa = json.load(open(os.path.join(HERE, 'chance_resample_r30.json')))
_rso = json.load(open(os.path.join(HERE, 'chance_resample_r30_maskocs.json')))
_ctrl_moved = int(_rso['n_exc_in_mask']) - int(_rsa['n_exc_in_mask'])
assert int(_rso['n_exc_recorded']) == int(_rsa['n_exc_recorded'])


def p2(x):
    return '%.2f' % x if x >= 0.1 else '%.3f' % x if x >= 0.001 else '%.4f' % x


m('ZbMoNLines', '%d' % len(OCSF), 'OCS transitions added (E_u < 150 K, in a searched island)')
m('ZbMoObs', '%d' % OCS['observed'], 'largest cell, +OCS: observed')
m('ZbMoExp', '%.1f' % OCS['e_chance'], 'largest cell, +OCS: expected')
m('ZbMoProb', OCS['mc_report']['CeProbNull']['printed'], 'largest cell, +OCS: P (printed by chance_v414\'s rule)')
m('ZbMoNMoved', '%d' % len(moved), 'crossings attributed by OCS')
m('ZbMoNCtrlMoved', '%d' % _ctrl_moved, 'control maxima newly attributed by OCS (retained profiles)')
m('ZbMoWinObs', '%d' % O['win']['obs'], 'any cell, +OCS: observed')
m('ZbMoWinExp', '%.1f' % O['win']['exp'], 'any cell, +OCS: expected')
m('ZbMoWinP', p2(O['win']['p']), 'any cell, +OCS: P')
m('ZbMoCellObs', '%d' % O['cell']['obs'], 'every cell, +OCS: observed')
m('ZbMoCellExp', '%.1f' % O['cell']['exp'], 'every cell, +OCS: expected')
m('ZbMoCellP', p2(O['cell']['p']), 'every cell, +OCS: P')
m('ZbMoSecObs', '%d' % O['sec_obs'], 'weaker cells, +OCS: observed')
m('ZbMoSecExp', '%.1f' % O['sec_exp'], 'weaker cells, +OCS: expected')
m('ZbMoSecP', '%.4f' % O['sec_p'], 'weaker cells, +OCS: P (method of round 3740; S1 recomputes the adopted one)')

if FAIL:
    print('FAILED: ' + ' '.join(FAIL))
    sys.exit(1)
json.dump(dict(generator='maskocs_r38.py', round=ROUND, ocs_lines_GHz=OCSF, moved=moved, ctrl_moved=_ctrl_moved,
               largest=dict(adopted=[ADO['observed'], ADO['e_chance'], ADO['p_at_least_observed_control_only']],
                            ocs=[OCS['observed'], OCS['e_chance'], OCS['p_at_least_observed_control_only']],
                            ocs_interval=OCS.get('interval')),
               adopted_cells=A, ocs_cells=O, macros={k: dict(value=v, meaning=mm) for k, (v, mm) in M.items()}),
          open(OUT_JSON, 'w'), indent=1, default=float)
with open(OUT_TEX, 'w') as fh:
    fh.write('% GENERATED by maskocs_r38.py (round 3821) -- do not hand-edit.\n')
    for k, (v, mm) in M.items():
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, v, mm))
print('maskocs_r38: largest %d/%.2f P %s; every cell %d/%.2f P %.4f; weaker %d/%.2f P %.4f -> round 3821'
      % (OCS['observed'], OCS['e_chance'], M['ZbMoProb'][0], O['cell']['obs'], O['cell']['exp'], O['cell']['p'],
         O['sec_obs'], O['sec_exp'], O['sec_p']))
print('ALL PASS')
