# Changes from v4.57 to v4.58: every changed sentence and number, with the referee point it answers

## SUMMARY

### REVERT CANDIDATES: NONE REMAINING
Re-running on final text found no change that lacks a referee point or error evidence, and no new error. All 292 change items are classed PT (traced), HUM (same content), ERR or ART (see Counts).

### Revert list from the first pass — all DONE (editorial ruling; the final text)
1. DONE, NEW ERROR [first pass S128], §4.3: "…and the point source fitted along each path lies on the star" (covered Vega, whose fit is not informative) → restored v4.57 sentence "No two of the seven share a receiver baseband frequency, and the point source fitted along the path of each of the six features of the sample lies on the star." (now S129; "statistical" → "of the sample", same set).
2. DONE, REVERT [S129], §4.3: baseband clause restored (same sentence as 1).
3. DONE, REVERT [S094], §4.1: "Two weaker features in the CO band, towards HIP 10679 and HR 1010, are strongest far from zero drift and are as weak as noise features." restored verbatim (now unchanged vs v4.57).
4. DONE, SOFT [S092], §4.1: "more than half" → "13 of 24" (v4.57, unchanged now).
5. DONE, SOFT [S214], §5.4: "a very short observation" → "an observation of about 5 min" (v4.57, unchanged now).
6. DONE, SOFT [S197], §5.3: "and half that in Band 3" restored (now S196; only the citation merge remains).
7. DONE, SOFT [S171], §5.1: "with only two phase-calibrator scans" restored (v4.57, unchanged now).
8. DONE, SOFT [S203], §5.4: "the window that sets the star's limit (other windows need more power)" restored (now S202; "during the observation" dropped, wording only).
9. DONE, SOFT [S246], §7.1: "The comparison is in EIRP, which includes the gain of the transmitting dish." restored (v4.57, unchanged now).
10. DONE, INFO [S226] §6: the fine-channel coverage clause is restored as "The 60 fine-channel systems alone would give 0.56 expected detections and a 57 per cent chance of none." (now S230). **Number change 0.55 → 0.56**: v4.57 printed the best-observation value (0.55). v4.58 prints the every-visit value, \UsFineCombExpTwo (independent recomputation 0.5557 AGREE), so it matches the rest of the §6 paragraph. Point: CL-2.4 C58-REPEATCOMB + editorial. 57 % unchanged.

Cross-check final text → final text (tmpCHG/it_e2r.txt): exactly these 10 edits, plus two caption re-flows of identical text (Table 3 notes, Table 6 caption).

### For the authors' information (traceable, but worth knowing)
- Pure-humanisation deletions that drop small facts which are redundant elsewhere (tables or other sections): "two channels" for HD 139084; Vega T and frequency (→ Table 4); Proxima coarse-only (→ Table 7); α Cen "neither star shows a feature" (→ §4.2 "coarse windows hold no feature"); HD 48370 "about half of the blank-sky positions"; "used for seven limits" and its direction clause in §5.3 (CL-T6).
- ERROR fix against v4.57 in this round: largest coherence correction 4.2 → 4.1 (LP 353-51; E58: v4.57 used the rounded C 0.24, 1/0.2430 = 4.1). New in §5.3 (FIX2-8, panel C; independent check loop3 wording): if the 0.93 flux offset is real, the limits are about 7 per cent too low (v4.57 said only "consistent with that scale"). The abstract's factual edits F-A1 to F-A6 were made after the authors approved it (the authors list).

## Counts (sentence level, macros expanded by TeX)

- v4.57: 472 sentences (body + caption/note prose); v4.58: 436.
- Unchanged (identical text, possibly moved): **242**. Modified: **132**. Deleted: **98**. Added: **62** (total change items 292).
- Classification of the 292 items: ART 3, ERR 1, HUM 90, PT 198.
 - PT = content change traced to a referee point / editorial ruling; HUM = same content reworded, split, merged or moved (GL2/GL3/GL15/CL-3.3/CL-RULES); ERR = factual-error fix; ART = extraction artefact; NEWERR = edit that introduces a factual problem; REV = content change with no point and no error evidence (REVERT candidate); SOFT = precision or explanation dropped in a wording edit, no point (minor revert candidate).

## Every changed number (text, captions, notes, tables, abstract), old → new, with its point

Sources: expanded text of both builds (numdiff.py, full list in tmpCHG/numdiff.txt), table sources cell by cell (tabdiff.py), I's OLD_NEW_r58 + CAUSE_r58 (macro and table-body causes). State at the final text. Unchanged protected numbers (CL-NUM): 1.7e15 W median, 60 systems, 26 Band 7 limits, 1.7 GHz median width, 83 systems, 53 planets, 5.9e14 W, 60 kW, 5,900, 420, 45 drifts, 0.27, Eq. 2 inputs of Tables 6/7 except the rows below, 2,300×, 3.6e13 W ε Eri, α Cen 1.2/1.3e13 W, 11 % Eq. (3).

### A. Values that changed

| # | Where | Old (v4.57) | New (v4.58) | Point / cause |
|---|---|---|---|---|
| N1 | Table 7 G 272-61 A, UL | 1.2 × 10^14 W | 6.0 × 10^13 W | CL-1.2 C58-POSAUD: re-formed at fitted position, loss factor dropped (E, L58-R2, independent recomputation batch 4) |
| N2 | Table 7 G 272-61 A, A | 0.52 | 1.00 | CL-1.2 (loss factor dropped) |
| N3 | Table 5 G 272-61 A, UL / ratio to Arecibo | 12 (×10^13 W) / 5.8 | 6.0 / 3.0 | CL-1.2 |
| N4 | Fig. 1(a) G 272-61 point | 1.15 × 10^14 W | 5.96 × 10^13 W | CL-1.2 (FIG: eirp_context_a_v57 → v58) |
| N5 | §5.1 stars within 5 pc with limits | 15 (in 12 systems) | 16 ("in 12 systems" dropped) | CL-1.2 (G 272-61 B now has a limit) |
| N6 | §5.1 "would need about three times Arecibo" | Proxima only | Proxima and both G 272-61 stars | CL-1.2 |
| N7 | Table 6 ε Eri, Band 6^c / q^c | 10.88 GHz / 0.98 | 10.10 GHz / 0.91 | CL-1.2 POSAUD audit (early ε Eri obs at lower response, applied to the all-window union; L58-R2, independent recomputation b4) |
| N8 | Table 6 β Pic, Band 6 and Band 6^c | 2.90 | 2.88 | CL-1.2 POSAUD factors applied to fine-only columns (W → L, independent recomputation 5a) |
| N9 | Table 4 61 Vir, threshold / found again | 5.37 / 385 | 5.64 / 383 | CL-2.5 C58-INDEP thinning of 7 m positions (N, independent recomputation b2) |
| N10 | Table 3 coarse windows at the stars | 1,255 | 1,259 | CL-1.2 + C58-G272B: the 4 G 272-61 B coarse windows enter after re-forming (blank-sky max < 5, found/expected unchanged; editorial: 1,261 − 2 duplicate TWA 3A rows) |
| N11 | §5.3 largest coherence correction (LP 353-51) | 4.2 | 4.1 | **ERROR** E58 (v4.57 used the rounded C 0.24; 1/0.2430 = 4.1) |
| N12 | Strong features, blank-sky chance (§4.2) | 21–58 of 512 trials ("one in 24 to one in 9") | 5.3–15 per cent (six, sample); 1.7–7.4 per cent (seven with Vega) | CL-2.5 INDEP (positions ≥ 2 beams apart) + CL-2.3 VEGA7 + CG-R42 (reciprocal odds removed); independent recomputation b2 |
| N13 | All-83 coverage, chance of missing all (abstract, §6, §8) | "at most 11 per cent" (best observation only) | "one time in ten" (every visit; 10.3 %) — best-only 11 % now only in the Table 6 caption | CL-2.4 C58-REPEATCOMB + CL-T2 + CG-2.2; FIX5-2 |
| N14 | All-83 expected detections (§6) | 2.1 (best only) | 2.2 (every visit); 2.1 best-only in Table 6 caption | CL-2.4 (independent recomputation b4: 2.151 / 2.117) |
| N15 | Abstract: width searched per star | "less than 2 GHz wide" / (none) | "a median of 6.9 GHz per system" | CL-T1 (stacked condition) + F-A2/F-A5/F-A6 (independent check: 2 GHz true only for fine channels; 6.9 = all-83 median, \UsAllWidthMed) |
| N16 | §4.4 TWA 3A peak as strong | "173 of 400" (disc) | "43 per cent" (disc), new 36 % (smooth), 18 % (observed profile) | CL-2.1 C58-TWANULL (+ FIX4-5); 173/400 = 43 % |
| N17 | §4.4 line flux | "model line at the star 10.6 mJy, against 12.0 mJy observed" (zero drift) | "disc models supply 4.1–7.5 mJy of the 15.7 mJy along the path, leaving 3.3–4.7 times the noise" | CL-2.1 |
| N18 | Table 3 column headers | "Features" / "Strongest" | "T ≥ 5" / "T ≥ 5.5" | CL-T8 (caption/columns say what they mean) |
| N20 | §6 fine-channel systems alone, expected detections | 0.55 (best observation, §5.3) | 0.56 (every visit, \UsFineCombExpTwo; 57 % unchanged) | CL-2.4 C58-REPEATCOMB (independent recomputation 0.5557 AGREE) + editorial ruling |
| N19 | Section numbers | §5.3 coverage, §6.1 exclusions, §6.2 cm, §6.3 next, §7 conclusions | §6, §5.4, §7.1, §7.2, §8 (new §5.3 "How far the limits can be trusted") | GL2/GL11 C58-STRUCT |

### B. Numbers removed from the paper (value unchanged, no longer printed in that place)

| # | Where (v4.57) | Removed | Point |
|---|---|---|---|
| R1 | §3.4, §5.1, §7 | "about 4 × 10^13 W" (ε Eri quoted value; 3.6 × 10^13 W kept) | FIX1-7 (panels B L2, C L5; hygiene ban "which we quote as") |
| R2 | §7 (iii) conclusions | ε Eri planet "about 10^14 W" (kept in §5.1) | CL-T10 |
| R3 | Table 3 caption, Table 7 note | "0.38 arcsec" (G 272-61 position offset) | CL-1.2 / CL-T8 (offset removed by re-forming) |
| R4 | §5.3 → §6 | fine-only coverage "0.55 detections, 57 per cent" — **restored** at final text as 0.56 / 57 % (see N20) | DONE (editorial) |
| R5 | §4.2 | neighbouring thresholds "T = 5.3 and 5.7 … at least one trial in seven" | CL-T3 (one threshold, one count, one expectation, one probability) |
| R6 | §4.2 | "99 of the 384 windows" → "For 99 windows" (384 kept in Table 3 and via 403 − 19) | FIX1-8/FIX1-9 |
| R7 | §4.2 / Table 3 caption | "at most 0.2" coarse expected (Table 3 keeps 0.1–0.2) | CL-T8 / C58-STRUCT |
| R8 | §4.4 | "+492 Hz s^-1" in text (Table 2 keeps it) | CL-T5 |
| R9 | §4.4 | "nearest telluric line is 741 MHz away" | FIX3-4 (NONSPEC vetting checklist → one sentence of results) |
| R10 | §4.4 | 11-day-earlier observation "T = 5.5 on a path sloping at +92 Hz s^-1" (11 days kept) | CL-T5 + FIX1-1 (one sentence restored) |
| R11 | §4.4 | "one of 364 searched windows that cover a CO line" (trials context) | FIX2-4 (panel C M2; CL-T5 "a trials factor") |
| R12 | §4.4 | "15 matched in all three properties" → "15 of 400 disc … 14 of 400 smooth" kept | — (kept; CG-1.2) |
| R13 | §4.3 | Vega "T = 5.67 at 230.703 GHz in a 7 m observation" (Table 4 keeps 5.67 / 230.7027) | HUM (redundant with Table 4) |
| R14 | §4.1 | HD 139084 ring "13 of 24" | **DONE — restored** (unchanged vs v4.57) |
| R15 | §5.4 | PM J03433+1958 "about 5 min" | **DONE — restored** |
| R16 | §5.3 | Band 3 flux scale "half that" | **DONE — restored** |
| R17 | §4.1 | HIP 10679 / HR 1010 weak CO-band features | **DONE — restored** |
| R18 | §4.3 | baseband statement + six-feature position clause | **DONE — restored** |
| R19 | §5.1 | "in 12 systems" (stars within 5 pc) | HUM (CL-1.2 sentence rewrite) |
| R20 | Table 1 | comparison-star row: 47 EBs, 71 / 127 windows, 22 stars, 22 h | FIX2-3 (consequence of CL-2.2 C58-W99; deposit keeps it) |
| R21 | Table 3 | "Other observations" row 115 / 11 / 0.0–13.4 / 0 / 0.0–1.4; "Comparison stars" row 67 / 2 / 0.1–5.6 / 0 / 0.0–0.6 | CL-2.2 C58-W99 (rows that cannot fail; deposit keeps them) |
| R22 | §5.2 (old) coherence | per-star coherence sentences ("seven limits" with predicted coherence) | CL-T6 (three sentences + bracket; 1.15, 1.18, 3.8 kept) |
| R23 | §4.4 | "We counted a simulation as matching … T = 6.3 … T0 no larger than 2.5" (definition → one clause) | FIX3-4 |

### C. New numbers

