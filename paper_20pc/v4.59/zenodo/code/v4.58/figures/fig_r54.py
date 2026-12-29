#!/usr/bin/env python3
r"""fig_r54.py -- r54 FIG (\Af, run 5450): figures for v4.54.  Computes NO new statistic (RULES_r54 FIG54-1..5).

Reuses fig_r53.py (copied here; r53 inputs pinned to work_r53) -> fig_r52 -> fig_r51 -> fig_r50 on the v4.50 record tree
r50build/i50/chain (READ-ONLY; shadow in work_r54/tmpFIG/shadow).  r54 changes:
  Fig. 1a eirp_context_a_v54 (FIG54-1, C54-FIG1): this survey's 90 per cent limits only (one filled symbol per system, same values
          as v4.53); no threshold powers; Breakthrough Listen removed (Fig. 10 only); Margot+23 and Mason+25 as published.
  Fig. 10 bl_threshold_v54 (fig10_r54.py, FIG54-2): BL thresholds / s_bar (0.7737) and 51 Eri share 0.73 -> 0.863.
  Fig. 7  event_crossings_v54 (FIG54-4): panel titles (b) "shifted along the dashed path", (c) "summed along that path".
  Fig. 6  cofeat_v54 (fig_cofeat_r54.py, FIG54-4): TWA 3A legend "along the trial path with the largest T".
  Fig. 3  pipeline_v54 (pipeline_r54.py, FIG54-3; W/FIG_TITLES.md r54).
  Figs 1(b), 9 eirp_context_b_v54, coverage_v54: legends 'fine channels' / 'coarse channels' (one name for the coarse data).
  Unchanged (v4.53 files kept): selection_v52, lines_example_v52,
          limit_example_v51, occ_limits_v53.
Usage: source <work>/SETI/r43build/env.sh; cd code/FIG; MPLCONFIGDIR=../../tmpFIG/mpl TMPDIR=../../tmpFIG python3 fig_r54.py --chain --cofeat --pipeline
"""
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fig_r53 as P53                                    # noqa: E402  (registers r50..r53 patches in B.PATCH)
P = P53.P
A = P53.A
B = P53.B
R54 = os.path.dirname(os.path.dirname(HERE))
RES, OUT = B.RES, B.OUT
assert RES == os.path.join(R54, 'results', 'FIG'), RES
REC = A.REC
TMP = P53.TMP
REPORT = {}


def _patched(f):
    s = open(os.path.join(REC, f)).read()
    for a, b in B.PATCH.get(f, []):
        assert s.count(a) == B.COUNTS.get(a, 1), (f, a[:70])
        s = s.replace(a, b)
    return s


def _block(s, start, end):
    """Exact text from `start` up to and including `end` (both unique), for a literal patch."""
    assert s.count(start) == 1, start
    i = s.index(start)
    j = s.index(end, i)
    assert s.count(s[i:j + len(end)]) == 1
    return s[i:j + len(end)]


# ---------------------------------------------------------------- r54 patches of Fig. 1 (after r50..r53)
_CTX = 'make_fig_context_v410.py'
_S = _patched(_CTX)
_LIT_OLD = _block(_S, '    for key in ("enriquez2017", "price2020", "margot2023", "mason2025"):\n        L = LIT[key]\n        xs_ = ',
                  '                ha="right", va="center", zorder=6)\n')
_LEG_OLD = _block(_S, '    handles.insert(1, Line2D([], [], ls="none", marker="o", mfc="none", mec="#0072B2", mew=0.6, ms=3.7))\n',
                  '        labels.append(_lit_legend(key))\n')
_SYM = ('        # r54-FIG (FIG54-1, C54-FIG1): ONE sensitivity measure -- the 90 per cent limit, one filled symbol per system\n'
        '        _msk = _msk & _draw54   # r54 loop 2: one symbol per system with a printed limit\n'
        '        ax.scatter(d[_msk], e[_msk], s=12 * _sz, marker=_mk, facecolor=_col, edgecolor="white", linewidths=0.25,\n'
        '                   alpha=0.92, zorder=4)\n')
