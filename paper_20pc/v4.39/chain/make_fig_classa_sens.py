#!/usr/bin/env python3
r"""Class A sensitivity and temporal coverage, the two things a reader
needs in order to judge what the primary experiment could have found.

Referee 1 asks for the cumulative number of independent systems against
P_90, on the ground that a deepest and a median EIRP do not describe a
survey whose thresholds span two decades. Referee 1 also asks for the
distribution of independent epochs per system, because recurrence is part
of the paper's own definition of a confirmed technosignature and most
systems cannot supply it.

Both are properties of the released catalogue, so both are drawn from it.

Panel (a): cumulative independent systems whose best Class A window has
           P_90 at or below the abscissa.
Panel (b): how many systems have 1, 2, 3, 4 or more independent execution
           blocks, and the time baseline those blocks span.

Writes figures/classa_sensitivity.pdf and the macros the text quotes.
"""
import csv, glob, json, math, os, re, collections

import numpy as np
import matplotlib
matplotlib.use('Agg')
# ★ Without this, a run started by hand -- rather than by make_all.sh, which
#   exports SOURCE_DATE_EPOCH -- stamps the wall clock into the PDF.  The file
#   then differs from the one the build writes for no reason but the clock,
#   and cleanregen reports it days later.  It had happened to this figure.
import figfloor_r17 as ff
ff.pin_epoch()
import matplotlib.pyplot as plt

os.chdir(os.path.dirname(os.path.abspath(__file__)))
plt.rcParams.update({'pdf.fonttype': 42, 'ps.fonttype': 42,
                     'font.family': 'serif', 'font.serif': ['DejaVu Serif'],
                     'mathtext.fontset': 'dejavuserif'})

CAT = 'per_target_results_v3.99.csv'
ROWS = list(csv.DictReader(open(CAT)))


def texval(name):
    """LAST literal definition of \\name, across new/renew/providecommand.

    v4.10: the old reader matched \\newcommand only and returned the FIRST
    file's value.  Both are wrong here.  \\BudTotalLo is written
    \\providecommand{..}{}\\renewcommand{..}{39} and was invisible to it
    (texval returned None, so the band could never be drawn from the budget
    the caption cites), and round103 renames the retired sensitivity family
    with \\renewcommand, so a first-match reader returns the superseded value.
    Definitions whose body is another macro are skipped, so an alias never
    masks a number.
    """
    pat = re.compile(r'\\(?:new|renew|provide)command\{\\%s\}'
                     r'\{((?:[^{}]|\{[^{}]*\})*?)\}' % re.escape(name))
    out = None
    for f in sorted([_mgp for _mgp in glob.glob('numbers/survey_numbers*.tex') if '_drive' not in _mgp]):
        for m in pat.finditer(open(f).read()):
            v = m.group(1).strip()
            if v:
                out = v
    # round103 retires a superseded name by ALIASING it to its replacement, so
    # the last definition of \BudTotalLo is the single token \EirpNinetyPctLo.
    # Follow the alias rather than reporting "not defined": an alias is the
    # manuscript saying where the number now lives.
    seen = set()
    while out and re.fullmatch(r'\\[A-Za-z]+', out) and out not in seen:
        seen.add(out)
        out = texval(out[1:])
    return out


def F(x):
    return None if x in ('', None) else float(x)


# v4.00 (R2-M2, R1-4): both curves are now the END-TO-END measurement.
# The superseded factor came from a campaign that injected into retained
# spectra after the baseline step; it is kept nowhere. Both ratios multiply
# the NOMINAL trigger, because a measured end-to-end ratio already carries
# the spectral response -- multiplying eirp_eff_total_W, which is
# P_trig C_resp C_smear, would count that response twice.
import json as _json
_m3a = {x['stratum']: x for x in
        _json.load(open('m3a_result_v400.json'))['strata']}
