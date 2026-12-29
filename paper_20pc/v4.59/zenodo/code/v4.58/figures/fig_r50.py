#!/usr/bin/env python3
r"""fig_r50.py -- r50 FIG (\Wf, run 5060): figures for v4.50.  Computes NO new number (rules_r50, FIG 22:46Z).

  --pipeline  block diagram (fig_r49.pipeline with SECTIONS from W/PLAN_r50 if renamed) -> figures/pipeline_v50.{pdf,png}
  --limit     limit example (fig_r48.fig2; x label "start channel of the trial drift") -> figures/limit_example_v50.{pdf,png}
  --chain     shadow copy of the v4.49 record chain (symlinks; numbers/ and figures/ copied) in tmpFIG/shadow, with
              label-only patches of events_v412.py (Fig. 5 panel titles) and fig8_v49.py (Fig. 9 shading legend
              "indicative coherence uncertainty", panel-b y label, output occ_limits_v50.pdf, fixed F3b lookup), run there;
              PDFs + PNGs copied to results/FIG/figures.  If r50-L has posted system_limits_L.csv / occ_curve_L.csv in
  (always)    captions -> results/FIG/survey_numbers_round5060.tex + macros_FIG.json (\WfCap* macros), PNG previews.
Usage: source <work>/SETI/r43build/env.sh; python3 fig_r50.py --pipeline --limit --chain
"""
import json
import math
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R50 = os.path.dirname(os.path.dirname(HERE))
RES = os.path.join(R50, 'results', 'FIG')
OUT = os.path.join(RES, 'figures')
os.makedirs(OUT, exist_ok=True)
REC = '<work>/SETI/r49build/i49/chain'              # v4.49 record tree: READ-ONLY
SHADOW = os.path.join(R50, 'tmpFIG', 'shadow')
L50 = os.path.join(R50, 'results', 'L')
sys.path.insert(0, HERE)

# ---------------------------------------------------------------- Fig. 10 joins (from the figure's own input)
def _bljoin():
    """r48 l48_fig8.py joins our point to (lowest-frequency receiver, lowest threshold); check they are the same receiver and
    count stars per receiver from results/L/bl_threshold_L.csv (the file the figure is drawn from)."""
    import csv
    from collections import Counter
    rows = list(csv.DictReader(open('<work>/SETI/review_r48/results/L/bl_threshold_L.csv')))
    c = Counter()
    for r in rows:
        bl = json.loads(r['bl_thr_by_band'])
        lo, best = sorted(bl, key=lambda b: {'GBT_L': 1.5, 'GBT_S': 2.3, 'Parkes_10cm': 3.0}[b])[0], min(bl, key=bl.get)
        assert lo == best, (r['system'], bl)
        c[best] += 1
    assert sum(c.values()) == len(rows) == 19, c
    return tuple(str(c[k]) for k in ('GBT_L', 'GBT_S', 'Parkes_10cm'))


BLJOIN = _bljoin()

