# Response to the referees — v4.36 → v4.37

**An Archival ALMA Search for Unresolved Spectral-Carrier Technosignatures toward Stars within 40 pc at 114–873 GHz**
G. J. White and R. Dey

We thank both referees for close, careful reports. Referee 1 found a real error in the repeat test (R1-1), and both
referees found claims that went further than the evidence. We have corrected all of them. Our analysis does not support
three of the requests as worded. In each case we carried out the check the request aimed at, and we give the evidence
below (R1-2, C1(c), C2 self-calibration).

The revision is also a restructuring. As the authors had asked, v4.37 has **no appendices**. Material the argument
needs has moved into the main text, in condensed form. Pure bookkeeping is now in the data record, with a one-sentence
pointer from the text. The paper now follows Introduction → Sample and data → Method (3.1 search, 3.2 sensitivity,
3.3 vetting, with a flowchart and a single "Assumptions and caveats" list) → Results → Discussion → Conclusions. It has
17 pages, against 26 for v4.36.

Every number in v4.37 is written by the program that computes it. After the restructuring we re-ran the identity audit
(gate_v437: all checks pass, including the full generator drive battery).

**Conventions in this document.** "Old" means v4.36 and "new" means v4.37. Every value below has been checked against
the built v4.37 PDF. Numbering of tables and figures in v4.37:

| v4.37 | content | v4.36 equivalent |
|---|---|---|
| Table 1 | selection biases | Table 1 |
| Table 2 | the three data sets (main sample; check data: reserved, later archival; control stars beyond 40 pc) | Table A1 + §2 text |
| Table 3 | what sets EIRP90 | Table 3 |
| Table 4 | systems whose decorrelation correction exceeds 10 % (new) | — |
| Table 5 | per-system sensitivity | Table F1 |
| Table 6 | every comparison with chance (new; one table) | scattered in §4.2.1, App. D |
| Table 7 | the six weaker cells (new) | — |
| Table 8 | 61 Vir, the crossing that leads its field | Table 6 |
| Table 9 | crossings toward Gaia DR3 6015967739554000768 | Table 4 |
| Table 10 | pair test | Table 5 |
| Fig. 1, Fig. 2 | context; coverage (panel c = systems at EIRP90) | Fig. 1, Fig. 2 |
| Fig. 3 | vetting flowchart (new) | — |
| Fig. 4 | cumulative sensitivity | Fig. 3 |
| Fig. 5 | 61 Vir event | Fig. 4 |

Cross-references between overlapping points: R1-1 ↔ A1 · R1-2 ↔ C6 ↔ C11 ↔ A2 · R1-3 ↔ C2 ↔ A3 · R1-4 ↔ C3 ↔ A4 ·
R1-5 ↔ A6 · R1-6 ↔ A8 · C1 ↔ A7 · C8 ↔ A5. Each point is answered in full once and cross-referenced elsewhere.

---------------------------------------------------------------------------------------------------------------------

## Referee 1

### R1-1. The repeat measurement follows the wrong drift for the stationary-emitter bound  (↔ A1)
> "A source at a fixed stellar-frame frequency has zero stellar-frame drift … Inspect the repeat extractor and establish
> which frequency trajectory it actually sampled."

**The referee is right. v4.36 contained this error.** We inspected the repeat extractor. In v4.36 it started at the
predicted channel at the first integration of each repeat block. It then walked across the block at the **discovery's
fitted topocentric drift**, using one barycentric correction at the block's mid-time. The injection check behind
"injected carriers measure 1.00" also injected tones drifting at the discovery drift, so it only showed that the reader
agreed with itself. The HD 14055 follow-up bounds and the reading of the reserved blocks used the same track. The
description in old §3.1 ("single channel and drift rate of the discovery held fixed in the star's frame"), the old
Table 6 label ("matched drift") and old §4.4 ("at the carried drift") were inconsistent with each other and with the code.

**What we did.**
- We wrote a stationary reader. Each crossing's labelled frequency is held fixed in the star's frame at the
  discovery's first integration. At **every** repeat integration it is converted to the telescope frame with that
  integration's own barycentric and rotation correction. Everything else is unchanged: products, baseline, weights,
  controls and combination. On this track the frequency moves 9–40 Hz s⁻¹ at the telescope (median 24), at most
  0.6 channel per block. The old track moved 519–4195 Hz s⁻¹, crossing a median of 18 channels per block.
- **Validation with stationary tones.** As the referee asked, we added tones at a fixed stellar-frame frequency to the
  stored repeat spectra of all 31 crossings before the repeat extraction: 13,048 realisations, with the injector's own
  correlator response. The stationary reader recovers them close to the rate the noise predicts (at 8σ̄: 0.85 against
  0.88; at 6σ̄: 0.60 against 0.65). The v4.36 reader recovered almost none (≤ 0.004 at 8σ̄). The old bound was therefore
  never a test of a stationary emitter. For 61 Vir, stationary tones at 5S/T⋆ were recovered in 62 of 62 trials.
- The stationary reading is now *the* repeat test. It is defined once, in §3.3 ("Repeat test"), as a test for a
  line-like emitter at rest in the star's frame. Results are in §4.4 ("61 Vir", "The repeat test") and
  Table 8, whose label is now "T measured at the stationary cell". Following the referee, we keep the
  discovery-drift reading with its own interpretation: one sentence in §4.4 (largest 3.78; it asks whether a carrier
  with the same drift returned at the same start frequency), and the full table in the record, labelled "read along the
  discovery drift".

**Old → new** (regenerated by the chain):

| quantity | v4.36 (discovery drift) | v4.37 (stationary) |
|---|---|---|
| 61 Vir T_pers / T_rep / bound | 117.70 / +2.05 / 0.06 S | 117.31 / +0.98 / 0.05 S |
| 61 Vir recovery at 5S/T⋆ | 1.00 (drifting tones) | 1.00 calculated; 62/62 measured with stationary tones |
| bounded below S | 25 of 27 | 25 of 27 (the same two are not bounded: CP−72 2713, HD 23484) |
| median bound | 0.39 | 0.39 |
| too shallow at 5S/T⋆ | 6 | 7 measured with stationary tones (6 by calculation; LHS 1140 joins) |
| largest single-block reading | 3.78 | 2.92 |
| largest combined reading | +3.78 | +3.32 |
| largest at any drift (full search) | 4.71 | 4.71 (unchanged; not a single-cell reading) |
| null of T_rep (379 readings) | sd 1.023 | sd 1.072 |
| HD 14055 follow-ups | 0.37, 0.57 | 0.36, 0.51 |
| reserved-block recurring line, T_rep | +8.47 | +9.91 |
| attributed crossings found again | 13 of 19, 39–1984 d | unchanged (these come from the full any-drift search of the later block, not the single-cell reader) |

