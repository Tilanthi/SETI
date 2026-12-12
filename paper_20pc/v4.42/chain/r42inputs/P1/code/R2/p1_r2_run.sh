#!/bin/bash
# P1 r42: per-window injections (R2 machinery of r40, unchanged rules) on the window table that includes the WP-A3
# windows read at the star.  Run dir /data/work/astra-pa/SETI/r42/P1/R2 (a copy of r40/R2; record injections reused
# bit-for-bit where product, seed and draws are unchanged).
#   REEXT=<reext_windows_r42.csv> bash code/p1_r2_run.sh [NPROC<=4]
# Steps: (0) window table: the chain's t7_dsign_r39.py (i42) in a sandbox, patched to read r42inputs_P1/ and to match by
# target_id (code/p1_t7_patch.py); (1) product index without /r42/ products + r2_map; a3 windows -> their own P1 product
# (p1_r2_override.py map); (2) config; best window of systems with a3 windows re-ranked by trigger power BEFORE
# injection (p1_r2_override.py best); (3) jobs with the r42 seeds for a3 rows (42300000 + row fine, 42310000 + row
# coarse); (4) injections (todo skips unchanged), channels, fits, prevalence, summary, hand-off; (5) coarse windows.
set -u
cd /data/work/astra-pa/SETI/r42/P1/R2
PY=/data/work/astra-pa/venvs/lrd-sys/bin/python3
NP=${1:-2}; [ "$NP" -gt 4 ] && NP=4
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
CHAIN=${CHAIN:-/data/paper_build/r42/work/chain}
REEXT=${REEXT:?REEXT=reext_windows_r42.csv}
CLR=/data/work/astra-pa/SETI/r40/R2/climate_products      # record products pulled in r40 (read-only)
mkdir -p logs
# patched copies (fresh from the r40 originals each run): a3 seeds, c_vis at star (ruling R2), run-dir path
for f in r2_jobs.py r2b_jobs.py r2_fit.py rb_launch.sh; do cp /data/work/astra-pa/SETI/r40/R2/code/$f code/$f; done
sed -i 's#cd /data/work/astra-pa/SETI/r40/R2#cd /data/work/astra-pa/SETI/r42/P1/R2#' code/rb_launch.sh
timeout 120 rsync -a "fetchagi:$CHAIN/r42inputs/S1/cvis_s1.json" in/cvis_s1.json || exit 1
export P1_CVIS_JSON=$PWD/in/cvis_s1.json
echo "$(date -u +%FT%TZ) p1_r2_run start REEXT=$REEXT" >> logs/p1_r2.log
# ---------------------------------------------------------------- (0) window table
S=in/final42
rm -rf $S; mkdir -p $S/r39inputs_T7 $S/r40inputs_R1 $S/r42inputs_P1 $S/numbers $S/dep/catalogues $S/dep/sensitivity $S/dep/candidates
timeout 300 rsync -a "fetchagi:$CHAIN/t7_dsign_r39.py" "fetchagi:$CHAIN/unmask_r26.json" $S/ || exit 1
timeout 300 rsync -a "fetchagi:$CHAIN/r39inputs_T7/" $S/r39inputs_T7/ || exit 1
timeout 300 rsync -a "fetchagi:$CHAIN/r40inputs_R1/reext_windows_r40.csv" $S/r40inputs_R1/ || exit 1
D=$CHAIN/ALMA_Technosignatures_40pc
for t in catalogues/spectral_windows.csv sensitivity/class_A_limits.csv sensitivity/class_B_limits.csv \
         sensitivity/system_limits_at_star.csv sensitivity/system_limits.csv sensitivity/injection_trials.csv \
         sensitivity/response_injection_trials.csv candidates/crossings_by_data_set.csv; do
  timeout 300 rsync -a "fetchagi:$D/$t" "$S/dep/$t" || exit 1
