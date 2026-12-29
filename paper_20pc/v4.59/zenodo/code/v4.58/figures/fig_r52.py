#!/usr/bin/env python3
r"""fig_r52.py -- r52 FIG (\Qr, run 5260): figures for v4.52.  Computes NO new number (RULES_r52 FIG52-1..6).

Reuses fig_r51.py / fig_r50.py (copied here; paths resolve to work_r52) on the v4.50 record tree r50build/i50/chain
(the tree whose figure scripts the r51 PATCH set matches; v4.51 figures were made that way).  Unchanged inputs of Figs 7/9:
work_r50/results/L (r51 and r52 L changed no limit).
  --chain     shadow (tmpFIG/shadow), r50+r51 label patches + r52 patches, then:
                Fig. 1a  eirp_context_a_v52: filled fine-channel threshold powers x L's peak-channel factor (FIG52-2)
                Fig. 1b  eirp_context_b_v52: legend without window counts (FIG52-4: the 405 counts the TWA 3A pair twice)
                Fig. 5   event_crossings_v52: x label "offset from the feature's frequency" (no "peak")
                Fig. 9   occ_limits_v52 (fig9_r52.py): shading = illustrative calibration bracket (FIG52-3)
                Fig. 10  bl_threshold_v52 (fig10_r52.py): our points with the channel response (FIG52-2)
                Figs 2, 3 regenerated as a check only (must equal v4.51 selection_v51 / coverage_v51)
  --lines     Fig. 6 lines_example_v52: "zero-drift track" -> "zero drift" (vocabulary)
  --limit     Fig. 7 check only (limit_example_v51 regenerated, must equal v4.51)
  --pipeline  Fig. 4 pipeline_v52 (pipeline_r52.py; W/FIG_TITLES.md)
  (always)    captions -> results/FIG/survey_numbers_round5260.tex + macros_FIG.json (\QrCap* macros).
Usage: source <work>/SETI/r43build/env.sh; python3 fig_r52.py --chain --lines --limit --pipeline
"""
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fig_r51 as A                                     # noqa: E402
B = A.B
R52 = '<work>/SETI/work_r52'   # r53-FIG copy: r52 inputs pinned
RES, OUT = B.RES, B.OUT
REC = A.REC                                              # v4.50 record tree, READ-ONLY
PEAKRESP = os.path.join(R52, 'results', 'L', 'peakresp_systems_L.csv')
THRRESP = os.path.join(RES, 'fig1a_thr_resp_r52.csv')


def thr_resp():
    """Per limit system: threshold power of the limit-setting window by the r48-L l48_bl.py formula (lines 25-28, copied:
    E_thr = 4 pi d^2 * 5 * sigma_bar * dnu / (A * C), r48-L table6_extra_L.csv = the Fig. 10 / Sec. 4.4 convention), times
    r52-L's per-system peak-channel factor.  Check: the 19 Breakthrough Listen stars reproduce blresp_L.csv ours_thr_resp_W."""
    import csv
    import math
    T6 = {r['system']: r for r in csv.DictReader(open('<work>/SETI/work_r48/results/L/table6_extra_L.csv'))}
    BLR = {r['system']: r for r in csv.DictReader(open(os.path.join(R52, 'results', 'L', 'blresp_L.csv')))}
    PC = 3.0856775814913673e16
    rows = []
    for p in csv.DictReader(open(PEAKRESP)):
        t = T6[p['system']]
        d = 1.0 / float(t['au_arcsec'])
        etrig = 4 * math.pi * (d * PC) ** 2 * 5.0 * float(t['sigma_mJy']) * 1e-29 * float(t['dnu_kHz']) * 1e3
        ethr = etrig / (min(float(t['A']), 1.0) * float(t['C']))
        rows.append(dict(system=p['system'], N=p['N'], factor=p['factor'], thr_ideal_W='%.6e' % ethr,
                         thr_resp_W='%.6e' % (ethr * float(p['factor']))))
        if p['system'] in BLR:
            assert abs(ethr * float(p['factor']) / float(BLR[p['system']]['ours_thr_resp_W']) - 1) < 1e-5, p['system']
    assert len(rows) == 60 and sum(r['system'] in BLR for r in rows) == len(BLR) == 19
    with open(THRRESP, 'w', newline='') as fh:
        w = csv.DictWriter(fh, list(rows[0])); w.writeheader(); w.writerows(rows)
    print('  fig1a_thr_resp_r52.csv: %d systems (19 BL stars = blresp_L.csv)' % len(rows))
