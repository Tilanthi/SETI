#!/bin/bash
# r42-P1 installer (run at the chain root of i42 after merging w42-p1; idempotent).  Installs WP-A3 into the chain:
#  (1) STAR SIDE: t7_dsign_r39.py reads r42inputs_P1/reext_windows_r42.csv (A3 windows read at the star supersede
#      their old rows; matched by eb + nu_lo + catalogue target_id, so two Gaia components that share a name each get
#      their own window) -> on the next make the included A3 windows become 're-extracted' in
#      catalogues/window_sign_response.csv (spec item 4).  The patch is code/P1/R2/p1_t7_patch.py (2 hunks).
#  (2) R2 RE-POINTING: the record hand-off r40inputs/R2/* (c_vis 1.010, 405 Class-A + 654 coarse windows) is replaced by
#      P1's hand-off r42inputs/P1/handoff/* (same files and formats; every at-star window, c_vis 1.026 = ruling R2,
#      the A3 windows injected with the r42 seeds).  Every reader of r40inputs/R2 (c4_r40, r2_r40, r2b_r40, k1/k3/k4,
#      persys, s1 --handoff) then uses it.  The replaced files stay in git history (record commit 281fa19).
#  (3) CONTROL SIDE: r42inputs/P1/control_rows_r42.json holds the at-star control ensembles (corrected_export rows) of the
#      A3 windows.  NOT swapped into corrected_export_v399.json by default: the chance join validates every export row
#      against per_target_results_v3.99.csv (ctrl_max_snr; gate 'no MISMATCH'), and the A3 windows' record control
#      vectors already sample the same random annulus positions with the old sign (statistically equivalent).  Set
#      P1_SWAP_CONTROL=1 only together with an updated catalogue (integrator decision).
#  (4) S3: r42inputs/P1/p1_windows.csv is in place for `bash s3_rerun.sh r42inputs/P1/p1_windows.csv`.
set -eu
cd "$(git rev-parse --show-toplevel)"
P=r42inputs/P1
mkdir -p r42inputs_P1
cp $P/reext_windows_r42.csv r42inputs_P1/reext_windows_r42.csv
if ! grep -q 'r42-P1' t7_dsign_r39.py; then
  python3 $P/code/p1_t7_patch.py t7_dsign_r39.py
fi
if [ -d $P/handoff ]; then
  for f in $P/handoff/*.csv $P/handoff/*.json; do case $f in *window_sign_response_r42.csv) ;; *) cp "$f" r40inputs/R2/;; esac; done
  mkdir -p r40inputs/R2/frozen
  [ -f $P/handoff/frozen/window_channels.csv.gz ] && cp $P/handoff/frozen/window_channels.csv.gz r40inputs/R2/frozen/
  [ -f $P/handoff/frozen/injection_records.csv.gz ] && cp $P/handoff/frozen/injection_records.csv.gz r40inputs/R2/frozen/ || true
fi
if [ "${P1_SWAP_CONTROL:-0}" = 1 ]; then
  echo 'P1_SWAP_CONTROL=1: not implemented -- needs the integrator catalogue update (see header)'; exit 1
fi
echo "install_p1: star side + R2 hand-off installed; run make (t7_dsign, r2_r40, r2b_r40, c4_r40, ... pa_r42.py)"
