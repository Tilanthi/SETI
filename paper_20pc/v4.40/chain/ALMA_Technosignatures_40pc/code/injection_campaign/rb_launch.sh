#!/bin/bash
# r40-R2 coarse follow-up runner: <= 2 processes, 1 BLAS thread, nice 10 (hyd shared with R1); skips outputs made
# from the same product (stem) and seed.  Lines of rb/out/jobs.txt: CONFIG KEY N SEED OUT [options].
cd /data/work/astra-pa/SETI/r40/R2
PY=/data/work/astra-pa/venvs/lrd-sys/bin/python3
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
NP=${1:-2}; [ "$NP" -gt 2 ] && NP=2
$PY - <<'PYEOF'
import json, os
import numpy as np
cfg = {}
out = open('rb/out/jobs_todo.txt', 'w')
for line in open('rb/out/jobs.txt'):
    a = line.rstrip('\n').split('\t')
    c, key, n, seed, o = a[0], a[1], int(a[2]), int(a[3]), a[4]
    if c not in cfg:
        cfg[c] = json.load(open(c))['windows']
    if os.path.exists(o):
        try:
            m = json.loads(str(np.load(o)['meta']))
            if m.get('stem') == cfg[c][key]['stem'] and m.get('seed') == seed:
                continue
        except Exception:
            pass
    out.write(line)
PYEOF
echo "rb jobs to run: $(wc -l < rb/out/jobs_todo.txt)"
tr '\t' '\037' < rb/out/jobs_todo.txt | xargs -d '\n' -P $NP -I{} nice -n 10 bash -c 'IFS=$'"'"'\037'"'"' read -r -a A <<< "$1"; '$PY' code/r2_inj.py run "${A[@]}" >> rb/logs/inj.log 2>&1' _ {}
echo ALLDONE >> rb/logs/inj.log
