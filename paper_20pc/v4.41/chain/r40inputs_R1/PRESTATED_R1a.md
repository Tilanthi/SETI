# R1 (a) — direct phase-centre test above the trigger: rules fixed BEFORE any field is processed
Written 2026-12-06 ~14:00Z (sha256 recorded in R1.md and on hyd r40/R1/PRESTATED_R1a.md). No (a) block had been
downloaded or searched when this was written.

## Question
Do near-trigger and above-trigger noise peaks of the survey's search occur more often near the 7 m phase centre than
in the survey's control annulus, in fields that have NO star at the phase centre? The answer (a rate ratio with an
interval, above T = 5, 5.25, 5.5) calibrates the phase-centre correction of the surplus discussion (C1/G4/G5).

## Block selection (from the ALMA obscore dump of 2026-12-04, T6's)
1. 7 m array only (ACA 'CM' antennas, no 12 m antennas), Band 6 or 7 (as 210 of the survey's 215 7 m Class A windows),
   single pointing (is_mosaic false), science observation, public on 2026-12-06.
2. At least one spectral window with channel width ≤ 1,000 kHz (survey Class A 7 m: 61–977 kHz).
3. Extragalactic science target, so the phase centre holds at most a faint galaxy whose lines are far broader than
   a channel: scientific_category ∈ {Active galaxies, Galaxy evolution, Cosmology}. ('Local Universe' MOUS are
   excluded: almost all are short flux-reference visits.) MOUS with total on-source time < 600 s excluded.
4. One execution block per MOUS: the smallest public ASDM of the MOUS; blocks > 8 GB excluded (disk/time).
5. Order: by ASDM size ascending; process up to 45 blocks (target ≥ 40 that complete).
6. Pipeline-calibrated deliveries only (calapply.txt); a block that fails calibration is recorded and skipped.

## Measurement (identical code for every block; bin/pc_window.py, T2's t2_core = survey extractor + search arithmetic)
- Every searched spw of the block that has ≥ 8 channels and channel width ≤ 1,000 kHz ('fine' windows); sign-corrected
  DFT; the survey's own probe geometry with the 'star' placed at the phase centre (PM 0, no parallax): 512 annulus
  controls (0.14–0.78 θ_PB, never inside 2 synthesised beams), search rings within 0.06 θ_PB.
- Extra positions (as T2 B4): near-centre disc = 50 positions uniform within one synthesised beam of the phase centre
  (excluding < 0.25 beam); ring of 50 at one synthesised beam; 6 matched clusters of 50 positions (one-beam discs about
  points of the control annulus) as the geometry-matched null.
- Events: maximal runs of channels with drift-maximised T ≥ threshold (cells_extract rule), outside the line mask.
- Line mask: the survey's 111 transitions ± 50 km/s at v = 0 in the data frame (Galactic/telluric), PLUS the same
  transitions ± 500 km/s at the target's catalogued systemic velocity (SIMBAD/NED redshift of the target name, looked
  up before processing; if none, only the v = 0 mask). Applied identically to every position of the window.
- Continuum at the phase centre (median of the extracted phase-centre intensity) recorded per window.

## Statistic (primary)
- Rate per position of unmasked events with T ≥ 5.0 (also ≥ 5.25, ≥ 5.5; and the 4 ≤ T < 5 band for comparison with
  T2's 1.23) in the near-centre disc, divided by the same rate in the 512 annulus controls, summed over windows.
- Interval: block bootstrap (resample blocks with replacement, 5,000 draws, seed 4010): 68 % and 90 % intervals;
  one-sided P that the ratio ≤ 1 (fraction of draws).
- Primary sample: windows whose phase-centre continuum is ≤ 20 mJy (the stars' regime: 0–2 mJy in T2's windows).
  All windows reported as a secondary row. The phase-centre point itself, the one-beam ring and the matched clusters
  are reported as secondary rows (the clusters must give ≈ 1: null check).
- (b) blocks: the phase centre of every re-extracted off-centre block is read the same way (pseudo-star) and reported
  as a separate row (not pooled with (a)).

## What is NOT done
- No per-field tuning, no removal of individual events after looking; no change of thresholds.

## Amendment 1 (2026-12-06 ~14:40Z, still before any (a) block was downloaded or searched)
- Name look-ups were done with CDS Sesame (SIMBAD, then NED); the SIMBAD TAP service returned 404 from both machines.
  57 of 73 selected targets resolve (a_redshift.json). For the 16 that do not: the 11 MACS cluster fields keep the
  v = 0 mask only (their galaxies lie at z ≈ 0.3–0.6, lines far broader than a channel); the three fields inside
  Local Group systems take the host's velocity — N12A (SMC, z = 0.000527 [158 km/s]) and HubbleV (NGC 6822,
  z = −0.000190 [−57 km/s]); the two Galactic Centre cloud fields (HCN-0.009_Balloon, HCN-0.085_T1) take the ±500 km/s
  mask at v = 0, which covers the Central Molecular Zone velocities.
- File: a_redshift.json (+ the host values above, applied by make_queue_r1.py).

## Amendment 2 (2026-12-06 19:05Z — AFTER the 45 selected fields had been processed and aggregated)
- Disclosed deviation: the remaining 28 eligible fields of the same list (a_selected_all.csv rows 46–73, ≤ 8 GB) are
  processed with identical code and rules and reported as a SECONDARY row ("all 73 eligible fields"), to narrow the
  above-trigger interval. The decision was taken after seeing the 45-field result; the PRIMARY result remains the
  pre-stated 45-field sample.
