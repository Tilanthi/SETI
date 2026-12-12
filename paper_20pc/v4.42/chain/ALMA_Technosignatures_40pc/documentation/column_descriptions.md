# Column descriptions

Every table in this archive is described here: what each file holds, how it joins the others, and what every column means and is measured in. The descriptions and the files are generated together from one specification, so a documented column that the file does not have, or a column the documentation does not mention, is not possible.

A blank unit means the quantity is a count, a flag, a name or a ratio. A flag is written 1 or 0 and never as a word. An empty field means the value does not apply or is withheld, and never zero; each file header says which.

## `catalogues/spectral_windows.csv`

1663 rows, 45 columns.

One row per searched spectral window: the window-level measurement every count in the article is formed from.

A window is identified by its target identifier, its execution block and its frequency edges; those four fields are unique over the table.

Two readings of the trigger are given. The adopted statistic is read over the whole primary beam (trigger_whole_beam) and is the one the crossing table is built on; trigger_narrow_field is the same statistic read over the narrower extraction field, which drops the integrations whose pointing falls outside it. They differ on six rows, which trigger_flags_agree selects without recomputation.

An empty field is a value that does not apply, never a zero: the control terms are measured on the fine-channel windows and are empty on the coarse ones.

**Joins.** star joins stellar_sample.csv; eb joins execution_blocks.csv; (target_id, eb, nu_lo_GHz, nu_hi_GHz) joins the sensitivity tables and control_field_statistics.csv -- all four fields, because two positions can share one window of one block, and (eb, nu_lo_GHz, nu_hi_GHz) alone is duplicated here; a crossing is tied to its window by frequency CONTAINMENT in (nu_lo_GHz, nu_hi_GHz), not by equality with crossing_nu_topo_GHz.

| column | unit | description |
|---|---|---|
| `star` | -- | star designation, as used throughout the article and in every file here |
| `system` | -- | system identifier; the components of a bound pair share it |
| `target_id` | -- | identifier the window was extracted under, which distinguishes the components of a pair observed in one execution block |
| `ra_deg` | deg | right ascension of the extraction position, ICRS |
| `dec_deg` | deg | declination of the extraction position, ICRS |
| `eb` | -- | ALMA execution block (ASDM) identifier; with the project code this retrieves the original data from the ALMA Science Archive |
| `project_code` | -- | ALMA project code, cited as ADS/JAO.ALMA# followed by this value |
| `date_utc` | date | UTC date of the block's first integration at the star |
| `t_start_mjd` | d | the block's first integration at the star, MJD (UTC), read from the extracted data |
| `band` | -- | ALMA receiver band |
| `nu_lo_GHz` | GHz | lower edge of the spectral window, topocentric as delivered |
| `nu_hi_GHz` | GHz | upper edge of the spectral window, topocentric as delivered |
| `chan_width_Hz` | Hz | delivered channel width |
| `on_source_s` | s | on-source integration time at this position |
| `n_int` | -- | integrations retained at this position |
| `rms_mJy` | mJy | per-channel noise at the extraction position |
| `smin_mJy` | mJy | amplitude limit at the trigger, five times the noise divided by the primary-beam response |
| `theta_pb_arcsec` | arcsec | primary-beam FWHM, 1.22 lambda / D, of the annulus this window was searched with |
| `array` | -- | 12m or 7m: the array that observed the window, from the archive |
| `geometry_provenance` | -- | corrected-geometry where the window was extracted with the dish read from the data; frozen-geometry where it predates that repair and its annulus assumed a 12 m dish |
| `pb_offset_arcsec` | arcsec | angular offset of the star from the phase centre |
| `pb_atten` | -- | primary-beam response at the star, between 0 and 1, for the 1.22 lambda/D beam the search code uses (the limits use the documented 1.13 lambda/D beam: sensitivity/class_A_limits.csv eta_beam_retained) |
| `dist_pc` | pc | distance adopted for the star |
| `search_class` | -- | A where the window resolves a carrier in one channel, B where the channel is coarse |
| `drift_max_Hz_s` | Hz/s | largest drift rate searched in this window |
| `a_max_m_s2` | m/s2 | line-of-sight acceleration that corresponds to it |
| `n_drift_trials` | -- | drift trials searched |
| `n_search_cells` | -- | search cells in this window, channels times drift trials |
| `n_ind_cells` | -- | independent cells after the correlation between neighbouring drift trials is accounted for |
| `eirp_p90_W` | W | adopted 90 per cent completeness EIRP limit; the smearing retention divided out is the one measured on the delivered channel response, not the transform-limited form |
| `eirp_p90_lo_W` | W | lower end of its interval: the dispersion measured between the directly injected windows, the same pair of factors on every row, and not a bound measured in this window's own band and channelisation |
| `eirp_p90_hi_W` | W | upper end of that interval, on the same basis |
| `completeness_basis` | -- | injected where this window carries its own injection ladder, transferred where its completeness comes from the calibration of completeness_calibration.csv |
| `T_star_narrow_field` | -- | de-drifted search statistic at the stellar position, read over the narrower extraction field |
| `T_ctrl_max_narrow_field` | -- | largest statistic among the window control positions, same field |
| `n_ctrl` | -- | control positions in this window ensemble |
| `n_ctrl_trig` | -- | how many of them reach the trigger |
| `mask_attr_share` | -- | share of those control exceedances the attribution mask takes, in the star rest frame |
| `unmasked_fraction` | -- | fraction of this window channels lying OUTSIDE the attribution mask, evaluated in the star own rest frame. The survey constrains nothing inside the mask, so a window at 0 carries no limit and is not in any distribution of limits in the article; blank where a velocity term is missing and the value would depend on it |
| `telluric_factor` | -- | factor by which the remaining exceedances are reduced by the atmospheric screen, applied to the crossings on the same radius and in the same topocentric frame |
| `trigger_whole_beam` | -- | 1 where this window holds a threshold crossing under the adopted whole-beam statistic |
| `trigger_narrow_field` | -- | 1 where it holds one under the narrower extraction field |
| `trigger_flags_agree` | -- | 1 where the two readings agree, 0 on the nine rows where they do not |
| `crossing_nu_topo_GHz` | GHz | frequency of the adopted crossing this window holds, empty where it holds none; it can differ from the narrower field's own peak in the same window |
| `disposition` | -- | disposition carried in the crossing table, where there is one |

## `catalogues/stellar_sample.csv`

90 rows, 22 columns.

One row per searched target identifier: the sample the survey was carried out on, with what was searched toward each position.

There are 90 identifiers over 87 designations and 83 systems; the difference is the components of bound pairs, which share a designation and sometimes a system but were extracted at their own positions. The article count of searched stars is a count of these identifiers.

Two searched-last execution blocks lie outside the window extent of this deposit; the two crossings they hold are in threshold_crossings.csv and are not counted in the per-star window totals here.

**Joins.** target_id joins spectral_windows.csv and the sensitivity tables; star joins threshold_crossings.csv and recurrence_tests.csv.

| column | unit | description |
|---|---|---|
| `star` | -- | star designation, as used throughout the article |
| `system` | -- | system identifier; the components of a bound pair share it |
| `target_id` | -- | identifier the windows were extracted under; unique over this table |
| `ra_deg` | deg | right ascension of the extraction position, ICRS |
| `dec_deg` | deg | declination of the extraction position, ICRS |
| `dist_pc` | pc | distance adopted for the star |
| `n_blocks` | -- | execution blocks searched toward this position |
| `n_windows` | -- | spectral windows searched toward it |
| `n_windows_class_A` | -- | of those, windows that resolve a carrier in one channel |
| `n_windows_class_B` | -- | of those, windows with a coarse channel |
| `bands` | -- | ALMA receiver bands with at least one searched window, joined by + |
| `nu_min_GHz` | GHz | lowest window edge searched toward this position |
| `nu_max_GHz` | GHz | highest window edge searched toward it |
| `on_source_h` | h | summed on-source time over its windows; windows of one block overlap in time, so this is a window total and not an observing duration |
| `eirp_p90_min_W` | W | deepest 90 per cent completeness EIRP limit among its windows |
| `eirp_p90_median_W` | W | median of that limit over its windows |
| `n_crossings_whole_beam` | -- | threshold crossings in its windows under the adopted whole-beam statistic |
| `n_crossings_narrow_field` | -- | the same count under the narrower extraction field |
| `project_codes` | -- | ALMA project codes its blocks belong to, joined by + |
| `position_bounded` | -- | 1 if the positional loss of its limits is bounded; 0 for the systems whose limits hold only if the adopted position is right, which the per-system summaries of the article leave out |
| `name_in_article` | -- | the designation the article prints for this position, as plain text (catalogue spacing, Greek letters spelled out) |
| `phase_centre_source` | -- | filled on the one row whose target_id is not the star itself but the ALMA source at the field centre, 5.75 arcsec from it, under whose name the archive holds the data; empty elsewhere |

## `catalogues/alma_projects.csv`

84 rows, 3 columns.

One row per ALMA project whose data the article uses: the list the Acknowledgements refer to.

used_for says which part of the work the project's blocks enter: the carrier search with its coarse windows and check data, the bright stars and refresh data, or the star-free 7 m fields of the phase-centre test. A project is listed once, under the first of these that uses it.

**Joins.** project_code joins execution_blocks.csv.

| column | unit | description |
|---|---|---|
| `project_code` | -- | ALMA project code |
| `cite_as` | -- | the form in which ALMA asks for the project to be cited |
| `used_for` | -- | the part of the work that uses the project's data |

## `catalogues/execution_blocks.csv`

415 rows, 20 columns.

One row per execution block of the main sample: the archival accounting that ties every searched window to a retrievable observation.

The dates are each block's own: the first integration at the star, read from the data the search extracted. The extraction propagated each star's Gaia DR3 position (proper motion and parallax) to the median time of the block's own integrations, read from the same data, so no position depends on the archive_epoch columns. Those give the start epoch the archive query returns; for the blocks whose archive_epoch_source is ous it is the earliest block of the block's observing unit, not the block itself.

The block identifier and the project code together retrieve the original data from the ALMA Science Archive, where the project code is cited as ADS/JAO.ALMA# followed by its value.

archive_epoch_source records where the archive epoch was read: block means the block's own recorded start, ous that it was resolved through the member observing unit instead.

The blocks searched last (toward main-sample stars, after the later archival set was closed) have rows of their own; their windows are counted from the search record of those blocks, two of them hold a threshold crossing, and the project code is given where the archive resolves the block (empty otherwise; the block identifier alone retrieves it).

The block sets outside these two -- the reserved blocks, the later archival blocks, the control stars beyond 40 pc, and the blocks that were not searched and why -- are counted in catalogues/block_ledger.csv, which the article's table of data sets summarises; this table does not duplicate it.

**Joins.** eb joins spectral_windows.csv, threshold_crossings.csv and recurrence_tests.csv.

| column | unit | description |
|---|---|---|
| `eb` | -- | ALMA execution block (ASDM) identifier |
| `project_code` | -- | ALMA project code; cite as ADS/JAO.ALMA# followed by this value |
| `date_utc` | date | UTC date of the block's first integration at the star |
| `first_integration_utc` | -- | the block's first integration at the star, UTC, ISO 8601 to the second |
| `first_integration_mjd` | d | the same, MJD (UTC) |
| `archive_epoch_mjd` | d | the start epoch the archive query returns for the block, MJD; first_integration_mjd is the block's own |
| `archive_epoch_source` | -- | block where that epoch is the block's own recorded start, ous where it is the earliest block of its observing unit |
| `bands` | -- | ALMA receiver bands searched in this block, joined by + |
| `n_targets` | -- | target identifiers searched in it |
| `targets` | -- | their star designations, joined by + |
| `n_windows` | -- | spectral windows searched in it |
| `n_windows_class_A` | -- | of those, fine-channel windows |
| `n_windows_class_B` | -- | of those, coarse-channel windows |
| `nu_min_GHz` | GHz | lowest window edge searched in it |
| `nu_max_GHz` | GHz | highest window edge searched in it |
| `on_source_h` | h | largest on-source time among its windows, which is the block's own on-source duration at that position |
| `theta_pb_median_arcsec` | arcsec | median recorded primary-beam FWHM of its windows; the compact array is identifiable by it |
| `n_crossings_whole_beam` | -- | threshold crossings in it under the adopted whole-beam statistic |
| `n_crossings_narrow_field` | -- | the same count under the narrower extraction field |
| `set_name` | -- | the block set this row belongs to: main sample, or blocks searched last for the blocks searched last |

## `catalogues/frequency_coverage.csv`

46 rows, 14 columns.

One row per contiguous island of searched frequency: the union the windows cover, with what was searched in each part of it.

Islands are formed by merging the topocentric edges of all searched windows, so the widths here sum to the searched union and not to the sum of the window widths, which double-counts the frequencies two blocks share.

masked_GHz is the width inside the island covered by the attribution mask, computed as the adopted half-width about every transition of molecular_line_matches.csv WITH in_mask = 1, which is every row of that file: the mask is the whole query, one rule for every species. The survey constrains nothing inside the masked width.

**Joins.** nu_lo_GHz and nu_hi_GHz bracket the windows of spectral_windows.csv that fall in the island; the transitions are those of molecular_line_matches.csv with in_mask = 1 and a rest frequency inside it.

| column | unit | description |
|---|---|---|
| `island` | -- | island number, ordered by frequency |
| `nu_lo_GHz` | GHz | lower edge of the island, topocentric |
| `nu_hi_GHz` | GHz | upper edge of the island, topocentric |
| `width_GHz` | GHz | its width |
| `bands` | -- | ALMA receiver bands contributing to it, joined by + |
| `n_windows` | -- | searched windows lying inside it |
| `n_windows_class_A` | -- | of those, fine-channel windows |
| `n_windows_class_B` | -- | of those, coarse-channel windows |
| `n_targets` | -- | target identifiers with a window inside it |
| `n_blocks` | -- | execution blocks with a window inside it |
| `masked_GHz` | GHz | width inside the island covered by the attribution mask |
| `masked_fraction` | -- | that width as a fraction of the island width |
| `n_masked_transitions` | -- | transitions of the MASK (molecular_line_matches.csv with in_mask = 1) whose rest frequency lies inside it |
| `n_crossings_whole_beam` | -- | threshold crossings inside it under the adopted statistic |

## `candidates/threshold_crossings.csv`

53 rows, 43 columns.

One row per threshold crossing: every cell in the survey whose de-drifted search statistic reached the trigger at a stellar position, under the adopted whole-beam statistic.

trigger_whole_beam is 1 on every row by construction, because this is the adopted set; trigger_narrow_field records whether the same window also holds a crossing under the narrower extraction field, and it is 0 on two rows. Four further windows hold a narrow-field crossing and no adopted one; they are in spectral_windows.csv with trigger_flags_agree = 0.

atmospheric_flag marks the one crossing the atmospheric screen removes from both sides of the chance comparison. It is a crossing, it is unattributed, and it is tested for recurrence; what the flag records is that it is excluded from the comparison with chance, because the control side is screened on the same radius in the same topocentric frame.

masked_transition and masked_dv_kms give the nearest transition of the attribution mask in the star rest frame. nearest_transition gives the nearest catalogued transition of any species in the wider query, which is a different quantity: a crossing can be far from any masked line and close to an unmasked one.

An empty field is a value withheld, not a zero.

**Joins.** star_in_sample joins stellar_sample.csv; (eb, nu_topo_GHz) is unique and joins recurrence_tests.csv; the window is the row of spectral_windows.csv with the same eb whose edges CONTAIN nu_topo_GHz -- two crossings lie at a frequency the narrower field never reported in the same window, so a join on a frequency column finds neither; two further crossings lie in blocks searched last outside the window catalogue and carry in_window_catalogue = 0.

| column | unit | description |
|---|---|---|
| `star` | -- | star designation of the position the crossing was found at |
| `star_in_sample` | -- | designation under which the sample table counts that position; it differs from star for the one component whose extractions are second readings of windows the sample counts under its primary |
| `eb` | -- | ALMA execution block (ASDM) identifier of the discovery block |
| `project_code` | -- | its ALMA project code; cite as ADS/JAO.ALMA# followed by this value |
| `date_utc` | date | UTC date of that block |
| `band` | -- | ALMA receiver band |
| `nu_topo_GHz` | GHz | crossing frequency as delivered by the correlator |
| `nu_star_GHz` | GHz | the same frequency in the star rest frame: nu_topo_GHz x (1 - v_bary_kms/c) x (1 + v_sys_kms/c), c = 299792.458 km/s |
| `v_bary_kms` | km/s | topocentric-to-barycentric velocity term of the discovery block at its own pointing and mid-time, as used in nu_star_GHz |
| `v_sys_kms` | km/s | systemic velocity of the star, as used in nu_star_GHz |
| `window_nu_lo_GHz` | GHz | lower edge of the window that holds it, empty for the searched-last crossings |
| `window_nu_hi_GHz` | GHz | upper edge of that window |
| `search_class` | -- | class of the search that found the crossing, A fine or B coarse; for the two crossings in blocks searched last, whose host window is outside the extent of spectral_windows.csv, it is the class of the fine-channel search they were found in, so a query on this column returns every Class A crossing the article reports |
| `in_window_catalogue` | -- | 1 where the host window is in spectral_windows.csv, 0 for the two crossings in blocks searched last outside its extent |
| `T_star` | -- | de-drifted search statistic at the stellar position, the quantity of Eq. 1 |
| `T_ctrl_max` | -- | largest statistic among that window control positions |
| `rms_mJy` | mJy | per-channel noise of the host window at the extraction position |
| `eirp_p90_W` | W | that window 90 per cent completeness EIRP limit |
| `masked_transition` | -- | nearest transition of the attribution mask in the star rest frame |
| `masked_dv_kms` | km/s | stellar-frame offset from it, positive where the crossing lies above the transition in frequency |
| `mask_coincident_not_attributed` | -- | 1 where the crossing lies inside the mask and is not attributed |
| `attributed` | -- | 1 where the crossing is attributed to a catalogued transition |
| `nearest_transition` | -- | species of the nearest catalogued transition of any species, from the wider catalogue query; empty where the query is not deposited |
| `nearest_transition_qn` | -- | its quantum numbers as the catalogue gives them |
| `nearest_transition_GHz` | GHz | its rest frequency |
| `nearest_transition_dv_kms` | km/s | stellar-frame offset of the crossing from it |
| `nearest_transition_catalogue` | -- | the line catalogue the entry was taken from |
| `atmospheric_flag` | -- | 1 on the crossing the atmospheric screen removes from both sides of the chance comparison; it remains a crossing and remains unattributed |
| `atmospheric_species` | -- | the atmospheric species responsible |
| `atmospheric_line_GHz` | GHz | its transition frequency, topocentric |
| `atmospheric_offset_MHz` | MHz | offset of the crossing from it, inside the screening radius |
| `trigger_whole_beam` | -- | 1 on every row: this table is the adopted whole-beam set |
| `trigger_narrow_field` | -- | 1 where the host window also holds a crossing under the narrower extraction field |
| `quality_flagged` | -- | 1 where the host window is data-quality flagged |
| `n_rep` | -- | covering repeat execution blocks |
| `dt_min_d` | d | shortest interval to a covering repeat |
| `dt_max_d` | d | longest interval to a covering repeat |
| `dt_from_unit_stamp` | -- | 1 where an interval is measured from the observing unit stamp rather than from the blocks' own |
| `T_pers` | -- | statistic a carrier persisting at the discovery flux would give at the predicted cell |
| `T_rep` | -- | statistic measured at that cell at the carried drift |
| `T_rep_is_upper_bound` | -- | 1 where T_rep is a window maximum and so bounds the cell from above |
| `sigma_excl` | -- | standardised difference between the repeat reading and the reading a line-like emitter at rest in the stellar frame at the discovery flux would give at the predicted cell, in units of their combined scatter; a diagnostic, not a reported bound, and it does not test a drifting or re-tuned carrier |
| `disposition` | -- | disposition carried in the article's own crossing ledger: attributed (a catalogued transition inside the mask, no repeat reading); attributed; recurs / attributed; not recovered (the line is or is not found again in a separated-session repeat block); attributed; flagged and unattributed; flagged (in the block that fails the data-quality criterion); unattributed; no recurrence (read at its separated-session repeat blocks, nothing at the trigger); unattributed; not read (repeat coverage exists but was not read); unattributed; no separated repeat (code US: every repeat block is of the discovery's own session, so the recurrence test, which reads separated sessions only, has none) |

## `candidates/molecular_line_matches.csv`

111 rows, 16 columns.

One row per transition of the dated catalogue QUERY, which is the attribution mask: every species these setups cover that is detected in discs or molecular clouds, one rule for all of them, so in_mask is 1 on every row (the column is kept so that a reader can see that no species is left out).

The query is every transition of the named species that falls inside a searched island below the adopted upper-state energy cut, together with the hydrogen recombination series, taken from one query of the catalogues named in line_catalogue.

The MASK holds 111 of the 111 rows, over 12 species.

A crossing is attributed where its stellar-frame frequency lies within the adopted half-width of a transition WITH in_mask = 1; code/line_mask.py reproduces every deposited attribution from this table and nu_star_GHz. An attribution is a coincidence in frequency, not an identification of the line: which attributions carry independent support is stated in the article. Each crossing's attribution is in threshold_crossings.csv; this table is the list and the accounting.

**Joins.** transition joins the masked_transition column of threshold_crossings.csv; nu_rest_GHz falls inside the island of frequency_coverage.csv whose edges bracket it.

| column | unit | description |
|---|---|---|
| `transition` | -- | transition label, as used in threshold_crossings.csv |
| `species` | -- | chemical species |
| `quantum_numbers` | -- | quantum numbers as the line catalogue gives them |
| `nu_rest_GHz` | GHz | rest frequency |
| `e_upper_K` | K | upper-state energy; zero for the recombination series, which the catalogues give without one |
| `a_ij_s` | 1/s | Einstein A coefficient where the catalogue gives one |
| `line_catalogue` | -- | the catalogue the entry was taken from |
| `in_mask` | -- | 1 where the attribution mask holds this transition; 0 where the query returned it and the mask leaves it out |
| `mask_exclusion_reason` | -- | why the mask leaves it out, where it does; empty where in_mask is 1 |
| `mask_half_width_kms` | km/s | adopted half-width of the attribution window about the transition; empty where in_mask is 0, which has no attribution window |
| `mask_nu_lo_GHz` | GHz | lower edge of that window |
| `mask_nu_hi_GHz` | GHz | upper edge of that window |
| `mask_width_GHz` | GHz | its width; summed over the searched islands and over the rows with in_mask = 1 this is the bandwidth the mask costs |
| `inside_searched_island` | -- | 1 where the rest frequency lies inside a searched island |
| `n_crossings_attributed` | -- | threshold crossings attributed to this transition |
| `n_crossings_coincident_not_attributed` | -- | crossings lying inside its window that are not attributed to it |

