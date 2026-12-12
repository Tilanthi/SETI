#!/usr/bin/env python3
r"""r42-I: install the round-42 paper into the chain (run in the chain root).

Source (pristine, as delivered by writer H): r42inputs/I/H/sections42/*.tex and
r42inputs/I/H/technosignatures_40pc_v4.42.tex.  Output: sections42/*.tex and technosignatures_40pc_v4.42.tex.
Idempotent: always rebuilt from the pristine copy, so phase 2 only edits r42inputs/I/slotmap_r42.json (via
mk_slotmap.py) and re-runs this.

Steps
  1. integrator text edits (EDITS below; each old string must occur exactly once -- else FAIL);
  2. every \TODO{...} replaced from the slot map (full slot text first, then 'file:ID', then ID); an unmapped slot FAILS;
  3. global macro substitutions (MSUB: coordinator ruling R2 -- c_vis from the windows read at the star);
  4. floats: the generated tabulars get their table* wrapper, caption and label here (H inputs them bare);
  5. main tex: full-line comments stripped (they carried version history), \TODO made fatal, the three Glenn
     placeholders defined, the rounds of producers not yet delivered dropped from the \input list, the provisional
     round 4279 \input unless FINAL=1.
"""
import glob
import json
import os
import re
import sys

HERE = os.getcwd()
FINAL = os.environ.get('FINAL', '0') == '1'
SRC = 'r42inputs/I/H'
MAIN = 'technosignatures_40pc_v4.42.tex'
SM = json.load(open('r42inputs/I/slotmap_r42.json'))
SLOTS, GLENN = SM['slots'], SM['glenn']
#: rounds whose producers have not delivered yet (phase 2: empty this list as each lands)
PENDING_ROUNDS = [r for r in json.load(open('r42inputs/I/pending_rounds.json'))]


def fail(msg):
    print('i42_install FAILED: ' + msg)
    raise SystemExit(1)


