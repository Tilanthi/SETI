#!/bin/bash
# size all 60 EBs, 3 at a time (network only)
cd /data/work/astra-pa/SETI/r42/P1
export HOME=/data/work/astra-pa/SETI/r42/P1/home OMP_NUM_THREADS=1
PY=/data/work/astra-pa/SETI/r39/T5/casavenv/bin/python
python3 -c "import json;[print(e['eb']) for e in json.load(open('in/eb_list.json'))]" | \
  xargs -P 3 -I{} sh -c "[ -s in/sizes/{}.json ] || nice -n 10 timeout 1800 $PY bin/p1_size.py {} >> logs/size.log 2>&1"
echo ALLDONE >> logs/size.log
