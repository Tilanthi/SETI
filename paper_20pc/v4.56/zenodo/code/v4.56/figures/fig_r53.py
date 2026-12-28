#!/usr/bin/env python3
r"""fig_r53.py -- r53 FIG (\Pf, run 5350): figures for v4.53.  Computes NO new statistic (rules_r53 FIG53-1..7).

  Fig. 1a eirp_context_a_v53: open (as-published) Enriquez+17 / Price+20 GBT / Parkes symbols x Choza factor (\PzChozaFactor; values =
          Z's bl_points_Z.csv as_run_W_choza); kappa CrB limit 17e14 (L kapcrb_L53 option A) and its threshold power from the
          option-A window (r52 formula); 10-20 pc symbols enlarged in an inset (FIG53-2, POSTHOC: the capped jitter moved symbols < 1 pt).
  Fig. 9  occ_limits_v53 (fig9_r53.py): no coherence shading (C53-5); kappa CrB step at its option-A limit.
  Fig. 10 bl_threshold_v53 (fig10_r53.py): BL points unchanged; our kappa CrB point = option-A window.
  Fig. 4  pipeline_v53 (pipeline_r53.py; W/FIG_TITLES.md, seven boxes).
  Figs 1b, 2, 3, 5, 6, 7, 8 unchanged: v4.52 files kept (eirp_context_b_v52 regenerated here as a check only).
  Captions -> results/FIG/survey_numbers_round5350.tex + macros_FIG.json (\PfCap*; wording from W/PLAN_r53 sec. 6 + FIG_TITLES).
Usage: source <work>/SETI/r43build/env.sh; cd code/FIG; MPLCONFIGDIR=../../tmpFIG/mpl python3 fig_r53.py --chain --pipeline
"""
import csv
import json
import math
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fig_r52 as P                                      # noqa: E402  (registers the r50/r51/r52 patches in B.PATCH)
A = P.A
B = P.B
R53 = '<work>/SETI/review_r53'   # r54-FIG copy: r53 inputs pinned
R54 = os.path.dirname(os.path.dirname(HERE))
R52 = '<work>/SETI/review_r52'
RES, OUT = B.RES, B.OUT
assert RES == os.path.join(R54, 'results', 'FIG'), RES
REC = A.REC
TMP = os.path.join(R54, 'tmpFIG')
Z = os.path.join(R53, 'results', 'Z')
KAP = json.load(open(os.path.join(R53, 'results', 'L', 'kapcrb_L53.json')))
THR52 = os.path.join(R52, 'results', 'FIG', 'fig1a_thr_resp_r52.csv')
THR53 = os.path.join(RES, 'fig1a_thr_resp_r53.csv')
BLR53 = os.path.join(RES, 'blresp_r53.csv')
SYSLIM53 = os.path.join(RES, 'system_limits_fig1a_r53.csv')
PC = 3.0856775814913673e16
REPORT = {}


def zmac(name):
    return json.load(open(os.path.join(Z, 'macros_Z.json')))[name]['value']


CHOZA = float(zmac('PzChozaFactor'))
ZPTS = {r['system_or_label']: r for r in csv.DictReader(open(os.path.join(Z, 'bl_points_Z.csv'))) if r['figure'] == 'Fig1'}


def kappa_inputs():
    """kappa CrB (option A, C53-11): threshold power of the X10c85 window by the r52 formula (fig_r52.thr_resp):
    E_thr = 4 pi d^2 * 5 * sigma * dnu / (min(A,1) * C), C = adopted coherence (Table 7 C column), x r52-L factor for N = 2."""
    a = KAP['A_row_inputs']
    assert KAP['adopted'].startswith('A') and a['eb'] == KAP['A_eb'] == 'A002_Xe5808e_X10c85'
    fac = {r['system']: float(r['factor']) for r in csv.DictReader(open(os.path.join(R52, 'results', 'L', 'peakresp_systems_L.csv')))}
    N = int(float(a['N']))
    f52 = fac['kap CrB']
    assert N == 2 and abs(f52 - 1 / 0.73) < 1e-9, (N, f52)
    d = float(a['d_pc'])
    ethr = (4 * math.pi * (d * PC) ** 2 * 5.0 * float(a['sigma_mJy']) * 1e-29 * float(a['chan_width_Hz'])
            / (min(float(a['A_response']), 1.0) * float(a['coh_adopted_C'])))
    out = dict(eb=a['eb'], ul_W=float(KAP['A_ul_W']), thr_ideal_W=ethr, thr_resp_W=ethr * f52,
               nu_GHz=0.5 * (float(a['nu_lo']) + float(a['nu_hi'])))
    assert out['thr_resp_W'] < out['ul_W']
    REPORT['kappa'] = out
    return out