| # | Where (v4.58) | New | Point |
|---|---|---|---|
| A1 | Abstract, §6, §8 | 1.9 × 10^15 W (95 % exclusion of universal hosting, every visit) | CL-2.4 C58-REPEATCOMB (independent recomputation b4: 1.85e15 combined) + CL-ABS [X] |
| A2 | §6, §8, abstract | "about three-quarters … in coarse channels" (was "nearly three-quarters … coarse windows" in §5.3 only) | CL-SUM2 (coarse share wherever quoted) |
| A3 | §5.3 | 1.5 × 10^15 W (median with C = 1) | CL-1.3 C58-BRACKET (independent recomputation) |
| A4 | §3.2 | TRAPPIST-1 b 4.0 m s^-2, outside the range 29 % of each orbit; Mason ±4 Hz s^-1 per GHz × 3; Sheikh+19 about 17 times wider | CL-3.1 C58-DRIFT |
| A5 | §3.3 | 7 m neighbouring positions 0.17 beams apart; positions ≥ 2 beams | CL-2.5 C58-INDEP |
| A6 | §3.3 | without SO lines 33 (not 31) at T = 5 and 7 (not 6) at T = 5.5 | FIX1-3/FIX2-2 (panels B L1, C L1; independent check P), relates CL-1.4 |
| A7 | §3.1 | stars within 10 pc formed within a tenth of a beam; ε Eri and τ Cet early obs a quarter to a third of a beam | CL-1.2 C58-POSAUD audit |
| A8 | §3.5, Table 4 | orbit radii from a half-day period to 1.2 × widest; stellar mass ±10 %; M★ column 0.94, 0.79, 2.33, 1.77, 1.10, 2.15 (HD 61005 —) | CG-3.1 C58-ORBCFG |
| A9 | §4.1 | three SO/SiO features; HD 161868 not returned in seven later observations | CL-1.4 C58-NONCO |
| A10 | §4.2 | 403 fine windows, nineteen line-dominated (→ 384) | FIX1-9 (panels B, C) |
| A11 | §4.4 | all 43 antennas; point source 0.7 ± 0.09 beams WNW; zero-drift line 0.9 beams WSW; image frequency 82 MHz from 13CO(2–1) | CL-1.1 C58-TWAANT (authors' approval; VA) + FIX4-4 |
| A12 | §4.4 | 43, 36, 18 per cent (band-wide line + noise); 4.1–7.5 of 15.7 mJy; 3.3–4.7 σ | CL-2.1 C58-TWANULL |
| A13 | §5.3 | limits about 7 per cent too low if the 0.93 flux offset is real | FIX2-8 (panel C) + independent check loop3 E1 |
| A14 | Table 6 caption | 2.1 expected / 11 % (best observation), 2.2 / one time in ten (every visit) | FIX5-2/FINALPASS-4 + CG-2.2 |
| A15 | Table 7 note | G 272-61 B limit 5.9 × 10^13 W | CL-1.2 (independent recomputation b4 5.86e13) |
| A16 | §2 | Band 3 84–116 GHz, Band 6 211–275 GHz, Band 7 275–373 GHz | FIX1-12 (NONSPEC jargon) |
| A17 | §6 | Eq. (3) "from all its windows (q^c in Table 6 and q in Table 7)" (value 11 % unchanged) | FIX4-6 (panel A) |
| A18 | §4.4 | "15 of 400 disc … 14 of 400 smooth" (values unchanged, now one clause with the timing) | CG-1.2 + final text |

### D. Table bodies, one line per changed cell (from the .tex sources)

- Table 7 (tab_coarse) G 272-61 A: A 0.52 → 1.00; UL 1.2e14 → 6.0e13 W — CL-1.2.
- Table 5 (tab_nearby) G 272-61 A: UL 12 → 6.0 (×10^13 W); ratio 5.8 → 3.0 — CL-1.2.
- Table 6 (tab_persys_a) ε Eri: Band 6^c 10.88 → 10.10; q^c 0.98 → 0.91 — CL-1.2 POSAUD audit.
- Table 6 (tab_persys_a) β Pic: Band 6 2.90 → 2.88; Band 6^c 2.90 → 2.88 — CL-1.2 POSAUD factors.
- Table 6 (tab_persys_b) Vega: no value change (layout strut only).
- Table 4 (tab_peaks): new M★ column (CG-3.1); 61 Vir threshold 5.37 → 5.64, found again 385 → 383 (CL-2.5).
- Table 3 (tab_counts): headers Features/Strongest → T ≥ 5 / T ≥ 5.5 (CL-T8); coarse 1,255 → 1,259 (CL-1.2/C58-G272B); rows "Other observations" and "Comparison stars" removed (CL-2.2); "Bright stars" gets note a (CL-T4); all other cells unchanged (384/31/26.7–35.3/6/2.6–3.5; 143/1/0.0–1.2/1/0.0–0.1; 128/3/3.1/1/0.5).
- Table 1 (tab_datasets): comparison-star row removed (FIX2-3); response note deleted (CL-T7); other cells unchanged.
- Table 2 (tab_nearline): no body change (notes reworded, see S270–S273).
- Figures: Fig. 1(a) G 272-61 point (CL-1.2); Fig. 3 box "Limits and coverage (Sections 5 and 6)" (FIG58-6, independent check loop1 E1 + GL2 renumbering). Others unchanged (FIG).
- Bibliography: + Margot et al. 2021 (AJ 161, 55), + Sheikh et al. 2019 (ApJ 884, 14) — CL-3.1. No other entry changed.

### E. Section titles
§4 "What we found" → "Signals at the stars"; 4.1 "Gas" → "Carbon monoxide"; 4.2 "Faint features: no convincing excess" → "Faint features" (CL-2.3); 4.3 "The strongest features" → "Do the strongest features return?"; 4.4 "A drifting feature towards TWA 3A" → "The feature towards TWA 3A" (CL-2.1); §5 "What we could have seen" → "Limits on transmitter power"; new 5.3 "How far the limits can be trusted" (CL-1.3/CL-T6); 5.4 = old 6.1 "What the limits exclude" → "Which transmitters the limits constrain"; §6 = old 5.3 "How little of the spectrum we covered" → "Frequency coverage and how common transmitters can be"; §7 "What the results mean" → "Comparison with centimetre searches", 7.1 = old 6.2 "The centimetre searches" → "Sensitivity and gain", 7.2 = old 6.3; §8 = old §7 Conclusions. All GL2/GL11 C58-STRUCT unless noted.

## Every changed sentence, in v4.58 reading order (old → new)

Format: `[ID] KIND class — motivation` then OLD/NEW (MOD shows a word diff: [-old-] {+new+}). Section labels are v4.57 → v4.58 headings. Moved-but-identical sentences are not listed. Table bodies are in the numbers section; float text that is a table dump is listed only where its caption/header changed.

### ABSTRACT

- **[S001] MOD PT** — CG-ABS/CL-ABS merged abstract (C58-2, approved by the authors): CL opening question 
 §: ABSTRACT → ABSTRACT 
 OLD: Has ALMA, while observing nearby stars for other reasons, recorded an artificial transmitter? 
 NEW: Has ALMA recorded an artificial radio transmitter while observing nearby stars? 
 DIFF: Has [-ALMA,-] {+ALMA recorded an artificial radio transmitter+} while observing nearby [-stars for other reasons, recorded an artificial transmitter?-] {+stars?+} 
- **[S002] MOD PT** — CG-ABS/CL-ABS merged abstract (CL "including signals that drift" shortened; "found none" merged in) 
 §: ABSTRACT → ABSTRACT 
 OLD: We searched archival spectra of 83 stellar systems within 40 pc for narrowband signals, including signals that drift in frequency as a transmitter on a moving planet would. 
 NEW: We searched archival spectra of 83 stellar systems within 40 pc for narrowband signals, including drifting ones, and found none attributable to technology. 
 DIFF: We searched archival spectra of 83 stellar systems within 40 pc for narrowband signals, including [-signals that drift in frequency as a transmitter on a moving planet would.-] {+drifting ones, and found none attributable to technology.+} 
- **[S003] DEL PT** — CG-ABS/CL-ABS: merged into S002 
 OLD (ABSTRACT): We found none that we can attribute to technology. 
- **[S004] MOD PT** — CG-ABS + F-A3 (FIX2: TWA 3A no longer listed among bright CO features; independent check loop2) 
 §: ABSTRACT → ABSTRACT 
 OLD: The bright features are carbon monoxide, in the disc of β Pic and in clouds along the line of sight. 
 NEW: The bright features are carbon monoxide, in the disc of β Pic and in interstellar clouds. 
 DIFF: The bright features are carbon monoxide, in the disc of β Pic and in [-clouds along the line of sight.-] {+interstellar clouds.+} 
- **[S005] MOD PT** — CG-1.2 + CL-2.1 (C58-TWANULL descriptive); F-A1 ("though rarely at its frequency" deleted, FIX1), F-A3 
 §: ABSTRACT → ABSTRACT 
 OLD: A drifting feature towards TWA 3A lies on the carbon monoxide line of its disc. 
 NEW: Towards TWA 3A, noise on the carbon monoxide line of its disc often gives a peak as strong as the feature found there. 
 DIFF: [-A drifting feature towards-] {+Towards+} TWA [-3A lies-] {+3A, noise+} on the carbon monoxide line of its [-disc.-] {+disc often gives a peak as strong as the feature found there.+} 
- **[S006] ADD PT** — CG-1.2; CG-ABS 
 NEW (ABSTRACT): Carbon monoxide bands are excluded from our limits. 
- **[S007] ADD PT** — CL-2.3 / C58-VEGA7 (CL wording) + F-A4 ("stronger" not "faint", independent check loop2 E3) 
 NEW (ABSTRACT): A few of the stronger features are slightly more numerous than noise predicts, but none returned in the five systems observed again. 
- **[S008] MOD PT** — CL-T1 (CL: "less than 2 GHz wide" stacked condition removed); CG-ABS wording 
 §: ABSTRACT → ABSTRACT 
 OLD: For the 60 systems with limits at high spectral resolution, the median power at which we recovered 90 per cent of injected carriers in each system’s most sensitive window, less than 2 GHz wide, was 1.7 × 1015 W, about 90 times the equivalent isotropic radiated power (EIRP) of the Arecibo planetary radar. 
 NEW: For the 60 systems observed at high spectral resolution, the median power needed to recover 90 per cent of injected carriers, in each system’s most sensitive window, was 1.7 × 1015 W, about 90 times the equivalent isotropic radiated power (EIRP) of the Arecibo planetary radar. 
 DIFF: For the 60 systems [-with limits-] {+observed+} at high spectral resolution, the median power [-at which we recovered-] {+needed to recover+} 90 per cent of injected [-carriers-] {+carriers,+} in each system’s most sensitive window, [-less than 2 GHz wide,-] was 1.7 × 1015 W, about 90 times the equivalent isotropic radiated power (EIRP) of the Arecibo planetary radar. 
 numbers: −['2'] +[] 
- **[S009] MOD PT** — CG-3.2 / CG-ABS ("coarse channels cannot resolve a drift") 
 §: ABSTRACT → ABSTRACT 
 OLD: Towards ε Eri the limit is about twice the Arecibo EIRP, and towards α Cen A and B, observed only with coarse channels that cannot measure a drift, it lies below it. 
 NEW: Towards ε Eri the limit is about twice the Arecibo EIRP, and towards α Cen A and B, from coarse channels that cannot resolve a drift, it is below it. 
 DIFF: Towards ε Eri the limit is about twice the Arecibo EIRP, and towards α Cen A and B, [-observed only with-] {+from+} coarse channels that cannot [-measure-] {+resolve+} a drift, it [-lies-] {+is+} below it. 
- **[S010] DEL PT** — CL-T2 + CL-2.4 (C58-REPEATCOMB finished number replaces "neither excluded nor shown"); CG-2.2 (0.105 not in abstract) 
 OLD (ABSTRACT): Counting only the most sensitive observation at each frequency, the chance of no detections is at most 11 per cent even if every system hosts a continuous, Earth-directed 1015 W carrier at a random frequency in ALMA Band 6, so universal hosting is neither excluded nor shown to be allowed. 
 numbers removed: ['11', '1015', '6,'] 
- **[S011] MOD PT** — CL-ABS coverage statement; F-A2/F-A5/F-A6 (independent check: 6.9 GHz all-83 median per system). [aligner paired with old §5.3 sentence; old abstract had "These limits apply only at the frequencies ALMA recorded" inside S010 block] 
 §: 5.3. How little of the spectrum we covered → ABSTRACT 
 OLD: These limits apply only at the frequencies ALMA recorded. 
 NEW: These limits hold only at the frequencies recorded, a median of 6.9 GHz per system. 
 DIFF: These limits [-apply-] {+hold+} only at the frequencies [-ALMA recorded.-] {+recorded, a median of 6.9 GHz per system.+} 
 numbers: −[] +['6.9'] 
- **[S012] ADD PT** — CL-2.4 (P95 = 1.9e15 W, independent recomputation) + CL-SUM2 (coarse share) + CL-ABS [X] 
 NEW (ABSTRACT): If every system beamed a continuous carrier at us at a random frequency in ALMA Band 6, at least one would have been detected, at 95 per cent confidence, above 1.9 × 1015 W, mostly through coarse channels. 
 numbers added: ['6,', '95', '1.9', '1015'] 
- **[S013] MOD HUM** — CG-ABS wording 
 §: ABSTRACT → ABSTRACT 
 OLD: Most of the millimetre spectrum of even the nearest stars has yet to be examined. 
 NEW: Most of the millimetre spectrum of even the nearest stars remains unexamined. 
 DIFF: Most of the millimetre spectrum of even the nearest stars [-has yet to be examined.-] {+remains unexamined.+} 

### 1. INTRODUCTION

- **[S014] ADD HUM** — sentence split (W: plasma sentence split) 
 NEW (1. INTRODUCTION): The interplanetary plasma hardly broadens such a carrier. 
- **[S015] MOD HUM** — sentence split (same content) 
 §: 1. INTRODUCTION → 1. INTRODUCTION 
 OLD: The interplanetary plasma hardly broadens such a carrier, and broadening in the wind of the host star falls steeply with frequency, so that it is negligible at ALMA’s channel widths (Gajjar & Brown 2026). 
 NEW: Broadening in the wind of the host star falls steeply with frequency and is negligible at ALMA’s channel widths (Gajjar & Brown 2026). 
 DIFF: [-The interplanetary plasma hardly broadens such a carrier, and broadening-] {+Broadening+} in the wind of the host star falls steeply with [-frequency, so that it-] {+frequency and+} is negligible at ALMA’s channel widths (Gajjar & Brown 2026). 
- **[S016] DEL PT** — GL2/GL11 C58-STRUCT: §4–§8 restructure (roadmap) 
 OLD (1. INTRODUCTION): Section 4 answers the first question, Section 5 the second and third, and Section 6 the fourth, together with what the results mean. 
 numbers removed: ['4', '5', '6'] 
- **[S017] MOD PT** — GL2/GL11 C58-STRUCT roadmap; Section 7 → 8 
 §: 1. INTRODUCTION → 1. INTRODUCTION 
 OLD: Section 7 gives the answers in brief. 
 NEW: Sections 4 to 7 take the four questions in turn, and Section 8 gives the answers in brief. 
 DIFF: {+Sections 4 to 7 take the four questions in turn, and+} Section [-7-] {+8+} gives the answers in brief. 
 numbers: −[] +['4', '8'] 

### 2. THE STARS AND THE DATA

- **[S018] MOD HUM** — FINALPASS-6/NONSPEC (primary-beam response gloss); same rule 0.22 
 §: 2. THE STARS AND THE DATA → 2. THE STARS AND THE DATA 
 OLD: A star enters the sample if Gaia DR3 places it within 40 pc with a parallax measured to better than 20 per cent (Gaia Collaboration et al. 2023), if it is brighter than G = 16, and if a public ALMA execution block (EB, one continuous observation) covered its position with a primary-beam response of at least 0.22. 
 NEW: A star enters the sample if Gaia DR3 places it within 40 pc with a parallax measured to better than 20 per cent (Gaia Collaboration et al. 2023), if it is brighter than G = 16, and if a public ALMA execution block (EB, one continuous observation) covered its position at no less than 0.22 of the on-axis sensitivity (the primary-beam response at the star). 
 DIFF: A star enters the sample if Gaia DR3 places it within 40 pc with a parallax measured to better than 20 per cent (Gaia Collaboration et al. 2023), if it is brighter than G = 16, and if a public ALMA execution block (EB, one continuous observation) covered its position [-with a-] {+at no less than 0.22 of the on-axis sensitivity (the+} primary-beam response [-of-] at [-least 0.22.-] {+the star).+} 
- **[S019] MOD HUM** — FINALPASS-6/NONSPEC wording 
 §: 2. THE STARS AND THE DATA → 2. THE STARS AND THE DATA 
 OLD: Further from the pointing centre the Gaussian model of the primary beam no longer describes the beam well. 
 NEW: Beyond that the Gaussian model of the primary beam is unreliable. 
 DIFF: [-Further from the pointing centre-] {+Beyond that+} the Gaussian model of the primary beam [-no longer describes the beam well.-] {+is unreliable.+} 
- **[S020] ADD PT** — FIX1-12 NONSPEC jargon: Band 3/6/7 ranges (new numbers 84–116, 211–275, 275–373 GHz, \Uy macros) 
 NEW (2. THE STARS AND THE DATA): Most windows lie in ALMA Band 3 (84–116 GHz), Band 6 (211–275 GHz) or Band 7 (275–373 GHz). 
 numbers added: ['3', '84–116', '6', '211–275', '7', '275–373'] 
- **[S021] DEL HUM** — GL10 (W: definitional aside removed; medians now name their sample) 
 OLD (2. THE STARS AND THE DATA): Unless we say otherwise, a median refers to this sample. 
- **[S022] MOD HUM** — same fact reworded (PLAN §2: HIP 10679 one clause) 
 §: 2. THE STARS AND THE DATA → 2. THE STARS AND THE DATA 
 OLD: A further system, HIP 10679, has a limit only from coarse channels, because its fine-channel windows lie wholly in the bands around molecular lines that the search leaves out. 
 NEW: A further system, HIP 10679, has fine channels only inside the bands around molecular lines that the search leaves out, so its limit is from coarse channels. 
 DIFF: A further system, HIP 10679, has [-a limit-] {+fine channels+} only [-from coarse channels, because its fine-channel windows lie wholly in-] {+inside+} the bands around molecular lines that the search leaves [-out.-] {+out, so its limit is from coarse channels.+} 
- **[S023] MOD PT** — FINALPASS-5 (panel A: other observations searched the same way; true per NULLEV) 
 §: 2. THE STARS AND THE DATA → 2. THE STARS AND THE DATA 
 OLD: We used 407 observations to look for signals, and 211 others of the same stars to see whether a signal found in one observation returned (Section 4.3). 
 NEW: We used 407 observations to look for signals, and 211 others of the same stars, searched in the same way, to see whether a signal found in one observation returned (Section 4.3). 
 DIFF: We used 407 observations to look for signals, and 211 others of the same [-stars-] {+stars, searched in the same way,+} to see whether a signal found in one observation returned (Section 4.3). 
- **[S024] DEL PT** — CG-2.1 NULLEV (statement now in §6 as event definition); GL10 answer-to-critic sentence removed 
 OLD (2. THE STARS AND THE DATA): Every window that adds to a limit or to the coverage was itself searched for new signals at the star, over all its channels outside the bands around molecular lines, and Table 1 notes which windows of the other observations count. 
 numbers removed: ['1'] 
- **[S025] DEL PT** — CL-2.2 / C58-W99 + editorial FIX2-3 (comparison stars removed from §2/Table 1; other-observation control dropped from Table 3) 
 OLD (2. THE STARS AND THE DATA): Three further samples show what the search finds in data like ours: the other observations of the same stars, more distant comparison stars observed by similar programmes, and public single-pointing observations of extragalactic fields with no nearby star. 
- **[S026] ADD PT** — CL-2.2 / C58-W99 (only the no-nearby-star control remains) 
 NEW (2. THE STARS AND THE DATA): Public single-pointing observations of extragalactic fields show what the search finds where no nearby star can transmit. 
- **[S027] MOD PT** — FIX3-10 NONSPEC gloss "statistical sample" = the 83 systems 
 §: 2. THE STARS AND THE DATA → 2. THE STARS AND THE DATA 
 OLD: For five of them the positions come from the orbit of Akeson et al. (2021) for α Cen A and B, from Hipparcos (van Leeuwen 2007) for Vega and Fomalhaut, and from the orbit of Bond et al. (2017) for Sirius A, anchored on Gaia’s position of Sirius B. These stars have their own limits but are not part of the statistical sample. 
 NEW: For five of them the positions come from the orbit of Akeson et al. (2021) for α Cen A and B, from Hipparcos (van Leeuwen 2007) for Vega and Fomalhaut, and from the orbit of Bond et al. (2017) for Sirius A, anchored on Gaia’s position of Sirius B. These stars have their own limits but are not part of the statistical sample, the 83 systems that meet the rules above. 
 DIFF: For five of them the positions come from the orbit of Akeson et al. (2021) for α Cen A and B, from Hipparcos (van Leeuwen 2007) for Vega and Fomalhaut, and from the orbit of Bond et al. (2017) for Sirius A, anchored on Gaia’s position of Sirius B. These stars have their own limits but are not part of the statistical [-sample.-] {+sample, the 83 systems that meet the rules above.+} 
 numbers: −[] +['83'] 

### 3. WHAT A TRANSMITTER WOULD LOOK LIKE

- **[S028] ADD PT** — FIX1-12 NONSPEC jargon: T defined at first use 
 NEW (3. WHAT A TRANSMITTER WOULD LOOK LIKE): The search statistic T (Section 3.2) is the signal-to-noise ratio of a narrow signal summed along a trial drift. 
 numbers added: ['3.2'] 

### 3.1. The spectrum at the star

- **[S029] MOD PT** — FIX1-12 jargon: dynamic spectrum 
 §: 3.1. The spectrum at the star → 3.1. The spectrum at the star 
 OLD: To search a star we need its spectrum in every integration. 
 NEW: To search a star we need its dynamic spectrum, the spectrum in every integration. 
 DIFF: To search a star we need its {+dynamic spectrum, the+} spectrum in every integration. 
- **[S030] MOD PT** — FIX1-12 jargon: visibilities 
 §: 3.1. The spectrum at the star → 3.1. The spectrum at the star 
 OLD: We start from the calibrated visibilities delivered by ALMA, with the observatory’s flags applied, and process them with casa (CASA Team 2022). 
 NEW: We start from the calibrated visibilities, the correlated signals of each pair of antennas, delivered by ALMA, with the observatory’s flags applied, and process them with casa (CASA Team 2022). 
 DIFF: We start from the calibrated [-visibilities-] {+visibilities, the correlated signals of each pair of antennas,+} delivered by ALMA, with the observatory’s flags applied, and process them with casa (CASA Team 2022). 
- **[S031] MOD PT** — FIX3-10 jargon: phase centre 
 §: 3.1. The spectrum at the star → 3.1. The spectrum at the star 
 OLD: The visibilities of every integration and channel are phased to the star’s Gaia DR3 position, carried forward for proper motion and parallax to the middle of the EB, and averaged. 
 NEW: The visibilities of every integration and channel are phased to the star’s Gaia DR3 position, so that the star lies at the centre of the field, carried forward for proper motion and parallax to the middle of the EB, and averaged. 
 DIFF: The visibilities of every integration and channel are phased to the star’s Gaia DR3 position, {+so that the star lies at the centre of the field,+} carried forward for proper motion and parallax to the middle of the EB, and averaged. 
- **[S032] ADD PT** — CL-1.2 C58-POSAUD (double parallax; §3.1 factual sentences) 
 NEW (3.1. The spectrum at the star): The earliest archive observations already place a star at its position without parallax, and there we form the spectrum at that position. 
- **[S033] ADD PT** — CL-1.2 C58-POSAUD audit result (stars within 10 pc within a tenth of a beam) 
 NEW (3.1. The spectrum at the star): For the stars closer than 10 pc the spectrum is then formed within a tenth of a beam of the star. 
 numbers added: ['10'] 
- **[S034] ADD PT** — CL-1.2 C58-POSAUD audit exceptions (ε Eri, τ Cet early obs, lower response used) 
 NEW (3.1. The spectrum at the star): The exceptions are two early observations of ε Eri and τ Cet, where the star lies a quarter to a third of a beam away and the coverage uses the lower response. 
- **[S035] MOD HUM** — FINALPASS-6 jargon (mosaic "overlapping") 
 §: 3.1. The spectrum at the star → 3.1. The spectrum at the star 
 OLD: ε Eri was observed on 2019 December 22 in a mosaic of six pointings arranged around the star, each 17.4–18.0 arcsec from it, so that the star lies at about a quarter of the peak response of each. 
 NEW: ε Eri was observed on 2019 December 22 in a mosaic of six overlapping pointings arranged around the star, each 17.4–18.0 arcsec from it, so that the star lies at about a quarter of the peak response of each. 
 DIFF: ε Eri was observed on 2019 December 22 in a mosaic of six {+overlapping+} pointings arranged around the star, each 17.4–18.0 arcsec from it, so that the star lies at about a quarter of the peak response of each. 
- **[S036] MOD HUM** — FINALPASS-6/NONSPEC mosaic weighting rewording (same operation; independent check final P "weighting order") 
 §: 3.1. The spectrum at the star → 3.1. The spectrum at the star 
 OLD: The spectra from the six pointings are scaled to the response of the nearest one, 0.27, and weighted by the square of their relative response. 
 NEW: We combine the six pointings, weighting each by the square of its response at the star, and scale the result to the response of the nearest one, 0.27. 
 DIFF: [-The spectra from-] {+We combine+} the six [-pointings are scaled-] {+pointings, weighting each by the square of its response at the star, and scale the result+} to the response of the nearest one, [-0.27, and weighted by the square of their relative response.-] {+0.27.+} 
- **[S037] MOD PT** — FIX3-10 jargon: synthesised beam 
 §: 3.1. The spectrum at the star → 3.1. The spectrum at the star 
 OLD: They lie several synthesised beams from the star, so none of them shares the star’s beam. 
 NEW: They lie several synthesised beams, the angular resolution of the array, from the star, so none of them shares the star’s beam. 
 DIFF: They lie several synthesised [-beams-] {+beams, the angular resolution of the array,+} from the star, so none of them shares the star’s beam. 
- **[S038] MOD HUM** — NONSPEC jargon ("topocentric" → "observed at the telescope") 
 §: 3.1. The spectrum at the star → 3.1. The spectrum at the star 
 OLD: The search runs on the topocentric frequencies delivered by ALMA, and features are compared with lines and with other observations in the star’s frame, using the star’s radial velocity from SIMBAD (Wenger et al. 2000). 
 NEW: The search runs on the frequencies observed at the telescope, as delivered by ALMA, and features are compared with lines and with other observations in the star’s frame, using the star’s radial velocity from SIMBAD (Wenger et al. 2000). 
 DIFF: The search runs on the [-topocentric-] frequencies {+observed at the telescope, as+} delivered by ALMA, and features are compared with lines and with other observations in the star’s frame, using the star’s radial velocity from SIMBAD (Wenger et al. 2000). 
- **[S039] MOD HUM** — GL10 defensive aside on Lupus velocity choice removed (fact kept in Table 2 note a) 
 §: 3.1. The spectrum at the star → 3.1. The spectrum at the star 
 OLD: We place them at zero barycentric velocity, where the line bands still cover the cloud line towards the Lupus star (Table 2), and any other velocity within those bands would barely change the masked share of their windows. 
 NEW: We place them at zero barycentric velocity (Table 2). 
 DIFF: We place them at zero barycentric [-velocity, where the line bands still cover the cloud line towards the Lupus star-] {+velocity+} (Table [-2), and any other velocity within those bands would barely change the masked share of their windows.-] {+2).+} 
- **[S040] MOD PT** — FIX1-12 jargon: self-calibration 
 §: 3.1. The spectrum at the star → 3.1. The spectrum at the star 
 OLD: The exceptions are 51 Eri, self-calibrated on a compact source in the field, and κ CrB, whose coherence is predicted from the calibrator’s phase scatter. 
 NEW: The exceptions are 51 Eri, self-calibrated (its antenna phases solved on a compact source in its own field), and κ CrB, whose coherence is predicted from the calibrator’s phase scatter. 
 DIFF: The exceptions are 51 Eri, self-calibrated {+(its antenna phases solved+} on a compact source in [-the field,-] {+its own field),+} and κ CrB, whose coherence is predicted from the calibrator’s phase scatter. 

### 3.2. Trial paths

- **[S041] MOD ART** — pdftotext of equation; no change 
 §: 3.2. Trial paths → 3.2. Trial paths 
 OLD: The search statistic at position x is  2 P t I(x, t, ν + ν̇t) σ (t, ν + ν̇t) T (x, ν) = max ,  P  ν̇ 2 (t, ν + ν̇t) 1/2 1 σ t 
 NEW: The search statistic at position x is  2 P t I(x, t, ν + ν̇t) σ (t, ν + ν̇t) T (x, ν) = max , P   ν̇ 2 (t, ν + ν̇t) 1/2 1 σ t 
 DIFF: The search statistic at position x is  2 P t I(x, t, ν + ν̇t) σ (t, ν + ν̇t) T (x, ν) = max , [--] P  {++} ν̇ 2 (t, ν + ν̇t) 1/2 1 σ t 
