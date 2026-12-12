#!/usr/bin/env python3
"""P1 r42 COPY of the R1 r40 lane manager (paths/budget via env P1_ROOT, P1_PY, P1_FREE_PATH, P1_FREE_CAP).
R1 r40 lane manager: ONE queue for all raw-data processing on hyd-astra, with a disk watchdog.

Queue: R1/queue.json  [{id, job (path to job json), cat, raw_GB, cap_GB, status, ...}] (order = priority order).
Control files in R1/: MAXLANES (int, default 2), STOP (no new starts), MINFREE (GB kept free, default 10).
Start rule: free_now - sum(over running jobs of max(0, cap - used)) - cap_new >= MINFREE.
Watchdog (every 20 s): a job whose target dir exceeds its cap, or the quota's free space below MINFREE/2, is killed
(process group) and recorded (status KILLED_DISK / KILLED_FREE); its work/raw/MS are removed, products kept.
State is in queue.json (rewritten atomically); restart-safe: a 'running' job whose pid is gone is re-queued once
(status 'requeued'), the second time it is marked FAILED_DEAD.
Every start/end is appended to /data/work/astra-pa/SETI/r40/DISK_USAGE.txt.
"""
import glob
import json
import os
import shutil
import signal
import subprocess
import time

R1 = os.environ.get('P1_ROOT', '/data/work/astra-pa/SETI/r42/P1')
Q = R1 + '/queue.json'
PY = os.environ.get('P1_PY', '/data/work/astra-pa/SETI/r39/T5/casavenv/bin/python')
DU_LOG = os.environ.get('P1_DULOG', '/data/work/astra-pa/SETI/r42/DISK_USAGE.txt')
MIRRORS = ['https://almascience.nrao.edu', 'https://almascience.nao.ac.jp']


def now():
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())


def log(msg):
    with open(R1 + '/logs/lanes.log', 'a') as fh:
        fh.write('%s %s\n' % (now(), msg))


def dulog(msg):
    with open(DU_LOG, 'a') as fh:
        fh.write('P1 %s: %s\n' % (time.strftime('%H:%MZ', time.gmtime()), msg))


def free_gb():
    # free space = the filesystem's free space, capped by this lane set's own budget (P1_FREE_CAP GB for everything
    # under targets/, e.g. 55 GB on hyd-astra, 20 GB of /dev/shm on astra-climate)
    st = os.statvfs(os.environ.get('P1_FREE_PATH', '/data/work'))
    fs = st.f_bavail * st.f_frsize / 1e9
    cap = float(os.environ.get('P1_FREE_CAP', '1e9'))
    return min(fs, cap - du_gb(R1 + '/targets'))


def du_gb(path):
    if not os.path.exists(path):
        return 0.0
    r = subprocess.run(['du', '-s', '--block-size=1M', path], capture_output=True, text=True)
    try:
        return float(r.stdout.split()[0]) / 1e3
    except Exception:  # noqa
        return 0.0


def readint(name, default):
    try:
        return float(open(R1 + '/' + name).read().split()[0])
    except Exception:  # noqa
        return default


def load():
    return json.load(open(Q))


def save(q):
    json.dump(q, open(Q + '.tmp', 'w'), indent=1)
    os.replace(Q + '.tmp', Q)


def tdir(item):
    j = json.load(open(item['job']))
    return '%s/targets/%s_%s' % (R1, j['label'], j['eb'])


def alive(pid):
    try:
        os.waitpid(pid, os.WNOHANG)       # reap our own finished children (else they linger as zombies)
    except ChildProcessError:
        pass
    except OSError:
        pass
    try:
        st = open('/proc/%d/stat' % pid).read().split(') ')[-1].split()[0]
        return st != 'Z'
    except OSError:
        return False


def kill_group(pid):
    try:
        os.killpg(pid, signal.SIGTERM)
        time.sleep(5)
        os.killpg(pid, signal.SIGKILL)
    except OSError:
        pass


def cleanup(td):
    # a dead or killed job: remove its scratch AND its calibration markers, so a re-run fetches and calibrates again
    # (the lazy MS / per-spw MSs are gone); finished windows (r1_block.json 'done') are not redone
    for p in ([td + '/work', td + '/raw'] + glob.glob(td + '/products/*.ms') + glob.glob(td + '/products/*_waterfall.npz')
              + glob.glob(td + '/logs/CAL_DONE*') + [td + '/logs/spw_list.json', td + '/logs/lazy_state.json',
                                                     td + '/logs/peak_estimate.json']):
        shutil.rmtree(p, ignore_errors=True) if os.path.isdir(p) else (os.path.exists(p) and os.remove(p))


