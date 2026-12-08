#!/bin/bash
# r40-R2 FINAL RERUN, step 1 (astra-climate): build the window table from R1's FINAL re-extraction list, in a sandbox,
# with the chain's own D-SIGN generator (t7_dsign_r39.py, NO_DIVIDE), and stage every table the hyd run reads.
#   bash /data/paper_build/r40/R2/final_prep_climate.sh [GIT_REF=i40] [R1_REF=r1]
# Reads (read-only): git REF of /data/paper_build/r40/work/chain (t7_dsign_r39.py, r39inputs_T7/*,
# r40inputs_R1/reext_windows_r40.csv) and the work tree's built deposit tables.  Writes only
# /data/paper_build/r40/R2/final/ (~10 MB).  hyd pulls ALMA_Technosignatures_40pc/ + unmask_r26.json from there.
set -eu
. /data/paper_build/env.sh
REF=${1:-i40}
R1REF=${2:-r1}          # where R1's final r40inputs_R1/reext_windows_r40.csv is committed
W=/data/paper_build/r40/work/chain
F=/data/paper_build/r40/R2/final
rm -rf $F; mkdir -p $F/r39inputs_T7 $F/r40inputs_R1 $F/numbers $F/ALMA_Technosignatures_40pc/catalogues $F/ALMA_Technosignatures_40pc/sensitivity
cd $W
git show $REF:t7_dsign_r39.py > $F/t7_dsign_r39.py
for f in $(git ls-tree --name-only $REF r39inputs_T7/); do git show $REF:$f > $F/$f; done
git show $R1REF:r40inputs_R1/reext_windows_r40.csv > $F/r40inputs_R1/reext_windows_r40.csv
(echo "chain $REF $(git rev-parse $REF)"; echo "R1 $R1REF $(git rev-parse $R1REF)") > $F/REF.txt; sha256sum $F/r40inputs_R1/reext_windows_r40.csv >> $F/REF.txt
D=$W/ALMA_Technosignatures_40pc
for t in catalogues/spectral_windows.csv sensitivity/class_A_limits.csv sensitivity/class_B_limits.csv \
         sensitivity/system_limits_at_star.csv sensitivity/system_limits.csv sensitivity/injection_trials.csv \
         sensitivity/response_injection_trials.csv; do cp $D/$t $F/ALMA_Technosignatures_40pc/$t; done
cp $W/unmask_r26.json $F/unmask_r26.json
cd $F
T7_DEP_IN=$D python3 t7_dsign_r39.py > t7.log 2>&1 || { tail -20 t7.log; exit 1; }
python3 - <<'EOF'
import pandas as pd
w = pd.read_csv('window_sign_response_r39.csv')
o = pd.DataFrame(dict(star=w.star, system=w.system, eb=w.eb, nu_lo_GHz=w.nu_lo_GHz, nu_hi_GHz=w.nu_hi_GHz,
                      search_class=w.search_class, array=w.array, pb_offset_arcsec=w.pb_offset_arcsec,
                      response_at_star=w.response_at_star, response_basis=w.response_basis, window_use=w.dsign_basis,
                      included=w.included.astype(bool).astype(int), re_read=w.reext.astype(bool).astype(int),
                      noise_ratio=w.noise_ratio, eirp_p90_stored_W=w.eirp_p90_published_W, eirp_p90_W=w.eirp_p90_dsign_W))
o.to_csv('ALMA_Technosignatures_40pc/catalogues/window_sign_response.csv', index=False)
print(o.groupby(['search_class', 'window_use']).size().to_string())
EOF
cat REF.txt
echo "final_prep: OK -> $F"
