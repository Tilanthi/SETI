# Stellar Technosignatures in the Radio and Optical: Programmes, Technology, People and Doctoral Opportunities

*Merged review, 10 December 2026. This combines two independent drafts (Claude and ChatGPT), with the conflicts between them checked against primary sources (see §12).*

---

## The question, and the short answer

**The question:** Who is searching for radio and optical signals from technology around other stars, in the northern and southern skies? What equipment do they use? Which programme gives a prospective PhD student the best scientific prospects?

**The short answer:** Neither field has a confirmed technological signal. Their present scientific value is in three things:

- measuring regions of parameter space that have never been tested;
- turning null results into defensible population limits;
- finding unusual natural phenomena along the way.

Radio SETI is moving from short, targeted single-dish runs to **continuous, commensal, interferometric surveys**, led by BLUSE on MeerKAT in the south and COSMIC on the VLA in the north. Optical SETI is moving from isolated stellar pointings to **wide-field, fast photon detection** (PANOSETI, LaserSETI) and to **mining archives of high-resolution stellar spectra**.

**Recommendations for a PhD:**
- **Radio:** Breakthrough Listen's MeerKAT → SKA-Mid programme (Oxford/Berkeley), closely followed by COSMIC on the VLA (SETI Institute plus a degree-granting university).
- **Optical instrumentation:** PANOSETI (UC San Diego).
- **Theory and survey design:** Penn State's PSETI Center.
- **Less crowded, high-novelty niches:** millimetre SETI with ALMA, and a north + south echelle-archive laser census.

These rankings are expert judgements, not probabilities of discovering extraterrestrial intelligence. No funded vacancy is asserted.

*Staff move often in this field. Check every name and post against the group's own web pages before writing to anyone.*

---

## 1. Scope and signal classes

This review covers searches aimed at **stars and stellar systems**, including wide-field surveys that pick up many stars incidentally ("stellar bycatch").

| Signal class | Typical search | Rationale |
|---|---|---|
| Narrowband radio (Hz-wide), drifting | Doppler-drift search of ~Hz-resolution spectra (Taylor tree / turboSETI, seticore, bliss) | Natural sources rarely produce sub-kHz lines; acceleration drift separates sky signals from terrestrial RFI |
| Pulsed, periodic or broadband radio | Single-pulse, periodicity and broadband-leakage searches | Radar-like and communication-like signals; unintended planetary leakage |
| Pulsed optical / NIR (ns–ms) | Photon counting with coincidence across detectors or sites | During a short pulse, a laser can outshine its host star |
| Persistent optical laser lines | Unresolved emission lines in high-resolution stellar spectra | Cheap; reuses exoplanet radial-velocity archives |
| Indirect signatures (waste heat, anomalous dimming) | Infrared excess, photometric anomalies | A different model of technology; covered only in §6 |

---

## 2. History and physical foundations

### 2.1 Historical development

**Radio**
- Cocconi & Morrison (1959) proposed searching near the 21-cm hydrogen line.
- Drake's Project Ozma (Green Bank, 1960) observed τ Ceti and ε Eridani.
- Later programmes: Ohio State's Big Ear (the Wow! signal of 1977, never confirmed as technological); Harvard's META and BETA (Paul Horowitz); NASA's High Resolution Microwave Survey (cancelled in 1993); Project Phoenix (Jill Tarter and colleagues; about 1,000 nearby stars, using Parkes and Arecibo among others); Berkeley's SERENDIP and SETI@home (Dan Werthimer and colleagues, 1999–2020).
- SERENDIP piggy-backed on other astronomers' observations. SETI@home distributed the computing rather than the telescope access.
- Arecibo was lost when it collapsed in 2020.
- **The south:** Argentina's **META II** (Guillermo Lemarchand, F. Raúl Colomb) was the main southern counterpart. Early optical work at **CASLEO** used Russian MANIA fast-photometry technology, which came from V. F. Shvartsman's work at the Special Astrophysical Observatory [1][2].

**Optical**
- Optical SETI goes back to Schwartz & Townes (1961).
- Photomultiplier coincidence searches for nanosecond pulses ran at Harvard, Berkeley and Lick from about 2000. Each was in effect a single-pixel camera observing a few thousand stars for minutes at a time.
- Harvard built the first dedicated all-sky optical SETI telescope.

**The Allen Telescope Array (ATA)** was the first SETI-optimised array (2007; 42 × 6.1 m dishes). It was underfunded for long periods.

### 2.2 Radio: the physics a student must master

- **Drift.** For non-relativistic line-of-sight acceleration *a*, the drift rate is |ν̇| ≈ ν|a|/c.
  - At 1 GHz, 1 m s⁻² gives 3.34 Hz s⁻¹. At 230 GHz the same acceleration gives about 767 Hz s⁻¹.
  - Linear drift templates fail when the curvature becomes significant. Long integrations, close-in planets and high frequencies all need special treatment.
- **Sensitivity.**
  - For an unresolved carrier, EIRP_min = 4πd²F_min.
  - With a channel-limited flux-density threshold, F_min ≈ S_min Δν, where S_min ≈ (S/N)·SEFD/√(n_pol t Δν).
  - At fixed integration time, the threshold on integrated power therefore scales as √Δν, not linearly with Δν.
  - Beam attenuation, coherence loss, drift mismatch and duty cycle must all go into a *measured* completeness function.
  - EIRP is not the transmitter's electrical power: a directional antenna sharply lowers the power that has to be radiated.
- **Architecture trade-offs.**
  - Single dishes give sensitivity and wide frequency coverage, but are vulnerable to RFI. ON/OFF cadences help, but intermittent RFI can still mimic a sky signal.
  - Interferometers add spatial localisation, simultaneous control beams, coherence across baselines and near-field rejection.
  - VLBI gives the strongest localisation test, at the cost of synchronisation and sensitivity on long baselines.
  - Commensal systems get huge observing volume. The price is non-uniform target selection, no control over cadence, and very high data rates.

