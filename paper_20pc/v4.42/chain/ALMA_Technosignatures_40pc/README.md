# Data record for an Archival ALMA Search for Technosignatures toward Stars within 40 pc

The machine-readable data and the code behind an archival search for
narrow-band radio technosignatures toward stars within 40 pc in public ALMA
observations. The article holds the method and the conclusions; this archive
holds what they were computed from and the programs that recompute them.

**Cite as:** White G. J. and Dey R., Data record for an Archival ALMA Search for Technosignatures toward Stars within 40 pc, Zenodo (DOI to be reserved by the authors), together with the article it supports.

## Contents

```
ALMA_Technosignatures_40pc/
  README.md
  catalogues/
    spectral_windows.csv                 1663 rows
    stellar_sample.csv                     90 rows
    alma_projects.csv                      84 rows
    execution_blocks.csv                  415 rows
    frequency_coverage.csv                 46 rows
    count_accounting.csv                   36 rows
    block_ledger.csv                       18 rows
    recalibration_reconciled.csv          208 rows
    re_extraction_status.csv               52 rows
    code_generations.csv                   12 rows
    window_code_generations.csv          2703 rows
    window_sign_response.csv             1663 rows
    block_sessions.csv                    691 rows
  candidates/
    threshold_crossings.csv                53 rows
    molecular_line_matches.csv            111 rows
    recurrence_tests.csv                   33 rows
    above_all_controls.csv                 11 rows
    drift_pair_accounting.csv              11 rows
    repeat_epoch_readings.csv             337 rows
    repeat_injections.csv                 261 rows
    leader_repeat_rows.csv                 12 rows
    secondary_peaks.csv                     7 rows
    candidate_table.csv                    47 rows
    crossings_at_star.csv                  76 rows
    line_repeat_readings.csv               15 rows
    line_repeat_blocks.csv                 90 rows
    cell_checks.csv                        10 rows
    crossings_by_data_set.csv              90 rows
    methanol_dco_n2h_matches.csv           77 rows
  sensitivity/
    class_A_limits.csv                    405 rows
    class_B_limits.csv                   1258 rows
    class_A_limit_uncertainty.csv         405 rows
    system_limits.csv                      60 rows
    qa0_phase_rms.csv                     407 rows
    check_source_coherence.csv             26 rows
    injection_recovery.csv               4032 rows
    injection_trials.csv                10332 rows
    completeness_parameters.csv             9 rows
    response_injection_trials.csv       19762 rows
    response_parameters.csv                 4 rows
    completeness_calibration.csv           15 rows
    sensitivity_resampling_windows.csv    390 rows
    sensitivity_resampling_pool.csv        49 rows
    sensitivity_resampling_parameters.csv      7 rows
    recombined_field_values.csv             4 rows
    injection_grid_offsets.csv          10332 rows
    best_window_calibration.csv            60 rows
    window_upper_limits.csv               405 rows
    system_upper_limits.csv                60 rows
    injection_records.csv              757500 rows
    window_channels.csv                1168358 rows
    injection_mask_intervals.csv           49 rows
    injection_parameters.csv               14 rows
    system_limits_at_star.csv              60 rows
    system_calibration.csv                 60 rows
  statistics/
    control_field_statistics.csv          405 rows
    chance_resampling_windows.csv        1620 rows
    chance_resampling_blocks.csv          528 rows
    chance_resampling_parameters.csv      108 rows
    control_correlation.csv                13 rows
    control_correlation_windows.csv       405 rows
    event_membership.csv                   59 rows
    chance_allowance_table.csv             92 rows
    recurrence_windows.csv                 96 rows
    stellar_rate_by_array.csv               2 rows
    recurrence_control_triggers.csv        96 rows
    look_elsewhere_groups.csv             234 rows
    recurrence_parameters.csv              11 rows
    above_threshold_cells.csv               7 rows
    null_distribution_tests.csv            39 rows
    recalibration_blocks.csv              310 rows
    extractor_version_sample.csv           61 rows
    visibility_compactness.csv             51 rows
    weaker_cells.csv                        6 rows
    chance_comparisons.csv                 33 rows
    rule_grid.csv                           8 rows
    coincidence_window_peaks.csv         2671 rows
    coincidence_candidates.csv             30 rows
    extractor_reproduction.csv            288 rows
    continuum_check.csv                     9 rows
    alpha_cen_self_calibration.csv          4 rows
    coarse_windows_at_star.csv           1201 rows
    cell_rule_windows.csv                 399 rows
    article_values.csv                    328 rows
    prevalence_curve.csv                  101 rows
    at_star_resampling_windows.csv       2025 rows
    at_star_resampling_blocks.csv         660 rows
    at_star_resampling_parameters.csv     115 rows
    at_star_cell_rule_windows.csv         399 rows
    at_star_block_arrays.csv              255 rows
    at_star_stellar_rate_windows.csv      280 rows
    at_star_repeat_windows.csv             79 rows
    at_star_weaker_star_windows.csv        59 rows
    at_star_weaker_control_windows.csv    399 rows
    at_star_level_trigger_counts.csv     1620 rows
    at_star_level_windows.csv            1596 rows
    repeat_drift_intervals.csv             21 rows
    at_star_level_shares.csv             1596 rows
    at_star_level_telluric.csv              4 rows
    at_star_second_group.csv                3 rows
    at_star_parameters.csv                 11 rows
  figures/
    figure_data.csv                         7 rows
    figure_sources.csv                     20 rows
  documentation/
    column_descriptions.md                108 tables described
  code/
    comparison_at_star.py
    dsign_summary.py
    upper_limits.py
    candidate_counts.py
    reproduce.py
    revised_analyses.py
    sensitivity_summary.py
    completeness.py
    response_ratio.py
    recurrence_expectation.py
    chance_expectation.py
    block_rates.py
    recurrence_blocks.py
    coincidences.py
    cell_rules.py
    search_statistic.py
    control_positions.py
    injection_recovery.py
    line_mask.py
    phase_calibrator_checks.py
    requirements.txt
    pipeline/                          73 programs as run, SHA256SUMS, requirements.txt
    figures/                           28 figure programs and helpers as run, SHA256SUMS
    injection_campaign/                17 programs of the per-window injections as run, SHA256SUMS
    revised/                           416 files: the programs of the revised calculations as run and their inputs, SHA256SUMS
```

