#!/bin/bash
# r42-S3 (WP-B4): rerun the candidate table on the WP-A3 (P1) products -- ONE command, from the chain root:
#     bash s3_rerun.sh r42inputs/P1/p1_windows.csv
# P1_HANDOFF format: the columns of r40inputs_R1/r1_windows.csv plus 'array' and 'p1_status' (see s3_core.p1_windows):
#   one row per WP-A3 window; 'crossings' = JSON list of EVERY group at T >= 5 at the star
#   {nu_topo_GHz, T, drift_Hz_s, attributed [full mask, as R1], optional T_rep, n_sep}.
# Step 1 (network, only for candidates not yet in the frozen query): Splatalogue query -> r42inputs/S3/lines_query_s3.json.gz
#   needs astroquery (e.g. /data/paper_build/r42/venv_casa/bin/python3 on astra-climate, or any machine with network).
# Step 2: the generator in P1 mode (record comparisons are REPORTED as 'same'/'CHANGED'; internal checks still fail).
# Writes tab_candidates_r42.tex, numbers/survey_numbers_round4250.tex, candidates_r42.csv, s3_r42.json.
set -e
P1=${1:?usage: bash s3_rerun.sh P1_HANDOFF_CSV}
PYQ=${S3_PYQ:-python3}
cd "$(dirname "$0")"
$PYQ s3_splat_query.py . r42inputs/S3 r42inputs/S3/lines_query_s3.json.gz --p1 "$P1"
python3 s3_r42.py --p1 "$P1"