### 2.3 Optical: the physics a student must master

- A diffraction-limited laser beam has an angular scale of about λ/D. The resulting directional gain is enormous, but the chance of intercepting the beam is low unless it is aimed at Earth.
- A pulsed experiment measures **photon fluence**. The expected photon count is about N ≈ E·A·η·λ / (Ω·d²·h·c), for pulse energy *E*, beam solid angle *Ω*, distance *d*, collecting area *A* and total efficiency *η*.
  - A quoted laser-power limit means nothing unless the beam geometry, pulse duration and repetition rate are stated with it.
- An echelle spectrograph at R = 60,000 resolves about 5 km s⁻¹. That is adequate for spotting unresolved continuous-wave laser lines once stellar and telluric lines are masked.
- Nanosecond searches use PMTs, APDs or SiPMs, coincidence logic and precise timestamps.
- Main contaminants: cosmic rays, atmospheric Cherenkov flashes, satellites (including glints), aircraft, instrumental artefacts and natural emission lines. Independent stations, imaging and spectral information are essential.

---

## 3. How the technology changed: three eras

### 3.1 The Breakthrough Listen generation (2016–2022)
- **Wide-bandwidth raw-voltage recording.** Green Bank recorded up to 192 Gbit s⁻¹, with GPU searching and archiving of raw voltages so the data could be reprocessed later [3].
- **Standard ON–OFF cadence** for vetting.
- **First quantitative transmitter-rate limits:** 692 stars at 1.1–1.9 GHz, then 1,327 stars at 1.1–3.45 GHz (GBT + Parkes) [3][4].
- **BLC1** (Parkes, towards Proxima Centauri) passed the automated filters but was later attributed to human interference. It led directly to the formal verification framework used today [3].
- **Machine learning:** CNN classifiers, then anomaly detection on the GBT archive (6,630 cadences of 2,623 stars) [3][5].

### 3.2 The commensal / interferometric era (2023–present)
- **Ethernet-multicast telescopes** let a SETI backend take a copy of the full data stream alongside the correlator.
  - **BLUSE on MeerKAT** has run autonomously since mid-2022. It takes in about 1.75 Tbit s⁻¹ (L-band, 64 antennas), channelises to about 1 Hz, and forms 64 coherent beams on catalogued stars in each pointing [3][6].
  - **COSMIC on the VLA** (since 2023) does the same, mostly commensal with VLASS [7][8].
- **Interferometric localisation** is now the strongest RFI discriminator. The first joint VLA + MeerKAT search (towards K2-18 b) relied on it [9].
- **Multi-site coincidence at low frequency:** LOFAR stations in Ireland and Sweden (Onsala) recording simultaneously [10].
- **"All sky, all the time" monitors:** in radio, a BL/ASTRON/Manchester monitor at Westerbork and the ALPACA concept for the ATA [3][11]; in optical, PANOSETI and LaserSETI.
- **AI built into operations:** real-time inference and AI-agent telescope control at the ATA (2026) [3][12].

### 3.3 New limits on sensitivity
- **Stellar "space weather" broadening.** Gajjar & Brown (ApJ, March 2026) showed that plasma around the *transmitting* star can broaden a Hz-wide tone before it leaves its home system. In their simulation, about 70% of nearby stars broaden a 1.42 GHz tone by more than 1 Hz and about 30% by more than 10 Hz. Active M dwarfs, about 75% of the Galaxy's stars, are the worst case [13][14].
- **Broadband leakage.** Garrett (MNRAS 2026) argues that searching only for beacons leaves out planetary-scale leakage. He proposes isolating it in deep, wide-field interferometric images [15].

---

## 4. Radio programmes

### 4.1 Breakthrough Listen (BL): Oxford, Berkeley and partners worldwide
- **Leadership:** Andrew Siemion is Principal Investigator and Director of the Oxford hub (headquarters since 2023). He also holds the SETI Institute's Bernard M. Oliver Chair for SETI and directs the Berkeley SETI Research Center [16].
- **Key people:** Steve Croft, Daniel Czech, David MacMahon, Matt Lebofsky, David DeBoer, Danny Price, Howard Isaacson. Roles and affiliations vary.
- **Funding:** The original 2015 commitment was 10 years and $100 M. The first-decade review (October 2026) does not say how BL will be funded from here [3]. **This is the main risk for any BL-linked PhD.**
- **Data:** Raw data are kept, and the public archive is a major asset for doctoral work. Storage was about 31 PB used out of about 42 PB as of March 2026 [3].

**Green Bank Telescope (USA, 100 m)**, active since December 2015:
- About 1,445 h on sky for the main star surveys; 97 nearby galaxies; Voyager 1 carrier detected; 3I/ATLAS (December 2025) [3][17].
- The best new projects go beyond straight drifting tones, calibrate completeness, or test verification methods. Adding yet another undifferentiated target list adds little.

**Murriyang / Parkes (Australia, 64 m)**, active since 2016:
- Receivers: 21-cm Multibeam, Ultra-Wideband Low (0.7–4 GHz) and CryoPAF [3][18].
- Galactic Centre surveys; BLC1; a search of 27 eclipsing TESS planets, in which a signal should switch off during secondary eclipse (Barrett, Tremblay, Addison et al. 2025) [19].
- Partners: CSIRO, University of Southern Queensland, ICRAR.

**MeerKAT / BLUSE (South Africa)** — the flagship:
- 64 × 13.5 m dishes covering UHF, L and S bands. Targets come from a Gaia-based list of about 32 million stars [3][6].
- About 1.2 million viable pointings so far, or roughly **29,000 new stars a month**. This exceeds every earlier radio SETI survey put together [3].
- Validated against the JWST S-band downlink. A sister pipeline, TRON, mines the visibility stream for pulsars and flares [3].
- Southern advantage: the Galactic Centre and bulge are observed at high elevation.
- **Leaders:** Czech (BLUSE lead), MacMahon, Heywood, Tremblay, Siemion, Peter Ma, Fernando Camilo (SARAO) [6]. A local South African co-supervisor should be negotiated.
- A 2026 MeerKAT galaxy-cluster technosignature survey (Uno et al.) is reported in the ChatGPT draft [20] but **was not independently verified here**. In any case, distant galaxies constrain only enormously powerful emitters and cannot be swapped for nearby-star limits.
- **Path forward:** SKA-Mid, whose 197 dishes will include the 64 MeerKAT antennas. The AA* configuration is expected around 2031 [21]. This is a future opportunity, not guaranteed access for a student.

