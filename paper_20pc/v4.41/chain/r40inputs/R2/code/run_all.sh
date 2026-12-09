#!/bin/bash
# r40-R2: ONE COMMAND to (re)build the per-window injections, limits and prevalence on hyd-astra from the CURRENT
# window table and products.   Run dir /data/work/astra-pa/SETI/r40/R2.
#
#   FINAL=1 [R1_CSV=/data/work/astra-pa/SETI/r40/R1/results/reext_windows_r40.csv] bash code/run_all.sh [NPROC, default 2]
#      (THE FINAL RERUN: rebuilds the window table from R1's final list with the chain's t7_dsign_r39.py, then
#       everything below, coarse windows included; run with setsid nohup, poll logs/ and rb/logs/)
#   DEP_SRC=/data/paper_build/r40/work/chain/ALMA_Technosignatures_40pc bash code/run_all.sh [NPROC<=6]
#
# DEP_SRC (optional): the deposit directory of the integration tree AFTER R1's window-table generator has run (pulled
# read-only from astra-climate); without it the tables already in in/dep are used.  Steps: index products (hyd; the
# astra-climate index out/idx_climate.csv is re-made only if IDX_CLIMATE=1 is given and is pulled by the caller) ->
# map each Class A window to its product of record (re-extracted windows: R1 > T7 products) -> pull products that live
# on astra-climate -> config -> jobs -> injections (skips runs whose product, seed and draws are unchanged) ->
# channel tables (incremental) -> fits (+ validation vs the visibility campaign) -> prevalence (+ R3 decorrelation
# row) -> summary + frozen hand-off out/frozen (copy to chain r40inputs/R2/ and run r2_r40.py there).
# CPU: <= 6 processes, nice 10, one BLAS thread each (hyd is shared with R1's lanes).
set -u
cd /data/work/astra-pa/SETI/r40/R2
PY=/data/work/astra-pa/venvs/lrd-sys/bin/python3
NP=${1:-2}; [ "$NP" -gt 6 ] && NP=6
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
D=in/dep
if [ "${FINAL:-0}" = 1 ]; then
  [ -d in/dep_v439 ] || cp -r in/dep in/dep_v439          # keep the provisional tables
  bash code/final_table_hyd.sh || { echo 'final table failed'; exit 1; }
elif [ -n "${DEP_SRC:-}" ]; then
  for f in catalogues/window_sign_response.csv catalogues/spectral_windows.csv sensitivity/class_A_limits.csv \
           sensitivity/class_B_limits.csv sensitivity/response_injection_trials.csv \
           sensitivity/system_limits_at_star.csv sensitivity/injection_trials.csv; do
    timeout 300 rsync -a "fetchagi:${DEP_SRC}/$f" "$D/$f" || { echo "pull failed: $f"; exit 1; }
  done
  mkdir -p $D/ALMA_Technosignatures_40pc/sensitivity
  cp $D/sensitivity/injection_trials.csv $D/ALMA_Technosignatures_40pc/sensitivity/injection_trials.csv
  timeout 300 rsync -a "fetchagi:${DEP_SRC}/../unmask_r26.json" "$D/unmask_r26.json" || { echo "pull failed: unmask_r26.json"; exit 1; }
fi
nice -n 10 python3 code/r2_index.py hyd out/idx_hyd.csv /data/work/astra-pa/SETI /data/work/astra-pa/archive
nice -n 10 $PY code/r2_map.py $D/catalogues/window_sign_response.csv $D/catalogues/spectral_windows.csv out/window_products.csv out/idx_hyd.csv out/idx_climate.csv > logs/map.log
$PY -c "
import pandas as pd
o=pd.read_csv('out/window_products.csv'); u=o[(o.host=='climate')&o.stem.notna()]
open('out/climate_stems.txt','w').write(''.join(s+'\n' for s in u.stem))"
while read s; do for x in _result.json _srcspec.npz _search.npz; do
  [ -s "climate_products${s}${x}" ] || timeout 600 rsync -aR --partial "fetchagi:${s}${x}" climate_products/ ; done; done < out/climate_stems.txt
