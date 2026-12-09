#!/usr/bin/env python3
"""T3 / C4: LO1, sideband, IF and image frequency of every threshold crossing and weaker cell.

    python3 c4_lo1.py DEPOSIT ASDM_DIR OUTDIR [seed]

ASDM_DIR/<eb>/{Receiver,SpectralWindow}.xml come from asdm_tail.py (the archive's own ASDM tables).
For each crossing (threshold_crossings.csv + event_membership.csv) and weaker cell (weaker_cells.csv):
  - the ASDM spectral window whose channel range holds the delivered (topocentric) frequency
    (full-resolution science windows only: numChan > 4, not the WVR/SQLD/channel-average ones);
  - its Receiver row: LO1 = freqLO[0], the first-LO sideband = sidebandLO[0] (USB: nu = LO1 + IF);
  - IF = |nu - LO1|, image frequency nu_img = 2 LO1 - nu.
Tests (unattributed crossings + weaker cells; attributed shown for reference):
  (1) image frequency within the mask half-width (50 km/s, star frame) of a mask transition
      (molecular_line_matches.csv, in_mask = 1) or of a strong telluric line; expectation per crossing
      = fraction of that window's image band covered by those intervals; Poisson tail on the sum;
  (2) image frequency within 5 MHz (topocentric) of the delivered frequency of any OTHER crossing;
      expectation from the same fraction computed for the other crossings' frequencies;
  (3) clustering at a common IF: number of pairs of unattributed crossings/cells in DIFFERENT blocks whose
      IFs agree within 5 MHz, against a null in which each IF is drawn uniformly over its own window's
      IF range (Monte Carlo, seed);
  (4) the same for the image frequency against the other crossings' image frequencies.
"""
import csv, json, os, re, sys, math, collections
import numpy as np
from scipy.stats import poisson
DEP, AD, OUT = sys.argv[1:4]
SEED = int(sys.argv[4]) if len(sys.argv) > 4 else 3930
CK = 299792.458
rd = lambda p: list(csv.DictReader(open(os.path.join(DEP, p))))
fl = lambda x: float(x) if x not in (None, '') else None
TOL_KMS = 50.0
PAIR_MHZ = 5.0
TELLURIC = {  # strong atmospheric lines inside ALMA bands (GHz): O2 and H2O
    'O2 118.750': 118.750343, 'O2 368.498': 368.498246, 'O2 424.763': 424.763020, 'O2 487.249': 487.249273,
    'O2 715.393': 715.392902, 'O2 773.840': 773.839490, 'O2 834.146': 834.145546,
    'H2O 183.310': 183.310087, 'H2O 321.226': 321.225630, 'H2O 325.153': 325.152888, 'H2O 380.197': 380.197353,
    'H2O 439.151': 439.150795, 'H2O 443.018': 443.018354, 'H2O 448.001': 448.001077, 'H2O 474.689': 474.689108,
    'H2O 488.491': 488.491128, 'H2O 556.936': 556.935988, 'H2O 620.701': 620.700807, 'H2O 752.033': 752.033113,
    'H2O 916.172': 916.171582, 'H2O 970.315': 970.315022, 'H2O 987.927': 987.926764}


def arr(txt):
    """ASDM array text '1 3 a b c' -> list of tokens after the shape."""
    tok = txt.split()
    nd = int(tok[0]); shape = [int(x) for x in tok[1:1 + nd]]
    return tok[1 + nd:]