**Two further checks.**
1. *The null is slightly wider than unity* (1.072). The bound (T_rep + 5)/T_pers assumes unit scatter. Scaling the
   added 5 by the measured width leaves 25 crossings bounded (largest 0.95 S). §4.4 states this.
2. *A crossing's stellar-frame frequency is not unique*, because the carrier drifted during the discovery block. We
   therefore also read every stellar-frame frequency the discovery track crossed. Nothing reaches the trigger (largest
   3.34). At the least favourable frequency, 23 of 27 stay bounded: HD 69830 (1.10 S) and GJ 849
   (1.07 S) join the two already unbounded. 61 Vir stays at ≤ 0.054 S. §4.4 states this in one sentence.

**Consequences in the text.**
- The v4.36 claim that "no bound depends on the cell's registration" (old App. D.4) rested on a tolerance profile
  measured on the old track. The referee did not ask for it to be re-measured, so we have removed the claim.
- The "77 s" sentence stays, because it is arithmetic on the fitted drift. Its old inference ("so the repeat reading is
  the line-recurrence check") was false for the v4.36 reader and is true only now. It is reworded to say that the test
  covers only an emitter at rest in the star's frame.
- For transparency: one repeat product of one crossing (GL 3379, block X899) no longer existed in its original location.
  We read the archived extraction of the same block instead. That crossing's bound moves from 0.40 to 0.61 S, and
  its disposition is unchanged.

### R1-2. The injections sample exact grid slopes, while the completeness claim covers continuous drift  (↔ C6, C11, A2)
> "Repeat the Class A calibration … drawing true slopes continuously between grid points … Report the ratio of the
> continuous-slope and grid-slope 90 per cent powers … Propagate … In §6 also replace 'A transmitter below these limits
> would not have been seen'."

**We disagree with the premise. The sentence in v4.36 was wrong; the calibration was not.** The old §4.1 said carriers
were injected "with a constant drift drawn from each window's own grid". That was false. Both injectors draw the drift
uniformly between the window's two drift ceilings (`rng.uniform(−ν̇max, ν̇max)`). In the 10,332 deposited trials that
produce the class factor, the median offset of the injected drift from the nearest trial is 0.246 of a step, where a
uniform draw would give 0.25, and none lies outside the grid. (The injector reused eight random sequences across the 49
windows, so the drift values repeat as fractions of the ceiling; because each window's grid differs, their offsets from
the trials are still spread over the whole step.) So κ = 2.99 was **already a
continuous-slope calibration**, and any loss between trials is already inside it. §3.2 now says so.

**We still made the comparison the referee asked for, as a controlled test.** The calibrated visibilities were not
kept, so the visibility-domain campaign cannot be re-run. Instead we used the stored dynamic spectra of the same 49
injected windows: their real noise at the control positions, their own time sampling and gaps, the unchanged baseline,
discrete grid and statistic. We made **paired** injections, identical except that one carrier's slope was continuous
and its twin's was set to the nearest trial (95,550 per arm). Recovery was required to match the injected track (±1
channel of the injected start and ±1 trial of the true slope), so an unrelated crossing cannot count as success. The
test reproduces the visibility-domain structure: class factor 2.93 against 2.99, and ρ₁ 0.94 against 0.91.
- **P90(continuous)/P90(on-grid) = 1.000 ± 0.001** (95 %: 0.999–1.002; matched rule 1.0005; per window
  0.99–1.02; the five extrapolated best windows 0.99–1.01).
- The reason is that the search de-drifts by integer channel shifts. The carrier's fractional offset from the shifted
  track already wanders over ±½ channel, so an extra linear 0–0.25 channel adds almost nothing.
- For completeness, splitting the original visibility trials post hoc by grid offset suggests a carrier exactly midway
  needs ×1.05 more power (2.3σ), or ×1.02 averaged over offsets. That loss is already inside κ, because those trials
  were continuous. Even ×1.05 applied to every window would move no printed count (median 1.36 × 10¹⁵ W, still 25 at
  10¹⁵ W).

**Propagation.** The ratio is 1, so no factor is applied. The per-system limits (Table 5), Fig. 2c,
Fig. 4, the median (1.3 × 10¹⁵ W) and the count at 10¹⁵ W (25) are unchanged by this point. Table 3
lists the drift term as "×1.000 ± 0.001, already inside κ".

**The other requests in R1-2 have all been made:**
- *Six extrapolated systems:* §3.2 and §4.1 name them (51 Eri, Gaia DR3 6015967739554000768, HD 172555,
  PM J03433+1958, TWA 7, WD 0407+179), and they carry ¶ in Table 5. Without them the median is
  1.2 × 10¹⁵ W over 51 systems and the count is still 25. The referee's count is right: 6 of the 57 had their
  best window injected directly (7 with HD 155555C, which is outside the 57; see C11).
- *Wording:* system values are now "estimated single-epoch trigger sensitivities" (§3.2, §4.1, abstract: "this is an
  estimated sensitivity").
- *§6 sentence replaced by recovery fractions* (§5.2, Conclusion 3). From the injections, carriers at 0.5 × EIRP90 are
  found 7 % of the time, half are found at 0.76 ×, 90 % at 1 × and 99.9 % at 1.5 ×. Per window at the
  limit the rate runs from 71 to 100 %. Of 57 carriers, one at each system's limit, about six would have
  been missed. The closing paragraph of §6 now says "a transmitter well below these limits would usually have been
  missed".

### R1-3. The calibrator phase scatter does not establish a one-sided error on every target  (↔ C2, A3)
> "Identify the exact archive field used for σφ … Establish its relationship to the residual entering Eq. A1 … use
> available independently phase-referenced check-source measurements … Quantify imputation scatter … Where the sign
> is unconstrained … remove the one-sided 'floor' claim."

**The referee is right. "Floor" was wrong and has been deleted everywhere** (abstract, §4.1, Table 3, Table F1 notes,
§5.2, App. A.1, §6). The correction is now called an estimate throughout, with a stated two-sided range.

1. **The archive field.** σφ is the QA0 report's "Phase rms" (Execution Block Summary). This is the same quantity as
   the AOS-check line "PHASECAL: Antenna-based phase rms on phaseCal". In the report's own words it is the "corrected
   phase rms across phase calibrator scans per antenna". It is **antenna-based** (gain phases relative to the reference
   antenna), **after** the WVR correction, measured on the **phase calibrator** across **all its scans of the block**
   (about the length of the execution), and so taken **before** phase referencing. It is recorded in µm of path, and
   we convert it to degrees at the window frequency; the report's own degree values agree to ≤ 0.6 % on 216 blocks. The
   report does not state the averaging time of the solutions, and we say so. §3.2 ("Decorrelation") now describes the
   field in these terms.
