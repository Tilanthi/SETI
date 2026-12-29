#!/usr/bin/env python3
r"""fig_r51.py -- r51 FIG (\Hf, run 5160): figures for v4.51.  Computes NO new number (rules_r51 FIG51-1..5).

  --chain     shadow of the v4.50 record tree, r50 label patches re-applied, chain figures redrawn (Figs 1a, 2, 3, 5),
              and Fig. 9 drawn by fig9_r51.py in the shadow: panel (a) only at column width (FIG51-2) plus the fallback
              (two panels, Price et al. points removed).  Inputs of Fig. 9: r51-L qi_variants_L.csv / qi_E_variants_L.csv if
  --limit     Fig. 7 (fig_r48.fig2 via fig_r50.limit) with every line of type >= 6.6 pt (FIG51-3)  -> limit_example_v51
  --pipeline  block diagram with SECTIONS/STEPS from results/FIG/sections_r51.json (W/PLAN_r51) -> pipeline_v51
  (always)    captions -> results/FIG/survey_numbers_round5160.tex + macros_FIG.json (\HfCap* macros).
Usage: source <work>/SETI/r43build/env.sh; python3 fig_r51.py --chain --limit --cofeat [--pipeline]
"""
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fig_r50 as B

R51 = os.path.dirname(os.path.dirname(HERE))
RES, OUT = B.RES, B.OUT
B.REC = REC = '<work>/SETI/r50build/i50/chain'      # v4.50 record tree: READ-ONLY
L51 = os.path.join(R51, 'results', 'L')
L50 = '<work>/SETI/review_r50/results/L'
B.L50 = L51 if os.path.exists(os.path.join(L51, 'qi_variants_L.csv')) else L50
FS_FLOOR = 6.6                                           # drawn size; printed size = drawn (figures placed at full width)


def bump(fig):
    """FIG51-3: every text artist below FS_FLOOR set to FS_FLOOR (labels only)."""
    import matplotlib.text as mt
    n = 0
    for t in fig.findobj(mt.Text):
        if t.get_text().strip() and t.get_fontsize() < FS_FLOOR - 1e-6:
            t.set_fontsize(FS_FLOOR); n += 1
    return n


def rename(old, new):
    for e in ('pdf', 'png'):
        if os.path.exists(os.path.join(OUT, old + '.' + e)):
            os.replace(os.path.join(OUT, old + '.' + e), os.path.join(OUT, new + '.' + e))


# ---------------------------------------------------------------- Fig. 7
def limit():
    import fig_r48 as f48
    real = f48.save

    def save(fig, name, width='col'):
        print('  Fig. 7: %d labels raised to %.1f pt' % (bump(fig), FS_FLOOR))
        real(fig, name, width)
    f48.save = save
    lsrc = L51 if os.path.exists(os.path.join(L51, 'system_limits_L.csv')) else (
        L50 if os.path.exists(os.path.join(L50, 'system_limits_L.csv')) else None)
    if lsrc:
        B.L50 = lsrc
    B.limit()
    rename('limit_example_v50', 'limit_example_v51')
    p = os.path.join(OUT, 'limit_example_v51')
    subprocess.run(['pdftoppm', '-png', '-r', '220', '-singlefile', p + '.pdf', p], check=True)


# ---------------------------------------------------------------- Fig. 8
def cofeat():
    pull = '<work>/SETI/review_r49/results/V/cofeat'
    r = subprocess.run(['python3', os.path.join(HERE, 'fig_cofeat_r51.py'), pull, OUT], capture_output=True, text=True)
    print('  cofeat rc=%d %s' % (r.returncode, (r.stdout + r.stderr).strip().splitlines()[-1:]))
    assert r.returncode == 0


# ---------------------------------------------------------------- chain + Fig. 9
def shadow_sections(dst):
    """v4.50 sections with every figure placed at FULL float width (FIG51-3 recommendation) and Fig. 9 = occ_limits_v51 in a
    single-column figure; the figure scripts' F4 placement checks then test the placement FIG proposes to W/I."""
    import re
    os.makedirs(dst)
    for f in os.listdir(os.path.join(REC, 'sections50')):
        s = open(os.path.join(REC, 'sections50', f)).read()
        s = re.sub(r'width=0?\.[0-9]+\\(columnwidth|textwidth)', lambda m: 'width=\\' + m.group(1), s)
        s = s.replace('\\begin{figure*}[t]\n\\centering\n\\includegraphics[width=\\textwidth]{figures/occ_limits_v50.pdf}',
                      '\\begin{figure}[t]\n\\centering\n\\includegraphics[width=\\columnwidth]{figures/occ_limits_v51.pdf}')
        for x, y in (('coverage_v50.pdf', 'coverage_r42.pdf'), ('event_crossings_v50.pdf', 'event_crossings.pdf'),
                     ('eirp_context_a_v50.pdf', 'eirp_context_a.pdf')):   # the names the chain scripts write and check
            s = s.replace('figures/' + x, 'figures/' + y)
        if 'occ_limits_v51' in s:
            s = s.replace('\\label{fig:limits}\n\\end{figure*}', '\\label{fig:limits}\n\\end{figure}')
        open(os.path.join(dst, f), 'w').write(s)