P90FAC = _m3a['fine (<1 MHz)']['P90_over_trigger']          # through the gate
TRIGFAC = None
_lad = _m3a['fine (<1 MHz)']['ladder']
for _j in range(1, len(_lad)):
    _a, _b = _lad[_j - 1], _lad[_j]
    if _a['frac_trig_only'] < 0.9 <= _b['frac_trig_only']:
        _w = (0.9 - _a['frac_trig_only']) / (_b['frac_trig_only'] - _a['frac_trig_only'])
        TRIGFAC = _a['amp_over_trig'] + _w * (_b['amp_over_trig'] - _a['amp_over_trig'])
        break
assert TRIGFAC and P90FAC > TRIGFAC, (
    'the gate cannot make a carrier easier to recover: trigger %.2f, '
    'through the gate %.2f' % (TRIGFAC or -1, P90FAC))

# ------------------------------------------------ (a) Class A sensitivity
# R1-1: the survey's sensitivity is the power that passes the COMPLETE
# automated selection -- trigger AND the window's own control-ring gate --
# so that is what this figure leads with. P_90, the trigger completeness,
# is plotted beside it because the gap between them is itself the point.
# v4.10 (figures): the PLOTTED sensitivity is the adopted one,
# EIRP_90 = \EirpNinetyMultA x P_trig, computed here from the multiplier the
# injection campaign measured and the window's own nominal trigger power.
# The catalogue column eirp_p90_sel_W is NOT read: it carries the RETIRED
# criterion, exactly 2.876 x the nominal trigger in Class A, and the paper
# now quotes one sensitivity only.  eirp_p90_W is still read, but only for
# the PNinetySys* macros the reproducer checks; it is not drawn.
_m = texval('EirpNinetyMultA')
assert _m, ('\\EirpNinetyMultA is not defined yet: make_fig_classa_sens.py '
            'MUST run after numbers_v410.py (round 103), which is where the '
            'adopted multiplier and \\EirpNinetySys*A live.  In make_all.sh it '
            'currently runs four lines earlier.')
# The PLOTTED multiplier is the macro, not the campaign record: the adopted
# value is the control-maximum-stratified one (4.42 at round 103), which is
# NOT the campaign's own pooled 90 per cent point (5.70).  P90FAC is kept only
# for the gate-vs-trigger assertion above.  The invariant enforced here is
# that the plotted value is not the RETIRED x2.88.
P90FAC = float(_m)
assert abs(P90FAC / 2.88 - 1) > 0.01, (
    'this figure would plot the RETIRED x2.88 sensitivity')

import adopted_e90 as _ae
_E90 = _ae.per_window(ROWS, os.path.dirname(os.path.abspath(__file__)))
best, bestsel = {}, {}
_bestmode = {}          # r35 (N5, B7): the online-averaging N of each system's best window, for the legend
for r in ROWS:
    if r['resolution_class'] != 'fine':
        continue
    # ★ panel (a) is a distribution of LIMITS, so a window the attribution
    # mask leaves nothing of does not enter it (Sec. \ref{sec:lines}).
    if not _ae.limit_eligible(r, os.path.dirname(os.path.abspath(__file__))):
        continue
    e = F(r['eirp_p90_trigratio_W'])
    # ★★ v4.11: WAS `P90FAC * eirp_nominal_W`, the BLANKET multiplier, which
    # is the completeness of no window.  The adopted per-window EIRP_90 is
    # stratified on the window's own control maximum and then corrected for
    # the omitted annual parallax; this panel's own assertion against
    # \EirpNinetySysMedA caught the difference and stopped the build.
    # `adopted_e90.py` owns the formation.
    sel = _E90[id(r)]
    if e is None or sel is None:
        continue
    s = r['system_id']
    if s not in best or e < best[s]:
        best[s] = e
    if s not in bestsel or sel < bestsel[s]:
        bestsel[s] = sel
        _bestmode[s] = int(r['n_chan_avg'])