**Sardinia Radio Telescope (Italy, 64 m)**, a BL partner since 2024: first high-frequency technosignature survey there (about 0.3–24 GHz) and commensal FRB work [3].

### 4.2 SETI Institute: the Allen Telescope Array and COSMIC
- **People:** Chenoa Tremblay (**COSMIC Project Scientist**; also a BL visiting scholar), Sofia Sheikh, Vishal Gajjar, Wael Farah (ATA), Alexander Pollak; Steve Croft (now also at Oxford) [22][23]. Jill Tarter and Seth Shostak are important historical and public figures. Do not assume they are available as PhD supervisors.
- **Degree partner needed:** the Institute is not a degree-granting department, so students enrol through a university partner.

**COSMIC (VLA, New Mexico)**
- Commensal backend covering about 1–12 GHz, with coherent beams, fine channelisation and voltage "postage stamps" saved around candidates [7][8].
- More than 950,000 pointings by September 2024, at about 2,000 sources per hour. No candidates survived interference removal [7].
- Path forward: the **ngVLA** era.

**Allen Telescope Array (California)**
- 28 of 42 dishes refitted with cryogenic "Antonio" feeds; BLADE beamformer backends; about 1–10 GHz [24]. Funded mainly by the Franklin Antonio bequest.
- Recent work:
  - the anti-solar-point survey (Sheikh et al. 2026), the Institute's largest ATA campaign [24];
  - 3I/ATLAS: about 74 million narrowband hits in 7.25 h, analysed with the new `bliss` pipeline [25];
  - TRAPPIST-1 and FRB 20220912A;
  - real-time AI FRB detection, and AI-agent telescope control (November 2026) [3][12].
- Lower sensitivity than the GBT or VLA. Its strength is scheduling flexibility, which suits time-coordinated and repeated experiments.

### 4.3 UCLA SETI (Jean-Luc Margot)
- Annual L-band (1.15–1.73 GHz) GBT campaigns since 2016. More than **70,000 stars** have fallen in the beams; all ~10⁸ candidates turned out to be anthropogenic [26].
- **Limit:** fewer than about 6.3×10⁻⁵ of stars within 20,000 ly host a transmitter with EIRP above about 5×10¹⁶ W (95% confidence) [26].
- Strengths: measured injection–recovery efficiency (94–99%), citizen science, AI-based RFI excision, and around 200 undergraduates trained so far [26][27]. GBT time is approved to 2027B [28].
- A new thesis here should extend the signal model or the validation methods, not just add more stars.

### 4.4 FAST (China, 500 m): Beijing Normal University and partners
- SETI is one of FAST's five key science goals. The 19-beam L-band (1.05–1.45 GHz) receiver gives the deepest narrowband sensitivity in the world. The illuminated aperture is about 300 m; the sky coverage is roughly declination −14° to +65°.
- **Programmes:**
  - TRAPPIST-1 deep search [29];
  - globular clusters, using a multibeam on-the-fly strategy [30];
  - 3I/ATLAS, ruling out transmitters above about 3 mW EIRP at the object's distance [31];
  - periodic kHz-wide signals from nearby stars (with Gajjar) [32].
- **Leaders:** Tong-Jie Zhang (BNU), Zhen-Zhao Tao (Dezhou University).
- Constraints: limited international data access, observing allocations, RFI, and L-band only. A strong project would exploit multibeam localisation and measured completeness rather than headline collecting area.

### 4.5 Europe: Manchester/Jodrell Bank and Leiden; LOFAR/NenuFAR; Westerbork
- **Michael Garrett** (Manchester; Leiden):
  - interferometric and VLBI SETI, extragalactic SETI, the BRaTs leakage framework [15][33];
  - supervised Louisa Mason's first ALMA SETI search (§4.7).
  - Access to e-MERLIN, the EVN and LOFAR depends on actual time allocations. Membership of a facility does not mean an active, funded SETI programme.
- **LOFAR dual-site search** (Johnson, Gajjar, Keane et al. 2023): simultaneous Irish and Swedish (Onsala) stations; about 0.4 million (110 MHz) and 1.3 million (190 MHz) stellar systems; rejection of local RFI by coincidence [10].
- **NenuFAR (10–85 MHz):** TESS-centred fields; about 0.9 million unique Gaia stars [34].
- **Leaders:** Evan Keane and Owen Johnson (Trinity College Dublin / Galway); Tobia Carozzi (Chalmers/Onsala).
- **Westerbork all-sky radio monitor** (BL + ASTRON + Manchester, announced 2025) [11].

### 4.6 Australia: MWA, Curtin/ICRAR, ASKAP, SKA-Low
- **Steven Tingay** (Curtin/ICRAR) and Chenoa Tremblay have published low-frequency searches of the Galactic Centre (155 MHz), 144 exoplanet systems, Vela-field stars, and the **first low-frequency extragalactic search** (about 2,800 galaxies at 98–128 MHz) [35].
- Challenges: Galactic synchrotron background, the ionosphere, and low sensitivity per star.
- ASKAP's wide field is attractive, but standard imaging products cannot recover Hz-wide carriers.
- **SKA-Low** (512 stations; AA* expected around 2029) is the future [21]. The SKA science book chapter on technosignatures (Tremblay et al. 2026) sets out the case [36].

