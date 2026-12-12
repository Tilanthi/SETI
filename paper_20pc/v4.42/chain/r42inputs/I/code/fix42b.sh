#!/bin/bash
# r42-I: re-deposit after a deposited program changed (w42_fig_coverage FAILED-not-traceback); then gate (no drives)
. /data/paper_build/env.sh
T=${1:-/dev/shm/i42fix/work/chain}; L=/data/paper_build/r42/logs/${TAG:-I42_fixb}
cd $T || exit 1
export TMPDIR=/dev/shm/i42/tmp PYTHONDONTWRITEBYTECODE=1 REFLAG_FINAL=1 FINAL=1
echo "START $(date -u +%FT%TZ) $T" > $L.status
( set -e
  python3 r42inputs/I/code/i42_patch_drives.py
  python3 zdeposit.py > /dev/null
  python3 pa_r42.py > /dev/null
  python3 mkzip.py > /dev/null
  python3 zverify.py
  python3 toplevel.py --sync
  for i in 1 2 3; do pdflatex -interaction=nonstopmode technosignatures_40pc_v4.42.tex > /dev/null 2>&1 || true; done
) > $L.regen.log 2>&1
echo "REGEN_RC=$? $(date -u +%FT%TZ)" >> $L.status
md5sum technosignatures_40pc_v4.42.pdf ALMA_Technosignatures_40pc.zip >> $L.status
[ "${GATE:-1}" = 1 ] && { DRIVES=0 bash gate_v437.sh > $L.gate.log 2>&1; echo "GATE_RC=$? $(date -u +%FT%TZ)" >> $L.status; }
echo "END $(date -u +%FT%TZ)" >> $L.status
