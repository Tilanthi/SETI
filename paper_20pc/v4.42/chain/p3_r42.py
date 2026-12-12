#!/usr/bin/env python3
"""r42-P3 generator (round 4260, prefix \\Pq): FREEZE_r42 section 5 / WP-B2 step 7 -- additional star-free 7 m fields.

Inputs (chain-relative):
  r42inputs/P3/obscore_p3_20261209.xml.meta.json  the ONE fresh ALMA obscore query (UTC, query text, rows, sha256)
  r42inputs/P3/p3_selected.meta.json              selection counts (p3_select.py; R1a criteria 1-3 + 6, 1 EB/MOUS,
                                                  <= 30 GB, rows 1-73 excluded, <= 200, ascending size)
  r42inputs/P3/p3_selected.csv                    the step-7 field list (may be empty)
  r42inputs/P3/p3_extra_fields.json               per-window pc_test.json-format rows of the processed step-7 fields
  r40inputs_R1/pc_test.json                       rows 1-73 (R1)
Outputs: numbers/survey_numbers_round4260.tex, p3_r42.json.
The near-centre / annulus rate ratio uses S2's arithmetic (pc_set/pc_ratio of s2_r42.py): blocks resampled with
replacement, 20,000 draws, seed 4260; windows with phase-centre continuum <= 20 mJy (R1a primary-sample rule).
DRIVE=k (env) breaks check k on purpose (each check must then fail)."""
import csv, hashlib, json, os, sys
import numpy as np

DRIVE = int(os.environ.get('DRIVE', '0'))
IN = 'r42inputs/P3/'
SEED, NPC = 4260, 20000
BANDS = ('n_45', 'n_ge5', 'n_ge5.25', 'n_ge5.5')
FAIL = []


def ck(name, ok, info=''):
    print('  [%s] %s  %s' % ('PASS' if ok else 'FAIL', name, info), flush=True)
    if not ok:
        FAIL.append(name)


Q = json.load(open(IN + 'obscore_p3_20261209.xml.meta.json'))
SM = json.load(open(IN + 'p3_selected.meta.json'))
SEL = list(csv.DictReader(open(IN + 'p3_selected.csv')))
XF = json.load(open(IN + 'p3_extra_fields.json'))
PCJ = json.load(open('r40inputs_R1/pc_test.json'))

ck('P1 selection meta refers to the recorded query file (gzip of the VOTable whose sha256 is in the query meta)',
   DRIVE != 1 and SM['n_obscore_rows'] == Q['n_rows'] and SM['source'].startswith(os.path.basename(Q['file'])),
   '%d rows, query %s' % (Q['n_rows'], Q['start_utc']))
ck('P2 every R1 row 1-73 MOUS is eligible under criteria 1-3 in the fresh query (same rule reproduces the list)',
   DRIVE != 2 and SM['n_eligible_in_rows73'] == SM['n_rows73'] == 73,
   'eligible %d, of them in rows 1-73 %d' % (SM['n_eligible_mous_before_excl'], SM['n_eligible_in_rows73']))
ck('P3 field list = selection count, <= 200, ascending ASDM size, all <= 30 GB',
   DRIVE != 3 and len(SEL) == SM['n_selected'] <= 200
   and all(float(SEL[i]['size_GB']) <= float(SEL[i + 1]['size_GB']) for i in range(len(SEL) - 1))
   and all(float(r['size_GB']) <= 30 for r in SEL), '%d fields' % len(SEL))
XW = XF['windows']
ck('P4 extra-field windows come only from selected step-7 blocks',
   DRIVE != 4 and all(w['eb'] in {r['eb'] for r in SEL} for w in XW), '%d windows' % len(XW))
for w in XW:
    w['step7'] = True
ALLW = PCJ['windows'] + XW


def pc_set(sel):
    W = [w for w in ALLW if sel(w)]
    bl = sorted({w['eb'] for w in W})
    A = np.array([[sum(w[p + '_' + b] for w in W if w['eb'] == e) for p in ('cen', 'ctrl') for b in BANDS]
                  + [sum(w['cen_n_pos'] for w in W if w['eb'] == e), sum(w['ctrl_n_pos'] for w in W if w['eb'] == e)]
                  for e in bl], float).reshape(len(bl), 2 * len(BANDS) + 2)
    return W, bl, A


def pc_ratio(A):
    nb = len(BANDS)
    with np.errstate(divide='ignore', invalid='ignore'):
        return {b: (A[..., i].sum(-1) / A[..., 2 * nb].sum(-1)) / (A[..., nb + i].sum(-1) / A[..., 2 * nb + 1].sum(-1))
                for i, b in enumerate(BANDS)}


C20 = lambda w: abs(w['cont_mJy']) <= 20.0
SETS = {'primary_1_45': lambda w: (not w.get('step7')) and w['primary'] and C20(w),
        'step7': lambda w: w.get('step7', False) and C20(w),
        'additional_pooled': lambda w: (not w['primary']) and C20(w),        # rows 46-73 + step-7 fields
        'all_fields': lambda w: C20(w)}                                      # rows 1-73 + step-7 fields
