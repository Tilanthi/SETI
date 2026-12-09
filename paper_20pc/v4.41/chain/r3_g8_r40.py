#!/usr/bin/env python3
r"""Round 4031 (r40-R3, G8): THE FREQUENCY FRAME OF THE SEARCHED SPECTRA AND THE ACCELERATIONS IT LEAVES IN.
  -> numbers/survey_numbers_round4031.tex, r3_g8_r40.json

1. Frame.  The drift search runs on the CHAN_FREQ axis of the calibrated measurement set as delivered (the extractor
   reads SPECTRAL_WINDOW/CHAN_FREQ; calibration and field selection use split/mstransform without regridding).  The
   SPECTRAL_WINDOW MEAS_FREQ_REF of every science window in the measurement sets kept on disk (frozen read:
   r40inputs/R3/frame_check.json, casatools on hyd-astra, frame_check2.py) is 5 = TOPO.  ALMA applies no Doppler
   tracking within an execution block, so the spectra are topocentric at fixed sky frequency.
2. Observer acceleration left in a topocentric spectrum: Earth rotation at the ALMA site (latitude -23.0229 deg,
   5058 m, WGS84), Earth's orbit (perihelion distance), Earth about the Earth-Moon barycentre (lunar perigee).
   Upper bound on the line-of-sight component = the sum of the three magnitudes.
3. The search's drift ceiling (seti_drift_search_generic: |nu_dot| <= coeff x nu_GHz, coeff 12.0 Hz/s/GHz, 13.34 for
   TRAPPIST-1; targets/drift_coeffs.json frozen as r40inputs/R3/drift_coeffs.json) as an acceleration a = coeff c.
4. TRAPPIST-1 b: its orbital line-of-sight acceleration reaches the ceiling (the ceiling was set from it); a transmitter
   on the planet's surface adds the planet's spin (unknown; tidally locked spin = orbital period: omega^2 R_p) and the
   observer adds item 2.  Reported: the excess over the ceiling and the fraction of the orbit (circular, i = 90 deg)
   over which the total can leave the searched range.
5. The planet with the next-largest orbital acceleration: the margin left.
ASSERTIONS G1 every science window TOPO; G2 >= 5 distinct blocks spanning >= 5 years; G3 ceiling(12.0) within 0.1 per
cent of the article's 3.60 m s^-2 and (13.34) of 4.00.  --drive 1 breaks G1.
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROUND = 4031
DRIVE = int(sys.argv[sys.argv.index('--drive') + 1]) if '--drive' in sys.argv else None
IN = os.path.join(HERE, 'r40inputs', 'R3')
C = 299792458.0
GM_SUN, GM_MOON = 1.32712440018e20, 4.9028e12
AU = 1.495978707e11
OMEGA_E = 7.2921150e-5
LAT, HGT = math.radians(-23.0229), 5058.0
A_WGS, F_WGS = 6378137.0, 1 / 298.257223563
R_EARTH = 6.371e6
# TRAPPIST-1 b (Agol et al. 2021): period, planet radius
P_B_DAY, RP_B_EARTH = 1.510826, 1.116
FAIL, M = [], {}


def ck(lab, ok, det=''):
    print('  %-70s %s  %s' % (lab[:70], 'PASS' if ok else 'FAIL', det))
    if not ok:
        FAIL.append(lab.split()[0])


def m(k, v, meaning):
    assert k.startswith('Vc') and k.isalpha() and k not in M, k
    M[k] = (v, meaning)


FR = json.load(open(os.path.join(IN, 'frame_check.json')))
if DRIVE == 1:
    FR[0]['spws'][0][1] = 1
blocks = {}
for o in FR:
    mm_ = re.search(r'(A002_X[0-9a-f]+_X[0-9a-f]+)', o['ms'])
    eb = mm_.group(1) if mm_ else 'unnamed:' + o['ms']
    blocks.setdefault(eb, []).append(o)
codes = {r for o in FR for _, r, _ in o['spws']}
nspw = sum(len(o['spws']) for o in FR)
ck('G1 every science window of every measurement set read is TOPO (code 5)', codes == {5}, '%s in %d windows' % (codes, nspw))
mjd = [o['mjd_start'] for o in FR]
yrs = (max(mjd) - min(mjd)) / 365.25
blocks = {k: v for k, v in blocks.items() if not k.startswith('unnamed:')}
ck('G2 the sample spans >= 5 blocks and >= 5 years', len(blocks) >= 5 and yrs >= 5, '%d blocks, %.1f yr' % (len(blocks), yrs))


def year(mj):
    return 2000.0 + (mj - 51544.5) / 365.25


# observer accelerations
e2 = F_WGS * (2 - F_WGS)
N = A_WGS / math.sqrt(1 - e2 * math.sin(LAT) ** 2)
rho_axis = (N + HGT) * math.cos(LAT)          # distance from the rotation axis
a_rot = OMEGA_E ** 2 * rho_axis
a_orb = GM_SUN / (0.98329 * AU) ** 2
a_moon = GM_MOON / 3.633e8 ** 2
a_obs = a_rot + a_orb + a_moon
DC = json.load(open(os.path.join(IN, 'drift_coeffs.json')))
coef_gen = 12.0
ceil_gen = coef_gen * 1e-9 * C
coef_t1 = DC['TRAPPIST-1']['final_coeff_hz_per_ghz']
ceil_t1 = coef_t1 * 1e-9 * C
ck('G3 ceilings match the article (3.60 and 4.00 m s^-2)', abs(ceil_gen - 3.60) < 0.0036 * 1.5 and abs(ceil_t1 - 4.00) < 0.004 * 1.5,
   '%.4f, %.4f' % (ceil_gen, ceil_t1))
# TRAPPIST-1 b
a_b = DC['TRAPPIST-1']['planet_coeff_hz_per_ghz'] * 1e-9 * C     # the orbital acceleration the ceiling was set from
w_b = 2 * math.pi / (P_B_DAY * 86400.0)
spin_locked = w_b ** 2 * RP_B_EARTH * R_EARTH
spin_1d = (2 * math.pi / 86400.0) ** 2 * RP_B_EARTH * R_EARTH
tot_locked = a_b + spin_locked + a_obs
tot_1d = a_b + spin_1d + a_obs
exc_locked = tot_locked / ceil_t1 - 1
exc_1d = tot_1d / ceil_t1 - 1


def frac_out(extra):
    """fraction of a circular edge-on orbit in which a_b |cos phase| + extra exceeds the ceiling"""
    x = (ceil_t1 - extra) / a_b
    return 0.0 if x >= 1 else (1.0 if x <= 0 else 2 * 2 * math.acos(x) / (2 * math.pi))


f_locked, f_1d = frac_out(spin_locked + a_obs), frac_out(spin_1d + a_obs)
nxt = sorted(((v['planet_coeff_hz_per_ghz'], k, v['innermost_planet']) for k, v in DC.items() if k != 'TRAPPIST-1'))[-1]
a_next = nxt[0] * 1e-9 * C
REC = dict(frame=dict(codes=sorted(codes), n_ms=len(FR), n_blocks=len(blocks), blocks=sorted(blocks), n_spw=nspw,
                      first_year=year(min(mjd)), last_year=year(max(mjd))),
           observer=dict(rotation=a_rot, orbit=a_orb, moon=a_moon, total=a_obs, frac_of_ceiling=a_obs / ceil_gen,
                         drift_hz_s_per_ghz=a_obs / C * 1e9),
           ceiling=dict(generic=ceil_gen, trappist=ceil_t1),
           trappist1b=dict(orbital=a_b, spin_locked=spin_locked, spin_1day=spin_1d, total_locked=tot_locked,
                           total_1day=tot_1d, excess_locked=exc_locked, excess_1day=exc_1d, orbit_frac_out_locked=f_locked,
                           orbit_frac_out_1day=f_1d),
           next_planet=dict(system=nxt[1], planet=nxt[2], accel=a_next, margin=ceil_gen - a_next))
print(json.dumps(REC, indent=1))
if FAIL:
    print('FAILED', FAIL)
    sys.exit(1)
if DRIVE is not None:
    print('drive %d did not fire' % DRIVE)
    sys.exit(0)
m('VcFrameNblk', '%d' % len(blocks), 'execution blocks whose measurement sets were read for the frame check')
m('VcFrameNspw', '%d' % nspw, 'science windows read, all topocentric')
m('VcFrameYrA', '%d' % int(year(min(mjd))), 'first year of the blocks read')
m('VcFrameYrB', '%d' % int(year(max(mjd))), 'last year of the blocks read')
m('VcAccRot', '%.3f' % a_rot, 'largest line-of-sight acceleration from Earth rotation at ALMA (m s^-2)')
m('VcAccOrb', '%.4f' % a_orb, '... from Earth orbit (m s^-2)')
m('VcAccObs', '%.3f' % a_obs, 'largest observer acceleration left in a topocentric spectrum, all terms (m s^-2)')
m('VcAccObsPct', '%.1f' % (100 * a_obs / ceil_gen), '... as a percentage of the 3.60 m s^-2 ceiling')
m('VcAccObsDrift', '%.2f' % (a_obs / C * 1e9), '... as a drift (Hz s^-1 per GHz)')
m('VcTbSpinLocked', '%.3f' % spin_locked, 'TRAPPIST-1 b surface spin acceleration if tidally locked (m s^-2)')
m('VcTbSpinDay', '%.3f' % spin_1d, '... with a one-day spin (m s^-2)')
m('VcTbExcLockedPct', '%.1f' % (100 * exc_locked), 'TRAPPIST-1 b: largest total over the ceiling, locked spin (per cent)')
m('VcTbExcDayPct', '%.1f' % (100 * exc_1d), '... one-day spin (per cent)')
m('VcTbOrbOutLockedPct', '%.0f' % (100 * f_locked), 'TRAPPIST-1 b: per cent of the orbit in which the total can leave the range (locked)')
m('VcTbOrbOutDayPct', '%.0f' % (100 * f_1d), '... one-day spin')
m('VcNextAcc', '%.2f' % a_next, 'largest orbital acceleration of any other known planet (%s, m s^-2)' % nxt[2])
m('VcNextMargin', '%.2f' % (ceil_gen - a_next), 'its margin below the 3.60 m s^-2 ceiling (m s^-2)')
os.makedirs(os.path.join(HERE, 'numbers'), exist_ok=True)
with open(os.path.join(HERE, 'numbers/survey_numbers_round4031.tex'), 'w') as fh:
    fh.write('%% GENERATED by r3_g8_r40.py (round %d) -- do not hand-edit.\n' % ROUND)
    for k in sorted(M):
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (k, M[k][0], M[k][1]))
json.dump(dict(generated_by='r3_g8_r40.py', round=ROUND, macros={k: dict(value=v, meaning=mm) for k, (v, mm) in M.items()},
               **REC), open(os.path.join(HERE, 'r3_g8_r40.json'), 'w'), indent=1)
print('r3_g8_r40: %d macros' % len(M))
