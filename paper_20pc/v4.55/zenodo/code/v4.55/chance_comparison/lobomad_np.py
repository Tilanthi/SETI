"""Vectorised numpy port of lobo_r43.lobo_sigma (exact leave-out MAD from one sort per cell)."""
import numpy as np


def kept(s, R, j):
    """value of the j-th (0-based) kept element per row; s (M,n) sorted, R (M,k) sorted excluded ranks, j (M,) int."""
    idx = j.copy()
    for q in range(R.shape[1]):
        idx += (R[:, q] <= idx)
    return s[np.arange(s.shape[0]), idx]


def two_list_kth(s, R, h, nL, nR, m, t):
    M = s.shape[0]
    lo = np.full(M, max(0, t + 1 - nR), np.int64)
    hi = np.full(M, min(t + 1, nL), np.int64)
    while True:
        act = lo < hi
        if not act.any():
            break
        i = (lo + hi) // 2
        j = t + 1 - i
        cond = act & (i < nL) & (j > 0)
        Li = m - kept(s, R, np.clip(h - i, 0, None))
        Rj1 = kept(s, R, np.clip(h + j, None, h + nR)) - m
        right = cond & (Rj1 > Li)
        lo = np.where(right, i + 1, lo)
        hi = np.where(act & ~right, i, hi)
    i = lo
    j = t + 1 - i
    best = np.full(M, -np.inf, np.float32)
    v1 = m - kept(s, R, np.clip(h - (i - 1), 0, h))
    best = np.where(i > 0, np.maximum(best, v1), best)
    v2 = kept(s, R, np.clip(h + j, 0, h + nR)) - m
    best = np.where(j > 0, np.maximum(best, v2), best)
    return best


def mad_excl(s, R, n):
    """1.4826 x MAD over the n - k kept values per row (no NaN)."""
    M, k = s.shape[0], R.shape[1]
    n2 = n - k
    h = (n2 - 1) // 2
    hh = np.full(M, h, np.int64)
    if n2 % 2 == 1:
        m = kept(s, R, hh)
    else:
        m = ((kept(s, R, hh) + kept(s, R, hh + 1)) / np.float32(2.0)).astype(np.float32)
    nL, nR = h + 1, n2 - h - 1
    d1 = two_list_kth(s, R, h, nL, nR, m, h)
    if n2 % 2 == 1:
        mad = d1
    else:
        mad = (d1 + two_list_kth(s, R, h, nL, nR, m, h + 1)) / np.float32(2.0)
    return (np.float32(1.4826) * mad).astype(np.float32)