_SYMIN = ('        _msk = _msk & _draw54\n'
          '        axin.scatter(d[_msk], e[_msk], s=12 * _sz, marker=_mk, facecolor=_col, edgecolor="white", linewidths=0.25, alpha=0.92, zorder=4)\n')
B.PATCH[_CTX] = list(B.PATCH[_CTX]) + [
    ('        ax.vlines(d[_msk], np.minimum(tp, e)[_msk], np.maximum(tp, e)[_msk],\n'
     '                  lw=0.45, color=_col, alpha=0.40, zorder=3)\n'
     '        ax.scatter(d[_msk], e[_msk], s=13 * _sz, marker=_mk, facecolor="none",\n'
     '                   edgecolor=_col, linewidths=0.6, alpha=0.95, zorder=4)\n'
     '        ax.scatter(d[_msk], tp[_msk], s=11 * _sz, marker=_mk, facecolor=_col,\n'
     '                   edgecolor="none", alpha=0.85, zorder=5)\n', _SYM),
    ('    _yv = np.concatenate([tp[_zi], e[_zi]])\n', '    _yv = e[_zi & _draw54]   # r54-FIG: limits only\n'),
    ('        axin.vlines(d[_msk], np.minimum(tp, e)[_msk], np.maximum(tp, e)[_msk], lw=0.45, color=_col, alpha=0.40, zorder=3)\n'
     '        axin.scatter(d[_msk], e[_msk], s=13 * _sz, marker=_mk, facecolor="none", edgecolor=_col, linewidths=0.6, alpha=0.95, zorder=4)\n'
     '        axin.scatter(d[_msk], tp[_msk], s=11 * _sz, marker=_mk, facecolor=_col, edgecolor="none", alpha=0.85, zorder=5)\n', _SYMIN),
    # (ordinate range kept as v4.53: raising its floor moves the 10-20 pc inset onto the benchmark label)
    (_LIT_OLD,
     '    # r54-FIG (FIG54-1): Breakthrough Listen only in Fig. 10; the other searches ONE symbol each, at the value as published\n'
     '    for key in ("margot2023", "mason2025"):\n'
     '        L = LIT[key]\n'
     '        xs_ = [p[0] for p in L["pts"]]\n'
     '        y_pub = [p[1] for p in L["pts"]]\n'
     '        report.setdefault("r54_lit_published_W", {})[key] = y_pub\n'
     '        ax.scatter(xs_, y_pub, s=L["size"] * 2.4, marker=L["marker"], color="white", edgecolor="none", zorder=5)\n'
     '        ax.scatter(xs_, y_pub, s=L["size"] * 1.6, marker=L["marker"], color=L["colour"], edgecolor="k", linewidths=0.8, zorder=6)\n'),
    (_LEG_OLD,
     '    labels = ["this survey, fine channels",\n'
     '              "this survey, coarse channels only",\n'
     '              "benchmark transmitter, $%s$ W" % texval("BenchEirp")]\n'
     '    for key in ("margot2023", "mason2025"):\n'
     '        L = LIT[key]\n'
     '        handles.append(Line2D([], [], ls="none", marker=L["marker"],\n'
     '                              mfc=L["colour"], mec="k", mew=0.7, ms=4.4))\n'
     '        labels.append(_lit_legend(key))\n'),
]

# ---------------------------------------------------------------- r54 patches of Fig. 7 (61 Vir) panel titles (FIG54-4)
_EV = 'events_v412.py'
B.PATCH[_EV] = list(B.PATCH[_EV]) + [
    ("ax.set_title('(b) shifted along the best-fitting drift', fontsize=6.8)",
     "ax.set_title('(b) shifted along the dashed path', fontsize=6.8)   # r54-FIG (FIG54-4)"),
    ("ax.set_title('(c) summed along that drift', fontsize=6.8)",
     "ax.set_title('(c) summed along that path', fontsize=6.8)   # r54-FIG (FIG54-4)"),
]

