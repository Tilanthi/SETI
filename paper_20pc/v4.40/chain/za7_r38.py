#!/usr/bin/env python3
r"""Round 3814 (r38-S1, plan A16 + A17).  -> numbers/survey_numbers_round3814.tex, za7_r38.json

A16 THE STATIONARY TRACK'S MOTION IN THE REPEAT BLOCKS READ.  The repeat test holds the crossing's frequency fixed in
the star's frame; converted to the telescope frame it drifts by Earth's motion.  Over each separated block actually
read (repeat_r37's BLK: r37inputs/A1/repeat_epoch_readings_stationary.csv, separated and not bad-weight) the track
moves |drift| x block length / channel width channels.  The referee's 40 Hz/s x 1.5 h / 122 kHz = 1.8 channels is a
combination that does not occur: no repeat block read has 122 kHz channels, and the longest lasts ~1.2 h.  Printed:
the largest motion, the drift, length and channel width of that block, the narrowest channel and the longest block.
A17 BARNARD'S STAR AND WOLF 359.  numbers_v410.py prints each star's limit range as the smallest and largest EIRP90
over ALL of its catalogue windows (\EirpNinetyBarnLo/Hi, \EirpNinetyWolfLo/Hi).  Generated here: the number of windows,
blocks and spectral windows per block, the frequency span, and that the spread follows the windows' noise (the ratio
of the largest to the smallest limit against that of the noise).

ASSERTIONS (--drive N):
  T1 the block set and the extremes are repeat_r37's (\YaNSepBlockRead, \YaTrkDriftLo/Hi, \YaTrkSpanMax) (drive 1)
  T2 every block's stored channel span equals |drift| x duration / channel width to 0.01 channel (drive 2)
  B1 the range ends are numbers_v410's printed macros (drive 3: one window dropped)
  B2 every window of each star is coarse (Class B), and the limit ratio follows the noise ratio to 5 per cent (drive 4)
    python3 za7_r38.py [--drive N]
"""
import csv
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CHAIN = os.environ.get('ZA_CHAIN', HERE)
OUTD = os.environ.get('ZA_OUT', CHAIN)
ROUND = 3814
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else None
FAIL, M, REC = [], {}, {}


def ck(label, ok, detail=''):
    print('  %-80s %s  %s' % (label[:80], 'PASS' if ok else 'FAIL', detail))
    if not ok:
        FAIL.append(label.split()[0])


def m(k, v, meaning=''):
    assert k.startswith('Za') and k.isalpha() and k not in M, k
    M[k] = (v, meaning)


def tvl(name):
    pat = re.compile(r'\\(?:new|renew|provide)command\{\\%s\}\{((?:[^{}]|\{[^{}]*\})*)\}' % name)
    vals = set()
    nd = os.path.join(CHAIN, 'numbers')
    for f in sorted(os.listdir(nd)):
        if f.startswith('survey_numbers') and f.endswith('.tex') and '_drive' not in f and 'round381' not in f:
            vals |= set(v for v in pat.findall(open(os.path.join(nd, f), errors='ignore').read()) if v)
    assert len(vals) == 1, (name, vals)
    return next(iter(vals))


def tvl_opt(name):
    try:
        return tvl(name)
    except AssertionError:
        return None


# ====================================================================== A16
BLK = [r for r in csv.DictReader(open(os.path.join(CHAIN, 'r37inputs/A1/repeat_epoch_readings_stationary.csv')))
       if r['separated'] == 'True' and r['bad_weight'] == 'False']
if DRIVE == 1:
    BLK = BLK[1:]
mv = []
for r in BLK:
    d, t, cw = abs(float(r['stat_track_drift_Hz_s'])), float(r['dur_s']), float(r['chanw_Hz'])
    mv.append(dict(cid=r['cid'], star=r['star'], eb=r['eb'], drift=d, dur_s=t, chanw=cw, chan=d * t / cw,
                   stored=abs(float(r['stat_track_chan_span'])) + (0.05 if DRIVE == 2 and r is BLK[0] else 0.0)))
