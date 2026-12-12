# FREEZE FILE — analysis rules of the ALMA technosignature search (round 42)

Written 2026-12-09 19:06–19:22Z by r42-F0, BEFORE any computation of round 42. It records the rules as they stand in
the record code (astra-climate `/data/paper_build/r42/work/chain`, branch `i42` at `281fa19`; identical copy in
`/workspace/SETI/paper_20pc/v4.41/chain` — all 35 files cited below verified sha256-identical to `281fa19`). Paths
`code/...` are `ALMA_Technosignatures_40pc/code/...` (the data deposit); other paths are chain-root files. Where a
rule needed a choice that the record does not make (marked **F0-Dn**), the choice is made here, now, before any
result exists. No threshold, mask, counting rule or correction may change after this file is committed; anything
decided later is listed in the paper's subsection "Choices made after seeing the data".

## 1. Thresholds, statistic, grouping, drift, attribution

- **Statistic.** T(x) = max over (drift ν̇, start channel ν) of Σ_t I(x,t,ν+ν̇t)/σ²(t,ν+ν̇t) ÷ [Σ_t 1/σ²(t,ν+ν̇t)]^½,
  noise indexed along the track; σ(t,ν) = 1.4826 × MAD across the 512 control positions at each integration and
  channel, shared by star and controls (`code/search_statistic.py:14-42,57-69`). Continuum removed per integration by a
  65-channel block median; 4 % edge trim (`code/injection_campaign/r2_inj.py:40-41`, the validated port of
  `code/pipeline/search/seti_drift_search_generic.py`). Evaluated at one position at a time, identically at star and
  controls. Channel label = the channel a carrier occupies at the block's first integration.
- **Detection threshold T = 5** (`seti_drift_search_generic.py:45`; groups use T ≥ 5, `r2_inj.py:44,221-236`; the
  pipeline's raw hit list uses T > 5, `:500` — identical for a continuous statistic; recorded, not changed).
- **Limit threshold T = 6** (`r2_inj.py:45,251`): a window's upper limit is the EIRP at which 90 % of injected
  carriers leave an **unattributed group with T ≥ 6** holding a channel within **±2 channels** of the injected start
  (`r2_inj.py:47`). T = 6 was chosen after the data were seen, as the round number above the largest unattributed
  value (61 Vir, 5.95) — a post-inspection choice (§11).
- **Grouping.** Channels whose drift-maximised T ≥ 5 and that are contiguous in channel form one group; the group's T
  is its largest cell, its frequency the start-label frequency of that cell (`r2_inj.py:22-23,221-236`; same event
  rule in `anycell_r36.py:10-12`). Same rule at star and controls.
- **Drift range.** ±ν̇_max with ν̇_max = 12 Hz s⁻¹ per GHz × ν (≡ a = 3.60 m s⁻²) unless the target's planet-based value
  (`SETI_DRIFT_COEFF`, `targets/drift_coeffs.json`) is larger (TRAPPIST-1: 4.00 m s⁻²); trial spacing = channel width
  ÷ span ÷ 2 (`seti_drift_search_generic.py:68-75,454-455`). Searched in the topocentric frame, no regridding.
- **Attribution radius.** ±50 km s⁻¹ about each mask transition, in the star's rest frame (`maskframe_v411.py:110`;
  `code/line_mask.py:12-21,49-59`): ν★ = ν_topo (1 − v_bary/c)(1 + v_sys/c), v_sys from SIMBAD (0 where none; Matrà
  et al. 2017 for β Pic). Trigger-sensitivity rule (visibility campaign only): T ≥ 5 within ±4 channels, any drift
  (`r2_inj.py:46`).

## 2. The line mask: components, when each was set, and the two masks