def load_asdm(eb):
    d = os.path.join(AD, eb)
    rx = open(os.path.join(d, 'Receiver.xml')).read()
    sw = open(os.path.join(d, 'SpectralWindow.xml')).read()
    recv = collections.defaultdict(list)
    for row in re.findall(r'<row>(.*?)</row>', rx, re.S):
        g = lambda k: re.search(r'<%s>(.*?)</%s>' % (k, k), row, re.S).group(1).strip()
        recv[g('spectralWindowId')].append(dict(
            band=g('frequencyBand'), lo=[float(x) for x in arr(g('freqLO'))], sb=arr(g('sidebandLO')),
            rsb=g('receiverSideband')))
    spws = []
    for row in re.findall(r'<row>(.*?)</row>', sw, re.S):
        g = lambda k: (re.search(r'<%s>(.*?)</%s>' % (k, k), row, re.S) or [None, None])[1]
        nch = int(g('numChan'))
        name = (g('name') or '').strip()
        if nch <= 4 or 'WVR' in name or 'SQLD' in name:
            continue
        cw = float(g('chanWidth')) if g('chanWidth') else None
        if g('chanFreqStart'):
            f0 = float(g('chanFreqStart'))
            # ALMA stores a positive chanWidth for some LSB windows whose channels run DOWN in frequency:
            # keep both orientations and let the caller choose the one holding the frequency / matching edges
            ranges = [(f0 - abs(cw) / 2, f0 + abs(cw) * (nch - 0.5)), (f0 - abs(cw) * (nch - 0.5), f0 + abs(cw) / 2)]
        else:
            fa = [float(x) for x in arr(g('chanFreqArray'))]
            cw = fa[1] - fa[0]
            ranges = [(min(fa) - abs(cw) / 2, max(fa) + abs(cw) / 2)]
        for k, (lo_, hi_) in enumerate(ranges):
            spws.append(dict(id=g('spectralWindowId').strip(), name=name, nch=nch, cw=abs(cw), lo=lo_, hi=hi_,
                             orient=('up', 'down')[k] if len(ranges) > 1 else 'array',
                             net=(g('netSideband') or '').strip(), bb=(g('basebandName') or '').strip()))
    return recv, spws


# ---- the crossings and cells
CR = rd('candidates/threshold_crossings.csv')
EV = rd('statistics/event_membership.csv')
WK = rd('statistics/weaker_cells.csv')
MASK = [r for r in rd('candidates/molecular_line_matches.csv') if r['in_mask'] == '1']
vel = {}
for c in CR:
    vel[c['eb']] = (float(c['v_bary_kms'] or 0), float(c['v_sys_kms'] or 0))
items = []
seen = set()
for c in CR:
    k = (c['eb'], round(float(c['nu_topo_GHz']), 5))
    seen.add(k)
    items.append(dict(kind='crossing', set='main sample' if c['in_window_catalogue'] == '1' else 'searched last',
                      star=c['star'], eb=c['eb'], nu=float(c['nu_topo_GHz']), T=float(c['T_star']),
                      attributed=c['attributed'] == '1', vb=float(c['v_bary_kms'] or 0),
                      vs=float(c['v_sys_kms'] or 0), wlo=fl(c['window_nu_lo_GHz']), whi=fl(c['window_nu_hi_GHz'])))
for e in rd('candidates/crossings_by_data_set.csv'):
    if e['data_set'] == 'main sample':
        continue
    k = (e['eb'], round(float(e['nu_topo_GHz']), 5))
    if k in seen:
        continue
    seen.add(k)
    items.append(dict(kind='crossing', set=e['data_set'], star=e['name_in_article'] or e['star'], eb=e['eb'],
                      nu=float(e['nu_topo_GHz']), T=float(e['T_star']), attributed=e['attributed'] == '1',
                      vb=fl(e['v_bary_kms']), vs=fl(e['v_sys_kms']) or 0.0, nu_star=fl(e['nu_star_GHz'])))
for w in WK:
    items.append(dict(kind='weaker cell', set='main sample', star=w['star'], eb=w['eb'], nu=float(w['nu_topo_GHz']),
                      T=float(w['T_star']), attributed=False, vb=vel.get(w['eb'], (0, 0))[0],
                      vs=vel.get(w['eb'], (0, 0))[1], nu_star=float(w['nu_star_GHz']),
                      wlo=next((fl(c['window_nu_lo_GHz']) for c in CR if c['eb'] == w['eb'] and
                                abs(float(c['nu_topo_GHz']) - float(w['primary_nu_topo_GHz'])) < 1e-4), None),
                      whi=next((fl(c['window_nu_hi_GHz']) for c in CR if c['eb'] == w['eb'] and
                                abs(float(c['nu_topo_GHz']) - float(w['primary_nu_topo_GHz'])) < 1e-4), None)))

# star-frame factor nu_star/nu_topo (from the deposited pair when available)
for it in items:
    if it.get('nu_star') is None and it['vb'] is not None:
        it['nu_star'] = it['nu'] * (1 - it['vb'] / CK) * (1 + it['vs'] / CK)
    it['fstar'] = it['nu_star'] / it['nu'] if it.get('nu_star') else 1.0

