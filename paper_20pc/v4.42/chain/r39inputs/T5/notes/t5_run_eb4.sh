#!/bin/bash
# T5 r39 (v4): one EB through the survey's deposited chain: reflag_calib_one_eb -> select_finest_spw ->
# [T5 position check t5_posfit.py on the calibrated target MS: is each star at its apparent (default) or barycentric
# position in THIS block's data? -> SETI_PX per star] -> per spw, per star: seti_extract_generic -> seti_drift_search_generic
# -> reclaim (keep result.json, search.npz, srcspec.npz, msmeta.json, fieldsel.json, posfit.json).
# usage: t5_run_eb4.sh <EB> <MOUS uid> <star keys, primary first> <size_GB> [nproc]
EB=$1; MOUS=$2; STARS=$3; GB=$4; NP=${5:-8}
T=/data/work/astra-pa/SETI/r39/T5
PY=$T/casavenv/bin/python
export HOME=$T/home CASASITECONFIG=$T/home/.casa/config.py PYTHONDONTWRITEBYTECODE=1 TMPDIR=$T/tmp
export PATH=$T/shim:$PATH REFLAG_LEGACY_FLAGCMD=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=$T/tmp/mpl
mkdir -p $TMPDIR $MPLCONFIGDIR
IFS=',' read -ra SK <<< "$STARS"
P0=${SK[0]}
TDIR=$T/targets/${P0}_${EB}
mkdir -p $TDIR/{raw,work,products,logs}
L=$TDIR/logs/t5_run.log
exec >> $L 2>&1
echo "=== $(date -u +%FT%TZ) START(v4) $EB $MOUS stars=$STARS ${GB}GB np=$NP"
export SETI_ONLY_EB=$EB SETI_MAX_EBS_PER_TARGET=99 SETI_MAX_TARGET_DOWNLOAD_GB=$(python3 -c "print(max(10,$GB+5))") SETI_DOWNLOAD_SAFETY_MARGIN_GB=15
if [ ! -f $TDIR/logs/CAL_DONE ]; then
  ( cd $TDIR && nice -n 10 $PY $T/bin/reflag_calib_one_eb.py $TDIR $MOUS $NP ) > $TDIR/logs/calibrate.log 2>&1
  rc=$?; [ $rc -ne 0 ] && { echo "CALFAIL rc=$rc"; echo CALFAIL > $TDIR/logs/STATUS; rm -rf $TDIR/raw $TDIR/work; exit 2; }
  touch $TDIR/logs/CAL_DONE
fi
echo "=== $(date -u +%FT%TZ) calibrated; du $(du -sh $TDIR | cut -f1)"
if [ ! -f $TDIR/logs/SEL_DONE ]; then
  ( cd $TDIR && nice -n 10 $PY $T/bin/select_finest_spw.py $TDIR ) > $TDIR/logs/spw_select.log 2>&1 || { echo SELFAIL; echo SELFAIL > $TDIR/logs/STATUS; rm -rf $TDIR/raw $TDIR/work; exit 3; }
  touch $TDIR/logs/SEL_DONE