### 4.7 Chile: ALMA and millimetre SETI (an emerging niche)
- **Mason, Garrett, Wandia & Siemion (MNRAS 2025)** carried out the first technosignature search with ALMA data:
  - archival Band 3, spectral windows centred at 90.642 and 93.151 GHz;
  - four archival observations;
  - no transmitters with EIRP above 7×10¹⁷ W [37][38].
  - The work also showed that a Galactic population model (Besançon) gives far larger "stellar bycatch" counts than Gaia cross-matching alone [39].
- **Advantages:** RFI far lower than at cm wavelengths; unmatched sensitivity above 35 GHz; precise positions; a large public archive.
- **Obstacles:** correlator channels far coarser than SETI-grade Hz resolution; very fast drift rates at high ν (see §2.2); molecular-line confusion; atmospheric coherence; limited tuning coverage.
- A good PhD would combine a validated, calibration-aware archive search (with injection recovery) with a proposal for dedicated high-resolution observations and a parallel study of stellar millimetre variability.

---

## 5. Optical and near-infrared programmes

### 5.1 UC San Diego and partners: PANOSETI (and NIROSETI before it)
- **People:** Shelley Wright (UCSD, PI), Jérôme Maire, Paul Horowitz (Harvard), Dan Werthimer (Berkeley), Jamie Holder (Delaware), Andrew Howard (Caltech), and Lick Observatory [40][41].
- **Design:**
  - many wide-field Fresnel-lens telescopes (about 99 deg² each) with fast photon counting from nanoseconds to seconds, at 350–1,650 nm;
  - coincidence between sites;
  - designed instantaneous coverage of a few thousand deg² [41].
- **Status:** prototypes at Lick, then a four-site deployment at Palomar with on-sky results published in 2025 [42]. *Design coverage is not operational coverage.* Check what is actually deployed, and what access you would have to detectors and data, before enrolling.
- **NIROSETI** (Lick, 1 m Nickel) was the first dedicated near-IR (0.95–1.65 µm) ns-pulse search [43].
- **Why it is the top optical choice:** a student can do calibration, coincidence statistics and fast-transient astrophysics (Cherenkov showers, pulsars) whether or not an artificial pulse ever appears.

### 5.2 Breakthrough Listen optical spectroscopy (APF, Keck/HIRES)
- The APF (Lick, 2.4 m) laser-line pipeline searched 1,983 spectra of 388 stars and found no convincing candidates [44]. Keck/HIRES work ran 2016–2019. Earlier archival searches by Tellis & Marcy established the method [3].
- **Southern extension (proposed, not yet a programme):** public **HARPS and ESPRESSO** archives at ESO. Such a search needs cosmic-ray rejection at detector level, barycentric correction, stellar and telluric masks, and injection completeness.
- Data volumes are tiny compared with radio voltages, so this is a low-risk computational PhD component.

### 5.3 SETI Institute: LaserSETI
- **Method:** two cameras per station, rotated 90° to each other, each behind a transmission grating, read out more than 1,000 times a second. The design is sensitive to monochromatic flashes over a range of durations, not only nanosecond pulses [45][46]. It is based on a concept by Alan Holmes; Eliot Gillum is PI.
- **Operating stations:** Sonoma (California), Haleakalā (Hawaiʻi), Sedona (Arizona), and Puerto Rico (2025), together covering about 40% of the night sky [47].
- **Planned or announced stations:** two stations for **AlUla, Saudi Arabia** (October 2026) [48]. The Canary Islands and Chile were named in earlier expansion plans [49], but their commissioning is not confirmed.
- **Trade-off:** excellent time coverage, small collecting area. A thesis could quantify exposure, satellite false positives and multi-site coincidence efficiency, with a university co-supervisor.

### 5.4 Cherenkov telescopes: VERITAS, and potentially H.E.S.S. and CTAO-South
- **VERITAS + BL** (2019–2020 plus archival data): 30 h of dedicated observations of 136 targets, and 249 archival observations of 140 targets. No pulses were found; the CALIPSO satellite lidar was detected as a check [50]. The programme has finished.
- **The south:** H.E.S.S. (Namibia) and CTAO-South (Chile) could do the same, but **no current SETI programme or approved observing mode is established** at either. A PhD would first need access to event-level data and the trigger efficiency for plane-wave optical flashes.

### 5.5 Rubin Observatory LSST (Chile): the southern optical opportunity
- There is no dedicated instrument, but the alert stream and ten-year light curves allow **spatio-temporal SETI**:
  - monitoring the SETI Ellipsoid and the Earth Transit Zone;
  - anomaly detection;
  - interstellar objects;
  - Solar System artefacts [51][52][53].
- **Groups:** James Davenport (University of Washington), Penn State PSETI (Jason Wright, Winter Parts), Steve Croft, and Kovačević, Mason et al.
- Rubin photometry cannot resolve nanosecond pulses. This is a data-science thesis, and data-rights rules for non-members apply.

---

## 6. Indirect signatures (complementary, not communication searches)

- **Project Hephaistos (Uppsala, Sweden):** Matías Suazo, Erik Zackrisson and colleagues, with Jason Wright.
  - Searched about **five million** Gaia DR3 / 2MASS / WISE sources for partial Dyson spheres, using a CNN to reject WISE confusion.
  - Found **seven candidates** worth further study [54][55].
  - Dust, blends and background galaxies are plausible natural explanations.
- **VASCO** (Beatriz Villarroel, Nordita/Stockholm): vanishing and appearing sources in historical plates versus modern surveys. Plate defects and selection effects need especially strict independent checks.
- **Penn State:** waste-heat theory and survey metrics.
- These searches constrain different models of technology from narrowband SETI. **Do not merge them into a single occurrence statistic.**
- A Swedish doctoral project combining stellar astrophysics with classification of infrared anomalies (Uppsala) is plausible. Current supervisors and funding need direct confirmation.

---

## 7. Theory, strategy and community