assert B.L50 == '<work>/SETI/work_r50/results/L', B.L50

# ---------------------------------------------------------------- r52 patches (labels + L's response factor)
_CTX = 'make_fig_context_v410.py'
B.PATCH[_CTX] = list(B.PATCH[_CTX]) + [
    ('        e, t = t, e\n',
     '        e, t = t, e\n'
     '    # r52-FIG (FIG52-2, AS-6): filled fine-channel symbols = threshold power WITH the channel response, on the convention\n'
     '    #   of Fig. 10 / Sec. 4.4 (r48-L l48_bl.py formula for the limit-setting window, x r52-L peak-channel factor), read\n'
     '    #   from results/FIG/fig1a_thr_resp_r52.csv; t itself (v4.51 ideal symbols) is kept for the record checks below\n'
     '    tp = t.copy()\n'
     '    if os.environ.get("R52_THRRESP"):\n'
     '        _TR = {r_["system"].lower(): float(r_["thr_resp_W"]) for r_ in csv.DictReader(open(os.environ["R52_THRRESP"]))}\n'
     '        _rows52 = [list(best.values())[i_] for i_ in o]\n'
     '        _s52 = [str(r_.get("system_id", "")).lower() for r_ in _rows52]\n'
     '        _fb = []\n'
     '        for i_, s_ in enumerate(_s52):\n'
     '            if not isA[i_]:\n'
     '                continue\n'
     '            if s_ in _TR:\n'
     '                tp[i_] = _TR[s_]\n'
     '            else:   # POSTHOC: a plotted fine-channel star outside the 60 limit systems: v4.51 symbol x the L factor rule\n'
     '                _n = int(float(_rows52[i_]["n_chan_avg"]))\n'
     '                assert _n in (1, 2), (s_, _n)\n'
     '                tp[i_] = t[i_] / {1: 0.47, 2: 0.73}[_n]\n'
     '                _fb.append(s_)\n'
     '        _viol = [(s_, float(tp[i_]), float(e[i_])) for i_, s_ in enumerate(_s52) if isA[i_] and tp[i_] >= e[i_]]\n'
     '        print("R52 fallback stars:", _fb, " threshold-with-response >= limit:", _viol)\n'
     '        assert not _viol, "FIG52-2: threshold with response above the limit"\n'
     '        report["r52_thr_resp"] = {"n_fine": int(isA.sum()), "fallback": _fb,\n'
     '                                  "tp_median_W": float(np.median(tp[isA])), "t_median_W": float(np.median(t[isA])),\n'
     '                                  "ul_over_tp_min": float((e[isA] / tp[isA]).min()),\n'
     '                                  "ul_over_tp_median": float(np.median(e[isA] / tp[isA])),\n'
     '                                  "per_star": {s_: [float(t[i_]), float(tp[i_]), float(e[i_])]\n'
     '                                               for i_, s_ in enumerate(_s52) if isA[i_]}}\n'),
    ('        ax.vlines(d[_msk], np.minimum(t, e)[_msk], np.maximum(t, e)[_msk],',
     '        ax.vlines(d[_msk], np.minimum(tp, e)[_msk], np.maximum(tp, e)[_msk],'),
    ('        ax.scatter(d[_msk], t[_msk], s=11 * _sz, marker=_mk, facecolor=_col,',
     '        ax.scatter(d[_msk], tp[_msk], s=11 * _sz, marker=_mk, facecolor=_col,'),
    ('    labels = ["this survey, carrier search, threshold power",\n',
     '    labels = ["this survey, threshold power with channel response",\n'),
    ('               label="this survey, carrier search (%d)" % int(fine.sum()))',
     '               label="this survey, carrier search")'),
    ('linewidths=0.45, label="this survey, low-resolution windows (%d)" % int((~fine).sum()))',
     'linewidths=0.45, label="this survey, low-resolution windows")'),
]
B.PATCH['events_v412.py'] = list(B.PATCH['events_v412.py']) + [
    ("ax.set_xlabel('offset from the peak frequency (MHz)')", "ax.set_xlabel('offset from the feature\\'s frequency (MHz)')")]
