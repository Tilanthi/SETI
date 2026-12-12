#!/bin/bash
# r42-I: OpenHub acknowledgement removed (text only) -> LaTeX + toplevel + gate (no drives) + prepush + B6
. /data/paper_build/env.sh
T=${1:-/dev/shm/i42fix/work/chain}; L=/data/paper_build/r42/logs/${TAG:-I42_fixg}
cd $T || exit 1
export TMPDIR=/dev/shm/i42/tmp PYTHONDONTWRITEBYTECODE=1 REFLAG_FINAL=1 FINAL=1
echo "START $(date -u +%FT%TZ) $T" > $L.status
( for i in 1 2 3; do pdflatex -interaction=nonstopmode technosignatures_40pc_v4.42.tex > /dev/null 2>&1 || true; done
  python3 toplevel.py --sync ) > $L.regen.log 2>&1
echo "REGEN_RC=$? $(date -u +%FT%TZ)" >> $L.status
sha256sum technosignatures_40pc_v4.42.pdf ALMA_Technosignatures_40pc.zip >> $L.status
DRIVES=0 bash gate_v437.sh > $L.gate.log 2>&1; echo "GATE_RC=$? $(date -u +%FT%TZ)" >> $L.status
python3 r42inputs/I/code/prepush_r42.py 2>&1 | tail -3 >> $L.status
python3 r42inputs/I/code/b6_audit.py 2>&1 | tail -1 >> $L.status
find . -path ./.git -prune -o -name '*_drive[0-9]*' -print0 | xargs -0 rm -f
echo "END $(date -u +%FT%TZ)" >> $L.status