def main():
    lane_mirror = 0
    while True:
        q = load()
        maxl = int(readint('MAXLANES', 2))
        minfree = readint('MINFREE', 10)
        running = [x for x in q if x['status'] == 'running']
        # ---------------------------------------------------- watchdog / completion
        fr = free_gb()
        for x in running:
            td = tdir(x)
            used = du_gb(td)
            x['used_GB'] = round(used, 2)
            x['peak_GB'] = round(max(x.get('peak_GB', 0), used), 2)
            if not alive(x['pid']):
                st = open(td + '/logs/STATUS').read().strip() if os.path.exists(td + '/logs/STATUS') else ''
                if st.startswith('DONE'):
                    x['status'] = 'done'
                elif st:
                    x['status'] = st.split()[0]
                else:
                    # died without a status (a relay restart kills every hyd process): re-queue and RESUME -- the
                    # fetched BDFs, lazy MS and finished windows are kept (r1_run_eb/calibrate_lean resume)
                    x['n_restarts'] = x.get('n_restarts', 0) + 1
                    x['status'] = 'requeued' if x['n_restarts'] <= 6 else 'FAILED_DEAD'
                x['end'] = now()
                x['minutes'] = round((time.time() - x['t_start']) / 60, 1)
                dulog('end %s %s [%s] status %s peak %.1f GB, %.0f min; free %.0f GB' % (
                    x['id'], x.get('eb'), x['cat'], x['status'], x['peak_GB'], x['minutes'], fr))
                log('END %s %s peak %.1f' % (x['id'], x['status'], x['peak_GB']))
            elif used > x['cap_GB'] or fr < minfree / 2:
                why = 'KILLED_DISK' if used > x['cap_GB'] else 'KILLED_FREE'
                kill_group(x['pid'])
                cleanup(td)
                x['status'] = why
                x['end'] = now()
                dulog('KILL %s %s: used %.1f GB cap %.1f, free %.1f GB -> %s (work/raw removed)' % (
                    x['id'], x.get('eb'), used, x['cap_GB'], fr, why))
                log('KILL %s %s' % (x['id'], why))
                open(td + '/logs/STATUS', 'w').write(why + '\n')
        rq = R1 + '/REQUEUE'
        if os.path.exists(rq):
            ids = set(open(rq).read().split())
            os.remove(rq)
            for x in q:
                if x['id'] in ids and x['status'] not in ('running',):
                    log('REQUEUE %s (was %s)' % (x['id'], x['status']))
                    x['status'] = 'queued'; x.pop('requeued', None)
                    cleanup(tdir(x))
                    for f in ('/logs/STATUS', '/logs/CAL_DONE'):
                        if os.path.exists(tdir(x) + f):
                            os.remove(tdir(x) + f)
                    if os.path.exists(tdir(x) + '/logs/r1_block.json'):
                        os.remove(tdir(x) + '/logs/r1_block.json')
        for x in q:
            if x['status'] == 'requeued':
                x['status'] = 'queued'
        save(q)
        # ---------------------------------------------------- starts
        running = [x for x in q if x['status'] == 'running']
        allow = set(open(R1 + '/ALLOW').read().split()) if os.path.exists(R1 + '/ALLOW') else set()
        if (not os.path.exists(R1 + '/STOP') or allow) and len(running) < maxl:
            def resv(x):
                # a running lean job's reservation = its own estimate of peak disk (+4 GB) once its plan is known
                pe = tdir(x) + '/logs/peak_estimate.json'
                c = x['cap_GB']
                if os.path.exists(pe):
                    try:
                        c = min(c, json.load(open(pe))['peak_GB'] + 4.0)
                    except Exception:  # noqa
                        pass
                return max(0.0, c - x.get('used_GB', 0))
            reserve = sum(resv(x) for x in running)
            head = None
            for x in q:
                if x['status'] != 'queued':
                    continue
                if os.path.exists(R1 + '/STOP') and x['id'] not in allow:
                    continue
                need = x['cap_GB'] if x.get('legacy') else min(x['cap_GB'], 2.0 * x['raw_GB'] + 6)
                need = max(2.0, need - du_gb(tdir(x)))      # a resumed job already holds part of its peak
                if fr - reserve - need < minfree:
                    # does not fit now.  Remember the first such item; while it has waited < 20 min smaller later items
                    # may start (interleaving); after that only items with cap <= 10 GB, and none once it waited 45 min
                    # (drain the lanes so the large block can start)
                    if head is None:
                        head = x
                        x.setdefault('wait_since', time.time())
                    continue
                if head is not None:
                    w = time.time() - head.get('wait_since', time.time())
                    if w > 45 * 60 or (w > 20 * 60 and x['cap_GB'] > 10):
                        continue
                j = json.load(open(x['job']))
                j['mirror'] = MIRRORS[lane_mirror % len(MIRRORS)]
                lane_mirror += 1
                json.dump(j, open(x['job'], 'w'), indent=1)
                td = tdir(x)
                os.makedirs(td + '/logs', exist_ok=True)
                p = subprocess.Popen(['setsid', 'nohup', PY, R1 + '/bin/p1_run_eb.py', x['job']],
                                     stdout=open(td + '/logs/r1_stdout.log', 'a'), stderr=subprocess.STDOUT,
                                     preexec_fn=None)
                time.sleep(1)
                # setsid forks: find the real pid (process group leader) by the job path
                pid = p.pid
                for line in subprocess.run(['ps', '-eo', 'pid,pgid,args'], capture_output=True, text=True).stdout.splitlines()[1:]:
                    f = line.split(None, 2)
                    if len(f) == 3 and x['job'] in f[2] and 'p1_run_eb.py' in f[2] and 'nohup' not in f[2].split()[0]:
                        pid = int(f[0])
                x.update(status='running', pid=pid, start=now(), t_start=time.time(), free_at_start=round(fr, 1))
                x.pop('wait_since', None)
                dulog('start %s %s [%s] raw %.1f GB cap %.1f GB; free %.0f GB, reserved %.0f GB' % (
                    x['id'], x.get('eb'), x['cat'], x['raw_GB'], x['cap_GB'], fr, reserve))
                log('START %s pid %d' % (x['id'], pid))
                save(q)
                break
        save(q)
        if not [x for x in q if x['status'] in ('queued', 'running')]:
            log('queue empty')
            break
        time.sleep(20)


if __name__ == '__main__':
    main()
