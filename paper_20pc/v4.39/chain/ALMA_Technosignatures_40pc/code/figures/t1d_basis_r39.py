#!/usr/bin/env python3
r"""r39-T1d: THE D-SIGN WINDOW BASIS for every T1 generator (imported; writes nothing).

Reads, at import, the files T7 maintains (so the T1 numbers follow them when they change):
  r39inputs_T7/dsign_windows_for_chance.csv  one row per catalogue window: dsign_basis, included, reext
  r39inputs_T7/dsign_crossings.csv           the 51 crossings of the record with their D-SIGN basis
  r39inputs_T7/reext_windows.csv             re-extracted windows: the new maximum T and any new crossing
THE RULE (coordinator D-SIGN 17:05Z, T7 FIX-2): a window enters the chance comparison, on BOTH sides, if its extracted
spectrum is the star's: 'as published' (response R >= 0.9) or 're-extracted' at the true position.  Windows whose limit
is divided by the response (0.5 <= R < 0.9) are kept for limits but their crossings are not the star's, so they leave
the comparison on both sides (mode 'a', adopted); mode 'b' (env T1D_MODE=b) keeps them on both sides with their record
crossings counted, as a variant.  'excluded (response < 0.5)' windows leave everything.
Re-extracted windows: the record's control positions stay (they sample the same window's noise -- coordinator ruling
on T2, 19:15Z), the star side is the re-extraction: no unattributed cell; HIP 10679's one new event is an attributed
CO(2-1) crossing; no weaker cell.
"""
import csv
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
CHAIN = os.environ.get('T1_CHAIN', HERE)
MODE = os.environ.get('T1D_MODE', 'a')
assert MODE in ('a', 'b')
WIN_FILE = os.path.join(CHAIN, 'r39inputs_T7', 'dsign_windows_for_chance.csv')
CROSS_FILE = os.path.join(CHAIN, 'r39inputs_T7', 'dsign_crossings.csv')
REEXT_FILE = os.path.join(CHAIN, 'r39inputs_T7', 'reext_windows.csv')

PUB, LR, REEXT, EXCL = 'as published', 'limit divided by response', 're-extracted', 'excluded (response < 0.5)'
USE = {PUB, REEXT} if MODE == 'a' else {PUB, REEXT, LR}


def canon(s):
    return re.sub(r'[^a-z0-9]', '', (s or '').lower())


def wk(eb, a, b):
    a, b = float(a), float(b)
    return (eb, round(min(a, b), 3), round(max(a, b), 3))


ROWS = list(csv.DictReader(open(WIN_FILE)))
_BY = {}
for r in ROWS:
    _BY.setdefault(wk(r['eb'], r['nu_lo_GHz'], r['nu_hi_GHz']), []).append(r)
assert all(r['dsign_basis'] in (PUB, LR, REEXT, EXCL) for r in ROWS), 'unknown basis'
assert all((r['included'] == 'True') == (r['dsign_basis'] != EXCL) for r in ROWS), 'included flag vs basis'


def row(eb, lo, hi, star=None):
    c = _BY.get(wk(eb, lo, hi), [])
    if len(c) > 1 and star is not None:
        c2 = [r for r in c if canon(r['star']) == canon(star) or canon(r['system']) == canon(star)]
        if not c2:      # alias spellings: fall back to the first token match
            c2 = [r for r in c if canon(star)[:6] and canon(r['star']).startswith(canon(star)[:6])]
        c = c2 or c
    if len(c) > 1:
        bases = {r['dsign_basis'] for r in c}
        assert len(bases) == 1, ('ambiguous window', eb, lo, hi, star, bases)
    return c[0] if c else None


def basis(eb, lo, hi, star=None):
    r = row(eb, lo, hi, star)
    assert r is not None, ('window not in the D-SIGN list', eb, lo, hi, star)
    return r['dsign_basis']


def use(eb, lo, hi, star=None):
    return basis(eb, lo, hi, star) in USE


def reext(eb, lo, hi, star=None):
    return basis(eb, lo, hi, star) == REEXT


REEXT_ROWS = list(csv.DictReader(open(REEXT_FILE)))
CROSS = list(csv.DictReader(open(CROSS_FILE)))


def reext_new_unattributed():
    """unattributed crossings found by the re-extractions (none so far; asserted by the callers)."""
    return sum(int(r['n_new_crossings']) - int(r['n_new_attributed']) for r in REEXT_ROWS)


def reext_tmax(eb, lo):
    """new maximum T of a re-extracted window (matched by block and lower edge within 2 MHz), or None."""
    for r in REEXT_ROWS:
        if r['eb'] == eb and abs(float(r['nu_lo_GHz']) - float(lo)) < 0.002:
            return float(r['T_max_new'])
    return None


