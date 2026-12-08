#!/usr/bin/env python3
r"""Round 3850 (r38, plan A10 / G5; W2 proposal wired by r38-I).  -> numbers/survey_numbers_round3850.tex, a10_r38.json

THE 61 VIR REPEAT BOUND STATED ABSOLUTELY FIRST.  The repeat test bounds a stationary emitter at the crossing's
stellar-frame frequency by (T_rep + trigger) times the combined repeat noise sigma_rep.  v4.37 printed only the ratio
of that bound to the MEASURED discovery peak S, (T_rep + 5)/T_pers with T_pers = S/sigma_rep (\YaSxFive).  Here the
same bound in mJy, from the same stationary-track ledger row as repeat_r37.py (r37inputs/A1/recurrence_tests_stationary.csv,
the unattributed 61 Vir crossing whose T_pers is \YaSxTPers):
  \ZwSxAbsMJy   (T_rep + \StageNullTrig) * S / T_pers, mJy
  \ZwSxAbsPct   the same as a percentage of S (= 100 * \YaSxFive to rounding)
  \ZwSxPeakMJy  the measured discovery peak S, mJy (= the fitted amplitude of Table tab:leader)

ASSERTIONS (--drive N):
  W1 exactly one ledger row is the field leader (61 Vir, unattributed, T_pers = \YaSxTPers to 0.005)     (drive 1)
  W2 the ratio equals the ledger's new_f5 and prints as \YaSxFive; T_rep prints as \YaSxTRep           (drive 2)
  W3 0 < bound < S, and S prints as the fitted amplitude of tab_leader_v437.tex                         (drive 3)
    python3 a10_r38.py [--drive N]
"""
import csv
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROUND = 3850
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else None
FAIL, M = [], {}


def ck(label, ok, detail=''):
    print('  %-80s %s  %s' % (label[:80], 'PASS' if ok else 'FAIL', detail))
    if not ok:
        FAIL.append(label.split()[0])


def m(k, v, meaning=''):
    assert k.startswith('Zw') and k.isalpha() and k not in M, k
    M[k] = (v, meaning)


def tvl(name):
    """the value of \\name in the macro layer (every round file but this one); exactly one distinct definition"""
    pat = re.compile(r'\\(?:new|renew|provide)command\{\\%s\}\{((?:[^{}]|\{[^{}]*\})*)\}' % name)
    vals = set()
    nd = os.path.join(HERE, 'numbers')
    for f in sorted(os.listdir(nd)):
        if f.startswith('survey_numbers') and f.endswith('.tex') and '_drive' not in f and 'round3850' not in f:
            vals |= set(v for v in pat.findall(open(os.path.join(nd, f), errors='ignore').read()) if v)
    assert len(vals) == 1, (name, vals)
    return next(iter(vals))


TPERS = float(tvl('YaSxTPers'))
TRIG = float(tvl('StageNullTrig'))
rows = [r for r in csv.DictReader(open(os.path.join(HERE, 'r37inputs/A1/recurrence_tests_stationary.csv')))
        if r['star'] == '61 Vir' and r['unattributed'] == 'True'
        and abs(float(r['new_T_pers']) - (TPERS + (1.0 if DRIVE == 1 else 0.0))) < 0.005]
ck('W1 exactly one ledger row is the 61 Vir field leader (T_pers = \\YaSxTPers)', len(rows) == 1, '%d rows' % len(rows))
if FAIL:
    print('\nFAILED: %s' % ', '.join(FAIL))
    sys.exit(1)
r = rows[0]
S, Tp, Tr = float(r['S_mJy']), float(r['new_T_pers']), float(r['new_T_rep'])
sig = S / Tp
absb = (Tr + TRIG) * sig
frac = (Tr + TRIG) / Tp + (0.01 if DRIVE == 2 else 0.0)
ck('W2 the fraction is the ledger\'s new_f5 and prints as \\YaSxFive; T_rep as \\YaSxTRep',
   abs(frac - float(r['new_f5'])) < 1e-4 and '%.2f' % frac == tvl('YaSxFive') and '%+.2f' % Tr == tvl('YaSxTRep'),
   'f %.5f, ledger %s, \\YaSxFive %s' % (frac, r['new_f5'], tvl('YaSxFive')))