ASD = {}
rows = []
for it in items:
    eb = it['eb']
    if eb not in ASD:
        ok = os.path.exists(os.path.join(AD, eb, 'Receiver.xml')) and os.path.exists(os.path.join(AD, eb, 'SpectralWindow.xml'))
        ASD[eb] = load_asdm(eb) if ok else None
    r = dict(it)
    if ASD[eb] is None:
        r.update(lo1=None, status='no ASDM tables'); rows.append(r); continue
    recv, spws = ASD[eb]
    hz = it['nu'] * 1e9
    cand = [s for s in spws if s['lo'] <= hz <= s['hi']]
    if not cand:
        r.update(lo1=None, status='no spw holds the frequency'); rows.append(r); continue
    def edge_miss(s):
        if it.get('wlo') is None:
            return 0.0
        return abs(s['lo'] / 1e9 - it['wlo']) + abs(s['hi'] / 1e9 - it['whi'])
    s = sorted(cand, key=lambda s: (round(edge_miss(s), 2), s['cw']))[0]
    rvs = recv.get(s['id']) or []
    bandtag = next((x for x in s['name'].split('#') if x.startswith('ALMA_RB_')), None)
    # the first-LO row of this window's own receiver band whose IF is physical (3.5-20 GHz)
    good = [x for x in rvs if (bandtag is None or x['band'] == bandtag) and 3.5e9 <= abs(hz - x['lo'][0]) <= 20e9]
    if not good:
        r.update(lo1=None, status='no Receiver row with a physical IF'); rows.append(r); continue
    los = {round(x['lo'][0], -3) for x in good}
    rv = good[0]
    lo1 = rv['lo'][0]; sb1 = rv['sb'][0]
    IF = abs(hz - lo1)
    img = 2 * lo1 - hz
    # the window's own band, mapped to its image band
    wlo, whi = s['lo'], s['hi']
    r.update(lo1=lo1 / 1e9, sideband=sb1, receiver_band=rv['band'], receiver_sideband=rv['rsb'], spw=s['id'],
             spw_name=s['name'], netsb=s['net'], IF=IF / 1e9, nu_img=img / 1e9, n_lo_values=len(los),
             if_lo=min(abs(wlo - lo1), abs(whi - lo1)) / 1e9, if_hi=max(abs(wlo - lo1), abs(whi - lo1)) / 1e9,
             img_lo=(2 * lo1 - whi) / 1e9, img_hi=(2 * lo1 - wlo) / 1e9, orient=s['orient'], edge_miss_GHz=edge_miss(s),
             consistent=((sb1 == 'USB') == (hz > lo1)), status='ok')
    rows.append(r)

# ---- line intervals in the TOPOCENTRIC image band of each item
def line_intervals(it):
    iv = []
    f = it['fstar']
    for m in MASK:
        nu0 = float(m['nu_rest_GHz']); hw = float(m['mask_half_width_kms'] or TOL_KMS)
        # star frame [nu0(1-hw/c), nu0(1+hw/c)] -> topocentric divide by fstar
        iv.append((nu0 * (1 - hw / CK) / f, nu0 * (1 + hw / CK) / f, m['transition']))
    for k, nu0 in TELLURIC.items():                     # telluric: topocentric, +-50 km/s
        iv.append((nu0 * (1 - TOL_KMS / CK), nu0 * (1 + TOL_KMS / CK), k))
    return iv


def covered(lo, hi, iv):
    segs = sorted((max(lo, a), min(hi, b)) for a, b, _ in iv if b > lo and a < hi)
    tot, cur = 0.0, None
    for a, b in segs:
        if cur is None or a > cur[1]:
            if cur: tot += cur[1] - cur[0]
            cur = [a, b]
        else:
            cur[1] = max(cur[1], b)
    if cur: tot += cur[1] - cur[0]
    return tot / (hi - lo) if hi > lo else 0.0