- **Penn State PSETI Center** (Jason Wright, director):
  - the "Cosmic Haystack" metric of how much has been searched, transmitter population models, target selection, waste heat, interpreting null results;
  - a NASA Exoplanets Research Program grant (2024, about $480k over 3 years) for radio and laser searches led by PhD student Pinchen Fan [56][57];
  - Sofia Sheikh's PhD under Wright combined radio SETI with conventional radio astrophysics, a good model to follow.
  - PSETI has no telescope of its own: secure data and observing collaborations before committing.
- **SETI Institute STRIDE** (Franklin Antonio bequest) funds new ideas, including the space-weather study [14].
- **IAU Symposium 404, *Advancing the Search for Technosignatures*** (online, March 2026; Jacob Haqq-Misra, BMSIS). The proceedings (Cambridge University Press) are the best current snapshot of the field [58].

---

## 8. Geographic overview

| Facility hemisphere | Radio | Optical |
|---|---|---|
| **North** | Green Bank (BL, UCLA), VLA/COSMIC, ATA, FAST, LOFAR/NenuFAR, e-MERLIN/EVN, Westerbork monitor, SRT | APF/Lick, Keck archive, PANOSETI, NIROSETI, VERITAS (finished), LaserSETI (CA, HI, AZ, PR; Saudi Arabia planned) |
| **South** | **MeerKAT/BLUSE**, Murriyang/Parkes, MWA, ASKAP (potential), ALMA (emerging), SKA-Mid/Low (future); historically META II | Rubin/LSST (data), ESO echelle archives (untapped), prospective H.E.S.S./CTAO-South; historically CASLEO |

- Southern access matters most for α and Proxima Centauri, nearby southern exoplanet hosts, and the Galactic Centre and bulge, where most targets are.
- Declination limits depend on latitude, elevation cut and instrument, not simply on hemisphere.
- **Southern optical SETI** has the clearest room to grow. A proposal must distinguish an *available facility* from an *established SETI programme*.

---

## 9. Key people (as of 2026)

| Programme | Key people | Base |
|---|---|---|
| Breakthrough Listen | Andrew Siemion (PI), Daniel Czech, Steve Croft, David MacMahon, Matt Lebofsky, Howard Isaacson | Oxford / Berkeley |
| COSMIC / ATA | Chenoa Tremblay, Sofia Sheikh, Vishal Gajjar, Wael Farah, Alex Pollak | SETI Institute |
| UCLA SETI | Jean-Luc Margot | UCLA |
| FAST-SETI | Tong-Jie Zhang, Zhen-Zhao Tao | BNU / Dezhou |
| Interferometric, broadband and ALMA SETI | Michael Garrett, Louisa Mason, Kelvin Wandia | Manchester / Leiden |
| LOFAR / NenuFAR | Evan Keane, Owen Johnson, Tobia Carozzi | TCD / Galway / Chalmers |
| MWA | Steven Tingay | Curtin / ICRAR |
| PANOSETI | Shelley Wright, Jérôme Maire, Paul Horowitz, Dan Werthimer, Jamie Holder | UCSD / Harvard / Berkeley / Delaware |
| LaserSETI | Eliot Gillum | SETI Institute |
| Theory / Rubin | Jason Wright; James Davenport | Penn State; U. Washington |
| Dyson-sphere IR search | Erik Zackrisson, Matías Suazo | Uppsala |

---

## 10. Ranking PhD research environments by scientific promise

### 10.1 Method
Scores are qualitative, on a 1–5 scale, weighted as follows:

| Criterion | Weight |
|---|---|
| Discovery-space expansion | 30% |
| Access to and maturity of data | 25% |
| Publishable fallback science | 25% |
| Training and methodological depth | 20% |

The scores assume a funded supervisor and usable data; if either is missing, the ranking changes. This scheme is adopted from the ChatGPT draft and extended to every programme in both drafts. Scores are expert judgement, not measured probabilities of success.

### 10.2 Combined ranking

| Rank | Environment | Disc. | Data | Fallback | Train. | **Score /5** | Main risk |
|---|---|---|---|---|---|---|---|
| 1 | **Oxford/Berkeley: MeerKAT BLUSE → SKA-Mid** | 5 | 5 | 5 | 5 | **5.00** | BL funding after 2025; data volume |
| 2 | **SETI Institute + university: COSMIC/VLA → ngVLA** | 5 | 4 | 5 | 5 | **4.75** | Commensal cadence; US funding climate |
| 3 | **UCSD: PANOSETI** | 5 | 3 | 5 | 5 | **4.50** | Small, philanthropically funded team; deployment status |
| 4= | **Penn State PSETI** (theory, strategy, Rubin) | 4 | 4 | 5 | 5 | **4.45** | No telescope of its own |
| 4= | **Manchester/Leiden: interferometric, broadband and ALMA SETI** | 4 | 4 | 5 | 5 | **4.45** | Depends on time allocations |
| 6 | **Low frequency: LOFAR2.0/NenuFAR/MWA → SKA-Low** (TCD/Galway, Curtin, Chalmers/Onsala) | 5 | 4 | 4 | 4 | **4.30** | Low sensitivity per star; ionosphere |
| 7 | **Echelle-archive laser census, north + south** (APF, HIRES, HARPS, ESPRESSO) | 4 | 5 | 4 | 4 | **4.25** | Low prior for persistent CW lasers |
| 8 | **UCLA: GBT stellar surveys** | 3 | 5 | 4 | 5 | **4.15** | Incremental unless the signal model is extended |
| 9 | **ALMA millimetre SETI** (archive + dedicated proposal) | 5 | 3 | 4 | 4 | **4.05** | Coarse channels; drift at high ν |
| 10 | **Rubin LSST spatio-temporal SETI** | 4 | 4 | 4 | 4 | **4.00** | Limits hard to make quantitative; data rights |
| 11 | **Uppsala: infrared-excess / Dyson-sphere searches** | 3 | 5 | 4 | 4 | **3.95** | Model degeneracy; indirect |
| 12 | **FAST collaboration** (BNU) | 4 | 3 | 4 | 4 | **3.75** | International access; L-band only |
| 13 | **ATA rapid-response / AI-operations testbed** | 3 | 4 | 4 | 4 | **3.70** | Lower sensitivity |
| 14 | **LaserSETI network** (with university partner) | 5 | 2 | 4 | 3 | **3.60** | Small aperture; network still being built |
| 15 | **Cherenkov optical SETI** (VERITAS archive; H.E.S.S./CTAO-South) | 4 | 3 | 4 | 3 | **3.55** | No established southern programme |

