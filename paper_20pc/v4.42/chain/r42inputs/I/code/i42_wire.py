#!/usr/bin/env python3
"""r42-I: wire the round-42 generators into make_v437.sh, gate_v437.sh and drives_v437.sh (chain root; idempotent)."""
import re

mk = open('make_v437.sh').read()


def ins_after(s, anchor_rx, block, tag):
    if tag in s:
        return s
    m = re.search(anchor_rx, s, re.M)
    assert m, anchor_rx
    e = s.index('\n', m.end()) + 1
    return s[:e] + block + s[e:]


S2 = """# r42 SLOT S2 BEGIN  (r42-S2, WP-B2: pre-inspection mask readings, min-P family, star-free factor below/above, 12 m at 5.25/5.5, additional observations, clustering; every P exploratory.  MUST FOLLOW chance_v414.py (both field runs), maskpost_r31.py, chancegrid_r34.py, quality_r19.py, anycell_r36.py, t1d_family_r39.py, t1_lv_r39.py, t1_nz_r39.py; MUST PRECEDE fig_n4_r38.py (both runs) and zdeposit.py)
python3 chance_v414.py --mask pre               > /dev/null   # -> chance_resample_r30_maskpre.json, chance_v414_maskpre.json, chance_perwin_v422_maskpre.json
python3 chance_v414.py --field narrow --mask pre > /dev/null  # -> chance_resample_r30_fieldnarrow_maskpre.json, chance_v414_fieldnarrow_maskpre.json
python3 s2_r42.py                               > /dev/null   # -> survey_numbers_round4240.tex, s2_r42.json, s2_family_r42.csv, s2_pcgrid_r42.csv, tab_chance_full_r42.tex, tab_chance_r42.tex
# r42 SLOT S2 END
"""
mk = ins_after(mk, r'^python3 t1_nz_r39\.py', S2, 'r42 SLOT S2 BEGIN')

S1 = """python3 s1_r42.py                  > /dev/null   # -> survey_numbers_round4230.tex (\\Sq), s1_r42.json, s1_system_q_r42.csv, s1_occurrence_curve_r42.csv, figures/s1_limits_r42.pdf (r42-S1: occurrence limit primary/secondary/Bayes, decorrelation range under the freeze, c_vis from at-star windows, c4 factors, kappa split, offsets, Proxima stack, flux scatter, bookkeeping).  MUST FOLLOW c4_r40.py, k3_r41.py, r3_flux_r40.py, t4_context_r39.py, cresp_v401.py, inject_r29.py
"""
mk = ins_after(mk, r'^python3 k4_r41\.py', S1, 'python3 s1_r42.py')

S3I = """# r42 SLOT S3 BEGIN  (r42-S3 WP-B4: the main-text candidate table.  s3_r42.py -> tab_candidates_r42.tex, numbers/survey_numbers_round4250.tex (\\Ss), candidates_r42.csv, s3_r42.json.  MUST FOLLOW w2_c1x_r39.py, archrefresh_r39.py, lines_r38.py, traj_v418.py, t1_lv_r39 / t1d generators, fig_n6_r38.py.  P1 rerun: bash s3_rerun.sh r42inputs/P1/p1_windows.csv)
python3 s3_r42.py                  > /dev/null
# r42 SLOT S3 END
# r42-I SLOT BEGIN  (r42 integrator: \\Wd round 4270 (+ provisional round 4279 unless FINAL=1), the three integrator tables, Table tab:persys.  MUST FOLLOW s1_r42.py, s2_r42.py, s3_r42.py, r3_misc_r40.py, persys_v439.py, t4_context_r39.py)
python3 w42_gen.py                 > /dev/null   # -> survey_numbers_round4270.tex (\\Wd), survey_numbers_round4279.tex (\\WdProv, not with FINAL=1)
python3 w42_tabs.py                > /dev/null   # -> tab_datasets_r42.tex, tab_syst_r42.tex, tab_chance_main_r42.tex (whole floats; every cell a macro)
python3 persys_r42.py              > /dev/null   # -> tab_persys_r42.tex (Table tab:persys: notes in words, coherence and q columns)
MANUSCRIPT_VIEW=legacy python3 w42_fig_coverage.py > /dev/null   # -> figures/coverage_r42.pdf (Fig. coverage, one panel; row (a) of make_fig_coverage_r27 with its checks)
python3 w42_fig_schematic.py       > /dev/null   # -> figures/search_schematic_r42.pdf (Fig. schematic, the paper's words; N2a-N2f)
# r42-I SLOT END
"""
mk = ins_after(mk, r'^# r41 SLOT K2 END', S3I, 'r42 SLOT S3 BEGIN')
# r42-P1 / r42-P2 generators (phase 2): p2_r42 before the integrator generators; pa_r42 after zdeposit (it reads the
#   deposit catalogues) and before mkzip.  Only once the branches are merged (the programs exist).
import os
if os.path.exists('p2_r42.py') and 'python3 p2_r42.py' not in mk:
    mk = mk.replace('python3 w42_gen.py ', 'python3 p2_r42.py                  > /dev/null   # -> survey_numbers_round4220.tex (\\Pb), p2_r42.json (r42-P2: WP-A1/A2/A5)\npython3 w42_gen.py ', 1)