B.COUNTS["ax.set_xlabel('offset from the peak frequency (MHz)')"] = 3

# r52 loop 1 (COORD): Fig. 2 from r52-N's de-duplicated selection rows (TWA 3A duplicate star removed; N.md §DUP)
N52SEL = os.path.join(R52, 'results', 'N', 'selfunc_rows_dedup_n52.json')
N52SFTEX = os.path.join(R52, 'results', 'N', 'selfunc_numbers_dedup_n52.tex')
B.PATCH['r49fig_fig2_r48.py'] = list(B.PATCH['r49fig_fig2_r48.py']) + [
    ("searched_den=_O['n_searched'],", "searched_den=J['n_searched_stars'],   # r52: de-duplicated star count"),
    ("TAB = open(F.path_in(J['table'])).read()",
     "TAB = ''   # r52-FIG: the former Table 1 is not printed; each ratio is checked against its own counts only"),
    ("    if not mm or mm.group(1) != r['ratio']:", "    if TAB and (not mm or mm.group(1) != r['ratio']):"),
    ("   nst == int(tv('SfNStar')) and",
     "   nst == int(re.search(r'SfNStar\\}\\{(\\d+)', open(_os.environ['R52_SFTEX']).read()).group(1)) and"),
    ("F.save(fig, 'selection_v50.pdf', 'col')", "F.save(fig, 'selection_v52.pdf', 'col')"),
]

NEW = {'selection_v50.pdf': 'selection_v52.pdf', 'occ_limits_v51.pdf': 'occ_limits_v52.pdf', 'fig8_bl_threshold_r48.pdf': 'bl_threshold_v52.pdf'}


