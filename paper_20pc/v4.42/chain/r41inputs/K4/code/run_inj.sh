#!/bin/bash
. /data/work/astra-pa/SETI/r41/K4/env.sh
cd /data/work/astra-pa/SETI/r41/K4
nice -n 10 $PY k4_inject.py ms/inj.ms 36.698648780 20.495010560 0.034375 inj_tones.json > inj.log 2>&1 &&  ./run_read.sh /data/work/astra-pa/SETI/r41/K4/ms/inj.ms /data/work/astra-pa/SETI/r41/K4/inj_P 1 36.698648780 20.495010560 &&  ./run_read.sh /data/work/astra-pa/SETI/r41/K4/ms/inj.ms /data/work/astra-pa/SETI/r41/K4/inj_Pflip -1 36.698648780 20.495010560
echo ALLDONE >> inj.log
