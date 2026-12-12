import json, sys
J = {j['eb']: j for j in json.load(open('p2_jobs_meta.json'))}
A2 = {'A002_Xe539c7_X12189': [229.11226], 'A002_Xfe62c1_X398': [230.774874], 'A002_Xb95160_X3e24': [229.662803], 'A002_Xba4d35_Xb3a3': [229.62838]}
out = sys.argv[1]; ebs = sys.argv[2].split(',')
import os
os.makedirs(out, exist_ok=True)
for k, eb in enumerate(ebs):
    j = dict(J[eb]); j.pop('all_asdm', None)
    j.update(np=4, batch_gb=8, cap_GB=16, mirror='https://almascience.nao.ac.jp')
    if eb in A2:
        j['full_freqs'] = A2[eb]; j['keep_full'] = True; j['cap_GB'] = 30
    json.dump(j, open('%s/%03d_%s.json' % (out, j['order'], eb), 'w'), indent=1)
    print(out, eb)