- **[S042] ADD PT** — CL-3.1 C58-DRIFT (reason for the limit: Mason+25 ×3) 
 NEW (3.2. Trial paths): The range is the ±4 Hz s−1 per GHz that Mason et al. (2025) used for ALMA, widened by a factor of 3. 
 numbers added: ['4', '1', '2025', '3'] 
- **[S043] MOD PT** — CL-3.1 C58-DRIFT (TRAPPIST-1 b 4.0 m s^-2, 29 % of orbit; scope widened from HZ planets to all planets) 
 §: 3.2. Trial paths → 3.2. Trial paths 
 OLD: The range also covers the spin of an Earth-like planet, the orbits of every known habitable-zone planet in the sample, and zero drift. 
 NEW: It covers the spin of an Earth-like planet, zero drift and every known planet in the sample except TRAPPIST-1 b, which reaches about 4.0 m s−2 and leaves our range for about 29 per cent of each orbit. 
 DIFF: [-The range also-] {+It+} covers the spin of an Earth-like planet, [-the orbits of-] {+zero drift and+} every known [-habitable-zone-] planet in the [-sample,-] {+sample except TRAPPIST-1 b, which reaches about 4.0 m s−2+} and [-zero drift.-] {+leaves our range for about 29 per cent of each orbit.+} 
 numbers: −[] +['1', '4.0', '2', '29'] 
- **[S044] ADD PT** — CL-3.1 (cite Sheikh+19 recommendation, Margot+21) 
 NEW (3.2. Trial paths): Sheikh et al. (2019) recommend a range about 17 times wider (see also Margot et al. 2021). 
 numbers added: ['2019', '17', '2021'] 
- **[S045] MOD HUM** — "in all" wording 
 §: 3.2. Trial paths → 3.2. Trial paths 
 OLD: In the ε Eri window the drifts reach 2.8 kHz s−1 either way, in 45 steps, and Fig. 4(b) shows one trial path, drawn by a synthetic carrier added to the dynamic spectrum. 
 NEW: In the ε Eri window the drifts reach 2.8 kHz s−1 either way, in 45 steps in all, and Fig. 4(b) shows one trial path, drawn by a synthetic carrier added to the dynamic spectrum. 
 DIFF: In the ε Eri window the drifts reach 2.8 kHz s−1 either way, in 45 [-steps,-] {+steps in all,+} and Fig. 4(b) shows one trial path, drawn by a synthetic carrier added to the dynamic spectrum. 
- **[S046] MOD HUM** — FINALPASS-2/7 wording 
 §: 3.2. Trial paths → 3.2. Trial paths 
 OLD: A run of neighbouring start channels with T ≥ 5 is one feature, placed at its largest value. 
 NEW: Adjacent start channels with T ≥ 5 count as one feature, placed at its largest value. 
 DIFF: [-A run of neighbouring-] {+Adjacent+} start channels with T ≥ 5 [-is-] {+count as+} one feature, placed at its largest value. 
- **[S047] MOD HUM** — FINALPASS-2 (slope ≠ drift stated once) 
 §: 3.2. Trial paths → 3.2. Trial paths 
 OLD: The slope we give for a feature is that of the trial path with the largest T . 
 NEW: Its slope is that of its best trial path. 
 DIFF: [-The-] {+Its+} slope [-we give for a feature-] is that of [-the-] {+its best+} trial [-path with the largest T .-] {+path.+} 
- **[S048] MOD HUM** — FINALPASS-2 
 §: 3.2. Trial paths → 3.2. Trial paths 
 OLD: Noise also has a best path, so this slope shows where the search peaked rather than the drift of a source. 
 NEW: Noise also has a best path, so the slope is not a measured drift. 
 DIFF: Noise also has a best path, so [-this-] {+the+} slope [-shows where the search peaked rather than the drift of-] {+is not+} a [-source.-] {+measured drift.+} 

### 3.3. Lines, noise and blank sky

- **[S049] ADD PT** — FIX1-3 (panels B L1, C L1, NONSPEC: SO post-hoc disclosure as a §3.3 rule) – relates CL-1.4; FINALPASS-6 names SO 
 NEW (3.3. Lines, noise and blank sky): Lines of sulphur monoxide (SO) were added to the list after the spectra had been inspected. 
- **[S050] ADD PT** — FIX1-3/FIX2-2 (independent check P: what the SO mask changes, like with like 33/31, 7/6; N macros) 
 NEW (3.3. Lines, noise and blank sky): Without them 33 rather than 31 windows of the statistical sample would reach T = 5, and 7 rather than 6 would reach T = 5.5 (Section 4.2). 
 numbers added: ['33', '31', '5,', '7', '6', '5.5', '4.2'] 
- **[S051] ADD HUM** — sentence split (Müller/Splatalogue citation moved, same content) 
 NEW (3.3. Lines, noise and blank sky): The transitions come from the Cologne Database for Molecular Spectroscopy (Müller et al. 2005), queried through Splatalogue (Remijan et al. 2007). 
 numbers added: ['2005', '2007'] 
- **[S052] MOD HUM** — sentence split 
 §: 3.3. Lines, noise and blank sky → 3.3. Lines, noise and blank sky 
 OLD: From the Cologne Database for Molecular Spectroscopy (Müller et al. 2005), queried through Splatalogue (Remijan et al. 2007), we take the 106 transitions of these species with upper-level energies below 150 K and Einstein coefficients within two orders of magnitude of the strongest of their species. 
 NEW: We take the 106 transitions of these species with upper-level energies below 150 K and Einstein coefficients within two orders of magnitude of the strongest of their species. 
 DIFF: [-From the Cologne Database for Molecular Spectroscopy (Müller et al. 2005), queried through Splatalogue (Remijan et al. 2007), we-] {+We+} take the 106 transitions of these species with upper-level energies below 150 K and Einstein coefficients within two orders of magnitude of the strongest of their species. 
 numbers: −['2005', '2007'] +[] 
- **[S053] ADD PT** — CL-2.5 C58-INDEP (7 m 0.17 beams; thinned ≥2 beams) 
 NEW (3.3. Lines, noise and blank sky): In the 7 m fields neighbouring positions lie only 0.17 beams apart and share much of their noise, so the chances quoted in Section 4.2 use only positions at least two beams apart. 
 numbers added: ['7', '0.17', '4.2'] 
- **[S054] DEL HUM** — FINALPASS-7 (mock-survey rewording; two old sentences → S056) 
 OLD (3.3. Lines, noise and blank sky): To judge the survey as a whole, we let each blank-sky position stand in for the star in every window at once. 
- **[S055] DEL HUM** — FINALPASS-7 
 OLD (3.3. Lines, noise and blank sky): Repeating the whole survey in this way, once for each position, shows how often noise alone gives a result as extreme as that at the stars. 
- **[S056] ADD HUM** — FINALPASS-7 
 NEW (3.3. Lines, noise and blank sky): Each blank-sky position, taken across all windows, gives one mock survey made of noise alone, to compare with the survey of the stars. 

### 3.4. How faint a carrier we could have found

- **[S057] MOD PT** — CL-RULES 2 / FIX1-11 / FINALPASS-2: post-hoc 5.5 disclosure stated once, here (CG-R42 "retain the statement that 5.5 was chosen after inspection") 
 §: 3.4. How faint a carrier we could have found → 3.4. How faint a carrier we could have found 
 OLD: At T = 5.5 the limits would be about 8 per cent lower. 
 NEW: We also count stronger features, at T ≥ 5.5, a level we chose after inspection of the spectra, and at that level the limits would be about 8 per cent lower. 
 DIFF: [-At-] {+We also count stronger features, at+} T [-= 5.5-] {+≥ 5.5, a level we chose after inspection of the spectra, and at that level+} the limits would be about 8 per cent lower. 
- **[S058] MOD PT** — FIX3-10 jargon ("correlator-averaged channels") 
 §: 3.4. How faint a carrier we could have found → 3.4. How faint a carrier we could have found 
 OLD: A narrow carrier leaves on average about half its power in its strongest channel, or nearly three-quarters where the correlator averaged two channels, and the injections include this loss. 
 NEW: A narrow carrier leaves on average about half its power in its strongest channel, or nearly three-quarters where the correlator averaged pairs of adjacent channels before delivery, and the injections include this loss. 
 DIFF: A narrow carrier leaves on average about half its power in its strongest channel, or nearly three-quarters where the correlator averaged [-two channels,-] {+pairs of adjacent channels before delivery,+} and the injections include this loss. 
- **[S059] MOD PT** — GL2 structure: coverage moved §5.3 → §6 
 §: 3.4. How faint a carrier we could have found → 3.4. How faint a carrier we could have found 
 OLD: We average its recovery over unmasked starting frequencies and over constant drifts drawn uniformly across the trial range, and the coverage of Section 5.3 inherits this average. 
 NEW: We average its recovery over unmasked starting frequencies and over constant drifts drawn uniformly across the trial range, and the coverage of Section 6 inherits this average. 
 DIFF: We average its recovery over unmasked starting frequencies and over constant drifts drawn uniformly across the trial range, and the coverage of Section [-5.3-] {+6+} inherits this average. 
 numbers: −['5.3'] +['6'] 
- **[S060] ADD PT** — CG-2.2 C58-EDGE (a): reference frequency, tracks off window stay in count 
 NEW (3.4. How faint a carrier we could have found): Each carrier starts at a frequency drawn uniformly from the unmasked channels, and carriers whose track runs off the window or across a line band stay in the count, so their losses are part of the recovery. 
- **[S061] DEL HUM** — FINALPASS-7 (visibility-injection sentence merged into S062) 
 OLD (3.4. How faint a carrier we could have found): A second set of 9,610 carriers was added to the calibrated visibilities of 49 fine-channel windows and searched exactly as the real data. 
 numbers removed: ['9,610', '49'] 
- **[S062] MOD HUM** — FINALPASS-7; "in mw" symbol reference dropped 
 §: 3.4. How faint a carrier we could have found → 3.4. How faint a carrier we could have found 
 OLD: Nine in ten were recovered at 1.03 times the power needed in the spectrum, both where the correlator averaged pairs of channels and where it did not, and every fine-channel limit includes this factor in mw . 
 NEW: Carriers added instead to the calibrated visibilities, 9,610 of them in 49 fine-channel windows, need 1.03 times the power found from the spectra, whether or not the correlator averaged pairs of channels, and every fine-channel limit includes this factor. 
 DIFF: [-Nine-] {+Carriers added instead to the calibrated visibilities, 9,610 of them+} in [-ten were recovered at-] {+49 fine-channel windows, need+} 1.03 times the power [-needed in-] {+found from+} the [-spectrum, both where-] {+spectra, whether or not+} the correlator averaged pairs of [-channels and where it did not,-] {+channels,+} and every fine-channel limit includes this [-factor in mw .-] {+factor.+} 
 numbers: −[] +['9,610', '49'] 
- **[S063] MOD HUM** — wording ("including the factor above") 
 §: 3.4. How faint a carrier we could have found → 3.4. How faint a carrier we could have found 
 OLD: The multiple mw , measured by the injections, takes a carrier from Etrig to nine recoveries in ten at T = 6. 
 NEW: The multiple mw , measured by the injections, takes a carrier from Etrig to nine recoveries in ten at T = 6, including the factor above. 
 DIFF: The multiple mw , measured by the injections, takes a carrier from Etrig to nine recoveries in ten at T = [-6.-] {+6, including the factor above.+} 
 numbers: −['6'] +['6,'] 
- **[S064] MOD PT** — FIX1-7 (panels B L2, C L5: "which we quote as about 4e13" deleted; hygiene ban) 
 §: 3.4. How faint a carrier we could have found → 3.4. How faint a carrier we could have found 
 OLD: For ε Eri the nine-in-ten point of Fig. 4(d) gives a limit of 3.6 × 1013 W, which we quote as about 4 × 1013 W because of the beam uncertainty discussed in Section 5.1. 
 NEW: For ε Eri the nine-in-ten point of Fig. 4(d) gives a limit of 3.6 × 1013 W (Section 5.1). 
 DIFF: For ε Eri the nine-in-ten point of Fig. 4(d) gives a limit of 3.6 × 1013 [-W, which we quote as about 4 × 1013-] W [-because of the beam uncertainty discussed in Section 5.1.-] {+(Section 5.1).+} 
 numbers: −['4', '1013', '4', '1013'] +[] 

### 3.5. Testing the strongest features

- **[S065] MOD HUM** — FINALPASS-2 pointer 
 §: 3.5. Testing the strongest features → 3.5. Testing the strongest features 
 OLD: Since the slope of a feature only shows where the search peaked, the test concerns a population of carriers that could have produced it. 
 NEW: Since the slope is not a measured drift (Section 3.2), the test concerns a population of carriers that could have produced the feature. 
 DIFF: Since the slope [-of-] {+is not+} a [-feature only shows where the search peaked,-] {+measured drift (Section 3.2),+} the test concerns a population of carriers that could have produced [-it.-] {+the feature.+} 
 numbers: −[] +['3.2'] 
- **[S066] ADD PT** — CG-3.1 C58-ORBCFG (orientation, phase, radius range) 
 NEW (3.5. Testing the strongest features): Orientations are isotropic, phases are uniform at the middle of the discovery observation, and radii are spread evenly in logarithm from the orbit with a period of half a day to 1.2 times the widest orbit that can give the slope. 
 numbers added: ['1.2'] 
- **[S067] MOD PT** — CG-3.1 C58-ORBCFG (stellar mass ±10 %, Table 4) 
 §: 3.5. Testing the strongest features → 3.5. Testing the strongest features 
 OLD: The orbits have random orientations and phases and radii spread evenly in logarithm, and the observatory’s own acceleration is added to each. 
 NEW: Each orbit takes the star’s mass with a 10 per cent spread about the value in Table 4, and the observatory’s own acceleration is added to it. 
 DIFF: [-The orbits have random orientations and phases and radii-] {+Each orbit takes the star’s mass with a 10 per cent+} spread [-evenly-] {+about the value+} in [-logarithm,-] {+Table 4,+} and the observatory’s own acceleration is added to [-each.-] {+it.+} 
 numbers: −[] +['10', '4,'] 
- **[S068] MOD HUM** — FINALPASS-7 wording 
 §: 3.5. Testing the strongest features → 3.5. Testing the strongest features 
 OLD: Each simulated carrier has the strength at which the discovery observation picks it out half the time, where picking out means T ≥ 5.5 within two channels of its path. 
 NEW: Each simulated carrier is given the strength at which the discovery observation would pick it out half the time, with T ≥ 5.5 within two channels of its path. 
 DIFF: Each simulated carrier [-has-] {+is given+} the strength at which the discovery observation [-picks-] {+would pick+} it out half the time, [-where picking out means-] {+with+} T ≥ 5.5 within two channels of its path. 
- **[S069] MOD HUM** — "repeat threshold" term (W) 
 §: 3.5. Testing the strongest features → 3.5. Testing the strongest features 
 OLD: It is found again if the strongest value there lies within two channels of its path and passes the detection threshold for a repeat, the value that noise exceeds in the star’s other observations only one time in twenty. 
 NEW: It is found again if the strongest value there lies within two channels of its path and passes a repeat threshold, the value that noise exceeds in the star’s other observations only one time in twenty. 
 DIFF: It is found again if the strongest value there lies within two channels of its path and passes [-the detection threshold for-] a [-repeat,-] {+repeat threshold,+} the value that noise exceeds in the star’s other observations only one time in twenty. 
- **[S070] MOD PT** — FIX1-12 jargon: telluric, image sideband 
 §: 3.5. Testing the strongest features → 3.5. Testing the strongest features 
 OLD: Each path is compared with those of the other features and with telluric and image-sideband frequencies, since interference would affect every star observed at the same sky or receiver frequency. 
 NEW: Each path is compared with those of the other features and with telluric (atmospheric) frequencies and with image-sideband frequencies, at which a receiver picks up signals from the mirror-image band, since interference would affect every star observed at the same sky or receiver frequency. 
 DIFF: Each path is compared with those of the other features and with telluric {+(atmospheric) frequencies+} and {+with+} image-sideband frequencies, {+at which a receiver picks up signals from the mirror-image band,+} since interference would affect every star observed at the same sky or receiver frequency. 
- **[S071] MOD PT** — FIX3-10 jargon: phase centre 
 §: 3.5. Testing the strongest features → 3.5. Testing the strongest features 
 OLD: An artefact of the correlator or the calibration would be strongest at the phase centre, where most stars lie but no blank-sky position does. 
 NEW: An artefact of the correlator or the calibration would be strongest at the phase centre, the pointing centre of the field, where most stars lie but no blank-sky position does. 
 DIFF: An artefact of the correlator or the calibration would be strongest at the phase centre, {+the pointing centre of the field,+} where most stars lie but no blank-sky position does. 
- **[S072] MOD PT** — CL-2.2 C58-W99 (phase-centre control rests on no-nearby-star fields only) 
 §: 3.5. Testing the strongest features → 3.5. Testing the strongest features 
 OLD: We therefore run the same search at the phase centres of the other observations, the comparison stars and the fields without a nearby star. 
 NEW: We therefore run the same search at the phase centres of the fields without a nearby star. 
 DIFF: We therefore run the same search at the phase centres of the [-other observations, the comparison stars and the-] fields without a nearby star. 

### 3.6. Coarse channels: a search for a steady excess

- **[S073] MOD PT** — FIX3-1 (independent check loop2 E1, panels B/C: TRAPPIST-1 one factor) – split 
 §: 3.6. Coarse channels: a search for a steady excess → 3.6. Coarse channels: a search for a steady excess 
 OLD: Carriers added to the calibrated visibilities of 11 coarse windows need 1.05 times the power found from the spectra, and 1.17 in the averaged coarse windows of TRAPPIST-1, the only coarse windows whose channels the correlator averaged. 
 NEW: Carriers added to the calibrated visibilities of 11 coarse windows need 1.05 times the power found from the spectra. 
 DIFF: Carriers added to the calibrated visibilities of 11 coarse windows need 1.05 times the power found from the [-spectra, and 1.17 in the averaged coarse windows of TRAPPIST-1, the only coarse windows whose channels the correlator averaged.-] {+spectra.+} 
 numbers: −['1.17', '1,'] +[] 
- **[S074] ADD PT** — FIX3-1 (same content, own sentence) 
 NEW (3.6. Coarse channels: a search for a steady excess): For the averaged coarse windows of TRAPPIST-1, the only coarse windows whose channels the correlator averaged, carriers added to the visibilities need 1.17 times the power found from the spectra. 
 numbers added: ['1,', '1.17'] 

### 4. SIGNALS AT THE STARS

- **[S075] MOD PT** — GL2/GL11 C58-STRUCT §4 opening answer to question (i) 
 §: 4. WHAT WE FOUND → 4. SIGNALS AT THE STARS 
 OLD: We found no signal that we can attribute to a transmitter. 
 NEW: ALMA recorded no signal that we can attribute to a transmitter. 
 DIFF: [-We found-] {+ALMA recorded+} no signal that we can attribute to a transmitter. 

### 4. WHAT WE FOUND

- **[S076] DEL PT** — GL2 C58-STRUCT (PLAN: v4.57 opening cut as jargon) 
 OLD (4. WHAT WE FOUND): The features in the spectra are of three kinds: lines of gas, noise, and a few single strong features, none of which passed its detection threshold for a repeat where its star was observed again. 
- **[S077] DEL PT** — CL-2.1 (title/"drifting" removed) + C58-STRUCT 
 OLD (4. WHAT WE FOUND): One drifting feature, towards TWA 3A, lies on the CO line of a disc. 
 numbers removed: ['3'] 

### 4.1. Gas

- **[S078] DEL PT** — C58-STRUCT + F-A3 consistency (TWA 3A not among bright CO features) 
 OLD (4.1. Gas): The bright features are CO in the beam towards the star (Table 2), from its disc or from clouds in front of or behind it. 
 numbers removed: ['2'] 

### 4. SIGNALS AT THE STARS

- **[S079] ADD PT** — CL-2.3 C58-VEGA7 + FIX1-2 (faint/strong consistency in §4 lead, §4.2, abstract, §8) 
 NEW (4. SIGNALS AT THE STARS): The bright features are carbon monoxide, faint features are as common as noise predicts, the few stronger ones are only slightly more common, and none of the strongest returned when its star was observed again. 

### 4.1. Carbon monoxide

- **[S080] ADD PT** — C58-STRUCT + F-A3 consistency 
 NEW (4.1. Carbon monoxide): Every bright feature is carbon monoxide in the beam towards the star, from the disc of β Pic or from a cloud in front of the star or behind it (Table 2). 
 numbers added: ['2'] 
- **[S081] MOD PT** — C58-STRUCT pointer (CL-RULES 2: TWA 3A discussed once, §4.4) 
 §: 7. CONCLUSIONS → 4.1. Carbon monoxide 
 OLD: The drifting feature towards TWA 3A lies on the CO line of its disc. 
 NEW: The feature towards TWA 3A also lies on a CO line and is discussed in Section 4.4. 
 DIFF: The [-drifting-] feature towards TWA 3A {+also+} lies on [-the-] {+a+} CO line [-of its disc.-] {+and is discussed in Section 4.4.+} 
 numbers: −[] +['4.4'] 

### 7. CONCLUSIONS

- **[S082] DEL PT** — CL-T10 (conclusions no longer repeat TWA 3A caveats) 
 OLD (7. CONCLUSIONS): Our simulations of the rotating disc rarely match it, but we chose the properties compared after finding it, so we cannot distinguish it from structure in the resolved CO emission. 