`documentation/column_descriptions.md` describes every file and every column,
with units and joins; the files and their descriptions are generated from one
specification. Each `.csv` is comma-separated with one header row. Every row
carries the ALMA execution-block identifier and, where it applies, the project
code (cite as `ADS/JAO.ALMA#` followed by its value).

## Rebuilding the article's statistics

Python 3 with `numpy`, `scipy` and `pandas` (`code/requirements.txt` names the releases
the article was computed with) and nothing outside this archive:

```
cd code
python3 reproduce.py              # the next eight, compared with statistics/article_values.csv
python3 comparison_at_star.py     # every comparison with chance the article prints (windows read at the star)
python3 dsign_summary.py          # where each spectrum was read, the crossings at the stars, the per-system summaries
python3 upper_limits.py           # the per-window upper limits (curves refitted from the injection records) and the prevalence bound
python3 completeness.py           # the Class A completeness factor and its intervals
python3 response_ratio.py         # the channel-response ratio and factor of every class and averaging mode
python3 coincidences.py           # the observed cross-star coincidence counts (sky frequencies of all records)
python3 candidate_counts.py       # the candidate counts of the candidate table
python3 revised_analyses.py       # reruns revised/: coarse limits, selection test, coverage, forecast, typical limit, stacked Proxima limit, scaled comparisons
```

As first read, not used in the article: the same kinds of reading on every
window, including the windows whose spectrum was read away from the star.

```
python3 chance_expectation.py     # the largest-cell comparison, both field readings
python3 cell_rules.py             # the any-cell, every-cell and weaker-cell rows, the joint correction, the array split
python3 sensitivity_summary.py    # the per-system median, the count at 1e15 W, their resampling
python3 recurrence_expectation.py # the widened-window repeat comparison and its two objects
python3 block_rates.py            # the weaker cells with the control rate re-estimated per block resampling
python3 recurrence_blocks.py      # the widened repeat test with whole blocks: one object and the look-elsewhere chance
```

`reproduce.py` exits with status 0 when every quantity agrees with the
article. The tolerance is the article's own precision: a rebuilt quantity
agrees when, written to the digits the article prints, it is the article's
value. The Monte Carlo programs draw from the seeds in their parameter files
(chance comparison 310; completeness bootstrap 1800; sensitivity resampling 1300028); with those seeds and the NumPy release named there they repeat the
computation reported draw for draw, and `reproduce.py --seed-offset 1` shows
the size of the Monte Carlo error. The inputs are the `statistics/at_star_*`
tables (for the windows read at the star: every window's control count and
exceedances, its attribution, the per-block exceedance counts, the
atmospheric counts, the cell tallies, the near-trigger events, the weaker
cells and the repeat windows), `sensitivity/injection_trials.csv` with
`completeness_parameters.csv` (10332 injection trials in 49
windows), and the three `sensitivity/sensitivity_resampling_*` tables. The
control positions of every window are reproducible from `ring_seed` in
`statistics/control_field_statistics.csv`, and blocks are grouped into
observing sessions by `catalogues/block_sessions.csv`.

Four reference implementations of the published definitions run their own
known-answer tests:

```
python3 search_statistic.py --demo
python3 control_positions.py --check ../statistics/control_field_statistics.csv
python3 line_mask.py --check ../candidates/threshold_crossings.csv ../candidates/molecular_line_matches.csv
python3 injection_recovery.py --compare ../sensitivity/injection_recovery.csv
```

