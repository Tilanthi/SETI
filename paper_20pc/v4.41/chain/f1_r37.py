#!/usr/bin/env python3
r"""f1_r37.py -- round 3775 (v4.37, r37-F1: the fix pass after the first fresh referee report E1).

New numbers the E1 fixes print, each from a record the chain already builds (nothing typed), plus closure checks that
make the arithmetic the referee could not reconcile visible and asserted.  Prefix \Ff (fresh; no chain macro starts so).

Macros (numbers/survey_numbers_round3775.tex):
  \FfGridMinP      the smallest P of the 8 rule x field x mask readings, four decimals (rulegrid_r37.json; M1: the
                   reader can check 8 x it = \YdGridBonf, which the 3-decimal \YdGridMinP does not allow)
  \FfSixNSevenM    of the six weaker cells, how many lie in 7 m (ACA) blocks (archive_meta_v381.json array; M2)
  \FfSysNTransfer  bounded systems whose limit takes the class factor from injected windows like their own
                   (sens_r28 basis 'interpolated', position not conditional; M6g)
  \FfSysNInjIn     bounded systems whose best window was itself injected (basis 'measured', not conditional)
  \FfSysNInjCond   daggered systems whose position is conditional (outside the median and counts)
  \FfSxSigComb     61 Vir: the noise (mJy per channel) of the separated repeat blocks combined at the cell,
                   S / T_pers (recur_v411 record + recurcols_v411.json; M4)
  \FfRhoTwoA, \FfRhoFourA  rho_2, rho_4 to three figures (inject_r29.json; minor 20), so kappa x rho prints
                   \IjFacNTwo / \IjFacNFour
  \FfRhoPassLo, \FfRhoPassHi  (Re/sigma)/T* over the positive visibility responses (vis_r37.json; C3)
  \FfMethDvHD, \FfMethDvEta, \FfMethDvHDtwo  star-frame offsets (km/s) of the other three CH3OH/DCO+/N2H+ matches
                   with E_u <= \McEuMax (HD 69830, eta Crv, HD 202628; r37inputs/A5 crossings + frozen Splatalogue; C12)
Closure checks (fail the build):
  K1 8 x unrounded min P prints \YdGridBonf and the min prints \YdGridMinP
  K2 \TlNCross = \CsNCross + \HoNCross + \CeNTailCross (the telluric check covers main sample, reserved blocks and the
     two later archival crossings toward HD 14055; M6a)
  K3 \TjNPair = \OpObsPair + \OpNTailPair and \OpObsSep <= \OpObsOpen <= \OpObsPair (M6b)
  K4 \FfSysNTransfer + \FfSysNInjIn + \NgNExtrapSysBnd = \NSysALimSum; \FfSysNTransfer + \FfSysNInjIn = \YeDispNSys;
     \FfSysNInjIn + \FfSysNInjCond = \YeDagNSys (M6g)
  K5 S / \FfSxSigComb reproduces \YaSxTPers to its printed precision
  K6 kappa x rho_N (printed digits) = \IjFacNTwo / \IjFacNFour
  K7 the CH3OH/DCO+/N2H+ matches number \YeMethNMatch and beta Pic's offset is \YeBpicMethDv
  K7b every match is CH3OH; K8 the six weaker cells are \YdSixN and every one has a known array; K9 positive
     responses = \YdVisNPass
Usage: python3 f1_r37.py [--chain DIR] [--out DIR] [--drive N]   (a drive perturbs one input; writes *_driveN only)
"""
import csv
import json
import math
import os
import re
import statistics
import sys

sys.dont_write_bytecode = True
ARGS = sys.argv[1:]


def arg(k, d=None):
    return ARGS[ARGS.index(k) + 1] if k in ARGS else d


HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.abspath(arg('--chain', HERE))
OUTD = os.path.abspath(arg('--out', CH))
DRIVE = int(arg('--drive', '0'))
ROUND = 3775
sys.path.insert(0, CH)
J = lambda p: json.load(open(os.path.join(CH, p)))  # noqa: E731
FAIL, M = [], {}
C_KMS = 299792.458


def ck(label, ok, detail=''):
    print('  %-74s %s  %s' % (label[:74], 'PASS' if ok else 'FAIL', detail))
    if not ok:
        FAIL.append(label.split()[0])


