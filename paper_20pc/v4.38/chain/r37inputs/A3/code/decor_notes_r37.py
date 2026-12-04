"""r37-I/A3: the rewritten notes of r13inputs/decor_r13.json (one source; imported by
build_record.py and by patch_decor_record_A3.py).  v4.36 called the stored value the
"residual ... after the WVR correction", the correction ONE-SIDED and "a floor" -- all wrong
(r37 A3: referee_r37/A3_decor.md)."""
DOC = (
    'THE DECORRELATION TERM, ESTIMATED FROM THE QA0 PHASE-CALIBRATOR RECORD.  An artificial carrier '
    'is added to visibilities that the ALMA pipeline has already phase- and amplitude-calibrated, so it '
    'carries no atmospheric coherence loss, while a real carrier carries the loss of the block that '
    'recorded it.  This record carries, per execution block, the value the block\'s own QA0 report '
    'prints as "Phase rms: X microns" (= the AOS-check line "PHASECAL: Antenna-based phase rms on '
    'phaseCal: D degrees (X microns)"; older reports print only "Phase rms (Antenna,phaseCal): D deg '
    '(=X um)", entries with "format": "old_aoscheck").  It is the ANTENNA-BASED phase rms of the phase '
    'calibrator ACROSS ALL ITS SCANS of the block, after the water-vapour-radiometer correction and '
    'BEFORE phase referencing (the report caption: "corrected phase rms across phase calibrator scans '
    'per antenna"); it is NOT the residual on the target.  Expressed as a path length it is '
    'frequency-independent, so the phase rms of any window follows from the window\'s own sky '
    'frequency.')
DIRECTION = (
    'NOT ONE-SIDED (r37; v4.36 said ONE-SIDED, which was wrong).  The across-scan calibrator rms '
    'over-estimates the target\'s residual where slow drifts dominate (referencing removes them) and '
    'under-estimates it where the calibrator-target separation, fast in-scan fluctuation or the '
    'antenna-versus-baseline factor dominate, so the sign of the error is not fixed by construction.  '
    'Check sources (phase-referenced like the target, never self-calibrated) in 23 blocks below 600 GHz '
    'kept measured/predicted coherence 0.75-1.63 (median 0.97): above 1 in every block with a QA0 '
    'phase rms above 50 deg, below 1 in the four at 20-50 deg (r37inputs/A3/checksource_A3.csv).  The '
    'correction is applied uniformly as an estimate, not as a bound.')
CAVEAT = (
    'Measured on the phase calibrator before referencing, so it contains slow drifts that referencing '
    'removes and omits the interpolation onto the target, the calibrator-target separation and the '
    'baseline-versus-antenna factor; the target\'s actual loss can be smaller or larger.  The per-'
    'integration averaging of the solutions is not printed in the report.  ALMA Technical Handbook '
    'Sec. 10.4.11; ALMA Memo 620.')
SOURCE_R37 = (
    '  r37 (A3): the v4.36 harvest regex read only the "Phase rms: X microns" form; three blocks print '
    'the value only in the older "Phase rms (Antenna,phaseCal): D deg (=X um)" form and were added from '
    'their frozen report text (r37inputs/A3/qa0txt/, r37inputs/A3/code/patch_decor_record_A3.py); '
    'build_record.py now reads both forms.')