## The search pipeline

`code/pipeline/` holds the programs that took the public execution blocks to
the per-window statistics, byte-identical to the copies that ran
(`code/pipeline/SHA256SUMS`), with the releases they ran under
(`code/pipeline/requirements.txt`, CASA included). They read calibrated
visibilities, which are not distributed here, so the search itself cannot be
re-run from this archive alone; it can be re-run from the ALMA Science Archive
with this code.

## Where each spectrum was read

The phase rotation to a star must use the sign convention of ALMA's
visibilities, in which a point source at direction cosines (l, m) gives
V = S exp(+2 pi i (u l + v m) nu / c). The as-run extractor, continuum map,
visibility test and visibility injector of `code/pipeline/` use the opposite
sign, so each stored spectrum of a star away from its phase centre samples the
point reflected through the phase centre (the injected test carriers were
reflected too, which is why the injections could not reveal it).
`code/pipeline_signfix/` holds the same four programs with the sign corrected
and nothing else changed (`code/pipeline_signfix/SHA256SUMS`), and
`selftests/offcentre_signtest.py`, which needs neither CASA nor data: run on an
extractor it reads a point source placed off centre and the program's own
injected tone, and exits 0 only if both are read at the source. The as-run
extractor fails it and the corrected one passes.
`catalogues/window_sign_response.csv` gives, for every window, the response of
the star at the point first read and how the window is used: read at the star
as stored (response at least 0.9), re-read at the star with the corrected
programs, or left out of every limit, count and comparison (every other window
read away from the star). `candidates/crossings_at_star.csv` and
`sensitivity/system_limits_at_star.csv` are the crossings and the trigger-level
system values on that basis, and `code/dsign_summary.py` rebuilds the counts
from them.

## The upper limits

Every fine-channel window of the systems searched at the star was calibrated by
injecting continuous drifting carriers into its own stored dynamic spectrum at
the star and running the survey's search, grouping and line mask on the result.
`sensitivity/injection_records.csv` holds every carrier (with the seed of its
window), `sensitivity/window_upper_limits.csv` each window's recovery curve and
upper limit, `sensitivity/system_upper_limits.csv` each system's limit, and
`sensitivity/window_channels.csv`, `sensitivity/injection_mask_intervals.csv`
and `sensitivity/injection_parameters.csv` what the prevalence bound needs
(`statistics/prevalence_curve.csv`). `code/upper_limits.py` refits every
window's curve from its records and rebuilds the limits and the bound the
article prints. The programs that ran the injections on the stored products
are in `code/injection_campaign/` (`SHA256SUMS`); they need the stored
products, which this record does not hold.

## The figure programs

`code/figures/` holds the programs that drew the article's figures, byte-identical
to the copies that ran in the build (`code/figures/SHA256SUMS`), with the
helpers they import. They read the build's own records and its macro layer, so
they do not run from this archive alone; the values each panel plots are the
deposited columns named in `figures/figure_sources.csv`.

## Not here

The calibrated visibilities (of order a terabyte) and the per-window extracted
spectra. The dynamic spectra around each threshold crossing are a second file
of this record.

## Data sets

The set columns (set_name, data_set, set, event) use the names of the article's table of data sets: main sample (every expectation
and limit), the check data -- reserved (blocks set aside by a hash of the block identifier), later archival
(searched after the main sample was closed) and searched last (blocks toward main-sample stars searched after
that) -- and the control stars beyond 40 pc. catalogues/block_ledger.csv gives the full block accounting behind
that table. The Lupus star is named Gaia DR3 6015967739554000768 in every display column, as in the article; the
archive name of the field-centre source (ALMA J153702653-33192492) is kept only where it is a key (target_id,
system, system_id, phase_centre_source), so that every join still works.

## Joins

* a **window** is (`target_id`, `eb`, `nu_lo_GHz`, `nu_hi_GHz`); all four
  fields are needed, because 14 stars share spectral windows of one
  block and (`eb`, `nu_lo_GHz`, `nu_hi_GHz`) alone repeats over 66
  rows of `catalogues/spectral_windows.csv` (35 windows would be lost);
* a **position** is `target_id`; `star` is the designation the components of a
  pair share;
* a **crossing** is (`eb`, `nu_topo_GHz`) and belongs to the window whose
  edges contain its frequency.

## Conventions

* Frequencies are topocentric, as the correlator delivered them, except where
  a column name says `nu_star` or a description says the star rest frame.
* A velocity offset is positive where the crossing lies above the transition.
* EIRP limits are at 90 per cent completeness for a carrier inside the
  searched drift range.
* Reaching the trigger is not a detection; the dispositions in
  `candidates/threshold_crossings.csv` say what each crossing is.

## Licence

Creative Commons Attribution 4.0 International (CC BY 4.0), as recorded on the archive landing page. The external survey limits in `figures/figure_data.csv` are the published values of the works cited in that file and are reproduced there with attribution.