# ---------------------------------------------------------------- captions (panel definitions only)
CAP = {
    'WfCapPipeline': (
        'The steps of the search, coloured by the subsection of Section~\\ref{sec:method} that describes each one. '
        'The top row finds signals at each star and separates them from noise and molecular gas. '
        'The bottom row adds drifting carriers to copies of the data, runs the same search on them, and turns the '
        'fraction recovered into an upper limit for each star and a limit on how common transmitters could be.',
        'caption of the block diagram (fig:pipeline)'),
    'WfCapCofeat': (
        'The three CO features examined in Section~\\ref{sec:co}: HD~285968, HD~139084 and TWA~3A. (a)~Spectrum at the star, '
        'averaged over each observation at zero drift (for TWA~3A also summed along the feature\'s best-fitting trial drift). '
        'Dashed lines mark the feature, dotted lines the velocity of catalogued CO in the  cloud and the Galactic plane '
        '\\citep{Dame2001} or the centre of the TWA~3A disc \\citep{Czekala2021}. Velocities are radio LSRK. The channel '
        'spacing is \\WvFigEightDvA, \\WvFigEightDvB{} and \\WvFigEightDvC\\,km\\,s$^{-1}$ (left to right). (b)~CO emission in '
        'the ALMA archive images, integrated over 4.1 to 6.7, $-$21.4 to $-$20.5 and $-$2.4 to $-$0.2\\,km\\,s$^{-1}$ (left to '
        'right), with the star (cross), the beam (ellipse) and contours at $+3\\sigma$ (solid) and $-3\\sigma$ (dashed), '
        '$\\sigma$ = 18, 4.1 and 2.0\\,mJy\\,beam$^{-1}$\\,km\\,s$^{-1}$. The images are corrected for the primary beam, so '
        'their noise rises towards the edge of the field, and $\\sigma$ is the noise inside the half-power circle, measured in '
        'line-free channels (for TWA~3A away from the disc).',
        'caption of Fig. 8 (fig:cofeat): W\'s panels-only WwCapCofeat + V channel spacings (WvFigEightDv)'),
    'WfCapLimits': (
        '(a)~Number of systems with an upper limit at or below a given EIRP, for the \\GoNSys{} systems with a limit. '
        'Dotted lines mark the Arecibo planetary radar and $10^{15}$\\,W. '
        '(b)~The 95\\,per cent upper limit on the probability that a system hosts a transmitter in the slice of '
        'frequency searched towards it. The dotted line is the floor for \\GoNSys{} systems, \\GoFloorPct\\,per cent. '
        'Open symbols are the bounds of \\citet{Price2020}, which refer to each receiver\'s whole band and to a '
        'different sample of stars. '
        'In both panels the shading shows the indicative coherence uncertainty of Section~\\ref{sec:sensitivity}.',
        'caption of Fig. 9 (fig:limits, figures/occ_limits_v50)'),
    'WfCapEvent': (
        'The strongest peak, towards 61~Vir on \\EvADate. (a)~The dynamic spectrum at the star against the offset '
        'from the peak frequency, with the best-fitting trial drift dashed (\\EvADrift\\,Hz\\,s$^{-1}$, observatory '
        'frame). (b)~The same rows shifted along that drift. For display each row averages \\UlEvIntPerRow{} '
        'integrations of \\UlEvTint\\,s, whereas the search uses single integrations. (c)~The search statistic $T$ '
        'summed along that drift, at the star (orange) and at blank-sky positions (grey), with the detection threshold '
        'dashed. (d)~$T$ at the \\NCtrl{} blank-sky positions. The solid line marks the value at the star and the dotted '
        'line the largest blank-sky value. $S/\\sigma$ is the signal-to-noise ratio of a channel.',
        'caption of Fig. 5 (fig:event)'),
    'WfCapLines': (
        'CO(1--0) towards $\\beta$~Pic in one observation, plotted against velocity in the star\'s frame. '
        '(a)~The dynamic spectrum at the star in units of its noise. Each row averages \\UlLineFigIntPerRow{} '
        'integrations. The sloping dashed line marks the steepest drift searched. (b)~The search statistic $T$. '
        'The shaded band, also marked by dashed lines in (a), is the $\\pm$\\MaskHalfKms\\,km\\,s$^{-1}$ within which '
        'a feature counts as lying on the line.',
        'caption of Fig. 6 (fig:lines)'),
    'WfCapLimitEx': (
        'How a limit is set, in the most sensitive window towards \\JfLimSys. (a)~One synthetic carrier added to the '
        'dynamic spectrum at the power recovered nine times in ten. Time runs from the start of the observation and includes '
        'intervals spent off the star. For display each row averages \\UlLimFigIntPerRow{} '
        'integrations. (b)~The search statistic with and without the carrier. (c)~The fraction of \\JfLimNinj{} '
        'such carriers recovered at $T\\ge\\QgCleanT$ against their power. Its nine-in-ten point, '
        '\\JfLimUL$\\times10^{13}$\\,W, is the star\'s limit.',
        'caption of Fig. 7 (fig:limit, figures/limit_example_v50)'),
    'WfCapContext': (
        'This survey among published technosignature searches. (a)~Minimum detectable EIRP against distance. '
        'Small symbols are the systems of this survey, blue where the most sensitive window has fine channels and grey '
        'where it has only low-resolution channels. Filled small symbols are the power that just reaches the detection '
        'threshold, $E_{\\rm trig}/(A\\,\\eta_{\\rm coh})$ of Eq.~(\\ref{eq:ul}), and open ones the upper limits. '
        'Large symbols are other searches, filled after rescaling to S/N\\,\\StageNullTrig{} from the thresholds in the legend '
        'and open as published. The two Breakthrough Listen searches, \\citet{Enriquez2017} and \\citet{Price2020} '
        '(Green Bank and Parkes), quote their limits at 50\\,pc, the distance of the farthest stars in their samples, '
        'and are plotted there. Fig.~\\ref{fig:multiband} scales the thresholds of \\citet{Price2020} to each star\'s distance. '
        'The dashed line is the benchmark dish of Section~\\ref{sec:res-sens}. (b)~Channel width against frequency.',
        'caption of Fig. 1 (fig:context)'),
    'WfCapSelection': (
        'How the archive selected the sample. Each bar is the share of a class among the stars with ALMA data divided by its '
        'share among the Gaia~DR3 stars within 40\\,pc with $G<\\SfCensusGLim$, counting a star only where its class '
        'is known. The stars with ALMA data include those with only low-resolution windows. The numbers give the stars with '
        'ALMA data and the Gaia stars in each class and the totals. Colour classes are bins '
        'in Gaia BP$-$RP colour.',
        'caption of Fig. 2 (fig:selection)'),
    'WfCapCoverage': (
        'Frequency coverage: the number of systems observed at each sky frequency in each ALMA band, with fine-channel '
        'windows in blue and low-resolution windows in grey.',
        'caption of Fig. 3 (fig:coverage), unchanged'),
    'WfCapMultiband': (
        'The same stars at centimetre and millimetre wavelengths, compared at one detection threshold, '
        'S/N\\,\\JlBLCommonSnr. Open circles are the thresholds of \\citet{Price2020}, scaled to the star\'s distance and '
        'plotted at 1.5\\,GHz for the Green Bank L-band receiver, 2.3\\,GHz for the Green Bank S-band receiver and '
        '3.0\\,GHz for the Parkes 10-cm receiver. Filled circles are ours, $E_{\\rm trig}/(A\\,\\eta_{\\rm coh})$ of '
        'Eq.~(\\ref{eq:ul}) in the window that sets the star\'s limit. Each grey line joins our point for one of the '
        '\\ZlBLNStars{} stars shared with \\citet{Price2020} to its lowest Breakthrough Listen threshold. '
        'The dotted line marks the Arecibo planetary radar.',
        'caption of Fig. 10 (fig:multiband)'),
}