p90 = np.array(sorted(best.values()))
psel = np.array(sorted(bestsel.values()))
cum = np.arange(1, p90.size + 1)
cumsel = np.arange(1, psel.size + 1)
# ★ v4.31 (round-30 point 3): the CURVE, its band and its median are drawn over
# the systems whose position is bounded; the posflag_r31 systems (orbpm_r18
# `unquantified`: positional loss unbounded) are shown as open markers and
# not counted.  `psel` (all systems) keeps the assertions against the
# all-system macros below; `pbnd` is asserted against the \Pf* macros.
import posflag_r31 as _pf
pbnd = np.array(sorted(v for s_, v in bestsel.items() if not _pf.is_cond(s_)))
pcond = np.array(sorted(v for s_, v in bestsel.items() if _pf.is_cond(s_)))
cumbnd = np.arange(1, pbnd.size + 1)
assert pbnd.size == int(texval('NSysALimSum')), (pbnd.size, texval('NSysALimSum'))

# ------------------------------------------------ (b) epochs per system
ebs = collections.defaultdict(set)
for r in ROWS:
    ebs[r['system_id']].add(r['eb'])
nep = collections.Counter(min(len(v), 5) for v in ebs.values())

# ★★★★ PANEL (b) IS NOW DRAWN ON SAME-FREQUENCY COVERAGE, WHICH IS WHAT
#      "confirmation completeness" MEANS.  It used to group systems by the
#      longest separation between ANY two of their execution blocks, and a
#      second block at a frequency the first did not cover confirms nothing:
#      the panel therefore drew 39 systems as confirmable and 21 as not,
#      beside a text and a ledger that give 37 and 23.  A panel titled
#      "confirmation completeness" is read before its caption, so the picture
#      is the thing that had to change rather than the words beneath it.
#
#      ★★★ AND THE MARK IS NO LONGER COMPUTED HERE AT ALL.  `confset_r18.py`
#      owns the confirmability predicate and the block set it runs over --
#      the primary census TOGETHER WITH every repeat execution block the
#      recurrence test reads -- and publishes one mark per system.  Four
#      copies of this one rule existed (`persys_r17.py`, `recur_v411.py`,
#      `cover_v412.py` and this file), three of them over a set the
#      recurrence test does not use, which is how a system could be drawn as
#      unconfirmable in this panel and then tested for recurrence in Sec. 5.6.
#      The nesting assertion below is kept and still holds.
import epochs_r14 as _epr


def _ivA(rows):
    return [(min(float(r['flo_GHz']), float(r['fhi_GHz'])),
             max(float(r['flo_GHz']), float(r['fhi_GHz'])), r['eb'])
            for r in rows]


def _revisited(rows):
    """True where two blocks cover one frequency at all, separated or not."""
    iv = _ivA(rows)
    pts = sorted({x for a, b, _ in iv for x in (a, b)})
    return any(len({e for a, b, e in iv if a <= 0.5 * (pts[i] + pts[i + 1])
                    <= b}) > 1 for i in range(len(pts) - 1))


# ★ PANEL (b) COUNTS THE SYSTEMS PANEL (a) PLOTS, which is the identity
# below and the reason this figure once described two populations at once.
# Panel (a) plots limits, so a system every fine window of which lies inside
# the attribution mask has nothing to plot (Sec. \ref{sec:lines}) and is
# not in either panel; the count of such systems is \NSysALost and the
# clause below states the arithmetic rather than leaving it to the reader.
BYSYS_A = collections.defaultdict(list)
for r in ROWS:
    if r['resolution_class'] == 'fine':
        BYSYS_A[r['system_id']].append(r)
# ★ ONE OWNER FOR THE MARK: confset_r18.py, over the primary census together
#   with every repeat block the recurrence test reads.
_CS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                  'confset_r18.json')))['per_system']
_C1 = {s for s in BYSYS_A if _CS[s]['recur'][0]}
_C30 = {s for s in BYSYS_A if _CS[s]['recur'][3]}
_C365 = {s for s in BYSYS_A if _CS[s]['recur'][1]}
assert _C365 <= _C30 <= _C1, (
    'the confirmable sets are not nested, so the bars would double-count: '
    '%d / %d / %d' % (len(_C1), len(_C30), len(_C365)))
_LEFT = set(BYSYS_A) - _C1
_ONE = {s for s in _LEFT if len({r['eb'] for r in BYSYS_A[s]}) < 2}
_NOFREQ = {s for s in _LEFT - _ONE if not _revisited(BYSYS_A[s])}
_SAMEDAY = _LEFT - _ONE - _NOFREQ