### 4.1. Carbon monoxide

- **[S083] MOD HUM** — wording 
 §: 4.1. Gas → 4.1. Carbon monoxide 
 OLD: In most of these windows the line reaches the threshold for a feature even at zero drift. 
 NEW: Most of these lines reach the threshold for a feature even at zero drift. 
 DIFF: [-In most-] {+Most+} of these [-windows the line reaches-] {+lines reach+} the threshold for a feature even at zero drift. 
- **[S084] MOD HUM** — wording 
 §: 4.1. Gas → 4.1. Carbon monoxide 
 OLD: The circumstellar CO of β Pic (Dent et al. 2014; Matrà et al. 2017) is detected at the star in every EB that covers it. 
 NEW: The circumstellar CO of β Pic (Dent et al. 2014; Matrà et al. 2017) appears in every EB that covers it. 
 DIFF: The circumstellar CO of β Pic (Dent et al. 2014; Matrà et al. 2017) [-is detected at the star-] {+appears+} in every EB that covers it. 

### 4.1. Gas

- **[S085] DEL HUM** — merged into S080 
 OLD (4.1. Gas): The other bright lines come from interstellar clouds. 

### 4.1. Carbon monoxide

- **[S086] ADD HUM** — PLAN §4.1 P2: cloud lines as one argument (GL15/CL-RULES 1) 
 NEW (4.1. Carbon monoxide): The interstellar lines give themselves away in two ways. 
- **[S087] ADD HUM** — same evidence (Dame survey velocities; images) gathered from S088–S090 
 NEW (4.1. Carbon monoxide): Their velocities match those of CO in the Galactic survey of Dame et al. (2001), and the archive images show the emission spreading well beyond the star (Fig. 6). 
 numbers added: ['2001', '6'] 
- **[S088] MOD HUM** — consolidation (same facts) 
 §: 4.1. Gas → 4.1. Carbon monoxide 
 OLD: Towards HD 285968 the line lies at the velocity of the Taurus clouds in the Galactic CO survey of Dame et al. (2001), far behind this nearby star. 
 NEW: Towards HD 285968 the line comes from the Taurus clouds, far behind this nearby star, and returns at the same velocity in all three observations. 
 DIFF: Towards HD 285968 the line [-lies at the velocity of-] {+comes from+} the Taurus [-clouds in the Galactic CO survey of Dame et al. (2001),-] {+clouds,+} far behind this nearby [-star.-] {+star, and returns at the same velocity in all three observations.+} 
 numbers: −['2001'] +[] 

### 4.1. Gas

- **[S089] DEL HUM** — consolidated into S087/S088 
 OLD (4.1. Gas): The archive image shows CO in a strip and patches that extend well beyond the star (Fig. 6), and the line returns at the same velocity in all three observations. 
 numbers removed: ['6'] 
- **[S090] DEL HUM** — consolidated into S087/S091 ("two channels" detail dropped) 
 OLD (4.1. Gas): Towards HD 139084 the line covers two channels at the velocity of the strongest CO in the same survey, at this position near the Galactic plane. 
 numbers removed: ['139084'] 

### 4.1. Carbon monoxide

- **[S091] MOD HUM** — consolidation; jargon "filters out" 
 §: 4.1. Gas → 4.1. Carbon monoxide 
 OLD: The archive image shows extended positive and negative structure across the field at this velocity, as expected when an interferometer resolves out smooth emission. 
 NEW: Towards HD 139084, near the Galactic plane, the image shows positive and negative structure across the field, as an interferometer gives when it filters out smooth, extended emission. 
 DIFF: [-The archive-] {+Towards HD 139084, near the Galactic plane, the+} image shows [-extended-] positive and negative structure across the [-field at this velocity,-] {+field,+} as [-expected when-] an interferometer [-resolves-] {+gives when it filters+} out [-smooth-] {+smooth, extended+} emission. 
 numbers: −[] +['139084,'] 
- **[S092] MOD HUM** — consolidation (HD 48370 + Lupus in one sentence) 
 §: 4.1. Gas → 4.1. Carbon monoxide 
 OLD: Towards the Lupus star it lies at the velocity of the Lupus clouds and returns at that velocity in three of its four observations (Table 2). 
 NEW: Towards HD 48370 the emission fills the field, and towards the Lupus star the line of the Lupus clouds returns in three of its four observations. 
 DIFF: Towards {+HD 48370 the emission fills the field, and towards+} the Lupus star [-it lies at-] the [-velocity-] {+line+} of the Lupus clouds [-and-] returns [-at that velocity-] in three of its four [-observations (Table 2).-] {+observations.+} 
 numbers: −['2'] +['48370'] 

### 4.2. Faint features: no convincing excess

- **[S093] DEL HUM** — §4.2 intro sentence (content in §3.3) 
 OLD (4.2. Faint features: no convincing excess): Noise alone can produce a feature that looks like a drifting transmitter, and the blank sky beside each star shows how often. 

### 4.1. Carbon monoxide

- **[S094] ADD PT** — CL-1.4 C58-NONCO 
 NEW (4.1. Carbon monoxide): Other molecules add almost nothing. 
- **[S095] ADD PT** — CL-1.4 C58-NONCO (three SO/SiO features; none in recombination/atmospheric bands) 
 NEW (4.1. Carbon monoxide): Three further features lie in the bands we mask around lines of SO and SiO, and none in those of recombination or atmospheric lines. 
- **[S096] ADD PT** — CL-1.4 C58-NONCO (origin; blank sky gives as many) 
 NEW (4.1. Carbon monoxide): None of the three shows its line in the time-averaged spectrum, and blank sky gives as many in these bands. 
- **[S097] ADD PT** — CL-1.4 C58-NONCO (HD 161868 not returned in seven) 
 NEW (4.1. Carbon monoxide): The strongest, towards HD 161868, did not return in seven later observations. 
 numbers added: ['161868,'] 

### 4.2. Faint features

- **[S098] MOD PT** — Table 3 header: CL-2.2 C58-W99 rows dropped; CL-T4 Vega note a 
 §: 4.2. Faint features: no convincing excess → 4.2. Faint features 
 OLD: Windows Stars, fine Stars, coarse Bright stars Other observations Comparison stars No nearby star 
 NEW: Windows Stars, fine Stars, coarse Bright starsa No nearby star 
 DIFF: Windows Stars, fine Stars, coarse Bright [-stars Other observations Comparison stars-] {+starsa+} No nearby star 
- **[S099] ADD PT** — CG-R42/CL-R42/CL-T3 (one count, one expectation, one probability) 
 NEW (4.2. Faint features): At T ≥ 5 faint features are as common at the stars as on the blank sky beside them. 
 numbers added: ['5'] 
- **[S100] ADD PT** — FIX1-9 (panels B, C: 403 vs 384 reconciliation; N addendum) 
 NEW (4.2. Faint features): Of the 403 fine-channel windows at the stars, nineteen are dominated by a molecular line and are left out of this comparison. 
 numbers added: ['403'] 
- **[S101] MOD PT** — CG-R42 wording (31 vs 26.7–35.3) 
 §: 4.2. Faint features: no convincing excess → 4.2. Faint features 
 OLD: Away from the listed lines, 31 fine-channel windows at the stars contain a feature, no more than the 26.7 to 35.3 that blank sky predicts (Table 3). 
 NEW: Away from the listed lines, 31 of the others contain a feature, where blank sky predicts 26.7 to 35.3 (Table 3). 
 DIFF: Away from the listed lines, 31 [-fine-channel windows at-] {+of+} the [-stars-] {+others+} contain a feature, [-no more than the-] {+where blank sky predicts+} 26.7 to 35.3 [-that blank sky predicts-] (Table 3). 
- **[S102] MOD PT** — FIX1-8/FIX2-3 (99-window range reason as a data fact; CG-R42) 
 §: 4.2. Faint features: no convincing excess → 4.2. Faint features 
 OLD: The range arises because in 99 of the 384 windows only the largest value at each blank-sky position is available, not its frequency, so we cannot tell whether it falls on a line. 
 NEW: For 99 windows only the strongest value at each blank-sky position is known, not its frequency, so blank sky gives a range. 
 DIFF: [-The range arises because in-] {+For+} 99 [-of the 384-] windows only the [-largest-] {+strongest+} value at each blank-sky position is [-available,-] {+known,+} not its frequency, so [-we cannot tell whether it falls on-] {+blank sky gives+} a [-line.-] {+range.+} 
 numbers: −['384'] +[] 

### 4.2. Faint features: no convincing excess

- **[S103] DEL PT** — CL-T3 (one threshold; neighbouring thresholds 5.3/5.7 cut, PLAN flagged it) 
 OLD (4.2. Faint features: no convincing excess): At the neighbouring thresholds, T = 5.3 and 5.7, blank sky does as well in at least one trial in seven. 
 numbers removed: ['5.3', '5.7'] 
- **[S104] DEL PT** — CL-2.3 ("no convincing excess" replaced by mild-excess statement) 
 OLD (4.2. Faint features: no convincing excess): We therefore find no convincing excess at the stellar positions. 
- **[S105] DEL PT** — CL-T4 (Vega 216 GHz → Table 3 note a); content kept in S108 
 OLD (4.2. Faint features: no convincing excess): Away from the molecular lines no window at any star reaches T = 6, apart from one Vega window at 216 GHz. 
 numbers removed: ['6,', '216'] 
- **[S106] DEL PT** — CL-T4 (Vega 216 GHz correlator step → Table 3 note a; see S278) 
 OLD (4.2. Faint features: no convincing excess): There a step between sections of the window, left by the correlator, raises the blank sky as much as the star, so the window sets no limit and is left out of the counts. 
- **[S107] DEL PT** — CL-2.2 ("three control samples consistent" withdrawn) → S108 
 OLD (4.2. Faint features: no convincing excess): The coarse windows hold no feature at the stars, where blank sky predicts at most 0.2, and the three control samples are consistent with their expected numbers (Table 3). 
 numbers removed: ['0.2', '3'] 

### 4.2. Faint features

- **[S108] ADD PT** — CL-2.2 (controls: only no-star fields claimed) + CL-T4 
 NEW (4.2. Faint features): The coarse windows hold no feature, the fields without a nearby star are consistent with blank sky, and no window away from the lines reaches T = 6 at any star. 
 numbers added: ['6'] 
- **[S109] MOD PT** — CL-2.3 C58-VEGA7 (mild excess) [aligner paired with old conclusion (i) sentence] 
 §: 7. CONCLUSIONS → 4.2. Faint features 
 OLD: The fainter features are about as common as noise predicts. 
 NEW: The few stronger features are slightly more numerous than noise predicts. 
 DIFF: The [-fainter-] {+few stronger+} features are [-about as common as-] {+slightly more numerous than+} noise predicts. 

### 7. CONCLUSIONS

- **[S110] DEL PT** — CL-T10 conclusions 
 OLD (7. CONCLUSIONS): No repeat crossed its detection threshold (Section 3.5) in the five systems with follow-up coverage. 
 numbers removed: ['3.5'] 
- **[S111] DEL PT** — CL-T10 conclusions (HD 23484 half-time clause kept in S251 per FIX2-7) 
 OLD (7. CONCLUSIONS): For the orbits tested, we recovered simulated repeats in 400 of 400 trials at HD 14055 but only 205 of 400 at HD 23484, where a persistent signal could readily have escaped detection, and the test applies only to continuous transmitters. 
 numbers removed: ['400', '400', '14055', '205', '400', '23484,'] 

### 4.2. Faint features

- **[S112] MOD PT** — CG-R42 + CL-2.5 (thinned 5.3–15 %, independent recomputation) + FIX2-1 (sample first) ; reciprocal odds removed (CG) 
 §: 4.2. Faint features: no convincing excess → 4.2. Faint features 
 OLD: At the stars, six windows reach T = 5.5, where blank sky predicts between 2.6 and 3.5. 
 NEW: Six windows in the statistical sample reach T = 5.5, where blank sky predicts 2.6 to 3.5, and blank sky does as well in 5.3 to 15 per cent of trials (Table 3, note b). 
 DIFF: [-At-] {+Six windows in+} the [-stars, six windows-] {+statistical sample+} reach T = 5.5, where blank sky predicts [-between-] 2.6 {+to 3.5,+} and [-3.5.-] {+blank sky does as well in 5.3 to 15 per cent of trials (Table 3, note b).+} 
 numbers: −[] +['5.3', '15', '3,'] 
- **[S113] ADD PT** — CL-2.3 C58-VEGA7 (seven with Vega, 1.7–7.4 %, independent recomputation) + FIX2-1 
 NEW (4.2. Faint features): With the feature towards Vega, outside the sample, there are seven, and the chance falls to 1.7–7.4 per cent. 
 numbers added: ['1.7–7.4'] 
- **[S114] ADD PT** — CL-R42 ("little weight") + CL-RULES 2 + FIX5-4/FINALPASS-2 (pointer to §3.4) 
 NEW (4.2. Faint features): For the reason given in Section 3.4, we give this excess little weight. 
 numbers added: ['3.4'] 
- **[S115] ADD PT** — CL-R42 / CL-2.3 ("rest the case on non-return") 
 NEW (4.2. Faint features): The stronger test is whether the features return when the star is observed again. 

### 4.3. The strongest features

- **[S116] DEL PT** — CL-RULES 1 (question opener → result first) 
 OLD (4.3. The strongest features): Would a real transmitter have been seen again? 

### 4.3. Do the strongest features return?

- **[S117] ADD PT** — C58-STRUCT (PLAN §4.3 open with answer) 
 NEW (4.3. Do the strongest features return?): None of the strongest features returned. 
- **[S118] MOD HUM** — wording 
 §: 4.3. The strongest features → 4.3. Do the strongest features return? 
 OLD: Table 4 lists the six strongest features of the statistical sample and the one towards Vega, and Fig. 7 shows the strongest, towards 61 Vir. 
 NEW: Table 4 lists the six strongest of the statistical sample and the one towards Vega, and Fig. 7 shows the strongest, towards 61 Vir. 
 DIFF: Table 4 lists the six strongest [-features-] of the statistical sample and the one towards Vega, and Fig. 7 shows the strongest, towards 61 Vir. 

### 4.3. The strongest features

- **[S119] DEL HUM** — merged into S120 
 OLD (4.3. The strongest features): Five of the six stars were observed again at the frequency of their feature, and no repeat crossed its detection threshold (Section 3.5). 
 numbers removed: ['3.5'] 

### 4.3. Do the strongest features return?

- **[S120] MOD HUM** — wording ("test is a fair one" → direct statement) 
 §: 4.3. The strongest features → 4.3. Do the strongest features return? 
 OLD: For four of them the test is a fair one, since a continuous transmitter on one of the orbits of Section 3.5 would have been found again in about three-quarters or more of the simulations. 
 NEW: Five of the six stars were observed again at the frequency of their feature, and at four of them a continuous carrier on one of the simulated orbits of Section 3.5 would have been found again in about three-quarters or more of the simulations. 
 DIFF: [-For-] {+Five of the six stars were observed again at the frequency of their feature, and at+} four of them [-the test is a fair one, since-] a continuous [-transmitter-] {+carrier+} on one of the {+simulated+} orbits of Section 3.5 would have been found again in about three-quarters or more of the simulations. 
- **[S121] MOD HUM** — counterfactual wording ("would have been found") 
 §: 4.3. The strongest features → 4.3. Do the strongest features return? 
 OLD: For HD 23484, observed again only once, it was found in 205 of 400, about an even chance. 
 NEW: At HD 23484, observed again only once, it would have been found in 205 of 400, an even chance. 
 DIFF: [-For-] {+At+} HD 23484, observed again only once, it [-was-] {+would have been+} found in 205 of 400, [-about-] an even chance. 

### 4.3. The strongest features

- **[S122] DEL PT** — CL-RULES 2 (continuous-transmitter caveat stated once, §5.4 "intermittent … not constrained") 
 OLD (4.3. The strongest features): A transmitter that switches off, or turns away from us, would escape this test. 
- **[S123] DEL HUM** — merged into S125 
 OLD (4.3. The strongest features): Each feature is a single narrow maximum along a trial path whose slope lies inside the range searched, and nothing ties any of them to gas or to the instrument. 

### 4.3. Do the strongest features return?

- **[S124] MOD HUM** — wording 
 §: 4.3. The strongest features → 4.3. Do the strongest features return? 
 OLD: It did not return in 11 further observations within about five weeks, where a carrier like it would have been found again in 385 of 400 simulations. 
 NEW: Vega’s feature did not return in 11 further observations within about five weeks, which would have found such a carrier in 385 of 400 simulations. 
 DIFF: [-It-] {+Vega’s feature+} did not return in 11 further observations within about five weeks, [-where-] {+which would have found such+} a carrier [-like it would have been found again-] in 385 of 400 simulations. 
- **[S125] MOD HUM** — from S123 (same content) 
 §: 4.4. A drifting feature towards TWA 3A → 4.3. Do the strongest features return? 
 OLD: Nothing points to interference or the instrument. 
 NEW: Nothing in the data ties these features to gas or to the instrument. 
 DIFF: Nothing [-points-] {+in the data ties these features+} to [-interference-] {+gas+} or {+to+} the instrument. 

### 4.4. A drifting feature towards TWA 3A

- **[S126] DEL PT** — FIX3-4 (NONSPEC: TWA 3A vetting checklist as one plain sentence; "741 MHz" number dropped, fact kept in S138) 
 OLD (4.4. A drifting feature towards TWA 3A): No other feature shares its sky frequency, and the nearest telluric line is 741 MHz away. 
 numbers removed: ['741'] 
- **[S127] DEL PT** — FIX4-4 (independent check: image frequency = record fact 82 MHz, S138) 
 OLD (4.4. A drifting feature towards TWA 3A): Its image frequency falls outside the band around the 13 CO(2–1) line. 
 numbers removed: ['13', '2–1'] 

### 4.3. Do the strongest features return?

- **[S128] MOD HUM** — REVERT DONE (was S128 NEW ERROR in final text): position clause removed from this sentence and restored, as in v4.57, in S129; remaining wording = FIX3-4 one-sentence vetting results 
 §: 4.3. The strongest features → 4.3. Do the strongest features return? 
 OLD: None is carried by a single antenna, and none shares its sky frequency with another feature or with a telluric or image-sideband frequency. 
 NEW: None is carried by a single antenna or shares its sky frequency with another feature, a telluric line or an image-sideband frequency. 
 DIFF: None is carried by a single [-antenna, and none-] {+antenna or+} shares its sky frequency with another [-feature or with-] {+feature,+} a telluric {+line+} or {+an+} image-sideband frequency. 
- **[S129] MOD HUM** — REVERT DONE (was S129 REVERT + S128 ERROR): v4.57 sentence restored; "six statistical features" → "six features of the sample" (same set; independent check) 
 §: 4.3. The strongest features → 4.3. Do the strongest features return? 
 OLD: No two of the seven share a receiver baseband frequency, and the point source fitted along the path of each of the six statistical features lies on the star. 
 NEW: No two of the seven share a receiver baseband frequency, and the point source fitted along the path of each of the six features of the sample lies on the star. 
 DIFF: No two of the seven share a receiver baseband frequency, and the point source fitted along the path of each of the six [-statistical-] features {+of the sample+} lies on the star. 

### 4.3. The strongest features

- **[S130] DEL HUM** — Vega T/frequency already in Table 4 
 OLD (4.3. The strongest features): Vega lies outside the statistical sample, but its feature, T = 5.67 at 230.703 GHz in a 7 m observation, passes the same cut. 
 numbers removed: ['5.67', '230.703', '7'] 

### 4.4. The feature towards TWA 3A

- **[S131] MOD PT** — CL-2.1 (Fig. 6(a) shoulder) + Table 2 pointer 
 §: 4.4. A drifting feature towards TWA 3A → 4.4. The feature towards TWA 3A 
 OLD: Towards TWA 3A the strongest feature lies on the CO(2–1) line of the star’s resolved disc (Czekala et al. 2021), at −2.5 km s−1 from the disc centre. 
 NEW: The strongest feature towards TWA 3A lies on the low-velocity shoulder of the CO(2–1) line of the star’s resolved disc (Czekala et al. 2021), at −2.5 km s−1 from the disc centre (Table 2). 
 DIFF: [-Towards-] {+The strongest feature towards+} TWA 3A [-the strongest feature-] lies on {+the low-velocity shoulder of+} the CO(2–1) line of the star’s resolved disc (Czekala et al. 2021), at −2.5 km s−1 from the disc [-centre.-] {+centre (Table 2).+} 
 numbers: −[] +['2'] 
- **[S132] MOD PT** — CL-2.1 / CL-T5 (+492 slope in Table 2) 
 §: 4.4. A drifting feature towards TWA 3A → 4.4. The feature towards TWA 3A 
 OLD: It reaches T = 6.3 on a trial path sloping at +492 Hz s−1 , but at zero drift it has only T0 = 2.5. 
 NEW: Its best trial path climbs the line and reaches T = 6.3, but at zero drift it has only T0 = 2.5. 
 DIFF: [-It-] {+Its best trial path climbs the line and+} reaches T = [-6.3 on a trial path sloping at +492 Hz s−1 ,-] {+6.3,+} but at zero drift it has only T0 = 2.5. 
 numbers: −['+492', '1'] +[] 

### 4.4. A drifting feature towards TWA 3A

