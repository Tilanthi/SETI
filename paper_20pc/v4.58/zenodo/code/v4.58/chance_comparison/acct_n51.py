import contextlib, io, os, sys, csv, json
sys.path.insert(0, '<work>/SETI/review_r51/code/N')
os.environ['N50_OUT'] = '<work>/SETI/review_r51/tmpN/n50out'; os.environ['N50LIB_TMP'] = '<work>/SETI/review_r51/tmpN/n49lib_out'
with contextlib.redirect_stdout(io.StringIO()):
    import n50lib as N
L = N.L
NL = list(csv.DictReader(open('<work>/SETI/review_r48/results/V/nearline_v48.csv')))
E1 = [w for w in N.W if w['key'] in L.EXC['E1']]
print('W', len(N.W), 'E1', len(E1), 'CNT', len(N.CNT), 'SUB', len(N.SUB), 'NOCH', len(N.NOCH))
print('E1 ebs', sorted(w['eb'] for w in E1))
nl_e1 = {r['eb'] for r in NL if float(r['T0']) >= 5}
print('E1 ebs == NL T0>=5 ebs:', set(w['eb'] for w in E1) == nl_e1, len(nl_e1))
subeb = {w['eb'] for w in N.SUB}; noeb = {w['eb'] for w in N.NOCH}
for r in NL:
    if float(r['T0']) < 5:
        ws = [w for w in N.CNT if w['eb'] == r['eb']]
        print('on-line counted:', r['star'], r['eb'], r['T'], ['SUB' if w['T'] is not None else 'NOCH' for w in ws], [w['lo'] for w in ws],
              [ (round(w.get('star_T',0) or 0,2), w.get('star_veto',{}).get('pre')) for w in ws])
# windows in SUB whose strongest star feature (lobo) is on a main line with T>=5
onl = [(w['star'], w['eb'], round(w['star_T'], 2)) for w in N.SUB if w['star_T'] >= 5 and w['star_veto']['pre']]
print('SUB windows with strongest star feature >=5 on main lines:', len(onl), onl)
off = [(w['star'], round(w['star_T'], 2)) for w in N.SUB if w['star_T'] >= 5 and not w['star_veto']['pre']]
print('SUB off-line >=5 (lobo star_T):', len(off))
print('OBSW main features:', len(L.OBSW), 'in SUB', sum(k in N.INSUB for k in L.OBSW), 'in NOCH', sum(k in {w["k"] for w in N.NOCH} for k in L.OBSW))