def m(k, v, meaning):
    assert k.isalpha() and k.startswith('Ff') and k not in M, k
    M[k] = (v, meaning)


_LAYER = None


def tv(name):
    """\\name in the chain's macro layer (every numbers/survey_numbers_round*.tex except this round's)."""
    global _LAYER
    if _LAYER is None:
        _LAYER = {}
        pat = re.compile(r'\\(?:new|renew|provide)command\{\\([A-Za-z]+)\}\{((?:[^{}]|\{[^{}]*\})*)\}')
        nd = os.path.join(CH, 'numbers')
        for f in sorted(os.listdir(nd)):
            if f.startswith('survey_numbers') and f.endswith('.tex') and '_drive' not in f \
                    and 'round%d' % ROUND not in f:
                for k, v in pat.findall(open(os.path.join(nd, f), errors='ignore').read()):
                    _LAYER[k] = v
    return _LAYER[name]


def sgn(x, fmt='%.1f'):
    s = fmt % x
    return ('$+$' + s) if x >= 0 else ('$-$' + s.lstrip('-'))


# ---------------------------------------------------------------- M1 the joint correction
RG = J('rulegrid_r37.json')
pmin = RG['pmin']
if DRIVE == 1:
    pmin *= 1.2
n = len(RG['grid'])
ck('K1 min P x %d prints \\YdGridBonf; the min prints \\YdGridMinP' % n,
   '%.2f' % (n * pmin) == tv('YdGridBonf') and '%.3f' % pmin == tv('YdGridMinP') and '%d' % n == tv('YdGridN'),
   'min %.5f x %d = %.4f -> %s (printed min %s)' % (pmin, n, n * pmin, tv('YdGridBonf'), tv('YdGridMinP')))
m('FfGridMinP', '%.4f' % pmin, 'smallest P of the %d readings (%s), four decimals' % (n, RG['min']))

# ---------------------------------------------------------------- M2 the six weaker cells by array
SIX = J('r37inputs/A4/six_cells_A4.json')
ARR = J('archive_meta_v381.json')['ebs']
arr = [ARR.get(x['eb'], {}).get('array', '') for x in SIX]
if DRIVE == 8:
    arr[0] = ''
ck('K8 the six weaker cells are \\YdSixN and each has a recorded array',
   '%d' % len(SIX) == tv('YdSixN') and all(a in ('7m', '12m') for a in arr), str(arr))
m('FfSixNSevenM', '%d' % sum(a == '7m' for a in arr), 'weaker cells in 7 m (ACA) blocks')

# ---------------------------------------------------------------- M6a, M6b closures
_t = int(tv('CsNCross')) + int(tv('HoNCross')) + int(tv('CeNTailCross')) + (1 if DRIVE == 2 else 0)
ck('K2 \\TlNCross = main sample + reserved + the later archival crossings toward HD 14055',
   _t == int(tv('TlNCross')), '%s + %s + %s = %d vs %s' % (tv('CsNCross'), tv('HoNCross'), tv('CeNTailCross'), _t,
                                                          tv('TlNCross')))
ck('K3 Table pairs = main-sample pairs + pairs with a later archival member; separated <= open <= pairs',
   int(tv('TjNPair')) == int(tv('OpObsPair')) + int(tv('OpNTailPair')) + (1 if DRIVE == 3 else 0)
   and int(tv('OpObsSep')) <= int(tv('OpObsOpen')) <= int(tv('OpObsPair')),
   '%s = %s + %s; sep %s open %s' % (tv('TjNPair'), tv('OpObsPair'), tv('OpNTailPair'), tv('OpObsSep'),
                                     tv('OpObsOpen')))

# ---------------------------------------------------------------- M6g the system partition
import posflag_r31  # noqa: E402
SY = list(csv.DictReader(open(os.path.join(CH, 'sens_r28_systems.csv'))))
bnd = [r for r in SY if not posflag_r31.is_cond(r['system'])]
ntr = sum(r['basis'] == 'interpolated' for r in bnd)
nin = sum(r['basis'] == 'measured' for r in bnd)
nex = sum(r['basis'] == 'extrapolated' for r in bnd)
ncd = sum(r['basis'] == 'measured' for r in SY if posflag_r31.is_cond(r['system']))
if DRIVE == 4:
    ntr += 1