## `candidates/recurrence_tests.csv`

33 rows, 35 columns.

One row per threshold crossing the repeat test reads: the crossing's labelled frequency is held fixed in the star's frame (carried there at the discovery's first integration) and converted to the telescope frame at every integration of every separated repeat block (another observing session, more than a day away); the readings of those blocks are combined with inverse-variance weights.

Columns starting discdrift_ give an alternative reading that follows the discovery's fitted topocentric drift instead (read along the discovery drift); they are given for comparison and are not the test.

checka_ columns repeat the reading with the stellar-frame frequency taken at the discovery's mid-time; checkb_ columns read every stellar-frame frequency the discovery track crossed, one channel apart, and give the least favourable.

p_meas_trigger is the measured fraction of stationary tones of amplitude 5S/T_star, injected into the stored per-integration spectra of the same repeat blocks, that the combined reading recovers at the trigger.

An empty field is a value withheld or inapplicable, not a zero.

**Joins.** (eb, nu_topo_GHz) joins threshold_crossings.csv, where star carries the same spelling; cid joins repeat_epoch_readings.csv.

| column | unit | description |
|---|---|---|
| `star` | -- | star designation, as in threshold_crossings.csv |
| `eb` | -- | ALMA execution block identifier of the discovery block |
| `nu_topo_GHz` | GHz | crossing frequency as delivered by the correlator |
| `nu_star_GHz` | GHz | the same frequency in the star rest frame |
| `n_rep` | -- | covering repeat execution blocks of the ledger row |
| `sigma_excl_single_cell` | -- | the ledger's standardised difference between the discovery amplitude and the repeat reading at the stationary cell; a diagnostic, not a reported bound |
| `unattributed` | -- | 1 where the crossing is unattributed, 0 where a molecular line is assigned to it |
| `status` | -- | ok where the crossing was read; otherwise why not |
| `T_star` | -- | discovery statistic at the star |
| `S_mJy` | mJy | fitted discovery amplitude S |
| `sigma_S_mJy` | mJy | its error |
| `n_rep_separated` | -- | separated repeat blocks the reading combines |
| `sigmabar_mJy` | mJy | noise of the combined repeat reading |
| `abar_mJy` | mJy | combined repeat amplitude at the stationary cell |
| `T_pers` | -- | statistic a persisting emitter of amplitude S would give there, S/sigmabar |
| `T_rep` | -- | statistic measured there, abar/sigmabar |
| `f5` | -- | amplitude still bounded, (T_rep + 5)/T_pers, as a fraction of S; values above 1 bound nothing |
| `sigma_excl` | -- | standardised difference between S and abar |
| `p_calc_S` | -- | calculated probability that an emitter of amplitude S reaches the trigger in the combined reading |
| `p_calc_trigger` | -- | the same at amplitude 5S/T_star |
| `T_max_block` | -- | largest single separated-block reading at the stationary cell |
| `T_anydrift_max` | -- | largest statistic at that cell over every drift trial of the repeat blocks (the search's own per-cell maximum) |
| `p_meas_trigger` | -- | measured recovery of injected stationary tones of amplitude 5S/T_star |
| `n_injected` | -- | injected realisations behind p_meas_trigger |
| `measured_power_ok` | -- | 1 where p_meas_trigger reaches 0.90, 0 where the crossing is too shallow to test at that amplitude |
| `checka_T_rep` | -- | T_rep with the stellar-frame frequency taken at the discovery mid-time |
| `checka_f5` | -- | f5 for that reading |
| `checkb_n_freq` | -- | stellar-frame frequencies read across the discovery track |
| `checkb_maxabs_T_rep` | -- | largest |T_rep| over them |
| `checkb_max_f5` | -- | largest (least favourable) f5 over them |
| `discdrift_T_pers` | -- | T_pers read along the discovery drift (alternative reading) |
| `discdrift_T_rep` | -- | T_rep read along the discovery drift |
| `discdrift_f5` | -- | f5 read along the discovery drift |
| `discdrift_T_max_block` | -- | largest single-block reading along the discovery drift |
| `discdrift_p_meas_trigger` | -- | recovery of the same injected stationary tones by the reading along the discovery drift |

## `sensitivity/class_A_limits.csv`

405 rows, 40 columns.

One row per fine-channel spectral window: the sensitivity measurement for the windows that resolve a carrier in one channel.

The limit closes on the columns beside it. eirp_nominal_W times p90_mult_adopted, divided by eta_px_retained, eta_smear_adopted, eta_beam_retained and eta_decor_retained, reproduces eirp_p90_W on every row to better than one part in a million, which is the printed precision of the factors.

The interval is the observed spread between the injected windows, the same pair of factors on every row, and is not a bound measured in a window's own band and channelisation; an injected window's own point, and the class-average interval kept apart from the spread, are in class_A_limit_uncertainty.csv.

The limit is an EIRP at 90 per cent completeness for a carrier inside the searched drift range. It constrains nothing about a transmitter whose apparent acceleration exceeds that range.

**Joins.** (target_id, eb, nu_lo_GHz, nu_hi_GHz) joins spectral_windows.csv and control_field_statistics.csv -- all four fields, because two positions can share one window of one block; target_id joins stellar_sample.csv.

| column | unit | description |
|---|---|---|
| `star` | -- | star designation, as in stellar_sample.csv |
| `target_id` | -- | identifier the window was extracted under |
| `eb` | -- | ALMA execution block (ASDM) identifier |
| `project_code` | -- | its ALMA project code; cite as ADS/JAO.ALMA# followed by this value |
| `band` | -- | ALMA receiver band |
| `nu_lo_GHz` | GHz | lower edge of the spectral window, topocentric |
| `nu_hi_GHz` | GHz | upper edge of the spectral window, topocentric |
| `chan_width_Hz` | Hz | delivered channel width |
| `dist_pc` | pc | distance adopted for the star |
| `on_source_s` | s | on-source integration time at this position |
| `n_int` | -- | integrations retained at this position |
| `rms_mJy` | mJy | per-channel noise at the extraction position |
| `smin_mJy` | mJy | amplitude limit at the trigger: five times the noise divided by the primary-beam response |
| `pb_atten` | -- | primary-beam response at the star, between 0 and 1, for the 1.22 lambda/D beam the search code uses; the response of the documented 1.13 lambda/D beam that sets the limit is pb_atten x eta_beam_retained |
| `theta_pb_arcsec` | arcsec | recorded primary-beam FWHM for this window |
| `drift_max_Hz_s` | Hz/s | largest drift rate searched |
| `n_drift_trials` | -- | drift trials searched |
| `eta_drift` | -- | fraction of the drift range over which a carrier is recovered at full amplitude |
| `c_response_smear` | -- | combined spectral-response and intra-channel smearing factor applied to the nominal power |
| `eirp_nominal_W` | W | EIRP of a carrier at the trigger amplitude, before any completeness or retention factor |
| `eirp_eff_total_W` | W | the same power with the spectral response and smearing applied |
| `p90_mult_adopted` | -- | adopted multiplier from the trigger amplitude to 90 per cent completeness: the class factor times the measured response ratio of the window's class and online-averaging mode, from completeness_calibration.csv; in a window that holds an unattributed crossing, times the ratio of the pooled ninety-per-cent points at that crossing's statistic and at the trigger (completeness_threshold_T) |
| `completeness_threshold_T` | -- | statistic at the star that 90 per cent of injected carriers must reach for this limit: the trigger, 5, or, in a window that holds an unattributed crossing, that crossing's own statistic, so that the limit is an upper limit |
| `eta_px_retained` | -- | fraction of the integrations retained after the phase-centre cut |
| `eta_smear_adopted` | -- | adopted smearing retention for this window |
| `eta_smear_basis` | -- | measured where the retention was measured on this window's own integrations, bounded where it is a bound |
| `eta_beam_retained` | -- | fraction of the applied primary-beam response that the observatory's documented beam retains, clamped at unity |
| `eta_decor_retained` | -- | coherence retained against atmospheric decorrelation, 1/(1 + o): o from the block's own phase-calibrator phase rms (measured) or from blocks matched in baseline length (imputed); 1 where there is neither |
| `decor_basis` | -- | measured, imputed or none: the basis of eta_decor_retained |
| `pointing_unc_frac` | -- | fractional uncertainty of eirp_p90_W from a pointing error (not applied): |d ln A/d theta| = 8 ln2 theta/FWHM^2 at the star's offset times ALMA's 0.6 arcsec offset-pointing accuracy (Cycle 13 Technical Handbook, 10.3.3 and A.1); 2.0/0.6 times it at the all-sky accuracy |
| `eirp_p90_W` | W | adopted 90 per cent completeness EIRP limit; equals eirp_nominal_W times p90_mult_adopted divided by the four retentions |
| `eirp_p90_lo_W` | W | lower end of its interval: the observed spread between the injected windows, the same pair of factors on every row including the injected ones; each injected window's own point is own_p90_factor in class_A_limit_uncertainty.csv |
| `eirp_p90_hi_W` | W | upper end of that interval, on the same basis |
| `completeness_basis` | -- | injected where this window carries its own injection ladder, transferred otherwise |
| `unmasked_fraction` | -- | fraction of this window channels lying outside the attribution mask, in the star own rest frame; a window at 0 constrains nothing and is in no distribution of limits in the article |
| `trigger_whole_beam` | -- | 1 where the window holds a threshold crossing under the adopted statistic |
| `phase_rms_source` | -- | where the phase-calibrator phase rms behind eta_decor_retained comes from: qa0_summary (the block's QA0 report, "Phase rms: X microns"), qa0_oldformat (the same quantity printed only as "Phase rms (Antenna,phaseCal): D deg (=X um)"), imputed (median of the measured blocks matched in longest baseline) or none |
| `phase_rms_path_um` | micron | that phase rms as a path length: the QA0 value (antenna-based, phase calibrator, across its scans, after the water-vapour correction and before phase referencing) or the imputed median; see qa0_phase_rms.csv |
| `imputation_p16_um` | micron | imputed rows only: 16th percentile of the matched blocks' path rms |
| `imputation_p84_um` | micron | imputed rows only: 84th percentile of the matched blocks' path rms |

## `sensitivity/class_B_limits.csv`

1258 rows, 40 columns.

One row per coarse-channel spectral window: the same sensitivity measurement for the windows whose channel does not resolve a carrier.

The columns, the closure identity and the meaning of the interval are those of class_A_limits.csv.

The completeness multiplier of these windows is a blend and is declared as one in completeness_calibration.csv: no injected coarse window has a bright control ring, so the stratified rule cannot be applied to them.

**Joins.** (target_id, eb, nu_lo_GHz, nu_hi_GHz) joins spectral_windows.csv -- all four fields, because two positions can share one window of one block; target_id joins stellar_sample.csv.

| column | unit | description |
|---|---|---|
| `star` | -- | star designation, as in stellar_sample.csv |
| `target_id` | -- | identifier the window was extracted under |
| `eb` | -- | ALMA execution block (ASDM) identifier |
| `project_code` | -- | its ALMA project code; cite as ADS/JAO.ALMA# followed by this value |
| `band` | -- | ALMA receiver band |
| `nu_lo_GHz` | GHz | lower edge of the spectral window, topocentric |
| `nu_hi_GHz` | GHz | upper edge of the spectral window, topocentric |
| `chan_width_Hz` | Hz | delivered channel width |
| `dist_pc` | pc | distance adopted for the star |
| `on_source_s` | s | on-source integration time at this position |
| `n_int` | -- | integrations retained at this position |
| `rms_mJy` | mJy | per-channel noise at the extraction position |
| `smin_mJy` | mJy | amplitude limit at the trigger: five times the noise divided by the primary-beam response |
| `pb_atten` | -- | primary-beam response at the star, between 0 and 1, for the 1.22 lambda/D beam the search code uses; the response of the documented 1.13 lambda/D beam that sets the limit is pb_atten x eta_beam_retained |
| `theta_pb_arcsec` | arcsec | recorded primary-beam FWHM for this window |
| `drift_max_Hz_s` | Hz/s | largest drift rate searched |
| `n_drift_trials` | -- | drift trials searched |
| `eta_drift` | -- | fraction of the drift range over which a carrier is recovered at full amplitude |
| `c_response_smear` | -- | combined spectral-response and intra-channel smearing factor applied to the nominal power |
| `eirp_nominal_W` | W | EIRP of a carrier at the trigger amplitude, before any completeness or retention factor |
| `eirp_eff_total_W` | W | the same power with the spectral response and smearing applied |
| `p90_mult_adopted` | -- | adopted multiplier from the trigger amplitude to 90 per cent completeness: the class factor times the measured response ratio of the window's class and online-averaging mode, from completeness_calibration.csv; in a window that holds an unattributed crossing, times the ratio of the pooled ninety-per-cent points at that crossing's statistic and at the trigger (completeness_threshold_T) |
| `completeness_threshold_T` | -- | statistic at the star that 90 per cent of injected carriers must reach for this limit: the trigger, 5, or, in a window that holds an unattributed crossing, that crossing's own statistic, so that the limit is an upper limit |
| `eta_px_retained` | -- | fraction of the integrations retained after the phase-centre cut |
| `eta_smear_adopted` | -- | adopted smearing retention for this window |
| `eta_smear_basis` | -- | measured where the retention was measured on this window's own integrations, bounded where it is a bound |
| `eta_beam_retained` | -- | fraction of the applied primary-beam response that the observatory's documented beam retains, clamped at unity |
| `eta_decor_retained` | -- | coherence retained against atmospheric decorrelation, 1/(1 + o): o from the block's own phase-calibrator phase rms (measured) or from blocks matched in baseline length (imputed); 1 where there is neither |
| `decor_basis` | -- | measured, imputed or none: the basis of eta_decor_retained |
| `pointing_unc_frac` | -- | fractional uncertainty of eirp_p90_W from a pointing error (not applied): |d ln A/d theta| = 8 ln2 theta/FWHM^2 at the star's offset times ALMA's 0.6 arcsec offset-pointing accuracy (Cycle 13 Technical Handbook, 10.3.3 and A.1); 2.0/0.6 times it at the all-sky accuracy |
| `eirp_p90_W` | W | adopted 90 per cent completeness EIRP limit; equals eirp_nominal_W times p90_mult_adopted divided by the four retentions |
| `eirp_p90_lo_W` | W | lower end of its interval: the observed spread between the injected windows, the same pair of factors on every row including the injected ones; each injected window's own point is own_p90_factor in class_A_limit_uncertainty.csv |
| `eirp_p90_hi_W` | W | upper end of that interval, on the same basis |
| `completeness_basis` | -- | injected where this window carries its own injection ladder, transferred otherwise |
| `unmasked_fraction` | -- | fraction of this window channels lying outside the attribution mask, in the star own rest frame; a window at 0 constrains nothing and is in no distribution of limits in the article |
| `trigger_whole_beam` | -- | 1 where the window holds a threshold crossing under the adopted statistic |
| `phase_rms_source` | -- | where the phase-calibrator phase rms behind eta_decor_retained comes from: qa0_summary (the block's QA0 report, "Phase rms: X microns"), qa0_oldformat (the same quantity printed only as "Phase rms (Antenna,phaseCal): D deg (=X um)"), imputed (median of the measured blocks matched in longest baseline) or none |
| `phase_rms_path_um` | micron | that phase rms as a path length: the QA0 value (antenna-based, phase calibrator, across its scans, after the water-vapour correction and before phase referencing) or the imputed median; see qa0_phase_rms.csv |
| `imputation_p16_um` | micron | imputed rows only: 16th percentile of the matched blocks' path rms |
| `imputation_p84_um` | micron | imputed rows only: 84th percentile of the matched blocks' path rms |

## `sensitivity/class_A_limit_uncertainty.csv`

405 rows, 22 columns.

One row per fine-channel spectral window: what its limit is uncertain by, kept apart by kind.

The class-average calibration interval is one number shared by every window and moves every limit together; the dispersion between injected windows is the statement about one window, and for an extrapolated window it is not an empirical bound. The decorrelation correction (an estimate whose error can have either sign) and the delivered response are given as corrected limits, not intervals; the range the check sources allow is in system_limits.csv.

eirp_p90_W is the limit of class_A_limits.csv on every row.

**Joins.** (target_id, eb, nu_lo_GHz, nu_hi_GHz) joins class_A_limits.csv and spectral_windows.csv -- all four fields, because two positions can share one window of one block.

| column | unit | description |
|---|---|---|
| `target_id` | -- | identifier the window was extracted under |
| `system_id` | -- | the stellar system the window counts toward |
| `eb` | -- | ALMA execution block (ASDM) identifier |
| `nu_lo_GHz` | GHz | lower edge of the spectral window, topocentric |
| `nu_hi_GHz` | GHz | upper edge of the spectral window, topocentric |
| `chan_width_Hz` | Hz | delivered channel width |
| `n_chan_avg` | -- | online spectral averaging factor N; the archive's resolution-to-spacing ratio gives the same N for every window |
| `calibration_label` | -- | measured where carriers were injected into this window; interpolated where it lies inside the injected range on band, channel width, array configuration, integration time and block duration; extrapolated where it lies outside on at least one |
| `outside_injected_on` | -- | for an extrapolated window, the properties on which it leaves the injected range |
| `own_p90_factor` | -- | for a measured window, its own ninety per cent point in units of its trigger power; empty otherwise |
| `class_p90_factor` | -- | the class-average factor every Class A limit carries |
| `eirp_p90_W` | W | the adopted limit, as in class_A_limits.csv |
| `eirp_p90_dispersion_lo_W` | W | a measured window: its limit at its own factor; a transferred window: its limit at the smallest factor any injected window gave. An empirical bound only for an interpolated window |
| `eirp_p90_dispersion_hi_W` | W | the same at the largest factor, on the same basis |
| `eirp_p90_classavg_lo_W` | W | the limit at the low end of the class-average calibration interval; that interval moves every limit together and applies to statistics over many windows |
| `eirp_p90_classavg_hi_W` | W | the limit at the high end of that interval |
| `decorrelation_frac` | -- | fraction o by which atmospheric decorrelation would leave the limit optimistic; the adopted eirp_p90_W already carries the factor 1 + o; empty where the block has neither a phase record nor a baseline to match on |
| `decorrelation_basis` | -- | measured from the block's own phase record, matched from blocks of similar baseline (imputed), or none; the correction is applied on both of the first two |
| `eirp_p90_before_decor_W` | W | the limit without the decorrelation correction (eirp_p90_W / (1 + o)); empty where none is available |
| `response_ratio` | -- | the injected tone's phase-mean peak-channel share over that of the exact delivered response for this window's N; the injections deposited the N = 1 profile in every window |
| `eirp_p90_response_corrected_W` | W | the limit with the exact delivered response in place of the injected one |
| `limit_eligible` | -- | 1 where the attribution mask leaves channels for a limit, 0 where it leaves none |

## `sensitivity/system_limits.csv`

60 rows, 27 columns.

NOT the limits the article prints: those are in system_upper_limits.csv (each system's best window read at the star, its own injections at T = 6). This table is the first, pooled-calibration reading of every system on the windows as first read, including windows later found to be read away from the star (catalogues/window_sign_response.csv); it is kept as the record of that reading. Its eirp90_W is not a limit of the article (for example LP 876-10, whose windows were not read at the star, has none there).

One row per system of the carrier search that carried a limit in that reading: its headline limit, the limit at both ends of the class-average interval, with decorrelation and with the exact delivered response divided out, and the probability that it reaches 1e15 W when each transferred window's factor is drawn from the injected windows' own points.

A system marked uncertain is one whose classification at 1e15 W the calibration interval, the dispersion, the decorrelation or the response can change.

**Joins.** system joins class_A_limit_uncertainty.csv on system_id; (best_eb, best_nu_lo_GHz) names the window the headline limit is read from.

| column | unit | description |
|---|---|---|
| `designation` | -- | the system, as the article names it |
| `system` | -- | the system identifier of class_A_limit_uncertainty.csv |
| `best_eb` | -- | execution block of the system's best window |
| `best_nu_lo_GHz` | GHz | lower edge of that window |
| `eirp90_W` | W | the system's headline limit, the minimum over its eligible Class A windows |
| `basis` | -- | calibration label of the best window |
| `own_factor` | -- | the best window's own ninety per cent point where it was injected into |
| `n_chan_avg` | -- | the best window's online spectral averaging factor |
| `eirp90_cal_lo_W` | W | the headline limit at the low end of the class-average interval |
| `eirp90_cal_hi_W` | W | the headline limit at the high end of the class-average interval |
| `p_reach_window` | -- | fraction of resamplings in which the system reaches 1e15 W, each transferred window drawing its factor independently from the injected windows' own points; measured windows keep their own |
| `p_reach_block` | -- | the same with one draw per execution block, the windows of a block sharing it |
| `p_reach_window_nodec` | -- | the window-by-window resampling without the decorrelation correction |
| `sys_ratio_p05_block` | -- | fifth percentile of the headline limit over the block resampling, as a fraction of the adopted limit |
| `sys_ratio_p95_block` | -- | ninety-fifth percentile, on the same basis |
| `decor_frac` | -- | decorrelation fraction of the best window |
| `decor_basis` | -- | measured, matched or none |
| `eirp90_before_decor_W` | W | headline limit without the decorrelation correction, window by window, and the best window chosen again |
| `eirp90_response_corrected_W` | W | headline limit with the exact delivered response in every window and the best window chosen again |
| `reaches_1e15_nominal` | -- | True where the adopted headline limit is at or below 1e15 W |
| `uncertain` | -- | why the 1e15 W classification is uncertain: dispersion (a resampled probability between 0.05 and 0.95), calibration interval, decorrelation, exact response, or extrapolated (the threshold lies within the measured dispersion of an extrapolated limit); empty where it is not |
| `eirp90_spread_lo_W` | W | the system limit with every transferred window at the deepest injected factor (x the dispersion minimum), injected windows at the class factor, best window re-formed |
| `eirp90_spread_hi_W` | W | the same at the shallowest injected factor (x the dispersion maximum) |
| `crosses_1e15_at_spread_extreme` | -- | True where either extreme puts the system on the other side of 1e15 W from its nominal limit |
| `eirp90_decor_range_lo_W` | W | the headline window's limit if the true coherence were the largest multiple of the estimated one that the check sources below 600 GHz show (check_source_coherence.csv), never below the uncorrected limit |
| `eirp90_decor_range_hi_W` | W | the same at the smallest multiple |
| `check_source_coherence` | -- | where the best window's block observed a check source: the coherence that point source kept (check_source_coherence.csv); empty otherwise |

## `sensitivity/qa0_phase_rms.csv`

407 rows, 12 columns.

One row per execution block of the catalogue: the phase-calibrator phase rms its QA0 report records, the quantity the decorrelation estimate of every limit is computed from.

The value is the antenna-based phase rms of the phase calibrator across all its scans of the block, after the water-vapour-radiometer correction and before phase referencing, as a path length; it is not the residual on the target, and the estimate made from it can be too large or too small (check_source_coherence.csv). A block with no value takes the median of the measured blocks matched in longest baseline (phase_rms_source in class_A_limits.csv).

code/phase_calibrator_checks.py --fetch re-reads a report from the ALMA archive.

**Joins.** eb joins execution_blocks.csv and the limits tables.

| column | unit | description |
|---|---|---|
| `eb` | -- | ALMA execution block identifier |
| `project_code` | -- | ALMA project code |
| `qa0_report_served` | -- | 1 where the archive serves the block's QA0 report |
| `phase_rms_form` | -- | summary where the report prints "Phase rms: X microns"; antenna_phasecal_line where it prints the value only as "Phase rms (Antenna,phaseCal): D deg (=X um)"; empty where it prints none |
| `phase_rms_path_um` | micron | the phase-calibrator phase rms as a path length |
| `phasecal_antenna_deg` | deg | the same in degrees at the report's representative frequency, as the report prints it |
| `repr_freq_GHz` | GHz | the report's representative sky frequency |
| `bl_min_m` | m | shortest baseline, as the report prints it |
| `bl_max_m` | m | longest baseline, as the report prints it |
| `array_m` | m | antenna diameter of the array |
| `phasecal_separation_deg` | deg | sky separation of the phase calibrator from the target, where printed |
| `check_source` | -- | the check source the block observed, where it observed one |

## `sensitivity/check_source_coherence.csv`

26 rows, 17 columns.

One row per execution block that observed a check source in a member observing unit of the catalogue: the coherence the check source kept, from the ALMA pipeline's check-source fit, against the coherence the decorrelation rule predicts from the block's QA0 phase rms.

A check source is a second quasar phase-referenced to the same calibrator as the target and never self-calibrated. Below 600 GHz the ratio C_meas / C_pred spans the range system_limits.csv applies to every corrected limit; losses other than phase (structure, flux scale, fit) can only lower C_meas.

code/phase_calibrator_checks.py --check recomputes C_pred, the ratios and that range from this table and qa0_phase_rms.csv.

**Joins.** eb joins qa0_phase_rms.csv where the block is in the catalogue.

| column | unit | description |
|---|---|---|
| `eb` | -- | ALMA execution block identifier (blocks of the same member observing units outside the catalogue included) |
| `member_ous` | -- | archive member observing unit whose pipeline products hold the check-source fit |
| `check_field` | -- | the check source |
| `best_window_of` | -- | the system whose headline window lies in this block, where one does |
| `array_m` | m | antenna diameter |
| `bl_max_m` | m | longest baseline |
| `repr_freq_ghz` | GHz | representative sky frequency |
| `qa0_path_um` | micron | the block's QA0 phase-calibrator phase rms as a path length |
| `sigma_qa0_deg` | deg | the same in degrees at repr_freq_ghz |
| `C_pred` | -- | the coherence the limits' rule predicts, exp(-sigma^2/2) |
| `peak_over_fit` | -- | pipeline check-source fit: fitted peak over fitted flux density, mean over spectral windows |
| `fit_over_gflux` | -- | fitted flux density over the flux density from amplitude calibration, mean over spectral windows |
| `C_meas` | -- | the coherence the check source kept: the product of the two ratios, mean over spectral windows |
| `ratio_Cmeas_over_Cpred` | -- | C_meas / C_pred |
| `sigma_eff_deg` | deg | the Gaussian phase rms that C_meas implies |
| `phasecal_sep_deg` | deg | phase-calibrator separation from the target |
| `n_spw` | -- | spectral windows averaged |

## `sensitivity/injection_recovery.csv`

4032 rows, 24 columns.

One row per injection trial: a carrier of known amplitude, channel and drift rate put into the retained per-integration spectra of a real window and read back by the unchanged search path.

These trials are PART of the campaign the completeness transfer is calibrated on, not all of it: they cover 28 of the 49 directly injected Class A windows. The trials span the configurations of the survey -- both arrays, four receiver bands, channel widths from the finest to the coarsest -- and at each amplitude the recovered fraction over the realisations is the completeness at that amplitude.

★ THE 90 PER CENT POINT OF THESE TRIALS IS NOT THE PUBLISHED MULTIPLIER, and reading one against the other is the one mistake this table invites. The article publishes 2.99 P_trig, which factorises as x2.286 for the channel response and x1.309 for the margin a peak channel needs above the nominal trigger. The channel response is ALREADY INSIDE these trials -- each carrier is deposited at a random sub-channel phase through the correlator response, whose central channel receives 0.4375 of it on average -- so a curve formed from these rows measures the MARGIN TERM ALONE and lands near x1.2 of the trigger. code/injection_recovery.py prints the arithmetic beside the number.

What is measured is the reading: the de-drifting, the drift trials, the control normalisation and the threshold. It is not the step from calibrated visibilities to a spectrum, which is upstream of the injection point and is not tested here.

detected is the search's own verdict, which requires the recovered statistic to reach the trigger; drift_matched records separately whether the recovered drift trial was the injected one, and a trial can be detected without it.

**Joins.** (target_id, eb, window_nu_lo_GHz, window_nu_hi_GHz) joins the sensitivity tables and spectral_windows.csv. One injected window is shared by two extraction positions; its rows carry the window and leave target_id and star empty rather than assign the trial to one of them, and it is the one window of this table whose three remaining fields match two rows of spectral_windows.csv, so those rows join on the window and not on the position.

| column | unit | description |
|---|---|---|
| `eb` | -- | ALMA execution block the injected window belongs to |
| `target_id` | -- | identifier of the extraction position, empty where one window serves two |
| `star` | -- | its star designation, empty on the same rows |
| `window_nu_lo_GHz` | GHz | lower edge of the injected window |
| `window_nu_hi_GHz` | GHz | upper edge of the injected window |
| `band` | -- | ALMA receiver band |
| `array` | -- | 12m for the main array, ACA for the compact array |
| `chan_width_Hz` | Hz | delivered channel width of the window |
| `n_int` | -- | integrations the injection was made into |
| `n_chan` | -- | channels in the window |
| `span_s` | s | time span of those integrations |
| `n_drift_trials` | -- | drift trials the reading searched |
| `theta_pb_arcsec` | arcsec | recorded primary-beam FWHM of the window |
| `amp_sigma` | -- | injected amplitude in units of the per-channel noise |
| `realisation` | -- | realisation index at that amplitude; channel and drift are redrawn for each |
| `inj_flux_Jy` | Jy | injected flux density |
| `inj_channel` | -- | channel the carrier was injected at |
| `inj_drift_Hz_s` | Hz/s | drift rate it was injected with |
| `rec_statistic` | -- | de-drifted search statistic recovered at the injected cell |
| `rec_channel` | -- | channel it was recovered at |
| `rec_drift_Hz_s` | Hz/s | drift rate it was recovered at |
| `window_max_statistic` | -- | largest statistic anywhere in the window on that trial |
| `drift_matched` | -- | 1 where the recovered drift trial is the injected one |
| `detected` | -- | 1 where the trial satisfies the search's own detection condition |

## `sensitivity/injection_trials.csv`

10332 rows, 14 columns.

One row per injection trial behind the Class A completeness factor: every trial of the 49 directly injected windows, 10332 in all, a carrier deposited through the channel response at a random sub-channel phase and drift into the retained per-integration spectra of a real window and read back by the unchanged search path.

The amplitude is in units of the window's own trigger power P_trig. The class factor is the amplitude at which the pooled fraction reaching the trigger first reaches the completeness level of completeness_parameters.csv, linearly interpolated between rungs, the positive-control rung excluded; each window's own point is the same construction on its own trials. code/completeness.py rebuilds the factor, its bootstrap and calibration intervals and the per-window points from this file and completeness_parameters.csv alone.

window_tag is the correlator stem of the window (block and spectral window). One injected window is shared by two extraction positions; its rows leave target_id empty.

**Joins.** (target_id, eb, window_nu_lo_GHz, window_nu_hi_GHz) joins spectral_windows.csv and the sensitivity tables; window_tag groups the trials of one window.

| column | unit | description |
|---|---|---|
| `window_tag` | -- | correlator stem of the injected window |
| `eb` | -- | ALMA execution block identifier |
| `target_id` | -- | identifier of the extraction position, empty where one window serves two |
| `window_nu_lo_GHz` | GHz | lower edge of the window |
| `window_nu_hi_GHz` | GHz | upper edge of the window |
| `chan_width_Hz` | Hz | delivered channel width |
| `span_s` | s | time span of the integrations searched |
| `amp_over_trigger` | -- | injected power in units of the window trigger power P_trig, full precision |
| `subchannel_phase` | -- | offset of the injected frequency from the channel centre, in channels |
| `inj_drift_Hz_s` | Hz/s | drift rate the carrier was injected with |
| `rec_statistic` | -- | largest de-drifted statistic at the star within the recovery tolerance of the injected frequency |
| `reached_trigger` | -- | 1 where that statistic reaches the trigger: the criterion of the class factor |
| `outranked_controls` | -- | 1 where it also exceeds every control position of the window |
| `recovered_with_rank` | -- | 1 where both hold: the stricter criterion the article does not charge |

## `sensitivity/completeness_parameters.csv`

9 rows, 2 columns.

The scalar inputs of the completeness factor and its intervals, one row per parameter. The parameters are:

completeness_level -- recovered fraction defining the completeness point.

positive_control_amp -- amplitude of the positive-control rung, excluded from every curve.

bootstrap_seed -- seed of Python random.Random drawing window indices for the bootstrap.

bootstrap_n -- bootstrap resamplings of the windows.

bootstrap_q_lo -- quantile of the sorted bootstrap points giving the lower end.

bootstrap_q_hi -- and the upper end.

spread_pct_lo -- percentile of the per-window points giving the lower end of their spread.

spread_pct_hi -- and the upper end.

instrumental_fraction -- fractional instrumental term (flux scale, parallax, visibility scale) combined in quadrature with the bootstrap error in the calibration interval.

**Joins.** read with injection_trials.csv

| column | unit | description |
|---|---|---|
| `parameter` | -- | parameter name, described above |
| `value` | -- | its value |

## `sensitivity/response_injection_trials.csv`

19762 rows, 13 columns.

One row per injection trial of the channel-response campaign: 35 windows of every search class and online-averaging mode, each injected with the deposited 0.25/0.5/0.25 profile and, on identical carriers, with the window's own channel response (Hann-windowed raw channels averaged online by N), 19762 trials in all.

For each class and mode the ratio of the pooled ninety-per-cent points (own response over deposited profile, paired carriers) multiplies the class factor of every window of that class and mode. code/response_ratio.py rebuilds every ratio and factor from this file, response_parameters.csv and injection_trials.csv.

model is deposited_profile, own_response_paired (the same carriers) or own_response_independent (other seeds, a check only).

**Joins.** window_tag and model group the trials of one window and model; search_class and n_chan_avg select the mode.

| column | unit | description |
|---|---|---|
| `window_tag` | -- | correlator stem of the injected window |
| `model` | -- | channel response the carrier was deposited with |
| `search_class` | -- | A or B |
| `n_chan_avg` | -- | online channel averaging N of the window |
| `field_injected` | -- | 1 where every pointing of a mosaic was injected at the star |
| `chan_width_Hz` | Hz | delivered channel width |
| `amp_over_trigger` | -- | injected power in units of the window trigger power P_trig, full precision |
| `subchannel_phase` | -- | offset of the injected frequency from the channel centre, in channels |
| `inj_drift_Hz_s` | Hz/s | drift rate the carrier was injected with |
| `rec_statistic` | -- | largest de-drifted statistic at the star within the recovery tolerance |
| `reached_trigger` | -- | 1 where that statistic reaches the trigger: the criterion of the factor |
| `outranked_controls` | -- | 1 where it also exceeds every control position (empty: not recorded) |
| `recovered_with_rank` | -- | 1 where both hold (empty: not recorded) |

## `sensitivity/response_parameters.csv`

4 rows, 2 columns.

The scalar inputs of the channel-response ratios, one row per parameter. The parameters are:

completeness_level -- recovered fraction defining the completeness point.

positive_control_amp -- amplitude of the positive-control rung, excluded from every curve.

amplitude_ladder -- the rungs, in units of P_trig.

class_level_B -- the Class B class factor (x P_trig) the ratios of Class B multiply; the Class A level is rebuilt from injection_trials.csv.

**Joins.** read with response_injection_trials.csv

| column | unit | description |
|---|---|---|
| `parameter` | -- | parameter name, described above |
| `value` | -- | its value |

## `sensitivity/completeness_calibration.csv`

15 rows, 11 columns.

How the completeness of the survey was measured, and how it was carried to the windows that were not tested directly.

Only a minority of windows carry their own injection ladder; every other window takes a multiplier calibrated on those that do, and the table records which windows were tested, the rule that defines each stratum, the measured multiplier and its interval.

The interval on a transferred limit is one pair of factors over every transferred row, because it is the dispersion observed between the injected windows. It is not a bound measured in any one window's own band and channelisation, and it does not describe a window that lies in a configuration no injection visited.

One stratum carries a bound rather than a measurement, and says so: in windows with a bright control position the carrier is recovered in every trial at the positive control, so the multiplier is bounded from above and not determined.

**Joins.** completeness_basis and search_class in the sensitivity tables select the windows each row applies to; the trials themselves are in injection_recovery.csv.

| column | unit | description |
|---|---|---|
| `stratum` | -- | the set of windows this row calibrates |
| `selection_rule` | -- | the rule that defines that set, in terms of the deposited columns |
| `quantity` | -- | what is being given |
| `value` | -- | its value |
| `lo` | -- | lower end of its interval where it has one |
| `hi` | -- | upper end of its interval where it has one |
| `n_catalogue_windows` | -- | windows in the stratum |
| `n_injected_windows` | -- | of those, windows carrying their own injection ladder |
| `n_injected_windows_deposited` | -- | of those, windows whose individual trials are deposited in injection_recovery.csv; the rest were injected but their per-trial rows are not released, so a curve formed from the deposited rows is formed over this subset |
| `applies_to` | -- | the windows the value is applied to |
| `note` | -- | the qualification that travels with the value; where a value is a bound or a blend rather than a measurement, this column says so |

## `statistics/control_field_statistics.csv`

405 rows, 29 columns.

One row per window with a control ensemble: the control-field measurement the chance comparison is built from.

The control positions lie in an annulus set by the primary beam of the dish that observed the window and by its synthesised beam: r_in = max(0.14 theta_pb, ann_syn_factor x syn_arcsec), r_out = 0.78 theta_pb. ring_r_in_arcsec and ring_r_out_arcsec are that annulus for the window, and code/control_positions.py --check reproduces them row by row.

Rows with geometry_provenance = frozen-geometry predate the repair that reads the dish from the data: their annulus assumed a 12 m dish and has no synthesised-beam floor. On the 12 m array that is the same rule; the check lists by name any such row observed with 7 m antennas.

p_trig_ctrl is the window's own probability that a position in its field reaches the trigger, measured as the fraction of its control positions that do. The sum of that probability over the fine-channel windows, each reduced by the share the attribution mask takes and by the atmospheric factor, is the chance expectation of null_distribution_tests.csv.

p_rank is the rank of the stellar statistic among the control positions of the same window, formed with the add-one correction. It is a diagnostic and not a significance test.

The control channels are transformed to the same stellar rest frame as the star's own reading before the attribution mask is applied to them, so the two sides of the comparison are screened in one frame.

**Joins.** (target_id, eb, nu_lo_GHz, nu_hi_GHz) joins spectral_windows.csv and the sensitivity tables.

| column | unit | description |
|---|---|---|
| `star` | -- | star designation |
| `target_id` | -- | identifier the window was extracted under |
| `eb` | -- | ALMA execution block identifier |
| `project_code` | -- | its ALMA project code |
| `nu_lo_GHz` | GHz | lower edge of the window |
| `nu_hi_GHz` | GHz | upper edge of the window |
| `search_class` | -- | A fine or B coarse |
| `rms_mJy` | mJy | per-channel noise at the stellar position |
| `theta_pb_arcsec` | arcsec | primary-beam FWHM, 1.22 lambda / D, the annulus was built from |
| `ring_r_in_arcsec` | arcsec | inner radius of the control annulus |
| `ring_r_out_arcsec` | arcsec | outer radius of the control annulus |
| `array` | -- | 12m or 7m: the array that observed the window, from the archive |
| `geometry_provenance` | -- | corrected-geometry or frozen-geometry: whether the extraction that produced this row read the dish from the data |
| `annulus_dish_m` | m | dish diameter the annulus was built for |
| `syn_arcsec` | arcsec | synthesised-beam FWHM used for the inner-edge floor; empty where no floor was applied |
| `ann_syn_factor` | -- | the floor in synthesised beams; empty where no floor was applied |
| `ring_centre` | -- | what the annulus is centred on |
| `ring_seed` | -- | seed the control positions were drawn with, so the ensemble is reproducible |
| `n_ctrl` | -- | control positions in the ensemble |
| `T_star` | -- | de-drifted search statistic at the stellar position |
| `T_ctrl_max` | -- | largest statistic among the control positions |
| `n_ctrl_ge_star` | -- | control positions whose statistic reaches the stellar one |
| `p_rank` | -- | rank of the stellar statistic among them, with the add-one correction; a diagnostic and not a significance test |
| `n_ctrl_trig` | -- | control positions reaching the trigger |
| `p_trig_ctrl` | -- | the window's own probability that a position in its field reaches the trigger |
| `mask_attr_share` | -- | share of its control exceedances the attribution mask takes, in the star rest frame |
| `telluric_factor` | -- | factor by which the remaining exceedances are reduced by the atmospheric screen |
| `n_search_cells` | -- | search cells in the window |
| `n_ind_cells` | -- | independent cells after the correlation between neighbouring drift trials is accounted for |

## `statistics/chance_resampling_windows.csv`

1620 rows, 13 columns.

One row per Class A window with a control ensemble and per field reading: the inputs of the block resampling behind the probability, the added-population bound and the interval of the chance comparison, in the order the resampling consumes them (block_order, then window_order).

code/chance_expectation.py reads this file with chance_resampling_blocks.csv and chance_resampling_parameters.csv and nothing else.

**Joins.** (target_id, eb, nu_lo_GHz, nu_hi_GHz) joins control_field_statistics.csv and spectral_windows.csv; field_reading selects one of the four readings

| column | unit | description |
|---|---|---|
| `field_reading` | -- | whole_beam (the adopted reading), narrow_field (the nearest field), or the same two read with SO left out of the line mask (whole_beam_without_SO, narrow_field_without_SO), which code/cell_rules.py reads |
| `block_order` | -- | position of the execution block in the resampled list |
| `window_order` | -- | position of the window inside its block |
| `eb` | -- | ALMA execution block identifier |
| `target_id` | -- | identifier the window was extracted under |
| `nu_lo_GHz` | GHz | lower edge of the window |
| `nu_hi_GHz` | GHz | upper edge of the window |
| `n_ctrl` | -- | control positions of the window |
| `n_ctrl_trig` | -- | of them, reaching the trigger; the window rate is n_ctrl_trig / n_ctrl |
| `attribution` | -- | measured: the attributed share is the window's own share of recorded control exceedances landing in the mask, drawn towards the pooled share (a_share_estimator); grid: the share of the window channel grid the mask covers |
| `grid_mask_share` | -- | share of the window channel grid inside the mask, star rest frame, full precision |
| `n_exc_recorded` | -- | control exceedances of this window whose landing channel is recorded; empty where none is |
| `n_exc_in_mask` | -- | of them, inside the mask; empty on the same rows |

## `statistics/chance_resampling_blocks.csv`

528 rows, 5 columns.

The recorded control exceedances summed per execution block, in the order the attributed share is resampled: one realisation of the share is the in-mask total over the total, over one resampling of these rows.

**Joins.** eb joins execution_blocks.csv; field_reading as in chance_resampling_windows.csv

| column | unit | description |
|---|---|---|
| `field_reading` | -- | one of the four readings of chance_resampling_windows.csv |
| `attr_order` | -- | position of the block in the resampled list |
| `eb` | -- | ALMA execution block identifier |
| `n_exc_in_mask` | -- | recorded control exceedances of the block inside the mask |
| `n_exc_recorded` | -- | recorded control exceedances of the block |

## `statistics/chance_resampling_parameters.csv`

108 rows, 3 columns.

The scalar inputs of the chance resampling, one row per parameter and field reading. The parameters are:

seed -- seed of the NumPy default generator (PCG64) the resampling draws from.

numpy_version -- NumPy release the reported draws were made with; another release may draw a different stream and then agrees only within the Monte Carlo error.

n_realisations -- realisations of every window rate and of the two shared shares.

n_batches -- disjoint batches of realisations; resampling b reads batch b mod n_batches.

n_boot -- block resamplings.

n_observed -- unattributed Class A crossings compared with the expectation.

n_reference_windows -- windows the per-window mean rate is scaled to.

scale -- ratio of the reference window count to the windows tabulated.

alpha -- level at which the added-population bound is set.

coverage_pct -- coverage of the quoted intervals, per cent.

trigger -- the trigger level T_star.

n_exc_recorded -- control exceedances whose landing channel is recorded.

n_exc_in_mask -- of them, landing inside the attribution mask in the star rest frame.

n_exc_survive_mask -- recorded exceedances the mask leaves.

n_exc_telluric_only -- of those, removed by the atmospheric screen.

n_holdout_blocks -- reserved blocks whose resampling the generator stream passes through between the expectation and its transferred interval.

transfer_band_lo -- lower end of the star-to-control transfer band applied to the interval.

transfer_band_hi -- upper end of that band.

near_band_lo -- lower edge of the sub-trigger band the star-to-control ratio is measured in.

near_band_hi -- its upper edge.

near_n_star_events -- out-of-mask stellar cells in that band.

near_n_control_events -- out-of-mask control cells in that band.

near_n_windows -- windows the band is counted over.

near_n_control_positions -- control positions it is counted over.

max_ext_chunks -- cap on independent replicates added when an integer bound is not stable within two Monte Carlo errors.

a_share_estimator -- shrink: each measured window carries its own attributed share, drawn towards the pooled share with the beta-binomial prior strength of maximum marginal likelihood (the adopted estimator); pooled: one share for all.

shrink_prior_strength -- that prior strength K, which code/chance_expectation.py recomputes from the per-window counts and checks.

**Joins.** field_reading as in chance_resampling_windows.csv

| column | unit | description |
|---|---|---|
| `field_reading` | -- | one of the four readings of chance_resampling_windows.csv |
| `parameter` | -- | parameter name, described above |
| `value` | -- | its value |

## `statistics/control_correlation.csv`

13 rows, 7 columns.

The spatial correlation of the control positions, pooled over the 405 Class A windows of the chance comparison, in bins of separation in units of the synthesised beam theta_syn = 1.22 lambda / B_max. The positions are those the extractor searched: 512 per window, uniform in area over the annulus of control_field_statistics.csv, drawn from a fresh NumPy default generator seeded 20260825 (radii first, then angles), in the order of the window's control vector.

rho_statistic is the mean product of the rank-normalised control statistic of the two positions of a pair; rho_statistic_shuffled is the same with the positions permuted inside the window (the reconstruction check); rho_indicator is the pair correlation of the indicator T >= trigger, each window's own rate subtracted.

**Joins.** none (pooled)

| column | unit | description |
|---|---|---|
| `sep_lo_beam` | -- | lower edge of the separation bin, in theta_syn |
| `sep_hi_beam` | -- | upper edge; empty for the last, open bin |
| `n_pairs` | -- | pairs of control positions in the bin, all windows |
| `rho_statistic` | -- | correlation of the rank-normalised control statistic |
| `rho_statistic_shuffled` | -- | the same, positions permuted |
| `rho_indicator` | -- | pair correlation of the exceedance indicator |
| `n_pairs_both_exceed` | -- | pairs in which both positions reach the trigger |

## `statistics/control_correlation_windows.csv`

405 rows, 23 columns.

One row per Class A window of the chance comparison: the control annulus, the synthesised beam (recorded, or fitted from the window's own correlogram where the frozen geometry recorded none), the median nearest-neighbour separation of its control positions in beams, its share of the chance expectation, and the effective number of independent control positions N_eff = p(1-p)/var, var being the between-block variance of the window's exceedance rate with the positions grouped into square cells of 0.5, 1, 2 and 4 theta_syn and into 32, 16 and 8 contiguous arcs of the annulus.  leading = 1 marks the windows that carry half of the expectation.  The chance resampling repeated with each window's rate drawn from its own blocks gives the probability, interval and bound the article quotes beside the binomial ones.

**Joins.** (target_id, eb, nu_lo_GHz, nu_hi_GHz) joins control_field_statistics.csv

| column | unit | description |
|---|---|---|
| `eb` | -- | ALMA execution block identifier |
| `target_id` | -- | identifier the window was extracted under |
| `nu_lo_GHz` | GHz | lower edge |
| `nu_hi_GHz` | GHz | upper edge |
| `array` | -- | 12m or 7m |
| `r_in_arcsec` | arcsec | inner radius of the control annulus |
| `r_out_arcsec` | arcsec | outer radius |
| `theta_syn_arcsec` | arcsec | synthesised beam adopted |
| `theta_syn_source` | -- | recorded or fitted; unplaced where the positions cannot be reconstructed |
| `geometry_check` | -- | verified: at least 20 pairs closer than 0.1 theta_syn and their statistic correlated above 0.2; too few close pairs; unplaced |
| `nn_sep_median_beam` | -- | median nearest-neighbour separation of the controls, in theta_syn |
| `n_ctrl` | -- | control positions |
| `n_ctrl_trig` | -- | of them, reaching the trigger |
| `expectation_share` | -- | the window's term in the chance expectation |
| `neff_cell0p5` | -- | N_eff with the cell0.5 blocking |
| `neff_cell1` | -- | N_eff with the cell1 blocking |
| `neff_cell2` | -- | N_eff with the cell2 blocking |
| `neff_cell4` | -- | N_eff with the cell4 blocking |
| `neff_arc32` | -- | N_eff with the arc32 blocking |
| `neff_arc16` | -- | N_eff with the arc16 blocking |
| `neff_arc8` | -- | N_eff with the arc8 blocking |
| `neff_min` | -- | the smallest of them, capped at n_ctrl |
| `leading` | -- | 1 for the windows carrying half of the expectation |

## `statistics/event_membership.csv`

59 rows, 22 columns.

One row per threshold crossing of the main sample and of the blocks searched last, and per trigger event of the reserved blocks, with each statistic of the article it enters.  The main-sample crossings are the rows with event = main sample; the attributed ones are attributed = 1; the observed side of the chance comparison is in_comparison = 1, which is exactly the main sample rows that are unattributed, not atmospheric, in a Class A window, at a position the window catalogue tabulates (position_catalogued = 1) and whose own search unit is summed on the expected side (unit_in_expectation = 1).

A crossing at a position the window catalogue does not tabulate is on neither side of the comparison, whatever its attribution: its own control ensemble is not in the expectation, although the window it lies in enters the expectation once, through the control positions of the catalogued star named in window_catalogue_star.  Archival-tail crossings lie in windows no expectation covers; reserved blocks trigger events enter only the star-to-control check of the reserved blocks.

**Joins.** (eb, nu_topo_GHz) joins candidates/threshold_crossings.csv for the main sample and tail rows

| column | unit | description |
|---|---|---|
| `event` | -- | main sample, searched last or reserved |
| `star` | -- | star the crossing or event is toward |
| `eb` | -- | ALMA execution block identifier |
| `nu_topo_GHz` | GHz | topocentric frequency of the crossing; empty for reserved blocks events |
| `nu_star_GHz` | GHz | the same in the star rest frame |
| `window_nu_lo_GHz` | GHz | lower window edge, reserved blocks events only |
| `window_nu_hi_GHz` | GHz | upper window edge, reserved blocks events only |
| `T_star` | -- | the search statistic at the star |
| `window_catalogued` | -- | 1 if the window is in the per-window catalogue |
| `window_class` | -- | A (fine channels) or B (coarse) |
| `window_catalogue_star` | -- | the star whose catalogued search unit the window is tabulated under |
| `position_catalogued` | -- | 1 if the crossing is at that tabulated position |
| `unit_in_expectation` | -- | 1 if the crossing's own search unit is summed in the chance expectation |
| `window_in_expectation` | -- | 1 if the window enters the expectation through any catalogued unit |
| `attributed` | -- | 1 if inside the line mask in the star rest frame |
| `transition` | -- | the attributing transition |
| `dv_star_kms` | km/s | offset from it in the star rest frame |
| `atmospheric` | -- | 1 if unattributed and removed by the atmospheric screen |
| `in_unattributed` | -- | 1 if unattributed and not atmospheric |
| `in_comparison` | -- | 1 if counted on the observed side of the chance comparison |
| `holdout_trigger` | -- | 1 for a trigger event of a reserved block |
| `groups` | -- | the accounting group(s), semicolon separated |

## `statistics/chance_allowance_table.csv`

92 rows, 8 columns.

The chance comparison with k added to the mean of every block resampling, k = 0 to 20, for each field reading: the mean expectation and the two Poisson tails at the observed count, each averaged over the resamplings, P(N >= N_obs | N_b + k) (the excess test; its k = 0 row is the probability the article prints) and P(N <= N_obs | N_b + k).

The added-population bound is the largest k whose LOWER tail P(N <= N_obs) is still at or above alpha (chance_resampling_parameters.csv): a mean that large still makes a count as low as the observed one credible.  The upper tail rises with k and the lower tail falls; at_bound marks the bound and the row above it.  code/chance_expectation.py rebuilds this table from the three chance_resampling tables.

**Joins.** field_reading as in chance_resampling_windows.csv

| column | unit | description |
|---|---|---|
| `field_reading` | -- | whole_beam (the adopted reading) or narrow_field |
| `k` | -- | number added to the mean of every resampled expectation |
| `mean_expectation` | -- | mean over the resamplings of the expectation plus k |
| `p_count_ge_observed` | -- | P(N >= N_obs), Poisson upper tail averaged over the resamplings |
| `p_count_ge_observed_mc_se` | -- | its Monte Carlo standard error, from the batch means |
| `p_count_le_observed` | -- | P(N <= N_obs), Poisson lower tail averaged over the resamplings |
| `p_count_le_observed_mc_se` | -- | its Monte Carlo standard error |
| `at_bound` | -- | bound: the added-population bound; above_bound: one more |

## `statistics/recurrence_windows.csv`

96 rows, 11 columns.

One row per distinct covering window of the widened recurrence comparison: a window of a block of another session, more than a day from the discovery block, covering the frequency of an unattributed crossing; a window covering several crossings is one row.

code/recurrence_expectation.py reads it with recurrence_parameters.csv, look_elsewhere_groups.csv and control_field_statistics.csv.

**Joins.** (eb, nu_lo_GHz, nu_hi_GHz) joins control_field_statistics.csv and spectral_windows.csv

| column | unit | description |
|---|---|---|
| `window_order` | -- | position of the window in the order the comparison is formed |
| `eb` | -- | ALMA execution block identifier |
| `nu_lo_GHz` | GHz | lower edge of the window, full precision |
| `nu_hi_GHz` | GHz | upper edge of the window, full precision |
| `star` | -- | catalogue name the window was searched under |
| `object` | -- | the object it belongs to, as the article names it |
| `search_class` | -- | A fine or B coarse channels |
| `statistic` | -- | the window statistic read, the largest over the window |
| `above_trigger` | -- | 1 where it reaches the trigger |
| `p_trig_ctrl` | -- | fraction of the window control positions reaching the trigger, the rate the whole comparison and its two-object split are formed on; empty where the window has no control vector |
| `p_trig_cells` | -- | the window chance of a trigger crossing from its independent channel-drift cells, a secondary null; empty where the cell count is not recorded |

## `statistics/stellar_rate_by_array.csv`

2 rows, 5 columns.

Just below the trigger (4 <= T < 5), the separate events of the drift-maximised spectrum outside the line mask, at the stars and at the control positions whose spectra were kept, for the windows of each array.

The stellar rate of an array is (star_events / star_windows) / (control_events / control_positions); code/block_rates.py scales each block's chance expectation by the rate of its own array.

**Joins.** array is that of catalogues/spectral_windows.csv

| column | unit | description |
|---|---|---|
| `array` | -- | 7m or 12m |
| `star_events` | -- | events at the stars |
| `star_windows` | -- | windows read |
| `control_events` | -- | events at the kept control positions |
| `control_positions` | -- | kept control positions (8 per window) |

## `statistics/recurrence_control_triggers.csv`

96 rows, 8 columns.

One row per fine-channel covering window of the widened recurrence comparison (96 windows of 16 objects): whether the star reaches the trigger there, and which of the window's 512 control positions do.

code/recurrence_blocks.py draws every execution block whole -- one control position read through all of the block's windows -- and rebuilds the named object's probability and the look-elsewhere chance.

**Joins.** (eb, nu_lo_GHz, nu_hi_GHz) joins recurrence_windows.csv; object is its object name

| column | unit | description |
|---|---|---|
| `object` | -- | the object the window belongs to, as in recurrence_windows.csv |
| `named_object` | -- | 1 for the object whose probability the article prints |
| `draw_order` | -- | the order in which the look-elsewhere simulation draws the objects |
| `eb` | -- | ALMA execution block identifier |
| `nu_lo_GHz` | GHz | lower window edge |
| `nu_hi_GHz` | GHz | upper window edge |
| `star_at_or_above_trigger` | -- | 1 where the star's statistic reaches the trigger |
| `triggered_positions` | -- | 512 characters, one per seeded control position in order: 1 where it reaches the trigger |

## `statistics/look_elsewhere_groups.csv`

234 rows, 6 columns.

The groups of every look-elsewhere simulation, in the order the simulations consume the random stream: one row per member probability of one group (an object). Each simulation draws every group's count from its own Poisson-binomial distribution and records the smallest group tail of each realisation.

**Joins.** object as in recurrence_windows.csv

| column | unit | description |
|---|---|---|
| `call` | -- | order of the simulation in the stream |
| `purpose` | -- | edge landing, control rates (the one the article quotes) or cell rates |
| `group` | -- | order of the group inside the simulation |
| `object` | -- | the object the group is |
| `member` | -- | order of the probability inside the group |
| `p` | -- | the member probability, full precision |

## `statistics/recurrence_parameters.csv`

11 rows, 2 columns.

The scalar inputs of the widened recurrence comparison. The parameters are:

seed -- seed of numpy.random.default_rng for the look-elsewhere simulations.

n_sim -- realisations per simulation.

numpy_version -- NumPy release the article was computed with.

trigger -- the trigger statistic.

first_star -- catalogue name (star column) of one of the two objects the article names.

second_star -- catalogue name of the other.

first_object -- object name of HD 14055 in recurrence_windows.csv.

second_object -- object name of the other object in recurrence_windows.csv.

p_obs_call_1 -- the tail the simulation of call 1 (edge landing) compares each realisation with.

p_obs_call_2 -- the tail the simulation of call 2 (control rates) compares each realisation with.

p_obs_call_3 -- the tail the simulation of call 3 (cell rates) compares each realisation with.

**Joins.** none

| column | unit | description |
|---|---|---|
| `parameter` | -- | parameter name, described above |
| `value` | -- | its value |

## `sensitivity/sensitivity_resampling_windows.csv`

390 rows, 11 columns.

One row per Class A window that constrains bandwidth, in the order the sensitivity resampling consumes them: the window's EIRP_90 limit is factor_free_limit_W times its completeness factor, and a system's limit is the smallest over its windows.

code/sensitivity_summary.py reads this file with sensitivity_resampling_pool.csv and sensitivity_resampling_parameters.csv and nothing else.

**Joins.** (target_id, eb, nu_lo_GHz, nu_hi_GHz) joins spectral_windows.csv and class_A_limit_uncertainty.csv; system_id joins system_limits.csv

| column | unit | description |
|---|---|---|
| `window_order` | -- | position of the window in the resampled list |
| `eb` | -- | ALMA execution block identifier |
| `target_id` | -- | identifier the window was extracted under |
| `nu_lo_GHz` | GHz | lower edge of the window |
| `nu_hi_GHz` | GHz | upper edge of the window |
| `system_id` | -- | the system the window belongs to |
| `factor_free_limit_W` | W | the limit divided by the completeness factor, full precision |
| `injected` | -- | 1 where the window was itself injected into and keeps its own measured factor |
| `own_factor` | -- | that measured factor; empty for a transferred window |
| `decorrelation_factor` | -- | the factor the window_dec draw applies: one over (one plus the decorrelation fraction) where the correction is applied, so that draw is the resampling without the correction (factor_free_limit_W carries it) |
| `position_bounded` | -- | 1 if the positional loss of the system is bounded; the median, the extremes and the count at the level and the resampled medians and counts that the article prints are over those systems; every window is still drawn |

## `sensitivity/sensitivity_resampling_pool.csv`

49 rows, 2 columns.

The measured completeness factors of the injected windows, the pool a transferred window's factor is drawn from; the centred pool is this one scaled to the class factor's mean.

**Joins.** pool_order is the order the values are indexed by the draws

| column | unit | description |
|---|---|---|
| `pool_order` | -- | index of the value |
| `own_factor` | -- | one injected window's own ninety-per-cent point, in units of its trigger power |

## `sensitivity/sensitivity_resampling_parameters.csv`

7 rows, 2 columns.

The scalar inputs of the sensitivity summaries, one row per parameter, with the NumPy release the reported draws were made with. The parameters are:

class_factor -- the Class A completeness factor every window carries.

factor_lo -- lower end of its calibration interval, as a multiple of it.

factor_hi -- upper end.

level_W -- the EIRP level systems are counted at.

seed -- seed of the NumPy default generator (PCG64).

n_trial -- trials per resampling.

numpy_version -- NumPy release of the reported draws.

**Joins.** read with sensitivity_resampling_windows.csv

| column | unit | description |
|---|---|---|
| `parameter` | -- | parameter name, described above |
| `value` | -- | its value |

## `statistics/above_threshold_cells.csv`

7 rows, 6 columns.

The number of search cells above each level, counted at the stellar positions and at the control positions, from well below the trigger up to it.

The ratio of the two, normalised by the number of positions on each side, is the step from a control position rate to a stellar position rate. The article adopts the control rate -- the smaller of the two and the more demanding of the count under test -- and carries this step only as a sensitivity test; these are the counts that step is formed from.

The ratio is empty at the highest level, where neither side holds a cell. A ratio formed from a handful of cells at the top of the ladder carries the uncertainty of those counts and nothing here hides it: the counts are given so that uncertainty can be formed.

These counts are measured over the fine-channel windows of the released extent at the time the ladder was built, which is the number in n_windows.

The adopted band is one pair of these rungs differenced. The step quoted in null_distribution_tests.csv is formed over 4 <= T < 5, and its two cell counts are this table's 4 rows less its 5 rows on each side; its ratio is the same arithmetic. The ratio rises monotonically toward the trigger, which is why the band adopted is the one adjacent to it and not a wider one further below: a wider band measures the quantity where it is smaller.

**Joins.** the levels are in units of the per-channel noise, the same units as the T_star columns; the step this table supports is in null_distribution_tests.csv.

| column | unit | description |
|---|---|---|
| `threshold_sigma` | -- | level, in units of the per-channel noise |
| `n_star_cells` | -- | search cells above that level at the stellar positions |
| `n_control_cells` | -- | search cells above it at the control positions, pooled over the ensemble |
| `ratio` | -- | stellar rate divided by control rate at that level, normalised by the number of positions on each side; empty where neither side holds a cell |
| `n_windows` | -- | fine-channel windows the counts are formed over |
| `basis` | -- | what is counted |

## `statistics/null_distribution_tests.csv`

39 rows, 6 columns.

The chance comparison and the tests around it, term by term: what was expected, what was observed, and on what assumptions.

The comparison is made twice, over two fields, and both readings are here. The adopted reading is the whole primary beam, which is the field the statistic is defined over; the other reads both sides over the narrower extraction field, which drops the integrations whose pointing falls outside it. Neither is a reading of the other.

value is the figure the article prints, at the precision it prints it. exact is the figure the record carries before rounding, where there is one. A quantity the article does not print has an empty value and an exact figure.

The expectation can be rebuilt from control_field_statistics.csv: sum each fine-channel window p_trig_ctrl, multiply each by one minus its mask_attr_share and by its telluric_factor. The interval on it cannot, because it folds in the transfer band of above_threshold_cells.csv and the resampling of the attributed share.

What the comparison establishes is consistency with the expectation these fields' own control positions set, under the assumptions recorded here. It does not establish that the unattributed crossings are noise.

**Joins.** the per-window terms are in control_field_statistics.csv; the cell counts behind the sub-trigger step are in above_threshold_cells.csv, and its band_lo and band_hi rows name the two rungs of that table they are differenced from, so the two files quote one band and not two; the crossings counted on the observed side are the rows of threshold_crossings.csv with attributed = 0.

| column | unit | description |
|---|---|---|
| `test` | -- | the test or quantity group the row belongs to |
| `reading` | -- | the field the quantity is read over, or the block set it is measured on |
| `quantity` | -- | what is given |
| `value` | -- | the figure the article prints, at the precision it prints it; empty where the article does not print it |
| `exact` | -- | the figure the analysis record carries before rounding, where there is one |
| `note` | -- | what the quantity is and the assumption it rests on |

## `catalogues/count_accounting.csv`

36 rows, 7 columns.

The master accounting of the survey: one row per published count, with the sub-counts each one partitions into.

Every count in the article appears here, and so do the itemised rows the article does not have room for; in_article records which is which.

The row numbers nest. sum_rule says, for every row with rows under it, which rows it is the sum of, or that it is not a sum of them: a row under a parent can count a subset of it, or the same set a second way. Where a count appears under two parents the note says so, because a count that is reached by two routes and does not agree is a defect and not a nuance.

**Joins.** the crossing counts are the rows of threshold_crossings.csv under the selections the notes give; the window counts are those of spectral_windows.csv.

| column | unit | description |
|---|---|---|
| `row` | -- | row number; the rows numbered under a row are listed in sub_rows |
| `count` | -- | what is counted |
| `value` | -- | the published value |
| `what_it_counts` | -- | the qualification that travels with the count |
| `in_article` | -- | 1 where the article prints this row, 0 where it is itemisation the article has no room for |
| `sub_rows` | -- | the rows numbered directly under this one, space separated |
| `sum_rule` | -- | which rows this value is the sum of, checked when the deposit is written; "not a sum" where it is not the sum of the rows under it |

## `catalogues/block_ledger.csv`

18 rows, 9 columns.

The execution-block ledger of the article, row for row: every set of execution blocks the survey uses, with its windows, stars, systems and on-source hours.

Blocks, windows and hours of a row are the sum of the rows numbered under it that are parts of it (part_of_parent = 1); a row with part_of_parent = 0 is a subset of its parent and is not summed. Stars and systems are never summed, because one star can be observed in several sets.

**Joins.** the blocks are those of execution_blocks.csv; the main-sample windows are the rows of spectral_windows.csv.

| column | unit | description |
|---|---|---|
| `row` | -- | row number |
| `set` | -- | the set of execution blocks |
| `blocks` | -- | execution blocks; empty where the row counts windows only |
| `windows` | -- | spectral windows; empty where not counted |
| `stars` | -- | distinct stars; empty where not counted |
| `systems` | -- | distinct stellar systems; empty where not counted |
| `hours` | h | on-source time; empty where not counted |
| `part_of_parent` | -- | 1 where the row is one of the parts its parent is the sum of, 0 where it is a subset |
| `sum_rule` | -- | which rows this row is the sum of |

## `catalogues/recalibration_reconciled.csv`

208 rows, 8 columns.

One row per execution block that either recalibration statement of the article counts, or that holds a crossing or a system's best limit now: what it holds, whether it was recalibrated with ALMA's final flags, and which extractor made the products of its windows.

The blocks that set a limit or held a crossing when the recalibration was planned are those with in_calibration_record = 1; the blocks planned for re-extraction with the final extractor are those with in_reextraction_plan = 1, and reextracted says what became of each.

**Joins.** eb joins execution_blocks.csv, recalibration_blocks.csv and re_extraction_status.csv.

| column | unit | description |
|---|---|---|
| `eb` | -- | ALMA execution block (ASDM) identifier |
| `role` | -- | what the block holds now, the first that applies: a crossing, a system's best limit, another quoted limit, or none of these |
| `calibration` | -- | recalibrated with ALMA's final flags, or the delivered calibration |
| `extractor` | -- | final where the final extractor made the products of every window of the block, older otherwise |
| `in_calibration_record` | -- | 1 where the block is one of those that set a quoted limit or held a crossing when the recalibration was planned |
| `in_reextraction_plan` | -- | 1 where the block was planned for re-extraction with the final extractor |
| `reextracted` | -- | for a planned block, 1 where it was re-extracted and 0 where it was not; empty otherwise |
| `stars` | -- | the stars its windows were extracted toward, semicolon separated |

## `candidates/above_all_controls.csv`

11 rows, 10 columns.

One row per threshold crossing whose stellar statistic exceeds the statistic at every control position of its own window: the crossings that pass the spatial comparison the article refers to.

**Joins.** (eb, nu_lo_GHz, nu_hi_GHz) joins spectral_windows.csv; the crossings are rows of threshold_crossings.csv.

| column | unit | description |
|---|---|---|
| `star` | -- | star designation, as in threshold_crossings.csv |
| `eb` | -- | ALMA execution block (ASDM) identifier |
| `band` | -- | ALMA receiver band |
| `nu_lo_GHz` | GHz | lower edge of the spectral window, topocentric |
| `nu_hi_GHz` | GHz | upper edge of the spectral window, topocentric |
| `search_class` | -- | A for a fine-channel window, B for a coarse one |
| `T_star` | -- | the largest statistic at the star |
| `T_ctrl_max` | -- | the largest statistic at any control position of the window |
| `n_ctrl` | -- | number of control positions |
| `disposition` | -- | the attribution of the crossing |

## `candidates/drift_pair_accounting.csv`

11 rows, 4 columns.

The accounting of the trajectory test over pairs of crossings toward one star: how many covering windows were read, how many distinct pairs those readings represent, and how the pairs divide under the bounded-trajectory criterion.

Each block of rows is a partition of the first row of its block; a row marked as a subset counts part of the row above it.

**Joins.** the crossings are the rows of threshold_crossings.csv; the covering windows are rows of spectral_windows.csv.

| column | unit | description |
|---|---|---|
| `block` | -- | the group of rows this row belongs to; the rows of a group are counted over one population |
| `subset_of_previous` | -- | 1 where the row counts part of the row before it, 0 where it opens a count |
| `quantity` | -- | what is counted |
| `count` | -- | the count |

## `candidates/repeat_epoch_readings.csv`

337 rows, 32 columns.

One row per repeat block read by the repeat test, for every crossing in recurrence_tests.csv: where the stationary track lies in that block (telescope-frame frequency and channel at its first and last integration, its drift and the channels it visits), the reading there, and the alternative reading along the discovery drift (discdrift_ columns).

Only rows with separated = 1 and bad_weight = 0 enter the combined reading.

**Joins.** (disc_eb, nu_topo_GHz) joins threshold_crossings.csv and recurrence_tests.csv (eb, nu_topo_GHz); cid joins recurrence_tests.csv; eb joins execution_blocks.csv.

| column | unit | description |
|---|---|---|
| `cid` | -- | identifier of the crossing within the repeat test |
| `star` | -- | star designation, as in threshold_crossings.csv |
| `disc_eb` | -- | execution block of the discovery |
| `nu_topo_GHz` | GHz | crossing frequency as delivered by the correlator |
| `eb` | -- | the repeat execution block |
| `spw` | -- | its spectral window |
| `separated` | -- | 1 where the block is of another observing session more than a day from the discovery |
| `bad_weight` | -- | 1 where the block's weights are flagged and it is not combined |
| `sep_from_discovery_h` | h | time from the discovery block, signed |
| `chanw_Hz` | Hz | channel width |
| `n_int` | -- | integrations in the block |
| `dur_s` | s | duration of the block |
| `f_here_first_GHz` | GHz | telescope-frame frequency of the stationary track at the first integration |
| `f_here_last_GHz` | GHz | the same at the last integration |
| `chan_first` | -- | channel of the track at the first integration |
| `chan_last` | -- | channel at the last integration |
| `n_chan_visited` | -- | distinct channels the track visits |
| `track_drift_Hz_s` | Hz/s | drift of the stationary track at the telescope (Earth orbit and rotation) |
| `track_chan_span` | channel | movement of the track over the block |
| `n_int_used` | -- | integrations read |
| `amp_mJy` | mJy | amplitude at the stationary cell |
| `sig_mJy` | mJy | its noise |
| `T` | -- | statistic at the stationary cell, amp/sig |
| `ctrl_T_max` | -- | largest of the same reading at the retained control positions |
| `T_anydrift_at_cell` | -- | largest statistic at that cell over every drift trial of the block |
| `checka_T` | -- | T with the stellar-frame frequency taken at the discovery mid-time |
| `discdrift_chan` | -- | starting channel of the alternative reading along the discovery drift |
| `discdrift_drift_Hz_s` | Hz/s | drift of that track (the discovery's fitted drift) |
| `discdrift_chan_span` | channel | channels it crossed over the block |
| `discdrift_amp_mJy` | mJy | amplitude read along the discovery drift |
| `discdrift_sig_mJy` | mJy | its noise |
| `discdrift_T` | -- | statistic read along the discovery drift |

## `candidates/repeat_injections.csv`

261 rows, 11 columns.

Synthetic tones held at a fixed stellar-frame frequency (at random clean cells of the crossing's window, with a random sub-channel phase), added with the correlator's channel response to the star's stored per-integration spectra of every repeat block along the per-integration Doppler track, and read back by the repeat test: the fraction recovered at the trigger in the combined separated reading, against the fraction the noise predicts, Phi(A/sigmabar - 5).

The calibrated visibilities were not kept, so imaging and extraction were not re-run; the injection is into the stored dynamic spectra. discdrift_recovered is the fraction the earlier reading along the discovery drift recovers from the same realisations.

**Joins.** (disc_eb, nu_topo_GHz) joins threshold_crossings.csv and recurrence_tests.csv; cid joins repeat_epoch_readings.csv.

| column | unit | description |
|---|---|---|
| `cid` | -- | identifier of the crossing within the repeat test |
| `star` | -- | star designation, as in threshold_crossings.csv |
| `disc_eb` | -- | execution block of the discovery |
| `nu_topo_GHz` | GHz | crossing frequency as delivered by the correlator |
| `level` | -- | injected amplitude: a multiple of the combined repeat noise sigmabar, or the discovery amplitude S, or 5S/T_star |
| `n_realisations` | -- | injected realisations at that level |
| `recovered` | -- | fraction whose combined stationary reading reaches the trigger |
| `predicted` | -- | fraction the noise predicts, Phi(A/sigmabar - 5), from each realisation's own sigmabar |
| `discdrift_recovered` | -- | fraction recovered by the reading along the discovery drift |
| `resid_mean` | -- | mean of (reading - expected reading) |
| `resid_sd` | -- | standard deviation of (reading - expected reading) |

## `candidates/leader_repeat_rows.csv`

12 rows, 3 columns.

For the crossing whose statistic exceeds every control position of its window, the readings of the repeat epochs behind its bound that the article does not print: the largest single epoch, the maximum over every drift, the nearest block alone, with the frequencies in each frame.

One row per quantity and star.

**Joins.** star joins threshold_crossings.csv on the crossing toward that star whose statistic exceeds every control position.

| column | unit | description |
|---|---|---|
| `quantity` | -- | the reading or frequency, with the frame or epoch it is taken in |
| `star` | -- | the star of the crossing |
| `value` | -- | the value, in the unit the quantity names (GHz for frequencies; the search statistic otherwise) |

## `statistics/recalibration_blocks.csv`

310 rows, 8 columns.

One row per execution block recalibrated with ALMA's final flags, or behind a quoted limit or a threshold crossing and not recalibrated, with the reason. Blocks that are not recalibrated keep the delivered calibration.

**Joins.** eb joins spectral_windows.csv.

| column | unit | description |
|---|---|---|
| `eb` | -- | execution-block identifier |
| `stars` | -- | the stars the block observes, separated by semicolons |
| `role` | -- | why the block is listed: it sets a quoted limit or holds a crossing, or holds a repeat epoch or a runner-up window |
| `carries_limit` | -- | 1 if the block sets a quoted limit |
| `carries_crossing` | -- | 1 if the block holds a threshold crossing |
| `fate` | -- | recalibrated, or the reason it was not |
| `how` | -- | how the flags were restored, or the measurement behind the reason |
| `asdm_GB` | GB | size of the delivered data |

## `catalogues/re_extraction_status.csv`

52 rows, 3 columns.

One row per block chosen for re-extraction with the final extractor on ALMA's flags because it holds a crossing, sets a system's best limit or reaches close to the threshold, with what became of it. A block not re-extracted keeps the products of the earlier extractor (window_code_generations.csv).

**Joins.** eb joins window_code_generations.csv and spectral_windows.csv.

| column | unit | description |
|---|---|---|
| `eb` | -- | execution-block identifier |
| `status` | -- | re-extracted, or not re-extracted |
| `reason` | -- | for a block not re-extracted, the measured reason |

## `statistics/extractor_version_sample.csv`

61 rows, 9 columns.

Windows rerun with the archived extractor and compared with the statistic they carried before. sample = random: main-sample blocks drawn at random among those not recalibrated (one per star, small deliveries), rerun without ALMA's flags so that only the extractor differs; these are the windows the article quotes. sample = flags_unchanged: recalibrated blocks whose flags did not change; a selected set, not a random one.

**Joins.** eb and the window edges join spectral_windows.csv.

| column | unit | description |
|---|---|---|
| `sample` | -- | random or flags_unchanged |
| `eb` | -- | execution-block identifier |
| `star` | -- | the star |
| `freq_lo_GHz` | GHz | lower window edge |
| `freq_hi_GHz` | GHz | upper window edge |
| `T_before` | -- | the search statistic of the earlier extraction |
| `T_rerun` | -- | the search statistic of the rerun |
| `rms_ratio` | -- | noise of the rerun over noise of the earlier extraction |
| `control_correlation` | -- | correlation of the two extractions' control-position statistics |

## `sensitivity/recombined_field_values.csv`

4 rows, 12 columns.

Proxima Cen: the stellar-frame stack over every epoch and the best single epoch, as the nominal five-sigma EIRP before the ninety-per-cent completeness factor, computed twice with one code: from the products the article uses, and with the windows of recalibrated blocks reading their recalibrated, field-recombined products. The recombined values are not used in the article: their completeness has not been re-verified by injection.

**Joins.** star joins stellar_sample.csv.

| column | unit | description |
|---|---|---|
| `star` | -- | the star |
| `band` | -- | ALMA band |
| `freq_lo_GHz` | GHz | lower edge of the common stellar-frame interval |
| `freq_hi_GHz` | GHz | upper edge of the common stellar-frame interval |
| `n_epochs` | -- | epochs stacked |
| `on_source_h` | h | on-source time, products the article uses |
| `on_source_h_recombined` | h | on-source time, recombined products |
| `eirp_stack_W` | W | nominal EIRP of the stack, products the article uses |
| `eirp_stack_recombined_W` | W | nominal EIRP of the stack, recombined products |
| `eirp_single_W` | W | nominal EIRP of the best single epoch, products the article uses |
| `eirp_single_recombined_W` | W | nominal EIRP of the best single epoch, recombined products |
| `completeness_verified` | -- | 1 if the completeness of these values was verified by injection |

## `sensitivity/injection_grid_offsets.csv`

10332 rows, 10 columns.

One row per injection trial of injection_trials.csv, in the same order: the drift rate the carrier was injected with and its offset from the nearest trial rate of that window's own drift grid.

The grid is the search's: trial rates from -drift_max to +drift_max in steps of drift_step, the step being the channel width divided by the searched span and by 2. An offset of 0 is a carrier exactly on a trial rate, 0.5 one midway between two. Over the searched span a carrier midway between two trials moves 0.25 of a channel from the nearer one.

The injected rates were drawn uniformly over each window's whole range, not from the grid: the offsets are spread evenly between 0 and 0.5 (median 0.246). Several windows were injected with the same sequence of random numbers scaled to their own drift range (8 sequences over 49 windows), so a few rates agree between windows to the printed precision.

**Joins.** window_tag and trial_index join injection_trials.csv (trial_index counts that window's rows from 0).

| column | unit | description |
|---|---|---|
| `window_tag` | -- | correlator stem of the injected window |
| `trial_index` | -- | position of the trial among the window's rows of injection_trials.csv, from 0 |
| `amp_over_trigger` | -- | injected power in units of the window trigger power P_trig |
| `inj_drift_Hz_s` | Hz/s | drift rate the carrier was injected with |
| `drift_step_Hz_s` | Hz/s | step between trial drift rates of the window's search |
| `drift_max_Hz_s` | Hz/s | largest trial drift rate searched in the window (both signs) |
| `nearest_trial_index` | -- | index of the nearest trial rate, counted from -drift_max |
| `nearest_trial_Hz_s` | Hz/s | that trial rate |
| `grid_offset_steps` | -- | |injected - nearest trial| / drift_step, between 0 and 0.5 |
| `searched_span_s` | s | time from the first to the last integration the search kept |

## `statistics/visibility_compactness.csv`

51 rows, 21 columns.

One row per crossing of the main sample: whether its visibilities were fitted at the tested stellar coordinate, whether the fit gives a positive response there, and how its strength compares with injected point sources.

A positive response is Re/sigma >= 4 with |Im/sigma| < 3 and Re/sigma above every control position. The compactness ratio is rho = (Re/sigma) / T_star. Injected point sources of the same recovered T_star give the distribution of rho; a positive response is compact when rho reaches that distribution's 5th percentile (rho_inj_p05), otherwise it is weaker than a point source (extended emission or noise). Crossings above T_star = 25 use the highest injected bin, 17-25.

Re/sigma, Im/sigma and the control maximum are the adopted fit values; re_expected_* are the Re/sigma a point source of this T_star would give at the 5th, 50th and 95th percentiles.

**Joins.** (star, eb, nu_topo_GHz) joins candidates/threshold_crossings.csv.

| column | unit | description |
|---|---|---|
| `star` | -- | star, as in threshold_crossings.csv |
| `eb` | -- | ALMA execution block identifier |
| `nu_topo_GHz` | GHz | sky frequency of the crossing |
| `T_star` | -- | search statistic at the star |
| `attributed` | -- | 1 where a masked line lies within the attribution window |
| `fit_status` | -- | visibility fit: localised = positive response; not localised = fitted, no positive response; otherwise why no fit was made |
| `re_sigma` | -- | real part of the visibility response at the star, in units of its noise |
| `im_sigma` | -- | imaginary part, in units of its noise |
| `ctrl_max` | -- | largest real part at the control positions, same units |
| `rho` | -- | re_sigma / T_star |
| `injected_bin` | -- | recovered-T_star bin of the injected point sources compared with |
| `n_injected` | -- | injected point sources in that bin |
| `rho_inj_p05` | -- | 5th percentile of rho for those point sources: the compactness cut |
| `rho_inj_p50` | -- | their median rho |
| `rho_inj_p95` | -- | their 95th percentile |
| `re_expected_p05` | -- | Re/sigma a point source of this T_star gives, 5th percentile |
| `re_expected_p50` | -- | the same, median |
| `re_expected_p95` | -- | the same, 95th percentile |
| `positive_response` | -- | 1 for a positive response at the tested stellar coordinate |
| `compact` | -- | 1 where the positive response is compact |
| `classification` | -- | compact; weaker than a point source; fitted, no positive response; or not fitted |

## `statistics/weaker_cells.csv`

6 rows, 18 columns.

The weaker unattributed cells at the stars: cells above the trigger, more than 50 km/s from every masked line, that are not the largest cell of their window, with their offset from that window's primary crossing.

A cell is a run of adjacent channels at or above the trigger in the per-channel maximum over drift; the same rule is applied at the control positions. Offsets are in channels and in drift trials.

**Joins.** (eb, nu_topo_GHz) of the primary joins candidates/threshold_crossings.csv.

| column | unit | description |
|---|---|---|
| `star` | -- | star, as in threshold_crossings.csv |
| `eb` | -- | ALMA execution block identifier |
| `window` | -- | spectral window |
| `nu_topo_GHz` | GHz | sky frequency of the cell |
| `nu_star_GHz` | GHz | stellar-frame frequency of the cell |
| `T_star` | -- | search statistic of the cell |
| `drift_Hz_s` | Hz/s | drift rate of the cell |
| `drift_trial` | -- | index of that drift trial |
| `n_drift_trials` | -- | drift trials in the window |
| `primary_nu_topo_GHz` | GHz | sky frequency of the window's primary crossing |
| `primary_T_star` | -- | its statistic |
| `primary_drift_Hz_s` | Hz/s | its drift rate |
| `offset_channels` | -- | cell minus primary, in channels |
| `offset_MHz` | MHz | cell minus primary, in sky frequency |
| `offset_trials` | -- | cell minus primary, in drift trials |
| `primary_track_excursion_channels` | -- | channels the primary's drift track crosses over the block |
| `tracks_overlap` | -- | 1 where the cell's track overlaps the primary's in channel |
| `primary_status` | -- | whether the primary crossing is unattributed or an attributed line |

## `candidates/secondary_peaks.csv`

7 rows, 12 columns.

Every secondary peak at the stars: an unattributed group above the trigger in a window read at the star that is not that window's crossing, with its offset from the crossing and the nearest transition of a common molecule (main isotopologues with a published detection and at most six atoms) in the full CDMS/JPL catalogue.

Six are in the stored spectra; one was found when the Lupus star's 7 m block was read again at the star.

**Joins.** (eb, nu_topo_GHz of the crossing) joins candidates/threshold_crossings.csv; the six stored-spectrum rows are also in statistics/weaker_cells.csv.

| column | unit | description |
|---|---|---|
| `star` | -- | star |
| `eb` | -- | ALMA execution block identifier |
| `read` | -- | stored spectrum or re-extracted at the star |
| `nu_topo_GHz` | GHz | sky frequency |
| `nu_star_GHz` | GHz | stellar-frame frequency |
| `T_star` | -- | search statistic |
| `drift_Hz_s` | Hz/s | fitted drift rate |
| `offset_channels` | -- | offset from the window's crossing, channels |
| `offset_trials` | -- | offset from the window's crossing, drift trials |
| `primary_status` | -- | whether the window's crossing is unattributed or an attributed line |
| `nearest_common_transition` | -- | species of the nearest common-molecule transition |
| `nearest_common_dv_kms` | km/s | its offset, star frame |

## `candidates/candidate_table.csv`

47 rows, 25 columns.

Every candidate and secondary peak of the article's candidate table: block A, outside the full line mask in the main sample; B, outside the pre-inspection mask only; S, secondary peaks; D, HD 14055 in additional observations.

**Joins.** (eb, f_topo) joins candidates/threshold_crossings.csv where the candidate is in the stored spectra.

| column | unit | description |
|---|---|---|
| `block` | -- | A outside the full mask (main sample); B outside the pre-inspection mask only; S secondary peak; D HD 14055, additional observations |
| `kind` | -- | candidate or secondary peak |
| `star` | -- | star |
| `system` | -- | system |
| `eb` | -- | ALMA execution block identifier |
| `array` | -- | 12m or 7m |
| `basis` | -- | data set and how the spectrum was read |
| `f_topo` | GHz | sky frequency |
| `f_star` | GHz | frequency in the star's frame |
| `T` | -- | search statistic |
| `drift` | Hz/s | fitted drift, observatory frame |
| `a_los` | m/s2 | line-of-sight acceleration c*drift/f_topo |
| `full_line` | -- | nearest transition of the full mask |
| `full_dv` | km/s | its offset |
| `pre_line` | -- | nearest transition of the pre-inspection mask |
| `pre_dv` | km/s | its offset |
| `out_full` | -- | outside the full mask |
| `out_pre` | -- | outside the pre-inspection mask |
| `screened` | -- | removed by the atmospheric screen |
| `common_mol` | -- | nearest transition of a common molecule within 50 km/s |
| `common_dv` | km/s | its offset |
| `rep_status` | -- | repeat test status |
| `T_rep` | -- | repeat reading at a fixed stellar-frame frequency |
| `vis` | -- | visibility test |
| `two` | -- | window holding two candidates outside the mask |

## `statistics/chance_comparisons.csv`

33 rows, 8 columns.

Every comparison of the unattributed count at the stars with chance that the article draws (its forest figure): the count found, the number expected from the control positions and the probability of that many or more.

family_of_eight marks the eight ways of counting compared together; an indented row changes one input of the row above it (expectation scaled per array or by the phase-centre ratio, one array only); the check-data rows are separate data sets.

**Joins.** the adopted row (largest group, whole beam, with SO) is that of null_distribution_tests.csv; code/comparison_at_star.py rebuilds the main-sample rows.

| column | unit | description |
|---|---|---|
| `reading` | -- | way of counting |
| `indented` | -- | 1 where the row changes one input of the row above |
| `family_of_eight` | -- | 1 for the eight ways of counting compared together |
| `field` | -- | field entries read: whole beam or nearest field |
| `mask` | -- | line mask with or without SO |
| `n_observed` | -- | unattributed crossings or groups found |
| `expected` | -- | number expected |
| `P` | -- | probability of the observed number or more |

## `statistics/rule_grid.csv`

8 rows, 6 columns.

The comparison of the unattributed count with chance under each combination of counting rule, extraction field and line mask that can be computed, 8 in all; the article's joint correction multiplies the smallest probability by their number.

largest cell: each window and each control position counts once, by its largest cell; any cell: a window counts if any of its cells above the trigger is unattributed; every cell: each such cell counts. The cell rules need the per-channel profiles, which exist for the whole-beam field only.

**Joins.** the adopted row is largest cell, whole beam, with SO; the expectation and probability of that row are those of null_distribution_tests.csv.

| column | unit | description |
|---|---|---|
| `rule` | -- | counting rule |
| `field` | -- | field over which star and controls are read |
| `mask` | -- | line mask, with or without sulphur monoxide |
| `observed` | -- | unattributed crossings or cells at the stars |
| `expected` | -- | expectation from the control positions |
| `p_at_least_observed` | -- | probability of the observed count or more |

## `statistics/coincidence_window_peaks.csv`

2671 rows, 18 columns.

One row per star-window record of the data-set table (2671 records, 2632 distinct windows): the frequency of the highest channel of that window toward that star, whatever its value, read from the stored product of the record's own block, window and star.

A pair is two such peaks less than 5 MHz apart toward different stars (physical_star) observed in different blocks. The expectation moves each window's peak by one random cyclic channel shift, the records of a window searched toward two or more stars together. code/coincidences.py counts the observed pairs.

**Joins.** (star, eb) joins candidates/threshold_crossings.csv; physical_star names one star under all of its catalogue names.

| column | unit | description |
|---|---|---|
| `data_set` | -- | main, reserved, later, last or control (the parts of the data-set table) |
| `star` | -- | star, as in the data-set table |
| `physical_star` | -- | one key per physical star |
| `product_dir` | -- | product directory the peak is read from |
| `join` | -- | exact: the product whose statistic at the star is the record's; same window, other extraction: the stored product of the same block, window and star; no stored product: left out of the counts |
| `eb` | -- | ALMA execution block identifier |
| `spw` | -- | spectral window |
| `flo_GHz` | GHz | lower window edge |
| `fhi_GHz` | GHz | upper window edge |
| `nchan` | -- | channels in the window |
| `chanw_Hz` | Hz | channel width |
| `T_record` | -- | the statistic of the record |
| `peak_f_GHz` | GHz | sky frequency of the window peak |
| `peak_chan` | -- | channel of the peak |
| `peak_T_product` | -- | the peak statistic in the product |
| `fine` | -- | 1 for a fine-channel window |
| `shares_window` | -- | 1 where the window is searched toward two or more stars |
| `kept_after_trim` | -- | 1 where the peak lies outside the 2 per cent of channels at each edge and at the centre |

## `statistics/coincidence_candidates.csv`

30 rows, 11 columns.

The unattributed crossings that pass the quality cuts (30: the main sample and the later archival blocks) with their windows, the population of the candidate coincidence test: pairs toward different stars within 5 MHz of sky frequency, against each crossing redrawn on its own window's channel grid.

**Joins.** (star, eb, f_topo_GHz) joins candidates/threshold_crossings.csv (star, eb, nu_topo_GHz).

| column | unit | description |
|---|---|---|
| `star` | -- | star, as in threshold_crossings.csv |
| `star_key` | -- | star key used to tell stars apart |
| `eb` | -- | ALMA execution block identifier |
| `data_set` | -- | main sample or later archival |
| `f_topo_GHz` | GHz | sky frequency of the crossing |
| `flo_GHz` | GHz | lower window edge |
| `fhi_GHz` | GHz | upper window edge |
| `chanw_Hz` | Hz | channel width |
| `T_star` | -- | search statistic |
| `window_source` | -- | where the window edges are read from |
| `n_cross_star_partners_within_5MHz` | -- | crossings toward other stars within 5 MHz |

## `figures/figure_data.csv`

7 rows, 14 columns.

The numerical data behind the figures that is in no other table here.

Most of the figures are drawn from columns deposited in this archive, and for those figure_sources.csv names the file and the columns rather than copying the numbers, so that a figure and the table behind it cannot disagree.

What is left is the external material the context figure compares the survey against: the deepest limit each published survey reports, the threshold it was set at, and the factor that puts it on a common threshold with this one. The note column gives the source of each value in the words of the paper it is taken from.

A rescaled limit is not that survey published number and is not attributable to its authors as such; it is this work rescaling of it, and the factor applied is beside it.

**Joins.** figure_sources.csv names, for every figure, the deposited file and columns it is drawn from.

| column | unit | description |
|---|---|---|
| `figure` | -- | the figure, named by what it shows rather than by a number, since numbering is a property of the typeset article |
| `panel` | -- | panel within it |
| `series` | -- | the series the point belongs to |
| `point` | -- | point index within the series |
| `x` | -- | abscissa |
| `x_quantity` | -- | what the abscissa is |
| `x_unit` | -- | its unit |
| `y` | -- | ordinate |
| `y_quantity` | -- | what the ordinate is |
| `y_unit` | -- | its unit |
| `y_rescaled` | -- | the ordinate rescaled to a common threshold, where the rescaling applies |
| `y_rescaled_quantity` | -- | what that rescaling is |
| `scale_factor` | -- | the factor applied |
| `note` | -- | the source of the value, quoted from the work it is taken from |

## `catalogues/code_generations.csv`

12 rows, 8 columns.

One row per generation of the extraction and search code that made a product still in use, and per earlier set of orchestration and window-selection settings.

E3 and S-final are the deposited extractor and search; the others are the code as it ran earlier, byte for byte.

**Joins.** code joins window_code_generations.csv; file names a file of this archive.

| column | unit | description |
|---|---|---|
| `code` | -- | generation tag |
| `stage` | -- | extraction, search, orchestration or window selection |
| `file` | -- | the program in this archive |
| `in_use_from` | -- | start of its production use (UTC) |
| `in_use_to` | -- | end of its production use (UTC) |
| `differs_from_deposited` | -- | what it does differently from the deposited program |
| `product_fingerprint` | -- | how its products are recognised: the keys it writes |
| `sha256` | -- | SHA-256 of the program as it ran; empty where the file itself is the record |

## `catalogues/window_code_generations.csv`

2703 rows, 13 columns.

One row per window the article uses: which generation of the extractor made the product its statistic and its limit are read from, and which search read it.

A window whose product several runs reproduce to the same statistic lists every search that did; S-early wrote a product only where a later search reproduces it.  'unmatched' marks a window no surviving product could be joined to at the statistic's precision (its search column is then empty), or, for a statistic read from a field-recombined product, the limit's product.

**Joins.** block, nu_lo_GHz and nu_hi_GHz join spectral_windows.csv; the code tags join code_generations.csv.

| column | unit | description |
|---|---|---|
| `set` | -- | which set of windows |
| `block` | -- | execution block |
| `star` | -- | searched star |
| `search_class` | -- | A fine-channel, B coarse-channel |
| `nu_lo_GHz` | GHz | lower window edge |
| `nu_hi_GHz` | GHz | upper window edge |
| `chan_width_Hz` | Hz | channel width |
| `T_star` | -- | the window statistic the article uses |
| `statistic_from` | -- | whether the statistic is the catalogue product or a field-recombined one |
| `extractor_statistic` | -- | extractor generation of the product the statistic is read from |
| `extractor_limit` | -- | extractor generation of the product the limit is read from |
| `search` | -- | search generation(s) that read that product |
| `recalibrated` | -- | yes where the block was recalibrated on the observatory flags |

## `statistics/extractor_reproduction.csv`

288 rows, 12 columns.

The earlier code run again: 40 archived windows in 9 execution blocks, recalibrated as in production, extracted with the generation that made each archived product and with the deposited one, and searched with every search generation.

Where the extractor is the archived product's own (reproduction = yes) the statistic is reproduced to 1.8e-05 at most; the other rows measure what the deposited extractor changes.

**Joins.** block, nu_lo_GHz and nu_hi_GHz join window_code_generations.csv; the code tags join code_generations.csv.

| column | unit | description |
|---|---|---|
| `block` | -- | execution block |
| `nu_lo_GHz` | GHz | lower window edge |
| `nu_hi_GHz` | GHz | upper window edge |
| `search_class` | -- | A or B |
| `archived_extractor` | -- | generation that made the archived product |
| `extractor` | -- | extractor run here |
| `search` | -- | search run here |
| `reproduction` | -- | yes where the extractor run is the archived product's own |
| `T_archived` | -- | statistic of the archived product |
| `T_rerun` | -- | statistic of this run |
| `dT` | -- | T_rerun minus T_archived |
| `rms_ratio` | -- | noise of this run over the archived noise |

## `statistics/continuum_check.csv`

9 rows, 17 columns.

The continuum at the star read from the stored spectra against published millimetre flux densities of the same stars: the data of the article's continuum table.

in_median = 1 for every star of the table (the count and the median run over them); 0 for a star listed only to say why it cannot be compared. Different frequencies are brought together with S ~ nu^2 (nu2_scale). Our errors are inflated by the scatter the estimator shows at the stored control positions.

**Joins.** star joins catalogues/stellar_sample.csv; blocks names execution blocks of catalogues/window_code_generations.csv

| column | unit | description |
|---|---|---|
| `star` | -- | star |
| `set` | -- | main for the main sample, bright for the bright-star data |
| `blocks` | -- | the execution blocks read, separated by semicolons |
| `calibration` | -- | delivered, recalibrated, mixed, or not catalogued |
| `ours_mJy` | mJy | our continuum at the star |
| `ours_err_mJy` | mJy | its 1 sigma error |
| `ours_GHz` | GHz | its frequency; empty where the published value is from the same blocks |
| `published_mJy` | mJy | the published value |
| `published_err_mJy` | mJy | its 1 sigma error |
| `published_GHz` | GHz | its frequency |
| `nu2_scale` | -- | factor that brings ours to the published frequency |
| `ratio` | -- | ours (at the published frequency) over published |
| `ratio_err` | -- | its 1 sigma error |
| `in_median` | -- | 1 if the star is in the table, the count and the median |
| `reference` | -- | the publication |
| `what` | -- | what the published value is |
| `note` | -- | the data compared |

## `statistics/alpha_cen_self_calibration.csv`

4 rows, 8 columns.

alpha Cen A and B in their Band 6 block (A002_X973763_X9c, the block of Liseau et al. 2016), imaged from the visibilities the search used, as delivered and after one round of phase-only self-calibration.

**Joins.** none

| column | unit | description |
|---|---|---|
| `image` | -- | which image |
| `peak_alpha_Cen_A_mJy` | mJy | peak at alpha Cen A |
| `peak_alpha_Cen_B_mJy` | mJy | peak at alpha Cen B |
| `rms_mJy` | mJy | image noise |
| `antenna_phase_rms_deg` | deg | r.m.s. of the antenna phase corrections |
| `n_solutions` | -- | antenna solutions |
| `over_published_A` | -- | peak at A over the published 13.58 mJy |
| `over_published_B` | -- | peak at B over the published 6.19 mJy |

## `figures/figure_sources.csv`

20 rows, 5 columns.

One row per figure panel of the article: what it plots and which deposited columns it is plotted from.

Figures are named by what they show. A figure number is a property of the typeset article and would not survive a change of layout, so it is not used as an identifier here.

A panel whose data is not in any other deposited table has its series in figure_data.csv, and this table points there as well.

**Joins.** the file column names files in this archive and the columns column names their columns.

| column | unit | description |
|---|---|---|
| `figure` | -- | the figure, named by what it shows |
| `panel` | -- | panel within it, empty where there is one |
| `shows` | -- | what is plotted |
| `file` | -- | the deposited files the panel is drawn from, separated by semicolons |
| `columns` | -- | the columns within them, separated by semicolons |

## `statistics/coarse_windows_at_star.csv`

1201 rows, 22 columns.

One row per coarse window of the main sample read at the star, and per window of the bright stars: the groups the survey's search finds there at or above the trigger, and the largest statistic at the star. An upper limit needs the window to hold no unattributed group at T >= 6 at the star; a window that fails gives no limit.

The controls columns give the fraction of the window's control positions that reach the trigger and T >= 6; a window in which nearly every control crosses holds a feature of the whole field, not of the star.

**Joins.** window_key joins sensitivity/window_upper_limits.csv where the window is a fine-channel one; eb joins catalogues/execution_blocks.csv.

| column | unit | description |
|---|---|---|
| `data_set` | -- | main sample (coarse windows) or bright stars (fine and coarse windows) |
| `window_key` | -- | star | block | lower edge of the window (GHz) |
| `system` | -- | system |
| `star` | -- | star read |
| `eb` | -- | ALMA execution block identifier |
| `nu_lo_GHz` | GHz | lower edge of the window |
| `nu_hi_GHz` | GHz | upper edge of the window |
| `chan_width_Hz` | Hz | channel width |
| `n_avg` | -- | channels averaged online |
| `array` | -- | 7m or 12m |
| `window_use` | -- | how the window was read at the star: as published or re-extracted |
| `search_class` | -- | A (fine channels, carrier search) or B (coarse channels) |
| `n_groups_trigger` | -- | groups at or above the trigger at the star, attributed or not |
| `n_unattributed` | -- | of them unattributed |
| `n_attributed` | -- | of them attributed to a masked line |
| `T_max_unattributed` | -- | largest unattributed group statistic (empty if none) |
| `T_max_attributed` | -- | largest attributed group statistic (empty if none) |
| `T_max_unmasked` | -- | largest statistic at the star outside the line mask |
| `unmasked_fraction` | -- | fraction of the window outside the line mask |
| `control_fraction_trigger` | -- | fraction of the control positions reaching the trigger |
| `control_fraction_T6` | -- | fraction of the control positions reaching T >= 6 |
| `n_controls` | -- | control positions read |

## `sensitivity/best_window_calibration.csv`

60 rows, 15 columns.

One row per system with an upper limit: how the best window was calibrated. decorrelation_basis says whether the signal lost to atmospheric phase noise was measured in the block or estimated; calibration whether the block keeps the calibration ALMA delivered or was recalibrated with the final flags (none was self-calibrated). A limit whose decorrelation is estimated assumes that the atmosphere was as coherent as estimated.

adverse_decorrelation_factor is the factor the adverse end of the decorrelation range applies to this window.

**Joins.** window_key joins sensitivity/window_upper_limits.csv; system joins sensitivity/system_upper_limits.csv.

| column | unit | description |
|---|---|---|
| `system` | -- | system |
| `position_conditional` | -- | 1 if the limit holds only at the adopted position |
| `window_key` | -- | the best window |
| `eb` | -- | ALMA execution block identifier |
| `band` | -- | ALMA band |
| `nu_GHz` | GHz | window centre |
| `array` | -- | 7m or 12m |
| `window_use` | -- | as published or re-extracted at the star |
| `decorrelation_basis` | -- | measured or estimated |
| `eta_decor` | -- | amplitude kept after decorrelation |
| `calibration` | -- | delivered or recalibrated |
| `product` | -- | the stored product the window was read from |
| `early_cycle_factor` | -- | the early-cycle position factor where it applies (empty otherwise) |
| `upper_limit_W` | W | the window's upper limit |
| `adverse_decorrelation_factor` | -- | factor applied at the adverse end of the decorrelation range |

## `statistics/cell_rule_windows.csv`

399 rows, 17 columns.

One row per Class A window whose star and control spectra were kept in full: what the other two counting rules of the article's table of comparisons with chance count there. The any-cell rule counts a window when any of its cells above the trigger is unattributed; the every-cell rule counts every such cell; the weaker cells are the cells other than a window's largest. The same merging rule, line mask and atmospheric screen are applied at the star and at the control positions.

code/cell_rules.py reads this file with the four chance_resampling readings and spectral_windows.csv and rebuilds those rows, the joint correction over the eight rule, field and mask combinations, and the same readings for the windows of each array alone.

**Joins.** (target_id, eb, nu_lo_GHz, nu_hi_GHz) joins chance_resampling_windows.csv and spectral_windows.csv

| column | unit | description |
|---|---|---|
| `target_id` | -- | identifier the window was extracted under |
| `eb` | -- | ALMA execution block identifier |
| `nu_lo_GHz` | GHz | lower edge of the window |
| `nu_hi_GHz` | GHz | upper edge of the window |
| `array` | -- | 12m or 7m: the array that observed the block |
| `n_ctrl_retained` | -- | control positions whose full spectra were kept (spaced evenly through the seeded list) |
| `ctrl_exceedances` | -- | of them, positions whose largest cell reaches the trigger |
| `ctrl_weaker_cells_with_SO` | -- | unattributed, unscreened cells above the trigger other than the largest, summed over those control positions, with SO in the line mask (the adopted mask) |
| `ctrl_window_extra_with_SO` | -- | control positions whose largest cell is attributed or screened but which hold a counted weaker cell, with SO in the line mask (the adopted mask) |
| `star_largest_counted_with_SO` | -- | 1 where the star's largest cell reaches the trigger and is counted (unattributed, unscreened, in a window of the comparison), with SO in the line mask (the adopted mask) |
| `star_weaker_cells_with_SO` | -- | counted cells at the star other than the largest, with SO in the line mask (the adopted mask) |
| `star_window_extra_with_SO` | -- | 1 where the star's largest cell is not counted but a weaker cell is, with SO in the line mask (the adopted mask) |
| `ctrl_weaker_cells_without_SO` | -- | unattributed, unscreened cells above the trigger other than the largest, summed over those control positions, with SO left out of the mask |
| `ctrl_window_extra_without_SO` | -- | control positions whose largest cell is attributed or screened but which hold a counted weaker cell, with SO left out of the mask |
| `star_largest_counted_without_SO` | -- | 1 where the star's largest cell reaches the trigger and is counted (unattributed, unscreened, in a window of the comparison), with SO left out of the mask |
| `star_weaker_cells_without_SO` | -- | counted cells at the star other than the largest, with SO left out of the mask |
| `star_window_extra_without_SO` | -- | 1 where the star's largest cell is not counted but a weaker cell is, with SO left out of the mask |

## `statistics/article_values.csv`

328 rows, 5 columns.

The statistical and calibration summaries the article prints, with the deposited program that rebuilds each one from this archive and the quantity name that program prints. code/reproduce.py runs the programs and compares.

The tolerance is the article's own precision: a rebuilt quantity agrees when, written to the digits the article prints, it is the article's value. With the deposited seeds and the NumPy release the parameters files name, the Monte Carlo quantities are the same draws as the computation reported and agree exactly; with another seed they agree within the Monte Carlo error the programs print beside them.

**Joins.** program names a file of code/; reading is the field reading of the chance comparison and empty for the other programs

| column | unit | description |
|---|---|---|
| `program` | -- | the deposited program that rebuilds the quantity |
| `reading` | -- | for comparison_at_star.py the reading (counting rule, field and mask; array; stellar rate; weaker cells; line windows conditioned; widened repeat test); empty for the other programs |
| `quantity` | -- | the quantity, named as the program prints it |
| `article_value` | -- | the value the article's build computes, as it prints it; a power of ten written as 1.8e15 |
| `in_text` | -- | 1 where the value is printed in the article text, 0 where it is computed with it but appears only here |

## `catalogues/window_sign_response.csv`

1663 rows, 20 columns.

Where each window's spectrum was read, and how the window is used.

The phase rotation to the star must use the sign convention of ALMA's visibilities; the spectra were first read with the opposite sign, which samples the point reflected through the phase centre. For every window this table gives the response of the dirty beam at the star when that point is read, and the use of the window: read at the star as stored (response at least 0.9), re-read at the star with the corrected programs of code/pipeline_signfix/, or left out of every limit, count and comparison (any other window read away from the star). Windows of a star at its phase centre are unaffected.

**Joins.** eb with nu_lo_GHz joins catalogues/spectral_windows.csv (together with star: the window key); system joins sensitivity/system_limits_at_star.csv

| column | unit | description |
|---|---|---|
| `star` | -- | the star the window was searched toward |
| `system` | -- | its stellar system |
| `eb` | -- | ALMA execution block |
| `nu_lo_GHz` | GHz | lower edge of the window |
| `nu_hi_GHz` | GHz | upper edge of the window |
| `search_class` | -- | A for a fine-channel (carrier-search) window, B for a coarse one |
| `array` | -- | 12m or 7m |
| `pb_offset_arcsec` | arcsec | offset of the star from the phase centre used for the stored spectrum |
| `response_at_star` | -- | response of the dirty beam at the star when the reflected point is read (1 at the star itself) |
| `response_basis` | -- | how the response was computed: the block's own baselines from the archive's tables, or a Gaussian beam for small offsets; "refined" where the star's apparent position at the block's epoch was used |
| `response_first_estimate` | -- | the response before the star's apparent position was refined |
| `window_use` | -- | as published = read at the star as stored; re-extracted = re-read at the star; excluded (response < 0.5) or excluded (not re-extracted) = left out |
| `window_use_meaning` | -- | the same in words |
| `included` | -- | 1 where the window enters the limits (the first two uses), 0 where it is left out |
| `re_read` | -- | 1 where the window was re-read at the star |
| `T_star_at_star` | -- | largest statistic at the star in a re-read window |
| `noise_ratio` | -- | noise of the re-read spectrum over the stored one, at least 1 |
| `eirp_p90_stored_W` | W | the 90 per cent recovery power of the stored spectrum |
| `eirp_p90_W` | W | the 90 per cent recovery power used: stored, times the noise ratio where re-read; empty where left out |
| `crossings_at_star` | -- | 1 where the window's own crossings count as the star's |

## `candidates/crossings_at_star.csv`

76 rows, 7 columns.

Every crossing of the main sample with the use of its window: a crossing counts at the star only where the window's spectrum was read at the star.

The crossings of windows read at the star as stored keep their statistics; a re-read window's crossings are those of the re-read spectrum; the crossings of windows that are left out are not the star's.

**Joins.** (eb, nu_topo_GHz) joins candidates/threshold_crossings.csv for the stored crossings

| column | unit | description |
|---|---|---|
| `star` | -- | the star |
| `eb` | -- | ALMA execution block |
| `nu_topo_GHz` | GHz | sky frequency of the crossing |
| `T_star` | -- | its statistic at the point read |
| `attributed` | -- | 1 where the line mask attributes it to a catalogued transition |
| `window_use` | -- | the use of its window (catalogues/window_sign_response.csv) |
| `at_star` | -- | 1 where the crossing counts at the star |

## `sensitivity/window_upper_limits.csv`

405 rows, 41 columns.

The upper limit of every fine-channel window of the systems searched at the star, each calibrated by its own injections.

Continuous drifting carriers were added to the window's stored dynamic spectrum at the star (its own noise, time sampling and channel response), the survey's search, grouping and line mask were run, and a carrier counts as recovered when an unattributed group with T of at least 6 holds a channel within two of its start (sensitivity/injection_records.csv, one row per carrier).  The recovery curve A Phi((ln f - mu)/s), f the carrier power over the window's trigger power, is fitted by maximum likelihood; m90 is its 90 per cent multiple and the limit is E_unit x m90 x c_vis (sensitivity/injection_parameters.csv).  The local curve (local_*) is the same in units of the trigger power of the channel the carrier starts in; with sensitivity/window_channels.csv it gives the frequency-dependent recovery used for the prevalence bound.  code/upper_limits.py refits every curve from the records and rebuilds the limits and the bound.

**Joins.** window_key joins sensitivity/injection_records.csv (via window_row), sensitivity/window_channels.csv and sensitivity/system_upper_limits.csv; (eb, nu_lo_GHz, star) join catalogues/window_sign_response.csv

| column | unit | description |
|---|---|---|
| `window_key` | -- | system | block | lower edge |
| `window_row` | -- | row index of the window in the injection campaign |
| `star` | -- | the star |
| `system` | -- | its stellar system |
| `eb` | -- | ALMA execution block |
| `nu_lo_GHz` | GHz | lower edge |
| `nu_hi_GHz` | GHz | upper edge |
| `array` | -- | 12m or 7m |
| `band` | -- | ALMA band |
| `chan_width_Hz` | Hz | channel width |
| `online_average` | -- | channels averaged on line (N) |
| `dist_pc` | pc | distance |
| `window_use` | -- | how the window is used (catalogues/window_sign_response.csv) |
| `used` | -- | 1 where the window gives a limit (read at the star, outside the line mask somewhere) |
| `position_conditional` | -- | 1 where the system's position is uncertain (left out of the summaries) |
| `best_window` | -- | 1 for the window that sets its system's limit |
| `n_injected` | -- | carriers injected |
| `seed` | -- | random seed of the window's injections |
| `masked_fraction` | -- | fraction of the window's channels inside the line mask |
| `early_cycle_response` | -- | for a window of a block observed before 2015 October whose recorded frame could not be checked: the response a star would keep a full parallax from the point read; the unit power and the limits of the row are already divided by it (empty otherwise) |
| `e_unit_W` | W | EIRP of a carrier at the window's trigger power (distance, beam, parallax, smearing and decorrelation terms applied) |
| `curve_A` | -- | ceiling of the recovery curve |
| `curve_mu` | -- | its location (ln f) |
| `curve_s` | -- | its width (ln f) |
| `m90` | -- | 90 per cent multiple of the trigger power |
| `m90_lo` | -- | 5 per cent point of m90 from resampling the injections |
| `m90_hi` | -- | 95 per cent point |
| `local_A` | -- | ceiling of the local-unit curve |
| `local_mu` | -- | its location |
| `local_s` | -- | its width |
| `eta_decor` | -- | decorrelation factor applied (amplitude kept) |
| `decor_basis` | -- | measured in the block or imputed from blocks of matched baselines |
| `upper_limit_W` | W | upper limit: E_unit x m90 x c_vis |
| `upper_limit_lo_W` | W | with m90_lo |
| `upper_limit_hi_W` | W | with m90_hi |
| `upper_limit_no_decor_W` | W | without the decorrelation factor |
| `recovered_interior` | -- | recovered fraction above m90 of carriers starting away from edges and mask |
| `recovered_near_edge` | -- | the same for tracks that leave the window during the block |
| `recovered_near_mask` | -- | the same for carriers starting within three channels of the mask |
| `fraction_near_edge` | -- | share of the draws whose track leaves the window |
| `fraction_near_mask` | -- | share of the draws starting within three channels of the mask |

## `sensitivity/system_upper_limits.csv`

60 rows, 17 columns.

Each system's upper limit: the smallest over its windows that give a limit (sensitivity/window_upper_limits.csv).

The summaries the article prints (median, numbers at or below 1e15 and 1e16 W) are over the systems whose position is secure (position_conditional 0).

**Joins.** best_window_key joins sensitivity/window_upper_limits.csv

| column | unit | description |
|---|---|---|
| `system` | -- | stellar system |
| `position_conditional` | -- | 1: left out of the summaries |
| `n_windows` | -- | windows that give a limit |
| `best_window_key` | -- | the window that sets the limit |
| `eb` | -- | its block |
| `nu_lo_GHz` | GHz | its lower edge |
| `nu_hi_GHz` | GHz | its upper edge |
| `array` | -- | 12m or 7m |
| `window_use` | -- | as published or re-extracted |
| `chan_width_Hz` | Hz | channel width |
| `dist_pc` | pc | distance |
| `upper_limit_W` | W | upper limit |
| `upper_limit_lo_W` | W | 5 per cent point from resampling |
| `upper_limit_hi_W` | W | 95 per cent point |
| `upper_limit_no_decor_W` | W | without the decorrelation factor |
| `m90` | -- | 90 per cent multiple of the trigger power in that window |
| `best_window_reranked` | -- | 1 where the window differs from the one deepest at the trigger |

## `sensitivity/injection_records.csv`

757500 rows, 14 columns.

Every injected carrier of the per-window calibration and whether it was recovered.

A carrier is a continuous tone with a constant drift, added to the stored dynamic spectrum at the star before the per-integration baseline, at a start frequency uniform over the window's channels outside the line mask and a drift uniform over the searched range; recovered (rec6) means an unattributed group with T of at least 6 holds a channel within two of the start.

**Joins.** window_row joins sensitivity/window_upper_limits.csv

| column | unit | description |
|---|---|---|
| `window_row` | -- | the window |
| `seed` | -- | random seed of the window's draws |
| `profile` | -- | own = the window's own channel response |
| `f_over_ptrig` | -- | carrier power over the window's trigger power |
| `start_chan` | -- | start channel (fractional: sub-channel phase) |
| `drift_Hz_s` | Hz/s | drift rate |
| `rec6` | -- | 1 if recovered at T >= 6 |
| `loc_T` | -- | largest statistic within two channels of the start |
| `group_T` | -- | statistic of the group holding the carrier |
| `group_attributed` | -- | 1 if that group is attributed by the line mask |
| `becomes_crossing` | -- | 1 if the group is the window's largest above the trigger |
| `ploc_over_ptrig` | -- | trigger power of the start channel over the window's |
| `edge_chan` | -- | channels between the track and the nearer window edge |
| `mask_dist_chan` | -- | channels from the start to the nearest masked channel |

## `sensitivity/window_channels.csv`

1168358 rows, 5 columns.

The channels of every calibrated window in the star's frame, with the line mask and the local trigger power.

ploc_rel is the trigger power of the channel (5 over the root of its summed inverse noise variance) relative to the window's; a carrier starting there needs that much more power.

**Joins.** window_key joins sensitivity/window_upper_limits.csv

| column | unit | description |
|---|---|---|
| `window_key` | -- | the window |
| `channel` | -- | channel index |
| `nu_star_GHz` | GHz | channel frequency in the star's frame |
| `masked` | -- | 1 inside the line mask |
| `ploc_rel` | -- | local trigger power over the window's |

## `sensitivity/injection_mask_intervals.csv`

49 rows, 2 columns.

The line mask in the star's frame as the injections and the prevalence bound apply it.

**Joins.** frequencies compare with nu_star_GHz of sensitivity/window_channels.csv

| column | unit | description |
|---|---|---|
| `lo_GHz` | GHz | lower edge of a masked interval |
| `hi_GHz` | GHz | upper edge |

## `sensitivity/injection_parameters.csv`

14 rows, 3 columns.

The settings of the per-window injection calibration and of the prevalence bound.

**Joins.** read by code/upper_limits.py

| column | unit | description |
|---|---|---|
| `parameter` | -- | name |
| `value` | -- | value |
| `meaning` | -- | what it is |

## `statistics/prevalence_curve.csv`

101 rows, 6 columns.

The 95 per cent upper limit on the fraction of systems hosting a continuous carrier aimed at us, against its EIRP, at a frequency uniform over each system's searched band outside the line mask.

**Joins.** rebuilt by code/upper_limits.py

| column | unit | description |
|---|---|---|
| `E_W` | W | EIRP |
| `sum_c` | -- | summed per-system recovery probability |
| `f95` | -- | the bound |
| `f95_no_decor` | -- | without the decorrelation factor |
| `f95_decor_high` | -- | every power at the high end of the decorrelation range of the error budget |
| `f95_decor_low` | -- | at the low end |

## `statistics/at_star_resampling_windows.csv`

2025 rows, 13 columns.

The table of the same name with chance_resampling in place of at_star_resampling, restricted to the windows whose spectrum was read at the star as stored or re-read there (catalogues/window_sign_response.csv), at the star and at the control positions alike: blocks and windows renumbered in their original order, the attributed-share counts rebuilt from the kept windows.

Field readings: whole_beam (adopted), whole_beam_without_SO, narrow_field, narrow_field_without_SO, and whole_beam_lines_conditioned, the adopted reading in which each window whose largest cell at the star is a molecular line has, as its control trigger count, the control maxima that reach the line's statistic (a noise maximum must beat the line). code/comparison_at_star.py runs chance_expectation.py on each.

**Joins.** (target_id, eb, nu_lo_GHz, nu_hi_GHz) joins control_field_statistics.csv and spectral_windows.csv; field_reading selects one of the four readings

| column | unit | description |
|---|---|---|
| `field_reading` | -- | whole_beam (the adopted reading), narrow_field (the nearest field), or the same two read with SO left out of the line mask (whole_beam_without_SO, narrow_field_without_SO), which code/cell_rules.py reads |
| `block_order` | -- | position of the execution block in the resampled list |
| `window_order` | -- | position of the window inside its block |
| `eb` | -- | ALMA execution block identifier |
| `target_id` | -- | identifier the window was extracted under |
| `nu_lo_GHz` | GHz | lower edge of the window |
| `nu_hi_GHz` | GHz | upper edge of the window |
| `n_ctrl` | -- | control positions of the window |
| `n_ctrl_trig` | -- | of them, reaching the trigger; the window rate is n_ctrl_trig / n_ctrl |
| `attribution` | -- | measured: the attributed share is the window's own share of recorded control exceedances landing in the mask, drawn towards the pooled share (a_share_estimator); grid: the share of the window channel grid the mask covers |
| `grid_mask_share` | -- | share of the window channel grid inside the mask, star rest frame, full precision |
| `n_exc_recorded` | -- | control exceedances of this window whose landing channel is recorded; empty where none is |
| `n_exc_in_mask` | -- | of them, inside the mask; empty on the same rows |

## `statistics/at_star_resampling_blocks.csv`

660 rows, 5 columns.

The table of the same name with chance_resampling in place of at_star_resampling, restricted to the windows whose spectrum was read at the star as stored or re-read there (catalogues/window_sign_response.csv), at the star and at the control positions alike: blocks and windows renumbered in their original order, the attributed-share counts rebuilt from the kept windows.

Field readings: whole_beam (adopted), whole_beam_without_SO, narrow_field, narrow_field_without_SO, and whole_beam_lines_conditioned, the adopted reading in which each window whose largest cell at the star is a molecular line has, as its control trigger count, the control maxima that reach the line's statistic (a noise maximum must beat the line). code/comparison_at_star.py runs chance_expectation.py on each.

**Joins.** eb joins execution_blocks.csv; field_reading as in chance_resampling_windows.csv

| column | unit | description |
|---|---|---|
| `field_reading` | -- | one of the four readings of chance_resampling_windows.csv |
| `attr_order` | -- | position of the block in the resampled list |
| `eb` | -- | ALMA execution block identifier |
| `n_exc_in_mask` | -- | recorded control exceedances of the block inside the mask |
| `n_exc_recorded` | -- | recorded control exceedances of the block |

## `statistics/at_star_resampling_parameters.csv`

115 rows, 3 columns.

The table of the same name with chance_resampling in place of at_star_resampling, restricted to the windows whose spectrum was read at the star as stored or re-read there (catalogues/window_sign_response.csv), at the star and at the control positions alike: blocks and windows renumbered in their original order, the attributed-share counts rebuilt from the kept windows.

Field readings: whole_beam (adopted), whole_beam_without_SO, narrow_field, narrow_field_without_SO, and whole_beam_lines_conditioned, the adopted reading in which each window whose largest cell at the star is a molecular line has, as its control trigger count, the control maxima that reach the line's statistic (a noise maximum must beat the line). code/comparison_at_star.py runs chance_expectation.py on each.

**Joins.** field_reading as in chance_resampling_windows.csv

| column | unit | description |
|---|---|---|
| `field_reading` | -- | one of the four readings of chance_resampling_windows.csv |
| `parameter` | -- | parameter name, described above |
| `value` | -- | its value |

## `statistics/at_star_cell_rule_windows.csv`

399 rows, 15 columns.

statistics/cell_rule_windows.csv for the windows whose spectrum was read at the star (one row per window whose star and control spectra were kept in full). A re-read window counts no crossing at the star (its re-read spectrum holds no unattributed crossing).

code/comparison_at_star.py takes the any-cell and every-cell readings, and the 7 m and 12 m split, from it.

**Joins.** window_key joins at_star_stellar_rate_windows.csv; eb joins catalogues/spectral_windows.csv

| column | unit | description |
|---|---|---|
| `window_key` | -- | name of the window's stored spectrum: star, band, execution block and spectral window |
| `eb` | -- | ALMA execution block |
| `array` | -- | 12m or 7m |
| `re_read` | -- | 1 where the window was re-read at the star |
| `ctrl_exceedances` | -- | of them, positions whose largest cell reaches the trigger |
| `ctrl_weaker_cells_with_SO` | -- | unattributed, unscreened cells above the trigger other than the largest, summed over those control positions, with SO in the line mask (the adopted mask) |
| `ctrl_window_extra_with_SO` | -- | control positions whose largest cell is attributed or screened but which hold a counted weaker cell, with SO in the line mask (the adopted mask) |
| `star_largest_counted_with_SO` | -- | 1 where the star's largest cell reaches the trigger and is counted (unattributed, unscreened, in a window of the comparison), with SO in the line mask (the adopted mask) |
| `star_weaker_cells_with_SO` | -- | counted cells at the star other than the largest, with SO in the line mask (the adopted mask) |
| `star_window_extra_with_SO` | -- | 1 where the star's largest cell is not counted but a weaker cell is, with SO in the line mask (the adopted mask) |
| `ctrl_weaker_cells_without_SO` | -- | unattributed, unscreened cells above the trigger other than the largest, summed over those control positions, with SO left out of the mask |
| `ctrl_window_extra_without_SO` | -- | control positions whose largest cell is attributed or screened but which hold a counted weaker cell, with SO left out of the mask |
| `star_largest_counted_without_SO` | -- | 1 where the star's largest cell reaches the trigger and is counted (unattributed, unscreened, in a window of the comparison), with SO left out of the mask |
| `star_weaker_cells_without_SO` | -- | counted cells at the star other than the largest, with SO left out of the mask |
| `star_window_extra_without_SO` | -- | 1 where the star's largest cell is not counted but a weaker cell is, with SO left out of the mask |

## `statistics/at_star_block_arrays.csv`

255 rows, 2 columns.

The array of every execution block of the adopted reading on the windows read at the star, in the block order of statistics/at_star_resampling_windows.csv.

**Joins.** block_order joins at_star_resampling_windows.csv (field_reading whole_beam)

| column | unit | description |
|---|---|---|
| `block_order` | -- | block number in the resampling |
| `array` | -- | 12m or 7m |

## `statistics/at_star_stellar_rate_windows.csv`

280 rows, 6 columns.

Near-trigger events (4 <= T < 5, outside the line mask) at the star and at the control positions, per window read at the star as stored (a re-read window is left out: the stored ladder is not the star's).

code/comparison_at_star.py forms the star-to-control ratio (events per star window over events per control position), over all windows and per array, with a 95 per cent interval from resampling execution blocks, and scales each block's expectation by its array's ratio.

**Joins.** window_key joins at_star_cell_rule_windows.csv

| column | unit | description |
|---|---|---|
| `window_key` | -- | name of the window's stored spectrum: star, band, execution block and spectral window |
| `eb` | -- | ALMA execution block |
| `array` | -- | 12m or 7m |
| `star_events` | -- | events with 4 <= T < 5 at the star |
| `ctrl_events` | -- | events with 4 <= T < 5 summed over the control positions |
| `n_ctrl` | -- | control positions |

## `statistics/at_star_repeat_windows.csv`

79 rows, 6 columns.

The widened repeat test on the windows read at the star: for every unattributed crossing in a window read at the star as stored, the windows of the same system in other sessions that cover its frequency and were read at the star (stored or re-read), each counted once.

code/comparison_at_star.py counts those reaching the trigger against the sum of their control trigger rates (exact Poisson-binomial tail).

**Joins.** eb with nu_lo_GHz joins catalogues/window_sign_response.csv

| column | unit | description |
|---|---|---|
| `eb` | -- | ALMA execution block |
| `star` | -- | the star, as the archive names it |
| `nu_lo_GHz` | GHz | lower edge of the window |
| `nu_hi_GHz` | GHz | upper edge of the window |
| `T_read` | -- | largest statistic of the window at the star |
| `p_trig_ctrl` | -- | share of the window's control positions whose largest cell reaches the trigger; empty where the window has no control record |

## `statistics/at_star_weaker_star_windows.csv`

59 rows, 7 columns.

The star windows of the adopted reading that hold a crossing at the star: the kind of their largest cell and their weaker cells (cells above the trigger other than the largest).

code/comparison_at_star.py draws realised null counts of weaker cells for them.

**Joins.** (block_order, window_order) joins at_star_resampling_windows.csv (field_reading whole_beam)

| column | unit | description |
|---|---|---|
| `window_key` | -- | name of the window's stored spectrum: star, band, execution block and spectral window |
| `block_order` | -- | block number in the resampling |
| `window_order` | -- | window number within it |
| `largest_cell` | -- | U where the largest cell is an unattributed crossing, L where it is a molecular line or screened |
| `n_weaker` | -- | weaker cells at the star |
| `array` | -- | 12m or 7m |
| `n_chan` | -- | channels in the window |

## `statistics/at_star_weaker_control_windows.csv`

399 rows, 5 columns.

For every window of the adopted reading with control positions kept in full: the number of weaker cells at each control position whose largest cell reaches the trigger.

**Joins.** (block_order, window_order) joins at_star_resampling_windows.csv (field_reading whole_beam)

| column | unit | description |
|---|---|---|
| `window_key` | -- | name of the window's stored spectrum: star, band, execution block and spectral window |
| `block_order` | -- | block number in the resampling |
| `window_order` | -- | window number within it |
| `array` | -- | 12m or 7m |
| `weaker_cells` | -- | weaker cells per control exceedance, separated by spaces; empty where none reaches the trigger |

## `statistics/at_star_level_trigger_counts.csv`

1620 rows, 4 columns.

For every window of the adopted reading on the windows read at the star, and each trigger level T: the number of its control maxima reaching T (at T = 5, the n_ctrl_trig of statistics/at_star_resampling_windows.csv).

code/comparison_at_star.py runs the adopted resampling with these counts in place of those at the trigger.

**Joins.** (block_order, window_order) joins at_star_resampling_windows.csv (field_reading whole_beam)

| column | unit | description |
|---|---|---|
| `level` | -- | the level T |
| `block_order` | -- | block number in the resampling |
| `window_order` | -- | window number within it |
| `n_ctrl_trig` | -- | control maxima reaching T |

## `statistics/at_star_level_windows.csv`

1596 rows, 10 columns.

For every window of the adopted reading whose star and control spectra were kept in full, and each trigger level T: the cells reaching T at the star and at the control positions, with the same merging rule, line mask and atmospheric screen as at the trigger.

code/comparison_at_star.py takes the every-cell and weaker-cell readings at each level from it.

**Joins.** (block_order, window_order) joins at_star_resampling_windows.csv (field_reading whole_beam)

| column | unit | description |
|---|---|---|
| `level` | -- | the level T |
| `window_key` | -- | name of the window's stored spectrum: star, band, execution block and spectral window |
| `block_order` | -- | block number in the resampling |
| `window_order` | -- | window number within it |
| `array` | -- | 12m or 7m |
| `n_chan` | -- | channels in the window |
| `largest_cell` | -- | U where the star's largest cell reaches T and is unattributed, L where it reaches T and is a molecular line or screened, empty where it stays below T |
| `star_largest_counted` | -- | 1 where the star's largest cell reaches T and is counted |
| `star_weaker_cells` | -- | counted cells reaching T at the star other than the largest |
| `ctrl_weaker_cells` | -- | for each control position whose largest cell reaches T, its counted weaker cells, separated by spaces |

## `statistics/repeat_drift_intervals.csv`

21 rows, 16 columns.

For every unattributed crossing of the repeat test: the drift the search attained at the discovery group, the 90 per cent interval on it from the profile of the search statistic against drift (T_max^2 - T(d)^2 <= 2.706), the statistic at zero drift, and whether zero drift lies inside the interval.  Where it does not, the stationary bound of the repeat test does not test the persistence of the signal found.

**Joins.** cid joins candidates/ (the repeat-test crossings)

| column | unit | description |
|---|---|---|
| `cid` | -- | crossing identifier of the repeat test |
| `star` | -- | star |
| `eb` | -- | discovery block |
| `f_GHz` | GHz | discovery frequency (telescope frame) |
| `drift_disc_Hz_s` | Hz/s | drift at the discovery group |
| `T_disc` | -- | statistic at the discovery |
| `T_max_profile` | -- | the same from the re-run search (gate) |
| `T_zero` | -- | statistic at zero drift |
| `ci90_lo` | Hz/s | 90 per cent interval, low end |
| `ci90_hi` | Hz/s | 90 per cent interval, high end |
| `zero_inside_ci90` | -- | True where zero drift is inside the interval |
| `deep` | -- | True where the repeat meets the injection depth criterion |
| `f_trig` | -- | repeat bound on a stationary emitter / amplitude that would just have triggered the discovery |
| `chanw_Hz` | Hz | channel width |
| `duration_s` | s | discovery block duration |
| `drift_step` | Hz/s | step of the drift grid |

## `statistics/at_star_level_shares.csv`

1596 rows, 6 columns.

For every measured window of the adopted reading on the windows read at the star, and each trigger level T: the recorded control exceedances (largest cell of a retained control spectrum reaching T) and how many of them lie inside the line mask (at T = 5, n_exc_recorded and n_exc_in_mask of statistics/at_star_resampling_windows.csv).

code/comparison_at_star.py re-evaluates the attributed share, its per-block counts and its prior strength at each level from them.

**Joins.** (block_order, window_order) joins at_star_resampling_windows.csv (field_reading whole_beam)

| column | unit | description |
|---|---|---|
| `level` | -- | the level T |
| `block_order` | -- | block number in the resampling |
| `window_order` | -- | window number within it |
| `eb` | -- | execution block (joins at_star_resampling_blocks.csv) |
| `n_exc_recorded` | -- | recorded control exceedances at T |
| `n_exc_in_mask` | -- | of them inside the line mask |

## `statistics/at_star_level_telluric.csv`

4 rows, 2 columns.

For each trigger level T: the recorded control exceedances outside the line mask that the atmospheric screen removes (at T = 5, n_exc_telluric_only of statistics/at_star_resampling_parameters.csv).

**Joins.** one row per level

| column | unit | description |
|---|---|---|
| `level` | -- | the level T |
| `n_exc_telluric_only` | -- | telluric-only exceedances at T |

## `statistics/at_star_second_group.csv`

3 rows, 5 columns.

The windows whose largest cell at the star is an unattributed crossing (read at the star) that hold a second unattributed group above the trigger, against the control exceedances of the same windows' blocks that do.

code/comparison_at_star.py gives the expected number at the control share and the one-sided Fisher exact P.

**Joins.** none

| column | unit | description |
|---|---|---|
| `array` | -- | all, 7m or 12m |
| `star_windows` | -- | windows with an unattributed crossing at the star |
| `star_with_second` | -- | of them, with a second unattributed group |
| `ctrl_exceedances` | -- | control positions whose largest cell reaches the trigger |
| `ctrl_with_second` | -- | of them, with a second unattributed group |

## `candidates/line_repeat_readings.csv`

15 rows, 13 columns.

The repeat test applied to the crossings attributed to a molecular line, which a repeat should find again: the separated sessions read at the line's stellar-frame frequency, held fixed (that of the discovery track's first integration; and, beside it, that of its mid-time), combined over the sessions. Repeat products with the archived visibility-weight fault and repeat blocks that do not respond at the star are left out, as for the unattributed crossings.

T_pers is what an emitter at the measured discovery peak would give there; a line found again reads T_rep at or above the trigger. candidates/line_repeat_blocks.csv gives every repeat window read.

**Joins.** (eb, nu_topo_GHz) joins candidates/threshold_crossings.csv; line_id joins line_repeat_blocks.csv

| column | unit | description |
|---|---|---|
| `line_id` | -- | label of the line crossing |
| `star` | -- | the star, as the archive names it |
| `eb` | -- | discovery execution block |
| `nu_topo_GHz` | GHz | observatory-frame frequency of the crossing |
| `line` | -- | the attributed transition |
| `T_star` | -- | statistic of the crossing |
| `at_star` | -- | 1 where the crossing counts at the star (catalogues/window_sign_response.csv) |
| `drift_Hz_s` | Hz/s | drift of the discovery track |
| `n_separated` | -- | separated repeat sessions read |
| `T_rep` | -- | combined repeat reading at the first-integration frequency; empty where no separated session covers it |
| `T_pers` | -- | reading expected there from the discovery peak |
| `T_rep_mid` | -- | combined repeat reading at the mid-time frequency |
| `T_pers_mid` | -- | reading expected there from the discovery peak |

## `candidates/line_repeat_blocks.csv`

90 rows, 13 columns.

Every repeat window read for the line crossings of candidates/line_repeat_readings.csv: its array, the response of the star at the point read, its channel width, whether the product carries the archived weight fault, and the reading at the first-integration frequency, at the mid-time frequency and the largest over every frequency the discovery track swept.

**Joins.** line_id joins candidates/line_repeat_readings.csv; eb joins catalogues/execution_blocks.csv where it is a census block

| column | unit | description |
|---|---|---|
| `line_id` | -- | the line crossing |
| `disc_eb` | -- | discovery block |
| `disc_array` | -- | its array |
| `eb` | -- | repeat block |
| `separated` | -- | 1 where more than a day from the discovery |
| `weight_fault` | -- | 1 where the product carries the archived visibility-weight fault |
| `array` | -- | array of the repeat block |
| `R` | -- | response of the star at the point read |
| `window_use` | -- | the use of the repeat window (catalogues/window_sign_response.csv) or why it has none |
| `chanw_Hz` | Hz | channel width |
| `T_first` | -- | reading at the first-integration frequency |
| `T_mid` | -- | reading at the mid-time frequency |
| `T_swept_max` | -- | largest reading over the swept frequencies |

## `candidates/cell_checks.csv`

10 rows, 17 columns.

Per-cell visibility checks of the crossings and weaker cells at the stars in the 7 m blocks re-read at the star: the statistic in each polarisation hand, in each half of the block, the lowest statistic with one antenna left out, and the ratio R of the response on baselines longer and shorter than the median, with the upper-tail probability of each against injected point sources of the same statistic.

**Joins.** (eb, nu_topo_GHz) joins candidates/threshold_crossings.csv (crossings)

| column | unit | description |
|---|---|---|
| `star` | -- | the star |
| `eb` | -- | execution block |
| `cell` | -- | crossing or weaker cell |
| `nu_topo_GHz` | GHz | observatory-frame frequency |
| `T_stored` | -- | statistic of the stored spectrum |
| `T_at_star` | -- | statistic re-read at the star |
| `T_XX` | -- | XX hand only |
| `T_YY` | -- | YY hand only |
| `T_half1` | -- | first half of the block |
| `T_half2` | -- | second half |
| `T_one_antenna_out_min` | -- | lowest statistic with one antenna left out |
| `antenna_left_out` | -- | that antenna (index) |
| `p_hands` | -- | upper-tail probability of the hand difference among point injections |
| `p_halves` | -- | same for the half-block difference |
| `p_one_antenna` | -- | same for the single-antenna drop |
| `R_long_short` | -- | long/short baseline response ratio |
| `p_R_at_most` | -- | share of point injections with R at most this |

## `statistics/at_star_parameters.csv`

11 rows, 3 columns.

The seeds and sizes of code/comparison_at_star.py, as in the computation reported.

**Joins.** none

| column | unit | description |
|---|---|---|
| `parameter` | -- | name |
| `value` | -- | value |
| `meaning` | -- | what it sets |

## `sensitivity/system_limits_at_star.csv`

60 rows, 10 columns.

NOT the upper limits the article prints: those are in system_upper_limits.csv. This table is the pooled-calibration reading on the windows read at the star: each system's 90 per cent recovery power and its pooled upper limit, with the window that sets them.

The upper limit is the power at which a carrier reaches the clean threshold T = 6 nine times in ten. A system whose limit holds only at an adopted position is marked and left out of the summaries; inf where no window read at the star gives a carrier-search limit.

**Joins.** system joins catalogues/window_sign_response.csv and sensitivity/system_limits.csv

| column | unit | description |
|---|---|---|
| `system` | -- | stellar system |
| `best_eb` | -- | execution block of the window that sets the limit |
| `nu_lo_GHz` | GHz | its lower edge |
| `nu_hi_GHz` | GHz | its upper edge |
| `chan_width_Hz` | Hz | its channel width |
| `dist_pc` | pc | distance |
| `eirp90_W` | W | 90 per cent recovery power, single epoch (for a window re-read at the star, without the factor for a statistic already present in the stored spectrum, which the re-read spectrum does not hold) |
| `eirp_upper_limit_W` | W | pooled-calibration upper limit at the clean threshold (the article prints system_upper_limits.csv upper_limit_W) |
| `position_conditional` | -- | 1 where the limit holds only at an adopted position |
| `window_use` | -- | the use of the window that sets the limit, or why there is none |

## `catalogues/block_sessions.csv`

691 rows, 6 columns.

One row per execution block named anywhere in this archive or processed by the search: its observing session and member observing unit, the groupings the block resampling and the separated-session rule act on.

session_id is the middle field of the ALMA block identifier (A002_<session>_<block>); two blocks are separated-session when their session_id differ. member_ous is the archive's member observing unit, several units joined by ; where the archive records more than one.

set_name is main sample for a block of execution_blocks.csv, reserved blocks for a block of the sample held out by identifier, and other for a block read only as a repeat epoch or outside both sets.

**Joins.** eb joins every table carrying a block identifier.

| column | unit | description |
|---|---|---|
| `eb` | -- | ALMA execution block identifier |
| `session_id` | -- | the observing session, the middle field of the identifier |
| `member_ous` | -- | the archive member observing unit(s), without the uid:// prefix |
| `project_code` | -- | ALMA project code |
| `array` | -- | 12m or 7m where the archive records it |
| `set_name` | -- | main sample, reserved blocks or other |

## `bright_stars/bright_star_windows.csv`

144 rows, 21 columns.

The bright-star data: every window searched toward the bright stars that have no Gaia DR3 parallax.

Positions from Hipparcos, and for alpha Centauri A and B and Sirius A from their orbits; the spectra were read at the star with the corrected programs of code/pipeline_signfix/. These windows form a separate data set and enter no expected count of the main sample.

**Joins.** eb identifies the ALMA execution block; these blocks are not survey blocks

| column | unit | description |
|---|---|---|
| `star` | -- | the star |
| `system` | -- | its system |
| `eb` | -- | ALMA execution block |
| `f_lo_GHz` | GHz | lower edge of the window (sky frequency) |
| `f_hi_GHz` | GHz | upper edge |
| `chan_Hz` | Hz | channel width |
| `search_class` | -- | A fine-channel, B coarse |
| `band` | -- | ALMA band |
| `array` | -- | 12m or 7m |
| `on_source_s` | s | on-source time of the window |
| `dist_pc` | pc | distance |
| `rms_mJy` | mJy | noise of the spectrum at the star |
| `pb_offset_arcsec` | arcsec | offset of the star from the pointing centre |
| `frame_px` | -- | 1 where the block was tracked without parallax and the star sits at its barycentric position |
| `eirp90_W` | W | 90 per cent recovery power, single epoch |
| `eirp_upper_limit_W` | W | upper limit at the clean threshold T = 6 |
| `T_star` | -- | largest statistic at the star |
| `T_ctrl_max` | -- | largest statistic at a control position |
| `n_ctrl` | -- | control positions |
| `n_ctrl_ge5` | -- | control positions reaching the trigger |
| `n_cross` | -- | crossings at the star |

## `refresh/missed_blocks.csv`

45 rows, 15 columns.

The archive refresh: the public blocks toward stars passing the selection that the main sample query missed.

None was released after the main sample; they are older observations. They enter no expected count.

**Joins.** eb identifies the ALMA execution block

| column | unit | description |
|---|---|---|
| `eb` | -- | ALMA execution block |
| `member_ous` | -- | its member observing unit |
| `project` | -- | ALMA project code |
| `target_name` | -- | the observers' target name |
| `gaia_source_id` | -- | Gaia DR3 source of the star in the field |
| `main_sample` | -- | True where the star is in the main sample |
| `dist_pc` | pc | its distance |
| `band` | -- | ALMA band |
| `array` | -- | 12m or 7m |
| `n_fine_spw` | -- | fine-channel spectral windows |
| `n_spw` | -- | spectral windows |
| `resp_lowfreq` | -- | primary-beam response at the star at the lowest frequency |
| `size_GB` | GB | size of the raw data |
| `release_date` | -- | public release date |
| `mous_t_min_mjd` | d | start of the observations (MJD) |

## `checks/visibility_cells.csv`

14 rows, 21 columns.

The crossings and weaker cells of stars at their phase centre re-measured from the visibilities: by polarisation, by time half, without each antenna, and on short and long baselines, each judged against point sources injected at the same statistic (checks/extent_injections.csv).

**Joins.** (eb, nu_GHz) joins candidates/threshold_crossings.csv (eb, nu_topo_GHz) to the channel

| column | unit | description |
|---|---|---|
| `star` | -- | the star |
| `eb` | -- | ALMA execution block |
| `spw` | -- | spectral window |
| `array` | -- | 12m or 7m |
| `cell` | -- | primary = the window's crossing, weaker = a weaker cell |
| `nu_GHz` | GHz | sky frequency of the cell |
| `T` | -- | statistic re-measured at the star |
| `T_XX` | -- | the same from the XX correlations alone |
| `T_YY` | -- | from the YY correlations alone |
| `T_half1` | -- | from the first half of the integrations |
| `T_half2` | -- | from the second half |
| `loo_ant` | -- | the antenna whose removal lowers the statistic most |
| `loo_drop` | -- | that drop of the statistic |
| `T_short` | -- | statistic from baselines shorter than the median |
| `T_long` | -- | from the longer ones |
| `rho` | -- | real-part fraction of the visibility average at the star |
| `R` | -- | long-baseline over short-baseline response; about 1 for a point source |
| `p_hands` | -- | fraction of point-source injections of the same statistic with a larger hand difference |
| `p_loo` | -- | the same for the antenna drop |
| `p_halves` | -- | the same for the half difference |
| `R_verdict` | -- | R against the point-source range of the injections |

## `checks/extent_injections.csv`

1110 rows, 10 columns.

Injected sources of known size, read like the cells of checks/visibility_cells.csv: R separates a point source from one a beam across, rho does not.

**Joins.** eb and spw join checks/visibility_cells.csv

| column | unit | description |
|---|---|---|
| `eb` | -- | ALMA execution block |
| `spw` | -- | spectral window |
| `array` | -- | 12m or 7m |
| `kind` | -- | point, or a Gaussian of 0.5, 1 or 2 synthesised beams (FWHM) |
| `fwhm_arcsec` | arcsec | its FWHM; 0 for a point source |
| `T` | -- | recovered statistic |
| `rho` | -- | real-part fraction at the star |
| `R` | -- | long-baseline over short-baseline response |
| `T_short` | -- | statistic from the short baselines |
| `T_long` | -- | from the long ones |

## `checks/phase_centre_controls.csv`

9 rows, 13 columns.

Peaks just below the trigger near the phase centre, at positions that are not stars, against the annulus controls, in 7 m windows.

**Joins.** eb and spw join checks/visibility_cells.csv

| column | unit | description |
|---|---|---|
| `eb` | -- | ALMA execution block |
| `spw` | -- | spectral window |
| `array` | -- | 12m or 7m |
| `star_offset_arcsec` | arcsec | offset of the star from the phase centre |
| `syn_arcsec` | arcsec | synthesised beam |
| `n_probe` | -- | control positions in the annulus |
| `probe_rate` | -- | peaks with 4 <= T < 5 per annulus control position |
| `cen_rate` | -- | the same per position within one beam of the phase centre |
| `ring_rate` | -- | the same per position on a ring at the star's radius |
| `star_rate` | -- | the same at the star |
| `clus_mean` | -- | mean rate of six one-beam clusters of annulus positions |
| `clus_sd` | -- | their standard deviation |
| `z_cen` | -- | (cen_rate - clus_mean) / clus_sd |

## `candidates/crossings_by_data_set.csv`

90 rows, 18 columns.

One row per threshold crossing in every data set the search was run on, with the set it belongs to: the main sample (the article's main sample), the blocks searched last, the reserved blocks and the later archival blocks (together the independent check data), and the control stars beyond 40 pc.

The main-sample and searched-last rows are the rows of threshold_crossings.csv, which carries their full record; the other sets are listed here only. Control stars beyond 40 pc are listed in the sky frame: nu_star_GHz, the velocities and the attribution are empty for them. A main-sample row whose window was read again at the star and whose stored-search columns are empty is a crossing found only in that new reading.

calibration and extractor are given for the main-sample and searched-last rows: delivered means the block was searched on the calibration ALMA delivered, recalibrated that it was searched after recalibration with ALMA's final flags; older means the products come from an earlier generation of the extractor.

An empty field is a value that does not apply.

**Joins.** (eb, nu_topo_GHz) joins threshold_crossings.csv for the main-sample and searched-last rows; star joins stellar_sample.csv for the main-sample rows.

| column | unit | description |
|---|---|---|
| `data_set` | -- | main sample, blocks searched last, reserved blocks, later archival blocks or control beyond 40 pc |
| `star` | -- | the archive target name of the position |
| `name_in_article` | -- | the designation the article prints for it |
| `eb` | -- | ALMA execution block of the crossing |
| `nu_topo_GHz` | GHz | observatory-frame frequency |
| `nu_star_GHz` | GHz | star-frame frequency |
| `v_bary_kms` | km/s | barycentric correction applied |
| `v_sys_kms` | km/s | systemic velocity applied; zero where the star has none catalogued |
| `T_star` | -- | the search statistic at the star |
| `attributed` | -- | 1 if within the mask half-width of a masked transition in the star frame, else 0 |
| `masked_transition` | -- | nearest transition of the attribution mask in the star frame |
| `masked_dv_kms` | km/s | star-frame offset from it |
| `calibration` | -- | delivered or recalibrated (main sample and blocks searched last only) |
| `extractor` | -- | final or older (main sample and blocks searched last only) |
| `window_use` | -- | main sample only: the use of the crossing's window (catalogues/window_sign_response.csv) |
| `at_star` | -- | main sample only: 1 where the crossing counts at the star (its window read at the star as stored, or re-read there with a crossing), 0 where it does not; the rows with 1 are the crossings at the stars of candidates/crossings_at_star.csv |
| `nu_topo_at_star_GHz` | GHz | for a re-read window: the observatory-frame frequency of the crossing at the star |
| `T_at_star` | -- | for a re-read window: its statistic at the star |

## `candidates/methanol_dco_n2h_matches.csv`

77 rows, 13 columns.

One row per transition of CH3OH, DCO+ or N2H+ (CDMS and JPL, one dated query) lying within the attribution mask half-width, in the star frame, of an unattributed crossing of any data set. These three species are not in the attribution mask; the table reports the coincidences and changes no attribution.

below_excitation_cut is 1 where the upper-level energy is at or below the mask's own excitation cut; without such a cut most crossings coincide with some methanol transition, so the coincidences that carry information are those rows.

**Joins.** (data_set, eb, nu_star_GHz) joins crossings_by_data_set.csv.

| column | unit | description |
|---|---|---|
| `data_set` | -- | as in crossings_by_data_set.csv |
| `star` | -- | the archive target name of the position |
| `name_in_article` | -- | the designation the article prints for it |
| `eb` | -- | ALMA execution block of the crossing |
| `nu_star_GHz` | GHz | star-frame frequency of the crossing |
| `species` | -- | CH3OH, DCO+ or N2H+ |
| `transition` | -- | quantum numbers as the catalogue gives them |
| `nu_rest_GHz` | GHz | rest frequency of the transition |
| `E_u_K` | K | upper-level energy |
| `log10_A_ul` | -- | log10 of the Einstein A coefficient (s^-1) |
| `catalogue` | -- | CDMS or JPL |
| `dv_kms` | km/s | star-frame offset of the crossing from the transition |
| `below_excitation_cut` | -- | 1 if E_u_K is at or below the excitation cut of the attribution mask |

## `sensitivity/system_calibration.csv`

60 rows, 10 columns.

One row per system of the carrier search with a limit: the calibration of the block its best window lies in, and, for a block on the delivered calibration, the record of why it was not recalibrated or re-extracted.

re_extraction_status and re_extraction_reason are filled for blocks in the re-extraction plan; a block on the delivered calibration that is outside the plan has them empty, and where the records give no reason none is given here.

**Joins.** system joins system_limits.csv; best_eb joins execution_blocks.csv.

| column | unit | description |
|---|---|---|
| `system` | -- | system designation, as in system_limits.csv |
| `name_in_article` | -- | the designation the article prints for it |
| `best_eb` | -- | block of the window that sets the system limit |
| `calibration` | -- | delivered or recalibrated |
| `extractor` | -- | final or older |
| `in_re_extraction_plan` | -- | 1 if the block is in the re-extraction plan, else 0 |
| `re_extraction_status` | -- | its status in that plan |
| `re_extraction_reason` | -- | the reason that plan records |
| `recalibration_outcome` | -- | outcome in the recalibration record |
| `recalibration_note` | -- | what that record says about it |

## The second file of this record: ALMA_Technosignatures_40pc_crossing_spectra.zip

The dynamic spectra at the star and at the retained control positions around each threshold crossing, one NumPy .npz file per crossing listed in its index.csv, with the SHA-256 of every member in its SHA256SUMS.

index.csv columns:

| column | unit | description |
|---|---|---|
| n | -- | row number, the crossing_NN of the file name |
| star | -- | star designation |
| eb | -- | ALMA execution block of the crossing |
| f_topo_GHz | GHz | topocentric crossing frequency |
| tstar | -- | the crossing statistic T_star |
| attributed | -- | True where the line mask attributes the crossing |
| source | -- | released: from the per-window catalogue; adopted list: from the crossing ledger |
| file | -- | path of the array file inside the zip |
| n_int | -- | integrations |
| n_chan | -- | channels in the stored crop |
| n_chan_window | -- | channels in the whole spectral window |
| drift_track_chan | -- | channels the fitted drift track crosses over the block |
| bytes | byte | size of the array file |
| reason | -- | why a crossing has no array file; empty where it has one |

Arrays of each .npz file. The extractor ran in three successive generations and a spectrum is cut from the product its crossing's statistic was read from: arrays marked 2 were first written by the second generation and arrays marked 3 by the final one, so a spectrum without extract_version comes from an earlier generation, the first if it also lacks dish_m.

| array | unit | from | description |
|---|---|---|---|
| I_star | Jy | 1 | [integration, channel] spectrum at the star, apparent flux density, the crop around the crossing |
| I_control_sample | Jy | 1 | [integration, position, channel] the same at the retained control positions |
| control_sample_names | -- | 1 | names of those control positions in the ensemble |
| W | -- | 1 | [integration, channel] visibility weight summed into each spectral point |
| times | s | 1 | integration mid-times, MJD seconds |
| freqs | Hz | 1 | topocentric channel frequencies of the crop |
| chanw | Hz | 1 | channel width |
| phase_ra | rad | 1 | phase-centre right ascension |
| phase_dec | rad | 1 | phase-centre declination |
| l_star | -- | 1 | direction cosine l of the star from the phase centre |
| m_star | -- | 1 | direction cosine m |
| pb_arcsec | arcsec | 1 | primary-beam FWHM used for the control annulus |
| dish_m | m | 2 | dish diameter read from the data |
| bmax_m | m | 2 | longest baseline |
| syn_arcsec | arcsec | 2 | synthesised-beam FWHM |
| ann_syn_factor | -- | 2 | inner edge of the control annulus in synthesised beams |
| star_name | -- | 1 | extraction target name |
| t1_ra | deg | 1 | barycentric right ascension of the star at the block epoch |
| t1_dec | deg | 1 | barycentric declination |
| parallax | mas | 1 | parallax used for the apparent position |
| parallax_err | mas | 1 | its uncertainty |
| expos | s | 3 | per-integration exposure |
| field_id | -- | 3 | per-integration field (pointing) identifier |
| pb_resp_rel | -- | 3 | per-integration relative primary-beam response at the star |
| on_source_s | s | 3 | on-source time, the sum of the exposures |
| ref_field | -- | 3 | the reference field of a multi-pointing block |
| n_fields | -- | 3 | fields combined |
| field_ids | -- | 3 | their identifiers |
| field_on_source_s | s | 3 | on-source time per field |
| field_offset_arcsec | arcsec | 3 | star offset from each field centre |
| field_pb_resp | -- | 3 | primary-beam response at the star in each field |
| extract_version | -- | 3 | label of the extractor that wrote the source product |
| pos_convention | -- | 3 | the position convention of the extraction |
| plx_dl_arcsec | arcsec | 3 | annual-parallax displacement in l |
| plx_dm_arcsec | arcsec | 3 | annual-parallax displacement in m |
| plx_offset_arcsec | arcsec | 3 | its magnitude |
| plx_offset_beams | -- | 3 | its magnitude in synthesised beams |
| plx_loss_gaussian | -- | 3 | amplitude a compact source keeps at that offset, Gaussian beam |
| l_bary_arcsec | arcsec | 3 | barycentric star offset in l |
| m_bary_arcsec | arcsec | 3 | barycentric star offset in m |
| l_app_arcsec | arcsec | 3 | apparent star offset in l |
| m_app_arcsec | arcsec | 3 | apparent star offset in m |
| crossing_eb | -- | 1 | execution block of the crossing |
| crossing_f_topo_GHz | GHz | 1 | its topocentric frequency |
| crossing_tstar | -- | 1 | its statistic |
| crossing_channel_in_crop | -- | 1 | its channel in the crop |
| crop_channels_of_window | -- | 1 | first and last window channel of the crop, and the window channel count |
| drift_max_Hz_s | Hz/s | 1 | largest drift rate searched in the window |
| source_product_sha256 | -- | 1 | SHA-256 of the extraction product the crop was cut from |
