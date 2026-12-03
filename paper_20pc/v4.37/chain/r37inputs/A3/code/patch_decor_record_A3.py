#!/usr/bin/env python3
"""r37-I/A3: patch r13inputs/decor_r13.json IN PLACE (idempotent; run once, result committed as a
frozen input):
  1. add the blocks whose QA0 report prints the phase rms only in the older AOS-check form
     "Phase rms (Antenna,phaseCal): D deg (=X um)" (the v4.36 regex missed them), parsed from the
     frozen report texts r37inputs/A3/qa0txt/<eb>.txt with the same patterns build_record.py uses;
  2. replace the record's _doc / _direction / _caveat (v4.36: "residual ... after", ONE-SIDED,
     "at least this large" -- wrong) with decor_notes_r37.py's, and append the r37 note to _source.
usage: python3 r37inputs/A3/code/patch_decor_record_A3.py   (from chain/)"""
import glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
CHAIN = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, HERE)
import decor_notes_r37 as N
REC = os.path.join(CHAIN, 'r13inputs', 'decor_r13.json')
rec = json.load(open(REC))
OLD = re.compile(r'Phase rms \(Antenna,phaseCal\):\s*([0-9.]+)\s*deg\s*\(=\s*([0-9.]+)\s*um\)')
added = []
for p in sorted(glob.glob(os.path.join(HERE, '..', 'qa0txt', '*.txt'))):
    eb = os.path.basename(p)[:-4]
    s = open(p).read()
    if re.search(r'Phase rms:\s*([0-9.]+)\s*microns', s):
        assert eb in rec['blocks'], eb + ': new-format value but absent from the record'
        continue
    m = OLD.search(s)
    if not m:
        continue                                   # e.g. eps Eri's best block: "N/A", no old line
    fr = re.search(r'Repr\. frequency\s*([0-9.]+)\s*GHz', s)
    bl = re.search(r'Baselines\s+([0-9.]+)m\s*--\s*([0-9.]+)m', s)
    ar = re.search(r'Array\s+([0-9.]+)\s*\[m\]', s)
    r = {'path_rms_um': float(m.group(2)), 'qa0_report': 'uid___%s.qa0_report.pdf' % eb,
         'repr_freq_ghz': float(fr.group(1)), 'bl_min_m': float(bl.group(1)),
         'bl_max_m': float(bl.group(2)), 'array_m': float(ar.group(1)),
         'format': 'old_aoscheck', 'stated_aoscheck_deg': float(m.group(1))}
    if eb in rec['blocks']:
        assert rec['blocks'][eb] == r, eb
    else:
        rec['blocks'][eb] = r
        added.append(eb)
rec['_doc'] = N.DOC
rec['_direction'] = N.DIRECTION
rec['_caveat'] = N.CAVEAT
if N.SOURCE_R37 not in rec['_source']:
    rec['_source'] += N.SOURCE_R37
rec['blocks'] = dict(sorted(rec['blocks'].items()))
json.dump(rec, open(REC, 'w'), indent=1, sort_keys=False)
print('decor_r13.json: %d blocks (%d added: %s)' % (len(rec['blocks']), len(added), ', '.join(added)))
