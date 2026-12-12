#!/usr/bin/env bash
# r42-S2 (WP-B2): ONE COMMAND to rerun the surplus statistics on the chain's CURRENT products -- e.g. after P1's
# WP-A3 windows are integrated and make has regenerated chance_v414.json, t1d_family_r39.json, t1_lv_r39.json,
# t1_nz_r39.json, chancegrid_r34.json and quality_r19.json.  Runs, in the chain directory:
#   1. chance_v414.py --mask pre                 (pre-inspection mask, whole beam)  -> chance_*_maskpre.json
#   2. chance_v414.py --field narrow --mask pre  (pre-inspection mask, nearest field) -> chance_*_fieldnarrow_maskpre.json
#   3. s2_r42.py                                 -> numbers/survey_numbers_round4240.tex, s2_r42.json, tables
#   4. fig_n4_r38.py                             -> figures/chance_forest_r38.pdf (reads tab_chance_full_r42.tex)
# Optional: S2_EXTRA_FIELDS=<json> (the freeze's further star-free fields, pc_test.json window format).
# Usage:  bash s2_rerun_r42.sh            (from anywhere; ~45 min, one core; logs in s2logs/)
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p s2logs
python3 chance_v414.py --mask pre                > s2logs/rerun_cv_pre.log 2>&1 &
p1=$!
python3 chance_v414.py --field narrow --mask pre > s2logs/rerun_cv_narpre.log 2>&1 &
p2=$!
wait $p1; wait $p2
grep -q "wrote chance_resample_r30_maskpre.json" s2logs/rerun_cv_pre.log
grep -q "wrote chance_resample_r30_fieldnarrow_maskpre.json" s2logs/rerun_cv_narpre.log
python3 s2_r42.py   > s2logs/rerun_s2.log 2>&1
python3 fig_n4_r38.py > s2logs/rerun_fig_n4.log 2>&1
tail -n 1 s2logs/rerun_s2.log