- **[S133] DEL PT** — CL-2.1 (zero-drift property no longer argued; C58-TWANULL) 
 OLD (4.4. A drifting feature towards TWA 3A): Of the six CO features in Table 2, it is the only one much stronger along a drifting path than at zero drift. 
 numbers removed: ['2,'] 
- **[S134] DEL PT** — CL-T5 (CO-band exclusion stated in abstract/§3.3) 
 OLD (4.4. A drifting feature towards TWA 3A): Like every feature on a line, it is left out of the counts. 
- **[S135] DEL PT** — CL-2.1 (disc-structure explanation dropped: 15 vs 14 of 400) 
 OLD (4.4. A drifting feature towards TWA 3A): Could the disc itself produce it? 
- **[S136] DEL PT** — CL-2.1 
 OLD (4.4. A drifting feature towards TWA 3A): In a resolved rotating disc each velocity channel comes from a different part of the disc, so the flux measured at the star changes with time as the Earth turns and can imitate a drift. 

### 4.4. The feature towards TWA 3A

- **[S137] ADD PT** — CL-1.1 C58-TWAANT (authors' approval; VA) + FIX4-4 wording 
 NEW (4.4. The feature towards TWA 3A): Neither the antenna split nor the frequency tests point to the instrument. 
- **[S138] ADD PT** — CL-1.1 (43 antennas, VA) + FIX3-4 + FIX4-4 (82 MHz) 
 NEW (4.4. The feature towards TWA 3A): The signal is spread over all 43 antennas, as a source in the sky would be, no other feature or telluric line shares its sky frequency, and its image frequency lies 82 MHz from the 13 CO(2–1) line, outside its masked band. 
 numbers added: ['43', '82', '13', '2–1'] 
- **[S139] MOD PT** — FIX5-3/FINALPASS-3 (phase-centre reason, independent check) 
 §: 4.4. A drifting feature towards TWA 3A → 4.4. The feature towards TWA 3A 
 OLD: The star lies 3.0 beams from the phase centre, away from where artefacts of the correlator are strongest. 
 NEW: The star lies 3.0 beams from the phase centre, where artefacts of the correlator would be strongest (Section 3.5). 
 DIFF: The star lies 3.0 beams from the phase centre, [-away from-] where artefacts of the correlator [-are strongest.-] {+would be strongest (Section 3.5).+} 
 numbers: −[] +['3.5'] 

### 4.4. A drifting feature towards TWA 3A

- **[S140] DEL PT** — CL-1.1t (tests now done; sentence deleted) 
 OLD (4.4. A drifting feature towards TWA 3A): The antenna and position tests of Section 3.5 need the full visibilities and were not made for this feature. 
 numbers removed: ['3.5'] 
- **[S141] DEL PT** — CL-T5 + FIX1-1/FIX4-3 (11-day observation restored as one sentence, S160) 
 OLD (4.4. A drifting feature towards TWA 3A): The other TWA 3A observation counted in Table 2 was made 11 days earlier. 
 numbers removed: ['3', '2', '11'] 
- **[S142] DEL PT** — CL-T5 (T = 5.5 / +92 Hz s^-1 detail dropped) 
 OLD (4.4. A drifting feature towards TWA 3A): Its strongest feature in the CO band also lies on the disc line, with T = 5.5 on a path sloping at +92 Hz s−1 . 
 numbers removed: ['5.5', '+92', '1'] 
- **[S143] DEL PT** — CL-T5 ("tests not made / cannot test" list) 
 OLD (4.4. A drifting feature towards TWA 3A): A carrier whose frequency changed between the two dates could lie hundreds of MHz away, so the earlier observation cannot test the feature. 
- **[S144] DEL PT** — merged into S161 (CG-1.2/CL) 
 OLD (4.4. A drifting feature towards TWA 3A): More generally, the search cannot recognise a transmitter inside the band around a CO line. 

### 4.4. The feature towards TWA 3A

- **[S145] ADD PT** — FINALPASS-3 (independent check P "on another side" → both west; VA facts) 
 NEW (4.4. The feature towards TWA 3A): Both the source of the signal and the line emission lie to the west of the star. 
- **[S146] ADD PT** — CL-1.1 TWAANT point-source fit (VA 0.7 ± 0.09 beam WNW; zero-drift 0.9 beam WSW) + FIX4-4 
 NEW (4.4. The feature towards TWA 3A): A point source fitted along the path lies 0.7 ± 0.09 beams west-north-west of the star, and the line emission at zero drift, fitted in the same way, peaks 0.9 beams to the west-south-west. 
 numbers added: ['0.7', '0.09', '0.9'] 
- **[S147] ADD PT** — FIX5-3/FINALPASS-3 (concluding sentence, VA-supported) 
 NEW (4.4. The feature towards TWA 3A): The signal therefore comes from the sky close to the star, like the disc emission, rather than from the star itself. 
- **[S148] ADD PT** — CL-2.1 (T measured from zero flux) 
 NEW (4.4. The feature towards TWA 3A): Because T is measured from zero flux, much of this signal is the disc’s CO line. 
- **[S149] ADD PT** — CL-2.1 C58-TWANULL (line supplies 4.1–7.5 of 15.7 mJy; 3.3–4.7σ excess) 
 NEW (4.4. The feature towards TWA 3A): Our disc models supply 4.1–7.5 mJy of the 15.7 mJy along the path, leaving 3.3–4.7 times the noise, the largest of many trial paths and channels. 
 numbers added: ['4.1–7.5', '15.7', '3.3–4.7'] 
- **[S150] MOD PT** — CL-2.1 three null models + FINALPASS-3 (introduce models first) 
 §: 4.4. A drifting feature towards TWA 3A → 4.4. The feature towards TWA 3A 
 OLD: We modelled the line as the rotating disc of Czekala et al. (2021), with their stellar mass, disc orientation, systemic velocity, temperature and gas distribution. 
 NEW: We model the line in three ways, as the rotating disc of Czekala et al. (2021), as a smooth source and as the observed profile. 
 DIFF: We [-modelled-] {+model+} the line {+in three ways,+} as the rotating disc of Czekala et al. (2021), [-with their stellar mass, disc orientation, systemic velocity, temperature-] {+as a smooth source+} and [-gas distribution.-] {+as the observed profile.+} 

### 4.4. A drifting feature towards TWA 3A

- **[S151] DEL PT** — FIX2-4 (recipe → one clause "same continuum subtraction and search") 
 OLD (4.4. A drifting feature towards TWA 3A): The model was observed with the antennas and integration times of this observation and passed through the same baseline subtraction and search as the data, with fresh noise each time. 
- **[S152] DEL PT** — CL-2.1 (10.6/12.0 mJy zero-drift comparison replaced by the along-path line flux, S149) 
 OLD (4.4. A drifting feature towards TWA 3A): At zero drift the model line at the star reaches 10.6 mJy, against 12.0 mJy observed. 
 numbers removed: ['10.6', '12.0'] 
- **[S153] DEL PT** — FIX3-4 (joint event defined in one clause before 15/400) 
 OLD (4.4. A drifting feature towards TWA 3A): We counted a simulation as matching the feature when one channel reached at least T = 6.3 with T0 no larger than 2.5, on a slope at least as steep as the feature’s in either direction. 
 numbers removed: ['6.3', '2.5'] 
- **[S154] DEL PT** — CL-2.1 C58-TWANULL (173/400 → 43 %, same number) + FIX4-5 
 OLD (4.4. A drifting feature towards TWA 3A): A peak at least as strong appeared in 173 of 400 simulations, and 15 matched in all three properties. 
 numbers removed: ['173', '400', '15'] 
- **[S155] DEL PT** — CG-1.2 (keep both model counts) – merged into S159 
 OLD (4.4. A drifting feature towards TWA 3A): A smooth source with the observed line profile, treated in the same way, gives 14 of 400. 
 numbers removed: ['14', '400'] 
- **[S156] DEL PT** — CG-1.2 timing kept (S159 "after it was found", final text) ; 364-window trials clause removed by FIX2-4 (panel C M2, CL-T5) 
 OLD (4.4. A drifting feature towards TWA 3A): We chose these properties after the feature was found, and this window is one of 364 searched windows that cover a CO line at a star. 
 numbers removed: ['364'] 
- **[S157] DEL PT** — CL-2.1 (descriptive conclusion, S161) 
 OLD (4.4. A drifting feature towards TWA 3A): We therefore cannot distinguish the observed peak from structure in the resolved CO emission. 

### 4.4. The feature towards TWA 3A

- **[S158] ADD PT** — CL-2.1 C58-TWANULL (43/36/18 %) + FIX4-5 
 NEW (4.4. The feature towards TWA 3A): Passed with fresh noise through the same continuum subtraction and search as the data, these models give a peak at least as strong somewhere in the CO band in 43, 36 and 18 per cent of simulations, respectively. 
 numbers added: ['43,', '36', '18'] 
- **[S159] ADD PT** — CG-1.2 (three criteria, timing, both model counts) + FIX3-4 + final text 
 NEW (4.4. The feature towards TWA 3A): A peak at least as strong, on a slope at least as steep and with a zero-drift response as weak as the feature’s, a combination defined from the feature itself, after it was found, appears in 15 of 400 disc simulations and 14 of 400 smooth ones. 
 numbers added: ['15', '400', '14', '400'] 
- **[S160] ADD PT** — FIX1-1 (C minor) + FIX4-3 (independent check E: "11 days" restored) 
 NEW (4.4. The feature towards TWA 3A): In the other observation of TWA 3A, made 11 days earlier, the strongest CO-band feature also lies on the disc line. 
 numbers added: ['3', '11'] 
- **[S161] MOD PT** — CL-R44/CG-1.2 (descriptive branch; "cannot identify a transmitter inside a CO band") [aligner paired with old abstract sentence] 
 §: ABSTRACT → 4.4. The feature towards TWA 3A 
 OLD: Our disc simulations rarely reproduce it, but we cannot distinguish it from structure in the disc’s carbon monoxide emission, and the search cannot identify a transmitter inside a carbon monoxide band. 
 NEW: We cannot distinguish the feature from disc emission, and no search of this kind can identify a transmitter inside a CO band. 
 DIFF: [-Our disc simulations rarely reproduce it, but we-] {+We+} cannot distinguish [-it-] {+the feature+} from [-structure in the disc’s carbon monoxide-] {+disc+} emission, and [-the-] {+no+} search [-cannot-] {+of this kind can+} identify a transmitter inside a [-carbon monoxide-] {+CO+} band. 

### ABSTRACT

- **[S162] DEL PT** — CG-ABS/CL-2.3 (abstract rebuilt; F-A4) 
 OLD (ABSTRACT): The fainter features are about as common as noise predicts. 
- **[S163] DEL PT** — CG-ABS/CL-ABS ("none returned in the five systems observed again") 
 OLD (ABSTRACT): No repeat crossed our detection threshold in the five systems with follow-up coverage. 

### 5.1. The nearest stars

- **[S164] DEL HUM** — §5.1 opener removed (C58-STRUCT) 
 OLD (5.1. The nearest stars): The limits mean most for the nearest stars. 
- **[S165] MOD PT** — CL-1.2 (G 272-61 B now has a limit: 15 → 16 stars; "in 12 systems" dropped) 
 §: 5.1. The nearest stars → 5.1. The nearest stars 
 OLD: Of the 15 stars with limits within five parsecs, in 12 systems, only α Cen A and B lie below it (Tables 5 and 7). 
 NEW: Of the 16 stars within five parsecs that have limits, only α Cen A and B lie below the EIRP of the Arecibo radar, and ε Eri comes within a factor of two (Table 5). 
 DIFF: Of the [-15-] {+16+} stars [-with limits-] within five [-parsecs, in 12 systems,-] {+parsecs that have limits,+} only α Cen A and B lie below [-it (Tables 5-] {+the EIRP of the Arecibo radar,+} and [-7).-] {+ε Eri comes within a factor of two (Table 5).+} 
 numbers: −['15', '12', '7'] +['16'] 
- **[S166] DEL HUM** — merged into S168 (Proxima coarse-only: Table 7) 
 OLD (5.1. The nearest stars): Proxima Centauri and α Cen A and B were observed only with coarse channels. 
- **[S167] MOD HUM** — wording 
 §: 5.1. The nearest stars → 5.1. The nearest stars 
 OLD: We compare them with the EIRP of the Arecibo planetary radar, about 2 × 1013 W, which it reached at 2.38 GHz, a centimetre wavelength far from the ALMA bands (Sheikh et al. 2025). 
 NEW: Arecibo reached about 2 × 1013 W at 2.38 GHz, a centimetre wavelength far from the ALMA bands (Sheikh et al. 2025). 
 DIFF: [-We compare them with the EIRP of the-] Arecibo [-planetary radar,-] {+reached+} about 2 × 1013 [-W, which it reached-] {+W+} at 2.38 GHz, a centimetre wavelength far from the ALMA bands (Sheikh et al. 2025). 
- **[S168] MOD PT** — CG-3.2; "neither star shows a feature" dropped (covered by §4.2 "coarse windows hold no feature") 
 §: 5.1. The nearest stars → 5.1. The nearest stars 
 OLD: In the Band 3 observation of α Cen the limits are 1.2 × 1013 W towards A and 1.3 × 1013 W towards B, and neither star shows a feature in any of its windows. 
 NEW: α Cen A and B were observed only with coarse channels, and the Band 3 observation gives limits of 1.2 × 1013 W towards A and 1.3 × 1013 W towards B. For α Cen even the fastest injected drift moves the carrier by less than a fifth of a channel. 
 DIFF: [-In-] {+α Cen A and B were observed only with coarse channels, and+} the Band 3 observation {+gives limits+} of [-α Cen the limits are-] 1.2 × 1013 W towards A and 1.3 × 1013 W towards [-B, and neither star shows-] {+B. For α Cen even the fastest injected drift moves the carrier by less than+} a [-feature in any-] {+fifth+} of [-its windows.-] {+a channel.+} 
- **[S169] DEL PT** — CG-3.2 (replaced by prescribed wording) 
 OLD (5.1. The nearest stars): Even at the largest searched drift a carrier moves by less than a fifth of a channel, so these limits cover every searched drift but cannot measure one. 
- **[S170] ADD PT** — CG-3.2 verbatim (authors' list: panels call it defensive) 
 NEW (5.1. The nearest stars): Our limits average over these drifts, which the coarse spectra cannot resolve. 
- **[S171] DEL PT** — FIX3-7 (headline limits not restated) / C58-STRUCT; ε Eri 3.6e13 kept in S175 
 OLD (5.1. The nearest stars): Towards ε Eri the limit is 3.6 × 1013 W (Section 3.4), about twice the Arecibo EIRP. 
 numbers removed: ['3.6', '1013', '3.4'] 
- **[S172] DEL PT** — CL-T6/CL-RULES 2 (coherence caveat once, §5.3 bracket) 
 OLD (5.1. The nearest stars): Two uncertainties apply to it. 
- **[S173] DEL PT** — CL-1.3/CL-T6 (coherence uncertainty now bracketed in §5.3) 
 OLD (5.1. The nearest stars): The coherence correction is small (Section 3.1), but its remaining uncertainty has not been measured for this observation. 
 numbers removed: ['3.1'] 
- **[S174] MOD PT** — FIX1-7 ("quote as about 4e13" removed); beam caveat stated once here (W §3.4 → §5.1) 
 §: 5.1. The nearest stars → 5.1. The nearest stars 
 OLD: The primary-beam response is uncertain because the star lies far out in every pointing of the mosaic, where the response depends on the width of the beam. 
 NEW: Towards ε Eri the limit is 3.6 × 1013 W. The star lies far out in every pointing of the mosaic, where the response depends on the width of the beam. 
 DIFF: {+Towards ε Eri the limit is 3.6 × 1013 W.+} The [-primary-beam response is uncertain because the-] star lies far out in every pointing of the mosaic, where the response depends on the width of the beam. 
 numbers: −[] +['3.6', '1013'] 
- **[S175] MOD PT** — FIX1-7; GL2 structure (Section 6.1 → 5.4 reference) 
 §: 5.1. The nearest stars → 5.1. The nearest stars 
 OLD: We therefore quote it as about 4 × 1013 W. On the date of the observation the orbit of Thompson et al. (2025) places ε Eri b 0.9 arcsec north-west of the star. 
 NEW: On the date of the observation the orbit of Thompson et al. (2025) places ε Eri b 0.9 arcsec north-west of the star, where the search keeps 0.36 of its response (the response R of Section 5.4), so a transmitter at the planet would need about 1014 W. The other nearby systems need more. 
 DIFF: [-We therefore quote it as about 4 × 1013 W.-] On the date of the observation the orbit of Thompson et al. (2025) places ε Eri b 0.9 arcsec north-west of the [-star.-] {+star, where the search keeps 0.36 of its response (the response R of Section 5.4), so a transmitter at the planet would need about 1014 W. The other nearby systems need more.+} 
 numbers: −['4', '1013'] +['0.36', '5.4', '1014'] 
- **[S176] DEL HUM** — merged into S176 
 OLD (5.1. The nearest stars): There the search keeps 0.36 of its response at the star (the response R of Section 6.1), so a transmitter at the planet would need about 1014 W for 90 per cent recovery. 
 numbers removed: ['0.36', '6.1', '1014', '90'] 
- **[S177] MOD PT** — CL-1.2 (G 272-61 A now ~3× Arecibo, B has a limit) 
 §: 5.1. The nearest stars → 5.1. The nearest stars 
 OLD: Proxima Centauri would need about three times the Arecibo EIRP, and Barnard’s Star and Wolf 359 more than ten times (Tables 5 and 7). 
 NEW: Proxima Centauri and the two stars of G 272-61 would need about three times the Arecibo EIRP, and Barnard’s Star and Wolf 359 more than ten times (Table 5). 
 DIFF: Proxima Centauri {+and the two stars of G 272-61+} would need about three times the Arecibo EIRP, and Barnard’s Star and Wolf 359 more than ten times [-(Tables 5 and 7).-] {+(Table 5).+} 
 numbers: −['7'] +['272-61'] 

### 5.2. The typical star

- **[S178] MOD PT** — Table 7 body (see Tables): CL-1.2 G 272-61 A 1.2e14 → 6.0e13 W 
 §: 5.2. The typical star → 5.2. The typical star 
 OLD: UL All Band 6 (W) (GHz) (GHz) 0.96 t 6.8 × 1013 6.92 6.92 0.98 s 8.8 × 1013 20.49 0.00 0.95 t 1.2 × 1014 6.90 0.00 0.82 e 2.1 × 1014 6.91 0.00 0.97 t 2.2 × 1014 6.93 6.92 0.95 t 2.6 × 1014 6.86 6.86 0.98 s 3.3 × 1014 13.69 6.88 0.98 t 3.5 × 1014 6.85 6.85 0.83 e 4.1 × 1014 6.80 0.00 0.49 t 4.4 × 1014 6.46 6.46 1.00 t 6.2 × 1014 6.91 6.86 0.99 t 6.4 × 1014 6.67 6.62 0.99 t 7.8 × 1014 6.92 6.60 0.82 e 9.6 × 1014 14.17 5.87 0.78 e 1.0 × 1015 6.91 0.00 0.96 t 1.4 × 1015 6.87 0.82 0.65 t 2.1 × 1015 6.83 0.01 0.98 t 3.8 × 1015 6.53 0.00 0.97 t 8.7 × 1015 6.84 0.00 0.51 t 8.7 × 1015 6.84 0.00 0.76 t 1.5 × 1016 6.73 0.00 0.77 e 1.6 × 1016 4.97 0.00 0.64 e 3.7 × 1016 3.24 0.00 0.99 s 1.2 × 1013 – – 0.99 s 1.3 × 1013 – – 0.98 s 7.9 × 1013 – – 0.87 t 1.1 × 1015 – – 
 NEW: UL All Band 6 (W) (GHz) (GHz) 0.95 t 6.0 × 1013 6.90 0.00 0.96 t 6.8 × 1013 6.92 6.92 0.98 s 8.8 × 1013 20.49 0.00 0.82 e 2.1 × 1014 6.91 0.00 0.97 t 2.2 × 1014 6.93 6.92 0.95 t 2.6 × 1014 6.86 6.86 0.98 s 3.3 × 1014 13.69 6.88 0.98 t 3.5 × 1014 6.85 6.85 0.83 e 4.1 × 1014 6.80 0.00 0.49 t 4.4 × 1014 6.46 6.46 1.00 t 6.2 × 1014 6.91 6.86 0.99 t 6.4 × 1014 6.67 6.62 0.99 t 7.8 × 1014 6.92 6.60 0.82 e 9.6 × 1014 14.17 5.87 0.78 e 1.0 × 1015 6.91 0.00 0.96 t 1.4 × 1015 6.87 0.82 0.65 t 2.1 × 1015 6.83 0.01 0.98 t 3.8 × 1015 6.53 0.00 0.97 t 8.7 × 1015 6.84 0.00 0.51 t 8.7 × 1015 6.84 0.00 0.76 t 1.5 × 1016 6.73 0.00 0.77 e 1.6 × 1016 4.97 0.00 0.64 e 3.7 × 1016 3.24 0.00 0.99 s 1.2 × 1013 – – 0.99 s 1.3 × 1013 – – 0.98 s 7.9 × 1013 – – 0.87 t 1.1 × 1015 – – 
 DIFF: UL All Band 6 (W) (GHz) (GHz) {+0.95 t 6.0 × 1013 6.90 0.00+} 0.96 t 6.8 × 1013 6.92 6.92 0.98 s 8.8 × 1013 20.49 [-0.00 0.95 t 1.2 × 1014 6.90-] 0.00 0.82 e 2.1 × 1014 6.91 0.00 0.97 t 2.2 × 1014 6.93 6.92 0.95 t 2.6 × 1014 6.86 6.86 0.98 s 3.3 × 1014 13.69 6.88 0.98 t 3.5 × 1014 6.85 6.85 0.83 e 4.1 × 1014 6.80 0.00 0.49 t 4.4 × 1014 6.46 6.46 1.00 t 6.2 × 1014 6.91 6.86 0.99 t 6.4 × 1014 6.67 6.62 0.99 t 7.8 × 1014 6.92 6.60 0.82 e 9.6 × 1014 14.17 5.87 0.78 e 1.0 × 1015 6.91 0.00 0.96 t 1.4 × 1015 6.87 0.82 0.65 t 2.1 × 1015 6.83 0.01 0.98 t 3.8 × 1015 6.53 0.00 0.97 t 8.7 × 1015 6.84 0.00 0.51 t 8.7 × 1015 6.84 0.00 0.76 t 1.5 × 1016 6.73 0.00 0.77 e 1.6 × 1016 4.97 0.00 0.64 e 3.7 × 1016 3.24 0.00 0.99 s 1.2 × 1013 – – 0.99 s 1.3 × 1013 – – 0.98 s 7.9 × 1013 – – 0.87 t 1.1 × 1015 – – 
 numbers: −['1.2', '1014', '1014', '1014', '1014', '1014', '1014', '1014', '1014', '1014', '1014', '1014', '1014', '1.2'] +['6.0', '1013', '1013', '1013', '1013', '1013', '1013'] 
- **[S179] MOD HUM** — wording ("of the 60 fine-channel systems") 
 §: 5.2. The typical star → 5.2. The typical star 
 OLD: The median limit is 1.7 × 1015 W (Fig. 8), about 90 times the EIRP of the Arecibo radar. 
 NEW: The median limit of the 60 fine-channel systems is 1.7 × 1015 W, about 90 times the Arecibo EIRP (Fig. 8). 
 DIFF: The median limit {+of the 60 fine-channel systems+} is 1.7 × 1015 [-W (Fig. 8),-] {+W,+} about 90 times the {+Arecibo+} EIRP [-of the Arecibo radar.-] {+(Fig. 8).+} 
 numbers: −[] +['60'] 
- **[S180] DEL HUM** — merged into S184 
 OLD (5.2. The typical star): Towards ε Eri such a dish would need only about 60 kW to be seen. 
 numbers removed: ['60'] 
- **[S181] MOD HUM** — merged with S183; "fine-channel systems" → "systems" (18/60 and ~31/83 are both about a third) 
 §: 5.2. The typical star → 5.2. The typical star 
 OLD: Consider a 12 m dish with an aperture efficiency of 0.7, radiating a megawatt at 230 GHz. 
 NEW: A 12 m dish with an aperture efficiency of 0.7, radiating a megawatt at 230 GHz, has an EIRP of 5.9 × 1014 W, and about a third of the systems have limits below that. 
 DIFF: [-Consider a-] {+A+} 12 m dish with an aperture efficiency of 0.7, radiating a megawatt at 230 [-GHz.-] {+GHz, has an EIRP of 5.9 × 1014 W, and about a third of the systems have limits below that.+} 
 numbers: −[] +['5.9', '1014'] 
- **[S182] DEL HUM** — merged into S182 
 OLD (5.2. The typical star): Its EIRP is 5.9 × 1014 W, and about a third of the fine-channel systems have limits below that. 
 numbers removed: ['5.9', '1014'] 
- **[S183] MOD PT** — panel A loop2 (τ Cet window near 231 GHz is CO-masked → "from a window near 231 GHz"; FIX2-11) 
 §: 5.2. The typical star → 5.2. The typical star 
 OLD: Towards τ Cet, a nearby Sun-like star with candidate planets, the limit at 231 GHz also lies below that EIRP. 
 NEW: Towards ε Eri such a dish would need only about 60 kW to be seen, and towards τ Cet, a nearby Sun-like star with candidate planets, the limit, from a window near 231 GHz, also lies below its EIRP. 
 DIFF: Towards {+ε Eri such a dish would need only about 60 kW to be seen, and towards+} τ Cet, a nearby Sun-like star with candidate planets, the [-limit at-] {+limit, from a window near+} 231 [-GHz-] {+GHz,+} also lies below [-that-] {+its+} EIRP. 
 numbers: −[] +['60'] 
- **[S184] MOD HUM** — wording 
 §: 5.2. The typical star → 5.2. The typical star 
 OLD: At TRAPPIST-1 our best limit was 2 × 1014 W in the unmasked part of a Band 7 window near 347 GHz. 
 NEW: Our best limit for TRAPPIST-1, 2 × 1014 W, comes from a Band 7 window near 347 GHz. 
 DIFF: [-At TRAPPIST-1 our-] {+Our+} best limit [-was-] {+for TRAPPIST-1,+} 2 × 1014 [-W in the unmasked part of-] {+W, comes from+} a Band 7 window near 347 GHz. 
 numbers: −['1'] +['1,'] 
- **[S185] DEL HUM** — GL10 defensive clause cut the writing notes 
 OLD (5.2. The typical star): This is below the illustrative EIRP of the 230 GHz dish, but we have no corresponding sensitivity there at 230 GHz. 
 numbers removed: ['230', '230'] 

### 5.3. How far the limits can be trusted

- **[S186] MOD PT** — CL-1.3/CL-T6 + FIX5-5 ("in the three tests it made them err high") 
 §: 5.2. The typical star → 5.3. How far the limits can be trusted 
 OLD: The largest uncertainty in the limits is the coherence. 
 NEW: The coherence is the largest uncertainty in the limits, and in the three tests it made them err high. 
 DIFF: The {+coherence is the+} largest uncertainty in the [-limits is-] {+limits, and in+} the [-coherence.-] {+three tests it made them err high.+} 

### 5.2. The typical star

- **[S187] DEL PT** — CL-T6 (star-by-star coherence paragraph → three sentences) 
 OLD (5.2. The typical star): Three observations allowed transfer to be compared with self-calibration, of α Cen A in Band 3 and of γ Lep and 51 Eri in Band 6. 
 numbers removed: ['3', '51', '6'] 
- **[S188] DEL PT** — CL-T6 
 OLD (5.2. The typical star): In all three the transferred coherence was the lower, so limits based on transfer would have been too high in those observations, by factors of 1.15 and 1.18 for α Cen A and γ Lep. 
 numbers removed: ['1.15', '1.18'] 
- **[S189] DEL PT** — CL-T6 
 OLD (5.2. The typical star): For 51 Eri, whose phases were very unstable, the factor was 3.8. 
 numbers removed: ['51', '3.8'] 
- **[S190] DEL PT** — CL-T6 + FIX1-10 (Sirius has no held-out scan; covered by "all five self-calibrated observations") 
 OLD (5.2. The typical star): Sirius A and B are also self-calibrated, but their observations do not allow transfer to be tested. 
- **[S191] DEL PT** — CL-T6; Band 7 untested kept in S194 (FIX3-5 "26 of the 60") 
 OLD (5.2. The typical star): No Band 7 observation allowed the comparison, although that band sets 26 of the 60 fine-channel limits. 
 numbers removed: ['7', '26', '60'] 

### 5.3. How far the limits can be trusted

- **[S192] ADD PT** — CL-1.3 C58-BRACKET (C = 1 median 1.5e15 W, independent recomputation) + three ratios 1.15/1.18/3.8 (FIX1-10) 
 NEW (5.3. How far the limits can be trusted): With perfect coherence everywhere, the median limit of the fine-channel systems would be 1.5 × 1015 W. Where transfer can be compared with self-calibration, in observations of α Cen A, γ Lep and 51 Eri, it gave limits higher by factors of 1.15, 1.18 and 3.8. 
 numbers added: ['1.5', '1015', '51', '1.15', '1.18', '3.8'] 
- **[S193] MOD PT** — CL-T6 (shortened; "used for seven limits" and its direction clause dropped) + FIX3-5 
 §: 5.2. The typical star → 5.3. How far the limits can be trusted 
 OLD: The predicted coherence, used for seven limits, fell 16 to 19 per cent below the self-calibrated value in each of the five comparisons with self-calibration, for α Cen A, γ Lep, 51 Eri, Sirius A and Sirius B, so those limits err on the high side when the phases are stable. 
 NEW: The predicted coherence fell 16 to 19 per cent below the self-calibrated value in all five self-calibrated observations, of these three stars and of Sirius A and B. Band 7, which sets 26 of the 60 fine-channel limits, has no such test. 
 DIFF: The predicted [-coherence, used for seven limits,-] {+coherence+} fell 16 to 19 per cent below the self-calibrated value in [-each-] {+all five self-calibrated observations,+} of [-the five comparisons with self-calibration, for α Cen A, γ Lep, 51 Eri,-] {+these three stars and of+} Sirius A and [-Sirius B, so those limits err on-] {+B. Band 7, which sets 26 of+} the [-high side when the phases are stable.-] {+60 fine-channel limits, has no such test.+} 
 numbers: −['51'] +['7,', '26', '60'] 
- **[S194] MOD PT** — CG-1.1 C58-FLAGS (six flagged, individually uncertain) + ERROR E58: 4.2 → 4.1 (E.md: v4.57 used rounded C 0.24; 1/0.2430 = 4.1) 
 §: 5.2. The typical star → 5.3. How far the limits can be trusted 
 OLD: Six systems, marked in Tables 6 and 7, have a coherence below 0.6. 
 NEW: Six systems, marked in Tables 6 and 7, have a coherence below 0.6, and their limits, raised by up to a factor of 4.1 for LP 353-51, are individually uncertain. 
 DIFF: Six systems, marked in Tables 6 and 7, have a coherence below [-0.6.-] {+0.6, and their limits, raised by up to a factor of 4.1 for LP 353-51, are individually uncertain.+} 
 numbers: −[] +['4.1', '353-51,'] 

### 5.2. The typical star

- **[S195] DEL ERR** (ERROR fix) — E58 4.2 → 4.1 (merged into S195) 
 OLD (5.2. The typical star): Their limits include the largest corrections, up to a factor of 4.2 for LP 353-51. 
 numbers removed: ['4.2', '353-51'] 

### 5.3. How far the limits can be trusted

- **[S196] MOD HUM** — REVERT DONE (was S197 SOFT): "and half that in Band 3" restored; only the citation merge remains 
 §: 5.2. The typical star → 5.3. How far the limits can be trusted 
 OLD: The flux scale (Privon et al. 2026) has a standard error of about 5 per cent in Bands 6 and 7 and half that in Band 3 (Cortes et al. 2026). 
 NEW: The flux scale has a standard error of about 5 per cent in Bands 6 and 7 and half that in Band 3 (Privon et al. 2026; Cortes et al. 2026). 
 DIFF: The flux scale [-(Privon et al. 2026)-] has a standard error of about 5 per cent in Bands 6 and 7 and half that in Band 3 [-(Cortes-] {+(Privon et al. 2026; Cortes+} et al. 2026). 
- **[S197] MOD PT** — FIX2-8 + FIX3-2 ("consistent with that scale" → "within about one standard error") 
 §: 5.2. The typical star → 5.3. How far the limits can be trusted 
 OLD: Our continuum flux densities of τ Cet, 61 Vir, η Crv and HD 69830 average 0.93 ± 0.05 times the published values (MacGregor et al. 2016; Marino et al. 2017a,b; Kral et al. 2020), consistent with that scale. 
 NEW: Our continuum flux densities of τ Cet, 61 Vir, η Crv and HD 69830 average 0.93 ± 0.05 times the published values (MacGregor et al. 2016; Marino et al. 2017a,b; Kral et al. 2020), consistent with that scale within about one standard error. 
 DIFF: Our continuum flux densities of τ Cet, 61 Vir, η Crv and HD 69830 average 0.93 ± 0.05 times the published values (MacGregor et al. 2016; Marino et al. 2017a,b; Kral et al. 2020), consistent with that [-scale.-] {+scale within about one standard error.+} 

### 5.2. The typical star

- **[S198] DEL PT** — CL-T6 (beam caveat for ε Eri stated once in §5.1) 
 OLD (5.2. The typical star): The width and pointing of the primary beam add little except for stars far from the pointing centre, such as ε Eri. 
- **[S199] DEL PT** — CL-1.3 (limits now have a bracket; "not quantified" withdrawn) 
 OLD (5.2. The typical star): The total uncertainty of a limit is not quantified, because the coherence error is systematic and untested in Band 7. 
 numbers removed: ['7'] 

### 5.3. How far the limits can be trusted

- **[S200] MOD PT** — FIX2-8 (panel C: state the direction of the 0.93 flux ratio) + independent check loop3 E1/FIX3-2 wording (r55 E55-2: if real, limits ~7 % too low); the old sentence on transfer direction is now in S187 [aligner pairing] 
 §: 5.2. The typical star → 5.3. How far the limits can be trusted 
 OLD: If transfer underestimates their coherence as it did in the three tests, these limits are too high. 
 NEW: If the difference is real, the limits are about 7 per cent too low. 
 DIFF: If [-transfer underestimates their coherence as it did in-] the [-three tests, these-] {+difference is real, the+} limits are {+about 7 per cent+} too [-high.-] {+low.+} 
 numbers: −[] +['7'] 

### 5.4. Which transmitters the limits constrain

- **[S201] MOD HUM** — old §6.1 → §5.4 (GL2 structure); wording 
 §: 6.1. What the limits exclude → 5.4. Which transmitters the limits constrain 
 OLD: The null result excludes only a narrow class of transmitter. 
 NEW: The limits apply only to a narrow class of transmitter. 
 DIFF: The [-null result excludes-] {+limits apply+} only {+to+} a narrow class of transmitter. 
- **[S202] MOD HUM** — REVERT DONE (was S203 SOFT): "the window that sets the star's limit (other windows need more power)" restored; "during the observation" dropped 
 §: 6.1. What the limits exclude → 5.4. Which transmitters the limits constrain 
 OLD: At the quoted power its frequency must fall within the window that sets the star’s limit (other windows need more power), and its drift must be nearly constant during the observation and within the searched range. 
 NEW: Its frequency must fall within the window that sets the star’s limit (other windows need more power), and its drift must be nearly constant and within the searched range. 
 DIFF: [-At the quoted power its-] {+Its+} frequency must fall within the window that sets the star’s limit (other windows need more power), and its drift must be nearly constant [-during the observation-] and within the searched range. 

### 6.1. What the limits exclude

- **[S203] DEL HUM** — merged into S205 
 OLD (6.1. What the limits exclude): It must also lie close to the star. 

### 5.4. Which transmitters the limits constrain

- **[S204] MOD HUM** — merged 
 §: 6.1. What the limits exclude → 5.4. Which transmitters the limits constrain 
 OLD: A transmitter elsewhere in the beam is seen with a smaller response R and needs roughly UL/R to be detected as often. 
 NEW: It must also lie close to the star, since a transmitter elsewhere in the beam is seen with a smaller response R and needs roughly UL/R to be detected as often. 
 DIFF: [-A-] {+It must also lie close to the star, since a+} transmitter elsewhere in the beam is seen with a smaller response R and needs roughly UL/R to be detected as often. 
- **[S205] MOD HUM** — plural wording 
 §: 6.1. What the limits exclude → 5.4. Which transmitters the limits constrain 
 OLD: A transmitter that is intermittent, broadband like the leakage from a whole planet (Garrett 2026), pointed elsewhere or swept in frequency faster than our range is not constrained at all. 
 NEW: Transmitters that are intermittent, broadband like the leakage from a whole planet (Garrett 2026), pointed elsewhere or swept in frequency faster than our range are not constrained at all. 
 DIFF: [-A transmitter-] {+Transmitters+} that [-is-] {+are+} intermittent, broadband like the leakage from a whole planet (Garrett 2026), pointed elsewhere or swept in frequency faster than our range [-is-] {+are+} not constrained at all. 
- **[S206] ADD HUM** — topic sentence for planets (PLAN: planets list shortened, names kept) 
 NEW (5.4. Which transmitters the limits constrain): Most known planets in these systems lie close enough to their stars. 
- **[S207] MOD HUM** — planets list restructured; same counts 53/44; β Pic c moved here 
 §: 6.1. What the limits exclude → 5.4. Which transmitters the limits constrain 
 OLD: The systems with limits contain 53 known planets in the NASA Exoplanet Archive on 2026 December 27 (Christiansen et al. 2025). 
 NEW: Of the 53 in the NASA Exoplanet Archive (accessed 2026 December 27; Christiansen et al. 2025), 44 keep at least nine-tenths of the response at their semi-major axes, among them β Pic c (Lagrange et al. 2019). 
 DIFF: [-The systems with limits contain-] {+Of the+} 53 [-known planets-] in the NASA Exoplanet Archive [-on-] {+(accessed+} 2026 December [-27 (Christiansen-] {+27; Christiansen+} et al. [-2025).-] {+2025), 44 keep at least nine-tenths of the response at their semi-major axes, among them β Pic c (Lagrange et al. 2019).+} 
 numbers: −[] +['44', '2019'] 

### 6.1. What the limits exclude

- **[S208] DEL HUM** — merged into S208 
 OLD (6.1. What the limits exclude): Placed at their semi-major axes, 44 of them lie close enough to their star to keep at least nine-tenths of the response at the star. 
 numbers removed: ['44'] 

### 5.4. Which transmitters the limits constrain

- **[S209] MOD HUM** — restructured (same planets and fractions) 
 §: 6.1. What the limits exclude → 5.4. Which transmitters the limits constrain 
 OLD: β Pic b keeps two-thirds of the response and ε Eri b about a third (Section 5.1), HR 2562 b about a quarter and the others less, while β Pic c (Lagrange et al. 2019), closer in, keeps nearly all of it. 
 NEW: β Pic b keeps two-thirds of it, ε Eri b about a third and HR 2562 b about a quarter. 
 DIFF: β Pic b keeps two-thirds of [-the response and-] {+it,+} ε Eri b about a third [-(Section 5.1),-] {+and+} HR 2562 b about a [-quarter and the others less, while β Pic c (Lagrange et al. 2019), closer in, keeps nearly all of it.-] {+quarter.+} 
 numbers: −['5.1', '2019'] +[] 
- **[S210] MOD HUM** — "the other six" = 53 − 44 − 3 (consistent) [aligner paired with an unrelated old sentence] 
 §: 5.1. The nearest stars → 5.4. Which transmitters the limits constrain 
 OLD: The other nearby systems need more. 
 NEW: The other six keep less. 
 DIFF: The other [-nearby systems need more.-] {+six keep less.+} 
- **[S211] MOD HUM** — restructured; CD−38 10980 unchanged 
 §: 6.1. What the limits exclude → 5.4. Which transmitters the limits constrain 
 OLD: The exceptions are ε Eri b, β Pic b, the outer planet β Pic d (Gibbs et al. 2026), 51 Eri b, TWA 7 b (Lagrange et al. 2025), HR 2562 b, the wide companions of LP 736-15 and UCAC3 176-23654, and the planet of HD 147513, whose white-dwarf companion CD−38 10980 (Table 7) was observed in a field that does not include the star. 
 NEW: They are β Pic d (Gibbs et al. 2026), 51 Eri b, TWA 7 b (Lagrange et al. 2025) and the wide companions of LP 736-15 and UCAC3 176-23654, together with the planet of HD 147513, whose white-dwarf companion CD−38 10980 (Table 7) was observed in a field without the star. 
 DIFF: [-The exceptions-] {+They+} are [-ε Eri b, β Pic b, the outer planet-] β Pic d (Gibbs et al. 2026), 51 Eri b, TWA 7 b (Lagrange et al. [-2025), HR 2562 b,-] {+2025) and+} the wide companions of LP 736-15 and UCAC3 176-23654, [-and-] {+together with+} the planet of HD 147513, whose white-dwarf companion CD−38 10980 (Table 7) was observed in a field [-that does not include-] {+without+} the star. 
 numbers: −['2562'] +[] 
- **[S212] MOD HUM** — punctuation 
 §: 6.1. What the limits exclude → 5.4. Which transmitters the limits constrain 
 OLD: Three systems lie in the zone from which the Earth is now seen to transit the Sun (Heller & Pudritz 2016; Kaltenegger & Faherty 2021): van Maanen’s Star (Wolf 28), Wolf 359 and PM J03433+1958. 
 NEW: Three systems lie in the zone from which the Earth is now seen to transit the Sun (Heller & Pudritz 2016; Kaltenegger & Faherty 2021), van Maanen’s Star (Wolf 28), Wolf 359 and PM J03433+1958. 
 DIFF: Three systems lie in the zone from which the Earth is now seen to transit the Sun (Heller & Pudritz 2016; Kaltenegger & Faherty [-2021):-] {+2021),+} van Maanen’s Star (Wolf 28), Wolf 359 and PM J03433+1958. 

### 6. FREQUENCY COVERAGE AND HOW COMMON TRANSMITTERS CAN BE

- **[S213] MOD PT** — C58-STRUCT §6 opens with the result [aligner paired with the old §4.2 post-hoc sentence, now S057] 
 §: 4.2. Faint features: no convincing excess → 6. FREQUENCY COVERAGE AND HOW COMMON TRANSMITTERS CAN BE 
 OLD: We chose that level after inspection of the spectra. 
 NEW: We searched only a small part of the spectrum. 
 DIFF: We [-chose that level after inspection-] {+searched only a small part+} of the [-spectra.-] {+spectrum.+} 

### 4.2. Faint features: no convincing excess

- **[S214] DEL PT** — CG-R42 (reciprocal odds removed) + CL-2.5 INDEP (21–58/512 replaced by thinned 5.3–15 %, S112) 
 OLD (4.2. Faint features: no convincing excess): Blank sky gives as many such windows in 21 to 58 of its 512 trials, between one trial in 24 and one in 9. 
 numbers removed: ['21', '58', '512', '24', '9'] 

### 6. FREQUENCY COVERAGE AND HOW COMMON TRANSMITTERS CAN BE

- **[S215] MOD HUM** — wording 
 §: 5.3. How little of the spectrum we covered → 6. FREQUENCY COVERAGE AND HOW COMMON TRANSMITTERS CAN BE 
 OLD: In a typical fine-channel system we searched 1.7 GHz, while Band 6 alone spans 64 GHz. 
 NEW: A typical fine-channel system was searched over 1.7 GHz, while Band 6 alone spans 64 GHz. 
 DIFF: [-In a-] {+A+} typical fine-channel system [-we-] {+was+} searched {+over+} 1.7 GHz, while Band 6 alone spans 64 GHz. 
- **[S216] MOD HUM** — wording 
 §: 5.3. How little of the spectrum we covered → 6. FREQUENCY COVERAGE AND HOW COMMON TRANSMITTERS CAN BE 
 OLD: Over all 83 systems, coarse windows included, the median searched width is 6.9 GHz, most of it searched less deeply. 
 NEW: With the coarse windows the median over all 83 systems is 6.9 GHz, most of it searched less deeply. 
 DIFF: [-Over-] {+With the coarse windows the median over+} all 83 [-systems, coarse windows included, the median searched width-] {+systems+} is 6.9 GHz, most of it searched less deeply. 
- **[S217] MOD PT** — CG-2.2 (model definition) + C58-STRUCT (three procedural sentences S220–S222 folded in) 
 §: 5.3. How little of the spectrum we covered → 6. FREQUENCY COVERAGE AND HOW COMMON TRANSMITTERS CAN BE 
 OLD: To turn the limits into coverage we need, for each system i, the chance qi (ν, E) of recovering a carrier of EIRP E at each searched frequency ν. 
 NEW: R For each system the injections give the chance qi (ν, E) of recovering a carrier of EIRP E at each searched frequency ν, outside the line bands and averaged over the searched drifts. 
 DIFF: [-To turn the limits into coverage we need, for-] {+R For+} each system [-i,-] {+the injections give+} the chance qi (ν, E) of recovering a carrier of EIRP E at each searched frequency [-ν.-] {+ν, outside the line bands and averaged over the searched drifts.+} 

### 5.3. How little of the spectrum we covered

- **[S218] DEL PT** — C58-STRUCT (procedure only where needed); folded into S219 
 OLD (5.3. How little of the spectrum we covered): The injections into each window give one recovery curve, fitted against the carrier’s power in units of the noise of the channel where it starts. 
- **[S219] DEL PT** — folded into S219 
 OLD (5.3. How little of the spectrum we covered): Applied to the noise of each channel, this curve gives the chance of recovery at every frequency of the window outside the line bands, averaged over the searched drifts. 
- **[S220] DEL PT** — CL-2.4 (best-observation rule replaced by every-visit combination; best-only now in Table 6 caption, FIX5-2) 
 OLD (5.3. How little of the spectrum we covered): Frequencies are compared on a common grid in the star’s frame, R and at each frequency a system is credited only with its most sensitive window. 

### 6. FREQUENCY COVERAGE AND HOW COMMON TRANSMITTERS CAN BE

- **[S221] MOD PT** — FIX4-1 ("only windows with a measured response at the star contribute"; replaces Table 1 note, CL-T7) 
 §: 5.3. How little of the spectrum we covered → 6. FREQUENCY COVERAGE AND HOW COMMON TRANSMITTERS CAN BE 
 OLD: The effective width Wi (E) = qi dν is then the band within which system i would have caught a transmitter. 
 NEW: Its integral over frequency, Wi (E) = qi dν, is the width within which the system would have caught a transmitter, and only windows with a measured response at the star contribute. 
 DIFF: [-The effective width-] {+Its integral over frequency,+} Wi (E) = qi [-dν-] {+dν,+} is [-then-] the [-band-] {+width+} within which {+the+} system [-i-] would have caught a [-transmitter.-] {+transmitter, and only windows with a measured response at the star contribute.+} 

### 5.3. How little of the spectrum we covered

- **[S222] DEL PT** — CL-RULES 1 (question opener) 
 OLD (5.3. How little of the spectrum we covered): Could we have missed a transmitter in every system? 

### 6. FREQUENCY COVERAGE AND HOW COMMON TRANSMITTERS CAN BE

- **[S223] MOD PT** — CG-2.2 (same stellar-frame frequency at every visit; "take the fitted recovery curves as exact" = model caution once) 
 §: 5.3. How little of the spectrum we covered → 6. FREQUENCY COVERAGE AND HOW COMMON TRANSMITTERS CAN BE 
 OLD: Suppose that each system transmitted continuously towards the Earth at 1015 W, at an independently chosen frequency uniform across the 64 GHz of Band 6. 
 NEW: Suppose that each system transmitted continuously towards the Earth at 1015 W, at a frequency uniform across Band 6 in the star’s frame and the same at every visit, and take the fitted recovery curves as exact. 
 DIFF: Suppose that each system transmitted continuously towards the Earth at 1015 W, at [-an independently chosen-] {+a+} frequency uniform across {+Band 6 in+} the [-64 GHz of Band 6.-] {+star’s frame and the same at every visit, and take the fitted recovery curves as exact.+} 
 numbers: −['64'] +[] 
- **[S224] ADD PT** — CG-2.1 C58-NULLEV (event definition) + FIX4-1/FIX5-2 
 NEW (6. FREQUENCY COVERAGE AND HOW COMMON TRANSMITTERS CAN BE): A detection is a crossing of T = 6 away from the lines, and no contributing window contains one (Section 4.2). 
 numbers added: ['6', '4.2'] 
- **[S225] MOD PT** — CL-2.4 C58-REPEATCOMB (2.2 expected, one time in ten, independent recomputation) + CL-SUM2 coarse share + CG-R53 
 §: 5.3. How little of the spectrum we covered → 6. FREQUENCY COVERAGE AND HOW COMMON TRANSMITTERS CAN BE 
 OLD: With all 83 systems we would expect about 2.1, nearly three-quarters of them from coarse windows. 
 NEW: Counting every observation of each system, we would then expect about 2.2 detections, about three-quarters of them in coarse channels, and we would have missed all 83 systems about one time in ten. 
 DIFF: [-With-] {+Counting every observation of each system, we would then expect about 2.2 detections, about three-quarters of them in coarse channels, and we would have missed+} all 83 systems [-we would expect-] about [-2.1, nearly three-quarters of them from coarse windows.-] {+one time in ten.+} 
 numbers: −['2.1'] +['2.2'] 

### 5.3. How little of the spectrum we covered

- **[S226] DEL PT** — CL-2.4 (best-only "at most 11 %" replaced; CG-2.2 0.105 = best-observation → Table 6 caption) 
 OLD (5.3. How little of the spectrum we covered): Counting only the most sensitive observation at each frequency, the chance of no detections is then at most 11 per cent. 
 numbers removed: ['11'] 
- **[S227] DEL PT** — CL-2.4 / CL-T2 
 OLD (5.3. How little of the spectrum we covered): A chance below 5 per cent would exclude universal hosting by such transmitters, but repeat visits to the same frequency, which this count ignores, can only add detections. 
 numbers removed: ['5'] 
- **[S228] DEL PT** — CL-T2 ("neither excluded nor shown" removed) 
 OLD (5.3. How little of the spectrum we covered): The true chance may therefore lie on either side of that level, so universal hosting is neither excluded nor shown to be allowed. 
- **[S229] DEL PT** — CG-2.3 (Eq. 3 prescription replaces this framing) 
 OLD (5.3. How little of the spectrum we covered): The answer depends on where transmitters radiate, since the Band 6 calculation lets each system choose its frequency anywhere in the band. 
 numbers removed: ['6'] 

### 6. FREQUENCY COVERAGE AND HOW COMMON TRANSMITTERS CAN BE

- **[S230] MOD PT** — CL-2.4 C58-REPEATCOMB + editorial ruling: fine-channel clause restored; 0.55 (v4.57, best observation) → 0.56 (every visit, \UsFineCombExpTwo, independent recomputation 0.5557 AGREE); 57 % unchanged 
 §: 5.3. How little of the spectrum we covered → 6. FREQUENCY COVERAGE AND HOW COMMON TRANSMITTERS CAN BE 
 OLD: System i would then detect it with probability Wi /B, counting only the part of Wi inside the band of width B. In the fine-channel sample we would expect 0.55 detections, with a 57 per cent chance of finding none. 
 NEW: The 60 fine-channel systems alone would give 0.56 expected detections and a 57 per cent chance of none. 
 DIFF: [-System i-] {+The 60 fine-channel systems alone+} would [-then detect it with probability Wi /B, counting only the part of Wi inside the band of width B. In the fine-channel sample we would expect 0.55 detections, with-] {+give 0.56 expected detections and+} a 57 per cent chance of [-finding-] none. 
 numbers: −['0.55'] +['60', '0.56'] 
- **[S231] MOD PT** — CL-2.4 (P95 1.9e15 W) + CL-2.6 condition wording 
 §: 5.3. How little of the spectrum we covered → 6. FREQUENCY COVERAGE AND HOW COMMON TRANSMITTERS CAN BE 
 OLD: A much tighter bound follows only if each transmitter radiates somewhere in the frequencies observed towards its own star. 
 NEW: Universal hosting of such transmitters is excluded at 95 per cent confidence only above 1.9 × 1015 W. A tighter bound follows if each transmitter radiates within the band we searched towards its own star. 
 DIFF: {+Universal hosting of such transmitters is excluded at 95 per cent confidence only above 1.9 × 1015 W.+} A [-much-] tighter bound follows [-only-] if each transmitter radiates [-somewhere in-] {+within+} the [-frequencies observed-] {+band we searched+} towards its own star. 
 numbers: −[] +['95', '1.9', '1015'] 
- **[S232] ADD PT** — CG-2.3 introduction, near-verbatim) 
 NEW (6. FREQUENCY COVERAGE AND HOW COMMON TRANSMITTERS CAN BE): For this separate calculation we assume that each host emits one continuous Earth-directed carrier at a frequency drawn uniformly from the unmasked frequencies searched towards that system, counting overlapping intervals once. 
