#!/usr/bin/env python3
"""fig4_v58.py -- Fig. 4 of v4.58 (figures/recovery_curve_v58.pdf), run at the chain root.  Fig. 4 at the LIMIT threshold T = 6. Same construction as the chain's fig_n3_r38.py (pooled
fraction per power rung over the visibility-injected windows, linear interpolation, 16-84 per cent window spread, each window's
own recovery at the pooled 90 per cent power), but a carrier counts only if its track reaches T >= 6 (the record's 'trig' is
exactly snr >= 5). Writes figures/recovery_curve_v58.pdf and fig4_v58.json; the numbers must equal the limit
analysis' own fig4_L.json (checked)."""
import json, os, sys
import numpy as np
CH = os.getcwd()
OUT = os.path.join(CH, 'figures')
sys.path.insert(0, CH)
import matplotlib; matplotlib.use('Agg')
import figs_r38 as F                              # style + colours only (F.save is NOT used: it writes into the chain)
import matplotlib.pyplot as plt
R = json.load(open(os.path.join(CH, 'inject_trials_r30.json')))
CV = json.load(open(os.path.join(CH, 'r42inputs', 'S1', 'cvis_s1.json')))
EXC_EB = {k.split('|')[1] for k in CV['excluded_use']}
TH = float(os.environ.get('L48_T', '6'))
by = {}
for w in R['windows']:
    for t in w['trials']:
        if t['amp'] == R['positive_control_amp']:
            continue
        by.setdefault(w['tag'], []).append((float(t['amp']), float(t['snr']) >= TH))
AMPS = sorted({a for v in by.values() for a, _ in v}); WINS = sorted(by)
STAR = [w for w in WINS if w.rsplit('_spw', 1)[0] not in EXC_EB]
def curve(ws): return np.array([np.mean([h for w in ws for a, h in by[w] if a == x]) for x in AMPS])
def cross(fr, want):
    prev = None
    for a, f in zip(AMPS, fr):
        if f >= want:
            if prev is None: return a
            pa, pf = prev
            return pa + (want - pf) * (a - pa) / (f - pf) if f > pf else a
        prev = (a, f)
    return None
C = curve(WINS); KAP = cross(C, 0.9); CS = curve(STAR); KS = cross(CS, 0.9)
X = np.array(AMPS) / KAP
at = lambda x: float(np.interp(x * KAP, AMPS, C))
r05, r15 = at(0.5), at(1.5); x50 = cross(C, 0.5) / KAP
PW = np.array([float(np.interp(KAP, AMPS, curve([w]))) for w in WINS])
PER = np.array([curve([w]) for w in WINS]); lo, hi = np.percentile(PER, 16, axis=0), np.percentile(PER, 84, axis=0)
C5 = np.array([np.mean([t['snr'] >= 5 for w in R['windows'] for t in w['trials'] if t['amp'] == x]) for x in AMPS])
out = dict(threshold=TH, n_windows=len(WINS), n_windows_at_star=len(STAR), n_excluded=len(WINS) - len(STAR),
           n_trials=int(sum(len(v) for v in by.values())), p90_pooled=KAP, p90_at_star=KS, p90_pooled_T5=cross(C5, 0.9),
           p90_T5_record=R['reference']['p90'], rec_half=r05, rec_onehalf=r15, x50=x50, win_lo=float(PW.min()), win_hi=float(PW.max()),
           cvis_at_star_loc6_vis_p90=CV['at_star']['vis_p90_loc6'], cvis_all_loc6_vis_p90=CV['all']['vis_p90_loc6'])
assert abs(out['p90_pooled_T5'] - R['reference']['p90']) < 1e-6, 'T=5 construction must reproduce the record class factor'
json.dump(out, open(os.path.join(CH, 'fig4_v58.json'), 'w'), indent=1)
_ref = os.path.join(CH, 'r58inputs', 'R58', 'results', 'L', 'fig4_L.json')
for _r_ in (54, 53, 52, 51, 50, 49, 48):   # r58-L has not delivered a Fig. 4 record: compare with the newest earlier L one (r54, r53, r52, r51, r50, r49, else r48)
    if not os.path.exists(_ref):
        _ref = os.path.join(CH, 'r%dinputs' % _r_, 'R%d' % _r_, 'results', 'L', 'fig4_L.json')
if os.path.exists(_ref):
    _r = json.load(open(_ref))
    _bad = [k for k in out if k in _r and (abs(float(out[k]) - float(_r[k])) > 1e-9 * max(1.0, abs(float(_r[k]))) if isinstance(out[k], (int, float)) and out[k] is not None and _r[k] is not None else out[k] != _r[k])]
    if _bad:
        raise SystemExit('fig4_v58: differs from the limit analysis fig4_L.json in %s' % _bad)
    print('fig4_v58: numbers = fig4_L.json (%d keys)' % len(out))
F.style()
fig, ax = plt.subplots(figsize=(3.4, 2.5))
ax.fill_between(X, lo, hi, color=F.BLUE, alpha=0.16, lw=0, label='window to window (16th–84th pct.)')
ax.plot(X, C, color=F.BLUE, lw=1.3, marker='o', ms=2.6, label='pooled over %d windows' % len(WINS))
ax.plot([1, 1], [PW.min(), PW.max()], color=F.BLACK, lw=2.2, solid_capstyle='butt', zorder=5, label="each window's own recovery at the pooled power")
MK = [(0.5, r05, '%.0f%%' % (100 * r05)), (x50, 0.5, '50%'), (1.0, 0.9, '90%'), (1.5, r15, '%.0f%%' % (100 * r15))]
for (xx, yy, lab), (dx, dy, ha) in zip(MK, [(0.0, 0.10, 'center'), (-0.06, 0.0, 'right'), (0.07, -0.04, 'left'), (0.0, -0.11, 'center')]):
    ax.plot([xx], [yy], marker='o', ms=4.5, mfc='white', mec=F.ACCENT, mew=1.0, zorder=6)
    ax.annotate('%s at %.2g' % (lab, xx), (xx, yy), xytext=(xx + dx, yy + dy), fontsize=6.8, ha=ha, va='center', color=F.ACCENT)
ax.axhline(0.9, color=F.LGREY, lw=0.6, ls='--', zorder=1); ax.axvline(1.0, color=F.LGREY, lw=0.6, ls='--', zorder=1)
ax.set_xlim(0.2, 2.05); ax.set_ylim(-0.03, 1.06)
ax.set_xlabel('injected power / pooled 90 per cent power')
ax.set_ylabel('fraction of injected carriers reaching $T = %g$' % TH)
ax.legend(loc='lower right', fontsize=6.8, handlelength=1.4, borderpad=0.35)
fig.savefig(os.path.join(OUT, 'recovery_curve_v58.pdf'), bbox_inches='tight')