**Notes on the ranking**
- **If you weight novelty more heavily,** move ALMA (9) above UCLA (8). The ChatGPT draft did this. A risk-averse applicant should keep the order shown.
- **The tie at rank 4:** prefer PSETI for broad SETI training, and Manchester for radio-interferometric depth and close links to Oxford and the SKA.
- **Optical-only order:** PANOSETI → echelle archives → Rubin → LaserSETI → Cherenkov. The last two move up if data access is guaranteed.
- **Europe:** the main entry points are Oxford, Manchester, TCD/Galway, Chalmers/Onsala (radio instrumentation, LOFAR) and Uppsala (Hephaistos). For a Nordic base, an Onsala/Chalmers radio thesis or an Uppsala infrared-anomaly thesis are the realistic routes. Both need SETI co-supervision arranged with Oxford or Manchester.
- This ranking is not a judgement of institutional quality.

---

## 11. Ranked thesis projects

1. **A commensal interferometric census of nearby stars that accounts for stellar activity (MeerKAT/COSMIC).**
   - Build a Gaia-selected sample, together with the selection function at the level of individual observations.
   - Use coherent-beam searches with injection recovery and spatial RFI rejection.
   - Model EIRP, frequency, drift, duty cycle and repeat coverage.
   - New ingredient: apply the Gajjar & Brown broadening framework [13] to derive transmitter-rate limits *as a function of stellar type and activity*.
   - Deliverables: a validated pipeline, a population-constraint paper, and an RFI/transient paper. This project exploits the biggest change in observing scale the field has seen and feeds directly into SKA survey design.
2. **Fast optical transient discovery with multi-station coincidence (PANOSETI).** Calibrate photon fluence and timing; pass simulated flashes through the real detector response; build a coincidence classifier; publish exposure maps. Instrumentation and time-domain science provide the fallback.
3. **Beyond linear drifting tones (BL/COSMIC/ATA archives).** Search for curved, broadened, periodic, intermittent and selected broadband-modulation signals. Compare against linear templates using blind injections and fixed false-alarm budgets. Do not train only on idealised synthetic signals.
4. **An optical laser census using northern and southern echelle archives.** Cross-match nearby Gaia stars with APF, HIRES, HARPS and ESPRESSO data. Use instrument-specific line-spread functions, cosmic-ray tests and telluric masks. Quote luminosity limits under explicit beam assumptions. A good source of an early first-author paper.
5. **Low-frequency stellar technosignatures and natural coherent emission (MWA/LOFAR/NenuFAR).** Separate stellar bursts, auroral emission, ionospheric effects and RFI. Produce a joint population study of stellar radio emission alongside transmitter limits. Good preparation for SKA-Low.
6. **Millimetre technosignatures with ALMA.** Start from a fixed archive sample of nearby stars. Validate phase conventions, astrometry, channel response, atmospheric coherence and injection recovery. Derive conditional completeness, then propose a high-resolution pilot. Do not make thesis completion depend on any future correlator upgrade.
7. **Broadband planetary leakage and interferometric localisation (BRaTs).** Use physically motivated spectra and polarisation models, consider confusion with stellar and planetary emission, and test with VLBI or connected arrays. A null result should constrain a *defined* class of emitters.
8. **Time-coordinated beacon searches.** Treat Earth-transit-zone stars, conjunctions and the anti-solar point as explicit hypotheses, with untargeted control samples. The ATA's scheduling flexibility is valuable here.
9. **Spatio-temporal optical SETI with Rubin.** Monitor the SETI Ellipsoid and Earth Transit Zone in the alert stream; flag interstellar-object anomalies; detect anomalies in light curves with calibrated false-alarm rates.
10. **A southern optical pulse survey** (H.E.S.S./CTAO event streams or southern LaserSETI stations). Establish data access first. Model trigger efficiency and atmospheric backgrounds. High potential, higher operational risk.
11. **Infrared excess and anomalous stellar photometry** (Gaia/WISE plus spectroscopy). A worthwhile result on stellar and dust populations even if every anomaly proves natural. Indirect signatures are more model-degenerate than a localised coherent signal.

---

## 12. Doctoral structure, safeguards and statistics

**Suggested timeline**
- **Year 1:** secure data rights and the supervisor's commitment; reproduce one published result; fix the selection and validation rules; produce a short methods paper.
- **Year 2:** build and validate the new search, with completeness measured by blinded injections; publish the pipeline and first survey.
- **Year 3:** extend the sample or observing modes; run independent confirmation tests; publish population limits and conventional astrophysics.
- **Year 4 (where available):** instrument commissioning or follow-up.

**Questions to ask before accepting an offer**
- Is the supervisor's time funded?
- Are raw (or adequately resolved) data already accessible?
- Has telescope time been awarded?
- Who owns the pipeline?
- What is the plan for first-author papers?
- What happens if a new instrument is late?
- For BL-linked projects: what funds stipends and computing after the original 10-year commitment?

**General advice**
- Arrange co-supervision in mainstream astrophysics or instrumentation.
- Apply to the degree-granting university, not to the telescope or the independent institute.
- UK DPhil/PhD, US, Australian and South African doctorates differ in length and funding. Confirm that international fees and the stipend are covered.

