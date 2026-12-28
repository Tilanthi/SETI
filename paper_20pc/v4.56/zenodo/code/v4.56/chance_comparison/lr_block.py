
# ================================================================ N54-LR: coarse windows vs blank sky (record control probes)
LRIN = {r['key']: r for r in json.load(open(HERE + '/hyd54/lr_in_r54.json'))}
LRO = json.load(_gz54.open(R54R + '/lr_out_r54.json.gz', 'rt'))
assert len(LRO) == 528 and all(o['status'] == 'ok' for o in LRO) and set(o['key'] for o in LRO) == set(LRIN)
chk_i = []
chk_star = []
for o in LRO:
    for pr in o['probes']:
        j = int(pr['name'].split('_')[1])
        chk_i.append(abs(pr['max_all'] - o['ctrl_max'][j]))
    chk_star.append(abs(o['star_max_unmasked'] - LRIN[o['key']]['M0']))
fail_i = sum(1 for o in LRO if any(abs(pr['max_all'] - o['ctrl_max'][int(pr['name'].split('_')[1])]) > 1e-3 for pr in o['probes']))
LR = collections.OrderedDict(n=len(LRO), check_probe_maxdev=float(max(chk_i)), check_probe_fail_windows=fail_i,
                             check_star_maxdev=float(max(chk_star)), n_ctrl=sorted({len(o['ctrl_max']) for o in LRO}),
                             arrays=dict(collections.Counter(LRIN[o['key']]['array'] for o in LRO)))
for th in (5.0, 5.5, 6.0):
    pB, pU, p8B, p8U = [], [], [], []
    for o in LRO:
        r = LRIN[o['key']]
        cm = np.asarray(o['ctrl_max'], float)
        Rr = L.R(r['array'], th, 'R_record')
        raw = float((cm >= th).mean()) * (1 - r['masked_frac'])
        pB.append(min(1.0, raw / Rr))
        pU.append(min(1.0, raw))
        mu8 = [pr['max_unmasked'] for pr in o['probes'] if pr['max_unmasked'] is not None]
        r8 = float(np.mean([m_ >= th for m_ in mu8])) if mu8 else 0.0
        p8B.append(min(1.0, r8 / Rr))
        p8U.append(r8)
    obs = sum(1 for o in LRO if LRIN[o['key']]['M0'] >= th)
    e = float(sum(pB))
    LR['%.2f' % th] = dict(obs=obs, exp=e, P_le=float(poisson.cdf(obs, e)), P0=float(np.exp(-e)), exp_uncorr=float(sum(pU)),
                           exp_8probe=float(sum(p8B)), exp_8probe_uncorr=float(sum(p8U)),
                           frac_probes_ge=float(np.mean([float((np.asarray(o['ctrl_max']) >= th).mean()) for o in LRO])))
    print('N54-LR T>=%.1f coarse 528 windows: observed at the star %d; blank-sky expected %.2f (uncorrected %.2f; 8 stored probes, unmasked '
          'channels %.2f / uncorr %.2f); P(<=obs) %.3g; mean probe fraction %.4f'
          % (th, obs, e, LR['%.2f' % th]['exp_uncorr'], LR['%.2f' % th]['exp_8probe'], LR['%.2f' % th]['exp_8probe_uncorr'],
             LR['%.2f' % th]['P_le'], LR['%.2f' % th]['frac_probes_ge']))
allc = np.concatenate([np.asarray(o['ctrl_max'], float) for o in LRO])
stars = np.array([LRIN[o['key']]['M0'] for o in LRO])
LR['quantiles_ctrl'] = {q: float(np.percentile(allc, q)) for q in (50, 90, 99, 99.9)}
LR['quantiles_star'] = {q: float(np.percentile(stars, q)) for q in (50, 90, 99)}
LR['star_max'] = float(stars.max())
LR['median_rank_star_in_ctrl'] = float(np.median([float((np.asarray(o['ctrl_max']) < LRIN[o['key']]['M0']).mean()) for o in LRO]))
print('N54-LR checks: probe max dev %.2e (windows failing %d); star unmasked max vs record M0 max dev %.2e; ctrl quantiles %s; star quantiles %s; '
      'star max %.2f; median rank of the star among its 512 probes %.3f' % (LR['check_probe_maxdev'], fail_i, LR['check_star_maxdev'],
                                                                           LR['quantiles_ctrl'], LR['quantiles_star'], LR['star_max'],
                                                                           LR['median_rank_star_in_ctrl']))
X['lowres'] = LR
mu_coarse = LR['6.00']['exp']
mu_all = mu_fine + mu_coarse
X['mu6'] = dict(fine=mu_fine, coarse=mu_coarse, all=mu_all, P0_fine=float(np.exp(-mu_fine)), P0_coarse=float(np.exp(-mu_coarse)),
                P0_all=float(np.exp(-mu_all)), all_uncorr=mu_fine_U + LR['6.00']['exp_uncorr'])
branch = 'a' if mu_all <= 0.5 else ('b' if mu_all <= 2 else 'c')
X['branch'] = branch
print('N54-T6 RESULT: mu6 fine %.3f, coarse %.3f, all %.3f (uncorrected %.3f); P(0|mu6) %.3f / %.3f / %.3f; C54-T6 branch (%s)'
      % (mu_fine, mu_coarse, mu_all, X['mu6']['all_uncorr'], X['mu6']['P0_fine'], X['mu6']['P0_coarse'], X['mu6']['P0_all'], branch))
json.dump(X, open(os.path.join(R54R, 'n_r54.json'), 'w'), indent=1, default=float)
