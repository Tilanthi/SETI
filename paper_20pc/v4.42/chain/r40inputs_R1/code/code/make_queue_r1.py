#!/usr/bin/env python3
"""R1 r40: build the single queue (queue.json + jobs/*.json) for the lane manager.

Order (brief R1): VAL (one block per array, lean chain + old-sign repro + injection test) ; then (a) phase-centre fields
interleaved one-for-one with (b) priority blocks (smallest first) and the C4 early-cycle blocks ; then (c) bright-star
fine-window blocks >= 14 GB ; then (d) the remaining sign-affected blocks.
"""
import csv
import json
import os
import re
import sys
import warnings

warnings.filterwarnings('ignore')
R1 = '/data/work/astra-pa/SETI/r40/R1'
IN = R1 + '/inputs'
sys.path.insert(0, '/data/work/astra-pa/SETI/r39/T5/bin')

idx = json.load(open(R1 + '/tmp/eb_index.json'))
win = list(csv.DictReader(open(IN + '/window_sign_response.csv')))
aff = list(csv.DictReader(open(IN + '/affected_blocks_v439.csv')))
ref = list(csv.DictReader(open(IN + '/refined_R.csv')))
cand = list(csv.DictReader(open(IN + '/gaia_candidates.csv')))
exb = {r['eb']: r for r in csv.DictReader(open(IN + '/execution_blocks.csv'))}
sizes = {r['eb']: float(r['size_GB']) for r in csv.DictReader(open(IN + '/reextract_blocks.csv'))}

# ---------------------------------------------------------------- star astrometry (Gaia DR3) per (star, eb)
gaia_by_star = {}
for r in cand:
    gaia_by_star.setdefault(r['star'], []).append(r)
src_of = {}
for r in ref:
    try:
        src_of[(r['star'], r['eb'])] = float(r['gaia_source'])
    except Exception:
        pass


def star_dict(star, eb):
    sid = src_of.get((star, eb))
    cs = gaia_by_star.get(star, [])
    pick = None
    if sid is not None:
        for c in cs:
            if float(c['source_id']) == sid:
                pick = c
    if pick is None and len(cs) == 1:
        pick = cs[0]
    if pick is None:
        return None
    return dict(name=star, ra=float(pick['ra']), dec=float(pick['dec']), pmra=float(pick['pmra']), pmdec=float(pick['pmdec']),
                plx=float(pick['parallax']), rv=float(pick['rv'] or 0.0), px_on=True, gaia_source_id=pick['source_id'])


def mous_size(mous, eb):
    from astroquery.alma import Alma
    Alma.archive_url = 'https://almascience.eso.org'
    info = Alma.get_data_info(mous, expand_tarfiles=False)
    for row in info:
        u = str(row['access_url'])
        if eb in u and u.endswith('.asdm.sdm.tar'):
            return int(row['content_length']) / 1e9
    return None


def cap_for(raw, legacy=False):
    if legacy:
        return round(3.2 * raw + 4, 1)
    return round(1.45 * raw + 5, 1) if raw <= 30 else round(0.95 * raw + 16, 1)


def batch_for(raw):
    return 12 if raw > 30 else 1e6


jobs = []
os.makedirs(R1 + '/jobs', exist_ok=True)


def add(cat, jid, job, raw, legacy=False):
    job.setdefault('np', 12)
    job['batch_gb'] = batch_for(raw)
    p = '%s/jobs/%s.json' % (R1, jid)
    json.dump(job, open(p, 'w'), indent=1)
    jobs.append(dict(id=jid, job=p, cat=cat, eb=job['eb'], raw_GB=round(raw, 2), cap_GB=cap_for(raw, legacy), status='queued'))


def legacy(eb):
    d = exb.get(eb, {}).get('date_utc', '9999')
    return d < '2015-10-01'


def star_job(cat, eb, extra=None):
    rows = [w for w in win if w['eb'] == eb]
    stars = []
    for st in dict.fromkeys(w['star'] for w in rows):
        sd = star_dict(st, eb)
        if sd:
            stars.append(sd)
    if not stars:
        print('NO ASTROMETRY', eb, {w['star'] for w in rows})
        return None
    ix = idx.get(eb)
    if not ix or not ix.get('mous'):
        print('NO MOUS', eb)
        return None
    lab = re.sub(r'[^A-Za-z0-9]+', '', stars[0]['name'])[:20]
    job = dict(eb=eb, mous=ix['mous'], label=lab, mode='star', star=stars[0], stars=stars,
               spw_freqs=sorted({round(float(w['nu_lo_GHz']), 4) for w in rows}),
               rec_dir=ix['tdir'] + '/products', repro=False, pc=True, posfit=True)
    job.update(extra or {})
    return job


# ---------------------------------------------------------------- VAL
VAL = [('val12m', 'A002_Xd9398d_X322a'), ('val7m', 'A002_Xfe62c1_X398')]
for jid, eb in VAL:
    j = star_job('VAL', eb, dict(repro=True, injtest=True))
    raw = sizes.get(eb) or 5
    add('VAL', jid, j, raw)