**Standards for a defensible thesis**
- Publish the selection function, completeness as a function of transmitter parameters, calibrated false-alarm rates, the provenance of every candidate, the software, and reproducible null results.
- For independent observations with common occurrence probability *f* and conditional completeness *qᵢ*, P(no detection) = ∏(1 − f qᵢ). This constrains only the specified transmitter model, not the fraction of all stars hosting intelligence.
- Optical surveys should report fluence and exposure against pulse repetition rate, rather than force a comparison with radio EIRP.
- Never treat non-detection as proof of absence.
- Always build in a non-SETI output (FRBs, pulsars, flare stars, fast optical transients, stellar spectroscopy). It strongly improves postdoc prospects.

---

## 13. Overall assessment

1. **Null results now carry weight.** UCLA's limit of fewer than about 6×10⁻⁵ of stars within 20,000 ly hosting transmitters above about 5×10¹⁶ W [26], together with BL's MeerKAT sample of millions of stars [3], has turned radio SETI into a source of quantitative population limits. Within about 5 years, commensal surveys should push the fraction of stars with powerful L/S-band beacons below about 10⁻⁶.
2. **The largest remaining gaps:** below 300 MHz; above 10 GHz (where ALMA has only just begun); non-narrowband signals (pulsed, leakage, broadened by stellar plasma); wide-field optical pulses; and the southern optical sky as a whole.
3. **The south matters more in the next decade:** MeerKAT → SKA-Mid, MWA → SKA-Low, ALMA, Rubin, and potentially CTAO-South.
4. **AI is now part of the instruments,** in triage, anomaly ranking and telescope control [3][12][59].
5. **The main risk is funding, not science.** The field still depends heavily on private money (Breakthrough, the Franklin Antonio bequest, Bloomfield), although NASA's 2024 PSETI award shows federal support returning [56].
6. **The decisive factor for a student** is a committed supervisor with real data and a funded plan, not the chance of a historic detection.

---

## 14. Reconciliation notes: where the two drafts disagreed

| Item | Claude draft | ChatGPT draft | Resolution |
|---|---|---|---|
| Tremblay's title | COSMIC lead | "SETI chair" | **COSMIC Project Scientist**, SETI Institute; BL visiting scholar [22][23] |
| MeerKAT/BLUSE data rate | ~1.75 Tbit s⁻¹ | "nearly 5 Tbit s⁻¹" (Oxford page) | Kept 1.75 Tbit s⁻¹ (L-band, 64 antennas) from the 2026 engineering review [3]. The higher figure may include other modes or bands and was not checked. |
| ALMA search sample | not covered | "28 stars" | Verified: **four archival observations**, two Band 3 windows, EIRP limit 7×10¹⁷ W [37][39]. The "28 stars" figure was not confirmed and has been dropped. |
| LaserSETI sites | CA, HI, AZ, PR | adds Canary Islands, Chile plans | CA/HI/AZ/PR operating [47]; **Saudi Arabia (AlUla) announced October 2026** [48]; Canary Islands/Chile named in earlier plans only [49] |
| FAST sky access | — | "narrow declination range" | Roughly δ −14° to +65°; described as limited, not narrow |
| MeerKAT galaxy-cluster survey (Uno et al. 2026) | — | cited | **Not independently verified**; kept with a flag [20] |
| ALMA ranking | absent | rank 7 | Included, scored 4.05 (rank 9); moves above UCLA if novelty is favoured |
| Indirect signatures | omitted | Hephaistos, VASCO | Added (§6); Hephaistos figures verified [54][55] |
| History / physics | brief | detailed | ChatGPT's material retained (§2), with formulas checked |

---

## References