def describe():
    import collections
    return dict(mode=MODE, use=sorted(USE), windows=dict(collections.Counter(r['dsign_basis'] for r in ROWS)))


# ---------------------------------------------------------------- the deposited resampling on a window subset
def subset_tables(RS, keep, n_obs, tl_only=None):
    """The three tables chance_expectation.Reading reads, for the windows of the resampling record RS for which
    keep(window) is true: blocks and windows renumbered in their original order, the attributed-share counts per block
    rebuilt from the kept measured windows (in the record's block order), the global exceedance counts summed over the
    kept windows, the telluric-only count `tl_only` (or scaled from the record), n_observed = n_obs,
    n_reference_windows = the kept windows.  The prior strength is re-estimated (not read).  With keep = all it rebuilds
    the record's tables (asserted by the callers through the bit-identical resampling)."""
    W = [w for w in RS['windows'] if keep(w)]
    ob = sorted({w['block_order'] for w in W})
    bmap = {b: i for i, b in enumerate(ob)}
    cnt = {}
    rows = []
    for w in sorted(W, key=lambda x: (x['block_order'], x['window_order'])):
        j = bmap[w['block_order']]
        k = cnt.get(j, 0)
        cnt[j] = k + 1
        s_ = lambda v: '' if v is None else v  # noqa: E731
        rows.append(dict(field_reading='whole_beam', block_order=j, window_order=k, n_ctrl=w['n_ctrl'],
                         n_ctrl_trig=w['n_ctrl_trig'], attribution=w['attribution'],
                         grid_mask_share=w['grid_mask_share'], n_exc_recorded=s_(w['n_exc_recorded']),
                         n_exc_in_mask=s_(w['n_exc_in_mask'])))
    meas = [w for w in W if w['attribution'] == 'measured']
    agg = {}
    for w in meas:
        a = agg.setdefault(w['eb'], [0, 0])
        a[0] += int(w['n_exc_in_mask'])
        a[1] += int(w['n_exc_recorded'])
    blocks = []
    for b in sorted(RS['attr_blocks'], key=lambda x: x['attr_order']):
        if b['eb'] in agg and agg[b['eb']][1] > 0:
            blocks.append(dict(field_reading='whole_beam', attr_order=len(blocks), eb=b['eb'],
                               n_exc_in_mask=agg[b['eb']][0], n_exc_recorded=agg[b['eb']][1]))
    extra = {e for e, a in agg.items() if a[1] > 0} - {b['eb'] for b in RS['attr_blocks']}
    assert not extra, ('measured exceedances in a block the record has no share row for', extra)
    rec = sum(int(w['n_exc_recorded']) for w in meas)
    inm = sum(int(w['n_exc_in_mask']) for w in meas)
    surv = rec - inm
    if tl_only is None:
        tl_only = int(round(surv * RS['n_exc_telluric_only'] / float(RS['n_exc_survive_mask'])))
    par = [('seed', RS['seed']), ('n_realisations', RS['n_realisations']), ('n_batches', RS['n_batches']),
           ('n_boot', RS['n_boot']), ('n_observed', n_obs), ('n_reference_windows', len(W)),
           ('scale', RS['scale']), ('alpha', RS['alpha']), ('coverage_pct', RS['coverage_pct']),
           ('n_exc_recorded', rec), ('n_exc_in_mask', inm), ('n_exc_survive_mask', surv),
           ('n_exc_telluric_only', tl_only), ('n_holdout_blocks', RS['n_holdout_blocks']),
           ('transfer_band_lo', RS['transfer_band'][0]), ('transfer_band_hi', RS['transfer_band'][1]),
           ('near_n_star_events', RS['near_n_star_events']), ('near_n_windows', RS['near_n_windows']),
           ('near_n_control_events', RS['near_n_control_events']),
           ('near_n_control_positions', RS['near_n_control_positions']), ('max_ext_chunks', RS['max_ext_chunks']),
           ('a_share_estimator', RS['a_estimator'])]
    if len(W) == len(RS['windows']):
        par.append(('shrink_prior_strength', RS['shrink_prior_strength']))
    tab = {'chance_resampling_windows.csv': rows, 'chance_resampling_blocks.csv': blocks,
           'chance_resampling_parameters.csv': [dict(field_reading='whole_beam', parameter=k, value=v) for k, v in par]}
    return tab, W, None


def subset_reading(CE, RS, keep, n_obs, tl_only=None):
    tab, W, _ = subset_tables(RS, keep, n_obs, tl_only)
    old = CE.read
    CE.read = lambda path: tab[os.path.basename(path)]
    try:
        rd = CE.Reading('-', 'whole_beam').run()
    finally:
        CE.read = old
    ob = sorted({w['block_order'] for w in W})
    blk_eb = [next(w['eb'] for w in W if w['block_order'] == b) for b in ob]
    assert len(blk_eb) == rd.NB
    return rd, W, blk_eb