def inputs_r53():
    k = kappa_inputs()
    # Fig. 1a threshold powers (r52 file, kappa CrB replaced)
    rows = list(csv.DictReader(open(THR52)))
    n = 0
    for r in rows:
        if r['system'] == 'kap CrB':
            REPORT['kappa_old_thr_resp_W'] = float(r['thr_resp_W'])
            r['thr_ideal_W'] = '%.6e' % k['thr_ideal_W']; r['thr_resp_W'] = '%.6e' % k['thr_resp_W']; n += 1
    assert n == 1 and len(rows) == 60
    with open(THR53, 'w', newline='') as fh:
        w = csv.DictWriter(fh, list(rows[0])); w.writeheader(); w.writerows(rows)
    # Fig. 1a limits (record r48 system limits, kappa CrB -> option A)
    src = os.path.join(REC, 'r48inputs/R48/results/L/system_limits_L.csv')
    rows = list(csv.DictReader(open(src)))
    n = 0
    for r in rows:
        if r['system'] == 'kap CrB':
            REPORT['kappa_old_ul_W'] = float(r['ul_nom_W'])
            r['ul_nom_W'] = '%.6g' % k['ul_W']; n += 1
    assert n == 1 and len(rows) == 60
    with open(SYSLIM53, 'w', newline='') as fh:
        w = csv.DictWriter(fh, list(rows[0])); w.writeheader(); w.writerows(rows)
    # Fig. 10 (r52-L blresp, kappa CrB replaced)
    rows = list(csv.DictReader(open(os.path.join(R52, 'results', 'L', 'blresp_L.csv'))))
    for r in rows:
        if r['system'] == 'kap CrB':
            r['ours_thr_ideal_W'] = repr(k['thr_ideal_W']); r['ours_thr_resp_W'] = repr(k['thr_resp_W'])
            r['ratio_ideal'] = repr(k['thr_ideal_W'] / float(r['bl_thr_W'])); r['ratio_resp'] = repr(k['thr_resp_W'] / float(r['bl_thr_W']))
            r['nu_GHz_r53'] = repr(k['nu_GHz'])
    with open(BLR53, 'w', newline='') as fh:
        cols = list(rows[0]) + (['nu_GHz_r53'] if 'nu_GHz_r53' not in rows[0] else [])
        w = csv.DictWriter(fh, cols, restval=''); w.writeheader(); w.writerows(rows)
    import statistics as st
    REPORT['bl_median_ratio_r52'] = st.median(float(r['ratio_resp']) for r in csv.DictReader(open(os.path.join(R52, 'results', 'L', 'blresp_L.csv'))))
    REPORT['bl_median_ratio_r53'] = st.median(float(r['ratio_resp']) for r in rows)
    # Fig. 9 inputs (r50-L curve as r52; kappa CrB step -> option A; shading columns no longer drawn)
    B.fig9_inputs()
    p = os.path.join(B.FIG9, 'system_limits_L.csv')
    rows = list(csv.DictReader(open(p)))
    for r in rows:
        if r['system'] == 'kap CrB':
            r['ul_nom_W'] = '%.6g' % k['ul_W']
    with open(p, 'w', newline='') as fh:
        w = csv.DictWriter(fh, list(rows[0])); w.writeheader(); w.writerows(rows)
    # Choza values: our factor x published = Z's as-run values
    for key, lab in (('enriquez2017', 'Enriquez+17 GBT'), ('price2020', 'Price+20 GBT'), ('price2020', 'Price+20 Parkes')):
        z = ZPTS[lab]
        assert abs(float(z['published_W']) * CHOZA / float(z['as_run_W_choza']) - 1) < 1e-3, lab
    REPORT['choza'] = {lab: float(ZPTS[lab]['as_run_W_choza']) for lab in ('Enriquez+17 GBT', 'Price+20 GBT', 'Price+20 Parkes')}