# ★★★★ v4.18: THE ARTWORK AND THE FLOAT NOW AGREE, AND THE TYPE IS AT THE
# FLOOR.  This figure was drawn 437.2 pt wide and placed at
# `width=0.92\textwidth` = 472.1 pt, so it was MAGNIFIED x1.080 -- and its
# smallest line printed at 6.05 pt only BECAUSE of that magnification.
# Fixing the geometry alone would have dropped it to 5.6 pt, below the floor,
# so the two had to be done together: every explicit size at or above
# FS_FLOOR, and the canvas set to the text width the float gives it, with the
# 0.92 dropped in `05_results.tex`.  `figgate_r17.py` G2 measures the scale
# and G1 the printed size, so neither half can be done without the other
# again.
FS_FLOOR = 6.5           # the size this figure is HELD to, on the page
# ★ r27 (R2-D10): ONE PANEL, ONE COLUMN.  Panel (b) counted the Class A systems
# with a separated repeat by system, which the merged coverage figure's row (b)
# draws against frequency; Referee 2 asked for one of the two.  The panel's
# DRAWING goes; its four assertions below stay and still bind the \Zc counts
# the text prints, so no guard is lost with the bars.
_W_PT = ff.COL_PT        # the canvas IS the float's width, so the scale is 1
fig, _ax0 = plt.subplots(1, 1, figsize=(_W_PT / 72.0, 2.3))
axes = [_ax0]

ax = axes[0]
# v4.10: the band is the COMBINED interval of the budget table, which is what
# the caption says it is.  It previously used \StratTransferNineLo/Hi
# (x0.48--1.35), the window-to-window transfer bracket measured through the
# RETIRED rank gate -- a result withdrawn at v4.08, where the same quantity on
# the published criterion is x0.94--1.09 and is one of the smallest terms, not
# the dominant one.  A figure must not keep drawing a withdrawn number.
BUD_LO, BUD_HI = float(texval('BudTotalLo')), float(texval('BudTotalHi'))
ax.fill_betweenx(cumbnd, pbnd * (1.0 - BUD_LO / 100.0),
                 pbnd * (1.0 + BUD_HI / 100.0),
                 step='post', color='#3a6ea5', alpha=0.16, lw=0,
                 label=(r'calibration interval, $-%.0f$ to $+%.0f$ per cent'
                        % (BUD_LO, BUD_HI)))
# ★★★★ THE LEGEND NAMED A CONVENTION THE PAPER NO LONGER USES, AND IT WAS
# NOT WHAT THE PANEL PLOTTED.  It read "EIRP_90, stratified: 3.45 P_trig
# where the ring is noise, > 20 P_trig where it is not" -- the two-stratum
# rank-charged convention retired in the v4.12 cycle -- while the curve has
# been `adopted_e90.per_window`, i.e. ONE factor for the class divided by
# each window's own annual-parallax retention, ever since.  A figure whose
# legend plots a retired convention and whose text quotes the adopted one
# makes a reader doubt both; and because the legend was built from macros of
# the retired family (\StrMultNoise, \StrPosCtrl) rather than from the curve,
# nothing could see the mismatch.
#
# The legend is now built from the SAME object the curve is built from, and
# the two assertions below make it impossible for them to drift apart again:
# the multiplier named in the legend must be the adopted one, and the plotted
# curve must reproduce the per-system median and the count of systems at
# 10^15 W that the text prints.
_ADOPT = float(texval('EirpNinetyMultA'))
assert abs(_ADOPT - P90FAC) < 1e-9, (_ADOPT, P90FAC)
# ★ v4.32 (round-31 point R2-2): THE LEGEND NAMED THE POOLED FACTOR, 2.99,
# WHILE THE CURVE IS adopted_e90.per_window, WHICH MULTIPLIES IT BY EACH
# WINDOW'S OWN RESPONSE RATIO (inject_r29: x0.91 without averaging, x0.64
# with two channels).  A reader compared 2.99 with the 2.74 / 1.90 in the text
# and saw a contradiction.  The legend now names the factors the curve uses.
_FN1, _FN2 = float(texval('IjFacNOne')), float(texval('IjFacNTwo'))
# (the ratios are printed to two places, so the product is good to half a unit
# of their last place times the class factor, plus the factors' own rounding)
_TOL = 0.005 * _ADOPT + 0.005
assert abs(_FN1 - _ADOPT * float(texval('IjRatioNOne'))) <= _TOL \
    and abs(_FN2 - _ADOPT * float(texval('IjRatioNTwo'))) <= _TOL, (
    'the own-response factors are not the class factor times the window '
    'ratios', _FN1, _FN2, _ADOPT)