_lead = open(os.path.join(HERE, 'tab_leader_v437.tex')).read()
_amp = re.search(r'Fitted amplitude \(mJy\) & ([0-9.]+) ', _lead)
_S = S * (1.1 if DRIVE == 3 else 1.0)
ck('W3 0 < bound < S, and S prints as Table tab:leader\'s fitted amplitude',
   0 < absb < _S and _amp is not None and _amp.group(1) == '%.1f' % _S,
   'bound %.2f mJy, S %.2f mJy, table %s' % (absb, _S, _amp.group(1) if _amp else None))
if FAIL:
    print('\nFAILED: %s' % ', '.join(FAIL))
    sys.exit(1)
if DRIVE is not None:
    print('a10_r38: drive %d passed every check -- it did NOT fire' % DRIVE)
    sys.exit(0)
# r38-I round 2 (review E2 m11): HD 14055's two stationary bounds in mJy, from the record repeat_r37 prints its
# fractions from (r37inputs/A1/hd14055_followup_stationary.json; \\YaHDFirstFrac / \\YaHDSecondFrac asserted)
_HDF = json.load(open(os.path.join(HERE, 'r37inputs', 'A1', 'hd14055_followup_stationary.json')))
for _e, _w in (('A', 'First'), ('B', 'Second')):
    _x = _HDF[_e]['stationary']
    _b = (_x['T_rep'] + TRIG) * _x['S_mJy'] / _x['T_pers']
    ck('W4 HD 14055 %s: (T_rep + trigger)/T_pers prints as \\YaHD%sFrac; bound = fraction x S' % (_w, _w),
       '%.2f' % ((_x['T_rep'] + TRIG) / _x['T_pers']) == tvl('YaHD%sFrac' % _w) and abs(_b - _x['f5'] * _x['S_mJy']) < 1e-6
       and 0 < _b < _x['S_mJy'], '%.2f mJy of %.2f' % (_b, _x['S_mJy']))
    m('ZwHd%sMJy' % _w, '%.1f' % _b, 'HD 14055 %s crossing: upper bound on a stationary emitter, mJy' % _w.lower())
if FAIL:
    print('\nFAILED: %s' % ', '.join(FAIL))
    sys.exit(1)
m('ZwSxAbsMJy', '%.1f' % absb, '61 Vir: upper bound on a stationary emitter at the stellar-frame frequency, mJy '
  '((T_rep + trigger) x S/T_pers)')
m('ZwSxAbsPct', '%.1f' % (100 * frac), 'the same bound as a percentage of the measured discovery peak S')
m('ZwSxPeakMJy', '%.1f' % S, '61 Vir: measured discovery peak S (fitted amplitude), mJy')
with open(os.path.join(HERE, 'numbers/survey_numbers_round3850.tex'), 'w') as fh:
    fh.write('%% GENERATED by a10_r38.py (round %d) -- do not hand-edit.\n' % ROUND)
    for k in sorted(M):
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, M[k][0], M[k][1]))
json.dump(dict(generated_by='a10_r38.py', round=ROUND, cid=r['cid'], eb=r['eb'], S_mJy=S, T_pers=Tp, T_rep=Tr,
               sigma_rep_mJy=sig, bound_mJy=absb, fraction=frac,
               macros={k: dict(value=v, meaning=mm) for k, (v, mm) in M.items()}),
          open(os.path.join(HERE, 'a10_r38.json'), 'w'), indent=1)
print('a10_r38: 61 Vir S %.2f mJy, sigma_rep %.3f mJy, T_rep %+.3f -> bound %.2f mJy = %.2f %% of S; %d macros -> '
      'numbers/survey_numbers_round3850.tex' % (S, sig, Tr, absb, 100 * frac, len(M)))
