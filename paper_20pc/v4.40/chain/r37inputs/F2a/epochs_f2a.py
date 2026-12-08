"""F2a (M3c): each block's own first-integration time from its extracted products (srcspec 'times', MJD seconds),
and a check that the extraction position was propagated to the block's own epoch (t1_ra/t1_dec = Gaia 2016.0 + PM x
(median integration time - 2016.0)), against the catalogue's epoch_mjd (block / ous)."""
import csv, glob, os, re, sys, json, collections
import numpy as np
from astropy.time import Time
ROOT = '/data/work/astra-pa/SETI/targets'
EB = list(csv.DictReader(open('dep/catalogues/execution_blocks.csv')))
idx = collections.defaultdict(list)
for f in glob.glob(ROOT + '/*/products/*_srcspec.npz'):
    b = os.path.basename(f)
    if '_inj' in b:
        continue
    idx['_'.join(b.split('_')[:3])].append(f)
RM = {r['name'].replace(' ', '').lower(): r for r in csv.DictReader(open('ranked_master40pc.csv'))}
J2016 = Time(2016.0, format='jyear').mjd
out = []
for r in EB:
    eb = r['eb']
    fs = idx.get(eb, [])
    rec = dict(eb=eb, epoch_mjd_cat=r['epoch_mjd'], epoch_source=r['epoch_source'], set_name=r['set_name'],
               n_files=len(fs))
    if not fs:
        out.append(rec); continue
    t0s, tm, pos = [], [], []
    for f in fs:
        z = np.load(f, allow_pickle=True)
        t = np.asarray(z['times'], float) / 86400.0
        if t.size == 0: continue
        t0s.append(t.min()); tm.append(float(np.median(t)))
        pos.append((str(z['star_name']), float(z['t1_ra']), float(z['t1_dec']), float(np.median(t))))
    if not t0s:
        out.append(rec); continue
    rec['first_int_mjd'] = min(t0s)
    rec['first_int_spread_s'] = (max(t0s) - min(t0s)) * 86400
    rec['median_int_mjd_range'] = (min(tm), max(tm))
    # position check
    res_own, res_cat = [], []
    for nm, ra, de, tmed in pos:
        key = re.sub(r'\s*\[.*', '', nm).replace(' ', '').lower()
        g = RM.get(key)
        sid = re.search(r'\[(\d{5,})\]', nm)
        if sid:   # the Gaia source-id suffix in the target name decides between components
            gs = [x for x in RM.values() if x.get('gaia_source_id', '').endswith(sid.group(1))]
            if len(gs) == 1:
                g = gs[0]
        if not g or not g['pmra']: continue
        pmra, pmde = float(g['pmra']), float(g['pmdec'])
        ra0, de0 = float(g['ra']), float(g['dec'])
        for tt, lst in ((tmed, res_own), (float(r['epoch_mjd']) if r['epoch_mjd'] else None, res_cat)):
            if tt is None: continue
            dy = (tt - J2016) / 365.25
            pra = ra0 + pmra * dy / 3.6e6 / np.cos(np.radians(de0))
            pde = de0 + pmde * dy / 3.6e6
            lst.append(float(np.hypot((ra - pra) * np.cos(np.radians(de0)), de - pde) * 3.6e6))  # mas
    if res_own:
        rec['pos_resid_own_mas'] = max(res_own); rec['pos_resid_cat_mas'] = max(res_cat) if res_cat else None
        rec['pm_masyr'] = None
    out.append(rec)
json.dump(out, open('epochs_f2a.json', 'w'), indent=1)
with open('block_first_integration_f2a.csv', 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['eb', 'first_integration_mjd', 'first_integration_utc', 'median_integration_mjd', 'n_products',
                'extraction_position_resid_mas', 'catalogue_epoch_mjd_v436', 'catalogue_epoch_source_v436'])
    for o in out:
        if 'first_int_mjd' not in o:
            w.writerow([o['eb'], '', '', '', 0, '', o['epoch_mjd_cat'], o['epoch_source']]); continue
        w.writerow([o['eb'], '%.6f' % o['first_int_mjd'], Time(o['first_int_mjd'], format='mjd', scale='utc').isot[:19],
                    '%.6f' % o['median_int_mjd_range'][0], o['n_files'],
                    '' if o.get('pos_resid_own_mas') is None else '%.2f' % o['pos_resid_own_mas'],
                    o['epoch_mjd_cat'], o['epoch_source']])
have = [o for o in out if 'first_int_mjd' in o]
print('blocks', len(out), 'with products', len(have))
d = [(o['first_int_mjd'] - float(o['epoch_mjd_cat'])) for o in have if o['epoch_mjd_cat']]
for src in ('block', 'ous'):
    dd = np.array([(o['first_int_mjd'] - float(o['epoch_mjd_cat'])) for o in have if o['epoch_source'] == src])
    print(src, len(dd), 'abs diff days: median %.4f max %.3f; >1 d: %d' % (np.median(abs(dd)), abs(dd).max(), (abs(dd) > 1).sum()))
pc = [o for o in have if 'pos_resid_own_mas' in o]
print('pos check', len(pc), 'own-epoch resid max mas %.2f median %.2f' % (max(o['pos_resid_own_mas'] for o in pc), np.median([o['pos_resid_own_mas'] for o in pc])))
print('cat-epoch resid: max %.1f' % max(o['pos_resid_cat_mas'] or 0 for o in pc))
