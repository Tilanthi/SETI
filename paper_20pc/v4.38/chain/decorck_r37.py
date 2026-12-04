#!/usr/bin/env python3
r"""decorck_r37.py -- r37-I/A3 library (no macro round, writes nothing): THE CHECK-SOURCE TEST OF
THE DECORRELATION ESTIMATE, read from the frozen r37 A3 output.

The QA0 phase-calibrator rms that decor_r13 turns into a coherence is measured before phase
referencing, so the estimate's error can have either sign.  Check sources (a second quasar,
phase-referenced like the target, never self-calibrated) measure the coherence a point source
actually kept; r37inputs/A3/checksource_A3.csv holds, per block, the measured coherence C_meas (from
the archive pipeline's check-source fit) and the predicted one C_pred = exp(-sigma^2/2) from that
block's QA0 path at its representative frequency (produced on hyd-astra by
r37inputs/A3/code/checksrc_compare.py; frozen here, the chain has no weblogs).

One implementation for the three readers: sens_r28.py (deposit columns eirp90_decor_range_lo/hi_W,
check_source_coherence), zdeposit.py (deposits the CSV) and decor_r37.py (round 3730 macros, Table
tab:decor).  The selection is CK_FREQ_CUT_GHZ: the band-10 block (872 GHz) is the only one above it
and its ratio (~0.2) is dominated by losses the phase rms does not describe, so the range is taken
below it.

  ratio_range()       -> (lo, hi) of C_meas/C_pred over the blocks below CK_FREQ_CUT_GHZ
  coherence_range(o)  -> the limit multipliers (lo, hi) for a window whose adopted factor is 1+o:
                         limit_before / min(1, hi * C) and limit_before / (lo * C), C = 1/(1+o),
                         i.e. the true coherence between lo and hi times the estimate, never above 1
  check_coherence(eb) -> C_meas of that block's own check source, or None
"""
import csv
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
CSV = os.path.join(HERE, 'r37inputs', 'A3', 'checksource_A3.csv')
#: the upper frequency of the check-source subset the range is taken over (GHz); a selection, the
#: only block above it is the Band 10 one.
CK_FREQ_CUT_GHZ = 600.0


def rows(path=CSV):
    out = []
    for r in csv.DictReader(open(path)):
        d = dict(r)
        for k in ('repr_freq_ghz', 'qa0_path_um', 'sigma_qa0_deg', 'C_pred', 'C_meas',
                  'ratio_Cmeas_over_Cpred', 'sigma_eff_deg'):
            d[k] = float(r[k]) if r.get(k) not in (None, '') else None
        out.append(d)
    return out


def usable(path=CSV):
    """blocks with both a check-source fit and a QA0 phase rms"""
    return [r for r in rows(path) if r['C_pred'] is not None and r['C_meas'] is not None]


def below_cut(path=CSV):
    return [r for r in usable(path) if r['repr_freq_ghz'] < CK_FREQ_CUT_GHZ]


def ratio_range(path=CSV):
    v = [r['ratio_Cmeas_over_Cpred'] for r in below_cut(path)]
    return min(v), max(v)


def coherence_range(o, path=CSV):
    """(lo, hi) multipliers on the UNCORRECTED limit; None where there is no estimate."""
    if o is None:
        return None
    lo, hi = ratio_range(path)
    c = 1.0 / (1.0 + o)
    return 1.0 / min(1.0, hi * c), 1.0 / (lo * c)


def check_coherence(eb, path=CSV):
    for r in usable(path):
        if r['eb'] == eb:
            return r['C_meas']
    return None


def self_check(path=CSV):
    """C_pred in the frozen file is exp(-sigma^2/2) of its own sigma, and sigma is 360 dL/lambda."""
    import decor_r13 as dc
    worst = 0.0
    for r in usable(path):
        s = dc.phase_deg(r['qa0_path_um'], r['repr_freq_ghz'])
        worst = max(worst, abs(s - r['sigma_qa0_deg']) / r['sigma_qa0_deg'],
                    abs(math.exp(-math.radians(s) ** 2 / 2) - r['C_pred']) / r['C_pred'],
                    abs(r['C_meas'] / r['C_pred'] - r['ratio_Cmeas_over_Cpred']))
    return worst


if __name__ == '__main__':
    lo, hi = ratio_range()
    print('decorck_r37: %d usable check-source blocks, %d below %.0f GHz; C_meas/C_pred %.3f-%.3f; '
          'frozen-file self-consistency worst %.2g' % (len(usable()), len(below_cut()), CK_FREQ_CUT_GHZ,
                                                         lo, hi, self_check()))
