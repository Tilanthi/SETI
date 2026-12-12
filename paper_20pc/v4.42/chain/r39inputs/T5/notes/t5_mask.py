"""T5: the survey's line mask (maskcat_v412.py: 12 species, E_u <= 150 K, H recombination) queried with the
survey's own code over the frequency islands of the bright-star windows (ALMA TAP edges, padded 0.2 GHz each side to
cover the +-50 km/s rule and the star-frame shift).  -> results/T5/linelist_t5.json, mask_t5.json"""
import sys, json
sys.path.insert(0, '/workspace/SETI/paper_20pc/v4.38/chain')
import maskcat_v412 as M
R = '/workspace/SETI/referee_r39/results/T5/'
W = [w for w in json.load(open(R + 'gap_windows_r39.json')) if w['passes']]
iv = sorted((w['flo'] - 0.2, w['fhi'] + 0.2) for w in W)
isl = []
for a, b in iv:
    if isl and a <= isl[-1][1]:
        isl[-1][1] = max(isl[-1][1], b)
    else:
        isl.append([a, b])
M.islands = lambda path=None: isl
M.query(out_path=R + 'linelist_t5.json')
d = json.load(open(R + 'linelist_t5.json'))
mask = M.build(frozen=d)
json.dump(mask, open(R + 'mask_t5.json', 'w'), indent=0)
print(len(isl), 'islands', len(mask), 'mask transitions')
