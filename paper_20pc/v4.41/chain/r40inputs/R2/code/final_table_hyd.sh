#!/bin/bash
# r40-R2 FINAL RERUN, step 0 (hyd-astra): rebuild the window table from R1's FINAL re-extraction list with the chain's
# own D-SIGN generator (t7_dsign_r39.py, NO_DIVIDE), in a sandbox on hyd, and stage the tables run_all.sh reads.
#   R1_CSV=/data/work/astra-pa/SETI/r40/R1/results/reext_windows_r40.csv bash code/final_table_hyd.sh
# Pulls read-only from astra-climate (fetchagi): the integration tree's t7_dsign_r39.py, r39inputs_T7/, unmask_r26.json
# and the built deposit tables.  Writes in/final/ (sandbox) and in/dep/ (the tables of the run).
set -eu
cd /data/work/astra-pa/SETI/r40/R2
PY=/data/work/astra-pa/venvs/lrd-sys/bin/python3
W=${CHAIN:-/data/paper_build/r40/work/chain}
R1_CSV=${R1_CSV:-/data/work/astra-pa/SETI/r40/R1/results/reext_windows_r40.csv}
S=in/final
rm -rf $S; mkdir -p $S/r39inputs_T7 $S/r40inputs_R1 $S/numbers $S/dep/catalogues $S/dep/sensitivity $S/dep/candidates
timeout 300 rsync -a "fetchagi:$W/t7_dsign_r39.py" "fetchagi:$W/unmask_r26.json" $S/
timeout 300 rsync -a "fetchagi:$W/r39inputs_T7/" $S/r39inputs_T7/
D=$W/ALMA_Technosignatures_40pc
for t in catalogues/spectral_windows.csv sensitivity/class_A_limits.csv sensitivity/class_B_limits.csv \
         sensitivity/system_limits_at_star.csv sensitivity/system_limits.csv sensitivity/injection_trials.csv \
         sensitivity/response_injection_trials.csv candidates/crossings_by_data_set.csv; do
  timeout 300 rsync -a "fetchagi:$D/$t" "$S/dep/$t"
done
cp "$R1_CSV" $S/r40inputs_R1/reext_windows_r40.csv
(date -u +%FT%TZ; sha256sum "$R1_CSV") > $S/PROVENANCE.txt
(cd $S && T7_DEP_IN=$PWD/dep $PY t7_dsign_r39.py > t7.log 2>&1) || { tail -20 $S/t7.log; exit 1; }
$PY - <<'EOF'
import pandas as pd, shutil, os
S = 'in/final'
w = pd.read_csv(os.path.join(S, 'window_sign_response_r39.csv'))
o = pd.DataFrame(dict(star=w.star, system=w.system, eb=w.eb, nu_lo_GHz=w.nu_lo_GHz, nu_hi_GHz=w.nu_hi_GHz,
                      search_class=w.search_class, array=w.array, pb_offset_arcsec=w.pb_offset_arcsec,
                      response_at_star=w.response_at_star, response_basis=w.response_basis, window_use=w.dsign_basis,
                      included=w.included.astype(bool).astype(int), re_read=w.reext.astype(bool).astype(int),
                      noise_ratio=w.noise_ratio, eirp_p90_stored_W=w.eirp_p90_published_W, eirp_p90_W=w.eirp_p90_dsign_W))
D = os.environ.get('DEST', 'in/dep')         # DEST=... for a dry test
for sub in ('catalogues', 'sensitivity', 'ALMA_Technosignatures_40pc/sensitivity'):
    os.makedirs(os.path.join(D, sub), exist_ok=True)
o.to_csv(os.path.join(D, 'catalogues/window_sign_response.csv'), index=False)
for t in ('catalogues/spectral_windows.csv', 'sensitivity/class_A_limits.csv', 'sensitivity/class_B_limits.csv',
          'sensitivity/system_limits_at_star.csv', 'sensitivity/injection_trials.csv',
          'sensitivity/response_injection_trials.csv'):
    shutil.copy(os.path.join(S, 'dep', t), os.path.join(D, t))
shutil.copy(os.path.join(S, 'dep/sensitivity/injection_trials.csv'), os.path.join(D, 'ALMA_Technosignatures_40pc/sensitivity/injection_trials.csv'))
shutil.copy(os.path.join(S, 'unmask_r26.json'), os.path.join(D, 'unmask_r26.json'))
print(o.groupby(['search_class', 'window_use']).size().to_string())
EOF
cat $S/PROVENANCE.txt
echo "final_table_hyd: OK (in/dep staged from R1's list)"
