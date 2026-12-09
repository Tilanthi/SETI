#!/usr/bin/env python3
"""revised_analyses.py -- rerun the programs behind the article's coarse-window limits, best-window selection test,
lower bracket of the prevalence bound, coverage, forecast, Proxima stacked limit, frequency-weighted typical limit,
epsilon Eri beam variants, alpha Cen A/B separation and the phase-centre-scaled comparisons, and report the values.

    python3 revised_analyses.py [--data DIR] [--json OUT.json] [--keep DIR]

code/revised/ holds these programs exactly as they ran in the article's build (their SHA-256 are in
code/revised/SHA256SUMS), the modules they import and every input file they read, at the same relative paths, with
the macro files of the article's build (numbers/) that some of them read for cross-checks.  The programs that wrote
the values being checked are left out of numbers/, so every value below is computed afresh.  This program copies the
tree to a scratch directory, runs the programs in order (each runs its own internal checks and stops on a failure),
reads the values they write and prints them in the form statistics/article_values.csv lists them.

Inputs are the injection-calibration summaries of the windows (fitted recovery curves, trigger powers, visibility
ties), the resampled injection fits of the selection test, the stacked-injection trials toward Proxima Centauri, the
channel table of the population bound, the phase-centre test draws and the measured geometry of the epsilon Eri and
alpha Cen blocks; none is a raw data product.

Needs Python 3, numpy and scipy.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
AP = argparse.ArgumentParser(description=__doc__.split('\n')[0])
AP.add_argument('--data', default=os.path.join(HERE, '..'))
AP.add_argument('--json', default='revised_analyses.json')
AP.add_argument('--keep', default=None, help='run in this directory and keep it')

#: the programs, in the order they must run, and the macro file each writes: code/revised/r41inputs/I/run_order.json
ORDER = os.path.join('r41inputs', 'I', 'run_order.json')

#: (macro the program writes, quantity as listed in statistics/article_values.csv)
QUANTITIES = [
    ('KaProxUL', 'coarse upper limit, Proxima Cen (W)'),
    ('KaBarnUL', 'coarse upper limit, Barnard\'s Star (W)'),
    ('KaBarnULMax', 'coarse upper limit, Barnard\'s Star, largest over its windows (W)'),
    ('KaWolfUL', 'coarse upper limit, Wolf 359 (W)'),
    ('KaWolfULMax', 'coarse upper limit, Wolf 359, largest over its windows (W)'),
    ('KaTrapUL', 'coarse upper limit, TRAPPIST-1 (W)'),
    ('KaACenAUL', 'coarse upper limit, alpha Cen A (W)'),
    ('KaACenBUL', 'coarse upper limit, alpha Cen B (W)'),
    ('KaSiriusUL', 'coarse upper limit, Sirius A (W)'),
    ('KaFomUL', 'coarse upper limit, Fomalhaut (W)'),
    ('KaVegaUL', 'upper limit, Vega (W)'),
    ('KaCoRatio', 'coarse windows: median upper limit over trigger power, same window'),
    ('KaCoRatioLo', 'coarse windows: its 5th percentile'),
    ('KaCoRatioHi', 'coarse windows: its 95th percentile'),
    ('KaCoMultTrig', 'coarse windows: median trigger multiple'),
    ('KaCoMultSix', 'coarse windows: median T >= 6 multiple'),
    ('KcBsBiasMedPct', 'best-window selection: median downward shift (per cent)'),
    ('KcBsBiasMaxPct', 'best-window selection: largest downward shift (per cent)'),
    ('KcBsChangeMaxPct', 'best-window selection: largest fraction of resamples changing the window (per cent)'),
    ('KcBsNChangeAny', 'best-window selection: systems whose window changes in some resample'),
    ('KcBsMedLo', 'best-window selection: median upper limit, 5th percentile over resamples (W)'),
    ('KcBsMedHi', 'best-window selection: median upper limit, 95th percentile over resamples (W)'),
    ('KcDecMedLo', 'median upper limit, favourable decorrelation, re-selected (W)'),
    ('KcDecMedHi', 'median upper limit, adverse decorrelation, re-selected (W)'),
    ('KcDecNFifteenLo', 'systems at or below 1e15 W, favourable decorrelation'),
    ('KcDecNFifteenHi', 'systems at or below 1e15 W, adverse decorrelation'),
    ('KcCovULFifteen', 'sky frequency covered at 1e15 W, upper limits (GHz)'),
    ('KcCovULSixteen', 'sky frequency covered at 1e16 W, upper limits (GHz)'),
    ('KcCovTrFifteen', 'sky frequency covered at 1e15 W, trigger sensitivity (GHz)'),
    ('KcCovTrSixteen', 'sky frequency covered at 1e16 W, trigger sensitivity (GHz)'),
    ('KcFcNowMed', 'forecast median upper limit, 488 kHz channels (W)'),
    ('KcFcWsuMed', 'forecast median upper limit, 13.5 kHz channels (W)'),
    ('KcFcWsuNAre', 'forecast systems below the Arecibo radar EIRP'),
    ('KcFcGain', 'forecast gain over the survey median upper limit'),
    ('KcFcChanWsu', 'forecast channel factor'),
    ('KcFcRest', 'forecast remaining factor'),
    ('KcFcMatched', 'forecast gain at matched distance'),
    ('KcFcThrWsu', 'forecast threshold, 13.5 kHz grid'),
    ('KcFcEtaCeil', 'forecast amplitude kept at the drift ceiling'),
    ('KdFqMed', 'typical upper limit over the searched band, median (W)'),
    ('KdFqLo', 'typical upper limit, 16th percentile (W)'),
    ('KdFqHi', 'typical upper limit, 84th percentile (W)'),
    ('KdFqPctFifteen', 'searched band at or below 1e15 W (per cent)'),
    ('KdEeResp', 'epsilon Eri: primary-beam response applied'),
    ('KdEeWideTen', 'epsilon Eri: upper limit with the beam 10 per cent wider (W)'),
    ('KdEeNarrowTen', 'epsilon Eri: upper limit with the beam 10 per cent narrower (W)'),
    ('KdAcSep', 'alpha Cen A-B separation (arcsec)'),
    ('KdAcSepBeams', 'alpha Cen A-B separation (synthesised beams)'),
    ('KdAcLeakPct', 'alpha Cen: dirty-beam response at the separation (per cent)'),
    ('KdSkyMain', 'sky fraction of the half-power main beam'),
    ('KbProxCalMult', 'Proxima stack: injection multiple of the nominal power at 90 per cent recovery'),
    ('KbProxEirp', 'Proxima stacked upper limit (W)'),
    ('KbProxEirpLo', 'Proxima stacked upper limit, low end of the 68 per cent range (W)'),
    ('KbProxEirpHi', 'Proxima stacked upper limit, high end of the 68 per cent range (W)'),
    ('KbSfMinPThree', 'phase-centre scaled (star-free factor): smallest P of the eight ways of counting'),
    ('KbSfBonf', 'phase-centre scaled (star-free factor): smallest P times eight'),
    ('KbStarFieldBonf', 'phase-centre scaled (factor from the stars\' own fields): smallest P times eight'),
    ('KbUnscaledBonf', 'unscaled: smallest P times eight'),
    ('KbSfLrgExp', 'largest cell, phase-centre scaled: expected'),
    ('KbSfLrgP', 'largest cell, phase-centre scaled: P'),
    ('KbSfCellExp', 'every cell, phase-centre scaled: expected'),
    ('KbSfCellP', 'every cell, phase-centre scaled: P'),
    ('KbSfWkExp', 'weaker cells, phase-centre scaled: expected'),
    ('KbSfWkP', 'weaker cells, phase-centre scaled: P'),
    ('KbAtBelowSfPct', 'above-trigger factor: resamples below the adopted factor (per cent)'),
    ('KbCondPBoot', 'second-group test, both sides resampled by block: P'),
]


def printed(v):
    """the article's printed value in the form article_values.csv lists it: a power of ten as 1.8e15, no thin space"""
    v = v.replace('\\,', '').strip().strip('$')
    m = re.match(r'^([0-9.]+)\\times10\^\{?(-?\d+)\}?$', v)
    if m:
        return '%se%d' % (m.group(1), int(m.group(2)))
    return v


