#!/bin/bash
# T7: kill the queue (pid tree) if T7/targets exceeds LIMIT GB or the quota's free space drops below MINFREE GB
Q=$1; LIM=${2:-30}; MINFREE=${3:-15}; T=/data/work/astra-pa/SETI/r39/T7
kt(){ for c in $(ps -eo pid,ppid | awk -v p=$1 '$2==p{print $1}'); do kt $c; done; kill $1 2>/dev/null; }
while kill -0 $Q 2>/dev/null; do
  s=$(du -s --block-size=1G $T/targets 2>/dev/null | cut -f1)
  f=$(df --block-size=1G --output=avail /data/work | tail -1 | tr -d ' ')
  if [ "$s" -gt "$LIM" ] || [ "$f" -lt "$MINFREE" ]; then echo "$(date -u +%FT%TZ) WATCHDOG used $s GB (cap $LIM) free $f GB (min $MINFREE): killing $Q" >> $T/logs/watchdog.log; kt $Q; sleep 5; for d in $T/targets/*/work $T/targets/*/raw; do rm -rf $d; done; exit 1; fi
  sleep 15
done
