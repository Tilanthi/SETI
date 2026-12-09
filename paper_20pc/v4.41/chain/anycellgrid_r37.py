#!/usr/bin/env python3
r"""r37-I/A24 (round 3740 input; DECISIONS D4, Claude C1 / Glenn A7): the any-cell (window) and every-cell rules
under BOTH line masks (adopted, with SO; and without SO), whole-beam field -- the four cell-rule entries of the joint
8-combination correction.  r37-A4's anycell_grid_A4.py installed in the chain.

It EXECUTES anycell_r36.py's own source (this tree) up to its macro section, twice:
  withSO  unchanged (the adopted reading; anycell_r36's own X1/X2 published-macro equalities stay on);
  noSO    with exactly three substitutions and nothing else --
            RS   <- chance_resample_r30_masknoso.json (written by chance_v414.py --mask noso, run by maskpost_r31.py;
                    r37-I/A24 widened that export to the no-SO reading),
            CV   <- chance_v414_masknoso.json,
            the line mask on BOTH sides <- maskframe TRANS without SO (chance_v414's NULL_TRANS under --mask noso),
          and the X1/X2 checks of the adopted printed macros relaxed to the no-SO run's own observed count.
The nearest-field reading cannot be made for these rules: per-channel profiles exist for the whole-beam extraction
only.  Writes anycellgrid_r37.json (read by yd_r37.py).  No macros of its own.

Assertions:
  G1 anycell_r36's own checks pass in both readings (FAIL list empty).
  G2 the adopted reading reproduces anycell_r36.json's published primary / any-cell / every-cell counts and P.
  G3 the no-SO primary rule reproduces chance_v414_masknoso.json (observed and P) -- the same comparison maskpost_r31
     prints -- so the no-SO cell rules sit on the same expectation.
  G4 both readings reproduce the frozen r37-A4 record r37inputs/A4/anycell_grid_A4.json (obs, exp, P to 1e-12).
  G5 no-SO counts are >= the adopted ones (removing a species from the mask can only un-attribute).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FAIL = []


def ck(label, ok, detail=''):
    print('  %-70s %s  %s' % (label[:70], 'PASS' if ok else 'FAIL', detail))
    if not ok:
        FAIL.append(label.split()[0])


src0 = open(os.path.join(HERE, 'anycell_r36.py')).read()
end = src0.index("m('AcRulePrimary'")
out = {}
_null = open(os.devnull, 'w')
for reading in ('withSO', 'noSO'):
    src = src0[:end]
    if reading == 'noSO':
        subs = [("RS = J('chance_resample_r30.json')", "RS = J('chance_resample_r30_masknoso.json')"),
                ("CV = J('chance_v414.json')", "CV = J('chance_v414_masknoso.json')"),
                ("REST = np.array(sorted(v[0] for v in mf.TRANS.values()))",
                 "NOSO = {k: v for k, v in mf.TRANS.items() if mf.species(k) != 'SO'}\n"
                 "REST = np.array(sorted(v[0] for v in NOSO.values()))"),
                ("nm, _f0, dv = mf.nearest(fstar(w, f_topo))", "nm, _f0, dv = mf.nearest(fstar(w, f_topo), NOSO)"),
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
    ck('G1 anycell_r36 checks pass in the %s reading' % reading, not ns['FAIL'], str(ns['FAIL']))
    res = ns['RES']
    out[reading] = dict(primary_obs=len(ns['S_PRIM']), primary_exp=ns['E_CEN'], primary_p=ns['P_PRIM'],
                        win=dict(obs=res['win']['obs'], exp=res['win']['exp'], p=res['win']['p'], se=res['win']['se']),
                        cell=dict(obs=res['cell']['obs'], exp=res['cell']['exp'], p=res['cell']['p'],
                                  se=res['cell']['se']),
                        sec_obs=len(ns['S_SECN']), sec_exp=ns['E_TRIG'] * ns['C_SECN'] / float(ns['C_EXC']),
                        sec_p=ns['P_SEC'], sec_se=ns['SE_SEC'], ctrl_exc=ns['C_EXC'], ctrl_sec=ns['C_SECN'],
                        ctrl_win_extra=ns['C_BX'], star_win_extra=len(ns['S_BX']),
                        sec_cells=[(w['star'], w['eb'], round(e[2], 6), e[1]) for w, e in ns['S_SECN']])

A, N = out['withSO'], out['noSO']
PUB = json.load(open(os.path.join(HERE, 'anycell_r36.json')))
PA = PUB['anycell']
ck('G2 adopted reading = anycell_r36.json (any-cell, every-cell, primary, weaker-cell P)',
   all(A[k][q] == PA['res'][k][q] for k in ('win', 'cell') for q in ('obs', 'exp', 'p'))
   and A['primary_exp'] == PA['e_cen'] and A['primary_p'] == PA['p_primary'] and A['sec_p'] == PA['p_sec'],
   'win %d/%.2f cell %d/%.2f' % (A['win']['obs'], A['win']['exp'], A['cell']['obs'], A['cell']['exp']))
CVN = json.load(open(os.path.join(HERE, 'chance_v414_masknoso.json')))
ck('G3 no-SO primary = chance_v414_masknoso (obs, P)',
   N['primary_obs'] == CVN['observed'] and abs(N['primary_p'] - CVN['p_at_least_observed_control_only']) < 1e-12,
   '%d vs %d, P %.6f vs %.6f' % (N['primary_obs'], CVN['observed'], N['primary_p'],
                                 CVN['p_at_least_observed_control_only']))
FR = json.load(open(os.path.join(HERE, 'r37inputs', 'A4', 'anycell_grid_A4.json')))
g4 = True
for rd in ('withSO', 'noSO'):
    for k in ('win', 'cell'):
        for q in ('obs', 'exp', 'p'):
            g4 &= abs(out[rd][k][q] - FR[rd][k][q]) < 1e-12
    for q in ('primary_obs', 'primary_exp', 'primary_p', 'sec_obs', 'sec_exp', 'sec_p'):
        g4 &= abs(out[rd][q] - FR[rd][q]) < 1e-12
ck('G4 both readings reproduce the frozen r37-A4 record', g4)
ck('G5 no-SO counts >= adopted (primary, any-cell, every-cell, weaker cells)',
   N['primary_obs'] >= A['primary_obs'] and N['win']['obs'] >= A['win']['obs'] and N['cell']['obs'] >= A['cell']['obs']
   and N['sec_obs'] >= A['sec_obs'],
   'prim %d/%d win %d/%d cell %d/%d sec %d/%d' % (A['primary_obs'], N['primary_obs'], A['win']['obs'], N['win']['obs'],
                                                  A['cell']['obs'], N['cell']['obs'], A['sec_obs'], N['sec_obs']))
if FAIL:
    raise SystemExit('anycellgrid_r37: FAIL %s' % FAIL)
json.dump(dict(_doc='r37-I/A24 anycellgrid_r37.py: any-cell / every-cell / weaker-cell comparisons under the adopted '
                    'mask (withSO) and without SO (noSO), whole-beam field', **out),
          open(os.path.join(HERE, 'anycellgrid_r37.json'), 'w'), indent=1)
print('anycellgrid_r37: every cell %d/%.1f P %.3f (with SO), %d/%.1f P %.3f (no SO) -> anycellgrid_r37.json'
      % (A['cell']['obs'], A['cell']['exp'], A['cell']['p'], N['cell']['obs'], N['cell']['exp'], N['cell']['p']))
