import numpy as np, sys, glob, os, json
rec, mine = sys.argv[1], sys.argv[2]
out = {}
for f in sorted(glob.glob(mine + '/*_srcspec.npz')):
    b = os.path.basename(f); r = os.path.join(rec, b)
    if not os.path.exists(r):
        continue
    a, z = np.load(f), np.load(r)
    d = {}
    for k in ('I_star', 'W', 'times', 'freqs'):
        if a[k].shape != z[k].shape:
            d[k] = 'shape %s vs %s' % (a[k].shape, z[k].shape); continue
        den = np.nanmax(np.abs(z[k])) or 1
        d[k] = float(np.nanmax(np.abs(a[k] - z[k])) / den)
    for k in ('l_star', 'm_star'):
        d[k + '_mas'] = float(abs(a[k] - z[k]) * 206264806.2)
    s1, s2 = b.replace('_srcspec', '_search'), b.replace('_srcspec', '_search')
    if os.path.exists(os.path.join(mine, s1)) and os.path.exists(os.path.join(rec, s2)):
        x, y = np.load(os.path.join(mine, s1)), np.load(os.path.join(rec, s2))
        if x['best_src'].shape == y['best_src'].shape:
            d['Tstar_mine'] = float(x['best_src'][0].max()); d['Tstar_rec'] = float(y['best_src'][0].max())
            d['profile_maxabsdiff'] = float(np.nanmax(np.abs(x['best_src'][0] - y['best_src'][0])))
    out[b] = d
print(json.dumps(out, indent=1))
