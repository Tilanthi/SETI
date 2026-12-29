# debug driver: run n58_block.py on the saved state (same globals as at the end of n_r58.py)
import collections, csv, json, os, pickle, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('N_CHAIN', '<work>/SETI/r51build/i51/chain')
import numpy as np
from scipy.stats import poisson
import n48_core as NC
R58 = '<work>/SETI/review_r58'; TMP = R58 + '/tmpN'; FULL = 'full'
globals().update(pickle.load(open(TMP + '/state58.pkl', 'rb')))
exec(open(os.path.join(HERE, 'n58_block.py')).read())
