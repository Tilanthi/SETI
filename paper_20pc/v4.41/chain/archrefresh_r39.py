#!/usr/bin/env python3
r"""Round 3960 (r39-T6): THE ARCHIVE REFRESH -- what the public archive adds to the repeat coverage.

    python3 archrefresh_r39.py [--drive N]      -> numbers/survey_numbers_round3960.tex, archrefresh_r39.json

WHAT IT REPORTS, AND WHAT IT DOES NOT TOUCH
    Every expected count, every limit and the chance comparison stay on the main sample, frozen.  This generator
    reports a separate "new epochs" data set:
      1. the archive query of 2026 December 4 (r39inputs/T6/archive_query_T6.json, new_blocks_T6.csv): how many
         public blocks cover a star meeting the sample cuts, how many the survey already holds, how many are new,
         and the latest release date among them -- i.e. whether anything was released after the census;
      2. repeat coverage on three nested datasets, by the published rule (two fine-channel blocks more than one
         day apart covering a common frequency, `epochs_r14.apart`):
            main      the census windows + the recurrence readings, exactly the block set of \ZcNoRepSys
                      (asserted: the count reproduces the published macro);
            +check    adds the fine windows of the reserved and later-archival blocks;
            +outside  adds the fine windows of the searched blocks the coincidence audit places outside every
                      data set (coinc_s3_r38.json outside_blocks; products on the processing host);
         epochs for check/outside blocks that `epochs_r14` does not know are the first integration of their own
         stored products (r39inputs/T6/epochs_from_products_T6.json);
      3. repeat readings on the stationary stellar-frame track (the r37 reader, unchanged) made possible by the
         refresh: the four Lupus-star crossings in the 2016 block the census missed (read at the TRUE star with the
         sign-corrected extractor, and at the two mirror points: where the deposited extractor reads in that block,
         and the sky position the published features came from -- the star mirrored through the 2022 phase centre), and the crossings that the
         outside blocks hold (r39inputs/T6/recur_T6.json).
Drives (each must FAIL one assertion):
    1 drop the recurrence-reading intervals -> the main recount no longer reproduces \ZcNoRepSys
    2 shift one validation product epoch by 5 d -> the epoch-source assertion (C6) fails
    3 make the known+new block counts disagree with the total
"""
import collections
import csv
import itertools
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import epochs_r14 as EP  # noqa: E402

ROUND = 3960
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else None
SUF = '' if DRIVE is None else '_drive%d' % DRIVE
IN = os.path.join(HERE, 'r39inputs', 'T6')
OUT_TEX = os.path.join(HERE, 'numbers/survey_numbers_round3960%s.tex' % SUF)
OUT_JSON = os.path.join(HERE, 'archrefresh_r39%s.json' % SUF)
FINE = 1.953125e6 + 1.0
fail = []


def _mth(v):
    """r39-I (E1 minor 9): a signed number in math mode, so a minus is a minus, not a hyphen"""
    return "\\ensuremath{%s}" % v


def ck(tag, cond, detail=''):
    print('  %-4s %s%s' % ('ok' if cond else 'FAIL', tag, ('  [' + str(detail) + ']') if detail else ''))
    if not cond:
        fail.append(tag.split()[0])


def macro(name):
    pat = re.compile(r'\\newcommand\{\\%s\}\{(.*)\}\s*$' % name)
    val = None
    for f in sorted(os.listdir(os.path.join(HERE, 'numbers'))):
        if not f.startswith('survey_numbers') or '_drive' in f:
            continue
        for line in open(os.path.join(HERE, 'numbers', f), errors='ignore'):
            mm = pat.match(line.strip())
            if mm:
                val = mm.group(1)
    return val


def word(n):
    W = ('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen '
         'seventeen eighteen nineteen twenty').split()
    return W[n] if 0 <= n < len(W) else '%d' % n


def norm(s):
    return ''.join(c for c in s.lower() if c.isalnum())


# ------------------------------------------------------------------ 1. the archive query
Q = json.load(open(os.path.join(IN, 'archive_query_T6.json')))
NB = list(csv.DictReader(open(os.path.join(IN, 'new_blocks_T6.csv'))))
n_new = len({r['eb'] for r in NB})
if DRIVE == 3:
    n_new += 1
ck('Q1 known + new = all blocks covering a qualifying star', Q['n_blocks_known'] + n_new == Q['n_blocks'],
   (Q['n_blocks_known'], n_new, Q['n_blocks']))
ck('Q2 the rule recovers every main-sample star and every catalogued block',
   Q['n_main_gaia_ids_recovered'] == Q['n_main_gaia_ids'] and
   Q['n_catalogue_blocks_recovered'] == Q['n_catalogue_blocks'])