def chain():
    """fig_r51.chain with the r52 patches; outputs renamed *_v52 where the figure changed."""
    SH = B.SHADOW
    if os.path.exists(SH):
        shutil.rmtree(SH)
    os.makedirs(SH)
    for e in os.listdir(REC):
        src = os.path.join(REC, e)
        if e in ('numbers', 'figures'):
            shutil.copytree(src, os.path.join(SH, e))
        elif e == 'sections50':
            A.shadow_sections(os.path.join(SH, e))
            for f in os.listdir(os.path.join(SH, e)):        # placement checks find the r52 file names
                p = os.path.join(SH, e, f)
                s = open(p).read()
                for x, y in NEW.items():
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
    B.fig9_inputs()
    os.unlink(os.path.join(SH, 'r49inputs'))
    shutil.copytree(os.path.join(REC, 'r49inputs'), os.path.join(SH, 'r49inputs'), symlinks=True)
    d = os.path.join(SH, 'r49inputs', 'R49', 'results', 'L')
    for x in ('system_limits_L.csv', 'occ_curve_L.csv'):
        shutil.copy(os.path.join(B.FIG9, x), d)
    thr_resp()
    os.unlink(os.path.join(SH, 'selfunc_rows_r38.json'))
    shutil.copy(N52SEL, os.path.join(SH, 'selfunc_rows_r38.json'))      # r52-N rows (de-duplicated)
    for x in ('fig9_r52.py', 'fig10_r52.py'):
        shutil.copy(os.path.join(HERE, x), SH)
    env = dict(os.environ, MANUSCRIPT_VIEW='legacy', I44_SYSLIM=os.path.join(SH, 'r48inputs', 'R48', 'results', 'L', 'system_limits_L.csv'),
               CHAIN_DIR=SH, SOURCE_DATE_EPOCH='1577836800', OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1',
               R52_THRRESP=THRRESP, R52_SFTEX=N52SFTEX)
    for f, args, pdfs in (('events_v412.py', [], [('event_crossings.pdf', 'event_crossings_v52.pdf')]),
                          ('fig9_r52.py', ['a'], [('occ_limits_v52.pdf', 'occ_limits_v52.pdf')]),
                          ('fig10_r52.py', [], [('bl_threshold_v52.pdf', 'bl_threshold_v52.pdf')]),
                          ('w42_fig_coverage.py', [], [('coverage_r42.pdf', 'coverage_check_v52.pdf')]),
                          ('r49fig_fig2_r48.py', [], [('selection_v52.pdf', 'selection_v52.pdf')]),
                          ('make_fig_context_v410.py', [], [('eirp_context_a.pdf', 'eirp_context_a_v52.pdf'),
                                                            ('eirp_context_b.pdf', 'eirp_context_b_v52.pdf')])):
        r = subprocess.run(['python3', f] + args, cwd=SH, env=env, capture_output=True, text=True)
        out = (r.stdout + r.stderr).strip().splitlines()
        print('  %s %s rc=%d\n    %s' % (f, ' '.join(args), r.returncode, '\n    '.join([x for x in out if 'FAIL' in x][:8] + out[-3:])))
        assert r.returncode == 0, f
        for pdf, new in pdfs:
            dst = os.path.join(OUT, new)
            shutil.copy(os.path.join(SH, 'figures', pdf), dst)
            subprocess.run(['pdftoppm', '-png', '-r', '220', '-singlefile', dst, dst[:-4]], check=True)


def lines():
    import importlib
    import fig_r48 as f48
    f48 = importlib.reload(f48)              # fresh save() (limit() wraps it for Fig. 7)
    real = f48.save

    def save(fig, name, width='col'):
        import matplotlib.text as mt
        n = 0
        for t in fig.findobj(mt.Text):
            if t.get_text() == "zero-drift track at\nthe star's velocity":
                t.set_text("zero drift at\nthe star's velocity"); n += 1
        assert n == 1, 'relabel target not found'
        real(fig, name.replace('lines_example_v49', 'lines_example_v52'), width)
    f48.save = save
    f48.style()
    f48.fig1()
    p = os.path.join(OUT, 'lines_example_v52')
    subprocess.run(['pdftoppm', '-png', '-r', '220', '-singlefile', p + '.pdf', p], check=True)


def pipeline():
    r = subprocess.run(['python3', os.path.join(HERE, 'pipeline_r52.py'), 'col'], capture_output=True, text=True)
    print('  pipeline rc=%d %s' % (r.returncode, (r.stdout + r.stderr).strip().splitlines()[-1:]))
    assert r.returncode == 0


# ---------------------------------------------------------------- captions (panel/symbol definitions only)
CAP = {}
CAP['QrCapPipeline'] = (
    'The search, as described in Section~\\ref{sec:method}. Each box is one subsection, numbered as in the text. '
    'The left column finds and tests signals at each star, and the right column measures what the search could have '
    'found.',
    'caption of the block diagram (fig:pipeline, figures/pipeline_v52, single column)')
CAP['QrCapLimits'] = (
    'Number of systems with an upper limit at or below a given EIRP, for the \\GoNSys{} systems with a limit. '
    'Dotted lines mark the Arecibo planetary radar and $10^{15}$\\,W. '
    'The shading is the illustrative calibration bracket, with both ends as defined in Section~\\ref{sec:sensitivity}.',
    'caption of Fig. 9 (fig:limits, figures/occ_limits_v52, single column)')