- **[S233] MOD PT** — FIX4-6 (panel A: which recovery chance enters Eq. 3) 
 §: 5.3. How little of the spectrum we covered → 6. FREQUENCY COVERAGE AND HOW COMMON TRANSMITTERS CAN BE 
 OLD: where qi (E) is the mean of qi (ν, E) over the searched frequencies of system i. 
 NEW: where qi (E) is the mean of qi (ν, E) over the searched frequencies of system i, from all its windows (q c in Table 6 and q in Table 7). 
 DIFF: where qi (E) is the mean of qi (ν, E) over the searched frequencies of system [-i.-] {+i, from all its windows (q c in Table 6 and q in Table 7).+} 
 numbers: −[] +['6', '7'] 

### 5.3. How little of the spectrum we covered

- **[S234] DEL PT** — CL-2.6 (condition and sample in the same sentence) → S237 
 OLD (5.3. How little of the spectrum we covered): Over all 83 systems, coarse windows included, this gives a 95 per cent upper bound of about 11 per cent on the fraction of systems that host a 1015 W transmitter. 
 numbers removed: ['83', '95', '11', '1015'] 

### 6. FREQUENCY COVERAGE AND HOW COMMON TRANSMITTERS CAN BE

- **[S235] ADD PT** — CL-2.6 + CG-2.3 (common hosting probability for these targets) 
 NEW (6. FREQUENCY COVERAGE AND HOW COMMON TRANSMITTERS CAN BE): If every transmitter radiated within the band we recorded towards its star, at most 11 per cent of these 83 systems could host one at 1015 W, at 95 per cent confidence. 
 numbers added: ['11', '83', '1015', '95'] 
