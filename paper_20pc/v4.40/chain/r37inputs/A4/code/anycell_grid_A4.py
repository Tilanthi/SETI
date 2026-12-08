#!/usr/bin/env python3
"""r37-A4 Part 2(d): the any-cell (B, window) and every-cell (A) rules under BOTH masks (with SO = adopted; without
SO), whole-beam field.  Executes anycell_r36.py's own source (v4.36 chain, read-only) with, for the no-SO reading,
three substitutions and nothing else:
   RS  <- chance_resample_r30_masknoso.json (chance_v414.py --mask noso with its resampling export switched on;
          diff in code/A4/chance_v414_noso_export.diff; reproduces chance_v414_masknoso.json bit for bit)
   CV  <- chance_v414_masknoso.json
   mask on both sides <- mf.TRANS without SO (exactly chance_v414's NULL_TRANS under --mask noso)
and the published-macro equality checks of X1/X2 (which refer to the adopted reading) relaxed to the noSO run's own
observed count.  The nearest-field reading cannot be made for these rules: the per-channel profiles that hold every
cell exist only for the whole-beam extraction (the narrow field has per-window maxima only, ctrl_all)."""
import json, os, sys, re
CHAIN = '/workspace/SETI/paper_20pc/v4.36/chain'
R37 = '/workspace/SETI/referee_r37'
src0 = open(os.path.join(CHAIN, 'anycell_r36.py')).read()
end = src0.index("m('AcRulePrimary'")
out = {}
for reading in ('withSO', 'noSO'):
    src = src0[:end]
    if reading == 'noSO':
        src = src.replace("RS = J('chance_resample_r30.json')",
                          "RS = json.load(open('%s/results/A4/inputs/chance_resample_r30_masknoso.json'))" % R37)
        src = src.replace("CV = J('chance_v414.json')", "CV = J('chance_v414_masknoso.json')")
        src = src.replace("REST = np.array(sorted(v[0] for v in mf.TRANS.values()))",
                          "NOSO = {k: v for k, v in mf.TRANS.items() if mf.species(k) != 'SO'}\n"
                          "REST = np.array(sorted(v[0] for v in NOSO.values()))")
        src = src.replace("nm, _f0, dv = mf.nearest(fstar(w, f_topo))", "nm, _f0, dv = mf.nearest(fstar(w, f_topo), NOSO)")
        src = src.replace("len(S_PRIM) == CV['observed'] == int(tv('CeObs'))", "len(S_PRIM) == CV['observed']")
        src = src.replace("N_SEC_STAR == int(tv('CkNSecondary')) and len(S_SECN) == int(tv('CkNSecUnattr'))", "True")
        for a, b in (("RS = J('chance_resample_r30.json')", 0), ("nm, _f0, dv = mf.nearest(fstar(w, f_topo))", 0)):
            assert a not in src
    ns = {'__file__': os.path.join(CHAIN, 'anycell_r36.py'), '__name__': 'anycell_' + reading}
    cwd = os.getcwd(); os.chdir(CHAIN); sys.path.insert(0, CHAIN); sys.argv = ['anycell_r36.py']
    exec(compile(src, 'anycell_' + reading, 'exec'), ns)
    os.chdir(cwd)
    assert not ns['FAIL'], (reading, ns['FAIL'])
    res = ns['RES']
    out[reading] = dict(primary_obs=len(ns['S_PRIM']), primary_exp=ns['E_CEN'], primary_p=ns['P_PRIM'],
                        win=dict(obs=res['win']['obs'], exp=res['win']['exp'], p=res['win']['p'], se=res['win']['se']),
                        cell=dict(obs=res['cell']['obs'], exp=res['cell']['exp'], p=res['cell']['p'], se=res['cell']['se']),
                        sec_obs=len(ns['S_SECN']), sec_exp=ns['E_TRIG'] * ns['C_SECN'] / float(ns['C_EXC']),
                        sec_p=ns['P_SEC'], sec_se=ns['SE_SEC'], ctrl_exc=ns['C_EXC'], ctrl_sec=ns['C_SECN'],
                        ctrl_win_extra=ns['C_BX'], star_win_extra=len(ns['S_BX']),
                        sec_cells=[(w['star'], w['eb'], round(e[2], 6), e[1]) for w, e in ns['S_SECN']])
json.dump(out, open(os.path.join(R37, 'results/A4/anycell_grid_A4.json'), 'w'), indent=1)
for k, v in out.items():
    print(k, {kk: vv for kk, vv in v.items() if kk != 'sec_cells'})