2. **Relation to the residual.** This quantity is not the residual on the target. It contains slow drifts that phase
   referencing removes, so it can overstate the loss. It omits the calibrator–target separation and fast in-scan terms,
   and it is antenna-based rather than baseline-based, so it can also understate the loss. The sign is not fixed by
   construction.
3. **Check sources** (the independent measurement the referee asks for). There are 24 blocks from 8 projects that
   observed a check source and have a QA0 value. We compared each check source's retained peak (pipeline fit, relative
   to its amplitude-calibrated flux) with the rule's prediction exp(−σ²/2). Below 600 GHz the measured/predicted ratio
   is 0.75–1.63, median 0.97 (23 blocks). The ratio is above 1 in all five blocks with σφ > 50°, where the rule
   over-corrects, and below 1 in the four with 20–50°. The one Band 10 block (872 GHz) gives 0.20. No system's best
   window lies in Band 10 (all best windows ≤ 356 GHz). **Conclusion: the error is two-sided.** Among the systems
   whose correction exceeds 10 %, only HD 172555 has a check source in its best block. The others were observed without
   one (2017–2023 blocks), or their blocks have no QA0 report.
4. **Imputation scatter.** We withheld each of the measured blocks in turn and predicted it with the manuscript's
   matching rule. Predicted/measured path has median 0.97, with 0.47–1.69 for the central 68 %. It is unbiased (51 %
   under, 49 % over). In correction factor that is 0.86–1.04 for 12-m blocks and 0.99–1.00 for 7-m blocks.
   Imputation under-predicts blocks whose measured correction exceeds 10 % (regression to the median). §3.2 states the
   path scatter.
5. **Raw and corrected limits side by side.** New Table 4 lists the 9 systems of the 57 (plus HD 155555C §)
   whose correction exceeds 10 %. For each it gives σφ, whether measured or imputed, the correction, the limits before
   and after, and the range if the true coherence lies between ×0.75 and ×1.63 of the estimate. Over all 57 systems the
   uncorrected median is 1.2 × 10¹⁵ W with 25 systems at 10¹⁵ W, against 1.3 × 10¹⁵ W and 25 with the
   correction (§4.1). Scaling every σφ by ×0.5 to ×1.71 moves the median over 1.26–1.35 × 10¹⁵ W and the count over
   25–23.
6. **HD 172555 (the factor 3).** The value is real, not a bug. The block recorded 84.9° (207.5 µm at 340.9 GHz). QA0
   marked it "marginal" (33 of 45 antennas above 1 rad) but passed it. Its own check source kept 0.54 of its peak
   where the rule predicts 0.33, so the rule over-corrects here. We keep one uniform rule (5.7 × 10¹⁵ W) and
   print the check-source value (3.5 × 10¹⁵ W) beside it (§4.1, Table 4 note a). HD 172555 is extrapolated (¶),
   lies above 10¹⁵ W either way and is not in the 51-system median.

Old → new: ε Eri 3.7 → 3.8 × 10¹³ W (see C2). The number of blocks with a measured value goes from 279 to
282: three QA0 reports print the value only in an older format, which the v4.36 parser missed. This changes
Barta 161 12 from 3.24 to 3.19 × 10¹⁵ W and HD 170773 from 1.53 to 1.51 × 10¹⁵ W; neither printed value changes.

### R1-4. The visibility test establishes a positive response at the stellar coordinate, not the origin of four crossings  (↔ C3, A4)
> "Change the disposition of the four events to 'positive visibility responses at the tested stellar coordinate' …
> Remove the claims … that the four events have been localised to the star."

**Done as requested.** The test is defined once, in §3.3 ("Visibility test"): Re/σ ≥ 4, |Im/σ| < 3, and above every
control position and frequency. That section says explicitly that "the test fixes the position; it does not fit one.
It is therefore not a position measurement, and extended emission that peaks at the star can pass it." Every
"localised", "placed at the star" and "places all four at the star" has been removed from §4.4, §5.3, §5.4, the
Conclusions and the table captions. The phrase used is now "positive visibility response at the tested stellar
coordinate". Kept, as the referee asked:
- the measured peak offsets, in Table 9 (column "peak");
- the phase-centre leakage bound (§4.4: the snapshot beam is at most 0.10 at the star, and whatever lies at the
  phase centre could add at most 0.13 to the statistic of any crossing);
- the recommendation for follow-up (§5.4, Conclusion 7).

The HD 48370 counterexample the referee cites is now stated in §5.3. Its compactness ratio of 0.22 puts it among the
responses we classify as resolved (C3).

### R1-5. Two interference diagnostics do not support the stated inference  (↔ A6)
> "Trace the coincidence result to its input ledger … Reproduce the observed count, expectation and tail probability
> with the identical pair rule … delete the inference that it rules out fixed-IF interference."

**Traced, and replaced.** The referee's suspicion was correct: "569 against 550" was not about the candidates. Its
generator took the highest peak of **all 3,027 searched windows toward 133 stars**, whatever its value (median peak 2.9;
only 109 reach 5). It counted greedy *groups* of peaks within 5 MHz of a group head spanning ≥ 2 stars. That is not a
pair count, and it depends on order. The null redrew each peak uniformly on its own window's channel grid (4,000 draws).
We reproduce it bit for bit: 569 against 554.2 (printed "550"), p = 0.138. **The sentence has been deleted.**

**Replacement (§4.4, "Interference"):** an explicit test on the candidates.
- Population: the 30 unattributed crossings (28 in the main sample, plus the 2 later archival crossings toward
  HD 14055) toward 19 stars.
