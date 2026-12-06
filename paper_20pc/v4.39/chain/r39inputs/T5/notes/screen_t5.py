import json, sys
sys.path.insert(0, '.')
import cal_available as C
C.CACHE = '/workspace/SETI/referee_r39/results/T5/calscreen_t5.json'
W = json.load(open('/workspace/SETI/referee_r39/results/T5/worklist_t5.json'))
for e in W:
    v = C.verdict_for(e['eb'], e['mous'])
    e['cal_verdict'] = v if isinstance(v, str) else json.dumps(v)
    print(e['order'], e['eb'], e['stars'][0], e['size'], e['cal_verdict'], flush=True)
json.dump(W, open('/workspace/SETI/referee_r39/results/T5/worklist_t5.json', 'w'), indent=0)
