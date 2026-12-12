#!/bin/bash
# r42-I: re-deposit in make order (zdeposit BEFORE retire_macros): restore the pre-retire macro files the record make
# deposited (record tree deposit code/revised/numbers) into numbers/, then zdeposit, pa_r42, mkzip, zverify, retire,
# toplevel, pdflatex; then gate (no drives).
. /data/paper_build/env.sh
T=${1:-/dev/shm/i42fix/work/chain}; REC=${REC:-/dev/shm/i42/work/chain}; L=/data/paper_build/r42/logs/${TAG:-I42_fixc}
cd $T || exit 1
export TMPDIR=/dev/shm/i42/tmp PYTHONDONTWRITEBYTECODE=1 REFLAG_FINAL=1 FINAL=1
echo "START $(date -u +%FT%TZ) $T" > $L.status
( set -e
  find . -path ./.git -prune -o -name '*_drive[0-9]*' -print0 | xargs -0 rm -f
  python3 r42inputs/I/code/i42_patch_drives.py
  n=0; for f in $REC/ALMA_Technosignatures_40pc/code/revised/numbers/*.tex; do b=$(basename $f); [ -f numbers/$b ] && { cp $f numbers/$b; n=$((n+1)); }; done
  echo "restored $n pre-retire macro files"
  python3 zdeposit.py > /dev/null
  python3 pa_r42.py > /dev/null
  python3 mkzip.py > /dev/null
  python3 zverify.py
  python3 retire_macros.py > /dev/null
  python3 toplevel.py --sync
  for i in 1 2 3; do pdflatex -interaction=nonstopmode technosignatures_40pc_v4.42.tex > /dev/null 2>&1 || true; done
) > $L.regen.log 2>&1
echo "REGEN_RC=$? $(date -u +%FT%TZ)" >> $L.status
md5sum technosignatures_40pc_v4.42.pdf ALMA_Technosignatures_40pc.zip >> $L.status
[ "${GATE:-1}" = 1 ] && { DRIVES=${DRIVES:-0} bash gate_v437.sh > $L.gate.log 2>&1; echo "GATE_RC=$? $(date -u +%FT%TZ)" >> $L.status; }
echo "END $(date -u +%FT%TZ)" >> $L.status