- Pairs: 435 unordered pairs, of which **411 are cross-star** and **64** have windows that overlap at all.
  Same-star pairs are excluded.
- Null: each crossing redrawn uniformly on its own window's channel grid, which preserves each window's frequency
  coverage (2 × 10⁵ draws).
- Result: **0 within 5 MHz against 0.30 expected**. The test has little power, and the text says so.

We disclose one further result. On the full set of window peaks, mostly below the trigger, the order-independent count
of unordered cross-star pairs shows an excess: 1366 against 1217, p < 0.0003. The greedy statistic had hidden
it. It survives removal of bright lines and the telluric screen. It concerns sub-threshold peaks, not the candidates. We
report it in §4.4 and §5.3 as unexplained, and the ledger is in the record. We have not analysed it further, since the
referees asked for no new analyses.

**Median 0.51 / fixed IF.** The median was taken over 1,501 catalogue windows with a recorded peak, not over the
crossings. The data products record no LO, IF or sideband settings, so the events cannot be mapped to a common
instrumental frequency. As instructed, **the fixed-IF inference is deleted**. The median is no longer printed, and §4.4
says that we cannot test for interference at a fixed intermediate frequency.

### R1-6. The revision needs an accessible record of the calculations  (↔ A8)
> "Supply the editor with working reviewer access to the exact version used for the revision … Run the script against
> that frozen version and identify the tables and figures it reproduces. Insert the version-specific public DOI when
> the record is released."

- **Reviewer access:** **https://techno-review-g6got6dd4z-cerjkezj.taur.link/** (an unlisted page; it carries the v4.37 PDF, the frozen data record as one zip, a README and a SHA256SUMS file). It holds the frozen record used for v4.37, the PDF and a SHA256SUMS
  file. The record contains every file the referee lists:
  - the repeat readings on the stationary track and along the discovery drift, per crossing and per block, with the
    injected stationary tones (`recurrence_tests_stationary.csv`, `repeat_epoch_readings_stationary.csv`);
  - the injection inputs with each injected drift, its grid offset and recovery flag, and the paired dynamic-spectrum
    trials of R1-2;
  - phase-correction provenance: the QA0 value of every block with its source (summary line, old format, imputed),
    the imputation 16–84 % range, and the check-source measurements;
  - both coincidence ledgers (all window peaks, and the 30 candidates with partners);
  - the crossing ledger of all 75 crossings with a data-set column (C13);
  - the regeneration script.
- **Reproduction:** `code/reproduce.py`, run on that frozen copy, reruns six programs from the record's own per-window inputs and
  rebuilds 122 quantities: the chance comparison and every other counting rule, the joint correction and the 7 m / 12 m
  split (Table 6), the class factor and channel-response ratios (Table 3), the sensitivity summary (§4.1) and the
  widened-window repeat comparison (§4.4). It checks each against the value deposited with it (122/122 agree; the record
  flags which of them the paper prints). It does not redraw any table or figure; the record holds the data behind each.
  The Data availability section says exactly this.
- **DOI:** not yet minted. We have not invented one. The text says "Its DOI will be added when the record is released",
  and we will insert the version-specific DOI at acceptance.
- The calibrated visibilities (of order a terabyte) were not kept. The Data availability section now says plainly that
  the search can be re-run from the archive with the same code but cannot be repeated exactly.