ck('T1 the blocks and extremes are repeat_r37\'s',
   len(BLK) == int(tvl('YaNSepBlockRead')) and '%.0f' % min(x['drift'] for x in mv) == tvl('YaTrkDriftLo')
   and '%.0f' % max(x['drift'] for x in mv) == tvl('YaTrkDriftHi')
   and '%.1f' % max(x['stored'] for x in mv) == tvl('YaTrkSpanMax'), '%d blocks' % len(BLK))
_dev = max(abs(x['chan'] - x['stored']) for x in mv)
ck('T2 every stored span = |drift| x duration / channel width (to 0.01 channel)', _dev < 0.01, 'max dev %.4f' % _dev)
big = max(mv, key=lambda x: x['chan'])
fast = max(mv, key=lambda x: x['drift'])
# twin of \YaNSepBlockRead: m('ZaTrkNBlk', '%d' % len(mv), 'separated repeat blocks read on the stationary track')
m('ZaTrkChanMax', '%.1f' % big['chan'], 'largest motion of the stationary track in a block, channels')
m('ZaTrkMaxDrift', '%.0f' % big['drift'], 'that block: drift, Hz/s')
m('ZaTrkMaxHours', '%.1f' % (big['dur_s'] / 3600.0), 'that block: length, h')
m('ZaTrkMaxChanKHz', '%.0f' % (big['chanw'] / 1e3), 'that block: channel width, kHz')
m('ZaTrkFastChan', '%.2f' % fast['chan'], 'the fastest-drifting block: motion, channels')
m('ZaTrkFastHours', '%.1f' % (fast['dur_s'] / 3600.0), 'the fastest-drifting block: length, h')
m('ZaTrkFastChanKHz', '%.0f' % (fast['chanw'] / 1e3), 'the fastest-drifting block: channel width, kHz')
m('ZaTrkChanwMinKHz', '%.0f' % (min(x['chanw'] for x in mv) / 1e3), 'narrowest channel among the blocks read, kHz')
m('ZaTrkDurMaxHours', '%.1f' % (max(x['dur_s'] for x in mv) / 3600.0), 'longest block read, h')
REC['a16'] = dict(n=len(mv), largest=big, fastest=fast, chanw_min=min(x['chanw'] for x in mv),
                  dur_max_s=max(x['dur_s'] for x in mv))

