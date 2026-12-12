#!/usr/bin/env python3
"""P1 r42: validation numbers of the WP-A3 chain -> validation.json (macros read by pa_r42.py) + the comparison tables.
Run on hyd-astra (needs the pilot products, the record products and the comparison runs):
  p1_validation.py P1_ROOT OUT_DIR
 (1) old sign at the stored position reproduces the stored products (7 m X78cd, 12 m X14c1: repro/ vs record);
 (2) CASA-ft 1 Jy point source at the true position (injtest JSONs);
 (3) segmented = one-pass (SEGTEST vs X78cd one-pass), lean legacy = full record replay (LEGTEST vs chi01 Ori);
 (4) ruling R1: online flags, r40 lean EBs re-run with them (R1CHK vs r40/R1 products)."""
import glob, json, os, subprocess, sys
import numpy as np
P1, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
REC = {'A002_X1020da2_X78cd': '/data/work/astra-pa/SETI/targets/ALMA_J153702653-33192492_B6_EB_X78cd/products',
       'A002_X877e41_X14c1': '/data/work/astra-pa/SETI/targets/G_272-61B_B3/products'}
NOOF = {'A002_X1020da2_X78cd': P1 + '/noOF/GaiaDR36015967739554_A002_X1020da2_X78cd',
        'A002_X877e41_X14c1': P1 + '/noOF/G27261B_A002_X877e41_X14c1'}


def cmp(a, b, eb):
    r = subprocess.run([sys.executable, P1 + '/bin/p1_cmp.py', a, b, eb], capture_output=True, text=True)
    return json.loads(r.stdout)


V = {}
rep = {}
for eb, rd in REC.items():
    c = cmp(NOOF[eb] + '/repro/products', rd, eb)
    rep[eb] = c
V['repro'] = rep
dT = [v['max_dT_star'] for c in rep.values() for v in c.values() if isinstance(v, dict) and 'max_dT_star' in v]
dI = [v['max_dI'] / v['std_I'] for c in rep.values() for v in c.values() if isinstance(v, dict) and 'max_dI' in v]
inj = {}
for eb, d in NOOF.items():
    for f in glob.glob(d + '/injtest/injtest_*.json'):
        inj[eb] = json.load(open(f))
V['injtest'] = inj
seg = cmp(P1 + '/noOF/SEGTEST_A002_X1020da2_X78cd/products', NOOF['A002_X1020da2_X78cd'] + '/products', 'A002_X1020da2_X78cd')
leg = cmp(P1 + '/noOF/LEGTEST_A002_X74deb6_Xff1/products', P1 + '/noOF/chi01Ori_A002_X74deb6_Xff1/products', 'A002_X74deb6_Xff1')
V['segmented_vs_onepass'] = seg
V['leanlegacy_vs_fullreplay'] = leg
r1 = {}
for eb, rd in (('A002_Xfe62c1_X398', '/data/work/astra-pa/SETI/r40/R1/targets/GaiaDR36015967739554_A002_Xfe62c1_X398/products'),
               ('A002_Xd9398d_X322a', '/data/work/astra-pa/SETI/r40/R1/targets/LP73615_A002_Xd9398d_X322a/products')):
    r1[eb] = cmp(P1 + '/targets/R1CHK_%s/products' % eb, rd, eb)
V['online_flags_r1check'] = r1
ok = lambda c: [v for v in c.values() if isinstance(v, dict) and 'max_dT_star' in v]
r1T = max(v['max_dT_star'] for c in r1.values() for v in ok(c))
r1N = max(abs(v['rms'][0] / v['rms'][1] - 1) for c in r1.values() for v in ok(c))
segI = max(v['max_dI'] / v['std_I'] for v in ok(seg))
segT = max(abs(v['T_peak'][0] - v['T_peak'][1]) for v in ok(seg))
legT = max(v['max_dT_star'] for v in ok(leg))
mac = {
    'PaValReproNWin': dict(value=len(dT), meaning='windows (7 m and 12 m) where the old sign reproduces the stored product'),
    'PaValReproMaxDT': dict(value='%.0e' % max(dT) if max(dT) > 0 else '0', meaning='largest |Delta T| of that reproduction'),
    'PaValSevenFt': dict(value='%.4f' % inj['A002_X1020da2_X78cd']['I_star_median_Jy_sign+1'], meaning='7 m: recovered flux (Jy) of a 1 Jy point source at the true position'),
    'PaValTwelveFt': dict(value='%.4f' % inj['A002_X877e41_X14c1']['I_star_median_Jy_sign+1'], meaning='12 m: same'),
    'PaValSegMaxDI': dict(value='%.0e' % segI, meaning='segmented vs one-pass: largest star-spectrum difference in units of its rms'),
    'PaValSegMaxDTpk': dict(value='%.2f' % segT, meaning='segmented vs one-pass: largest change of a window peak T (7 m control annulus)'),
    'PaValLegMaxDT': dict(value='%.0e' % legT, meaning='lean vs full script replay: largest |Delta T|'),
    'PaOnlineMaxDT': dict(value='%.0e' % r1T if r1T > 0 else '0', meaning='ruling R1: largest |Delta T| with online flags (2 r40 EBs)'),
    'PaOnlineMaxNoisePct': dict(value='%.3f' % (100 * r1N), meaning='ruling R1: largest noise change with online flags, per cent'),
}
V['macros'] = mac
json.dump(V, open(os.path.join(OUT, 'validation.json'), 'w'), indent=1)
print(json.dumps(mac, indent=1))
