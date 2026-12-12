#!/bin/bash
# P1 r42: (re)run the R2 steps after the injections: channels table, fits are in out/fit; prevalence (r42 per-block max
# rule for two components of one system in one block), summary, hand-off (incl. frozen/*.gz) + the coarse files.
set -u
cd /data/work/astra-pa/SETI/r42/P1/R2
PY=/data/work/astra-pa/venvs/lrd-sys/bin/python3
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 P1_CVIS_JSON=$PWD/in/cvis_s1.json
D=in/dep
(cd code && nice -n 10 $PY r2_prev.py ../out/windows_config.json ../out/fit ../out/chan.json ../out/prev decor_range.json > ../logs/prev.log 2>&1) || { tail -5 logs/prev.log; exit 1; }
(cd code && nice -n 10 $PY r2_summary.py ../out/windows_config.json ../out/inj ../out/fit ../out/prev ../out/frozen ../$D/sensitivity/system_limits_at_star.csv > ../logs/summary.log 2>&1) || { tail -5 logs/summary.log; exit 1; }
$PY code/p1_r2_channels.py out/chan.json out/frozen/window_channels.csv.gz
cp code/decor_range.json out/frozen/
rm -rf handoff && mkdir -p handoff/frozen
cp out/frozen/*.json out/frozen/*.csv out/window_products.csv out/window_sign_response_r42.csv handoff/
cp out/frozen/window_channels.csv.gz out/frozen/injection_records.csv.gz handoff/frozen/
cp rb/out/fit/coarse_*.csv rb/out/fit/coarse_summary.json rb/out/fit/validation_B_windows.csv handoff/
echo "finish done -> handoff/"