def write_captions():
    mac = {k: dict(value=v, meaning=mng, source='fig_r50.py') for k, (v, mng) in CAP.items()}
    for k in mac:
        assert k.startswith('Wf') and k.isalpha(), k
        assert ';' not in mac[k]['value'], k
    with open(os.path.join(RES, 'survey_numbers_round5060.tex'), 'w') as fh:
        fh.write('% r50 FIG (\\Wf, run 5060): figure captions (panel definitions only). Generated by code/FIG/fig_r50.py.\n')
        for k, v in mac.items():
            fh.write('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%% %s\n' % (k, k, v['value'], v['meaning']))
    json.dump(mac, open(os.path.join(RES, 'macros_FIG.json'), 'w'), indent=1)
    print('captions: %d macros' % len(mac))


# ---------------------------------------------------------------- block diagram
SECTIONS_FILE = os.path.join(RES, 'sections_r50.json')   # optional {"1": "3.1  ...", ...} from W/PLAN_r50.md


def pipeline():
    import fig_r49 as f49
    f49.OUT = OUT
    if os.path.exists(SECTIONS_FILE):
        f49.SECTIONS.update(json.load(open(SECTIONS_FILE)))
    # loop 14: the phase-centre controls feed the noise check -- a small dashed box on top of the 3.3 column
    CTRL = 'phase-centre controls: other observations,\ncomparison stars, star-free fields'
    if CTRL not in f49.STEPS['3']:
        f49.STEPS['3'] = [CTRL] + list(f49.STEPS['3'])
    _box = f49.box

    def box(ax, xc, yc, w, h, text, key):
        if text != CTRL:
            return _box(ax, xc, yc, w, h, text, key)
        dark = f49.C[key][0]
        ax.add_patch(f49.FancyBboxPatch((xc - w / 2, yc - h / 2), w, h, boxstyle='round,pad=0,rounding_size=0.05',
                                        fc='white', ec=dark, lw=0.8, ls=(0, (3, 2)), zorder=4))
        ax.text(xc, yc, text, ha='center', va='center', fontsize=6.8, color=f49.BLACK, style='italic',
                linespacing=1.08, zorder=5)
    f49.box = box
    f49.style()
    f49.pipeline()
    for e in ('pdf', 'png'):
        os.replace(os.path.join(OUT, 'pipeline_v49.' + e), os.path.join(OUT, 'pipeline_v50.' + e))
    print('  -> pipeline_v50; sections:', f49.SECTIONS)