done
cp "$REEXT" $S/r42inputs_P1/reext_windows_r42.csv
$PY code/p1_t7_patch.py $S/t7_dsign_r39.py || exit 1
(date -u +%FT%TZ; sha256sum "$REEXT" $S/t7_dsign_r39.py) > $S/PROVENANCE.txt
(cd $S && T7_DEP_IN=$PWD/dep $PY t7_dsign_r39.py > t7.log 2>&1) || { tail -20 $S/t7.log; exit 1; }
grep -i warning $S/t7.log | head
DEST=in/dep $PY - <<'EOF'
import pandas as pd, shutil, os
S = 'in/final42'
w = pd.read_csv(os.path.join(S, 'window_sign_response_r39.csv'))
o = pd.DataFrame(dict(star=w.star, system=w.system, eb=w.eb, nu_lo_GHz=w.nu_lo_GHz, nu_hi_GHz=w.nu_hi_GHz,
                      search_class=w.search_class, array=w.array, pb_offset_arcsec=w.pb_offset_arcsec,
                      response_at_star=w.response_at_star, response_basis=w.response_basis, window_use=w.dsign_basis,
                      included=w.included.astype(bool).astype(int), re_read=w.reext.astype(bool).astype(int),
                      noise_ratio=w.noise_ratio, eirp_p90_stored_W=w.eirp_p90_published_W, eirp_p90_W=w.eirp_p90_dsign_W))
D = 'in/dep'
for sub in ('catalogues', 'sensitivity', 'ALMA_Technosignatures_40pc/sensitivity'):
    os.makedirs(os.path.join(D, sub), exist_ok=True)
o.to_csv(os.path.join(D, 'catalogues/window_sign_response.csv'), index=False)
for t in ('catalogues/spectral_windows.csv', 'sensitivity/class_A_limits.csv', 'sensitivity/class_B_limits.csv',
          'sensitivity/system_limits_at_star.csv', 'sensitivity/injection_trials.csv', 'sensitivity/response_injection_trials.csv'):
    shutil.copy(os.path.join(S, 'dep', t), os.path.join(D, t))