EDITS = [
    # S1's primary occurrence model follows FREEZE section 7 ("primary occurrence uses best windows only"): the system's
    # single most sensitive window over its own unmasked band (median \SqBandBestMed GHz); the secondary model uses the
    # whole searched band.  H's text described the per-frequency best window over the whole band.
    ('03_method.tex',
     r"""The domain is the band searched toward each system, outside the full mask, with the transmitter's frequency
equally likely anywhere in it and its drift drawn as in the injections. The \emph{primary} model takes $q_i(P)$ at
each frequency from the single most sensitive window covering it, at the frequency received in that EB, and
averages over the band.""",
     r"""The \emph{primary} model takes $q_i(P)$ from each system's most sensitive spectral window, at the frequency
received in that EB, with the transmitter's frequency equally likely anywhere in that window's band outside the full
mask (a median of \SqBandBestMed\,GHz per system) and its drift drawn as in the injections."""),
    ('03_method.tex',
     r"""A
\emph{secondary} model combines all windows of a system at a fixed frequency in the star's frame, treating EBs as
independent looks.""",
     r"""A
\emph{secondary} model combines all windows of a system at a fixed frequency in the star's frame, over the whole band
searched toward it (a median of \SqBandSearchMed\,GHz), treating EBs as independent looks."""),
    ('abstract.tex', r'in the band searched toward it (median \TODO{S1-20}\,GHz)',
     r'in the band of its most sensitive spectral window (median \SqBandBestMed\,GHz)'),
    ('05_discussion.tex',
     r"""at a frequency within the band searched toward that star and outside the line
mask""",
     r"""at a frequency within the band of that star's most sensitive spectral window (for the secondary model, the
whole band searched toward it) and outside the line mask"""),
    ('05_discussion.tex', r"""(\TODO{S1-25: smallest and largest band}).""",
     r"""(\TODO{S1-25: smallest and largest band}), and its most sensitive window over a median of \SqBandBestMed\,GHz."""),
    # S1 B3.6: the 1.5-6.5 arcsec range is alpha Cen A/B's; Sirius A has its own (slot S1-53)
    ('02_sample.tex', r'These stars lie \QhOffLo--\QhOffHi\,arcsec from their pointing centres, and',
     r'$\alpha$~Cen~A and B lie \SqACenOffLo--\SqACenOffHi\,arcsec from their pointing centres, and'),
    # Fig. 8 is S1's figure; its caption describes what S1 draws (primary = each system's best window)
    ('04_results.tex', r'\includegraphics[width=\textwidth]{figures/limits_occ_r42.pdf}',
     r'\includegraphics[width=\textwidth]{figures/s1_limits_r42.pdf}'),
    ('04_results.tex',
     r"""for all systems with secure
astrometry and for the subset with measured coherence.""",
     r"""for the systems with secure
astrometry; shading spans the favourable and adverse coherence factors of systems whose coherence is not verified."""),
    ('04_results.tex', r'primary (best window at each frequency, solid)',
     r"primary (each system's most sensitive window, solid)"),
    ('04_results.tex', r"""Shading spans the coherence
uncertainty; dotted lines mark the Arecibo radar and $10^{15}$\,W (a) and the perfect-sensitivity floor (b).""",
     r"""Shading in (b) spans the same
coherence range for the primary model; the dotted line marks the perfect-sensitivity floor."""),
]
EDITS += [
    # ruling R2: c_vis from the visibility-campaign windows read at the star (S1: 38 of the 49)
    ('03_method.tex', r"""we injected the same carriers both ways and scored them identically,
which gives""", r"""we injected the same carriers both ways and scored them identically; the
\SqCvisNWin{} of them read at the star give"""),
    # Fig. 9 = t4_figs_r39.py's multiband panel (legend 'low-resolution windows'; diamonds = bright stars)
    ('05_discussion.tex', r'\includegraphics[width=\columnwidth]{figures/multiband_r42.pdf}',
     r'\includegraphics[width=\columnwidth]{figures/t4_multiband_r39.pdf}'),
    ('05_discussion.tex', r'grey, the best low-resolution window (a limit on unresolved spectral excess, not comparable).',
     r'grey, the best low-resolution window (a limit on unresolved spectral excess, not comparable); diamonds, bright '
     r'stars with Hipparcos astrometry.'),
]
EDITS += [
    ('04_results.tex', r'''\label{tab:persys}
\footnotesize''', r'''\label{tab:persys}
\scriptsize'''),
    # abstract: room under the 1,500-character limit (G3b)
    ('abstract.tex', r'for narrowband carriers drifting in frequency,', r'for drifting narrowband carriers,'),
    ('abstract.tex', r'in the band of its most sensitive spectral window (median', r'in its most sensitive spectral window (median'),
    ('abstract.tex', r'''This weak surplus is similar
to the excess of noise peaks near the phase centre of 7\,m fields with no star, but its cause is not
established.''', r'''This weak surplus resembles the excess of noise peaks near the phase centre of star-free 7\,m fields, but
its cause is not established.'''),
]
EDITS += [
    ('05_discussion.tex', r'Under the model of \S\ref{sec:occmodel},', r'Under the model of \S\ref{sec:occmodel} (Eq.~\ref{eq:occ}),'),
]
EDITS += [
    ('03_method.tex', r'''Part of this is the channel response: on average only \TODO{S1-43: mean peak-channel fraction
for 1, 2 and 4 channels averaged} of a tone's power falls in its peak channel.''',
     r'''Part of this is the channel response: on average only a fraction \SqPeakOne{} of a tone's power falls in its peak
channel (\SqPeakTwo{} and \SqPeakFour{} with two and four channels averaged online).'''),
]
EDITS += [  # the conclusions sentence names the primary bound's band
    ('06_conclusions.tex', r"""at a frequency
in the band searched toward it and a drift""",
     r"""at a frequency
in the band of its most sensitive spectral window and a drift"""),
]
FILE_SLOT = {'06_conclusions.tex:S1-20': r'\SqBandBestMed'}
# coordinator ruling R2 (c_vis from the 38 windows read at the star, S1) + superseded synonyms
MSUB = {r'\VbCvis': r'\SqCvis', r'\VbCvisLo': r'\SqCvisLo', r'\VbCvisHi': r'\SqCvisHi',
        r'\XfEarlyRespMin': r'\SqCFourMin', r'\QaNSim': r'\SrFamNSim'}

CAP_CAND = r"""The candidates. The first block lists every candidate outside the molecular-line mask in the main
sample. The second lists the candidates that are outside only the pre-inspection mask; the full mask attributes them to
\SsPreOnlySpecies. The third lists the secondary peaks. The last lists the candidates toward HD~14055 in additional
observations. $\nu_\star$ is the frequency in the star's frame. $\dot\nu$ is the fitted drift, and $a=c\dot\nu/\nu$ is
the line-of-sight acceleration it implies. The nearest masked line is given with its velocity offset; ``none within
\SsFarKms'' means that no masked line lies within \SsFarKms\,km\,s$^{-1}$. The common species is the nearest transition
of a small molecule with a published detection, within \MaskHalfKms\,km\,s$^{-1}$; it marks a possible identification,
not an attribution. $T_{\rm rep}$ is the combined reading of the other sessions at a fixed frequency in the star's
frame; it tests only an emitter at rest in that frame. ``None'' means that no other session covers the frequency, and
a dash means not tested; the candidates toward AU~Mic and HR~1010 show dashes because their spectral windows were not
in the set selected for the repeat and visibility tests. Visibility gives the response at the star in a fit to the
visibilities: point-like, weaker than a point source, or none; for secondary peaks it gives the ratio of long- to
short-baseline response, and a dash means not fitted. $^\dagger$ marks a spectral window with two candidates outside
the mask; $^\ddagger$ a 12\,m candidate at $T\ge5.25$. EB identifiers omit the prefix A002\_."""
FLOATS = {
    r'\input{tab_candidates_r42}':
        '\\begin{table*}\n\\centering\n\\caption{%s}\n\\label{tab:candidates}\n\\scriptsize\n\\input{tab_candidates_r42}\n'
        '\\end{table*}' % CAP_CAND,
    r'\input{tab_chance_r42}': r'\input{tab_chance_main_r42}',
}


