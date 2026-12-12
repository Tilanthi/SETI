#!/usr/bin/env python3
"""Freeze the harvested per-block phase stability into the build's input set.

Writes v4.14/r13inputs/decor_r13.json: for every execution block of the
released catalogue whose QA0 report the archive exposes individually, the
antenna-based phase rms of that block's phase calibrator across its scans,
after the water-vapour-radiometer correction and before phase referencing
(r37-I/A3: v4.36 called it the residual "after" correction -- it is not the
residual on the target), together with the quantities needed to check it.

Provenance of each number: the line

    Phase rms: <value> microns

in the Execution Block Summary of
<execblock>.qa0_report.pdf, fetched from the ALMA data portal.  The same
report prints the same quantity in degrees at the block's representative sky
frequency as "<x> deg (phaseCal)" wherever the AOS check ran, and the two
agree through the wavelength to the precision of the printed value; that pair
is carried here so the generator can check it rather than trust it.
"""
import glob
import json
import os
import re
import sys

# r37-I/A3: the record's notes live in one place (the v4.36 ones were wrong)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                '..', '..', 'r37inputs', 'A3', 'code'))
import decor_notes_r37 as _N  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
# ★ v4.23: ROUND 20'S FALLBACK PATTERN.  A bare absolute pin into
# another version directory broke the build in round 20 when that
# directory was deleted, and `cleanregen.py` cannot see a
# cross-version dependency because the predecessor is always there
# while it runs.  `verpin.py` now gates every such pin.
_TREE = os.path.normpath(os.path.join(HERE, '..', '..'))
DEST = (os.path.join(_TREE, 'r13inputs')
        if os.path.exists(os.path.join(_TREE, 'ledger.json'))
        else '/workspace/SETI/paper_20pc/v4.14/r13inputs')
os.makedirs(DEST, exist_ok=True)
LINKS = json.load(open(os.path.join(HERE, 'qa_links.json')))
FILE = {}
for _m, _rec in LINKS.items():
    for _n, _s in _rec.get('qa0', []):
        FILE[_n.split('.qa0')[0].replace('uid___', '')] = _n

blocks = {}
nofile = []
for path in sorted(glob.glob(os.path.join(HERE, 'qa0txt', '*.txt'))):
    eb = os.path.basename(path)[:-4]
    s = open(path).read()
    um = re.search(r'Phase rms:\s*([0-9.]+)\s*microns', s)
    # r37-I/A3: older reports print the value only as
    # "Phase rms (Antenna,phaseCal): D deg (=X um)"; v4.36 read only the
    # form above and missed three blocks (same quantity; the two forms agree
    # to <=0.4 per cent on 111 blocks that print both).
    old = re.search(r'Phase rms \(Antenna,phaseCal\):\s*([0-9.]+)\s*deg'
                    r'\s*\(=\s*([0-9.]+)\s*um\)', s)
    if not um and not old:
        nofile.append(eb)
        continue
    fr = re.search(r'Repr\. frequency\s*([0-9.]+)\s*GHz', s)
    fl = re.search(r'Phase fluctuations\s*:\s*([0-9.]+)\s*deg \(bandpass\)'
                   r'\s*([0-9.]+)\s*deg \(phaseCal\)', s)
    bl = re.search(r'Baselines\s+([0-9.]+)m\s*--\s*([0-9.]+)m', s)
    ar = re.search(r'Array\s+([0-9.]+)\s*\[m\]', s)
    rec = {'path_rms_um': float(um.group(1) if um else old.group(2)),
           'qa0_report': FILE.get(eb)}
    if not um:
        rec['format'] = 'old_aoscheck'
        rec['stated_aoscheck_deg'] = float(old.group(1))
    if fr:
        rec['repr_freq_ghz'] = float(fr.group(1))
    if fl:
        rec['stated_phasecal_deg'] = float(fl.group(2))
        rec['stated_bandpass_deg'] = float(fl.group(1))
    if bl:
        rec['bl_min_m'] = float(bl.group(1))
        rec['bl_max_m'] = float(bl.group(2))
    if ar:
        rec['array_m'] = float(ar.group(1))
    blocks[eb] = rec

OUT = {
    '_doc': _N.DOC,
    '_relation':
        'phi_rms[deg] = 360 * dL[micron] / lambda[micron]; coherence = '
        'exp(-phi_rms[rad]**2 / 2) for a Gaussian phase error over the '
        'interval stacked.  ALMA Memo 620 (Richards et al. 2022) Eqs. 3 and '
        '6; Thompson, Moran & Swenson (2017) Ch. 7.2.8.  The limit must be '
        'divided by the coherence, so it is optimistic by 1/coherence - 1.',
    '_direction': _N.DIRECTION,
    '_caveat': _N.CAVEAT,
    '_source': 'ALMA science archive, per-execution-block QA0 reports, '
               'harvested 2026-10-07; one file per block, named in each '
               'entry.  The three scripts that produced it are deposited '
               'beside it in r13inputs/decor_harvest/: harvest_links.py asks '
               'the archive which small per-block quality files each member '
               'OUS exposes individually, fetch_qa0.py downloads each report '
               'and keeps only the summary lines, build_record.py writes this '
               'file.  parse_qa2.py is deposited with them for the negative '
               'result described below.' + _N.SOURCE_R37,
    '_rejected':
        'The QA2 report of a member OUS also carries a per-block column '
        'headed "Mean Phase RMS (deg)", footnoted as a WVR-corrected value '
        'averaged over all basebands and scans, and it is NOT the same '
        'quantity: over the 225 blocks where both exist the ratio of the two '
        'runs from 0.07 to 5.7, and the QA2 column gives 57-137 degrees for '
        'compact-array blocks whose longest baseline is 49 m, which is not '
        'physical.  It is therefore not used.  The QA0 figure used here is '
        'self-validating -- the report prints the same number in microns and '
        'in degrees and the two agree through the wavelength -- and it '
        'behaves like a tropospheric quantity, rising with baseline length.',
    'measured_here': True,
    'superseded_declaration': {
        '_was': 'a two-sided -12/+17 per cent bracket from a superseded '
                'campaign record, then a one-sided +0/+20 per cent declared '
                'with no reference at all',
        'declared_one_sided': [0.05, 0.20],
        'declared_two_sided': [-0.12438328424153167, 0.16683704409598876]},
    'blocks': blocks,
}
json.dump(OUT, open(os.path.join(DEST, 'decor_r13.json'), 'w'), indent=1,
          sort_keys=False)
print('%d blocks with a recorded path rms; %d QA0 reports carried no numeric '
      'value' % (len(blocks), len(nofile)))