NEWNAME = {'eirp_context_a_v50.pdf': 'eirp_context_a_v51.pdf', 'selection_v50.pdf': 'selection_v51.pdf',
           'coverage_v50.pdf': 'coverage_v51.pdf', 'pipeline_v50.pdf': 'pipeline_v51.pdf',
           'event_crossings_v50.pdf': 'event_crossings_v51.pdf', 'limit_example_v50.pdf': 'limit_example_v51.pdf',
           'cofeat_v49.pdf': 'cofeat_v51.pdf', 'occ_limits_v50.pdf': 'occ_limits_v51.pdf'}


def place_sections(dst):
    """The placement FIG proposes (FLOAT_PLAN_v51): v4.50 sections, every figure at full float width, v51 file names,
    Fig. 9 single column.  Input of type_audit_r51.py."""
    import re
    if os.path.exists(dst):
        shutil.rmtree(dst)
    os.makedirs(dst)
    for f in os.listdir(os.path.join(REC, 'sections50')):
        s = open(os.path.join(REC, 'sections50', f)).read()
        s = re.sub(r'width=0?\.[0-9]+\\(columnwidth|textwidth)', lambda m: 'width=\\' + m.group(1), s)
        for x, y in NEWNAME.items():
            s = s.replace('figures/' + x, 'figures/' + y)
        s = s.replace('\\begin{figure*}[t]\n\\centering\n\\includegraphics[width=\\textwidth]{figures/occ_limits_v51.pdf}',
                      '\\begin{figure}[t]\n\\centering\n\\includegraphics[width=\\columnwidth]{figures/occ_limits_v51.pdf}')
        s = s.replace('\\label{fig:limits}\n\\end{figure*}', '\\label{fig:limits}\n\\end{figure}')
        s = s.replace('\\begin{figure*}[t]\n\\centering\n\\includegraphics[width=\\textwidth]{figures/pipeline_v51.pdf}',
                      '\\begin{figure}[t]\n\\centering\n\\includegraphics[width=\\columnwidth]{figures/pipeline_v51.pdf}')
        s = s.replace('\\label{fig:pipeline}\n\\end{figure*}', '\\label{fig:pipeline}\n\\end{figure}')
        open(os.path.join(dst, f), 'w').write(s)


