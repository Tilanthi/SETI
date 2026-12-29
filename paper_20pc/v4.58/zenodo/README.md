# Data and code for: An Archival ALMA Search for Narrowband Radio Signals from Stars within 40 pc

Glenn J. White (The Open University; RAL Space) and Robin Dey (OpenKalki, P73 CIT Road, Entally, Kolkata 700014, West Bengal, India; openkalki@proton.me; ORCID 0009-0008-5169-2461)

Version v4.58 of the paper. Please cite the paper and this deposit:

> White G. J., Dey R., 2026, *An Archival ALMA Search for Narrowband Radio Signals from Stars within 40 pc*, data and code, Zenodo, doi:10.5281/zenodo.XXXXXXX

## What this deposit contains

The paper searches public ALMA observations of stars within 40 pc for unresolved, possibly drifting, narrow-band carriers
at the stellar positions, compares the features found with noise-only surveys built from off-star positions in the same
data, and sets per-system upper limits on the equivalent isotropic radiated power from injected carriers.

| folder | content |
|---|---|
| `paper/` | the PDF and exactly the LaTeX files (sections, tables, number macros, figures) it compiles from |
| `data_record/ALMA_Technosignatures_40pc.zip` | the data record of the search: catalogues of the sample, execution blocks and spectral windows; features above the detection threshold; injection-recovery and sensitivity tables; per-window and per-system limits; statistics; the pipeline and figure programs (see the README and documentation/column_descriptions.md inside) |
| `tables_v4.58/features_and_vetting/` | every feature above the detection threshold at the stellar positions (star, array, EB, frequency in the star frame, T, drift range, T at zero drift, nearest line, repeat readings), drift profiles, coincidence tests in sky and baseband frequency, independent-calibration fits, the zero-event count, beta Pic sessions |
| `tables_v4.58/paper_tables/` | tables summarised in the paper text (corrections and uncertainties of the upper limits) |
| `tables_v4.58/chance_comparison/` | the noise-estimate inventory of every window, counts against threshold for the stars and the noise-only copies of the survey, the comparison tables |
| `tables_v4.58/upper_limits/` | per-system upper limits (nominal, favourable and adverse coherence; coherence value and how it was obtained), coarse-channel limits, the occurrence curve, flux-scale comparison, Table 1 counts |
| `tables_v4.58/occurrence/` | searched slice per system, Breakthrough Listen comparison, habitable-zone planets |
| `tables_v4.58/bl_comparison/` | Breakthrough Listen comparison: published limits, thresholds and the points drawn in the comparison figure |
| `tables_v4.58/eps_eri_beam/` | epsilon Eridani: pointing offset, primary-beam correction and the uncertainty of its limit; primary-beam response at the planet position; the separate uncertainty terms of every limit (flux scale, continuum offset, coherence) |
| `tables_v4.58/coarse_windows_fine_systems/` | the low-resolution (coarse-channel) windows of the systems with fine-channel data and of van Maanen's Star: windows searched, features against the blank-sky prediction, limits and coverage |
| `tables_v4.58/clouds_and_species/` | molecular-cloud velocities along the lines of sight to the stars with CO features, and the molecular species and transitions masked |
| `tables_v4.58/search_reruns/` | line-frequency rates of the blank-sky positions, the other observations searched at the peak frequencies, features found there |
| `tables_v4.58/upper_limits/qi_E_L.csv` | detection probability q_i(E) of every system at each EIRP E (the occurrence figure, lower panel) |
| `tables_v4.58/figures_data/` | the data drawn in the figures new in this version (molecular-line example, limit illustration) |
| `tables_v4.58/upper_limits/table7_coarse_systems_L.csv` | low-resolution (coarse-channel) limits of every system |
| `tables_v4.58/extraction_at_star/` | the spectra extracted at the stellar positions: window lists, feature rows, off-star rows, early-cycle position frames and the injection-recovery limits of the fine windows |
| `alma_projects/` | the 101 ALMA project codes used (`alma_project_codes.csv`, with the ADS/JAO.ALMA citation form and the acknowledgement sentence) and the project of every main-sample EB |
| `code/v4.58/` | the generators of the tables above and of the paper's number macros; `figures/` = the figure programs (occurrence and recovery figures, new figures of this version) |

## Licence

Program code (`*.py`, `*.sh`): MIT (`LICENSE`). Everything else: CC BY 4.0 (`LICENSE-DATA`).

## File manifest

SHA-256 of every file is also in `MANIFEST.sha256` (`sha256sum -c MANIFEST.sha256`).

