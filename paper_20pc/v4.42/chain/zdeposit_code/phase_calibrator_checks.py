#!/usr/bin/env python3
"""The inputs of the decorrelation estimate, and the check-source test of it.

Every limit is divided by an estimated coherence C = exp(-sigma^2/2), with
sigma = 360 * dL / lambda (degrees) at the window's own frequency and dL the
phase-calibrator phase rms its block's QA0 report records as a path length
(antenna-based, across all the calibrator's scans, after the water-vapour
correction and before phase referencing).  A check source -- a second quasar
phase-referenced like the target, never self-calibrated -- measures the
coherence a point source actually kept, so the ratio of the two tests the
estimate, and it can lie on either side of one.

    python3 phase_calibrator_checks.py --check [--dir ..]
        offline, from this archive alone: recompute sigma and C_pred of every
        check-source block from its path and frequency, the ratios, their
        range below 600 GHz, and every measured eta_decor_retained of
        sensitivity/class_A_limits.csv from qa0_phase_rms.csv; exit 0 when all
        agree with the deposited values
    python3 phase_calibrator_checks.py --fetch EB [EB ...]
        download each block's QA0 report from the ALMA archive (needs network
        and pdftotext), read the phase rms in either printed form, and print
        the row qa0_phase_rms.csv carries for it
    python3 phase_calibrator_checks.py --weblog WEBLOG.tgz [...]
        read the check-source fit table of a pipeline weblog and print, per
        block, the coherence the check source kept (C_meas of
        check_source_coherence.csv)
"""
import argparse
import csv
import glob
import html
import math
import os
import re
import statistics
import subprocess
import sys
import tarfile
import tempfile
import urllib.request

C_UM_GHZ = 299792.458          # micron * GHz
CUT_GHZ = 600.0                # the check-source range is taken below this frequency


def phase_deg(um, f_ghz):
    return 360.0 * um / (C_UM_GHZ / f_ghz)


def coherence(um, f_ghz):
    s = math.radians(phase_deg(um, f_ghz))
    return math.exp(-s * s / 2.0)


def _num(x):
    return float(x) if x not in (None, '') else None


def check(root):
    sens = os.path.join(root, 'sensitivity')
    ck = list(csv.DictReader(open(os.path.join(sens, 'check_source_coherence.csv'))))
    qa = {r['eb']: r for r in csv.DictReader(open(os.path.join(sens, 'qa0_phase_rms.csv')))}
    bad = []
    rat = []
    for r in ck:
        p, f, cp, cm = (_num(r['qa0_path_um']), _num(r['repr_freq_ghz']), _num(r['C_pred']),
                        _num(r['C_meas']))
        if p is None or f is None or cp is None:
            continue
        if abs(coherence(p, f) - cp) > 3e-3 * cp or abs(cm / cp - _num(r['ratio_Cmeas_over_Cpred'])) > 2e-3:
            bad.append(r['eb'])
        if f < CUT_GHZ:
            rat.append(cm / cp)
    print('check sources: %d blocks with a QA0 value, %d below %.0f GHz; C_meas/C_pred %.2f-%.2f '
          '(median %.2f)' % (sum(1 for r in ck if _num(r['C_pred'])), len(rat), CUT_GHZ, min(rat),
                             max(rat), statistics.median(rat)))
    nwin = 0
    for r in csv.DictReader(open(os.path.join(sens, 'class_A_limits.csv'))):
        if r['phase_rms_source'] not in ('qa0_summary', 'qa0_oldformat'):
            continue
        q = qa[r['eb']]
        f = 0.5 * (float(r['nu_lo_GHz']) + float(r['nu_hi_GHz']))
        c = coherence(float(q['phase_rms_path_um']), f)
        if abs(c - float(r['eta_decor_retained'])) > 1e-4 or \
                abs(float(q['phase_rms_path_um']) - float(r['phase_rms_path_um'])) > 1e-3:
            bad.append('%s %s' % (r['eb'], r['nu_lo_GHz']))
        nwin += 1
    print('class_A_limits.csv: %d windows on a QA0 value; eta_decor_retained reproduced from '
          'qa0_phase_rms.csv' % nwin)
    if bad:
        print('DISAGREE: %s' % bad[:10])
        return 1
    print('all agree')
    return 0