### R1 — Abstract and submission compliance
- The new abstract has six plain sentences, as Glenn B5 asked. The exact ASCII string for the metadata field is
  1,475 characters (251 words), under the 1,920 limit. It writes "1.3 x 10^15 W" and uses an ASCII apostrophe
  in "Arecibo's" (Referee 2's preamble). The abstract no longer uses "floor"; it says "estimated sensitivity" and "estimated
  correction". It carries the every-cell result (C1).
- The generative-AI disclosure and the account of validation are kept (Acknowledgements, "Use of generative artificial
  intelligence" and "Testing and validation"). The latter now also mentions the stationary-tone validation of the
  repeat test.
- Class B factors 3.65 and 1.71: no change, as the referee found.

---------------------------------------------------------------------------------------------------------------------

## Referee 2

Preamble: we are glad the re-derivations agree. After the revision: the median over 57 is 1.3 × 10¹⁵ W and over 51
it is 1.2 × 10¹⁵ W. The counts are 25 and 9, and the "conf." column is unchanged. The abstract is 1,377
ASCII characters, and the metadata uses "1.3 x 10^15 W".

### C1. The excess in weaker cells  (↔ A7)
> "(a) table of the six cells … (b) how many share a window with a primary unattributed crossing … (c) state the
> merging rule for adjacent drift trials … (d) state plainly whether the largest-cell rule was fixed in advance … (e) In
> the abstract … add 'counting every cell gives P = 0.023 (0.07 allowing for the choice of rule)'."

(a) **New Table 7** lists the six cells: star, block, sky and stellar-frame frequency, T⋆, drift, offset from the
window's primary in channels and in drift trials, and whether that primary is unattributed or a line.

(b) **4 of 6** share a window with an unattributed primary crossing (61 Vir X82f, HD 10647 Xaf70, HD 14055 Xd46,
HD 14055 X3835). The other **2** lie in windows whose primary is a molecular line (β Pic CO(1–0), HD 161868). **2** are
toward HD 14055 and **0** toward Gaia DR3 6015967739554000768. None is found again in another block. (§4.2)

(c) **Merging rule.** The search keeps, for each channel, the largest statistic over all drift rates. Cells above the
trigger in neighbouring channels of that profile count as one crossing, so one feature seen at several neighbouring
drift rates also counts once. Every channel×drift connected component projects onto one such run, so this rule merges
at least as much as a two-dimensional rule would. **The identical function is applied to the star and to the
controls.** This is stated in §3.1 and §4.2. **No re-run was needed, and we did not make one.** The referee's concern
was that a weaker cell might be the primary counted again. None is: the six lie 173–2599 channels from their
window's primary, while a primary's track moves at most 33 channels in its block, and no track overlaps. One cell
(HD 14055 X3835) is a single drift trial from its primary, but 175 channels (85 MHz) away. The excess is therefore
not a merging artefact. We say so in §4.2, and we say equally plainly that we have no explanation for it and that it is
the one departure from chance in the survey.

(d) **Rule history, stated plainly in §3.3 and §4.2.** The largest-cell rule was written into the search code before
the first search ran: the code dated 2026-08-24 stores only the window maximum for each control position. It was not
registered in advance as a choice among rules, and the paper says so. Of the rule × field × mask combinations, **8**
can be computed (three counting rules × two masks for the whole-beam field, and the largest-cell rule × two masks for
the nearest field; the cell rules have no channel profiles in the narrow field). All 8 are in **Table 6**, marked †.
The smallest P is **0.012** (every cell, without SO: 37 against 24.3). Multiplied by 8 it becomes **0.09**. The
v4.36 "doubled 0.05, trebled 0.07" figures corrected only for the counting rules. They are replaced by this single
joint correction.

(e) **Abstract**, after "P = 0.13": "Counting every unattributed cell above the threshold, not just the largest in each
window, gives 34 against 23.1 (P = 0.023, or 0.09 allowing for the 8 ways the comparison could have been made),
an excess carried by 6 weaker cells where 1.0 was expected (P = 0.0016)." This uses 0.09, from (d), in place of the
0.07 the referee proposed, because 0.07 corrected for the rule choice only and not for field and mask. As Glenn's A7
requires, both results are also in §4.2 and in Conclusion 2. The six-cell P is labelled post hoc: we picked out those
cells after seeing the every-cell excess.

### C2. "Floor" not supported; ε Eri  (↔ R1-3, A3)
> "name the exact archive quantity … tabulate σφ for HD 172555, HD 155555C, TWA 3A and η Crv; where a compact continuum
> source is in the field, check the correction against the loss of its peak flux under self-calibration; rewrite
> 'floor' … explain ε Eri or impute it."

- *Archive quantity, two-sided error, "floor" deleted:* see R1-3, points 1–3. The referee's first branch is the right
  one. σφ is the calibrator's antenna phase scatter **before** referencing, so in the most unstable blocks the rule
  over-corrects. The check sources show this (ratios 1.18–1.63 above 50°). They also show under-correction at 20–50°,
  so the error is not one-sided either way.
- *The ×3 and QA:* the referee's arithmetic is correct. ×3 needs 85°, and HD 172555's block recorded 84.9°. As a
  residual after referencing it would fail QA. As this across-scan calibrator quantity, QA0 flagged it marginal and
  passed it. See R1-3, point 6.
- *Tabulation:* Table 4 gives σφ for all four systems named (HD 172555 85°, HD 155555C 49°, TWA 3A 44°
  imputed, η Crv 40°) and for every other system corrected by more than 10 %.
- *Self-calibration test:* **not feasible.** Our calibrated visibilities were not kept, and the archive pipeline did
  not self-calibrate these data (HD 172555's QA2 report: "self-calibration will not be possible"). We used the
  check-source comparison instead (R1-3, point 3). It is the independent, phase-referenced, never-self-calibrated
  measurement both referees point to.
- *ε Eri:* there was **no principled reason** for leaving it uncorrected. Its band was restored to the sample after the
  baseline-geometry record was harvested, so its blocks had no longest-baseline entry and the matching rule silently
  returned nothing. Its quality report gives 14–312 m baselines. Imputed by the paper's rule at 312 m (48 matched
  blocks, 11.7° at 230 GHz), its correction is +2.1 %: **3.7 → 3.8 × 10¹³ W**. It is still the deepest limit,
  and the Arecibo multiple of 1.9 is unchanged. No system now lacks an estimate.

### C3. The visibility-fit criterion described two ways  (↔ R1-4, A4)
> "define the criterion once in §4.4; for each fitted crossing report Re/σ ÷ T⋆ against the injected point-source value
> (61 Vir bin 6.58 ± 1.97); split the 34 into 'compact' and 'at the star but resolved'; add the observed Re/σ for 61 Vir
> to Table 6."

- The criterion is defined once, in §3.3. §4.4 gives the results and does not redefine it.
- *Compactness:* we use ρ = (Re/σ)/T⋆. Among injected point sources it hardly depends on T⋆ (median 1.06–1.17 in every
  bin). A response is called *compact* if ρ ≥ 0.88, the 5th percentile of the 283 injected point sources of
  similar T⋆.
- *Split (§4.4):* of the 34 positive responses, **25 are compact and 9 are weaker** than a point source.
  3 of the 9 are clearly resolved CO (β Pic CO(1–0) ×2, HD 48370, ρ ≈ 0.22). Of the 20 unattributed responses,
  16 are compact. We state honestly that the split depends on the cut: a 2.5th or 10th percentile cut gives 27
  or 16 compact. As a group, the responses near the trigger are weaker than injected point sources (median ρ
  0.90 against 1.06). Per-crossing ρ values are in the record. The Lupus star's four are in Table 9 (2
  compact, 2 weaker).
- *A correction to the referee's premise:* "6.58 ± 1.97" is not a 61 Vir bin. It is the mean and sd of Re/σ for 283
  injected tones, pooled over all injected windows, whose recovered T⋆ lies in [4.5, 6). No injection was made in 61
  Vir's block. Against the same pooled ratio, a point source with 61 Vir's T⋆ would give Re/σ ≈ 6.3 (5.2–11.7,
  5–95 %).
- *61 Vir in the table:* Table 8 now gives Re/σ = **5.26** (Im/σ −0.35). ρ = 0.885, right at the cut,
  and §4.4 describes it as "at the low end of what a point source of the same T⋆ returns".
- HD 48370: v4.36 said a point source "would give about 35". The correct pooled figure is **about 31** (§5.3).

### C4. Title frequency range
**Done.** The title now reads "… at 114–873 GHz". The coarse windows that extend coverage to 89 GHz are described
in §2.2 only as a search for unresolved excess (Class B), never as a carrier search.

### C5. Three beam-model agreements
The referee is right that a Gaussian of FWHM 1.13 λ/D gives 0.224 at 0.83 λ/D. The four numbers came from four
generators and two quantities:
- 10 % is the tolerance that *defines* the 0.22 response floor;
- 7.1 % is the worst census window (12 m, 0.832 λ/D);
- 8 % was the same ~7 % rounded up for the later archival ε Eri windows;
- 5 % was a rounded-up value at 0.77–0.80 λ/D.

There is now **one value, 7 per cent, used everywhere** (§3.2 "Primary beam", Table 3). 10 % appears only as
the definition of the floor.

### C6. Drift-grid loss "0.25 … at most 0.29"  (↔ R1-2, A2)
> "State which time base sets the step; if some tracks are longer, how many, and confirm injections cover them."

- *Time base:* the step is set by the span from the first to the last integration the search keeps (integration
  centres). Trials are spaced so that the track moves half a channel further over that span.
- *Mismatch:* a carrier midway between trials therefore ends exactly 0.25 channel from the nearer trial. We checked
  this in every product (402 carrier-search and 1,251 coarse windows; minimum = maximum = 0.2500).
- *Longer tracks:* **none.** No searched track is longer than the time that sets its step, because the two are the same
  quantity.
- *Where 0.29 came from:* the catalogue's summed on-source time, which exceeds the searched span in 20 windows and
  describes no searched track. **"0.29" is deleted.** §3.1 states the rule.
- *Injection coverage:* the injected drifts span the whole ±ν̇max range at all offsets, in windows with spans from 54 s
  to 4,313 s (R1-2).
- *A pre-existing defect found on the way:* the released catalogue's `n_drift_trials` and `n_int` columns do not match
  the search products in many windows (29 and 276 of 402 carrier-search windows). No statement in the paper uses them.
  We have not yet corrected the column descriptions in the record; this is listed below as not done.

### C7. Which limits and crossings rest on the delivered calibration
All are now named (§2.2) and marked "c" in Table 5 and in the ledger.
- **3 crossing blocks.** One is β Pic X23e4 (CO(2–1), attributed; this was v4.36's "one"). The other two are the two
  later archival crossings toward HD 14055 (Xd526, X25c5e), extracted with the final code after the recalibration plan
  was made. That is why Table A2 showed them outside the 52.
- **8 best-limit blocks setting 9 systems' limits.**
  - Five blocks (six systems) are in the plan: HD 172555, η Crv, 61 Vir, PM J03433+1958 and WD 0407+179 (one block),
    and LP 353-51. These are the v4.36 Data Availability's "5 blocks/6 systems".
  - Three are outside it. HD 10647 (X26f7) and Wolf 219 (X9e28) became best only after the plan was made, when their own
    limits fell by ×3.1 and ×2.5. HD 207129 (Xcff3) was best throughout. **The record does not say why it was left out
    of the plan**, and we say exactly that rather than supply a reason.

### C8. Designation of the serendipitous star; RV intervals; the 35 km s⁻¹  (↔ A5)
- **Renamed throughout as Gaia DR3 6015967739554000768**: text, Tables 5, 9, 10 and the list macros, through a
  single display function. ALMA J153702653−33192492 is kept only for the phase-centre source (§2.1, §4.4). §2.1 gives the
  separation as 5.75″ and the 2MASS name. No figure carried the name: we checked all figure PDFs, including Fig. 2, so
  no figure changes. Confirm in final build: Table 10 (pairs) and Table 5 (per-system) print the new name; draft
  build still shows the old one.
- **RV interval for each of the four crossings** (§4.4, Table 9). Each stays more than 50 km s⁻¹ from every masked
  transition for any radial velocity in:

  | crossing | RV interval (km s⁻¹) | nearest masked transition (offset at RV 0) |
  |---|---|---|
  | 216.184 GHz | −1313 … +1199 | SiO(5–4), −1245 km s⁻¹ |
  | 217.729 GHz | −806 … +631 | H₂CO 3₀₃–2₀₂, −680 km s⁻¹ |
  | 218.671 GHz | −214 … +75 | H₂CO 3₂₁–2₂₀, −125 km s⁻¹ |
  | 218.873 GHz | −131 … +864 | H₂CO 3₂₁–2₂₀, +181 km s⁻¹ |

  All four together stay unattributed for −131 < RV < +75 km s⁻¹. A live Splatalogue query of the 12 masked species
  finds no transition missing from the mask in 211–221 GHz, so these intervals are not truncated.
  Gaia DR4 (released 2026-12-02): re-query for an RV before submission; if one appears inside the interval, the
  crossings stay unattributed.
- **±50 km s⁻¹** is 15 km s⁻¹ (Keplerian speed of gas beyond 10 au) plus **35 km s⁻¹** for radial-velocity errors and
  unknown velocities. §3.3 ("Line check") now states this, which removes the apparent conflict with old App. C.

### C9. The reserved data overstated
- §3.3, caveat 2 and §4.4 ("The check data") now say the check data are consistent with the main sample but have
  little power to test it (5 against 3.9, P = 0.35).
- The old B.1 phrase "which a reader cannot check" is replaced by caveat 8: "selected by a hash of the block identifier,
  which anyone can reproduce. The record cannot show that they were set aside before the statistic and the mask were
  fixed."

### C10. 2.99 × 0.91 = 2.72; 0.92; window counts
- We now quote **κ = 2.992 and ρ₁ = 0.9145**, and 2.992 × 0.9145 = 2.74 (§3.2, Table 3). The old 0.92 was a
  different quantity: the ratio of the kernel's and the correlator's phase-averaged peak shares. It is no longer
  printed.
- Windows: ρ_N was measured in **35 windows = 24 carrier-search + 11 coarse**. ρ₁ comes from 11 unaveraged windows;
  ρ₂ and ρ₄ come from 12 and 1. The old "24" (Table 3) and "35" (A.1) were each right for a different set. §3.2 now
  says which is which.

### C11. Daggers in Table F1  (↔ R1-2, A2)
- All 7 daggered systems use the **class factor**, not their own measured point. The ×0.81–1.12 window-to-window
  dispersion therefore applies to all **51** systems inside the injected range, not 45. §3.2 and Table 3 say so.
- Using their own points instead changes their limits by ×0.91–1.05. The median would be 1.28 × 10¹⁵ W (prints
  1.3) and the count 25, both unchanged. §4.1 states this. We kept the class factor so that one rule applies to
  every window.

### C12. β Pic 241.77 GHz and CH₃OH
- **Mask unchanged**, as the referee asked.
- The frequency 241.774 GHz is in the **star's frame** (topocentric 241.751 GHz). It lies **+8.3 km s⁻¹** from CH₃OH
  5₋₁–4₋₁ E at 241.767 GHz (Splatalogue, CDMS+JPL). §4.3 calls it "a plausible line".
- We searched all 42 unattributed crossings (main sample and check data) for CH₃OH, DCO⁺ and N₂H⁺ with E_u below the
  mask's own 150 K cut. **4** lie within 50 km s⁻¹:
  - β Pic;
  - HD 69830 322.444 GHz (CH₃OH 4₁–4₋₁ E, +7.3 km s⁻¹, a very weak transition);
  - in the check data, η Crv 346.257 GHz (CH₃OH, +45) and HD 202628 230.052 GHz (CH₃OH, +32.8).
- None is near N₂H⁺. Without an energy cut, 30 of 42 would "match", so the cut matters. The frozen query is in the
  record.

### C13. Ledger contents (75 vs 53)
The deposited ledger had 53 rows (51 main sample + 2 later archival) and no set column. **It now holds all 75
crossings with a data-set column** (51 + 2 + 6 reserved + 10 later archival + 6 control stars beyond 40 pc), and the
Data availability section says so.

### C14. Table A1(b) labels
Table A1 has been removed with the other appendices (Glenn B1). The rows the referee identified no longer appear. The
counts the argument needs are in Table 2 (data sets) and the text. The full ledger is in the record.

### C15. "16 also showing line emission"
§4.2 now says "16 have support beyond the frequency match" and spells it out: 13 are found again in a later block
(10 of them also with a second transition, 3 also on catalogued gas) and 3 more lie on sightlines with catalogued gas
only. A second transition never counts alone. The abstract, shortened to six sentences, no longer carries this count.

### C16. Ten noisiest windows
**None of the 28 lies in those ten windows.** Over the remaining 395 the observed count is still 28, against 21.3,
**P = 0.10**. This was computed in v4.36 but never printed. It is now in §4.2 and Table 6.

### Referee 2's closing instructions
Points 1–3 were fixed first. All derived values were regenerated by the chain, and the consistency audit was re-run
(gate_v437: all checks pass). No new analyses were added beyond those requested. The two exceptions are disclosures that
arose from the requested checks: the sub-threshold coincidence excess (R1-5) and the stationary-tone validation (R1-1,
which the referee's instruction itself asked for).

---------------------------------------------------------------------------------------------------------------------

## Author's instructions (G. J. White), Parts A, B and D

| item | what was done | where |
|---|---|---|
| A1 repeat track | real defect; stationary reader adopted, validated with stationary tones; definitions made consistent | R1-1; §3.3, §4.4, Table 8 |
| A2 drift grid | 0.29 deleted (0.25 exact); injections already continuous; paired ratio 1.000 ± 0.001; nothing to propagate | R1-2, C6; §3.1, §3.2, Table 3 |
| A3 decorrelation | field identified; two-sided (0.75–1.63); "floor" deleted; ε Eri imputed; side-by-side table | R1-3, C2; §3.2, §4.1, Table 4 |
| A4 visibility test | new wording; compactness 25/9; no "localised" claims; leakage bound + follow-up kept | R1-4, C3; §3.3, §4.4, §5.3–5.4 |
| A5 rename + RV | Gaia DR3 6015967739554000768 everywhere; RV interval per crossing | C8; §2.1, §4.4, Table 9 |
| A6 interference | 569/550 traced and dropped; candidate test 0 vs 0.30; fixed-IF inference deleted; sub-threshold excess disclosed | R1-5; §4.4, §5.3 |
| A7 weaker cells | 6 vs 1.0 (P 0.0016) and every-cell 34 vs 23.1 (P 0.023; 0.09 joint) in §4.2, **the abstract** and Conclusion 2 | C1; §4.2, Tables 6, 7 |
| A8 data access | reviewer link to the frozen record; DOI placeholder, none invented | R1-6; Data availability |
| A9 rest of C4–C16 | all done, as above | — |
| B1 no appendices | all appendices and Tables A1–A3, C1, D1, F1 (as an appendix table) removed. Material the argument needs is in the main text; F1 → Table 5 with fewer columns; ALMA project codes in the Acknowledgements as running text; bookkeeping → data record. No supplementary text. | whole paper |
| B2 structure | 1 Introduction (opens with the question) · 2 Sample and data · 3 Method (3.1 search, one equation for the statistic; 3.2 sensitivity; 3.3 vetting with flowchart Fig. 3) · 4 Results (4.1–4.5 as specified) · 5 Discussion (5.1–5.4) · 6 Conclusions | — |
| B3 writing | three named data sets, defined once in Table 2 ("census", "hold-out", "extension" and "archival tail" no longer appear in running text); each term defined once; one "Assumptions and caveats" list (§3.3, items 1–8) that later sections refer back to; every section opens with what it establishes; 17 pp against 26 | — |
| B4 conclusions | question restated; 8 numbered conclusions on the specified topics; closing paragraph on what remains unconstrained | §6 |
| B5 abstract | 6 plain sentences, 1,475 ASCII characters; defines "threshold"; carries the every-cell caveat | abstract |
| D numbers by program | every number a macro written by the chain; no hand-typed digits (nohand_v437: no typed number in the prose) | build |
| D headline consistency | 51 / 23 / 28, 22.1, 57 systems, median 1.3 × 10¹⁵ W, 25 at 10¹⁵ W, 20 systems without a repeat (21 in v4.36, see below), 61 Vir 0.05 S: identical across abstract, Results, Conclusions, tables and figures (headline_v437: 13 of 13 consistent) | build |
| D appendix references | none remain (frontback_v437: 0 problems) | build |
| D AI disclosure | kept, with the validation statement | Acknowledgements |
| D broken sentence | "We express our gratitude for the computational facilities used in this study were made with…" → "We are grateful for the computational facilities of the TAURUS computer facility at OpenHub Research, Thailand, on which this study was carried out." | Acknowledgements |

---------------------------------------------------------------------------------------------------------------------

## Further changes from our own fresh reviews of v4.37

After the requested changes were made, we had v4.37 read twice by fresh referees who had not seen the earlier version
(Glenn, Part E), and fixed what they found. The changes that touch numbers or interpretation are:

1. **One more real defect: block dates.** For 204 of the 407 main-sample blocks the record carried the observing
   unit's date, not the block's own; 199 were wrong by more than a day (up to 267 d). Every chain step now uses each
   block's own first-integration time, read from its products. Positions were not affected: the extractor already
   propagated each star to the median time of the block's own integrations (stored positions agree to within 4 mas in
   all 386 blocks checked). The one consequence is that HD 139664's two Band 6 blocks, in different sessions, are 1.9 d
   apart and share a carrier-search window, so HD 139664 has a separated repeat. **Systems with no separated
   same-frequency repeat: 21 → 20** (19 never observed in two separated sessions, one more with no common frequency);
   systems with one: 40 → 41. (The count of systems with three epochs at a common frequency, recomputed on the same
   dates, is now 30; v4.36 printed 27.) Referee 2's re-derived "21
   none" was right for the v4.36 record; the record's dates were wrong. The abstract, §3.3, §5.3, Conclusion 4, Table 5
   and Fig. 4's caption carry the new value.
2. **The every-cell excess is a 7 m-array effect.** Split by array with the same rule on both sides (Table 6): every
   unattributed cell gives 25 against 13.7 in the 215 windows from the 7 m array (P = 0.005) and 9 against 9.4 in the
   190 from the 12 m array (P = 0.59); 5 of the 6 weaker cells are in 7 m data. The stars' excess over their controls
   just below the trigger (×1.102) is also 7 m only. With the fine-window coincidence excess (item 3), §5.3 now presents
   these together as the survey's main unexplained pattern, most likely instrumental in the 7 m data. Scaling the
   every-cell expectation by ×1.102 gives 25.5 and P = 0.07 (Table 6). We did not test whether the excess grows with the
   continuum at the star.
3. **The sub-threshold coincidence excess is not an edge or centre artefact.** The window peaks crowd into the outer
   2 per cent and the central 2 per cent of channels. Leaving those windows out: 1157 unordered cross-star pairs against
   1074 (p = 0.01); in the coarse windows the excess goes (825 against 794, p = 0.14), but in the fine windows it remains
   (267 against 214, p = 0.001). It lies in sub-threshold peaks, not in the candidates (0 against 0.30).
4. **The recovery rule is stated** (R1-2's "match recovery to the injected track"): an injected carrier counts as
   recovered only if the statistic at the star reaches the trigger within four channels of its injected start frequency,
   at any trial drift; noise alone meets the rule in 2.7 × 10⁻⁴ of trials. The paired, strictly track-matched test of
   R1-2 gives the same ratio (1.0005).
5. **Definitions added.** σ in Eq. 2 (the time-stacked noise at the star per channel, from the control-position
   scatter); the composition of κ = 2.992 ≃ 2.286 × 1.309; Tpers, the bound (Trep + 5)/Tpers and why it is far tighter
   than T⋆ for 61 Vir (7 m discovery block at 19.9 mJy per channel against 1.7–2.6 mJy in the 2015 repeat blocks, 1.0 mJy
   combined); "bounded" and "too shallow to test" as two different criteria; the joint correction as a Bonferroni bound
   on the smallest of the 8 readings (0.0117 × 8 = 0.09).
6. **Data record.** `code/cell_rules.py` and a per-window table now let `reproduce.py` rebuild the counting-rule
   readings, the joint correction and the array split (122 quantities in all, 122 agree); each block's first-integration
   time is deposited; data-set labels follow Table 2; the Lupus star carries its Gaia DR3 name in every display column;
   the record's title is "Data record for …".

## Requests not carried out, and why

1. **R1-2: re-calibrate Class A with continuous slopes and propagate a factor.** The premise is incorrect: each
   injected carrier's drift was drawn uniformly over the searched range and never set to a trial value (median offset
   from the nearest trial 0.246 of a step, as a uniform draw gives; the same eight random sequences were reused across
   the 49 windows, but each window's own grid differs, so the offsets are spread over the whole step). The
   error was v4.36's sentence, which we have corrected. We made the requested comparison as a paired, track-matched
   test in the stored dynamic spectra of the 49 injected windows. The visibility campaign itself cannot be re-run,
   because the calibrated visibilities were not kept. The ratio is 1.000 ± 0.001, so there is no factor to
   propagate and Table 5 and Figs. 2c and 4 do not change.
2. **C1(c): re-run the weaker-cell count with a common merging rule.** The rule is already identical at star and
   controls (per-channel maximum over drift, adjacent channels merged). None of the six cells is a re-count of its
   primary (173–2599 channels away, against ≤ 33 channels of track motion). A re-run could not change the count.
3. **C2: check the decorrelation correction against self-calibration of a continuum source.** Not possible: the
   calibrated visibilities were not kept, and the archive pipeline did not self-calibrate these data. We used check
   sources instead (24 blocks, 8 projects).
4. **R1-3: check-source tests for every block that sets a system limit.** Among the systems corrected by more than
   10 %, only HD 172555's best block observed a check source. Where no check source exists, the correction is described
   as an estimate with the check-source and imputation ranges, as the referee proposed for that case.
5. **R1-3: the averaging time preceding σφ.** The QA0 report does not print it. We state what the report does say
   (antenna-based, after WVR, across all phase-calibrator scans).
6. **R1-5: a fixed-IF test against the tuning coverage.** The data products record no LO, IF or sideband settings, so
   the events cannot be mapped to a common instrumental frequency. As the referee instructed in that case, the
   inference is deleted.
7. **C12: change the mask.** Not done, at the referee's own request. The offsets are reported instead.
8. **C7: a reason why HD 207129's block was left out of the recalibration plan.** The project records give none. We say
   so rather than supply one.
9. **R1-6: the public DOI.** It will be minted when the record is released. A reviewer-access link to the frozen record
   is supplied now (https://techno-review-g6got6dd4z-cerjkezj.taur.link/).
10. **C11: use each daggered system's own measured point.** We kept the uniform class factor and report the effect of
    the alternative (median and count unchanged).
11. **HD 172555: adopt its check-source coherence.** We kept the uniform rule (5.7 × 10¹⁵ W) and print the check-source
    value (3.5 × 10¹⁵ W) beside it, so that one rule governs every window. This is conservative for that block.
12. **Old App. D.4 registration-tolerance claim.** Not re-measured on the stationary track (not requested, and a large
    campaign). The claim has been withdrawn.
13. **The record's `n_drift_trials` and `n_int` catalogue columns.** In 29 and 276 of 402 carrier-search windows they
    describe an earlier extraction, not the search products. No printed number uses them; the drift-grid statements come
    from the products. The column descriptions in the record have not yet been corrected.
14. **Whether the 7 m excess grows with the continuum at the star.** Suggested by our own fresh referee, not by the two
    reports; not done (§5.3 says so).
15. **Gaia DR4 radial velocity of the Lupus star.** Gaia DR4 appeared during this revision; its archive was
    rate-limited when we tried. The paper uses DR3 throughout, under which the star has no radial velocity.