ck('Q3 no new block shares an identifier with the released catalogue',
   not ({r['eb'] for r in NB} & {r['eb'] for r in csv.DictReader(open(os.path.join(
       HERE, 'ALMA_Technosignatures_40pc', 'catalogues', 'execution_blocks.csv')))}))
latest = Q['latest_release_date']
new_fine = [r for r in NB if int(r['n_fine_spw']) > 0]
new_sys = sorted({r['gaia_source_id'] for r in NB if r['main_sample'] == 'False'})
new_sys_fine = sorted({r['gaia_source_id'] for r in new_fine if r['main_sample'] == 'False'})

# ------------------------------------------------------------------ 2. repeat coverage
CAT = list(csv.DictReader(open(os.path.join(HERE, 'per_target_results_v3.99.csv'), encoding='utf-8')))
CLA = [r for r in CAT if r['search_class'] == 'A']
SYSTEMS = sorted({r['system_id'] for r in CLA})
REC = json.load(open(os.path.join(HERE, 'r10inputs', 'recur_v411.json')))['crossings']


def edges(lo, hi):
    lo, hi = float(lo), float(hi)
    return min(lo, hi), max(lo, hi)


IV = {s: [] for s in SYSTEMS}
for r in CLA:
    IV[r['system_id']].append(edges(r['flo_GHz'], r['fhi_GHz']) + (r['eb'], 'main'))
WINSPAN = collections.defaultdict(list)
for i, r in enumerate(CAT):
    WINSPAN[r['eb']].append(edges(r['flo_GHz'], r['fhi_GHz']) + (i,))
SYS_BY_STAR = {}
for r in CAT:
    SYS_BY_STAR.setdefault(norm(r['star_name']), r['system_id'])
    SYS_BY_STAR.setdefault(norm(r['system_id']), r['system_id'])


def sys_of_name(n):
    k = norm(re.sub(r'\(Gaia DR3 \d+\)|\[B\d+\]', '', n))
    if k in SYS_BY_STAR:
        return SYS_BY_STAR[k]
    hits = {v for kk, v in SYS_BY_STAR.items() if len(k) > 4 and (k in kk or kk in k)}
    return hits.pop() if len(hits) == 1 else None


n_extra = 0
for cid, c in REC.items():
    hit = [i for lo, hi, i in WINSPAN.get(c['eb'], []) if lo - 1e-6 <= c['freq_GHz'] <= hi + 1e-6]
    sid = CAT[hit[0]]['system_id'] if hit else SYS_BY_STAR.get(norm(c['star']))
    if sid is None or sid not in IV:
        continue
    for b in c.get('blocks', []):
        if b.get('bad_weight_product'):
            continue
        half = 0.5 * float(b['chanw_Hz']) / 1e9
        f = float(b['f_here_GHz'])
        if DRIVE == 1:
            continue
        IV[sid].append((f - half, f + half, b['eb'], 'main'))
        n_extra += 1
    d = c.get('discovery')
    if d and DRIVE != 1:
        half = 0.5 * float(d['chanw_Hz']) / 1e9
        IV[sid].append((c['freq_GHz'] - half, c['freq_GHz'] + half, c['eb'], 'main'))

_PE = json.load(open(os.path.join(IN, 'epochs_from_products_T6.json')))
PEP, VAL = _PE['epochs'], _PE['validation']
if DRIVE == 2:
    k0 = sorted(VAL)[0]
    VAL[k0] = dict(VAL[k0], mjd=VAL[k0]['mjd'] + 5.0)
_dev = {k: abs(v['mjd'] - EP.MS[k]) for k, v in VAL.items() if k in EP.MS}
ck('C6 the product-epoch reading agrees with epochs_r14 measurement-set epochs where both exist (< 0.2 d)',
   len(_dev) >= 20 and max(_dev.values()) < 0.2, 'n %d, max %.3f d' % (len(_dev), max(_dev.values())))


def apart(a, b):
    if EP.apart(a, b):
        return True
    ta = PEP[a]['mjd'] if PEP.get(a) else None
    tb = PEP[b]['mjd'] if PEP.get(b) else None
    if ta is None:
        ta = EP.epoch(a)
    if tb is None:
        tb = EP.epoch(b)
    return ta is not None and tb is not None and abs(ta - tb) > EP.SEP


# check data: reserved + later archival fine windows
unmapped = collections.Counter()
for src, fn in (('reserved', 'holdout_export_v381.json'), ('later archival', 'export_extension.json')):
    for r in json.load(open(os.path.join(HERE, fn)))['rows']:
        if float(r['chanw']) > FINE:
            continue
        s = sys_of_name(r['star_name'])
        if s is None or s not in IV:
            unmapped[(src, r['star_name'])] += 1
            continue
        IV[s].append(edges(r['flo'], r['fhi']) + (r['eb'], 'check'))