**When the candidates were first examined.** The search code of 2026-08-30 states that the only crossing produced
to that date was β Pic CO(1–0) (`seti_drift_search_generic.py:79-84`); the earliest dated examination of
non-line candidates is 2026-09-09 (false-alarm repair, "8 → 5 candidates", `continuity/2026-09.md:2553`).
Components set on or before 2026-08-30 are pre-inspection; components first set on or after 2026-09-09 are
post-inspection; no component dates from the interval between.

| | Component | First set | Evidence | Status |
|---|---|---|---|---|
| M1 | 15 transitions of 9 species: CO 1–0, 2–1, 3–2, 4–3, 6–5; ¹³CO 2–1; C¹⁸O 2–1; HCN 1–0, 3–2; HCO⁺ 1–0, 3–2; CS 5–4; CN 1–0; SiO 5–4; H₂CO 3₀₃–2₀₂ | ≤ 2026-08-30 (table already in the continuum line-exclusion step) | `seti_drift_search_generic.py:95-101`; identical in `pipeline/search/earlier/S0830/` (md5 bdd116ab…) and `pipeline/extraction/continuum_map_generic.py:66` | **pre-inspection** |
| M2 | [C I] 1–0 and H30α (hydrogen recombination) | 2026-09-11/12 (v3.42–v3.46) | `continuity/2026-09.md:492,1716` | post |
| M3 | Every transition of the named species in a searched island from one Splatalogue query (E_u ≤ 150 K; recombination lines no E_u cut; each hyperfine component its own entry): adds e.g. ¹³CO 3–2, C¹⁸O 3–2, HCO⁺ 4–3, HCN 4–3 | query 2026-10-06T05:54:41Z (v4.12) | `r11inputs/linelist_v412.json` (`queried_utc`); `maskcat_v412.py:1-30,94,97-111,374-392` (header: added because Band 7 crossings lay near them) | post |
| M4 | SO (all transitions) in the attribution mask; SO 9₈–8₇ lies 1.7 km s⁻¹ from a crossing | 2026-10-31 (v4.29; in the query but outside the mask v4.11–v4.28) | `maskcat_v412.py:16-19,311-330`; `maskpost_r31.py:1-10`; paper caveat `sections41/03_method.tex:538-540` | post |
| M5 | Atmospheric screen: catalogued O₃/H₂O/O₂ lines (`calib_r15.py:283-313`), radius 2 × 31.25 = 62.5 MHz, topocentric, applied to crossings and control maxima alike | 2026-10-19 (r23-screen, count 32 → 31) | `chance_v414.py:614-650`; `r15inputs/calib/calspec_r15.json`; `continuity/2026-10.md:4866` | post |