# ---------------------------------------------------------------- (a)
red = json.load(open(IN + '/a_redshift.json'))
HOST = {'N12A': 0.000527, 'HubbleV': -0.000190, 'HCN-0.009_Balloon': 0.0, 'HCN-0.085_T1': 0.0}
A = list(csv.DictReader(open(IN + '/a_selected_all.csv')))
A.sort(key=lambda r: float(r['size_GB']))
alist = []
for r in A[:45]:
    z = red.get(r['eb'], {}).get('z')
    if z is None and r['tgt'] in HOST:
        z = HOST[r['tgt']]
    j = dict(eb=r['eb'], mous=r['member_ous_uid'], label='PC_' + re.sub(r'[^A-Za-z0-9]+', '', r['tgt'])[:16], mode='pc',
             z=z, spw_max_cw_hz=1.0e6, a_target=r['tgt'], a_category=r['cat'])
    alist.append((j, float(r['size_GB'])))
# ---------------------------------------------------------------- (b) priority + C4
C4 = ['A002_X9db5ce_X224b', 'A002_X7d80c7_X15c6', 'A002_X899169_X1838', 'A002_Xa42f75_X319', 'A002_Xa68906_X1590',
      'A002_X74fea5_Xd70', 'A002_X7d194b_X58f', 'A002_X74c92c_X6d5', 'A002_Xa95c04_X14cd', 'A002_X6f1341_X1484',
      'A002_X7116f1_X1785', 'A002_Xa7a216_X23e4']
blist, dlist = [], []
for r in aff:
    eb = r['eb']
    if eb in [v[1] for v in VAL]:
        continue
    raw = float(r['GB']) if r['GB'] not in ('', 'nan') else None
    if raw is None:
        ix = idx.get(eb, {})
        try:
            raw = mous_size(ix.get('mous'), eb)
        except Exception as e:
            print('size?', eb, e)
        raw = raw or 30.0
    j = star_job('b', eb, dict(read_at='fit') if eb in C4 else None)
    if j is None:
        continue
    (blist if r['prio'] == 'True' else dlist).append((j, raw))
for eb in C4:
    if any(j['eb'] == eb for j, _ in blist + dlist):
        continue
    j = star_job('C4', eb, dict(read_at='fit'))
    if j is None:
        continue
    ix = idx.get(eb, {})
    try:
        raw = mous_size(ix.get('mous'), eb) or 10.0
    except Exception:
        raw = 10.0
    blist.append((j, raw))
blist.sort(key=lambda x: x[1])
dlist.sort(key=lambda x: x[1])
# interleave (a) and (b)
ia = ib = 0
k = 0
while ia < len(alist) or ib < len(blist):
    if ia < len(alist):
        j, raw = alist[ia]; ia += 1
        add('a', 'a%02d_%s' % (ia, j['eb'][-6:]), j, raw)
    if ib < len(blist):
        j, raw = blist[ib]; ib += 1
        add('b' if j.get('read_at') != 'fit' else 'C4', 'b%02d_%s' % (ib, j['eb'][-6:]), j, raw, legacy(j['eb']))
# ---------------------------------------------------------------- (c) bright stars (T5 not processed, fine, >= 14 GB)
import t5_star  # noqa: E402
KEY = {'Fomalhaut': 'Fomalhaut', 'Vega': 'Vega', 'bet Leo': 'betLeo', 'MCC 124': 'MCC124'}
bt = [r for r in csv.DictReader(open(IN + '/block_table_r39.csv')) if float(r['size_gb']) >= 14 and int(r['n_fine']) > 0]
seen = set()
for r in sorted(bt, key=lambda r: float(r['size_gb'])):
    if r['eb'] in seen:
        continue
    seen.add(r['eb'])
    from astropy.time import Time
    mjd = Time(r['date'] + 'T12:00:00').mjd
    s = t5_star.state(KEY[r['star']], mjd)
    st = dict(name=s['name'], ra=s['ra2016'], dec=s['dec2016'], pmra=s['pmra'], pmdec=s['pmdec'], plx=s['plx'], rv=s['rv'],
              px_on=True, source='Hipparcos-2 (T5)')
    j = dict(eb=r['eb'], mous=r['mous'], label=re.sub(r'[^A-Za-z0-9]+', '', r['star']), mode='star', star=st, stars=[st],
             spw_max_cw_hz=2.0e6, repro=False, pc=True, posfit=True, bright=True)
    add('c', 'c%02d_%s' % (len([x for x in jobs if x['cat'] == 'c']) + 1, r['eb'][-6:]), j, float(r['size_gb']), legacy(r['eb']))
# ---------------------------------------------------------------- (d)
for j, raw in dlist:
    add('d', 'd%02d_%s' % (len([x for x in jobs if x['cat'] == 'd']) + 1, j['eb'][-6:]), j, raw, legacy(j['eb']))

if os.path.exists(R1 + '/queue.json') and '--force' not in sys.argv:
    raise SystemExit('queue.json exists (use --force)')
json.dump(jobs, open(R1 + '/queue.json', 'w'), indent=1)
tot = {}
for x in jobs:
    tot.setdefault(x['cat'], [0, 0.0])
    tot[x['cat']][0] += 1; tot[x['cat']][1] += x['raw_GB']
print(json.dumps(tot))
