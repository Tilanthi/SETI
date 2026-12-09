#!/bin/bash
# r41-K4 full-path test: read one MS at position P with the corrected extractor and run the survey search.
# usage: run_read.sh MS OUTDIR SIGN RA DEC
K=/data/work/astra-pa/SETI/r41/K4; . $K/env.sh
BIN=/data/work/astra-pa/SETI/r40/R1/bin
MS=$1; OUT=$2; SIGN=$3; RA=$4; DEC=$5
mkdir -p $OUT/products $OUT/logs
EB=A002_Xf4073d_X2e99
export SETI_MS=$MS SETI_SFX=_spw0 SETI_STAR_PARALLAX_ERR=0.001 SETI_TARGET_DIR=$OUT T7_SIGN=$SIGN SETI_PX=0 \
  SETI_STAR_NAME=K4P SETI_STAR_RA=$RA SETI_STAR_DEC=$DEC SETI_STAR_PMRA=0 SETI_STAR_PMDEC=0 SETI_STAR_PARALLAX=0.001 SETI_STAR_RV_KMS=0
cd $OUT
nice -n 10 $PY $BIN/seti_extract_t7.py $EB 3 > logs/extract.log 2>&1 && \
nice -n 10 $PY $BIN/seti_drift_search_generic.py $EB 3 > logs/search.log 2>&1
echo rc=$? > logs/DONE
rm -f products/*_waterfall.npz