ck('K4 bounded systems = transferred + injected + extrapolated; inside-range = \\YeDispNSys; daggers = \\YeDagNSys',
   ntr + nin + nex == len(bnd) == int(tv('NSysALimSum')) and nex == int(tv('NgNExtrapSysBnd'))
   and ntr + nin == int(tv('YeDispNSys')) and nin + ncd == int(tv('YeDagNSys')),
   '%d + %d + %d = %d (NSysALimSum %s); daggers %d + %d (YeDagNSys %s)'
   % (ntr, nin, nex, len(bnd), tv('NSysALimSum'), nin, ncd, tv('YeDagNSys')))
m('FfSysNTransfer', '%d' % ntr, 'bounded systems transferred from injected windows like their own')
m('FfSysNInjIn', '%d' % nin, 'bounded systems whose best window was itself injected')
m('FfSysNInjCond', '%d' % ncd, 'daggered systems with a conditional position')

# ---------------------------------------------------------------- M4 61 Vir: the combined repeat noise
RC = J('recurcols_v411.json')
RR = J('r10inputs/recur_v411.json')['crossings']
key = [k for k in RC if k != '_doc' and '%.6f' % float(k.split('|')[1]) == tv('RcSxFreq')]
assert len(key) == 1, key
sx = [c for c in RR.values() if c['eb'] == key[0].split('|')[0]
      and abs(c['discovery']['f_chan_GHz'] - float(key[0].split('|')[1])) < 1e-5]
assert len(sx) == 1, len(sx)
S = sx[0]['discovery']['amp_mJy']
Tp = RC[key[0]]['T_pers_full'] * (1.1 if DRIVE == 5 else 1.0)
sig = S / Tp
# independent route: inverse-variance combination of the separated blocks' own noise at the cell
_sep = [b for b in sx[0]['blocks'] if b.get('status') == 'ok' and not b.get('bad_weight_product')
        and abs(b['sep_from_discovery_h']) > 24.0 * float(tv('EpSep'))]
_sig2 = 1.0 / math.sqrt(sum(1.0 / b['sig_mJy'] ** 2 for b in _sep))
ck('K5 61 Vir: S / T_pers prints \\YaSxTPers back, and equals the inverse-variance noise of its separated blocks',
   '%.2f' % (S / sig) == tv('YaSxTPers') and abs(_sig2 / sig - 1.0) < 0.01
   and '%d' % len(_sep) == '%d' % RC[key[0]]['n_rep'],
   'S %.2f mJy, T_pers %.3f -> sigma %.4f mJy; %d separated blocks combine to %.4f; discovery sigma %.2f mJy'
   % (S, Tp, sig, len(_sep), _sig2, sx[0]['discovery']['sig_mJy']))
m('FfSxSigComb', '%.1f' % sig, '61 Vir: noise of the separated repeat blocks combined at the cell (mJy), S/T_pers')

# ---------------------------------------------------------------- minor 20 rho_2, rho_4 to three figures
INJ = J('inject_r29.json')
K = J('sens_r11.json')['p90']
r2, r4 = INJ['rho']['A2'], INJ['rho']['A4']
if DRIVE == 6:
    r2 += 0.01
ok6 = ('%.2f' % (round(K, 3) * round(r2, 3)) == tv('IjFacNTwo') and '%.2f' % (round(K, 3) * round(r4, 3))
       == tv('IjFacNFour') and '%.2f' % r2 == tv('IjRatioNTwo') and '%.2f' % r4 == tv('IjRatioNFour'))
ck('K6 kappa x rho_2 / rho_4 at their printed digits = \\IjFacNTwo / \\IjFacNFour', ok6,
   '%.3f x %.3f = %.4f (%s); x %.3f = %.4f (%s)' % (K, r2, round(K, 3) * round(r2, 3), tv('IjFacNTwo'), r4,
                                                    round(K, 3) * round(r4, 3), tv('IjFacNFour')))
m('FfRhoTwoA', '%.3f' % r2, 'rho_2, three figures')
m('FfRhoFourA', '%.3f' % r4, 'rho_4, three figures')