$PY code/r2_config.py $D out/window_products.csv in/cat_rows.csv $D/unmask_r26.json $PWD/climate_products out/windows_config.json > logs/config.log
mkdir -p out/inj
$PY code/r2_jobs.py out/windows_config.json $D/ALMA_Technosignatures_40pc/sensitivity/injection_trials.csv out/inj > out/jobs.txt
$PY code/r2_todo.py out/jobs.txt out/windows_config.json ${FORCE:-0} > out/jobs_todo.txt
echo "jobs: $(wc -l < out/jobs.txt), to run: $(wc -l < out/jobs_todo.txt)"
tr '\t' '\037' < out/jobs_todo.txt | xargs -d '\n' -P $NP -I{} nice -n 10 bash -c 'IFS=$'"'"'\037'"'"' read -r -a A <<< "$1"; '$PY' code/r2_inj.py run out/windows_config.json "${A[@]}" >> logs/inj.log 2>&1' _ {}
nice -n 10 $PY code/r2_chan.py out/windows_config.json out/chan.json > logs/chan.log 2>&1
(cd code && NPROC=$NP nice -n 10 $PY r2_fit.py ../out/windows_config.json ../out/inj ../out/fit > ../logs/fit.log 2>&1)
(cd code && nice -n 10 $PY r2_prev.py ../out/windows_config.json ../out/fit ../out/chan.json ../out/prev decor_range.json > ../logs/prev.log 2>&1)
(cd code && nice -n 10 $PY r2_summary.py ../out/windows_config.json ../out/inj ../out/fit ../out/prev ../out/frozen ../$D/sensitivity/system_limits_at_star.csv > ../logs/summary.log 2>&1)
cp code/decor_range.json out/frozen/
mkdir -p handoff && cp out/frozen/*.json out/frozen/*.csv out/window_products.csv handoff/
# ---- coarse windows (r40-R2 follow-up): coarse-only systems of the main sample + the r39-T5 bright stars
if [ "${COARSE:-1}" = 1 ]; then
  mkdir -p rb/out/inj rb/logs in/depb/catalogues in/depb/sensitivity
  cp $D/catalogues/window_sign_response.csv $D/catalogues/spectral_windows.csv in/depb/catalogues/
  cp $D/sensitivity/class_B_limits.csv $D/sensitivity/class_A_limits.csv $D/sensitivity/system_limits_at_star.csv \
     $D/sensitivity/response_injection_trials.csv in/depb/sensitivity/ 2>/dev/null
  cp $D/unmask_r26.json in/depb/
  cp out/idx_hyd.csv rb/out/idx_hyd.csv
  R2_CLASS=B nice -n 10 $PY code/r2_map.py in/depb/catalogues/window_sign_response.csv in/depb/catalogues/spectral_windows.csv rb/out/window_products_B.csv rb/out/idx_hyd.csv out/idx_climate.csv > rb/logs/map.log
  $PY -c "
import pandas as pd
o=pd.read_csv('rb/out/window_products_B.csv'); u=o[(o.host=='climate')&o.stem.notna()]
open('rb/out/climate_stems_B.txt','w').write(''.join(s+'\n' for s in u.stem))"
  while read s; do for x in _result.json _srcspec.npz _search.npz; do
    [ -s "climate_products${s}${x}" ] || timeout 600 rsync -aR --partial "fetchagi:${s}${x}" climate_products/ ; done; done < rb/out/climate_stems_B.txt
  R2_CLASS=B $PY code/r2_config.py in/depb rb/out/window_products_B.csv in/cat_rows.csv in/depb/unmask_r26.json $PWD/climate_products rb/out/windows_config_B.json > rb/logs/config.log
  cp code/windows_config_t5.json rb/out/
  $PY code/r2b_jobs.py rb/out/windows_config_B.json rb/out/windows_config_t5.json in/depb/sensitivity/response_injection_trials.csv in/depb/catalogues/window_sign_response.csv rb/out/inj rb/out/windows_config_B.json rb/out/windows_config_t5.json > rb/out/jobs.txt
  bash code/rb_launch.sh $NP
  NPROC=$NP nice -n 10 $PY code/r2b_fit.py rb/out/windows_config_B.json rb/out/windows_config_t5.json rb/out/inj in/depb/sensitivity/response_injection_trials.csv out/fit/validation.json rb/out/fit > rb/logs/fit.log 2>&1
  cp rb/out/fit/coarse_*.csv rb/out/fit/coarse_summary.json rb/out/fit/validation_B_windows.csv handoff/
fi
echo "done: handoff/ -> chain r40inputs/R2/ (injection_records.csv.gz stays in out/frozen for the deposit)"
