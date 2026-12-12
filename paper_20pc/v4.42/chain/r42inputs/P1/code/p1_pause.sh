#!/bin/bash
# P1 hyd lane PAUSE (archive-transfer window, Robin 10 Dec).
#   p1_pause.sh engage   : PAUSE marker; STOP (no new EB starts; remembered if we created it);
#                          SIGSTOP every running p1_run_eb process group (downloads/calibration suspended, NOT killed)
#   p1_pause.sh resume   : SIGCONT those groups; remove STOP only if engage created it; remove PAUSE
#   p1_pause.sh status
#   p1_pause.sh sched HH:MM : sleep until HH:MM UTC, engage, then poll every 60 s; while paused re-assert STOP and
#                          stop any new group; resume when the file RESUME appears (RESUME renamed RESUME.done.<ts>)
R=/data/work/astra-pa/SETI/r42/P1
LOG=$R/logs/pause.log
ts() { date -u +%FT%TZ; }
groups() { ps -eo pid,pgid,stat,args | awk -v P="$R/bin/p1_run_eb.py" 'index($0,P) && !/awk/ && $1==$2 && $3 !~ /T/ {print $1}'; }
engage() {
  [ -e $R/STOP ] || { touch $R/STOP; touch $R/.STOP_BY_PAUSE; }
  touch $R/PAUSE
  for g in $(groups); do kill -STOP -- -$g 2>/dev/null && echo "$(ts) SIGSTOP group $g" >> $LOG; done
}
resume() {
  for g in $(ps -eo pgid,args | awk -v P="$R/bin/p1_run_eb.py" 'index($0,P) && !/awk/ {print $1}' | sort -u); do
    kill -CONT -- -$g 2>/dev/null && echo "$(ts) SIGCONT group $g" >> $LOG; done
  [ -e $R/.STOP_BY_PAUSE ] && rm -f $R/STOP $R/.STOP_BY_PAUSE
  rm -f $R/PAUSE
  echo "$(ts) RESUMED" >> $LOG
}
case "$1" in
  engage) echo "$(ts) ENGAGE" >> $LOG; engage ;;
  resume) resume ;;
  status) ls -la $R/PAUSE $R/STOP $R/RESUME 2>/dev/null; ps -eo pid,pgid,stat,etime,args | awk '/P1\/bin\/(p1_run_eb|calibrate_lean|p1_extract)/ && !/awk/' | cut -c1-150; tail -5 $LOG ;;
  sched)
    echo "$(ts) SCHED for $2 UTC (pid $$)" >> $LOG
    tgt=$(date -u -d "today $2" +%s); now=$(date -u +%s)
    [ $tgt -gt $now ] && sleep $((tgt-now))
    echo "$(ts) ENGAGE (scheduled)" >> $LOG; engage
    while [ ! -e $R/RESUME ]; do sleep 60; engage >/dev/null 2>&1; done
    mv $R/RESUME $R/RESUME.done.$(date -u +%Y%m%dT%H%M%S); resume ;;
  *) echo "usage: $0 engage|resume|status|sched HH:MM" ;;
esac
