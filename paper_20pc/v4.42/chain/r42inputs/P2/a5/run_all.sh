#!/bin/bash
# A5: the six EBs one at a time in the clean environment (env -i; fresh venv; code = CODE_COMMIT export)
cd /dev/shm/p2/a5
for eb in A002_Xba4d35_Xb3a3 A002_Xc079b5_X82f A002_X12209f7_X16edb A002_X7d80c7_X15c6 A002_Xf5d76d_Xeb8 A002_Xe539c7_X12189; do
  [ -f STOP ] && break
  [ -f out/$eb/DONE ] && continue
  while [ $(du -sb /dev/shm/p2 | cut -f1) -gt 26000000000 ]; do sleep 60; done
  env -i PATH=/usr/bin:/bin HOME=/dev/shm/p2/a5/home /dev/shm/p2/a5/venv/bin/python code/r42inputs/P2/code/bin/a5_eb.py jobs/$eb.json out/$eb > out/$eb.log 2>&1 && touch out/$eb/DONE
  rm -rf work/$eb
done
echo ALLDONE $(date -u) >> run_all.done