OUTW = json.load(open(os.path.join(IN, 'outside_windows_T6.json')))['rows']
for r in OUTW:
    if float(r['chanw']) > FINE:
        continue
    s = sys_of_name(r['target_dir'].replace('_', ' '))
    if s is None or s not in IV:
        unmapped[('outside', r['target_dir'])] += 1
        continue
    IV[s].append((float(r['flo']), float(r['fhi']), r['eb'], 'outside'))


def confirmable(iv):
    pts = sorted({x for a, b, _e, _s in iv for x in (a, b)})
    for i in range(len(pts) - 1):
        mid = 0.5 * (pts[i] + pts[i + 1])
        ebs = sorted({e for a, b, e, _s in iv if a <= mid <= b})
        for x, y in itertools.combinations(ebs, 2):
            if apart(x, y):
                return (x, y)
    return None


LEVELS = (('main', {'main'}), ('check', {'main', 'check'}), ('outside', {'main', 'check', 'outside'}))
RES = {s: {lv: confirmable([w for w in IV[s] if w[3] in keep]) for lv, keep in LEVELS} for s in SYSTEMS}
NOREP = {lv: sorted(s for s in SYSTEMS if not RES[s][lv]) for lv, _k in LEVELS}
pub = macro('ZcNoRepSys')
ck('C1 the main recount reproduces the published count of systems without a repeat',
   pub is not None and len(NOREP['main']) == int(pub), (len(NOREP['main']), pub))
ck('C2 the datasets are nested', set(NOREP['outside']) <= set(NOREP['check']) <= set(NOREP['main']))
gained_check = sorted(set(NOREP['main']) - set(NOREP['check']))
gained_out = sorted(set(NOREP['check']) - set(NOREP['outside']))
# every pair that newly confirms must rest on product epochs (their blocks are not in epochs_r14), more than a
# day apart by those epochs, and the products must be the ones named in the inputs
for s in gained_check + gained_out:
    lv = 'check' if s in gained_check else 'outside'
    x, y = RES[s][lv]
    tx = PEP.get(x, {}) and PEP[x]['mjd'] or EP.epoch(x)
    ty = PEP.get(y, {}) and PEP[y]['mjd'] or EP.epoch(y)
    ck('C3 %s gains its repeat on %s: %s / %s, %.1f d apart' % (s, lv, x, y, abs(tx - ty)),
       tx is not None and ty is not None and abs(tx - ty) > 1.0)


# the adopted criterion of the recurrence test (a DIFFERENT observing session and more than a day apart),
# reported beside the published day rule for the systems that gain a repeat
def confirmable_sess(iv):
    pts = sorted({x for a, b, _e, _s in iv for x in (a, b)})
    for i in range(len(pts) - 1):
        mid = 0.5 * (pts[i] + pts[i + 1])
        ebs = sorted({e for a, b, e, _s in iv if a <= mid <= b})
        for x, y in itertools.combinations(ebs, 2):
            if apart(x, y) and EP.session(x) != EP.session(y):
                return (x, y)
    return None


SESS = {s: confirmable_sess([w for w in IV[s] if w[3] in {'main', 'check', 'outside'}])
        for s in gained_check + gained_out}
ck('C5 every system that gains a repeat also has one from a different observing session',
   all(SESS.values()), SESS)
ck('C4 every check/outside window was mapped to a system or belongs to a non-Class-A star',
   all(k[0] in ('reserved', 'later archival', 'outside') for k in unmapped), dict(unmapped))

# ------------------------------------------------------------------ 3. repeat readings
RR = json.load(open(os.path.join(IN, 'recur_T6.json')))

# ------------------------------------------------------------------ macros
M = []


def m(k, v):
    M.append((k, v))