# ---------------------------------------------------------------- C3 compactness of the positive responses
V = J('vis_r37.json')
rp = [r['rho'] for r in V['rows'] if r.get('positive_response')]
ck('K9 positive responses = \\YdVisNPass', '%d' % len(rp) == tv('YdVisNPass'), '%d' % len(rp))
m('FfRhoPassLo', '%.2f' % min(rp), 'smallest (Re/sigma)/T* among the positive responses')
m('FfRhoPassHi', '%.2f' % max(rp), 'largest (Re/sigma)/T* among the positive responses')

# ---------------------------------------------------------------- C12 the four CH3OH / DCO+ / N2H+ matches
FZ = J('r37inputs/A5/splat_ch3oh_frozen_a5.json')
EUCUT = float(tv('McEuMax'))
HALF = float(tv('MaskHalfKms'))
low = [L for L in FZ['lines'] if L['eu'] <= EUCUT]
X = list(csv.DictReader(open(os.path.join(CH, 'r37inputs/A5/crossings_all_a5.csv'))))
best = {}
for x in X:
    if x['attributed'] != 'False' or not x['nu_star']:
        continue
    nu = float(x['nu_star'])
    for L in low:
        dv = C_KMS * (nu - L['f']) / L['f']
        if abs(dv) <= HALF:
            k = (x['set'], x['eb'], round(nu, 6))
            if k not in best or abs(dv) < abs(best[k][1]):
                best[k] = (x, dv, L)
if DRIVE == 7:
    best.pop(sorted(best)[0])
byname = {}
for k, (x, dv, L) in best.items():
    nm = re.sub(r'[\s~*$]', '', x['display'] or x['star']).lower()
    byname.setdefault(nm, []).append((dv, L))
want = {'betpic': None, 'hd69830': 'FfMethDvHD', 'etacrv': 'FfMethDvEta', 'hd202628': 'FfMethDvHDtwo'}
_bp = byname.get('\\betapic') or byname.get('betapic') or byname.get('betpic') or []
ck('K7 CH3OH/DCO+/N2H+ matches (E_u <= cut, nearest per crossing) = \\YeMethNMatch; beta Pic offset = \\YeBpicMethDv',
   '%d' % len(best) == tv('YeMethNMatch') and len(_bp) == 1 and sgn(_bp[0][0]) == tv('YeBpicMethDv')
   and all(len(byname.get(w, [])) == 1 for w in want if w != 'betpic'),
   '; '.join('%s %+.1f %s Eu %.0f' % (k, v[0][0], v[0][1]['qn'], v[0][1]['eu']) for k, v in sorted(byname.items())))
for w, mac in want.items():
    if mac and byname.get(w):
        m(mac, sgn(byname[w][0][0]), '%s: star-frame offset (km/s) from %s %s (E_u %.0f K)'
          % (w, byname[w][0][1]['name'], byname[w][0][1]['qn'], byname[w][0][1]['eu']))
_sp = {L['name'].split()[0] for v in byname.values() for _d, L in v}
ck('K7b every match is a CH3OH transition (the text says so)', _sp == {'CH3OH'}, str(sorted(_sp)))

# ---------------------------------------------------------------- write
suf = '_drive%d' % DRIVE if DRIVE else ''
os.makedirs(os.path.join(OUTD, 'numbers'), exist_ok=True)
assert ROUND == 3775
out = os.path.join(OUTD, 'numbers/survey_numbers_round3775' + suf + '.tex')   # r37-I: literal (numbers_check)
with open(out, 'w') as fh:
    fh.write('%% GENERATED by f1_r37.py (round %d) -- do not hand-edit.\n' % ROUND)
    fh.write('%% r37-F1: numbers the E1 fixes print (joint correction digits, weaker cells by array, system partition,\n'
             '%% 61 Vir combined repeat noise, rho_2/rho_4, compactness of positive responses, CH3OH offsets).\n')
    for k, (v, mean) in M.items():
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, v, mean))
json.dump({k: dict(value=v, meaning=mm, source='f1_r37.py') for k, (v, mm) in M.items()},
          open(os.path.join(OUTD, 'f1_r37%s.json' % suf), 'w'), indent=1)
print('f1_r37: %d macros -> %s; %d check(s) failed %s' % (len(M), out, len(FAIL), FAIL))
if FAIL:
    print('FAILED: ' + ' '.join(FAIL))
    sys.exit(1)
