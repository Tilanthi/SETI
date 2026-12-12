#!/bin/bash
# wait for lanes 1..N (pidfiles) to exit, then clear STOP and start N lanes with the current code
N=${1:-2}
cd /data/paper_build/r42/p2
for L in $(seq 1 $N); do p=$(cat logs/lane$L.pid 2>/dev/null); while [ -n "$p" ] && kill -0 $p 2>/dev/null; do sleep 20; done; done
rm -f queue/STOP
for L in $(seq 1 $N); do setsid nohup /data/paper_build/r42/venv_casa/bin/python code/bin/p2_lane.py $L >> logs/lane$L.out 2>&1 & echo $! > logs/lane$L.pid; sleep 2; done
echo restarted $(date -u)