# ---------------------------------------------------------------- r53 patches of the Fig. 1 script (after the r52 ones)
_CTX = 'make_fig_context_v410.py'
B.PATCH[_CTX] = list(B.PATCH[_CTX]) + [
    ('    _OX = json.load(open(os.path.join(HERE, "offaxis_r36.json")))\n',
     '    # r53-FIG (FIG53-2 POSTHOC, AS-S10): the 10-20 pc symbols ENLARGED in an inset (display only, same values and symbols).\n'
     '    #   A distance jitter capped at 4 per cent moved symbols by < 1 pt at this scale, so it could not separate them.\n'
     '    _zi = (d >= 10.0) & (d <= 20.0)\n'
     '    _yv = np.concatenate([tp[_zi], e[_zi]])\n'
     '    axin = ax.inset_axes([0.585, 0.105, 0.40, 0.30])\n'
     '    for _msk, _col, _mk, _sz in ((isA & _zi, "#0072B2", "o", 1.0), (~isA & _zi, "#7F7F7F", "v", 1.05)):\n'
     '        if not _msk.any():\n'
     '            continue\n'
     '        axin.vlines(d[_msk], np.minimum(tp, e)[_msk], np.maximum(tp, e)[_msk], lw=0.45, color=_col, alpha=0.40, zorder=3)\n'
     '        axin.scatter(d[_msk], e[_msk], s=13 * _sz, marker=_mk, facecolor="none", edgecolor=_col, linewidths=0.6, alpha=0.95, zorder=4)\n'
     '        axin.scatter(d[_msk], tp[_msk], s=11 * _sz, marker=_mk, facecolor=_col, edgecolor="none", alpha=0.85, zorder=5)\n'
     '    axin.axhline(bench, ls="--", lw=0.8, color="#009E73", zorder=2)\n'
     '    axin.set_xscale("log"); axin.set_yscale("log")\n'
     '    axin.set_xlim(9.6, 20.8); axin.set_ylim(_yv.min() / 1.6, _yv.max() * 1.6)\n'
     '    axin.xaxis.set_major_locator(FixedLocator([10, 15, 20]))\n'
     '    axin.xaxis.set_major_formatter(FixedFormatter(["10", "15", "20 pc"]))\n'
     '    axin.xaxis.set_minor_locator(FixedLocator([]))\n'
     '    axin.yaxis.set_major_locator(LogLocator(base=10.0, numticks=8))\n'
     '    axin.yaxis.set_minor_locator(LogLocator(base=10.0, subs=tuple(range(2, 10)), numticks=40))\n'
     '    axin.tick_params(labelsize=fs_floor(drive), pad=1.0, length=2.0)\n'
     '    axin.grid(True, which="major", alpha=0.9)\n'
     '    axin.set_facecolor("white")\n'
     '    _ii = ax.indicate_inset_zoom(axin, edgecolor="0.45", lw=0.5, alpha=0.9)\n'
     '    for _c in _ii.connectors:\n'
     '        _c.set_visible(False)   # connectors would cross the 20-40 pc symbols; the frame alone marks the region\n'
     '    report["r53_inset"] = {"n": int(_zi.sum()), "x_pc": [9.6, 20.8], "y_W": [float(_yv.min() / 1.6), float(_yv.max() * 1.6)]}\n'
     '    print("R53 inset 10-20 pc:", report["r53_inset"])\n'
     '    _OX = json.load(open(os.path.join(HERE, "offaxis_r36.json")))\n'),
    ('        if scale_to_common(key) != 1.0:\n',
     '        # r53-FIG (FIG53-2, CL-3.1): Breakthrough Listen searches as run were ~3.3x less sensitive (Choza et al. 2024):\n'
     '        #   the open (as-published) Enriquez+17 / Price+20 symbols are multiplied by Z\'s factor; filled (S/N 5) unchanged\n'
     '        if key in ("enriquez2017", "price2020"):\n'
     '            y_pub = [y_ * float(os.environ["R53_CHOZA"]) for y_ in y_pub]\n'
     '            report.setdefault("r53_open_bl_W", {})[key] = y_pub\n'
     '        if scale_to_common(key) != 1.0:\n'),
]


