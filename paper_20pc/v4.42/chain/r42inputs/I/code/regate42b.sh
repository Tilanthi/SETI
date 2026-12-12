#!/bin/bash
# r42-I: gate (no drives) + every drive that failed in the I42_rec1 DRIVES=1 battery, run by the battery's own lines
. /data/paper_build/env.sh
T=${1:-/dev/shm/i42fix/work/chain}; L=/data/paper_build/r42/logs/${TAG:-I42_fixd}
cd $T || exit 1
export TMPDIR=/dev/shm/i42/tmp PYTHONDONTWRITEBYTECODE=1 REFLAG_FINAL=1 FINAL=1
echo "START $(date -u +%FT%TZ) $T" > $L.status
MANUSCRIPT_VIEW=legacy python3 s3_r42.py --p1 r42inputs/P1/p1_windows.csv > $L.s3.log 2>&1; echo "s3 plain rc=$?" >> $L.status
md5sum technosignatures_40pc_v4.42.pdf ALMA_Technosignatures_40pc.zip tab_candidates_r42.tex >> $L.status
DRIVES=0 bash gate_v437.sh > $L.gate.log 2>&1; echo "GATE_RC=$? $(date -u +%FT%TZ)" >> $L.status
# the failed drives, by their own battery lines (functions from drives_v437.sh)
{ sed -n '/^drive_fired() {/,/^}/p' drives_v437.sh
  sed -n '/^r29drive() {/,/^}/p' drives_v437.sh
  echo 'GATEFAIL=0; FAILED=""'
  grep -E '^r29drive (r3_fu_r40_4|f1_r41_1|s1_r42_6|s3_r42_[1-5]|fig_n6_r38_[1-5]|w42_fig_coverage_3) ' drives_v437.sh
  echo 'echo "targeted drives: $GATEFAIL failed:$FAILED"'
} > /dev/shm/i42/tmp/drv_targeted.sh
( export MANUSCRIPT_VIEW=legacy; bash /dev/shm/i42/tmp/drv_targeted.sh
  for d in 1 2; do python3 headline_v437.py technosignatures_40pc_v4.42.pdf --allow-unset --drive $d > /dev/null 2>&1; echo "headline_drive$d rc=$? (must be nonzero)"; done
) > $L.drives.log 2>&1
tail -3 $L.drives.log >> $L.status
find . -path ./.git -prune -o -name '*_drive[0-9]*' -print0 | xargs -0 rm -f
echo "END $(date -u +%FT%TZ)" >> $L.status