def macros(path):
    out = {}
    for ln in open(path, errors='ignore'):
        m = re.match(r'\\newcommand\{\\([A-Za-z]+)\}\{((?:[^{}]|\{[^{}]*\})*)\}', ln)
        if m:
            out[m.group(1)] = m.group(2)
    return out


def main():
    a = AP.parse_args()
    src = os.path.join(os.path.abspath(a.data), 'code', 'revised')
    work = a.keep or tempfile.mkdtemp(prefix='revised_')
    tree = os.path.join(work, 'tree')
    if os.path.exists(tree):
        shutil.rmtree(tree)
    shutil.copytree(src, tree)
    got, log = {}, []
    for d in json.load(open(os.path.join(tree, ORDER)))['programs']:
        prog, out = d['program'], d['writes']
        p = subprocess.run([sys.executable, '-B', prog], cwd=tree, capture_output=True, text=True,
                           env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1', MPLBACKEND='Agg'))
        ok = p.returncode == 0 and os.path.exists(os.path.join(tree, out))
        log.append(dict(program=prog, rc=p.returncode, tail=p.stdout.strip().split('\n')[-1:] + p.stderr.strip().split('\n')[-3:]))
        print('revised_analyses: %-14s %s' % (prog, 'ok' if ok else 'FAILED (exit %d)' % p.returncode))
        if not ok:
            sys.stdout.write(p.stdout[-3000:] + p.stderr[-3000:])
            return 1
        got.update(macros(os.path.join(tree, out)))
    res = []
    for k, q in QUANTITIES:
        if k not in got:
            print('revised_analyses: %s was not written' % k)
            return 1
        res.append(dict(quantity=q, printed=printed(got[k])))
        print('  %-80s %s' % (q, printed(got[k])))
    json.dump(dict(results=res, programs=log), open(a.json, 'w'), indent=1)
    if not a.keep:
        shutil.rmtree(work)
    return 0


if __name__ == '__main__':
    sys.exit(main())
