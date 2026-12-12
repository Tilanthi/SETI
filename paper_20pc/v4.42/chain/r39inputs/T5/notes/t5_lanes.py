#!/usr/bin/env python3
"""T5 lane manager on hyd-astra: runs worklist EBs through t5_run_eb4.sh, at most MAXLANES at once, and only when
(current T5 disk use + every running EB's projected peak + this EB's projected peak) <= the budget in BUDGET_GB
(a file the operator edits; coordinator rulings in r39/DISK_USAGE.txt).  Projected peak = 3.2 x raw (the survey's
lane EXPANSION); running EBs are charged their projection minus what they already hold.  State in lanes_state.json."""
import json, os, subprocess, time, sys
T = '/data/work/astra-pa/SETI/r39/T5'
W = json.load(open(f'{T}/bin/worklist_t5.json'))
STATE = f'{T}/logs/lanes_state.json'
SKIP_VERDICT = ('eb_not_calibrated_in_delivery', 'no_auxiliary_tar')
EXP = 3.2


def du_gb(p):
    try:
        return int(subprocess.run(['du', '-sb', p], capture_output=True, text=True).stdout.split()[0]) / 1e9
    except Exception:
        return 0.0


def budget():
    try:
        return float(open(f'{T}/BUDGET_GB').read().split()[0])
    except Exception:
        return 25.0


def maxlanes():
    try:
        return int(open(f'{T}/MAXLANES').read().split()[0])
    except Exception:
        return 2


def maxprio():
    try:
        return int(open(f'{T}/MAXPRIO').read().split()[0])
    except Exception:
        return 4


st = json.load(open(STATE)) if os.path.exists(STATE) else {}
running = {}


def alive(eb):
    for p in os.listdir('/proc'):
        if p.isdigit():
            try:
                if eb in open(f'/proc/{p}/cmdline').read() and 't5_run_eb' in open(f'/proc/{p}/cmdline').read():
                    return True
            except Exception:
                pass
    return False


# restart safety: the relay service's cgroup can be torn down (it killed every T5 process at 12:40:08Z); an EB left
# 'running' by a previous manager with no live process is reset (bulk data removed, markers cleared) and re-queued
import shutil
for eb in [e for e, v in st.items() if v.get('status') == 'running']:
    if alive(eb):
        continue
    for d in os.listdir(f'{T}/targets'):
        if d.endswith(eb):
            shutil.rmtree(f'{T}/targets/{d}/raw', ignore_errors=True); shutil.rmtree(f'{T}/targets/{d}/work', ignore_errors=True)
            for f in ('CAL_DONE', 'SEL_DONE', 'STATUS'):
                try:
                    os.remove(f'{T}/targets/{d}/logs/{f}')
                except FileNotFoundError:
                    pass
            for f in os.listdir(f'{T}/targets/{d}/products') if os.path.isdir(f'{T}/targets/{d}/products') else []:
                if f.endswith('.ms') or f.endswith('_waterfall.npz'):
                    shutil.rmtree(f'{T}/targets/{d}/products/{f}', ignore_errors=True)
    print(time.strftime('%FT%TZ', time.gmtime()), 'reset dead', eb, flush=True)
    st.pop(eb)
while True:
    for eb, p in list(running.items()):
        if p.poll() is not None:
            tdir = f"{T}/targets/{st[eb]['p0']}_{eb}"
            s = open(f'{tdir}/logs/STATUS').read().strip() if os.path.exists(f'{tdir}/logs/STATUS') else f'rc={p.returncode}'
            st[eb].update(status=s, end=time.strftime('%FT%TZ', time.gmtime()))
            del running[eb]
    held = du_gb(f'{T}/targets') + du_gb(f'{T}/tmp')
    proj = sum(max(0.0, EXP * st[e]['size'] - du_gb(f"{T}/targets/{st[e]['p0']}_{e}")) for e in running)
    started = False
    for e in W:
        eb = e['eb']
        if eb in st or e['prio'] > maxprio() or e.get('cal_verdict') in SKIP_VERDICT:
            continue
        if len(running) >= maxlanes():
            break
        if held + proj + EXP * e['size'] > budget():
            continue
        if os.path.exists(f'{T}/STOP'):
            break
        p0 = e['stars'][0]
        st[eb] = dict(p0=p0, size=e['size'], stars=e['stars'], start=time.strftime('%FT%TZ', time.gmtime()), status='running')
        running[eb] = subprocess.Popen(['bash', f'{T}/bin/t5_run_eb4.sh', eb, e['mous'], ','.join(e['stars']), str(e['size']), '8'],
                                       stdout=open(f'{T}/logs/lane_{eb}.out', 'w'), stderr=subprocess.STDOUT, start_new_session=True)
        proj += EXP * e['size']
        started = True
        print(time.strftime('%FT%TZ', time.gmtime()), 'start', eb, e['size'], ','.join(e['stars']), 'held %.1f proj %.1f' % (held, proj), flush=True)
    json.dump(st, open(STATE, 'w'), indent=1)
    todo = [e for e in W if e['eb'] not in st and e['prio'] <= maxprio() and e.get('cal_verdict') not in SKIP_VERDICT]
    if not running and (not todo or os.path.exists(f'{T}/STOP')):
        print('lanes idle; todo', len(todo), flush=True)
        if os.path.exists(f'{T}/STOP') or not todo:
            break
    time.sleep(60)