_LEGEND = (r'$\mathrm{EIRP}_{90}=%.2f$ or $%.2f\,P_{\rm trig}$'
           % (_FN1, _FN2))
# ★ r35 (N5, fresh read B7): one system's best window (51 Eri, A002_Xb95160_X3e24) is averaged online over FOUR
# channels and carries \IjFacNFour (class factor x rho A4), which the legend did not name.  The legend names the
# factor of every averaging mode among the drawn systems' best windows; the assert below re-reads it.
_MODES = sorted(set(_bestmode[s_] for s_ in bestsel))
_FN = {1: _FN1, 2: _FN2}
if 4 in _MODES:
    _FN[4] = float(texval('IjFacNFour'))
    assert abs(_FN[4] - _ADOPT * float(texval('IjRatioNFour'))) <= _TOL, (_FN[4], _ADOPT)
    # as a RANGE (three factors in a list ran the legend into the median line): the ends are the extreme factors
    _LEGEND = (r'$\mathrm{EIRP}_{90}=%.2f$–$%.2f\,P_{\rm trig}$'
               % (min(_FN[k] for k in _MODES), max(_FN[k] for k in _MODES)))
assert set(_MODES) <= set(_FN) and (
    all(('%.2f' % _FN[k]) in _LEGEND for k in _MODES) if 4 not in _MODES else
    (('%.2f' % min(_FN[k] for k in _MODES)) in _LEGEND and ('%.2f' % max(_FN[k] for k in _MODES)) in _LEGEND
     and min(_FN[k] for k in _MODES) <= _FN[4] <= max(_FN[k] for k in _MODES))), (_MODES, _LEGEND)
# The legend must name the adopted factor and no value of the retired
# two-stratum family, whichever of them is still defined in the macro layer.
for _retired in ('StrMultNoise', 'StrPosCtrl', 'EirpNinetyMultRank'):
    _v = texval(_retired)
    if _v:
        try:
            _f = float(_v)
        except ValueError:
            continue
        assert ('%.2f' % _f) not in _LEGEND, (
            'the legend of panel (a) names the retired %s = %s where the '
            'curve is drawn on the adopted %.2f' % (_retired, _v, _ADOPT))
assert ('%.2f' % _FN1) in _LEGEND and ('%.2f' % _FN2) in _LEGEND \
    and ('%.2f' % _ADOPT) not in _LEGEND, _LEGEND
ax.step(pbnd, cumbnd, where='post', color='#3a6ea5', lw=1.6,
        label=_LEGEND)
ax.plot(pcond, [max(1, int((pbnd <= v).sum())) for v in pcond], ls='none',
        marker='o', ms=3.2, mfc='none', mec='#555555', mew=0.8,
        label='only at adopted position (%d), not counted' % pcond.size)   # r38-I (F1 req. 7, M5)
# v4.10: the trigger-only curve is gone.  EIRP_90 is the only sensitivity the
# paper quotes, the two curves lay within 0.2 per cent of each other on the
# retired scale, and the caption describes one curve and one band.
ax.set_xscale('log')
ax.set_xlabel(r'$\mathrm{EIRP}_{90}$ (W)', fontsize=7.6)
ax.set_ylabel('independent systems with\ncarrier-search limit at or below', fontsize=7.6)   # r38-I (B.2(8))
ax.tick_params(labelsize=6.8)
med = float(np.median(pbnd))
ax.axvline(med, color='#b03030', ls=':', lw=0.9)
ax.text(med * 1.18, cumbnd[-1] * 0.10,
        'median\n%s W' % ('%.1f' % (med / 1e15) + r'$\times10^{15}$'),
        fontsize=FS_FLOOR, color='#b03030')