Application rules, common to every mask and themselves set after inspection (listed in §11): R1 the ±50 km s⁻¹
half-width (first ±50 km s⁻¹ record 2026-09-19, `continuity/2026-09.md:4809`; widening from ±13 km s⁻¹ disclosed
as post hoc at v3.93, `:688`); R2 the stellar frame (attribution was topocentric until 2026-09-26, `:470-497`;
`maskframe_v411.py`); R3 control maxima attributed on the channel they land on, same list, same frame
(`chance_v414.py:47-60,600-612`). The pre-inspection matching rule of 2026-08-30 (within one channel of the line at
the star's velocity AND drift below one trial step, `seti_drift_search_generic.py:86-118`) was defined only for the
star's single peak (`:606-612`), never for control positions, so it cannot define a chance comparison.
**F0-D1:** the masks below differ only in their lists; both are applied with R1–R3.

- **PRE-INSPECTION MASK (main chance comparison):** M1 only — for each of the 15 dictionary frequencies, every entry
  of `r11inputs/linelist_v412.json` of the same species whose rest frequency lies within ±50 km s⁻¹ of it and inside
  a searched island (so a hyperfine group counts whole, as in the full mask); R1–R3; **no M2–M5**. Implementation
  must assert that each in-island dictionary frequency matches its strongest entry to < 1 MHz (`maskcat_v412.py`
  M2 reproduces these frequencies: CO 1–0 115.271202, 2–1 230.538000, 3–2 345.795990; ¹³CO 220.398684; C¹⁸O
  219.560354; CS 244.935556; SiO 217.104980; CN 113.490970; H₂CO 218.222192 GHz).
- **FULL MASK (alternative; used for ALL sensitivity, injections, limits and occurrence):** M1–M5 with R1–R3 = the
  v4.41 adopted mask (`maskcat_v412.MASK`, 111 entries / 53 transitions / 12 species, + screen M5).
- Not mask components (checks that attribute nothing): LSR check (`masklsr_v520.py`), +OCS reading
  (`maskocs_r38.py`), full-catalogue and common-species nearest lines (`lines_r38.py`), CH₃OH/DCO⁺/N₂H⁺ matches,
  image-sideband check (`maskso_v414.py:38-45`). The v4.41 "without SO" reading is not a pre-inspection mask (M2,
  M3, M5 and R1–R3 are post-inspection too); it is retired from the family (§3).

## 3. Counting rules (standard + seven)

Window set: every main-sample fine-channel window read at the star (v4.41: the D-SIGN set, `t1d_family_r39.py`;
round 42: plus the WP-A3 windows that pass). Field readings: *whole beam* = every pointing whose primary-beam
response at the star is ≥ 0.05, weighted by response² (adopted); *nearest field* = the nearest pointing only.
- **Standard counting rule — largest cell | whole beam:** a window counts once if its largest group at the star
  reaches T ≥ 5 and is neither attributed nor screened; expected = Σ_w p_w (1 − a_w) τ_w (p_w control positions whose
  window maximum reaches the trigger, a_w the attributed share measured on the channels the control maxima land on,
  shrunk toward the mean for few exceedances; τ_w the screen survival); P = mean over block resamplings of the
  Poisson tail P(N ≥ obs | rate) (`chance_v414.py`; `code/chance_expectation.py`; `anycell_r36.py:4-8`).
- **Largest cell | nearest field:** the same with the nearest-field reading.
- **Any cell, by window | whole beam:** a window counts once if ANY above-trigger group is unattributed and unscreened.
- **Every cell | whole beam:** every unattributed, unscreened above-trigger group counts; expected = production
  per-window expectation + the controls' extra groups per exceedance × the trigger-rate sum (`anycell_r36.py:9-20`).
- **Family of eight** = these four × mask. v4.41: mask ∈ {with SO, without SO} (`yd_r37.py:195-203`;
  `t1d_family_r39.py:226-241`). **F0-D2 (round 42):** mask ∈ {pre-inspection, full}; same four rules otherwise
  unchanged. Main reading = standard rule with the pre-inspection mask; alternative = standard rule with the full
  mask; both always shown. Family P by minimum-P inside joint simulations (§6), not ×8. 7 m / 12 m split:
  `cell_rules.array_split` (production seeds 3780/3781). All P are labelled exploratory.

## 4. Injection design

**Spectrum domain (record; reused unchanged, plus the WP-A3 windows).** Carrier added to the stored raw dynamic
spectrum at the star (before the baseline), the window's own time sampling and channel response incl. online
averaging N (Hann lag-window response); start channel uniform over channels outside the FULL mask in the star's
frame, sub-channel phase U(−½, ½), drift U(−ν̇_max, +ν̇_max), amplitude f × P_trig with ln f uniform on [ln 1.5, ln 10]
(N = 1) or [ln 0.9, ln 10] (N ≥ 2) (`r2_inj.py:5-28,266-287`; `r2_jobs.py:30-33`). Recovery = REC6 (§1). Fine
channels: **4,000** draws in each system's best window, **1,500** in every other (`r2_jobs.py:30`; 41 × 4,000 +
364 × 1,500 = 710,000); coarse channels: **4,000** in each coarse-only system's best window, **800** elsewhere
(`r2b_jobs.py:31,39`; 23 × 4,000 + 631 × 800 = 596,800). Seeds 40200000 + row (fine), 40230000 + row (coarse),
40240000 + row − 50000 (bright stars) (`r2_jobs.py:32`, `r2b_jobs.py:32,40`). Curve p(f) = A Φ((ln f − μ)/s),
A ∈ [0.3, 1], m90 = exp(μ + s Φ⁻¹(0.9/A)), 300 window bootstraps; c_vis from the 49 visibility windows; UL = E_unit ×
m90 × c_vis; system limit = smallest window UL (`r2_fit.py:1-25`). **WP-A3 windows:** identical; a system's "most
sensitive window" = smallest trigger power E_unit among its included fine windows after re-extraction (ranked before
injection); seeds 42300000 + row (fine), 42310000 + row (coarse), row = `a3_windows.csv` row.
**Visibility domain (WP-A2).** Sign-corrected injector `code/pipeline_signfix/injection/inject_vis_v401.py` into the
calibrated visibilities, several tones per pass (separation ≥ max(4, min(64, n_chan/16)) channels, edge guard as
coded), each with random sub-channel phase and drift U(−ν̇_max, +ν̇_max), at the star's position (mosaic: in every
pointing at its own (l, m), amplitude × that pointing's primary-beam response). Tones whose start lies in the full
mask are not scored. Then the unchanged extraction, 512 controls, search, full mask, grouping; recovery = REC6.
Design: **200 scored carriers at each of 5 powers 0.7, 0.9, 1.1, 1.3, 1.5 × predicted P90** (predicted = the window's
spectrum-domain m90 × c_vis × P_trig), 1,000 per configuration; seeds 42320000 + 1000 × config + 100 × power index
+ pass. Errors: binomial (Clopper–Pearson 68 %). P90_vis by log-power interpolation of the five fractions (the
campaign's estimator). **Correction rule:** if |P90_vis / P90_pred − 1| > 0.10, the window's limit is multiplied by
P90_vis / P90_pred; if 0.9 is not reached at 1.5 ×, the limit is reported as > 1.5 × predicted and flagged.

## 5. Star-free 7 m fields

Main sample = the pre-stated rule `r40inputs_R1/PRESTATED_R1a.md` (sha256
`bf8102ddc6c270dddc45d7fac6cab90da50e92a1940cbefa6c6396c883a7ff64`, incl. Amendment 1 written before any field was
read; the pre-amendment text on hyd has sha256 a1dbbdda…): 7 m only, Band 6/7, single pointing, public, ≥ 1 window ≤
1,000 kHz, extragalactic categories, on-source ≥ 600 s, one EB per MOUS (smallest ASDM, ≤ 8 GB), ascending size,
first 45 (43 processed). Rows 46–73 (Amendment 2, chosen after the 45-field result) are **additional fields**, not
main. **Rule for further fields (WP-B2 step 7), fixed now:** run only if the 95 % block-bootstrap interval of the
above-threshold (T ≥ 5) factor from the 43 fields contains 1.0 and its upper/lower ratio exceeds 2. Candidates: a
new ALMA obscore query taken once on the day step 7 starts (date and file sha256 recorded before any field is
read), criteria 1–3 and 6 of PRESTATED_R1a unchanged, size cap raised to ≤ 30 GB, excluding every MOUS of rows
1–73; order by ASDM size ascending; **at most 200 fields**; stop only at 200 completed or when the step-7 allowance
(48 h wall-clock on the assigned lanes) is used — never on a result. Same code (`pc_window.py`), same positions,
same mask rule as R1a. Reported as a separate row and pooled with rows 46–73 as "additional fields".

## 6. Seeds and simulation sizes

Record (kept so that existing readings reproduce bit for bit): control positions 20260825 (`code/control_positions.py:28`);
chance resampling seed 310, 200,000 resamplings × 20,000 realisations, 20 batches (`chance_v414.py:220-223`);
chancegrid 3420; cell rules 3640, array split 3780/3781 (`code/cell_rules.py:56-57`); t1_lv 3911; t1d family 3915;
phase-centre family 4030 (+1…+4) (`r3_c1_r40.py:42`); R1a block bootstrap 4010 (5,000); visibility injector default
20260924. **New (round 42):** min-P family: 10⁶ joint null simulations (per window: Bernoulli exceedance p_w, one
uniform deciding attribution under both nested masks, screen, secondary groups), seed 4242; phase-centre factor
below/above threshold, block-level resampling of the 43 fields, 20,000 draws, seed 4243; per-simulation factor draws
4244; window-dependent noise model for clustering 4246; WP-B1 resampling 4247; injection seeds §4.

## 7. WP-A1: residual coherence of the limit-setting blocks

Blocks: tier 1 = best-window EB of the 19 systems at or below 10¹⁵ W (incl. ε Eri), tier 2 = the other 25 systems of
`sensitivity/system_upper_limits.csv` (list and order: `freeze_r42/a1_blocks.csv`, committed with this file, sha256 667d3c0d817d2a9799e59d18af1374acd9b279a9669e3ce7a00e65dc24a4f2ca), tier 3 = the EB of the best
coarse window of each of the 23 coarse-limit stars (`k1_r41.json`, Ka…UL). Primary occurrence uses best windows only,
so tiers 1–2 are also the blocks that matter for it. Minimum: tier 1. Per block: delivered calibration + flags; one
round of **phase-only self-calibration** (gaintype G, calmode p, **solint = one solution per antenna per scan**,
spectral windows combined, minsnr 3, delivered reference antenna) on the best compact source in this order: (1) the
star/disc at the star's position, (2) a background source in the primary beam, (3) the check source. "Compact" =
fitted size < 1.5 synthesised beams. Attempt only if the dirty continuum peak (line-free channels, natural weighting)
has **S/N ≥ 10**; if > 20 % of solutions fail minsnr, go to the next source. Coherence **C = A_before / A_after** (dirty
peaks, identical imaging, within one beam of the source), capped at 1; σ_C from the two image r.m.s. Scaled to the
best window's frequency as C^((ν_w/ν_cont)²) (phase error ∝ ν). C **replaces** η_dec in Eq. 3 (UL ∝ 1/η, linear:
the record's power factors are 1/amplitude ratio, `r3_c3_r40.py:62-67`, 1/1.63 = 0.61, 1/0.75 = 1.33). Record antenna
phase r.m.s. **Unverified blocks** (no source passes): keep the calibrator estimate as nominal and carry a one-sided
factor up to **×1.79 below 600 GHz** (α Cen A Band 6, as delivered / published 0.56, `\QhLisRatioSix`; its own
self-calibration gives 7.64 → 12.85 mJy, ×1.68, inside it; `statistics/alpha_cen_self_calibration.csv`) and **×5 at or
above 600 GHz** (Band 10 check source, 0.20 of predicted, `sensitivity/check_source_coherence.csv`); the favourable
side stays ×0.61. Validated and unverified subsets reported separately; ×1.79 is never applied as a correction.

## 8. WP-A3: the 272 windows not read at the star

List: `freeze_r42/a3_windows.csv`, committed with this file (sha256 `28d5fa6784aead8fcf4bda83b09885b32c89fe5ddbfc4cd35ed68b438bcc1ea4`; made by `freeze_r42/f0_lists.py`
from `catalogues/window_sign_response.csv`): 272 windows (71 fine, 201 coarse) in 60 EBs (58 12 m,
2 7 m) toward 32 systems; reason 216 "response below 0.5 at the stored position", 56 "read away from the star and not
re-read". Pilot: the 3 smallest ASDMs that include at least one 7 m and one 12 m EB. Chain: fetch raw ASDM; apply
the delivered calibration and flags (calapply); extract at the star's apparent position (Gaia DR3 propagated with
proper motion and parallax to the block's epoch) with the verified sign convention
(`code/pipeline_signfix/extraction/seti_extract_generic.py`, off-centre test `pipeline_signfix/selftests/offcentre_signtest.py`),
whole-beam field weighting (response ≥ 0.05, weight response²), 512 controls (seed 20260825); search config of §1;
full-mask line check; injections §4; repeat test as in the record. **Drop rule:** raw data or delivered calibration
missing, calibration failure, or more than 55 GB scratch needed after splitting to the needed windows → dropped,
reason recorded in the manifest. No other exclusion.

## 9. WP-A2 configurations

(a) ε Eri six-pointing mosaic, best window A002_Xe539c7_X12189 229.112–230.838 GHz (12 m); (b) off-axis: the Lupus
star (Gaia DR3 6015967739554000768) A002_Xfe62c1_X398 230.775–231.235 GHz (7 m, 5.7″ off centre); (c) four-channel
average: 51 Eri A002_Xb95160_X3e24 229.663–231.387 GHz (12 m, 1.95 MHz channels); (d) occurrence-dominating window:
τ Cet A002_Xba4d35_Xb3a3 229.628–231.469 GHz (7 m; deepest system after ε Eri, so largest best-window q_i at the
quoted powers). Extra configurations only if WP-A2 step 1 finds an array × band × N × (mosaic/off-axis) class holding
the best windows of ≥ 3 tier-1 systems and absent from the 49 windows: add its deepest system's best window; at most 3.

## 10. WP-A5 independent regeneration subset and tolerances

ε Eri A002_Xe539c7_X12189; the next three deepest systems' best-window EBs: τ Cet A002_Xba4d35_Xb3a3 (7 m B6),
HD 69830 A002_X12209f7_X16edb (12 m B7), AU Mic A002_X7d80c7_X15c6 (12 m B6, early cycle); β Pic positive control
A002_Xf5d76d_Xeb8 (CO 1–0 crossing T = 30.77, 115.260326 GHz topocentric); 61 Vir discovery A002_Xc079b5_X82f (T =
5.9466, 346.313811 GHz). Agreement if: per-window median de-drifted noise and P_trig within 5 %; window UL within 10 %
(or inside the record's 5–95 % bootstrap range); crossing T within ±0.2 and frequency within 1 channel; 99th percentile
of control T within ±0.1. Not bit-for-bit (calibrated visibilities not kept). Disagreements are reported, not tuned.

## 11. Decided after the data were seen (for the paper's one subsection)

T = 6 limit threshold; mask components M2–M5 and rules R1–R3; all counting rules and the field-reading choice; the
7 m / 12 m split; the secondary-peak selection; the phase-centre factor model; star-free rows 46–73; F0-D1/D2 above
(made here before any round-42 computation).

---
Footer: added by the commit that follows the one that first committed this file (body = everything above the line).
FREEZE BODY committed on branch i42 (astra-climate /data/paper_build/r42/work/chain) as commit
f176eaea0be30006b542a3db0c3b463099d47981 (author date 2026-12-09T19:22:02Z, commit date 2026-12-09T19:22:14+00:00), parent 281fa19.
sha256 of FREEZE_r42.md as committed in f176eae (body, without this footer):
47ae55876d03f6ce520e7ce643deb9fef7f0a9480b7657d128d54aa15eb1849b
freeze_r42/a3_windows.csv 28d5fa6784aead8fcf4bda83b09885b32c89fe5ddbfc4cd35ed68b438bcc1ea4
freeze_r42/a1_blocks.csv  667d3c0d817d2a9799e59d18af1374acd9b279a9669e3ce7a00e65dc24a4f2ca
freeze_r42/f0_lists.py    915d83121b9106e99807909689852366a0b830e768a9857d86d9eba539c8eb57
Verify: git show f176eae:FREEZE_r42.md | sha256sum