- **[S236] ADD PT** — CL-2.6 ("nine in ten … chosen for discs" → describes this sample) 
 NEW (6. FREQUENCY COVERAGE AND HOW COMMON TRANSMITTERS CAN BE): Since nine in ten were observed for their discs or for planet formation, this describes the sample and not nearby stars in general. 

### 7.1. Sensitivity and gain

- **[S237] MOD HUM** — wording 
 §: 6.2. The centimetre searches → 7.1. Sensitivity and gain 
 OLD: Centimetre searches of the same stars go much deeper. 
 NEW: Centimetre searches of the same stars reach far lower powers. 
 DIFF: Centimetre searches of the same stars [-go much deeper.-] {+reach far lower powers.+} 

### 6.2. The centimetre searches

- **[S238] DEL HUM** — merged into S241 
 OLD (6.2. The centimetre searches): Fig. 10 compares our sensitivity with that of Breakthrough Listen (Price et al. 2020) for the stars that both searches share. 
 numbers removed: ['10', '2020'] 

### 7.1. Sensitivity and gain

- **[S239] MOD HUM** — merged (same 19 stars, 2,300×) 
 §: 6.2. The centimetre searches → 7.1. Sensitivity and gain 
 OLD: For the 19 stars in common, our thresholds are a median of about 2,300 times the lowest Breakthrough Listen threshold per star. 
 NEW: For the 19 stars shared with Breakthrough Listen (Price et al. 2020), our thresholds are a median of about 2,300 times its lowest threshold for each star (Fig. 10). 
 DIFF: For the 19 stars [-in common,-] {+shared with Breakthrough Listen (Price et al. 2020),+} our thresholds are a median of about 2,300 times [-the-] {+its+} lowest [-Breakthrough Listen-] threshold [-per star.-] {+for each star (Fig. 10).+} 
 numbers: −[] +['2020', '10'] 
- **[S240] MOD PT** — FIX1-11 NONSPEC ("for this comparison only" rephrased) 
 §: 6.2. The centimetre searches → 7.1. Sensitivity and gain 
 OLD: For this comparison only, we use the threshold power, the EIRP at which a steady carrier at the star just reaches a nominal signal-to-noise ratio (S/N) of five, counting for both searches the power left in the peak channel. 
 NEW: Here we compare threshold powers, the EIRP at which a steady carrier at the star just reaches an S/N of five, counting for both searches the power left in the peak channel. 
 DIFF: [-For this comparison only,-] {+Here+} we [-use the-] {+compare+} threshold [-power,-] {+powers,+} the EIRP at which a steady carrier at the star just reaches [-a nominal signal-to-noise ratio (S/N)-] {+an S/N+} of five, counting for both searches the power left in the peak channel. 
- **[S241] ADD HUM** — sentence split 
 NEW (7.1. Sensitivity and gain): Most of the difference is channel width. 
- **[S242] MOD HUM** — sentence split/merge (420 kept) 
 §: 6.2. The centimetre searches → 7.1. Sensitivity and gain 
 OLD: Most of the difference is channel width, since for a carrier narrower than a channel the threshold power scales as the square root of the channel width. 
 NEW: For a carrier narrower than a channel the threshold power scales as the square root of the channel width, and at our median channel width this accounts for a factor of about 420. 
 DIFF: [-Most of the difference is channel width, since for-] {+For+} a carrier narrower than a channel the threshold power scales as the square root of the channel [-width.-] {+width, and at our median channel width this accounts for a factor of about 420.+} 
 numbers: −[] +['420'] 
- **[S243] MOD HUM** — merge 
 §: 6.2. The centimetre searches → 7.1. Sensitivity and gain 
 OLD: At our median channel width this accounts for a factor of about 420, and receiver noise, spectral response, collecting area and integration time together make up the rest. 
 NEW: Receiver noise, spectral response, collecting area and integration time make up the rest. 
 DIFF: [-At our median channel width this accounts for a factor of about 420, and receiver-] {+Receiver+} noise, spectral response, collecting area and integration time [-together-] make up the rest. 
 numbers: −['420,'] +[] 

### 7.2. What to observe next

- **[S244] MOD HUM** — merge with S248 
 §: 6.3. What to observe next → 7.2. What to observe next 
 OLD: HD 23484, whose one other observation is shallow, can be observed again easily in Band 6. 
 NEW: HD 23484, whose one other observation is shallow, can easily be observed again in Band 6, while the HD 61005 feature lies in Band 10, where a repeat needs the driest weather. 
 DIFF: HD 23484, whose one other observation is shallow, can {+easily+} be observed again [-easily-] in Band [-6.-] {+6, while the HD 61005 feature lies in Band 10, where a repeat needs the driest weather.+} 
 numbers: −['6'] +['6,', '61005', '10,'] 

### 6.3. What to observe next

- **[S245] DEL HUM** — merged into S247 
 OLD (6.3. What to observe next): The HD 61005 feature lies in Band 10, where a repeat needs the driest weather. 
 numbers removed: ['61005', '10,'] 

### 7.2. What to observe next

- **[S246] MOD PT** — CL-2.1 ("drifting" dropped; resolving the disc) 
 §: 6.3. What to observe next → 7.2. What to observe next 
 OLD: A deeper observation of TWA 3A, with enough angular and spectral resolution to model the disc emission, would show whether the disc accounts for its drifting feature. 
 NEW: A deeper observation of TWA 3A, resolving the disc in angle and velocity, would show whether the disc emission accounts for its feature. 
 DIFF: A deeper observation of TWA 3A, [-with enough angular and spectral resolution to model-] {+resolving+} the disc [-emission,-] {+in angle and velocity,+} would show whether the disc {+emission+} accounts for its [-drifting-] feature. 

### 8. CONCLUSIONS

- **[S247] MOD PT** — CL-T10/GL11 (§8(i) one or two sentences) + F-A3 consistency 
 §: 7. CONCLUSIONS → 8. CONCLUSIONS 
 OLD: The bright features are carbon monoxide in the β Pic disc and in clouds along the line of sight. 
 NEW: The bright features are carbon monoxide, and the feature towards TWA 3A cannot be told apart from the emission of its disc. 
 DIFF: The bright features are carbon [-monoxide in-] {+monoxide, and+} the [-β Pic disc and in clouds along-] {+feature towards TWA 3A cannot be told apart from+} the [-line-] {+emission+} of [-sight.-] {+its disc.+} 
 numbers: −[] +['3'] 
- **[S248] ADD PT** — CL-T10 + CL-2.3 + FIX2-7 (HD 23484 half-time clause) 
 NEW (8. CONCLUSIONS): Faint features are as common as noise predicts, the few stronger ones are only slightly more common, and none of the strongest returned in the five systems observed again, although at HD 23484 the test would have recovered a continuous carrier only about half the time. 
 numbers added: ['23484'] 
- **[S249] MOD PT** — CL-T1 analogue ("less than 2 GHz wide" removed; F-A2 basis) + FIX1-6 
 §: 7. CONCLUSIONS → 8. CONCLUSIONS 
 OLD: (ii) For the 60 systems with fine-channel limits, the median power at which we recovered 90 per cent of injected carriers in each system’s most sensitive window, less than 2 GHz wide, was 1.7 × 1015 W, about 90 times the Arecibo radar EIRP. 
 NEW: (ii) For the 60 systems with fine-channel limits, the median power at which we recovered 90 per cent of injected carriers, in each system’s most sensitive window, was 1.7 × 1015 W, about 90 times the EIRP of the Arecibo planetary radar. 
 DIFF: (ii) For the 60 systems with fine-channel limits, the median power at which we recovered 90 per cent of injected [-carriers-] {+carriers,+} in each system’s most sensitive window, [-less than 2 GHz wide,-] was 1.7 × 1015 W, about 90 times the {+EIRP of the+} Arecibo [-radar EIRP.-] {+planetary radar.+} 
 numbers: −['2'] +[] 
- **[S250] MOD PT** — CL-T10 (ε Eri planet 1e14 W and 4e13 quote not repeated) 
 §: 7. CONCLUSIONS → 8. CONCLUSIONS 
 OLD: α Cen A and B needed less than the Arecibo EIRP, from coarse channels, which cannot measure a drift. 
 NEW: α Cen A and B lie below that EIRP, and ε Eri needs about twice it. 
 DIFF: α Cen A and B [-needed less than the Arecibo-] {+lie below that+} EIRP, [-from coarse channels, which cannot measure a drift.-] {+and ε Eri needs about twice it.+} 

### 7. CONCLUSIONS

- **[S251] DEL PT** — CL-T10 + FIX1-7 
 OLD (7. CONCLUSIONS): ε Eri needed about 4 × 1013 W, or about 1014 W at the predicted position of its planet. 
 numbers removed: ['4', '1013', '1014'] 
- **[S252] DEL PT** — CL-T10 (caveats not repeated; flux scale / coherence now in §5.3) 
 OLD (7. CONCLUSIONS): The flux scale is good to about 5 per cent, but the total uncertainty of a limit is not quantified, because the coherence error is systematic and untested in Band 7. 
 numbers removed: ['5', '7'] 

### 8. CONCLUSIONS

- **[S253] MOD HUM** — wording 
 §: 7. CONCLUSIONS → 8. CONCLUSIONS 
 OLD: (iii) Little of the spectrum was searched, a median of 1.7 GHz per system in the fine-channel sample against 64 GHz in Band 6. 
 NEW: (iii) We searched a median of 1.7 GHz per fine-channel system, against 64 GHz in Band 6 alone. 
 DIFF: (iii) [-Little of the spectrum was searched,-] {+We searched+} a median of 1.7 GHz per [-system in the-] fine-channel [-sample-] {+system,+} against 64 GHz in Band [-6.-] {+6 alone.+} 

