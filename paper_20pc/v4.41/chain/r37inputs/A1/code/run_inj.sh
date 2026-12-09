#!/bin/bash
# hyd-astra: stationary-tone injection campaign, 31 crossings x 20 passes, 14 lanes (ran 11:53-13:15Z 2026-12-02)
cd /data/work/astra-pa/SETI/r37/a1
PY=/data/work/astra-pa/venvs/lrd-sys/bin/python3
cat inj_ids.txt | xargs -P 14 -I{} sh -c "$PY code/r37_inject_stat.py out/stat_census.json {} 20 out/inj/inj_{}.json > logs/inj_{}.log 2>&1"
echo ALLDONE > logs/inj_done.flag
