#!/bin/bash
# A5 clean environment: fresh venv (no pip cache), fresh CASA data, private HOME; nothing shared with the main run
set -e
cd /dev/shm/p2/a5
export HOME=/dev/shm/p2/a5/home TMPDIR=/dev/shm/p2/a5/tmp PIP_NO_CACHE_DIR=1
python3 -m venv venv
venv/bin/pip install -q --upgrade pip
venv/bin/pip install -q casatools==6.7.0.31 casatasks==6.7.0.31 numpy==2.2.6 scipy==1.15.3 astropy astroquery
venv/bin/python -c "import casaconfig; casaconfig.pull_data(\"/dev/shm/p2/a5/casadata\")"
venv/bin/pip freeze > pip_freeze.txt
date -u > ENV_READY
