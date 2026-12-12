#!/bin/bash
# T7 r39: re-extract one main-sample EB at the TRUE star position with the sign-corrected extractor copy.
# chain = deposit: reflag_calib_one_eb -> select_finest_spw -> per spw: seti_extract_t7 (T7_SIGN=+1, Gaia DR3
# astrometry, apparent position SETI_PX=1) -> seti_drift_search_generic; plus a REPRO pass (T7_SIGN=-1 at the
# record product's own position: t1_ra/t1_dec, pm 0, SETI_PX=0) that must reproduce the stored product.
# usage: t7_run_eb.sh EB MOUS GB LABEL STARNAME RA DEC PMRA PMDEC PLX RV RECDIR [NP]
EB=$1; MOUS=$2; GB=$3; LAB=$4; SNAME=$5; RA=$6; DEC=$7; PMRA=$8; PMDEC=$9; PLX=${10}; RV=${11}; REC=${12}; NP=${13:-12}
T=/data/work/astra-pa/SETI/r39/T7; PY=/data/work/astra-pa/SETI/r39/T5/casavenv/bin/python
export HOME=$T/home CASASITECONFIG=$T/home/.casa/config.py PYTHONDONTWRITEBYTECODE=1 TMPDIR=$T/tmp
export PATH=/data/work/astra-pa/SETI/r39/T5/shim:$PATH REFLAG_LEGACY_FLAGCMD=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=$T/tmp/mpl
mkdir -p $TMPDIR $MPLCONFIGDIR
TDIR=$T/targets/${LAB}_${EB}; mkdir -p $TDIR/{raw,work,products,logs} $TDIR/repro/{products,logs}
exec >> $TDIR/logs/t7_run.log 2>&1
echo "=== $(date -u +%FT%TZ) START $EB $MOUS $LAB ${GB}GB"
export SETI_ONLY_EB=$EB SETI_MAX_EBS_PER_TARGET=99 SETI_MAX_TARGET_DOWNLOAD_GB=$(python3 -c "print(max(10,$GB+5))") SETI_DOWNLOAD_SAFETY_MARGIN_GB=5
if [ ! -f $TDIR/logs/CAL_DONE ]; then
  # record chain first (reflag_calib_one_eb); if its flag-version restore fails, the pre-reflag record chain
  # (calibrate_generic.py, which produced the stored products of blocks the reflag lane could not redo) on the same raw
  # T7: the reflag chain's Pipeline_Final restore failed on 51 Eri, eps Eri and LP 736-15 (CASA 6.7 import layout);
  # T7_CAL=generic goes straight to the record's calibrate_generic route and saves a second download
  if [ "${T7_CAL:-generic}" == "generic" ] || ! ( cd $TDIR && nice -n 10 $PY $T/bin/reflag_calib_one_eb.py $TDIR $MOUS $NP ) > $TDIR/logs/calibrate.log 2>&1; then
    echo "reflag chain failed -> calibrate_generic"; echo generic > $TDIR/logs/CAL_ROUTE; rm -rf $TDIR/work
    ( cd $TDIR && nice -n 10 $PY $T/bin/calibrate_generic.py $TDIR $MOUS $NP ) > $TDIR/logs/calibrate_generic.log 2>&1 || { echo CALFAIL; echo CALFAIL > $TDIR/logs/STATUS; rm -rf $TDIR/work; exit 2; }
  else echo reflag > $TDIR/logs/CAL_ROUTE; fi
  touch $TDIR/logs/CAL_DONE
fi
echo "=== $(date -u +%FT%TZ) calibrated du $(du -sh $TDIR | cut -f1)"
if [ ! -f $TDIR/logs/SEL_DONE ]; then
  ( cd $TDIR && nice -n 10 $PY $T/bin/select_finest_spw.py $TDIR ) > $TDIR/logs/spw_select.log 2>&1 || { echo SELFAIL; echo SELFAIL > $TDIR/logs/STATUS; exit 3; }
  touch $TDIR/logs/SEL_DONE
fi
rm -rf $TDIR/raw
# T7: the full calibrated target MS is not read after the spw split (saves ~1x raw of disk)
rm -rf $TDIR/products/*_target.ms $TDIR/products/*_target.ms.flagversions
N=$($PY -c "import json; print(len(json.load(open('$TDIR/logs/spw_list.json'))['spw_list']))")
for ((i=0; i<N; i++)); do
  read -r SEB SMS SID <<< "$($PY -c "
import json; e=json.load(open('$TDIR/logs/spw_list.json'))['spw_list'][$i]; print(e['eb'], e['ms'], e['spw'])")"
  ln -sfn $SMS $TDIR/work/${SEB}_spw${SID}_link.ms
  export SETI_MS=$TDIR/work/${SEB}_spw${SID}_link.ms SETI_SFX=_spw$SID SETI_STAR_PARALLAX_ERR=0.001
  # corrected pass: true star (Gaia DR3, apparent)
  ( export SETI_TARGET_DIR=$TDIR T7_SIGN=1 SETI_PX=1 SETI_STAR_NAME="$SNAME" SETI_STAR_RA=$RA SETI_STAR_DEC=$DEC SETI_STAR_PMRA=$PMRA SETI_STAR_PMDEC=$PMDEC SETI_STAR_PARALLAX=$PLX SETI_STAR_RV_KMS=$RV
    cd $TDIR && nice -n 10 $PY $T/bin/seti_extract_t7.py $SEB $NP > $TDIR/logs/extract_spw$SID.log 2>&1 && nice -n 10 $PY $T/bin/seti_drift_search_generic.py $SEB $NP > $TDIR/logs/search_spw$SID.log 2>&1 ) || echo "FAIL corrected spw$SID"
  # repro pass: deposit sign at the record product's own position
  RP=$REC/${SEB}_spw${SID}_srcspec.npz
  if [ -f $RP ]; then
    read -r RRA RDEC RPLX <<< "$(/data/work/astra-pa/venvs/lrd-sys/bin/python3 -c "
import numpy as np; z=np.load('$RP'); print('%.12f %.12f %.6f' % (float(z['t1_ra']), float(z['t1_dec']), float(z['parallax'])))")"
    ( export SETI_TARGET_DIR=$TDIR/repro T7_SIGN=-1 SETI_PX=0 SETI_STAR_NAME="$SNAME" SETI_STAR_RA=$RRA SETI_STAR_DEC=$RDEC SETI_STAR_PMRA=0 SETI_STAR_PMDEC=0 SETI_STAR_PARALLAX=$RPLX SETI_STAR_RV_KMS=0
      cd $TDIR && nice -n 10 $PY $T/bin/seti_extract_t7.py $SEB $NP > $TDIR/repro/logs/extract_spw$SID.log 2>&1 && nice -n 10 $PY $T/bin/seti_drift_search_generic.py $SEB $NP > $TDIR/repro/logs/search_spw$SID.log 2>&1 ) || echo "FAIL repro spw$SID"
  fi
  echo "--- $(date -u +%FT%TZ) spw$SID done"
done
echo "=== $(date -u +%FT%TZ) reclaim du $(du -sh $TDIR | cut -f1)"
rm -rf $TDIR/raw $TDIR/work $TDIR/repro/work $TDIR/products/*.ms $TDIR/products/*_waterfall.npz $TDIR/repro/products/*_waterfall.npz
echo "DONE $(ls $TDIR/products/*_result.json 2>/dev/null | wc -l)" > $TDIR/logs/STATUS
echo "=== $(date -u +%FT%TZ) END"