ok = [r for r in rows if r['status'] == 'ok']
for r in ok:
    iv = line_intervals(r)
    hits = [n for a, b, n in iv if a <= r['nu_img'] <= b]
    r['img_line'] = ';'.join(hits)
    r['p_img_line'] = covered(r['img_lo'], r['img_hi'], iv)
    others = [o for o in ok if o is not r]
    r['img_other'] = ';'.join('%s@%s %.4f' % (o['star'], o['eb'][-6:], o['nu']) for o in others
                              if abs(o['nu'] - r['nu_img']) * 1e3 <= PAIR_MHZ)
    ivo = [(o['nu'] - PAIR_MHZ / 1e3, o['nu'] + PAIR_MHZ / 1e3, '') for o in others]
    r['p_img_other'] = covered(r['img_lo'], r['img_hi'], ivo)

TEST = [r for r in ok if not r['attributed'] and r['set'] in ('main sample',)]
res = {}
for lab, S in (('unattributed_main_plus_weaker', TEST), ('all_ok', ok)):
    n1 = sum(1 for r in S if r['img_line']); e1 = sum(r['p_img_line'] for r in S)
    n2 = sum(1 for r in S if r['img_other']); e2 = sum(r['p_img_other'] for r in S)
    res[lab] = dict(n=len(S), img_line_obs=n1, img_line_exp=round(e1, 3), img_line_p=float(poisson.sf(n1 - 1, e1)) if n1 else 1.0,
                    img_other_obs=n2, img_other_exp=round(e2, 3), img_other_p=float(poisson.sf(n2 - 1, e2)) if n2 else 1.0)

# (3)/(4) IF and image clustering among the tested set, pairs in different blocks
rng = np.random.default_rng(SEED)
def pairs(vals, ebs):
    n = 0
    for i in range(len(vals)):
        for j in range(i + 1, len(vals)):
            if ebs[i] != ebs[j] and abs(vals[i] - vals[j]) * 1e3 <= PAIR_MHZ:
                n += 1
    return n
ebs = [r['eb'] for r in TEST]
obs_if = pairs([r['IF'] for r in TEST], ebs)
obs_img = pairs([r['nu_img'] for r in TEST], ebs)
NS = 20000
sim_if = np.empty(NS); sim_img = np.empty(NS)
lo_if = np.array([r['if_lo'] for r in TEST]); hi_if = np.array([r['if_hi'] for r in TEST])
lo_im = np.array([r['img_lo'] for r in TEST]); hi_im = np.array([r['img_hi'] for r in TEST])
for k in range(NS):
    a = rng.uniform(lo_if, hi_if); b = rng.uniform(lo_im, hi_im)
    sim_if[k] = pairs(list(a), ebs); sim_img[k] = pairs(list(b), ebs)
res['if_pairs'] = dict(obs=obs_if, null_mean=float(sim_if.mean()), p_ge=float((sim_if >= obs_if).mean()), n_sim=NS)
res['img_pairs'] = dict(obs=obs_img, null_mean=float(sim_img.mean()), p_ge=float((sim_img >= obs_img).mean()), n_sim=NS)
res['n_items'] = len(rows); res['n_ok'] = len(ok)
res['n_blocks'] = len({r['eb'] for r in rows}); res['n_blocks_ok'] = len({r['eb'] for r in ok})
res['not_ok'] = [(r['star'], r['eb'], r['nu'], r['status']) for r in rows if r['status'] != 'ok']
res['inconsistent_sideband'] = [(r['star'], r['eb'], r['nu']) for r in ok if not r['consistent']]
res['multi_lo'] = [(r['star'], r['eb']) for r in ok if r['n_lo_values'] > 1]
res['dsb'] = sorted({(r['star'], r['eb'], r['receiver_band'], r['receiver_sideband']) for r in ok if r['receiver_sideband'] == 'DSB'})
res['bands'] = collections.Counter(r['receiver_band'] for r in ok)
json.dump(dict(summary=res, rows=rows), open(os.path.join(OUT, 'c4_lo1.json'), 'w'), indent=1, default=str)
keys = ['kind', 'set', 'star', 'eb', 'nu', 'T', 'attributed', 'status', 'receiver_band', 'receiver_sideband', 'lo1',
        'sideband', 'IF', 'nu_img', 'img_line', 'p_img_line', 'img_other', 'p_img_other']
with open(os.path.join(OUT, 'c4_lo1.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=keys, extrasaction='ignore'); w.writeheader()
    for r in rows:
        w.writerow({k: (round(r[k], 6) if isinstance(r.get(k), float) else r.get(k)) for k in keys})
print(json.dumps(res, indent=1, default=str))
