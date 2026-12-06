#!/bin/bash
# T6 r39: one EB through the survey's record chain (reflag_calib_one_eb.py [or the declared T6 legacy-lazy copy] ->
# select_finest_spw.py -> extractor -> seti_drift_search_generic.py), code copied from the deposit code/pipeline.
# Differences from the record runner: (1) the ASDM tar is STREAMED into the extraction dir (curl | tar x), never on
# disk; a 0-byte placeholder lets gentle_download() return. (2) Each window is extracted twice: with the
# sign-corrected copy seti_extract_generic_sign.py (the TRUE star position; products *_spwN_*) and with the deposited
# extractor (which reads the mirror point -l,-m; products *_spwNmir_*) -- COORD_NOTES 12:25Z. Both extractions run
# before the searches, because a search removes the split MS it consumed.
# usage: [VARIANTS="sign mir"] [REFLAG=...] [T6_LEGACY_FIELD=.. T6_LEGACY_SPW=..] run_eb_t6.sh EB "spw list|ALL" [nproc]
EB=$1; SPWS=$2; NP=${3:-8}
T6=/data/work/astra-pa/SETI/r39/T6
PYC=/data/work/astra-pa/SETI/r39/T2/casa670/bin/python   # read-only use of the casa 6.7.0 venv
export HOME=$T6/home CASASITECONFIG=$T6/home/.casa/config.py PATH=$T6/shim:$PATH PYTHONDONTWRITEBYTECODE=1 TMPDIR=$T6/work
export REFLAG_LEGACY_FLAGCMD=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
eval $($PYC - <<PY
import json; it=json.load(open('$T6/code/items.json'))['$EB']
print(f"TD={it['target_dir']} MOUS={it['mous']} GB={it['size_bytes']/1e9:.2f}")
PY
)
TDIR=$T6/targets/$TD; mkdir -p $TDIR/{work,products,logs,raw}
export SETI_ONLY_EB=$EB SETI_MAX_EBS_PER_TARGET=99 SETI_MAX_TARGET_DOWNLOAD_GB=$(python3 -c "print(max(10,$GB+5))") SETI_DOWNLOAD_SAFETY_MARGIN_GB=-200
echo "== $(date -u +%FT%TZ) prestage $EB $TD $MOUS ($GB GB)"
if [ ! -f $TDIR/logs/STAGED ] && [ ! -f $TDIR/logs/CAL_DONE ]; then
  URL=$(grep -o "https://[^\"']*uid___${EB}.asdm.sdm.tar" $T6/out/datalink.json | head -1 | sed "s#almascience.eso.org#${ALMA_MIRROR:-almascience.nao.ac.jp}#")
  FN=$(basename $URL)
  ASDMD=$TDIR/work/asdm_$EB; rm -rf $ASDMD; mkdir -p $ASDMD
  for a in 1 2 3 4; do
    curl -fL --retry 6 --retry-delay 20 --connect-timeout 20 -sS "$URL" | tar x -C $ASDMD; RC=("${PIPESTATUS[@]}"); echo "curl/tar rc ${RC[*]}"
    [ "${RC[0]}" = 0 ] && [ "${RC[1]}" = 0 ] && [ -n "$(find $ASDMD -name ASDM.xml | head -1)" ] && break
    echo "stream attempt $a failed"; rm -rf $ASDMD; mkdir -p $ASDMD; sleep 30
  done
  find $ASDMD -name ASDM.xml | grep -q . || { echo STAGEFAIL; exit 4; }
  : > $TDIR/raw/$FN
  touch $TDIR/logs/STAGED
fi
echo "== $(date -u +%FT%TZ) calibrate"
if [ ! -f $TDIR/logs/CAL_DONE ]; then
  ( cd $TDIR && $PYC $T6/code_chain/${REFLAG:-reflag_calib_one_eb.py} $TDIR $MOUS $NP ) > $TDIR/logs/calibrate.log 2>&1 || { echo CALFAIL; exit 2; }
  touch $TDIR/logs/CAL_DONE
fi
echo "== $(date -u +%FT%TZ) select_finest_spw"
if [ ! -f $TDIR/logs/SEL_DONE ]; then
  ( cd $TDIR && $PYC $T6/code_chain/select_finest_spw.py $TDIR ) > $TDIR/logs/spw_select.log 2>&1 || { echo SELFAIL; exit 3; }
  touch $TDIR/logs/SEL_DONE
fi
eval $($PYC - <<PY
import json; it=json.load(open('$T6/code/items.json'))['$EB']
for k,v in [('SETI_STAR_NAME',it['star_name']),('SETI_STAR_RA',it['ra']),('SETI_STAR_DEC',it['dec']),('SETI_STAR_PMRA',it['pmra']),('SETI_STAR_PMDEC',it['pmdec']),('SETI_STAR_PARALLAX',it['parallax']),('SETI_STAR_PARALLAX_ERR',it.get('parallax_err',0.001))]:
    print(f'export {k}="{v}"')
if it.get('rv') is not None: print(f"export SETI_STAR_RV_KMS={it['rv']}")
PY
)
export SETI_TARGET_DIR=$TDIR
if [ "$SPWS" = "ALL" ]; then SPWS=$(ls $TDIR/products/ | sed -n "s/^${EB}_spw\([0-9]*\)_search.ms$/\1/p" | sort -n | tr '\n' ' '); fi
VARIANTS=${VARIANTS:-sign mir}
echo "spws: $SPWS variants: $VARIANTS"
for s in $SPWS; do
  export SETI_MS=$TDIR/products/${EB}_spw${s}_search.ms
  echo "== $(date -u +%FT%TZ) extract+search spw$s"
  for V in $VARIANTS; do
    if [ $V = sign ]; then X=seti_extract_generic_sign.py; export SETI_SFX=_spw$s; else X=seti_extract_generic.py; export SETI_SFX=_spw${s}mir; fi
    ( cd $TDIR && $PYC $T6/code_chain/$X $EB $NP ) > $TDIR/logs/extract_spw$s$V.log 2>&1 || echo EXTFAIL $s $V
  done
  for V in $VARIANTS; do
    if [ $V = sign ]; then export SETI_SFX=_spw$s; else export SETI_SFX=_spw${s}mir; fi
    ( cd $TDIR && $PYC $T6/code_chain/seti_drift_search_generic.py $EB $NP ) > $TDIR/logs/search_spw$s$V.log 2>&1 || echo SRCHFAIL $s $V
  done
done
echo "== $(date -u +%FT%TZ) DONE"