def chain():
    """fig_r52.chain with the r53 inputs; outputs renamed *_v53 where the figure changed."""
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
            assert s.count(a) == B.COUNTS.get(a, 1), (f, a, s.count(a))
            s = s.replace(a, b)
        open(os.path.join(SH, f), 'w').write(s)
    inputs_r53()
    os.unlink(os.path.join(SH, 'r49inputs'))
    shutil.copytree(os.path.join(REC, 'r49inputs'), os.path.join(SH, 'r49inputs'), symlinks=True)
    d = os.path.join(SH, 'r49inputs', 'R49', 'results', 'L')
    for x in ('system_limits_L.csv', 'occ_curve_L.csv'):
        shutil.copy(os.path.join(B.FIG9, x), d)
    os.unlink(os.path.join(SH, 'selfunc_rows_r38.json'))
    shutil.copy(P.N52SEL, os.path.join(SH, 'selfunc_rows_r38.json'))
    for x in ('fig9_r53.py', 'fig10_r53.py'):
        shutil.copy(os.path.join(HERE, x), SH)
    env = dict(os.environ, MANUSCRIPT_VIEW='legacy', I44_SYSLIM=SYSLIM53,
               CHAIN_DIR=SH, SOURCE_DATE_EPOCH='1577836800', OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1',
               R52_THRRESP=THR53, R52_SFTEX=P.N52SFTEX, R53_CHOZA=repr(CHOZA), R53_BLRESP=BLR53)
    for f, args, pdfs in (('fig9_r53.py', ['a'], [('occ_limits_v53.pdf', 'occ_limits_v53.pdf')]),
                          ('fig10_r53.py', [], [('bl_threshold_v53.pdf', 'bl_threshold_v53.pdf')]),
                          ('make_fig_context_v410.py', [], [('eirp_context_a.pdf', 'eirp_context_a_v53.pdf'),
                                                            ('eirp_context_b.pdf', 'eirp_context_b_check_v53.pdf')])):
        r = subprocess.run(['python3', f] + args, cwd=SH, env=env, capture_output=True, text=True)
        out = (r.stdout + r.stderr).strip().splitlines()
        print('  %s %s rc=%d\n    %s' % (f, ' '.join(args), r.returncode,
                                         '\n    '.join([x for x in out if ('FAIL' in x or 'R5' in x or 'fig10' in x)][:12] + out[-3:])))
        assert r.returncode == 0, f
        for pdf, new in pdfs:
            dst = os.path.join(OUT, new)
            shutil.copy(os.path.join(SH, 'figures', pdf), dst)
            subprocess.run(['pdftoppm', '-png', '-r', '220', '-singlefile', dst, dst[:-4]], check=True)
    json.dump(REPORT, open(os.path.join(RES, 'fig_r53_report.json'), 'w'), indent=1)
    print(json.dumps(REPORT, indent=1)[:2000])


def pipeline():
    r = subprocess.run(['python3', os.path.join(HERE, 'pipeline_r53.py'), 'both'], capture_output=True, text=True)
    print('  pipeline rc=%d %s' % (r.returncode, (r.stdout + r.stderr).strip().splitlines()[-2:]))
    assert r.returncode == 0


# ---------------------------------------------------------------- captions (W wording, PLAN_r53 sec. 6 / FIG_TITLES; FIG owns macros)
CAP = {}
CAP['PfCapPipeline'] = (
    'The search. Each box is one subsection of Section~\\ref{sec:method}. The left column finds and tests features, and the '
    'right column measures what the search could have found.',
    'Fig. 4 (fig:pipeline, figures/pipeline_v53, single column; W FIG_TITLES caption)')
CAP['PfCapContext'] = (
    'This survey among published technosignature searches. (a)~Minimum detectable EIRP against distance. Small symbols are the '
    'systems of this survey, blue for fine channels and grey for low-resolution channels only: filled at the detection threshold '
    '(Section~\\ref{sec:sensitivity}), open at the upper limit. Large filled symbols are other searches rescaled to '
    'S/N\\,\\StageNullTrig{}, and open symbols are their limits as published, multiplied by \\PzChozaFactor{} for the two '
    'Breakthrough Listen searches \\citep{Choza2024}. The inset enlarges the systems between 10 and 20\\,pc. '
    'The dashed line is the benchmark dish of Section~\\ref{sec:res-sens}. (b)~Channel width against frequency.',
    'Fig. 1 (fig:context; eirp_context_a_v53 + eirp_context_b_v52). W shortens/edits; facts: open BL x3.3 (Z), inset 10-20 pc (FIG53-2 POSTHOC)')
CAP['PfCapLimits'] = (
    'Number of systems with an upper limit at or below a given EIRP, for the \\GoNSys{} systems with a limit. '
    'Dotted lines mark the Arecibo planetary radar and $10^{15}$\\,W.',
    'Fig. 9 (fig:limits, figures/occ_limits_v53): no shading (C53-5)')