fi
N=$($PY -c "import json; print(len(json.load(open('$TDIR/logs/spw_list.json'))['spw_list']))")
TMS=$($PY -c "import json; d=json.load(open('$TDIR/logs/calibrate_status.json')); print(d['ebs']['$EB']['ms'])")
SMS0=$($PY -c "import json; print(json.load(open('$TDIR/logs/spw_list.json'))['spw_list'][0]['ms'])")
MJD=$($PY - <<PY
from casatools import table
tb=table(); tb.open('$SMS0'); t=tb.getcol('TIME'); tb.close(); print('%.6f' % ((t.min()+t.max())/2/86400.))
PY
)
echo "=== $(date -u +%FT%TZ) $N windows split; mjd $MJD; position check on $TMS"
nice -n 10 $PY $T/bin/t5_posfit.py $TMS $MJD $TDIR/products/${EB}_posfit.json ${SK[@]} > $TDIR/logs/posfit.log 2>&1 || echo "POSFITFAIL"
declare -A PX
for S in "${SK[@]}"; do
  PX[$S]=$($PY -c "
import json
try:
    d=json.load(open('$TDIR/products/${EB}_posfit.json'))
    print('0' if d.get('block_frame')=='barycentric' else '1')
except Exception: print('1')")
  echo "   star $S SETI_PX=${PX[$S]}"
done
for ((i=0; i<N; i++)); do
  read -r SEB SMS SID <<< "$($PY -c "
import json; e=json.load(open('$TDIR/logs/spw_list.json'))['spw_list'][$i]; print(e['eb'], e['ms'], e['spw'])")"
  $PY $T/bin/t5_msmeta.py $SMS $TDIR/products/${SEB}_spw${SID}_msmeta.json > /dev/null 2>> $TDIR/logs/msmeta.log || echo "MSMETAFAIL spw$SID"
  for ((k=${#SK[@]}-1; k>=0; k--)); do
    S=${SK[$k]}; SD=$T/targets/${S}_${EB}; [ $k -eq 0 ] && SD=$TDIR
    mkdir -p $SD/{products,logs,work}
    eval "$($PY $T/bin/t5_star.py $S $MJD 2>>$SD/logs/star_state.jsonl)"
    export SETI_TARGET_DIR=$SD SETI_MS=$SMS SETI_SFX=_spw$SID SETI_PX=${PX[$S]}
    echo "--- $(date -u +%FT%TZ) spw$SID star $S PX=$SETI_PX extract"
    ( cd $SD && nice -n 10 $PY $T/bin/seti_extract_generic_t5sign.py $SEB $NP ) > $SD/logs/extract_spw$SID.log 2>&1 || echo "EXTFAIL $S spw$SID"
    if [ "${ALSO_DEPOSIT:-0}" == "1" ]; then
      mkdir -p $SD/depsign/{products,logs}
      ( cd $SD && SETI_TARGET_DIR=$SD/depsign nice -n 10 $PY $T/bin/seti_extract_generic.py $SEB $NP ) > $SD/depsign/logs/extract_spw$SID.log 2>&1 || echo "DEPEXTFAIL $S spw$SID"
      ( cd $SD && SETI_TARGET_DIR=$SD/depsign nice -n 10 $PY $T/bin/seti_drift_search_generic.py $SEB $NP ) > $SD/depsign/logs/search_spw$SID.log 2>&1 || echo "DEPSRCHFAIL $S spw$SID"
    fi
  done
  for ((k=${#SK[@]}-1; k>=0; k--)); do
    S=${SK[$k]}; SD=$T/targets/${S}_${EB}; [ $k -eq 0 ] && SD=$TDIR
    eval "$($PY $T/bin/t5_star.py $S $MJD 2>/dev/null)"
    export SETI_TARGET_DIR=$SD SETI_MS=$SMS SETI_SFX=_spw$SID SETI_PX=${PX[$S]}
    echo "--- $(date -u +%FT%TZ) spw$SID star $S search"
    ( cd $SD && nice -n 10 $PY $T/bin/seti_drift_search_generic.py $SEB $NP ) > $SD/logs/search_spw$SID.log 2>&1 || echo "SRCHFAIL $S spw$SID"
  done
done
for S in "${SK[@]:1}"; do cp $TDIR/products/${EB}_posfit.json $T/targets/${S}_${EB}/products/ 2>/dev/null; done
echo "=== $(date -u +%FT%TZ) reclaim; du before $(du -sh $TDIR | cut -f1)"
rm -rf $TDIR/raw $TDIR/work $TDIR/products/*.ms $TDIR/products/*_waterfall.npz
for S in "${SK[@]}"; do rm -rf $T/targets/${S}_${EB}/products/*_waterfall.npz $T/targets/${S}_${EB}/depsign/products/*_waterfall.npz $T/targets/${S}_${EB}/work; done
NR=$(ls $TDIR/products/*_result.json 2>/dev/null | wc -l)
echo "DONE $NR results" > $TDIR/logs/STATUS
echo "=== $(date -u +%FT%TZ) END $EB results=$NR"
