import os, sys, runpy
R48='<work>/SETI/review_r48'
def load():
    argv = ['l_r48.py', '--r47', '--r45', '--fold-s14',
            '--coh-extra', '<work>/SETI/r51build/i51/chain/r44inputs/R44/results/X/coh/x44_coherence_eb.csv',
            '--coh-r45', '<work>/SETI/review_r45/results/L/coh_r45_meas.csv',
            '--f-overlay', '<work>/SETI/review_r45/results/F/f_windows.csv',
            '--x45', '<work>/SETI/review_r45/results/L/x45_ratio_L.csv',
            '--coh46', R48 + '/results/L/coh46_pairs.csv', '--x46', R48 + '/results/L/x46_ratio_L.csv',
            '--c4drop', R48 + '/results/L/c4drop_L.csv', '--exclude-windows', R48 + '/results/L/exclude_windows_L.csv',
            '--members', '60', '--r48', '--coh-key', R48 + '/results/L/coh_key_L3.csv', '--l5k', R48 + '/results/L/l5k_L.csv', '--pass1']
    old = sys.argv; sys.argv = argv; cwd = os.getcwd(); os.chdir(R48)
    try:
        g = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'l48_head.py'), run_name='l48head')
    finally:
        sys.argv = old; os.chdir(cwd)
    return g