shutil.copy(os.path.join(S, 'dep/sensitivity/injection_trials.csv'), os.path.join(D, 'ALMA_Technosignatures_40pc/sensitivity/injection_trials.csv'))
shutil.copy(os.path.join(S, 'unmask_r26.json'), os.path.join(D, 'unmask_r26.json'))
print(o.groupby(['search_class', 'window_use']).size().to_string())
EOF
cp $S/window_sign_response_r39.csv out/window_sign_response_r42.csv
D=in/dep
# ---------------------------------------------------------------- (1) products
python3 -c "
import csv
rows=[r for r in csv.DictReader(open('$REEXT'))]
open('out/a3_rows.txt','w').write(' '.join(r['a3_row'] for r in rows)+'\n')"
$PY code/p1_r2_seeds.py code out/a3_rows.txt || exit 1
$PY code/p1_r2_cvis.py code || exit 1
nice -n 10 python3 code/r2_index.py hyd out/idx_hyd_all.csv /data/work/astra-pa/SETI /data/work/astra-pa/archive
$PY -c "
import pandas as pd
p=pd.read_csv('out/idx_hyd_all.csv'); p=p[~p.stem.str.contains('/r42/')]; p.to_csv('out/idx_hyd.csv', index=False); print(len(p),'indexed products (r42 excluded)')"
nice -n 10 $PY code/r2_map.py $D/catalogues/window_sign_response.csv $D/catalogues/spectral_windows.csv out/window_products.csv out/idx_hyd.csv out/idx_climate.csv > logs/map.log
$PY code/p1_r2_override.py map out/window_products.csv "$REEXT" $D/catalogues/window_sign_response.csv >> logs/map.log || exit 1
# ---------------------------------------------------------------- (2) config
$PY code/r2_config.py $D out/window_products.csv in/cat_rows.csv $D/unmask_r26.json $CLR out/windows_config.json > logs/config.log || exit 1
$PY code/p1_r2_override.py best out/windows_config.json "$REEXT" >> logs/config.log || exit 1
# ---------------------------------------------------------------- (3)-(4) injections
[ "${DRY:-0}" = 1 ] && { echo 'DRY: stop before injections'; exit 0; }
mkdir -p out/inj
$PY code/r2_jobs.py out/windows_config.json $D/ALMA_Technosignatures_40pc/sensitivity/injection_trials.csv out/inj > out/jobs.txt
$PY code/r2_todo.py out/jobs.txt out/windows_config.json ${FORCE:-0} > out/jobs_todo.txt
echo "jobs: $(wc -l < out/jobs.txt), to run: $(wc -l < out/jobs_todo.txt)" | tee -a logs/p1_r2.log
tr '\t' '\037' < out/jobs_todo.txt | xargs -d '\n' -P $NP -I{} nice -n 10 bash -c 'IFS=$'"'"'\037'"'"' read -r -a A <<< "$1"; '$PY' code/r2_inj.py run out/windows_config.json "${A[@]}" >> logs/inj.log 2>&1' _ {}
nice -n 10 $PY code/r2_chan.py out/windows_config.json out/chan.json > logs/chan.log 2>&1
(cd code && NPROC=$NP nice -n 10 $PY r2_fit.py ../out/windows_config.json ../out/inj ../out/fit > ../logs/fit.log 2>&1)
(cd code && nice -n 10 $PY r2_prev.py ../out/windows_config.json ../out/fit ../out/chan.json ../out/prev decor_range.json > ../logs/prev.log 2>&1)
(cd code && nice -n 10 $PY r2_summary.py ../out/windows_config.json ../out/inj ../out/fit ../out/prev ../out/frozen ../$D/sensitivity/system_limits_at_star.csv > ../logs/summary.log 2>&1)
cp code/decor_range.json out/frozen/
mkdir -p handoff && cp out/frozen/*.json out/frozen/*.csv out/window_products.csv out/window_sign_response_r42.csv handoff/
echo "$(date -u +%FT%TZ) main part done" >> logs/p1_r2.log
# ---------------------------------------------------------------- (5) coarse windows
if [ "${COARSE:-1}" = 1 ]; then
  mkdir -p rb/out/inj rb/logs in/depb/catalogues in/depb/sensitivity
  cp $D/catalogues/window_sign_response.csv $D/catalogues/spectral_windows.csv in/depb/catalogues/
  cp $D/sensitivity/class_B_limits.csv $D/sensitivity/class_A_limits.csv $D/sensitivity/system_limits_at_star.csv \
     $D/sensitivity/response_injection_trials.csv in/depb/sensitivity/ 2>/dev/null
  cp $D/unmask_r26.json in/depb/
  cp out/idx_hyd.csv rb/out/idx_hyd.csv
  R2_CLASS=B nice -n 10 $PY code/r2_map.py in/depb/catalogues/window_sign_response.csv in/depb/catalogues/spectral_windows.csv rb/out/window_products_B.csv rb/out/idx_hyd.csv out/idx_climate.csv > rb/logs/map.log
  $PY code/p1_r2_override.py mapB rb/out/window_products_B.csv "$REEXT" in/depb/catalogues/window_sign_response.csv >> rb/logs/map.log || exit 1
  R2_CLASS=B $PY code/r2_config.py in/depb rb/out/window_products_B.csv in/cat_rows.csv in/depb/unmask_r26.json $CLR rb/out/windows_config_B.json > rb/logs/config.log || exit 1
  cp code/windows_config_t5.json rb/out/
  $PY code/r2b_jobs.py rb/out/windows_config_B.json rb/out/windows_config_t5.json in/depb/sensitivity/response_injection_trials.csv in/depb/catalogues/window_sign_response.csv rb/out/inj rb/out/windows_config_B.json rb/out/windows_config_t5.json > rb/out/jobs.txt
  bash code/rb_launch.sh $NP
  NPROC=$NP nice -n 10 $PY code/r2b_fit.py rb/out/windows_config_B.json rb/out/windows_config_t5.json rb/out/inj in/depb/sensitivity/response_injection_trials.csv out/fit/validation.json rb/out/fit > rb/logs/fit.log 2>&1
  cp rb/out/fit/coarse_*.csv rb/out/fit/coarse_summary.json rb/out/fit/validation_B_windows.csv handoff/
fi
echo "$(date -u +%FT%TZ) p1_r2_run done -> handoff/" >> logs/p1_r2.log
