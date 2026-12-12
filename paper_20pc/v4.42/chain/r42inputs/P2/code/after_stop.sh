#!/bin/bash
# wait for both lanes to stop, restart ONE A1 lane, then start the eps Eri A2 campaign in place (NPAR 1)
cd /data/paper_build/r42/p2
for L in 1 2; do p=$(cat logs/lane$L.pid); while kill -0 $p 2>/dev/null; do sleep 30; done; done
rm -f queue/STOP
setsid nohup /data/paper_build/r42/venv_casa/bin/python code/bin/p2_lane.py 1 >> logs/lane1.out 2>&1 & echo $! > logs/lane1.pid
while [ -n "$(ps -eo args | grep "[a]2_run.py 3")" ]; do sleep 30; done
A2_INPLACE=1 A2_DISK_LIMIT=27e9 setsid nohup /data/paper_build/r42/venv_casa/bin/python code/bin/a2_run.py 1 "eps Eri|A002_Xe539c7_X12189|229.112260" /dev/shm/p2/eb/A002_Xe539c7_X12189/products/A002_Xe539c7_X12189_spw3_search.ms a2stars/A002_Xe539c7_X12189.json /dev/shm/p2/a2res/c1_epsEri 1 32 > logs/a2_c1.log 2>&1 &
echo $! > logs/a2_c1.pid; echo started $(date -u)
