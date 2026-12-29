#!/usr/bin/env python3
r"""fig_r55.py -- r55 FIG (\Bf, run 5570): figures for v4.55.  Computes NO new statistic (rules_r55 FIG55-1..5).

Reuses fig_r54.py (copied here) -> fig_r53 -> ... -> fig_r50 on the v4.50 record tree r50build/i50/chain (READ-ONLY; shadow in
  Fig. 1a eirp_context_a_v55 (FIG55-2): van Maanen's Star (record 'Wolf 28') at its r55 Table 6 limit (results/C/vma_table6_row.csv,
          5.18e14 W; was 5.26e14); HIP 10679 drawn once as a coarse-only (grey) system at its C55-R1 coarse limit
          (results/C/coarse61_limits.csv ul_table, 4.43e16 W).  Every other point as v4.54.
  Coverage coverage_v55 (FIG55-3): van Maanen's three new coarse windows (results/C/hyd/vma_window_limits_c55.csv, i >= 90000)
          added to the coarse profile of that system (record catalogue checks run first, on the record catalogue).
  Cumulative limits occ_limits_v55 (FIG55-1): fig9_r53.py with the legend "90 per cent limit (most sensitive window)"; same
          60 steps as occ_limits_v53 (asserted against the Fig. 1a / Table 5 set).
  Unchanged: eirp_context_b_v54 (the three new windows sit on existing symbols; checked), bl_threshold_v54 (median 2,315 = L r55),
          selection_v52, limit_example_v51, lines_example_v52, cofeat_v54, event_crossings_v54.
Usage: source <work>/SETI/r43build/env.sh; cd code/FIG; MPLCONFIGDIR=../../tmpFIG/mpl TMPDIR=../../tmpFIG python3 fig_r55.py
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
assert R55.endswith('review_r55'), R55
R54 = '<work>/SETI/review_r54'
RES, OUT = B.RES, B.OUT
assert RES == os.path.join(R55, 'results', 'FIG'), RES
REC = A.REC
TMP = P53.TMP
REPORT = {}
CRES = os.path.join(R55, 'results', 'C')

# ---------------------------------------------------------------- r55 inputs (values = C's Table 6 rows; no computation)
def coarse_table_r55():
    """tab_coarse_L54.csv with van Maanen's ul_table_W replaced by C's r55 Table 6 row (FIG55-2)."""
    rows = list(csv.DictReader(open(os.path.join(R54, 'results', 'L', 'tab_coarse_L54.csv'))))
    vma = list(csv.DictReader(open(os.path.join(CRES, 'vma_table6_row.csv'))))
    assert len(vma) == 1 and vma[0]['system'] == 'Wolf 28', vma
    n = 0
    for r in rows:
        if r['system'] == 'Wolf 28':
            REPORT['vma_old_new_W'] = [float(r['ul_table_W']), float(vma[0]['ul_table_W'])]
            r['ul_table_W'] = vma[0]['ul_table_W']
            n += 1
    assert n == 1
    p = os.path.join(RES, 'tab_coarse_fig_r55.csv')
    with open(p, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    return p


def hip_r55():
    r = [x for x in csv.DictReader(open(os.path.join(CRES, 'coarse61_limits.csv'))) if x['system'] == 'HIP10679']
    assert len(r) == 1, r
    v = float(r[0]['coarse_ul_table_W'])
    REPORT['hip10679_W'] = v
    assert 4.3e16 < v < 4.5e16, v     # C55-R1: 4.4e16 W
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
               R54_BRIGHT=os.path.join(R54, 'results', 'L', 'tab_bright_L54.csv'),
               R55_COARSE_EXTRA=json.dumps(hip_r55()), R55_VMA_WINDOWS=json.dumps(vma_windows()))
    logs = {}
    for f, pdfs in (('w42_fig_coverage.py', [('coverage_r42.pdf', 'coverage_v55.pdf')]),
                    ('make_fig_context_v410.py', [('eirp_context_a.pdf', 'eirp_context_a_v55.pdf'),
                                                  ('eirp_context_b.pdf', 'eirp_context_b_check_v55.pdf')])):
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
    occ()
    json.dump(REPORT, open(os.path.join(RES, 'fig_r55_report.json'), 'w'), indent=1, default=str)
    print('fig_r55 done')


# ---------------------------------------------------------------- suggested captions (\BfCap*; W owns captions and may ignore them)
CAP = {}
CAP['BfCapContext'] = (
    'This survey among published technosignature searches. (a)~The 90 per cent limit on EIRP against distance for each system '
    'of this survey, as in Tables~\\ref{tab:persys} and~\\ref{tab:coarse}, in blue where the limit comes from fine channels and in grey '
    'where the system has only a coarse-channel limit. The bright stars with their own limits (Section~\\ref{sec:sample}) are included. '
    'The inset enlarges the systems between 10 and 20\\,pc, and the dashed line marks the benchmark dish. The two squares are the limits '
    '\\citet{Margot2023} quote for transmitters at 100\\,pc and 6.1\\,kpc, and the triangle is \\citet{Mason2025}, both at '
    'their published thresholds. (b)~Native channel width against observing frequency.',
    'Fig. 1 (fig:context; eirp_context_a_v55 + eirp_context_b_v54). r55: van Maanen 5.2e14 (C VMA), HIP 10679 coarse-only 4.4e16 (C55-R1)')
CAP['BfCapPipeline'] = (
    'The search. The numbered boxes are the subsections of Section~\\ref{sec:method}. The left column finds and tests features '
    'at each star, and the right column measures what the search could have found.',
    'Fig. 3 (fig:pipeline, pipeline_v55): caption unchanged; box 3.6 third item now "searched in every system"')
CAP['BfCapLimits'] = (
    'Number of systems with a 90 per cent limit at or below a given EIRP, for the fine-channel sample (\\PlNSysLim{} systems). '
    'Dotted lines mark the Arecibo planetary radar and $10^{15}$\\,W.',
    'cumulative limits (fig:limits, occ_limits_v55): legend "90 per cent limit"; caption names the sample (W PLAN CO-4)')
CAP['BfCapCoverage'] = (
    'Frequency coverage. The number of systems observed at each sky frequency in each ALMA band, with fine-channel '
    'windows in blue and coarse-channel windows in grey. Every window is counted, including those that set no limit, and so are the '
    'frequencies of molecular lines that the limits leave out.',
    'coverage (fig:coverage, coverage_v55): + van Maanen\'s three coarse windows; v4.54 caption with "coarse-channel"')


def write_captions():
    mac = {k: dict(value=v, meaning=m, source='code/FIG/fig_r55.py') for k, (v, m) in CAP.items()}
    bad = ('peak value', 'slice', ' track', ' tone', 'control', 'union', 'holdout', 'stationary', 'unexplained', 'threshold power',
           'best-fitting', 'low-resolution', 'upper limit', 'disfavour', 'per GHz')
    for k in mac:
        assert k.startswith('Bf') and k.isalpha(), k
        assert ';' not in mac[k]['value'], k
        assert not any(b in mac[k]['value'] for b in bad), (k, [b for b in bad if b in mac[k]['value']])
    with open(os.path.join(RES, 'survey_numbers_round5570.tex'), 'w') as fh:
        fh.write('% r55 FIG (\\Bf, run 5570): suggested figure captions. Generated by code/FIG/fig_r55.py.\n')
        for k, v in mac.items():
            fh.write('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%% %s\n' % (k, k, v['value'], v['meaning']))
    json.dump(mac, open(os.path.join(RES, 'macros_FIG.json'), 'w'), indent=1)
    print('captions: %d macros' % len(mac))


if __name__ == '__main__':
    write_captions()
