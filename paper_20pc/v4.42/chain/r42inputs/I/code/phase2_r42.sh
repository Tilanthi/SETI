#!/bin/bash
# phase2_r42.sh [FROM_STEP] -- r42-I phase 2, ONE command (astra-climate).  Stops at the first failure.
#   bash /data/paper_build/r42/tools/phase2_r42.sh            # record run on /data/paper_build/r42/work/chain, branch i42
#   CHAIN=/dev/shm/i42dry/work/chain BRANCH=i42-p2dry INPLACE=1 TAG=I42_dry bash .../phase2_r42.sh   # repeatable dry run
# Order: 1 merge w42-v03, w42-p1, w42-p2 -> 2 P1 installer (idempotent) + wiring of pa_r42/p2_r42 -> 3 make (RETIRE=0,
#   PDF=0) -> 4 s1 --handoff r40inputs/R2 --coherence r42inputs/P2/a1/p2_coherence.csv [--rescale-cvis only if RESCALE=1;
#   P1's hand-off already carries c_vis 1.026, so the default is RESCALE=0] -> 5 s2_rerun (never S2_EXTRA_FIELDS), s3_rerun
#   -> 6 FINAL slots (r42inputs/I/final_slots.json) + i42_install + W03 w03_install + integrator tables/figures
#   -> 7 record build FINAL=1 (make RETIRE=1 + gate DRIVES=1): in /dev/shm via rec42.sh, or in place with INPLACE=1.
. /data/paper_build/env.sh
C=${CHAIN:-/data/paper_build/r42/work/chain}; BR=${BRANCH:-i42}; TAG=${TAG:-I42_rec1}
LG=/data/paper_build/r42/logs/$TAG; mkdir -p $LG
FROM=${1:-0}; RESCALE=${RESCALE:-0}; COH=r42inputs/P2/a1/p2_coherence.csv
cd $C || exit 1
die() { echo "phase2_r42 [$TAG] STOP at step $1: $2 $(date -u +%FT%TZ)" | tee -a $LG/status.log; exit 1; }
ok()  { echo "phase2_r42 [$TAG] step $1 OK $(date -u +%FT%TZ)" | tee -a $LG/status.log; }
skip() { case " ${SKIP:-} " in *" $1 "*) return 0;; esac; return 1; }   # SKIP='3 4 5': the record make (step 7) reruns them
need() { for f in "$@"; do [ -s "$f" ] || die $STEP "missing $f"; done; }
[ "$(git rev-parse --abbrev-ref HEAD)" = "$BR" ] || die 0 "not on branch $BR"
export TMPDIR=${TMPDIR_P2:-/dev/shm/i42tmp_$TAG}; mkdir -p $TMPDIR

STEP=1
if [ $FROM -le 1 ] && ! skip 1; then
  git diff --quiet && git diff --cached --quiet || die 1 "uncommitted changes in the chain"
  for b in w42-v03 w42-p1 w42-p2; do
    git rev-parse --verify -q $b > /dev/null || die 1 "branch $b does not exist yet"
    if ! git merge --no-edit $b > $LG/merge_$b.log 2>&1; then
      # the only expected conflict: this script itself (w42-v03 added the W03 line to an older copy) -> keep ours
      U=$(git diff --name-only --diff-filter=U)
      [ "$U" = "r42inputs/I/code/phase2_r42.sh" ] || die 1 "merge $b failed (conflicts: $U; see $LG/merge_$b.log)"
      git checkout -q --ours r42inputs/I/code/phase2_r42.sh && git add r42inputs/I/code/phase2_r42.sh && \
        git commit -qm "Merge branch '$b' into $BR (phase2_r42.sh: ours, already carries the W03 step)" || die 1 "merge commit $b"
    fi
  done; ok 1; fi

STEP=2
if [ $FROM -le 2 ] && ! skip 2; then
  need r40inputs/R2/window_limits.csv r42inputs/P1/p1_windows.csv $COH r42inputs/P1/install_p1.sh pa_r42.py p2_r42.py
  bash r42inputs/P1/install_p1.sh > $LG/install_p1.log 2>&1 || die 2 "install_p1.sh failed"
  for g in w42_gen w42_tabs persys_r42 w42gate w42_fig_coverage w42_fig_schematic; do cp r42inputs/I/code/$g.py $g.py; done
  cp r42inputs/I/code/final_slots_r42.json r42inputs/I/final_slots.json
  { python3 r42inputs/I/code/i42_wire.py && python3 r42inputs/I/code/i42_patch_pa.py && python3 r42inputs/I/code/i42_patch_deposit.py && python3 r42inputs/I/code/i42_patch_text.py && python3 r42inputs/I/code/i42_patch_b5.py && python3 r42inputs/I/code/i42_patch_reext.py && for x in c4 s1 k1 persys r2 misc misc2 s3 yd k3 gates2 drives; do python3 r42inputs/I/code/i42_patch_$x.py || exit 1; done; } > $LG/wire.log 2>&1 || die 2 "i42_wire failed"
  echo '[]' > r42inputs/I/pending_rounds.json
  python3 p2_r42.py > $LG/p2.log 2>&1 || die 2 "p2_r42 failed"
  # the best-window bootstrap (frozen input of k3_r41) over every window of the hand-off, incl. the WP-A3 windows
  python3 c4_r40.py > $LG/c4.log 2>&1 || die 2 "c4_r40 ($LG/c4.log)"
  python3 k3_boot_r41.py 24 > $LG/k3boot.log 2>&1 || die 2 "k3_boot_r41 ($LG/k3boot.log)"
  S3_PYQ=${S3_PYQ:-/data/paper_build/r42/venv_casa/bin/python3}
  $S3_PYQ s3_splat_query.py . r42inputs/S3 r42inputs/S3/lines_query_s3.json.gz --p1 r42inputs/P1/p1_windows.csv > $LG/s3query.log 2>&1 \
    || die 2 "s3 line query ($LG/s3query.log)"
  PA_PRE=1 python3 pa_r42.py > $LG/pa.log 2>&1 || die 2 "pa_r42 failed ($LG/pa.log)"
  # the manuscript must \input rounds 4210/4220 before make (macrosource --pre): provisional install
  { FINAL=0 python3 r42inputs/I/code/mk_slotmap.py && FINAL=0 W42_PRE=1 python3 w42_gen.py && FINAL=0 python3 r42inputs/I/code/i42_install.py \
    && FINAL=0 python3 r42inputs/W03/w03_install.py; } > $LG/install2.log 2>&1 || die 2 "provisional install ($LG/install2.log)"
  git add -A && git commit -qm "r42-I phase 2 [$TAG]: P1 hand-off installed, P1/P2 generators wired"; ok 2; fi

