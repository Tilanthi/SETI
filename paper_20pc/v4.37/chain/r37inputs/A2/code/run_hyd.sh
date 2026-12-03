#!/bin/bash
# canonical run location: hyd-astra /data/work/astra-pa/SETI/r37/a2 (python = /data/work/astra-pa/venvs/lrd-sys/bin/python3)
# 1. win49_meta_full.json built from targets/*/products/<tag>_result.json + catalogue n_chan_avg (inline snippets, see A2_drift.md)
# 2. validation:  a2_validate.py <5 tags>   -> max |T - best_src[0]| <= 4e-7, P_trig == S_min_measured_Jy
# 3. main run (49 injected windows, 150 draws/rung, seeds 1000+i):
cat tags.txt | xargs -P 46 -L 1 bash -c 'python3 a2_dynsim.py $0 150 $1 run1/ >> run1/log_$0.txt 2>&1'
# 4. extrapolated best windows (5 windows, seeds 2000+i):
cat tags_x.txt | xargs -P 5 -L 1 bash -c 'python3 a2_dynsim.py $0 150 $1 runx/ >> runx/log_$0.txt 2>&1'
# 5. fits
python3 a2_dynfit.py run1 fit_run1.json dynsim_trials_run1.csv
python3 a2_dynfit.py runx fit_x.json
A2_DEP=dep A2_OUT=. python3 a2_gridlogit.py dynsim_trials_run1.csv.gz