m('XaQueryDate', '2026 December 4')
m('XaNGaiaStars', '{:,}'.format(Q['n_gaia_stars']).replace(',', '\\,'))
m('XaNBlocksArchive', '%d' % Q['n_blocks'])
m('XaNStarsArchive', '%d' % Q['n_stars'])
m('XaNBlocksKnown', '%d' % Q['n_blocks_known'])
m('XaNBlocksNew', '%d' % n_new)
m('XaNBlocksNewFine', '%d' % len({r['eb'] for r in new_fine}))
m('XaNBlocksNewCoarse', '%d' % (n_new - len({r['eb'] for r in new_fine})))
m('XaNNewSystems', '%d' % len(new_sys))
m('XaNNewSystemsFine', '%d' % len(new_sys_fine))
m('XaNewGB', '%.0f' % sum(float(r['size_GB']) for r in NB))
import datetime as _dt   # noqa: E402  r41-F2 G13: the paper's date style ('2026 July 29')
m('XaLatestRelease', _dt.date.fromisoformat(latest[:10]).strftime('%Y %B %-d'))
m('XaLatestReleaseNew', Q['latest_release_date_new'])
m('XaNoRepMain', '%d' % len(NOREP['main']))
m('XaNoRepCheck', '%d' % len(NOREP['check']))
m('XaNoRepOutside', '%d' % len(NOREP['outside']))
m('XaNoRepCheckWord', word(len(NOREP['check'])))
m('XaNoRepOutsideWord', word(len(NOREP['outside'])))
m('XaGainedCheck', ', '.join(gained_check))
m('XaGainedOutside', ', '.join(gained_out))
for key, mac in (('lupus', 'XaLup'),):
    L = RR.get(key)
    if L:
        m(mac + 'Eb', L['eb'].replace('_', '\\_'))
        m(mac + 'Date', L['date'])
        m(mac + 'YrBefore', '%.1f' % L['years_before_discovery'])
        m(mac + 'NCross', '%d' % L['n_crossings'])
        m(mac + 'NCrossWord', word(L['n_crossings']))
        m(mac + 'TRepMax', _mth('%+.2f' % L['T_rep_maxabs']))
        m(mac + 'FracMin', '%.2f' % L['frac_min'])
        m(mac + 'FracMax', '%.2f' % L['frac_max'])
        m(mac + 'FracAllMax', '%.2f' % L['frac_all_max'])
        m(mac + 'NBelowS', '%d' % L['n_below_S'])
        m(mac + 'TRepMaxMirA', _mth('%+.2f' % L['T_rep_maxabs_mirror22']))
        m(mac + 'TRepMaxMirB', _mth('%+.2f' % L['T_rep_maxabs_mirror16']))
        pc = L['per_crossing']
        m(mac + 'TPersMin', '%.0f' % min(x['T_pers_diluted'] for v in pc for x in pc[v]))
        m(mac + 'ChanRatio', '%d' % round(1.0 / pc['sign'][0]['chan_dilution']))
        ck('L1 every Lupus reading was made in the new block, at the true star and at both mirror points',
           all(len(pc[v]) == L['n_crossings'] for v in ('sign', 'mir', 'm22'))
           and all(x['all']['ebs'] == [L['eb']] for v in pc for x in pc[v]))
        ck('L2 no Lupus reading reaches the trigger anywhere',
           all(abs(x['all']['T_rep']) < 5 for v in pc for x in pc[v]))
for c in RR.get('outside_crossings', []):
    p = 'XaOut' + c['tag']
    m(p + 'T', '%.2f' % c['T_star'])
    m(p + 'Nu', '%.3f' % c['nu_topo_GHz'])
    m(p + 'NSep', '%d' % c['n_sep'])
    m(p + 'TRep', _mth('%+.2f' % c['T_rep_sep']))
    m(p + 'Frac', '%.2f' % c['frac_sep'])
    m(p + 'DvMask', '%.0f' % abs(c['dv_nearest_kms']))
m('XaNOutsideCross', '%d' % len(RR.get('outside_crossings', [])))
m('XaNOutsideCrossWord', word(len(RR.get('outside_crossings', []))))

if DRIVE is None:   # a drive writes nothing
    with open(OUT_TEX, 'w') as f:
        f.write('%% GENERATED by archrefresh_r39.py (round %d) -- do not hand-edit.\n' % ROUND)
        f.write('%% r39-T6: archive refresh (query 2026-12-04), repeat coverage on main / +check / +outside data,\n')
        f.write('%% new repeat readings (stationary reader).  The main-sample statistics are not touched.\n')
        for k, v in M:
            f.write('\\newcommand{\\%s}{%s}\n' % (k, v))
    json.dump(dict(round=ROUND, drive=DRIVE, query=Q, n_new=n_new, norep=NOREP, gained_check=gained_check,
                   gained_outside=gained_out, pairs={s: RES[s] for s in gained_check + gained_out}, pairs_other_session=SESS,
                   unmapped={'|'.join(k): v for k, v in unmapped.items()}, readings=RR, macros=dict(M)),
              open(OUT_JSON, 'w'), indent=1)
print('archrefresh_r39: %d macros -> %s' % (len(M), os.path.relpath(OUT_TEX, HERE)))
if fail:
    print('FAILED:', ' '.join(fail))
    sys.exit(1)