def todo_spans(s):
    i = 0
    while True:
        j = s.find('\\TODO{', i)
        if j < 0:
            return
        k, d = j + 6, 1
        while d:
            if s[k] == '{':
                d += 1
            elif s[k] == '}':
                d -= 1
            k += 1
        yield j, k, s[j + 6:k - 1]
        i = k


def fill(s, fname):
    out, last, n = [], 0, 0
    for j, k, body in list(todo_spans(s)):
        b1 = ' '.join(body.split())
        sid = re.match(r'([A-Z][0-9A-Z]*-\d+|Glenn)', b1)
        rep = None
        if sid and ('%s:%s' % (fname, sid.group(1))) in FILE_SLOT:
            rep = FILE_SLOT['%s:%s' % (fname, sid.group(1))]
        elif b1 in SLOTS:
            rep = SLOTS[b1]
        elif sid and sid.group(1) in SLOTS:
            rep = SLOTS[sid.group(1)]
        elif b1.startswith('Glenn'):
            rep = next((v for kk, v in GLENN.items() if b1.startswith(kk)), None)
        if rep is None:
            fail('unmapped slot in %s: %r' % (fname, b1[:80]))
        if rep == '%':
            rep = ''
        out.append(s[last:j])
        # a replacement ending in a control word swallows the following space: protect it
        if re.search(r'\\[A-Za-z]+$', rep) and k < len(s) and (s[k] in ' \n' or s[k].isalpha()):
            rep += '{}'
        out.append(rep)
        last = k
        n += 1
    out.append(s[last:])
    return ''.join(out), n


def msub(s):
    for a, b in MSUB.items():
        s = re.sub(re.escape(a) + r'(?![A-Za-z])', lambda _m: b, s)
    return s


os.makedirs('sections42', exist_ok=True)
tot = 0
for p in sorted(glob.glob(os.path.join(SRC, 'sections42', '*.tex'))):
    fn = os.path.basename(p)
    s = open(p, encoding='utf-8').read()
    for f_, old, new in EDITS:
        if f_ == fn:
            rx = re.compile(r'\s+'.join(re.escape(w) for w in old.split()))
            c = len(rx.findall(s))
            if c != 1:
                fail('edit for %s occurs %d times: %r' % (fn, c, old[:70]))
            s = rx.sub(lambda _m: new, s)
    for old, new in FLOATS.items():
        s = s.replace(old, new)
    s = '\n'.join(ln for ln in s.split('\n') if not re.match(r'^\s*%', ln))   # full-line comments carried history
    s, n = fill(s, fn)
    s = msub(s)
    if '\\TODO' in s:
        fail('\\TODO left in %s' % fn)
    if FINAL and 'WdProv' in s:
        fail('FINAL=1 but %s still uses a provisional macro' % fn)
    tot += n
    open(os.path.join('sections42', fn), 'w', encoding='utf-8').write(s)

# ---- main tex ---------------------------------------------------------------------------------------------------------
s = open(os.path.join(SRC, MAIN), encoding='utf-8').read()
s, n = fill(s, MAIN)
tot += n
lines = s.split('\n')
keep = [ln for ln in lines if not re.match(r'^\s*%', ln)]
s = '\n'.join(keep)
for r in PENDING_ROUNDS:
    s, c = re.subn(r'\\input\{numbers/survey_numbers_round%d\}\n' % r, '', s)
    if c != 1:
        fail('pending round %d: %d \\input lines' % (r, c))
# r42-P3 (round 4260, \Pq): further star-free fields -- none selected; macro file must be \input (macrosource)
_p3 = r'\input{numbers/survey_numbers_round4260}' + '\n'
if _p3 not in s:
    s = s.replace(r'\input{numbers/survey_numbers_round4270}' + '\n', _p3 + r'\input{numbers/survey_numbers_round4270}' + '\n', 1)
prov_in = r'\input{numbers/survey_numbers_round4279}' + '\n'
anchor = r'\input{numbers/survey_numbers_round4270}' + '\n'
if anchor not in s:
    fail('round 4270 \\input not found in the main tex')
if not FINAL:
    s = s.replace(anchor, anchor + prov_in)
PRE = r"""\newcommand{\GlennHumanChecks}{\textbf{[Authors: name any human checks performed, or delete this sentence]}}
\newcommand{\GlennDOI}{\textbf{[Authors: data-deposit DOI to be reserved]}}
\newcommand{\GlennDeyAffil}{\textbf{[Authors: affiliation of R.~Dey]}}
"""
s = s.replace('\\begin{document}', PRE + '\\begin{document}', 1)
if s.count('\\begin{document}') != 1:
    fail('main tex: \\begin{document} count')
open(MAIN, 'w', encoding='utf-8').write(s)
print('i42_install: %d slots filled; sections42/ + %s written (FINAL=%d, pending rounds %s)'
      % (tot, MAIN, FINAL, PENDING_ROUNDS))