1. Lemarchand et al. (1993), *Radio and optical SETI from the southern hemisphere*, SPIE — https://technosearch.seti.org/wp-content/uploads/2018-09/RadioandopticalSETIfromthesouthernhemisphere.pdf
2. Historical optical SETI bibliography — https://technosearch.seti.org/optical-list/
3. MacMahon, D. H. E. & Czech, D. J. (2026), *The First Decade of Breakthrough Listen*, IAC-26 — https://arxiv.org/abs/2610.07482
4. Price, D. C. et al. (2020), *1327 Nearby Stars over 1.10–3.45 GHz* — https://arxiv.org/abs/1906.07750
5. *A Novel Technosignature Search in the BL GBT Archive* (2024) — https://arxiv.org/abs/2412.05786
6. Czech, D. J. et al. (2026), *BL's Automated Commensal Technosignature Survey with MeerKAT* — https://arxiv.org/abs/2607.23651
7. Tremblay, C. D. et al. (2025), *COSMIC's Large-scale Search during VLASS*, AJ 169, 122 — https://doi.org/10.3847/1538-3881/ad9ea5
8. Tremblay, C. D. et al. (2023), *COSMIC backend on the VLA* — https://arxiv.org/abs/2310.09414
9. Tremblay, C. D. et al. (2026), *Narrowband search toward K2-18 b with the VLA and MeerKAT*, AJ 171, 210 — https://doi.org/10.3847/1538-3881/ae448e
10. Johnson, O. A. et al. (2023), *Dual-site LOFAR technosignature search*, AJ 166, 193 — https://arxiv.org/abs/2310.15704
11. Breakthrough Initiatives, *All Sky, All The Time* (May 2025) — https://breakthroughinitiatives.org/News
12. GCN (Nov 2026), *AI agents now steer SETI's telescope* — https://gcn.com/ai-agents-steer-seti-telescope/22979/
13. Breakthrough Listen (Mar 2026), *Space weather could be hiding alien signals* — https://breakthroughlisten.physics.ox.ac.uk/articles/space-weather-around-distant-stars-could-be-hiding-alien-signals
14. SETI Institute (Mar 2026), *Why SETI might have been missing alien signals* — https://seti.org/news/why-seti-might-have-been-missing-alien-signals
15. Garrett, M. A. (2026), *Broadband Radio Technosignatures (BRaTs)*, MNRAS 549 — https://arxiv.org/abs/2605.10212
16. Oxford Physics, Andrew Siemion — https://www.physics.ox.ac.uk/our-people/siemion
17. Berkeley SETI, *BL observations of 3I/ATLAS* — https://seti.berkeley.edu/atlas
18. Breakthrough Listen, *Parkes Observatory* — https://breakthroughlisten.physics.ox.ac.uk/article/parkes-observatory
19. Barrett, R. et al. (2025), *27 eclipsing TESS exoplanets*, PASA — https://arxiv.org/abs/2506.13459
20. Uno et al. (2026), MeerKAT galaxy-cluster survey (as cited by the ChatGPT draft; not verified) — https://doi.org/10.3847/1538-3881/aeaa4c
21. *Dawes Review 13: The Dynamic Radio Sky* (2025) — https://arxiv.org/abs/2511.10785
22. SETI Institute, Chenoa Tremblay — https://seti.org/our-scientists/chenoa-tremblay
23. Breakthrough Listen, Chenoa Tremblay — https://breakthroughlisten.physics.ox.ac.uk/people/chenoa-tremblay
24. *A Technosignature Survey of the Anti-Solar Point with the ATA* (2026) — https://arxiv.org/abs/2610.07065
25. Sheikh, S. Z. et al. (2026), *3I/ATLAS with the ATA*, AJ 172, 1 — https://arxiv.org/abs/2512.18142
26. Margot, J.-L. (2026), *Ten years of UCLA SETI with the GBT* — https://arxiv.org/abs/2605.05408
27. Margot, J.-L. et al. (2023), *11,680 stars with the GBT*, AJ 166, 206
28. GBT proposal GBT25B-302 — https://dss.gb.nrao.edu/project/GBT25B-302/public
29. Song, G.-Y. et al., *TRAPPIST-1 with FAST* — https://arxiv.org/abs/2509.06310
30. Huang, B.-L. et al. (2025), *FAST-SETI Globular Cluster Survey I* — https://arxiv.org/abs/2511.21085
31. Li, J.-K., Tao, Z.-Z. & Zhang, T.-J. (2026), *3I/ATLAS with FAST* — https://arxiv.org/abs/2603.19023
32. Hu, Y. et al. (2026), *Periodic kHz-wide signals* — https://arxiv.org/abs/2601.14630
33. Garrett, M. A. (2018), *Wide-field interferometric SETI* — https://arxiv.org/abs/1810.07235
34. Campion, R. (TCD), *NenuFAR technosignature search* — https://www.maths.tcd.ie/~rcampion/Projects/BL_Talk_RC.pdf
35. Tremblay, C. D. & Tingay, S. J. (2024), *Extragalactic search with the MWA* — https://arxiv.org/abs/2408.10372
36. Tremblay, C. D. et al. (2026), *SETI with the SKA*, AASKA II — https://arxiv.org/abs/2606.27565
37. Mason, L. A., Garrett, M. A., Wandia, K. & Siemion, A. P. V. (2025), *Conducting High Frequency Radio SETI using ALMA*, MNRAS — https://arxiv.org/abs/2411.19827 ; https://doi.org/10.1093/mnras/stae2714
38. Astrobiology.com (Dec 2024) on Mason et al. — https://astrobiology.com/2024/12/02/conducting-high-frequency-radio-seti-using-alma/
39. Astrobiology.com (Jul 2026), *Could alien signals be hiding on a different radio channel?* — https://astrobiology.com/2026/07/25/could-alien-signals-be-hiding-on-a-different-radio-channel/
40. PANOSETI — https://panoseti.ucsd.edu/
41. Wright, S. A. et al. (2018), *PANOSETI specifications*, SPIE — https://arxiv.org/abs/1808.05772
42. Johnson, A. et al. (2025), *PANOSETI on-sky results at Palomar*, SPIE — https://escholarship.org/uc/item/95m3m2c6
43. NIROSETI — https://en.wikipedia.org/wiki/NIROSETI
44. Zuckerman, A. et al. (2023), *APF laser search pipeline*, AJ 165, 114 — https://arxiv.org/abs/2301.06971
45. SETI Institute, LaserSETI — https://www.seti.org/projects/laserseti/
46. SETI Institute (2021), *LaserSETI installs 2nd observatory at Haleakalā* — https://archive.seti.org/press-release/laserseti-installs-2nd-observatory-haleakala-observatory
47. SETI Institute (Sep 2025), *LaserSETI expands to Puerto Rico* — https://www.seti.org/news/laserseti-expands-network-to-puerto-rico-growing-toward-allsky-coverage
48. SETI Institute (Oct 2026), *LaserSETI stations to Saudi Arabia (AlUla)* — via https://www.seti.org/news/
49. TechRadar, *SETI gets a laser update* — https://techradar.com/news/seti-gets-a-laser-update-to-help-seek-out-alien-life-among-the-stars
50. VERITAS Collaboration (2023), *VERITAS/BL optical search*, AJ 166, 84 — https://arxiv.org/abs/2306.17680
51. Davenport & Bianco, *Rubin LSST TVS Roadmap* — https://arxiv.org/abs/2208.04499
52. Parts, W. et al. (2025), *Solar System technosignatures with Rubin*, BAAS 57
53. Kovačević, A. B. et al. (2026), *Technosignature searches with Rubin LSST* — https://arxiv.org/abs/2606.00574
54. Suazo, M. et al. (2024), *Project Hephaistos II*, MNRAS 531, 695 — https://doi.org/10.1093/mnras/stae1186
55. arXiv version — https://arxiv.org/abs/2405.02927
56. Penn State (Dec 2024), *PSETI awarded NASA grant* — https://science.psu.edu/news/penn-state-extraterrestrial-intelligence-center-awarded-nasa-grant
57. Wright, J. T., Kanodia, S. & Lubar, E. (2018), *How Much SETI Has Been Done?*, AJ 156, 260
58. IAU Symposium 404 — https://www.iau.org/IAU/Science/Scientific-Meetings/IAUM2026/IAUS404.aspx
59. *The Robots are Coming: AI Searching for ETI* (2026) — https://arxiv.org/abs/2610.04449
