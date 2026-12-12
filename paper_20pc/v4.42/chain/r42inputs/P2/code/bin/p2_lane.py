#!/usr/bin/env python3
"""P2 lane: take jobs from queue/ (sorted by name), run p2_eb.py, until queue empty or STOP file."""
import glob, os, subprocess, sys, time
Q = '/data/paper_build/r42/p2/queue'
lane = sys.argv[1]
os.makedirs(Q + '/running', exist_ok=True); os.makedirs(Q + '/done', exist_ok=True)
while not os.path.exists(Q + '/STOP'):
    js = sorted(glob.glob(Q + '/*.json'))
    if not js:
        break
    # disk governor: P2 total in /dev/shm/p2 must stay <= 40 GB; start a new EB only below 26 GB
    du = int(subprocess.run(['du', '-sb', '/dev/shm/p2'], capture_output=True, text=True).stdout.split()[0])
    if du > 26e9:
        time.sleep(60); continue
    j = js[0]
    dst = Q + '/running/' + os.path.basename(j)
    try:
        os.rename(j, dst)
    except OSError:
        continue
    t = time.time()
    with open('/data/paper_build/r42/p2/logs/lane%s.log' % lane, 'a') as fh:
        fh.write('%s START %s\n' % (time.strftime('%H:%M:%SZ', time.gmtime()), os.path.basename(j))); fh.flush()
        rc = subprocess.run([sys.executable, '/data/paper_build/r42/p2/code/bin/p2_eb.py', dst], stdout=fh, stderr=subprocess.STDOUT).returncode
        fh.write('%s END %s rc %s %.0fs\n' % (time.strftime('%H:%M:%SZ', time.gmtime()), os.path.basename(j), rc, time.time() - t)); fh.flush()
    os.rename(dst, Q + '/done/' + os.path.basename(j))