def chain():
    """fig_r50.chain on the v4.50 record (same PATCH set), with shadow sections (full-width placement) and Fig. 9 from
    fig9_r51.py instead of the record two-panel fig8_v49.py."""
    SH = B.SHADOW
    if os.path.exists(SH):
        shutil.rmtree(SH)
    os.makedirs(SH)
    for e in os.listdir(REC):
        src = os.path.join(REC, e)
        if e in ('numbers', 'figures'):
            shutil.copytree(src, os.path.join(SH, e))
        elif e == 'sections50':
            shadow_sections(os.path.join(SH, e))
        elif e not in B.PATCH:
            os.symlink(src, os.path.join(SH, e))
    for f, reps in B.PATCH.items():
        s = open(os.path.join(REC, f)).read()
        for a, b in reps:
            assert s.count(a) == B.COUNTS.get(a, 1), (f, a)
            s = s.replace(a, b)
        open(os.path.join(SH, f), 'w').write(s)
    B.fig9_inputs()
    os.unlink(os.path.join(SH, 'r49inputs'))
    shutil.copytree(os.path.join(REC, 'r49inputs'), os.path.join(SH, 'r49inputs'), symlinks=True)
    d = os.path.join(SH, 'r49inputs', 'R49', 'results', 'L')
    for x in ('system_limits_L.csv', 'occ_curve_L.csv'):
        shutil.copy(os.path.join(B.FIG9, x), d)
    print('  Fig. 9 inputs: %s (qi_variants_L.csv / qi_E_variants_L.csv)' % B.L50)
    shutil.copy(os.path.join(HERE, 'fig9_r51.py'), SH)
    env = dict(os.environ, MANUSCRIPT_VIEW='legacy', I44_SYSLIM=os.path.join(SH, 'r48inputs', 'R48', 'results', 'L', 'system_limits_L.csv'),
               CHAIN_DIR=SH, SOURCE_DATE_EPOCH='1577836800', OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1')
    for f, args, pdf, new in (('events_v412.py', [], 'event_crossings.pdf', 'event_crossings_v51.pdf'),
                              ('fig9_r51.py', ['a'], 'occ_limits_v51.pdf', 'occ_limits_v51.pdf'),
                              ('fig9_r51.py', ['ab'], 'occ_limits_ab_v51.pdf', 'occ_limits_ab_v51.pdf'),
                              ('w42_fig_coverage.py', [], 'coverage_r42.pdf', 'coverage_v51.pdf'),
                              ('r49fig_fig2_r48.py', [], 'selection_v50.pdf', 'selection_v51.pdf'),
                              ('make_fig_context_v410.py', [], 'eirp_context_a.pdf', 'eirp_context_a_v51.pdf')):
        r = subprocess.run(['python3', f] + args, cwd=SH, env=env, capture_output=True, text=True)
        out = (r.stdout + r.stderr).strip().splitlines()
        print('  %s %s rc=%d\n    %s' % (f, ' '.join(args), r.returncode, '\n    '.join([x for x in out if 'FAIL' in x][:6] + out[-2:])))
        assert r.returncode == 0 or (f == 'fig9_r51.py' and args == ['ab']), f   # ab: F4 "not placed" is expected
        dst = os.path.join(OUT, new)
        shutil.copy(os.path.join(SH, 'figures', pdf), dst)
        subprocess.run(['pdftoppm', '-png', '-r', '220', '-singlefile', dst, dst[:-4]], check=True)


# ---------------------------------------------------------------- block diagram
def pipeline():
    r = subprocess.run(['python3', os.path.join(HERE, 'pipeline_r51.py'), 'col'], capture_output=True, text=True)
    print('  pipeline rc=%d %s' % (r.returncode, (r.stdout + r.stderr).strip().splitlines()[-1:]))
    assert r.returncode == 0


# ---------------------------------------------------------------- captions (panel/symbol definitions only)
CAP = {('Hf' + k[2:]): v for k, v in B.CAP.items()}
CAP['HfCapPipeline'] = (
    'The search, as described in Section~\\ref{sec:method}. Each box is one subsection, numbered as in the text. '
    'The left column finds and tests signals at each star, and the right column measures what the search could have '
    'found.',
    'caption of the block diagram (fig:pipeline, figures/pipeline_v51, single column; W/PLAN_r51 caption adapted to the column layout)')
CAP['HfCapLimits'] = (
    'Number of systems with an upper limit at or below a given EIRP, for the \\GoNSys{} systems with a limit. '
    'Dotted lines mark the Arecibo planetary radar and $10^{15}$\\,W. '
    'The shading runs from the limits with every coherence set to 1 to those with each coherence lowered as at the upper '
    'end of its range in Section~\\ref{sec:sensitivity}, without the smaller uncertainties.',
    'caption of Fig. 9 (fig:limits, figures/occ_limits_v51, single column; panel b and Price et al. points removed, CL-C1/C2)')
CAP['HfCapLimitsAB'] = (
    '(a)~Number of systems with an upper limit at or below a given EIRP, for the \\GoNSys{} systems with a limit. '
    'Dotted lines mark the Arecibo planetary radar and $10^{15}$\\,W. '
    '(b)~The 95\\,per cent upper limit on the probability that a system hosts a transmitter in the slice of '
    'frequency searched towards it. The dotted line is the floor for \\GoNSys{} systems, \\GoFloorPct\\,per cent. '
    'In both panels the shading runs from the limits with every coherence set to 1 to those with each coherence lowered '
    'as at the upper end of its range in Section~\\ref{sec:sensitivity}, without the smaller uncertainties.',
    'FALLBACK caption of Fig. 9 if W keeps panel b (figures/occ_limits_ab_v51, figure*): Price et al. points removed')


def write_captions():
    mac = {k: dict(value=v, meaning=m, source='fig_r51.py') for k, (v, m) in CAP.items()}
    for k in mac:
        assert k.startswith('Hf') and k.isalpha(), k
        assert ';' not in mac[k]['value'] and 'Price2020}, which refer' not in mac[k]['value'], k
    with open(os.path.join(RES, 'survey_numbers_round5160.tex'), 'w') as fh:
        fh.write('% r51 FIG (\\Hf, run 5160): figure captions (panel definitions only). Generated by code/FIG/fig_r51.py.\n')
        for k, v in mac.items():
            fh.write('\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}%% %s\n' % (k, k, v['value'], v['meaning']))
    json.dump(mac, open(os.path.join(RES, 'macros_FIG.json'), 'w'), indent=1)
    print('captions: %d macros' % len(mac))


if __name__ == '__main__':
    a = sys.argv[1:]
    if '--chain' in a:
        chain()
    if '--limit' in a:
        limit()
    if '--cofeat' in a:
        cofeat()
    if '--pipeline' in a:
        pipeline()
    place_sections(os.path.join(R51, 'tmpFIG', 'sections_place'))
    write_captions()