# ---------------------------------------------------------------- r54: one name for the coarse data in Figs 1(b) and 9 (vocabulary)
B.PATCH[_CTX] = list(B.PATCH[_CTX]) + [
    ('label="this survey, carrier search")', 'label="this survey, fine channels")   # r54-FIG'),
    ('label="this survey, low-resolution windows")', 'label="this survey, coarse channels")   # r54-FIG'),
]
B.PATCH[_CTX] = list(B.PATCH[_CTX]) + [   # r54-FIG loop 1 (COORD): y label names the one measure
    ('ax.set_ylabel("minimum detectable EIRP (W)", fontsize=7.0, labelpad=1.5)',
     'ax.set_ylabel("90 per cent EIRP limit (W)", fontsize=7.0, labelpad=1.5)'),
]
# r54-FIG loop 2 (COORD, panel C): every plotted limit = the printed table limit.  Coarse-only systems take Table 6's UL
#   (L tab_coarse_L54.csv ul_table_W, coherence included; the record catalogue value had no coherence); the bright stars with
#   their own limits (L tab_bright_L54.csv: alpha Cen A, B, Sirius A, Fomalhaut coarse; Vega fine) are drawn with the same symbols;
#   the two Margot+23 squares are their limits quoted at 100 pc and 6132 pc (caption).
B.PATCH[_CTX] = list(B.PATCH[_CTX]) + [
    ('    _nv44 = _nv44[o]   # r44-I\n',
     '    _nv44 = _nv44[o]   # r44-I\n'
     '    _bv54 = [list(best.values())[i_] for i_ in o]\n'
     '    _sid54 = [str(r_.get("system_id", "")).lower() for r_ in _bv54]\n'
     '    _CO54 = {r_["system"].lower(): float(r_["ul_table_W"]) for r_ in csv.DictReader(open(os.environ["R54_COARSE"]))}\n'
     '    _old54 = {}\n'
     '    for i_, s_ in enumerate(_sid54):\n'
     '        if not isA[i_]:\n'
     '            assert s_ in _CO54, ("coarse-only star not in Table 6", s_, sorted(_CO54))\n'
     '            _old54[s_] = float(e[i_]); e[i_] = _CO54[s_]\n'
     '    assert sorted(_old54) == sorted(_CO54), (sorted(_old54), sorted(_CO54))\n'
     '    report["r54_coarse_old_new_W"] = {k_: [_old54[k_], _CO54[k_]] for k_ in _old54}\n'
     '    print("R54 coarse limits -> Table 6:", len(_old54))\n'
     '    # one symbol per SYSTEM with a printed limit: fine systems must be in Table 5 (I44_SYSLIM), coarse in Table 6;\n'
     '    #   a multi-star system is drawn once (at the star named like the system, else the first)\n'
     '    _T5 = {r_["system"].lower() for r_ in csv.DictReader(open(os.environ["I44_SYSLIM"]))}\n'
     '    _draw54 = np.zeros(len(_sid54), bool)\n'
     '    _seen54 = {}\n'
     '    for i_, s_ in enumerate(_sid54):\n'
     '        if (isA[i_] and s_ not in _T5) or (not isA[i_] and s_ not in _CO54):\n'
     '            continue\n'
     '        j_ = _seen54.get(s_)\n'
     '        if j_ is None or (_bv54[i_]["_star"].lower() == s_ and _bv54[j_]["_star"].lower() != s_):\n'
     '            _seen54[s_] = i_\n'
     '    _draw54[list(_seen54.values())] = True\n'
     '    assert sorted(_seen54) == sorted(_T5 | set(_CO54)), sorted(set(_T5 | set(_CO54)) ^ set(_seen54))\n'
     '    report["r54_not_drawn"] = [[r_["_star"], _sid54[i_], float(e[i_])] for i_, r_ in enumerate(_bv54) if not _draw54[i_]]\n'
     '    print("R54 drawn systems:", int(_draw54.sum()), "not drawn:", report["r54_not_drawn"])\n'
     '    report["r54_points"] = [[r_["_star"], _sid54[i_], float(d[i_]), float(e[i_]), bool(isA[i_])] for i_, r_ in enumerate(_bv54) if _draw54[i_]]\n'),
    ('    # r54-FIG (FIG54-1): Breakthrough Listen only in Fig. 10; the other searches ONE symbol each, at the value as published\n',
     '    _BR54 = list(csv.DictReader(open(os.environ["R54_BRIGHT"])))\n'
     '    for r_ in _BR54:\n'
     '        _fine = float(r_["chan_kHz"]) < 15625.0\n'
     '        ax.scatter([float(r_["d_pc"])], [float(r_["UL_W"])], s=12 * (1.0 if _fine else 1.05), marker="o" if _fine else "v",\n'
     '                   facecolor="#0072B2" if _fine else "#7F7F7F", edgecolor="white", linewidths=0.25, alpha=0.92, zorder=4)\n'
     '    report["r54_bright_W"] = {r_["star"]: [float(r_["d_pc"]), float(r_["UL_W"])] for r_ in _BR54}\n'
     '    _ac54 = [r_ for r_ in _BR54 if r_["star"] == "alpha Cen A"][0]\n'
     '    _lab_r36.append(ax.annotate(r"$\\alpha$ Cen", xy=(float(_ac54["d_pc"]), float(_ac54["UL_W"])), xytext=(0, -14),\n'
     '        textcoords="offset points", fontsize=fs_floor(drive), color="#7F7F7F", ha="center", va="top", zorder=7, bbox=dict(fc="white", ec="none", pad=0.3, alpha=0.85),\n'
     '        arrowprops=dict(arrowstyle="-", lw=0.4, color="#7F7F7F", shrinkA=0.5, shrinkB=2.0)))\n'
     '    # r54-FIG (FIG54-1): Breakthrough Listen only in Fig. 10; the other searches ONE symbol each, at the value as published\n'),
    ('        report.setdefault("r54_lit_published_W", {})[key] = y_pub\n',
     '        report.setdefault("r54_lit_published_W", {})[key] = y_pub   # Margot+23: two values (100 pc, 6132 pc); caption explains\n'),
]
_COV = 'w42_fig_coverage.py'
B.PATCH[_COV] = list(B.PATCH[_COV]) + [
    ("('B', '#c8c8c8', 'fill', 'low-resolution windows')", "('B', '#c8c8c8', 'fill', 'coarse-channel windows')"),
    ("('A', '#3a6ea5', 'fill', 'fine-channel windows (carrier search)')", "('A', '#3a6ea5', 'fill', 'fine-channel windows')"),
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
    shutil.copy(os.path.join(HERE, 'fig10_r54.py'), SH)
    env = dict(os.environ, MANUSCRIPT_VIEW='legacy', I44_SYSLIM=P53.SYSLIM53,
               CHAIN_DIR=SH, SOURCE_DATE_EPOCH='1577836800', OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1',
               R52_THRRESP=P53.THR53, R52_SFTEX=P.N52SFTEX, R53_CHOZA=repr(P53.CHOZA), R53_BLRESP=P53.BLR53,
               R54_COARSE=os.path.join(R54, 'results', 'L', 'tab_coarse_L54.csv'),
               R54_BRIGHT=os.path.join(R54, 'results', 'L', 'tab_bright_L54.csv'))
    for f, args, pdfs in (('fig10_r54.py', [], [('bl_threshold_v54.pdf', 'bl_threshold_v54.pdf')]),
                          ('events_v412.py', [], [('event_crossings.pdf', 'event_crossings_v54.pdf')]),
                          ('w42_fig_coverage.py', [], [('coverage_r42.pdf', 'coverage_v54.pdf')]),
                          ('make_fig_context_v410.py', [], [('eirp_context_a.pdf', 'eirp_context_a_v54.pdf'),
                                                            ('eirp_context_b.pdf', 'eirp_context_b_v54.pdf')])):
        r = subprocess.run(['python3', f] + args, cwd=SH, env=env, capture_output=True, text=True)
        out = (r.stdout + r.stderr).strip().splitlines()
        print('  %s %s rc=%d\n    %s' % (f, ' '.join(args), r.returncode,
                                         '\n    '.join([x for x in out if ('FAIL' in x or 'R5' in x or 'fig10' in x)][:12] + out[-3:])))
        assert r.returncode == 0, f
        for pdf, new in pdfs:
            dst = os.path.join(OUT, new)
            shutil.copy(os.path.join(SH, 'figures', pdf), dst)
            subprocess.run(['pdftoppm', '-png', '-r', '220', '-singlefile', dst, dst[:-4]], check=True)
    REPORT.update(P53.REPORT)
    REPORT['fig10'] = json.load(open(os.path.join(RES, 'fig10_r54.json')))
    json.dump(REPORT, open(os.path.join(RES, 'fig_r54_report.json'), 'w'), indent=1)


def cofeat():
    pull = '<work>/SETI/work_r49/results/V/cofeat'
    r = subprocess.run(['python3', os.path.join(HERE, 'fig_cofeat_r54.py'), pull, OUT], capture_output=True, text=True)
    print('  cofeat rc=%d %s' % (r.returncode, (r.stdout + r.stderr).strip().splitlines()[-1:]))
    assert r.returncode == 0


def pipeline():
    r = subprocess.run(['python3', os.path.join(HERE, 'pipeline_r54.py'), 'both'], capture_output=True, text=True)
    print('  pipeline rc=%d %s' % (r.returncode, (r.stdout + r.stderr).strip().splitlines()[-3:]))
    assert r.returncode == 0


if __name__ == '__main__':
    a = sys.argv[1:]
    if '--chain' in a:
        chain()
    if '--cofeat' in a:
        cofeat()
    if '--pipeline' in a:
        pipeline()


# ---------------------------------------------------------------- suggested captions (\AfCap*; W owns captions and may ignore them)
CAP = {}
CAP['AfCapPipeline'] = (
    'The search. The numbered boxes are the subsections of Section~\\ref{sec:method}. The left column finds and tests features '
    'at each star, and the right column measures what the search could have found.',
    'Fig. 3 (fig:pipeline, figures/pipeline_v54, \\columnwidth; text-width fallback pipeline_text_v54). W FIG_TITLES caption verbatim')
CAP['AfCapContext'] = (
    'This survey among published technosignature searches. (a)~The 90 per cent limit on EIRP against distance for each system '
    'of this survey, as in Tables~\\ref{tab:persys} and~\\ref{tab:coarse}, in blue where it has fine channels and in grey where it '
    'has coarse channels only. The bright stars with their own limits (Section~\\ref{sec:sample}) are included. The inset enlarges '
    'the systems between 10 and 20\\,pc, and the dashed line marks the benchmark dish. The two squares are the limits '
    '\\citet{Margot2023} quote for transmitters at 100\\,pc and 6.1\\,kpc, and the triangle is \\citet{Mason2025}, both at '
    'their published thresholds. (b)~Native channel width against observing frequency.',
    'Fig. 1 (fig:context; eirp_context_a_v54 + eirp_context_b_v54). One sensitivity measure (C54-FIG1); Breakthrough Listen only in Fig. 10')
CAP['AfCapLimitExample'] = (
    'How a limit is set, in the most sensitive window towards $\\epsilon$~Eri. (a)~One synthetic carrier added to the dynamic '
    'spectrum at the power recovered nine times in ten. (b)~The statistic $T$ with and without the carrier. (c)~The fraction of '
    'carriers recovered at $T \\geq \\QgCleanT$ against their EIRP, from Eq.~(\\ref{eq:ul}). That equation divides once by '
    'the beam response at the star (\\AeEpsA) and by the coherence. The spectra in (a) and (b) are not corrected for the beam. '
    'The nine-in-ten point is the limit.',
    'Fig. 4 (fig:limit, limit_example_v51 unchanged)')
CAP['AfCapCofeat'] = (
    'The three CO features: HD~285968, HD~139084 and TWA~3A. (a)~Spectrum at the star at zero drift, and for TWA~3A also along '
    'the trial path of largest $T$. The feature is dashed, and the catalogued cloud velocity or the centre of the TWA~3A disc line '
    'is dotted. (b)~CO in the ALMA archive images, with the star (cross), the beam (ellipse) and $\\pm3\\sigma$ contours.',
    'Fig. 6 (fig:cofeat, cofeat_v54: TWA 3A legend wording only)')
CAP['AfCapEvent'] = (
    'The strongest feature, towards 61~Vir on \\EvADate. (a)~The dynamic spectrum at the star, with the trial path of largest $T$ '
    'dashed (slope \\EvADrift\\,Hz\\,s$^{-1}$, observatory frame). (b)~The same rows shifted along that path. (c)~The statistic $T$ '
    'summed along the path, at the star (orange) and at blank-sky positions (grey). (d)~$T$ at the \\NCtrl{} blank-sky positions, '
    'with the value at the star (solid). For display each row averages \\UlEvIntPerRow{} integrations.',
    'Fig. 7 (fig:event, event_crossings_v54: panel titles (b), (c) only)')
CAP['AfCapLimits'] = (
    'Number of systems with a 90 per cent limit at or below a given EIRP, for the \\GoNSys{} systems with fine channels. '
    'Dotted lines mark the Arecibo planetary radar and $10^{15}$\\,W.',
    'Fig. 8 (fig:limits, occ_limits_v53 unchanged)')
CAP['AfCapCoverage'] = (
    'Number of systems observed at each sky frequency, by ALMA band, in fine-channel windows (blue) and coarse-channel windows (grey).',
    'Fig. 9 (fig:coverage, coverage_v54: legend wording only). Short form; W may keep the v4.53 caption with "coarse-channel"')
CAP['AfCapMultiband'] = (
    'Detection thresholds of Breakthrough Listen and of this survey for the \\AzBlN{} stars in common, for a steady unresolved '
    'carrier at a nominal S/N of \\AzBlSnr{} (Section~\\ref{sec:bl}). Open circles are the thresholds of \\citet{Price2020} at '
    '1.5, 2.3 and 3.0\\,GHz, filled circles are ours, and grey lines join each star\'s two lowest values. Both count the power '
    'left in the peak channel, averaged over the carrier\'s position within a channel \\citep{Choza2024}. The dotted line marks '
    'the Arecibo planetary radar.',
    'Fig. 10 (fig:multiband, bl_threshold_v54). sec:bl = W label of Section 6.3 (W to check). BL / 0.7737, 51 Eri share 0.863')


def write_captions():
    mac = {k: dict(value=v, meaning=m, source='code/FIG/fig_r54.py') for k, (v, m) in CAP.items()}
    bad = ('peak value', 'slice', ' track', ' tone', 'control', 'union', 'holdout', 'stationary', 'unexplained', 'threshold power',
           'best-fitting', 'low-resolution', 'upper limit', 'disfavour')
    for k in mac:
        assert k.startswith('Af') and k.isalpha(), k
        assert ';' not in mac[k]['value'], k
        assert not any(b in mac[k]['value'] for b in bad), (k, [b for b in bad if b in mac[k]['value']])
    with open(os.path.join(RES, 'survey_numbers_round5450.tex'), 'w') as fh:
        fh.write('% r54 FIG (\\Af, run 5450): suggested figure captions. Generated by code/FIG/fig_r54.py.\n')
        for k, v in mac.items():
            fh.write('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%% %s\n' % (k, k, v['value'], v['meaning']))
    json.dump(mac, open(os.path.join(RES, 'macros_FIG.json'), 'w'), indent=1)
    print('captions: %d macros' % len(mac))


if __name__ == '__main__':
    write_captions()
