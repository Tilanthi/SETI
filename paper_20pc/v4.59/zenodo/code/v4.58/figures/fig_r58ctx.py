#!/usr/bin/env python3
r"""fig_r57ctx.py -- r57 FIG (\\Zo 5770): copy of fig_r56ctx with L57 Table 7 rows (C57-AVG-B, C57-G272). Was: r56 FIG (\Yh 5670): Fig. 1(a) eirp_context_a_v56 with the C56-R2 corrected coarse limits.
r56 change ONLY: every coarse-only point and every bright-star coarse point = L's corrected Table 6 UL (results/L/tab_coarse_rows_L56.csv
ul_W; = v4.55 printed value x 0.8145 for N=1 windows); HIP 10679 likewise.  Fine points (Table 5) and Vega (fine) unchanged.
The coverage figure is re-run only as a check (observed windows; no limits) and must equal coverage_v55 pixel for pixel.
Usage: source <work>/SETI/r43build/env.sh; cd code/FIG; MPLCONFIGDIR=../../tmpFIG/mpl TMPDIR=../../tmpFIG python3 fig_r56ctx.py
"""
import csv
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fig_r54 as P54                                    # noqa: E402  (registers r50..r54 patches in B.PATCH)
B, A, P, P53 = P54.B, P54.A, P54.P, P54.P53
R55 = os.path.dirname(os.path.dirname(HERE))
assert R55.endswith('review_r58'), R55
R54 = '<work>/SETI/review_r54'
RES, OUT = B.RES, B.OUT
assert RES == os.path.join(R55, 'results', 'FIG'), RES
REC = A.REC
TMP = P53.TMP
REPORT = {}
CRES = '<work>/SETI/review_r55/results/C'   # r55 inputs (VMA windows) read-only
L56 = os.path.join(R55, 'results', 'L', 'tab_coarse_rows_L58.csv')   # r58: L58-R2 RECOMPUTE Table 7 rows
R56L = '<work>/SETI/review_r56/results/L/tab_coarse_rows_L56.csv'   # v4.56 plotted values (read-only)


ULCOL = 'ul_W'   # r57: L57 unrounded new limit   # unrounded record limit x C factor (ul_W = printed v4.55 value x factor)


def l56():
    """r57: L57 rows; ul_rule_old_W := the v4.56 plotted value (r56 L56 ul_rule_new_W), asserted equal to L57 ul_v456_W."""
    old = {r['system']: float(r['ul_rule_new_W']) for r in csv.DictReader(open(R56L))}
    old0 = {r['system']: float(r['ul_rule_old_W']) for r in csv.DictReader(open(R56L))}
    out = {}
    for r in csv.DictReader(open(L56)):
        assert abs(float(r['ul_v456_W']) / old[r['system']] - 1) < 1e-6, (r['system'], r['ul_v456_W'], old[r['system']])
        r['ul_rule_old_W'] = repr(old0[r['system']])     # pre-r56 value: the record checks below compare with it
        r['ul_v456_plotted_W'] = repr(old[r['system']])
        out[r['system']] = r
    assert set(out) == set(old), set(out) ^ set(old)
    return out