| file | bytes | sha256 | content |
|---|---|---|---|
| `.zenodo.json` | 2187 | `a1d2b67c62c8850e5c1711785d0938d80463d872301e3e198e03fe8ae71c315c` | Zenodo metadata |
| `LICENSE` | 1085 | `45b57b8ced5a4f55f3949794f6f37278434e2f8e075060067d90bfbe8502866e` | MIT (code) |
| `LICENSE-DATA` | 183 | `b61da6c7ea95683e45c892a900823b0627b1490d1e3140165b6faef99c3adce8` | MIT (code) |
| `alma_projects/ACKNOWLEDGEMENT.txt` | 2978 | `a8514dd171a77f062cc6366398b1509c7a24c40e71d01c4e47208483fed3c3a7` | ALMA project codes, EBs used and the set each EB belongs to |
| `alma_projects/alma_project_codes.csv` | 12338 | `91d538b4e6b83f561245745ff97df92c72684337c726466316211fa74b58f341` | ALMA project codes, EBs used and the set each EB belongs to |
| `alma_projects/eb_membership.csv` | 105057 | `9928e977811fbb02d34ca85b1f9a2ba19f7a1aedce9cc9ee3745fc411fd66d37` | ALMA project codes, EBs used and the set each EB belongs to |
| `alma_projects/main_sample_eb_projects.csv` | 26198 | `26682a7c74ec28c75415c5e6df7eefcec50af076d6cb4f49a57134395ee977e3` | ALMA project codes, EBs used and the set each EB belongs to |
| `alma_projects/project_membership.csv` | 13652 | `5004337808b5fb4831ff24c9244e1aec97387daea259bdce1e2e2946efee993e` | ALMA project codes, EBs used and the set each EB belongs to |
| `code/v4.58/bl_comparison/l48_bl_copy.py` | 3236 | `6b70978c15c30a779ed40744f6002380d7a0ea01fc8fb8a394c27cd272a9f217` | analysis code of this version |
| `code/v4.58/bl_comparison/z_r53_copy.py` | 10391 | `5cfecf2162a9ea14d1a41c1473028b6684c8a0c56f90808d4339ad0b78065bde` | analysis code of this version |
| `code/v4.58/bl_comparison/z_r54.py` | 7720 | `762e0c339e93959b65b967048766d9ad81a4b7d5e0c7da3a2042430f0a3f46eb` | analysis code of this version |
| `code/v4.58/chance_comparison/acct_n51.py` | 1695 | `8a512ccda19c1503f70e633ea53b33adf26044203aeb45627dc4754afceb50e0` | analysis code of this version |
| `code/v4.58/chance_comparison/br_in_r55.py` | 903 | `c53b2780954db2619e7a821f625d47f6dd16db20882872dfad9798c20e2d0dda` | analysis code of this version |
| `code/v4.58/chance_comparison/ctl_hyd.py` | 3633 | `24f113d96c9c1b2ceb777f9ac9304d4944da31ca5097534dc7a7eeb18d79f093` | analysis code of this version |
| `code/v4.58/chance_comparison/dbg58.py` | 541 | `3613fec7edb59717fe7cb363886d7d232a640c284121d2ad849d2dc9734a1396` | analysis code of this version |
| `code/v4.58/chance_comparison/drift_match_n46.py` | 3068 | `3fd1e8f02b87023d94d0e8ec8309854f5a6956d1e06767b3d9b1233619ca3677` | analysis code of this version |
| `code/v4.58/chance_comparison/gas/ctl_hyd.py` | 3633 | `24f113d96c9c1b2ceb777f9ac9304d4944da31ca5097534dc7a7eeb18d79f093` | analysis code of this version |
| `code/v4.58/chance_comparison/gas/gas_hyd.py` | 3626 | `0285d187210647d3ee3e38d0f96c1937e0d4b469ab5657f07dcbdacf2cdeda62` | analysis code of this version |
| `code/v4.58/chance_comparison/gas/mk_in.py` | 880 | `3e112286d3bd4b9ea6934c91d101854447e9c9473176a5c51eb6203cce965f8d` | analysis code of this version |
| `code/v4.58/chance_comparison/gas_hyd.py` | 3626 | `0285d187210647d3ee3e38d0f96c1937e0d4b469ab5657f07dcbdacf2cdeda62` | analysis code of this version |
| `code/v4.58/chance_comparison/hyd54/lr_hyd_r54.py` | 2183 | `e17d743e58b16cc26d0f2dfe8d7d32651c83b4b094c4b7bcf3076dbb87b62519` | analysis code of this version |
| `code/v4.58/chance_comparison/hyd56/vc2_posthoc_r56.py` | 1710 | `752feadfdd4590b25707a9aa4a8bb1db9273a23b0ada603dcaa05bc1c000ce13` | analysis code of this version |
| `code/v4.58/chance_comparison/hyd56/vc_hyd_r56.py` | 4765 | `397006feefad5e0cc86b63cb1df6a8c9c9825846c07cb1dfdbd20f1eb811cc37` | analysis code of this version |
| `code/v4.58/chance_comparison/hyd58/found_thin_r58.py` | 1146 | `609550970cca27ed41afe5d77ac9caedb538fed3954c0a94f12848b569692765` | analysis code of this version |
| `code/v4.58/chance_comparison/hyd58/nonco_hyd_r58.py` | 6151 | `47d344f1586579806b3bffa00bc133b7b79276d4b49dfa8f9f49568fa5797854` | analysis code of this version |
| `code/v4.58/chance_comparison/hyd58/thr_thin_r58.py` | 3258 | `efbc6c8a96386dfb2cf271f5c3fb8c0367c7c8b6603f57dbc87fdce71021b6ed` | analysis code of this version |
| `code/v4.58/chance_comparison/k46_r46.py` | 31132 | `fec06777b2276c03cd43a38ea9aad7a0f8528aa8f04189f3ffa8fa771dd17593` | analysis code of this version |
| `code/v4.58/chance_comparison/k_r46.py` | 27052 | `b8a15b7c01c60cca7530f637c8ccfed8a27559d776e0924e249a0cf133378689` | analysis code of this version |
| `code/v4.58/chance_comparison/lines_check_r53.py` | 7867 | `78ac3b8519fd83c77b973ec9c4ceee07d678b1a2f204144b62372a871f2bdb5b` | analysis code of this version |
| `code/v4.58/chance_comparison/lines_query_r53.py` | 1306 | `b9c758d852c7f904c29f9c6f5bba171854e183657cc521bcdb5481726c6dddee` | analysis code of this version |
| `code/v4.58/chance_comparison/lines_r53.py` | 4769 | `2dc4ca2e8e5a8603a3a6768be910798b06c5bfaaf2409031a43147bbfee5d97c` | analysis code of this version |
| `code/v4.58/chance_comparison/lines_tier_r53.py` | 2032 | `af134ae5883f17927ad0b17001917689d949d45da28473efc9acecad3bd52b02` | analysis code of this version |
| `code/v4.58/chance_comparison/lobomad_np.py` | 1841 | `f928aa968003a92b4fde413cca6b8b1251ea5c76241bee613dc4dbfb554d4287` | analysis code of this version |
| `code/v4.58/chance_comparison/lr_block.py` | 4202 | `7b338edf8a9c833067a1bfdadcf5a9df3ea7345ea08b8c7987a31038e0b7d6b8` | analysis code of this version |
| `code/v4.58/chance_comparison/lr_in_r54.py` | 875 | `5c4edb49d99d863eb4ab7b1e990b2049b853a3ff72e39b7a2cfa6aec176d86cb` | analysis code of this version |
| `code/v4.58/chance_comparison/mk_in.py` | 880 | `3e112286d3bd4b9ea6934c91d101854447e9c9473176a5c51eb6203cce965f8d` | analysis code of this version |
| `code/v4.58/chance_comparison/n47_ana.py` | 31651 | `07542f05caadde5cdefb3dbb96276651496a73af719165c4606fb1e7637b7b22` | analysis code of this version |
| `code/v4.58/chance_comparison/n47_macros.py` | 9177 | `caa9f96c8577ab9c7564bf0f1af74401c7c42e5b71f8762e9d34d0c29b9768c3` | analysis code of this version |
| `code/v4.58/chance_comparison/n47_prep.py` | 4704 | `4e24003967d37aa640ecbfc8ea21c939572e0f4a70096457fc0e258fc3769017` | analysis code of this version |
| `code/v4.58/chance_comparison/n48_core.py` | 4835 | `659e5e900b6d59a5fe931dca9773b7a8cc88a4086fd378c14eb10b5ca86eae76` | analysis code of this version |
| `code/v4.58/chance_comparison/n48_n1.py` | 12919 | `5cc8117c9eaffeeb3e6aabbb14d876d25d23e353fc60fe75fcec42fc5f9fdea9` | analysis code of this version |
| `code/v4.58/chance_comparison/n48_pc.py` | 4815 | `4953bdd6058b852a4532c0126408bf148e2fe81f20303f8884b43e643ad7cf71` | analysis code of this version |
| `code/v4.58/chance_comparison/n49lib.py` | 29882 | `6d92816525b5371e322b03d4f2a61b63dc026306c0d9829165c227e3d331f3c8` | analysis code of this version |
| `code/v4.58/chance_comparison/n50lib.py` | 53141 | `ccdc0fd2e5fcac4504143719e35439c71f5b4e8c85465f3668319b76392cc8d9` | analysis code of this version |
| `code/v4.58/chance_comparison/n51_ctl6.py` | 3856 | `a523a68b2a96246c9e8bea9b30fc91168eb6c0b496abfa44adb7b7255b4f2acf` | analysis code of this version |
| `code/v4.58/chance_comparison/n51_ctl6b.py` | 1645 | `d1e5848b7ff27b7862a55df4ea66254e0a6a10a1c918cafcf3f9fabebe8cce8f` | analysis code of this version |
| `code/v4.58/chance_comparison/n51_ctl6c.py` | 1651 | `b16c162cbed7df7b13e2a6173b52050bee9238f6ef2bf69bda0bf682eab244e1` | analysis code of this version |
| `code/v4.58/chance_comparison/n51_geom5.py` | 2362 | `3656c0e75b0556d8afa0120aef14dc0ea7a664f0bc8f147c6f0424f23660b873` | analysis code of this version |
| `code/v4.58/chance_comparison/n52_val.py` | 2109 | `70aae03ced3dde4eaef988fa75822189073c9ac2b7197f08c22ec63c6aa8d04b` | analysis code of this version |
| `code/v4.58/chance_comparison/n57_posthoc_cand.py` | 1841 | `0f6acf6f13201a81eee405f0c58ae1ef459e5860925c275987ec0bf6f231e44a` | analysis code of this version |
| `code/v4.58/chance_comparison/n58_addendum.py` | 4693 | `d078d6f6c4ef8134b86289ba4c03424b7937f8886c2f7e22d976cfa7dbb0c0dc` | analysis code of this version |
| `code/v4.58/chance_comparison/n58_block.py` | 27359 | `1c2bd811fb88a98fe09f4a3ba2e524431eba5d39ff9e5a933301bf7a847f7922` | analysis code of this version |
| `code/v4.58/chance_comparison/n_r46.py` | 67592 | `68e42dad223fc7e7b62e94b05eb9b2cfa71875feab40b810fff267d1a84b7415` | analysis code of this version |
| `code/v4.58/chance_comparison/n_r47.py` | 850 | `c25dd4738aa80fe905a04b551c6e0fc9dcb13a5e8c426a662445f53150b08acd` | analysis code of this version |
| `code/v4.58/chance_comparison/n_r48.py` | 20855 | `9a94de03e4ae7b05608ac0fa7a67045b693b7865bc3ba5d9d2998bcefdc7e06c` | analysis code of this version |
| `code/v4.58/chance_comparison/n_r49.py` | 29792 | `83b22d07a8aa8a09f61bd0a8f9f2419815918c39fa1b676a15915097368f9bd7` | analysis code of this version |
| `code/v4.58/chance_comparison/n_r50.py` | 53075 | `b6062d0962495e9551b9564102f3b5e47f883fce748b6c8fbda85c0ad8722af7` | analysis code of this version |
| `code/v4.58/chance_comparison/n_r51.py` | 17055 | `52175985a5c3a0ed9476992545e720bca9b1b33fc9138f4b50d0a6cd46e56b66` | analysis code of this version |
| `code/v4.58/chance_comparison/n_r52.py` | 51432 | `0c52b3dbe06bf699147aad6d98d523d1f521292d31192f02dc25e0bd86118b63` | analysis code of this version |
| `code/v4.58/chance_comparison/n_r53.py` | 66632 | `986c121c71efde0d970f37f1164142dd33ccb96e68712e50f646b317f8a9490f` | analysis code of this version |
| `code/v4.58/chance_comparison/n_r54.py` | 83862 | `14abb18978c7f7881d53b79bafad7896eed11a410934984fff095cca8cdb04a0` | analysis code of this version |
| `code/v4.58/chance_comparison/n_r55.py` | 100295 | `8c02e41b38770ff46bc15ed3d82fe15ab32246478a5c54f46bd731801502ab48` | analysis code of this version |
| `code/v4.58/chance_comparison/n_r56.py` | 119212 | `bac06fa259bcf043e8575f1d4fd04b4fa19445ebc8ceb45c0cab114c07394e21` | analysis code of this version |
| `code/v4.58/chance_comparison/n_r57.py` | 141356 | `994febd8a8e81597e208d9a8852c6963e972ae622949c41a7be85e12912cbdd0` | analysis code of this version |
| `code/v4.58/chance_comparison/n_r58.py` | 141790 | `6f89da4c32a48fcbf335718a236bea03b9e557e0ca9dfb01e8a96e153492ec25` | analysis code of this version |
| `code/v4.58/chance_comparison/nullsim_r44.py` | 6340 | `cac38547f7203339841d95c5260ad24c69cb7fe8f81e40e5fe3d7993ec9c1547` | analysis code of this version |
| `code/v4.58/chance_comparison/reimpl_n51.py` | 4377 | `c38f2834679c8c846dde649d5f6e21c27039e397f304de1886f2a3257ac14e14` | analysis code of this version |
| `code/v4.58/chance_comparison/selfunc_dedup_n52.py` | 54205 | `3a6d119617e31bfd00726020f2bf5311d9508708c2aa33bc51c8a354b06c76ca` | analysis code of this version |
| `code/v4.58/clouds_and_species/g_r58.py` | 6016 | `69b7cd12d097befa18863ece4aeb130474618e01b7a4a33896b1aaf5c6cd1ac0` | analysis code of this version |
| `code/v4.58/coarse_windows_fine_systems/c58_rank.py` | 7947 | `54cb10ff07491f9745e5a95dfeb0d478946c5426ca16db0275e8e97cae41572d` | analysis code of this version |
| `code/v4.58/coarse_windows_fine_systems/c_r58.py` | 11194 | `8787a19e52754bc0bc7082dc143f9151e6aab473f21052203d3215a6d3f71a60` | analysis code of this version |
| `code/v4.58/eps_eri_beam/e_r58.py` | 16182 | `7cf1bce3b13d77ccb7b734a3c0933a89a6b52c5dbcfc1823ba463cc2622f85c3` | analysis code of this version |
| `code/v4.58/extraction_at_star/dual_reads.py` | 1163 | `9695d6e95e90014f5e2c346c044819e59699b74ef336592c850601819207ee50` | analysis code of this version |
| `code/v4.58/extraction_at_star/f6_frames.py` | 3534 | `d79acc68108b08bd13e742c4cc10577b72bd6f6a290984d4be3acabf7beec8bb` | analysis code of this version |
| `code/v4.58/extraction_at_star/midcycle_loss.py` | 2824 | `a81786d8717ada91a5060af092468cc3f2d8c720e81cdd1378b7e7c84c371c39` | analysis code of this version |
| `code/v4.58/extraction_at_star/x46_build.py` | 13979 | `d2052119d01aab572ea602df684f1cabf9f72330f5738ed656cbe35109e92900` | analysis code of this version |
| `code/v4.58/extraction_at_star/x46_gen.py` | 12570 | `590f252196ad5470c81430d45152d31bf87cf3d7b3158843feff8c2aa680dcfe` | analysis code of this version |
| `code/v4.58/extraction_at_star/xget46.sh` | 1516 | `12f57bb84c42596b441d432be849be7fd490bc6a222999f3abdfb498e149cfb9` | analysis code of this version |
| `code/v4.58/figures/fig10_r52.py` | 2649 | `bb0d0b244175052050d9d5f947c2d3b8cf2fcddbd9a1da8a9ef9a38dad647aaf` | analysis code of this version |
| `code/v4.58/figures/fig10_r53.py` | 2946 | `e153a7653174c4820711a901322d82eb8ba49f7eac810cb4e125e9b37ba3730b` | analysis code of this version |
| `code/v4.58/figures/fig10_r54.py` | 3743 | `58f9874342d6745ca02ded61ef7b220c8e41786075991cbcaf1d1951477de8f3` | analysis code of this version |
| `code/v4.58/figures/fig10_r57.py` | 4064 | `1485717573fd2034ccf9eccda43e861a48f3c4f0079092c3cea7e95b31e4d07b` | analysis code of this version |
| `code/v4.58/figures/fig10run_r57.py` | 1451 | `893c0a62d110677c1ec3a15dcd07338171285e8f4502c85fe27b8427fff5b0c2` | analysis code of this version |
| `code/v4.58/figures/fig1conv_r57.py` | 4860 | `e4f078c97d909644a8af3d2dee15490b1d1fae9fe79495c221b23265887b3f72` | analysis code of this version |
| `code/v4.58/figures/fig1conv_r58check.py` | 3653 | `5364897241fd45cef77cbd16bdf8c5380d11680f972ab216c9e2c428ae38165a` | analysis code of this version |
| `code/v4.58/figures/fig4_v58.py` | 5202 | `f931c812b51de944bc5957525d00c3362128b6292223afc6c663e5f5d521cb01` | analysis code of this version |
| `code/v4.58/figures/fig56_extract_hyd.py` | 3296 | `c4366de75b8f4672ad43dcd6ecb0e98fefebef61345aaa355d00fb88c71faf68` | analysis code of this version |
| `code/v4.58/figures/fig5_r57.py` | 1335 | `b8ac4ceff98a257acf98c274737ed3efb33aeb66a2b3f10b4c37c23974b37440` | analysis code of this version |
| `code/v4.58/figures/fig8_v58.py` | 7878 | `a855271ca37deb179d017841009a822b927799d544b48173b3ec1fe66a32a1da` | analysis code of this version |
| `code/v4.58/figures/fig9_r51.py` | 7642 | `b12e8e21a15a5241365a130818a977e6a91cf82e9e89a3def93fd08c20fd9a70` | analysis code of this version |
| `code/v4.58/figures/fig9_r52.py` | 7811 | `e3c5b0fcc265158e2a5c3ece6a9bd5cc467ee801e600e127aeae122ea364870c` | analysis code of this version |
| `code/v4.58/figures/fig9_r53.py` | 7900 | `dd714aae74b82ca23d3d1d032d680f9b4aa10e9fc12fe0e1b9031bb5d330de90` | analysis code of this version |
| `code/v4.58/figures/fig_cofeat_r51.py` | 6813 | `99b05e49765ea58634fdc0c6068e9a977696f5546628c22f8b85d347b2dc26ad` | analysis code of this version |
| `code/v4.58/figures/fig_cofeat_r54.py` | 6814 | `b35595af57ce27bba1986068aca9e5b9d2df44890504c9eac45f103604c9610f` | analysis code of this version |
| `code/v4.58/figures/fig_r48.py` | 16694 | `0f45bada5cd178d0ea8aa420481492cc7cd3be4605d2202d1ffa0f86e608e7fa` | analysis code of this version |
| `code/v4.58/figures/fig_r49.py` | 9198 | `409208945c649e220a95ca48130f76a6252bbcf21e1d144d69d66cabb4a769b3` | analysis code of this version |
| `code/v4.58/figures/fig_r50.py` | 22710 | `fca042a736315bcd371327fa6241a267342d36f1a17f57ecc4d98fab950fe0d0` | analysis code of this version |
| `code/v4.58/figures/fig_r51.py` | 12369 | `7828347f0326dbf3593a37b679ce3b07eb5cac94f6e223e6b6de051ca171ab6d` | analysis code of this version |
| `code/v4.58/figures/fig_r52.py` | 20790 | `12ecf4dff76ef02ee0abf2b10eda2bb3035242f10f70b2983e02fe2b76806884` | analysis code of this version |
| `code/v4.58/figures/fig_r53.py` | 18532 | `c25e77e7458699aa5370d28d8c6d04aa5c2dd7e3c2af206a3cbde49006aa3459` | analysis code of this version |
| `code/v4.58/figures/fig_r54.py` | 21007 | `9760ca86c0523b7bbc99e502de80e92e6ba9bb66c02c2478e813feb9a35cc758` | analysis code of this version |
| `code/v4.58/figures/fig_r55.py` | 14055 | `9d26d118664c3cd3433b025d1c6a992e466cc5cccf91c5030b1ceab2b63f0311` | analysis code of this version |
| `code/v4.58/figures/fig_r56.py` | 13959 | `0b283a54487439dd27f12b06eeecff8389cdd5ca2e5bc46ed93f4d5a8708e440` | analysis code of this version |
| `code/v4.58/figures/fig_r56ctx.py` | 12075 | `a388387b67e8825d414090493ac07dbc5bb31545a60c6f81a2bc38ac5169c345` | analysis code of this version |
| `code/v4.58/figures/fig_r57ctx.py` | 12847 | `5361b7bf8a8f3db0486a884d43946ccf5bfea64dae88689fa65fbc117a9e8b84` | analysis code of this version |
| `code/v4.58/figures/fig_r58ctx.py` | 12849 | `520745f4572b3c457871acd6ae93ef053dbb4d46c837eb218bb72f1a51684eaa` | analysis code of this version |
| `code/v4.58/figures/float_check_r49.py` | 3218 | `3cd8ef9820be5594ac36a7ac16eea2e6b995553fff91e22ae49c84b85bef6e72` | analysis code of this version |
| `code/v4.58/figures/float_check_r50.py` | 3218 | `3cd8ef9820be5594ac36a7ac16eea2e6b995553fff91e22ae49c84b85bef6e72` | analysis code of this version |
| `code/v4.58/figures/pipeline_r51.py` | 8829 | `a8d2c5d99191b4b4280391a0dd99528065cc9558aa2e3dcf8626dcde9bf2277c` | analysis code of this version |
| `code/v4.58/figures/pipeline_r52.py` | 9598 | `2fc01f36f7374a3d1249801ee1b09a18094c73741c661dee6285ccf9064d6865` | analysis code of this version |
| `code/v4.58/figures/pipeline_r53.py` | 11618 | `200373e7d0429198903c56acbed21fa8d914e1960b2d9ff0703e0c373ef53e9c` | analysis code of this version |
| `code/v4.58/figures/pipeline_r54.py` | 11831 | `b94f1459c5c4a3ac58053cd80b1a3385c4df58fc7bc18d8c3cec8c7e2d24df23` | analysis code of this version |
| `code/v4.58/figures/pipeline_r55.py` | 11990 | `ba7187bc397d9736a139d2b5358035780a5b3bd66d9e2dd4a47ac7245114088f` | analysis code of this version |
| `code/v4.58/figures/pipeline_r56.py` | 12129 | `8f554b48227ef494f050737ea5501b9d5772a6d7cc8f065a1fff65e24df72377` | analysis code of this version |
| `code/v4.58/figures/pipeline_r58.py` | 12169 | `6f53116f28695f2d56149b852a28f1a74b17c746d150d2cd83632979c567d606` | analysis code of this version |
| `code/v4.58/figures/type_audit_r51.py` | 2760 | `efc7c17018befa1de07def49486bab149894188e0a5faba50ef15f48f9921479` | analysis code of this version |
| `code/v4.58/orbit_configuration/o52_trans.py` | 9850 | `9d4886b8d8eb6294e1f88d433c96ee99fe7f11e96e21ab3fbb97d599f0ae8976` | analysis code of this version |
| `code/v4.58/orbit_configuration/o52_trans_vega.py` | 9859 | `c855f7ebe0dc7766e827d9566def8a76c0788165d4c8d17ddbd7fd83e0ff34db` | analysis code of this version |
| `code/v4.58/orbit_configuration/o58_verify.py` | 7992 | `e959b3bf1b1d319bba9b87ef0067bebb0d85443a2f2057c96b1c14b3235d14b7` | analysis code of this version |
| `code/v4.58/orbit_configuration/o_r58.py` | 6820 | `c3a54e3758e8bd1293c7162bc0817189503ad034e24975c507fa090a1d8479c6` | analysis code of this version |
| `code/v4.58/search_reruns/rate.py` | 722 | `2e271638968a860b9f2670d1f034b30d6d957bfd23619bc607d3ce8570974cf7` | analysis code of this version |
| `code/v4.58/search_reruns/sizes.py` | 1630 | `3ac3eebdca294103fd6e65f1f735b7609009c02e62591aaf26bf60dc06494b58` | analysis code of this version |
| `code/v4.58/twa3a_antenna_position/va_r58.py` | 8075 | `dcbc81ac47ac3ebe1ac18ffd24737192d84a53e11cc285f4d6b00b901ee43980` | analysis code of this version |
| `code/v4.58/upper_limits/base_r54.py` | 29694 | `6d03757cf9c39aa9eba46e5fe54345de7d18be5142558d98d0164bf035cccab5` | analysis code of this version |
| `code/v4.58/upper_limits/base_r55.py` | 29694 | `83d8091c64242bee32b24c9e6055e70388cb2e7101a8b92e2edcd7495cb8b31f` | analysis code of this version |
| `code/v4.58/upper_limits/base_r55_c56.py` | 29698 | `a2b1730af74076a14869c49958c02f92e1cc24e95f375054dbf9d3212fbde47e` | analysis code of this version |
| `code/v4.58/upper_limits/cover_r52.py` | 10455 | `db3097ce9f5a41a89cff75092a2354d1c4cd86cea464b2243cbd05835580f762` | analysis code of this version |
| `code/v4.58/upper_limits/cover_r53.py` | 10527 | `ba8a7d2cc070a708e353f296cc1f8c89199dc5d473719ab9959770c60ecde4e3` | analysis code of this version |
| `code/v4.58/upper_limits/cover_r54.py` | 10535 | `448e449e8f925459bbd42891e8fecf6bda16fcfa979cbdddcc3a83d83d8e7394` | analysis code of this version |
| `code/v4.58/upper_limits/cover_r55.py` | 10535 | `b61dc8a4c5a38263d525db304a73e6b997ffae456641b3463f24dad887544622` | analysis code of this version |
| `code/v4.58/upper_limits/cover_r55_c56.py` | 10535 | `973f6701d2b087cbd027307689ce9a9877907b11e05091a17abc1c99059a9b53` | analysis code of this version |
| `code/v4.58/upper_limits/hyd56/acena_hyd.py` | 3539 | `fe12a6eb22d16222b8ea9f32a86eed89f81ca115c6a62f0252b59979fef1d076` | analysis code of this version |
| `code/v4.58/upper_limits/hyd56/drift1min_hyd.py` | 1847 | `4e4fcc037cd72f15e886abf2154f5ba79325c6d1718d798c11407d05c1961ed8` | analysis code of this version |
| `code/v4.58/upper_limits/hyd56/freq_cls_hyd.py` | 5535 | `36e59ff93a387ef3cd22c1a4dbaa01442f0cb678849b9ae605ea0466b658737a` | analysis code of this version |
| `code/v4.58/upper_limits/hyd56/pack_cls_hyd.py` | 1408 | `2732d30ace91369039bfe6cd6b2da25eb79792eb858b9452b034e1df08a3c4b9` | analysis code of this version |
| `code/v4.58/upper_limits/hyd57/scov_hyd.py` | 4913 | `80b921da803656437e48f1217986636fa16486e3f578964f1f3b5eddef62345b` | analysis code of this version |
| `code/v4.58/upper_limits/hyd57/t55_hyd.py` | 3985 | `37a9d458b8053e3c971c270831fa667ab0c222554affe801909fc16b4d9ce859` | analysis code of this version |
| `code/v4.58/upper_limits/l_r50.py` | 38189 | `0d43a741a1cabed4820990250bb6e8991f20f57e6c6a7d3200f6da76779e3482` | analysis code of this version |
| `code/v4.58/upper_limits/l_r51.py` | 12678 | `78805dbaaadab9d34e46864814687cf21aaaac4602bea8077103e807e79cc110` | analysis code of this version |
| `code/v4.58/upper_limits/l_r52.py` | 14130 | `da2bfa34e4736578356d6e5b37d4540304e6cf704b1ba8a9dc280278fd8554f9` | analysis code of this version |
| `code/v4.58/upper_limits/l_r53.py` | 29554 | `aafdf56bf173f5f6b3a3ba3db1ed0eb084c90add7c1c50fb75cf1e8593191a84` | analysis code of this version |
| `code/v4.58/upper_limits/l_r53_r54copy.py` | 29554 | `aafdf56bf173f5f6b3a3ba3db1ed0eb084c90add7c1c50fb75cf1e8593191a84` | analysis code of this version |
| `code/v4.58/upper_limits/l_r54.py` | 46289 | `61abd45d85be43726b2b6e6282894d92e8dc54e6cc579e76be09eeaca51b4a4e` | analysis code of this version |
| `code/v4.58/upper_limits/l_r55.py` | 32692 | `0469e45452ba1dc3b0e7dbbc9332450c85652632f1ce3e9af9b2e7ee81bdfa9f` | analysis code of this version |
| `code/v4.58/upper_limits/l_r55_c56.py` | 32754 | `f23ac9f1c5ed0057ad6595f6582bfb4e22319464acc4c90d94615df3b130f776` | analysis code of this version |
| `code/v4.58/upper_limits/l_r55_pop.py` | 7263 | `81a1b3d54b72000521f330242b7e1fe9f29959d80c5437750c25f96dbc748de9` | analysis code of this version |
| `code/v4.58/upper_limits/l_r55_pop_c56.py` | 7305 | `6de29c7899e60f7746642510d8502452132f7fc522227bc4bbd29927b8c7d5f8` | analysis code of this version |
| `code/v4.58/upper_limits/l_r55_tab5.py` | 5527 | `967bfdec0731915d53f6c4d41ae10819e1fc1e22017c602e920577a1044f5f73` | analysis code of this version |
| `code/v4.58/upper_limits/l_r56.py` | 2034 | `0df67a2b3c6bd6c53316c8bb575261e49c17f2287b232c324126d4cc85da9fb1` | analysis code of this version |
| `code/v4.58/upper_limits/l_r56_freq.py` | 13406 | `4266780146efd53210e41b1bd98dcc71f2971f6eb7fdd4b836a49c605ecfc7d4` | analysis code of this version |
| `code/v4.58/upper_limits/l_r56_nd.py` | 9297 | `137d55fd8cad3f373ce3abb14131189a4e8f39c7d9504fb523207cc834dad809` | analysis code of this version |
| `code/v4.58/upper_limits/l_r56_r2.py` | 21753 | `2f1f362a1df6b2146789b91bac5fd2210cfab73ddc3f305bfa786674d5ce267c` | analysis code of this version |
| `code/v4.58/upper_limits/l_r56_rank.py` | 5912 | `fea70226762878a3568c894d99f8aab80c8120483a52d7a5f91859fb1291c8e7` | analysis code of this version |
| `code/v4.58/upper_limits/l_r57.py` | 3215 | `952e007db59670ae392eb6038b6410a24a1de724973dcba4b92d620497073ae0` | analysis code of this version |
| `code/v4.58/upper_limits/l_r57_mac.py` | 5420 | `33fa92815834951bbdda3f67ed478646d28cb1d4a62ab27a29875f8af4a82c72` | analysis code of this version |
| `code/v4.58/upper_limits/l_r57_r3.py` | 12631 | `dfb138a578ea36216d1205ae734c5e5095e4cc0877116b335e9740ec3e691e28` | analysis code of this version |
| `code/v4.58/upper_limits/l_r57_scov.py` | 10405 | `381df757621d501df63589a4d6c0691bd500e5f6d402d9fb62d36c48d345f074` | analysis code of this version |
| `code/v4.58/upper_limits/l_r57_t55.py` | 2888 | `523ed636e11d41ba82743fc26f22abda24f7f6f0ca4601430d9cf57e46afa574` | analysis code of this version |
| `code/v4.58/upper_limits/l_r58.py` | 3145 | `ef94b6f5b70b32c81cceb55431186b87f1f2bbd01298d81ac8a4e585c27f592b` | analysis code of this version |
| `code/v4.58/upper_limits/l_r58_fine.py` | 3001 | `3adfea71ad383329eb31da58fd5be4b2dc66f9da24601339612718d30bbfc131` | analysis code of this version |
| `code/v4.58/upper_limits/l_r58_nullev.py` | 7041 | `302b8c72e64dd70f21857b3ab0a310651c619e8066ee541050458ec16c423831` | analysis code of this version |
| `code/v4.58/upper_limits/l_r58_r3.py` | 20376 | `5fc182502e40e5d51545cb768bb47c8932fdd720c58eb31cd6fe3d06017352d9` | analysis code of this version |
| `code/v4.58/upper_limits/l_r58_rc.py` | 16910 | `240b42f8e271c35ccba0143ea3202579bab2ac4e2239d4a408fa91bdd2c7544d` | analysis code of this version |
| `code/v4.58/upper_limits/p_r50.py` | 20569 | `ab1c7c8952b6a2c6bfab6e5435bb34011f1307d522776df7ca4b4fc98a67e5d6` | analysis code of this version |
| `code/v4.58/upper_limits/r48copy/l48_head.py` | 22248 | `47aaa5120d3ab2ffd858af1b59ca38f1331d465dd6b2aee07a5e476f65c04d56` | analysis code of this version |
| `code/v4.58/upper_limits/r48copy/occ_probe45.py` | 721 | `e131e495339de212fbe0a10a8169ae8488cb6aefe103710f154ef96368b09f24` | analysis code of this version |
| `code/v4.58/upper_limits/r48copy/run_head.py` | 1082 | `0c9eb99427ab1f0a9044e9c09c2d7934713e880614a5bb7fc5de4783ee9311ec` | analysis code of this version |
| `code/v4.58/vetting/v_r58.py` | 8430 | `7e9a06bdcb496d139692fb4f269f104c7ff8764d4dacc56c520c3411b9b1539f` | analysis code of this version |
| `code/v4.58/window_queue/f46_queue.py` | 1849 | `7341b935a7075f99ec5d2fefeefed6fc3eaae7a4d728de4fe0d31f2f7d306c1b` | analysis code of this version |
| `data_record/ALMA_Technosignatures_40pc.zip` | 97568305 | `d6be3d69d23502474e11be9e05b22c845bb56850f8e1595c19a6e1b4253eda2d` | data record of the search (zip with its own README) |
| `paper/alma_ack_w49.tex` | 1964 | `b003425f6c58f28c2a4c700dbc2b06de4959532ea06da8450a63ae08c0c4586e` | paper PDF and the LaTeX files it compiles from |
| `paper/arxiv_metadata.txt` | 3268 | `fd4daf693c7d399c38ea879ee218e5dcac2e88fd595b21b5a019ad4f0a9d29d1` | paper PDF and the LaTeX files it compiles from |
| `paper/bibliography_v458w.tex` | 7069 | `7c363045b9cc63172c80f0d7b147f22efd4a2afecf8ece9e1321497debdc4d55` | paper PDF and the LaTeX files it compiles from |
| `paper/epsf.sty` | 26594 | `09c55563ae2c1c7eb434a4bbeb7063ec14ee8abf2cce99141560cf11b6dee3ba` | paper PDF and the LaTeX files it compiles from |
| `paper/figures/bl_threshold_v57.pdf` | 18716 | `60e71ef0281293292a5ad7d28331aed4d17aec042c78d0e4feb7d61b8ee3ec64` | paper PDF and the LaTeX files it compiles from |
| `paper/figures/cofeat_v54.pdf` | 108507 | `c21e1663a7daedc4e5da5f628b1ea4d582e4fb4486794f938bd47a795f669cc4` | paper PDF and the LaTeX files it compiles from |
| `paper/figures/coverage_v55.pdf` | 191510 | `df2071ae6c454f9bcd6f30fc6e4e9feb30d48a551b485d452b87659f55511fc3` | paper PDF and the LaTeX files it compiles from |
| `paper/figures/eirp_context_a_v58.pdf` | 20715 | `4e86d7a491409be9f1dc0a930953e22510a8b4b0016f4bde4686dd28c36795e2` | paper PDF and the LaTeX files it compiles from |
| `paper/figures/eirp_context_b_v54.pdf` | 19805 | `0213eb40f5613bf8cbabbd9be8e103762b7745dea5edb475c7fe15aabfc4910e` | paper PDF and the LaTeX files it compiles from |
| `paper/figures/eps_walk_v56.pdf` | 46630 | `9ed2023ad6086908940ef3d1d0ac7510c9a63e19efb52d30e684f754cc427165` | paper PDF and the LaTeX files it compiles from |
| `paper/figures/event_crossings_v54.pdf` | 26465 | `09ada4f4f77f56347207721afa10dc9e3a21c6db24a8af2b38fe5beb311c99f6` | paper PDF and the LaTeX files it compiles from |
| `paper/figures/lines_example_v57.pdf` | 52591 | `b360f13995b5edb8bb196421922e1b7567946b6d844bf2227060c4113df82136` | paper PDF and the LaTeX files it compiles from |
| `paper/figures/occ_limits_v55.pdf` | 9500 | `90423527d5fbde48b0e3a2b47a20cae8ec9e35755793c67c1e50b38eefba8d4e` | paper PDF and the LaTeX files it compiles from |
| `paper/figures/pipeline_v58.pdf` | 25339 | `bb449a0d5c086710afad817f642ae2c976bc5d945e7cc6bf0c6e79848008b9db` | paper PDF and the LaTeX files it compiles from |
| `paper/figures/selection_v52.pdf` | 15562 | `0df378c7c4a011a0912ac3df599dcaaa95e693643227bd5251b5141a4e537c97` | paper PDF and the LaTeX files it compiles from |
| `paper/ledger_legend_v403.tex` | 528 | `b4bb64be55c1c67dc1dc28a503a78347742c1ad5ec995ab0e42bb5f6961a6384` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers.tex` | 77 | `3672fd6bf44ce4a1f57e49f0aac52f8d663eeff14e1f191e60d4a43a180d21f1` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_bpicctrl.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_hd23484.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_localnull.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_pointing.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_recurrence.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round10.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round100.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round101.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round102.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round103.tex` | 196 | `5df6872e0d8e9e7b13897e0d3455beaf122fec1307de962f2329ebb2e7fbaf25` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round104.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round11.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round110.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round111.tex` | 33 | `80f9d46b3614cf650785e188a7274616bd590710441379e710e191a8e4c27d18` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round12.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round120.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round1270.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round1280.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round13.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round130.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round1300.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round135.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round14.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round140.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round15.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round16.tex` | 33 | `21bfd7aadf40d51e45415bbf2baf1c83d93f74c2505bccac093bc01794f9fd6f` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round160.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round17.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round170.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round175.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round18.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round180.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round185.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round19.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round190.tex` | 69 | `108cf4f850f51feecc6347a6face398dc099523dda14105bc56c6ec668295bde` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round191.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round195.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round20.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round200.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round205.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round21.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round210.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round22.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round220.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round23.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round230.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round24.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round25.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round250.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round26.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round260.tex` | 32 | `cf018919c812e0375d6b9735dbf410929d3d9e4bdac742aed6a880b00205a63f` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round27.tex` | 32 | `d086798ae4b14cba70b029404b75bf604fc35cd1700350c08158b81d3f08fe8a` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round270.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round28.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round2810.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round2820.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round2870.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round29.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round2900.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round2935.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round30.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round300.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3010.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round31.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round310.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round311.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3110.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3120.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3130.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round32.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3210.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3220.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round33.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round330.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3340.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round34.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round340.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3400.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3401.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3420.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3440.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3460.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round35.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round350.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3520.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3530.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3540.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3560.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round36.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3620.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3640.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3660.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round37.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3710.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3720.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3730.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3740.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3750.tex` | 58 | `35966035af02a0d33dbcb1a719b53860f5b94862f0cea56c50d2651e34364f62` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3760.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3770.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3775.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3780.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round38.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3810.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3811.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3812.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3813.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3814.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3820.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3821.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3830.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3841.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3842.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3843.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3844.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3845.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3846.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3848.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3850.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round39.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3910.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3911.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3912.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3913.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3914.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3915.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3920.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3930.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3940.tex` | 28 | `cc2446f93720ebbc35d968bef99557e5406721c24cf2943bb25e4feed3dd7ca1` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3941.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3942.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3943.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3950.tex` | 89 | `080f8c0ad01a4cd65fc62dadb6cbb017809d60dfbf0c21a13bf9be0de16c23b5` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3960.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3975.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3976.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3980.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3981.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3983.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3984.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3985.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3986.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3987.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round3990.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round40.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4010.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4011.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4020.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4021.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4030.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4031.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4032.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4033.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4034.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4035.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4036.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4037.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4072.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4073.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4080.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4085.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round41.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round410.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4110.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4120.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4121.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4130.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4140.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4187.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4188.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4189.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round42.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round420.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round421.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4210.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4220.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4230.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4240.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4250.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4260.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4270.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round43.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4310.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4320.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4330.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4340.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4350.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4360.tex` | 42 | `0237f73ca5cc55e50711baa4a7d39ba71a432c0944bbeab249364a34e11923af` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4380.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round44.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round440.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4410.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4420.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4430.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4440.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4470.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4480.tex` | 563 | `2c4dcbfa46c101477df194f3ddfa0d3085945b8ada213349e8386370181777c8` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round45.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round450.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4510.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4520.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4530.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4540.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4550.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4570.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4580.tex` | 129 | `fdc7b435777e98648607c789cc893073f5d191fe90d43386da8a8c8fe4083a3f` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round46.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round460.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4610.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4620.tex` | 66 | `30968e2611cdee7f4cff2fe7bcc0de5fd4e23c91cb4fd94b99394163f5ad9c11` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4630.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4640.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4650.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4670.tex` | 65 | `53ff4de2d4d61e236be069d2b00f0218c48fc4778ff703b01eeeb3002fcb1506` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4680.tex` | 84 | `c9ad8179b06fcbbf102c0348656d8fce1b8d1ba76913df59804cc5255bba64b9` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round47.tex` | 35 | `0968a602f3824112ff1f3687fae40e9ef43e2609cf0cbd2dba071bcb7c31dfb5` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4720.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4730.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4740.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4750.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4770.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4780.tex` | 234 | `b5745196d4849d56e24d03a8d008c1cd5f009ed5a5783da3857cbe590e2753ee` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round48.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4820.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4830.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4840.tex` | 292 | `a34cece13e6e4e89e20d9f91f47fcec7085a430318a4b27cd717ed6a04d261ce` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4850.tex` | 334 | `a2bff6d0d2c1fc52de631820c6fa4d563135bc5f37b3cd0581d6c82d2a4c303a` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4860.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4870.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4880.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round49.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4920.tex` | 174 | `6a9207d425dc212db129b2e4309f23c36e45f6d0213e3e4766a284063fc7b3c9` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4930.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4940.tex` | 207 | `577d1ee897a6bae128fc79aa88b800ce35908c35dbed8d27fc75c57bca45ccf5` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4950.tex` | 71 | `d1e233f5b4a2bb3adb4fde103d286926ebee686d437a34c468867899d639d4b8` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4960.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4970.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round4980.tex` | 78 | `f44fa25a1bbcc0ab73d59aeb2aa77242bbbe1d27335bc61ecab68ed32ab55e68` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round50.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5010.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5020.tex` | 277 | `bdb0ed885c84a19c5e77e6357226b028c2f53720fce7a4494fb416ba7e0ed451` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5030.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5040.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5050.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5060.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5070.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5080.tex` | 75 | `458d30e10ea5d01100d2ed04dcbf57a045827f6d60f0706970bb3fe435ee0e20` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round51.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round510.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5120.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5130.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5140.tex` | 34 | `7190d7a07c545ae46ce41381eefaddd8163d14e4509fc8fd1cbbb0aad49b407c` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5160.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5170.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5180.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round52.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round520.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5220.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5230.tex` | 119 | `d81f635642b0576c98abc2d61360d251fd87aae17ee7fe128fab9e2dfd559844` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5240.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5250.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5260.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5270.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5280.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round53.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round530.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5310.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5320.tex` | 203 | `7c8cf78154adb3ffd1915bb2551624bd8e74c7887d2d03d0772aa0d5685387f8` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5330.tex` | 654 | `aff79293b0334bcd48d8ac447a7019a63e636d784f89ef69bacb27795becc1f9` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5340.tex` | 324 | `f6d554d7cc24ac8a950916e06bd67c3758556a6cfc474cc677d833e69dfab4b0` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5350.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5360.tex` | 78 | `65f8904aa9f2367dec4c8e2e9ed12b29e349e18eb7a97fc1a6f9a19dc4e92420` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5370.tex` | 144 | `66a327f2220fbe412edf02d0eaec27736ccb5270434624c51dd93852dbf25702` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round54.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round540.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5410.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5420.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5430.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5440.tex` | 94 | `5d6ecb9419af2ec65f91124b3d2e7719ec9e170975fc717235a3096dee910090` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5450.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5460.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5470.tex` | 67 | `8787ab23767624f8d497186594151ed8936ba5633c69f71f82ce5618a794bc54` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5480.tex` | 176 | `486140ae9d84840ad842c5b3d7cc9e1de4f26835f94f58252f1977fd6e3317c0` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round55.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round550.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5510.tex` | 284 | `554e7c32ad9f0704e66d07b7d8c50c795b8a89de3aab445241e8dd396e2de8e8` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5520.tex` | 63 | `c59a3350b3ae99924b4ed7fa08aa82b533f724e42a0528a68f0b0ef664ae18fe` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5530.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5540.tex` | 459 | `425bb56df16330c56a8d9101f909df0f7ae7bd54905eda529919805b1193639b` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5541.tex` | 81 | `6010f53fc9f69078f447134b2054342821fe85db88b28289df5e23a25e06925b` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5550.tex` | 260 | `1fffca38bea7a50643a3a802abbe17ffa49f56d7feeac5b5cea55e44d11c3ad5` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5560.tex` | 220 | `4b26c73a69c0d0d6d9b5a1136e1d230b827a2922a9137e36ab83d9b1003742c4` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5570.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5580.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5590.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round56.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round560.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5610.tex` | 433 | `a84d4060370dbc816c5649caf390678fb13199227d5d7a667699b46db13d0f93` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5620.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5630.tex` | 63 | `de0f5af42c3a8a383830eddd566f22f002e6e4eede001e60791ba5593d18a13f` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5640.tex` | 91 | `dd41ce361df5903690beb8b57c77ad43b9b1f781122ce3465ee8ca779c476dfc` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5641.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5650.tex` | 518 | `08993e42e0d18a60477b7835ea1320a85d88a328746ba149941452e387bb460c` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5651.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5660.tex` | 509 | `fce773ae6a39ab4da36651bc7019eca314879b116ff9324fb31d32add41044a6` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5670.tex` | 1356 | `117422e38b624271c25add01e218aed419533dd8152ae32b5ba0275588aadc7e` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5680.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5690.tex` | 340 | `525f81530c4be3680b7ebc84c4afeb6691ed7d4f08945af070b51e2ce3d4291a` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round57.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round570.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5710.tex` | 134 | `3c411f755beda444652342c1cc817b6fb6c32be4e8b671a9e2d6f0aab56c2c9e` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5720.tex` | 68 | `b623520b85ed0e21aa90b423a208011b51399cabc11367adaaf616717c8954f2` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5730.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5740.tex` | 268 | `9a5f748f43b4ff229ee8d9ce7f240b8ceff6009aa2052b70866828bf51813dbd` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5750.tex` | 357 | `f8a874bdc059dd624f6b809ad5370338c6f5ef92eb8ef5d805dab2548eefc162` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5760.tex` | 265 | `37d98634c646dc37b1d4fd46d26d8f5fe4f55b89fbc48c2f910e84dbe3d36d26` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5770.tex` | 71 | `072bebe51ea7be5d3e768694894ae5ab54a7e99769ab67bcb2972bd4bb8ae323` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5780.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5790.tex` | 293 | `f9b0ccff517a56c08d84cdb200848388229f4b49d67f080cc4822f00e390ba33` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round58.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5810.tex` | 348 | `65309b32e083e63798e490283da86b14b80004e8dda4b7f78582bf4d3cde5e8f` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5811.tex` | 218 | `2d96e35bb9d9d68c9f6b5defbe31f94b44961489110fca64c64bab4f567fc9c7` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5815.tex` | 141 | `34d80a590d122332159808024e57da564a66e1dcbffac2eb73feb39461a21823` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5820.tex` | 2759 | `1cb7dc652c0d1e96b18b5e5ec99fc728345372a698f06ef68f02117dcede65d4` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5830.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5840.tex` | 330 | `95d743a04a8f145a56e994a59ccee1bcffb1e069c336b83783faed39653ebf86` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5850.tex` | 230 | `cab59edff06cfbf5847e411b50be31842f76d8143ee0e1da601a791fab7fd953` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5860.tex` | 345 | `e786df7787b52cb5e63efb1252dbbcbd0e29dad58bf6cbeee80e8f3d8ad25dab` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5870.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5880.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round5890.tex` | 1077 | `761da6842cc017cf32a366654ee8e08491b609046286f3a4edcbf95a2fb0d4a4` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round59.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round60.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round600.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round61.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round62.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round620.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round63.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round630.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round64.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round640.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round65.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round66.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round660.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round67.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round68.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round680.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round69.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round70.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round700.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round71.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round72.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round720.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round721.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round73.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round730.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round74.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round740.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round75.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round750.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round77.tex` | 48 | `548044c257d5c093759166ca8e0aae0658d9869b5521d3f77794be9b67da6ba8` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round78.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round79.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round790.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round8.tex` | 5 | `c23c139a278ad834a124aeb976754bf057c3eae57a8e610dc2bb1c48b863770f` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round80.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round800.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round803.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round805.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round806.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round81.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round810.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round82.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round820.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round83.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round830.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round84.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round840.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round85.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round850.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round86.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round87.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round870.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round89.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round9.tex` | 3 | `e667e5c1ac90fd1a38696b32135f1faa105703b0a2b3aa05c96781e26dfea205` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round90.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round900.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round901.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round902.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round91.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round910.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round92.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round920.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round930.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round94.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round95.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round950.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round951.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round952.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round953.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round96.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round960.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round961.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round962.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round97.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round971.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round972.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round98.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round980.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round981.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round982.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round986.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round99.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round990.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round991.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round992.tex` | 4 | `0528e4d0a75f664820cc9b74a614733508116ab9b17ea4f23f0fce271be4c890` | paper PDF and the LaTeX files it compiles from |
| `paper/numbers/survey_numbers_round994.tex` | 2 | `d14506655223461adf0b7bb605d29ca9f0733aa58b98303ec3c6f676b5963409` | paper PDF and the LaTeX files it compiles from |
| `paper/openjournal.cls` | 52009 | `6c3d868adff3913254aabfae5d0463afbd05b39b515d4151c1c64f83efe813fe` | paper PDF and the LaTeX files it compiles from |
| `paper/peff_range_v372.tex` | 64 | `c90cfe17184432789ab5eb6e8ede3ecebaa3bb46ce75b7c379bc5c98407bafe0` | paper PDF and the LaTeX files it compiles from |
| `paper/regen_count.tex` | 34 | `79fb7fed7ecca3efbca02e1442cbec0674e4e12408780bb3242ab9ee3d261f99` | paper PDF and the LaTeX files it compiles from |
| `paper/sections58/00_abstract.tex` | 1716 | `432815af77df7af3eb3b1824e81b56d973d9d0310e115e7553c0b2fc3ec4ba6e` | paper PDF and the LaTeX files it compiles from |
| `paper/sections58/01_why.tex` | 5946 | `e2992b20d8e7ee695b4ba28364471c3cab2c20fcfc9678dafc443762192e307b` | paper PDF and the LaTeX files it compiles from |
| `paper/sections58/02_data.tex` | 4295 | `c586912d341618b6f184ad52051eac6a4f0b9bc54d72a75382202c1089808e0a` | paper PDF and the LaTeX files it compiles from |
| `paper/sections58/03_transmitter.tex` | 17069 | `06235114cfeecc5fa63a7bfcbc1aed5b11caf7a460508be963738ff5ee0555b9` | paper PDF and the LaTeX files it compiles from |
| `paper/sections58/04_found.tex` | 12128 | `014fa665e0c65953c107eacfd6207547a33b8356b4304f2840d2f9fd2d6fc8cc` | paper PDF and the LaTeX files it compiles from |
| `paper/sections58/05_seen.tex` | 9548 | `db5ada9c3769228206052366b68db011e2ebb6ef52ef3c06ee8ea51e583376c0` | paper PDF and the LaTeX files it compiles from |
| `paper/sections58/06_meaning.tex` | 6293 | `40e245a34334232f64e29dea98b9798fdbe54f4326f9f1702e8e1e65594cffba` | paper PDF and the LaTeX files it compiles from |
| `paper/sections58/07_answers.tex` | 2151 | `b990f20fe936e4ae4061dd983cbd7ba433a3043e9f8573b139c91d824551a3dd` | paper PDF and the LaTeX files it compiles from |
| `paper/sections58/08_back.tex` | 3239 | `992989b59052b490be1fa45906c6ba5efe1eaeee6b978bfc501813006b67b9f4` | paper PDF and the LaTeX files it compiles from |
| `paper/tab_coarse_v58w.tex` | 3257 | `02aac8511c78ce204817d5585245af75b2fefd817bb49175ede0ea9a008cc38c` | paper PDF and the LaTeX files it compiles from |
| `paper/tab_counts_v58w.tex` | 839 | `75f6cac4da0b099e2cbe8d6f78b8af6f25c519dd29d20bbeaf3ac20cf03850db` | paper PDF and the LaTeX files it compiles from |
| `paper/tab_datasets_v58w.tex` | 1149 | `daee9e9f9363bad2410d4590b90a1df1d3f97c0367c14ded5eed327db02d3854` | paper PDF and the LaTeX files it compiles from |
| `paper/tab_nearby_v58w.tex` | 783 | `a9af8082455d171a494c31ef15791bf83e04c3722b9577b73349e9f89e968a1c` | paper PDF and the LaTeX files it compiles from |
| `paper/tab_nearline_v58w.tex` | 844 | `16dc9fb95c2746820948d48f3b2ee0b5407733c1bfa2ec3a83dd565132eb35ab` | paper PDF and the LaTeX files it compiles from |
| `paper/tab_peaks_v58w.tex` | 750 | `2899c11c9ab0cb7381bdf4be12d1d8061b921902e6d61520b21110e831b1aa7f` | paper PDF and the LaTeX files it compiles from |
| `paper/tab_persys_v58w_a.tex` | 3988 | `73d0038c14c3b49a7500576e012113e41ff14debc23bdd8dacb31249a1deedc4` | paper PDF and the LaTeX files it compiles from |
| `paper/tab_persys_v58w_b.tex` | 3929 | `6fdab539c6638c350575f9a279d58b1f67dc8c8cd85dd33554d1aa818ac83d68` | paper PDF and the LaTeX files it compiles from |
| `paper/technosignatures_40pc_v4.58.pdf` | 1050424 | `ae8f1ee15b000aa79f63851bf07f2fb5a62f1382973150736c6d0c729841a7b4` | paper PDF and the LaTeX files it compiles from |
| `paper/technosignatures_40pc_v4.58.tex` | 20776 | `7591ed0c9e3b83f0cc18cf7155dcdc66e939224d5ec2c8760a972355a32f6a52` | paper PDF and the LaTeX files it compiles from |
| `tables_v4.58/CHANGES_vs_v457.md` | 158770 | `84e0f078297fde29baada56290479d5e91efb59138f7ea75dead182341e4a377` | tables of this version: every sentence and number changed from v4.57 to v4.58, with the referee point it answers |
| `tables_v4.58/NOTES.txt` | 3054 | `899d9779981d04d1016b6b676e972d7190e650ced7bd6f8f57bacd32d6bd8313` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/bl_comparison/bib_Z.tex` | 1185 | `43e0bf14c114b99b5c93f648f00414f091f8611cbe94283bccffd651712b9de8` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/bl_comparison/bl_Z.json` | 12565 | `0608578665cc5ae9c64b056d9aac4c82779ffce6139a28a1c3106e41034de0fa` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/bl_comparison/bl_gain_Z.csv` | 3449 | `4714153c219a2df677ece4eb084c00cd8d825e1f6c7e0ba2a2887aea8dcafc27` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/bl_comparison/bl_gain_Z.json` | 678 | `55fc27b067bdd3eb44638cce939e1dd541c6e43f30a3dbd2e62053e82fe20892` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/bl_comparison/bl_points_Z.csv` | 2932 | `1d915e9e8298e8d619f9741a3ffeeca2f297ef64e41636036876d17dee690758` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/bl_comparison/macros_Z.json` | 3649 | `5746d183a764bed04b8ca886c58c8ae0a2602ad6cc2f176dd68115f1d7f1da97` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/addendum_n58.json` | 454 | `92af97e8c7e22a32fd86d79507b79644b91798350099eef145b7cee3881046e2` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/allwindow_check_n56.csv` | 241655 | `1d339381f805e4d3ec0ae2b9d4036ba99c52e55285a9d6b92ca9a106ca38cf40` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/ant/A002_X107376c_X4442_ant_0.json` | 2334 | `bd28acd4fd652af3ab3972b03115ac001282b0e12c764ecb48d6d17c1bb1691d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/ant/A002_X10b22d7_X2445_ant_0.json` | 1542 | `3d2d12c02e6f6cb22ae3a0ff5823768a877c1d552b826e104c908474ac559996` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/ant/A002_X1171dca_X5df0_ant_0.json` | 2336 | `24d206679d248d9fcc0a74c9b478c116aec0dcafc28cce4ff54ead088961267f` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/ant/A002_X11d9ce7_X5257_ant_0.json` | 2216 | `832f2352c8704c8fc9f6411f9796930ced32f03d4dac88d5c80d7f4dbb7e2c6b` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/ant/A002_Xc079b5_X82f_ant_0.json` | 1583 | `b1d18bd661bf35b944078434e3572ce825c4319cbfce7ad6f3b2c19a8e09a4e0` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/ant/A002_Xff45a6_X10ca8_ant_0.json` | 1569 | `4fb2d79e35fe9850179456163b1d8ad958aeb76aa620a8ba110619e77043b6bf` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/ant/A002_Xfff3d8_Xd46_ant_0.json` | 1554 | `cd37d721f3bfb272440ef446ec026b3d8009a1c3f3f90d906880b7dcb0a80db9` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/ant/offsets_seven_measured.json` | 1560 | `d33a6ea7fe91f426e71ec791bc2b88485fbce96535c245ecbf5a8c2f00c9d3f6` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/ant_seven_r48.csv` | 779 | `ac337bfa5b7cd80bd2efd996796ae5c69f2211083bb1edb4042d10b888fc3c7e` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/blank_bounds_n57.csv` | 970 | `16c0e569f44840ccd4de96a8351c684afc2ce91b3bd2fdeb3402b7401d28ffe5` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/copies_corr_v49.csv` | 7135 | `e70ba2b9368084f9822be3a771534e7391f5cc88b6ea608a5f2a5ecdf63a8b5a` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/count16_n56.csv` | 823 | `06e4adad1fe56e5e9dc1001ada814cc35b580d9da090e428382aac477b29d72d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/counts_row_lowres_n54.csv` | 170 | `f34048f227a47a3dd7ae31befa1d7cb0df6e83cdc808fb9a856c31d05b6cece5` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/counts_rows_n55.csv` | 422 | `3962b4c34ece0b623858add968dd8a110a5d1639739faea930e47dd9bcc46a18` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/counts_table_n52.csv` | 630 | `bb1a7f82e3bb92745d1cf762d15b166315f395b4be64266ddb6320f0f63017bf` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/counts_table_n53.csv` | 409 | `e1ac1712910f6a3836f55255dc1db49b4d54153f8691c56c900f7ca8ba862db7` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/ctl6_n51.json` | 2384 | `157c55e38d192a5a7223ad2ee3f2f5f61a2ed041051a979e969b0d9eae770790` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/ctl6b_n51.json` | 873 | `c37c39831dd7ec620d68cf237bc4a570d966b805f790b22809afeae86493094c` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/ctl6c_n51.json` | 674 | `de9403a367ef0986bf32ae56ade70cae69e29ca174f11f1b414fb7dff42b028a` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/excluded_windows_v49.csv` | 2123 | `979e57a63ba61908b15e35297c30724866e79e33a51dddda79356fe6ba507c8b` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/far_windows_r48.csv` | 2866 | `3862539d2c8cdd51d434616c6344dcf5cb2946b9c09dde21824fd8ba64ae83f3` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/found_thin_r58.json` | 170 | `1fb63285f74926e45b68623b890647c91758d0e8f006ce78b51af3be9eb1ecc0` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/g272b_coarse_r58.json` | 40495 | `9e4c6756f20d7db18e4389d177466532fda9bbb298cf848f1922d9bd74fc6e45` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/geom5_n51.json` | 626 | `445b4444d74f6a67fcc6661324ab5dd5f4fdfee7a597112b11fbc02711016988` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/indep_r50.csv` | 39559 | `2c031f3a168b8664a8c4570ed55715782f5ef17d1e4b40ddff23288aa36e50cc` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/indep_rho_n58.csv` | 622 | `5a385e129fd346bc246a781153677f80ef853794b34470deed47fb9d34bf732e` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/lines/cdms_queries.json` | 1135 | `8078f59819b65fc86a92c91527f2728272fc1cf0a8ecd9503ef3bd9e7f1884e7` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/lines/detected_species_canon.json` | 6280 | `467e13111ceac7f184cb73dce806dc5924daa417af81005b2a0ded61807f3c30` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/lines/lines_ab_r53.json` | 19345 | `eb3c51f8d4027da9f73dc5241aa2cd400d73b77b6b79bfa102019a37ccb7f4ee` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/lines/lines_check_r53.json` | 256693 | `e08277f943c4db3c8a16fc4412cddde0965cb23a4b11bf748a676d417073b857` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/lines/lines_tier_posthoc_r53.json` | 9149 | `3728d80215b8017bb1b4d3eee14f580f053f75f6e680e17f0c7f80bb957afb34` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/macros_N.json` | 13862 | `4096f9e8f184f53e6e493fb2ad758bd43fb53c3ac5239d97643ce8051a8c1970` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/matched_counts_r48.csv` | 5178 | `e9886158f5d8a56f21cb71c0ee8a92818d72695d452d50d6aac02a80e984eacc` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/n1_r48.json` | 46535 | `00bbfcf1e1ebbcfea3850f08d56b5beaa5f981232a70393af376bf8e49d3219d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/n5/HD14055_n5.json` | 15181 | `569bf312af4712819a5bfc8f6e2a5479616853cc1bf385419149991bb4d6629d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/n5/HD161868_n5.json` | 14296 | `1965accb347f48b8f14b0f8ffa25549fdbe156d6e2f37e60d8c63dd8f6990a10` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/n_r48.json` | 56125 | `0441d880978b479a8713c4fb170becaa0e8de59e3ad0634a1a6dc90d15db67a7` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/n_r49.json` | 15550 | `1862689ebd21e5a38ff9920518ea93b5b6be9fd1061a43e1c099d57df19a5a22` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/n_r50.json` | 31267 | `bac25cdf1afcdb9193d783000310467cb095ce959cc6664eec0793d032e4d768` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/n_r51.json` | 15825 | `df3401b9bb77300a00ab8bbf1d81c192f19f0d70a550c3b880e9a2d4a94cc6b7` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/n_r52.json` | 21295 | `655b159efa4602f47fc36be9f127982c336641070b6a7f7ceec6ebd1b04a8aa8` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/n_r53_so.json` | 4737 | `972bc329ae671523446abac123899273223e85822582110fa493c75e82f30fc1` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/n_r54.json` | 8754 | `a17c7962a1d776dbba21fda72a1a60a908beead7eaa65df27a631723d7e0e6c9` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/n_r55.json` | 6265 | `7ab7570b2d9625b93e508d5f2deeb4b970f25b9826e8bfcdd2932c92a7277b8d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/n_r56.json` | 140081 | `d715110bf98c03c29faa82474f1f272398357d31c8dc873e0c8034b9ca79b0fa` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/n_r57.json` | 17378 | `7455dc194fd10cb48858185b479ab3f69c125fe160d734f8800a75ced3e47441` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/n_r58.json` | 14282 | `7eccba6cc32fc3dec28197a92603910bc915c37917514609a9545cedbedf5267` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/nonco_features_n58.csv` | 387 | `6aff15cdfa8e47deddba1b5a5168fcb148b63446ff3534740cc8efa93d7dc8eb` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/offsets_seven_r48.csv` | 932 | `ad04061336bf2de3af0c36d742b7f29aa9285877e546519c762b1051848eaa72` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/pc_starfree_r48.json` | 5151 | `3f27d9b4e40dab7d14dd442c871e43ebaaf57e30f806d94f934e08f5c341e3bc` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/perwindow_all386_n52.csv` | 40344 | `6641a9d71272950e6b270306cf214835cddcad2698b4db27751584a20306abf8` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/perwindow_n51.csv` | 13500 | `7e3017d239079822d45065b22da83a951549ed82201525933013db7b754f4688` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/phase_r50.csv` | 88548 | `c33c9f800f62715dd1db895304c1ba24d8dfc32b64d02248ca525cb4757e8b05` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/reimpl_n51.json` | 1087 | `7986ffd3a3d2abc8b3dc5de0b023760bf10bcccd6afe1e3cc37d98972fce34ce` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro52/counts_table_n52.csv` | 630 | `bb1a7f82e3bb92745d1cf762d15b166315f395b4be64266ddb6320f0f63017bf` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro52/macros_N.json` | 18756 | `bf6c108597e691644b81278e90477988f3cd9c6216cd52017daf2632375c07d0` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro52/n_r52.json` | 21295 | `655b159efa4602f47fc36be9f127982c336641070b6a7f7ceec6ebd1b04a8aa8` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro52/perwindow_all386_n52.csv` | 40344 | `6641a9d71272950e6b270306cf214835cddcad2698b4db27751584a20306abf8` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro52/selfunc_rows_dedup_n52.json` | 2258 | `f719b1ce614fa8a4ea95183fefc7a8553887e0956ac200eb1b5b2ddbe2d6f496` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro52/val_n52.json` | 1347 | `6f57f84db1dd96eef84339762593fe988221a5231bc38698e1daba67a15bf5ec` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro53/counts_table_n53.csv` | 409 | `e1ac1712910f6a3836f55255dc1db49b4d54153f8691c56c900f7ca8ba862db7` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro53/lines/cdms_queries.json` | 1135 | `8078f59819b65fc86a92c91527f2728272fc1cf0a8ecd9503ef3bd9e7f1884e7` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro53/lines/detected_species_canon.json` | 6280 | `467e13111ceac7f184cb73dce806dc5924daa417af81005b2a0ded61807f3c30` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro53/lines/lines_ab_r53.json` | 19345 | `eb3c51f8d4027da9f73dc5241aa2cd400d73b77b6b79bfa102019a37ccb7f4ee` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro53/lines/lines_check_r53.json` | 256693 | `e08277f943c4db3c8a16fc4412cddde0965cb23a4b11bf748a676d417073b857` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro53/lines/lines_tier_posthoc_r53.json` | 9149 | `3728d80215b8017bb1b4d3eee14f580f053f75f6e680e17f0c7f80bb957afb34` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro53/macros_N.json` | 8250 | `bcea44d15369ee12871362b1bd9fc337fa350d767021312f99c24c0727d993ad` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro53/n_r53_so.json` | 4737 | `972bc329ae671523446abac123899273223e85822582110fa493c75e82f30fc1` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro53/r52/counts_table_n52.csv` | 630 | `bb1a7f82e3bb92745d1cf762d15b166315f395b4be64266ddb6320f0f63017bf` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro53/r52/macros_N.json` | 18756 | `bf6c108597e691644b81278e90477988f3cd9c6216cd52017daf2632375c07d0` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro53/r52/n_r52.json` | 21295 | `655b159efa4602f47fc36be9f127982c336641070b6a7f7ceec6ebd1b04a8aa8` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro53/r52/perwindow_all386_n52.csv` | 40344 | `6641a9d71272950e6b270306cf214835cddcad2698b4db27751584a20306abf8` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro53/r52/selfunc_rows_dedup_n52.json` | 2258 | `f719b1ce614fa8a4ea95183fefc7a8553887e0956ac200eb1b5b2ddbe2d6f496` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro53/r52/val_n52.json` | 1347 | `6f57f84db1dd96eef84339762593fe988221a5231bc38698e1daba67a15bf5ec` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro54/counts_row_lowres_n54.csv` | 170 | `f34048f227a47a3dd7ae31befa1d7cb0df6e83cdc808fb9a856c31d05b6cece5` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro54/macros_N.json` | 4347 | `01ac4ba689924e3266065c13563736d96ae4db19c87e063456871c099b9b9e5f` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro54/n_r54.json` | 8754 | `a17c7962a1d776dbba21fda72a1a60a908beead7eaa65df27a631723d7e0e6c9` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro54/repro53/counts_table_n53.csv` | 409 | `e1ac1712910f6a3836f55255dc1db49b4d54153f8691c56c900f7ca8ba862db7` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro54/repro53/lines/cdms_queries.json` | 1135 | `8078f59819b65fc86a92c91527f2728272fc1cf0a8ecd9503ef3bd9e7f1884e7` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro54/repro53/lines/detected_species_canon.json` | 6280 | `467e13111ceac7f184cb73dce806dc5924daa417af81005b2a0ded61807f3c30` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro54/repro53/lines/lines_ab_r53.json` | 19345 | `eb3c51f8d4027da9f73dc5241aa2cd400d73b77b6b79bfa102019a37ccb7f4ee` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro54/repro53/lines/lines_check_r53.json` | 256693 | `e08277f943c4db3c8a16fc4412cddde0965cb23a4b11bf748a676d417073b857` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro54/repro53/lines/lines_tier_posthoc_r53.json` | 9149 | `3728d80215b8017bb1b4d3eee14f580f053f75f6e680e17f0c7f80bb957afb34` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro54/repro53/macros_N.json` | 8250 | `bcea44d15369ee12871362b1bd9fc337fa350d767021312f99c24c0727d993ad` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro54/repro53/n_r53_so.json` | 4737 | `972bc329ae671523446abac123899273223e85822582110fa493c75e82f30fc1` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro54/repro53/r52/counts_table_n52.csv` | 630 | `bb1a7f82e3bb92745d1cf762d15b166315f395b4be64266ddb6320f0f63017bf` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro54/repro53/r52/macros_N.json` | 18756 | `bf6c108597e691644b81278e90477988f3cd9c6216cd52017daf2632375c07d0` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro54/repro53/r52/n_r52.json` | 21295 | `655b159efa4602f47fc36be9f127982c336641070b6a7f7ceec6ebd1b04a8aa8` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro54/repro53/r52/perwindow_all386_n52.csv` | 40344 | `6641a9d71272950e6b270306cf214835cddcad2698b4db27751584a20306abf8` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro54/repro53/r52/selfunc_rows_dedup_n52.json` | 2258 | `f719b1ce614fa8a4ea95183fefc7a8553887e0956ac200eb1b5b2ddbe2d6f496` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro54/repro53/r52/val_n52.json` | 1347 | `6f57f84db1dd96eef84339762593fe988221a5231bc38698e1daba67a15bf5ec` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro55/counts_rows_n55.csv` | 422 | `3962b4c34ece0b623858add968dd8a110a5d1639739faea930e47dd9bcc46a18` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro55/macros_N.json` | 7111 | `e9aa198173e4c0928309616061626a3905fd54b84a268b1faea55ae23cf52f23` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro55/n_r55.json` | 6265 | `7ab7570b2d9625b93e508d5f2deeb4b970f25b9826e8bfcdd2932c92a7277b8d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro55/repro54/counts_row_lowres_n54.csv` | 170 | `f34048f227a47a3dd7ae31befa1d7cb0df6e83cdc808fb9a856c31d05b6cece5` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro55/repro54/macros_N.json` | 4347 | `01ac4ba689924e3266065c13563736d96ae4db19c87e063456871c099b9b9e5f` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro55/repro54/n_r54.json` | 8754 | `a17c7962a1d776dbba21fda72a1a60a908beead7eaa65df27a631723d7e0e6c9` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro55/repro54/repro53/counts_table_n53.csv` | 409 | `e1ac1712910f6a3836f55255dc1db49b4d54153f8691c56c900f7ca8ba862db7` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro55/repro54/repro53/lines/cdms_queries.json` | 1135 | `8078f59819b65fc86a92c91527f2728272fc1cf0a8ecd9503ef3bd9e7f1884e7` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro55/repro54/repro53/lines/detected_species_canon.json` | 6280 | `467e13111ceac7f184cb73dce806dc5924daa417af81005b2a0ded61807f3c30` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro55/repro54/repro53/lines/lines_ab_r53.json` | 19345 | `eb3c51f8d4027da9f73dc5241aa2cd400d73b77b6b79bfa102019a37ccb7f4ee` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro55/repro54/repro53/lines/lines_check_r53.json` | 256693 | `e08277f943c4db3c8a16fc4412cddde0965cb23a4b11bf748a676d417073b857` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro55/repro54/repro53/lines/lines_tier_posthoc_r53.json` | 9149 | `3728d80215b8017bb1b4d3eee14f580f053f75f6e680e17f0c7f80bb957afb34` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro55/repro54/repro53/macros_N.json` | 8250 | `bcea44d15369ee12871362b1bd9fc337fa350d767021312f99c24c0727d993ad` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro55/repro54/repro53/n_r53_so.json` | 4737 | `972bc329ae671523446abac123899273223e85822582110fa493c75e82f30fc1` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro55/repro54/repro53/r52/counts_table_n52.csv` | 630 | `bb1a7f82e3bb92745d1cf762d15b166315f395b4be64266ddb6320f0f63017bf` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro55/repro54/repro53/r52/macros_N.json` | 18756 | `bf6c108597e691644b81278e90477988f3cd9c6216cd52017daf2632375c07d0` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro55/repro54/repro53/r52/n_r52.json` | 21295 | `655b159efa4602f47fc36be9f127982c336641070b6a7f7ceec6ebd1b04a8aa8` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro55/repro54/repro53/r52/perwindow_all386_n52.csv` | 40344 | `6641a9d71272950e6b270306cf214835cddcad2698b4db27751584a20306abf8` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro55/repro54/repro53/r52/selfunc_rows_dedup_n52.json` | 2258 | `f719b1ce614fa8a4ea95183fefc7a8553887e0956ac200eb1b5b2ddbe2d6f496` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro55/repro54/repro53/r52/val_n52.json` | 1347 | `6f57f84db1dd96eef84339762593fe988221a5231bc38698e1daba67a15bf5ec` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro56/allwindow_check_n56.csv` | 241655 | `1d339381f805e4d3ec0ae2b9d4036ba99c52e55285a9d6b92ca9a106ca38cf40` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro56/count16_n56.csv` | 823 | `06e4adad1fe56e5e9dc1001ada814cc35b580d9da090e428382aac477b29d72d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro56/macros_N.json` | 22727 | `901093d736ace75c2c85f18843deb3749db6772fcf0a86b8460ff93b314919fe` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro56/n_r56.json` | 140081 | `d715110bf98c03c29faa82474f1f272398357d31c8dc873e0c8034b9ca79b0fa` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro56/repro55/counts_rows_n55.csv` | 422 | `3962b4c34ece0b623858add968dd8a110a5d1639739faea930e47dd9bcc46a18` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro56/repro55/macros_N.json` | 7111 | `e9aa198173e4c0928309616061626a3905fd54b84a268b1faea55ae23cf52f23` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro56/repro55/n_r55.json` | 6265 | `7ab7570b2d9625b93e508d5f2deeb4b970f25b9826e8bfcdd2932c92a7277b8d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro56/repro55/repro54/counts_row_lowres_n54.csv` | 170 | `f34048f227a47a3dd7ae31befa1d7cb0df6e83cdc808fb9a856c31d05b6cece5` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro56/repro55/repro54/macros_N.json` | 4347 | `01ac4ba689924e3266065c13563736d96ae4db19c87e063456871c099b9b9e5f` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro56/repro55/repro54/n_r54.json` | 8754 | `a17c7962a1d776dbba21fda72a1a60a908beead7eaa65df27a631723d7e0e6c9` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro56/repro55/repro54/repro53/counts_table_n53.csv` | 409 | `e1ac1712910f6a3836f55255dc1db49b4d54153f8691c56c900f7ca8ba862db7` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro56/repro55/repro54/repro53/lines/cdms_queries.json` | 1135 | `8078f59819b65fc86a92c91527f2728272fc1cf0a8ecd9503ef3bd9e7f1884e7` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro56/repro55/repro54/repro53/lines/detected_species_canon.json` | 6280 | `467e13111ceac7f184cb73dce806dc5924daa417af81005b2a0ded61807f3c30` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro56/repro55/repro54/repro53/lines/lines_ab_r53.json` | 19345 | `eb3c51f8d4027da9f73dc5241aa2cd400d73b77b6b79bfa102019a37ccb7f4ee` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro56/repro55/repro54/repro53/lines/lines_check_r53.json` | 256693 | `e08277f943c4db3c8a16fc4412cddde0965cb23a4b11bf748a676d417073b857` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro56/repro55/repro54/repro53/lines/lines_tier_posthoc_r53.json` | 9149 | `3728d80215b8017bb1b4d3eee14f580f053f75f6e680e17f0c7f80bb957afb34` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro56/repro55/repro54/repro53/macros_N.json` | 8250 | `bcea44d15369ee12871362b1bd9fc337fa350d767021312f99c24c0727d993ad` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro56/repro55/repro54/repro53/n_r53_so.json` | 4737 | `972bc329ae671523446abac123899273223e85822582110fa493c75e82f30fc1` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro56/repro55/repro54/repro53/r52/counts_table_n52.csv` | 630 | `bb1a7f82e3bb92745d1cf762d15b166315f395b4be64266ddb6320f0f63017bf` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro56/repro55/repro54/repro53/r52/macros_N.json` | 18756 | `bf6c108597e691644b81278e90477988f3cd9c6216cd52017daf2632375c07d0` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro56/repro55/repro54/repro53/r52/n_r52.json` | 21295 | `655b159efa4602f47fc36be9f127982c336641070b6a7f7ceec6ebd1b04a8aa8` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro56/repro55/repro54/repro53/r52/perwindow_all386_n52.csv` | 40344 | `6641a9d71272950e6b270306cf214835cddcad2698b4db27751584a20306abf8` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro56/repro55/repro54/repro53/r52/selfunc_rows_dedup_n52.json` | 2258 | `f719b1ce614fa8a4ea95183fefc7a8553887e0956ac200eb1b5b2ddbe2d6f496` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro56/repro55/repro54/repro53/r52/val_n52.json` | 1347 | `6f57f84db1dd96eef84339762593fe988221a5231bc38698e1daba67a15bf5ec` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro57/blank_bounds_n57.csv` | 970 | `16c0e569f44840ccd4de96a8351c684afc2ce91b3bd2fdeb3402b7401d28ffe5` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro57/macros_N.json` | 59030 | `2528bf300527e9248a0d55bb033cc8cb9e14ac726569de08d64c9dd3ea3df949` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro57/n_r57.json` | 17378 | `7455dc194fd10cb48858185b479ab3f69c125fe160d734f8800a75ced3e47441` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro57/repro56/allwindow_check_n56.csv` | 241655 | `1d339381f805e4d3ec0ae2b9d4036ba99c52e55285a9d6b92ca9a106ca38cf40` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro57/repro56/count16_n56.csv` | 823 | `06e4adad1fe56e5e9dc1001ada814cc35b580d9da090e428382aac477b29d72d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro57/repro56/macros_N.json` | 22727 | `901093d736ace75c2c85f18843deb3749db6772fcf0a86b8460ff93b314919fe` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro57/repro56/n_r56.json` | 140081 | `d715110bf98c03c29faa82474f1f272398357d31c8dc873e0c8034b9ca79b0fa` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro57/repro56/repro55/counts_rows_n55.csv` | 422 | `3962b4c34ece0b623858add968dd8a110a5d1639739faea930e47dd9bcc46a18` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro57/repro56/repro55/macros_N.json` | 7111 | `e9aa198173e4c0928309616061626a3905fd54b84a268b1faea55ae23cf52f23` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro57/repro56/repro55/n_r55.json` | 6265 | `7ab7570b2d9625b93e508d5f2deeb4b970f25b9826e8bfcdd2932c92a7277b8d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro57/repro56/repro55/repro54/counts_row_lowres_n54.csv` | 170 | `f34048f227a47a3dd7ae31befa1d7cb0df6e83cdc808fb9a856c31d05b6cece5` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro57/repro56/repro55/repro54/macros_N.json` | 4347 | `01ac4ba689924e3266065c13563736d96ae4db19c87e063456871c099b9b9e5f` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro57/repro56/repro55/repro54/n_r54.json` | 8754 | `a17c7962a1d776dbba21fda72a1a60a908beead7eaa65df27a631723d7e0e6c9` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro57/repro56/repro55/repro54/repro53/counts_table_n53.csv` | 409 | `e1ac1712910f6a3836f55255dc1db49b4d54153f8691c56c900f7ca8ba862db7` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro57/repro56/repro55/repro54/repro53/lines/cdms_queries.json` | 1135 | `8078f59819b65fc86a92c91527f2728272fc1cf0a8ecd9503ef3bd9e7f1884e7` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro57/repro56/repro55/repro54/repro53/lines/detected_species_canon.json` | 6280 | `467e13111ceac7f184cb73dce806dc5924daa417af81005b2a0ded61807f3c30` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro57/repro56/repro55/repro54/repro53/lines/lines_ab_r53.json` | 19345 | `eb3c51f8d4027da9f73dc5241aa2cd400d73b77b6b79bfa102019a37ccb7f4ee` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro57/repro56/repro55/repro54/repro53/lines/lines_check_r53.json` | 256693 | `e08277f943c4db3c8a16fc4412cddde0965cb23a4b11bf748a676d417073b857` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro57/repro56/repro55/repro54/repro53/lines/lines_tier_posthoc_r53.json` | 9149 | `3728d80215b8017bb1b4d3eee14f580f053f75f6e680e17f0c7f80bb957afb34` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro57/repro56/repro55/repro54/repro53/macros_N.json` | 8250 | `bcea44d15369ee12871362b1bd9fc337fa350d767021312f99c24c0727d993ad` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro57/repro56/repro55/repro54/repro53/n_r53_so.json` | 4737 | `972bc329ae671523446abac123899273223e85822582110fa493c75e82f30fc1` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro57/repro56/repro55/repro54/repro53/r52/counts_table_n52.csv` | 630 | `bb1a7f82e3bb92745d1cf762d15b166315f395b4be64266ddb6320f0f63017bf` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro57/repro56/repro55/repro54/repro53/r52/macros_N.json` | 18756 | `bf6c108597e691644b81278e90477988f3cd9c6216cd52017daf2632375c07d0` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro57/repro56/repro55/repro54/repro53/r52/n_r52.json` | 21295 | `655b159efa4602f47fc36be9f127982c336641070b6a7f7ceec6ebd1b04a8aa8` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro57/repro56/repro55/repro54/repro53/r52/perwindow_all386_n52.csv` | 40344 | `6641a9d71272950e6b270306cf214835cddcad2698b4db27751584a20306abf8` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro57/repro56/repro55/repro54/repro53/r52/selfunc_rows_dedup_n52.json` | 2258 | `f719b1ce614fa8a4ea95183fefc7a8553887e0956ac200eb1b5b2ddbe2d6f496` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro57/repro56/repro55/repro54/repro53/r52/val_n52.json` | 1347 | `6f57f84db1dd96eef84339762593fe988221a5231bc38698e1daba67a15bf5ec` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/repro57/tab3_upper_N57.tex` | 1304 | `51015870af5a40d45e1ccd0c3c59224d8e2884ef11ef79a335179b6853bc6b50` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/selfunc_numbers_dedup_n52.tex` | 2021 | `ae4071d1afc0d88ea5b94a6bf37e01cf1c6210a0d037df343ae9ab4d6f86bf5f` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/selfunc_rows_dedup_n52.json` | 2258 | `f719b1ce614fa8a4ea95183fefc7a8553887e0956ac200eb1b5b2ddbe2d6f496` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/strong_pc_N.csv` | 177 | `e95d91f1c793deee14267b0be92274115444912b872ed7a1c8f3a75a08666b58` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/sum_o53_record.json` | 15135 | `7476064ec87f4d8d2267e0d306fe0a13a813381a5efa0fa4338cf9b16e6a4d1d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/tab3_body_N58.tex` | 835 | `19e16aab6441b0666843027d39995914943836ef5ee8c2b721088d8b81802f34` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/tab3_upper_N57.tex` | 1304 | `51015870af5a40d45e1ccd0c3c59224d8e2884ef11ef79a335179b6853bc6b50` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/tab_counts_v49.tex` | 1376 | `e710feae709748ffc50d63e4cf2324ba7df912762c88bf81e23d08429f75a814` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/table2_full_v49.csv` | 6313 | `ad927915909c9415583891bae78a8fa4d59c5491542d93dd3ec14dc7f689dd9d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/thr_thin_r58.json` | 7547 | `1ccf5e4fc2dc993f4195df85274ee9b2ab1fb95bbd24d940db6813caa9649883` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/v215_out_r55.json` | 3187 | `252336dfcacd5ed46a07c9606b795053d89edd158ec7e4d6c51774acc7dc0dd1` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/val_n52.json` | 1347 | `6f57f84db1dd96eef84339762593fe988221a5231bc38698e1daba67a15bf5ec` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/vc2_posthoc_out_r56.json` | 2523 | `192af7a90f75060fe463a964c58d3b18f09400f9b97d8adc8173b20529b04267` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/vc_out_r56.json` | 115023 | `a431010808a420ca3b2b46fd2a8c92a17d9570e0117e28ecb0ff34623ec34333` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/chance_comparison/vma_out_r55.json` | 20267 | `6f1b4dec647a553c19583a165b2a542cdb45321970cd1220470298fe6344f5ca` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/bib_G58.tex` | 315 | `c19a50e2b05eff69c865447e7182b14400e28c900980a597613925ff3ebe5d10` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/code_check/access_utc.txt` | 21 | `5e1e2406a06d19b0c212b8283114fd469317d44c05a689128b7b9b16fde9b677` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/code_check/api_zen.json` | 9036 | `1f2126134eba3efc626250c75338f9c3add8a217cb90cbe2841f80e797e20286` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/code_check/c_code.json` | 856 | `baade0891359f35e51831506f3912ae1378bdb76600d0f0abce29a29fa52dee5` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/code_check/c_data_record.json` | 1166 | `aefd6b22bb15d1b0f85e0a91b1636541131ad4b4edeb67d8ee8dace24535bff6` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/code_check/c_tables_v4.57.json` | 12404 | `0695ba3f219af124fbd5fda1e35c0d6511a49cef707610d543eeab81bde7c46a` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/code_check/repo_public.json` | 191 | `6ea772f6dc92edb710a2700f53ac0fa6fccafb0e3baa0ad2641905f6c6351952` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/dame_r55.json` | 3814 | `9fa45529d68b26ad8145af401010b0b5e7724359c5c255ebffa1ab3fbe66ed82` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/g56_beamplanet.json` | 6457 | `f1f4a25dc52ad15ae164c85f2bb7ba46f14395e321ce0604063b7b46e731f006` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/g57.json` | 9968 | `9a02384715913ed9520b2ce8204569b80c68de0d2de73107537b85ddf821b304` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/g58.json` | 975 | `2315726cd572e06458dc623ac6692087177286a2963a360937cb197bae13a91d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/gaia/gaia_dr3_40pc_poe5_all.csv` | 2909108 | `09b3497575f26951bf59e5db3c83204a61c05d44cc1071b59f5233263eb691e0` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/lit/cr_10.1086_670940.json` | 3337 | `fdec30310171295ae45387364358af696e9b637010dd2b9126feefe46cdf6473` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/lit/cr_10.3847_1538-3881_ad9c6c.json` | 19 | `ae8462e3af85ca7577aaa97ff22a194f9dfd7fada58cf4944b53d2fdfa7b1f92` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/lit/cr_10.3847_1538-4357_abebe3.json` | 24398 | `17521ad58d172e32e6de54e81ccca73cc06831149d43d5ffbd2fcce79b28fe72` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/lit/cr_ak21.json` | 19506 | `340baa8a790384ca6c49c6b186e7f88fdf261aec75a2acdf101e1a8ff6efde8b` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/lit/cr_akeson.json` | 13255 | `7c6234a728a7e61c929996444ed1bcf8d15e64444416b4a5fc63f1907f62b738` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/lit/cr_akeson13.json` | 8992 | `ea888c2701aab78283ee4cbadd4713e558cb2beda4ec03804ef032c01b620b72` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/lit/cr_chr.json` | 19589 | `9d89b231ad49178fc75426b7cf9e2abe631817fd92ae582eb8b9729cf5fc226c` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/lit/cr_margot21.json` | 17428 | `d385965e1d3548b726f9e6c59c731fff8614825119ac420346f5f9ab4ca28951` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/lit/cr_margot21_q.json` | 31791 | `641878032f190e9cddab9a6e9c40a5337ac4ce29a49500306448953bc850af55` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/lit/cr_sheikh.json` | 53439 | `96ed52ff9ecaf0590837ae637a8e034c4f98e748eda7ee5dcaf21849490727b6` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/lit/cr_sheikh19.json` | 17924 | `9e06ea4cccd4422d5a823aaa0e2d702e440e91fafec0a7e519e1755cb22ccd42` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/lit/cr_sheikh19_q.json` | 23014 | `2c3b2b39a7064b4cbb2bb0947c8cb6ca4488beecc5acfda3a6a27928426ab2db` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/lit/czekala2021_arXiv2102.11875v2.txt` | 107802 | `8242b71df113710b08d3e663918484a502c45d647cb90155f5a916286076bbf0` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/lit/dl/czekala.txt` | 71363 | `927f0f95d45b4318361c475abbac49780a56b71e45a103f79a37d4180c22dee5` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/lit/margot2021_arxiv2011.05265.txt` | 82711 | `e4cf843c42b5ec62c6a8598acfb917705c33625c29167d6eff65f4c6fa7644f2` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/lit/mason2025_arxiv2411.19827.txt` | 41709 | `be9a4a57095f232820651835918d3cabcb5ce7b14cddbaf5f55c197496a1358c` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/macros_G.json` | 2336 | `ba154c3498aefcd1c97f688aea270dca37eee7b7e11541b73bb82bb99a7b18a8` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/match_candidates.json` | 5779 | `125377971c9cfe19a0e4bb3269b339ea8fd9086e89e2a18c8288ff98003091cd` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/nea/access_utc.txt` | 21 | `8df66ce1cca93f89aae7ff6136eefa9542f4b3eb34b19dd061b20dde0012d11c` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/nea/nea_pscomppars_20261227.csv` | 156426 | `b083939cb2952685c2b4e0ebc35ddfa074379e4d7d17e80f3433f0b10e865ed8` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/nea/nea_r58.csv` | 4491 | `6ca51dd3be16e08859671983c6bfd4e2ec872f4cfa444803adb8746994ce5ac3` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/nea/query.txt` | 807 | `1b2b591e799935d7bd4effd8b6d079206023568d1553587bdc03ff8778390201` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/planet_accel_r58.csv` | 9496 | `7619f259c9e2c81c27fa7d7816283d26a360b4859c69c6f87500a11c0141fcfd` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/planets_r56.csv` | 6296 | `026f9d1f13c472e68bc0d1dc35034c91b0f49a55dddc6dcdc9989192d4a6aa5e` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/record_drift_coef.csv` | 75224 | `61a52bd51b110e2e5d7558f592cc4ce09bfaed42574832f643055c6041ed4abf` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/refs/refs_auto_r55.csv` | 7912 | `6a8c81309f5a8c38fe52fdc00a25d1a19f9032bf7b9a73137538086f3fcdf6f7` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/refs/refs_extra_r55.json` | 19680 | `8a4092b5f7e7c6c0296a99254252fa737f78523d2657f2d6c6a7b3dc327321f9` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/refs/refs_records_r55.json` | 44100 | `cd73587b6b95b030dd3f6fd7bc6b7504f7fee61cda389df525835c56e77ffff3` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/simbad/simbad_norv_r57.csv` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/clouds_and_species/species_r55.json` | 344 | `4e7f1e3408a3b820a8303d133a2d6692773529e0cb6e0ec285e56da0f2c0c57a` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/coarse_windows_fine_systems/c58.json` | 2103 | `35feb6ef88bf9cc3f193bd4804a8d9f890d655cb28e57f2a1a9c153d714506c4` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/coarse_windows_fine_systems/c_r55.json` | 2323 | `47c635b95e49ccb44a3eeb831c4177b770b8dddeb8292624655cb648d57cb679` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/coarse_windows_fine_systems/coarse61_coh_windows.csv` | 160986 | `b4063c03e13d302beb7c1236cc6f53056f944c49146c8468177e23950d398642` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/coarse_windows_fine_systems/coarse61_limits.csv` | 12900 | `ea7c88e0be759a3080edd9e19dfd44e848a3588b806ad3a93eb2f1d33301466f` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/coarse_windows_fine_systems/coarse61_windows.csv` | 254733 | `cefd9e4c969c4d5058a3f88a0a93e7cc6edcbe580d468edbe08d9255aa492aec` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/coarse_windows_fine_systems/coarse_corr_factors_r56.json` | 843 | `dd0fec7654eaa644b2d3a3ce1998323b4f92b2f8064a4002b4aca4d0e8f8de12` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/coarse_windows_fine_systems/coarse_corr_factors_r57.json` | 292 | `9620d67e46c215035f344a9556d48eec2431864ef8dc5f66cc9cdfa833e4d590` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/coarse_windows_fine_systems/edge_groups_c58.csv` | 492 | `591d89b4d4d64b4c13f725936ab248d7668a1f25e56a16c62e0d4d1c4d5ff6fe` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/coarse_windows_fine_systems/edge_windows_c58.csv` | 9317 | `52fc4a8de8622b7c9266ae3d3cf4b08420af1d6c09f77bfe0e524204e5951584` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/coarse_windows_fine_systems/limitwin_N_r57.csv` | 7817 | `19181af5a2ee93a13c08412f9d327469e1fa049ba8cb1521652d2a06f7d9c74a` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/coarse_windows_fine_systems/macros_C.json` | 3461 | `6667b091b59e2a0c41dea49de59d4e2b94d75a26da8833b7d827f5a44de485ec` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/coarse_windows_fine_systems/rank_c58.csv` | 77585 | `aed60ef826719bb9470c696c89856160393380b9b0004dd3edec2015dd4f9ffc` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/coarse_windows_fine_systems/rank_c58.json` | 2607 | `3a3a69fc9cd58ce0587b1627669c133642c96ee42a7a1f09064a502facc1ad5a` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/coarse_windows_fine_systems/tab_coarse_rows_c55.csv` | 280 | `bdaf7a9ac9011ff4b71765677e74475e89a55cf12aa89217aef5a162451d89c9` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/coarse_windows_fine_systems/vma_table6_row.csv` | 267 | `070ff31196e245969f226f13597001ac308139f95ba12fd3a3b623c7d90ee57d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/eps_eri_beam/bracket_E58.csv` | 4378 | `51f8407b9f98b3ea87675b1d15a0eff10947a3933609e6898b3813bed2e8a378` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/eps_eri_beam/e55_results.json` | 3309 | `51a27cd8f6648627683be5ff598be62f69dbc14400ae699cf359c4bba9413c50` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/eps_eri_beam/e56_out.json` | 1978 | `298621cea6cc3bb218e866088265ec249305b88db06624c65fdb0579d6625f61` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/eps_eri_beam/e57_out.json` | 8195 | `93f2244b5368fe6f38bd4a5229ae852e76458dc5742a09f70925259106b28915` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/eps_eri_beam/e58_out.json` | 31651 | `49b49d93b561dcadd85d0f70b3148874c4e3b89656ea5e2ac2c4ac7df4c8d390` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/eps_eri_beam/e_beam_out.json` | 6374 | `a71febf39a224f840946cc4e12cd7acd09f6957df382b833555c3b526a50bf4e` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/eps_eri_beam/e_results.json` | 5700 | `8bea78512b03e35162841ddf6f4a30377eb97b070db500ac05c0a48dbcc5f2c7` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/eps_eri_beam/flags_E58.csv` | 9080 | `f353e23bb3935f4a122a757f5e94e68aae262d68c16b5e3fddfc50ee1518456c` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/eps_eri_beam/macros_E.json` | 4810 | `76460dcee7e57f056d7b9cc97415ea2761456333fed32217afa24f93d475bb76` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/eps_eri_beam/macros_E_5651.json` | 2355 | `16a211a1ab4e1c253a030b431f78d1e07a04e29edb8ff72dc293d167ab5bed8d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/eps_eri_beam/planet_offsets_E.json` | 14682 | `61af37c440f40d829ab4404962ca2130a750e92c1fcac8a8742152cb708e719d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/eps_eri_beam/posaud_a_E58.json` | 972 | `f7f336c36c48f4113c8acc3a8317e9498bc80ce30217f123ed4c43f16fe24c9a` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/eps_eri_beam/posaud_b_E58.json` | 15245 | `0e9341dd33b334f28572f45a7e414e0112f116578b043ebe578fbc623fa46604` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/eps_eri_beam/posaud_windows_E58.csv` | 26243 | `a8e687ddc3fa3dc5c2be916ed2187e90cc4d7312dee5f6afb29de9270a4334b5` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/eps_eri_beam/predcoh_test_E57.csv` | 883 | `8a08d2b1f7e74f050a509ce313758cb952c37e01ff29c7fc165f2d5097a79e7c` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/eps_eri_beam/tab_vega_row_E57.tex` | 307 | `5655f01e08a271a03197886e127897ff136d8c83708a56518a556b9cea65d88f` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/eps_eri_beam/unc_limits_E55.csv` | 6233 | `de0357b3ec05f2999aac4de5499e47879b92e3fb4facb1b69aae745261731ce6` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/eps_eri_beam/unc_systems_E.csv` | 3912 | `bbd6a19256c2d1d7f94d8828a36fd5ea2611aa1e5b0e80c9a75eb6920b92418b` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/extraction_at_star/earlycycle_frames.csv` | 6817 | `e1409e4298b89584db2509ebe78a7c19ce7bad01b87de83b8f146ef67c609de0` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/extraction_at_star/windows/a3_windows_x46.csv` | 171751 | `74c56a16a94f5a9c949623a0d974d7d1a67b57b6bb300e0a3ef7e22b24fabb19` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/extraction_at_star/windows/control_rows_r46.json` | 5496916 | `5658d8604e6b95f95db0f4035a5da529019b6413667713f1b6f1ed3529f268bd` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/extraction_at_star/windows/read_positions.json` | 26393 | `ca7aa7bb4a97659799862bfe54492f4cf5006f66ffd34e356cf8fed8c70f2675` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/extraction_at_star/windows/reext_windows_r46.csv` | 244390 | `c42abc19ed52d14b05c22e107c4ff52a99b3b4d869c48de296162bc2a9ba37db` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/extraction_at_star/windows/x46_manifest.csv` | 118434 | `3e0526ee8cb40ea6429967bc370b064d5c26fe4c4409a4c55eb4bcb91e1a6e2e` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/extraction_at_star/windows/x46_secondary_reads.csv` | 5287 | `873ef6bde5e08b90eaab3a767071ca972b7a075d7defb979aab99edf771e2433` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/extraction_at_star/windows/x46_windows.csv` | 223249 | `8967d1a853a3aed4f0d30264541313d52a5a895ab9d8b1263be0b76ac1de31ff` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/extraction_at_star/x46_dT_windows.csv` | 69892 | `f9c6825abf7aebb00d5dfa318aaac52d31fefa5f8acf77753aaa751c089dfb94` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/extraction_at_star/x46_window_products.csv` | 36959 | `bb122156f367fd6f36174883a812a015bd8100b1bd8465b64df66f746ca36bfa` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/amplitudes_v53.csv` | 1645 | `e408e58d8036e188ef0a0ab8d82d62346266faf105064890a4a0e03a12bb3038` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/cloud_rows.json` | 2681 | `886f3f4a06f7f24b72e4cfd98668ba2184e52826ab64ba46f0c7bbfdd26e6289` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/cloud_rows_all.json` | 3930 | `8f33bea7a91522174339ea73a827b232d2bb06a41c0846b43d0a2f9bc76f2e2e` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/cofeat/cloud_all.json` | 14233 | `f9d031614d65965d22f0e21cacb26e0c54a06aa432917183258edc33b47fb3d7` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/cofeat/co24.json` | 4335 | `e318c498ebcedde48913b4e15ece4802a0a8a17181466fa1ea06d29c4d6842a2` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/cofeat/cube_HD139084.json` | 460 | `978b9d786c7b48fd885d9c7b658277d6ee568b8b57906c607eca58e72d4a404e` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/cofeat/cube_HD285968.json` | 455 | `bc91cffd5ad9ed1dac2a26493d69face3338dc16565394c4aa7b93aea354dceb` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/cofeat/cube_TWA3A.json` | 461 | `f4d77037c881f936b4fe9ebb59dda1f07c373d498befbc8fc5dee1fc36a615f2` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/cofeat/drift_X6487.json` | 20324 | `9da5bc9b90ba38d26d7795af08015740c93e310d7b1a5b7b31fdf48fc4fdf9e2` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/cofeat/drift_X749c.json` | 20269 | `b9281a10497963e8da6bdf911dc723ea90a5067eb9a024b92806edc3a6e4d7b3` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/cofeat/hd139.json` | 3799 | `5d341ca93a294f5a72cf3b1510a4ee15705fafe251826ff7a345f0b4c78335a9` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/cofeat/m0sig.json` | 280 | `56a662b92d76bf9500904bd40f2746e61f97b08fa478063dbd11a9b6da5b2d62` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/cofeat/m0sig_used.json` | 100 | `ff20a679dc4b9e9d8f1c611aaf1d51bfdb16062a9fe820f5d0c8092ce43940d9` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/cofeat/map_HD139084.json` | 834 | `88fa137303dce19e715b44930261ce441c7e008dd2d190e5cda3faa6daaa4c1c` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/cofeat/map_HD285968.json` | 823 | `8571339ef0e7f5300645b825d3589b924a4b9b2f78d2986f2d0f6be43f6ce44b` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/cofeat/map_TWA3A.json` | 860 | `ffd14128edf4d0aedd650eb2e32fdd14ad930cc57cb8ec2aa9c901e0f2609b02` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/cofeat/map_TWA3A_full.json` | 860 | `1f33314dcb354eea626249490de5990aba51150932e17b40e96326d13d5d8e50` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/cofeat/rings.json` | 2812 | `6163c0de83601f44daae3d16ecf06b382153b626ef0103cca66b38643cdc86ed` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/cofeat/spec.json` | 12123 | `9fdcc0cfdd0cf3a4fff79c57d700d68d78c0701a68c004e053e4e88536681215` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/cofeat/vlsr_direct.json` | 2206 | `3b8626a601025e388b417b2cd1ff0bbffaab9dd6138600204e78ca58d767f9b3` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/cofeat_rows.json` | 2730 | `037cb47d57629a27ae748aae1a84c0b42155344b3cecc7e50ba655dbf12740a1` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/cofeat_v49.csv` | 2433 | `361de5e574532c5806f51ec2b109ef07f3010945713e0588b4d75f4e10ead73e` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/crossings_v50.csv` | 455 | `4e52774e8e606943b2c812a0ce16717f4b2cf77139f0c5af7d9a6f2d276486dd` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/features_all.csv` | 5923 | `b9f7e2075099498f0c5e55b30aa22dc4046f4a3726a70ddd647134a720192d39` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/inj_star_v50.csv` | 654 | `8ba0e19cc470ffbec4feeed34b5064eefe533863449f58bea0c1b2396c0b40e7` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/limitwin_injection_records.csv` | 22149 | `90bcf44c8b58d08039972b817a874b7b7f108b9aca6aa27cb99040c7bb1a40c5` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/limitwin_scores.csv` | 7426 | `877afa8f738750b76dd8291a38574709f8a145e18a58f974d54e7df1195a0107` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/macros_V.json` | 12143 | `b4b15d094c3e2560939307d5e993e95d0a29603a4e00dedf640b2c3a70e2092f` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/nearline_v48.csv` | 2774 | `0fa8acb5fc5d736c98c700a6935f78c161a26ddbeccca17cfab6e768524c5939` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/orbit51_per_obs.csv` | 8287 | `ba3239bac36a002f61aae217581049872d6dd4fbf877b40c6b3d24dee8178188` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/orbit52_per_obs.csv` | 3382 | `bcf2a568b43c2ee8e1097dbacc83bc149fd211b3b681efe24acc52aa3041e974` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/orbsearch_v48_eb.csv` | 13423 | `9f8000932ff955d688c438d59107df17f5f457335c22dfb7c236d81007d8264c` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/orbsearch_v48_peak.csv` | 1185 | `f38340f8cc4553c0ce19ebee4dc05276b5c27c7af21ab9589873471471c221a9` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/amp_scale.json` | 199 | `287389b658e12a00255ec2a98aab7ba362fb97cf1ba4925d344947a79ad8b1e4` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/amplitudes_v53.csv` | 1645 | `e408e58d8036e188ef0a0ab8d82d62346266faf105064890a4a0e03a12bb3038` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/ant_vega.json` | 1464 | `00cf47cac62c501b3c83beec711a5c3515158d7811dda7f36026c0cb389dd9a9` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/cofeat_v49.csv` | 2433 | `361de5e574532c5806f51ec2b109ef07f3010945713e0588b4d75f4e10ead73e` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/drift_X6487.json` | 20324 | `9da5bc9b90ba38d26d7795af08015740c93e310d7b1a5b7b31fdf48fc4fdf9e2` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/drift_X749c.json` | 20269 | `b9281a10497963e8da6bdf911dc723ea90a5067eb9a024b92806edc3a6e4d7b3` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/framecheck.json` | 2460 | `00285d455541cac057602a525c1b889bafc3d66fe4f3b8d982aa579f2bd8609d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/fw_v50.json` | 19308 | `5eac959dc37d4cd5f696f47bcb746da3a530b82ccb9c023a93fcc05e4ce16477` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/gas_v50.json` | 9200 | `5eca5d014ec0eee9d91bb5200c787df3b6788a4aacb0d009c0e3d0b077c24a91` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/hd14055_ext.json` | 13143 | `d4113a8d12af3120799b913e2ab4da95ffc5dba622d72a3673db057346feb771` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/if_twa.csv` | 297 | `aadb59ddef43e2508e96f37ec29c7769a9e04f6f98fb47c6893c5c3091adb6d3` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/if_vega.csv` | 257 | `ac2714e3fe75468ec2d47b80c126cd93b6675584fed705b6422ef8940da89de5` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/m0sig.json` | 280 | `56a662b92d76bf9500904bd40f2746e61f97b08fa478063dbd11a9b6da5b2d62` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/macros_V_r53.json` | 13134 | `0a6cc32a028167101db36076ad11a7e3dd7eb0e662de914ffdd062129f2d7705` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/map_HD139084.json` | 834 | `88fa137303dce19e715b44930261ce441c7e008dd2d190e5cda3faa6daaa4c1c` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/map_HD285968.json` | 823 | `8571339ef0e7f5300645b825d3589b924a4b9b2f78d2986f2d0f6be43f6ce44b` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/peaks7.csv` | 455 | `4dd5fa4656ca3774e7841ed4cd8a12d2b938a756a4faccbc5bbea439c374c4e4` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/post_o52.json` | 3727 | `aa09499a08cebe85340491be1ec24c82cd7d0b7e97e8dad07b28df78bcf7ea6d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/post_o53.json` | 4088 | `3893a8c93a4ae1c323f0dd8c0212c98ba3b83a00ae3b147593d39c8d6bb7afcf` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/reimpl_geom.txt` | 5099 | `e0329c4b27e7b8fedbe56c0bdabfe5b5ed869a701575fe7a33d8df27a33c5c87` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/reimpl_geom_m.txt` | 2531 | `a92fc740b69567b234dc8c853ea4755fbaeadedcc4471078454191d9c59809ab` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/rep_K04_28.json` | 23146 | `8674a16facf39438059dfaa6ca68516c0c315fc2c4295e3b0bd71ef30a3eeb2c` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/rep_K17.json` | 2680 | `22a66cfdba474297bfe01b702a0658fe78a3869323acb16164d24ec3059bbe6b` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/rep_VEGA.json` | 991 | `7a25252935e0c53ae5811443668cc1cb11588a48b5e43fd0a3892b7579e00bbe` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/spec.json` | 12123 | `9fdcc0cfdd0cf3a4fff79c57d700d68d78c0701a68c004e053e4e88536681215` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/sum_nm_v51.json` | 2920 | `af38bae5800ffd4f2853975afcc258cb47563b524fdbc65fd05f634efb55df0b` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/sum_o52.json` | 15137 | `48ec6260a40a38214846b0e8b0e97d637616b49b324ebb54d317999021e3bafd` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/sum_o53.json` | 15135 | `7476064ec87f4d8d2267e0d306fe0a13a813381a5efa0fa4338cf9b16e6a4d1d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/sum_u_v51.json` | 9730 | `c052fccca95d059b8f69b078ce2ef88a99e6bd8840e466422afaaa0eee8c9d80` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/sum_v50x.json` | 48040 | `19f82d525413605bcebedcae5711ebf454c6d18ec149efd50b5201d0e215b47c` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/sum_v51.json` | 29980 | `1842eea7b3f4aabdcb01c0b976c3c76a78fc9a344f689b433d38168cea9ff98d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/sum_vega.json` | 2967 | `35c307d2056fbfafea7d45790d6df1e6ed220680969e51eb3c6698ea18e94bb9` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/table4_v53.csv` | 772 | `20b49573be4205a5670353e7d58c66623f58ef527edf8f3b7fa2d5cd88e6ece5` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/table7_v54.csv` | 460 | `649262a9b549238bb93d96f5caf0d2454a5452eb6924f6a3711a1615b67c9117` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/telluric_sel_r15.json` | 10582 | `6f61ffc0174b2968472bc3f5dec2a78d911c3896e39016349c5efd93550f5fce` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/thr_61Vir.json` | 3727 | `d1fe962f6d9dad3714c0ace8be6f7fbc75cd519d01448362f1d207ddd8f7dad0` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/thr_HD10647.json` | 3780 | `b3286265994f27995a05d4f2966a29397c86924e1eff89ae25869ffdf945de95` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/thr_HD14055.json` | 3723 | `07ffd2d59a9b3dd86efd5b3ed90ec4252caa490a1cc8ed5af11545232ba85a13` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/thr_HD161868.json` | 3721 | `a787312bb96f27b9f34fb3d871bd2dc11df8f853efd4d65cdc193eb83c1398a4` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/thr_HD172555.json` | 3732 | `658de8cf83c393309db84a8c465af2f800f28b3a7761cfdf31c5c8995c6b604b` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/thr_HD23484.json` | 3742 | `917b18c756e769302a701451d8383f71c5e378e75fd1008cc531e34952fffcf4` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/thr_HD61005.json` | 3798 | `05d449eee9b642df065a65d0932d40c9b4a0bc50dcc52389d7ef82cb2c6b6517` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/thr_vega.json` | 3756 | `c4e0bc91039d2ffe3bb8d7256e6f62a69d60d6f2ade1a896dc2956c891efc9b9` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/tone_hd285968.json` | 1257 | `3edd984090c5d358d99577719d950852fce2476d8de31212acc2108726c420ac` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/trans_o_summary.json` | 6638 | `37ece079db5bbb90b6324533027c814ca617f309cce0e2fe9f1469ef17681d20` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/trans_o_summary_r53.json` | 6638 | `37ece079db5bbb90b6324533027c814ca617f309cce0e2fe9f1469ef17681d20` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/trans_o_summary_vega.json` | 1094 | `56a03fb1503aea9aa172a23364dba909af32c68a0b0c499f48eaf8cddb639842` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/twa200/cube200.json` | 63257 | `ab1843e79731116565eddeb8132da84f2592b8669bc3f73a1dedfa97f882cc4a` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/twa200/gate.json` | 1824 | `c4af0e5b4248855e9794087b246a56b8cfa8ccd9246841852534cd0160b4a92a` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/twa200/gauss200.json` | 63222 | `69ebd5a5d3f43ee5ba0aafbd9dbe1ac2b5cb598e94ae0e354cc2815cc6397805` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/twa200/noise200.json` | 63211 | `2dd776041f5ef3115a0a88e2f0166e4aea554e8cfb94499e383b09ddef075aaf` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/twa54_sum.json` | 34377 | `df232c773475d920312804296723f1d60aaa42adcbd391b463d20aa8e6304180` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/twa56_count.json` | 1459 | `e17ef25d9a396cfc3e7c35010a73e77e726ee7f6b0d94240d20d1d160898a9ec` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/twa57_count.json` | 11485 | `d0d080b66778a6731270248977b3f33f68b7e493c0640d00209539b328bc4610` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/twa58_count.json` | 2778 | `626f4f9cfabd97a00f2d0d8b32b6242df2c7618db15fcb57b159a8aacd30400e` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/twa58_facts.json` | 5547 | `7a518548b00fb5910202be8e7ee93da2e96f93b47df840b7a1f43afd849a97ee` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/twa_D1s.json` | 24799 | `919df39b9ef0aec3b720a51692049263c2d5e7ad04a743bf9e0aa49300b0ee7d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/twa_R_build.json` | 1673 | `e88b3e0fa1a7b69c32a2bdfa11972b8c297ac58aeb6d92f4aabfdc412dbd61f3` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/twa_facts.json` | 1350 | `5a2d9ff2bfffe69f2be8c82ad189f99f9b86fc05bdf1e91da70d355c26d9a2c5` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/twa_profile_r55.json` | 322 | `5230ae18f9c7c0cc2136c59f785293c251559d752e3279818ad26aa9285974aa` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/twa_sum.json` | 2921 | `6893fb4285f6a9eff3b979897cbf75a267f64486f6627103c70c9e121ba5e81f` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/twarep/rep_K17.json` | 2680 | `22a66cfdba474297bfe01b702a0658fe78a3869323acb16164d24ec3059bbe6b` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/twarep/twa_D1s.json` | 24799 | `919df39b9ef0aec3b720a51692049263c2d5e7ad04a743bf9e0aa49300b0ee7d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/twarep/twa_S0.json` | 23680 | `72879e8f2b1c25138c1728347e2011fbc2cdae197f657d3bc4e19b14717f2e9c` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/vega_blank_r55N.json` | 4247 | `fd62e5997b0577699d1c3e1efd2b0f9dfdefe09256fb60a9fd1f305bf5a35395` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rec/visfit_vega.json` | 17413 | `44d524ea36459f9ffe74b6e49da2b9069f0644d5f1c40a0a1fa651af8886c0a0` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/repK_summary.json` | 1596 | `c6f444f4241b82a6cb1a2ef208d7475113dc2437b35e8f2bb7ec42603d5de159` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/rep_override_v49.csv` | 486 | `4b0d7e9ca3fe51ffa5b39709127edea15fa35d30b73d5c234da3fee55d8b43f8` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/tab_hypo_v48.tex` | 886 | `8cb278a13278083816b08b3952b68a592c58222c2d99ef89fef0189adef9d28d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/tab_hypo_v48_caption.tex` | 84 | `2244b604d90255be05814e07843d4599441a0a728032c8ace92fbe44eb822268` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/tab_nearline_v49_caption.tex` | 1162 | `89df5b1aff55d148f283a26aa1d1a0a2cee8d22736aca277b096b601a09f32dd` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/tab_nearline_v50.tex` | 1171 | `bdde25b0e28bd34f879d10b3080999726a37aae7181b48a4c73879cf27bf8ccc` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/tab_peaks_v51_caption.tex` | 1068 | `f9815ac0b2ad3e80660324d593e79cd5322006ced4e2c681930123899c13109e` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/tab_peaks_v54.tex` | 719 | `545c08b658153ca9759eb61df07eef3c4912a0f2ca9b6328936a34a7ae3cf16f` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/table3_v52.csv` | 422 | `2242725be0541619c7b7f7f4186b70d708b32869e990b43211e2446cbcca09a6` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/table4_r56.csv` | 745 | `d8fcec87777389035b1f93d844828b89cc618a75bdc77d9a1a289ba1dd0825e7` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/table4_r56.tex` | 640 | `272196024d37bd65ad4d23cd0413bd86ea3e7ee4b2fe1a56e69dabb7d200ba9b` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/table4_v53.csv` | 772 | `20b49573be4205a5670353e7d58c66623f58ef527edf8f3b7fa2d5cd88e6ece5` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/table7_v54.csv` | 460 | `649262a9b549238bb93d96f5caf0d2454a5452eb6924f6a3711a1615b67c9117` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/twa3a_antenna_position/macros_VA.json` | 6184 | `b656c95bbe5fb0bd8549d379db0357cd2d4b9fa8affd1b64bae7d5094d0d6090` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/twa3a_antenna_position/survey_numbers_round5811.tex` | 1153 | `b9cea0db48bf0d9f634f29667f99002fe318103b15c7cd2a80cba984efb881dd` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/twa3a_antenna_position/va_collect.json` | 7919 | `3e5616271a0afb3c44796dbfb252b84ee5a04f2302940a2f23b61a246ab46ec1` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/twa3a_antenna_position/va_summary.json` | 1040 | `44c873f3b958503a2b2f2ccd6bd9b11b881c5fb200f2d9dcf322bfeef4a596a8` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/v5_rows.json` | 18568 | `557116085f54ea46b2a76a721dd396aafbe3ca739458e838a9b2148d2f87213b` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/features_and_vetting/v5_xe19.json` | 789 | `939bb2a3b00ef919155c04de6c04cd56f50775becbe8b2c5a8581a1eaf8e9398` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/figures_data/blresp_r53.csv` | 2309 | `0c0aed2b2a8091345fd9b3a2859623878b51f2c66d4bb8c6c26a9917eb534013` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/figures_data/data/eps56.json` | 110182 | `103ebc794fe2600ef2e2b9a16e64bc8cddc5cee9dedcea0a542b9a2198a75deb` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/figures_data/data/f1_bpic.json` | 263609 | `8f9061b2b9f6b1d2f61ef120fc0541822c1c29e1e2823ca654c9efd7bca55ac2` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/figures_data/data/f2_eps_carrier.json` | 20143 | `ebafe22cd03c8436af7ea6b20c5f725152e44a405d37e4c6ad25442dcb63c07d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/figures_data/data/f2_eps_inj.json` | 76683 | `b75055d5bfab9c392a681c207cd9fde3e76ed355b128208ae457a5dead9b171a` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/figures_data/fig10_r54.json` | 3204 | `ed416d972d9557346115d1c2dcab1c370fd712185400cf733928c13938f03a2e` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/figures_data/fig10_r57.json` | 3204 | `ed416d972d9557346115d1c2dcab1c370fd712185400cf733928c13938f03a2e` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/figures_data/fig1_block_v51.tex` | 390 | `9b0f9ed7a947fb26b3314080133b32c4bfbdf42709919efcf042ff19a6595b42` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/figures_data/fig1a_thr_resp_r52.csv` | 3702 | `577c77dc81a5887ad3e9b33ab3a9e18deb34757814ce6cf34d7b8591e8c74871` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/figures_data/fig1a_thr_resp_r53.csv` | 3702 | `e9c00e0d727be4e71229c57e16609b6f4088ec4c19a0330eb90faf8928591735` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/figures_data/fig1conv_r57.json` | 2374 | `0d8c8fc10dbc51b448cd3417414b0999a5ee342fe1b1b1eff5f5901ae119c18d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/figures_data/fig1conv_r58check.json` | 2374 | `03c7d577f40c7008e13ee68dd805cbbc99de44d161e89b376363a134ce95e4fb` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/figures_data/fig1conv_rows_r57.csv` | 3358 | `2ab6be287150bcdc3c1f00953f14b44ed548adb3c3e505a7c476eaaf4a4bf7f6` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/figures_data/fig1conv_rows_r58check.csv` | 3357 | `ab210d4a310a2a43a61e9f750277c20d4c4a245d68c18f7c16f7d9e5a1c9ddd3` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/figures_data/fig9_inputs/occ_curve_L.csv` | 3914 | `3af5b1868e98a3ad135c80cc7c79337206db3751a24856d04515281d88fbffcb` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/figures_data/fig9_inputs/system_limits_L.csv` | 3580 | `86174b6481a4f262e9198febf6420186f64894ecaaa70c43315aeeb328d9c942` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/figures_data/fig_r53_report.json` | 479 | `007da64bab6e4186bd18e58bb844d6e7a1f59be291e6492665a450198551786a` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/figures_data/fig_r54_report.json` | 3834 | `b87b91949243219f7f11129e3a71b4f4e139416ae018523aad2db34c41b7279c` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/figures_data/fig_r55_report.json` | 13447 | `60fda6050241866845702a01cd333d5f1b2953d843ee14427947ea04b69c30ae` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/figures_data/fig_r56ctx_report.json` | 14320 | `68ba01b41705b852a8f7ef0ebaec0d2f1d6978b875e4ff4515cbaf745add0fa2` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/figures_data/fig_r57ctx_report.json` | 14317 | `87e165d9053197009e6f4b59410d581a0529d4353cf38b1abd2a15b27ff1b401` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/figures_data/fig_r58ctx_report.json` | 14313 | `2a71d02d22fc4f574a9a7315a3a61afa36fef5ceb2ae2cba6810bf75da186c7b` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/figures_data/macros_FIG.json` | 1089 | `9cb0bdfdfa7e13309c3145845e68dec91370904e6f3066733e6e59b0dc97832c` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/figures_data/pipeline_text_v56_info.json` | 2649 | `3e3ac775dcf41e6e3ac6650915d1ccefdf00e59ff8f89561e7c6f6f7905d2365` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/figures_data/pipeline_v58_info.json` | 2651 | `b2c0ed9d63a5da07b6ee595f477c6ec51fea8f09156b89901bb332ac3ec118c7` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/figures_data/system_limits_fig1a_r53.csv` | 7867 | `1e3c402612a4edb34ede44e9056f8126e648b21bc4475a3fabff6582e3418949` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/figures_data/tab_bright_fig_r56.csv` | 954 | `f69e99d13aaa0794682fab3ed694a13413a723af464dd6599473db4aed7df70d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/figures_data/tab_bright_fig_r57.csv` | 955 | `0cc1d66d5b6e138377099c0d5fc239fcfcfeaadcc9c4546f0f417fd50d5bacd7` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/figures_data/tab_bright_fig_r58.csv` | 955 | `0cc1d66d5b6e138377099c0d5fc239fcfcfeaadcc9c4546f0f417fd50d5bacd7` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/figures_data/tab_coarse_fig_r55.csv` | 4600 | `eabcd641fd970f7eafc453b3edf394c89c84b5e59f424e832d7f0836761626b1` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/figures_data/tab_coarse_fig_r56.csv` | 4788 | `838f962909b56c3420b67eed5fe19ed4479e132cda764bae4f451637575d2dce` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/figures_data/tab_coarse_fig_r57.csv` | 4789 | `a6ca4148eda1132ca71cd5f54fb0bb87bdf43e8026ddffd1c0dc94aab59aa787` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/figures_data/tab_coarse_fig_r58.csv` | 4788 | `313345720daf60240fe9902df919eadfbc01b506cf1ed01b53d0f7ed2d25bc09` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/figures_data/titles_override_r53.json` | 743 | `2426b53e289ffb077ad44290a7fe10293ec45cf132491b4b0731830d2237dc2b` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round4610.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round4620.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round4630.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round4640.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round4650.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round4670.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round4680.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round4720.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round4730.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round4740.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round4750.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round4770.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round4780.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round4820.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round4830.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round4840.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round4850.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round4860.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round4870.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round4920.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round4930.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round4940.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round4950.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round4960.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round4970.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round4980.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5010.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5020.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5030.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5040.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5050.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5060.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5070.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5080.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5120.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5130.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5140.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5160.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5170.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5220.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5230.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5240.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5260.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5270.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5310.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5320.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5330.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5340.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5350.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5360.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5370.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5410.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5420.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5430.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5440.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5450.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5460.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5480.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5510.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5520.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5530.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5540.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5541.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5550.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5560.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5580.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5610.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5620.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5630.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5640.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5641.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5650.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5651.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5660.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5670.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5680.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5690.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5710.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5720.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5730.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5740.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5750.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5760.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5770.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5780.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5790.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5810.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5811.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5815.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5820.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5830.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5840.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5850.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5860.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5880.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/number_macros/survey_numbers_round5890.tex` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/alloc/alloc_O.json` | 1328 | `908797f4e49b1794cfe5995d3dd92b591b8c0465212c047e65620f8b0a939e65` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/alloc/eb_membership_O.csv` | 105057 | `9928e977811fbb02d34ca85b1f9a2ba19f7a1aedce9cc9ee3745fc411fd66d37` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/alma_ack_O.tex` | 3454 | `e3346a9e68bf1a3b928cd77378ba80363776021035e72b8dc1030865089ec7f7` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/alma_ack_alternative_O.tex` | 3484 | `7a2f6dff947ad09ec4b729f653a39759a2298e77902e04ea7e5e03e4971fc3c9` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/alma_projects_O.csv` | 12108 | `6235014ac73e5450e49cd92695eb916ef75fc7dcbdf99cd2ef1f54701edb45aa` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/alma_projects_membership_O.csv` | 13652 | `5004337808b5fb4831ff24c9244e1aec97387daea259bdce1e2e2946efee993e` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/bibliography_v448.tex` | 6414 | `111288df29a2b77159fc3fb9ac168b991c68f76f019fac5551d8440523218a10` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/bibliography_v449.tex` | 7323 | `8d69468cc569f8fdbac631e82e844ef1859c99a99c2581e1be142a94097aac7d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/bw/bandwidth_O.csv` | 6312 | `a74b97adf29d03bdb9d0fd14aabf1dadd50d673d56c0520061ebe46ca9188ad9` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/bw/bandwidth_O.json` | 389 | `a966514deed22f0c766df69133941fde1be62dd3d57291d9d8080245925f1921` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/cache/alma_mous_proposal_O48.csv` | 4926 | `02fc7414798de2671ba2265dd1a429e74f77cf724da87fa84daee5a64181a580` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/cache/alma_mous_proposal_O48b.csv` | 102 | `f27ebd4a7831af3dd96a0af9b267e3ed2586b3d24087bc3da89342dbd72eefa0` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/cache/blank_eb_mous.csv` | 35465 | `9261e0553ea573f49cadc35ce0d758a535e7d1f57ce4ea1c85741aee8cc8cdfe` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/cache/gaia_hipxm_O48.csv` | 110 | `66bf8c03be88f7e34acff3d872f6241d7c58128c7ad7918b33a4d30f309a961b` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/cache/gaia_main_O48.csv` | 14282 | `e4dc6684668e8bead35e0b71bab5a7f6dabeffa5f034ecdf4e7bb088d4ebbf99` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/cache/mous_list.txt` | 2138 | `f726feb8ae6f8eb68a589817fda0fabc79b1d528318398ef3c41763d2f84e225` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/cache/nea_gaiaid_O48.csv` | 31319 | `ca815b8532ae6542b50001fb8bbfb9addabeb0860d951b4df42de0320d24dca7` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/cache/nea_hip_O48.csv` | 374 | `1ae466801c84db9c4e4649930988450855dfa1d284f2eb81f8758743528e050a` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/core/alma_ack_alternative_O.tex` | 2963 | `2ef2b7f7209a2323b9288f6f8764bef23660ea52d71302547bb2a651cc0b082b` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/core/astrometry_O.csv` | 918 | `c7b208b724b499ebd4f4c1521d610b1a8cb0ba2bca6404c5dcaca8eff13e33f9` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/core/bl_ratio_O.csv` | 2995 | `5c366e3a97a5b9cde4cdde8b8b4838c0812b7b5ae3987cc81411e11bb5ba0a31` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/core/bpic_O.csv` | 599 | `acd84ba4817fa8cf0f983a14db8e25268add91aca3db06706e27f7ae86b14e21` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/core/checks_O.txt` | 3971 | `0e03ab3a13ee297c8be7cb038682f09a52c74c16a9e782ec8a70f0a8f50f6dcd` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/core/class_q_O.csv` | 3963 | `df6c08b88f871be4bf7c67cf989a1f08ecf13e700dcd50226a0dfabc481052bf` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/core/fig2_hosts_gaia_O.csv` | 16420 | `ea32de7d00190a78b453c9a7d0bab80a3f0d18644d484b93575e1634996e0c95` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/core/forecast_offpath_O.txt` | 119 | `3ece7516494f814bd6b8b64ec3fa33376c0d789d71300b30eaabf981006c4be4` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/core/gaia_dr3_flagged_O.csv` | 1295 | `59a4e29dec85e5acb75ab13c27112ec46e45b92ceda870e178eba8fd1a9876f5` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/core/hz_planets_O.csv` | 1044 | `b2941452cbd05d63d6d9c2e4acbaade9b3b7eeedafdf3e060801bf1ef7bcc0ad` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/core/hz_systems_O.csv` | 113 | `68b50abefe3e28b264f180df5a76c9c1862751b6a175e44f78bc68912354a5ee` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/core/hz_table_O.csv` | 438 | `e9bd1c3df0aabc5f99dc321d43ed006272f4a4144d7a6ab3c51eba0c03d4dd4f` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/core/macros_O.json` | 20412 | `e254e1fc1f877cce4942b20fc140a1dca648d676f9fe843faa25e8ac41f00560` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/core/slices_O.csv` | 3663 | `a7ee9b65801a11cb240948905a9bceb64fcd6d407bc27f751a454b8cee944e95` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/core/summary_O.json` | 979 | `dd627225bb1f514b1b0d0b9985bc7e5da2efd3ce4f14f88676de4c90f05579b8` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/core_changes_O.json` | 2 | `4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/fig2_O.json` | 308 | `538e48f937919010be87bc920ac253326ab1f68aadfa20867f2299c8e52f1058` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/fig2_hosts_O.csv` | 17394 | `0e0d084d43e221abbe0ea857253519e922be0ff65cf47ee87068eaecbe353db7` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/fig2out/numbers/fig2_check_r48.tex` | 196 | `51992b0c7d733da2bc0fbd2af209e22e42cd906cf5116a7ad8559d0faff9b950` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/hz_flags_O.csv` | 413 | `159f2e046694fa494fac054a941b6e5e12951f380143683c006f96e228f8f7e4` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/macros_O.json` | 6861 | `4d3f02bb00b86a84555db4fe68ba0978b11ea9af57e9402ce420e0842abb2707` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/macros_P.json` | 4340 | `85edae939ccc0cb454338f7024092701ee57e37dd6dc0582b09166662c1e9d93` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/p_r50.json` | 2894 | `da815053525272037c2855d9b71da3be559278a0d06d72e16189cd4a50395141` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/pairs_O.csv` | 11030 | `16b6c1315dfe2d5416f3c901133a05258e0d1718346993302514049713d745de` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/slices_P.csv` | 9980 | `54154805d8a57b9aa8212aa7ce3aaffcafd43d1898ca8357ec8b168dd35107aa` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/stars_O.json` | 71250 | `413a3d17cc1d7779349e6985485f48747fa6988ebc81b9a38377a7c7a3ddd37c` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/summary_O.json` | 1256 | `8d5c226407765d88a81ad9dc2c71f181829323430bd99587d7c4de4a6243fc48` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/occurrence/zero_P.csv` | 761 | `6306e8de6dca6ad4ab042b8fb1ed2aa8d6b69862485575c77887fc2e8a40b8cc` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/orbit_configuration/macros_O.json` | 5652 | `a16fce05e0391c6ec829b9028f3d27609c6b514a4fe459425fb6f746a7cb4d38` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/orbit_configuration/orbcfg_table_O.csv` | 2164 | `0b683b5eb3e01a7615d0d41fbae01ecd6bc906a0926fe7a2008cf2bc4cc1033b` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/orbit_configuration/rec/verify_o58.json` | 13253 | `04a460d48b849489711cdc8f6be211250c259d76951ebf4b3fb78a46249f7a3e` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/orbit_configuration/survey_numbers_round5815.tex` | 5546 | `810cf22377c4f22ccb53ad88230353252d9225452c4acb8dbe629a134bc448ed` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/paper_tables/table2_corrections_uncertainties.csv` | 1188 | `027bff62ab5df334f494d2484b050d452d168ae3cb60bb8160a9e6cb27090a10` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/search_reruns/linefreq_r50.json` | 7780 | `d48033a8a7cdf318388587db48ca2cb58a873216f3e74160cd5dce082b81c5ee` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/search_reruns/linefreq_rates_r50.csv` | 275171 | `2324c1076fa44dd867e18e049970163b9bee25ad19b4e70718232630c4edbd65` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/search_reruns/macros_X.json` | 9152 | `d95fa68ed0eaba3c2170f3267b3ebc298ab90c61a944ed7063b7681428dfa73b` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/search_reruns/mf_extract.json` | 45105 | `72dddac009a592b87f88946c365e6a3bfcab91bff8cb2913b05daccfc2f197e6` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/search_reruns/missfeat_r50.csv` | 7532 | `ba5f2f7099e34d138533355e178b9c53b13c9ccc0ea3ea5e404d685b01745f2f` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/search_reruns/missfeat_r50.json` | 470 | `d84559d4771da11373db3a29308476b22518f61148c3b8058f9f14bf0627537a` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/search_reruns/otherwin_features_r50.csv` | 3248 | `a201d71ec41f91519c7c589bac7fbe6174c0721c70ec25798b248aa127cc51f6` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/search_reruns/otherwin_r50.json` | 3797 | `31ee1ec84eecf5be12f1107bf44214c9de13d706e30e6a239d5b07f8b272bab5` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/search_reruns/otherwin_windows_r50.csv` | 40300 | `30f900a958dbc904129e552435a7efbfdc6d56eb73fd18c0db3bcad07753770b` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/search_reruns/ow_extract.json` | 1519612 | `68a84da300be563965ca95df2fb561f96ce6d54104924898016b464377b25f9d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/search_reruns/sizes_w99.csv` | 2846 | `b9a47ccc0e967932573652afeb88551cd7340ccdcf3ea991c4e9f79ecc37793b` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/search_reruns/w99_windows.csv` | 12349 | `2b8d31b9bc63760129c3669ac67b3f625bc71c9aa0df1bdc647514b13ba4dc6b` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/X_handoff_coherence_ebs_L.csv` | 24 | `b978134fc6207ec2e80554b5915caa880131b26996811c98651b0d92560f50fb` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/array_L.csv` | 780 | `c27646e2f3451399f21af7414bab55e7d181b010afecdfff2b6b5f35086d34d2` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/base/coarse_only_L54.csv` | 1225 | `a97afffde742dfea90b57cc96648213af20d8ec3d1a29210359fc32de1699b3d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/base/cover_L54.json` | 3959 | `ebade28b44eead50768836e5f1bad3514fd6047e6a505fa08aac9ab09a4abc21` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/base/cover_lowres_systems_L54.csv` | 1175 | `8e35a408110ecbe744ca4424638f7641849ef27e7c5e123a3d1c230b0072fcc2` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/base/cover_systems_L54.csv` | 3844 | `a064e4b32ef3691a34d74c2e0a8c027d829e5748bf4edf2fa6c4bf3da8dc9cc6` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/base/cover_systems_raw_L54.csv` | 4638 | `bc403e8538ce770e907d65702e06e7c4b158619f17504d975bf8a9a16ccf6f4d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/base/kapcrb_L54.json` | 1471 | `1007ec7ea6feed6f51692d04e851211fbd45bfaeb71ef64647da90e3be39ab10` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/base/macros_Pl_base.json` | 10966 | `44f4cdde2eb7cd65475f9b664124e4bbc5fd17c04e01e9a42343e64e907f8019` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/base/search_check_L54.csv` | 39369 | `bb03c4f0dedc544d25719baae2af6e6a81e5b14c7806be069ba234bdabd5dec2` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/base/survey_numbers_base_Pl.tex` | 9310 | `c2a23adebaacff67c140325eaedc7c037d78dd9924d67ebc4b973cf0d3fd430d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/beam_dirty_L.csv` | 20874 | `7248cb6a2c3a9d7ced3b61dd48ec539318dd1b41ab68566909c8d22350edfc94` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/beam_natural_L.csv` | 5832 | `cb7d00bc14b1ddd0753275bc58ac5e3418359a50c469c38965e422f2b53ed7af` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/beamplanet_L.csv` | 13818 | `9d83d8ddc1eca8715d8c92e29c9a282a8974dce86fb88b1dfd2acc8efb1a36d9` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/beamplanet_jobs.csv` | 21925 | `9a0cf03eaf4cfc4c8566ac14ecf3f5656a7f3c7a0e249cf221c04edceeb74ad6` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/beamplanet_jobs_nea.csv` | 22017 | `9eb59f74e5036e39821404238f813b543a2efb6e729021c612fc14eeca4dff88` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/bench_systems_L.csv` | 727 | `dade825fe8539a05194d7e4c177dc871cc6f8758cae8d9471804cec8ee11e8ab` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/bl_threshold_L.csv` | 5281 | `6529f1c8122931be2c061fe6d9a03c3990fee086bbba76927557a35ddf12bcd0` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/bl_threshold_L.json` | 396 | `f667459aace89f0eb7cba78c7d0c4629d1f1fe76e62ca966696278d725ccae92` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/blresp_L.csv` | 2263 | `ec9acdebcf7619ed8b86c8bae7b570a93e58384c97503a2facd98482ba4cc54e` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/budget_median_L.csv` | 302 | `575f4d472a84de89b1debd0665e967a5e314c8ad9a389406c13149e10105e8d5` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/c4drop_L.csv` | 1242 | `dfe000d768da152b21d003e3685334fb716751b5f718223aaa49f755ac7a72f4` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coarse_limits_L.csv` | 6048 | `cb505d72a897ae200dbce11936af13ec8719dc5d6acb17203f7aa37a9ca06c33` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coarse_only_L53.csv` | 1225 | `a97afffde742dfea90b57cc96648213af20d8ec3d1a29210359fc32de1699b3d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh46_joblist.csv` | 14708 | `5caa3afbdf19ede046a309569069662a59e9d460385783ef19c5e3cfc74ad7ab` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh46_pairs.csv` | 14860 | `b1c19895fd8566afd1f00f309bc761c0d601abfe67c629f62389c439e3ceac42` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh46_pairs_used.csv` | 378 | `69ca7e2b8bfb426800baf7373ed172d92dad02c00f4f783b112abc1bc0db387a` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_hyd46/A002_X10b33b1_Xf94_selfcal.json` | 1665 | `22f93bc0b9c27c9267cb714511afa9af09e56c74aa7b08882c612a899be0543f` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_hyd46/A002_X12209f7_X16edb_selfcal.json` | 1651 | `d7be426d8a86ab08868334ba178358991be160d701b0f6b6e4edf1abe34f375f` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_hyd46/A002_X12277ed_X178c6_selfcal.json` | 1647 | `e0a186ab2c7d6eb4b89aadc1c4aad982ef6ccf5d8e2c4fac4f188f3edd279828` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_hyd46/A002_X122b6ff_X1041e_selfcal.json` | 1649 | `6c41979f622c24f75781b9bb3913ee7278009c8f50777ca5205742b23193002b` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_hyd46/A002_X1239f8e_Xa43b_selfcal.json` | 1637 | `c6341046d912c4dc0a5c7147d17fc112858ef3f8aa272bfd10f242c3eb5307d8` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_hyd46/A002_X1263402_X816f_selfcal.json` | 1632 | `bebd8b48cc90ca776041d9d033e36350ac36a0629151c372809d782f2e082e15` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_hyd46/A002_X1263402_X856c_selfcal.json` | 1636 | `e38d905d5ea6bac61bcc3ad87b54acf066fc5e2dcc1368fed3b535151188ae3f` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_hyd46/A002_X1264cde_X258b_selfcal.json` | 1636 | `3c5ce6e75b7812c42c6288d7d3ede1718d47d880d11c7e06bf29e82d6a845bf9` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_hyd46/A002_X1268362_X812d_selfcal.json` | 1643 | `7a5b50b714f853ce19ab860da5f8116646596dce2b631cd436508efd8934c236` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_hyd46/A002_X126c7ed_Xe9d_selfcal.json` | 1634 | `6695799a16b40b4c075d76b1489f51a7f2a054cf74a630866b0c81d68b78706d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_hyd46/A002_X126d12f_X259f_selfcal.json` | 1640 | `c20450f8fb6a99a054f26315fcefe2f94c75c7bd2e1dc1146cc28b8d1817d5f1` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_hyd46/A002_X1294347_X1af7f_selfcal.json` | 1642 | `01674f44c8fbbfbb3949106763b5cae9a064f44045d1d31afe95117bfec1c9ae` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_hyd46/A002_X1294347_X1b730_selfcal.json` | 1645 | `36eed0967f44e72e4b26d3f91cf883d1e774d1977f344cf0421d2985af1f522c` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_hyd46/A002_X1294347_X5c2e_selfcal.json` | 1639 | `4cbf9106a0b992a7061c55a24ea0b8caf3600a7a1ea6b5da8a396b61341ad94d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_hyd46/A002_X7d80c7_X15c6_selfcal.json` | 1806 | `7bd89ba975672952aeb46d77fe09bd7ae007af572d760cf50d4b9285b73c5680` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_hyd46/A002_Xb3d48f_X26f7_selfcal.json` | 1639 | `06494b1ed1753bd034fcfee24d7b566942d07004aece9f68ed8d9b9f128046d8` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_hyd46/A002_Xb77b17_X3940_selfcal.json` | 2115 | `a9b4ab6728829fee7d8a6b2504291538097c8e899e9fc269a2d1cdcc447c18bf` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_hyd46/A002_Xb825df_X2265_selfcal.json` | 2119 | `416d2d8a54ebf9e6aa8e0ec9075806c9f2fd1848fc932adddb09730212323f8c` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_hyd46/A002_Xba4d35_Xb3a3_selfcal.json` | 1634 | `03ace7767711f02d29fba3f22571eaac9beed6fd19a233584fbae5e6ecba5127` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_hyd46/A002_Xbbadbe_X3846_selfcal.json` | 1566 | `9a6b1c5085ac2138117f396b2c0692dc8a6d5a3f4013696ce1e7421aa944d2f0` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_hyd46/A002_Xc26103_X155a_selfcal.json` | 1631 | `820725e97523dc0899b6165759370e81e3665d4d02be3dc830e5d57d1f7edc7e` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_hyd46/A002_Xc6e968_X1339_selfcal.json` | 1662 | `4853cd58e00dbe42ad44dcb37c72335d80fc99a579fdd3c85bab3d0995c2c19e` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_hyd46/A002_Xcda49e_Xdebb_selfcal.json` | 1670 | `64d493206cf96a4f2fc21169361d85572ba72774d99fba6daf541c88bc76f75b` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_hyd46/A002_Xcf749a_X36e0_selfcal.json` | 1642 | `708291c0d120ce34c812efea44efd980e31e6a5af276fa1a79424b31c62a8d90` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_hyd46/A002_Xd12f5c_X5deb_selfcal.json` | 1632 | `5f3350ddac6b466e29bd335b78ff2460eb304917b0574324bfb19ab52bf4022b` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_hyd46/A002_Xd9398d_X37e8_selfcal.json` | 1641 | `3890a0f397cc4322a01beac9eab5dc2a5651082e8ab4af3652f10c868096b347` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_hyd46/A002_Xd9668b_X3a90_selfcal.json` | 3110 | `6df0efd6c7be46c718d10b73b64e88874567ccc59d7f56046fbf22f695c4aa79` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_hyd46/A002_Xd9668b_X7c83_selfcal.json` | 1636 | `88594e49563ebda41eb1262e04e283bdb257002973b306c565089b20c4d99a8a` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_hyd46/A002_Xd9d7c7_X6fd2_selfcal.json` | 1639 | `3595a1be0c1dc67181a71c1e9b65300b2e27369f19ecaf88fb73258a90e0539b` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_hyd46/A002_Xda2c82_X62d7_selfcal.json` | 1636 | `6d4d9718bba18c6957b34d8d9e91a39edc9f570d9cf52d5cab9f55d0b3ff6c17` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_hyd46/A002_Xdaef5a_X6873_selfcal.json` | 1665 | `18af8a016fb8ec05d2f406dd933ace7922979806659a71adaf3c5d4ec3978db6` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_hyd46/A002_Xdaef5a_Xdd9b_selfcal.json` | 1638 | `82d4ab8ae6dc3250f6caf80004da39737ef6079f2d9f23ffa2e2f1518edab978` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_hyd46/A002_Xdb7ab7_X5b4e_selfcal.json` | 1639 | `ddcb9893db2dad0f3c1290608da787d35f916d3c9f47292c4b7679573858ce73` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_hyd46/A002_Xdcbe57_X2dd3_selfcal.json` | 1635 | `d72145d7a0dd0492bb2598ea322ddd20effe54a098ebc2933f35af4ec6104840` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_hyd46/A002_Xe5808e_X68ec_selfcal.json` | 1650 | `f9fce77aa9d902a41b695ec18624c5fab16b0bb0d4e33bf5280a164d0790178c` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_hyd46/A002_Xfddca6_Xcf25_selfcal.json` | 1633 | `c2a9346f3eabf1376e0c8b4ac1c923ae05856593d1ce10b0b7eed536c7500824` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_hyd46/A002_Xfe62c1_X398_selfcal.json` | 1669 | `5fc50f7c1cfcef2fc9acde266ddc1d0bf6353b454ff05abf2dab0a2d0764ea83` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_key_L3.csv` | 440 | `110c887efeb35dbce35cabda8833b72c37d2c5a949e476b7e06c9ffe8b43d4a3` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_windows_r45L.csv` | 71771 | `632da64277c4689c50a7fbff61e476eba41cf12b3502740be4eca49d9a3cc950` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coh_windows_r48L.csv` | 71078 | `fef4a1611c8fd70971161169b01f3b70b76a8809ac9c5475dbf360918e356a23` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coherence_28_L.csv` | 3230 | `714e301fb52b5f6c155d3e9cdc245ae929ffda9693c6d899ad29f0a029f0aba7` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coherence_limit_windows_L.csv` | 4021 | `8ced28d0e73bbc8e06ee1f9413d82ecc84e21d2e3a493dedb30cc76553d36354` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/cover_L.json` | 1255 | `58097d49499a605dffd7e7b6a26bfcd0b13fff3090e0668ff03e6e0bd6866c1f` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/cover_L53.json` | 3959 | `ebade28b44eead50768836e5f1bad3514fd6047e6a505fa08aac9ab09a4abc21` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/cover_L54.json` | 1255 | `58097d49499a605dffd7e7b6a26bfcd0b13fff3090e0668ff03e6e0bd6866c1f` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/cover_lowres_systems_L53.csv` | 1175 | `8e35a408110ecbe744ca4424638f7641849ef27e7c5e123a3d1c230b0072fcc2` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/cover_systems_L.csv` | 4638 | `bc403e8538ce770e907d65702e06e7c4b158619f17504d975bf8a9a16ccf6f4d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/cover_systems_L53.csv` | 3844 | `a064e4b32ef3691a34d74c2e0a8c027d829e5748bf4edf2fa6c4bf3da8dc9cc6` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/cover_systems_L55.csv` | 5008 | `d1b30fe6d08e0a101b911049c1c6e5d82aad586262c4ac11861fae7f40b6cdc6` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/cover_systems_raw_L53.csv` | 4638 | `bc403e8538ce770e907d65702e06e7c4b158619f17504d975bf8a9a16ccf6f4d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/cover_systems_raw_L54.csv` | 4638 | `bc403e8538ce770e907d65702e06e7c4b158619f17504d975bf8a9a16ccf6f4d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/coverchk_windows_L55.csv` | 195149 | `26114a281824e79fd44bcddf5d3d7815e847f24e4cb99c11f59f67416f670982` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/drift1min_L56.csv` | 18118 | `aa1ab03057bb492b9860dcfdb9eb8907123c6b4f8a4d62052de191b9ce8a6132` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/drift_L.json` | 750 | `7b8f743defa95ce8d31f2c7ea5817f2eada257aa05ad275497b09e85626bb442` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/drift_bins_L.csv` | 400 | `5d8294a6ebd210a324c9b0146848cdee159b236cdd43932b84d5c0196b6958bf` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/etz_L.csv` | 525 | `25a3ed3e4dd1a0861de39057743bd3a9778e874b81baa62f0c79dfb1dbbc61a2` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/exclude_windows_L.csv` | 92 | `470d8cd16b8f827866f5d368fc5ba1f62d3ea1d212b3f54ec416f8dde0b714d2` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/f4_selection_L.csv` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/fig4_L.json` | 503 | `aeefa7f420dee0464c8f141784decf4f7a36e614c461a9839062b7f8c0a889b9` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/flux_scale_L.csv` | 1007 | `dea8763121185adb82df5fc07cc68eef5ee3688bad5faeae4272c47e824fbb3c` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/freqchk_classes_L56.csv` | 1664 | `869e86a8c240871094049c162a0275e839ff0107b5c33067fbd15579270306b6` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/freqchk_heldout_windows_L56.csv` | 8468 | `209905cb33894d57bcc161899d4fad9c1244d6142398612c1183f6b553124457` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/freqchk_rank_all83.csv` | 41112 | `b820e763854b4831cf4c6c3dea416f5fa005574d5cc155f1107fab0c54b7517e` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/freqchk_rank_fine60.csv` | 10664 | `4e6b3bd53ac8c65a5ae661e71b60550d72f9b4fcecaa3fb9205c14e02f80d1be` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/freqchk_selected_windows.csv` | 13439 | `fc11a01a89fdc2258d10200a1a57879e9d5ba9792a723b065b82dadd80373731` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/freqchk_windows_L56.csv` | 34570 | `e8ba2797e368ff0a2f43230db2b985c9b8d16f813bc76d6718af13de87e6e97a` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/hyd56/acena_res_all.json` | 12093 | `3d427aef59329dc37ca0ac0b50a5d09f39e4557a67d741ffbe006701947e7b95` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/hyd56/drift1min_r56.json` | 34402 | `adee34425430b2b3fa92b201c969327a0a74405164aee1c78f7feeadc6ba1422` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/itime_L.csv` | 6771 | `e58d1499b4b312a4b1877262025ee0e14308a7776ce11e70863c248843bd35cb` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/itime_inputs.json` | 11336 | `57383cd5f5c0d289340bee36bb2e27b2da1775bf4d29010288c2f8756a3714c0` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/kapcrb_L53.json` | 1471 | `1007ec7ea6feed6f51692d04e851211fbd45bfaeb71ef64647da90e3be39ab10` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/kcorr_L.csv` | 5164 | `8f78e492ed7e7d35faa18f228e104628b966e3f91184be9d464bfc5bdaaf5933` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/kernel_L54.json` | 2318 | `9fd06554992d9bd863dcecd9f1359d77db6fd79a5d46fff818cb8ae0b1261fe7` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/l3_gaia_L.json` | 676 | `4af6d00de12f9c4868ba5273bc8d841e571495c49aea8aecec026da7fbcc63b6` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/l54.json` | 12065 | `263aa67c9e6808fb3675379df786851b82787cc7528e9bce45259d7d1f094fb7` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/l55.json` | 20068 | `76590a9e3e233e1ff8909f56df1bf0e6259406687872b7d5b5f170d2f7dc6b4a` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/l56.json` | 21684 | `8998989cc037ec827a12de3cf182d4612a57acd7c094dbc9f6f2734951345abf` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/l57.json` | 19610 | `8a6139f03647d0ff9af633e793ee63c07b670c2b2b432df98dd03b86845cb727` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/l58.json` | 12818 | `4609eb3076276519d5690dac030a3468d54e0180690e2713fd5e178719a65ec1` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/l5k_L.csv` | 133 | `6af12c841e8e26cfdf8abb978863541aa06893ae7f649a4e1e1a643758ecda93` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/limit_ebs.txt` | 2655 | `4f719a216a5f49d39cab8ac261634bed7e60fe055623488cffd8e5958f72107d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/limit_uncertainty_L.csv` | 5385 | `4a3c67ae3cd558ee0d29bfd219521012d18ff4c2275af166ca8b8f2d0fe6ce4e` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/macros_L.json` | 13314 | `babf37101e8103aaeb89160c97414c0abf2d8c1a2f970758c4c1bbc817474478` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/macros_L_r1.json` | 5428 | `f3f8b05599921711df1f1e92590ef3839611f9379db9acbf2f23cc3a5d0e0da7` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/macros_L_r2.json` | 5959 | `93409f9af82c3503b845bd967dd67f025e6023d777b62d996740b9c5ae5f7a73` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/macros_L_tab5.json` | 1530 | `2bcba1aca178d9f0f28f7075287d87529b21c39b6e1e94cce6cf7b4255cda4ff` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/nea_pscomppars_20261223.csv` | 85681 | `999fb6f36f18113a7ac63a503c359855b0b4ed45e73bce5f738ac59677713ac7` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/nearest_L56.csv` | 1690 | `100aaefc18eee60c9968d3fc45247a6a6603ffa49c30cfe6b9b12d7f2131d354` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/notable_stars_L.csv` | 737 | `a7dd7b655c1a628c5f7a6e3aa5b46ecfe06c77edaf091c058100f3ddad3660e4` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/nullev_classes_L58.csv` | 1110 | `344ef4bc0f49e5fe1ac9021f36c9a68d580ef057544bff649a8cbf3b5d653f09` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/nullev_classes_L58_r1.csv` | 1110 | `344ef4bc0f49e5fe1ac9021f36c9a68d580ef057544bff649a8cbf3b5d653f09` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/nullev_windows_L58.csv` | 261125 | `cc4def491c21f5a17df5400ab590b1875d753b79ae70d84337ecb85a69da7f78` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/occ_L.json` | 168 | `527afe6beb47c56adc33ac6de87e6289758ee571b4329b7a8511fff1a0f2cbd8` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/occ_curve_L.csv` | 9619 | `d43c1dbd05fd10cd1b3869ba722783aa0f53e17e7f97d09ffbd26ef593e30d55` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/occ_f95_vs_nq_L.csv` | 5268 | `77a846165c86c513870b83f7e42f7c48d6a7d9665cb91c1b3eb0f855d5dcf03a` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/pbeam_L.csv` | 1049 | `5dd3f3374917e763e0aefcd40311f652fbf4e40866e58f09cd04d4f44a77bbdf` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/peakresp_systems_L.csv` | 2429 | `b4834c1a20042405b3b5642cf5bf8f1b59e3b7c822ba4aa85059d34bf657801a` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/qi_E_L.csv` | 225949 | `fb0ebbca4ccd78996b71b8d73b26742f3bc8b49b0d39065399cc18739f185965` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/qi_E_variants_L.csv` | 249195 | `0eca6b3bbf777d78987fb1467ad46103fd4079cda340253de488019952321493` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/qi_variants_L.csv` | 7321 | `a15356f5816d4e9a8b71d1b6e0ef2780241c1ab68c5843e40deb694f8afb4f4b` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/r55repro/cover_systems_L55.csv` | 5008 | `d1b30fe6d08e0a101b911049c1c6e5d82aad586262c4ac11861fae7f40b6cdc6` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/r55repro/coverchk_windows_L55.csv` | 195149 | `26114a281824e79fd44bcddf5d3d7815e847f24e4cb99c11f59f67416f670982` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/r55repro/l55.json` | 20068 | `76590a9e3e233e1ff8909f56df1bf0e6259406687872b7d5b5f170d2f7dc6b4a` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/r55repro/macros_L.json` | 7683 | `54d8d913b8d7a33f69a2a8caa7a73386f1e361e8f092edb951bad42be5add5b3` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/r56repro/drift1min_L56.csv` | 18118 | `aa1ab03057bb492b9860dcfdb9eb8907123c6b4f8a4d62052de191b9ce8a6132` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/r56repro/freqchk_classes_L56.csv` | 1664 | `869e86a8c240871094049c162a0275e839ff0107b5c33067fbd15579270306b6` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/r56repro/freqchk_heldout_windows_L56.csv` | 8468 | `209905cb33894d57bcc161899d4fad9c1244d6142398612c1183f6b553124457` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/r56repro/freqchk_rank_all83.csv` | 41112 | `b820e763854b4831cf4c6c3dea416f5fa005574d5cc155f1107fab0c54b7517e` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/r56repro/freqchk_rank_fine60.csv` | 10664 | `4e6b3bd53ac8c65a5ae661e71b60550d72f9b4fcecaa3fb9205c14e02f80d1be` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/r56repro/freqchk_selected_windows.csv` | 13439 | `fc11a01a89fdc2258d10200a1a57879e9d5ba9792a723b065b82dadd80373731` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/r56repro/freqchk_windows_L56.csv` | 34570 | `e8ba2797e368ff0a2f43230db2b985c9b8d16f813bc76d6718af13de87e6e97a` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/r56repro/hyd56/acena_res_all.json` | 12093 | `3d427aef59329dc37ca0ac0b50a5d09f39e4557a67d741ffbe006701947e7b95` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/r56repro/hyd56/drift1min_r56.json` | 34402 | `adee34425430b2b3fa92b201c969327a0a74405164aee1c78f7feeadc6ba1422` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/r56repro/macros_L_r2.json` | 5959 | `93409f9af82c3503b845bd967dd67f025e6023d777b62d996740b9c5ae5f7a73` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/r56repro/nearest_L56.csv` | 1690 | `100aaefc18eee60c9968d3fc45247a6a6603ffa49c30cfe6b9b12d7f2131d354` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/r56repro/tab5_allwin_L56.csv` | 5343 | `c6ab541f80181ef173e4f3d713f147e39d9b488b6003f986cfb9809adfaf998e` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/r56repro/tab_coarse_rows_L56.csv` | 10149 | `791f0eb48065b28e224c4b907fb79d1e797f1ed4b89419c090c17d1ea306e39f` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/repeatcomb_scan_L58.csv` | 14536 | `b6e7080d41472782bd5b8d1c1b8917794a1e7e6d37f0332034d2b8174ff44fdf` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/repeatcomb_scan_L58_r1.csv` | 14544 | `4541a1826b8e957526eb38eeb4f259b46e0996a81a4ac74d89ce7887cf4c23a9` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/repeatcomb_systems_L58.csv` | 7348 | `0771fa8b088c490cc6e0676c72c1ce854ab8c230c1e4490f110090fe89f36bdf` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/repeatcomb_systems_L58_r1.csv` | 7348 | `08abd37ac3862540ec191ca406e5a1bbbf3e139fab4edba83cd2a58f776e1422` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/scov_channels_L57.csv` | 192621 | `3cc5a4f3a6050a218fcb3694997d3a96694da3c3ca889d9511210adb4d112d5e` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/scov_noncredited_L57.csv` | 27802 | `8f6d868f5f144ccf862f262ea9c09f026701008204df26a1c35a75dc9a858eb9` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/scov_windows_L57.csv` | 398375 | `a301a18e04cb81540833d9ca8342b594161725d0ba4df1828b8797ffa1dc76a0` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/search_check_L53.csv` | 39369 | `bb03c4f0dedc544d25719baae2af6e6a81e5b14c7806be069ba234bdabd5dec2` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/sidelobe_L.csv` | 38193 | `39b2391561f42ab3f01bd77f4cb2458f87d0280a324f5165265db91298563091` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/strong_carrier_L.csv` | 5361 | `705f37b91b61153e0c241e844500681c7a5f3138d1dcb7e69bee7c025533d1ba` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/survey_numbers_round5840_r1.tex` | 3743 | `e2a10137ae5120147ad21c4c304f82ffcea08a2bf129d2b17f82d54d097106e1` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/survey_numbers_round5840_r2.tex` | 8546 | `80e89ba100a418c26514cbbcee70491c185922fe809ab6ab282986c263c31d86` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/system_limits_L.csv` | 7866 | `0f19649a71dc26fc2212950860be12e73591fb436ad8e35c7d9fe8ab3b98bb1b` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/system_q_class_L.csv` | 3302 | `98bf9f371946b654b3928cd5415072378acde8c9bd1cc6e6f05ce065f30c0808` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/t55/t55_keys.json` | 15726 | `4d7626faa29fb8d676844c34f7b161db85496a48a4c2ecdc8e4bec8bef056d2a` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/t55/t55_r57.json` | 24498 | `121f241265e9d5a9aa400455c5acd9f0749c846337b6796ff1d05778eeeb35e8` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/tab5_A_fix_L.csv` | 361 | `b235b3fe50f2f182283c22166eaafde2a9495c32020051d651143e3402cabdfb` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/tab5_allwin_L55.csv` | 6547 | `0ba2c8743c1bcfe991b0b3aa9604e62f994b1eb65ee18cac62fe289945f28aa0` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/tab5_allwin_L56.csv` | 5343 | `c6ab541f80181ef173e4f3d713f147e39d9b488b6003f986cfb9809adfaf998e` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/tab5_allwin_L57.csv` | 5294 | `9c1dc52782b7c465ee649f2e4d12cbf00b5c6b81ff03af48ca0d302369f5219c` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/tab5_allwin_L58.csv` | 5295 | `9120bee05c2c8162b29d1cb515ddd3f7b2cc60cb850af45900fde5a7423c0180` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/tab5_dK_L.csv` | 2022 | `6cfd2e61e7d4244a65ca4a5691769624e5f3494ea31458d76253b49436c4ca9b` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/tab5_total_L.csv` | 2008 | `ac17f75bf1947d320ebfb7737855816553b93e5cb2b6af59a308c5726e158419` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/tab6_fine_L58.csv` | 3090 | `563d448c1498f4a5ba323309b284cdda71417e02be53edd27ae9c1169716cd63` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/tab7_total_L.csv` | 4087 | `ce319b44af7d55bf8e14d31bd8c3dd729914a18451cfb2c48b7d43a1d6cf9412` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/tab_bright_L54.csv` | 916 | `49c9e04b7b350b6b73b18a18d4674181718b34cd915736e04ec35c8c83e23edf` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/tab_coarse_L54.csv` | 4592 | `5bad25a2cdcc33e123a31b3d06513050c11f00b635685353021361f229fffc94` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/tab_coarse_body_L.tex` | 1817 | `e6430fd57194e095da91dcf16dc6eca382202edd14f71ea4ca5f430458630ef9` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/tab_coarse_rows_L56.csv` | 10149 | `791f0eb48065b28e224c4b907fb79d1e797f1ed4b89419c090c17d1ea306e39f` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/tab_coarse_rows_L57.csv` | 7176 | `27605b53e1548592c0c45659ea5ddd6d339a290e0d516ef679f2d08d309af070` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/tab_coarse_rows_L58.csv` | 7175 | `232186fc159a6f274606a69b981959e3fa5e97bb6dede6bc38395bc7309c3faa` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/tab_notable_L.tex` | 631 | `1183acd79d0a4ab0d6384022424e9f3719a19587f9c9801f476e940790310c57` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/tab_persys_v48_a.tex` | 3792 | `8da82e97faac0ada7db25eb07c440d315bf7afb88ce1dff4f7f232bdb2d752ff` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/tab_persys_v48_b.tex` | 3628 | `be3b285e64ad113111cbb59d35d93a76b9d2e37aa4c748b36daa5e92ba7d8140` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/table1_L.json` | 883 | `ba1cddb7ec845e0621f629ffa5c23fad57cf9dbbde0f3c9d15fe4204bca11762` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/table5_notes_L.csv` | 2209 | `3a5d0d53eca85bb8d931f90b08a99627b6fde21ca4cad8258fece5fd7d607ecd` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/table6_extra_L.csv` | 9530 | `85d404887f885e8d1ceecfa573904a51356803b22464ebdd41c755b6017a1a0d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/table7_coarse_systems_L.csv` | 3540 | `0e8150b347fcf5570ef219436fea0f46279288b82435a5e92fe35aed3ba4949d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/unverified_coherence_L.csv` | 45 | `4019de7437dde24ccf9736e229d47bf670953581e97943765234f27c1688b840` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/vma_L54.csv` | 5196 | `864a43dda6b6433f5a4db4fa6ff7a07cb926e8be89488d422ac55f27f7a402e7` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/width_binned_L54.csv` | 7752 | `c2e29c778ddff8c1b6487d062747b457fcafafc350e769d6319f3e7473396d5d` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/width_windows_L54.csv` | 88317 | `1aa69d6f638bff2ef27dd09bc8cf9627549c9fe4a1be1bea0bff07acbe358c69` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `tables_v4.58/upper_limits/x46_ratio_L.csv` | 34252 | `57a73017ca2b6b9c5c4491b684e15a48ea7e90b81535770c4de367d0a3cd8202` | tables of this version (CSV/JSON; number_macros/ = the values printed in the paper) |
| `README.md` | -- | (in MANIFEST.sha256) | this file |