# ====================================================================== A17
CAT = list(csv.DictReader(open(os.path.join(CHAIN, 'per_target_results_v3.99.csv'))))
NEAREST = {'Barn': 'NAME Barnards star', 'Wolf': 'Wolf 359'}
for tag, nm in sorted(NEAREST.items()):
    rs = [r for r in CAT if r['star_name'] == nm]
    if DRIVE == 3 and tag == 'Barn':
        rs = sorted(rs, key=lambda r: float(r['eirp_p90_adopted_W']))[1:]     # the deepest window lost
    e = [float(r['eirp_p90_adopted_W']) for r in rs]
    rms = [float(r['rms_mJy']) for r in rs]
    blocks = sorted({r['eb'] for r in rs})
    spw_per = sorted({sum(1 for r in rs if r['eb'] == b) for b in blocks})
    f = [float(x) for r in rs for x in (r['flo_GHz'], r['fhi_GHz'])]

    def sci(x):
        ex = int(math.floor(math.log10(x)))
        return r'%.1f\times10^{%d}' % (x / 10 ** ex, ex)
    # r39-I: \\EirpNinety*Lo/Hi are no longer printed (the D-SIGN \\Za*DLo/Hi below are) and retire_macros removes
    #   them after the build, so B1 compares with numbers_v410's printed macro only while it exists and always with the
    #   catalogue's own windows of the star (independent of the drive)
    _ref = [float(r['eirp_p90_adopted_W']) for r in CAT if r['star_name'] == nm]
    _lo, _hi = tvl_opt('EirpNinety%sLo' % tag), tvl_opt('EirpNinety%sHi' % tag)
    ck('B1 %s: the range ends are the catalogue\'s windows of the star (and numbers_v410\'s \\EirpNinety%sLo/Hi while '
       'printed)' % (nm, tag),
       min(e) == min(_ref) and max(e) == max(_ref) and (_lo is None or sci(min(e)) == _lo)
       and (_hi is None or sci(max(e)) == _hi), '%s-%s' % (sci(min(e)), sci(max(e))))
    rr_e, rr_n = max(e) / min(e), max(rms) / min(rms)
    dec = [float(r['eta_decor_retained']) for r in rs]
    rr_d = max(dec) / min(dec)
    px = [float(r['eta_px_retained']) for r in rs]
    kk = [ei * di * pi / ni for ei, di, pi, ni in zip(e, dec, px, rms)]
    if DRIVE == 4:
        kk[0] *= 1.05
    ck('B2 %s: every window coarse; each limit is its noise over its decorrelation and position factors times one '
       'constant (to 1 per cent), so the range is set by those' % nm,
       all(r['search_class'] == 'B' for r in rs) and max(kk) / min(kk) < 1.01,
       '%d windows, %d blocks; limit ratio %.3f, noise ratio %.3f, decorrelation ratio %.3f, constant spread %.4f'
       % (len(rs), len(blocks), rr_e, rr_n, rr_d, max(kk) / min(kk)))
    m('Za%sPxPct' % tag, '%.0f' % (100 * (max(px) / min(px) - 1)), '%s: spread of the position factor, per cent' % nm)
    m('Za%sDecorPct' % tag, '%.0f' % (100 * (rr_d - 1)), '%s: spread of the decorrelation factor between its blocks, '
      'per cent' % nm)
    m('Za%sNWin' % tag, '%d' % len(rs), '%s: coarse windows' % nm)
    m('Za%sNBlk' % tag, '%d' % len(blocks), '%s: blocks' % nm)
    m('Za%sNSpw' % tag, '%d' % spw_per[0] if len(spw_per) == 1 else '%d-%d' % (spw_per[0], spw_per[-1]),
      '%s: spectral windows per block' % nm)
    m('Za%sFreqLo' % tag, '%.0f' % math.floor(min(f)), '%s: lowest frequency, GHz' % nm)
    m('Za%sFreqHi' % tag, '%.0f' % math.ceil(max(f)), '%s: highest frequency, GHz' % nm)
    m('Za%sNoiseRatio' % tag, '%.2f' % rr_n, '%s: largest / smallest window noise' % nm)
    # r39-I (decision D-SIGN): the range on the windows read at or near the star, each at its D-SIGN limit
    #   (dsign_r39.row_factor: x1 as published, x noise ratio re-extracted, /R where 0.5 <= R < 0.9; excluded none)
    import dsign_r39 as _DS
    _ed = [float(r['eirp_p90_adopted_W']) * _DS.row_factor(r) for r in rs if _DS.row_factor(r) is not None]
    m('Za%sDLo' % tag, sci(min(_ed)), '%s: D-SIGN 90 per cent recovery power, deepest coarse window (W)' % nm)
    m('Za%sDHi' % tag, sci(max(_ed)), '%s: D-SIGN 90 per cent recovery power, shallowest coarse window (W)' % nm)
    m('Za%sDNWin' % tag, '%d' % len(_ed), '%s: windows read at or near the star' % nm)
    REC['a17_' + tag] = dict(n=len(rs), blocks=blocks, eirp=e, rms=rms, eta_decor=dec, ratio_eirp=rr_e, ratio_noise=rr_n,
                            ratio_decor=rr_d)

if FAIL:
    print('\nFAILED: %s' % ', '.join(FAIL))
    sys.exit(1)
if DRIVE is not None:
    print('za7_r38: drive %d passed every check -- it did NOT fire' % DRIVE)
    sys.exit(0)
os.makedirs(os.path.join(OUTD, 'numbers'), exist_ok=True)
with open(os.path.join(OUTD, 'numbers/survey_numbers_round3814.tex'), 'w') as fh:
    fh.write('%% GENERATED by za7_r38.py (round %d) -- do not hand-edit.\n' % ROUND)
    for k in sorted(M):
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, M[k][0], M[k][1]))
json.dump(dict(generated_by='za7_r38.py', round=ROUND, macros={k: dict(value=v, meaning=mm) for k, (v, mm) in M.items()},
               **REC), open(os.path.join(OUTD, 'za7_r38.json'), 'w'), indent=1, default=float)
print('za7_r38: %d macros -> numbers/survey_numbers_round3814.tex' % len(M))