CAP['QrCapContext'] = (
    'This survey among published technosignature searches. (a)~Minimum detectable EIRP against distance. '
    'Small symbols are the systems of this survey, blue where the most sensitive window has fine channels and grey '
    'where it has only low-resolution channels. Filled small symbols are the power at which a carrier just reaches the '
    'detection threshold. For fine channels this is $E_{\\rm trig}/(A\\,\\eta_{\\rm coh})$ of Eq.~(\\ref{eq:ul}) in the window '
    'that sets the limit, divided by the share of a carrier\'s power in its peak channel (Section~\\ref{sec:sensitivity}), '
    'on average \\QlPeakOne{}, or \\QlPeakTwo{} where pairs of channels were averaged. Open symbols are the upper limits. '
    'Large symbols are other searches, filled after rescaling to S/N\\,\\StageNullTrig{} from the thresholds in the legend '
    'and open as published. The two Breakthrough Listen searches, \\citet{Enriquez2017} and \\citet{Price2020} '
    '(Green Bank and Parkes), quote their limits at 50\\,pc, the distance of the farthest stars in their samples, '
    'and are plotted there. Fig.~\\ref{fig:multiband} scales the thresholds of \\citet{Price2020} to each star\'s distance. '
    'The dashed line is the benchmark dish of Section~\\ref{sec:res-sens}. (b)~Channel width against frequency.',
    'caption of Fig. 1 (fig:context; panels eirp_context_a_v52 + eirp_context_b_v52)')
CAP['QrCapCoverage'] = (
    'Frequency coverage: the number of systems observed at each sky frequency in each ALMA band, with fine-channel '
    'windows in blue and low-resolution windows in grey. Every window is counted, including those that set no limit, '
    'and so are the frequencies of molecular lines that the limits leave out.',
    'caption of Fig. 3 (fig:coverage, figures/coverage_v51 unchanged). CL-B1-S: the figure peaks at 40 systems at CO(2-1) '
    '230.53 GHz over all 61 fine-channel systems, versus 38 limit systems with Band-6 coverage (L COVER)')
CAP['QrCapCofeat'] = ("The three CO features examined in Section~\\ref{sec:candidates}: HD~285968 and HD~139084 (Section~\\ref{sec:co}) and TWA~3A (Section~\\ref{sec:twa}). (a)~Spectrum at the star, averaged over each observation at zero drift (for TWA~3A also summed along the feature's best-fitting trial drift). Dashed lines mark the feature, dotted lines the velocity of catalogued CO in the the workstation cloud and the Galactic plane \\citep{Dame2001} or the centre of the TWA~3A disc \\citep{Czekala2021}. Velocities are radio LSRK. The channel spacing is \\WvFigEightDvA, \\WvFigEightDvB{} and \\WvFigEightDvC\\,km\\,s$^{-1}$ (left to right). (b)~CO emission in the ALMA archive images, integrated over 4.1 to 6.7, $-$21.4 to $-$20.5 and $-$2.4 to $-$0.2\\,km\\,s$^{-1}$ (left to right), with the star (cross), the beam (ellipse) and contours at $+3\\sigma$ (solid) and $-3\\sigma$ (dashed), $\\sigma$ = 18, 4.1 and 2.0\\,mJy\\,beam$^{-1}$\\,km\\,s$^{-1}$. The images are corrected for the primary beam, so their noise rises towards the edge of the field, and $\\sigma$ is the noise inside the half-power circle, measured in line-free channels (for TWA~3A away from the disc).",
    'caption of Fig. 8 (fig:cofeat, cofeat_v51 unchanged) = r51 HfCapCofeat with TWA 3A in Section 4.1.4 (sec:twa)')