### 7. CONCLUSIONS

- **[S254] DEL PT** — CL-T2 + CL-2.4 (finished number) + CG-R53 ("Readers need only the Band 6 result") 
 OLD (7. CONCLUSIONS): Even if every one of the 83 systems hosted a continuous 1015 W carrier beamed at the Earth at a random Band 6 frequency, the chance of missing them all would be at most 11 per cent, so that case is neither excluded nor shown to be allowed (Section 5.3). 
 numbers removed: ['83', '1015', '6', '11', '5.3'] 

### 8. CONCLUSIONS

- **[S255] ADD PT** — CL-2.4 / CG-R53 (§8(iii) = Band 6 result, P95, coarse share) + FINALPASS wording 
 NEW (8. CONCLUSIONS): If every system hosted a continuous 1015 W carrier beamed at the Earth at a random Band 6 frequency, we would still have seen none about one time in ten, so the data rule out every system hosting such a transmitter only above 1.9 × 1015 W, a limit set mainly by the coarse channels. 
 numbers added: ['1015', '6', '1.9', '1015'] 
- **[S256] MOD HUM** — merge 
 §: 7. CONCLUSIONS → 8. CONCLUSIONS 
 OLD: For a fixed transmitting aperture and efficiency, the on-axis gain at 230 GHz is about 5,900 times that at 3 GHz. 
 NEW: For a fixed transmitting aperture and efficiency, the on-axis gain at 230 GHz is about 5,900 times that at 3 GHz, and the narrower beam needs correspondingly more accurate pointing. 
 DIFF: For a fixed transmitting aperture and efficiency, the on-axis gain at 230 GHz is about 5,900 times that at 3 [-GHz.-] {+GHz, and the narrower beam needs correspondingly more accurate pointing.+} 

### 7. CONCLUSIONS

- **[S257] DEL HUM** — merged into S259 
 OLD (7. CONCLUSIONS): The narrower beam requires correspondingly more accurate pointing. 

### ACKNOWLEDGEMENTS

- **[S258] MOD PT** — CL-3.2a / CG-SUB2 (repo public now; DOI on publication, none invented) 
 §: ACKNOWLEDGEMENTS → ACKNOWLEDGEMENTS 
 OLD: The derived data products and code are prepared for deposit at Zenodo and will be made public, with a DOI, on publication. 
 NEW: The code and the derived data products will be placed on deposit at Zenodo, with a DOI, on publication, and are public now, including the per-window tables, at https://github.com/Tilanthi/SETI. 
 DIFF: The {+code and the+} derived data products [-and code are prepared for-] {+will be placed on+} deposit at [-Zenodo and will be made public,-] {+Zenodo,+} with a DOI, on [-publication.-] {+publication, and are public now, including the per-window tables, at https://github.com/Tilanthi/SETI.+} 

### 1. INTRODUCTION

- **[S259] DEL PT** — FIX3-11 (NONSPEC: Fig. 1 caption pairs 1.6/S/N 10 and 3.3/S/N 5) 
 OLD (1. INTRODUCTION): These points are signal-to-noise (S/N) thresholds, of 10 and 5, whereas ours are nine-in-ten recovery limits. 
 numbers removed: ['10', '5,'] 
- **[S260] MOD PT** — FIX3-11 
 §: 1. INTRODUCTION → 1. INTRODUCTION 
 OLD: Our limits are typically 1.6 times the power that reaches S/N = 10 in one channel and 3.3 times the power that reaches S/N = 5. 
 NEW: These points are signal-to-noise (S/N) thresholds of 10 and 5, while ours are nine-in-ten recovery limits, typically 1.6 times the power that reaches S/N = 10 in one channel and 3.3 times the power that reaches S/N = 5. 
 DIFF: [-Our limits-] {+These points+} are {+signal-to-noise (S/N) thresholds of 10 and 5, while ours are nine-in-ten recovery limits,+} typically 1.6 times the power that reaches S/N = 10 in one channel and 3.3 times the power that reaches S/N = 5. 
 numbers: −[] +['10', '5,', '10'] 
- **[S261] MOD PT** — FINALPASS-6 (native channel width gloss) 
 §: 1. INTRODUCTION → 1. INTRODUCTION 
 OLD: (b) Native channel width against observing frequency. 
 NEW: (b) Native channel width, as delivered by the correlator, of every searched window against observing frequency. 
 DIFF: (b) Native channel [-width-] {+width, as delivered by the correlator, of every searched window+} against observing frequency. 

### 2. THE STARS AND THE DATA

- **[S262] DEL PT** — FIX2-3 (comparison stars removed; consequence of CL-2.2) 
 OLD (2. THE STARS AND THE DATA): Comparison stars are not grouped into systems. 
- **[S263] DEL PT** — CL-2.2 C58-W99 (control rows gone) 
 OLD (2. THE STARS AND THE DATA): The first row is compared with blank sky, and the next three rows are controls (Table 3). 
 numbers removed: ['3'] 
- **[S264] MOD PT** — FIX2-3 / CL-2.2 (Table 1 comparison-star row removed) 
 §: 2. THE STARS AND THE DATA → 2. THE STARS AND THE DATA 
 OLD: Observations searched for features Other observations of the same stars Comparison stars beyond 40 pc Fields without a nearby star Bright stars without a Gaia parallax 
 NEW: Observations searched for features Other observations of the same stars Fields without a nearby star Bright stars without a Gaia parallax 
 DIFF: Observations searched for features Other observations of the same stars [-Comparison stars beyond 40 pc-] Fields without a nearby star Bright stars without a Gaia parallax 
 numbers: −['40'] +[] 
- **[S265] DEL PT** — CL-T7 (Table 1 response note deleted) 
 OLD (2. THE STARS AND THE DATA): Only those of its fine-channel windows in which the response at the star is known add to the limits and the coverage, and its coarse-channel windows add to neither. 
- **[S266] MOD PT** — CL-1.2 (Fig. 2 caption: G 272-61 B now has a limit) 
 §: 2. THE STARS AND THE DATA → 2. THE STARS AND THE DATA 
 OLD: The stars within five parsecs include G 272-61 B, which has no limit, but not α Cen A and B or Sirius A, which lack Gaia parallaxes (Section 2). 
 NEW: The stars within five parsecs include G 272-61 B but not α Cen A and B or Sirius A, which lack Gaia parallaxes (Section 2). 
 DIFF: The stars within five parsecs include G 272-61 [-B, which has no limit,-] {+B+} but not α Cen A and B or Sirius A, which lack Gaia parallaxes (Section 2). 

### 4.1. Carbon monoxide

- **[S267] MOD PT** — FINALPASS-6 (radio convention gloss) 
 §: 4.1. Gas → 4.1. Carbon monoxide 
 OLD: N is the number of observations whose strongest feature in the CO band is listed. ∆v is the velocity of the strongest feature relative to the star’s systemic velocity (for TWA 3A the centre of its disc) and vLSR its velocity relative to the local standard of rest, both in the radio convention. 
 NEW: N is the number of observations whose strongest feature in the CO band is listed. ∆v is the velocity of the strongest feature relative to the star’s systemic velocity (for TWA 3A the centre of its disc) and vLSR its velocity relative to the local standard of rest, both in the radio convention (velocity proportional to frequency offset). 
 DIFF: N is the number of observations whose strongest feature in the CO band is listed. ∆v is the velocity of the strongest feature relative to the star’s systemic velocity (for TWA 3A the centre of its disc) and vLSR its velocity relative to the local standard of rest, both in the radio [-convention.-] {+convention (velocity proportional to frequency offset).+} 
- **[S268] MOD HUM** — Table 2 note a shortened (same facts) 
 §: 4.1. Gas → 4.1. Carbon monoxide 
 OLD: Slope is that of its best trial path and T0 its T at zero drift. a Gaia DR3 6015967739554000768. 
 NEW: Slope is that of its best trial path and T0 its T at zero drift. a Gaia DR3 6015967739554000768, placed at zero barycentric velocity because no radial velocity is known. 
 DIFF: Slope is that of its best trial path and T0 its T at zero drift. a Gaia DR3 [-6015967739554000768.-] {+6015967739554000768, placed at zero barycentric velocity because no radial velocity is known.+} 
 numbers: −['6015967739554000768'] +['6015967739554000768,'] 

### 4.1. Gas

- **[S269] DEL HUM** — merged into S271 
 OLD (4.1. Gas): No radial velocity is known, so ∆v is not given. 

### 4.1. Carbon monoxide

- **[S270] MOD HUM** — merged 
 §: 4.1. Gas → 4.1. Carbon monoxide 
 OLD: The star is placed at zero barycentric velocity, where the cloud line lies about 2 km s−1 from the centre of its band. b In one of the four observations the strongest feature in the CO band is a weak one about 20 km s−1 from the cloud line. 
 NEW: The cloud line then lies about 2 km s−1 from the centre of its band. b In one of the four observations the strongest feature in the CO band is a weak one about 20 km s−1 from the cloud line. 
 DIFF: The [-star is placed at zero barycentric velocity, where the-] cloud line {+then+} lies about 2 km s−1 from the centre of its band. b In one of the four observations the strongest feature in the CO band is a weak one about 20 km s−1 from the cloud line. 
- **[S271] MOD HUM** — Cronin-Coltsmann clause moved to Fig. 6 caption (PLAN §4.1) 
 §: 4.1. Gas → 4.1. Carbon monoxide 
 OLD: Cronin-Coltsmann et al. (2023) analysed the same observation near the velocity of the companion HD 139084 B, well away from this line. 
 NEW: Cronin-Coltsmann et al. (2023) studied the HD 139084 field at the velocity of its companion, well away from this line. 
 DIFF: Cronin-Coltsmann et al. (2023) [-analysed-] {+studied+} the [-same observation near-] {+HD 139084 field at+} the velocity of [-the companion HD 139084 B,-] {+its companion,+} well away from this line. 

### 4.1. Gas

- **[S272] DEL HUM** — consolidated into S093 ("about half of the blank-sky positions" evidence dropped) 
 OLD (4.1. Gas): Towards HD 48370 the line lies at the velocity of CO in the survey and reaches the threshold for a feature at about half of the blank-sky positions, so the emission fills the field. 
 numbers removed: ['48370'] 

### 4.2. Faint features

- **[S273] MOD PT** — CL-T8 (Table 3 caption = what rows/columns mean) + CL-2.2 
 §: 4.2. Faint features: no convincing excess → 4.2. Faint features 
 OLD: TABLE 3 Windows whose strongest feature away from every listed line reaches T ≥ 5 (features) or T ≥ 5.5 (strongest), and the numbers expected from blank sky. 
 NEW: TABLE 3 Windows at the stars and in the fields without a nearby star whose strongest feature away from every listed line reaches T ≥ 5 or T ≥ 5.5, and the numbers expected from blank sky. 
 DIFF: TABLE 3 Windows {+at the stars and in the fields without a nearby star+} whose strongest feature away from every listed line reaches T ≥ 5 [-(features)-] or T ≥ [-5.5 (strongest),-] {+5.5,+} and the numbers expected from blank sky. 

### 4.2. Faint features: no convincing excess

- **[S274] DEL PT** — CL-T8/FIX1-8 
 OLD (4.2. Faint features: no convincing excess): Expected numbers are ranges where only the largest value at each blank-sky position is available, not its frequency, as in 99 fine-channel windows at the stars. 
 numbers removed: ['99'] 
- **[S275] DEL PT** — CL-T8/FIX1-8 → S281 
 OLD (4.2. Faint features: no convincing excess): The lower value puts every such maximum on a line, the upper value away from the lines. 
- **[S276] DEL PT** — CL-T8 + CL-1.2 (G 272-61 B "0.38 arcsec" clause gone; coarse 1,255 → 1,259, C58-G272B) + CL-2.2 
 OLD (4.2. Faint features: no convincing excess): Windows dominated by a molecular line are left out, as are two comparison-star windows without a search and the four coarse-channel windows of G 272-61 B, whose spectra in its 2014 observation were formed 0.38 arcsec from where the star appears (see Table 7). 
 numbers removed: ['272-61', '2014', '0.38', '7'] 
- **[S277] DEL PT** — CL-2.2 C58-W99 (rows removed) 
 OLD (4.2. Faint features: no convincing excess): The rows for other observations and comparison stars count fine-channel windows only, and their coarse windows were searched but are not compared. 

### 4.2. Faint features

- **[S278] ADD PT** — CL-T8 (Table 3 caption: range reason once) + CL-T4 (note a, Vega) + CL-2.5 (note b, thinned positions) [same text as final text S281/S282; extraction order differs] 
 NEW (4.2. Faint features): Where the frequency of a blank-sky peak is not known, the range runs from assuming that all such peaks lie on lines to assuming that none does. a Excluding one Vega window at 216 GHz, where a step between sections of the window, left by the correlator, raises the blank sky as much as the star. b Chances in Section 4.2 use only blank-sky positions at least two beams apart. 
 numbers added: ['216', '4.2'] 
- **[S279] ADD PT** — CL-2.5 C58-INDEP + CL-2.3 VEGA7 (note b; independent recomputation) 
 NEW (4.2. Faint features): Blank sky then gives six fine-channel windows at T ≥ 5.5 in 5.3–15 per cent of trials, and seven with Vega in 1.7–7.4 per cent. 
 numbers added: ['5.5', '5.3–15', '1.7–7.4'] 

### 4.3. Do the strongest features return?

- **[S280] MOD PT** — CG-3.1 C58-ORBCFG (M★ column) 
 §: 4.3. The strongest features → 4.3. Do the strongest features return? 
 OLD: ν⋆ is the frequency in the star’s frame, T the maximum along trial paths and Slope that of the trial path with the largest T , in the observatory frame. 
 NEW: M⋆ is the stellar mass used for the simulated orbits, ν⋆ the frequency in the star’s frame, T the maximum along trial paths and Slope that of the trial path with the largest T , in the observatory frame. 
 DIFF: {+M⋆ is the stellar mass used for the simulated orbits,+} ν⋆ [-is-] the frequency in the star’s frame, T the maximum along trial paths and Slope that of the trial path with the largest T , in the observatory frame. 
- **[S281] MOD HUM** — wording 
 §: 4.3. The strongest features → 4.3. Do the strongest features return? 
 OLD: Found again is the number of 400 simulated carriers (Section 3.5) that would have passed it. a Outside the statistical sample. 
 NEW: Found again is how many of the 400 simulated carriers of Section 3.5 would have passed it. 
 DIFF: Found again is {+how many of+} the [-number of-] 400 simulated carriers [-(Section 3.5) that-] {+of Section 3.5+} would have passed it. [-a Outside the statistical sample.-] 
- **[S282] ADD PT** — CG-3.1 ("state how trials outside the later tunings enter the denominator") 
 NEW (4.3. Do the strongest features return?): Carriers that drift outside the frequencies of all later observations count as not found. a Outside the statistical sample. 

### 5.2. The typical star

- **[S283] MOD PT** — FIX5-2/FINALPASS-4 + CG-2.2 (columns are best-observation values) [= final text S288] 
 §: 5.2. The typical star → 5.2. The typical star 
 OLD: All is the width searched in all fine-channel windows, Band 6 the effective width in Band 6 at 1015 W and q the mean chance of recovering a 1015 W carrier over All. 
 NEW: All is the width searched in all fine-channel windows, Band 6 the effective width in Band 6 at 1015 W (Section 6) and q the mean chance of recovering a 1015 W carrier over All, counting at each frequency only the most sensitive observation. 
 DIFF: All is the width searched in all fine-channel windows, Band 6 the effective width in Band 6 at 1015 W {+(Section 6)+} and q the mean chance of recovering a 1015 W carrier over [-All.-] {+All, counting at each frequency only the most sensitive observation.+} 
 numbers: −[] +['6', '6', '6'] 
- **[S284] DEL PT** — CL-1.3 (♭ note: "its uncertainty unmeasured" withdrawn now the bracket exists) – rest unchanged, see S296 
 OLD (5.2. The typical star): The other columns are the inputs of Eq. (2): the noise σ̄ of one channel, the multiple mw , the small corrections K, the primary-beam response A and the coherence C, transferred (t), self-calibrated (s) or predicted (e). a Outside the statistical sample. † Known planet in the optimistic habitable zone (Kopparapu et al. 2014). ‡ In the zone from which the Earth is seen to transit the Sun. ∗ Observed with the 7 m array, the others with the 12 m array. ♭ Coherence below 0.6. 
 numbers removed: ['2', '2014', '7', '12', '0.6'] 
- **[S285] ADD PT** — FIX5-2/FINALPASS-4 + CG-2.2 ("0.105 = estimated probability for the best-observation calculation") 
 NEW (5.2. The typical star): Summed over the 83 systems, the Band 6c column here and the Band 6 column of Table 7 give 2.1 expected detections and an 11 per cent chance of none, counting only the best observation at each frequency. 
 numbers added: ['83', '6', '6', '7', '2.1', '11'] 
- **[S286] ADD PT** — FIX5-2/FINALPASS-4 (every-visit result, CL-2.4) 
 NEW (5.2. The typical star): Counting every visit (Section 6) gives 2.2 and one time in ten. 
 numbers added: ['6', '2.2'] 
- **[S287] MOD HUM** — note layout (pdftotext order of †/‡) 
 §: 5.2. The typical star → 5.2. The typical star 
 OLD: The columns are as in Table 6 (with C transferred, t, self-calibrated, s, or predicted, e), for the window that sets the limit, and every such window has 15.6 MHz channels. † Known planet in the optimistic habitable zone (Kopparapu et al. 2014). ‡ In the zone from which the Earth is seen to transit the Sun. 
 NEW: The columns are as in Table 6 (with C transferred, t, self-calibrated, s, or predicted, e), for the window that sets the limit, and every such † ‡ window has 15.6 MHz channels. 
 DIFF: The columns are as in Table 6 (with C transferred, t, self-calibrated, s, or predicted, e), for the window that sets the limit, and every such {+† ‡+} window has 15.6 MHz channels. [-† Known planet in the optimistic habitable zone (Kopparapu et al. 2014). ‡ In the zone from which the Earth is seen to transit the Sun.-] 
 numbers: −['2014'] +[] 
- **[S288] ADD ART** — note re-flowed (same text) 
 NEW (5.2. The typical star): Known planet in the optimistic habitable zone (Kopparapu et al. 2014). 
 numbers added: ['2014'] 
- **[S289] ADD ART** — note re-flowed (same text) 
 NEW (5.2. The typical star): In the zone from which the Earth is seen to transit the Sun. 
- **[S290] DEL PT** — CL-1.2 C58-POSAUD (loss factor dropped) 
 OLD (5.2. The typical star): For G 272-61 A, A is the loss from forming the spectrum in an early observation at the apparent position. 
 numbers removed: ['272-61'] 
- **[S291] MOD PT** — CL-1.2 (G 272-61 B limit 5.9e13 W) + CL-1.3 (♭ note) 
 §: 5.2. The typical star → 5.2. The typical star 
 OLD: A fit to G 272-61 B in the same observation places it at its barycentric position, 0.38 arcsec from its apparent one, and we assume the same for A. . The spectrum used is 10 per cent less noisy than σ̄, so K is below one. ♭ Coherence below 0.6. 
 NEW: G 272-61 B, in the same window as G 272-61 A, has a limit of 5.9 × 1013 W. . The spectrum used is 10 per cent less noisy than σ̄, so K is below one. ♭ Coherence below 0.6, so that the correction 1/C is large. 
 DIFF: [-A fit to-] G 272-61 [-B-] {+B,+} in the same [-observation places it at its barycentric position, 0.38 arcsec from its apparent one, and we assume the same for A.-] {+window as G 272-61 A, has a limit of 5.9 × 1013 W.+} . The spectrum used is 10 per cent less noisy than σ̄, so K is below one. ♭ Coherence below [-0.6.-] {+0.6, so that the correction 1/C is large.+} 
 numbers: −['0.38'] +['272-61', '272-61', '5.9', '1013', '1'] 
- **[S292] DEL PT** — CL-1.3 (uncertainty now bracketed) 
 OLD (5.2. The typical star): The correction 1/C is large and its uncertainty unmeasured. 
 numbers removed: ['1'] 

## Method and reproduction

- Both push packages rebuilt in one wide column with floats inlined and hyphenation off (patch: tmpCHG/preamble_patch.tex + post_begin.tex; build dirs tmpCHG/b457, b458; same sources and macros, only layout changed), pdftotext, paragraph join, sentence split (abbreviation-aware), section from headings.
- Alignment: exact matches first (anywhere in the paper, so moved sentences count as unchanged), then greedy one-to-one fuzzy pairing on word tokens (difflib ratio ≥ 0.40, highest first); unpaired = deleted/added. A few fuzzy pairs join unrelated sentences; they are noted in the motivation. Tables compared cell by cell from the tab_*.tex sources (tabdiff.py); macro-valued tables (Tables 1, 3) compared from the expanded text. Bibliography by \bibitem keys.
- Text compared = the final text (W/sections58 + tables58, built with the wreview_r58 TEXINPUTS; = vs the v4.57 package. Cross-check final text → final text: exactly the 10 editorial reverts changed (tmpCHG/it_e2r.txt), plus two caption re-flows of identical text.