# ---------------------------------------------------------------- Fig. 7 limit example
def limit():
    import fig_r48 as f48
    f48.OUT = OUT
    lsrc = L50 if os.path.exists(os.path.join(L50, 'system_limits_L.csv')) else '<work>/SETI/review_r48/results/L'
    f48.R48 = os.path.dirname(os.path.dirname(lsrc))
    print('  limit example: limits from', lsrc)
    real = f48.save

    def save(fig, name, width='col'):
        n = 0
        for ax in fig.axes:
            if ax.get_xlabel() == 'start channel of the trial track':
                ax.set_xlabel('start channel of the trial drift'); n += 1
        assert n == 1, 'relabel target not found'
        m = 0
        for ax in fig.axes:
            if ax.get_ylabel() == 'time (min)':
                ax.set_ylabel('elapsed time (min)'); m += 1
        assert m == 1, 'time axis not found'
        real(fig, name.replace('limit_example_v48', 'limit_example_v50'), width)
    f48.save = save
    f48.style()
    f48.fig2()


# ---------------------------------------------------------------- chain figures in a shadow of the record tree
PATCH = {
    'events_v412.py': [("'(b) de-drifted at the fitted rate'", "'(b) shifted along the best-fitting drift'"),
                       ("'(c) stacked at the star'", "'(c) summed along that drift'")],
    'fig8_v49.py': [("label='range from best- to worst-case coherence'", "label='indicative coherence uncertainty'"),
                    ("b.set_ylabel('occurrence probability (95 per cent upper limit)')", "b.set_ylabel('occurrence probability')"),
                    ("want16 = mac('KlFninefiveSixteen')", "want16 = _mac('JoFninefiveSixteen')"),
                    ("FG.save(fig, 'occ_limits_v49.pdf'", "FG.save(fig, 'occ_limits_v50.pdf'")],
}
PATCH['w42_fig_coverage.py'] = [
    ("FLOOR = 9.0\n", "BSPAN['10'] = (BSPAN['10'][0], max(BSPAN['10'][1], 876.5))   # r50-FIG: Band 10 axis past 875 GHz (HD 61005 peak 871.09)\nFLOOR = 9.0\n"),
    ("        ax.xaxis.set_major_formatter(\n", "        if b == '10':\n            ax.set_xticks([855, 865, 875])\n        ax.xaxis.set_major_formatter(\n")]
PATCH['r49fig_fig2_r48.py'] = [
    ("'searched : Gaia'", "'ALMA : Gaia'"),
    ("ax.set_xlabel('searched fraction / Gaia fraction')", "ax.set_xlabel('fraction with ALMA data / Gaia fraction')"),
    ("F.save(fig, 'selection_r48.pdf', 'col')", "F.save(fig, 'selection_v50.pdf', 'col')")]