def fetch(ebs):
    old = re.compile(r'Phase rms \(Antenna,phaseCal\):\s*([0-9.]+)\s*deg\s*\(=\s*([0-9.]+)\s*um\)')
    w = csv.writer(sys.stdout)
    w.writerow(['eb', 'phase_rms_form', 'phase_rms_path_um', 'phasecal_antenna_deg', 'repr_freq_GHz',
                'bl_min_m', 'bl_max_m', 'array_m'])
    for eb in ebs:
        with tempfile.TemporaryDirectory() as td:
            pdf = os.path.join(td, 'r.pdf')
            url = 'https://almascience.eso.org/dataPortal/uid___%s.qa0_report.pdf' % eb
            try:
                with urllib.request.urlopen(url, timeout=180) as fh:
                    open(pdf, 'wb').write(fh.read())
            except Exception as exc:                       # noqa: BLE001
                print('%s: no report (%s)' % (eb, exc), file=sys.stderr)
                continue
            s = subprocess.run(['pdftotext', '-layout', pdf, '-'], capture_output=True, text=True).stdout
        um = re.search(r'Phase rms:\s*([0-9.]+)\s*microns', s)
        ant = re.search(r'Antenna-based phase rms on phaseCal:\s*([0-9.]+)\s*degrees', s)
        o = old.search(s)
        form, path, deg = '', '', ''
        if um:
            form, path = 'summary', um.group(1)
            deg = ant.group(1) if ant else (o.group(1) if o else '')
        elif o:
            form, path, deg = 'antenna_phasecal_line', o.group(2), o.group(1)
        fr = re.search(r'Repr\. frequency\s*([0-9.]+)\s*GHz', s)
        bl = re.search(r'Baselines\s+([0-9.]+)m\s*--\s*([0-9.]+)m', s)
        ar = re.search(r'Array\s+([0-9.]+)\s*\[m\]', s)
        w.writerow([eb, form, path, deg, fr.group(1) if fr else '', bl.group(1) if bl else '',
                    bl.group(2) if bl else '', ar.group(1) if ar else ''])
    return 0


def weblog(paths):
    def text(s):
        s = re.sub(r'<script.*?</script>', '', s, flags=re.S)
        s = re.sub(r'<style.*?</style>', '', s, flags=re.S)
        return html.unescape(re.sub(r'<[^>]+>', '\n', s))
    num = lambda x: float(re.match(r'\s*([-0-9.eE+]+)', x).group(1))   # noqa: E731
    per = {}
    for tgz in paths:
        with tempfile.TemporaryDirectory() as td:
            with tarfile.open(tgz) as tf:
                mem = [x for x in tf.getmembers() if x.name.endswith('t2-4m_details.html')]
                tf.extractall(td, members=mem, filter='data')
            for p in glob.glob(os.path.join(td, '**', 't2-4m_details.html'), recursive=True):
                s = open(p, errors='replace').read()
                if 'Check Source Fit Results' not in s:
                    continue
                lines = [x.strip() for x in text(s).split('\n') if x.strip()]
                i = lines.index('Check Source Fit Results')
                j = next(k for k in range(i, len(lines)) if lines[k].startswith('uid___'))
                hdr, body = lines[i + 1:j], lines[j:]
                ncol, k, eb = len(hdr), 0, None
                while k < len(body):
                    if body[k].startswith('uid___'):
                        eb = body[k].replace('uid___', '')
                        k += 1
                        if k < len(body) and not re.match(r'^[0-9]+$', body[k]):
                            k += 1
                    if k >= len(body) or not re.match(r'^[0-9]+$', body[k]):
                        break
                    c = dict(zip(hdr[2:], body[k:k + ncol - 2]))
                    k += ncol - 2
                    try:
                        per.setdefault(eb, []).append(
                            num(c['Fitted [Peak Intensity / Flux Density] Ratio'])
                            * num(c['[Fitted / gfluxscale] Flux Density Ratio']))
                    except (KeyError, AttributeError):
                        continue
    for eb, v in sorted(per.items()):
        print('%s  C_meas %.4f over %d spectral windows' % (eb, statistics.mean(v), len(v)))
    return 0


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--dir', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    ap.add_argument('--fetch', nargs='+')
    ap.add_argument('--weblog', nargs='+')
    a = ap.parse_args()
    if a.fetch:
        sys.exit(fetch(a.fetch))
    if a.weblog:
        sys.exit(weblog(a.weblog))
    sys.exit(check(a.dir))