CAP['QrCapMultiband'] = (
    'The same stars at centimetre and millimetre wavelengths, compared at one detection threshold, '
    'S/N\\,\\JlBLCommonSnr. Open circles are the thresholds of \\citet{Price2020}, scaled to the star\'s distance and '
    'plotted at 1.5\\,GHz for the Green Bank L-band receiver, 2.3\\,GHz for the Green Bank S-band receiver and '
    '3.0\\,GHz for the Parkes 10-cm receiver. Filled circles are ours, the threshold powers of '
    'Fig.~\\ref{fig:context} in the window that sets the star\'s limit. '
    'Each grey line joins our point for one of the '
    '\\ZlBLNStars{} stars shared with \\citet{Price2020} to its lowest Breakthrough Listen threshold. '
    'The dotted line marks the Arecibo planetary radar.',
    'caption of Fig. 10 (fig:multiband, figures/bl_threshold_v52)')
CAP['QrCapEvent'] = (
    'The strongest feature, towards 61~Vir on \\EvADate. (a)~The dynamic spectrum at the star against the offset '
    'from the feature\'s frequency, with the best-fitting trial drift dashed (\\EvADrift\\,Hz\\,s$^{-1}$, observatory '
    'frame). (b)~The same rows shifted along that drift. For display each row averages \\UlEvIntPerRow{} '
    'integrations of \\UlEvTint\\,s, whereas the search uses single integrations. (c)~The search statistic $T$ '
    'summed along that drift, at the star (orange) and at blank-sky positions (grey), with the detection threshold '
    'dashed. (d)~$T$ at the \\NCtrl{} blank-sky positions. The solid line marks the value at the star and the dotted '
    'line the largest blank-sky value. $S/\\sigma$ is the signal-to-noise ratio of a channel.',
    'caption of Fig. 5 (fig:event, figures/event_crossings_v52)')
CAP['QrCapLines'] = (
    'CO(1--0) towards $\\beta$~Pic in one observation, plotted against velocity in the star\'s frame. '
    '(a)~The dynamic spectrum at the star in units of its noise. Each row averages \\UlLineFigIntPerRow{} '
    'integrations. The sloping dashed line marks the steepest drift searched. (b)~The search statistic $T$. '
    'The shaded band, also marked by dashed lines in (a), is the $\\pm$\\MaskHalfKms\\,km\\,s$^{-1}$ within which '
    'a feature counts as lying on the line.',
    'caption of Fig. 6 (fig:lines, figures/lines_example_v52) = v4.51 text')


def write_captions():
    mac = {k: dict(value=v, meaning=m, source='fig_r52.py') for k, (v, m) in CAP.items()}
    bad = ('peak frequency', 'slice', ' track', ' tone', 'control field', 'blank-sky survey', 'main observation', 'The strongest peak')
    for k in mac:
        assert k.startswith('Qr') and k.isalpha(), k
        assert ';' not in mac[k]['value'], k
        assert not any(b in mac[k]['value'] for b in bad), (k, [b for b in bad if b in mac[k]['value']])
    with open(os.path.join(RES, 'survey_numbers_round5260.tex'), 'w') as fh:
        fh.write('% r52 FIG (\\Qr, run 5260): figure captions (panel definitions only). Generated by code/FIG/fig_r52.py.\n')
        for k, v in mac.items():
            fh.write('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%% %s\n' % (k, k, v['value'], v['meaning']))
    json.dump(mac, open(os.path.join(RES, 'macros_FIG.json'), 'w'), indent=1)
    print('captions: %d macros' % len(mac))


if __name__ == '__main__':
    a = sys.argv[1:]
    if '--chain' in a:
        chain()
    if '--limit' in a:      # before --lines (lines() wraps fig_r48.save)
        A.limit()
        for e in ('pdf', 'png'):
            os.replace(os.path.join(OUT, 'limit_example_v51.' + e), os.path.join(OUT, 'limit_example_check_v52.' + e))
        os.remove(os.path.join(OUT, 'limit_example_v50.pdf')) if os.path.exists(os.path.join(OUT, 'limit_example_v50.pdf')) else None
    if '--lines' in a:
        lines()
    if '--pipeline' in a:
        pipeline()
    write_captions()
