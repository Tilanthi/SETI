#!/bin/bash
# unpack and rebuild the hand-off. Transient collect inputs live in $X/xraw_tmp (regenerable from hyd; deleted at the end of the run).
set -u
X=<work>/SETI/review_r46; P=$X/code/X46/tmp; T=$X/xraw_tmp
rm -rf $P/pullx; mkdir -p $P/pullx $T/raw
cat $P/pull/xres.tgz.part* | tar xzf - -C $P/pullx || exit 1
O=$X/results/X46/r46inputs; mkdir -p $O
rm -f $T/raw/*; cp $P/pullx/results/p1_* $T/raw/
cp $P/pullx/queue.json $X/results/X46/queue_hyd.json
[ -f $P/pullx/results/f6/earlycycle_frames.csv ] && cp $P/pullx/results/f6/earlycycle_frames.csv $X/results/X46/
mkdir -p $X/results/X46/r2 && cp $P/pullx/R2/out/fit/window_limits.csv $P/pullx/R2/out/fit/validation.json $P/pullx/R2/out/jobs.txt $X/results/X46/r2/ 2>/dev/null
if ls $P/pull/xlobo.tgz.part* >/dev/null 2>&1; then
  rm -rf $T/lobo $T/lobo_flat; mkdir -p $T/lobo $T/lobo_flat
  cat $P/pull/xlobo.tgz.part* | tar xzf - -C $T/lobo || exit 1
  find $T/lobo -name "*.lobo.json" -exec cp {} $T/lobo_flat/ \;
  python3 -c "import json,glob,os; json.dump({os.path.basename(f):'X46' for f in glob.glob('$T/lobo_flat/*.lobo.json')}, open('$T/lobo_flat/manifest.json','w'), indent=1)"
  tar czf $X/results/X46/lobo_x46.tgz -C $T/lobo_flat . && echo "lobo files: $(ls $T/lobo_flat/*.lobo.json | wc -l)"
fi
source <work>/SETI/r43build/env.sh
(cd <work>/SETI/r45build/i45/chain && XB_OUT=$O XB_RAW=$T/raw python3 -B $X/code/X46/x46_build.py | tail -2)
python3 -B $X/code/X46/x46_gen.py | head -40
rm -rf $P/pullx $P/pull/*; du -sh $X/results/X46 $X/code/X46