PATCH['make_fig_context_v410.py'] = [
    ('label="Price+20 (GBT, Parkes, deepest)",\n        pts=[(None, 2.1e12), (None, 9.1e12)],',
     'label="Price+20 (GBT, Parkes, 1327 stars)",\n        pts=[(50.0, 2.1e12), (50.0, 9.1e12)],   # r50-FIG: quoted at the 50 pc maximum distance (Price+20 sec. 5.4, Eq. 8)'),
    ('            "a single sample distance, so drawn as left-edge ticks.",',
     '            "a single sample distance -- r50: Price+20 Eq. (8) text: at the 50 pc maximum distance of the sample; drawn at 50 pc.",'),
    ('        colour="#D55E00",\n    ),\n}', '        colour="#D55E00", marker="o", size=15,\n    ),\n}'),
    ('    for key in ("enriquez2017", "margot2023", "mason2025"):\n        L = LIT[key]\n        xs_ = [p[0] for p in L["pts"]]',
     '    for key in ("enriquez2017", "price2020", "margot2023", "mason2025"):\n        L = LIT[key]\n        xs_ = [p[0] for p in L["pts"]]'),
    ('        ax.plot([xlo, xlo * 1.55], [y_pub, y_pub], lw=0.6, color=L["colour"],\n                alpha=0.75, solid_capstyle="butt", zorder=4)\n        ax.plot([xlo * 1.14, xlo * 1.14], [y_cmn, y_pub], lw=0.5,\n                color=L["colour"], alpha=0.75, zorder=4)\n        ax.plot([xlo, xlo * 1.55], [y_cmn, y_cmn], lw=1.4, color=L["colour"],\n                solid_capstyle="butt", zorder=5)\n        ax.text(xlo * 1.75, y_cmn, nm, fontsize=fs_floor(drive), color=L["colour"],\n                ha="left", va="center", zorder=6)',
     '        ax.text(50.0 / 1.35, y_cmn, nm, fontsize=fs_floor(drive), color=L["colour"],\n                ha="right", va="center", zorder=6)'),
    ('    for key in ("enriquez2017", "margot2023", "mason2025"):\n        L = LIT[key]\n        handles.append(',
     '    for key in ("enriquez2017", "price2020", "margot2023", "mason2025"):\n        L = LIT[key]\n        handles.append('),
    ('                       facecolor="none", edgecolor=L["colour"], linewidths=0.6,\n                       zorder=5)',
     '                       facecolor="none", edgecolor=L["colour"], linewidths=0.6,\n                       zorder=7)   # r50: hollow (published) markers on top, so coincident BL points stay visible'),
    ('    handles.append(Line2D([], [], color=LIT["price2020"]["colour"], lw=1.4))\n    labels.append(_lit_legend("price2020"))\n', ''),
]
PATCH['make_fig_context_v410.py'] += [
    ('    labels = ["this survey, carrier search",   # r38-I (E2: no Class A/B)\n',
     '    # r50-FIG (loop 14 A1-4): the open (upper-limit) symbol gets its own key entry\n'
     '    handles.insert(1, Line2D([], [], ls="none", marker="o", mfc="none", mec="#0072B2", mew=0.6, ms=3.7))\n'
     '    labels = ["this survey, carrier search, threshold power",\n'
     '              "this survey, upper limit (open symbols)",\n'),
]
COUNTS = {"label='range from best- to worst-case coherence'": 2}


FIG9 = os.path.join(RES, 'fig9_inputs')


def fig9_inputs():
    """Fig. 9 inputs from r50-L (rule L50-7): upper edge = every coherence 1 (ul_allone_W, q_allone), lower edge = adverse.
    Written in the column names fig8_v49.py reads ('fav' = upper edge).  Panel (b): 95 per cent bound f solving
    prod(1 - f q_i) = 0.05 per EIRP; nominal and adverse must reproduce the record curve (check)."""
    import csv
    import numpy as np
    from scipy.optimize import brentq
    rec = {r['system']: r for r in csv.DictReader(open(os.path.join(REC, 'r48inputs/R48/results/L/system_limits_L.csv')))}
    qv = list(csv.DictReader(open(os.path.join(L50, 'qi_variants_L.csv'))))
    os.makedirs(FIG9, exist_ok=True)
    with open(os.path.join(FIG9, 'system_limits_L.csv'), 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['system', 'ul_nom_W', 'ul_fav_W', 'ul_adv_W', 'coherence'])
        for r in qv:
            assert float(r['ul_allone_W']) <= float(r['ul_nom_W']) * 1.0001 <= float(r['ul_adv_W']) * 1.0002, r['system']
            w.writerow([r['system'], r['ul_nom_W'], r['ul_allone_W'], r['ul_adv_W'], rec[r['system']]['coherence']])
    Q = {}
    for r in csv.DictReader(open(os.path.join(L50, 'qi_E_variants_L.csv'))):
        Q.setdefault(float(r['E']), {k: [] for k in ('q_nom', 'q_allone', 'q_adv')})
        for k in ('q_nom', 'q_allone', 'q_adv'):
            Q[float(r['E'])][k].append(float(r[k]))

    def f95(q):
        q = np.array(q)
        g = lambda f: np.sum(np.log1p(-f * q)) - np.log(0.05)  # noqa: E731
        return float('inf') if g(1 - 1e-12) > 0 else brentq(g, 0, 1 - 1e-12)
    rc = {float(r['E']): r for r in csv.DictReader(open(os.path.join(REC, 'r48inputs/R48/results/L/occ_curve_L.csv')))}
    with open(os.path.join(FIG9, 'occ_curve_L.csv'), 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['E', 'f_p_nom', 'f_p_fav', 'f_p_adv'])
        for e in sorted(Q):
            row = [f95(Q[e][k]) for k in ('q_nom', 'q_allone', 'q_adv')]
            w.writerow(['%g' % e] + ['%.6g' % x for x in row])
            r0 = min(rc, key=lambda x: abs(math.log(x / e)))
            if abs(math.log(r0 / e)) < 1e-3 and math.isfinite(float(rc[r0]['f_p_nom'])) and math.isfinite(row[0]):
                assert abs(row[0] - float(rc[r0]['f_p_nom'])) < 5e-4, e   # L50-11: adverse edge redefined, nominal only
            if abs(e - 1e15) / 1e15 < 1e-3:
                print('  Fig. 9 at 1e15 W: nominal %.2f, every coherence 1 %.2f, adverse %.2f per cent' % tuple(100 * x for x in row))