if os.path.exists('pa_r42.py') and 'pa_r42.py' not in mk.split('python3 w42_gen.py ')[0]:
    # first pass: the macro names must exist for the integrator tables (deposit catalogues of the previous build);
    #   the second pass after zdeposit (below) writes the values the manuscript typesets
    mk = mk.replace('python3 w42_gen.py ', 'PA_PRE=1 python3 pa_r42.py         > /dev/null   # first pass (r42-P1 \\Pa; values rewritten after zdeposit)\npython3 w42_gen.py ', 1)
if os.path.exists('pa_r42.py') and 'pa_r42.py' not in mk[mk.index('python3 zdeposit.py'):]:
    i_ = mk.index('python3 mkzip.py')
    mk = mk[:i_] + 'python3 pa_r42.py                  > /dev/null   # -> survey_numbers_round4210.tex (\\Pa), pa_r42.json (r42-P1: WP-A3 manifest, sample hierarchy; after zdeposit, s1_r42)\n' + mk[i_:]
# r42-I phase 2: s1 with the P2 coherence table, s3 with P1's windows (the make lines are the rerun commands)
if os.path.exists('r42inputs/P2/a1/p2_coherence.csv'):
    mk = mk.replace('python3 s1_r42.py                  > /dev/null', 'python3 s1_r42.py --coherence r42inputs/P2/a1/p2_coherence.csv > /dev/null', 1)
if os.path.exists('r42inputs/P1/p1_windows.csv'):
    mk = mk.replace('python3 s3_r42.py                  > /dev/null', 'python3 s3_r42.py --p1 r42inputs/P1/p1_windows.csv > /dev/null', 1)
# r42-I: fig_n8_r38 (tube-offset figure) is not in the round-42 paper and pins record counts; retired
mk = re.sub(r'(?m)^python3 fig_n8_r38\.py', '# RETIRED r42-I (Fig. tube offsets not in the round-42 paper): python3 fig_n8_r38.py', mk)
open('make_v437.sh', 'w').write(mk)

dr = open('drives_v437.sh').read()
D = """# r42 drives (S1, S2, S3, integrator): each perturbs one input and must FAIL
r29drive s1_r42_1 "FAILED" python3 s1_r42.py --drive 1
r29drive s1_r42_3 "FAILED" python3 s1_r42.py --drive 3
r29drive s1_r42_6 "FAILED" python3 s1_r42.py --drive 6
r29drive s3_r42_1 "FAIL" python3 s3_r42.py --drive 1
r29drive s3_r42_2 "FAIL" python3 s3_r42.py --drive 2
r29drive s3_r42_3 "FAIL" python3 s3_r42.py --drive 3
r29drive s3_r42_4 "FAILED" python3 s3_r42.py --drive 4
r29drive s3_r42_5 "FAIL" python3 s3_r42.py --drive 5
r29drive fig_n6_r38_5 "^FAILED: " python3 fig_n6_r38.py --drive 5
r29drive w42_gen_1 "^FAILED: I1" python3 w42_gen.py --drive 1
r29drive w42_gen_2 "^FAILED: I2" python3 w42_gen.py --drive 2
r29drive w42_gen_3 "^FAILED: I5" python3 w42_gen.py --drive 3
r29drive w42_tabs_1 "^FAILED: T1-T3" python3 w42_tabs.py --drive 1
r29drive persys_r42_1 "^FAILED: Q3" python3 persys_r42.py --drive 1
r29drive w42_fig_schematic_2 "FAILED" python3 w42_fig_schematic.py --drive 2
r29drive w42_fig_coverage_3 "NSysClassA" env MANUSCRIPT_VIEW=legacy python3 w42_fig_coverage.py --drive 3
"""
D2 = ''.join('r29drive s2_r42_%d "FAILED" python3 s2_r42.py --drive %d\n' % (n, n) for n in range(1, 11))
P12 = ''.join('r29drive pa_r42_%d "FAIL" env DRIVE=%d python3 pa_r42.py\n' % (n, n) for n in range(1, 9)) \
    + ''.join('r29drive p2_r42_%d "FAIL" python3 p2_r42.py --drive %d\n' % (n, n) for n in (1, 2, 4))
if os.path.exists('pa_r42.py') and 'pa_r42_1' not in dr:
    i_ = dr.index('echo "==========================================================="')
    dr = dr[:i_] + '# r42 P1/P2 drives\n' + P12 + dr[i_:]
if 'r42 drives' not in dr:
    i = dr.index('echo "==========================================================="')
    dr = dr[:i] + D + ('if [ "${S2DRIVES:-1}" = 1 ]; then  # ~7 min each\n' + D2 + 'fi\n') + dr[i:]
dr = re.sub(r'(?m)^(r29drive \S*fig_n8\S* .*)$', r'# RETIRED r42-I: \1', dr)
open('drives_v437.sh', 'w').write(dr)

g = open('gate_v437.sh').read()
G = """echo "--- W: r42 gates (slots, history words, arXiv abstract <= 1,500 characters, no appendix) ---"
g w42gate python3 w42gate.py
if [ "${SELF:-1}" = 1 ]; then for d in 1 2 3 4; do mustfail w42gate_drive$d python3 w42gate.py --drive $d; done; fi
"""
if 'w42gate' not in g:
    i = g.index('echo "--- D: deposit')
    g = g[:i] + G + g[i:]
open('gate_v437.sh', 'w').write(g)
print('wired: make S2/S1/S3/I slots, drives r42, gate W')