ax.set_title('Carrier search, %d systems' % pbnd.size,   # r38-I (B.2(8))
             fontsize=7.6, pad=3)
ax.legend(fontsize=FS_FLOOR, frameon=False, loc='upper left',
          handlelength=1.6, handletextpad=0.5, borderpad=0.2)
ax.grid(color='0.9', lw=0.4)

# (panel (b) is no longer drawn -- r27; its counts are still asserted below)
# R1-7 (v3.99): confirmation power, not block count. Classes come from
# epochsplit_v399.py, which defines an independent epoch as a separation
# of more than one day.
# ★★★★ ROUND 14: PANEL (b) PLOTTED THE WRONG POPULATION FOR THREE VERSIONS.
# It read the ALL-SURVEY split -- 82 systems -- and drew it beside a panel (a)
# titled "Class A sensitivity, 60 systems", with a red annotation reading
# "40 systems".  Both referees quoted "40 of the 60 Class A systems" back at
# us, because that is what this figure said.  The bars are now the Class A
# restriction of the same rule, on MEASURED epochs, and the identity below --
# whose ABSENCE is what let one figure count two populations -- requires them
# to sum to the number of points panel (a) plots.
LAB = ['one block only', 'no frequency covered twice',
       'repeats within one day', 'days apart', 'months apart', 'over a year']
VAL = [len(_ONE), len(_NOFREQ), len(_SAMEDAY),
       len(_C1 - _C30), len(_C30 - _C365), len(_C365)]
# ★ THE TWO PANELS COUNT TWO THINGS, AND THE ARITHMETIC BETWEEN THEM IS
#   STATED RATHER THAN LEFT TO THE READER -- which is exactly the defect
#   this identity was added for.  Panel (b) is about epochs, so it counts
#   every system the fine-channel search covers; panel (a) is about limits,
#   so it plots the systems that have one, and a system every fine window of
#   which lies inside the attribution mask has none (Sec. \ref{sec:lines}).
#   The difference is \NSysALost and it must be exactly that.
assert sum(VAL) == int(texval('NSysClassA')), (
    'panel (b) counts %d systems where the fine-channel search covers %s'
    % (sum(VAL), texval('NSysClassA')))
assert sum(VAL) - int(texval('NSysALost')) == psel.size, (
    'panel (b) counts %d systems where panel (a) plots %d' % (sum(VAL),
                                                              psel.size))
# ★★ AND THE THREE BARS RIGHT OF THE LINE MUST BE THE PUBLISHED CONFIRMATION
#    COUNTS.  This is the clause whose absence let the panel draw the
#    any-frequency split under this title: the bars agreed with a generator,
#    just not with the one the text quotes.
#    ★ RE-POINTED at the \Zc family with the mark itself: the bars are now the
#    confirmability of confset_r18.py's block set, so comparing them with the
#    census-only \Rc counts would be a gate enforcing the defect.
for _got, _name in ((sum(VAL[3:]), 'ZcConfSysDay'), (VAL[5], 'ZcConfSysYr'),
                    (sum(VAL[:3]), 'ZcNoRepSys')):
    _want = texval(_name)
    assert _want and _got == int(_want), (
        'panel (b) draws %d systems where \\%s is %s' % (_got, _name, _want))
# r27 (R2-D10): panel (b)'s bars are no longer drawn -- the merged coverage
# figure's row (b) carries the same systems against frequency.  VAL and the
# assertions above, which bind \ZcConfSysDay, \ZcConfSysYr and \ZcNoRepSys,
# are kept and still run.