STEP=3
if [ $FROM -le 3 ] && ! skip 3; then
  KEEPGOING=0 RETIRE=0 PDF=0 REFLAG_FINAL=1 nice -n 10 bash make_v437.sh > $LG/make3.log 2>&1 || die 3 "make failed ($LG/make3.log)"
  ok 3; fi

STEP=4
if [ $FROM -le 4 ] && ! skip 4; then
  RS=""; [ "$RESCALE" = 1 ] && RS="--rescale-cvis"
  # default inputs = r2c4/ (c4_r40.py: P1 hand-off with the early-cycle factors) + r40inputs/R2/frozen
  python3 s1_r42.py --coherence $COH $RS > $LG/s1.log 2>&1 || die 4 "s1_r42 failed ($LG/s1.log)"; ok 4; fi

STEP=5
if [ $FROM -le 5 ] && ! skip 5; then
  bash s2_rerun_r42.sh > $LG/s2.log 2>&1 || die 5 "s2_rerun_r42 failed ($LG/s2.log)"
  S3_PYQ=/data/paper_build/r42/venv_casa/bin/python3 bash s3_rerun.sh r42inputs/P1/p1_windows.csv > $LG/s3.log 2>&1 \
    || die 5 "s3_rerun failed ($LG/s3.log)"
  git add -A && git commit -qm "r42-I phase 2 [$TAG]: make + s1/s2/s3 reruns on the P1/P2 products"; ok 5; fi

STEP=6
if [ $FROM -le 6 ] && ! skip 6; then
  need r42inputs/I/final_slots.json
  export FINAL=1
  { python3 r42inputs/I/code/mk_slotmap.py && PA_PRE=1 python3 pa_r42.py && W42_PRE=1 python3 w42_gen.py && python3 r42inputs/I/code/i42_install.py \
    && python3 r42inputs/W03/w03_install.py; } > $LG/slots.log 2>&1 || die 6 "final slots ($LG/slots.log)"
  # the integrator tables and figures need the make's products: they run in the make (r42-I slot)
  git rm -q --cached numbers/survey_numbers_round4279.tex 2>/dev/null; rm -f numbers/survey_numbers_round4279.tex
  git add -A && git commit -qm "r42-I phase 2 [$TAG]: final slots (FINAL=1, no provisional macro)"; ok 6; fi

STEP=7
if [ $FROM -le 7 ] && ! skip 7; then
  export FINAL=1
  if [ "${INPLACE:-0}" = 1 ]; then
    S=$(date +%s)
    KEEPGOING=${KG:-0} STEPLOG=$LG/steps.log RETIRE=1 REFLAG_FINAL=1 nice -n 10 bash make_v437.sh > $LG/make7.log 2>&1; RC=$?
    echo "MAKE_RC=$RC wall=$(( $(date +%s)-S ))s" >> $LG/status.log
    S=$(date +%s); DRIVES=${DRIVES:-1} nice -n 10 bash gate_v437.sh > $LG/gate7.log 2>&1; G=$?
    echo "GATE_RC=$G wall=$(( $(date +%s)-S ))s" >> $LG/status.log
    md5sum technosignatures_40pc_v4.42.pdf ALMA_Technosignatures_40pc.zip >> $LG/status.log
    git add -A && git commit -qm "r42-I phase 2 [$TAG]: record build (make RC $RC, gate RC $G), build outputs"
    [ $RC = 0 ] && [ $G = 0 ] || die 7 "record build make RC $RC gate RC $G"
  else
    bash /data/paper_build/r42/tools/rec42.sh $TAG 0 1 1
    grep -q "MAKE_RC=0" /data/paper_build/r42/logs/$TAG.status || die 7 "record make failed"
    grep -q "GATE_RC=0" /data/paper_build/r42/logs/$TAG.status || die 7 "record gate failed"
    rsync -a /dev/shm/i42/work/ /data/paper_build/r42/work/ && cd $C && git add -A && \
      git commit -qm "r42-I phase 2 [$TAG]: record build (make RC 0 + gate DRIVES=1), build outputs"
  fi; ok 7; fi
echo "phase2_r42 [$TAG]: DONE"