RES = {}
for k, (nm, sel) in enumerate(SETS.items()):
    W, bl, A = pc_set(sel)
    r = dict(n_blocks=len(bl), n_windows=len(W), bands={})
    if len(bl):
        pt = pc_ratio(A)
        g = np.random.default_rng(SEED + k)
        dr = pc_ratio(A[g.integers(0, len(bl), size=(NPC, len(bl)))])
        for b in BANDS:
            d = np.asarray(dr[b], float); d = d[np.isfinite(d)]
            r['bands'][b] = dict(point=float(pt[b]), lo95=float(np.percentile(d, 2.5)), hi95=float(np.percentile(d, 97.5)),
                                 lo68=float(np.percentile(d, 16)), hi68=float(np.percentile(d, 84)),
                                 p_le1=float((d <= 1).mean()), events_cen=int(A[:, BANDS.index(b)].sum()),
                                 events_ctrl=int(A[:, len(BANDS) + BANDS.index(b)].sum()))
    RES[nm] = r
    print('  %-18s %3d blocks %3d windows ' % (nm, r['n_blocks'], r['n_windows'])
          + '  '.join('%s %.2f (%.2f-%.2f)' % (b, x['point'], x['lo95'], x['hi95']) for b, x in r['bands'].items()))
P = RES['primary_1_45']['bands']
ck('P5 primary set reproduces R1/S2 (31 blocks, 35 windows, above-threshold point = pc_test.json primary)',
   DRIVE != 5 and RES['primary_1_45']['n_blocks'] == PCJ['primary']['n_blocks']
   and abs(P['n_ge5']['point'] - PCJ['primary']['ratio']['cen']['n_ge5']) < 1e-9,
   '%d/%d, %.3f' % (RES['primary_1_45']['n_blocks'], RES['primary_1_45']['n_windows'], P['n_ge5']['point']))
ck('P6 pooled additional set = rows 46-73 + step-7 windows',
   DRIVE != 6 and RES['additional_pooled']['n_windows'] == sum(1 for w in ALLW if not w['primary'] and C20(w)))

# ------------------------------------------------------------------ macros (\Pq, letters only)
MAC = []


def m(name, val, meaning):
    MAC.append((name, str(val), meaning))


def f2(x):
    return '%.2f' % x


m('PqQueryDate', Q['start_utc'][:10], 'date of the one fresh ALMA archive query for further star-free fields')
m('PqQueryRows', '{:,}'.format(Q['n_rows']), 'rows returned (7 m antennas, Band 6/7)')
m('PqQueryShaShort', Q['sha256'][:12], 'first 12 hex of the sha256 of the query result file')
m('PqEligibleMous', SM['n_eligible_mous_before_excl'], 'member OUSs meeting R1a criteria 1-3 (incl. public, on-source >= 600 s)')
m('PqEligibleInOld', SM['n_eligible_in_rows73'], 'of them already among the 73 listed fields')
m('PqNewFields', SM['n_selected'], 'further fields chosen by the rule (<= 30 GB, smallest EB per MOUS)')
m('PqNewFieldsDone', len({w['eb'] for w in XW}), 'further fields processed')
m('PqMaxFields', 200, 'cap on further fields')
for nm, tag in (('additional_pooled', 'Add'), ('all_fields', 'All')):
    r = RES[nm]
    if not r['bands']:
        continue
    m('Pq%sBlocks' % tag, r['n_blocks'], '%s: blocks' % nm)
    m('Pq%sWindows' % tag, r['n_windows'], '%s: windows' % nm)
    for b, bt in (('n_45', 'Below'), ('n_ge5', 'Above')):
        x = r['bands'][b]
        m('Pq%s%s' % (tag, bt), f2(x['point']), '%s near-centre/annulus rate ratio %s' % (nm, b))
        m('Pq%s%sLo' % (tag, bt), f2(x['lo95']), '%s 95%% block-resampling lower %s' % (nm, b))
        m('Pq%s%sHi' % (tag, bt), f2(x['hi95']), '%s 95%% block-resampling upper %s' % (nm, b))
for name, _, _ in MAC:
    assert name.isalpha(), name
ck('P7 macro names unique, letters only', DRIVE != 7 and len({x[0] for x in MAC}) == len(MAC) and
   all(x[0].isalpha() for x in MAC), '%d macros' % len(MAC))
if FAIL:
    print('CHECKS FAILED:', FAIL); sys.exit(1)
if DRIVE:
    print('DRIVE %d did not fire' % DRIVE); sys.exit(2)
os.makedirs('numbers', exist_ok=True)
with open('numbers/survey_numbers_round4260.tex', 'w') as fh:
    fh.write('%% generated by p3_r42.py (r42-P3, FREEZE_r42 section 5 step 7) -- do not edit\n')
    for name, val, mean in MAC:
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (name, val, mean))
json.dump(dict(query=Q, selection=SM, fields=SEL, factors=RES, macros={a: dict(value=b, meaning=c) for a, b, c in MAC}),
          open('p3_r42.json', 'w'), indent=1)
print('ALL CHECKS PASS; %d macros -> numbers/survey_numbers_round4260.tex' % len(MAC))
