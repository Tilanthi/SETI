#!/bin/bash
# P1 r42: collect both hosts' products and build the hand-off on hyd-astra.
#   bash bin/p1_handoff_hyd.sh [R2=1]
# (1) hyd collect; (2) astra-climate collect (pulled from /data/paper_build/r42/p1x/climate_results.tgz, product paths
# rewritten to the hyd copies under P1/climate/targets); (3) p1_build.py at the root of a read-only copy of the i42 chain
# (chain42/) -> chain42/r42inputs/P1/*; (4) optionally the R2 injections (R2/code/p1_r2_run.sh).
set -u
cd /data/work/astra-pa/SETI/r42/P1
PY=/data/work/astra-pa/venvs/lrd-sys/bin/python3
$PY bin/p1_collect.py $PWD hyd results || exit 1
timeout 120 rsync -a fetchagi:/data/paper_build/r42/p1x/climate_results.tgz tmp/ || exit 1
mkdir -p results/climate && tar xzf tmp/climate_results.tgz -C results/climate
for f in results/climate/p1_*_climate.*; do sed -i 's#/dev/shm/p1_r42/targets/#/data/work/astra-pa/SETI/r42/P1/climate/targets/#g' $f; done
mkdir -p chain42/r42inputs/P1/raw
cp results/p1_*_hyd.* results/climate/p1_*_climate.* chain42/r42inputs/P1/raw/
(cd chain42 && P1_DEP=$PWD/ALMA_Technosignatures_40pc $PY /data/work/astra-pa/SETI/r42/P1/bin/p1_build.py) || exit 1
if [ "${R2:-0}" = 1 ]; then
  REEXT=$PWD/chain42/r42inputs/P1/reext_windows_r42.csv bash R2/code/p1_r2_run.sh 2
fi