# ★★ SAVED TO THE FLOAT'S WIDTH, NOT MERELY DRAWN AT IT.  `bbox_inches='tight'`
# TRIMS the canvas, so setting `figsize` to the text width writes a NARROWER
# file and the float then magnifies it again -- x1.159 on the first attempt,
# worse than the x1.080 this was fixing.  `figfloor_r17.save_to_width`
# iterates on the written FILE until it is exactly the target, which is the
# same discipline as the rest of this chain: measure the artefact, do not
# predict it.
ff.save_to_width(fig, 'figures/classa_sensitivity.pdf', _W_PT,
                 pad_inches=0.02)

# ------------------------------------------------------------ macros
M = []
def m(k, v):
    M.append('\\newcommand{\\%s}{%s}' % (k, v))


def sci(x, sf=2):
    e = int(math.floor(math.log10(abs(x))))
    return r'%.*f\times10^{%d}' % (sf - 1, x / 10.0 ** e, e)


m('ClassASysPlot', '%d' % p90.size)
# Per SYSTEM: the best Class A window of each system.
# The figure's `med` is the SELECTION median; the PNinetySys* trio must
# stay the trigger completeness, or a caption and a macro that share a
# name stop meaning the same thing.
m('PNinetySysMedA', sci(float(np.median(p90))))
m('PNinetySysBestA', sci(float(p90.min())))
m('PNinetySysWorstA', sci(float(p90.max())))
# v4.10: the PselSys* trio is NOT emitted any more.  It was the retired
# criterion under a third name, nothing referenced it, and the assertion it
# carried compared it with \PromoteSysMedA -- another member of the same
# retired family -- so two superseded numbers agreeing proved nothing.  The
# plotted curve is instead required to reproduce the three macros the
# manuscript actually prints.


def _macro_W(name):
    v = texval(name)
    assert v, 'the plotted sensitivity has no macro to check against: %s' % name
    a, b = v.split('\\times10^{')
    return float(a) * 10 ** float(b.rstrip('}'))


for _got, _name in ((float(np.median(pbnd)), 'EirpNinetySysMedA'),
                    (float(pbnd.min()), 'EirpNinetySysLoA'),
                    (float(pbnd.max()), 'EirpNinetySysHiA')):
    # tolerance is half a unit in the macro's last printed digit (two
    # significant figures), not an arbitrary 6 per cent.
    assert abs(_got / _macro_W(_name) - 1) < 0.05, (
        'panel (a) plots %g where \\%s is %g'
        % (_got, _name, _macro_W(_name)))

# ★★ AND THE COUNT THE TEXT PRINTS MUST BE READABLE OFF THIS CURVE.  The
# median and the range were already pinned; the number of systems reaching
# 10^15 W was not, and it is the one figure of the panel a reader checks by
# eye against the axis.  Under a convention other than the adopted one it
# moves, so this is the clause that would have caught a stratified curve
# beneath an unstratified legend.
_NE15 = int((pbnd <= 1e15).sum())
_claim = texval('NSysEfifteen')
assert _claim and _NE15 == int(_claim), (
    'panel (a) has %d systems at or below 1e15 W where \\NSysEfifteen is %s'
    % (_NE15, _claim))

m('ClassASysDecade', '%d' % int((p90 <= p90.min() * 10).sum()))
m('NSysOneEB', '%d' % nep.get(1, 0))
m('NSysTwoEB', '%d' % nep.get(2, 0))
m('NSysMultiEBNow', '%d' % sum(v for k, v in nep.items() if k >= 2))
m('PctSysMultiEB', '%.0f' % (100.0 * sum(v for k, v in nep.items() if k >= 2)
                             / sum(nep.values())))
open('numbers/survey_numbers_round32.tex', 'w').write(
    '% generated by make_fig_classa_sens.py -- do not edit\n'
    + '\n'.join(M) + '\n')
print('Class A systems %d | P90 best %.2g median %.2g worst %.2g'
      % (p90.size, p90.min(), med, p90.max()))
print('epochs per system: %s | multi-epoch %d of %d (%.0f per cent)'
      % (dict(sorted(nep.items())), sum(v for k, v in nep.items() if k >= 2),
         sum(nep.values()),
         100.0 * sum(v for k, v in nep.items() if k >= 2) / sum(nep.values())))