CAP['PfCapMultiband'] = (
    'As Fig.~\\ref{fig:context}(a), for the \\ZlBLNStars{} stars shared with Breakthrough Listen, at one detection threshold, '
    'S/N\\,\\JlBLCommonSnr. Open circles are the thresholds of \\citet{Price2020} scaled to each star\'s distance, at 1.5, 2.3 '
    'and 3.0\\,GHz for their three receivers, filled circles are ours, and grey lines join each star\'s two lowest values. '
    'The dotted line marks the Arecibo planetary radar.',
    'Fig. 10 (fig:multiband, figures/bl_threshold_v53)')
CAP['PfCapSelection'] = (
    'How the ALMA sample differs from all Gaia stars within 40\\,pc: for each row, the fraction with ALMA data divided by the '
    'Gaia fraction. Every row counts stars, not systems, and the colour rows use only stars with a colour class and the '
    'white-dwarf row only stars that could be classified.',
    'Fig. 2 (fig:selection, selection_v52 unchanged). Plotted rows (v4.56 O override in the record script): every row stars vs Gaia; '
    'distance/planet hosts /89 (planet hosts 24/89 : 459/17 566 Gaia), colour /79 : /16 815, white dwarfs /87 : /17 278')
CAP['PfCapEvent'] = (
    'The strongest feature, towards 61~Vir on \\EvADate. (a)~The dynamic spectrum at the star, with the best-fitting trial drift '
    'dashed (\\EvADrift\\,Hz\\,s$^{-1}$, observatory frame). (b)~The same rows shifted along that drift. (c)~The statistic $T$ summed '
    'along that drift at the star (orange) and at blank-sky positions (grey). (d)~$T$ at the \\NCtrl{} blank-sky positions, with '
    'the value at the star (solid). For display each row averages \\UlEvIntPerRow{} integrations.',
    'Fig. 5 (fig:event, event_crossings_v52 unchanged)')
CAP['PfCapLimitExample'] = (
    'How a limit is set, in the most sensitive window towards $\\epsilon$~Eri. (a)~One synthetic carrier added to the dynamic '
    'spectrum at the power recovered nine times in ten. (b)~The statistic $T$ with and without the carrier. (c)~The fraction of '
    'carriers recovered at $T \\geq \\QgCleanT$ against their EIRP at the star, which includes the beam response and the '
    'coherence. Its nine-in-ten point is the star\'s limit.',
    'Fig. 7 (fig:limit, limit_example_v51 unchanged); CO-7 axis note (EIRP axis includes A and coherence)')
CAP['PfCapCofeat'] = (
    'The three CO features of Section~\\ref{sec:co}: HD~285968, HD~139084 and TWA~3A (Section~\\ref{sec:twa}). (a)~Spectrum at the '
    'star at zero drift (for TWA~3A also along the feature\'s drift), with the feature dashed and catalogued cloud or disc '
    'velocities dotted. (b)~CO in the ALMA archive images, with the star (cross), the beam (ellipse) and $\\pm3\\sigma$ contours.',
    'Fig. 8 (fig:cofeat, cofeat_v51 unchanged). Short form; W may keep the v4.52 caption (\\QrCapCofeat) with sec:twa')


def write_captions():
    mac = {k: dict(value=v, meaning=m, source='code/FIG/fig_r53.py') for k, (v, m) in CAP.items()}
    bad = ('peak', 'slice', ' track', ' tone', 'control', 'blank-sky survey', 'main observation', 'bracket', 'illustrative',
           'upper values', 'union', 'holdout')
    for k in mac:
        assert k.startswith('Pf') and k.isalpha(), k
        assert ';' not in mac[k]['value'], k
        assert not any(b in mac[k]['value'] for b in bad), (k, [b for b in bad if b in mac[k]['value']])
    with open(os.path.join(RES, 'survey_numbers_round5350.tex'), 'w') as fh:
        fh.write('% r53 FIG (\\Pf, run 5350): figure captions. Generated by code/FIG/fig_r53.py.\n')
        for k, v in mac.items():
            fh.write('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%% %s\n' % (k, k, v['value'], v['meaning']))
    json.dump(mac, open(os.path.join(RES, 'macros_FIG.json'), 'w'), indent=1)
    print('captions: %d macros' % len(mac))


if __name__ == '__main__':
    a = sys.argv[1:]
    if '--chain' in a:
        chain()
    if '--pipeline' in a:
        pipeline()
    write_captions()