def chain():
    if os.path.exists(SHADOW):
        shutil.rmtree(SHADOW)
    os.makedirs(SHADOW)
    for e in os.listdir(REC):
        src = os.path.join(REC, e)
        if e in ('numbers', 'figures'):
            shutil.copytree(src, os.path.join(SHADOW, e))
        elif e not in PATCH:
            os.symlink(src, os.path.join(SHADOW, e))
    for f, reps in PATCH.items():
        s = open(os.path.join(REC, f)).read()
        for a, b in reps:
            assert s.count(a) == COUNTS.get(a, 1), (f, a)
            s = s.replace(a, b)
        open(os.path.join(SHADOW, f), 'w').write(s)
    fig9_inputs()
    if all(os.path.exists(os.path.join(FIG9, x)) for x in ('system_limits_L.csv', 'occ_curve_L.csv')):
        os.unlink(os.path.join(SHADOW, 'r49inputs'))
        shutil.copytree(os.path.join(REC, 'r49inputs'), os.path.join(SHADOW, 'r49inputs'), symlinks=True)
        d = os.path.join(SHADOW, 'r49inputs', 'R49', 'results', 'L')
        os.makedirs(d, exist_ok=True)
        for x in ('system_limits_L.csv', 'occ_curve_L.csv'):
            shutil.copy(os.path.join(FIG9, x), d)
        print('  Fig. 9 inputs: r50-L L50-7 (upper edge every coherence 1)')
    else:
        print('  Fig. 9 inputs: v4.49 record (r50-L has not posted system_limits_L.csv + occ_curve_L.csv)')
    env = dict(os.environ, MANUSCRIPT_VIEW='legacy', I44_SYSLIM=os.path.join(SHADOW, 'r48inputs', 'R48', 'results', 'L', 'system_limits_L.csv'),
               CHAIN_DIR=SHADOW, SOURCE_DATE_EPOCH='1577836800', OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1')
    for f, pdf in (('events_v412.py', 'event_crossings.pdf'), ('fig8_v49.py', 'occ_limits_v50.pdf'),
                   ('w42_fig_coverage.py', 'coverage_r42.pdf'), ('r49fig_fig2_r48.py', 'selection_v50.pdf'),
                   ('make_fig_context_v410.py', 'eirp_context_a.pdf')):
        r = subprocess.run(['python3', f], cwd=SHADOW, env=env, capture_output=True, text=True)
        tail = '\n'.join((r.stdout + r.stderr).strip().splitlines()[-3:])
        print('  %s rc=%d\n%s' % (f, r.returncode, tail))
        assert r.returncode == 0, f
        dst = os.path.join(OUT, pdf.replace('event_crossings', 'event_crossings_v50').replace('coverage_r42', 'coverage_v50')
                           .replace('eirp_context_a', 'eirp_context_a_v50'))
        shutil.copy(os.path.join(SHADOW, 'figures', pdf), dst)
        subprocess.run(['pdftoppm', '-png', '-r', '220', '-singlefile', dst, dst[:-4]], check=True)


if __name__ == '__main__':
    a = sys.argv[1:]
    if '--pipeline' in a:
        pipeline()
    if '--limit' in a:
        limit()
    if '--chain' in a:
        chain()
    write_captions()
