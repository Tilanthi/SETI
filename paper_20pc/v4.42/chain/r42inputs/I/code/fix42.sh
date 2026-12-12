#!/bin/bash
# r42-I post-record fix: fig_n6 drives (XaOutDTRep read by name) + headline drive 1 (first headline SrLrgPreExp).
# Re-runs the make tail in make order from archrefresh_r39 output onwards, then gate (no drives) + the failed drives.
. /data/paper_build/env.sh
T=${1:-/dev/shm/i42fix/work/chain}; L=/data/paper_build/r42/logs/${TAG:-I42_fix}
cd $T || exit 1
export TMPDIR=/dev/shm/i42/tmp PYTHONDONTWRITEBYTECODE=1 REFLAG_FINAL=1 FINAL=1
echo "START $(date -u +%FT%TZ) $T" > $L.status
( set -e
  export MANUSCRIPT_VIEW=legacy
  python3 r42inputs/I/code/i42_patch_misc2.py
  python3 archrefresh_r39.py > /dev/null
  python3 r42inputs/I/code/mk_slotmap.py
  unset MANUSCRIPT_VIEW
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
DRIVES=0 bash gate_v437.sh > $L.gate.log 2>&1; echo "GATE_RC=$? $(date -u +%FT%TZ)" >> $L.status
( export MANUSCRIPT_VIEW=legacy
  for d in 1 2; do python3 headline_v437.py technosignatures_40pc_v4.42.pdf --allow-unset --drive $d > /dev/null 2>&1; echo "headline_drive$d rc=$? (must be nonzero)"; done
  for d in 1 2 3 4; do python3 fig_n6_r38.py --drive $d > /dev/null 2>&1; echo "fig_n6_r38 drive $d rc=$? (must be nonzero)"; done
  python3 fig_n6_r38.py > /dev/null 2>&1; echo "fig_n6_r38 plain rc=$? (must be 0)"
) >> $L.status 2>&1
echo "END $(date -u +%FT%TZ)" >> $L.status