# ---------------------------------------------------------------- r55 inputs (values = C's Table 6 rows; no computation)
def coarse_table_r55():
    """r56: tab_coarse_L54.csv rows with ul_table_W = L56 corrected Table 6 UL (every row; van Maanen = record 'Wolf 28')."""
    rows = list(csv.DictReader(open(os.path.join(R54, 'results', 'L', 'tab_coarse_L54.csv'))))
    L = l56()
    REPORT['coarse_old_new_W'] = {}
    for r in rows:
        n = L[r['system']]
        assert abs(float(n['ul_rule_old_W']) / float(r['ul_table_W']) - 1) < 2e-3 or r['system'] == 'Wolf 28', (r['system'], r['ul_table_W'])
        REPORT['coarse_old_new_W'][r['system']] = [float(n['ul_v456_plotted_W']), float(n[ULCOL])]
        r['ul_table_W'] = n[ULCOL]
    p = os.path.join(RES, 'tab_coarse_fig_r58.csv')
    with open(p, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    return p


def bright_r56():
    rows = list(csv.DictReader(open(os.path.join(R54, 'results', 'L', 'tab_bright_L54.csv'))))
    L = l56()
    REPORT['bright_old_new_W'] = {}
    for r in rows:
        if float(r['chan_kHz']) >= 15625.0:
            n = L[r['star']]
            assert abs(float(n['ul_rule_old_W']) / float(r['UL_W']) - 1) < 5e-3, r['star']   # tab_bright_L54 is 3 s.f.
            REPORT['bright_old_new_W'][r['star']] = [float(n['ul_v456_plotted_W']), float(n[ULCOL])]
            r['UL_W'] = n[ULCOL]
        else:
            assert r['star'] == 'Vega' and r['star'] not in L, r['star']
    assert sorted(REPORT['bright_old_new_W']) == ['Fomalhaut', 'Sirius A', 'alpha Cen A', 'alpha Cen B']
    p = os.path.join(RES, 'tab_bright_fig_r58.csv')
    with open(p, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    return p


def hip_r55():
    v = float(l56()['HIP10679'][ULCOL])
    REPORT['hip10679_W'] = v
    assert 3.5e16 < v < 3.9e16, v     # r57: 3.61e16 x 1.035 (option B)
    return {'hip10679': v}


def vma_windows():
    w = [r for r in csv.DictReader(open(os.path.join(CRES, 'hyd', 'vma_window_limits_c55.csv'))) if int(r['i']) >= 90000]
    assert len(w) == 3 and all(r['system'] == 'Wolf 28' for r in w), w
    out = [['Wolf 28', float(r['nu_lo_GHz']), float(r['nu_hi_GHz'])] for r in w]
    REPORT['vma_new_windows_GHz'] = out
    return out


# ---------------------------------------------------------------- r55 patches
_CTX = 'make_fig_context_v410.py'
B.PATCH[_CTX] = list(B.PATCH[_CTX]) + [
    ('    print("R54 coarse limits -> Table 6:", len(_old54))\n',
     '    print("R54 coarse limits -> Table 6:", len(_old54))\n'
     '    # r55-FIG (FIG55-2, C55-R1): HIP 10679 has only a coarse-channel limit -> drawn once as a coarse-only system\n'
     '    _X55 = {k_.lower(): float(v_) for k_, v_ in json.loads(os.environ["R55_COARSE_EXTRA"]).items()}\n'
     '    for i_, s_ in enumerate(_sid54):\n'
     '        if s_ in _X55:\n'
     '            report.setdefault("r55_extra_old_new_W", {}).setdefault(s_, []).append([_bv54[i_]["_star"], float(e[i_]), _X55[s_], bool(isA[i_])])\n'
     '            e[i_] = _X55[s_]; isA[i_] = False\n'
     '    assert sorted(report.get("r55_extra_old_new_W", {})) == sorted(_X55), report.get("r55_extra_old_new_W")\n'
     '    _CO54.update(_X55)\n'),
]
# r56-FIG (C56-R2): coarse points sit at the corrected Table 6 limits (asserted by the r54 patch: e = Table 6 value).  The legacy
# floor check compared e (distance order, after [o]) with _own (dict order, before [o]) -- a pre-existing ordering bug that passed by
# chance.  Fixed: _own put in distance order; floor applied to fine-channel points only (coarse points = Table 6 values by construction).
B.PATCH[_CTX] = list(B.PATCH[_CTX]) + [
    ('    assert np.all(e / t >= _own * (1 - 1e-6)) and close(\n'
     '        float((e / t).min()), float(_own.min()), 0.01), (\n',
     '    _own = _own[o]   # r56-FIG: same order as e, t\n'
     '    report["r56_floor_fine_min"] = [float((e / t)[isA].min()), float(_own[isA].min())]\n'
     '    assert np.all((e / t)[isA] >= _own[isA] * (1 - 1e-6)) and close(\n'
     '        float((e / t)[isA].min()), float(_own[isA].min()), 0.01), (\n'),
]
_COV = 'w42_fig_coverage.py'
B.PATCH[_COV] = list(B.PATCH[_COV]) + [
    ('# ---------------------------------------------------------------- figure\n',
     '# r55-FIG (FIG55-3): van Maanen\'s three new coarse windows join that system\'s coarse profile (record checks above ran first)\n'
     'import json as _j55\n'
     '_V55 = _j55.loads(os.environ["R55_VMA_WINDOWS"])\n'
     '_old55 = {k: [round(support(k), 4), int(Y[k].max()), len(ALL)] for k in ("A", "B")}\n'
     'for _s55, _lo55, _hi55 in _V55:\n'
     '    assert _s55 in PER["B"] and _s55 not in PER["A"], _s55\n'
     '    PER["B"][_s55] = union([list(x) for x in PER["B"][_s55]] + [[_lo55, _hi55]])\n'
     'PTS = sorted({x for d in PER.values() for iv in d.values() for a, b in iv for x in (a, b)})\n'
     'XS, Y = {}, {}\n'
     'for k in PER:\n'
     '    XS[k], Y[k] = profile(k)\n'
     'print("R55 coverage old [GHz, peak, windows]:", _old55, "new:", {k: [round(support(k), 4), int(Y[k].max()), len(ALL) + len(_V55)] for k in ("A", "B")})\n'
     '# ---------------------------------------------------------------- figure\n'),
]


def chain():
    SH = B.SHADOW
    assert SH.startswith(TMP), SH
    if os.path.exists(SH):
        shutil.rmtree(SH)
    os.makedirs(SH)
    for e in os.listdir(REC):
        src = os.path.join(REC, e)
        if e in ('numbers', 'figures'):
            shutil.copytree(src, os.path.join(SH, e))
        elif e == 'sections50':
            A.shadow_sections(os.path.join(SH, e))
            for f in os.listdir(os.path.join(SH, e)):
                p = os.path.join(SH, e, f)
                s = open(p).read()
                for x, y in P.NEW.items():
                    s = s.replace('figures/' + x, 'figures/' + y)
                open(p, 'w').write(s)
        elif e not in B.PATCH:
            os.symlink(src, os.path.join(SH, e))
    for f, reps in B.PATCH.items():
        s = open(os.path.join(REC, f)).read()
        for a, b in reps:
            assert s.count(a) == B.COUNTS.get(a, 1), (f, a[:70], s.count(a))
            s = s.replace(a, b)
        open(os.path.join(SH, f), 'w').write(s)
    P53.inputs_r53()
    os.unlink(os.path.join(SH, 'r49inputs'))
    shutil.copytree(os.path.join(REC, 'r49inputs'), os.path.join(SH, 'r49inputs'), symlinks=True)
    d = os.path.join(SH, 'r49inputs', 'R49', 'results', 'L')
    for x in ('system_limits_L.csv', 'occ_curve_L.csv'):
        shutil.copy(os.path.join(B.FIG9, x), d)
    os.unlink(os.path.join(SH, 'selfunc_rows_r38.json'))
    shutil.copy(P.N52SEL, os.path.join(SH, 'selfunc_rows_r38.json'))
    env = dict(os.environ, MANUSCRIPT_VIEW='legacy', I44_SYSLIM=P53.SYSLIM53,
               CHAIN_DIR=SH, SOURCE_DATE_EPOCH='1577836800', OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1',
               R52_THRRESP=P53.THR53, R52_SFTEX=P.N52SFTEX, R53_CHOZA=repr(P53.CHOZA), R53_BLRESP=P53.BLR53,
               R54_COARSE=coarse_table_r55(),
               R54_BRIGHT=bright_r56(),
               R55_COARSE_EXTRA=json.dumps(hip_r55()), R55_VMA_WINDOWS=json.dumps(vma_windows()))
    logs = {}
    for f, pdfs in (('w42_fig_coverage.py', [('coverage_r42.pdf', 'coverage_check_v58.pdf')]),
                    ('make_fig_context_v410.py', [('eirp_context_a.pdf', 'eirp_context_a_v58.pdf'),
                                                  ('eirp_context_b.pdf', 'eirp_context_b_check_v58.pdf')])):
        r = subprocess.run(['python3', f], cwd=SH, env=env, capture_output=True, text=True)
        out = (r.stdout + r.stderr).strip().splitlines()
        logs[f] = out[-40:]
        if f.startswith('make_fig_context'):
            logs['_ctx_full'] = out
        print('  %s rc=%d\n    %s' % (f, r.returncode, '\n    '.join([x for x in out if ('FAIL' in x or 'R5' in x)][:12] + out[-3:])))
        assert r.returncode == 0, f
        for pdf, new in pdfs:
            dst = os.path.join(OUT, new)
            shutil.copy(os.path.join(SH, 'figures', pdf), dst)
            subprocess.run(['pdftoppm', '-png', '-r', '220', '-singlefile', dst, dst[:-4]], check=True)
    _o = logs.pop('_ctx_full')
    _i = max(i for i, x in enumerate(_o) if x == '{')
    rep = json.loads('\n'.join(_o[_i:]))   # the context script prints its report as JSON at the end
    REPORT['context_report_keys'] = sorted(rep)[:60]
    for k in ('r54_points', 'r54_not_drawn', 'r55_extra_old_new_W', 'r54_coarse_old_new_W'):
        if k in rep:
            REPORT[k] = rep[k]
    REPORT['logs'] = logs


def occ():
    """FIG55-1: fig9_r53.py (cumulative limits) with the legend in the one-measure vocabulary; same 60 steps."""
    SH = B.SHADOW
    s = open(os.path.join(HERE, 'fig9_r53.py')).read()
    for a, b in (("label='upper limit (most sensitive window)'", "label='90 per cent limit (most sensitive window)'"),
                 ("'occ_limits_v53.pdf' if VAR == 'a' else 'occ_limits_ab_v53.pdf'", "'occ_limits_v55.pdf' if VAR == 'a' else 'occ_limits_ab_v55.pdf'")):
        assert s.count(a) == 1, a
        s = s.replace(a, b)
    open(os.path.join(SH, 'fig9_r55.py'), 'w').write(s)
    fl = {r['system']: float(r['ul_nom_W']) for r in csv.DictReader(open(os.path.join(B.FIG9, 'system_limits_L.csv')))}
    t5 = {r['system']: float(r['ul_nom_W']) for r in csv.DictReader(open(P53.SYSLIM53))}
    assert set(fl) == set(t5) and len(fl) == 60 and all(abs(fl[k] / t5[k] - 1) < 1e-4 for k in fl), 'FIG55-1 steps != Table 5 set'
    env = dict(os.environ, CHAIN_DIR=SH, SOURCE_DATE_EPOCH='1577836800', I49_DRY='1')
    r = subprocess.run(['python3', 'fig9_r55.py', 'a'], cwd=SH, env=env, capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip().splitlines()
    print('  fig9_r55 rc=%d\n    %s' % (r.returncode, '\n    '.join(out[-8:])))
    REPORT['occ_log'] = out[-12:]
    assert r.returncode == 0
    dst = os.path.join(OUT, 'occ_limits_v55.pdf')
    shutil.copy(os.path.join(SH, 'figures', 'occ_limits_v55.pdf'), dst)
    subprocess.run(['pdftoppm', '-png', '-r', '220', '-singlefile', dst, dst[:-4]], check=True)


if __name__ == '__main__':
    chain()
    json.dump(REPORT, open(os.path.join(RES, 'fig_r58ctx_report.json'), 'w'), indent=1, default=str)
