#!/bin/bash
cd /data/work/astra-pa/SETI/r41/K1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
P=/data/work/astra-pa/venvs/lrd-sys/bin/python3; R=/data/work/astra-pa/SETI/r40/R2
tr '\t' '\037' < out/jobs.txt | xargs -d '\n' -P 2 -I{} nice -n 10 bash -c 'IFS=$'"'"'\037'"'"' read -r -a A <<< "$1"; '$P' '$R'/code/r2_inj.py run '$R'/out/windows_config.json "${A[@]}" >> logs/inj.log 2>&1' _ {}
echo ALLDONE >> logs/inj.log
